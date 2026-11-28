"""
Blender 5.2 LTS Generator for `skyline_east.glb`
REALITY B — EAST HORIZON: Distant Retro-Futuristic Utopian Skyline Panorama
(Parabolic oval & teardrop skyscrapers, flared halo-ring spires, pearl-gold
monolithic fins, elevated sky-rings & glowing warm-gold/cyan window slits).

ALL meshes visual-only (`VIS_SkylineE_*`, strictly NO `COL_` prefix!).
Arranged at radius 185m..410m, X > 50, Z in [-360, 360], bases Y=-15m, peaks Y=95m..195m.

Run: /usr/bin/blender --background --python /home/saint/playground/sk8r/blender/east/build_skyline_east.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from east_common import (
    clear_scene,
    get_east_palette,
    to_bl,
    finalize_bmesh,
    add_box_tj,
    add_cylinder_tj,
    add_loft_tj,
    add_torus_ring_tj,
    add_tube_along_points_tj,
    export_glb,
)

OUT_PATH = "/home/saint/playground/sk8r/public/assets/east/skyline_east.glb"


def add_parabolic_oval_tower(
    bm, cx: float, cz: float, y_base: float, height: float,
    rx: float, rz: float, yaw_deg: float,
    shell_mat: int, glass_mat: int, glow_mat: int, accent_mat: int,
):
    """
    Iconic sweeping parabolic oval / teardrop skyscraper (exact homage to 00:01-00:03 & 01:10-01:14!).
    Automatically faces its iconic recessed dark-glass oval arch + glowing window slits TOWARD the arena!
    """
    # Aim local +X directly toward the arena center (40, 0) so the iconic arched glass front faces the player!
    yaw = math.atan2(0.0 - cz, 40.0 - cx) + math.radians(yaw_deg * 0.15)
    cy_w, sy_w = math.cos(yaw), math.sin(yaw)

    def xform(lx, ly, lz):
        return (cx + lx * cy_w - lz * sy_w, y_base + ly, cz + lx * sy_w + lz * cy_w)

    # 1. Sweeping outer parabolic arch / rounded oval shell (smooth rounded crown like skyline 01:11.5!)
    v_tiers = 9
    u_segs = 12
    rings_outer = []
    for j in range(v_tiers + 1):
        t = j / v_tiers  # 0 at base -> 1 at rounded parabolic apex
        # Broad sleek rounded oval profile (stays full until t=0.75, then smoothly rounds over!)
        if t < 0.99:
            scale = math.pow(max(0.002, 1.0 - (t ** 2.65)), 0.44)
        else:
            scale = 0.08
        y = t * height
        ring = []
        for i in range(u_segs):
            ang = 2.0 * math.pi * i / u_segs
            # Broad across Z (facade width), sleeker in X (depth) so silhouette reads as bold flat oval arch!
            lx = math.cos(ang) * (rx * 0.78) * scale
            lz = math.sin(ang) * (rz * 1.28) * scale
            ring.append(xform(lx, y, lz))
        rings_outer.append(ring)
    add_loft_tj(bm, rings_outer, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=shell_mat)

    # 2. Bold Recessed Dark Reflective Cobalt-Glass Parabolic Arch Core facing straight toward the player (+X local)!
    rings_glass = []
    for j in range(8):
        t = (j / 7.0) * 0.84
        scale = math.pow(max(0.01, 1.0 - (t ** 2.6)), 0.44)
        y = (0.05 + t) * height
        ring = []
        for i in range(10):
            ang = 2.0 * math.pi * i / 10
            # Proud along +X/-X (front/back) and narrower across Z so outer pearl shell frames it like an iconic parabolic arch!
            lx = math.cos(ang) * (rx * 0.94) * scale
            lz = math.sin(ang) * (rz * 0.88) * scale
            ring.append(xform(lx, y, lz))
        rings_glass.append(ring)
    add_loft_tj(bm, rings_glass, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=glass_mat)

    # 3. Luminous vertical window slits glowing brightly down the front glass arch facade!
    for z_off in (-0.34, 0.0, 0.34):
        slit_pts = []
        for k in range(7):
            t = 0.14 + (k / 6.0) * 0.68
            scale = math.pow(max(0.01, 1.0 - (t ** 2.6)), 0.44)
            lx = (rx * 0.97) * scale * math.sqrt(max(0.15, 1.0 - z_off * z_off))
            lz = z_off * (rz * 0.88) * scale
            slit_pts.append(xform(lx, t * height, lz))
        add_tube_along_points_tj(bm, slit_pts, radius=max(0.75, rx * 0.052), sides=4, mat_idx=glow_mat)

    # 4. Crisp horizontal illuminated sky-level window accent bands across front arch
    for t_band in (0.34, 0.52, 0.68):
        scale = math.pow(max(0.01, 1.0 - (t_band ** 2.6)), 0.44)
        band_pts = []
        for i in range(9):
            ang = -math.pi * 0.42 + (i / 8.0) * (math.pi * 0.84)
            band_pts.append(xform(math.cos(ang) * rx * 0.97 * scale, t_band * height, math.sin(ang) * rz * 0.90 * scale))
        add_tube_along_points_tj(bm, band_pts, radius=0.68, sides=4, mat_idx=accent_mat)


def add_halo_ring_tower(
    bm, cx: float, cz: float, y_base: float, height: float,
    r_base: float, yaw_deg: float,
    body_mat: int, gold_mat: int, glass_mat: int, glow_gold: int, glow_cyan: int,
):
    """
    Iconic Flared Trumpet Halo-Ring Spire (`VIS_SkylineE_RingTower_*`, exact homage to 01:11.5 right spire!):
    Tapering concave hyperboloid tower flaring out into a bold sculptural crown, encircled by
    3 dynamic hovering halo rings with glowing gold & cyan rim accents!
    """
    # 1. Hyperboloid concave flared spire shaft (wide base -> slender waist -> dramatic flared crown!)
    v_tiers = 9
    u_segs = 12
    rings = []
    for j in range(v_tiers + 1):
        t = j / v_tiers
        # Concave waist at t=0.62, flaring dramatically into futuristic crown at t=1.0!
        r_prof = r_base * (1.15 * ((1.0 - t) ** 1.35) + 0.34 + 0.85 * (max(0.0, t - 0.55) / 0.45) ** 2.1)
        y = y_base + t * height
        ring = []
        for i in range(u_segs):
            ang = 2.0 * math.pi * i / u_segs + math.radians(yaw_deg)
            ring.append((cx + math.cos(ang) * r_prof, y, cz + math.sin(ang) * r_prof * 0.86))
        rings.append(ring)
    add_loft_tj(bm, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=body_mat)

    # Crown bevelled gleaming gold skylight cap + vertical glowing energy ribs along waist
    r_crown = r_base * (0.34 + 0.85)
    add_torus_ring_tj(bm, cx, y_base + height, cz, major_r=r_crown * 0.96, minor_r=1.35, major_segs=16, minor_segs=5, mat_idx=gold_mat)
    add_torus_ring_tj(bm, cx, y_base + height + 1.2, cz, major_r=r_crown * 0.72, minor_r=0.70, major_segs=16, minor_segs=5, mat_idx=glow_gold)

    # 4 vertical glowing window strips running up the concave spire
    for k in range(4):
        ang = math.radians(yaw_deg + k * 90.0)
        pts = []
        for j in range(7):
            t = 0.12 + (j / 6.0) * 0.84
            r_p = r_base * (1.15 * ((1.0 - t) ** 1.35) + 0.34 + 0.85 * (max(0.0, t - 0.55) / 0.45) ** 2.1) + 0.35
            pts.append((cx + math.cos(ang) * r_p, y_base + t * height, cz + math.sin(ang) * r_p * 0.86))
        add_tube_along_points_tj(bm, pts, radius=0.65, sides=4, mat_idx=glow_cyan if k % 2 == 0 else glow_gold)

    # 3 dramatic hovering stacked halo rings encircling the tower (tilted dynamically like 01:11.5!)
    halo_specs = [
        (0.42, r_base * 1.95, 2.6,  14.0, -10.0, gold_mat, glow_gold),
        (0.66, r_base * 1.62, 2.2, -16.0,  12.0, body_mat, glow_cyan),
        (0.86, r_base * 1.48, 1.8,  10.0,  15.0, gold_mat, glow_gold),
    ]
    for frac_h, h_rad, h_minor, tx, tz, m_ring, m_glow in halo_specs:
        hy = y_base + frac_h * height
        add_torus_ring_tj(
            bm, cx, hy, cz, major_r=h_rad, minor_r=h_minor,
            major_segs=18, minor_segs=5, tilt_x_deg=tx, tilt_y_deg=yaw_deg, tilt_z_deg=tz,
            flat_scale_y=0.35, mat_idx=m_ring,
        )
        add_torus_ring_tj(
            bm, cx, hy, cz, major_r=h_rad + h_minor * 0.85, minor_r=0.55,
            major_segs=18, minor_segs=4, tilt_x_deg=tx, tilt_y_deg=yaw_deg, tilt_z_deg=tz,
            flat_scale_y=0.6, mat_idx=m_glow,
        )


def add_monolithic_fin_tower(
    bm, cx: float, cz: float, y_base: float, height: float,
    width: float, depth: float, yaw_deg: float,
    shell_mat: int, gold_mat: int, glass_mat: int, glow_mat: int,
):
    """Gleaming pearl-gold / warm-sandstone twin sweeping curved fin skyscraper with central light atrium."""
    yaw = math.radians(yaw_deg)
    cy_w, sy_w = math.cos(yaw), math.sin(yaw)

    def xform(lx, ly, lz):
        return (cx + lx * cy_w - lz * sy_w, y_base + ly, cz + lx * sy_w + lz * cy_w)

    # Twin sweeping asymmetrical blade fins hugging a recessed dark glass spine!
    for side, h_mul in ((-1.0, 1.0), (1.0, 0.84)):
        rings = []
        for j in range(9):
            t = j / 8.0
            y = t * height * h_mul
            # Graceful inward taper + sweeping sail curve
            taper = 1.0 - 0.62 * (t ** 1.4)
            shift_x = side * (width * 0.34 * (1.0 - 0.35 * t))
            fx = width * 0.24 * taper
            fz = depth * 0.52 * taper
            rings.append([
                xform(shift_x - fx, y, -fz),
                xform(shift_x + fx, y, -fz * 0.85),
                xform(shift_x + fx * 1.15, y, 0.0),
                xform(shift_x + fx, y, fz * 0.85),
                xform(shift_x - fx, y, fz),
                xform(shift_x - fx * 1.15, y, 0.0),
            ])
        add_loft_tj(bm, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=shell_mat if side < 0 else gold_mat)

    # Recessed glass central core between the twin fins
    add_box_tj(bm, cx, y_base + height * 0.42, cz, width * 0.34, height * 0.84, depth * 0.72, rot_y_deg=yaw_deg, mat_idx=glass_mat)
    # Blazing vertical glowing atrium slit bisecting the tower!
    add_box_tj(bm, cx, y_base + height * 0.44, cz, width * 0.08, height * 0.82, depth * 0.78, rot_y_deg=yaw_deg, mat_idx=glow_mat)


def add_geodesic_podium_and_sky_rings(pal):
    """
    Mid-distant utopian ribbed dome podiums & sweeping elevated luminous sky-ring monorails
    weaving gracefully between towers (homage to trailer 00:02.5 & skyline 01:11.5!).
    """
    mats = [
        pal["sky_pearl"],   # 0
        pal["sky_gold"],    # 1
        pal["sky_bronze"],  # 2
        pal["warm_window"], # 3
        pal["cyan_glow"],   # 4
    ]
    bm = bmesh.new()

    # Sweeping circular horizon plaza podiums & ribbed domes beneath the Golden Ring Portal (like trailer 00:02.5!)
    podiums = [
        (182.0, -175.0, 44.0, 26.0),
        (248.0, -110.0, 38.0, 22.0),
        (215.0,  145.0, 36.0, 20.0),
    ]
    for (px, pz, p_rad, d_h) in podiums:
        # Sweeping circular alabaster/gold terrace rim ring
        add_torus_ring_tj(bm, px, 6.0, pz, major_r=p_rad, minor_r=4.2, major_segs=28, minor_segs=6, flat_scale_y=0.55, mat_idx=0)
        add_torus_ring_tj(bm, px, 8.2, pz, major_r=p_rad + 1.8, minor_r=0.75, major_segs=28, minor_segs=5, mat_idx=3)
        # Base cylinder extending down to Y=-15
        add_cylinder_tj(bm, px, -15.0, pz, p_rad * 0.96, p_rad * 0.98, 21.0, segments=24, mat_idx=2)
        # Ribbed golden dome crown
        dome_rings = []
        for j in range(7):
            phi = (j / 6.0) * (math.pi * 0.48)
            r = (p_rad * 0.56) * math.cos(phi)
            y = 6.0 + d_h * math.sin(phi)
            ring = [(px + math.cos(2 * math.pi * i / 16) * r, y, pz + math.sin(2 * math.pi * i / 16) * r) for i in range(16)]
            dome_rings.append(ring)
        add_loft_tj(bm, dome_rings, closed_u=False, closed_v=True, cap_start=False, cap_end=True, mat_idx=1)

    # Sweeping Elevated Luminous Horizon Sky-Ring Ribbons weaving through the skyline at Y=28m..46m!
    arc_specs = [
        (215.0, 32.0, -76.0, 68.0, 1.3, 0, 3),
        (285.0, 46.0, -68.0, 62.0, 1.5, 1, 4),
    ]
    for rad_arc, y_arc, a0_d, a1_d, thick, m_body, m_glow in arc_specs:
        pts = []
        pts_g = []
        steps = 36
        for k in range(steps + 1):
            t = k / steps
            ang = math.radians(a0_d + t * (a1_d - a0_d))
            # Gentle graceful undulation in height & radius!
            r = rad_arc + 14.0 * math.sin(t * math.pi * 2.0)
            y = y_arc + 8.0 * math.sin(t * math.pi * 1.5)
            pts.append((r * math.cos(ang), y, r * math.sin(ang)))
            pts_g.append((r * math.cos(ang), y + thick * 1.15, r * math.sin(ang)))
        add_tube_along_points_tj(bm, pts, radius=thick, sides=6, mat_idx=m_body)
        add_tube_along_points_tj(bm, pts_g, radius=thick * 0.42, sides=4, mat_idx=m_glow)

    finalize_bmesh(bm, "VIS_SkylineE_SkyRingsAndPodiums", mats, smooth=True, edge_split_deg=42)


def main():
    clear_scene()
    pal = get_east_palette()

    mats = [
        pal["sky_pearl"],    # 0
        pal["sky_gold"],     # 1
        pal["sky_sand"],     # 2
        pal["sky_glass"],    # 3
        pal["sky_bronze"],   # 4
        pal["warm_window"],  # 5
        pal["cyan_glow"],    # 6
    ]

    # 1. Iconic Parabolic Oval & Teardrop Skyscrapers (`VIS_SkylineE_Parabolic`)
    # Carefully positioned at radius 185..405m, X > 50, Z in [-355, 355].
    # Lower/framing heights along the Golden Ring Portal sightline (ang ~ -55 deg -> X~240, Z~-340)
    # and monumental towering heroes flanking both sides!
    bm_para = bmesh.new()
    # (x, z, top_y, rx, rz, yaw_deg, shell_mat, glow_mat)
    parabolic_towers = [
        # North-East flanking group (left side of Golden Ring Portal vista)
        (82,  -205, 138, 17, 13,  22, 0, 5),
        (118, -265, 162, 20, 15,  35, 1, 6),
        (145, -330, 178, 22, 16,  18, 2, 5),
        # Lower foreground framing towers beneath the Golden Ring Portal (keeps portal majestic & unobstructed!)
        (158, -195,  96, 15, 11,  45, 0, 5),
        (205, -248, 104, 16, 12,  52, 2, 6),
        # Hero Central-East Parabolic Cluster (right side of Golden Ring Portal — iconic skyline wall!)
        (215, -138, 148, 19, 14,  65, 0, 5),
        (275, -185, 174, 23, 17,  48, 1, 5),
        (202,  -52, 132, 17, 13,  82, 0, 6),
        (268,  -78, 168, 22, 16,  72, 2, 5),
        (338, -118, 186, 25, 18,  60, 1, 5),
        (225,   32, 142, 19, 14,  98, 0, 5),
        (310,   12, 176, 23, 17,  90, 1, 6),
        (365,  -25, 188, 25, 19,  84, 0, 5),
        # South-East sweeping skyline arc
        (212,  118, 128, 17, 13, 118, 2, 5),
        (285,  148, 162, 22, 16, 112, 0, 6),
        (178,  208, 135, 18, 13, 136, 1, 5),
        (252,  255, 158, 21, 15, 128, 0, 5),
        (125,  285, 144, 19, 14, 152, 2, 6),
        (188,  330, 164, 22, 16, 142, 1, 5),
    ]
    y_base = -22.0
    for (tx, tz, top_y, rx, rz, yaw, smat, gmat) in parabolic_towers:
        add_parabolic_oval_tower(
            bm_para, tx, tz, y_base, top_y - y_base,
            rx, rz, yaw,
            shell_mat=smat, glass_mat=3, glow_mat=gmat, accent_mat=5 if gmat == 6 else 6,
        )
    finalize_bmesh(bm_para, "VIS_SkylineE_Parabolic", mats, smooth=True, edge_split_deg=44)

    # 2. Stacked Hovering Halo-Ring Flared Spires (`VIS_SkylineE_RingTower_*`, homage to 01:11.5!)
    ring_towers = [
        # (idx, x, z, top_y, r_base, yaw_deg)
        (1, 258,  -12, 194, 15.5,  15),   # Primary Hero Flared Halo-Ring Spire directly East!
        (2, 102, -312, 172, 13.5, -25),   # North-East Hero Halo-Ring Spire flanking left of Portal!
        (3, 325, -172, 184, 14.5,  42),   # East-North-East Outer Halo-Ring Spire flanking right of Portal!
        (4, 245,  188, 166, 13.0,  68),   # South-East Hero Halo-Ring Spire!
    ]
    for (idx, tx, tz, top_y, rb, yaw) in ring_towers:
        bm_rt = bmesh.new()
        add_halo_ring_tower(
            bm_rt, tx, tz, y_base, top_y - y_base,
            rb, yaw,
            body_mat=4 if idx % 2 == 1 else 0,
            gold_mat=1, glass_mat=3, glow_gold=5, glow_cyan=6,
        )
        finalize_bmesh(bm_rt, f"VIS_SkylineE_RingTower_{idx}", mats, smooth=True, edge_split_deg=42)

    # 3. Gleaming Pearl-Gold & Warm-Sandstone Monolithic Curved Fin Towers (`VIS_SkylineE_FinTowers`)
    bm_fin = bmesh.new()
    fin_towers = [
        # (x, z, top_y, w, d, yaw_deg, glow_mat)
        (72,  -255, 126, 22, 16,  18, 5),
        (182, -315, 118, 20, 14,  34, 6),
        (292, -245, 148, 25, 18,  45, 5),
        (195,  -98, 112, 20, 15,  70, 6),
        (345,  -68, 158, 26, 18,  78, 5),
        (252,   78, 138, 23, 16, 104, 5),
        (355,   65, 164, 26, 19,  96, 6),
        (318,  198, 146, 24, 17, 118, 5),
        (148,  238, 118, 21, 15, 140, 6),
        (82,   262, 108, 19, 14, 158, 5),
        (372,  140, 152, 25, 18, 108, 5),
        (120, -172,  98, 18, 13,  28, 6),
    ]
    for idx, (tx, tz, top_y, w, d, yaw, gmat) in enumerate(fin_towers):
        add_monolithic_fin_tower(
            bm_fin, tx, tz, y_base, top_y - y_base,
            w, d, yaw,
            shell_mat=0 if idx % 2 == 0 else 2,
            gold_mat=1, glass_mat=3, glow_mat=gmat,
        )
    finalize_bmesh(bm_fin, "VIS_SkylineE_FinTowers", mats, smooth=True, edge_split_deg=40)

    # 4. Elevated Luminous Horizon Sky-Ring Ribbons & Ribbed Geodesic Dome Podiums
    add_geodesic_podium_and_sky_rings(pal)

    export_glb(OUT_PATH)


if __name__ == "__main__":
    main()
