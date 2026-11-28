import * as THREE from 'three';

const AMBIENT_VERT = /* glsl */ `
uniform float uTime;
uniform float uPixelRatio;

attribute vec3 aColor;
attribute float aSize;
attribute vec3 aMotion; // x = riseSpeed, y = phase, z = swayAmp

varying vec3 vColor;
varying float vAlpha;

void main() {
  vec3 pos = position;
  float rise = aMotion.x;
  float phase = aMotion.y;
  float sway = aMotion.z;

  // Wrap vertical ascending drift cleanly between Y = 0.5 and Y = 48.5
  float ySpan = 48.0;
  float yWrapped = mod(pos.y + uTime * rise, ySpan) + 0.5;
  pos.y = yWrapped;
  pos.x += sin(uTime * 0.65 + phase + yWrapped * 0.14) * sway;
  pos.z += cos(uTime * 0.55 + phase * 1.3 + yWrapped * 0.12) * sway;

  // Smooth fade in at bottom & out at top + gentle twinkle
  float edgeFade = smoothstep(0.5, 4.5, yWrapped) * smoothstep(48.5, 38.0, yWrapped);
  float twinkle = 0.65 + 0.35 * sin(uTime * 2.4 + phase * 5.0);

  vec4 mvPos = modelViewMatrix * vec4(pos, 1.0);
  float dist = max(-mvPos.z, 1.0);

  vColor = aColor;
  vAlpha = edgeFade * twinkle * smoothstep(185.0, 40.0, dist);

  gl_PointSize = clamp((aSize * 210.0 * uPixelRatio) / dist, 1.5, 22.0);
  gl_Position = projectionMatrix * mvPos;
}
`;

const AMBIENT_FRAG = /* glsl */ `
varying vec3 vColor;
varying float vAlpha;

void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float r2 = dot(p, p);
  if (r2 > 1.0) discard;

  float core = exp(-r2 * 4.5);
  float halo = (1.0 - r2) * 0.45;
  float intensity = core + halo;

  gl_FragColor = vec4(vColor * intensity, intensity * vAlpha);
}
`;

const DYNAMIC_VERT = /* glsl */ `
uniform float uPixelRatio;

attribute vec3 aColor;
attribute float aSize;
attribute float aAlpha;
attribute float aType;

varying vec3 vColor;
varying float vAlpha;
varying float vType;

void main() {
  vColor = aColor;
  vAlpha = aAlpha;
  vType = aType;

  if (aAlpha <= 0.004) {
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    gl_PointSize = 0.0;
    return;
  }

  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
  float dist = max(-mvPos.z, 0.8);
  gl_PointSize = clamp((aSize * 260.0 * uPixelRatio) / dist, 1.5, 68.0);
  gl_Position = projectionMatrix * mvPos;
}
`;

const DYNAMIC_FRAG = /* glsl */ `
varying vec3 vColor;
varying float vAlpha;
varying float vType;

void main() {
  if (vAlpha <= 0.004) discard;
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float r2 = dot(p, p);
  if (r2 > 1.0) discard;

  float shape = 0.0;
  if (vType < 0.5) {
    // Type 0: Sharp bright spark / boost streak
    float core = exp(-r2 * 7.5);
    float flare = exp(-abs(p.x) * 6.0) * exp(-abs(p.y) * 2.6) * 0.55;
    shape = core + flare;
  } else if (vType < 1.5) {
    // Type 1: Swirling Nightcrawler BAMF puff
    float r = sqrt(r2);
    float ring = smoothstep(1.0, 0.25, r) * (0.65 + 0.35 * sin(atan(p.y, p.x) * 3.0 + r * 4.0));
    shape = ring * 0.72;
  } else {
    // Type 2: Blazing 4-point star flash
    float crossX = exp(-abs(p.x) * 9.0) * exp(-abs(p.y) * 2.2);
    float crossY = exp(-abs(p.y) * 9.0) * exp(-abs(p.x) * 2.2);
    float center = exp(-r2 * 8.0);
    shape = clamp(center + (crossX + crossY) * 0.85, 0.0, 1.6);
  }

  gl_FragColor = vec4(vColor * shape, clamp(shape * vAlpha, 0.0, 1.0));
}
`;

const MAX_DYNAMIC = 1400;
const MAX_SHOCKWAVES = 6;

function createAmbientField(scene, disposables) {
  const goldCount = 340;
  const violetCount = 300;
  const total = goldCount + violetCount;

  const positions = new Float32Array(total * 3);
  const colors = new Float32Array(total * 3);
  const sizes = new Float32Array(total);
  const motions = new Float32Array(total * 3);

  let seed = 1337;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  // Golden Ascending Embers across East & Center Seam
  for (let i = 0; i < goldCount; i++) {
    const idx3 = i * 3;
    const isCitadelCluster = i < 120;
    if (isCitadelCluster) {
      positions[idx3] = (rand() - 0.5) * 42;
      positions[idx3 + 1] = rand() * 48;
      positions[idx3 + 2] = -44 + (rand() - 0.5) * 38;
    } else {
      positions[idx3] = -14 + rand() * 124;
      positions[idx3 + 1] = rand() * 48;
      positions[idx3 + 2] = (rand() - 0.5) * 185;
    }

    const hot = rand();
    // Bright HDR gold-amber embers
    colors[idx3] = 1.65 + hot * 0.65;
    colors[idx3 + 1] = 0.95 + hot * 0.65;
    colors[idx3 + 2] = 0.28 + hot * 0.35;

    sizes[i] = 0.22 + rand() * 0.34;
    motions[idx3] = 0.9 + rand() * 1.6;
    motions[idx3 + 1] = rand() * Math.PI * 2;
    motions[idx3 + 2] = 0.5 + rand() * 1.2;
  }

  // Violet Rift Motes & Emerald Wisps across West & Center Seam
  for (let i = 0; i < violetCount; i++) {
    const k = goldCount + i;
    const idx3 = k * 3;
    const isManorCluster = i < 100;
    if (isManorCluster) {
      positions[idx3] = -82 + (rand() - 0.5) * 52;
      positions[idx3 + 1] = rand() * 44;
      positions[idx3 + 2] = -18 + (rand() - 0.5) * 62;
    } else {
      positions[idx3] = -112 + rand() * 126;
      positions[idx3 + 1] = rand() * 44;
      positions[idx3 + 2] = (rand() - 0.5) * 185;
    }

    const isTeal = rand() > 0.68;
    if (isTeal) {
      colors[idx3] = 0.35;
      colors[idx3 + 1] = 1.48;
      colors[idx3 + 2] = 1.38;
    } else {
      colors[idx3] = 1.35 + rand() * 0.55;
      colors[idx3 + 1] = 0.35 + rand() * 0.25;
      colors[idx3 + 2] = 2.05 + rand() * 0.35;
    }

    sizes[k] = 0.24 + rand() * 0.38;
    motions[idx3] = 0.55 + rand() * 1.1;
    motions[idx3 + 1] = rand() * Math.PI * 2;
    motions[idx3 + 2] = 0.65 + rand() * 1.35;
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('aColor', new THREE.BufferAttribute(colors, 3));
  geo.setAttribute('aSize', new THREE.BufferAttribute(sizes, 1));
  geo.setAttribute('aMotion', new THREE.BufferAttribute(motions, 3));
  geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 24, 0), 220);

  const uniforms = {
    uTime: { value: 0 },
    uPixelRatio: { value: Math.min(typeof window !== 'undefined' ? window.devicePixelRatio || 1 : 1, 2) },
  };

  const mat = new THREE.ShaderMaterial({
    name: 'FX_AmbientEmbersMat',
    vertexShader: AMBIENT_VERT,
    fragmentShader: AMBIENT_FRAG,
    uniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });

  const points = new THREE.Points(geo, mat);
  points.name = 'FX_AmbientEmbers';
  points.frustumCulled = false;
  points.renderOrder = 7;
  scene.add(points);

  disposables.push(geo, mat);
  return { points, uniforms };
}

function createSpeedLinesOverlay() {
  if (typeof document === 'undefined') {
    return { setIntensity() {}, dispose() {} };
  }

  let el = document.getElementById('sk8r-boost-speedlines');
  if (!el) {
    el = document.createElement('div');
    el.id = 'sk8r-boost-speedlines';
    el.style.cssText = [
      'position:fixed',
      'inset:0',
      'pointer-events:none',
      'z-index:4',
      'opacity:0',
      'transition:opacity 0.14s ease-out',
      'background:repeating-conic-gradient(from 0deg at 50% 50%, rgba(120,245,255,0.22) 0deg 1.1deg, transparent 1.1deg 7.5deg)',
      'mask-image:radial-gradient(ellipse 62% 58% at 50% 50%, transparent 46%, black 92%)',
      '-webkit-mask-image:radial-gradient(ellipse 62% 58% at 50% 50%, transparent 46%, black 92%)',
      'mix-blend-mode:screen',
    ].join(';');
    document.body.appendChild(el);
  }

  let currentAlpha = 0;
  let rotAngle = 0;

  return {
    setIntensity(target, dt, colorHex) {
      const rate = target > currentAlpha ? 10.0 : 6.0;
      currentAlpha += (target - currentAlpha) * Math.min(1, dt * rate);
      if (currentAlpha < 0.008) {
        if (el.style.opacity !== '0') el.style.opacity = '0';
        return;
      }
      rotAngle = (rotAngle + dt * 26) % 360;
      el.style.opacity = currentAlpha.toFixed(3);
      if (colorHex !== undefined) {
        const r = (colorHex >> 16) & 255;
        const g = (colorHex >> 8) & 255;
        const b = colorHex & 255;
        el.style.background = `repeating-conic-gradient(from ${rotAngle.toFixed(1)}deg at 50% 50%, rgba(${r},${g},${b},0.26) 0deg 1.2deg, transparent 1.2deg 7.5deg)`;
      }
    },
    dispose() {
      if (el && el.parentNode) el.parentNode.removeChild(el);
    },
  };
}

export function createParticleSystem(scene) {
  const disposables = [];
  const ambient = createAmbientField(scene, disposables);
  const speedLines = createSpeedLinesOverlay();

  // Pre-allocated typed arrays for dynamic particles (zero GC per frame)
  const positions = new Float32Array(MAX_DYNAMIC * 3);
  const colors = new Float32Array(MAX_DYNAMIC * 3);
  const sizes = new Float32Array(MAX_DYNAMIC);
  const alphas = new Float32Array(MAX_DYNAMIC);
  const types = new Float32Array(MAX_DYNAMIC);

  const velX = new Float32Array(MAX_DYNAMIC);
  const velY = new Float32Array(MAX_DYNAMIC);
  const velZ = new Float32Array(MAX_DYNAMIC);
  const age = new Float32Array(MAX_DYNAMIC);
  const life = new Float32Array(MAX_DYNAMIC);
  const gravity = new Float32Array(MAX_DYNAMIC);
  const drag = new Float32Array(MAX_DYNAMIC);
  const baseSize = new Float32Array(MAX_DYNAMIC);
  const growRate = new Float32Array(MAX_DYNAMIC);

  let writeCursor = 0;
  let activeCount = 0;

  const dynGeo = new THREE.BufferGeometry();
  const posAttr = new THREE.BufferAttribute(positions, 3);
  const colAttr = new THREE.BufferAttribute(colors, 3);
  const sizeAttr = new THREE.BufferAttribute(sizes, 1);
  const alphaAttr = new THREE.BufferAttribute(alphas, 1);
  const typeAttr = new THREE.BufferAttribute(types, 1);
  posAttr.setUsage(THREE.DynamicDrawUsage);
  colAttr.setUsage(THREE.DynamicDrawUsage);
  sizeAttr.setUsage(THREE.DynamicDrawUsage);
  alphaAttr.setUsage(THREE.DynamicDrawUsage);
  typeAttr.setUsage(THREE.DynamicDrawUsage);

  dynGeo.setAttribute('position', posAttr);
  dynGeo.setAttribute('aColor', colAttr);
  dynGeo.setAttribute('aSize', sizeAttr);
  dynGeo.setAttribute('aAlpha', alphaAttr);
  dynGeo.setAttribute('aType', typeAttr);
  dynGeo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 15, 0), 300);

  const dynUniforms = {
    uPixelRatio: { value: Math.min(typeof window !== 'undefined' ? window.devicePixelRatio || 1 : 1, 2) },
  };

  const dynMat = new THREE.ShaderMaterial({
    name: 'FX_DynamicParticlesMat',
    vertexShader: DYNAMIC_VERT,
    fragmentShader: DYNAMIC_FRAG,
    uniforms: dynUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });

  const dynPoints = new THREE.Points(dynGeo, dynMat);
  dynPoints.name = 'FX_DynamicParticles';
  dynPoints.frustumCulled = false;
  dynPoints.renderOrder = 9;
  scene.add(dynPoints);
  disposables.push(dynGeo, dynMat);

  // Expanding 3D BAMF / Stomp shockwave ring pool
  const shockwaves = [];
  const ringGeo = new THREE.RingGeometry(0.65, 1.0, 32);
  ringGeo.rotateX(-Math.PI * 0.5);
  disposables.push(ringGeo);
  for (let i = 0; i < MAX_SHOCKWAVES; i++) {
    const rMat = new THREE.MeshBasicMaterial({
      color: 0xc055ff,
      transparent: true,
      opacity: 0,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(ringGeo, rMat);
    mesh.visible = false;
    mesh.renderOrder = 8;
    scene.add(mesh);
    disposables.push(rMat);
    shockwaves.push({ mesh, mat: rMat, age: 1, life: 0.4, maxScale: 4.5 });
  }
  let shockCursor = 0;

  // Reusable scratch objects (zero per-frame allocation)
  const tmpColor = new THREE.Color();
  const tmpRight = new THREE.Vector3();
  const tmpBack = new THREE.Vector3();
  const tmpUp = new THREE.Vector3();
  let boostAccum = 0;
  let lastBoostActive = false;
  let lastBoostColor = 0x38f2ff;

  function spawnParticle(px, py, pz, vx, vy, vz, r, g, b, size, lifetime, grav, dragVal, type, grow = 0) {
    const i = writeCursor;
    writeCursor = (writeCursor + 1) % MAX_DYNAMIC;

    const i3 = i * 3;
    positions[i3] = px;
    positions[i3 + 1] = py;
    positions[i3 + 2] = pz;

    colors[i3] = r;
    colors[i3 + 1] = g;
    colors[i3 + 2] = b;

    velX[i] = vx;
    velY[i] = vy;
    velZ[i] = vz;

    age[i] = 0;
    life[i] = lifetime;
    gravity[i] = grav;
    drag[i] = dragVal;
    baseSize[i] = size;
    growRate[i] = grow;
    sizes[i] = size;
    alphas[i] = 1.0;
    types[i] = type;

    if (activeCount < MAX_DYNAMIC) activeCount++;
  }

  function emitSparks(pos, vel, colorHex = 0xffcc44, count = 12) {
    if (!pos) return;
    tmpColor.setHex(colorHex !== undefined ? colorHex : 0xffcc44);
    const baseVx = vel ? vel.x * 0.25 : 0;
    const baseVy = vel ? Math.max(vel.y * 0.15, 0) : 0;
    const baseVz = vel ? vel.z * 0.25 : 0;

    const n = Math.min(Math.max(count | 0, 1), 64);
    for (let k = 0; k < n; k++) {
      const angle = Math.random() * Math.PI * 2;
      const spd = 2.4 + Math.random() * 6.8;
      const up = 1.8 + Math.random() * 5.2;
      const hot = Math.random() > 0.65 ? 1.55 : 1.15;

      spawnParticle(
        pos.x + (Math.random() - 0.5) * 0.28,
        pos.y + Math.random() * 0.18,
        pos.z + (Math.random() - 0.5) * 0.28,
        baseVx + Math.cos(angle) * spd,
        baseVy + up,
        baseVz + Math.sin(angle) * spd,
        Math.min(tmpColor.r * 1.9 * hot + 0.35, 2.6),
        Math.min(tmpColor.g * 1.9 * hot + 0.25, 2.4),
        Math.min(tmpColor.b * 1.9 * hot + 0.15, 2.4),
        0.18 + Math.random() * 0.22,
        0.28 + Math.random() * 0.34,
        -15.0,
        0.97,
        0.0,
        -0.18
      );
    }
  }

  function emitBamfBurst(pos, colorHex = 0xb44cff) {
    if (!pos) return;
    tmpColor.setHex(colorHex !== undefined ? colorHex : 0xb44cff);

    // 1. Swirling purple-magenta BAMF smoke puffs (type 1)
    for (let k = 0; k < 24; k++) {
      const ang = (k / 24) * Math.PI * 2 + Math.random() * 0.3;
      const radSpd = 1.6 + Math.random() * 4.2;
      const upSpd = 0.6 + Math.random() * 3.4;
      spawnParticle(
        pos.x + (Math.random() - 0.5) * 0.6,
        pos.y + 0.4 + Math.random() * 0.9,
        pos.z + (Math.random() - 0.5) * 0.6,
        Math.cos(ang) * radSpd,
        upSpd,
        Math.sin(ang) * radSpd,
        tmpColor.r * 1.55 + 0.2,
        tmpColor.g * 0.95 + 0.08,
        tmpColor.b * 1.75 + 0.3,
        0.75 + Math.random() * 0.65,
        0.48 + Math.random() * 0.36,
        0.8,
        0.92,
        1.0,
        1.35
      );
    }

    // 2. Explosive star-flash sparkles (type 2) — violet & warm gold contrast
    for (let k = 0; k < 26; k++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = (Math.random() - 0.3) * Math.PI;
      const spd = 4.0 + Math.random() * 8.5;
      const isGold = k % 4 === 0;
      const r = isGold ? 2.4 : tmpColor.r * 1.9 + 0.5;
      const g = isGold ? 1.85 : tmpColor.g * 1.5 + 0.3;
      const b = isGold ? 0.65 : tmpColor.b * 2.1 + 0.5;

      spawnParticle(
        pos.x,
        pos.y + 0.75,
        pos.z,
        Math.cos(theta) * Math.cos(phi) * spd,
        Math.sin(phi) * spd + 2.2,
        Math.sin(theta) * Math.cos(phi) * spd,
        r,
        g,
        b,
        0.34 + Math.random() * 0.32,
        0.34 + Math.random() * 0.28,
        -6.0,
        0.94,
        2.0,
        -0.25
      );
    }

    // 3. Expanding 3D energy shockwave ring
    const sw = shockwaves[shockCursor];
    shockCursor = (shockCursor + 1) % MAX_SHOCKWAVES;
    sw.mesh.position.set(pos.x, pos.y + 0.22, pos.z);
    sw.mesh.scale.setScalar(0.35);
    sw.mesh.visible = true;
    sw.mat.color.copy(tmpColor).multiplyScalar(1.6);
    sw.mat.opacity = 0.95;
    sw.age = 0;
    sw.life = 0.42;
    sw.maxScale = 4.6;
  }

  function updateBoostTrail(pos, quat, active, colorHex = 0x38f2ff) {
    lastBoostActive = Boolean(active);
    if (colorHex !== undefined) lastBoostColor = colorHex;
    if (!active || !pos) return;

    tmpColor.setHex(lastBoostColor);

    if (quat) {
      tmpRight.set(1, 0, 0).applyQuaternion(quat);
      tmpUp.set(0, 1, 0).applyQuaternion(quat);
      tmpBack.set(0, 0, 1).applyQuaternion(quat); // +Z is backward when facing -Z
    } else {
      tmpRight.set(1, 0, 0);
      tmpUp.set(0, 1, 0);
      tmpBack.set(0, 0, 1);
    }

    // Emit twin ribbon-like kinetic Light-Speed Dash streaks from left & right edges + core glow
    boostAccum += 1;
    for (let side = -1; side <= 1; side += 2) {
      const lateral = side * 0.34;
      const px = pos.x + tmpRight.x * lateral + tmpUp.x * 0.38 + tmpBack.x * 0.45;
      const py = pos.y + tmpRight.y * lateral + tmpUp.y * 0.38 + tmpBack.y * 0.45;
      const pz = pos.z + tmpRight.z * lateral + tmpUp.z * 0.38 + tmpBack.z * 0.45;

      const kick = 3.2 + Math.random() * 2.4;
      spawnParticle(
        px,
        py,
        pz,
        tmpBack.x * kick + (Math.random() - 0.5) * 0.8,
        tmpBack.y * kick + 0.35 + (Math.random() - 0.5) * 0.6,
        tmpBack.z * kick + (Math.random() - 0.5) * 0.8,
        tmpColor.r * 1.9 + 0.3,
        tmpColor.g * 1.9 + 0.35,
        tmpColor.b * 2.0 + 0.4,
        0.34 + Math.random() * 0.18,
        0.24 + Math.random() * 0.14,
        0.0,
        0.90,
        0.0,
        -0.5
      );
    }

    // Occasional crackling star spark in wake
    if ((boostAccum & 1) === 0) {
      spawnParticle(
        pos.x + tmpBack.x * 0.6 + (Math.random() - 0.5) * 0.45,
        pos.y + 0.55 + (Math.random() - 0.5) * 0.4,
        pos.z + tmpBack.z * 0.6 + (Math.random() - 0.5) * 0.45,
        tmpBack.x * 5.0 + (Math.random() - 0.5) * 2.0,
        0.8 + Math.random() * 1.2,
        tmpBack.z * 5.0 + (Math.random() - 0.5) * 2.0,
        2.2,
        2.2,
        2.4,
        0.26,
        0.18,
        0.0,
        0.92,
        2.0,
        -0.4
      );
    }
  }

  function update(dt, elapsed, playerState) {
    const safeDt = Math.min(Math.max(dt || 0.016, 0.001), 0.05);
    ambient.uniforms.uTime.value = elapsed;

    // Update screen-edge speed lines from either updateBoostTrail() or playerState.boosting
    const isBoosting = lastBoostActive || Boolean(playerState && playerState.boosting);
    const boostColor =
      playerState && playerState.character === 'aero'
        ? 0xffb838
        : lastBoostColor;
    speedLines.setIntensity(isBoosting ? 0.82 : 0.0, safeDt, boostColor);
    // Reset latching flag so if caller stops calling updateBoostTrail, playerState takes over cleanly
    lastBoostActive = false;

    // Step dynamic particle buffer
    let dirty = false;
    const dampStep = Math.pow(0.95, safeDt * 60);
    for (let i = 0; i < MAX_DYNAMIC; i++) {
      if (alphas[i] <= 0.0) continue;
      dirty = true;

      age[i] += safeDt;
      const t = age[i] / life[i];
      if (t >= 1.0) {
        alphas[i] = 0.0;
        continue;
      }

      const i3 = i * 3;
      velY[i] += gravity[i] * safeDt;
      const d = drag[i] < 0.99 ? Math.pow(drag[i], safeDt * 60) : dampStep;
      velX[i] *= d;
      velY[i] *= d;
      velZ[i] *= d;

      positions[i3] += velX[i] * safeDt;
      positions[i3 + 1] += velY[i] * safeDt;
      positions[i3 + 2] += velZ[i] * safeDt;

      // Soft ground bounce for sparks
      if (types[i] < 0.5 && positions[i3 + 1] < 0.04 && velY[i] < 0) {
        positions[i3 + 1] = 0.04;
        velY[i] *= -0.35;
      }

      alphas[i] = (1.0 - t) * (1.0 - t * 0.35);
      sizes[i] = Math.max(0.05, baseSize[i] + growRate[i] * t);
    }

    if (dirty) {
      posAttr.needsUpdate = true;
      colAttr.needsUpdate = true;
      sizeAttr.needsUpdate = true;
      alphaAttr.needsUpdate = true;
      typeAttr.needsUpdate = true;
    }

    // Step expanding BAMF shockwave rings
    for (let i = 0; i < MAX_SHOCKWAVES; i++) {
      const sw = shockwaves[i];
      if (!sw.mesh.visible) continue;
      sw.age += safeDt;
      const t = sw.age / sw.life;
      if (t >= 1.0) {
        sw.mesh.visible = false;
        continue;
      }
      const easeOut = 1.0 - Math.pow(1.0 - t, 3.0);
      sw.mesh.scale.setScalar(0.35 + easeOut * sw.maxScale);
      sw.mat.opacity = (1.0 - t) * 0.92;
    }
  }

  function setPixelRatio(pr) {
    const clamped = Math.min(pr || 1, 2);
    ambient.uniforms.uPixelRatio.value = clamped;
    dynUniforms.uPixelRatio.value = clamped;
  }

  return {
    emitSparks,
    emitBamfBurst,
    updateBoostTrail,
    update,
    setPixelRatio,
    dispose() {
      speedLines.dispose();
      for (let i = 0; i < disposables.length; i++) {
        disposables[i].dispose();
      }
      scene.remove(ambient.points);
      scene.remove(dynPoints);
      for (let i = 0; i < shockwaves.length; i++) {
        scene.remove(shockwaves[i].mesh);
      }
    },
  };
}
