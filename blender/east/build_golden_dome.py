"""
Blender 5.2 LTS Generator for `golden_dome.glb`
REALITY B — EAST HERO: Shattering Golden Dome Pavilion, Sweeping Organic Ribbon Shell,
Rideable Exterior Vert Shell & Upper Sky-Terrace (62, 12, -22),
Interior Skateable Sci-Fi Halfpipe & Holographic Command Chamber,
and East Perimeter Mega Quarterpipe (X=104).

Run: /usr/bin/blender --background --python /home/saint/playground/sk8r/blender/east/build_golden_dome.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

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
    add_extruded_poly_tj,
    add_loft_tj,
    add_torus_ring_tj,
    add_tube_along_points_tj,
    export_glb,
)

OUT_PATH = "/home/saint/playground/sk8r/public/assets/east/golden_dome.glb"

CX, CZ = 74.0, -18.0
DOME_Y0 = 14.2


def dome_tilt_point(lx: float, ly: float, lz: float):
    """Apply subtle heroic 6.5 deg tilt toward West-South (-X, +Z) just like trailer 00:38.5!"""
    # Rotate around Z by +5.2 deg (tilts +Y top toward -X) and around X by +4.0 deg (tilts +Y toward +Z)
    rot = Euler((math.radians(4.0), 0.0, math.radians(5.2)), "XYZ").to_matrix()
    p = rot @ Vector((lx, ly, lz))
    return (CX + p.x, DOME_Y0 + p.y, CZ + p.z)


def build_ribbon_pavilion_and_vert_shell(pal):
    """
    Sweeping Organic Ribbon Pavilion (Sydney-Opera-meets-Wakanda alabaster & champagne-gold shell)
    + Rideable Sweeping Exterior Vert Wall (`COL_DomeVertShell`).
    Openings at South (angle ~60..120 deg) and West (angle ~155..205 deg) for seamless skating into Holo-Chamber!
    Note: Angle convention in XZ: ang=0 is +X (East), ang=90 is +Z (South), ang=180 is -X (West), ang=270 is -Z (North).
    """
    mats = [
        pal["alabaster"],        # 0
        pal["alabaster_bright"], # 1
        pal["gold"],             # 2
        pal["gold_deep"],        # 3
        pal["cobalt_slate"],     # 4
        pal["cyan_glow"],        # 5
        pal["travertine"],       # 6
    ]

    # 1. Rideable Sweeping Exterior Vert Wall (`COL_DomeVertShell`)
    # Built as 3 sweeping curved skateable vert-transition arcs wrapping the pavilion skirts
    # (leaving South entrance [62..118 deg] and West entrance [156..204 deg] completely wide open!)
    bm_vert = bmesh.new()

    def add_curved_vert_arc(ang_start_deg, ang_end_deg, r_inner, r_outer, h_start, h_end, u_segs=18, v_segs=12):
        rings = []
        for i in range(u_segs + 1):
            u = i / u_segs
            ang = math.radians(ang_start_deg + u * (ang_end_deg - ang_start_deg))
            ca, sa = math.cos(ang), math.sin(ang)
            # Smoothly vary height along arc (e.g. rising gracefully toward Upper Terrace or dome peak!)
            h = h_start + (h_end - h_start) * (0.5 - 0.5 * math.cos(u * math.pi))
            r_span = r_outer - r_inner
            prof = []
            # Back wall base -> back wall top -> top lip -> smooth concave quarter-pipe sweep to ground!
            r_back = r_inner - 1.35
            prof.append((CX + ca * r_back, 0.0, CZ + sa * r_back))
            prof.append((CX + ca * r_back, h, CZ + sa * r_back))
            prof.append((CX + ca * r_inner, h, CZ + sa * r_inner))
            for k in range(v_segs + 1):
                t = k / v_segs  # 0 at top lip -> 1 at ground toe (tangent to Y=0!)
                theta = t * (math.pi * 0.5)
                r = r_inner + r_span * (1.0 - math.cos(theta))
                y = h * math.cos(theta)
                # Gentle easing near ground for super smooth skate carve
                y = max(0.0, h * ((1.0 - t) ** 1.75))
                r = r_inner + r_span * (t ** 0.85)
                prof.append((CX + ca * r, y, CZ + sa * r))
            rings.append(prof)
        add_loft_tj(bm_vert, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)

        # Champagne-gold top coping rail along arc lip
        lip_pts = []
        cyan_pts = []
        for i in range(u_segs + 1):
            u = i / u_segs
            ang = math.radians(ang_start_deg + u * (ang_end_deg - ang_start_deg))
            h = h_start + (h_end - h_start) * (0.5 - 0.5 * math.cos(u * math.pi))
            ca, sa = math.cos(ang), math.sin(ang)
            lip_pts.append((CX + ca * r_inner, h + 0.06, CZ + sa * r_inner))
            r_mid = r_inner + (r_outer - r_inner) * 0.42
            cyan_pts.append((CX + ca * r_mid, h * (0.58 ** 1.75) + 0.05, CZ + sa * r_mid))
        add_tube_along_points_tj(bm_vert, lip_pts, radius=0.11, sides=8, mat_idx=2)
        add_tube_along_points_tj(bm_vert, cyan_pts, radius=0.06, sides=6, mat_idx=5)

    # Arc A: East-North-East sweeping monumental vert shell (from NW -132 deg around North & East to SE +56 deg)
    # r_inner=19.6 (r_back=18.25) clears the entire interior Holo-Halfpipe (max r=17.4) & gallery wall (r=18.2) cleanly!
    add_curved_vert_arc(-132.0, -55.0, r_inner=19.6, r_outer=26.2, h_start=11.8, h_end=9.2, u_segs=14, v_segs=10)
    add_curved_vert_arc(-55.0, 56.0,   r_inner=19.6, r_outer=25.8, h_start=9.2,  h_end=8.0, u_segs=18, v_segs=10)
    # Arc B: South-West sweeping rideable exterior vert wall curving seamlessly UP into the Upper Sky-Terrace (122..152 deg, Y: 0 -> 12.0m!)
    add_curved_vert_arc(122.0, 152.0,  r_inner=18.6, r_outer=25.6, h_start=8.8,  h_end=12.0, u_segs=12, v_segs=10)

    finalize_bmesh(bm_vert, "COL_DomeVertShell", mats, smooth=True, edge_split_deg=40)

    # 2. Iconic Sculpted Multi-Layered Organic Ribbon Pavilion Canopy (`VIS_DomeRibbonShell`)
    # Sweeping aerodynamic white-alabaster wave fins & curved bronze/cobalt underbelly ribs (trailer 01:01.5 homage!)
    bm_rib = bmesh.new()

    def add_sculpted_ribbon_wave(ang0_deg, ang1_deg, y_base, y_peak, r_bot, r_top, bulge_r, thick=1.1, u_segs=22):
        """Build a sweeping tapered Sydney-Opera-style alabaster ribbon shell wrapping the pavilion."""
        rings = []
        v_steps = 8
        for i in range(u_segs + 1):
            u = i / u_segs
            ang = math.radians(ang0_deg + u * (ang1_deg - ang0_deg))
            ca, sa = math.cos(ang), math.sin(ang)
            # Wave profile tapers gracefully at ends and swells majestically across middle
            env = math.sin(u * math.pi)
            y_hi = y_base + (y_peak - y_base) * (0.28 + 0.72 * (env ** 0.65))
            y_lo = y_base + 1.4 * (1.0 - env)
            prof_out = []
            prof_in = []
            for j in range(v_steps + 1):
                v = j / v_steps  # 0 at bottom rim -> 1 at upper dome collar
                y = y_lo + (y_hi - y_lo) * v
                # Graceful outward belly curve peaking mid-height
                r_mid = r_bot * (1.0 - v) + r_top * v + bulge_r * math.sin(v * math.pi) * (0.45 + 0.55 * env)
                t_local = thick * (0.55 + 0.45 * math.sin(v * math.pi)) * (0.4 + 0.6 * env)
                prof_out.append((CX + ca * (r_mid + t_local * 0.5), y, CZ + sa * (r_mid + t_local * 0.5)))
                prof_in.append((CX + ca * (r_mid - t_local * 0.5), y, CZ + sa * (r_mid - t_local * 0.5)))
            rings.append(prof_out + list(reversed(prof_in)))
        add_loft_tj(bm_rib, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=1)

        # Gleaming champagne-gold structural leading edge & glowing cyan inner edge along the ribbon wave!
        edge_top = []
        edge_bot = []
        for i in range(u_segs + 1):
            u = i / u_segs
            ang = math.radians(ang0_deg + u * (ang1_deg - ang0_deg))
            ca, sa = math.cos(ang), math.sin(ang)
            env = math.sin(u * math.pi)
            y_hi = y_base + (y_peak - y_base) * (0.28 + 0.72 * (env ** 0.65))
            y_lo = y_base + 1.4 * (1.0 - env)
            edge_top.append((CX + ca * (r_top + 0.35), y_hi + 0.12, CZ + sa * (r_top + 0.35)))
            edge_bot.append((CX + ca * (r_bot + 0.35), y_lo + 0.10, CZ + sa * (r_bot + 0.35)))
        add_tube_along_points_tj(bm_rib, edge_top, radius=0.22, sides=8, mat_idx=2)
        add_tube_along_points_tj(bm_rib, edge_bot, radius=0.14, sides=6, mat_idx=5)

    # 3 dramatic overlapping sculptural wave shells framing the dome (keeping South & West portals soaring open!)
    # Wave 1: Monumental North-East Crown Sail (sweeps from NW -135 deg around North to East +25 deg)
    add_sculpted_ribbon_wave(-135.0, 25.0,  y_base=7.2, y_peak=15.6, r_bot=19.2, r_top=15.0, bulge_r=3.4, thick=1.35, u_segs=26)
    # Wave 2: Sweeping South-East Overhanging Ribbon Wing (-20 deg to +66 deg, arches dramatically above SE flank!)
    add_sculpted_ribbon_wave(-20.0,  66.0,  y_base=6.5, y_peak=15.2, r_bot=20.0, r_top=15.4, bulge_r=3.8, thick=1.25, u_segs=20)
    # Wave 3: Sweeping South-West & West Canopy Arch Ribbon (114 deg to 232 deg, arches cleanly OVER the West entrance & Upper Terrace!)
    add_sculpted_ribbon_wave(114.0, 232.0,  y_base=9.6, y_peak=15.8, r_bot=18.8, r_top=14.8, bulge_r=2.8, thick=1.25, u_segs=22)

    # Upper structural cobalt-bronze cylindrical gallery drum (Y=10.2..14.4, radius 18.6..15.2) cleanly OUTSIDE Holo-Chamber!
    drum_rings = []
    drum_segs = 36
    for y_d, r_d in ((10.2, 18.6), (12.0, 17.4), (13.6, 16.0), (14.4, 15.0)):
        ring = []
        for j in range(drum_segs):
            ang = 2.0 * math.pi * j / drum_segs
            ring.append((CX + math.cos(ang) * r_d, y_d, CZ + math.sin(ang) * r_d))
        drum_rings.append(ring)
    add_loft_tj(bm_rib, drum_rings, closed_u=False, closed_v=True, cap_start=False, cap_end=False, mat_idx=4)

    # Sculpted curved champagne-gold structural buttress ribs arching smoothly from ground piers up to the Dome Collar
    pier_angles_deg = [-125, -88, -48, -10, 28, 56, 124, 150, 210]
    for a_deg in pier_angles_deg:
        ang = math.radians(a_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for k in range(11):
            t = k / 10.0
            y = 0.0 + t * 14.4
            r = 21.8 * (1.0 - t) + 14.8 * t + 2.2 * math.sin(t * math.pi)
            pts.append((CX + ca * r, y, CZ + sa * r))
        add_tube_along_points_tj(bm_rib, pts, radius=0.48, radius_end=0.28, sides=8, mat_idx=2)

    # Glowing horizontal cyan halo band ringing the upper pavilion fascia at Y=12.6m
    add_torus_ring_tj(bm_rib, CX, 12.6, CZ, major_r=16.5, minor_r=0.11, major_segs=40, minor_segs=6, mat_idx=5)

    finalize_bmesh(bm_rib, "VIS_DomeRibbonShell", mats, smooth=True, edge_split_deg=42)


def build_upper_sky_terrace(pal):
    """
    Open Upper Sky-Terrace Deck at Three.js (62, 12.0, -22) (12m x 12m, COL_DomeUpperTerrace)
    seamlessly receiving @blender-center's North Fractured Highway Ribbon AND connecting to its
    return descent ramp at (54, 12.0, -14), plus a smooth skateable roll-in ramp descending South!
    """
    mats = [
        pal["alabaster"],    # 0
        pal["travertine"],   # 1
        pal["gold"],         # 2
        pal["cobalt_slate"], # 3
        pal["cyan_glow"],    # 4
    ]
    bm = bmesh.new()

    # Main 12m x 12m Sky-Terrace Deck: X in [56, 68], Z in [-28, -16], top EXACTLY Y=12.00m
    # Extended with seamless curved SW wing apron reaching (54, 12.0, -14) for highway return ramp!
    deck_poly = [
        (56.0, -28.0),
        (68.0, -28.0),
        (68.0, -16.0),
        (64.0, -14.8),
        (57.5, -11.5),
        (52.2, -12.8),
        (51.8, -16.2),
        (55.5, -20.5),
    ]
    # Top travertine skate slab (Y=11.65..12.00)
    add_extruded_poly_tj(bm, deck_poly, 11.65, 12.00, mat_idx=2, top_mat_idx=1, bevel_top=0.05)
    # Tapered sleek aerodynamic alabaster under-hull (Y=10.70..11.65, slightly inset)
    cx_d, cz_d = 60.8, -20.0
    hull_poly = [(cx_d + (x - cx_d) * 0.90, cz_d + (z - cz_d) * 0.90) for (x, z) in deck_poly]
    add_extruded_poly_tj(bm, hull_poly, 10.70, 11.65, mat_idx=0, top_mat_idx=0)

    # Sculpted curved champagne-gold support pylon sweeping gracefully down on the NW corner (53.5, 0..10.8, -26.5)
    # (Cleanly clear of West doorway Z in [-24, -10]!)
    p_pts = [
        (53.5, 0.0, -27.5),
        (54.2, 4.5, -27.0),
        (55.8, 8.8, -26.2),
        (57.8, 11.2, -25.2),
    ]
    add_tube_along_points_tj(bm, p_pts, radius=0.95, radius_end=0.65, sides=10, mat_idx=2)
    # Second sleek support strut on SW side (52.5, 0..10.8, -12.0) outside the West doorway!
    p_pts2 = [
        (52.0, 0.0, -10.5),
        (52.6, 4.5, -11.5),
        (53.8, 8.8, -12.5),
        (55.2, 11.2, -13.2),
    ]
    add_tube_along_points_tj(bm, p_pts2, radius=0.85, radius_end=0.58, sides=10, mat_idx=2)

    # Glowing cyan guide trim tracing the outer rim of the sky-terrace (Y=11.75)
    rim_loop = [(x, 11.72, z) for (x, z) in deck_poly] + [(deck_poly[0][0], 11.72, deck_poly[0][1])]
    add_tube_along_points_tj(bm, rim_loop, radius=0.075, sides=6, mat_idx=4)

    # Sleek low grindable gold curb along the East inner balcony edge (X=67.8, Z in [-27.5, -16.5])
    # leaving North (highway entry) and West/SW (highway descent) wide open!
    add_box_tj(bm, 67.7, 12.26, -22.0, 0.45, 0.52, 10.6, bevel=0.06, mat_idx=2)
    add_box_tj(bm, 67.42, 12.32, -22.0, 0.08, 0.10, 10.2, mat_idx=4)

    # Flush glowing cyan landing chevron inlays on deck surface (Y=12.012)
    add_box_tj(bm, 62.0, 12.012, -22.0, 6.2, 0.02, 0.22, mat_idx=4)
    add_box_tj(bm, 62.0, 12.012, -22.0, 0.22, 0.02, 6.2, mat_idx=4)

    finalize_bmesh(bm, "COL_DomeUpperTerrace", mats, smooth=True, edge_split_deg=38)


def build_shattering_golden_dome(pal):
    """
    THE ICONIC SHATTERING GOLDEN GLASS DOME (Y = 14.0m..28.5m, diameter ~28m, centered at (74, 14.2, -18)):
      - Sculpted tilted alabaster-white oval collar rim (`VIS_DomeCollar`)
      - 12 swept metallic champagne-gold arch ribs, jaggedly sheared near crown (`VIS_DomeArchRibs`)
      - Translucent amber-gold glass dome shell with explosive jagged shattered crown crater (`VIS_DomeGlassShell`)
      - Molten glowing gold fracture veins (`FX_GoldenCrack_Dome_*`)
      - 24 soaring fractured golden glass shards (`FX_FloatingShard_GoldDome_01..24`, each with local center origin!)
    """
    # 1. Sculpted Tilted Alabaster & Champagne-Gold Oval Collar Rim (`VIS_DomeCollar`)
    mats_collar = [pal["alabaster_bright"], pal["gold"], pal["gold_bright"], pal["cyan_glow"]]
    bm_col = bmesh.new()
    segs = 44
    # Cross-section of sculpted streamlined oval collar (resembles trailer 00:38.5 white airfoil rim!)
    collar_prof = [
        (13.2, -0.35), (14.4, -0.55), (16.4, -0.20), (17.2, 0.55),
        (16.6, 1.35),  (15.2, 1.72),  (14.0, 1.50),  (13.4, 0.70),
    ]
    rings = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        # Subtle aerodynamic oval elongation along X
        oval_x = 1.05
        oval_z = 0.97
        ring = []
        for rad, dy in collar_prof:
            ring.append(dome_tilt_point(ca * rad * oval_x, dy, sa * rad * oval_z))
        rings.append(ring)
    add_loft_tj(bm_col, rings, closed_u=True, closed_v=True, mat_idx=0)

    # Inner brushed-gold bevel collar lining the glass dome socket
    gold_ring = []
    for i in range(segs + 1):
        ang = 2.0 * math.pi * (i % segs) / segs
        gold_ring.append(dome_tilt_point(math.cos(ang) * 14.0 * 1.05, 1.58, math.sin(ang) * 14.0 * 0.97))
    add_tube_along_points_tj(bm_col, gold_ring, radius=0.22, sides=8, mat_idx=1)

    # Outer cyan contour accent tracing the white collar brow
    cyan_ring = []
    for i in range(segs + 1):
        ang = 2.0 * math.pi * (i % segs) / segs
        cyan_ring.append(dome_tilt_point(math.cos(ang) * 16.9 * 1.05, 0.85, math.sin(ang) * 16.9 * 0.97))
    add_tube_along_points_tj(bm_col, cyan_ring, radius=0.09, sides=6, mat_idx=3)

    finalize_bmesh(bm_col, "VIS_DomeCollar", mats_collar, smooth=True, edge_split_deg=42)

    # Helper defining the jagged blown-open blast crater boundary on the dome as a function of azimuth angle!
    # Elevation phi goes from 0 (at collar rim, r=14.0, y=1.2) to pi/2 (crown apex, r=0, y=13.5).
    # Above `max_phi(ang)`, the dome is SHATTERED OPEN!
    def max_intact_phi(ang: float) -> float:
        # Irregular jagged blast edge around 44..68 deg (lower on the dramatic West-North burst side!)
        base = 0.96 - 0.16 * math.cos(ang - 2.3)
        jag = (
            0.14 * math.sin(ang * 5.0 + 0.4)
            + 0.09 * math.cos(ang * 9.0 - 0.8)
            + 0.06 * math.sin(ang * 13.0 + 1.5)
        )
        return max(0.48, min(1.24, base + jag))

    def dome_surface_pt(ang: float, phi: float, r_scale: float = 1.0):
        # Graceful aerodynamic oblate golden dome (trailer 00:38.5 proportions!): diameter ~28.5m, height ~10.6m above collar (Y=14..26.5)
        r_h = 14.2 * math.cos(phi) * r_scale
        lx = math.cos(ang) * r_h * 1.05
        lz = math.sin(ang) * r_h * 0.98
        ly = 0.95 + 10.6 * math.sin(phi) * r_scale
        return dome_tilt_point(lx, ly, lz)

    # 2. 12 Sleek Swept Golden Metallic Arch Ribs (`VIS_DomeArchRibs`)
    bm_ribs = bmesh.new()
    num_ribs = 12
    for i in range(num_ribs):
        ang = 2.0 * math.pi * i / num_ribs + 0.12
        phi_end = max_intact_phi(ang) + (0.14 if i % 2 == 0 else -0.02)
        phi_end = min(1.36, phi_end)
        pts = []
        segs_r = 10
        for s in range(segs_r + 1):
            phi = (s / segs_r) * phi_end
            pts.append(dome_surface_pt(ang, phi, r_scale=1.015))
        add_tube_along_points_tj(bm_ribs, pts, radius=0.28, radius_end=0.12, sides=8, mat_idx=0)
    # Two sleek golden structural horizontal tension rings below the shatter line
    for phi_ring in (0.28, 0.56):
        seg_r = 36
        # Break ring where it hits the crater!
        run_pts = []
        for k in range(seg_r + 1):
            ang = 2.0 * math.pi * (k % seg_r) / seg_r
            if phi_ring < max_intact_phi(ang) - 0.04:
                run_pts.append(dome_surface_pt(ang, phi_ring, r_scale=1.012))
            else:
                if len(run_pts) >= 2:
                    add_tube_along_points_tj(bm_ribs, run_pts, radius=0.16, sides=6, mat_idx=1)
                run_pts = []
        if len(run_pts) >= 2:
            add_tube_along_points_tj(bm_ribs, run_pts, radius=0.16, sides=6, mat_idx=1)

    finalize_bmesh(bm_ribs, "VIS_DomeArchRibs", [pal["gold"], pal["gold_bright"]], smooth=True, edge_split_deg=42)

    # 3. Shattered Translucent Amber-Gold Glass Dome Shell (`VIS_DomeGlassShell`)
    # Built as discrete fractured polygonal curved glass plates with tiny glowing crack gaps between them!
    bm_glass = bmesh.new()
    u_panels = 28
    v_layers = 6
    for i in range(u_panels):
        ang0 = 2.0 * math.pi * i / u_panels
        ang1 = 2.0 * math.pi * (i + 1) / u_panels
        ang_m = 0.5 * (ang0 + ang1)
        phi_cap0 = max_intact_phi(ang0)
        phi_cap1 = max_intact_phi(ang1)

        # Build layered glass quads from phi=0 up to jagged shatter rim
        for j in range(v_layers):
            t0 = j / v_layers
            t1 = (j + 1) / v_layers
            p00 = dome_surface_pt(ang0, t0 * phi_cap0, 0.995)
            p10 = dome_surface_pt(ang1, t0 * phi_cap1, 0.995)
            p11 = dome_surface_pt(ang1, t1 * phi_cap1, 0.995)
            p01 = dome_surface_pt(ang0, t1 * phi_cap0, 0.995)

            # Give top shattered row a slightly tilted lifted edge as if peeling open mid-blast!
            if j == v_layers - 1:
                lift = 0.045 + 0.04 * math.sin(i * 2.1)
                p11 = dome_surface_pt(ang1, t1 * phi_cap1, 0.995 + lift)
                p01 = dome_surface_pt(ang0, t1 * phi_cap0, 0.995 + lift * 0.7)

            # Outer & inner thickness for crisp glass bevel reflection
            v00 = bm_glass.verts.new(to_bl(*p00))
            v10 = bm_glass.verts.new(to_bl(*p10))
            v11 = bm_glass.verts.new(to_bl(*p11))
            v01 = bm_glass.verts.new(to_bl(*p01))
            try:
                f = bm_glass.faces.new([v00, v10, v11, v01])
                f.material_index = 0
            except ValueError:
                pass

    finalize_bmesh(bm_glass, "VIS_DomeGlassShell", [pal["amber_glass"]], smooth=True, edge_split_deg=35)

    # 4. Molten Glowing Gold Fracture Veins (`FX_GoldenCrack_Dome_*`)
    # Traces the jagged shattered crown crater rim + radiating spiderweb cracks down the dome & across white collar!
    bm_crack = bmesh.new()
    # 4a. Continuous blazing jagged blast-rim crack halo
    rim_segs = 56
    rim_pts = []
    for k in range(rim_segs + 1):
        ang = 2.0 * math.pi * (k % rim_segs) / rim_segs
        phi = max_intact_phi(ang)
        rim_pts.append(dome_surface_pt(ang, phi, 1.028))
    add_tube_along_points_tj(bm_crack, rim_pts, radius=0.19, sides=6, mat_idx=0)

    # 4b. 12 organic diagonal branching molten fracture veins spiderwebbing irregularly across dome & white collar!
    for b_idx in range(12):
        ang_base = 2.0 * math.pi * b_idx / 12.0 + 0.18 * math.sin(b_idx * 2.3)
        phi_top = max_intact_phi(ang_base)
        drift = 0.24 * (1.0 if b_idx % 2 == 0 else -1.0)
        vein_pts = []
        steps = 6
        for s in range(steps + 1):
            t = s / steps
            phi = phi_top * (1.0 - t)
            # Irregular organic curved-angular crack trajectory (not uniform zigzag!)
            ang = ang_base + drift * (t ** 1.3) + 0.055 * math.sin(s * 3.1 + b_idx * 2.7) * math.sin(t * math.pi)
            if s < steps:
                vein_pts.append(dome_surface_pt(ang, phi, 1.018))
            else:
                ca, sa = math.cos(ang), math.sin(ang)
                vein_pts.append(dome_tilt_point(ca * 16.7 * 1.05, 1.32, sa * 16.7 * 0.97))
        add_tube_along_points_tj(bm_crack, vein_pts, radius=0.14, radius_end=0.055, sides=6, mat_idx=0)

        # Diagonal cross-fracture linking neighbor glass plates (Voronoi shattered glass look!)
        if b_idx % 2 == 0:
            ang_f = ang_base + drift * 0.45
            phi_f = phi_top * 0.68
            fork_pts = [
                dome_surface_pt(ang_f, phi_f, 1.018),
                dome_surface_pt(ang_f + 0.22, phi_f * 0.72, 1.018),
                dome_surface_pt(ang_f + 0.42, phi_f * 0.52, 1.018),
            ]
            add_tube_along_points_tj(bm_crack, fork_pts, radius=0.11, radius_end=0.045, sides=5, mat_idx=0)

    finalize_bmesh(bm_crack, "FX_GoldenCrack_Dome_Main", [pal["gold_glow"]], smooth=True)

    # 5. 24 Dramatic Soaring Fractured Golden Glass Shards (`FX_FloatingShard_GoldDome_01`..`24`)
    # Each shard is its OWN object with origin_at_center=True so @fx-env's levitation/tilt animates cleanly in place!
    mats_shard = [pal["amber_shard"], pal["gold_glow"], pal["gold_bright"]]

    shard_specs = [
        # (ang_deg, radius_from_center, height_above_dome_base, length, width, thick, pitch_deg, roll_deg, yaw_deg)
        # Inner heroic exploding crown shards (tall soaring golden plates like trailer 00:38.5!)
        (15,   3.5, 14.5, 4.4, 2.1, 0.24,  58,  18,  20),
        (58,   4.8, 16.2, 4.8, 2.3, 0.26,  64, -22,  55),
        (108,  3.2, 17.8, 3.9, 1.9, 0.22,  72,  14, 112),
        (152,  5.0, 15.6, 5.1, 2.4, 0.26,  55, -26, 158),
        (198,  4.2, 18.6, 4.2, 2.0, 0.22,  68,  25, 205),
        (246,  5.4, 15.0, 4.6, 2.2, 0.25,  52, -15, 250),
        (292,  3.8, 16.8, 4.1, 1.8, 0.22,  66,  20, 295),
        (335,  4.6, 14.2, 4.5, 2.1, 0.24,  50, -18, 338),
        # Mid-ring tumbling angular golden glass fragments
        (32,   8.2, 12.6, 3.4, 1.7, 0.20,  42,  28,  38),
        (82,   7.8, 13.8, 3.2, 1.6, 0.20,  48, -32,  86),
        (130,  8.6, 12.2, 3.8, 1.8, 0.22,  38,  24, 134),
        (175,  7.5, 14.0, 3.5, 1.6, 0.20,  46, -28, 178),
        (222,  8.8, 12.0, 3.6, 1.8, 0.22,  40,  19, 226),
        (270,  7.9, 13.4, 3.3, 1.5, 0.20,  45, -24, 274),
        (314,  8.4, 12.5, 3.7, 1.7, 0.22,  36,  30, 318),
        (356,  7.6, 13.2, 3.1, 1.5, 0.18,  44, -20,   2),
        # High soaring crystal slivers erupting into the golden sky (Y = 30m..35m!)
        (45,   2.2, 20.4, 2.6, 1.1, 0.16,  76,  35,  48),
        (122,  3.6, 21.2, 2.4, 1.0, 0.16,  80, -40, 125),
        (190,  2.5, 22.0, 2.2, 0.95, 0.15, 74,  30, 195),
        (260,  3.8, 20.8, 2.7, 1.15, 0.16, 78, -32, 265),
        (322,  2.8, 21.6, 2.3, 1.0, 0.15,  82,  26, 326),
        # Outer rim peeling shards just detaching from the blast crater
        (95,  11.4,  9.4, 3.4, 1.8, 0.22,  26,  16,  98),
        (208, 11.2,  9.8, 3.6, 1.9, 0.22,  30, -18, 212),
        (305, 11.6,  9.2, 3.2, 1.7, 0.20,  24,  22, 308),
    ]

    for idx, (ang_d, rad, h_abv, slen, swid, sthk, pitch, roll, yaw) in enumerate(shard_specs, start=1):
        bm_s = bmesh.new()
        # Sculpted asymmetric 5-sided jagged diamond/dagger shard with glowing golden fracture rim!
        w = swid * 0.5
        l = slen * 0.5
        t = sthk * 0.5
        # Local 2D jagged polygon in XZ, extruded in Y by thickness, with slight graceful dome curvature!
        poly_2d = [
            (0.0,  l),           # sharp soaring tip
            (w * 0.88, l * 0.22),
            (w * 0.62, -l * 0.78),
            (-w * 0.18, -l),     # fractured jagged base
            (-w * 0.94, -l * 0.30),
            (-w * 0.72, l * 0.42),
        ]
        # Build front & back faces with subtle outward camber
        v_top = []
        v_bot = []
        for (px, pz) in poly_2d:
            camber = -0.10 * ((px / (w + 1e-4)) ** 2 + (pz / (l + 1e-4)) ** 2)
            v_top.append(bm_s.verts.new(Vector((px, pz, camber + t))))
            v_bot.append(bm_s.verts.new(Vector((px, pz, camber - t))))

        # Amber glass faces (mat 0)
        f_t = bm_s.faces.new(v_top)
        f_t.material_index = 0
        f_b = bm_s.faces.new(list(reversed(v_bot)))
        f_b.material_index = 0

        # Glowing molten gold fracture side edges (mat 1)!
        n_p = len(poly_2d)
        for k in range(n_p):
            nk = (k + 1) % n_p
            f_e = bm_s.faces.new([v_bot[k], v_bot[nk], v_top[nk], v_top[k]])
            f_e.material_index = 1

        # Rotate shard dramatically into blast trajectory and move to Three.js world position
        rot_m = Euler((math.radians(pitch), math.radians(roll), math.radians(yaw)), "XYZ").to_matrix().to_4x4()
        bmesh.ops.rotate(bm_s, cent=Vector((0, 0, 0)), matrix=rot_m, verts=bm_s.verts)

        ang = math.radians(ang_d)
        tx, ty, tz = dome_tilt_point(math.cos(ang) * rad, h_abv, math.sin(ang) * rad)
        bmesh.ops.translate(bm_s, vec=to_bl(tx, ty, tz), verts=bm_s.verts)

        finalize_bmesh(
            bm_s,
            f"FX_FloatingShard_GoldDome_{idx:02d}",
            mats_shard,
            smooth=False,
            origin_at_center=True,
        )


def build_holo_chamber_and_halfpipe(pal):
    """
    Interior Skateable Halfpipe & Holographic Command Chamber (Trailer 00:48 & 00:51 Homage!):
      - `COL_HoloHalfpipe`: Wide smooth curved Sci-Fi Halfpipe Floor (X in [58..92], Z in [-32..-4], Y=0.06..4.5m)
      - `VIS_HoloArch_S`, `VIS_HoloArch_W`: Glowing cyan-lit rounded futuristic archways
      - `COL_HoloBench_1..3`: Curved cobalt-and-chrome banquette ledges encircling the central dais
      - `COL_HoloDais`: Central elevated circular holo-table pedestal
      - `FX_HoloGlobe_Main`, `FX_HoloGlobe_Ring1`, `FX_HoloGlobe_Ring2`: Glowing rotating holographic globe & rings!
      - `VIS_HoloConsoles`: Wall-mounted illuminated futuristic data-console screens
      - `VIS_HoloCeilingVault`: Radial golden skylight ceiling vault inside the dome
    """
    mats_hp = [
        pal["slate_floor"],    # 0
        pal["cobalt_slate"],   # 1
        pal["alabaster_bright"], # 2 (bright pearl-white arch frames & trim!)
        pal["cyan_glow"],      # 3
        pal["holo_halfpipe"],  # 4 (crisp bright futuristic silver-alabaster halfpipe walls!)
        pal["gold"],           # 5
        pal["chrome"],         # 6
    ]

    # 1. Wide Smooth Curved Sci-Fi Halfpipe Floor (`COL_HoloHalfpipe`)
    bm_hp = bmesh.new()

    # Main flat floor rectangle at Y=0.06m (X in [59..86], Z in [-25..-5])
    floor_poly = [
        (59.0, -25.0),
        (85.0, -25.0),
        (85.0, -5.5),
        (59.0, -5.5),
    ]
    add_extruded_poly_tj(bm_hp, floor_poly, 0.0, 0.06, mat_idx=1, top_mat_idx=0)

    # Smooth bevel transition entry aprons on South (Z=-5.5 -> -4.2) and West (X=59 -> 57.5) down to Y=0
    add_loft_tj(bm_hp, [
        [(59.0, 0.0, -5.5), (59.0, 0.06, -5.5), (59.0, 0.0, -4.2)],
        [(85.0, 0.0, -5.5), (85.0, 0.06, -5.5), (85.0, 0.0, -4.2)],
    ], closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
    add_loft_tj(bm_hp, [
        [(59.0, 0.0, -25.0), (59.0, 0.06, -25.0), (57.5, 0.0, -25.0)],
        [(59.0, 0.0, -5.5),  (59.0, 0.06, -5.5),  (57.5, 0.0, -5.5)],
    ], closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)

    hp_h = 4.50
    hp_r = 4.44  # rises from 0.06 to 4.50!
    hp_segs = 14

    # 1a. North Halfpipe Wall (facing +Z, X in [62.0, 85.0], Z_toe=-25.0 -> Z_lip=-29.44 -> Z_back=-31.4)
    rings_n = []
    for x in (62.0, 68.0, 74.0, 80.0, 85.0):
        prof = [
            (x, 0.0, -31.4),
            (x, hp_h, -31.4),
            (x, hp_h, -29.44),
        ]
        for k in range(1, hp_segs + 1):
            theta = (k / hp_segs) * (math.pi * 0.5)
            z = -25.0 - hp_r * math.cos(theta)
            y = 4.50 - hp_r * math.sin(theta)
            prof.append((x, y, z))
        prof.append((x, 0.0, -25.0))
        rings_n.append(prof)
    add_loft_tj(bm_hp, rings_n, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=4)
    add_tube_along_points_tj(bm_hp, [(62.0, hp_h + 0.05, -29.44), (85.0, hp_h + 0.05, -29.44)], radius=0.10, sides=8, mat_idx=6)
    add_tube_along_points_tj(bm_hp, [(62.0, hp_h - 0.55, -29.36), (85.0, hp_h - 0.55, -29.36)], radius=0.055, sides=6, mat_idx=3)

    # 1b. East Halfpipe Wall (facing -X, Z in [-25.0, -7.0], X_toe=85.0 -> X_lip=89.44 -> X_back=91.4)
    rings_e = []
    for z in (-25.0, -20.5, -16.0, -11.5, -7.0):
        prof = [
            (91.4, 0.0, z),
            (91.4, hp_h, z),
            (89.44, hp_h, z),
        ]
        for k in range(1, hp_segs + 1):
            theta = (k / hp_segs) * (math.pi * 0.5)
            x = 85.0 + hp_r * math.cos(theta)
            y = 4.50 - hp_r * math.sin(theta)
            prof.append((x, y, z))
        prof.append((85.0, 0.0, z))
        rings_e.append(prof)
    add_loft_tj(bm_hp, rings_e, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=4)
    add_tube_along_points_tj(bm_hp, [(89.44, hp_h + 0.05, -25.0), (89.44, hp_h + 0.05, -7.0)], radius=0.10, sides=8, mat_idx=6)
    add_tube_along_points_tj(bm_hp, [(89.36, hp_h - 0.55, -25.0), (89.36, hp_h - 0.55, -7.0)], radius=0.055, sides=6, mat_idx=3)

    # 1c. Smooth Curved North-East Corner Quarter-Bowl (TRUE bowl pocket with inner flat floor corner radius = 3.0m!)
    # Sweep center at (85.0 - 3.0, -25.0 + 3.0)? No: center at (85.0, -25.0) with inner radius 0 -> outer radius hp_r
    # Wait: why did the corner look like a V-notch from the South camera?!
    # Because along ang=-45 deg, the lip was at (85 + 3.14, -25 - 3.14) while North lip ended at (85, -29.44) and East at (89.44, -25) —
    # those connect tangentially, EXCEPT the outer back wall (`6.4`) had a flat cap facing the wrong way because `prof` wasn't closed at Y=0!
    # Adding the bottom ground point `(85.0, 0.0, -25.0)` closes the solid manifold cleanly AND using `flip_winding=False` matches North/East!
    corner_segs = 12
    rings_c = []
    for i in range(corner_segs + 1):
        ang = math.radians(-90.0 + 90.0 * (i / corner_segs))
        ca, sa = math.cos(ang), math.sin(ang)
        prof = [
            (85.0 + ca * 6.4, 0.0, -25.0 + sa * 6.4),
            (85.0 + ca * 6.4, hp_h, -25.0 + sa * 6.4),
            (85.0 + ca * hp_r, hp_h, -25.0 + sa * hp_r),
        ]
        for k in range(1, hp_segs + 1):
            theta = (k / hp_segs) * (math.pi * 0.5)
            r = max(0.06, hp_r * math.cos(theta))
            y = 4.50 - hp_r * math.sin(theta)
            prof.append((85.0 + ca * r, y, -25.0 + sa * r))
        prof.append((85.0 + ca * 0.06, 0.0, -25.0 + sa * 0.06))
        rings_c.append(prof)
    add_loft_tj(bm_hp, rings_c, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=4)
    c_lip = [(85.0 + math.cos(math.radians(-90 + 90 * i / 12)) * hp_r, hp_h + 0.05,
              -25.0 + math.sin(math.radians(-90 + 90 * i / 12)) * hp_r) for i in range(13)]
    add_tube_along_points_tj(bm_hp, c_lip, radius=0.10, sides=8, mat_idx=6)
    c_cyan = [(85.0 + math.cos(math.radians(-90 + 90 * i / 12)) * (hp_r - 0.08), hp_h - 0.55,
               -25.0 + math.sin(math.radians(-90 + 90 * i / 12)) * (hp_r - 0.08)) for i in range(13)]
    add_tube_along_points_tj(bm_hp, c_cyan, radius=0.055, sides=6, mat_idx=3)

    # Keep South entrance (X in [59..86], Z=-4..-6) completely open for skating & @engine's east_holo_chamber_rail!
    finalize_bmesh(bm_hp, "COL_HoloHalfpipe", mats_hp, smooth=True, edge_split_deg=38)

    # 2. Glowing Cyan-Lit Rounded Archways (Trailer 00:48.5 signature rounded portal frames!)
    bm_arch = bmesh.new()

    def add_rounded_portal_arch(cx_a, cz_a, width, height, depth, along_z=False):
        """Build a sleek futuristic rounded-top doorway frame with glowing continuous cyan light loop."""
        hw = width * 0.5
        corner_r = min(2.4, hw * 0.35)
        # Generate 2D U-arch centerline path (u = lateral, y = vertical)
        pts_2d = []
        # Left pillar up
        pts_2d.append((-hw, 0.0))
        pts_2d.append((-hw, height - corner_r))
        # Top-left rounded fillet
        for k in range(1, 7):
            ang = math.pi - (k / 6.0) * (math.pi * 0.5)
            pts_2d.append((-hw + corner_r + math.cos(ang) * corner_r, height - corner_r + math.sin(ang) * corner_r))
        # Top-right rounded fillet
        for k in range(0, 7):
            ang = math.pi * 0.5 - (k / 6.0) * (math.pi * 0.5)
            pts_2d.append((hw - corner_r + math.cos(ang) * corner_r, height - corner_r + math.sin(ang) * corner_r))
        # Right pillar down
        pts_2d.append((hw, 0.0))

        # Convert to 3D and sweep sleek metallic frame + glowing inner cyan LED strip!
        pts_frame = []
        pts_glow = []
        for (u, y) in pts_2d:
            # Inward inset for cyan strip
            u_in = u * 0.945 if abs(u) > 0.5 else u
            y_in = y - (0.35 if y > height - corner_r * 0.6 else 0.0)
            if along_z:
                pts_frame.append((cx_a, y, cz_a + u))
                pts_glow.append((cx_a, max(0.1, y_in), cz_a + u_in))
            else:
                pts_frame.append((cx_a + u, y, cz_a))
                pts_glow.append((cx_a + u_in, max(0.1, y_in), cz_a))

        add_tube_along_points_tj(bm_arch, pts_frame, radius=depth * 0.5, sides=8, mat_idx=2)
        add_tube_along_points_tj(bm_arch, pts_glow, radius=0.11, sides=6, mat_idx=3)

    # South Grand Holo-Chamber Portal Arch (X=75.0, Z=-4.2, 15m wide x 9.6m tall!)
    add_rounded_portal_arch(75.0, -4.2, width=15.0, height=9.6, depth=0.90, along_z=False)
    # West Grand Holo-Chamber Portal Arch (X=58.4, Z=-16.0, 14.5m wide x 9.0m tall, cleanly below Y=10.7 Terrace hull!)
    add_rounded_portal_arch(58.4, -16.0, width=14.5, height=9.0, depth=0.85, along_z=True)

    # Glowing concentric cyan floor rings around the Holo-Dais (Y=0.08m)
    add_torus_ring_tj(bm_arch, CX, 0.08, CZ, major_r=3.6, minor_r=0.06, major_segs=36, minor_segs=6, flat_scale_y=0.35, mat_idx=3)
    add_torus_ring_tj(bm_arch, CX, 0.08, CZ, major_r=7.8, minor_r=0.07, major_segs=44, minor_segs=6, flat_scale_y=0.35, mat_idx=3)

    finalize_bmesh(bm_arch, "VIS_HoloArchways", mats_hp, smooth=True, edge_split_deg=42)

    # 3. Three Curved Cobalt-and-Chrome Banquette Ledges (`COL_HoloBench_1..3`, Trailer 00:48.5 homage!)
    mats_bench = [pal["chrome"], pal["cobalt_seat"], pal["alabaster_bright"], pal["cyan_glow"], pal["cobalt_deep"]]
    bench_arcs = [
        (1, 25.0, 82.0),     # South-East crescent banquette
        (2, 142.0, 198.0),   # West-South-West crescent banquette
        (3, 258.0, 316.0),   # North-North-West crescent banquette
    ]
    for b_idx, a0_d, a1_d in bench_arcs:
        bm_b = bmesh.new()
        segs = 12
        r_in = 5.45
        r_seat_out = 6.55
        r_back_out = 7.05
        # Sleek curved metallic banquette profile: low rounded bench seat (Y=0.66) + swept curved chrome back (Y=1.24)!
        rings_seat = []
        rings_back = []
        for i in range(segs + 1):
            ang = math.radians(a0_d + (a1_d - a0_d) * (i / segs))
            ca, sa = math.cos(ang), math.sin(ang)
            # Cobalt seat cushion block (Y=0.06..0.68)
            rings_seat.append([
                (CX + ca * r_in,       0.06, CZ + sa * r_in),
                (CX + ca * r_seat_out, 0.06, CZ + sa * r_seat_out),
                (CX + ca * r_seat_out, 0.68, CZ + sa * r_seat_out),
                (CX + ca * (r_in + 0.08), 0.68, CZ + sa * (r_in + 0.08)),
                (CX + ca * r_in,       0.58, CZ + sa * r_in),
            ])
            # Sleek sweeping pearl-chrome outer backrest (Y=0.06..1.24, curving slightly outward like 00:48.5!)
            rings_back.append([
                (CX + ca * r_seat_out, 0.06, CZ + sa * r_seat_out),
                (CX + ca * (r_back_out - 0.10), 0.06, CZ + sa * (r_back_out - 0.10)),
                (CX + ca * (r_back_out + 0.12), 0.72, CZ + sa * (r_back_out + 0.12)),
                (CX + ca * r_back_out, 1.24, CZ + sa * r_back_out),
                (CX + ca * (r_seat_out + 0.06), 1.24, CZ + sa * (r_seat_out + 0.06)),
                (CX + ca * r_seat_out, 0.68, CZ + sa * r_seat_out),
            ])
        add_loft_tj(bm_b, rings_seat, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=1)
        add_loft_tj(bm_b, rings_back, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
        # Glowing cyan contour stripe wrapping backrest exterior
        glow_pts = [
            (CX + math.cos(math.radians(a0_d + (a1_d - a0_d) * (i / segs))) * (r_back_out + 0.15),
             0.76,
             CZ + math.sin(math.radians(a0_d + (a1_d - a0_d) * (i / segs))) * (r_back_out + 0.15))
            for i in range(segs + 1)
        ]
        add_tube_along_points_tj(bm_b, glow_pts, radius=0.042, sides=6, mat_idx=3)
        finalize_bmesh(bm_b, f"COL_HoloBench_{b_idx}", mats_bench, smooth=True, edge_split_deg=38)

    # 4. Central Elevated Circular Holo-Table Dais (`COL_HoloDais`)
    mats_dais = [pal["chrome"], pal["cobalt_slate"], pal["alabaster_bright"], pal["cyan_glow"], pal["gold"]]
    bm_dais = bmesh.new()
    # Stepped base ring + tapered pedestal column + wide bevelled saucer holo-table (trailer 00:48.5!)
    add_cylinder_tj(bm_dais, CX, 0.06, CZ, 2.55, 2.35, 0.22, segments=28, mat_idx=1)
    add_cylinder_tj(bm_dais, CX, 0.28, CZ, 1.55, 1.42, 0.72, segments=28, mat_idx=0)
    # Wide overhanging chrome-and-white circular projector table top (radius 2.95m, top at Y=1.24m)
    add_cylinder_tj(bm_dais, CX, 0.96, CZ, 2.65, 2.95, 0.16, segments=32, mat_idx=2)
    add_cylinder_tj(bm_dais, CX, 1.12, CZ, 2.95, 2.82, 0.12, segments=32, mat_idx=0)
    # Recessed dark cobalt emitter deck + central glowing cyan projector emitter core
    add_cylinder_tj(bm_dais, CX, 1.18, CZ, 2.45, 2.45, 0.08, segments=28, mat_idx=1)
    add_cylinder_tj(bm_dais, CX, 1.24, CZ, 0.92, 0.85, 0.10, segments=24, mat_idx=3)
    add_torus_ring_tj(bm_dais, CX, 1.24, CZ, major_r=2.84, minor_r=0.06, major_segs=32, minor_segs=6, mat_idx=3)
    add_torus_ring_tj(bm_dais, CX, 0.28, CZ, major_r=2.36, minor_r=0.05, major_segs=28, minor_segs=6, mat_idx=4)
    finalize_bmesh(bm_dais, "COL_HoloDais", mats_dais, smooth=True, edge_split_deg=42)

    # 5. Rotating Glowing Holographic Earth/Multiverse Globe (`FX_HoloGlobe_Main` + Orbital Data Rings!)
    globe_y = 3.70
    bm_globe = bmesh.new()
    ret = bmesh.ops.create_uvsphere(bm_globe, u_segments=24, v_segments=16, radius=1.68)
    bmesh.ops.translate(bm_globe, vec=to_bl(CX, globe_y, CZ), verts=ret["verts"])
    for f in bm_globe.faces:
        f.material_index = 0
    finalize_bmesh(bm_globe, "FX_HoloGlobe_Main", [pal["holo_globe"]], smooth=True, origin_at_center=True)

    # One wide outer sleek architectural cyan-gold halo ring (`VIS_` so ONLY `FX_HoloGlobe_Main` gets @fx-env's animated inner orbit rings!)
    bm_r1 = bmesh.new()
    add_torus_ring_tj(bm_r1, CX, globe_y, CZ, major_r=3.10, minor_r=0.045, major_segs=36, minor_segs=6, tilt_x_deg=18, tilt_z_deg=-14, arc_start_deg=15, arc_end_deg=335, mat_idx=0)
    finalize_bmesh(bm_r1, "VIS_HoloGlobe_OuterHalo", [pal["cyan_glow"]], smooth=True, origin_at_center=True)

    # Clean solid curved cobalt-blue interior gallery backdrop wall cleanly wrapping behind consoles (Y=4.4..11.2, solid thickness!)
    # Radius 16.8..17.6 cleanly inside the outer drum so zero exterior shell pokes through!
    mats_con = [pal["alabaster_bright"], pal["holo_wall"], pal["holo_screen"], pal["cyan_glow"], pal["gold"]]
    bm_con = bmesh.new()

    # Solid curved futuristic cobalt interior gallery wall along North & East (ang = -125..+45 deg, Y=4.3..11.2)
    # Radius 18.2..19.2 sits cleanly BEHIND North screen (Z=-31.1), East screen (X=89.6), AND NE corner bowl (r=17.4)!
    wall_rings = []
    for k in range(21):
        ang = math.radians(-125.0 + 170.0 * (k / 20.0))
        ca, sa = math.cos(ang), math.sin(ang)
        wall_rings.append([
            (CX + ca * 18.2, 4.3, CZ + sa * 18.2),
            (CX + ca * 19.2, 4.3, CZ + sa * 19.2),
            (CX + ca * 19.2, 11.2, CZ + sa * 19.2),
            (CX + ca * 18.2, 11.2, CZ + sa * 18.2),
        ])
    add_loft_tj(bm_con, wall_rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=1)

    # Horizontal glowing cyan interior cove light strip running along the curved gallery wall at Y=10.6!
    cove_pts = [
        (CX + math.cos(math.radians(-122.0 + 164.0 * k / 20.0)) * 18.0,
         10.6,
         CZ + math.sin(math.radians(-122.0 + 164.0 * k / 20.0)) * 18.0)
        for k in range(21)
    ]
    add_tube_along_points_tj(bm_con, cove_pts, radius=0.09, sides=6, mat_idx=3)

    # Clean flat cobalt-blue architectural console bulkhead behind North & East screens so zero seams show!
    add_box_tj(bm_con, 74.0, 7.6, -31.8, 22.0, 6.4, 0.8, mat_idx=1)
    add_box_tj(bm_con, 90.8, 7.6, -16.5, 0.8, 6.4, 17.0, mat_idx=1)

    # North Panoramic Command Screen (facing +Z, centered at X=74.0, Y=7.5, Z=-31.1, 14m wide x 4.4m tall!)
    add_box_tj(bm_con, 74.0, 7.5, -31.1, 14.6, 4.8, 0.45, bevel=0.14, mat_idx=0)  # Pearl-white bezel
    add_box_tj(bm_con, 74.0, 7.5, -30.82, 13.8, 4.1, 0.12, mat_idx=2)            # Glowing cyan-blue holo screen
    add_box_tj(bm_con, 74.0, 9.62, -30.72, 13.9, 0.14, 0.08, mat_idx=3)
    add_box_tj(bm_con, 74.0, 5.38, -30.72, 13.9, 0.14, 0.08, mat_idx=3)
    add_torus_ring_tj(bm_con, 74.0, 7.5, -30.70, major_r=1.35, minor_r=0.06, major_segs=28, minor_segs=6, tilt_x_deg=90, mat_idx=3)
    add_torus_ring_tj(bm_con, 74.0, 7.5, -30.70, major_r=0.82, minor_r=0.045, major_segs=24, minor_segs=6, tilt_x_deg=90, mat_idx=4)
    for bx_off, bar_h in ((-5.2, 1.4), (-4.5, 2.3), (-3.8, 1.8), (-3.1, 2.6), (3.4, 2.0), (4.2, 1.5), (5.0, 2.5)):
        add_box_tj(bm_con, 74.0 + bx_off, 6.3 + bar_h * 0.5, -30.72, 0.36, bar_h, 0.06, mat_idx=3)

    # East Panoramic Command Screen (facing -X, centered at X=89.6, Y=7.5, Z=-16.5, 11.5m wide x 4.2m tall!)
    add_box_tj(bm_con, 89.8, 7.5, -16.5, 0.45, 4.6, 12.0, bevel=0.14, mat_idx=0)
    add_box_tj(bm_con, 89.52, 7.5, -16.5, 0.12, 3.9, 11.2, mat_idx=2)
    add_box_tj(bm_con, 89.42, 9.52, -16.5, 0.08, 0.14, 11.3, mat_idx=3)
    add_box_tj(bm_con, 89.42, 5.48, -16.5, 0.08, 0.14, 11.3, mat_idx=3)
    for bz_off, bar_h in ((-3.8, 2.1), (-3.0, 1.4), (-2.2, 2.6), (2.4, 1.9), (3.2, 2.4), (4.0, 1.6)):
        add_box_tj(bm_con, 89.42, 6.3 + bar_h * 0.5, -16.5 + bz_off, 0.06, bar_h, 0.36, mat_idx=3)
    add_torus_ring_tj(bm_con, 89.40, 7.5, -16.5, major_r=1.20, minor_r=0.055, major_segs=24, minor_segs=6, tilt_z_deg=90, mat_idx=3)

    finalize_bmesh(bm_con, "VIS_HoloConsoles", mats_con, smooth=True, edge_split_deg=40)

    # 7. Vaulted Skylight Ceiling Oculus Ring (`VIS_HoloCeilingVault`, Trailer 00:51.0 homage!)
    bm_ceil = bmesh.new()
    y_ceil = 13.4
    # Glowing amber-gold & cyan concentric interior skylight oculus rings looking up into the shattered dome!
    add_torus_ring_tj(bm_ceil, CX, y_ceil, CZ, major_r=12.6, minor_r=0.35, major_segs=36, minor_segs=8, mat_idx=5)
    add_torus_ring_tj(bm_ceil, CX, y_ceil - 0.15, CZ, major_r=11.9, minor_r=0.12, major_segs=36, minor_segs=6, mat_idx=3)
    # 8 radial champagne-gold vaulted ceiling ribs connecting the outer drum to the inner oculus ring!
    for k in range(8):
        ang = math.radians(k * 45.0 + 22.5)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (CX + ca * 17.4, 10.6, CZ + sa * 17.4),
            (CX + ca * 15.2, 12.6, CZ + sa * 15.2),
            (CX + ca * 12.6, y_ceil, CZ + sa * 12.6),
        ]
        add_tube_along_points_tj(bm_ceil, pts, radius=0.36, radius_end=0.22, sides=6, mat_idx=5)
    finalize_bmesh(bm_ceil, "VIS_HoloCeilingVault", mats_hp, smooth=True, edge_split_deg=42)


def build_east_mega_quarterpipe(pal):
    """
    East Perimeter Curved Gold-and-White Mega Quarterpipe at X=104 (`COL_EastMegaQP`),
    facing West (-X), spanning Z in [-38, 4], rising smoothly from Y=0 to Y=8.0m!
    """
    mats = [
        pal["alabaster"],        # 0
        pal["gold"],             # 1
        pal["gold_bright"],      # 2
        pal["cyan_glow"],        # 3
        pal["cobalt_slate"],     # 4
        pal["travertine"],       # 5
    ]
    bm = bmesh.new()

    h_qp = 8.0
    r_qp = 7.2
    x_lip = 103.2
    x_back = 105.6
    z_min, z_max = -38.0, 4.0
    z_steps = 16
    v_segs = 14

    rings = []
    for i in range(z_steps + 1):
        u = i / z_steps
        z = z_min + u * (z_max - z_min)
        # Subtle majestic inward crescent curve embracing the Golden Dome plaza!
        bow_x = -2.2 * math.sin(u * math.pi)
        prof = [
            (x_back + bow_x, 0.0, z),
            (x_back + bow_x, h_qp, z),
            (x_lip + bow_x, h_qp, z),
        ]
        # Short 0.8m near-vert top drop + smooth 7.2m quarter-circle transition to ground Y=0!
        prof.append((x_lip + bow_x, r_qp, z))
        for k in range(1, v_segs + 1):
            theta = (k / v_segs) * (math.pi * 0.5)
            # Center at (x_lip - r_qp, r_qp)
            x = (x_lip + bow_x - r_qp) + r_qp * math.cos(theta)
            y = r_qp - r_qp * math.sin(theta)
            prof.append((x, max(0.0, y), z))
        rings.append(prof)

    add_loft_tj(bm, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)

    # Gleaming gold coping bar along the entire 42m lip (Y=8.0m)
    lip_pts = [
        (x_lip - 2.2 * math.sin((i / z_steps) * math.pi), h_qp + 0.08, z_min + (i / z_steps) * (z_max - z_min))
        for i in range(z_steps + 1)
    ]
    add_tube_along_points_tj(bm, lip_pts, radius=0.14, sides=8, mat_idx=2)

    # Twin glowing cyan transition racing stripes sweeping along the vert face!
    for theta_frac in (0.28, 0.62):
        theta = theta_frac * (math.pi * 0.5)
        y_st = r_qp - r_qp * math.sin(theta)
        dx_st = -r_qp * (1.0 - math.cos(theta))
        st_pts = [
            (x_lip + dx_st - 2.2 * math.sin((i / z_steps) * math.pi) - 0.03,
             y_st,
             z_min + (i / z_steps) * (z_max - z_min))
            for i in range(z_steps + 1)
        ]
        add_tube_along_points_tj(bm, st_pts, radius=0.065, sides=6, mat_idx=3)

    # 7 sculptural curved champagne-gold sail-fin buttresses crowning the back spine!
    for k in range(7):
        u = k / 6.0
        z = z_min + u * (z_max - z_min)
        bow_x = -2.2 * math.sin(u * math.pi)
        fin_h = h_qp + 1.4 + 2.0 * math.sin(u * math.pi)
        fin_pts = [
            (x_back + bow_x + 0.8, 0.0, z),
            (x_back + bow_x + 1.4, h_qp * 0.55, z),
            (x_back + bow_x + 0.4, fin_h, z),
            (x_lip + bow_x + 0.3, h_qp + 0.4, z),
        ]
        add_tube_along_points_tj(bm, fin_pts, radius=0.38, radius_end=0.18, sides=6, mat_idx=1)

    finalize_bmesh(bm, "COL_EastMegaQP", mats, smooth=True, edge_split_deg=38)


def main():
    clear_scene()
    pal = get_east_palette()

    build_ribbon_pavilion_and_vert_shell(pal)
    build_upper_sky_terrace(pal)
    build_shattering_golden_dome(pal)
    build_holo_chamber_and_halfpipe(pal)
    build_east_mega_quarterpipe(pal)

    export_glb(OUT_PATH)


if __name__ == "__main__":
    main()
