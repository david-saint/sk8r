import * as THREE from 'three';

function makeCirclePoints(cx, y, cz, radius, segments = 32) {
  const pts = [];
  for (let i = 0; i < segments; i++) {
    const a = (i / segments) * Math.PI * 2;
    pts.push([cx + Math.cos(a) * radius, y, cz + Math.sin(a) * radius]);
  }
  return pts;
}

export const RAIL_DEFINITIONS = [
  // --- CENTER INCURSION PLAZA & STAIRCASE ---
  {
    id: 'center_stair_left',
    name: 'CITADEL STAIR RAIL W',
    theme: 'center',
    points: [
      [-6.5, 0.9, 2.0],
      [-6.5, 2.9, -3.0],
      [-6.5, 4.9, -8.0],
      [-6.5, 4.9, -11.5],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'center_stair_right',
    name: 'CITADEL STAIR RAIL E',
    theme: 'center',
    points: [
      [6.5, 0.9, 2.0],
      [6.5, 2.9, -3.0],
      [6.5, 4.9, -8.0],
      [6.5, 4.9, -11.5],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'center_hubba_left',
    name: 'INCURSION HUBBA W',
    theme: 'west',
    points: [
      [-2.5, 0.85, 2.2],
      [-2.5, 2.85, -3.0],
      [-2.5, 4.85, -8.2],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'center_hubba_right',
    name: 'INCURSION HUBBA E',
    theme: 'east',
    points: [
      [2.5, 0.85, 2.2],
      [2.5, 2.85, -3.0],
      [2.5, 4.85, -8.2],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'bowl_coping_rim',
    name: 'INCURSION BOWL COPING',
    theme: 'center',
    points: makeCirclePoints(0, 0.12, 16, 12.0, 32),
    closed: true,
    posts: false,
  },
  {
    id: 'center_plaza_warmup_w',
    name: 'SEAM APPROACH RAIL W',
    theme: 'west',
    points: [
      [-8.5, 0.82, 38.0],
      [-8.5, 0.82, 34.0],
      [-8.5, 0.82, 30.0],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'center_plaza_warmup_e',
    name: 'SEAM APPROACH RAIL E',
    theme: 'east',
    points: [
      [8.5, 0.82, 38.0],
      [8.5, 0.82, 34.0],
      [8.5, 0.82, 30.0],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'camper_rv_roof',
    name: 'RIFT CAMPER ROOF RAIL',
    theme: 'west',
    points: [
      [-20.8, 1.65, 28.0],
      [-18.0, 2.75, 26.8],
      [-15.0, 3.22, 25.5],
      [-12.2, 3.22, 23.4],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'overlook_balcony_w',
    name: 'OVERLOOK BALCONY W',
    theme: 'west',
    points: [
      [-20.5, 4.8, -10.0],
      [-20.5, 4.8, -19.0],
      [-20.5, 4.8, -28.0],
      [-15.0, 4.8, -31.2],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'overlook_balcony_e',
    name: 'OVERLOOK BALCONY E',
    theme: 'east',
    points: [
      [20.5, 4.8, -10.0],
      [20.5, 4.8, -19.0],
      [20.5, 4.8, -28.0],
      [15.0, 4.8, -31.2],
    ],
    closed: false,
    posts: true,
  },

  // --- WEST REALITY A: GOTHIC X-MANOR & COURTYARD ---
  {
    id: 'west_armillary_ring',
    name: 'ARMILLARY RING RAIL',
    theme: 'west',
    points: makeCirclePoints(-45, 1.38, -28, 14.0, 32),
    closed: true,
    posts: false,
  },
  {
    id: 'west_manor_balustrade_s',
    name: 'MANOR BALUSTRADE S',
    theme: 'west',
    points: [
      [-54.6, 4.85, 7.5],
      [-54.6, 4.85, 2.0],
      [-54.6, 4.85, -3.2],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'west_manor_balustrade_n',
    name: 'MANOR BALUSTRADE N',
    theme: 'west',
    points: [
      [-55.5, 4.85, -12.0],
      [-64.2, 4.85, -28.0],
      [-58.5, 4.85, -41.5],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'west_manor_stairs',
    name: 'MANOR GRAND STAIR RAIL',
    theme: 'west',
    points: [
      [-45.5, 0.9, -6.5],
      [-50.0, 2.85, -6.5],
      [-54.5, 4.85, -6.5],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'west_gazebo_ledge_e',
    name: 'GAZEBO PLINTH EAST',
    theme: 'west',
    points: [
      [-38.3, 1.56, 10.4],
      [-38.3, 1.56, 14.0],
      [-38.3, 1.56, 17.6],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'west_gazebo_ledge_s',
    name: 'GAZEBO PLINTH SOUTH',
    theme: 'west',
    points: [
      [-45.6, 1.56, 17.7],
      [-42.0, 1.56, 17.7],
      [-38.4, 1.56, 17.7],
    ],
    closed: false,
    posts: false,
  },

  // --- EAST REALITY B: SOLAR UTOPIA COLONNADE & GOLDEN DOME ---
  {
    id: 'east_colonnade_cyan_stair',
    name: 'UTOPIA CYAN STAIR RAIL',
    theme: 'cyan',
    points: [
      [24.4, 0.92, 28.5],
      [27.2, 2.65, 28.5],
      [30.4, 4.35, 27.2],
      [39.0, 4.35, 22.0],
      [49.0, 4.35, 16.2],
      [55.0, 4.35, 15.5],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'east_colonnade_south_stair',
    name: 'COLONNADE PROMENADE RAIL',
    theme: 'east',
    points: [
      [38.0, 4.35, 42.0],
      [38.0, 2.6, 46.5],
      [38.0, 0.95, 51.0],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'east_dome_terrace',
    name: 'GOLDEN DOME TERRACE RAIL',
    theme: 'east',
    points: [
      [50.0, 4.1, -2.0],
      [53.5, 7.6, -9.5],
      [57.5, 11.2, -16.8],
      [62.0, 12.85, -22.5],
      [68.5, 12.85, -27.0],
    ],
    closed: false,
    posts: true,
  },
  {
    id: 'east_holo_chamber_rail',
    name: 'HOLO-CHAMBER RAIL',
    theme: 'cyan',
    points: [
      [61.0, 1.25, -6.5],
      [74.0, 1.25, -3.5],
      [87.0, 1.25, -6.5],
    ],
    closed: false,
    posts: true,
  },

  // --- NORTH FRACTURED SKY-HIGHWAY RIBBON ---
  {
    id: 'highway_skyrail_outer',
    name: 'FRACTURED SKY-RAIL NORTH',
    theme: 'center',
    points: [
      [-66.0, 17.05, -24.0],
      [-60.2, 19.55, -53.5],
      [-34.5, 23.05, -81.8],
      [0.0, 19.05, -92.2],
      [36.5, 22.05, -79.8],
      [60.2, 17.55, -51.5],
      [66.0, 13.05, -22.0],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'highway_skyrail_inner',
    name: 'FRACTURED SKY-RAIL SOUTH',
    theme: 'cyan',
    points: [
      [-58.0, 17.05, -24.0],
      [-51.8, 19.55, -50.5],
      [-29.5, 23.05, -74.2],
      [0.0, 19.05, -83.8],
      [31.5, 22.05, -72.2],
      [51.8, 17.55, -48.5],
      [58.0, 13.05, -22.0],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'highway_descent_rail',
    name: 'SKYWAY DESCENT RAIL',
    theme: 'east',
    points: [
      [54.2, 12.85, -14.0],
      [50.2, 8.9, -8.0],
      [46.2, 4.7, -2.0],
      [42.2, 0.9, 4.0],
    ],
    closed: false,
    posts: true,
  },

  // --- SOUTH DUAL-REALITY STREET OVERPASS ---
  {
    id: 'south_jersey_barrier',
    name: 'METROPOLIS JERSEY RAIL',
    theme: 'west',
    points: [
      [-48.0, 1.2, 68.0],
      [-33.0, 1.2, 68.0],
      [-18.0, 1.2, 64.0],
    ],
    closed: false,
    posts: false,
  },
  {
    id: 'south_utopia_arch',
    name: 'UTOPIA GOLDEN ARCH RAIL',
    theme: 'east',
    points: [
      [16.0, 1.0, 66.0],
      [28.0, 3.6, 70.0],
      [40.0, 1.0, 74.0],
    ],
    closed: false,
    posts: false,
  },
];

const THEME_PALETTE = {
  west: {
    base: 0x3b2c52,
    emissive: 0xb44cff,
    sparkHex: 0xc970ff,
  },
  east: {
    base: 0x705832,
    emissive: 0xffc64d,
    sparkHex: 0xffcf5c,
  },
  cyan: {
    base: 0x204d5c,
    emissive: 0x38f2ff,
    sparkHex: 0x52f6ff,
  },
  center: {
    base: 0x4d4354,
    emissive: 0xffd066,
    sparkHex: 0xffdc7a,
  },
};

export class RailSystem {
  constructor(scene) {
    this.scene = scene;
    this.group = new THREE.Group();
    this.group.name = 'GrindRailsSystem';
    this.scene.add(this.group);

    this.rails = [];
    this.emissiveMaterials = [];
    this._buildAllRails();
  }

  _buildAllRails() {
    const postGeo = new THREE.CylinderGeometry(0.04, 0.055, 1.0, 6);
    const postMat = new THREE.MeshStandardMaterial({
      color: 0x242833,
      metalness: 0.8,
      roughness: 0.35,
    });

    // Shared materials per theme
    const themeMats = {};
    for (const [theme, pal] of Object.entries(THEME_PALETTE)) {
      const metalMat = new THREE.MeshStandardMaterial({
        color: pal.base,
        metalness: 0.85,
        roughness: 0.22,
        emissive: new THREE.Color(pal.emissive),
        emissiveIntensity: 0.45,
      });
      const glowMat = new THREE.MeshBasicMaterial({
        color: pal.emissive,
        transparent: true,
        opacity: 0.92,
      });
      // Boost color > 1.0 for selective bloom glow
      glowMat.color.multiplyScalar(1.45);
      themeMats[theme] = { metalMat, glowMat, sparkHex: pal.sparkHex };
      this.emissiveMaterials.push({ metalMat, glowMat, baseEmissive: 0.45 });
    }

    for (const def of RAIL_DEFINITIONS) {
      const vecPoints = def.points.map(([x, y, z]) => new THREE.Vector3(x, y, z));
      const curve = new THREE.CatmullRomCurve3(vecPoints, def.closed, 'catmullrom', 0.35);
      const length = curve.getLength();
      const tubularSegments = Math.max(18, Math.min(180, Math.round(length * 2.2)));

      const matSet = themeMats[def.theme] || themeMats.center;

      // Primary structural rail tube
      const tubeGeo = new THREE.TubeGeometry(curve, tubularSegments, 0.072, 8, def.closed);
      const tubeMesh = new THREE.Mesh(tubeGeo, matSet.metalMat);
      tubeMesh.castShadow = true;
      tubeMesh.receiveShadow = true;
      tubeMesh.name = `Rail_${def.id}`;
      this.group.add(tubeMesh);

      // Luminous kinetic core runner slightly above center so rails pop visually from afar
      const glowPoints = [];
      const glowCount = Math.max(12, Math.round(tubularSegments * 0.65));
      for (let i = 0; i < (def.closed ? glowCount : glowCount + 1); i++) {
        const u = def.closed ? (i / glowCount) % 1 : Math.min(1, i / glowCount);
        const p = curve.getPointAt(u);
        p.y += 0.055;
        glowPoints.push(p);
      }
      const glowCurve = new THREE.CatmullRomCurve3(glowPoints, def.closed, 'catmullrom', 0.35);
      const glowGeo = new THREE.TubeGeometry(glowCurve, tubularSegments, 0.026, 6, def.closed);
      const glowMesh = new THREE.Mesh(glowGeo, matSet.glowMat);
      this.group.add(glowMesh);

      // Dual-energy second accent strip on 'center' rails (violet + gold)
      if (def.theme === 'center') {
        const violetPoints = glowPoints.map((p) => new THREE.Vector3(p.x, p.y - 0.105, p.z));
        const violetCurve = new THREE.CatmullRomCurve3(violetPoints, def.closed, 'catmullrom', 0.35);
        const violetGeo = new THREE.TubeGeometry(violetCurve, Math.floor(tubularSegments * 0.75), 0.022, 6, def.closed);
        const violetMesh = new THREE.Mesh(violetGeo, themeMats.west.glowMat);
        this.group.add(violetMesh);
      }

      // Optional support stanchions
      if (def.posts) {
        const postCount = Math.max(2, Math.floor(length / 5.5) + 1);
        for (let i = 0; i < postCount; i++) {
          const u = postCount === 1 ? 0.5 : i / (postCount - 1);
          const p = curve.getPointAt(u);
          const postHeight = 0.85;
          const post = new THREE.Mesh(postGeo, postMat);
          post.scale.set(1, postHeight, 1);
          post.position.set(p.x, p.y - postHeight * 0.5, p.z);
          this.group.add(post);
        }
      }

      // Precompute fast spatial lookup table along arc-length
      const sampleCount = Math.max(24, Math.min(240, Math.round(length * 2.5)));
      const samples = [];
      const min = new THREE.Vector3(Infinity, Infinity, Infinity);
      const max = new THREE.Vector3(-Infinity, -Infinity, -Infinity);

      for (let i = 0; i <= sampleCount; i++) {
        const u = def.closed ? (i / sampleCount) % 1 : i / sampleCount;
        const pos = curve.getPointAt(u);
        const tangent = curve.getTangentAt(u).normalize();
        samples.push({ u, pos, tangent });
        min.min(pos);
        max.max(pos);
      }

      this.rails.push({
        id: def.id,
        name: def.name,
        theme: def.theme,
        sparkHex: matSet.sparkHex,
        closed: def.closed,
        curve,
        length,
        samples,
        bounds: new THREE.Box3(min, max),
      });
    }
  }

  /**
   * Find the closest point across all rails within maxDist.
   * Returns { rail, u, point, tangent, distance } or null.
   */
  findNearestRail(position, maxDist = 2.0, verticalTolerance = 2.5, excludeRailId = null) {
    let best = null;
    let bestDistSq = maxDist * maxDist;

    for (let r = 0; r < this.rails.length; r++) {
      const rail = this.rails[r];
      if (excludeRailId && rail.id === excludeRailId) continue;

      // Quick AABB rejection
      const b = rail.bounds;
      if (
        position.x < b.min.x - maxDist ||
        position.x > b.max.x + maxDist ||
        position.y < b.min.y - verticalTolerance ||
        position.y > b.max.y + verticalTolerance ||
        position.z < b.min.z - maxDist ||
        position.z > b.max.z + maxDist
      ) {
        continue;
      }

      const samples = rail.samples;
      let localBestIdx = -1;
      let localBestSq = bestDistSq;

      for (let i = 0; i < samples.length; i++) {
        const sp = samples[i].pos;
        const dy = Math.abs(position.y - sp.y);
        if (dy > verticalTolerance) continue;
        const dx = position.x - sp.x;
        const dz = position.z - sp.z;
        const dSq = dx * dx + dy * dy + dz * dz;
        if (dSq < localBestSq) {
          localBestSq = dSq;
          localBestIdx = i;
        }
      }

      if (localBestIdx !== -1) {
        // Refine u with local interpolation against neighbor sample
        const s = samples[localBestIdx];
        let refinedU = s.u;
        const stepU = 1 / (samples.length - 1);
        const pCenter = s.pos;
        const toPosX = position.x - pCenter.x;
        const toPosY = position.y - pCenter.y;
        const toPosZ = position.z - pCenter.z;
        const proj = toPosX * s.tangent.x + toPosY * s.tangent.y + toPosZ * s.tangent.z;
        const deltaU = proj / Math.max(0.01, rail.length);
        refinedU = s.u + THREE.MathUtils.clamp(deltaU, -stepU, stepU);
        if (rail.closed) {
          refinedU = ((refinedU % 1) + 1) % 1;
        } else {
          refinedU = THREE.MathUtils.clamp(refinedU, 0, 1);
        }

        const refinedPoint = rail.curve.getPointAt(refinedU);
        const distSq = refinedPoint.distanceToSquared(position);
        if (distSq < bestDistSq) {
          bestDistSq = distSq;
          best = {
            rail,
            u: refinedU,
            point: refinedPoint,
            tangent: rail.curve.getTangentAt(refinedU).normalize(),
            distance: Math.sqrt(distSq),
          };
        }
      }
    }

    return best;
  }

  /**
   * Find best homing-attack rail target in front of the skater (Volt's Homing Rail-Snap!).
   */
  findHomingTarget(position, forward, maxDist = 8.5, excludeRailId = null) {
    let best = null;
    let bestScore = Infinity;

    for (let r = 0; r < this.rails.length; r++) {
      const rail = this.rails[r];
      if (excludeRailId && rail.id === excludeRailId) continue;

      const b = rail.bounds;
      if (
        position.x < b.min.x - maxDist ||
        position.x > b.max.x + maxDist ||
        position.y < b.min.y - maxDist ||
        position.y > b.max.y + maxDist ||
        position.z < b.min.z - maxDist ||
        position.z > b.max.z + maxDist
      ) {
        continue;
      }

      for (let i = 0; i < rail.samples.length; i++) {
        const s = rail.samples[i];
        const dx = s.pos.x - position.x;
        const dy = s.pos.y - position.y;
        const dz = s.pos.z - position.z;
        const distSq = dx * dx + dy * dy + dz * dz;
        if (distSq > maxDist * maxDist || distSq < 0.25) continue;

        const dist = Math.sqrt(distSq);
        const dot = (dx * forward.x + dy * forward.y + dz * forward.z) / dist;
        if (dot < -0.15) continue; // prefer rails roughly ahead or below

        // Favor closer rails and ones ahead of player
        const score = dist * (1.35 - dot * 0.45);
        if (score < bestScore) {
          bestScore = score;
          best = {
            rail,
            u: s.u,
            point: s.pos.clone(),
            tangent: s.tangent.clone(),
            distance: dist,
          };
        }
      }
    }

    return best;
  }

  update(elapsed) {
    const pulse = 0.42 + Math.sin(elapsed * 3.4) * 0.14;
    for (let i = 0; i < this.emissiveMaterials.length; i++) {
      this.emissiveMaterials[i].metalMat.emissiveIntensity = pulse;
    }
  }
}
