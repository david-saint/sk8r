import * as THREE from 'three';

export const WARP_PAD_DEFINITIONS = [
  {
    id: 'warp_manor_rooftop',
    label: 'MANOR ROOFTOP DROP-IN',
    type: 'teleport',
    position: [-58, 4.1, -6],
    destination: [-62, 16.5, -24],
    destYaw: 0.08,
    exitSpeed: 18,
    radius: 2.3,
    color: 0xb44cff,
  },
  {
    id: 'warp_highway_arch',
    label: 'FRACTURED HIGHWAY ARCH',
    type: 'teleport',
    position: [0, 4.1, -24],
    destination: [0, 18.8, -86],
    destYaw: -Math.PI * 0.5,
    exitSpeed: 22,
    radius: 2.4,
    color: 0xd066ff,
  },
  {
    id: 'warp_dome_upper',
    label: 'GOLDEN DOME SKY-DECK',
    type: 'teleport',
    position: [46, 3.6, 10],
    destination: [62, 12.6, -22],
    destYaw: 0.45,
    exitSpeed: 17,
    radius: 2.3,
    color: 0xffb84d,
  },
  {
    id: 'warp_bowl_launch',
    label: 'RIFT SUPER-BOOST LAUNCH',
    type: 'launch',
    position: [0, -2.4, 16],
    launchVelocity: [0, 19.0, 0],
    radius: 2.5,
    color: 0xc052ff,
  },
  {
    id: 'warp_sw_overpass',
    label: 'X-MANOR COURTYARD',
    type: 'teleport',
    position: [-35, 0.1, 74],
    destination: [-42, 0.6, 28],
    destYaw: 0.25,
    exitSpeed: 16,
    radius: 2.3,
    color: 0xb44cff,
  },
  {
    id: 'warp_se_overpass',
    label: 'SOLAR COLONNADE',
    type: 'teleport',
    position: [35, 0.1, 74],
    destination: [42, 3.9, 32],
    destYaw: -0.22,
    exitSpeed: 16,
    radius: 2.3,
    color: 0x38f2ff,
  },
];

export class WarpPadSystem {
  constructor(scene) {
    this.scene = scene;
    this.group = new THREE.Group();
    this.group.name = 'RiftWarpPads';
    this.scene.add(this.group);

    this.pads = [];
    this.cooldown = 0;
    this._buildVisuals();
  }

  _buildVisuals() {
    const outerRingGeo = new THREE.TorusGeometry(1.75, 0.11, 10, 36);
    outerRingGeo.rotateX(Math.PI / 2);

    const innerRingGeo = new THREE.TorusGeometry(1.22, 0.06, 8, 28);
    innerRingGeo.rotateX(Math.PI / 2);

    const discGeo = new THREE.CircleGeometry(1.68, 28);
    discGeo.rotateX(-Math.PI / 2);

    const beamGeo = new THREE.CylinderGeometry(1.35, 1.75, 2.8, 20, 1, true);

    for (const def of WARP_PAD_DEFINITIONS) {
      const padGroup = new THREE.Group();
      padGroup.position.set(def.position[0], def.position[1] + 0.08, def.position[2]);

      const outerMat = new THREE.MeshStandardMaterial({
        color: 0x261a38,
        metalness: 0.85,
        roughness: 0.25,
        emissive: new THREE.Color(def.color),
        emissiveIntensity: 0.9,
      });

      const innerMat = new THREE.MeshBasicMaterial({
        color: new THREE.Color(def.color).multiplyScalar(1.5),
        transparent: true,
        opacity: 0.9,
      });

      const discMat = new THREE.MeshBasicMaterial({
        color: new THREE.Color(def.color).lerp(new THREE.Color(0xffffff), 0.25),
        transparent: true,
        opacity: 0.35,
        side: THREE.DoubleSide,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      });

      const beamMat = new THREE.MeshBasicMaterial({
        color: new THREE.Color(def.color),
        transparent: true,
        opacity: 0.18,
        side: THREE.DoubleSide,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      });

      const outerMesh = new THREE.Mesh(outerRingGeo, outerMat);
      const innerMesh = new THREE.Mesh(innerRingGeo, innerMat);
      innerMesh.position.y = 0.12;
      const discMesh = new THREE.Mesh(discGeo, discMat);
      discMesh.position.y = 0.04;
      const beamMesh = new THREE.Mesh(beamGeo, beamMat);
      beamMesh.position.y = 1.45;

      padGroup.add(outerMesh, innerMesh, discMesh, beamMesh);
      this.group.add(padGroup);

      this.pads.push({
        def,
        pos: new THREE.Vector3(...def.position),
        dest: def.destination ? new THREE.Vector3(...def.destination) : null,
        padGroup,
        innerMesh,
        discMesh,
        beamMesh,
        phase: Math.random() * Math.PI * 2,
      });
    }
  }

  update(dt, elapsed, playerPos, onTrigger) {
    if (this.cooldown > 0) {
      this.cooldown = Math.max(0, this.cooldown - dt);
    }

    for (let i = 0; i < this.pads.length; i++) {
      const pad = this.pads[i];
      const t = elapsed * 2.6 + pad.phase;
      pad.innerMesh.rotation.y = t;
      pad.innerMesh.position.y = 0.16 + Math.sin(t * 1.4) * 0.08;
      const pulse = 0.94 + Math.sin(t * 2.0) * 0.08;
      pad.discMesh.scale.set(pulse, 1, pulse);
      pad.beamMesh.rotation.y = -t * 0.65;

      if (this.cooldown <= 0 && playerPos) {
        const dx = playerPos.x - pad.pos.x;
        const dz = playerPos.z - pad.pos.z;
        const dy = playerPos.y - pad.pos.y;
        const horizDistSq = dx * dx + dz * dz;
        if (horizDistSq <= pad.def.radius * pad.def.radius && dy >= -1.2 && dy <= 2.2) {
          this.cooldown = 1.5;
          if (onTrigger) {
            onTrigger(pad.def, pad.pos, pad.dest);
          }
          break;
        }
      }
    }
  }
}
