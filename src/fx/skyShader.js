import * as THREE from 'three';

const SKY_VERTEX_SHADER = /* glsl */ `
varying vec3 vWorldPos;

void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPos = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;

const SKY_FRAGMENT_SHADER = /* glsl */ `
uniform float uTime;
uniform float uFissureIntensity;

varying vec3 vWorldPos;

// Fast 2D hash & value noise (lean for integrated GPU)
float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise2D(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm3(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 3; i++) {
    v += a * noise2D(p);
    p = rot * p * 2.05 + vec2(17.1, 31.7);
    a *= 0.5;
  }
  return v;
}

// Sharp angular piecewise zig-zag for the Incursion sky lightning fissure
// Direct tribute to the bold angular lightning tear in the trailer!
float zigzag(float t) {
  float tri1 = abs(fract(t * 0.55 + 0.12) * 2.0 - 1.0) - 0.5;
  float tri2 = abs(fract(t * 1.25 + 0.41) * 2.0 - 1.0) - 0.5;
  float tri3 = abs(fract(t * 2.85 + 0.19) * 2.0 - 1.0) - 0.5;
  return tri1 * 0.15 + tri2 * 0.062 + tri3 * 0.024;
}

void main() {
  vec3 dir = normalize(vWorldPos);
  float y = dir.y;
  float absY = max(y, 0.0);

  float azimuth = atan(dir.x, -dir.z); // 0 at -Z (North hero vista)
  float horizonMask = smoothstep(-0.07, 0.05, y);

  // -------------------------------------------------------
  // 1. CENTER INCURSION SKY-FISSURE GEOMETRY (X ≈ 0)
  // -------------------------------------------------------
  float fissureArc = smoothstep(-0.42, 0.35, -dir.z + absY * 0.65);
  float fissureHeightMask = smoothstep(-0.02, 0.06, y) * smoothstep(0.99, 0.72, absY * 0.45 + max(dir.z, 0.0) * 0.75);

  float zig = zigzag(y * 3.1 + dir.z * 0.3) + 0.009 * sin(y * 22.0 - uTime * 2.8);
  float heroBend = sin(y * 4.8 - 0.55) * 0.036 * smoothstep(0.05, 0.65, y);
  float crackCenter = zig + heroBend;

  float seamDelta = dir.x - crackCenter;
  float seamDist = abs(seamDelta);

  // Reality split factor: 0.0 = West Emerald/Violet, 1.0 = East Golden/Apricot
  float sideMix = smoothstep(-0.09, 0.09, seamDelta);

  // -------------------------------------------------------
  // 2. WEST SKY (TRUE LINEAR SPACE): Deep Emerald-Teal Twilight + Violet Nebula
  //    #0c2a32 -> #1e4d52 -> #46736c converted to linear RGB
  // -------------------------------------------------------
  vec3 westZenith  = vec3(0.005, 0.024, 0.036); // #0c2a32 deep cosmic emerald twilight
  vec3 westMid     = vec3(0.016, 0.074, 0.086); // #1e4d52 stormy emerald-teal
  vec3 westHorizon = vec3(0.068, 0.168, 0.152); // #46736c misty jade horizon
  vec3 westBelow   = vec3(0.012, 0.034, 0.040);

  vec3 westSky = mix(westHorizon, westMid, smoothstep(0.0, 0.28, absY));
  westSky = mix(westSky, westZenith, smoothstep(0.24, 0.80, absY));
  westSky = mix(westBelow, westSky, horizonMask);

  // Swirling luminous cosmic violet-teal nebula clouds overhead on West
  vec2 nebulaUV = vec2(azimuth * 1.9, y * 3.4) + vec2(uTime * 0.008, -uTime * 0.004);
  float nebWarp = fbm3(nebulaUV * 1.45);
  float neb = fbm3(nebulaUV * 2.15 + vec2(nebWarp * 1.65, -nebWarp * 1.25));
  float nebMask = smoothstep(0.36, 0.78, neb) * smoothstep(0.08, 0.44, y);
  vec3 violetNebula = vec3(0.145, 0.032, 0.280); // Rich luminous cosmic violet
  vec3 tealNebula   = vec3(0.026, 0.190, 0.175); // Luminous emerald nebula
  westSky += mix(tealNebula, violetNebula, smoothstep(0.34, 0.70, nebWarp)) * nebMask * 0.72;

  // Misty stormy cloud strata closer to horizon on West
  vec2 cloudUV_W = vec2(azimuth * 2.5 + uTime * 0.006, y * 6.8);
  float cloudsW = fbm3(cloudUV_W + vec2(0.0, nebWarp * 0.35));
  float cloudBandW = smoothstep(0.42, 0.76, cloudsW) * smoothstep(0.01, 0.14, y) * smoothstep(0.55, 0.18, y);
  westSky = mix(westSky, vec3(0.082, 0.185, 0.178), cloudBandW * 0.55);

  // Atmospheric emerald glow halo behind West Emerald Portal (-240, 125, -340)
  vec3 westPortalDir = normalize(vec3(-240.0, 125.0, -340.0));
  float wPortalGlow = pow(max(dot(dir, westPortalDir), 0.0), 9.0);
  westSky += vec3(0.032, 0.185, 0.165) * wPortalGlow * 0.75;

  // -------------------------------------------------------
  // 3. EAST SKY (TRUE LINEAR SPACE): Warm Golden-Apricot Sunset + Cumulus
  //    #2b1e34 -> #b85d38 -> #f4a852 -> #ffd384 converted to linear RGB (kept < 0.72 so no bloom washout)
  // -------------------------------------------------------
  vec3 eastZenith  = vec3(0.030, 0.016, 0.046); // #2b1e34 twilight plum zenith
  vec3 eastUpper   = vec3(0.285, 0.072, 0.030); // #b85d38 deep sunset terracotta
  vec3 eastLower   = vec3(0.540, 0.220, 0.056); // #f4a852 radiant sunset amber-gold
  vec3 eastHorizon = vec3(0.680, 0.390, 0.135); // #ffd384 glowing warm peach horizon
  vec3 eastBelow   = vec3(0.115, 0.055, 0.030);

  vec3 eastSky = mix(eastHorizon, eastLower, smoothstep(0.0, 0.16, absY));
  eastSky = mix(eastSky, eastUpper, smoothstep(0.14, 0.44, absY));
  eastSky = mix(eastSky, eastZenith, smoothstep(0.40, 0.86, absY));
  eastSky = mix(eastBelow, eastSky, horizonMask);

  // Soft painted sunlit cumulus cloud bands on East
  vec2 cloudUV_E = vec2(azimuth * 2.2 - uTime * 0.007, y * 5.8);
  float cBase = fbm3(cloudUV_E);
  float cDetail = fbm3(cloudUV_E * 2.4 + vec2(3.4, 1.2));
  float cumulus = smoothstep(0.40, 0.73, cBase * 0.68 + cDetail * 0.38);
  float cumulusBand = cumulus * smoothstep(0.02, 0.14, y) * smoothstep(0.56, 0.18, y);
  vec3 cloudLit   = vec3(0.72, 0.38, 0.14); // Warm sunlit apricot rim
  vec3 cloudShade = vec3(0.22, 0.068, 0.048); // Deep rose-terracotta cloud underside
  vec3 cumulusCol = mix(cloudShade, cloudLit, smoothstep(0.32, 0.72, cDetail));
  eastSky = mix(eastSky, cumulusCol, cumulusBand * 0.62);

  // Radiant golden atmospheric glow behind East Golden Ring Megastructure (240, 130, -340)
  vec3 eastPortalDir = normalize(vec3(240.0, 130.0, -340.0));
  float ePortalGlow = pow(max(dot(dir, eastPortalDir), 0.0), 7.5);
  eastSky += vec3(0.42, 0.19, 0.05) * ePortalGlow * 0.65;

  // -------------------------------------------------------
  // 4. BLEND REALITIES + CRISP COSMIC STARS
  // -------------------------------------------------------
  vec3 skyColor = mix(westSky, eastSky, sideMix);

  if (y > 0.15) {
    vec2 starGrid = floor(vec2(azimuth * 90.0, y * 140.0));
    float starRnd = hash21(starGrid);
    if (starRnd > 0.991) {
      vec2 starFrac = fract(vec2(azimuth * 90.0, y * 140.0)) - 0.5;
      float starDot = smoothstep(0.26, 0.0, length(starFrac));
      float twinkle = 0.55 + 0.45 * sin(uTime * 2.6 + starRnd * 90.0);
      float starVis = smoothstep(0.15, 0.50, y) * mix(1.0, 0.35, sideMix);
      skyColor += vec3(0.75, 0.88, 1.0) * starDot * twinkle * starVis * 0.65;
    }
  }

  // -------------------------------------------------------
  // 5. ANIMATED JAGGED LIGHTNING INCURSION SKY-FISSURE (HDR BLOOM!)
  // -------------------------------------------------------
  float pulse = 0.88 + 0.12 * sin(uTime * 3.4 - y * 9.0) + 0.06 * sin(uTime * 8.4 + y * 21.0);
  float crackVis = fissureArc * fissureHeightMask * uFissureIntensity;

  float widthProfile = mix(0.65, 1.25, smoothstep(0.02, 0.30, y) * smoothstep(0.95, 0.36, y));
  float crackNoise = noise2D(vec2(y * 18.0 - uTime * 1.4, seamDelta * 12.0));

  // Crisp razor-sharp blazing golden-white lightning core (> 1.0 HDR so ONLY the crack blooms!)
  float coreWidth = 0.0058 * widthProfile * (0.82 + 0.36 * crackNoise);
  float innerCore = smoothstep(coreWidth, coreWidth * 0.14, seamDist);

  // Tight fiery rim right around the crack
  float tightGlow = exp(-seamDist / (0.017 * widthProfile)) * (0.78 + 0.22 * crackNoise);

  // Subtle cosmic light scatter into nearby clouds: electric violet on West, warm amber on East
  float wideGlow = exp(-seamDist / (0.11 * widthProfile));
  float westEdge = wideGlow * smoothstep(0.05, -0.04, seamDelta);
  float eastEdge = wideGlow * smoothstep(-0.05, 0.04, seamDelta);

  // Branching jagged sparks flaking off near sharp fissure bends
  float branchOffset = seamDelta - 0.024 * sin(y * 17.0 + 1.1) * cos(y * 7.0);
  float branchLine = smoothstep(0.0036, 0.0006, abs(branchOffset))
                   * smoothstep(0.58, 0.85, noise2D(vec2(y * 11.0, uTime * 0.6)));

  vec3 coreColor   = vec3(2.40, 1.85, 0.92); // Blazing golden-white HDR lightning
  vec3 goldColor   = vec3(1.15, 0.44, 0.06); // Deep blazing solar amber
  vec3 violetColor = vec3(0.62, 0.10, 1.25); // Electric incursion violet

  vec3 fissureLight =
      coreColor * innerCore * 1.10
    + mix(violetColor, goldColor, smoothstep(-0.012, 0.012, seamDelta)) * tightGlow * 0.88
    + violetColor * westEdge * 0.24
    + goldColor * eastEdge * 0.24
    + mix(violetColor, coreColor, 0.60) * branchLine * 0.70;

  skyColor += fissureLight * crackVis * pulse;

  // Soft horizon atmospheric depth band harmonizing seamlessly with luminous FogExp2
  float mistBand = exp(-abs(y) * 14.0) * 0.38;
  vec3 horizonMistColor = mix(vec3(0.052, 0.162, 0.182), vec3(0.41, 0.225, 0.105), sideMix);
  skyColor = mix(skyColor, horizonMistColor, mistBand);

  gl_FragColor = vec4(skyColor, 1.0);
}
`;

export function createIncursionSky(scene) {
  const uniforms = {
    uTime: { value: 0 },
    uFissureIntensity: { value: 1.0 },
  };

  const material = new THREE.ShaderMaterial({
    name: 'IncursionSkyMaterial',
    vertexShader: SKY_VERTEX_SHADER,
    fragmentShader: SKY_FRAGMENT_SHADER,
    uniforms,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    toneMapped: true,
  });

  const geometry = new THREE.SphereGeometry(650, 48, 32);
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'FX_IncursionSkyDome';
  mesh.frustumCulled = false;
  mesh.renderOrder = -100;
  scene.add(mesh);

  return {
    mesh,
    uniforms,
    update(elapsed) {
      uniforms.uTime.value = elapsed;
    },
    dispose() {
      geometry.dispose();
      material.dispose();
      scene.remove(mesh);
    },
  };
}
