import * as THREE from 'three';

const PORTAL_VERT = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

// True-linear HDR emerald-cyan tunnel vortex shader (homage to trailer 00:06 & 01:00)
const EMERALD_VORTEX_FRAG = /* glsl */ `
uniform float uTime;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float r = length(p);
  if (r > 1.0) discard;

  float angle = atan(p.y, p.x);

  // Deep swirling emerald-cyan vortex clouds
  float swirl1 = noise2(vec2(angle * 3.0 + r * 5.5 - uTime * 0.72, r * 4.2 - uTime * 0.45));
  float swirl2 = noise2(vec2(angle * 5.0 - r * 7.2 + uTime * 0.52, r * 6.5 + uTime * 0.32));
  float rings = 0.5 + 0.5 * sin(r * 24.0 - uTime * 2.6 + swirl1 * 2.6);

  // Tight glowing mint-emerald center core surrounded by rich deep jade vortex tunnel
  float core = exp(-r * r * 14.0);
  float innerRing = smoothstep(0.62, 0.38, r) * smoothstep(0.14, 0.30, r);
  float outerFade = smoothstep(1.0, 0.56, r);
  float pulse = 0.90 + 0.10 * sin(uTime * 2.1);

  vec3 abyssTeal = vec3(0.008, 0.065, 0.072);
  vec3 emerald   = vec3(0.045, 0.420, 0.320);
  vec3 mintCore  = vec3(0.85, 1.75, 1.38); // HDR mint-white center bloom

  vec3 col = mix(abyssTeal, emerald, swirl1 * 0.62 + swirl2 * 0.38);
  col += vec3(0.08, 0.65, 0.52) * rings * innerRing * 0.68;
  col += mintCore * core * 1.15;

  // Crisp glowing aperture ring rim
  float rim = smoothstep(0.88, 0.76, r) * smoothstep(0.62, 0.78, r);
  col += vec3(0.18, 0.92, 0.80) * rim * (0.55 + 0.45 * swirl2);

  float alpha = outerFade * (0.76 + 0.24 * core + 0.20 * rim);
  gl_FragColor = vec4(col * pulse, clamp(alpha, 0.0, 0.96));
}
`;

// True-linear HDR golden amber sun-core shader (homage to trailer 00:02 & 01:02)
const GOLDEN_CORE_FRAG = /* glsl */ `
uniform float uTime;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float r = length(p);
  if (r > 1.0) discard;

  float angle = atan(p.y, p.x);
  float n1 = noise2(vec2(angle * 4.0 - uTime * 0.38, r * 4.5 - uTime * 0.28));
  float n2 = noise2(vec2(angle * 7.0 + uTime * 0.26, r * 7.0));

  float sunCore = exp(-r * r * 11.5);
  float warmRing = smoothstep(0.88, 0.62, r) * smoothstep(0.32, 0.56, r);
  float concentric = 0.5 + 0.5 * sin(r * 26.0 - uTime * 1.9);
  float pulse = 0.92 + 0.08 * sin(uTime * 1.8);

  vec3 deepAmber = vec3(0.32, 0.11, 0.028);
  vec3 warmGold  = vec3(0.76, 0.35, 0.085);
  vec3 whiteHot  = vec3(1.85, 1.30, 0.62); // HDR radiant core

  vec3 col = mix(deepAmber, warmGold, n1 * 0.6 + 0.4);
  col += vec3(0.95, 0.52, 0.16) * concentric * warmRing * 0.48;
  col += whiteHot * sunCore * 1.05;

  // Signature celestial ice-cyan halo ring around inner sun aperture (trailer 00:02 & 01:02)
  float innerCyan = smoothstep(0.34, 0.24, r) * smoothstep(0.14, 0.23, r);
  col += vec3(0.38, 0.78, 1.15) * innerCyan * (0.55 + 0.35 * n2);

  float alpha = smoothstep(1.0, 0.38, r) * (0.68 + 0.32 * sunCore);
  gl_FragColor = vec4(col * pulse, clamp(alpha, 0.0, 0.95));
}
`;

const CLOUD_MIST_FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uColorA;
uniform vec3 uColorB;
uniform float uOpacity;
uniform float uSeed;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 3; i++) {
    v += a * noise2(p);
    p = p * 2.05 + vec2(9.2, 13.7);
    a *= 0.5;
  }
  return v;
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float radial = smoothstep(1.0, 0.16, length(p * vec2(0.95, 1.15)));
  vec2 uvDrift = vUv * vec2(2.6, 2.0) + vec2(uTime * 0.022 + uSeed, -uTime * 0.008);
  float n = fbm(uvDrift);
  float shape = smoothstep(0.28, 0.74, n) * radial;
  if (shape < 0.01) discard;

  vec3 col = mix(uColorA, uColorB, smoothstep(0.22, 0.85, vUv.y + n * 0.25));
  gl_FragColor = vec4(col, shape * uOpacity);
}
`;

const HALO_BEAM_FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uColor;
uniform float uOpacity;
uniform float uMode; // 0.0 = radial halo, 1.0 = vertical anchor beam
varying vec2 vUv;

void main() {
  if (uMode < 0.5) {
    vec2 p = vUv * 2.0 - 1.0;
    float r = length(p);
    float glow = exp(-r * r * 3.8) * smoothstep(1.0, 0.25, r);
    float pulse = 0.92 + 0.08 * sin(uTime * 1.5);
    gl_FragColor = vec4(uColor * glow * pulse, glow * uOpacity);
  } else {
    float xDist = abs(vUv.x - 0.5) * 2.0;
    float core = exp(-xDist * xDist * 18.0);
    float soft = exp(-xDist * xDist * 3.5) * 0.30;
    float yFade = smoothstep(0.0, 0.25, vUv.y) * smoothstep(1.0, 0.84, vUv.y);
    float shimmer = 0.86 + 0.14 * sin(vUv.y * 18.0 + uTime * 3.2);
    float intensity = (core + soft) * yFade * shimmer;
    gl_FragColor = vec4(uColor * intensity, intensity * uOpacity);
  }
}
`;

function createPortalRingMaterial(colorHex, emissiveHex, emissiveIntensity, opacity = 1.0) {
  return new THREE.MeshStandardMaterial({
    color: colorHex,
    emissive: emissiveHex,
    emissiveIntensity,
    metalness: 0.74,
    roughness: 0.34,
    transparent: opacity < 1.0,
    opacity,
    fog: false,
    side: THREE.DoubleSide,
  });
}

function buildEmeraldPortal(disposables) {
  const group = new THREE.Group();
  group.name = 'FX_WestEmeraldPortal';
  group.position.set(-240, 125, -340);
  group.lookAt(0, 14, 40);

  const animatedRings = [];

  const ringMatOuter = createPortalRingMaterial(0x1f595a, 0x0d3638, 0.38, 0.94);
  const ringMatMid   = createPortalRingMaterial(0x2a7674, 0x16645e, 0.52, 0.90);
  const ringMatInner = createPortalRingMaterial(0x3ea89c, 0x26c8b0, 0.78, 0.96);
  const arcMatBright = new THREE.MeshBasicMaterial({
    color: new THREE.Color(0.28, 1.15, 0.98),
    transparent: true,
    opacity: 0.85,
    fog: false,
    side: THREE.DoubleSide,
  });
  disposables.push(ringMatOuter, ringMatMid, ringMatInner, arcMatBright);

  // Outer colossal housing torus (R = 68m)
  const outerGeo = new THREE.TorusGeometry(68, 6.4, 16, 64);
  const outerMesh = new THREE.Mesh(outerGeo, ringMatOuter);
  group.add(outerMesh);
  disposables.push(outerGeo);

  // Recessed nested tunnel rings (trailer 00:06 & 01:00)
  const tunnelConfigs = [
    { r: 56, tube: 4.6, z: -6,  mat: ringMatMid },
    { r: 44, tube: 3.6, z: -13, mat: ringMatMid },
    { r: 34, tube: 2.5, z: -19, mat: ringMatInner },
  ];
  for (const cfg of tunnelConfigs) {
    const g = new THREE.TorusGeometry(cfg.r, cfg.tube, 14, 56);
    const m = new THREE.Mesh(g, cfg.mat);
    m.position.z = cfg.z;
    group.add(m);
    disposables.push(g);
  }

  // Translucent emerald tunnel sleeve connecting outer -> inner
  const sleeveGeo = new THREE.CylinderGeometry(35, 67, 22, 48, 1, true);
  sleeveGeo.rotateX(Math.PI * 0.5);
  const sleeveMat = new THREE.MeshBasicMaterial({
    color: 0x154c4e,
    transparent: true,
    opacity: 0.34,
    side: THREE.DoubleSide,
    depthWrite: false,
    fog: false,
  });
  const sleeve = new THREE.Mesh(sleeveGeo, sleeveMat);
  sleeve.position.z = -10;
  group.add(sleeve);
  disposables.push(sleeveGeo, sleeveMat);

  // Counter-rotating segmented orbital arcs
  const arcSpecs = [
    { r: 62, tube: 1.5, arc: Math.PI * 0.42, count: 3, z: 3.5,  speed: 0.14 },
    { r: 49, tube: 1.3, arc: Math.PI * 0.52, count: 2, z: -2.5, speed: -0.22 },
    { r: 38, tube: 1.1, arc: Math.PI * 0.36, count: 4, z: -9.5, speed: 0.31 },
  ];
  for (const spec of arcSpecs) {
    const holder = new THREE.Group();
    holder.position.z = spec.z;
    const arcGeo = new THREE.TorusGeometry(spec.r, spec.tube, 10, 28, spec.arc);
    disposables.push(arcGeo);
    for (let i = 0; i < spec.count; i++) {
      const m = new THREE.Mesh(arcGeo, i % 2 === 0 ? arcMatBright : ringMatInner);
      m.rotation.z = (i / spec.count) * Math.PI * 2;
      holder.add(m);
    }
    group.add(holder);
    animatedRings.push({ obj: holder, speed: spec.speed });
  }

  // Glowing pulsing emerald-cyan vortex core disc
  const vortexUniforms = { uTime: { value: 0 } };
  const vortexGeo = new THREE.CircleGeometry(37, 48);
  const vortexMat = new THREE.ShaderMaterial({
    name: 'EmeraldPortalVortex',
    vertexShader: PORTAL_VERT,
    fragmentShader: EMERALD_VORTEX_FRAG,
    uniforms: vortexUniforms,
    transparent: true,
    depthWrite: false,
    fog: false,
    side: THREE.DoubleSide,
  });
  const vortexMesh = new THREE.Mesh(vortexGeo, vortexMat);
  vortexMesh.position.z = -18;
  group.add(vortexMesh);
  disposables.push(vortexGeo, vortexMat);

  // Subtle emerald aura halo behind portal (linear color so no washout)
  const haloUniforms = {
    uTime: { value: 0 },
    uColor: { value: new THREE.Color(0.05, 0.34, 0.30) },
    uOpacity: { value: 0.42 },
    uMode: { value: 0.0 },
  };
  const haloGeo = new THREE.PlaneGeometry(215, 215);
  const haloMat = new THREE.ShaderMaterial({
    vertexShader: PORTAL_VERT,
    fragmentShader: HALO_BEAM_FRAG,
    uniforms: haloUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
  });
  const haloMesh = new THREE.Mesh(haloGeo, haloMat);
  haloMesh.position.z = -24;
  group.add(haloMesh);
  disposables.push(haloGeo, haloMat);

  // Vertical emerald light pillar dropping from portal bottom toward skyline (trailer 00:06 & 01:00)
  const beamUniforms = {
    uTime: { value: 0 },
    uColor: { value: new THREE.Color(0.28, 1.05, 0.90) },
    uOpacity: { value: 0.58 },
    uMode: { value: 1.0 },
  };
  const beamGeo = new THREE.PlaneGeometry(22, 175);
  const beamMat = new THREE.ShaderMaterial({
    vertexShader: PORTAL_VERT,
    fragmentShader: HALO_BEAM_FRAG,
    uniforms: beamUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
    side: THREE.DoubleSide,
  });
  const beamMesh = new THREE.Mesh(beamGeo, beamMat);
  beamMesh.position.set(0, -125, -4);
  group.add(beamMesh);
  disposables.push(beamGeo, beamMat);

  // Soft layered volumetric cloud mist hugging the lower third of the emerald portal
  const mistUniformsList = [];
  const mistGeo = new THREE.PlaneGeometry(155, 76);
  disposables.push(mistGeo);
  const mistConfigs = [
    { pos: [-22, -46, 12], scale: 1.05, op: 0.72, seed: 1.1 },
    { pos: [20,  -50, 14], scale: 1.00, op: 0.68, seed: 3.7 },
    { pos: [0,   -40, 17], scale: 1.18, op: 0.78, seed: 6.4 },
    { pos: [-42, -56,  8], scale: 0.85, op: 0.55, seed: 9.2 },
    { pos: [42,  -54,  9], scale: 0.88, op: 0.55, seed: 12.5 },
  ];
  for (const mc of mistConfigs) {
    const mu = {
      uTime: { value: 0 },
      uColorA: { value: new THREE.Color(0.032, 0.088, 0.092) }, // Deep misty jade base (linear)
      uColorB: { value: new THREE.Color(0.145, 0.290, 0.270) }, // Lit cloud crown (linear)
      uOpacity: { value: mc.op },
      uSeed: { value: mc.seed },
    };
    const mm = new THREE.ShaderMaterial({
      vertexShader: PORTAL_VERT,
      fragmentShader: CLOUD_MIST_FRAG,
      uniforms: mu,
      transparent: true,
      depthWrite: false,
      fog: false,
      side: THREE.DoubleSide,
    });
    const m = new THREE.Mesh(mistGeo, mm);
    m.position.set(mc.pos[0], mc.pos[1], mc.pos[2]);
    m.scale.setScalar(mc.scale);
    m.renderOrder = 3;
    group.add(m);
    mistUniformsList.push(mu);
    disposables.push(mm);
  }

  return {
    group,
    animatedRings,
    uniformsList: [vortexUniforms, haloUniforms, beamUniforms, ...mistUniformsList],
  };
}

function buildGoldenPortal(disposables) {
  const group = new THREE.Group();
  group.name = 'FX_EastGoldenPortal';
  group.position.set(240, 130, -340);
  group.lookAt(0, 14, 40);

  const animatedRings = [];

  const goldRingOuter = createPortalRingMaterial(0xc89558, 0x6b3a12, 0.42, 0.96);
  const goldRingMid   = createPortalRingMaterial(0xe0ad66, 0x9c5416, 0.58, 0.94);
  const goldRingHot   = new THREE.MeshBasicMaterial({
    color: new THREE.Color(1.05, 0.64, 0.24),
    transparent: true,
    opacity: 0.92,
    fog: false,
    side: THREE.DoubleSide,
  });
  const cyanTickMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(0.65, 1.25, 1.75), // Celestial cyan-white beacons (trailer 00:02 & 01:02)
    fog: false,
  });
  disposables.push(goldRingOuter, goldRingMid, goldRingHot, cyanTickMat);

  // Outer colossal golden ring megastructure (R = 75m)
  const outerGeo = new THREE.TorusGeometry(75, 6.0, 16, 72);
  const outerMesh = new THREE.Mesh(outerGeo, goldRingOuter);
  group.add(outerMesh);
  disposables.push(outerGeo);

  // Recessed golden concentric architectural rings
  const innerConfigs = [
    { r: 58, tube: 4.2, z: -5,  mat: goldRingMid },
    { r: 44, tube: 3.0, z: -11, mat: goldRingHot },
    { r: 30, tube: 2.0, z: -16, mat: goldRingHot },
  ];
  for (const cfg of innerConfigs) {
    const g = new THREE.TorusGeometry(cfg.r, cfg.tube, 14, 60);
    const m = new THREE.Mesh(g, cfg.mat);
    m.position.z = cfg.z;
    group.add(m);
    disposables.push(g);
  }

  // Iconic horizontal wing spars jutting ONLY outward Left & Right (leaving center sun-core wide open!)
  const wingBaseGeo = new THREE.BoxGeometry(58, 13.5, 4.8);
  const wingTipGeo  = new THREE.BoxGeometry(36, 7.2, 3.6);
  disposables.push(wingBaseGeo, wingTipGeo);
  for (const side of [-1, 1]) {
    const base = new THREE.Mesh(wingBaseGeo, goldRingOuter);
    base.position.set(side * 102, -3, -6);
    const tip = new THREE.Mesh(wingTipGeo, goldRingMid);
    tip.position.set(side * 134, -3, -6);
    group.add(base, tip);
  }

  // Celestial glowing cyan-white cardinal beacons & orbital tick notches
  const beaconGeo = new THREE.BoxGeometry(2.8, 11.5, 2.2);
  const tickGeo = new THREE.BoxGeometry(1.4, 4.6, 1.6);
  disposables.push(beaconGeo, tickGeo);
  for (let i = 0; i < 4; i++) {
    const ang = i * (Math.PI * 0.5);
    const b = new THREE.Mesh(beaconGeo, cyanTickMat);
    b.position.set(Math.cos(ang) * 75, Math.sin(ang) * 75, 5.5);
    b.rotation.z = ang - Math.PI * 0.5;
    group.add(b);
  }
  const tickHolder = new THREE.Group();
  tickHolder.position.z = 4.2;
  for (let i = 0; i < 24; i++) {
    if (i % 6 === 0) continue;
    const ang = (i / 24) * Math.PI * 2;
    const t = new THREE.Mesh(tickGeo, i % 3 === 0 ? cyanTickMat : goldRingHot);
    t.position.set(Math.cos(ang) * 66.5, Math.sin(ang) * 66.5, 0);
    t.rotation.z = ang - Math.PI * 0.5;
    tickHolder.add(t);
  }
  group.add(tickHolder);
  animatedRings.push({ obj: tickHolder, speed: -0.06 });

  // Floating counter-rotating orbital golden arc segments
  const arcSpecs = [
    { r: 85, tube: 1.6, arc: Math.PI * 0.28, count: 4, z: 3.0,  speed: 0.10 },
    { r: 51, tube: 1.5, arc: Math.PI * 0.45, count: 3, z: -2.0, speed: -0.17 },
    { r: 37, tube: 1.2, arc: Math.PI * 0.35, count: 3, z: -9.0, speed: 0.25 },
  ];
  for (const spec of arcSpecs) {
    const holder = new THREE.Group();
    holder.position.z = spec.z;
    const arcGeo = new THREE.TorusGeometry(spec.r, spec.tube, 10, 28, spec.arc);
    disposables.push(arcGeo);
    for (let i = 0; i < spec.count; i++) {
      const m = new THREE.Mesh(arcGeo, i % 2 === 0 ? goldRingHot : goldRingMid);
      m.rotation.z = (i / spec.count) * Math.PI * 2;
      holder.add(m);
    }
    group.add(holder);
    animatedRings.push({ obj: holder, speed: spec.speed });
  }

  // Warm radiant amber sun-core disc inside the rings
  const coreUniforms = { uTime: { value: 0 } };
  const coreGeo = new THREE.CircleGeometry(42, 48);
  const coreMat = new THREE.ShaderMaterial({
    name: 'GoldenPortalSunCore',
    vertexShader: PORTAL_VERT,
    fragmentShader: GOLDEN_CORE_FRAG,
    uniforms: coreUniforms,
    transparent: true,
    depthWrite: false,
    fog: false,
    side: THREE.DoubleSide,
  });
  const coreMesh = new THREE.Mesh(coreGeo, coreMat);
  coreMesh.position.z = -15;
  group.add(coreMesh);
  disposables.push(coreGeo, coreMat);

  // Subtle warm apricot sunset halo behind megastructure (linear color)
  const haloUniforms = {
    uTime: { value: 0 },
    uColor: { value: new THREE.Color(0.55, 0.24, 0.07) },
    uOpacity: { value: 0.45 },
    uMode: { value: 0.0 },
  };
  const haloGeo = new THREE.PlaneGeometry(260, 260);
  const haloMat = new THREE.ShaderMaterial({
    vertexShader: PORTAL_VERT,
    fragmentShader: HALO_BEAM_FRAG,
    uniforms: haloUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
  });
  const haloMesh = new THREE.Mesh(haloGeo, haloMat);
  haloMesh.position.z = -24;
  group.add(haloMesh);
  disposables.push(haloGeo, haloMat);

  // Vertical golden anchor beam below megastructure
  const beamUniforms = {
    uTime: { value: 0 },
    uColor: { value: new THREE.Color(0.95, 0.56, 0.22) },
    uOpacity: { value: 0.50 },
    uMode: { value: 1.0 },
  };
  const beamGeo = new THREE.PlaneGeometry(20, 175);
  const beamMat = new THREE.ShaderMaterial({
    vertexShader: PORTAL_VERT,
    fragmentShader: HALO_BEAM_FRAG,
    uniforms: beamUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    fog: false,
    side: THREE.DoubleSide,
  });
  const beamMesh = new THREE.Mesh(beamGeo, beamMat);
  beamMesh.position.set(0, -126, -5);
  group.add(beamMesh);
  disposables.push(beamGeo, beamMat);

  // Warm backlit apricot cumulus clouds draping across right wing & base (trailer 00:02)
  const mistUniformsList = [];
  const mistGeo = new THREE.PlaneGeometry(142, 62);
  disposables.push(mistGeo);
  const cloudConfigs = [
    { pos: [76,  18, 10], scale: 0.95, op: 0.65, seed: 2.3 },
    { pos: [-55, -52, 8], scale: 1.05, op: 0.52, seed: 5.8 },
    { pos: [28,  -60, 9], scale: 1.15, op: 0.58, seed: 8.1 },
  ];
  for (const cc of cloudConfigs) {
    const mu = {
      uTime: { value: 0 },
      uColorA: { value: new THREE.Color(0.28, 0.088, 0.048) }, // Deep sunset rose underside (linear)
      uColorB: { value: new THREE.Color(0.75, 0.38, 0.14) },   // Golden sunlit cloud top (linear)
      uOpacity: { value: cc.op },
      uSeed: { value: cc.seed },
    };
    const mm = new THREE.ShaderMaterial({
      vertexShader: PORTAL_VERT,
      fragmentShader: CLOUD_MIST_FRAG,
      uniforms: mu,
      transparent: true,
      depthWrite: false,
      fog: false,
      side: THREE.DoubleSide,
    });
    const m = new THREE.Mesh(mistGeo, mm);
    m.position.set(cc.pos[0], cc.pos[1], cc.pos[2]);
    m.scale.setScalar(cc.scale);
    m.renderOrder = 3;
    group.add(m);
    mistUniformsList.push(mu);
    disposables.push(mm);
  }

  return {
    group,
    animatedRings,
    uniformsList: [coreUniforms, haloUniforms, beamUniforms, ...mistUniformsList],
  };
}

export function createCelestialPortals(scene) {
  const disposables = [];
  const root = new THREE.Group();
  root.name = 'FX_CelestialPortals';

  const emerald = buildEmeraldPortal(disposables);
  const golden = buildGoldenPortal(disposables);

  root.add(emerald.group);
  root.add(golden.group);
  scene.add(root);

  const allAnimatedRings = [...emerald.animatedRings, ...golden.animatedRings];
  const allUniforms = [...emerald.uniformsList, ...golden.uniformsList];

  return {
    root,
    emeraldPortal: emerald.group,
    goldenPortal: golden.group,
    update(dt, elapsed) {
      for (let i = 0; i < allAnimatedRings.length; i++) {
        allAnimatedRings[i].obj.rotation.z += allAnimatedRings[i].speed * dt;
      }
      for (let i = 0; i < allUniforms.length; i++) {
        allUniforms[i].uTime.value = elapsed;
      }
    },
    dispose() {
      for (let i = 0; i < disposables.length; i++) {
        disposables[i].dispose();
      }
      scene.remove(root);
    },
  };
}
