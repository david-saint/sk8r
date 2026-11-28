import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

import { createIncursionSky } from './skyShader.js';
import { createCelestialPortals } from './portals.js';
import { createEnergyShaderSystem } from './energyShaders.js';
import { createParticleSystem } from './particleSystem.js';

/**
 * Generates a lightweight dual-reality PMREM environment map once on startup
 * so metallic PBR surfaces (golden dome, champagne columns, armillary globe,
 * skateboard trucks, oxidized copper roofs) gleam richly instead of rendering dark.
 */
function buildIncursionEnvMap(renderer) {
  try {
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();

    const envScene = new THREE.Scene();

    // Dual-hemisphere dome matching West emerald/violet and East golden sunset
    const domeGeo = new THREE.SphereGeometry(20, 24, 16);
    const domeMat = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      vertexShader: /* glsl */ `
        varying vec3 vDir;
        void main() {
          vDir = normalize(position);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: /* glsl */ `
        varying vec3 vDir;
        void main() {
          float side = smoothstep(-0.25, 0.25, vDir.x);
          float up = smoothstep(-0.2, 0.65, vDir.y);

          vec3 westGround = vec3(0.13, 0.16, 0.22);
          vec3 westSky    = vec3(0.26, 0.36, 0.52);
          vec3 westTop    = vec3(0.28, 0.20, 0.44);
          vec3 westCol = mix(westGround, mix(westSky, westTop, smoothstep(0.3, 0.9, vDir.y)), up);

          vec3 eastGround = vec3(0.30, 0.21, 0.14);
          vec3 eastSky    = vec3(0.94, 0.62, 0.30);
          vec3 eastTop    = vec3(0.56, 0.32, 0.24);
          vec3 eastCol = mix(eastGround, mix(eastSky, eastTop, smoothstep(0.35, 0.9, vDir.y)), up);

          vec3 col = mix(westCol, eastCol, side);
          // Warm champagne-gold sun specular highlight from East-South key light
          float sun = pow(max(dot(vDir, normalize(vec3(0.65, 0.68, 0.34))), 0.0), 18.0);
          col += vec3(2.1, 1.62, 0.92) * sun;
          // Crisp sky-blue specular bounce from West-North rim light (neutralized green so gold stays warm!)
          float rim = pow(max(dot(vDir, normalize(vec3(-0.68, 0.56, -0.42))), 0.0), 12.0);
          col += vec3(0.42, 0.68, 0.98) * rim;

          gl_FragColor = vec4(col, 1.0);
        }
      `,
    });
    const dome = new THREE.Mesh(domeGeo, domeMat);
    envScene.add(dome);

    const envRT = pmrem.fromScene(envScene, 0.04);
    domeGeo.dispose();
    domeMat.dispose();
    pmrem.dispose();
    return envRT;
  } catch (err) {
    console.warn('[IncursionFX] Procedural PMREM environment skipped:', err);
    return null;
  }
}

export function createIncursionEnvironment(scene, renderer) {
  // Configure physically pleasing HDR filmic tone mapping & soft shadows
  if (renderer) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 0.94;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  }

  // Procedural dual-reality reflection environment for crisp metallics
  const envRT = renderer ? buildIncursionEnvMap(renderer) : null;
  if (envRT) {
    scene.environment = envRT.texture;
    if ('environmentIntensity' in scene) {
      scene.environmentIntensity = 0.65;
    }
  }

  // ---------------------------------------------------------------------------
  // 1. DUAL-ZONE ATMOSPHERIC FOG (luminous misty depth across West / Center / East)
  // ---------------------------------------------------------------------------
  const fogWest = new THREE.Color(0x3a6a70);   // Luminous misty jade-teal
  const fogCenter = new THREE.Color(0x58636e); // Balanced cosmic twilight haze
  const fogEast = new THREE.Color(0xa67c56);   // Warm apricot sunset haze
  const fogTarget = new THREE.Color().copy(fogCenter);
  const fog = new THREE.FogExp2(fogCenter.getHex(), 0.0024);
  scene.fog = fog;

  // ---------------------------------------------------------------------------
  // 2. DUAL-REALITY LIGHTING RIG (Lean for 60fps on Intel iGPU)
  // ---------------------------------------------------------------------------
  const lightGroup = new THREE.Group();
  lightGroup.name = 'FX_IncursionLights';

  // Warm golden sunset key light from East-South with crisp 2048x2048 shadows
  const keyLight = new THREE.DirectionalLight(0xffd294, 1.85);
  keyLight.position.set(90, 110, 60);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(2048, 2048);
  keyLight.shadow.camera.near = 12;
  keyLight.shadow.camera.far = 330;
  keyLight.shadow.camera.left = -125;
  keyLight.shadow.camera.right = 125;
  keyLight.shadow.camera.top = 125;
  keyLight.shadow.camera.bottom = -125;
  keyLight.shadow.bias = -0.0004;
  keyLight.shadow.normalBias = 0.06;
  lightGroup.add(keyLight);

  // Cool sky-cyan fill/rim light from West-North (clean highlights without green cast on gold!)
  const rimLight = new THREE.DirectionalLight(0x78b8dc, 0.72);
  rimLight.position.set(-90, 75, -50);
  lightGroup.add(rimLight);

  // Warm sunset sky / cool slate bounce hemisphere light
  const hemiLight = new THREE.HemisphereLight(0xf6d5a4, 0x2a3d4e, 0.68);
  lightGroup.add(hemiLight);

  // Smart landmark colored PointLights (6 lean lights, non-shadowing)
  const landmarkLights = [
    { name: 'Light_ManorViolet',    color: 0xb855ff, intensity: 38, distance: 50, pos: [-74, 15.0, -18], pulseAmp: 0.14, pulseFreq: 2.8 },
    { name: 'Light_RVRift',         color: 0xc45cff, intensity: 18, distance: 26, pos: [-16,  3.2,  28], pulseAmp: 0.18, pulseFreq: 3.6 },
    { name: 'Light_CitadelCore',    color: 0xffbe55, intensity: 85, distance: 80, pos: [  0, 38.0, -42], pulseAmp: 0.12, pulseFreq: 2.1 },
    { name: 'Light_ArmillaryGold',  color: 0xffbf60, intensity: 24, distance: 34, pos: [-45,  5.5, -28], pulseAmp: 0.08, pulseFreq: 1.7 },
    { name: 'Light_HoloCyan',       color: 0x3ceeff, intensity: 38, distance: 46, pos: [ 74,  6.8, -18], pulseAmp: 0.12, pulseFreq: 2.4 },
    { name: 'Light_BioPodsCyan',    color: 0x38e8ff, intensity: 24, distance: 36, pos: [ 44,  6.5,  24], pulseAmp: 0.10, pulseFreq: 1.9 },
  ];

  const animatedLights = [];
  for (const cfg of landmarkLights) {
    const pl = new THREE.PointLight(cfg.color, cfg.intensity, cfg.distance, 1.55);
    pl.name = cfg.name;
    pl.position.set(cfg.pos[0], cfg.pos[1], cfg.pos[2]);
    lightGroup.add(pl);
    animatedLights.push({
      light: pl,
      baseIntensity: cfg.intensity,
      pulseAmp: cfg.pulseAmp,
      pulseFreq: cfg.pulseFreq,
    });
  }

  scene.add(lightGroup);

  // ---------------------------------------------------------------------------
  // 3. SUB-SYSTEMS: DUAL SKY, CELESTIAL PORTALS, ENERGY SHADERS, GPU PARTICLES
  // ---------------------------------------------------------------------------
  const sky = createIncursionSky(scene);
  const portals = createCelestialPortals(scene);
  const energyShaders = createEnergyShaderSystem(scene);
  const particles = createParticleSystem(scene);

  // ---------------------------------------------------------------------------
  // 4. POST-PROCESSING PIPELINE (EffectComposer + UnrealBloomPass + OutputPass)
  // ---------------------------------------------------------------------------
  let composer = null;
  let renderPass = null;
  let bloomPass = null;
  let outputPass = null;
  let bloomEnabled = true;
  let composerFailed = false;
  let lastWidth = 0;
  let lastHeight = 0;
  const sizeScratch = new THREE.Vector2();

  function ensureComposer(camera) {
    if (!renderer || !camera || composerFailed) return false;

    renderer.getSize(sizeScratch);
    const w = Math.max(1, Math.floor(sizeScratch.x));
    const h = Math.max(1, Math.floor(sizeScratch.y));

    if (!composer) {
      try {
        composer = new EffectComposer(renderer);
        composer.setPixelRatio(Math.min(renderer.getPixelRatio(), 2));
        composer.setSize(w, h);

        renderPass = new RenderPass(scene, camera);
        composer.addPass(renderPass);

        // Carefully tuned high threshold (~0.96) & moderate strength (~0.38)
        // so HDR energy curtains, rifts, sky fissure & sparks bloom cleanly
        // without washing out sunlit alabaster architecture!
        bloomPass = new UnrealBloomPass(new THREE.Vector2(w, h), 0.38, 0.52, 0.96);
        bloomPass.enabled = bloomEnabled;
        composer.addPass(bloomPass);

        outputPass = new OutputPass();
        composer.addPass(outputPass);

        lastWidth = w;
        lastHeight = h;
      } catch (err) {
        console.warn('[IncursionFX] EffectComposer fallback to direct render:', err);
        composerFailed = true;
        composer = null;
        return false;
      }
    } else {
      if (renderPass.camera !== camera) {
        renderPass.camera = camera;
      }
      if (w !== lastWidth || h !== lastHeight) {
        resize(w, h);
      }
    }
    return true;
  }

  function resize(width, height) {
    const w = Math.max(1, Math.floor(width || 1));
    const h = Math.max(1, Math.floor(height || 1));
    lastWidth = w;
    lastHeight = h;

    if (renderer) {
      const pr = Math.min(renderer.getPixelRatio(), 2);
      particles.setPixelRatio(pr);
      if (composer) {
        composer.setPixelRatio(pr);
        composer.setSize(w, h);
      }
    }
    if (bloomPass) {
      bloomPass.resolution.set(w, h);
    }
  }

  function setBloomEnabled(enabled) {
    bloomEnabled = Boolean(enabled);
    if (bloomPass) {
      bloomPass.enabled = bloomEnabled;
    }
  }

  function updateZoneAtmosphere(dt, playerState) {
    let px = 0;
    let py = 0;
    let isHighway = false;

    if (playerState) {
      if (playerState.position) {
        px = playerState.position.x || 0;
        py = playerState.position.y || 0;
      }
      if (playerState.zone === 'highway' || py > 13) {
        isHighway = true;
      }
    }

    // Smoothly map X ∈ [-55, 55] -> West -> Center -> East fog tint
    if (px < 0) {
      const t = Math.min(1, Math.abs(px) / 55);
      fogTarget.copy(fogCenter).lerp(fogWest, t);
    } else {
      const t = Math.min(1, px / 55);
      fogTarget.copy(fogCenter).lerp(fogEast, t);
    }

    const lerpRate = Math.min(1, (dt || 0.016) * 2.5);
    fog.color.lerp(fogTarget, lerpRate);

    // Slightly clearer panoramic fog when high up on the Fractured Highway Ribbon
    const targetDensity = isHighway ? 0.00175 : 0.0024;
    fog.density += (targetDensity - fog.density) * lerpRate;
  }

  function update(dt, elapsed, playerState) {
    const safeDt = Math.min(Math.max(dt || 0.016, 0.001), 0.1);
    const t = elapsed || 0;

    sky.update(t);
    portals.update(safeDt, t);
    energyShaders.update(safeDt, t);
    particles.update(safeDt, t, playerState);
    updateZoneAtmosphere(safeDt, playerState);

    // Subtle organic breathing on landmark point lights
    for (let i = 0; i < animatedLights.length; i++) {
      const al = animatedLights[i];
      al.light.intensity = al.baseIntensity * (1.0 + Math.sin(t * al.pulseFreq + i * 1.7) * al.pulseAmp);
    }
  }

  function render(camera) {
    if (!renderer || !camera) return;
    if (ensureComposer(camera)) {
      composer.render();
    } else {
      renderer.render(scene, camera);
    }
  }

  function dispose() {
    sky.dispose();
    portals.dispose();
    energyShaders.dispose();
    particles.dispose();
    scene.remove(lightGroup);
    if (envRT) {
      if (scene.environment === envRT.texture) scene.environment = null;
      envRT.dispose();
    }
    if (composer) {
      composer.dispose();
      composer = null;
    }
  }

  return {
    enhanceLoadedScene: energyShaders.enhanceLoadedScene,
    emitSparks: particles.emitSparks,
    emitBamfBurst: particles.emitBamfBurst,
    updateBoostTrail: particles.updateBoostTrail,
    update,
    render,
    setBloomEnabled,
    resize,
    dispose,
  };
}
