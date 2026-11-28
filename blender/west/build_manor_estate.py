"""Generate Reality A West Hero Asset 1: manor_estate.glb (Grand Gothic X-Manor Estate)."""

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

OUT_PATH = "/home/saint/playground/sk8r/public/assets/west/manor_estate.glb"

# Armillary Courtyard center & clearance radius for concave terrace curve
ARM_CX = -45.0
ARM_CZ = -28.0
ARM_FOOT_R = 16.4   # Foot of concave quarterpipe facing Armillary Ring (outer bank foot is ~16.0m)
ARM_TOP_R = 19.2    # Top lip of concave quarterpipe on Manor Forecourt Terrace (Y = 4.0m)


def terrace_east_x(z):
    """Return East X boundary of the flat Y=4.0m Forecourt Terrace at given Z (Three.js)."""
    dz = z - ARM_CZ
    if abs(dz) < ARM_TOP_R:
        arc_x = ARM_CX - math.sqrt(max(0.0, ARM_TOP_R * ARM_TOP_R - dz * dz))
        return min(-54.0, arc_x)
    return -54.0


def build_forecourt_terrace(pal):
    """Build COL_ManorTerrace, East Stairs, curved South/North/Armillary quarterpipe banks."""
    terrace = ThreeMeshBuilder("COL_ManorTerrace")

    # Sample curved East edge of the Y=4.0m Forecourt Terrace from Z=-42 to Z=+8
    # Keep flat top at Y=4.0m, base at Y=0.0m, West tie-in at X=-76.0
    z_samples = []
    n_arc = 28
    for i in range(n_arc + 1):
        z = -42.0 + (8.0 - (-42.0)) * (i / n_arc)
        z_samples.append(z)

    poly_xz = [(-76.0, 8.0), (-76.0, -42.0)]
    for z in z_samples:
        poly_xz.append((terrace_east_x(z), z))

    # Main masonry terrace body (0.0 -> 3.82m) + stone cornice slab (3.82 -> 4.00m)
    terrace.add_prism_y(poly_xz, 0.0, 3.80, pal["brick_dark"], smooth=False)
    terrace.add_prism_y(poly_xz, 3.80, 4.00, pal["stone_paving"], smooth=False)

    # Recessed ornamental stone border trim along the straight East apron (Z in [-10.5, 8.15])
    terrace.add_box_bounds(-54.55, -53.88, 3.74, 4.02, -10.5, 8.15, pal["stone_light"], bevel=0.04)
    # Stone coping edge along South (Z=8) and North (Z=-42) terrace edges
    terrace.add_box_bounds(-75.5, -53.9, 3.78, 4.02, 7.65, 8.18, pal["stone_light"], bevel=0.04)
    terrace.add_box_bounds(-75.5, -58.2, 3.78, 4.02, -42.18, -41.65, pal["stone_light"], bevel=0.04)

    # Decorative stone buttresses & brick arches along the straight East retaining wall (Z in [-10.5, 8])
    for z_p in (-10.2, 3.5, 7.6):
        terrace.add_box_bounds(-54.2, -53.45, 0.0, 4.05, z_p - 0.45, z_p + 0.45, pal["stone_teal"], bevel=0.05)

    # Subtle gothic stone floor inlay strips on terrace top (flush at Y=4.005 so skateable)
    for x_in in (-70.0, -64.0, -58.5):
        z_start = -40.5 if x_in <= -65.0 else (-11.0 if x_in > -61.0 else -38.0)
        terrace.add_box_bounds(x_in - 0.25, x_in + 0.25, 3.96, 4.01, z_start, 6.8, pal["stone_teal"])
    terrace.finalize()

    # ------------------------------------------------------------------
    # Grand East Stone Steps (Z in [-10.5, -3.5], X=-54.0 -> -45.5, Y=4.0 -> 0.0)
    # Aligned with @engine's west_manor_stairs (Z=-6.5) & west_manor_balustrade_s (Z=7.5 -> -3.2)!
    # Visual crisp steps (VIS_ManorStairs) + smooth sloped collider (COL_ONLY_ManorStairs)
    # + Skateable angled Hubba cheek walls (COL_ManorStairCheeks)
    # ------------------------------------------------------------------
    vis_stairs = ThreeMeshBuilder("VIS_ManorStairs")
    num_steps = 12
    x_top, x_bot = -54.0, -45.5
    z_min, z_max = -10.5, -3.5
    dx = (x_bot - x_top) / num_steps
    dy = 4.0 / num_steps
    for i in range(num_steps):
        sx0 = x_top + i * dx
        sx1 = x_top + (i + 1) * dx
        sy_top = 4.0 - i * dy
        # Riser block + subtle nosing lip
        vis_stairs.add_box_bounds(sx0 - 0.15, sx1, 0.0, sy_top - 0.04, z_min, z_max, pal["stone_dark"])
        vis_stairs.add_box_bounds(sx0 - 0.10, sx1 + 0.04, sy_top - 0.06, sy_top, z_min, z_max, pal["stone_light"])
    vis_stairs.finalize()

    col_stairs = ThreeMeshBuilder("COL_ONLY_ManorStairs")
    pts_2d = [
        (0.0, x_top),
        (4.0, x_top),
        (0.0, x_bot),
    ]
    # Add wedge along Z (pts in (x, y))
    col_stairs.add_prism_axis([(x_top, 0.0), (x_bot, 0.0), (x_top, 4.0)], "z", z_min, z_max, pal["col_only"])
    col_stairs.finalize()

    # Skateable angled stone hubba cheek ledges flanking East Stairs
    cheeks = ThreeMeshBuilder("COL_ManorStairCheeks")
    for zc in (z_min - 0.65, z_max + 0.65):
        # Sloped hubba prism matching stairs + 0.55m proud ledge top
        hubba_pts = [
            (x_top - 0.4, 0.0),
            (x_bot + 0.6, 0.0),
            (x_bot + 0.6, 0.65),
            (x_top - 0.4, 4.55),
        ]
        cheeks.add_prism_axis(hubba_pts, "z", zc - 0.55, zc + 0.55, pal["stone_teal"])
        # Metallic bronze grind cap strip along top slope
        cap_pts = [
            (x_top - 0.42, 4.52),
            (x_bot + 0.62, 0.62),
            (x_bot + 0.62, 0.72),
            (x_top - 0.42, 4.62),
        ]
        cheeks.add_prism_axis(cap_pts, "z", zc - 0.58, zc + 0.58, pal["coping_metal"])
        # Bottom square newel plinth + gothic stone finial urn
        cheeks.add_box_bounds(x_bot + 0.2, x_bot + 1.4, 0.0, 1.35, zc - 0.65, zc + 0.65, pal["stone_light"], bevel=0.05)
        cheeks.add_cylinder(x_bot + 0.8, 1.35, zc, 0.36, 0.22, 0.35, 10, pal["stone_teal"], smooth=True)
        cheeks.add_cylinder(x_bot + 0.8, 1.70, zc, 0.22, 0.42, 0.45, 10, pal["bronze_dark"], smooth=True)
        cheeks.add_sphere(x_bot + 0.8, 2.20, zc, 0.24, 0.22, 0.24, 10, 6, pal["gold_dark"], smooth=True)
    cheeks.finalize()

    # ------------------------------------------------------------------
    # Sweeping Curved Skateable Stone Quarterpipe / Bank Flanks (North & South)
    # ------------------------------------------------------------------
    def build_quarterpipe_bank(name, x0, x1, z_top, z_dir, depth, height):
        """Build a silky smooth curved quarterpipe bank descending from z_top (Y=height) along z_dir to Y=0."""
        mb = ThreeMeshBuilder(name, smooth=True)
        n_seg = 12
        # Build closed 2D cross-section in (y, z) and extrude along X
        # Curve shape: smooth hyperbolic/circular transition so skaters pump effortlessly!
        prof_yz = [(0.0, z_top)]
        for i in range(n_seg + 1):
            t = i / n_seg  # 0 at bottom (z_top + z_dir * depth), 1 at top (z_top)
            # Smooth quarter-ellipse transition (gentle slope at bottom, steeper kick at top)
            ang = t * (math.pi * 0.5)
            z_cur = z_top + z_dir * depth * (1.0 - math.sin(ang))
            y_cur = height * (1.0 - math.cos(ang))
            prof_yz.append((y_cur, z_cur))
        # Ensure clean closed polygon from bottom foot back to (0, z_top)
        # Reorder so (0, z_top) -> (0, z_foot) -> curve -> (height, z_top)
        curve_pts = []
        for i in range(n_seg + 1):
            t = i / n_seg
            ang = t * (math.pi * 0.5)
            z_cur = z_top + z_dir * depth * (1.0 - math.sin(ang))
            y_cur = height * (1.0 - math.cos(ang))
            curve_pts.append((y_cur, z_cur))
        poly = [(0.0, z_top)] + curve_pts
        mb.add_prism_axis(poly, "x", x0, x1, pal["stone_paving"], smooth=True)
        # Beveled coping bar right along top lip (z_top, y=height)
        mb.add_box_bounds(x0, x1, height - 0.08, height + 0.05, z_top - 0.12, z_top + 0.12, pal["coping_metal"], bevel=0.03)
        # End stone wing buttresses framing the bank
        for xe in (x0 - 0.35, x1 + 0.35):
            mb.add_box_bounds(
                xe - 0.35, xe + 0.35, 0.0, height + 0.35,
                min(z_top, z_top + z_dir * depth * 0.55),
                max(z_top, z_top + z_dir * depth * 0.55),
                pal["stone_teal"], bevel=0.05, smooth=False
            )
        mb.finalize()

    # South Quarterpipe Bank: Z=8.0 -> Z=14.6, X in [-74.0, -55.0]
    build_quarterpipe_bank("COL_ManorBank_S", -74.0, -55.0, 8.0, +1.0, 6.6, 4.0)
    # North Quarterpipe Bank: Z=-42.0 -> Z=-48.6, X in [-74.0, -58.5]
    build_quarterpipe_bank("COL_ManorBank_N", -74.0, -58.5, -42.0, -1.0, 6.6, 4.0)

    # ------------------------------------------------------------------
    # Concave Curved Stone Transition Bank facing Armillary Courtyard (COL_ManorBank_Armillary)
    # Curves cleanly from foot radius ARM_FOOT_R=16.4 (Y=0) up to terrace edge ARM_TOP_R=19.2 (Y=4.0)
    # ------------------------------------------------------------------
    arm_bank = ThreeMeshBuilder("COL_ManorBank_Armillary", smooth=True)
    # Strictly inside Z in [-41.9, -11.9] and X <= -54.0 so zero overlap with stairs or North bank!
    theta0 = math.radians(123.0)
    theta1 = math.radians(226.5)
    n_ang = 20
    n_prof = 10
    rings = []
    for ia in range(n_ang + 1):
        th = theta0 + (theta1 - theta0) * (ia / n_ang)
        ct, st = math.cos(th), math.sin(th)
        ring = []
        # Bottom back corner under terrace -> foot -> curved slope -> top lip -> back down
        ring.append((ARM_CX + ARM_TOP_R * ct, 0.0, ARM_CZ + ARM_TOP_R * st))
        for ip in range(n_prof + 1):
            t = ip / n_prof
            ang = t * (math.pi * 0.5)
            r_cur = ARM_FOOT_R + (ARM_TOP_R - ARM_FOOT_R) * math.sin(ang)
            y_cur = 4.0 * (1.0 - math.cos(ang))
            ring.append((ARM_CX + r_cur * ct, y_cur, ARM_CZ + r_cur * st))
        rings.append(ring)
    arm_bank.add_loft(rings, pal["stone_paving"], closed_u=False, closed_v=True, cap_ends=True, smooth=True)

    # Coping rim curve along top of concave bank
    coping_rings = []
    for ia in range(n_ang + 1):
        th = theta0 + (theta1 - theta0) * (ia / n_ang)
        ct, st = math.cos(th), math.sin(th)
        r_in = ARM_TOP_R - 0.14
        r_out = ARM_TOP_R + 0.14
        coping_rings.append([
            (ARM_CX + r_in * ct, 3.92, ARM_CZ + r_in * st),
            (ARM_CX + r_out * ct, 3.92, ARM_CZ + r_out * st),
            (ARM_CX + r_out * ct, 4.05, ARM_CZ + r_out * st),
            (ARM_CX + r_in * ct, 4.05, ARM_CZ + r_in * st),
        ])
    arm_bank.add_loft(coping_rings, pal["coping_metal"], closed_u=False, closed_v=True, cap_ends=True, smooth=True)
    arm_bank.finalize()


def build_manor_facade_and_roof(pal):
    """Build Monumental Gothic X-Manor Facade, Central Bell-Tower Turret, Twin Wings, Dormers, X-Crest."""
    # ------------------------------------------------------------------
    # 1. Solid Building Base Collider (COL_ManorBase)
    # ------------------------------------------------------------------
    base = ThreeMeshBuilder("COL_ManorBase")
    # Main central block + wings (X in [-102, -74], Z in [-46, 8], Y in [0, 17.5])
    base.add_box_bounds(-102.0, -74.0, 0.0, 17.5, -46.0, 8.0, pal["brick_main"])
    # Slightly protruding North & South end pavilions (X in [-104, -71.5], Z in [-48, -38.5] & [0.5, 10])
    base.add_box_bounds(-104.0, -71.5, 0.0, 17.2, -48.0, -38.5, pal["brick_main"])
    base.add_box_bounds(-104.0, -71.5, 0.0, 17.2, 0.5, 10.0, pal["brick_main"])
    # Central Gatehouse forward projection (X in [-78, -72.2], Z in [-19.5, -4.5], Y in [0, 22.0])
    # Centered cleanly at Z=-12.0 so Golden X-Crest & Grand Archway are 100% clear of Rooftop Deck (Z in [-30,-18])!
    base.add_box_bounds(-78.0, -72.2, 0.0, 22.0, -19.5, -4.5, pal["brick_dark"])
    # Ground-level heavy rusticated stone plinth around all outer faces (Y in [0, 5.2])
    base.add_box_bounds(-104.3, -71.2, 0.0, 5.15, -48.3, -38.2, pal["stone_dark"], bevel=0.06)
    base.add_box_bounds(-104.3, -71.2, 0.0, 5.15, 0.2, 10.3, pal["stone_dark"], bevel=0.06)
    base.add_box_bounds(-102.3, -73.7, 0.0, 5.15, -38.5, 0.5, pal["stone_dark"], bevel=0.06)
    base.finalize()

    # ------------------------------------------------------------------
    # 2. Rich Architectural Facade Ornament, Windows, Turrets, Arches, X-Crest (VIS_ManorFacade)
    # ------------------------------------------------------------------
    fac = ThreeMeshBuilder("VIS_ManorFacade")

    # Horizontal verdigris-stone belt stringcourses & upper entablature cornices
    for (y0, y1, out) in [(5.05, 5.45, 0.35), (10.1, 10.55, 0.32), (16.4, 17.45, 0.55)]:
        fac.add_box_bounds(-102.0 - out, -74.0 + out, y0, y1, -46.0 - out, 8.0 + out, pal["stone_teal"], bevel=0.04)
        fac.add_box_bounds(-104.0 - out, -71.5 + out, y0, y1, -48.0 - out, -38.5 + out, pal["stone_light"], bevel=0.04)
        fac.add_box_bounds(-104.0 - out, -71.5 + out, y0, y1, 0.5 - out, 10.0 + out, pal["stone_light"], bevel=0.04)

    # Vertical stone pilasters articulating the East Front Facade (X = -74.0)
    east_pilasters_z = [-38.2, -34.0, -29.8, -25.4, -21.0, -4.2, 0.2]
    for zp in east_pilasters_z:
        fac.add_box_bounds(-74.2, -73.35, 4.0, 17.5, zp - 0.42, zp + 0.42, pal["stone_teal"], bevel=0.05)
        fac.add_box_bounds(-74.3, -73.20, 16.0, 17.6, zp - 0.55, zp + 0.55, pal["stone_light"], bevel=0.04)

    # End pavilion corner quoins / pilasters
    for (z0, z1) in [(-48.0, -38.5), (0.5, 10.0)]:
        for zp in (z0 + 0.35, 0.5 * (z0 + z1), z1 - 0.35):
            fac.add_box_bounds(-71.8, -70.95, 0.0, 17.3, zp - 0.48, zp + 0.48, pal["stone_teal"], bevel=0.05)
        for xp in (-103.6, -95.0, -86.0, -77.0, -71.8):
            for zside in (z0, z1):
                if zside in (-48.0, 10.0):
                    s = -1.0 if zside < 0 else 1.0
                    fac.add_box_bounds(
                        xp - 0.45, xp + 0.45, 0.0, 17.3,
                        min(zside, zside + s * 0.55), max(zside, zside + s * 0.55),
                        pal["stone_teal"], bevel=0.04
                    )

    # Pointed Gothic Arched Windows along East Front Wings (two stories, warm amber lit!)
    wing_win_z = [-36.1, -31.9, -27.6, -23.2, -2.0]
    for idx, zw in enumerate(wing_win_z):
        # Tall main-level lancet window (Y = 5.6..9.6)
        glass_mat = pal["window_amber"] if idx % 3 != 1 else pal["window_warm_soft"]
        fac.add_gothic_arch_window(-74.0, 7.6, zw, 2.0, 3.9, 0.55, +1.0, pal["stone_light"], glass_mat, pal["stone_dark"], pointed=True)
        # Upper-level arched window (Y = 11.2..15.2)
        glass_mat2 = pal["window_amber"] if idx % 2 == 0 else pal["window_warm_soft"]
        fac.add_gothic_arch_window(-74.0, 13.1, zw, 1.85, 3.6, 0.55, +1.0, pal["stone_light"], glass_mat2, pal["stone_dark"], pointed=True)

    # End Pavilion East windows (facing East at X = -71.5)
    for zw in (-45.6, -40.9, 2.9, 7.6):
        fac.add_gothic_arch_window(-71.5, 7.6, zw, 2.1, 4.1, 0.55, +1.0, pal["stone_light"], pal["window_amber"], pal["stone_dark"], pointed=True)
        fac.add_gothic_arch_window(-71.5, 13.1, zw, 1.9, 3.6, 0.55, +1.0, pal["stone_light"], pal["window_warm_soft"], pal["stone_dark"], pointed=True)

    # West Rear Facade windows (so aerial/orbit camera sees rich Manor from behind too!)
    for zw in (-43.2, -35.0, -27.0, -19.0, -11.0, -3.0, 5.2):
        xw = -104.0 if (zw < -38.5 or zw > 0.5) else -102.0
        fac.add_gothic_arch_window(xw, 8.2, zw, 2.1, 4.2, 0.5, -1.0, pal["stone_teal"], pal["window_warm_soft"], pal["stone_dark"], pointed=True)
        fac.add_gothic_arch_window(xw, 13.5, zw, 1.9, 3.5, 0.5, -1.0, pal["stone_teal"], pal["window_amber"], pal["stone_dark"], pointed=True)

    # ------------------------------------------------------------------
    # Central Fortified Gatehouse, Arched Colonnade Entryway & Stylized "X" Crest
    # Centered around Z = -12.0, X = -72.2 (100% clear of Rooftop Drop-In Deck at Z in [-30,-18]!)
    # ------------------------------------------------------------------
    gz = -12.0
    # Gatehouse stone surround frame & projecting arched portico piers
    fac.add_box_bounds(-72.4, -71.1, 4.0, 14.5, gz - 5.6, gz - 4.0, pal["stone_teal"], bevel=0.06)
    fac.add_box_bounds(-72.4, -71.1, 4.0, 14.5, gz + 4.0, gz + 5.6, pal["stone_teal"], bevel=0.06)
    # Grand recessed gothic archway (Y = 4.0..11.2, Z in [gz-3.8, gz+3.8])
    arch_steps = 10
    arch_in = []
    arch_out = []
    for i in range(arch_steps + 1):
        t = i / arch_steps
        ang = t * math.pi
        za = gz - 3.8 * math.cos(ang)
        peak = 1.0 - abs(2.0 * t - 1.0)
        ya = 8.4 + 2.8 * (math.sin(ang) * 0.72 + (peak ** 0.75) * 0.28)
        arch_in.append((ya, za))
        za_o = gz - 4.7 * math.cos(ang)
        ya_o = 8.4 + 3.55 * (math.sin(ang) * 0.72 + (peak ** 0.75) * 0.28)
        arch_out.append((ya_o, za_o))
    for i in range(arch_steps):
        fac.add_prism_axis(
            [arch_in[i], arch_out[i], arch_out[i + 1], arch_in[i + 1]],
            "x", -72.3, -70.9, pal["stone_light"], smooth=False
        )
    # Warm glowing recessed gothic sanctuary stained-glass transom proud of wall X=-72.2!
    door_poly = [(4.0, gz - 3.7), (8.4, gz - 3.7)] + arch_in + [(8.4, gz + 3.7), (4.0, gz + 3.7)]
    fac.add_prism_axis(door_poly, "x", -72.18, -72.02, pal["window_amber"], smooth=False)
    # Dark wood gothic doors with teal iron mullions over lower half
    fac.add_box_bounds(-72.04, -71.82, 4.0, 8.2, gz - 3.4, gz + 3.4, pal["wood_dark"])
    fac.add_box_bounds(-71.92, -71.72, 4.0, 11.1, gz - 0.15, gz + 0.15, pal["iron_dark"])
    fac.add_box_bounds(-71.92, -71.72, 8.05, 8.35, gz - 3.6, gz + 3.6, pal["iron_dark"])
    for dz in (-1.7, 1.7):
        fac.add_box_bounds(-71.92, -71.72, 4.0, 10.4, gz + dz - 0.09, gz + dz + 0.09, pal["iron_dark"])

    # Ornate Gatehouse Arched Pediment & Iconic Stylized "X" Emblem Crest (Y = 12.2..16.2)
    fac.add_box_bounds(-72.5, -71.2, 12.0, 12.6, gz - 6.0, gz + 6.0, pal["stone_light"], bevel=0.05)
    # Sculpted curved stone crest frame behind the X emblem (extends X = -72.25 .. -71.25)
    fac.add_cylinder(-71.25, 14.3, gz, 2.25, 2.25, 1.00, 24, pal["stone_teal"], smooth=True, rot_euler=(0.0, 0.0, math.pi * 0.5))
    # Build crisp beveled circular medallion ring + bold sculpted golden "X" emblem on East face (X = -71.15)
    fac.add_torus_band(-71.15, 14.3, gz, 1.72, 0.30, 0.34, 28, pal["x_crest_gold"], rot_euler=(0.0, 0.0, math.pi * 0.5), smooth=True)
    fac.add_torus_band(-71.35, 14.3, gz, 1.45, 0.25, 0.22, 24, pal["stone_dark"], rot_euler=(0.0, 0.0, math.pi * 0.5), smooth=True)
    for ang_x in (math.radians(42.0), math.radians(-42.0)):
        fac.add_box(-71.05, 14.3, gz, 0.30, 3.05, 0.42, pal["x_crest_gold"], rot_euler=(ang_x, 0.0, 0.0), bevel=0.05)
    # Upper recessed rose/lancet gallery window on gatehouse (Y = 16.8..20.5)
    fac.add_gothic_arch_window(-72.2, 18.6, gz, 3.2, 3.8, 0.65, +1.0, pal["stone_light"], pal["window_amber"], pal["stone_dark"], pointed=True)

    # Crenelated Gatehouse Parapet Wall (Y = 21.5..23.6) with miniature gothic pinnacles (Trailer 00:08!)
    fac.add_box_bounds(-78.4, -71.8, 21.4, 22.3, gz - 7.0, gz + 7.0, pal["stone_light"], bevel=0.05)
    for i in range(9):
        zm = (gz - 5.6) + i * 1.4
        fac.add_box_bounds(-72.5, -71.75, 22.3, 23.45, zm - 0.36, zm + 0.36, pal["stone_teal"], bevel=0.04)
        fac.add_cylinder(-72.12, 23.45, zm, 0.20, 0.02, 0.75, 4, pal["stone_light"], smooth=False)

    # ------------------------------------------------------------------
    # Tall Fortified Crenelated Bell-Tower Turret (North of gatehouse, X=-76.2, Z=-19.2, Y=30.5m!)
    # ------------------------------------------------------------------
    tx, tz = -76.2, -19.2
    # Main octagonal chamfered stone turret shaft (Y=4..27.5)
    fac.add_cylinder(tx, 4.0, tz, 3.35, 3.15, 23.5, 8, pal["stone_teal"], smooth=False)
    # Recessed terracotta brick inner bands & corner stone buttress strips
    for k in range(8):
        ang = math.pi / 8.0 + k * (math.pi / 4.0)
        bx = tx + 3.25 * math.cos(ang)
        bz = tz + 3.25 * math.sin(ang)
        fac.add_box(bx, 15.8, bz, 0.55, 22.8, 0.55, pal["stone_light"], rot_euler=(0.0, -ang, 0.0), bevel=0.04)
    # Stringcourse rings wrapping tower
    for yr in (12.0, 19.5, 25.8, 27.4):
        fac.add_cylinder(tx, yr, tz, 3.55, 3.55, 0.45, 8, pal["stone_light"], smooth=False)
    # Glowing amber belfry lancet slits on 4 cardinal faces (Y=21.2..25.0)
    for k in range(4):
        ang = k * (math.pi * 0.5)
        wx = tx + 3.12 * math.cos(ang)
        wz = tz + 3.12 * math.sin(ang)
        fac.add_box(wx, 23.2, wz, 0.28, 3.6, 0.85, pal["window_amber"], rot_euler=(0.0, -ang, 0.0))
        fac.add_box(wx, 23.2, wz, 0.34, 3.9, 0.14, pal["stone_dark"], rot_euler=(0.0, -ang, 0.0))
    # Flared crenelated battlement crown (Y = 27.6..30.6m)
    fac.add_cylinder(tx, 27.4, tz, 3.25, 3.85, 1.35, 8, pal["stone_teal"], smooth=False)
    fac.add_cylinder(tx, 28.75, tz, 3.88, 3.88, 0.65, 8, pal["stone_light"], smooth=False)
    # 12 crisp battlement merlons around the top rim
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        mx = tx + 3.45 * math.cos(ang)
        mz = tz + 3.45 * math.sin(ang)
        fac.add_box(mx, 29.95, mz, 0.72, 1.25, 0.82, pal["stone_teal"], rot_euler=(0.0, -ang, 0.0), bevel=0.04)
    # Recessed oxidized copper cap roof inside battlements
    fac.add_cylinder(tx, 29.2, tz, 2.9, 0.3, 1.3, 8, pal["copper_roof"], smooth=False)

    # ------------------------------------------------------------------
    # Companion Conical-Domed South Turret (X=-75.5, Z=-4.8, Y=26.2m)
    # Matches the smaller domed left turret in 00:08 & 00:58!
    # ------------------------------------------------------------------
    stx, stz = -75.5, -4.8
    fac.add_cylinder(stx, 4.0, stz, 2.35, 2.25, 18.2, 10, pal["stone_teal"], smooth=False)
    fac.add_cylinder(stx, 16.5, stz, 2.55, 2.55, 0.42, 10, pal["stone_light"], smooth=False)
    fac.add_cylinder(stx, 22.0, stz, 2.35, 2.72, 0.75, 10, pal["stone_light"], smooth=False)
    # Warm glowing lancet slits
    for k in range(4):
        ang = k * (math.pi * 0.5)
        fac.add_box(stx + 2.24 * math.cos(ang), 19.3, stz + 2.24 * math.sin(ang), 0.25, 2.6, 0.65, pal["window_amber"], rot_euler=(0.0, -ang, 0.0))
    # Oxidized copper conical spire cupola + finial
    fac.add_cylinder(stx, 22.75, stz, 2.65, 1.35, 1.65, 10, pal["copper_roof"], smooth=True)
    fac.add_cylinder(stx, 24.40, stz, 1.35, 0.05, 1.85, 10, pal["copper_bright"], smooth=True)
    fac.add_sphere(stx, 26.25, stz, 0.22, 0.22, 0.22, 8, 6, pal["gold_armillary"], smooth=True)

    # ------------------------------------------------------------------
    # Gothic Clustered Brick Chimneys on End Wings (Trailer 00:08 iconic skyline!)
    # ------------------------------------------------------------------
    for (chx, chz) in [(-87.0, -47.2), (-87.0, 9.2), (-102.5, -35.0), (-102.5, -3.0)]:
        fac.add_box_bounds(chx - 1.5, chx + 1.5, 16.5, 24.8, chz - 1.0, chz + 1.0, pal["brick_dark"], bevel=0.05)
        fac.add_box_bounds(chx - 1.7, chx + 1.7, 24.4, 25.0, chz - 1.2, chz + 1.2, pal["stone_teal"], bevel=0.04)
        for off in (-0.85, 0.0, 0.85):
            fac.add_cylinder(chx + off, 25.0, chz, 0.28, 0.24, 1.55, 8, pal["brick_warm"], smooth=False)
            fac.add_cylinder(chx + off, 26.55, chz, 0.34, 0.34, 0.16, 8, pal["stone_light"], smooth=False)

    # ------------------------------------------------------------------
    # Decorative Balustrade Roofline Parapet & Gabled Dormers with Trefoils (Trailer 00:10 & 00:32!)
    # ------------------------------------------------------------------
    # Gabled dormers facing East along both wings (cleanly clear of Gatehouse Z in [-19.5, -4.5])
    dormer_zs = [-35.8, -28.0, -2.0]
    for zd in dormer_zs:
        # Gable brick triangular wall + stone coping verge + trefoil emblem + finial spire
        gable_2d = [(17.2, zd - 2.4), (17.2, zd + 2.4), (21.6, zd)]
        fac.add_prism_axis(gable_2d, "x", -76.5, -73.6, pal["brick_main"])
        # Stone verge trim framing triangle
        verge_l = [(17.0, zd - 2.75), (17.4, zd - 2.35), (21.6, zd), (22.15, zd)]
        verge_r = [(17.0, zd + 2.75), (22.15, zd), (21.6, zd), (17.4, zd + 2.35)]
        fac.add_prism_axis(verge_l, "x", -74.0, -73.3, pal["stone_light"])
        fac.add_prism_axis(verge_r, "x", -74.0, -73.3, pal["stone_light"])
        # Trefoil clover ornament (3 overlapping dark stone discs + light rim)
        for (dy_t, dz_t) in [(0.35, 0.0), (-0.18, -0.32), (-0.18, 0.32)]:
            fac.add_cylinder(-73.45, 19.3 + dy_t, zd + dz_t, 0.34, 0.34, 0.22, 10, pal["stone_dark"], smooth=True, rot_euler=(0.0, 0.0, math.pi * 0.5))
        # Pinnacle finial at gable apex
        fac.add_cylinder(-73.65, 22.0, zd, 0.22, 0.03, 1.35, 6, pal["stone_light"], smooth=False)
        # Copper pitched dormer roof running back into main roof
        dorm_roof_l = [(17.2, zd - 2.65), (21.85, zd), (22.1, zd), (17.5, zd - 2.65)]
        dorm_roof_r = [(17.2, zd + 2.65), (17.5, zd + 2.65), (22.1, zd), (21.85, zd)]
        fac.add_prism_axis(dorm_roof_l, "x", -81.5, -73.6, pal["copper_roof"])
        fac.add_prism_axis(dorm_roof_r, "x", -81.5, -73.6, pal["copper_roof"])

    # Large Transverse End Pavilion Gables (facing East at X=-71.5, Z centered at -43.25 and +5.25)
    for zg in (-43.25, 5.25):
        gable_big = [(17.2, zg - 4.9), (17.2, zg + 4.9), (23.6, zg)]
        fac.add_prism_axis(gable_big, "x", -73.0, -71.3, pal["brick_main"])
        # Coping verges
        fac.add_prism_axis([(17.0, zg - 5.2), (17.4, zg - 4.7), (23.6, zg), (24.2, zg)], "x", -71.6, -70.9, pal["stone_light"])
        fac.add_prism_axis([(17.0, zg + 5.2), (24.2, zg), (23.6, zg), (17.4, zg + 4.7)], "x", -71.6, -70.9, pal["stone_light"])
        # Trefoil stone carving
        for (dy_t, dz_t) in [(0.52, 0.0), (-0.28, -0.48), (-0.28, 0.48)]:
            fac.add_cylinder(-71.15, 20.3 + dy_t, zg + dz_t, 0.50, 0.50, 0.25, 12, pal["stone_dark"], smooth=True, rot_euler=(0.0, 0.0, math.pi * 0.5))
        fac.add_cylinder(-71.3, 24.0, zg, 0.30, 0.04, 1.85, 6, pal["stone_light"], smooth=False)

    fac.finalize()

    # ------------------------------------------------------------------
    # 3. Oxidized Copper Pitched Roofs (VIS_ManorRoof) — Dramatically Fractured Upper Ridge!
    # ------------------------------------------------------------------
    roof = ThreeMeshBuilder("VIS_ManorRoof")

    # End Pavilion Transverse Pitched Copper Roofs (intact dramatic eaves, X in [-104.5, -71.2])
    for zg in (-43.25, 5.25):
        # Extrude triangular roof profile along X
        tri_roof = [(17.1, zg - 5.35), (17.1, zg + 5.35), (23.85, zg)]
        roof.add_prism_axis(tri_roof, "x", -104.5, -71.2, pal["copper_roof"])
        # Standing-seam ridge cap in bright oxidized copper
        roof.add_box_bounds(-104.7, -71.0, 23.65, 24.15, zg - 0.28, zg + 0.28, pal["copper_bright"], bevel=0.05)

    # Main Spine Pitched Copper Roof — intentionally split into fractured North & South roof segments
    # leaving jagged torn open gaps along the ridge where FX_VioletRift & FX_FloatingShard erupt!
    # South wing roof (Z in [-12.0, 0.8]) — jaggedly sheared toward center
    roof_prof_s = [(-102.6, 17.3), (-73.4, 17.3), (-88.0, 23.6)]
    roof.add_prism_axis(roof_prof_s, "z", -7.5, 0.8, pal["copper_roof"])
    # Torn lower eave slopes closer to fracture zone (Z in [-12.5, -7.5]) — open top ridge!
    eave_e = [(-73.4, 17.3), (-79.5, 19.9), (-79.5, 19.3), (-73.4, 17.0)]
    eave_w = [(-102.6, 17.3), (-95.5, 20.3), (-95.5, 19.7), (-102.6, 17.0)]
    roof.add_prism_axis(eave_e, "z", -13.0, -7.2, pal["copper_dark"])
    roof.add_prism_axis(eave_w, "z", -13.0, -7.2, pal["copper_dark"])

    # North wing roof (Z in [-39.0, -26.0]) — dramatic jagged fracture tearing East eaves open!
    roof.add_prism_axis(roof_prof_s, "z", -39.0, -33.0, pal["copper_roof"])
    roof.add_prism_axis(eave_e, "z", -33.2, -26.0, pal["copper_dark"])
    roof.add_prism_axis(eave_w, "z", -33.2, -26.0, pal["copper_dark"])

    # Central fractured deck backing roof behind gatehouse (X in [-102.4, -77.5], Z in [-26.5, -11.5])
    roof.add_box_bounds(-102.4, -77.8, 17.2, 18.8, -26.5, -11.5, pal["copper_dark"])
    # Copper standing seam ribs across intact roofs for architectural rhythm
    for xr in range(-101, -73, 4):
        roof.add_box_bounds(xr - 0.12, xr + 0.12, 17.1, 20.5, -48.5, -43.3, pal["copper_bright"])
        roof.add_box_bounds(xr - 0.12, xr + 0.12, 17.1, 20.5, 5.3, 10.5, pal["copper_bright"])
    roof.finalize()


def build_rooftop_dropin_deck(pal):
    """Build Skateable Rooftop Drop-In Deck at Three.js (-62, 16.0, -24), 12m x 12m, connecting smoothly North to Highway Ribbon."""
    deck = ThreeMeshBuilder("COL_ManorRooftopDeck")

    # Main 12m x 12m flat deck: X in [-68, -56], Z in [-30, -18], top surface EXACTLY Y = 16.0m!
    deck.add_box_bounds(-68.0, -56.0, 15.15, 16.0, -30.0, -18.0, pal["stone_paving"])
    # Tie-in stone skybridge connecting West edge (-68) cleanly into Manor upper facade (-74)
    deck.add_box_bounds(-74.5, -68.0, 15.15, 16.0, -28.0, -20.0, pal["stone_paving"])

    # Crisp stone cornice underside trim
    deck.add_box_bounds(-68.3, -55.7, 14.75, 15.20, -30.2, -17.7, pal["stone_light"], bevel=0.05)

    # Smooth North Launch Transition Lip pointing North toward (-56, 18.5, -52)!
    # Highway spline goes (-62, 16.0, -24) -> (-56, 18.5, -52) (slope dy/dz = -0.089, dx/dz = -0.214).
    # Build a smooth, wide curved launch apron from Z=-29.8 (Y=16.0) to Z=-34.5 (Y=16.52), shifting slightly East
    # so skaters seamlessly transition onto @blender-center's highway ribbon with zero lip catch!
    n_lip = 6
    lip_rings = []
    for i in range(n_lip + 1):
        t = i / n_lip
        z_cur = -29.8 - 4.7 * t
        x_shift = 1.15 * t
        y_top = 16.0 + 0.52 * (t ** 1.15)
        y_bot = y_top - 0.65 * (1.0 - 0.35 * t)
        hw = 5.4 - 0.7 * t
        cx = -62.0 + x_shift
        lip_rings.append([
            (cx - hw, y_bot, z_cur),
            (cx + hw, y_bot, z_cur),
            (cx + hw, y_top, z_cur),
            (cx - hw, y_top, z_cur),
        ])
    deck.add_loft(lip_rings, pal["stone_light"], closed_u=False, closed_v=True, cap_ends=True, smooth=True)

    # Low skateable gothic parapet curbs on South (Z=-18), East (X=-56), and West-South corner
    # (Leave North Z=-30 completely open for highway drop-in!)
    deck.add_box_bounds(-68.2, -55.8, 16.0, 16.58, -18.45, -17.85, pal["stone_teal"], bevel=0.04)
    deck.add_box_bounds(-56.45, -55.85, 16.0, 16.58, -29.8, -18.0, pal["stone_teal"], bevel=0.04)
    deck.add_box_bounds(-68.2, -67.6, 16.0, 16.58, -20.2, -18.0, pal["stone_teal"], bevel=0.04)
    deck.add_box_bounds(-68.2, -67.6, 16.0, 16.58, -29.8, -27.8, pal["stone_teal"], bevel=0.04)
    # Metallic grind coping along East & South rooftop curbs
    deck.add_box_bounds(-56.50, -55.80, 16.55, 16.66, -29.8, -17.85, pal["coping_metal"])
    deck.add_box_bounds(-68.2, -55.80, 16.55, 16.66, -18.50, -17.80, pal["coping_metal"])
    deck.finalize()

    # ------------------------------------------------------------------
    # Architectural Support: Dramatic Cantilevered Gothic Stone Flying-Arch Corbels
    # Anchored purely on Manor Facade (X=-74) and inner Terrace Piers (X=-67.5, clear of Armillary Ring!)
    # ZERO pillars descending into Armillary Courtyard!
    # ------------------------------------------------------------------
    supp = ThreeMeshBuilder("VIS_ManorRooftopSupports")
    for zs in (-28.8, -24.0, -19.2):
        # Heavy stone corbel pier against inner terrace / facade (X in [-74.5, -67.2])
        if zs != -24.0:
            supp.add_box_bounds(-68.4, -66.8, 4.0, 15.1, zs - 0.75, zs + 0.75, pal["stone_teal"], bevel=0.06)
            supp.add_box_bounds(-68.7, -66.5, 4.0, 5.2, zs - 1.0, zs + 1.0, pal["stone_light"], bevel=0.05)
        # Sweeping cantilevered gothic curved rib bracket springing from (-67.5, 9.2) out to (-56.2, 14.9)
        n_arc = 10
        bracket_rings = []
        for i in range(n_arc + 1):
            t = i / n_arc
            x_cur = -67.5 + 11.2 * t
            # Parabolic arch underside rising gracefully to meet deck soffit
            y_under = 8.6 + 6.2 * (1.0 - (1.0 - t) ** 1.8)
            y_top = 15.05
            bracket_rings.append([
                (x_cur, y_under, zs - 0.36),
                (x_cur, y_under, zs + 0.36),
                (x_cur, y_top, zs + 0.36),
                (x_cur, y_top, zs - 0.36),
            ])
        supp.add_loft(bracket_rings, pal["stone_dark"], closed_u=False, closed_v=True, cap_ends=True, smooth=False)
        # Oxidized iron decorative diagonal strut rib along lower curve
        supp.add_box(-62.0, 12.6, zs, 10.6, 0.32, 0.48, pal["iron_dark"], rot_euler=(0.0, 0.0, math.radians(26.0)))

    # Glowing teal guide beacon bollards flanking the North Highway Launch Lip (Y=16.0..17.6)
    for xb in (-67.4, -56.4):
        supp.add_box_bounds(xb - 0.35, xb + 0.35, 16.0, 17.3, -30.1, -29.4, pal["stone_light"], bevel=0.04)
        supp.add_cylinder(xb, 17.3, -29.75, 0.22, 0.22, 0.55, 8, pal["lantern_teal"], smooth=True)
        supp.add_cylinder(xb, 17.85, -29.75, 0.30, 0.04, 0.35, 8, pal["iron_dark"], smooth=False)
    supp.finalize()


def build_warp_pad_and_fx(pal):
    """Build Lower Terrace Warp Pad at (-58, 4.0, -6), Violet Roof Rifts, and 20 Hovering Roof Shards."""
    # 1. Warp Pad Plinth at (-58, 4.0, -6)
    plinth = ThreeMeshBuilder("COL_WarpPlinth_Manor")
    plinth.add_cylinder(-58.0, 4.0, -6.0, 2.35, 2.05, 0.16, 12, pal["stone_light"], smooth=False)
    plinth.add_torus_band(-58.0, 4.16, -6.0, 1.88, 0.26, 0.14, 24, pal["bronze_dark"], smooth=True)
    plinth.finalize()

    # FX_WarpPad_Manor: single-material local-origin disc placed at (-58, 4.18, -6) for @fx-env WARP_PAD_FRAG!
    wp = ThreeMeshBuilder("FX_WarpPad_Manor")
    wp.add_cylinder(0.0, -0.02, 0.0, 1.72, 1.72, 0.05, 28, pal["fx_warp_pad"], smooth=True)
    wp_obj = wp.finalize()
    wp_obj.location = to_bl(-58.0, 4.18, -6.0)

    # 2. Razor-Sharp Jagged Glowing Violet Dimensional Rift Veils tearing open the Manor Roofline (Trailer 00:31 & 00:58!)
    # Sleek, jagged, tooth-like fracture blades hugging the upper copper eaves & ridge (leaving dormers & facade 100% crisp!)
    rift_specs = [
        (
            "FX_VioletRift_ManorRoof_01",
            [(-76.0, 19.8, -11.0), (-82.0, 22.0, -9.2), (-88.5, 23.6, -8.8), (-95.0, 21.6, -9.6), (-99.5, 19.6, -11.0)],
            3.4,
        ),
        (
            "FX_VioletRift_ManorRoof_02",
            [(-76.0, 19.8, -27.5), (-81.5, 22.2, -29.2), (-88.5, 23.8, -31.0), (-95.0, 21.8, -31.8), (-99.5, 19.6, -29.8)],
            3.6,
        ),
        (
            "FX_VioletRift_ManorRoof_03",
            [(-84.0, 21.2, -25.0), (-88.0, 23.5, -18.5), (-85.0, 21.5, -12.0)],
            4.0,
        ),
        (
            "FX_VioletRift_ManorRoof_04",
            [(-75.2, 18.4, -37.8), (-78.0, 21.0, -33.2), (-77.2, 19.8, -28.2)],
            2.8,
        ),
        (
            "FX_VioletRift_ManorRoof_05",
            [(-75.4, 18.4, 0.2), (-78.0, 20.8, -4.5), (-77.0, 19.6, -9.5)],
            2.8,
        ),
        (
            "FX_VioletRift_ManorRoof_06",
            [(-92.0, 21.6, -38.0), (-87.5, 24.0, -43.2), (-79.0, 22.4, -43.2)],
            3.2,
        ),
    ]
    rng = random.Random(42)
    for rname, pts, h in rift_specs:
        rb = ThreeMeshBuilder(rname)
        n = len(pts)
        # Create crisp jagged sawtooth crystalline energy spire fractures (Trailer 00:31 look!)
        for i in range(n - 1):
            p0 = Vector(pts[i])
            p1 = Vector(pts[i + 1])
            q1 = p0.lerp(p1, 0.28)
            q2 = p0.lerp(p1, 0.55)
            q3 = p0.lerp(p1, 0.80)
            # Jagged peak & valley silhouette along the fracture tear!
            sp1 = (q1.x + rng.uniform(-0.4, 0.4), q1.y + h * rng.uniform(0.75, 1.15), q1.z + rng.uniform(-0.4, 0.4))
            val = (q2.x + rng.uniform(-0.3, 0.3), q2.y + h * rng.uniform(0.22, 0.42), q2.z + rng.uniform(-0.3, 0.3))
            sp2 = (q3.x + rng.uniform(-0.4, 0.4), q3.y + h * rng.uniform(0.65, 1.05), q3.z + rng.uniform(-0.4, 0.4))
            rb.add_tri((p0.x, p0.y, p0.z), (q2.x, q2.y, q2.z), sp1, pal["fx_violet_rift"])
            rb.add_tri((q1.x, q1.y, q1.z), (q3.x, q3.y, q3.z), val, pal["fx_violet_rift"])
            rb.add_tri((q2.x, q2.y, q2.z), (p1.x, p1.y, p1.z), sp2, pal["fx_violet_rift"])
            # Crisp glowing lower crack strip hugging roof seam
            rb.add_quad(
                (p0.x, p0.y - 0.15, p0.z),
                (p1.x, p1.y - 0.15, p1.z),
                (p1.x, p1.y + 0.55, p1.z),
                (p0.x, p0.y + 0.55, p0.z),
                pal["fx_violet_rift"],
            )
        rb.finalize(recalc_normals=False)

    # 3. 20 Hovering Shattered Copper Roof / Brick / Stone Shards (FX_FloatingShard_Manor_01..20)
    # Single-material per shard so Three.js loads each as ONE unified Mesh for @fx-env's floating bob/tilt animation!
    shard_coords = [
        # (tx, ty, tz, sx, sy, sz, kind)
        (-77.5, 22.8, -10.5, 3.2, 0.45, 2.2, "copper"),
        (-82.5, 25.4, -9.0,  4.0, 0.55, 2.5, "copper"),
        (-88.0, 27.6, -10.2, 3.6, 0.85, 2.4, "brick"),
        (-94.0, 24.8, -11.5, 2.8, 0.45, 2.0, "copper"),
        (-77.5, 23.4, -29.2, 3.5, 0.48, 2.4, "copper"),
        (-82.5, 26.2, -31.5, 4.2, 0.55, 2.6, "copper"),
        (-89.5, 28.4, -30.0, 3.4, 0.90, 2.2, "brick"),
        (-96.0, 25.0, -28.8, 3.0, 0.45, 1.9, "copper"),
        (-85.0, 26.8, -19.5, 3.8, 0.80, 2.5, "stone"),
        (-91.5, 29.5, -18.0, 2.9, 0.50, 2.1, "copper"),
        (-75.2, 22.4, -35.5, 2.5, 0.65, 1.8, "stone"),
        (-75.0, 22.2, -3.0,  2.6, 0.65, 1.9, "stone"),
        (-80.0, 29.2, -14.5, 2.2, 0.40, 1.5, "copper"),
        (-83.5, 30.8, -24.0, 2.4, 0.42, 1.6, "copper"),
        (-87.5, 26.5, -42.5, 3.4, 0.50, 2.3, "copper"),
        (-79.0, 25.0, -44.0, 2.5, 0.70, 1.8, "brick"),
        (-88.0, 26.2, 4.5,   3.3, 0.50, 2.2, "copper"),
        (-79.5, 24.5, 6.0,   2.4, 0.68, 1.7, "brick"),
        (-71.5, 24.2, -15.5, 2.2, 0.42, 1.5, "copper"),
        (-71.5, 25.8, -26.5, 2.1, 0.45, 1.4, "stone"),
    ]
    for idx, (tx, ty, tz, sx, sy, sz, kind) in enumerate(shard_coords, start=1):
        sb = ThreeMeshBuilder(f"FX_FloatingShard_Manor_{idx:02d}")
        mat_main = pal["copper_roof"] if kind == "copper" else (pal["brick_main"] if kind == "brick" else pal["stone_teal"])
        rot = (
            rng.uniform(-0.55, 0.55),
            rng.uniform(0.0, math.tau),
            rng.uniform(-0.55, 0.55),
        )
        pts_poly = []
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0 + rng.uniform(-0.25, 0.25)
            r_x = sx * (0.42 + 0.22 * rng.random())
            r_z = sz * (0.42 + 0.22 * rng.random())
            pts_poly.append((r_x * math.cos(ang), r_z * math.sin(ang)))
        sb.add_prism_y(pts_poly, -sy * 0.5, sy * 0.5, mat_main, smooth=False)
        sb.add_box(0.0, sy * 0.42, 0.0, sx * 0.72, sy * 0.28, sz * 0.22, mat_main)
        rot_m = Euler(rot, "YXZ").to_matrix()
        for v in sb.bm.verts:
            p3 = Vector((v.co.x, v.co.z, -v.co.y))
            p3 = rot_m @ p3
            v.co = to_bl(p3.x, p3.y, p3.z)
        obj = sb.finalize()
        obj.location = to_bl(tx, ty, tz)


def main():
    clear_scene()
    pal = create_west_palette()
    build_forecourt_terrace(pal)
    build_manor_facade_and_roof(pal)
    build_rooftop_dropin_deck(pal)
    build_warp_pad_and_fx(pal)
    export_glb(OUT_PATH)
    inspect_glb(OUT_PATH)


if __name__ == "__main__":
    main()
