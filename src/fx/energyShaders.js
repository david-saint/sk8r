import * as THREE from 'three';

const COMMON_FX_VERT = /* glsl */ `
varying vec3 vWorldPos;
varying vec3 vWorldNormal;
varying vec2 vUv;

void main() {
  vUv = uv;
  vec4 worldPos = modelMatrix * vec4(position, 1.0);
  vWorldPos = worldPos.xyz;
  vWorldNormal = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;

// -----------------------------------------------------------------------------
// 1. FX_EnergyCurtain* — Blazing Golden-Amber Ascending Light Curtains
//    (True linear HDR colors; homage to trailer 00:22, 00:26, 00:33, 00:53)
// -----------------------------------------------------------------------------
const ENERGY_CURTAIN_FRAG = /* glsl */ `
uniform float uTime;
uniform float uMinY;
uniform float uMaxY;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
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

void main() {
  float span = max(uMaxY - uMinY, 0.5);
  float h = clamp((vWorldPos.y - uMinY) / span, 0.0, 1.0);

  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float ndotv = abs(dot(N, V));
  float viewFade = smoothstep(0.05, 0.40, ndotv);

  // Soft side taper when mesh has UVs (prevents hard rectangular billboard edges)
  float sideTaper = smoothstep(0.0, 0.14, vUv.x) * smoothstep(1.0, 0.86, vUv.x);
  // If mesh had no UVs (vUv.x == 0 everywhere), keep sideTaper at 1.0
  sideTaper = mix(1.0, sideTaper, step(0.001, vUv.x + vUv.y));

  float horiz = vWorldPos.x * 0.42 + vWorldPos.z * 0.42;

  // Crisp rising vertical light rays & streaks
  float streak1 = noise2(vec2(horiz * 2.4, h * 2.4 - uTime * 0.55));
  float streak2 = noise2(vec2(horiz * 6.2 + 4.1, h * 4.0 - uTime * 1.15));
  float fineRays = pow(0.5 + 0.5 * sin(horiz * 8.0 + streak1 * 2.5), 3.0);
  float rays = clamp(streak1 * 0.48 + streak2 * 0.42 + fineRays * 0.55, 0.0, 1.5);

  // Crystalline pixel/diamond shimmer near base contour (trailer 00:53)
  vec2 cell = floor(vec2(horiz * 4.8, h * 18.0 - uTime * 1.4));
  float sparkle = step(0.84, hash21(cell)) * smoothstep(0.48, 0.03, h);

  float baseBlaze = exp(-h * 7.5);
  float verticalFade = smoothstep(1.0, 0.10, h) * smoothstep(0.0, 0.03, h);
  float pulse = 0.90 + 0.10 * sin(uTime * 2.6 + horiz * 0.5);

  // Rich linear fiery amber-gold (#ff9c28 -> #fff0b0) so Citadel crown blazes without clipping white
  vec3 coreWhite = vec3(1.95, 1.32, 0.36);
  vec3 warmGold  = vec3(1.28, 0.46, 0.045);
  vec3 softAmber = vec3(0.72, 0.20, 0.025);

  vec3 col = mix(warmGold, softAmber, smoothstep(0.12, 0.90, h));
  col *= (0.48 + 0.82 * rays);
  col += coreWhite * (baseBlaze * 0.86 + sparkle * 0.62);

  float alpha = (verticalFade * (0.24 + 0.48 * rays) + baseBlaze * 0.58 + sparkle * 0.28)
              * mix(0.45, 1.0, viewFade) * sideTaper;

  gl_FragColor = vec4(col * pulse, clamp(alpha, 0.0, 0.92));
}
`;

// -----------------------------------------------------------------------------
// 2. FX_VioletRift* — Crackling Electric Purple-Magenta Dimensional Fracture
// -----------------------------------------------------------------------------
const VIOLET_RIFT_FRAG = /* glsl */ `
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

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

float ridge(vec2 p) {
  return 1.0 - abs(noise2(p) * 2.0 - 1.0);
}

void main() {
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 2.0);

  vec2 p = vec2(vWorldPos.x * 0.65 + vWorldPos.z * 0.65, vWorldPos.y * 0.9 + vWorldPos.z * 0.35);

  float warp = noise2(p * 1.15 + vec2(uTime * 0.35, -uTime * 0.55));
  float vein1 = pow(ridge(p * 1.85 + vec2(warp * 1.6, -uTime * 0.85)), 6.0);
  float vein2 = pow(ridge(p * 3.80 - vec2(warp * 1.2, uTime * 1.35)), 7.0);
  float plasma = noise2(p * 1.4 - vec2(0.0, uTime * 0.45));
  float crackle = clamp(vein1 * 1.2 + vein2 * 0.95, 0.0, 1.5);

  float pulse = 0.88 + 0.12 * sin(uTime * 4.5 + p.x * 1.4 + p.y * 2.1);

  // Rich dark dimensional void + electric saturated violet + razor-bright magenta-white lightning veins
  vec3 voidIndigo = vec3(0.032, 0.005, 0.085);
  vec3 violetGlow = vec3(0.48, 0.055, 0.98);
  vec3 hotMagenta = vec3(1.85, 0.58, 2.25);

  vec3 col = mix(voidIndigo, violetGlow, plasma * 0.65 + fresnel * 0.5);
  col += hotMagenta * crackle * 0.95;
  col += violetGlow * fresnel * 0.55;

  float alpha = clamp(0.55 + plasma * 0.22 + crackle * 0.45 + fresnel * 0.3, 0.0, 0.95);
  gl_FragColor = vec4(col * pulse, alpha);
}
`;

// -----------------------------------------------------------------------------
// 3. FX_GoldenCrack* — Molten Gold Glowing Fracture Veins
// -----------------------------------------------------------------------------
const GOLDEN_CRACK_FRAG = /* glsl */ `
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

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
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 1.8);

  vec2 p = vec2(vWorldPos.x * 0.65 + vWorldPos.z * 0.65, vWorldPos.y * 0.85 + vWorldPos.x * 0.3);
  float flow = noise2(p * 2.2 - vec2(uTime * 0.5, uTime * 0.7));
  float ridge = pow(1.0 - abs(noise2(p * 3.8 + vec2(flow * 1.4, -uTime * 0.6)) * 2.0 - 1.0), 5.0);
  float wave = 0.84 + 0.16 * sin(uTime * 3.1 - (vWorldPos.x + vWorldPos.z) * 0.35);

  vec3 deepAmber  = vec3(0.42, 0.11, 0.012);
  vec3 moltenGold = vec3(1.08, 0.50, 0.06);
  vec3 whiteHot   = vec3(2.15, 1.55, 0.55);

  vec3 col = mix(deepAmber, moltenGold, flow * 0.72 + 0.28);
  col += whiteHot * (ridge * 0.90 + fresnel * 0.25);

  gl_FragColor = vec4(col * wave, 0.95);
}
`;

// -----------------------------------------------------------------------------
// 4. FX_HoloGlobe* — Crisp Animated Holographic Cyan Grid-Sphere (Trailer 00:48)
// -----------------------------------------------------------------------------
const HOLO_GLOBE_FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uWorldCenter;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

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
  vec3 rel = normalize(vWorldPos - uWorldCenter);
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 2.2);

  float lon = atan(rel.x, rel.z) + uTime * 0.42;
  float lat = asin(clamp(rel.y, -1.0, 1.0));

  float lonLines = smoothstep(0.92, 0.985, abs(cos(lon * 6.0)));
  float latLines = smoothstep(0.93, 0.985, abs(cos(lat * 6.0)));
  float grid = max(lonLines, latLines);

  float land = smoothstep(0.50, 0.65, noise2(vec2(lon * 2.2, lat * 3.1)));
  float scan = 0.72 + 0.28 * sin(rel.y * 55.0 - uTime * 5.0);
  float sweep = exp(-abs(rel.y - sin(uTime * 0.9) * 0.85) * 16.0);

  // Rich true-linear cyan so grid lines & continents stay razor-crisp!
  vec3 deepCyan  = vec3(0.012, 0.14, 0.24);
  vec3 holoCyan  = vec3(0.08, 0.82, 1.18);
  vec3 brightRim = vec3(0.45, 1.45, 1.75);

  vec3 col = deepCyan * (0.45 + 0.55 * land);
  col += holoCyan * (grid * 0.90 + land * 0.35);
  col += brightRim * (fresnel * 0.85 + sweep * 0.65);
  col *= scan;

  float alpha = clamp(0.32 + grid * 0.45 + land * 0.20 + fresnel * 0.55 + sweep * 0.28, 0.0, 0.92);
  gl_FragColor = vec4(col, alpha);
}
`;

// -----------------------------------------------------------------------------
// 5. FX_BioPod* — Translucent Glowing Cyan-Aqua Glass Cylinder
// -----------------------------------------------------------------------------
const BIO_POD_FRAG = /* glsl */ `
uniform float uTime;
uniform float uMinY;
uniform float uMaxY;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

void main() {
  float span = max(uMaxY - uMinY, 0.5);
  float h = clamp((vWorldPos.y - uMinY) / span, 0.0, 1.0);

  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 2.2);

  float angle = atan(vWorldNormal.x, vWorldNormal.z);
  float helix = pow(0.5 + 0.5 * sin(angle * 3.0 + h * 14.0 - uTime * 2.2), 5.0);

  vec2 bubbleGrid = vec2(angle * 5.0, h * 12.0 - uTime * 0.85);
  vec2 cell = floor(bubbleGrid);
  vec2 fracCell = fract(bubbleGrid) - 0.5;
  float rnd = hash21(cell);
  float bubble = step(0.72, rnd) * smoothstep(0.24, 0.05, length(fracCell));

  float rimBands = exp(-h * 11.0) + exp(-(1.0 - h) * 11.0);

  vec3 aquaTint = vec3(0.032, 0.26, 0.34);
  vec3 cyanGlow = vec3(0.16, 1.05, 1.25);

  vec3 col = aquaTint * 0.65 + cyanGlow * (fresnel * 0.85 + helix * 0.26 + bubble * 0.72 + rimBands * 0.55);
  float alpha = clamp(0.14 + fresnel * 0.44 + helix * 0.12 + bubble * 0.34 + rimBands * 0.32, 0.0, 0.78);
  gl_FragColor = vec4(col, alpha);
}
`;

// -----------------------------------------------------------------------------
// 6. FX_WarpPad* — Swirling Purple & Gold Nightcrawler Dimensional Vortex Disc
//    Uses world-space XZ radial coordinates so ANY orientation/export works 100%!
// -----------------------------------------------------------------------------
const WARP_PAD_FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uWorldCenter;
uniform float uRadius;

varying vec3 vWorldPos;

void main() {
  vec2 delta = (vWorldPos.xz - uWorldCenter.xz) / max(uRadius, 0.5);
  float r = length(delta);
  float angle = atan(delta.y, delta.x);

  float spiral1 = 0.5 + 0.5 * sin(angle * 4.0 - r * 11.0 + uTime * 3.8);
  float spiral2 = 0.5 + 0.5 * sin(angle * 6.0 + r * 7.5 - uTime * 2.4);
  float rings = 0.5 + 0.5 * sin(r * 16.0 - uTime * 4.5);

  float outerRing = smoothstep(1.02, 0.86, r) * smoothstep(0.68, 0.84, r);
  float innerEye  = exp(-r * r * 9.0);
  float discMask  = smoothstep(1.04, 0.88, r);

  vec3 deepPurple = vec3(0.10, 0.015, 0.28);
  vec3 neonViolet = vec3(0.75, 0.12, 1.48);
  vec3 starGold   = vec3(1.85, 1.18, 0.28);

  vec3 col = mix(deepPurple, neonViolet, spiral1 * 0.65 + rings * 0.35);
  col += starGold * (innerEye * 1.15 + outerRing * spiral2 * 0.75);
  col += neonViolet * outerRing * 0.85;

  float pulse = 0.88 + 0.12 * sin(uTime * 4.2);
  float alpha = discMask * clamp(0.62 + outerRing * 0.38 + innerEye * 0.40 + spiral1 * 0.22, 0.0, 0.96);
  gl_FragColor = vec4(col * pulse, alpha);
}
`;

// -----------------------------------------------------------------------------
// 7. Volumetric-Style Additive God-Ray Light Shafts (Citadel & Golden Dome)
// -----------------------------------------------------------------------------
const GOD_RAY_VERT = /* glsl */ `
varying vec2 vUv;
varying vec3 vWorldPos;
varying vec3 vWorldNormal;

void main() {
  vUv = uv;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorldPos = wp.xyz;
  vWorldNormal = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

const GOD_RAY_FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uColorBase;
uniform vec3 uColorTop;
uniform float uIntensity;
uniform float uSeed;

varying vec2 vUv;
varying vec3 vWorldPos;
varying vec3 vWorldNormal;

void main() {
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float edgeFade = pow(abs(dot(N, V)), 0.85);

  float xEdge = smoothstep(0.0, 0.30, vUv.x) * smoothstep(1.0, 0.70, vUv.x);
  float yFade = smoothstep(0.0, 0.14, vUv.y) * smoothstep(1.0, 0.08, vUv.y);

  float s1 = 0.5 + 0.5 * sin(vUv.x * 18.0 + uSeed + uTime * 0.4);
  float s2 = 0.5 + 0.5 * sin(vUv.x * 34.0 - uSeed * 2.1 - uTime * 0.75);
  float upWave = 0.82 + 0.18 * sin(vUv.y * 8.0 - uTime * 1.4 + uSeed);
  float streaks = 0.50 + 0.34 * s1 + 0.24 * s2;

  vec3 col = mix(uColorBase, uColorTop, smoothstep(0.0, 0.85, vUv.y));
  float alpha = xEdge * yFade * edgeFade * streaks * upWave * uIntensity;
  if (alpha < 0.002) discard;

  gl_FragColor = vec4(col * alpha, alpha);
}
`;

function createGodRayCluster(scene, disposables, animatedUniforms) {
  const group = new THREE.Group();
  group.name = 'FX_VolumetricGodRays';

  const makeShaft = ({ pos, width, height, rotY, tiltZ, colorBase, colorTop, intensity, seed }) => {
    const uniforms = {
      uTime: { value: 0 },
      uColorBase: { value: new THREE.Color(...colorBase) },
      uColorTop: { value: new THREE.Color(...colorTop) },
      uIntensity: { value: intensity },
      uSeed: { value: seed },
    };
    const geo = new THREE.PlaneGeometry(width, height);
    const mat = new THREE.ShaderMaterial({
      vertexShader: GOD_RAY_VERT,
      fragmentShader: GOD_RAY_FRAG,
      uniforms,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(pos[0], pos[1], pos[2]);
    mesh.rotation.y = rotY;
    mesh.rotation.z = tiltZ;
    mesh.renderOrder = 6;
    group.add(mesh);
    disposables.push(geo, mat);
    animatedUniforms.push(uniforms);
  };

  // True-linear warm fiery amber-gold god-rays crowning Central Citadel Spire (0, 42, -44)
  const citadelShafts = [
    { pos: [0,   64, -44], width: 28, height: 64, rotY: 0.0,   tiltZ: 0.0,   colorBase: [1.22, 0.50, 0.07], colorTop: [0.62, 0.18, 0.03], intensity: 0.23, seed: 0.4 },
    { pos: [0,   64, -44], width: 28, height: 64, rotY: 1.05,  tiltZ: 0.02,  colorBase: [1.22, 0.50, 0.07], colorTop: [0.62, 0.18, 0.03], intensity: 0.21, seed: 2.1 },
    { pos: [0,   64, -44], width: 26, height: 64, rotY: 2.10,  tiltZ: -0.02, colorBase: [1.14, 0.45, 0.06], colorTop: [0.56, 0.16, 0.03], intensity: 0.20, seed: 4.3 },
    { pos: [5,   58, -41], width: 16, height: 52, rotY: 0.52,  tiltZ: -0.04, colorBase: [1.35, 0.62, 0.10], colorTop: [0.68, 0.22, 0.04], intensity: 0.20, seed: 6.7 },
    { pos: [-5,  56, -42], width: 16, height: 50, rotY: -0.52, tiltZ: 0.04,  colorBase: [1.10, 0.42, 0.08], colorTop: [0.50, 0.12, 0.44], intensity: 0.19, seed: 8.9 },
    // Violet rift veil rising off the West Gothic edge of the Citadel
    { pos: [-14, 38, -42], width: 15, height: 34, rotY: 0.35,  tiltZ: 0.06,  colorBase: [0.62, 0.12, 1.15], colorTop: [0.22, 0.05, 0.52], intensity: 0.22, seed: 11.2 },
  ];

  // Golden sunlit god-rays rising from the Shattering Golden Dome (74, 18, -18)
  const domeShafts = [
    { pos: [74, 38, -18], width: 26, height: 42, rotY: 0.2,  tiltZ: -0.03, colorBase: [1.10, 0.56, 0.12], colorTop: [0.55, 0.22, 0.05], intensity: 0.22, seed: 14.1 },
    { pos: [74, 38, -18], width: 26, height: 42, rotY: 1.77, tiltZ: 0.03,  colorBase: [1.10, 0.56, 0.12], colorTop: [0.55, 0.22, 0.05], intensity: 0.20, seed: 16.8 },
    { pos: [72, 34, -16], width: 16, height: 34, rotY: 0.95, tiltZ: -0.05, colorBase: [1.28, 0.72, 0.18], colorTop: [0.62, 0.28, 0.07], intensity: 0.20, seed: 19.4 },
  ];

  for (const cfg of citadelShafts) makeShaft(cfg);
  for (const cfg of domeShafts) makeShaft(cfg);

  scene.add(group);
  return group;
}

export function createEnergyShaderSystem(scene) {
  const animatedUniforms = [];
  const floatingShards = [];
  const holoRings = [];
  const disposables = [];
  const upgradedMeshes = new WeakSet();
  const worldBox = new THREE.Box3();
  const worldCenter = new THREE.Vector3();
  const worldSize = new THREE.Vector3();

  const godRaysGroup = createGodRayCluster(scene, disposables, animatedUniforms);

  function registerFloatingShard(mesh) {
    if (!mesh.geometry) return;
    mesh.geometry.computeBoundingBox();
    const bb = mesh.geometry.boundingBox;
    // Re-center pivot if vertices were baked in world space so tilt/bob pivots cleanly around shard center!
    if (bb) {
      const center = new THREE.Vector3();
      bb.getCenter(center);
      if (center.lengthSq() > 0.09) {
        mesh.geometry = mesh.geometry.clone();
        mesh.geometry.translate(-center.x, -center.y, -center.z);
        mesh.position.add(center);
        disposables.push(mesh.geometry);
      }
    }

    const seed =
      Math.abs(Math.sin(mesh.position.x * 12.9898 + mesh.position.y * 78.233 + mesh.position.z * 37.719) * 43758.5453) %
      1;
    floatingShards.push({
      mesh,
      baseY: mesh.position.y,
      baseRotX: mesh.rotation.x,
      baseRotY: mesh.rotation.y,
      baseRotZ: mesh.rotation.z,
      amp: 0.28 + seed * 0.36,
      speed: 0.75 + seed * 0.65,
      phase: seed * Math.PI * 2,
      tiltAmp: 0.05 + seed * 0.07,
    });
  }

  function addHoloOrbitRings(parentMesh, localCenter, radius) {
    const ringMat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(0.18, 1.05, 1.45),
      transparent: true,
      opacity: 0.72,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const r1Geo = new THREE.TorusGeometry(radius * 1.28, Math.max(0.03, radius * 0.02), 8, 48);
    const r2Geo = new THREE.TorusGeometry(radius * 1.46, Math.max(0.025, radius * 0.015), 8, 48);
    const r1 = new THREE.Mesh(r1Geo, ringMat);
    const r2 = new THREE.Mesh(r2Geo, ringMat);
    r1.position.copy(localCenter);
    r2.position.copy(localCenter);
    r1.rotation.set(Math.PI * 0.35, 0.2, 0.0);
    r2.rotation.set(-Math.PI * 0.28, 0.0, 0.4);
    parentMesh.add(r1, r2);
    holoRings.push(
      { mesh: r1, speedX: 0.18, speedY: 0.55, speedZ: 0.12 },
      { mesh: r2, speedX: -0.22, speedY: -0.38, speedZ: 0.25 }
    );
    disposables.push(ringMat, r1Geo, r2Geo);
  }

  function enhanceLoadedScene(rootObject) {
    if (!rootObject) return;
    rootObject.updateMatrixWorld(true);

    rootObject.traverse((node) => {
      if (!node.isMesh) return;
      if (upgradedMeshes.has(node)) return;

      const name = node.name || '';
      const upper = name.toUpperCase();

      if (upper.startsWith('COL_ONLY_')) {
        node.visible = false;
        node.castShadow = false;
        node.receiveShadow = false;
        return;
      }

      // 1. FX_EnergyCurtain*
      if (upper.startsWith('FX_ENERGYCURTAIN')) {
        upgradedMeshes.add(node);
        worldBox.setFromObject(node);
        const uniforms = {
          uTime: { value: 0 },
          uMinY: { value: isFinite(worldBox.min.y) ? worldBox.min.y : 0 },
          uMaxY: { value: isFinite(worldBox.max.y) ? worldBox.max.y : 20 },
        };
        const mat = new THREE.ShaderMaterial({
          name: 'FX_EnergyCurtainMat',
          vertexShader: COMMON_FX_VERT,
          fragmentShader: ENERGY_CURTAIN_FRAG,
          uniforms,
          transparent: true,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
          side: THREE.DoubleSide,
        });
        node.material = mat;
        node.castShadow = false;
        node.receiveShadow = false;
        node.renderOrder = 5;
        animatedUniforms.push(uniforms);
        disposables.push(mat);
        return;
      }

      // 2. FX_VioletRift*
      if (upper.startsWith('FX_VIOLETRIFT')) {
        upgradedMeshes.add(node);
        const uniforms = { uTime: { value: 0 } };
        const mat = new THREE.ShaderMaterial({
          name: 'FX_VioletRiftMat',
          vertexShader: COMMON_FX_VERT,
          fragmentShader: VIOLET_RIFT_FRAG,
          uniforms,
          transparent: true,
          depthWrite: false,
          side: THREE.DoubleSide,
        });
        node.material = mat;
        node.castShadow = false;
        node.receiveShadow = false;
        node.renderOrder = 4;
        animatedUniforms.push(uniforms);
        disposables.push(mat);
        return;
      }

      // 3. FX_GoldenCrack*
      if (upper.startsWith('FX_GOLDENCRACK')) {
        upgradedMeshes.add(node);
        const uniforms = { uTime: { value: 0 } };
        const mat = new THREE.ShaderMaterial({
          name: 'FX_GoldenCrackMat',
          vertexShader: COMMON_FX_VERT,
          fragmentShader: GOLDEN_CRACK_FRAG,
          uniforms,
          transparent: true,
          side: THREE.DoubleSide,
        });
        node.material = mat;
        node.castShadow = false;
        node.receiveShadow = false;
        node.renderOrder = 3;
        animatedUniforms.push(uniforms);
        disposables.push(mat);
        return;
      }

      // 4. FX_HoloGlobe*
      if (upper.startsWith('FX_HOLOGLOBE')) {
        upgradedMeshes.add(node);
        worldBox.setFromObject(node);
        worldBox.getCenter(worldCenter);
        worldBox.getSize(worldSize);
        const radius = Math.max(worldSize.x, worldSize.y, worldSize.z) * 0.5 || 1.8;

        node.geometry.computeBoundingBox();
        const localCenter = new THREE.Vector3();
        if (node.geometry.boundingBox) {
          node.geometry.boundingBox.getCenter(localCenter);
        }

        const uniforms = {
          uTime: { value: 0 },
          uWorldCenter: { value: worldCenter.clone() },
        };
        const mat = new THREE.ShaderMaterial({
          name: 'FX_HoloGlobeMat',
          vertexShader: COMMON_FX_VERT,
          fragmentShader: HOLO_GLOBE_FRAG,
          uniforms,
          transparent: true,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
          side: THREE.DoubleSide,
        });
        node.material = mat;
        node.castShadow = false;
        node.receiveShadow = false;
        node.renderOrder = 5;
        animatedUniforms.push(uniforms);
        disposables.push(mat);
        addHoloOrbitRings(node, localCenter, radius);
        return;
      }

      // 5. FX_BioPod*
      if (upper.startsWith('FX_BIOPOD')) {
        upgradedMeshes.add(node);
        worldBox.setFromObject(node);
        const uniforms = {
          uTime: { value: 0 },
          uMinY: { value: isFinite(worldBox.min.y) ? worldBox.min.y : 0 },
          uMaxY: { value: isFinite(worldBox.max.y) ? worldBox.max.y : 4 },
        };
        const mat = new THREE.ShaderMaterial({
          name: 'FX_BioPodMat',
          vertexShader: COMMON_FX_VERT,
          fragmentShader: BIO_POD_FRAG,
          uniforms,
          transparent: true,
          depthWrite: false,
          side: THREE.DoubleSide,
        });
        node.material = mat;
        node.castShadow = false;
        node.receiveShadow = false;
        node.renderOrder = 4;
        animatedUniforms.push(uniforms);
        disposables.push(mat);
        return;
      }

      // 6. FX_FloatingShard*
      if (upper.startsWith('FX_FLOATINGSHARD')) {
        upgradedMeshes.add(node);
        registerFloatingShard(node);
        node.castShadow = true;
        node.receiveShadow = true;
        return;
      }

      // 7. FX_WarpPad*
      if (upper.startsWith('FX_WARPPAD')) {
        upgradedMeshes.add(node);
        worldBox.setFromObject(node);
        worldBox.getCenter(worldCenter);
        worldBox.getSize(worldSize);
        const radius = Math.max(worldSize.x, worldSize.z) * 0.5 || 1.6;

        const uniforms = {
          uTime: { value: 0 },
          uWorldCenter: { value: worldCenter.clone() },
          uRadius: { value: radius },
        };
        const mat = new THREE.ShaderMaterial({
          name: 'FX_WarpPadMat',
          vertexShader: COMMON_FX_VERT,
          fragmentShader: WARP_PAD_FRAG,
          uniforms,
          transparent: true,
          depthWrite: false,
          side: THREE.DoubleSide,
        });
        node.material = mat;
        node.castShadow = false;
        node.receiveShadow = false;
        node.renderOrder = 4;
        animatedUniforms.push(uniforms);
        disposables.push(mat);
        return;
      }

      if (!upper.startsWith('VIS_SKYLINE') && !upper.startsWith('FX_')) {
        node.castShadow = true;
        node.receiveShadow = true;
      } else if (upper.startsWith('VIS_SKYLINE')) {
        node.castShadow = false;
        node.receiveShadow = false;
      }
    });
  }

  return {
    enhanceLoadedScene,
    update(dt, elapsed) {
      for (let i = 0; i < animatedUniforms.length; i++) {
        animatedUniforms[i].uTime.value = elapsed;
      }

      for (let i = 0; i < floatingShards.length; i++) {
        const s = floatingShards[i];
        const t = elapsed * s.speed + s.phase;
        s.mesh.position.y = s.baseY + Math.sin(t) * s.amp;
        s.mesh.rotation.x = s.baseRotX + Math.sin(t * 0.72) * s.tiltAmp;
        s.mesh.rotation.z = s.baseRotZ + Math.cos(t * 0.58) * s.tiltAmp;
        s.mesh.rotation.y = s.baseRotY + Math.sin(t * 0.35) * (s.tiltAmp * 1.4);
      }

      for (let i = 0; i < holoRings.length; i++) {
        const r = holoRings[i];
        r.mesh.rotation.x += r.speedX * dt;
        r.mesh.rotation.y += r.speedY * dt;
        r.mesh.rotation.z += r.speedZ * dt;
      }
    },
    dispose() {
      for (let i = 0; i < disposables.length; i++) {
        disposables[i].dispose();
      }
      scene.remove(godRaysGroup);
    },
  };
}
