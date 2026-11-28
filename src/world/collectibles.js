import * as THREE from 'three';

function buildCollectibleSpawns() {
  const items = [];
  const addRing = (x, y, z) => items.push({ type: 'ring', pos: [x, y, z] });
  const addShard = (x, y, z) => items.push({ type: 'shard', pos: [x, y, z] });

  // 1. Spawn Runway into Sunken Bowl (center hero line!)
  for (let i = 0; i < 5; i++) {
    addRing(0, 1.05, 38 - i * 2.3);
  }
  // High Rift Shard floating above Bowl Volcano (hit via Bowl Rift Launch!)
  addShard(0, 5.2, 16);

  // 2. Sunken Bowl Coping Rim Circle (center (0, 0, 16), radius 12)
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2;
    addRing(Math.cos(a) * 12.0, 1.15, 16 + Math.sin(a) * 12.0);
  }

  // 3. Center Dual Staircases & Hubbas -> Overlook Terrace
  for (let i = 0; i < 4; i++) {
    const t = i / 3;
    const z = 1.8 - t * 9.8;
    const y = 1.7 + t * 4.0;
    addRing(-6.5, y, z);
    addRing(6.5, y, z);
  }
  addShard(0, 5.3, -16);
  addShard(0, 5.5, -28);

  // 4. Camper RV Ramp & Roof Line
  addRing(-20.4, 2.4, 27.9);
  addRing(-17.8, 3.45, 26.7);
  addRing(-15.0, 4.05, 25.5);
  addRing(-12.3, 4.05, 23.5);
  addShard(-10.6, 4.25, 21.8);

  // 5. West Reality A: Statue Gazebo & Manor Approach
  addRing(-38.3, 2.4, 10.8);
  addRing(-38.3, 2.4, 14.0);
  addRing(-38.3, 2.4, 17.2);
  addShard(-42.0, 2.8, 22.0);

  // Manor stairs & curved forecourt terrace lip
  addRing(-47.0, 1.9, -6.5);
  addRing(-50.5, 3.5, -6.5);
  addRing(-54.5, 5.5, -6.5);
  addRing(-60.5, 5.6, -17.0);
  addRing(-64.2, 5.6, -28.0);
  addRing(-61.5, 5.6, -37.0);
  addShard(-62.0, 5.6, -18.0);

  // 6. West Armillary Courtyard Ring (center (-45, 0, -28), radius 14)
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2;
    addRing(-45 + Math.cos(a) * 14.0, 2.25, -28 + Math.sin(a) * 14.0);
  }
  addShard(-45, 3.6, -19);

  // 7. East Reality B: Solar Colonnade & Bio-Pods
  addRing(25.2, 1.8, 28.5);
  addRing(28.0, 3.5, 28.5);
  addRing(35.0, 5.1, 24.4);
  addRing(45.0, 5.1, 18.4);
  addRing(54.0, 5.1, 15.6);
  addRing(44.0, 4.6, 36.0);
  addRing(44.0, 4.6, 30.0);
  addRing(44.0, 4.6, 24.0);
  addShard(38.0, 5.2, 34.0);
  addShard(52.0, 5.2, 26.0);

  // 8. East Golden Dome Swooping Terrace & Holo-Chamber Halfpipe
  addRing(50.0, 5.0, -2.0);
  addRing(53.5, 8.4, -9.5);
  addRing(57.5, 12.0, -16.8);
  addRing(62.0, 13.6, -22.5);
  addRing(65.0, 2.1, -6.0);
  addRing(74.0, 2.1, -3.8);
  addRing(83.0, 2.1, -6.0);
  addShard(74.0, 4.2, -18.0);
  addShard(62.0, 14.2, -26.0);

  // 9. North Fractured Highway Sky-Ribbon (sweeping epic aerial line!)
  const hwyCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-62, 17.4, -24),
    new THREE.Vector3(-56, 19.8, -52),
    new THREE.Vector3(-32, 23.3, -78),
    new THREE.Vector3(0, 19.4, -88),
    new THREE.Vector3(34, 22.3, -76),
    new THREE.Vector3(56, 17.8, -50),
    new THREE.Vector3(62, 13.4, -22),
  ]);
  for (let i = 0; i <= 14; i++) {
    const p = hwyCurve.getPointAt(i / 14);
    if (i === 7) {
      addShard(p.x, p.y + 0.8, p.z);
    } else {
      addRing(p.x, p.y, p.z);
    }
  }
  // Highway East Spiral Descent Ramp
  addRing(54.0, 13.4, -14.0);
  addRing(50.0, 9.6, -8.0);
  addRing(46.0, 5.4, -2.0);
  addRing(42.0, 1.7, 4.0);

  // 10. South Dual-Reality Street Overpass
  addRing(-44.0, 2.0, 68.0);
  addRing(-33.0, 2.0, 68.0);
  addRing(-22.0, 2.0, 65.5);
  addShard(-30.0, 3.4, 80.0);

  addRing(18.0, 1.9, 66.5);
  addRing(28.0, 4.5, 70.0);
  addRing(38.0, 1.9, 73.5);
  addShard(30.0, 3.6, 80.0);

  return items;
}

export class CollectibleSystem {
  constructor(scene) {
    this.scene = scene;
    this.group = new THREE.Group();
    this.group.name = 'CollectiblesSystem';
    this.scene.add(this.group);

    this.items = [];
    this.ringsCollected = 0;
    this.shardsCollected = 0;
    this.totalRings = 0;
    this.totalShards = 0;
    this.pitchChain = 0;
    this.pitchDecayTimer = 0;

    this._ringTemplate = null;
    this._shardTemplate = null;
    this._buildFallbackTemplates();
    this._spawnAll();
  }

  _buildFallbackTemplates() {
    // Sleek beveled golden ring (Sonic homage!)
    const ringGeo = new THREE.TorusGeometry(0.55, 0.13, 12, 24);
    const ringMat = new THREE.MeshStandardMaterial({
      color: 0xffcf40,
      metalness: 0.92,
      roughness: 0.16,
      emissive: new THREE.Color(0xffaa18),
      emissiveIntensity: 0.85,
    });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    ringMesh.name = 'Fallback_GoldRing';
    this._ringTemplate = ringMesh;

    // Faceted violet-gold dimensional Rift Shard + orbiting ring
    const shardGroup = new THREE.Group();
    const crystalGeo = new THREE.OctahedronGeometry(0.52, 0);
    crystalGeo.scale(0.68, 1.45, 0.68);
    const crystalMat = new THREE.MeshStandardMaterial({
      color: 0xb852ff,
      metalness: 0.45,
      roughness: 0.15,
      emissive: new THREE.Color(0x9a32ff),
      emissiveIntensity: 1.15,
    });
    const crystal = new THREE.Mesh(crystalGeo, crystalMat);

    const haloGeo = new THREE.TorusGeometry(0.68, 0.055, 8, 24);
    haloGeo.rotateX(Math.PI * 0.35);
    const haloMat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(0xffd260).multiplyScalar(1.35),
    });
    const halo = new THREE.Mesh(haloGeo, haloMat);
    shardGroup.add(crystal, halo);
    shardGroup.name = 'Fallback_RiftShard';
    this._shardTemplate = shardGroup;
  }

  /**
   * Swap in Blender-authored collectibles.glb meshes seamlessly once loaded.
   */
  applyGlbTemplates(glbScene) {
    if (!glbScene) return;

    let foundRing = null;
    let foundShard = null;

    glbScene.traverse((obj) => {
      const name = (obj.name || '').toLowerCase();
      if (!foundRing && name.includes('goldring')) {
        foundRing = obj;
      }
      if (!foundShard && name.includes('riftshard')) {
        foundShard = obj;
      }
    });

    const normalizeTemplate = (src) => {
      const wrap = src.clone(true);
      wrap.position.set(0, 0, 0);
      wrap.rotation.set(0, 0, 0);
      wrap.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(wrap);
      const center = box.getCenter(new THREE.Vector3());
      wrap.position.sub(center);
      const holder = new THREE.Group();
      holder.add(wrap);
      // Ensure gentle emissive readability for bloom
      holder.traverse((c) => {
        if (c.isMesh && c.material) {
          c.castShadow = false;
          c.receiveShadow = false;
        }
      });
      return holder;
    };

    if (foundRing) {
      this._ringTemplate = normalizeTemplate(foundRing);
    }
    if (foundShard) {
      this._shardTemplate = normalizeTemplate(foundShard);
    }

    if (foundRing || foundShard) {
      this._rebuildVisualInstances();
    }
  }

  _spawnAll() {
    const spawns = buildCollectibleSpawns();
    for (let i = 0; i < spawns.length; i++) {
      const s = spawns[i];
      if (s.type === 'ring') this.totalRings++;
      else this.totalShards++;

      const template = s.type === 'ring' ? this._ringTemplate : this._shardTemplate;
      const mesh = template.clone(true);
      mesh.position.set(s.pos[0], s.pos[1], s.pos[2]);
      this.group.add(mesh);

      this.items.push({
        type: s.type,
        basePos: new THREE.Vector3(...s.pos),
        mesh,
        collected: false,
        respawnTimer: 0,
        phase: i * 0.45,
        radius: s.type === 'shard' ? 1.85 : 1.55,
      });
    }
  }

  _rebuildVisualInstances() {
    for (let i = 0; i < this.items.length; i++) {
      const item = this.items[i];
      this.group.remove(item.mesh);
      const template = item.type === 'ring' ? this._ringTemplate : this._shardTemplate;
      const nextMesh = template.clone(true);
      nextMesh.position.copy(item.basePos);
      nextMesh.visible = !item.collected;
      this.group.add(nextMesh);
      item.mesh = nextMesh;
    }
  }

  update(dt, elapsed, playerPos, onCollect) {
    if (this.pitchDecayTimer > 0) {
      this.pitchDecayTimer -= dt;
      if (this.pitchDecayTimer <= 0) {
        this.pitchChain = 0;
      }
    }

    const px = playerPos.x;
    const py = playerPos.y + 0.75; // skater center height
    const pz = playerPos.z;

    for (let i = 0; i < this.items.length; i++) {
      const item = this.items[i];
      if (item.collected) continue;

      const bob = Math.sin(elapsed * 2.8 + item.phase) * 0.16;
      item.mesh.position.set(item.basePos.x, item.basePos.y + bob, item.basePos.z);
      item.mesh.rotation.y = elapsed * (item.type === 'shard' ? 1.8 : 2.6) + item.phase;

      const dx = px - item.basePos.x;
      const dy = py - item.basePos.y;
      const dz = pz - item.basePos.z;
      const r = item.radius;
      if (dx * dx + dy * dy + dz * dz <= r * r) {
        item.collected = true;
        item.mesh.visible = false;

        if (item.type === 'ring') {
          this.ringsCollected++;
        } else {
          this.shardsCollected++;
        }

        const step = this.pitchChain;
        this.pitchChain = Math.min(12, this.pitchChain + 1);
        this.pitchDecayTimer = 2.0;

        if (onCollect) {
          onCollect(item.type, item.basePos, step);
        }
      }
    }
  }

  resetAll() {
    this.ringsCollected = 0;
    this.shardsCollected = 0;
    this.pitchChain = 0;
    for (let i = 0; i < this.items.length; i++) {
      this.items[i].collected = false;
      this.items[i].mesh.visible = true;
    }
  }
}
