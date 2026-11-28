import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';

const _vA = new THREE.Vector3();
const _vB = new THREE.Vector3();
const _vC = new THREE.Vector3();
const _ray = new THREE.Ray();
const _tmpClosest = new THREE.Vector3();
const _tmpDelta = new THREE.Vector3();
const _tmpNormal = new THREE.Vector3();
const _probeOrigin = new THREE.Vector3();
const _probeDir = new THREE.Vector3();
const _sampleOffsets = [
  [0, 0],
  [0, -0.45],
  [0, 0.45],
  [-0.22, 0],
  [0.22, 0],
];

export class ColliderWorld {
  constructor() {
    this.positionChunks = [];
    this.totalFloats = 0;
    this.geometry = null;
    this.bvh = null;
    this.triangleCount = 0;
    this.meshNames = [];
    this.hasGroundPlaza = false;
  }

  /**
   * Add a Three.js Mesh (already positioned in world space) to the collider pool.
   * Extracts world-transformed triangles into a pure position Float32Array so
   * attribute mismatches (UVs, colors, indexed vs non-indexed) never cause merge errors.
   */
  addMesh(mesh) {
    if (!mesh || !mesh.isMesh || !mesh.geometry) return;
    mesh.updateWorldMatrix(true, false);

    const geom = mesh.geometry;
    const posAttr = geom.attributes.position;
    if (!posAttr || posAttr.count < 3) return;

    const indexAttr = geom.index;
    const triCount = indexAttr ? Math.floor(indexAttr.count / 3) : Math.floor(posAttr.count / 3);
    if (triCount <= 0) return;

    const matWorld = mesh.matrixWorld;
    // Detect negative determinant (mirrored scale) so triangle winding stays consistent
    const flipped = matWorld.determinant() < 0;

    const out = new Float32Array(triCount * 9);
    let writeIdx = 0;

    for (let t = 0; t < triCount; t++) {
      let i0, i1, i2;
      if (indexAttr) {
        i0 = indexAttr.getX(t * 3);
        i1 = indexAttr.getX(t * 3 + 1);
        i2 = indexAttr.getX(t * 3 + 2);
      } else {
        i0 = t * 3;
        i1 = t * 3 + 1;
        i2 = t * 3 + 2;
      }

      _vA.fromBufferAttribute(posAttr, i0).applyMatrix4(matWorld);
      _vB.fromBufferAttribute(posAttr, i1).applyMatrix4(matWorld);
      _vC.fromBufferAttribute(posAttr, i2).applyMatrix4(matWorld);

      // Skip degenerate or NaN triangles
      if (
        !Number.isFinite(_vA.x) ||
        !Number.isFinite(_vB.x) ||
        !Number.isFinite(_vC.x)
      ) {
        continue;
      }

      // Compute area check to avoid degenerate zero-area triangles
      const abx = _vB.x - _vA.x;
      const aby = _vB.y - _vA.y;
      const abz = _vB.z - _vA.z;
      const acx = _vC.x - _vA.x;
      const acy = _vC.y - _vA.y;
      const acz = _vC.z - _vA.z;
      const cx = aby * acz - abz * acy;
      const cy = abz * acx - abx * acz;
      const cz = abx * acy - aby * acx;
      if (cx * cx + cy * cy + cz * cz < 1e-10) {
        continue;
      }

      out[writeIdx++] = _vA.x;
      out[writeIdx++] = _vA.y;
      out[writeIdx++] = _vA.z;

      if (flipped) {
        out[writeIdx++] = _vC.x;
        out[writeIdx++] = _vC.y;
        out[writeIdx++] = _vC.z;
        out[writeIdx++] = _vB.x;
        out[writeIdx++] = _vB.y;
        out[writeIdx++] = _vB.z;
      } else {
        out[writeIdx++] = _vB.x;
        out[writeIdx++] = _vB.y;
        out[writeIdx++] = _vB.z;
        out[writeIdx++] = _vC.x;
        out[writeIdx++] = _vC.y;
        out[writeIdx++] = _vC.z;
      }
    }

    if (writeIdx > 0) {
      const slice = writeIdx === out.length ? out : out.subarray(0, writeIdx);
      this.positionChunks.push(slice);
      this.totalFloats += slice.length;
      this.meshNames.push(mesh.name || 'COL_unnamed');
    }
  }

  /**
   * Add a fallback flat ground deck ONLY if ground_plaza.glb didn't load.
   */
  addFallbackGround() {
    const planeGeo = new THREE.PlaneGeometry(240, 240, 4, 4);
    planeGeo.rotateX(-Math.PI / 2);
    const dummyMesh = new THREE.Mesh(planeGeo);
    dummyMesh.name = 'COL_FallbackGround';
    dummyMesh.updateMatrixWorld(true);
    this.addMesh(dummyMesh);
    planeGeo.dispose();
  }

  /**
   * Compile all registered COL_ geometry chunks into a single unified MeshBVH.
   */
  rebuild() {
    if (this.geometry) {
      this.geometry.dispose();
      this.geometry = null;
      this.bvh = null;
    }

    if (this.totalFloats === 0) {
      this.triangleCount = 0;
      return;
    }

    const merged = new Float32Array(this.totalFloats);
    let offset = 0;
    for (let i = 0; i < this.positionChunks.length; i++) {
      merged.set(this.positionChunks[i], offset);
      offset += this.positionChunks[i].length;
    }

    const geom = new THREE.BufferGeometry();
    geom.setAttribute('position', new THREE.BufferAttribute(merged, 3));
    geom.computeBoundingBox();
    geom.computeBoundingSphere();

    this.geometry = geom;
    this.bvh = new MeshBVH(geom, { maxLeafTris: 10 });
    this.triangleCount = Math.floor(this.totalFloats / 9);
  }

  /**
   * Raycast against the unified BVH in world space.
   * Returns { point: Vector3, normal: Vector3, distance: number } or null.
   */
  raycast(origin, direction, maxDistance = 10, near = 0) {
    if (!this.bvh) return null;

    _ray.origin.copy(origin);
    _ray.direction.copy(direction).normalize();

    const hit = this.bvh.raycastFirst(_ray, THREE.DoubleSide, near, maxDistance);
    if (!hit) return null;

    const normal = hit.face ? hit.face.normal.clone() : new THREE.Vector3(0, 1, 0);
    // Ensure normal faces back toward ray origin (important for double-sided ramps/decks)
    if (normal.dot(_ray.direction) > 0) {
      normal.negate();
    }
    normal.normalize();

    return {
      point: hit.point.clone(),
      normal,
      distance: hit.distance,
      faceIndex: hit.faceIndex,
    };
  }

  /**
   * Multi-point skateboard ground probe aligned with the skater's local frame.
   * Smoothly averages surface normal across nose/tail/left/right wheel contacts
   * so quarterpipes, bowls, stairs, and banked highways feel silky smooth!
   */
  sampleSkateSurface(position, surfaceUp, forward, right, probeStart = 0.75, probeLen = 1.65) {
    if (!this.bvh) {
      // Pure mathematical fallback floor at Y=0
      if (position.y <= probeLen - probeStart) {
        return {
          hit: true,
          point: new THREE.Vector3(position.x, 0, position.z),
          normal: new THREE.Vector3(0, 1, 0),
          distance: position.y + probeStart,
        };
      }
      return null;
    }

    _probeDir.copy(surfaceUp).negate().normalize();

    let centerHit = null;
    const avgNormal = new THREE.Vector3();
    let normalWeightSum = 0;

    for (let i = 0; i < _sampleOffsets.length; i++) {
      const [ox, oz] = _sampleOffsets[i];
      _probeOrigin
        .copy(position)
        .addScaledVector(surfaceUp, probeStart)
        .addScaledVector(right, ox)
        .addScaledVector(forward, oz);

      const h = this.raycast(_probeOrigin, _probeDir, probeLen, 0.01);
      if (h) {
        // Ignore nearly upside-down ceiling hits
        if (h.normal.dot(surfaceUp) > 0.25 || h.normal.y > 0.22) {
          const w = i === 0 ? 2.2 : 1.0;
          avgNormal.addScaledVector(h.normal, w);
          normalWeightSum += w;
          if (i === 0) {
            centerHit = h;
          } else if (!centerHit || h.distance < centerHit.distance) {
            // Keep backup hit if center ray slipped through a tiny crack
            if (!centerHit) centerHit = h;
          }
        }
      }
    }

    // Fallback straight-down world-Y cast when transitioning sharply onto steep bowls/ground
    if (!centerHit) {
      _probeOrigin.set(position.x, position.y + probeStart, position.z);
      _probeDir.set(0, -1, 0);
      const downHit = this.raycast(_probeOrigin, _probeDir, probeLen, 0.01);
      if (downHit && downHit.normal.y > 0.2) {
        return {
          hit: true,
          point: downHit.point,
          normal: downHit.normal,
          distance: downHit.distance,
        };
      }
      return null;
    }

    if (normalWeightSum > 0) {
      avgNormal.divideScalar(normalWeightSum).normalize();
    } else {
      avgNormal.copy(centerHit.normal);
    }

    return {
      hit: true,
      point: centerHit.point,
      normal: avgNormal,
      distance: centerHit.distance,
    };
  }

  /**
   * Push a sphere collider cleanly out of walls, pillars, and solid obstacles.
   * Returns { hit: boolean, push: Vector3, wallNormal: Vector3 }
   */
  resolveSphere(center, radius, ignoreWalkableFloor = true) {
    const totalPush = new THREE.Vector3();
    const wallNormal = new THREE.Vector3();
    let hitCount = 0;

    if (!this.bvh) {
      return { hit: false, push: totalPush, wallNormal };
    }

    const sphere = new THREE.Sphere(center.clone(), radius);
    const box = new THREE.Box3();
    sphere.getBoundingBox(box);

    this.bvh.shapecast({
      intersectsBounds: (nodeBox) => nodeBox.intersectsBox(box),
      intersectsTriangle: (tri) => {
        tri.closestPointToPoint(sphere.center, _tmpClosest);
        _tmpDelta.subVectors(sphere.center, _tmpClosest);
        const distSq = _tmpDelta.lengthSq();
        if (distSq < radius * radius && distSq > 1e-10) {
          const dist = Math.sqrt(distSq);
          _tmpNormal.copy(_tmpDelta).divideScalar(dist);

          // Skip gentle floors when doing horizontal body pushout (ground ray handles those)
          if (ignoreWalkableFloor && _tmpNormal.y > 0.62) {
            return;
          }

          const penetration = radius - dist;
          sphere.center.addScaledVector(_tmpNormal, penetration);
          totalPush.addScaledVector(_tmpNormal, penetration);
          wallNormal.add(_tmpNormal);
          hitCount++;
        }
      },
    });

    if (hitCount > 0) {
      wallNormal.normalize();
    }

    return {
      hit: hitCount > 0,
      push: totalPush,
      wallNormal,
    };
  }
}
