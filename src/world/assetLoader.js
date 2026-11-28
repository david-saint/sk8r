import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import {
  ENVIRONMENT_ASSETS,
  COLLECTIBLES_ASSET,
  CHARACTER_CONFIGS,
} from './worldData.js';

function getPrefixMatch(obj, prefix) {
  let cur = obj;
  while (cur) {
    if (cur.name && cur.name.startsWith(prefix)) return cur.name;
    cur = cur.parent;
  }
  return null;
}

/**
 * Stylized procedural fallback skater rig with exact @blender-hero node names
 * so the game remains 100% playable and animated even if GLBs are still exporting.
 */
export function createFallbackSkater(characterId = 'volt') {
  const isAero = characterId === 'aero';
  const primaryColor = isAero ? 0xf5a425 : 0x2346e8;
  const secondaryColor = isAero ? 0xfffaf0 : 0xf2c496;
  const accentColor = isAero ? 0x38f2ff : 0xf4be37;

  const furMat = new THREE.MeshStandardMaterial({ color: primaryColor, roughness: 0.45, metalness: 0.05 });
  const skinMat = new THREE.MeshStandardMaterial({ color: secondaryColor, roughness: 0.55 });
  const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf5f7fa, roughness: 0.35 });
  const shoeMat = new THREE.MeshStandardMaterial({ color: 0xe3222d, roughness: 0.3, metalness: 0.1 });
  const accentMat = new THREE.MeshStandardMaterial({
    color: accentColor,
    roughness: 0.25,
    metalness: 0.75,
    emissive: new THREE.Color(accentColor),
    emissiveIntensity: 0.5,
  });

  const root = new THREE.Group();
  root.name = 'Root';

  const hips = new THREE.Group();
  hips.name = 'Hips';
  hips.position.set(0, 0.56, 0);
  root.add(hips);

  const torso = new THREE.Group();
  torso.name = 'Torso';
  torso.position.set(0, 0.06, 0);
  hips.add(torso);

  const torsoMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.14, 0.22, 8, 14), furMat);
  torsoMesh.position.y = 0.2;
  torsoMesh.castShadow = true;
  torso.add(torsoMesh);

  const belly = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 10), skinMat);
  belly.scale.set(0.95, 1.35, 0.65);
  belly.position.set(0, 0.19, -0.09);
  torso.add(belly);

  const head = new THREE.Group();
  head.name = 'Head';
  head.position.set(0, 0.44, 0);
  torso.add(head);

  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.23, 16, 14), furMat);
  skull.position.y = 0.2;
  skull.castShadow = true;
  head.add(skull);

  const muzzle = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 10), skinMat);
  muzzle.scale.set(1.1, 0.75, 0.9);
  muzzle.position.set(0, 0.13, -0.17);
  head.add(muzzle);

  // Ears
  const earGeo = new THREE.ConeGeometry(0.08, 0.2, 6);
  const earL = new THREE.Mesh(earGeo, furMat);
  earL.position.set(-0.14, 0.41, -0.02);
  earL.rotation.z = 0.28;
  const earR = new THREE.Mesh(earGeo, furMat);
  earR.position.set(0.14, 0.41, -0.02);
  earR.rotation.z = -0.28;
  head.add(earL, earR);

  // Quills for Volt
  if (!isAero) {
    const quills = new THREE.Group();
    quills.name = 'Quills';
    quills.position.set(0, 0.2, 0.1);
    head.add(quills);

    const quillGeo = new THREE.ConeGeometry(0.085, 0.42, 8);
    quillGeo.rotateX(Math.PI * 0.5);
    const configs = [
      [0, 0.12, 0.18, 0.35, 0],
      [0, 0.0, 0.2, 0.08, 0],
      [-0.12, 0.04, 0.16, 0.12, -0.3],
      [0.12, 0.04, 0.16, 0.12, 0.3],
    ];
    for (const [x, y, z, rx, ry] of configs) {
      const q = new THREE.Mesh(quillGeo, furMat);
      q.position.set(x, y, z);
      q.rotation.set(rx, ry, 0);
      q.castShadow = true;
      quills.add(q);
    }
  }

  // Arms
  const makeArm = (side) => {
    const arm = new THREE.Group();
    arm.name = side < 0 ? 'ArmL' : 'ArmR';
    arm.position.set(side * 0.18, 0.34, 0);
    const limb = new THREE.Mesh(new THREE.CapsuleGeometry(0.042, 0.26, 6, 8), isAero ? furMat : skinMat);
    limb.position.y = -0.15;
    limb.castShadow = true;
    const glove = new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 8), whiteMat);
    glove.position.y = -0.32;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.018, 8, 16), accentMat);
    ring.rotation.x = Math.PI / 2;
    ring.position.y = -0.25;
    arm.add(limb, glove, ring);
    return arm;
  };
  torso.add(makeArm(-1), makeArm(1));

  // Legs + Speed Sneakers
  const makeLeg = (side) => {
    const leg = new THREE.Group();
    leg.name = side < 0 ? 'LegL' : 'LegR';
    leg.position.set(side * 0.095, -0.02, 0);
    const shin = new THREE.Mesh(new THREE.CapsuleGeometry(0.048, 0.3, 6, 8), furMat);
    shin.position.y = -0.2;
    shin.castShadow = true;
    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.072, 0.08, 10), whiteMat);
    cuff.position.y = -0.38;
    const shoe = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.12, 0.29), shoeMat);
    shoe.position.set(0, -0.48, -0.04);
    shoe.castShadow = true;
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.146, 0.05, 0.08), whiteMat);
    stripe.position.set(0, -0.47, -0.05);
    leg.add(shin, cuff, shoe, stripe);
    return leg;
  };
  hips.add(makeLeg(-1), makeLeg(1));

  // Twin tails for Aero
  if (isAero) {
    const makeTail = (side) => {
      const tail = new THREE.Group();
      tail.name = side < 0 ? 'TailL' : 'TailR';
      tail.position.set(side * 0.09, 0.02, 0.14);
      const base = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.52, 10), furMat);
      base.rotation.x = Math.PI * 0.55;
      base.position.set(side * 0.06, -0.03, 0.24);
      base.castShadow = true;
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.22, 10), whiteMat);
      tip.rotation.x = Math.PI * 0.55;
      tip.position.set(side * 0.08, -0.05, 0.45);
      tail.add(base, tip);
      return tail;
    };
    hips.add(makeTail(-1), makeTail(1));
  }

  return root;
}

export function createFallbackSkateboard(characterId = 'volt') {
  const isAero = characterId === 'aero';
  const accentHex = isAero ? 0xffb838 : 0x38f2ff;
  const deckHex = isAero ? 0xf2eee5 : 0x1e2b6b;

  const boardRoot = new THREE.Group();
  boardRoot.name = 'BoardRoot';

  const deckMat = new THREE.MeshStandardMaterial({
    color: deckHex,
    roughness: 0.35,
    metalness: 0.35,
  });
  const glowMat = new THREE.MeshStandardMaterial({
    color: accentHex,
    emissive: new THREE.Color(accentHex),
    emissiveIntensity: 1.4,
    roughness: 0.2,
  });
  const truckMat = new THREE.MeshStandardMaterial({
    color: isAero ? 0xd4a259 : 0xc0c8d8,
    metalness: 0.85,
    roughness: 0.22,
  });

  const deck = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.035, 1.04), deckMat);
  deck.name = 'Deck';
  deck.position.y = 0.125;
  deck.castShadow = true;
  boardRoot.add(deck);

  const railL = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.025, 0.84), glowMat);
  railL.position.set(-0.145, 0.115, 0);
  const railR = railL.clone();
  railR.position.x = 0.145;
  boardRoot.add(railL, railR);

  const truckGeo = new THREE.BoxGeometry(0.24, 0.05, 0.07);
  const truckF = new THREE.Mesh(truckGeo, truckMat);
  truckF.name = 'TruckF';
  truckF.position.set(0, 0.075, -0.32);
  const truckR = new THREE.Mesh(truckGeo, truckMat);
  truckR.name = 'TruckR';
  truckR.position.set(0, 0.075, 0.32);
  boardRoot.add(truckF, truckR);

  const wheelGeo = new THREE.CylinderGeometry(0.048, 0.048, 0.045, 14);
  wheelGeo.rotateZ(Math.PI / 2);
  const wheelMat = new THREE.MeshStandardMaterial({
    color: 0x1d222e,
    emissive: new THREE.Color(accentHex),
    emissiveIntensity: 0.65,
    roughness: 0.4,
  });

  const wheelDefs = [
    ['WheelFL', -0.14, 0.048, -0.32],
    ['WheelFR', 0.14, 0.048, -0.32],
    ['WheelRL', -0.14, 0.048, 0.32],
    ['WheelRR', 0.14, 0.048, 0.32],
  ];

  for (const [name, x, y, z] of wheelDefs) {
    const w = new THREE.Mesh(wheelGeo, wheelMat);
    w.name = name;
    w.position.set(x, y, z);
    boardRoot.add(w);
  }

  return boardRoot;
}

export class WorldAssetLoader {
  constructor(scene, colliderWorld, fxSystem, collectiblesSystem) {
    this.scene = scene;
    this.colliderWorld = colliderWorld;
    this.fxSystem = fxSystem;
    this.collectiblesSystem = collectiblesSystem;
    this.loader = new GLTFLoader();

    this.environmentGroup = new THREE.Group();
    this.environmentGroup.name = 'EnvironmentGLBs';
    this.scene.add(this.environmentGroup);

    this.loadedAssets = new Map();
    this.failedAssets = [];
  }

  _loadGlb(url) {
    const base = import.meta.env.BASE_URL || './';
    const normalizedBase = base.endsWith('/') ? base : `${base}/`;
    const resolvedUrl = `${normalizedBase}${url.replace(/^\.?\/+/, '')}`;
    return new Promise((resolve, reject) => {
      this.loader.load(
        resolvedUrl,
        (gltf) => resolve(gltf),
        undefined,
        (err) => reject(err)
      );
    });
  }

  async loadAll(onProgress) {
    const charEntries = [
      { key: 'volt_skater', url: CHARACTER_CONFIGS.volt.skaterGlb, kind: 'character', charId: 'volt', part: 'skater' },
      { key: 'skateboard_volt', url: CHARACTER_CONFIGS.volt.boardGlb, kind: 'character', charId: 'volt', part: 'board' },
      { key: 'aero_skater', url: CHARACTER_CONFIGS.aero.skaterGlb, kind: 'character', charId: 'aero', part: 'skater' },
      { key: 'skateboard_aero', url: CHARACTER_CONFIGS.aero.boardGlb, kind: 'character', charId: 'aero', part: 'board' },
    ];

    const totalCount = ENVIRONMENT_ASSETS.length + 1 + charEntries.length;
    let completed = 0;

    const bump = (label) => {
      completed++;
      if (onProgress) {
        onProgress(completed / totalCount, label, completed, totalCount);
      }
    };

    const characterResults = {
      volt: { skater: null, board: null, usedFallback: false },
      aero: { skater: null, board: null, usedFallback: false },
    };

    // Load environment GLBs in parallel
    const envPromises = ENVIRONMENT_ASSETS.map(async (entry) => {
      try {
        const gltf = await this._loadGlb(entry.url);
        const root = gltf.scene;
        root.name = `Env_${entry.key}`;
        root.updateMatrixWorld(true);

        root.traverse((obj) => {
          if (!obj.isMesh) return;

          const colOnlyName = getPrefixMatch(obj, 'COL_ONLY_');
          const colName = getPrefixMatch(obj, 'COL_');
          const fxName = getPrefixMatch(obj, 'FX_');

          if (colOnlyName) {
            obj.visible = false;
            obj.castShadow = false;
            obj.receiveShadow = false;
            this.colliderWorld.addMesh(obj);
            return;
          }

          if (colName) {
            this.colliderWorld.addMesh(obj);
          }

          if (fxName) {
            obj.castShadow = false;
            obj.receiveShadow = false;
          } else if (entry.shadow) {
            obj.castShadow = true;
            obj.receiveShadow = true;
          } else {
            obj.castShadow = false;
            obj.receiveShadow = false;
          }
        });

        this.environmentGroup.add(root);
        this.loadedAssets.set(entry.key, root);

        if (entry.key === 'ground_plaza') {
          this.colliderWorld.hasGroundPlaza = true;
        }

        if (this.fxSystem && typeof this.fxSystem.enhanceLoadedScene === 'function') {
          try {
            this.fxSystem.enhanceLoadedScene(root);
          } catch (fxErr) {
            console.warn(`[AssetLoader] fx.enhanceLoadedScene failed on ${entry.key}:`, fxErr);
          }
        }
      } catch (err) {
        console.warn(`[AssetLoader] Optional environment GLB not available yet (${entry.url}):`, err?.message || err);
        this.failedAssets.push(entry.url);
      } finally {
        bump(entry.key.replace(/_/g, ' ').toUpperCase());
      }
    });

    // Load collectibles GLB
    const colPromise = (async () => {
      try {
        const gltf = await this._loadGlb(COLLECTIBLES_ASSET);
        this.loadedAssets.set('collectibles', gltf.scene);
        if (this.collectiblesSystem) {
          this.collectiblesSystem.applyGlbTemplates(gltf.scene);
        }
      } catch (err) {
        console.warn(`[AssetLoader] Collectibles GLB fallback active (${COLLECTIBLES_ASSET}):`, err?.message || err);
        this.failedAssets.push(COLLECTIBLES_ASSET);
      } finally {
        bump('COLLECTIBLES');
      }
    })();

    // Load character & skateboard GLBs
    const charPromises = charEntries.map(async (entry) => {
      try {
        const gltf = await this._loadGlb(entry.url);
        const root = gltf.scene;
        root.traverse((obj) => {
          if (obj.isMesh) {
            obj.castShadow = true;
            obj.receiveShadow = true;
          }
        });
        characterResults[entry.charId][entry.part] = root;
        this.loadedAssets.set(entry.key, root);
      } catch (err) {
        console.warn(`[AssetLoader] Character GLB fallback active (${entry.url}):`, err?.message || err);
        this.failedAssets.push(entry.url);
        characterResults[entry.charId].usedFallback = true;
      } finally {
        bump(entry.key.replace(/_/g, ' ').toUpperCase());
      }
    });

    await Promise.all([...envPromises, colPromise, ...charPromises]);

    // Ensure fallback characters/boards if any failed to load
    for (const charId of ['volt', 'aero']) {
      if (!characterResults[charId].skater) {
        characterResults[charId].skater = createFallbackSkater(charId);
      }
      if (!characterResults[charId].board) {
        characterResults[charId].board = createFallbackSkateboard(charId);
      }
    }

    // Ensure fallback ground deck ONLY if ground_plaza.glb didn't load
    if (!this.colliderWorld.hasGroundPlaza) {
      console.warn('[AssetLoader] ground_plaza.glb missing — activating fallback flat ground collider.');
      this.colliderWorld.addFallbackGround();
      this._addVisualFallbackGround();
    }

    // Compile unified MeshBVH spatial collider
    this.colliderWorld.rebuild();

    return {
      characters: characterResults,
      loadedCount: this.loadedAssets.size,
      failedAssets: this.failedAssets,
      colliderTriangles: this.colliderWorld.triangleCount,
    };
  }

  _addVisualFallbackGround() {
    const geo = new THREE.PlaneGeometry(240, 240, 24, 24);
    geo.rotateX(-Math.PI / 2);
    const mat = new THREE.MeshStandardMaterial({
      color: 0x2c343d,
      roughness: 0.78,
      metalness: 0.12,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.name = 'FallbackVisualGround';
    this.environmentGroup.add(mesh);

    const grid = new THREE.GridHelper(240, 48, 0xb44cff, 0x3b4856);
    grid.position.y = 0.02;
    this.environmentGroup.add(grid);
  }
}
