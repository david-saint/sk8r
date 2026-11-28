export const SPAWN_POINT = {
  position: [0, 0.5, 42],
  yaw: 0, // Facing -Z (straight toward Sunken Bowl, Dual Stairs, and Blazing Incursion Citadel)
};

export const LANDMARKS = [
  {
    key: '1',
    id: 'plaza',
    name: 'Incursion Plaza',
    zoneTitle: 'INCURSION SEAM',
    position: [0, 0.5, 42],
    yaw: 0,
  },
  {
    key: '2',
    id: 'manor',
    name: 'Gothic X-Manor',
    zoneTitle: 'GOTHIC X-MANOR',
    position: [-42, 0.5, 22],
    yaw: 0.48,
  },
  {
    key: '3',
    id: 'dome',
    name: 'Golden Dome',
    zoneTitle: 'SHATTERING GOLDEN DOME',
    position: [44, 3.9, 34],
    yaw: -0.42,
  },
  {
    key: '4',
    id: 'highway',
    name: 'Fractured Highway',
    zoneTitle: 'FRACTURED HIGHWAY',
    position: [-60, 16.8, -26],
    yaw: -0.22,
  },
  {
    key: '5',
    id: 'overpass',
    name: 'Street Overpass',
    zoneTitle: 'STREET OVERPASS',
    position: [0, 0.5, 86],
    yaw: 0,
  },
];

export const CHARACTER_CONFIGS = {
  volt: {
    id: 'volt',
    displayName: 'VOLT',
    tagline: 'SPEEDSTER // HOMING RAIL-SNAP & BOUNCE STOMP',
    accentHex: 0x38f2ff,
    secondaryHex: 0x2346e8,
    accentCss: '#38f2ff',
    trailHex: 0x38f2ff,
    bamfHex: 0x8f52ff,
    topSpeed: 29,
    boostSpeed: 44,
    accel: 34,
    ollieImpulse: 11.4,
    homingRange: 8.5,
    airAbilityName: 'HOMING RAIL-SNAP',
    specialAbilityName: 'BOUNCE STOMP',
    skaterGlb: 'assets/characters/volt_skater.glb',
    boardGlb: 'assets/characters/skateboard_volt.glb',
  },
  aero: {
    id: 'aero',
    displayName: 'AERO',
    tagline: 'SKY-SKATER // TWIN-TAIL GLIDE & JET ANKLET',
    accentHex: 0xffb838,
    secondaryHex: 0xf5a425,
    accentCss: '#ffb838',
    trailHex: 0xffb838,
    bamfHex: 0xffb838,
    topSpeed: 27.5,
    boostSpeed: 42,
    accel: 35,
    ollieImpulse: 11.8,
    glideGravity: 3.4,
    glideDuration: 2.8,
    airAbilityName: 'TWIN-TAIL GLIDE',
    specialAbilityName: 'JET ANKLET SLAM',
    skaterGlb: 'assets/characters/aero_skater.glb',
    boardGlb: 'assets/characters/skateboard_aero.glb',
  },
};

export const ENVIRONMENT_ASSETS = [
  { key: 'ground_plaza', url: 'assets/center/ground_plaza.glb', critical: true, shadow: true },
  { key: 'incursion_citadel', url: 'assets/center/incursion_citadel.glb', critical: false, shadow: true },
  { key: 'highway_ribbon', url: 'assets/center/highway_ribbon.glb', critical: false, shadow: true },
  { key: 'camper_rv', url: 'assets/center/camper_rv.glb', critical: false, shadow: true },
  { key: 'street_overpass', url: 'assets/center/street_overpass.glb', critical: false, shadow: true },
  { key: 'manor_estate', url: 'assets/west/manor_estate.glb', critical: false, shadow: true },
  { key: 'west_courtyard', url: 'assets/west/west_courtyard.glb', critical: false, shadow: true },
  { key: 'skyline_west', url: 'assets/west/skyline_west.glb', critical: false, shadow: false },
  { key: 'utopia_colonnade', url: 'assets/east/utopia_colonnade.glb', critical: false, shadow: true },
  { key: 'golden_dome', url: 'assets/east/golden_dome.glb', critical: false, shadow: true },
  { key: 'skyline_east', url: 'assets/east/skyline_east.glb', critical: false, shadow: false },
];

export const COLLECTIBLES_ASSET = 'assets/center/collectibles.glb';

export function getZoneInfo(pos) {
  const x = pos.x;
  const y = pos.y;
  const z = pos.z;

  if (y >= 11.5 && z <= -16) {
    return {
      zone: 'highway',
      title: 'FRACTURED HIGHWAY',
      subtitle: 'SKY-RIBBON CONVERGENCE',
      accent: '#38f2ff',
    };
  }

  if (z >= 52) {
    if (x < -10) {
      return {
        zone: 'west',
        title: 'METROPOLIS OVERPASS',
        subtitle: 'REALITY A — STREET PARK',
        accent: '#b44cff',
      };
    }
    if (x > 10) {
      return {
        zone: 'east',
        title: 'UTOPIAN BOULEVARD',
        subtitle: 'REALITY B — TRANSIT PARK',
        accent: '#ffb84d',
      };
    }
    return {
      zone: 'center',
      title: 'STREET OVERPASS',
      subtitle: 'DUAL-REALITY SKATE PARK',
      accent: '#ffcf54',
    };
  }

  if (x <= -22) {
    if (x <= -52 && z <= 12) {
      return {
        zone: 'west',
        title: 'GOTHIC X-MANOR',
        subtitle: 'REALITY A — EMERALD TWILIGHT',
        accent: '#b44cff',
      };
    }
    return {
      zone: 'west',
      title: 'X-ESTATE COURTYARD',
      subtitle: 'REALITY A — EMERALD TWILIGHT',
      accent: '#b44cff',
    };
  }

  if (x >= 22) {
    if (x >= 50 && z <= 12) {
      return {
        zone: 'east',
        title: 'SHATTERING GOLDEN DOME',
        subtitle: 'REALITY B — SOLAR HORIZON',
        accent: '#ffb84d',
      };
    }
    return {
      zone: 'east',
      title: 'SOLAR UTOPIA',
      subtitle: 'REALITY B — SOLAR HORIZON',
      accent: '#3be8ff',
    };
  }

  const distBowl = Math.hypot(x, z - 16);
  if (distBowl <= 13.5) {
    return {
      zone: 'center',
      title: 'INCURSION BOWL',
      subtitle: 'DIMENSIONAL EPICENTER',
      accent: '#ffcf54',
    };
  }

  return {
    zone: 'center',
    title: 'INCURSION SEAM',
    subtitle: 'COLLIDING REALITIES',
    accent: '#ffcf54',
  };
}
