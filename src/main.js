import './ui/styles.css';
import * as THREE from 'three';
import { ColliderWorld } from './physics/colliderWorld.js';
import { RailSystem } from './world/railsData.js';
import { WarpPadSystem } from './world/warpPads.js';
import { CollectibleSystem } from './world/collectibles.js';
import { WorldAssetLoader } from './world/assetLoader.js';
import { SkaterController } from './player/skaterController.js';
import { GameHUD } from './ui/hud.js';
import { LANDMARKS, SPAWN_POINT } from './world/worldData.js';

// Optional sibling-worker modules resolved cleanly at build & dev time without breaking parallel dev
const fxModules = import.meta.glob('./fx/incursionFX.js');
const audioModules = import.meta.glob('./audio/soundEngine.js');

/**
 * Fallback lighting/atmosphere environment if @fx-env module is still being authored.
 */
function createFallbackEnvironment(scene, renderer) {
  scene.background = new THREE.Color(0x1f2e3a);
  scene.fog = new THREE.FogExp2(0x2d3a46, 0.0028);

  const hemi = new THREE.HemisphereLight(0xffdba8, 0x243b45, 1.15);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xffd294, 2.2);
  sun.position.set(90, 110, 60);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.near = 10;
  sun.shadow.camera.far = 320;
  const d = 115;
  sun.shadow.camera.left = -d;
  sun.shadow.camera.right = d;
  sun.shadow.camera.top = d;
  sun.shadow.camera.bottom = -d;
  sun.shadow.bias = -0.0005;
  scene.add(sun);

  const rim = new THREE.DirectionalLight(0x56d0c8, 1.1);
  rim.position.set(-90, 75, -50);
  scene.add(rim);

  return {
    enhanceLoadedScene: () => {},
    emitSparks: () => {},
    emitBamfBurst: () => {},
    updateBoostTrail: () => {},
    update: () => {},
    render: (cam) => renderer.render(scene, cam),
    setBloomEnabled: () => {},
    resize: () => {},
  };
}

function createFallbackSoundEngine() {
  let muted = false;
  return {
    unlock: () => {},
    updateRolling: () => {},
    playOllie: () => {},
    playLand: () => {},
    updateGrind: () => {},
    playTrick: () => {},
    playBoost: () => {},
    playRingPickup: () => {},
    playWarp: () => {},
    playStomp: () => {},
    toggleMute: () => {
      muted = !muted;
      return muted;
    },
  };
}

async function initOptionalModules(scene, renderer) {
  let fx = null;
  let sound = null;

  const fxLoader = fxModules['./fx/incursionFX.js'];
  if (fxLoader) {
    try {
      const mod = await fxLoader();
      if (typeof mod.createIncursionEnvironment === 'function') {
        fx = mod.createIncursionEnvironment(scene, renderer);
      }
    } catch (err) {
      console.warn('[Main] Failed to initialize incursionFX, using fallback:', err);
    }
  }
  if (!fx) {
    fx = createFallbackEnvironment(scene, renderer);
  }

  const audioLoader = audioModules['./audio/soundEngine.js'];
  if (audioLoader) {
    try {
      const mod = await audioLoader();
      if (typeof mod.createSoundEngine === 'function') {
        sound = mod.createSoundEngine();
      }
    } catch (err) {
      console.warn('[Main] Failed to initialize soundEngine, using fallback:', err);
    }
  }
  if (!sound) {
    sound = createFallbackSoundEngine();
  }

  return { fx, sound };
}

async function boot() {
  const canvas = document.getElementById('game-canvas');
  const hudRoot = document.getElementById('hud-root');

  // 1. Core Three.js Scene, Camera & Renderer
  const scene = new THREE.Scene();

  const camera = new THREE.PerspectiveCamera(
    64,
    window.innerWidth / window.innerHeight,
    0.15,
    1100
  );

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  // 2. FX & Sound Systems (@fx-env integration with safe fallback)
  const { fx, sound } = await initOptionalModules(scene, renderer);

  // 3. World Gameplay Systems
  const colliderWorld = new ColliderWorld();
  const railSystem = new RailSystem(scene);
  const warpPadSystem = new WarpPadSystem(scene);
  const collectiblesSystem = new CollectibleSystem(scene);

  // 4. HUD
  let controller = null;
  const hud = new GameHUD(hudRoot, {
    onLandmarkClick: (key) => {
      const lm = LANDMARKS.find((l) => l.key === key);
      if (lm && controller) {
        controller.manualCameraOverride = null;
        controller.teleport(lm.position[0], lm.position[1], lm.position[2], lm.yaw);
        fx.emitBamfBurst?.(controller.physics.position, 0xb44cff);
        sound.playWarp?.();
        hud.showZoneToast(lm.zoneTitle, `TELEPORT // ${lm.name.toUpperCase()}`, '#38f2ff');
      }
    },
    onMuteClick: () => {
      const muted = sound.toggleMute?.();
      hud.setMuted(!!muted);
    },
  });

  // 5. Skater Controller
  controller = new SkaterController(
    scene,
    camera,
    colliderWorld,
    railSystem,
    fx,
    sound,
    hud
  );

  // 6. Debug / QA API for deterministic screenshots & automated testing
  let appReady = false;
  let loadSummary = { loadedCount: 0, failedAssets: [], colliderTriangles: 0 };

  window.__SK8R_DEBUG__ = {
    get ready() {
      return appReady;
    },
    teleport(x, y, z, yaw = 0, exitSpeed = 0) {
      controller.manualCameraOverride = null;
      controller.photoMode = false;
      controller.teleport(x, y, z, yaw, exitSpeed);
      return this.getState();
    },
    teleportLandmark(indexOrId) {
      const lm = LANDMARKS.find(
        (l) => l.id === String(indexOrId) || l.key === String(indexOrId)
      );
      if (!lm) return false;
      controller.manualCameraOverride = null;
      controller.teleport(lm.position[0], lm.position[1], lm.position[2], lm.yaw);
      return true;
    },
    setCamera(pos, target) {
      controller.setCameraOverride(pos, target);
    },
    setCharacter(name) {
      controller.setCharacter(name, false);
    },
    setPhotoMode(enabled) {
      controller.photoMode = !!enabled;
      if (enabled) controller.manualCameraOverride = null;
    },
    setHudVisible(visible) {
      hud.setVisible(!!visible);
    },
    dismissSplash() {
      hud.dismissSplash();
    },
    triggerTrick(kind = 'flip') {
      return kind === 'grab'
        ? controller.physics.triggerGrabTrick()
        : controller.physics.triggerFlipTrick();
    },
    startGrind() {
      return controller.physics.forceStartNearestGrind(18);
    },
    setBloomEnabled(enabled) {
      fx.setBloomEnabled?.(!!enabled);
    },
    getState() {
      const st = controller.getPlayerState();
      return {
        ready: appReady,
        position: [
          Number(st.position.x.toFixed(3)),
          Number(st.position.y.toFixed(3)),
          Number(st.position.z.toFixed(3)),
        ],
        velocity: [
          Number(st.velocity.x.toFixed(3)),
          Number(st.velocity.y.toFixed(3)),
          Number(st.velocity.z.toFixed(3)),
        ],
        speed: Number(st.speed.toFixed(3)),
        yaw: Number(st.yaw.toFixed(3)),
        grounded: st.grounded,
        grinding: st.grinding,
        boosting: st.boosting,
        gliding: st.gliding,
        character: st.character,
        zone: st.zone,
        zoneTitle: st.zoneTitle,
        score: st.score,
        combo: st.combo,
        comboPoints: st.comboPoints,
        boostEnergy: Number(st.boostEnergy.toFixed(1)),
        ringsCollected: collectiblesSystem.ringsCollected,
        totalRings: collectiblesSystem.totalRings,
        shardsCollected: collectiblesSystem.shardsCollected,
        totalShards: collectiblesSystem.totalShards,
        loadedAssets: loadSummary.loadedCount,
        failedAssets: loadSummary.failedAssets,
        colliderTriangles: loadSummary.colliderTriangles,
        railCount: railSystem.rails.length,
        warpPadCount: warpPadSystem.pads.length,
      };
    },
  };

  // 7. Handle Resize cleanly
  window.addEventListener('resize', () => {
    const w = window.innerWidth;
    const h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    fx.resize?.(w, h);
  });

  // 8. Start Live Render Loop immediately (so world animates behind loading splash!)
  const clock = new THREE.Clock();
  let elapsed = 0;

  function animate() {
    requestAnimationFrame(animate);
    const dt = Math.min(clock.getDelta(), 0.05);
    elapsed += dt;

    railSystem.update(elapsed);

    const playerState = controller.update(dt, elapsed, appReady);

    // Update Rift Warp Pads
    warpPadSystem.update(dt, elapsed, playerState.position, (def, originPos, destPos) => {
      sound.playWarp?.();
      fx.emitBamfBurst?.(originPos, def.color);

      if (def.type === 'launch') {
        const [lx, ly, lz] = def.launchVelocity;
        controller.physics.launchVelocity(
          controller.physics.velocity.x * 0.65 + lx,
          ly,
          controller.physics.velocity.z * 0.65 + lz
        );
        controller.physics.addComboTrick(def.label, 400, 'warp');
        hud.showToast(def.label, '#d066ff');
      } else if (destPos) {
        controller.teleport(destPos.x, destPos.y, destPos.z, def.destYaw ?? 0, def.exitSpeed ?? 16);
        fx.emitBamfBurst?.(destPos, 0x38f2ff);
        controller.physics.addComboTrick(`RIFT WARP // ${def.label}`, 350, 'warp');
        hud.showToast(`RIFT WARP -> ${def.label}`, '#d066ff');
      }
    });

    // Update Floating Rings & Rift Shards
    collectiblesSystem.update(dt, elapsed, playerState.position, (type, pos, pitchStep) => {
      if (type === 'ring') {
        controller.physics.score += 100 * Math.max(1, controller.physics.comboMultiplier);
        controller.physics.boostEnergy = Math.min(100, controller.physics.boostEnergy + 12);
        sound.playRingPickup?.(pitchStep);
        fx.emitSparks?.(pos, new THREE.Vector3(0, 3, 0), 0xffcf40, 12);
      } else {
        controller.physics.addComboTrick('DIMENSIONAL RIFT SHARD', 500, 'shard');
        controller.physics.boostEnergy = Math.min(100, controller.physics.boostEnergy + 35);
        sound.playRingPickup?.(12);
        sound.playWarp?.();
        fx.emitBamfBurst?.(pos, 0xb44cff);
        hud.showToast('RIFT SHARD CAPTURED! +500', '#d68cff');
      }
    });

    // Update HUD & FX Environment
    hud.update(playerState, collectiblesSystem);

    try {
      fx.update?.(dt, elapsed, playerState);
    } catch (fxErr) {
      console.warn('[Main] fx.update warning:', fxErr);
    }

    if (typeof fx.render === 'function') {
      fx.render(camera);
    } else {
      renderer.render(scene, camera);
    }
  }

  animate();

  // 9. Stream all Blender GLBs with graceful fallback & compile unified BVH collider
  const assetLoader = new WorldAssetLoader(
    scene,
    colliderWorld,
    fx,
    collectiblesSystem
  );

  const result = await assetLoader.loadAll((ratio, label) => {
    hud.setLoadingProgress(ratio, label);
  });

  loadSummary = {
    loadedCount: result.loadedCount,
    failedAssets: result.failedAssets,
    colliderTriangles: result.colliderTriangles,
  };

  controller.attachCharacters(result.characters);
  controller.teleport(...SPAWN_POINT.position, SPAWN_POINT.yaw, 0);

  appReady = true;
  hud.markLoaded();

  console.info(
    `[SK8R: INCURSION POINT] Ready! Loaded ${result.loadedCount} GLBs, ${result.colliderTriangles.toLocaleString()} collider tris, ${railSystem.rails.length} grind rails.`
  );
}

boot().catch((err) => {
  console.error('[SK8R: INCURSION POINT] Fatal boot error:', err);
});
