"""
Blender 5.2 LTS Generator for `utopia_colonnade.glb`
REALITY B — EAST ZONE: Grand Sunlit Colonnade, 3 Bio-Containment Pods,
Warp Pad Plinth, and Curved Alabaster Botanical Terraces & Quarterpipes.

Run: /usr/bin/blender --background --python /home/saint/playground/sk8r/blender/east/build_utopia_colonnade.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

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
    add_alien_flora_cluster_tj,
    export_glb,
)

OUT_PATH = "/home/saint/playground/sk8r/public/assets/east/utopia_colonnade.glb"


def build_colonnade_deck(pal):
    """Elevated sunlit travertine & alabaster colonnade deck (Y=3.5m) + North Warp Balcony."""
    # Materials: 0:alabaster, 1:travertine, 2:gold, 3:gold_deep, 4:cobalt_slate, 5:cyan_glow, 6:sandstone
    mats = [
        pal["alabaster"],
        pal["travertine"],
        pal["gold"],
        pal["gold_deep"],
        pal["cobalt_slate"],
        pal["cyan_glow"],
        pal["sandstone"],
    ]
    bm = bmesh.new()

    # Main Colonnade Deck: X in [30, 58], Z in [14, 44], chamfered corners, Y=0..3.5
    cham = 2.0
    main_pts = [
        (30.0 + cham, 14.0),
        (58.0 - cham, 14.0),
        (58.0, 14.0 + cham),
        (58.0, 44.0 - cham),
        (58.0 - cham, 44.0),
        (30.0 + cham, 44.0),
        (30.0, 44.0 - cham),
        (30.0, 14.0 + cham),
    ]
    # Lower stepped skirt base (Y=0..0.55)
    skirt_pts = [(x + (0.45 if x > 44 else -0.45), z + (0.45 if z > 29 else -0.45)) for (x, z) in main_pts]
    add_extruded_poly_tj(bm, skirt_pts, 0.0, 0.55, mat_idx=0, top_mat_idx=2)

    # Core structural plinth (Y=0.55..3.25)
    add_extruded_poly_tj(bm, main_pts, 0.55, 3.25, mat_idx=0, top_mat_idx=1)

    # Top travertine skateable deck slab (Y=3.25..3.50) with crisp beveled rim
    add_extruded_poly_tj(bm, main_pts, 3.25, 3.50, mat_idx=2, top_mat_idx=1, bevel_top=0.06)

    # North Warp Balcony extending smoothly to Z=7.5 around X in [41.5, 50.5] at Y=3.50m
    balc_pts = [
        (41.5, 14.4),
        (50.5, 14.4),
        (50.5, 9.6),
        (49.2, 7.6),
        (47.2, 6.8),
        (44.8, 6.8),
        (42.8, 7.6),
        (41.5, 9.6),
    ]
    add_extruded_poly_tj(bm, balc_pts, 0.0, 3.25, mat_idx=0, top_mat_idx=2)
    add_extruded_poly_tj(bm, balc_pts, 3.25, 3.50, mat_idx=2, top_mat_idx=1, bevel_top=0.05)

    # Recessed cobalt-slate tech bays along outer East & West & North plinth faces
    for z_bay in (18.5, 29.0, 39.5):
        # East face bay
        add_box_tj(bm, 58.05, 1.9, z_bay, 0.25, 2.1, 6.2, mat_idx=4)
        add_box_tj(bm, 58.18, 2.95, z_bay, 0.12, 0.16, 6.0, mat_idx=5)  # Cyan strip
        add_box_tj(bm, 58.18, 0.85, z_bay, 0.12, 0.16, 6.0, mat_idx=2)  # Gold trim
    # West face bays flanking stairs
    for z_bay in (17.5, 40.5):
        add_box_tj(bm, 29.95, 1.9, z_bay, 0.25, 2.1, 4.6, mat_idx=4)
        add_box_tj(bm, 29.82, 2.95, z_bay, 0.12, 0.16, 4.4, mat_idx=5)

    # Recessed cobalt-slate front panel on North Warp Balcony
    add_box_tj(bm, 46.0, 1.9, 6.8, 2.8, 2.0, 0.22, mat_idx=4)
    add_box_tj(bm, 46.0, 2.95, 6.72, 2.6, 0.16, 0.12, mat_idx=5)

    # Subtle decorative geometric gold, cobalt-slate & cyan floor inlays (trailer 00:23.5 homage!)
    bm_inlay = bmesh.new()
    # Recessed cool-slate geometric courtyard runner strips contrasting warm travertine deck!
    add_box_tj(bm_inlay, 44.0, 3.508, 29.0, 18.8, 0.016, 23.6, mat_idx=4)
    add_box_tj(bm_inlay, 44.0, 3.512, 29.0, 16.4, 0.016, 20.8, mat_idx=1)
    # Glowing cyan conduit strips tracing the deck perimeter & framing the bio-pods
    for x_line in (34.4, 53.6):
        add_box_tj(bm_inlay, x_line, 3.520, 29.0, 0.22, 0.024, 24.4, mat_idx=5)
    for z_line in (17.0, 41.0):
        add_box_tj(bm_inlay, 44.0, 3.520, z_line, 19.4, 0.024, 0.22, mat_idx=5)
    # Cross-axis gold brass inlay runners
    add_box_tj(bm_inlay, 44.0, 3.518, 29.0, 19.2, 0.020, 0.42, mat_idx=2)
    add_box_tj(bm_inlay, 46.0, 3.518, 14.5, 0.42, 0.020, 11.5, mat_idx=2)
    # Circular cyan halo conduits around the two deck Bio-Pods (38, 3.5, 29) & (52, 3.5, 20)
    for bx, bz in ((38.0, 29.0), (52.0, 20.0)):
        add_torus_ring_tj(bm_inlay, bx, 3.524, bz, major_r=2.85, minor_r=0.08, major_segs=28, minor_segs=6, flat_scale_y=0.35, mat_idx=5)
        add_torus_ring_tj(bm_inlay, bx, 3.520, bz, major_r=3.18, minor_r=0.11, major_segs=28, minor_segs=6, flat_scale_y=0.30, mat_idx=2)

    # Low sculpted alabaster-and-gold perimeter planter walls along outer East edge & corners (leaving stairs & banks clear)
    for z_seg in (16.5, 41.5):
        add_box_tj(bm, 57.6, 3.95, z_seg, 0.75, 0.90, 3.2, bevel=0.06, mat_idx=0)
        add_box_tj(bm, 57.6, 4.43, z_seg, 0.82, 0.08, 3.26, mat_idx=2)
        add_box_tj(bm, 57.2, 3.72, z_seg, 0.08, 0.10, 3.1, mat_idx=5)

    finalize_bmesh(bm, "COL_ColonnadeDeck", mats, smooth=False)
    finalize_bmesh(bm_inlay, "VIS_ColonnadeFloorInlays", mats, smooth=True, edge_split_deg=40)


def build_colonnade_columns_and_canopy(pal):
    """
    8 towering chamfered fluted champagne-gold columns (height 13m, Y=3.5..16.5)
    supporting an ornate coffered warm-gold canopy roof with skylight apertures (Y=16.5..18.5).
    """
    mats = [
        pal["gold"],          # 0
        pal["gold_deep"],     # 1
        pal["alabaster"],     # 2
        pal["cyan_glow"],     # 3
        pal["gold_bright"],   # 4
    ]
    bm_cols = bmesh.new()
    bm_roof = bmesh.new()

    col_positions = [
        (31.6, 15.8), (31.6, 24.4), (31.6, 33.2), (31.6, 42.2),
        (56.4, 15.8), (56.4, 24.4), (56.4, 33.2), (56.4, 42.2),
    ]
    y0 = 3.50
    col_h = 13.0  # Top at 16.50

    for (cx, cz) in col_positions:
        # Tiered classical chamfered plinth base (matching trailer 00:23.5!)
        add_box_tj(bm_cols, cx, y0 + 0.25, cz, 2.35, 0.50, 2.35, bevel=0.08, mat_idx=1)
        add_box_tj(bm_cols, cx, y0 + 0.72, cz, 2.00, 0.46, 2.00, bevel=0.07, mat_idx=0)
        add_box_tj(bm_cols, cx, y0 + 1.05, cz, 1.72, 0.22, 1.72, bevel=0.04, mat_idx=4)
        # Subtle glowing cyan accent ring near plinth top
        add_box_tj(bm_cols, cx, y0 + 0.52, cz, 2.12, 0.08, 2.12, mat_idx=3)

        # Tall chamfered square fluted column shaft (Y = y0 + 1.16 .. y0 + 11.7)
        shaft_h = 10.54
        shaft_cy = y0 + 1.16 + shaft_h * 0.5
        add_box_tj(bm_cols, cx, shaft_cy, cz, 1.40, shaft_h, 1.40, bevel=0.14, mat_idx=0)

        # Vertical bronze flute pilasters on all 4 faces (gives crisp sunlit relief!)
        for dx, dz in ((-0.71, 0), (0.71, 0), (0, -0.71), (0, 0.71)):
            for offset in (-0.28, 0.28):
                fx = cx + dx + (0 if dx != 0 else offset)
                fz = cz + dz + (0 if dz != 0 else offset)
                sx = 0.08 if dx != 0 else 0.14
                sz = 0.08 if dz != 0 else 0.14
                add_box_tj(bm_cols, fx, shaft_cy, fz, sx, shaft_h - 0.5, sz, mat_idx=1)

        # Horizontal bronze architectural banding rings along shaft
        for frac in (0.33, 0.67):
            by = y0 + 1.16 + shaft_h * frac
            add_box_tj(bm_cols, cx, by, cz, 1.52, 0.18, 1.52, bevel=0.04, mat_idx=1)

        # Layered sculptural geometric capital (Y = y0 + 11.7 .. y0 + 13.0)
        add_box_tj(bm_cols, cx, y0 + 11.92, cz, 1.72, 0.44, 1.72, bevel=0.06, mat_idx=4)
        add_box_tj(bm_cols, cx, y0 + 12.38, cz, 2.10, 0.48, 2.10, bevel=0.08, mat_idx=0)
        add_box_tj(bm_cols, cx, y0 + 12.82, cz, 2.42, 0.40, 2.42, bevel=0.06, mat_idx=1)

    # Ornate Coffered Canopy Roof (Y = 16.50 .. 18.60) with 3 dramatic open skylight apertures!
    y_roof = y0 + col_h  # 16.50
    # Main outer perimeter entablature beams (West, East, North, South)
    # West beam: X in [29.6, 34.4], Z in [13.6, 44.4]
    add_box_tj(bm_roof, 32.0, y_roof + 0.75, 29.0, 4.8, 1.50, 30.8, bevel=0.10, mat_idx=0)
    # East beam: X in [53.6, 58.4], Z in [13.6, 44.4]
    add_box_tj(bm_roof, 56.0, y_roof + 0.75, 29.0, 4.8, 1.50, 30.8, bevel=0.10, mat_idx=0)
    # North & South end beams spanning between East and West
    add_box_tj(bm_roof, 44.0, y_roof + 0.75, 15.2, 19.6, 1.50, 3.2, bevel=0.10, mat_idx=0)
    add_box_tj(bm_roof, 44.0, y_roof + 0.75, 42.8, 19.6, 1.50, 3.2, bevel=0.10, mat_idx=0)

    # 2 intermediate cross-beams dividing the roof into 3 huge dramatic open skylight bays!
    for z_beam in (24.4, 33.2):
        add_box_tj(bm_roof, 44.0, y_roof + 0.72, z_beam, 20.0, 1.35, 2.2, bevel=0.08, mat_idx=1)
        # Bright gold underside coffer ribs
        add_box_tj(bm_roof, 44.0, y_roof + 0.02, z_beam, 19.4, 0.14, 1.6, mat_idx=4)

    # Ornate coffered ceiling frames & recessed skylight louvers inside the 3 skylight bays
    # Side coffered ceiling bays above columns (visible when looking up, homage to 00:23.5!)
    for x_side in (32.0, 56.0):
        for z_cof in (17.5, 21.5, 26.8, 30.8, 35.8, 40.0):
            add_box_tj(bm_roof, x_side, y_roof - 0.06, z_cof, 2.6, 0.18, 2.6, bevel=0.04, mat_idx=1)
            add_box_tj(bm_roof, x_side, y_roof - 0.12, z_cof, 1.9, 0.10, 1.9, mat_idx=4)

    # Skylight aperture framing & slim sculptural gold cross-louvers (open to golden sky!)
    for z0, z1 in ((16.8, 23.3), (25.5, 32.1), (34.3, 41.2)):
        zc = 0.5 * (z0 + z1)
        zl = z1 - z0
        # Glowing warm/cyan cove rim on inner aperture edge
        add_box_tj(bm_roof, 34.48, y_roof + 0.35, zc, 0.14, 0.16, zl, mat_idx=3)
        add_box_tj(bm_roof, 53.52, y_roof + 0.35, zc, 0.14, 0.16, zl, mat_idx=3)
        # Sleek thin golden aerodynamic bridge louvers high across aperture (casting sunlit stripes!)
        for f_louv in (0.33, 0.67):
            zl_pos = z0 + f_louv * zl
            add_box_tj(bm_roof, 44.0, y_roof + 1.20, zl_pos, 19.4, 0.32, 0.42, bevel=0.05, mat_idx=4)

    # Crown alabaster-white sweeping aerodynamic cornice eaves along East, West, North, South
    add_box_tj(bm_roof, 29.1, y_roof + 1.68, 29.0, 1.8, 0.55, 32.6, rot_z_deg=12.0, bevel=0.08, mat_idx=2)
    add_box_tj(bm_roof, 58.9, y_roof + 1.68, 29.0, 1.8, 0.55, 32.6, rot_z_deg=-12.0, bevel=0.08, mat_idx=2)
    add_box_tj(bm_roof, 44.0, y_roof + 1.68, 13.0, 31.0, 0.55, 1.8, rot_x_deg=-12.0, bevel=0.08, mat_idx=2)
    add_box_tj(bm_roof, 44.0, y_roof + 1.68, 45.0, 31.0, 0.55, 1.8, rot_x_deg=12.0, bevel=0.08, mat_idx=2)

    # Upper cornice gold trim band + cyan accent line
    add_box_tj(bm_roof, 29.55, y_roof + 1.25, 29.0, 0.25, 0.16, 31.4, mat_idx=3)
    add_box_tj(bm_roof, 58.45, y_roof + 1.25, 29.0, 0.25, 0.16, 31.4, mat_idx=3)

    finalize_bmesh(bm_cols, "COL_ColonnadeColumns", mats, smooth=False)
    finalize_bmesh(bm_roof, "VIS_ColonnadeCanopy", mats, smooth=False)


def build_staircase(
    name_suffix: str,
    start_top_tj,
    dir_down_xz,
    width: float,
    run_len: float,
    y_top: float,
    y_bot: float,
    num_steps: int,
    pal,
    include_hubbas: bool = True,
):
    """
    Build crisp visual marble steps (`VIS_ColonnadeStairs_*`), smooth invisible sloped
    collider ramp (`COL_ONLY_ColonnadeStairs_*`), and optional flanking skateable gold/cyan hubba ledges!
    start_top_tj: center of top edge (x, z)
    dir_down_xz: unit direction descending (dx, dz)
    """
    mats = [pal["travertine_dark"], pal["sandstone"], pal["gold"], pal["gold_deep"], pal["cyan_glow"]]
    dx, dz = dir_down_xz
    # Perpendicular right vector in XZ
    rx, rz = -dz, dx
    tx0, tz0 = start_top_tj
    dh = (y_top - y_bot) / num_steps
    ds = run_len / num_steps

    # 1. Visual crisp marble steps
    bm_vis = bmesh.new()
    for i in range(num_steps):
        step_y_top = y_top - i * dh
        # Step runs from s0 to s1 along dir_down
        s0 = i * ds
        s1 = (i + 1) * ds + 0.04  # slight overlap so zero cracks
        p0 = (tx0 + dx * s0, tz0 + dz * s0)
        p1 = (tx0 + dx * s1, tz0 + dz * s1)
        hw = width * 0.5
        quad_xz = [
            (p0[0] - rx * hw, p0[1] - rz * hw),
            (p0[0] + rx * hw, p0[1] + rz * hw),
            (p1[0] + rx * hw, p1[1] + rz * hw),
            (p1[0] - rx * hw, p1[1] - rz * hw),
        ]
        add_extruded_poly_tj(bm_vis, quad_xz, max(y_bot, step_y_top - dh - 0.15), step_y_top, mat_idx=0, top_mat_idx=1)
        # Sleek bronze-gold nosing strip on each step front
        n_s0 = (i + 1) * ds - 0.08
        n_s1 = (i + 1) * ds + 0.01
        np0 = (tx0 + dx * n_s0, tz0 + dz * n_s0)
        np1 = (tx0 + dx * n_s1, tz0 + dz * n_s1)
        n_quad = [
            (np0[0] - rx * hw, np0[1] - rz * hw),
            (np0[0] + rx * hw, np0[1] + rz * hw),
            (np1[0] + rx * hw, np1[1] + rz * hw),
            (np1[0] - rx * hw, np1[1] - rz * hw),
        ]
        add_extruded_poly_tj(bm_vis, n_quad, step_y_top - 0.05, step_y_top + 0.01, mat_idx=2, top_mat_idx=2)

    # Solid support wedge beneath stairs so no gaps visible from sides
    hw = width * 0.5
    p_top_l = (tx0 - rx * hw, tz0 - rz * hw)
    p_top_r = (tx0 + rx * hw, tz0 + rz * hw)
    p_bot_l = (tx0 + dx * run_len - rx * hw, tz0 + dz * run_len - rz * hw)
    p_bot_r = (tx0 + dx * run_len + rx * hw, tz0 + dz * run_len + rz * hw)
    rings_under = [
        [(p_top_l[0], y_bot, p_top_l[1]), (p_top_l[0], y_top - 0.25, p_top_l[1]), (p_bot_l[0], y_bot, p_bot_l[1])],
        [(p_top_r[0], y_bot, p_top_r[1]), (p_top_r[0], y_top - 0.25, p_top_r[1]), (p_bot_r[0], y_bot, p_bot_r[1])],
    ]
    add_loft_tj(bm_vis, rings_under, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
    finalize_bmesh(bm_vis, f"VIS_ColonnadeStairs_{name_suffix}", mats, smooth=False)

    # 2. Smooth sloped invisible collider ramp (`COL_ONLY_*`) flush across step nosings!
    bm_col = bmesh.new()
    # Slight lead-in at top & bottom for butter-smooth skating
    s_top_ext = -0.15
    s_bot_ext = run_len + 0.15
    thick = 0.25
    pt_t0 = (tx0 + dx * s_top_ext, tz0 + dz * s_top_ext)
    pt_b0 = (tx0 + dx * s_bot_ext, tz0 + dz * s_bot_ext)
    r_col = [
        [
            (pt_t0[0] - rx * hw, y_top, pt_t0[1] - rz * hw),
            (pt_b0[0] - rx * hw, y_bot, pt_b0[1] - rz * hw),
            (pt_b0[0] - rx * hw, max(y_bot - 0.05, y_bot - thick), pt_b0[1] - rz * hw),
            (pt_t0[0] - rx * hw, y_top - thick, pt_t0[1] - rz * hw),
        ],
        [
            (pt_t0[0] + rx * hw, y_top, pt_t0[1] + rz * hw),
            (pt_b0[0] + rx * hw, y_bot, pt_b0[1] + rz * hw),
            (pt_b0[0] + rx * hw, max(y_bot - 0.05, y_bot - thick), pt_b0[1] + rz * hw),
            (pt_t0[0] + rx * hw, y_top - thick, pt_t0[1] + rz * hw),
        ],
    ]
    add_loft_tj(bm_col, r_col, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
    finalize_bmesh(bm_col, f"COL_ONLY_ColonnadeStairs_{name_suffix}", [pal["col_only"]], smooth=False)

    # 3. Flanking sweeping bronze-gold & cyan-lit skateable hubba ledges (trailer 00:23.5 homage!)
    if include_hubbas:
        bm_hub = bmesh.new()
        hub_w = 0.95
        hub_h_above = 0.72
        for side_sign in (-1.0, 1.0):
            # Inner & outer lateral offsets
            c_lat = side_sign * (hw + hub_w * 0.5)
            in_lat = c_lat - hub_w * 0.5
            out_lat = c_lat + hub_w * 0.5

            # Build lofted sloping ledge from s=-0.5 to s=run_len+0.6
            prof_stations = [
                (-0.5, y_top + hub_h_above, y_bot),
                (0.0, y_top + hub_h_above, y_bot),
                (run_len, y_bot + hub_h_above, y_bot),
                (run_len + 0.6, y_bot + 0.28, y_bot),
            ]
            rings = []
            for s_pos, yt, yb in prof_stations:
                cx_s = tx0 + dx * s_pos
                cz_s = tz0 + dz * s_pos
                rings.append([
                    (cx_s + rx * in_lat, yb, cz_s + rz * in_lat),
                    (cx_s + rx * out_lat, yb, cz_s + rz * out_lat),
                    (cx_s + rx * out_lat, yt - 0.10, cz_s + rz * out_lat),
                    (cx_s + rx * (out_lat - 0.08), yt, cz_s + rz * (out_lat - 0.08)),
                    (cx_s + rx * (in_lat + 0.08), yt, cz_s + rz * (in_lat + 0.08)),
                    (cx_s + rx * in_lat, yt - 0.10, cz_s + rz * in_lat),
                ])
            add_loft_tj(bm_hub, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=3)

            # Gleaming champagne-gold grind coping cap along top slope
            cop_pts = [
                (tx0 + dx * (-0.45) + rx * c_lat, y_top + hub_h_above + 0.04, tz0 + dz * (-0.45) + rz * c_lat),
                (tx0 + dx * 0.0 + rx * c_lat, y_top + hub_h_above + 0.04, tz0 + dz * 0.0 + rz * c_lat),
                (tx0 + dx * run_len + rx * c_lat, y_bot + hub_h_above + 0.04, tz0 + dz * run_len + rz * c_lat),
                (tx0 + dx * (run_len + 0.55) + rx * c_lat, y_bot + 0.30, tz0 + dz * (run_len + 0.55) + rz * c_lat),
            ]
            add_tube_along_points_tj(bm_hub, cop_pts, radius=0.075, sides=8, mat_idx=2)

            # Glowing cyan edge strip running down the flank of each hubba!
            strip_lat = c_lat + side_sign * (hub_w * 0.5 + 0.03)
            st_pts = [
                (tx0 + dx * 0.0 + rx * strip_lat, y_top + hub_h_above - 0.22, tz0 + dz * 0.0 + rz * strip_lat),
                (tx0 + dx * run_len + rx * strip_lat, y_bot + hub_h_above - 0.22, tz0 + dz * run_len + rz * strip_lat),
            ]
            add_tube_along_points_tj(bm_hub, st_pts, radius=0.055, sides=6, mat_idx=4)

        finalize_bmesh(bm_hub, f"COL_ColonnadeHubbas_{name_suffix}", mats, smooth=False)


def build_curved_bank(
    name: str,
    top_center_xz,
    dir_down_xz,
    width: float,
    run_len: float,
    y_top: float,
    y_bot: float,
    pal,
    segs: int = 12,
    curve_power: float = 1.65,
):
    """Smooth curved alabaster-and-gold skateable bank ramp descending from y_top to y_bot."""
    mats = [pal["alabaster"], pal["gold"], pal["cyan_glow"], pal["travertine"]]
    bm = bmesh.new()
    dx, dz = dir_down_xz
    rx, rz = -dz, dx
    tx0, tz0 = top_center_xz
    hw = width * 0.5

    # Build smooth concave transition profile from s=0 (top) to s=run_len (bottom, tangent to ground!)
    # Concave skate transition: y(u) = y_bot + (y_top - y_bot) * (1 - u)^curve_power
    # At u=1 (bottom), dy/du = 0 -> buttery smooth tangent onto Y=0 ground!
    rings = []
    for side in (-hw, hw):
        prof = []
        # Bottom back corner
        prof.append((tx0 + rx * side, y_bot, tz0 + rz * side))
        # Curved skate surface from top down to bottom toe
        for k in range(segs + 1):
            u = k / segs
            s = u * run_len
            y = y_bot + (y_top - y_bot) * ((1.0 - u) ** curve_power)
            prof.append((tx0 + dx * s + rx * side, y, tz0 + dz * s + rz * side))
        rings.append(prof)

    add_loft_tj(bm, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)

    # Gold coping lip along the top edge
    p_l = (tx0 - rx * hw, y_top + 0.03, tz0 - rz * hw)
    p_r = (tx0 + rx * hw, y_top + 0.03, tz0 + rz * hw)
    add_tube_along_points_tj(bm, [p_l, p_r], radius=0.08, sides=8, mat_idx=1)

    # Glowing cyan edge lines along both sides of the curved bank
    for side_s in (-1.0, 1.0):
        c_pts = []
        for k in range(segs + 1):
            u = k / segs
            s = u * run_len
            y = y_bot + (y_top - y_bot) * ((1.0 - u) ** curve_power) + 0.03
            lat = side_s * (hw - 0.14)
            c_pts.append((tx0 + dx * s + rx * lat, y, tz0 + dz * s + rz * lat))
        add_tube_along_points_tj(bm, c_pts, radius=0.045, sides=6, mat_idx=2)

    finalize_bmesh(bm, name, mats, smooth=True, edge_split_deg=38)


def build_biopod(index: int, cx: float, y_base: float, cz: float, pal):
    """
    Build an iconic cylindrical glass Bio-Containment Pod (Trailer 00:25-00:27 homage!):
      - `COL_BioPod_Base_{index}`: stepped mossy-stone pedestal + sculpted pearl-white lower shell
      - `FX_BioPod_Glass_{index}`: glowing translucent cyan glass containment cylinder (origin at center!)
      - `VIS_BioPod_Cap_{index}`: metallic gold/white domed top cap + glowing cyan energy rings
      - `VIS_BioPod_Flora_{index}`: sculpted exotic alien-coral botanical tree/crystals inside!
    """
    mats_base = [pal["alabaster_bright"], pal["gold"], pal["travertine"], pal["cyan_glow"], pal["moss"], pal["cobalt_slate"]]
    bm_base = bmesh.new()

    # Outer travertine ring pedestal (radius 2.25 -> 2.15, height 0.24)
    add_cylinder_tj(bm_base, cx, y_base, cz, 2.25, 2.12, 0.24, segments=20, mat_idx=2)
    # Gleaming gold rim around pedestal
    add_torus_ring_tj(bm_base, cx, y_base + 0.24, cz, major_r=2.14, minor_r=0.06, major_segs=20, minor_segs=6, mat_idx=1)
    # Glowing cyan halo ring recessed in pedestal edge
    add_torus_ring_tj(bm_base, cx, y_base + 0.12, cz, major_r=2.24, minor_r=0.045, major_segs=20, minor_segs=5, mat_idx=3)

    # Lush circular mossy garden cushion encircling pod base (trailer 00:25.5 signature!)
    ret = bmesh.ops.create_icosphere(bm_base, subdivisions=1, radius=1.0)
    m_verts = ret["verts"]
    for v in m_verts:
        if v.co.z < 0:
            v.co.z *= 0.1
        v.co.x *= 1.88
        v.co.y *= 1.88
        v.co.z *= 0.44
    bmesh.ops.translate(bm_base, vec=to_bl(cx, y_base + 0.22, cz), verts=m_verts)
    for f in {f for v in m_verts for f in v.link_faces}:
        f.material_index = 4

    # Sleek tapered pearl-white metallic lower containment casing (trailer 00:27.5 diagonal-cut silhouette!)
    segs = 20
    rings = []
    # 5 vertical stations with diagonal top cut (higher on back +X/-Z, lower window dip on front -X/+Z!)
    h_fracs = [0.0, 0.35, 0.72, 0.94, 1.0]
    r_fracs = [1.34, 1.28, 1.23, 1.20, 1.15]
    for hf, rad in zip(h_fracs, r_fracs):
        ring = []
        for j in range(segs):
            ang = 2.0 * math.pi * j / segs
            # Oblique sculpted rim height variation (like trailer 00:27.5!)
            oblique_h = 1.95 + 0.55 * math.cos(ang - 0.8)
            y_p = y_base + 0.24 + hf * oblique_h
            ring.append((cx + math.cos(ang) * rad, y_p, cz + math.sin(ang) * rad))
        rings.append(ring)
    add_loft_tj(bm_base, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)

    # Metallic cobalt-slate inner deck inside pod base
    add_cylinder_tj(bm_base, cx, y_base + 0.24, cz, 1.14, 1.14, 1.45, segments=18, mat_idx=5)
    # Glowing cyan ring wrapping lower base + gold band
    add_torus_ring_tj(bm_base, cx, y_base + 0.62, cz, major_r=1.32, minor_r=0.05, major_segs=20, minor_segs=6, mat_idx=1)
    add_torus_ring_tj(bm_base, cx, y_base + 1.55, cz, major_r=1.22, minor_r=0.045, major_segs=20, minor_segs=6, mat_idx=3)

    finalize_bmesh(bm_base, f"COL_BioPod_Base_{index}", mats_base, smooth=True, edge_split_deg=42)

    # 2. Translucent Glass Containment Cylinder (`FX_BioPod_Glass_*`, origin at geometric center!)
    bm_glass = bmesh.new()
    y_glass_bot = y_base + 1.50
    glass_h = 3.65
    add_cylinder_tj(bm_glass, cx, y_glass_bot, cz, 1.16, 1.16, glass_h, segments=22, cap_ends=False, mat_idx=0)
    finalize_bmesh(bm_glass, f"FX_BioPod_Glass_{index}", [pal["biopod_glass"]], smooth=True, origin_at_center=True)

    # 3. Metallic Gold & Alabaster Domed Cap + Energy Rings (`VIS_BioPod_Cap_*`)
    mats_cap = [pal["alabaster_bright"], pal["gold"], pal["cyan_glow"], pal["cobalt_slate"]]
    bm_cap = bmesh.new()
    y_cap = y_glass_bot + glass_h  # y_base + 5.15
    # Glowing cyan collar ring right at top of glass
    add_torus_ring_tj(bm_cap, cx, y_cap, cz, major_r=1.18, minor_r=0.055, major_segs=20, minor_segs=6, mat_idx=2)
    # Metallic champagne-gold locking ring
    add_cylinder_tj(bm_cap, cx, y_cap + 0.02, cz, 1.24, 1.26, 0.24, segments=20, mat_idx=1)
    # Sleek rounded pearl-white dome cap
    cap_rings = []
    cap_profile = [
        (1.24, 0.26), (1.16, 0.46), (0.90, 0.66), (0.48, 0.78), (0.04, 0.82)
    ]
    for rad, dy in cap_profile:
        ring = []
        for j in range(18):
            ang = 2.0 * math.pi * j / 18
            ring.append((cx + math.cos(ang) * rad, y_cap + dy, cz + math.sin(ang) * rad))
        cap_rings.append(ring)
    add_loft_tj(bm_cap, cap_rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
    # 3 sleek vertical champagne-gold structural struts hugging the outside of the glass cylinder
    for k in range(3):
        ang = math.radians(k * 120.0 + index * 35.0)
        sx = cx + math.cos(ang) * 1.22
        sz = cz + math.sin(ang) * 1.22
        pts_strut = [
            (sx, y_base + 1.45, sz),
            (cx + math.cos(ang) * 1.25, y_base + 3.30, cz + math.sin(ang) * 1.25),
            (sx, y_cap + 0.20, sz),
        ]
        add_tube_along_points_tj(bm_cap, pts_strut, radius=0.055, sides=6, mat_idx=1)
    finalize_bmesh(bm_cap, f"VIS_BioPod_Cap_{index}", mats_cap, smooth=True, edge_split_deg=42)

    # 4. Sculpted Exotic Alien-Coral Botanical Tree & Floating Crystals Inside (`VIS_BioPod_Flora_*`)
    mats_flora = [
        pal["bark_gold"],      # 0
        pal["leaf_emerald"],   # 1
        pal["blossom_coral"],  # 2
        pal["blossom_peach"],  # 3
        pal["cyan_glow"],      # 4
        pal["moss"],           # 5
    ]
    bm_flora = bmesh.new()
    y_soil = y_base + 1.65
    # Mossy interior planter bed
    add_cylinder_tj(bm_flora, cx, y_soil - 0.15, cz, 1.02, 0.96, 0.28, segments=18, mat_idx=5)

    # Twisting double-helix alien coral trunk rising inside tank
    for strand in range(2):
        pts = []
        segs_t = 10
        for s in range(segs_t + 1):
            u = s / segs_t
            ang = u * math.pi * 2.2 + strand * math.pi + index
            rad = (0.34 * (1.0 - 0.55 * u)) * math.sin(u * math.pi * 0.9 + 0.15)
            pts.append((cx + math.cos(ang) * rad, y_soil + u * 2.75, cz + math.sin(ang) * rad))
        add_tube_along_points_tj(bm_flora, pts, radius=0.11, radius_end=0.035, sides=7, mat_idx=0)

    # Radiant exotic alien coral-magenta & peach orchid blossoms blooming mid-tank!
    add_alien_flora_cluster_tj(
        bm_flora, cx, y_soil + 0.25, cz,
        scale=0.68, seed=index * 3 + 1,
        mat_leaf=1, mat_blossom=2, mat_peach=3, mat_moss=5,
        include_mound=False,
    )
    # Upper suspended luminous coral crystal crown (homage to floating pink alien petals in trailer 00:27.5!)
    for p_idx in range(4):
        ang = math.radians(p_idx * 90.0 + index * 40.0)
        px = cx + math.cos(ang) * 0.34
        pz = cz + math.sin(ang) * 0.34
        py = y_soil + 2.05 + (p_idx % 2) * 0.35
        # Elongated glowing diamond petal/crystal
        add_cylinder_tj(bm_flora, px, py, pz, 0.02, 0.15, 0.42, segments=5, mat_idx=2 if p_idx % 2 == 0 else 3)
        add_cylinder_tj(bm_flora, px, py + 0.42, pz, 0.15, 0.01, 0.50, segments=5, mat_idx=2 if p_idx % 2 == 0 else 3)
    # Glowing cyan floating energy core crystal at tank center
    add_cylinder_tj(bm_flora, cx, y_soil + 2.30, cz, 0.01, 0.16, 0.28, segments=6, mat_idx=4)
    add_cylinder_tj(bm_flora, cx, y_soil + 2.58, cz, 0.16, 0.01, 0.28, segments=6, mat_idx=4)

    finalize_bmesh(bm_flora, f"VIS_BioPod_Flora_{index}", mats_flora, smooth=True, edge_split_deg=55)


def build_warp_pad(pal):
    """Warp Pad Plinth at (46, 3.5, 10) -> launches skaters to Golden Dome Upper Deck."""
    cx, y0, cz = 46.0, 3.50, 10.0
    mats = [pal["alabaster"], pal["gold"], pal["cobalt_slate"], pal["cyan_glow"]]
    bm_plinth = bmesh.new()

    # Sleek octagonal gold & alabaster portal plinth
    add_cylinder_tj(bm_plinth, cx, y0, cz, 2.25, 2.05, 0.18, segments=12, mat_idx=0)
    add_torus_ring_tj(bm_plinth, cx, y0 + 0.18, cz, major_r=1.98, minor_r=0.09, major_segs=24, minor_segs=8, mat_idx=1)
    add_cylinder_tj(bm_plinth, cx, y0 + 0.05, cz, 1.85, 1.85, 0.14, segments=24, mat_idx=2)
    # 4 sleek curved golden corner emitter fins pointing inward
    for k in range(4):
        ang = math.radians(k * 90.0 + 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (cx + ca * 2.18, y0 + 0.06, cz + sa * 2.18),
            (cx + ca * 2.08, y0 + 0.52, cz + sa * 2.08),
            (cx + ca * 1.82, y0 + 0.68, cz + sa * 1.82),
        ]
        add_tube_along_points_tj(bm_plinth, pts, radius=0.09, radius_end=0.04, sides=6, mat_idx=1)
        add_box_tj(bm_plinth, cx + ca * 1.86, y0 + 0.58, cz + sa * 1.86, 0.12, 0.14, 0.12, mat_idx=3)
    finalize_bmesh(bm_plinth, "COL_WarpPlinth_Colonnade", mats, smooth=True, edge_split_deg=40)

    # Swirling vortex energy disc (`FX_WarpPad_Colonnade`, origin at center!)
    bm_fx = bmesh.new()
    add_cylinder_tj(bm_fx, cx, y0 + 0.20, cz, 1.78, 1.78, 0.04, segments=28, mat_idx=0)
    finalize_bmesh(bm_fx, "FX_WarpPad_Colonnade", [pal["warp_vortex"]], smooth=True, origin_at_center=True)


def build_botanical_terraces_and_quarterpipes(pal):
    """
    Curved Alabaster Botanical Terraces & Quarterpipes in X in [26, 48], Z in [-42, 6].
    Leaves clean landing corridor around (42, 0, 4) for @blender-center's highway return descent ramp!
    """
    mats_terr = [
        pal["alabaster"],      # 0
        pal["gold"],           # 1
        pal["cyan_glow"],      # 2
        pal["moss"],           # 3
        pal["travertine"],     # 4
        pal["cobalt_slate"],   # 5
    ]

    # 1. Sweeping S-Curve Cascading Ribbon Planter Terraces along X in [26.5, 36.0], Z in [-34, 3]
    def make_ribbon_ledge(name, centerline_pts, half_w: float, height: float):
        bm = bmesh.new()
        n = len(centerline_pts)
        left_pts = []
        right_pts = []
        for i in range(n):
            p = centerline_pts[i]
            if i == 0:
                tx, tz = centerline_pts[1][0] - p[0], centerline_pts[1][1] - p[1]
            elif i == n - 1:
                tx, tz = p[0] - centerline_pts[i - 1][0], p[1] - centerline_pts[i - 1][1]
            else:
                tx, tz = centerline_pts[i + 1][0] - centerline_pts[i - 1][0], centerline_pts[i + 1][1] - centerline_pts[i - 1][1]
            ln = math.hypot(tx, tz) or 1.0
            nx, nz = -tz / ln, tx / ln
            left_pts.append((p[0] + nx * half_w, p[1] + nz * half_w))
            right_pts.append((p[0] - nx * half_w, p[1] - nz * half_w))
        poly = left_pts + list(reversed(right_pts))
        # Main alabaster body
        add_extruded_poly_tj(bm, poly, 0.0, height - 0.08, mat_idx=0, top_mat_idx=3)
        # Beveled champagne-gold skateable rim collar
        rim_l = [(p[0] + (left_pts[i][0] - p[0]) * 1.05, p[1] + (left_pts[i][1] - p[1]) * 1.05) for i, p in enumerate(centerline_pts)]
        rim_r = [(p[0] + (right_pts[i][0] - p[0]) * 1.05, p[1] + (right_pts[i][1] - p[1]) * 1.05) for i, p in enumerate(centerline_pts)]
        add_extruded_poly_tj(bm, rim_l + list(reversed(rim_r)), height - 0.14, height, mat_idx=1, top_mat_idx=3, bevel_top=0.04)

        # Glowing cyan light channel wrapping outer edge
        c_pts = [(p[0], height * 0.48, p[1]) for p in left_pts]
        add_tube_along_points_tj(bm, c_pts, radius=0.048, sides=6, mat_idx=2)
        c_pts_r = [(p[0], height * 0.48, p[1]) for p in right_pts]
        add_tube_along_points_tj(bm, c_pts_r, radius=0.048, sides=6, mat_idx=2)

        finalize_bmesh(bm, name, mats_terr, smooth=True, edge_split_deg=36)

    # Lower sweeping ribbon ledge (Z: -10 -> 2.5, X: 30..35, height 0.72m)
    ribbon_low_pts = []
    for k in range(13):
        t = k / 12.0
        z = -10.5 + t * 13.0
        x = 32.8 + 2.2 * math.sin(t * math.pi * 1.15)
        ribbon_low_pts.append((x, z))
    make_ribbon_ledge("COL_BotanicalLedge_RibbonLow", ribbon_low_pts, half_w=1.45, height=0.72)

    # Upper cascading ribbon ledge (Z: -33 -> -24, X: 29..36, height 1.35m)
    ribbon_high_pts = []
    for k in range(11):
        t = k / 10.0
        z = -33.5 + t * 9.5
        x = 31.8 + 2.6 * math.sin(t * math.pi * 0.95 + 0.3)
        ribbon_high_pts.append((x, z))
    make_ribbon_ledge("COL_BotanicalLedge_RibbonHigh", ribbon_high_pts, half_w=1.55, height=1.32)

    # Sleek Teardrop Manual Pad & Skateable Botanical Island in central East courtyard (X: 37..45, Z: -27..-14)
    bm_pad = bmesh.new()
    pad_pts = []
    for k in range(24):
        ang = 2.0 * math.pi * k / 24.0
        # Sculpted curved kidney/teardrop loop
        rx = 3.6 + 0.55 * math.cos(2.0 * ang)
        rz = 5.8 + 0.75 * math.sin(ang)
        pad_pts.append((41.2 + rx * math.cos(ang), -20.5 + rz * math.sin(ang)))
    add_extruded_poly_tj(bm_pad, pad_pts, 0.0, 0.52, mat_idx=0, top_mat_idx=4, bevel_top=0.05)
    # Recessed inner planter ring with gold coping
    inner_pts = [(41.2 + (x - 41.2) * 0.45, -20.5 + (z + 20.5) * 0.45) for (x, z) in pad_pts]
    add_extruded_poly_tj(bm_pad, inner_pts, 0.50, 0.92, mat_idx=1, top_mat_idx=3, bevel_top=0.04)
    # Glowing cyan skirt ring
    cyan_loop = [(x, 0.25, z) for (x, z) in pad_pts] + [(pad_pts[0][0], 0.25, pad_pts[0][1])]
    add_tube_along_points_tj(bm_pad, cyan_loop, radius=0.045, sides=6, mat_idx=2)
    finalize_bmesh(bm_pad, "COL_BotanicalLedge_Plaza", mats_terr, smooth=True, edge_split_deg=38)

    # 2. Smooth White-and-Gold Curved Quarterpipe Walls!
    # 2a. North Botanical Quarterpipe Wall (`COL_EastQuarterpipe_N`): X in [28, 46], Z in [-42, -34.5], facing +Z!
    bm_qp_n = bmesh.new()
    qp_segs = 14
    qp_h = 4.0
    qp_r = 4.0
    z_lip = -40.2
    z_back = -42.2
    x_stations = [28.0 + 18.0 * (i / 10.0) for i in range(11)]
    rings_n = []
    for x in x_stations:
        # Subtle graceful architectural bow in Z along the wall
        bow = -0.85 * math.sin(((x - 28.0) / 18.0) * math.pi)
        prof = []
        # Back bottom -> back top -> flat deck -> smooth quarter-circle curve down to ground!
        prof.append((x, 0.0, z_back + bow))
        prof.append((x, qp_h, z_back + bow))
        prof.append((x, qp_h, z_lip + bow))
        for k in range(qp_segs + 1):
            theta = (k / qp_segs) * (math.pi * 0.5)  # 0 at top lip -> pi/2 at ground toe
            y = qp_h - qp_r * math.sin(theta)
            z = z_lip + bow + qp_r * (1.0 - math.cos(theta))
            prof.append((x, max(0.0, y), z))
        rings_n.append(prof)
    add_loft_tj(bm_qp_n, rings_n, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
    # Gleaming gold coping bar along the curved top lip
    lip_pts = [(x, qp_h + 0.05, z_lip - 0.85 * math.sin(((x - 28.0) / 18.0) * math.pi)) for x in x_stations]
    add_tube_along_points_tj(bm_qp_n, lip_pts, radius=0.09, sides=8, mat_idx=1)
    # Glowing cyan inlay stripe across the quarterpipe transition mid-curve
    mid_pts = [(x, 1.85, z_lip - 0.85 * math.sin(((x - 28.0) / 18.0) * math.pi) + 0.68) for x in x_stations]
    add_tube_along_points_tj(bm_qp_n, mid_pts, radius=0.05, sides=6, mat_idx=2)
    # Sculpted gold architectural rib fins capping ends
    for x_end in (28.0, 46.0):
        add_box_tj(bm_qp_n, x_end, 2.1, -39.5, 0.45, 4.2, 5.4, bevel=0.08, mat_idx=1)
    finalize_bmesh(bm_qp_n, "COL_EastQuarterpipe_N", mats_terr, smooth=True, edge_split_deg=38)

    # 2b. West-Facing Curved Botanical Quarterpipe (`COL_EastQuarterpipe_W`): X in [26.0, 31.8], Z in [-23.5, -10.5], facing -X!
    bm_qp_w = bmesh.new()
    qp_w_h = 3.5
    qp_w_r = 3.5
    x_lip = 29.8
    x_back = 31.8
    z_stations = [-23.5 + 13.0 * (i / 8.0) for i in range(9)]
    rings_w = []
    for z in z_stations:
        bow_x = 0.55 * math.sin(((z + 23.5) / 13.0) * math.pi)
        prof = [
            (x_back + bow_x, 0.0, z),
            (x_back + bow_x, qp_w_h, z),
            (x_lip + bow_x, qp_w_h, z),
        ]
        for k in range(12 + 1):
            theta = (k / 12.0) * (math.pi * 0.5)
            y = qp_w_h - qp_w_r * math.sin(theta)
            x = x_lip + bow_x - qp_w_r * (1.0 - math.cos(theta))
            prof.append((x, max(0.0, y), z))
        rings_w.append(prof)
    add_loft_tj(bm_qp_w, rings_w, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=0)
    lip_w = [(x_lip + 0.55 * math.sin(((z + 23.5) / 13.0) * math.pi), qp_w_h + 0.05, z) for z in z_stations]
    add_tube_along_points_tj(bm_qp_w, lip_w, radius=0.085, sides=8, mat_idx=1)
    cyan_w = [(x_lip + 0.55 * math.sin(((z + 23.5) / 13.0) * math.pi) - 0.55, 1.60, z) for z in z_stations]
    add_tube_along_points_tj(bm_qp_w, cyan_w, radius=0.045, sides=6, mat_idx=2)
    finalize_bmesh(bm_qp_w, "COL_EastQuarterpipe_W", mats_terr, smooth=True, edge_split_deg=38)

    # 3. Lush Exotic Alien Floral Clusters & Sculptural Botanical Bushes (`VIS_AlienFlora_East`)
    mats_flora = [
        pal["leaf_emerald"],   # 0
        pal["blossom_coral"],  # 1
        pal["blossom_peach"],  # 2
        pal["moss"],           # 3
        pal["leaf_teal"],      # 4
    ]
    bm_flora = bmesh.new()
    flora_spots = [
        # Along lower curved ribbon planter (Y=0.72)
        (33.2, 0.72, -8.5, 1.05, 1),
        (34.6, 0.72, -4.0, 1.25, 2),
        (33.6, 0.72, 0.8, 1.00, 3),
        # Along upper curved ribbon planter (Y=1.32)
        (32.8, 1.32, -31.8, 1.20, 4),
        (34.2, 1.32, -28.0, 1.35, 5),
        (33.0, 1.32, -25.0, 1.05, 6),
        # Center of Teardrop Plaza Island (Y=0.92)
        (41.2, 0.92, -21.5, 1.30, 7),
        (41.2, 0.92, -18.8, 1.05, 8),
        # Crown planters behind North Quarterpipe (Y=4.0)
        (31.5, 4.00, -41.4, 1.15, 9),
        (37.0, 4.00, -42.0, 1.35, 10),
        (42.8, 4.00, -41.4, 1.15, 11),
        # Framing the Colonnade corners & perimeter planters (trailer 00:23.5 homage!)
        (57.6, 4.45, 16.5, 0.95, 12),
        (57.6, 4.45, 41.5, 0.95, 13),
        (28.5, 0.0, 11.5, 1.10, 14),
        (28.2, 0.0, 45.2, 1.15, 15),
        (59.8, 0.0, 12.2, 1.20, 16),
    ]
    for (fx, fy, fz, fsc, fseed) in flora_spots:
        add_alien_flora_cluster_tj(
            bm_flora, fx, fy, fz, scale=fsc, seed=fseed,
            mat_leaf=0 if fseed % 2 == 0 else 4,
            mat_blossom=1, mat_peach=2, mat_moss=3,
            include_mound=True,
        )

    # Sculptural smooth round solarpunk topiary shrubs (direct homage to trailer 01:01.5!)
    shrub_spots = [
        (34.0, 0.72, -6.2, 0.65),
        (33.5, 1.32, -29.8, 0.78),
        (35.0, 4.00, -41.8, 0.85),
        (39.5, 4.00, -41.8, 0.72),
        (29.2, 0.0, 13.0, 0.75),
        (59.5, 0.0, 14.5, 0.80),
        (30.4, 3.50, -17.0, 0.70),
    ]
    for (sx, sy, sz, sr) in shrub_spots:
        ret = bmesh.ops.create_icosphere(bm_flora, subdivisions=2, radius=sr)
        verts = ret["verts"]
        for v in verts:
            v.co.z *= 0.82
        bmesh.ops.translate(bm_flora, vec=to_bl(sx, sy + sr * 0.62, sz), verts=verts)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = 3

    finalize_bmesh(bm_flora, "VIS_AlienFlora_East", mats_flora, smooth=True, edge_split_deg=58)


def main():
    clear_scene()
    pal = get_east_palette()

    # 1. Grand Colonnade Deck & Inlays
    build_colonnade_deck(pal)

    # 2. 8 Towering Golden-Fluted Columns & Coffered Skylight Canopy
    build_colonnade_columns_and_canopy(pal)

    # 3. Dual Marble Staircases (West & South + North-East) with smooth COL_ONLY_* ramps & cyan/gold hubbas!
    # West Grand Staircase: X=30 -> 24.4, Z in [22.0, 35.0]
    build_staircase(
        "W", start_top_tj=(30.0, 28.5), dir_down_xz=(-1.0, 0.0),
        width=12.6, run_len=5.6, y_top=3.50, y_bot=0.0, num_steps=14, pal=pal, include_hubbas=True,
    )
    # South Grand Staircase: Z=44 -> 49.6, X in [37.0, 51.0]
    build_staircase(
        "S", start_top_tj=(44.0, 44.0), dir_down_xz=(0.0, 1.0),
        width=13.2, run_len=5.6, y_top=3.50, y_bot=0.0, num_steps=14, pal=pal, include_hubbas=True,
    )
    # North-East Promenade Staircase: Z=14 -> 8.6, X in [51.2, 56.8]
    build_staircase(
        "NE", start_top_tj=(54.0, 14.0), dir_down_xz=(0.0, -1.0),
        width=5.4, run_len=5.4, y_top=3.50, y_bot=0.0, num_steps=14, pal=pal, include_hubbas=True,
    )

    # 4. Sweeping Curved Alabaster Skateable Bank Ramps flanking the stairs & deck!
    build_curved_bank("COL_ColonnadeBank_WN", (30.0, 18.0), (-1.0, 0.0), width=5.4, run_len=5.4, y_top=3.50, y_bot=0.0, pal=pal)
    build_curved_bank("COL_ColonnadeBank_WS", (30.0, 39.8), (-1.0, 0.0), width=5.6, run_len=5.4, y_top=3.50, y_bot=0.0, pal=pal)
    build_curved_bank("COL_ColonnadeBank_SW", (33.3, 44.0), (0.0, 1.0), width=5.4, run_len=5.4, y_top=3.50, y_bot=0.0, pal=pal)
    build_curved_bank("COL_ColonnadeBank_SE", (54.7, 44.0), (0.0, 1.0), width=5.4, run_len=5.4, y_top=3.50, y_bot=0.0, pal=pal)
    build_curved_bank("COL_ColonnadeBank_E",  (58.0, 29.0), (1.0, 0.0), width=16.0, run_len=5.2, y_top=3.50, y_bot=0.0, pal=pal)
    build_curved_bank("COL_ColonnadeBank_NW", (37.8, 14.0), (0.0, -1.0), width=6.2, run_len=5.2, y_top=3.50, y_bot=0.0, pal=pal)

    # 5. Three Iconic Glass Bio-Containment Pods (exact required coordinates!)
    build_biopod(1, 38.0, 3.50, 29.0, pal)
    build_biopod(2, 52.0, 3.50, 20.0, pal)
    build_biopod(3, 32.0, 0.00, 8.0, pal)

    # 6. Warp Pad Plinth at (46, 3.5, 10)
    build_warp_pad(pal)

    # 7. Curved Alabaster Botanical Terraces & Quarterpipes (X in [26, 48], Z in [-42, 6])
    build_botanical_terraces_and_quarterpipes(pal)

    export_glb(OUT_PATH)


if __name__ == "__main__":
    main()
