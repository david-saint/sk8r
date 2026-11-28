"""Generate Reality A West Hero Asset 2: west_courtyard.glb (Statue Gazebo, Armillary Globe Courtyard & Gothic Skate Park)."""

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

OUT_PATH = "/home/saint/playground/sk8r/public/assets/west/west_courtyard.glb"


def build_statue_gazebo(pal):
    """Build Mentor Statue Gazebo Portico (Trailer 00:10-00:13 Homage) at Three.js (-42, 0, 14)."""
    gx, gz = -42.0, 14.0

    # ------------------------------------------------------------------
    # 1. 3-Step Wide Square Pyramid Plinth (11m x 11m, Y = 0..1.5m)
    #    COL_GazeboPlinth (top deck + pyramid corner cheek banks + column bases)
    #    VIS_GazeboSteps (crisp 3 steps on all 4 sides)
    #    COL_ONLY_GazeboStairs (smooth invisible sloped ramps over all 4 stair flights)
    # ------------------------------------------------------------------
    plinth = ThreeMeshBuilder("COL_GazeboPlinth")
    # Raised inner platform: 7.4m x 7.4m (half = 3.7m), Y = 0..1.50m
    plinth.add_box_bounds(gx - 3.7, gx + 3.7, 0.0, 1.38, gz - 3.7, gz + 3.7, pal["stone_dark"])
    plinth.add_box_bounds(gx - 3.78, gx + 3.78, 1.38, 1.50, gz - 3.78, gz + 3.78, pal["stone_paving"], bevel=0.04)
    # Subtle beveled border coping frame along top plinth perimeter
    for s in (-1, 1):
        plinth.add_box_bounds(gx - 3.82, gx + 3.82, 1.44, 1.52, gz + s * 3.65 - 0.16, gz + s * 3.65 + 0.16, pal["stone_light"])
        plinth.add_box_bounds(gx + s * 3.65 - 0.16, gx + s * 3.65 + 0.16, 1.44, 1.52, gz - 3.82, gz + 3.82, pal["stone_light"])
    # Flush bronze memorial floor medallion inside portico center (Y = 1.51m, completely skateable!)
    plinth.add_cylinder(gx, 1.49, gz, 1.35, 1.35, 0.03, 24, pal["bronze_dark"], smooth=True)
    plinth.add_cylinder(gx, 1.50, gz, 1.05, 1.05, 0.03, 24, pal["stone_teal"], smooth=True)

    # 4 corner sloped skateable pyramid corner cheek blocks (spanning outer corners out to +/-5.5m)
    # Stairs occupy middle 4.6m (half=2.3m) on each side; corner blocks cover [2.3..5.5] smoothly sloped!
    for sx in (-1, 1):
        for sz in (-1, 1):
            # Sculpted corner stepped stone cheek pier/bank (slope from 5.5m Y=0 to 3.7m Y=1.5m)
            # Loft a clean 4-corner corner-pyramid frustum from base [2.3..5.5] up to [2.3..3.7] at Y=1.5m
            x_in = gx + sx * 2.3
            x_top = gx + sx * 3.7
            x_out = gx + sx * 5.5
            z_in = gz + sz * 2.3
            z_top = gz + sz * 3.7
            z_out = gz + sz * 5.5
            ring_bot = [(x_in, 0.0, z_in), (x_out, 0.0, z_in), (x_out, 0.0, z_out), (x_in, 0.0, z_out)]
            ring_top = [(x_in, 1.5, z_in), (x_top, 1.5, z_in), (x_top, 1.5, z_top), (x_in, 1.5, z_top)]
            plinth.add_loft([ring_bot, ring_top], pal["stone_teal"], closed_u=False, closed_v=True, cap_ends=True, smooth=False)
            # Low grindable stone curb cap on top of corner pier
            plinth.add_box_bounds(
                min(gx + sx * 2.3, gx + sx * 3.85), max(gx + sx * 2.3, gx + sx * 3.85),
                1.46, 1.56,
                min(gz + sz * 2.3, gz + sz * 3.85), max(gz + sz * 2.3, gz + sz * 3.85),
                pal["coping_metal"]
            )
    plinth.finalize()

    # Visual 3-step flights on all 4 cardinal sides (spanning 3.7m -> 5.5m, width 4.6m)
    vis_steps = ThreeMeshBuilder("VIS_GazeboSteps")
    for i in range(3):
        # Step 0 (top): 3.7..4.3, Y=1.5; Step 1: 4.3..4.9, Y=1.0; Step 2: 4.9..5.5, Y=0.5
        d0 = 3.7 + i * 0.6
        d1 = 3.7 + (i + 1) * 0.6
        yh = 1.5 - (i + 0.0) * 0.5
        #Wait: 3 steps from Y=0 to Y=1.5 -> heights 1.05, 0.70, 0.35? Actually 1.5/3 = 0.5 each!
        # Step 0: [3.7..4.3] top=1.12; Step 1: [4.3..4.9] top=0.75; Step 2: [4.9..5.5] top=0.38!
        y_top = 1.5 * (3 - i) / 4.0  # 1.125, 0.75, 0.375 -> even 0.375m risers up to 1.5m deck!
        # East (+X) & West (-X) flights
        for s in (-1, 1):
            x0 = gx + s * d0
            x1 = gx + s * d1
            vis_steps.add_box_bounds(min(x0, x1), max(x0, x1), 0.0, y_top - 0.04, gz - 2.3, gz + 2.3, pal["stone_dark"])
            vis_steps.add_box_bounds(min(x0, x1) - 0.03, max(x0, x1) + 0.03, y_top - 0.06, y_top, gz - 2.3, gz + 2.3, pal["stone_light"])
            # North (-Z) & South (+Z) flights
            z0 = gz + s * d0
            z1 = gz + s * d1
            vis_steps.add_box_bounds(gx - 2.3, gx + 2.3, 0.0, y_top - 0.04, min(z0, z1), max(z0, z1), pal["stone_dark"])
            vis_steps.add_box_bounds(gx - 2.3, gx + 2.3, y_top - 0.06, y_top, min(z0, z1) - 0.03, max(z0, z1) + 0.03, pal["stone_light"])
    vis_steps.finalize()

    # Smooth invisible sloped colliders over all 4 stair flights (COL_ONLY_GazeboStairs)
    col_steps = ThreeMeshBuilder("COL_ONLY_GazeboStairs")
    # +X & -X wedges along Z
    col_steps.add_prism_axis([(gx + 3.7, 0.0), (gx + 5.5, 0.0), (gx + 3.7, 1.5)], "z", gz - 2.35, gz + 2.35, pal["col_only"])
    col_steps.add_prism_axis([(gx - 5.5, 0.0), (gx - 3.7, 0.0), (gx - 3.7, 1.5)], "z", gz - 2.35, gz + 2.35, pal["col_only"])
    # +Z & -Z wedges along X (pts in (y, z))
    col_steps.add_prism_axis([(0.0, gz + 3.7), (1.5, gz + 3.7), (0.0, gz + 5.5)], "x", gx - 2.35, gx + 2.35, pal["col_only"])
    col_steps.add_prism_axis([(0.0, gz - 5.5), (0.0, gz - 3.7), (1.5, gz - 3.7)], "x", gx - 2.35, gx + 2.35, pal["col_only"])
    col_steps.finalize()

    # ------------------------------------------------------------------
    # 2. 4 Classical Arched Teal-Stone Columns & Coffered Cornice Canopy (Y = 1.5..7.5m)
    #    Solid column colliders (COL_GazeboCols) + detailed arches & roof (VIS_GazeboCanopy)
    # ------------------------------------------------------------------
    cols = ThreeMeshBuilder("COL_GazeboCols")
    col_off = 2.95
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx = gx + sx * col_off
            cz = gz + sz * col_off
            # Molded square plinth base
            cols.add_box_bounds(cx - 0.62, cx + 0.62, 1.50, 2.05, cz - 0.62, cz + 0.62, pal["stone_light"], bevel=0.05)
            cols.add_box_bounds(cx - 0.52, cx + 0.52, 2.05, 2.25, cz - 0.52, cz + 0.52, pal["stone_teal"], bevel=0.03)
            # Fluted square-pilaster column shaft
            cols.add_box_bounds(cx - 0.44, cx + 0.44, 2.25, 5.75, cz - 0.44, cz + 0.44, pal["stone_teal"], bevel=0.04)
            # Decorative vertical recessed pilaster strip on outer faces
            cols.add_box_bounds(cx - 0.48, cx + 0.48, 2.40, 5.60, cz - 0.22, cz + 0.22, pal["stone_light"])
            cols.add_box_bounds(cx - 0.22, cx + 0.22, 2.40, 5.60, cz - 0.48, cz + 0.48, pal["stone_light"])
            # Sculpted classical capital
            cols.add_box_bounds(cx - 0.56, cx + 0.56, 5.75, 6.02, cz - 0.56, cz + 0.56, pal["stone_light"], bevel=0.04)
            cols.add_box_bounds(cx - 0.64, cx + 0.64, 6.02, 6.28, cz - 0.64, cz + 0.64, pal["stone_teal"], bevel=0.05)
    cols.finalize()

    canopy = ThreeMeshBuilder("VIS_GazeboCanopy")
    # 4 Classical Semicircular Arches spanning between columns (span = 5.9m - 0.88m = 5.02m, clear half-span = 2.42m)
    arch_r = 2.40
    spring_y = 3.90
    top_spandrel_y = 6.45
    n_arch = 12
    # Build arch spandrels on East/West (extruded along X) and North/South (extruded along Z)
    for side in (-1, 1):
        # East/West arches at x = gx + side * col_off
        xa0 = gx + side * col_off - 0.36
        xa1 = gx + side * col_off + 0.36
        for i in range(n_arch):
            t0 = i / n_arch
            t1 = (i + 1) / n_arch
            a0 = t0 * math.pi
            a1 = t1 * math.pi
            z0 = gz - arch_r * math.cos(a0)
            y0 = spring_y + arch_r * math.sin(a0)
            z1 = gz - arch_r * math.cos(a1)
            y1 = spring_y + arch_r * math.sin(a1)
            # Stone archivolt rim
            z0o = gz - (arch_r + 0.26) * math.cos(a0)
            y0o = spring_y + (arch_r + 0.26) * math.sin(a0)
            z1o = gz - (arch_r + 0.26) * math.cos(a1)
            y1o = spring_y + (arch_r + 0.26) * math.sin(a1)
            canopy.add_prism_axis([(y0, z0), (y0o, z0o), (y1o, z1o), (y1, z1)], "x", xa0 - 0.06, xa1 + 0.06, pal["stone_light"])
            # Terracotta brick spandrel panel above arch up to cornice (exact Trailer 00:10 detail!)
            canopy.add_prism_axis(
                [(y0o, z0o), (top_spandrel_y, z0o), (top_spandrel_y, z1o), (y1o, z1o)],
                "x", xa0 + 0.02, xa1 - 0.02, pal["brick_main"]
            )
        # North/South arches at z = gz + side * col_off
        za0 = gz + side * col_off - 0.36
        za1 = gz + side * col_off + 0.36
        for i in range(n_arch):
            t0 = i / n_arch
            t1 = (i + 1) / n_arch
            a0 = t0 * math.pi
            a1 = t1 * math.pi
            x0 = gx - arch_r * math.cos(a0)
            y0 = spring_y + arch_r * math.sin(a0)
            x1 = gx - arch_r * math.cos(a1)
            y1 = spring_y + arch_r * math.sin(a1)
            x0o = gx - (arch_r + 0.26) * math.cos(a0)
            y0o = spring_y + (arch_r + 0.26) * math.sin(a0)
            x1o = gx - (arch_r + 0.26) * math.cos(a1)
            y1o = spring_y + (arch_r + 0.26) * math.sin(a1)
            canopy.add_prism_axis([(x0, y0), (x0o, y0o), (x1o, y1o), (x1, y1)], "z", za0 - 0.06, za1 + 0.06, pal["stone_light"])
            canopy.add_prism_axis(
                [(x0o, y0o), (x0o, top_spandrel_y), (x1o, top_spandrel_y), (x1o, y1o)],
                "z", za0 + 0.02, za1 - 0.02, pal["brick_main"]
            )

    # Coffered Ceiling Slab & Layered Classical Dentil Cornice Entablature (Y = 6.30..7.50m)
    canopy.add_box_bounds(gx - 3.55, gx + 3.55, 6.32, 6.72, gz - 3.55, gz + 3.55, pal["stone_teal"], bevel=0.04)
    # Recessed coffered interior underside border beams + 4 cool-teal recessed portico downlights!
    for off in (-1.35, 1.35):
        canopy.add_box_bounds(gx - 2.6, gx + 2.6, 6.20, 6.34, gz + off - 0.14, gz + off + 0.14, pal["stone_dark"])
        canopy.add_box_bounds(gx + off - 0.14, gx + off + 0.14, 6.20, 6.34, gz - 2.6, gz + 2.6, pal["stone_dark"])
    for lx in (-1.3, 1.3):
        for lz in (-1.3, 1.3):
            canopy.add_cylinder(gx + lx, 6.25, gz + lz, 0.22, 0.22, 0.08, 10, pal["lantern_teal"], smooth=True)
    # Crisp dentil blocks ringing all 4 sides at Y = 6.72..6.98m (exact Trailer 00:10 look!)
    for i in range(-7, 8):
        d = i * 0.46
        for s in (-1, 1):
            canopy.add_box_bounds(gx + d - 0.12, gx + d + 0.12, 6.72, 6.98, gz + s * 3.68 - 0.16, gz + s * 3.68 + 0.16, pal["stone_light"])
            canopy.add_box_bounds(gx + s * 3.68 - 0.16, gx + s * 3.68 + 0.16, 6.72, 6.98, gz + d - 0.12, gz + d + 0.12, pal["stone_light"])
    # Wide overhanging cornice crown + stepped rooftop plinth base (Y = 6.98..7.55m)
    canopy.add_box_bounds(gx - 3.92, gx + 3.92, 6.98, 7.28, gz - 3.92, gz + 3.92, pal["stone_light"], bevel=0.05)
    canopy.add_box_bounds(gx - 3.65, gx + 3.65, 7.28, 7.52, gz - 3.65, gz + 3.65, pal["stone_teal"], bevel=0.04)

    # 4 Small decorative green potted plants neatly hugging the inner corners of the 4 columns (Trailer 00:10!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px = gx + sx * 2.15
            pz = gz + sz * 2.15
            canopy.add_cylinder(px, 1.50, pz, 0.22, 0.30, 0.58, 10, pal["stone_teal"], smooth=True)
            canopy.add_cylinder(px, 2.08, pz, 0.32, 0.32, 0.08, 10, pal["stone_light"], smooth=True)
            # Stylized layered emerald plant frond clusters
            for k in range(5):
                ang = k * (math.tau / 5.0)
                canopy.add_sphere(
                    px + 0.20 * math.cos(ang), 2.42 + (k % 2) * 0.15, pz + 0.20 * math.sin(ang),
                    0.22, 0.32, 0.16, 8, 6, pal["foliage_bright" if k % 2 == 0 else "foliage_mid"],
                    smooth=True, rot_euler=(0.35, -ang, 0.0)
                )
    canopy.finalize()

    # ------------------------------------------------------------------
    # 3. Heroic Dark-Bronze Seated-Mentor Monument Statue (VIS_MentorStatue)
    #    Crowning the central rooftop pedestal (Y = 7.52..11.55m), facing East-Southeast (+X/+Z)!
    #    Direct homage to Trailer 00:10-00:13 (sculpted bronze seated mentor in X-wheel chair!)
    # ------------------------------------------------------------------
    statue = ThreeMeshBuilder("VIS_MentorStatue", smooth=True)
    # Build in local space centered at (0, 0, 0) facing +Z, then rotate by yaw & translate to (gx, 7.52, gz)!
    # Stepped pedestal base (local Y = 0.0..0.92m)
    statue.add_box_bounds(-1.75, 1.75, 0.0, 0.38, -1.75, 1.75, pal["stone_dark"], bevel=0.06, smooth=False)
    statue.add_box_bounds(-1.50, 1.50, 0.38, 0.72, -1.50, 1.50, pal["stone_teal"], bevel=0.05, smooth=False)
    statue.add_box_bounds(-1.32, 1.32, 0.72, 0.92, -1.32, 1.32, pal["bronze_dark"], bevel=0.04, smooth=False)

    yb = 0.92  # Base height of wheelchair wheels resting cleanly on bronze plinth

    # --- Sculpted Wheelchair with Iconic "X" Spokes (local Z+ = forward, X = left/right) ---
    wheel_r = 0.78
    wheel_cy = yb + wheel_r
    for side in (-1, 1):
        wx = side * 0.86
        # Heavy bevelled bronze outer wheel rim (rotated so axle is along X: rot_z = pi/2)
        statue.add_torus_band(wx, wheel_cy, -0.10, wheel_r, 0.15, 0.14, 24, pal["bronze_statue"], rot_euler=(0.0, 0.0, math.pi * 0.5), smooth=True)
        # Inner solid hub & thin push-rim
        statue.add_cylinder(wx + side * 0.08, wheel_cy, -0.10, 0.18, 0.18, 0.16, 12, pal["bronze_dark"], smooth=True, rot_euler=(0.0, 0.0, math.pi * 0.5))
        # Iconic bold sculpted "X" wheel spokes (2 crossed beveled bars!)
        for ang_x in (math.radians(45.0), math.radians(-45.0)):
            statue.add_box(wx, wheel_cy, -0.10, 0.11, wheel_r * 1.85, 0.18, pal["bronze_statue"], rot_euler=(ang_x, 0.0, 0.0), bevel=0.02, smooth=False)

    # Chair undercarriage, seat cushion, high armored backrest, armrests & angled footrests
    statue.add_box_bounds(-0.74, 0.74, yb + 0.18, yb + 0.88, -0.68, 0.42, pal["bronze_dark"], bevel=0.04, smooth=False)
    # Seat cushion block
    statue.add_box_bounds(-0.72, 0.72, yb + 0.88, yb + 1.12, -0.62, 0.56, pal["bronze_statue"], bevel=0.06, smooth=False)
    # High contoured backrest
    statue.add_box_bounds(-0.68, 0.68, yb + 1.05, yb + 2.38, -0.78, -0.48, pal["bronze_dark"], bevel=0.06, smooth=False)
    # Armrests (left & right)
    for side in (-1, 1):
        statue.add_box_bounds(side * 0.68 - 0.12, side * 0.68 + 0.12, yb + 1.48, yb + 1.66, -0.58, 0.62, pal["bronze_statue"], bevel=0.03, smooth=False)
        statue.add_box_bounds(side * 0.68 - 0.09, side * 0.68 + 0.09, yb + 0.90, yb + 1.50, 0.35, 0.52, pal["bronze_dark"], bevel=0.02, smooth=False)
        # Footrest plates
        statue.add_box_bounds(side * 0.32 - 0.22, side * 0.32 + 0.22, yb + 0.12, yb + 0.24, 0.52, 1.08, pal["bronze_dark"], bevel=0.02, smooth=False)

    # --- Heroic Seated Mentor Bronze Figure ---
    # Pelvis & broad tailored suit torso (sculpted tapered chest + waist + jacket lapels)
    statue.add_sphere(0.0, yb + 1.25, -0.10, 0.48, 0.28, 0.36, 14, 10, pal["bronze_statue"])
    # Main torso chest block lofted cleanly from waist to broad heroic shoulders
    torso_rings = []
    for (yt, rx, rz, zc) in [
        (yb + 1.22, 0.42, 0.28, -0.14),
        (yb + 1.65, 0.46, 0.30, -0.12),
        (yb + 2.08, 0.56, 0.32, -0.10),
        (yb + 2.28, 0.50, 0.26, -0.12),
    ]:
        ring = []
        for k in range(14):
            a = 2.0 * math.pi * k / 14.0
            ring.append((rx * math.cos(a), yt, zc + rz * math.sin(a)))
        torso_rings.append(ring)
    statue.add_loft(torso_rings, pal["bronze_statue"], closed_u=False, closed_v=True, cap_ends=True, smooth=True)
    # Suit lapels & tie sculpt accent on chest front
    for side in (-1, 1):
        statue.add_box(side * 0.14, yb + 1.98, 0.17, 0.15, 0.48, 0.07, pal["bronze_dark"], rot_euler=(0.0, 0.0, side * 0.22), bevel=0.02, smooth=False)
    statue.add_box(0.0, yb + 1.88, 0.20, 0.09, 0.42, 0.05, pal["bronze_dark"], bevel=0.01, smooth=False)

    # Seated Legs (Thighs extending forward, knees, shins descending to sculpted bronze shoes on footrests)
    for side in (-1, 1):
        lx = side * 0.28
        # Thigh (cylinder angled forward from hip to knee)
        statue.add_cylinder(lx, yb + 1.18, 0.0, 0.20, 0.17, 0.78, 12, pal["bronze_statue"], smooth=True, rot_euler=(math.radians(86.0), 0.0, side * 0.06))
        # Knee cap sphere
        statue.add_sphere(lx * 1.08, yb + 1.22, 0.75, 0.17, 0.17, 0.17, 10, 8, pal["bronze_statue"])
        # Shin (angled slightly forward down to ankle)
        statue.add_cylinder(lx * 1.08, yb + 0.32, 0.78, 0.13, 0.16, 0.88, 12, pal["bronze_statue"], smooth=True, rot_euler=(math.radians(-6.0), 0.0, 0.0))
        # Sculpted bronze dress shoe resting on footrest
        statue.add_sphere(lx * 1.08, yb + 0.30, 0.88, 0.13, 0.10, 0.24, 10, 8, pal["bronze_dark"])

    # Arms resting heroically on armrests
    for side in (-1, 1):
        # Shoulder sphere
        statue.add_sphere(side * 0.56, yb + 2.12, -0.10, 0.18, 0.18, 0.18, 10, 8, pal["bronze_statue"])
        # Upper arm descending to elbow
        statue.add_cylinder(side * 0.60, yb + 1.66, -0.12, 0.13, 0.15, 0.50, 10, pal["bronze_statue"], smooth=True, rot_euler=(0.08, 0.0, -side * 0.12))
        # Elbow sphere
        statue.add_sphere(side * 0.66, yb + 1.66, -0.12, 0.13, 0.13, 0.13, 10, 8, pal["bronze_statue"])
        # Forearm resting forward along armrest
        statue.add_cylinder(side * 0.67, yb + 1.66, -0.08, 0.12, 0.10, 0.62, 10, pal["bronze_statue"], smooth=True, rot_euler=(math.radians(88.0), 0.0, 0.0))
        # Sculpted hand gripping armrest tip
        statue.add_sphere(side * 0.67, yb + 1.64, 0.56, 0.11, 0.10, 0.13, 10, 8, pal["bronze_statue"])

    # Neck & Dignified Sculpted Bald Head (strong jawline, brow ridge, nose, ears!)
    statue.add_cylinder(0.0, yb + 2.25, -0.08, 0.14, 0.13, 0.22, 12, pal["bronze_statue"], smooth=True)
    # Cranium + Jaw
    statue.add_sphere(0.0, yb + 2.66, -0.05, 0.21, 0.26, 0.23, 16, 12, pal["bronze_statue"])
    statue.add_box(0.0, yb + 2.52, 0.06, 0.24, 0.18, 0.20, pal["bronze_statue"], bevel=0.06, smooth=True)
    # Strong brow ridge + nose bridge + ears
    statue.add_box(0.0, yb + 2.70, 0.15, 0.26, 0.06, 0.09, pal["bronze_statue"], bevel=0.02, smooth=True)
    statue.add_box(0.0, yb + 2.62, 0.19, 0.06, 0.11, 0.08, pal["bronze_statue"], bevel=0.02, smooth=True)
    for side in (-1, 1):
        statue.add_sphere(side * 0.21, yb + 2.64, -0.05, 0.04, 0.08, 0.06, 8, 6, pal["bronze_statue"])

    # Rotate whole statue by yaw so local +Z points East-Southeast toward (0, 0, 42) spawn!
    # Vector from (-42, 14) to (0, 42) is (+42, +28) -> angle from +Z toward +X is atan2(42, 28) = 56.3 deg!
    yaw = math.atan2(42.0, 28.0)
    rot_m = Euler((0.0, yaw, 0.0), "YXZ").to_matrix()
    offset = Vector((gx, 7.52, gz))
    for v in statue.bm.verts:
        p3 = Vector((v.co.x, v.co.z, -v.co.y))
        p3 = rot_m @ p3 + offset
        v.co = to_bl(p3.x, p3.y, p3.z)
    statue.finalize()


def build_armillary_courtyard(pal):
    """Build Armillary Globe Fountain Courtyard (Trailer 00:31-00:32 Homage) at Three.js (-45, 0, -28)."""
    ax, az = -45.0, -28.0

    # ------------------------------------------------------------------
    # 1. 14m-Radius Circular Skateable Bank-and-Ledge Ring (COL_ArmillaryRing)
    #    - Outer smooth curved bank: r=16.0m (Y=0.0) -> r=14.0m (Y=1.30m)
    #    - Wide flat grindable coping top: r=14.0m..12.6m (Y=1.30m) with metal coping rim right at r=14.0m!
    #    - Inner shallow curved bowl lip: r=12.6m (Y=1.30m) -> r=10.2m (Y=0.14m)
    #    - Inner courtyard mosaic floor: r=0..10.3m (Y=0.14m, cleanly above Y=0!)
    # ------------------------------------------------------------------
    ring_col = ThreeMeshBuilder("COL_ArmillaryRing", smooth=True)
    n_seg = 48

    # Cross-section profile (r, y) for smooth continuous skateable outer bank -> top deck -> inner bowl lip
    prof = []
    # Outer curved bank (r = 16.0 -> 14.0, Y = 0.0 -> 1.30)
    n_out = 6
    for i in range(n_out + 1):
        t = i / n_out
        ang = t * (math.pi * 0.5)
        r = 16.0 - 2.0 * math.sin(ang)
        y = 1.30 * (1.0 - math.cos(ang))
        prof.append((r, y))
    # Wide flat grindable coping top (r = 14.0 -> 12.6, Y = 1.30)
    prof.append((13.3, 1.30))
    prof.append((12.6, 1.30))
    # Inner smooth shallow bowl transition (r = 12.6 -> 10.2, Y = 1.30 -> 0.14)
    n_in = 6
    for i in range(1, n_in + 1):
        t = i / n_in
        ang = t * (math.pi * 0.5)
        r = 12.6 - 2.4 * math.sin(ang)
        y = 0.14 + 1.16 * math.cos(ang)
        prof.append((r, y))
    # Close underside cleanly at Y = 0.0
    prof.append((10.2, 0.0))
    prof.append((16.0, 0.0))

    rings = []
    for s in range(n_seg):
        th = 2.0 * math.pi * s / n_seg
        ct, st = math.cos(th), math.sin(th)
        rings.append([(ax + r * ct, y, az + r * st) for (r, y) in prof])
    ring_col.add_loft(rings, pal["stone_paving"], closed_u=True, closed_v=True, cap_ends=False, smooth=True)

    # Crisp metallic bronze outer grind coping lip RIGHT at r = 14.0m, Y = 1.30m (matches @engine's circular rail!)
    ring_col.add_torus_band(ax, 1.31, az, 14.0, 0.22, 0.12, 48, pal["coping_metal"], smooth=True)
    # Inner decorative stone coping lip at r = 12.6m, Y = 1.30m
    ring_col.add_torus_band(ax, 1.30, az, 12.6, 0.20, 0.10, 48, pal["stone_light"], smooth=True)

    # Raised inlaid circular inner courtyard floor (r = 10.35m, Y = 0.0..0.14m)
    ring_col.add_cylinder(ax, 0.0, az, 10.35, 10.35, 0.14, 48, pal["stone_dark"], smooth=False)
    # Subtle concentric inlaid compass rings & 8 radial bronze stone inlay bars (flush at Y = 0.15m)
    ring_col.add_torus_band(ax, 0.145, az, 7.6, 0.32, 0.03, 36, pal["stone_light"], smooth=True, bevel_profile=False)
    ring_col.add_torus_band(ax, 0.145, az, 5.2, 0.18, 0.03, 32, pal["gold_dark"], smooth=True, bevel_profile=False)
    for k in range(8):
        ang = k * (math.pi / 4.0)
        cx_b = ax + 7.2 * math.cos(ang)
        cz_b = az + 7.2 * math.sin(ang)
        ring_col.add_box(cx_b, 0.145, cz_b, 5.8, 0.03, 0.22, pal["stone_light"], rot_euler=(0.0, -ang, 0.0))
    ring_col.finalize()

    # ------------------------------------------------------------------
    # 2. Central Sculpted Fountain Pedestal & Faceted Cradle (COL_ArmillaryPedestal)
    # ------------------------------------------------------------------
    ped = ThreeMeshBuilder("COL_ArmillaryPedestal")
    # Octagonal stepped lower fountain rim (Y = 0.14..0.95m, r = 4.35m)
    ped.add_cylinder(ax, 0.14, az, 4.45, 4.25, 0.36, 16, pal["stone_teal"], smooth=False)
    ped.add_cylinder(ax, 0.50, az, 4.15, 4.15, 0.48, 16, pal["stone_light"], smooth=False)
    # Outer fountain basin coping lip
    ped.add_torus_band(ax, 0.98, az, 3.98, 0.44, 0.14, 24, pal["stone_light"], smooth=True)
    # Glowing shallow turquoise water pool surface inside fountain rim
    ped.add_cylinder(ax, 0.84, az, 3.80, 3.80, 0.06, 24, pal["water_teal"], smooth=True)
    # Central stepped octagonal stone pedestal island rising out of water (Y = 0.85..1.90m)
    ped.add_cylinder(ax, 0.85, az, 2.55, 2.30, 0.55, 8, pal["stone_dark"], smooth=False)
    ped.add_cylinder(ax, 1.40, az, 2.15, 1.95, 0.48, 8, pal["stone_light"], smooth=False)
    # Iconic faceted inverted polygonal cradle supporting the globe (Trailer 00:32 exact detail!)
    ped.add_cylinder(ax, 1.88, az, 1.55, 2.45, 1.85, 8, pal["stone_dark"], smooth=False)
    # Crisp gleaming golden diagonal structural ribs framing the faceted cradle!
    for k in range(8):
        ang = k * (math.pi / 4.0)
        rx0, rz0 = ax + 1.62 * math.cos(ang), az + 1.62 * math.sin(ang)
        rx1, rz1 = ax + 2.48 * math.cos(ang), az + 2.48 * math.sin(ang)
        mx, mz = 0.5 * (rx0 + rx1), 0.5 * (rz0 + rz1)
        ped.add_box(mx, 2.80, mz, 0.14, 2.05, 0.14, pal["gold_armillary"], rot_euler=(0.0, -ang, math.radians(-24.0)))
    ped.add_torus_band(ax, 3.72, az, 2.42, 0.18, 0.14, 16, pal["gold_armillary"], smooth=False)
    ped.finalize()

    # ------------------------------------------------------------------
    # 3. Colossal Burnished-Gold & Dark-Bronze Celestial Armillary Sphere (VIS_ArmillarySphere)
    #    Diameter ~6.8m, centered at (-45, 5.75, -28) — unmistakable centerpiece!
    # ------------------------------------------------------------------
    arm = ThreeMeshBuilder("VIS_ArmillarySphere", smooth=True)
    scy = 5.75

    # Central sculpted burnished-gold celestial globe (radius 1.78m -> diameter 3.56m)
    arm.add_sphere(ax, scy, az, 1.78, 1.78, 1.78, 28, 18, pal["gold_dark"], smooth=True)
    # Raised golden latitude & longitude meridian bands hugging the globe
    for lat_rot in [(0.0, 0.0, 0.0), (math.radians(32.0), 0.0, 0.0), (math.radians(-32.0), 0.0, 0.0)]:
        arm.add_torus_band(ax, scy, az, 1.82, 0.08, 0.08, 32, pal["gold_armillary"], rot_euler=lat_rot)
    for k in range(4):
        ang = k * (math.pi / 4.0)
        arm.add_torus_band(ax, scy, az, 1.83, 0.07, 0.07, 32, pal["gold_armillary"], rot_euler=(math.pi * 0.5, ang, 0.0))

    # HERO BROAD SLANTED GOLDEN ECLIPTIC ZODIAC BAND (diameter 6.8m -> radius 3.40m, height 0.78m!)
    # Matches the iconic wide tilted gold ring in incursion_00_00_32.jpg!
    ecliptic_rot = (math.radians(33.0), math.radians(18.0), math.radians(-12.0))
    arm.add_torus_band(ax, scy, az, 3.40, 0.24, 0.78, 48, pal["gold_armillary"], rot_euler=ecliptic_rot, smooth=True)
    # Dark-bronze recessed upper & lower trim moldings on the broad zodiac band
    arm.add_torus_band(ax, scy, az, 3.52, 0.08, 0.14, 48, pal["bronze_dark"], rot_euler=ecliptic_rot, smooth=True)
    # 12 zodiac raised bronze boss studs around the ecliptic ring
    ecl_m = Euler(ecliptic_rot, "YXZ").to_matrix()
    for k in range(12):
        a = k * (math.tau / 12.0)
        p = ecl_m @ Vector((3.52 * math.cos(a), 0.0, 3.52 * math.sin(a))) + Vector((ax, scy, az))
        arm.add_box(p.x, p.y, p.z, 0.14, 0.42, 0.14, pal["bronze_dark"], rot_euler=ecliptic_rot)

    # 3 Interlocking Celestial Meridian & Orbital Rings (diameters 6.3m, 5.7m, 5.1m)
    arm.add_torus_band(
        ax, scy, az, 3.15, 0.18, 0.24, 44, pal["bronze_statue"],
        rot_euler=(math.radians(82.0), math.radians(28.0), math.radians(15.0)), smooth=True
    )
    arm.add_torus_band(
        ax, scy, az, 2.86, 0.15, 0.20, 40, pal["gold_armillary"],
        rot_euler=(math.radians(68.0), math.radians(-42.0), math.radians(24.0)), smooth=True
    )
    arm.add_torus_band(
        ax, scy, az, 2.58, 0.13, 0.18, 36, pal["gold_dark"],
        rot_euler=(math.radians(-24.0), math.radians(65.0), math.radians(52.0)), smooth=True
    )
    # Thin outer wire-like orbital halo ring (just like the delicate outer arcs in 00:32!)
    arm.add_torus_band(
        ax, scy, az, 3.55, 0.07, 0.09, 44, pal["gold_armillary"],
        rot_euler=(math.radians(58.0), math.radians(110.0), math.radians(-18.0)), smooth=True
    )

    # Piercing Diagonal Celestial Polar Axis Rod + Spear Finial Arrowhead
    axis_rot = (math.radians(-30.0), math.radians(22.0), math.radians(20.0))
    axis_m = Euler(axis_rot, "YXZ").to_matrix()
    p_bot = axis_m @ Vector((0.0, -3.9, 0.0)) + Vector((ax, scy, az))
    arm.add_cylinder(p_bot.x, p_bot.y, p_bot.z, 0.09, 0.09, 7.8, 10, pal["gold_armillary"], smooth=True, rot_euler=axis_rot)
    p_tip = axis_m @ Vector((0.0, 3.85, 0.0)) + Vector((ax, scy, az))
    arm.add_cylinder(p_tip.x, p_tip.y, p_tip.z, 0.24, 0.02, 0.72, 6, pal["gold_armillary"], smooth=False, rot_euler=axis_rot)
    p_tail = axis_m @ Vector((0.0, -4.1, 0.0)) + Vector((ax, scy, az))
    arm.add_sphere(p_tail.x, p_tail.y, p_tail.z, 0.20, 0.20, 0.20, 10, 8, pal["bronze_dark"], smooth=True)

    arm.finalize()


def build_west_quarterpipe(pal):
    """Build Sculpted Brick-and-Stone Quarterpipe Wall-Rides along X = -108, Z in [16, 46]."""
    qp = ThreeMeshBuilder("COL_WestQuarterpipe", smooth=True)
    z0, z1 = 16.0, 46.0
    x_foot = -101.4
    x_lip = -108.0
    x_back = -112.2
    h = 4.5
    n_seg = 12

    # Smooth curved quarterpipe cross-section in (x, y) extruded along Z
    prof_xy = [(x_back, 0.0), (x_foot, 0.0)]
    for i in range(1, n_seg + 1):
        t = i / n_seg
        ang = t * (math.pi * 0.5)
        x_cur = x_foot - (x_foot - x_lip) * math.sin(ang)
        y_cur = h * (1.0 - math.cos(ang))
        prof_xy.append((x_cur, y_cur))
    prof_xy.append((x_back, h))
    qp.add_prism_axis(prof_xy, "z", z0, z1, pal["stone_paving"], smooth=True)

    # Crisp metallic grind coping lip right along X = x_lip, Y = h!
    qp.add_box_bounds(x_lip - 0.14, x_lip + 0.14, h - 0.08, h + 0.06, z0, z1, pal["coping_metal"], bevel=0.03, smooth=False)
    # Raised brick-and-stone gothic coping parapet wall behind deck (X in [-112.4, -111.2], Y = h..h+2.4)
    qp.add_box_bounds(x_back - 0.3, x_back + 0.85, h, h + 2.2, z0 - 0.5, z1 + 0.5, pal["brick_main"], smooth=False)
    qp.add_box_bounds(x_back - 0.4, x_back + 0.95, h + 2.15, h + 2.48, z0 - 0.6, z1 + 0.6, pal["stone_light"], bevel=0.04, smooth=False)

    # End framing brick-and-stone gothic wing walls (at Z = 16 and Z = 46)
    for ze in (z0 - 0.45, z1 + 0.45):
        qp.add_box_bounds(x_back - 0.2, x_lip + 1.8, 0.0, h + 0.65, ze - 0.45, ze + 0.45, pal["stone_teal"], bevel=0.05, smooth=False)
        qp.add_box_bounds(x_back - 0.3, x_back + 1.2, 0.0, h + 3.05, ze - 0.65, ze + 0.65, pal["stone_light"], bevel=0.05, smooth=False)
    qp.finalize()

    # Architectural gothic pilasters & blind arched niches along the back wall (VIS_WestQPDetails)
    det = ThreeMeshBuilder("VIS_WestQPDetails")
    for zp in range(18, 46, 5):
        det.add_box_bounds(x_back + 0.65, x_back + 1.25, h, h + 2.75, zp - 0.42, zp + 0.42, pal["stone_teal"], bevel=0.04)
        # Decorative glowing cool-teal glass post lantern crowning alternating piers
        if (zp - 18) % 10 == 0:
            det.add_cylinder(x_back + 0.95, h + 2.75, zp, 0.24, 0.24, 0.58, 6, pal["lantern_teal"], smooth=False)
            det.add_cylinder(x_back + 0.95, h + 3.33, zp, 0.34, 0.03, 0.42, 6, pal["iron_dark"], smooth=False)
    # Recessed decorative stone wall panels between piers
    for zp in (20.5, 25.5, 30.5, 35.5, 40.5):
        det.add_box_bounds(x_back + 0.72, x_back + 0.95, h + 0.45, h + 1.85, zp - 1.6, zp + 1.6, pal["brick_dark"])
    det.finalize()


def add_stylized_cypress_tree(mb, tx, y0, tz, height, radius, pal, rng):
    """Add a crisp Marvel-Rivals stylized multi-tiered dark emerald cypress/pine tree."""
    # Tapered dark bark trunk
    mb.add_cylinder(tx, y0, tz, radius * 0.20, radius * 0.09, height * 0.35, 7, pal["wood_dark"], smooth=False)
    # 6 staggered, subtly tilted sculpted emerald foliage tiers narrowing gracefully upward
    tiers = 6
    fol_mats = [pal["foliage_deep"], pal["foliage_mid"], pal["foliage_bright"]]
    y_start = y0 + height * 0.14
    span = height * 0.86
    for i in range(tiers):
        frac = i / float(tiers)
        yt = y_start + frac * span * 0.84
        # Teardrop / cypress envelope: full lower-mid belly tapering sharply to graceful spire tip
        env = math.sin(min(1.0, (frac + 0.18)) * math.pi * 0.86)
        r_bot = radius * (0.98 - 0.72 * frac) * max(0.35, env)
        r_top = r_bot * (0.28 if i < tiers - 1 else 0.04)
        h_tier = (span / tiers) * (1.75 if i < tiers - 1 else 2.2)
        ox = rng.uniform(-0.12, 0.12) * radius
        oz = rng.uniform(-0.12, 0.12) * radius
        rot = (rng.uniform(-0.08, 0.08), rng.uniform(0.0, math.tau), rng.uniform(-0.08, 0.08))
        mat = fol_mats[min(2, i // 2)]
        mb.add_cylinder(tx + ox, yt, tz + oz, r_bot, r_top, h_tier, 9, mat, smooth=False, rot_euler=rot)


def build_planters_and_botanicals(pal):
    """Build skateable Stone Planter Manual Pads (COL_WestPlanter_*) + Stylized Emerald Cypress Trees."""
    rng = random.Random(108)
    trees = ThreeMeshBuilder("VIS_WestTrees")

    # Planter specs: (name, cx, cz, sx, sz, height, tree_offsets)
    # Carefully clear of Warp Pad 5 at (-42, 0, 28), Gazebo (-42, 14), Armillary (-45, -28), Manor stairs & banks!
    planters = [
        ("COL_WestPlanter_01", -60.0, 26.0, 8.6, 3.2, 0.72, [(-2.6, 0.0, 7.2, 1.5), (2.6, 0.0, 6.2, 1.3)]),
        ("COL_WestPlanter_02", -82.0, 22.0, 10.4, 3.4, 0.78, [(-3.4, 0.0, 8.4, 1.65), (0.0, 0.0, 6.0, 1.25), (3.4, 0.0, 7.6, 1.5)]),
        ("COL_WestPlanter_03", -82.0, 38.0, 10.4, 3.4, 0.78, [(-3.4, 0.0, 7.4, 1.45), (3.4, 0.0, 8.6, 1.65)]),
        ("COL_WestPlanter_04", -62.0, 41.0, 9.2, 3.2, 0.75, [(-2.8, 0.0, 7.8, 1.5), (2.8, 0.0, 6.8, 1.35)]),
        ("COL_WestPlanter_05", -30.0, 32.0, 7.6, 3.0, 0.72, [(-2.2, 0.0, 7.0, 1.4), (2.2, 0.0, 5.8, 1.2)]),
        ("COL_WestPlanter_06", -88.0, -56.0, 12.0, 3.6, 0.82, [(-4.2, 0.0, 9.2, 1.8), (0.0, 0.0, 10.6, 2.0), (4.2, 0.0, 8.8, 1.7)]),
    ]
    for pname, cx, cz, sx, sz, h, tlist in planters:
        pb = ThreeMeshBuilder(pname)
        hx, hz = sx * 0.5, sz * 0.5
        # Brick planter body + wide overhanging beveled verdigris-stone skateable coping slab
        pb.add_box_bounds(cx - hx + 0.14, cx + hx - 0.14, 0.0, h - 0.14, cz - hz + 0.14, cz + hz - 0.14, pal["brick_main"])
        # Stone corner pilaster trims
        for sxs in (-1, 1):
            for szs in (-1, 1):
                pb.add_box_bounds(
                    cx + sxs * (hx - 0.25) - 0.24, cx + sxs * (hx - 0.25) + 0.24,
                    0.0, h - 0.10,
                    cz + szs * (hz - 0.25) - 0.24, cz + szs * (hz - 0.25) + 0.24,
                    pal["stone_teal"], bevel=0.03
                )
        # Wide flat skateable top coping border + metal grind edge
        pb.add_box_bounds(cx - hx, cx + hx, h - 0.14, h, cz - hz, cz + hz, pal["stone_light"], bevel=0.03)
        pb.add_box_bounds(cx - hx - 0.03, cx + hx + 0.03, h - 0.05, h + 0.02, cz - hz - 0.03, cz - hz + 0.08, pal["coping_metal"])
        pb.add_box_bounds(cx - hx - 0.03, cx + hx + 0.03, h - 0.05, h + 0.02, cz + hz - 0.08, cz + hz + 0.03, pal["coping_metal"])
        # Soil bed recessed slightly inside top
        pb.add_box_bounds(cx - hx + 0.52, cx + hx - 0.52, h - 0.04, h + 0.03, cz - hz + 0.52, cz + hz - 0.52, pal["soil_dark"])
        pb.finalize()

        # Add lush stylized cypress trees & low topiary emerald shrubs in planter bed
        for (ox, oz, th, tr) in tlist:
            add_stylized_cypress_tree(trees, cx + ox, h, cz + oz, th, tr, pal, rng)
        # Low ornamental emerald hedge shrubs between trees
        for s_off in (-1.0, 1.0):
            trees.add_sphere(cx + s_off * 0.9, h + 0.42, cz, 0.72, 0.52, 0.65, 8, 6, pal["foliage_mid"], smooth=False)

    # Tall iconic sentinel emerald cypresses framing the X-Manor Estate perimeter (Trailer 00:08-00:09!)
    sentinel_trees = [
        (-107.0, 0.0, 12.5, 14.5, 2.5),
        (-107.0, 0.0, -49.0, 15.2, 2.6),
        (-77.5, 0.0, -54.5, 12.8, 2.2),
        (-61.5, 0.0, -53.5, 11.4, 2.0),
        (-96.0, 0.0, 15.5, 12.0, 2.1),
        (-52.5, 0.0, 18.5, 9.8, 1.8),
        (-33.5, 0.0, 26.8, 8.6, 1.6),
        (-28.5, 0.0, -42.5, 10.2, 1.85),
        (-105.0, 0.0, 48.0, 11.5, 2.0),
    ]
    for (tx, y0, tz, th, tr) in sentinel_trees:
        # Small stone tree-ring curb around each ground sentinel tree
        trees.add_cylinder(tx, 0.0, tz, tr * 0.68, tr * 0.64, 0.24, 10, pal["stone_teal"], smooth=False)
        add_stylized_cypress_tree(trees, tx, 0.16, tz, th, tr, pal, rng)
    trees.finalize()


def build_balustrades_and_lamps(pal):
    """Build Gothic Wrought-Iron & Stone Balustrade Walls (COL_Balustrade_*) + Ornate Streetlamps (VIS_WestLamps)."""
    bal_vis = ThreeMeshBuilder("VIS_BalustradeDetails")

    def make_balustrade_segment(name, x0, x1, zc):
        """Build a stately gothic stone-and-iron balustrade along X from x0 to x1 at Z=zc (grindable top at Y=1.05m)."""
        mb = ThreeMeshBuilder(name)
        length = abs(x1 - x0)
        xmin, xmax = min(x0, x1), max(x0, x1)
        # Clean solid collider core + continuous stone plinth + grindable top coping rail (Y = 0..1.06m)
        mb.add_box_bounds(xmin, xmax, 0.0, 0.34, zc - 0.34, zc + 0.34, pal["stone_dark"], bevel=0.03)
        mb.add_box_bounds(xmin, xmax, 0.90, 1.06, zc - 0.36, zc + 0.36, pal["stone_light"], bevel=0.04)
        mb.add_box_bounds(xmin, xmax, 1.04, 1.09, zc - 0.12, zc + 0.12, pal["coping_metal"])

        # Heavy square piers at ends & mid-interval
        n_bays = max(1, int(round(length / 5.5)))
        for i in range(n_bays + 1):
            xp = xmin + length * (i / n_bays)
            mb.add_box_bounds(xp - 0.44, xp + 0.44, 0.0, 1.26, zc - 0.44, zc + 0.44, pal["stone_teal"], bevel=0.04)
            mb.add_box_bounds(xp - 0.50, xp + 0.50, 1.24, 1.38, zc - 0.50, zc + 0.50, pal["stone_light"], bevel=0.03)
            # Sculpted stone urn finial on outer/end piers (visual-only so skater glides clean!)
            if i == 0 or i == n_bays:
                bal_vis.add_cylinder(xp, 1.38, zc, 0.28, 0.18, 0.25, 8, pal["stone_teal"], smooth=True)
                bal_vis.add_cylinder(xp, 1.63, zc, 0.18, 0.34, 0.36, 8, pal["bronze_dark"], smooth=True)
                bal_vis.add_sphere(xp, 2.02, zc, 0.20, 0.18, 0.20, 8, 6, pal["stone_light"], smooth=True)

        # Wrought-iron gothic vertical baluster pickets & cross rail (visual-only, crisp low-poly)
        bal_vis.add_box_bounds(xmin + 0.4, xmax - 0.4, 0.58, 0.64, zc - 0.05, zc + 0.05, pal["iron_dark"])
        n_pickets = int(length / 0.78)
        for k in range(1, n_pickets):
            xk = xmin + length * (k / n_pickets)
            in_pier = False
            for i in range(n_bays + 1):
                xp = xmin + length * (i / n_bays)
                if abs(xk - xp) < 0.52:
                    in_pier = True
                    break
            if not in_pier:
                bal_vis.add_box_bounds(xk - 0.04, xk + 0.04, 0.32, 0.92, zc - 0.04, zc + 0.04, pal["iron_dark"])
                if k % 2 == 0:
                    bal_vis.add_box(xk, 0.61, zc, 0.11, 0.11, 0.11, pal["bronze_dark"], rot_euler=(0.0, 0.0, math.pi * 0.25))
        mb.finalize()

    # 4 Gothic Balustrade Walls (flanking Manor grand approach Z in [-10.5,-3.5] + framing South Courtyard edge)
    make_balustrade_segment("COL_Balustrade_Approach_S", -43.5, -28.0, -2.2)
    make_balustrade_segment("COL_Balustrade_Approach_N", -43.5, -28.0, -11.4)
    make_balustrade_segment("COL_Balustrade_Courtyard_SW", -94.0, -70.0, 46.5)
    make_balustrade_segment("COL_Balustrade_Courtyard_SE", -52.0, -28.0, 46.5)
    bal_vis.finalize()

    # ------------------------------------------------------------------
    # Ornate Gothic Wrought-Iron Streetlamps with Glowing Cool-Teal Lanterns (VIS_WestLamps)
    # ------------------------------------------------------------------
    lamps = ThreeMeshBuilder("VIS_WestLamps")
    lamp_positions = [
        # Flanking Manor approach
        (-44.0, 0.0, -1.2),
        (-34.5, 0.0, -1.2),
        (-44.0, 0.0, -12.4),
        (-34.5, 0.0, -12.4),
        # Framing Statue Gazebo plaza corners
        (-49.2, 0.0, 21.2),
        (-34.8, 0.0, 21.2),
        (-34.8, 0.0, 6.8),
        # Framing Armillary Courtyard perimeter (radius ~17.2m at clear East/North/South points)
        (-28.2, 0.0, -28.0),
        (-45.0, 0.0, -45.2),
        (-32.5, 0.0, -16.0),
        (-32.5, 0.0, -40.0),
        # Courtyard skate park & South walkway
        (-69.5, 0.0, 32.0),
        (-95.0, 0.0, 30.0),
        (-52.5, 0.0, 45.2),
    ]
    for (lx, y0, lz) in lamp_positions:
        # Octagonal molded stone & iron pedestal base
        lamps.add_cylinder(lx, y0, lz, 0.38, 0.30, 0.65, 8, pal["stone_dark"], smooth=False)
        lamps.add_cylinder(lx, y0 + 0.65, lz, 0.24, 0.14, 0.45, 8, pal["iron_dark"], smooth=False)
        # Tall slender fluted iron post
        lamps.add_cylinder(lx, y0 + 1.10, lz, 0.10, 0.075, 3.65, 8, pal["iron_dark"], smooth=True)
        # Decorative wrought-iron cross-bar & collar ring
        lamps.add_torus_band(lx, y0 + 4.45, lz, 0.18, 0.06, 0.08, 12, pal["bronze_dark"], smooth=True)
        lamps.add_box_bounds(lx - 0.55, lx + 0.55, y0 + 4.42, y0 + 4.50, lz - 0.04, lz + 0.04, pal["iron_dark"])
        # Ornate hexagonal gothic lantern housing with glowing cool-teal glass!
        lamps.add_cylinder(lx, y0 + 4.65, lz, 0.16, 0.30, 0.20, 6, pal["iron_dark"], smooth=False)
        lamps.add_cylinder(lx, y0 + 4.85, lz, 0.25, 0.31, 0.62, 6, pal["lantern_teal"], smooth=False)
        # Dark iron vertical corner cage ribs on lantern
        for k in range(6):
            ang = k * (math.pi / 3.0)
            lamps.add_cylinder(
                lx + 0.29 * math.cos(ang), y0 + 4.84, lz + 0.29 * math.sin(ang),
                0.025, 0.025, 0.64, 4, pal["iron_dark"], smooth=False
            )
        # Pointed gothic oxidized copper lantern cap & finial spire
        lamps.add_cylinder(lx, y0 + 5.47, lz, 0.38, 0.14, 0.26, 6, pal["copper_roof"], smooth=False)
        lamps.add_cylinder(lx, y0 + 5.73, lz, 0.14, 0.02, 0.36, 6, pal["iron_dark"], smooth=False)
    lamps.finalize()


def main():
    clear_scene()
    pal = create_west_palette()
    build_statue_gazebo(pal)
    build_armillary_courtyard(pal)
    build_west_quarterpipe(pal)
    build_planters_and_botanicals(pal)
    build_balustrades_and_lamps(pal)
    export_glb(OUT_PATH)
    inspect_glb(OUT_PATH)


if __name__ == "__main__":
    main()
