"""Generate Reality A West Asset 3: skyline_west.glb (Distant Gritty Metropolis Skyline & Hero Slanted Tower)."""

import math
import os
import sys
import random
import bpy
from mathutils import Vector, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from west_common import (
    clear_scene,
    create_west_palette,
    ThreeMeshBuilder,
    to_bl,
    export_glb,
    inspect_glb,
)

OUT_PATH = "/home/saint/playground/sk8r/public/assets/west/skyline_west.glb"


def build_hero_slanted_tower(pal):
    """Build Iconic Hero Slanted-Cantilever Beveled Tower (Avengers-Style Homage) at (-210, 0, -210), Y=-15..195m+spire."""
    mb = ThreeMeshBuilder("VIS_SkylineW_HeroTower")
    # Build in local coordinates centered at (0, 0, 0) with hero emblem + helipad facing +Z,
    # then rotate so +Z faces directly toward the playable arena center (0, 0, 10) -> vector (+210, +220)!
    hx, hz = -210.0, -210.0
    yaw = math.atan2(210.0, 220.0)  # ~43.7 deg East of South (+Z)

    y_base = -65.0

    # --- Tier 1: Chamfered Stepped Base Monolith (Y = -15..62m) ---
    def octagon_rect(hw, hd, ch):
        return [
            (-hw + ch, -hd), (hw - ch, -hd),
            (hw, -hd + ch), (hw, hd - ch),
            (hw - ch, hd), (-hw + ch, hd),
            (-hw, hd - ch), (-hw, -hd + ch),
        ]

    # Tapered sleek faceted tower hull lofted from Y=-15 up to Y=158m
    hull_levels = [
        (y_base, 19.5, 16.5, 4.2),
        (42.0,   18.0, 15.2, 4.0),
        (58.0,   15.8, 13.6, 3.6),
        (108.0,  14.2, 12.2, 3.4),
        (146.0,  12.6, 11.2, 3.2),
        (158.0,  11.8, 10.6, 3.0),
    ]
    rings = []
    for (yl, hw, hd, ch) in hull_levels:
        pts = octagon_rect(hw, hd, ch)
        rings.append([(x, yl, z) for (x, z) in pts])
    mb.add_loft(rings, pal["sky_hero_hull"], closed_u=False, closed_v=True, cap_ends=True, smooth=False)

    # Slanted Dramatic Wedge Crown (Y = 158..195m):
    # Left side (-X) rises steeply to razor-sharp peak at Y=195.0m; right side (+X) slopes down to Y=162m!
    # Exact homage to skyline_00_00_03.jpg!
    pts_top_base = octagon_rect(11.8, 10.6, 3.0)
    ring_c0 = [(x, 158.0, z) for (x, z) in pts_top_base]
    ring_c1 = []
    for (x, z) in octagon_rect(9.8, 9.2, 2.5):
        # Linear slant across X: x=-9.8 -> Y=195.0, x=+9.8 -> Y=163.5
        t_x = (9.8 - x) / 19.6
        y_slant = 163.5 + 31.5 * t_x
        ring_c1.append((x, y_slant, z))
    mb.add_loft([ring_c0, ring_c1], pal["sky_hero_hull"], closed_u=False, closed_v=True, cap_ends=True, smooth=False)

    # Diagonal Metallic Structural Spine Ribs & Facade Corner Blades (gleaming cool steel)
    for sx in (-1, 1):
        # Vertical tapered chamfered outer fin blades
        mb.add_box(sx * 14.8, 52.0, 0.0, 2.6, 134.0, 4.8, pal["sky_hero_trim"], bevel=0.25)
        mb.add_box(sx * 12.4, 136.0, 0.0, 2.0, 56.0, 3.8, pal["sky_hero_trim"], bevel=0.20)
    # Dramatic diagonal front glazed atrium spine (slashing upward on +Z arena-facing facade!)
    mb.add_box(0.0, 82.0, 12.8, 10.5, 138.0, 1.8, pal["sky_glass"])
    for y_band in range(12, 146, 12):
        mb.add_box(0.0, float(y_band), 13.6, 12.4, 1.05, 0.9, pal["sky_hero_trim"])
    # Vertical illuminated cyan accent trim strips flanking the front atrium
    for sx in (-1, 1):
        mb.add_box(sx * 6.2, 82.0, 13.5, 0.65, 136.0, 0.75, pal["sky_win_cyan"])
        mb.add_box(sx * 12.0, 74.0, 9.2, 0.55, 118.0, 0.55, pal["sky_win_warm"])
    # Warm & cyan horizontal office window strips across side & upper faces
    for yw in range(18, 150, 9):
        mat_w = pal["sky_win_cyan"] if (yw // 9) % 3 == 0 else pal["sky_win_warm"]
        frac = max(0.0, (yw - 18.0) / 140.0)
        w_cur = 18.0 - 5.5 * frac
        d_cur = 15.0 - 4.0 * frac
        mb.add_box(0.0, float(yw), d_cur + 0.15, w_cur * 1.15, 1.35, 0.4, mat_w)
        mb.add_box(0.0, float(yw), -d_cur - 0.15, w_cur * 1.15, 1.35, 0.4, mat_w)
        mb.add_box(w_cur + 0.15, float(yw), 0.0, 0.4, 1.35, d_cur * 1.1, mat_w)
        mb.add_box(-w_cur - 0.15, float(yw), 0.0, 0.4, 1.35, d_cur * 1.1, mat_w)

    # --- ICONIC CANTILEVERED SKY-LANDING HELIPAD DECK (jutting right/forward at Y=153m!) ---
    # Positioned at local (+13.5, 153.0, +4.5) so it juts unmistakably in silhouette!
    px, py, pz = 13.5, 153.0, 4.5
    # Main wide cantilevered sleek bevelled disc (radius 13.8m)
    mb.add_cylinder(px, py - 1.6, pz, 11.2, 14.0, 1.6, 24, pal["sky_hero_trim"], smooth=True)
    mb.add_cylinder(px, py, pz, 14.0, 13.4, 1.1, 24, pal["sky_slate_light"], smooth=True)
    # Glowing cyan landing-pad perimeter light ring!
    mb.add_torus_band(px, py + 0.55, pz, 13.6, 0.55, 0.55, 24, pal["sky_win_cyan"], smooth=True)
    mb.add_torus_band(px, py + 1.12, pz, 8.6, 0.42, 0.16, 24, pal["sky_emblem"], smooth=True, bevel_profile=False)
    # Angled diagonal steel cantilever support struts under the helipad deck back into tower core
    for dz_s in (-3.8, 0.0, 3.8):
        mb.add_box(11.2, py - 8.2, pz + dz_s * 0.7, 13.5, 1.8, 1.4, pal["sky_hero_trim"], rot_euler=(0.0, 0.0, math.radians(48.0)))

    # --- ILLUMINATED HERO STYLIZED CHEVRON / "A" EMBLEM ON UPPER CROWN (+Z Arena-Facing Facade!) ---
    # Mounted cleanly on the slanted crown front at local Y=166..182m, Z=+10.4m!
    ex, ey, ez = -1.2, 173.5, 10.6
    # Outer partial circular glowing halo ring
    mb.add_torus_band(ex, ey, ez, 5.6, 0.72, 0.85, 24, pal["sky_emblem"], rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)
    # Bold geometric chevron / stylized "A" legs + crossbar
    mb.add_box(ex - 2.1, ey + 0.4, ez + 0.25, 1.45, 13.2, 0.95, pal["sky_emblem"], rot_euler=(0.0, 0.0, math.radians(-19.0)))
    mb.add_box(ex + 2.1, ey + 0.4, ez + 0.25, 1.45, 13.2, 0.95, pal["sky_emblem"], rot_euler=(0.0, 0.0, math.radians(19.0)))
    mb.add_box(ex + 0.2, ey - 1.5, ez + 0.30, 7.6, 1.35, 0.95, pal["sky_emblem"])

    # --- SOARING NEEDLE ANTENNA SPIRE ON HIGH CROWN PEAK (Y = 194..220m) ---
    mb.add_cylinder(-8.2, 193.0, 0.0, 1.25, 0.55, 8.0, 8, pal["sky_hero_trim"], smooth=True)
    mb.add_cylinder(-8.2, 201.0, 0.0, 0.48, 0.08, 19.0, 8, pal["sky_steel"], smooth=True)
    mb.add_sphere(-8.2, 220.2, 0.0, 0.95, 0.95, 0.95, 8, 6, pal["sky_beacon"], smooth=True)
    # Slanted roof glowing rim edge
    mb.add_box(0.0, 179.4, 9.3, 21.8, 0.75, 0.75, pal["sky_win_cyan"], rot_euler=(0.0, 0.0, math.radians(-58.0)))

    # Rotate & place at Three.js (-210, 0, -210)
    rot_m = Euler((0.0, yaw, 0.0), "YXZ").to_matrix()
    offset = Vector((hx, 0.0, hz))
    for v in mb.bm.verts:
        p3 = Vector((v.co.x, v.co.z, -v.co.y))
        p3 = rot_m @ p3 + offset
        v.co = to_bl(p3.x, p3.y, p3.z)
    mb.finalize()


def add_art_deco_tower(mb, win_mb, cx, cz, w, d, top_y, yaw, pal, rng):
    """Stepped Art-Deco NYC skyscraper (Empire State / Chrysler homage) with setbacks, ribs & spire."""
    y0 = -65.0
    h = top_y - y0
    rot_m = Euler((0.0, yaw, 0.0), "YXZ").to_matrix()
    body_mat = rng.choice([pal["sky_slate_dark"], pal["sky_slate_mid"], pal["sky_slate_light"]])
    trim_mat = pal["sky_steel"]
    win_mat = pal["sky_win_warm"] if rng.random() < 0.65 else pal["sky_win_cyan"]

    def put_box(target, lx, ly, lz, sx, sy, sz, mat):
        p = rot_m @ Vector((lx, ly, lz)) + Vector((cx, 0.0, cz))
        target.add_box(p.x, p.y, p.z, sx, sy, sz, mat, rot_euler=(0.0, yaw, 0.0))

    # 3 stepped setback tiers (keep visible upper architecture proportions crisp above Y=0!)
    vis_h = max(35.0, top_y)
    t1_top = vis_h * 0.48
    t2_top = vis_h * 0.78
    t3_top = vis_h * 0.94
    t4_h = vis_h * 0.06
    t1_h = t1_top - y0
    t2_h = t2_top - t1_top
    t3_h = t3_top - t2_top
    put_box(mb, 0.0, y0 + t1_h * 0.5, 0.0, w, t1_h, d, body_mat)
    put_box(mb, 0.0, t1_top + t2_h * 0.5, 0.0, w * 0.74, t2_h, d * 0.74, body_mat)
    put_box(mb, 0.0, t2_top + t3_h * 0.5, 0.0, w * 0.48, t3_h, d * 0.48, trim_mat)
    # Stepped pyramidal Art-Deco crown + needle spire
    y_crown = t3_top
    mb.add_cylinder(cx, y_crown, cz, w * 0.28, w * 0.06, t4_h + 6.0, 4, trim_mat, smooth=False, rot_euler=(0.0, yaw + math.pi * 0.25, 0.0))
    mb.add_cylinder(cx, y_crown + t4_h + 5.0, cz, 0.45, 0.08, 14.0 + rng.uniform(0.0, 12.0), 6, pal["sky_hero_trim"], smooth=False)
    # Glowing rooftop aerial beacon
    win_mb.add_sphere(cx, y_crown + t4_h + 19.0, cz, 0.85, 0.85, 0.85, 6, 4, pal["sky_beacon"], smooth=False)

    # Crisp segmented glowing window clusters (varied NYC architectural rhythm, no continuous zebra stripes!)
    n_bands = max(4, int(vis_h / 15.0))
    for i in range(1, n_bands):
        yw = 10.0 + i * ((t2_top - 14.0) / n_bands)
        if yw < t1_top - 3.0:
            bw, bd = w * 0.80, d * 0.80
            off_z, off_x = d * 0.5 + 0.18, w * 0.5 + 0.18
        else:
            bw, bd = w * 0.58, d * 0.58
            off_z, off_x = d * 0.37 + 0.18, w * 0.37 + 0.18
        if rng.random() < 0.72:
            for seg in (-0.30, 0.0, 0.30):
                if rng.random() < 0.58:
                    put_box(win_mb, seg * bw, yw, off_z, bw * 0.24, 1.35, 0.32, win_mat)
                if rng.random() < 0.52:
                    put_box(win_mb, off_x, yw, seg * bd, 0.32, 1.35, bd * 0.24, win_mat)
                if rng.random() < 0.45:
                    put_box(win_mb, -off_x, yw, seg * bd, 0.32, 1.35, bd * 0.24, win_mat)


def add_modern_glass_tower(mb, win_mb, cx, cz, w, d, top_y, yaw, pal, rng):
    """Slanted/beveled glass-steel skyscraper with X-braced or vertical steel ribs (skyline_00_00_03.jpg!)."""
    y0 = -65.0
    h = top_y - y0
    rot_m = Euler((0.0, yaw, 0.0), "YXZ").to_matrix()
    glass_mat = pal["sky_glass"] if rng.random() < 0.6 else pal["sky_slate_light"]
    rib_mat = pal["sky_hero_trim"] if rng.random() < 0.5 else pal["sky_steel"]
    win_mat = pal["sky_win_cyan"] if rng.random() < 0.55 else pal["sky_win_warm"]

    # Slanted-top lofted glass prism
    hw, hd = w * 0.5, d * 0.5
    slant = rng.uniform(8.0, 18.0) * rng.choice([-1.0, 1.0])
    ring_b = [(-hw, y0, -hd), (hw, y0, -hd), (hw, y0, hd), (-hw, y0, hd)]
    ring_t = [
        (-hw * 0.90, top_y + max(0.0, slant), -hd * 0.90),
        (hw * 0.90, top_y + max(0.0, -slant), -hd * 0.90),
        (hw * 0.90, top_y + max(0.0, -slant), hd * 0.90),
        (-hw * 0.90, top_y + max(0.0, slant), hd * 0.90),
    ]
    def xform(ring):
        out = []
        for (lx, ly, lz) in ring:
            p = rot_m @ Vector((lx, ly, lz)) + Vector((cx, 0.0, cz))
            out.append((p.x, p.y, p.z))
        return out
    mb.add_loft([xform(ring_b), xform(ring_t)], glass_mat, closed_u=False, closed_v=True, cap_ends=True, smooth=False)

    # Corner vertical steel frame mullions + glowing vertical light ribs
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = rot_m @ Vector((sx * hw * 0.96, y0 + h * 0.5, sz * hd * 0.96)) + Vector((cx, 0.0, cz))
            mb.add_box(p.x, p.y, p.z, 1.4, h, 1.4, rib_mat, rot_euler=(0.0, yaw, 0.0))

    # Segmented glowing window ribbons on modern glass towers (cleanly above ground Y=10..top_y-8)
    for frac in (0.14, 0.30, 0.48, 0.66, 0.84):
        yw = 10.0 + max(20.0, top_y - 18.0) * frac
        scale = 1.0 - 0.10 * max(0.0, (yw - y0) / max(1.0, h))
        for seg in (-0.28, 0.28):
            if rng.random() < 0.68:
                p = rot_m @ Vector((seg * w * scale, yw, hd * scale + 0.24)) + Vector((cx, 0.0, cz))
                win_mb.add_box(p.x, p.y, p.z, w * scale * 0.34, 1.45, 0.32, win_mat, rot_euler=(0.0, yaw, 0.0))
            if rng.random() < 0.62:
                p2 = rot_m @ Vector((hw * scale + 0.24, yw, seg * d * scale)) + Vector((cx, 0.0, cz))
                win_mb.add_box(p2.x, p2.y, p2.z, 0.32, 1.45, d * scale * 0.34, win_mat, rot_euler=(0.0, yaw, 0.0))

    # Optional rooftop spire mast
    if rng.random() < 0.55:
        mb.add_cylinder(cx, top_y + abs(slant) * 0.4, cz, 0.45, 0.10, 14.0, 6, rib_mat, smooth=False)


def add_midrise_with_watertower(mb, win_mb, cx, cz, w, d, top_y, yaw, pal, rng):
    """Classic gritty NYC mid-rise building with cornice parapet, penthouse & iconic rooftop water tower."""
    y0 = -65.0
    h = top_y - y0
    rot_m = Euler((0.0, yaw, 0.0), "YXZ").to_matrix()
    body_mat = rng.choice([pal["sky_slate_dark"], pal["sky_slate_mid"]])
    win_mat = pal["sky_win_warm"]

    def put_box(target, lx, ly, lz, sx, sy, sz, mat):
        p = rot_m @ Vector((lx, ly, lz)) + Vector((cx, 0.0, cz))
        target.add_box(p.x, p.y, p.z, sx, sy, sz, mat, rot_euler=(0.0, yaw, 0.0))

    put_box(mb, 0.0, y0 + h * 0.5, 0.0, w, h, d, body_mat)
    # Projecting cornice crown
    put_box(mb, 0.0, top_y - 1.2, 0.0, w + 1.6, 2.4, d + 1.6, pal["sky_slate_light"])
    # Rooftop mechanical bulkhead
    put_box(mb, -w * 0.18, top_y + 3.2, -d * 0.15, w * 0.38, 6.4, d * 0.36, pal["sky_slate_dark"])
    # Iconic NYC rooftop wooden/steel water tower on stilts!
    wx, wz = w * 0.22, d * 0.18
    p_wt = rot_m @ Vector((wx, top_y, wz)) + Vector((cx, 0.0, cz))
    mb.add_cylinder(p_wt.x, top_y, p_wt.z, 1.9, 1.3, 4.2, 6, pal["iron_dark"], smooth=False)
    mb.add_cylinder(p_wt.x, top_y + 4.0, p_wt.z, 2.4, 2.4, 4.6, 10, pal["sky_slate_light"], smooth=True)
    mb.add_cylinder(p_wt.x, top_y + 8.6, p_wt.z, 2.6, 0.15, 2.4, 10, pal["sky_steel"], smooth=True)

    # Segmented warm apartment/office windows on front & sides
    for yw in range(14, int(top_y) - 6, 15):
        for seg in (-0.26, 0.26):
            if rng.random() < 0.58:
                put_box(win_mb, seg * w, float(yw), d * 0.5 + 0.18, w * 0.28, 1.35, 0.32, win_mat)
            if rng.random() < 0.52:
                put_box(win_mb, w * 0.5 + 0.18, float(yw), seg * d, 0.32, 1.35, d * 0.28, win_mat)


def build_metropolis_skyline_arc(pal):
    """Build 42 dramatic NYC/Marvel skyline towers along West horizon arc (r=185..410m, X<-50, Z in [-360,360])."""
    rng = random.Random(2099)
    deco_mb = ThreeMeshBuilder("VIS_SkylineW_ArtDeco")
    mod_mb = ThreeMeshBuilder("VIS_SkylineW_ModernGlass")
    mid_mb = ThreeMeshBuilder("VIS_SkylineW_MidRise")
    win_mb = ThreeMeshBuilder("VIS_SkylineW_Windows")

    # Hand-curated + procedural horizon skyline placements (cx, cz, w, d, top_y, archetype)
    # Respects: radius 185..410m, X < -50, Z in [-360, 360], avoids Hero Tower (-210, -210),
    # and carves a cinematic low-valley framing window right in front of the West Emerald Portal at (-240, 125, -340)!
    buildings = [
        # --- NORTH-WEST SECTOR (wide unobstructed framing window for West Emerald Portal (-240,125,-340)!) ---
        # Right portal frame towers (strictly East of the (0,15,0)->(-240,125,-340) sightline!)
        (-88.0,  -265.0, 22, 20, 122.0, "deco"),
        (-112.0, -292.0, 24, 22, 130.0, "modern"),
        # Wide low-rise atmospheric skyline valley directly beneath the Emerald Portal (-240, 125, -340) (Trailer 01:00!)
        # Keeps portal core & concentric rings 100% unobstructed from Spawn, Center & Manor views!
        (-168.0, -252.0, 22, 20, 46.0,  "mid"),
        (-198.0, -295.0, 22, 20, 48.0,  "mid"),
        (-235.0, -280.0, 24, 20, 44.0,  "mid"),
        (-268.0, -268.0, 22, 22, 54.0,  "mid"),
        (-152.0, -335.0, 24, 22, 50.0,  "mid"),
        # Towering dark skyscrapers flanking WEST of the Hero Tower & Emerald Portal!
        (-285.0, -205.0, 26, 24, 148.0, "deco"),
        (-325.0, -238.0, 28, 24, 138.0, "modern"),
        (-248.0, -155.0, 24, 22, 126.0, "modern"),
        (-210.0, -135.0, 20, 20, 96.0,  "mid"),
        (-312.0, -148.0, 28, 26, 158.0, "deco"),
        (-360.0, -172.0, 26, 24, 132.0, "modern"),

        # --- DUE-WEST MAIN METROPOLIS WALL (directly behind Gothic X-Manor!) ---
        (-215.0, -78.0,  24, 22, 114.0, "deco"),
        (-262.0, -96.0,  26, 22, 142.0, "modern"),
        (-318.0, -82.0,  28, 26, 162.0, "deco"),
        (-202.0, -22.0,  22, 20, 96.0,  "mid"),
        (-248.0, -34.0,  26, 24, 134.0, "modern"),
        (-298.0, -18.0,  28, 26, 154.0, "deco"),
        (-358.0, -45.0,  30, 26, 148.0, "modern"),
        (-218.0,  36.0,  24, 22, 108.0, "modern"),
        (-266.0,  24.0,  26, 24, 138.0, "deco"),
        (-326.0,  42.0,  28, 24, 158.0, "deco"),
        (-375.0,  18.0,  28, 26, 136.0, "modern"),
        (-205.0,  94.0,  22, 20, 92.0,  "mid"),
        (-254.0,  86.0,  26, 24, 128.0, "modern"),
        (-312.0,  106.0, 28, 24, 150.0, "deco"),
        (-368.0,  88.0,  28, 26, 138.0, "modern"),

        # --- SOUTH-WEST SECTOR (sweeping behind West Courtyard & South Street Overpass!) ---
        (-196.0,  148.0, 22, 20, 118.0, "mid"),
        (-248.0,  156.0, 26, 24, 156.0, "deco"),
        (-302.0,  172.0, 28, 24, 168.0, "modern"),
        (-168.0,  196.0, 24, 22, 132.0, "modern"),
        (-222.0,  214.0, 26, 24, 164.0, "deco"),
        (-284.0,  232.0, 28, 24, 150.0, "modern"),
        (-136.0,  238.0, 22, 20, 114.0, "mid"),
        (-188.0,  268.0, 26, 22, 148.0, "deco"),
        (-242.0,  288.0, 28, 24, 160.0, "modern"),
        (-102.0,  276.0, 24, 22, 126.0, "modern"),
        (-146.0,  312.0, 26, 22, 142.0, "deco"),
        (-74.0,   318.0, 22, 20, 108.0, "mid"),
        (-196.0,  334.0, 26, 24, 136.0, "modern"),
        # Extra dramatic North-West deep horizon spire (near X=-78, Z=-325)
        (-86.0,  -325.0, 24, 22, 138.0, "deco"),
    ]

    for (cx, cz, w, d, top_y, kind) in buildings:
        r = math.hypot(cx, cz)
        assert 185.0 <= r <= 415.0, f"Skyline building out of arc radius: ({cx}, {cz}) r={r:.1f}"
        assert cx < -50.0 and -360.0 <= cz <= 360.0, f"Skyline building out of bounds: ({cx}, {cz})"
        # Angle each tower naturally toward the arena with subtle organic variation
        yaw = math.atan2(-cx, -cz) + rng.uniform(-0.28, 0.28)
        if kind == "deco":
            add_art_deco_tower(deco_mb, win_mb, cx, cz, w, d, top_y, yaw, pal, rng)
        elif kind == "modern":
            add_modern_glass_tower(mod_mb, win_mb, cx, cz, w, d, top_y, yaw, pal, rng)
        else:
            add_midrise_with_watertower(mid_mb, win_mb, cx, cz, w, d, top_y, yaw, pal, rng)

    deco_mb.finalize()
    mod_mb.finalize()
    mid_mb.finalize()
    win_mb.finalize()


def main():
    clear_scene()
    pal = create_west_palette()
    build_hero_slanted_tower(pal)
    build_metropolis_skyline_arc(pal)
    export_glb(OUT_PATH)
    inspect_glb(OUT_PATH)


if __name__ == "__main__":
    main()
