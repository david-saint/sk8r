"""
Generate /home/saint/playground/sk8r/public/assets/center/camper_rv.glb

The Iconic Dimensional-Seam Camper RV (Marvel Rivals Incursion Point Trailer 00:29 & 00:41 Homage!):
- Placed at Three.js (-15, 0, 26) rotated 25 deg around Y.
- Vintage muted olive-teal/sage camper van with detailed cab, sloped hood, windshield,
  headlights, chrome grille & bumpers, side awning trim, side windows, chunky tires resting at Y=0,
  rooftop AC/luggage rack & skateable COL_RV_Roof at Y = 3.10m.
- Weathered wood/steel construction bank ramp (COL_RV_BankRamp) leaning seamlessly from ground Y=0
  up over the hood onto the roof at Y=3.10m!
- Dramatic jagged violet energy portal slicing cleanly through its rear doors (FX_VioletRift_RV)
  plus hovering severed debris shards (FX_FloatingShard_RV_*).
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_utils import (
    t2b,
    clear_scene,
    get_palette,
    finalize_bmesh_object,
    add_box_t,
    add_cylinder_t,
    add_floating_shard,
    export_glb,
)


RV_CX = -15.0
RV_CZ = 26.0
RV_YAW = math.radians(25.0)


def rv_local_to_world(lx, ly, lz):
    """Transform RV-local Three.js point (lx, ly, lz) to world Three.js point."""
    cy, sy = math.cos(RV_YAW), math.sin(RV_YAW)
    wx = RV_CX + lx * cy + lz * sy
    wz = RV_CZ - lx * sy + lz * cy
    return wx, ly, wz


def transform_bmesh_to_rv_world(bm):
    """Apply RV world yaw (+25 deg around Three.js Y = Blender Z) and translation to all bm verts."""
    rot_m = Euler((0.0, 0.0, RV_YAW), "XYZ").to_matrix().to_4x4()
    trans_m = Matrix.Translation(t2b(RV_CX, 0.0, RV_CZ))
    bmesh.ops.transform(bm, matrix=trans_m @ rot_m, verts=bm.verts)


def build_camper_rv(pal):
    """Build the detailed vintage olive-sage Camper RV, skateable roof, bank ramp, and violet portal."""
    # ------------------------------------------------------------------
    # 1. Visual Detailed Vintage Camper RV Body (built in local space, then transformed to world!)
    #    Local coords: X in [-3.9 (front bumper), +3.65 (rear doors)], Y in [0, 3.65], Z in [-1.25, +1.25]
    #    Mats:
    #      0=rv_body, 1=rv_roof, 2=rv_stripe, 3=rv_cream, 4=rv_chrome,
    #      5=rv_glass, 6=rv_rubber, 7=rv_headlight, 8=rv_taillight, 9=west_iron
    # ------------------------------------------------------------------
    bm = bmesh.new()

    # Main boxy camper cabin body (X in [-2.35, +3.55], Y in [0.68, 3.05], Z in [-1.22, +1.22])
    add_box_t(bm, 0.60, 1.86, 0.0, 5.90, 2.36, 2.44, bevel=0.10, mat_idx=0)
    # Cab over-windshield brow / visor overhang (iconic vintage RV look!)
    add_box_t(bm, -2.55, 2.74, 0.0, 1.15, 0.62, 2.40, bevel=0.10, mat_idx=0)
    # Lower cab nose / hood (X in [-3.82, -2.25], Y in [0.68, 1.66], Z in [-1.18, +1.18])
    add_box_t(bm, -3.05, 1.17, 0.0, 1.56, 0.98, 2.36, bevel=0.10, mat_idx=0)
    # Angled front windshield housing + recessed tinted glass pane
    add_box_t(bm, -2.58, 2.08, 0.0, 0.85, 1.02, 2.28, rot_z=0.38, bevel=0.06, mat_idx=0)
    add_box_t(bm, -2.74, 2.12, 0.0, 0.56, 0.82, 2.06, rot_z=0.38, mat_idx=5)
    # Windshield chrome center divider & wiper blades
    add_box_t(bm, -2.98, 2.14, 0.0, 0.08, 0.85, 0.06, rot_z=0.38, mat_idx=4)
    # Lower dark olive rocker-panel skirt + classic dual vintage stripes along both sides
    add_box_t(bm, 0.55, 0.78, 0.0, 5.98, 0.28, 2.48, mat_idx=2)
    add_box_t(bm, 0.60, 1.48, 0.0, 5.94, 0.20, 2.47, mat_idx=2)
    add_box_t(bm, 0.60, 1.64, 0.0, 5.94, 0.11, 2.47, mat_idx=3)
    # Note: rooftop deck plate is provided by COL_RV_Roof cleanly at Y=3.02..3.12 (zero Z-fighting!)

    # Front chrome radiator grille, recessed square headlights, bumper & turn signals
    add_box_t(bm, -3.84, 1.18, 0.0, 0.14, 0.46, 1.38, bevel=0.02, mat_idx=4)
    for k in range(5):
        zk = -0.52 + k * 0.26
        add_box_t(bm, -3.89, 1.18, zk, 0.08, 0.40, 0.04, mat_idx=9)
    for sz in (-0.88, 0.88):
        # Chrome bezel + glowing headlight
        add_box_t(bm, -3.84, 1.20, sz, 0.14, 0.34, 0.38, bevel=0.02, mat_idx=4)
        add_box_t(bm, -3.90, 1.20, sz, 0.06, 0.26, 0.30, mat_idx=7)
    # Heavy wrap-around chrome front & rear bumpers
    add_box_t(bm, -3.94, 0.68, 0.0, 0.26, 0.24, 2.54, bevel=0.04, mat_idx=4)
    add_box_t(bm, 3.64, 0.68, 0.0, 0.22, 0.24, 2.52, bevel=0.04, mat_idx=4)
    # Rear glowing red taillights
    for sz in (-0.98, 0.98):
        add_box_t(bm, 3.57, 1.28, sz, 0.10, 0.42, 0.22, mat_idx=8)

    # Side cab doors, sliding camper windows & frames (both Z = -1.22 and Z = +1.22 sides)
    for side in (-1.0, 1.0):
        sz = side * 1.23
        # Cab side door window
        add_box_t(bm, -1.95, 2.12, sz, 0.92, 0.72, 0.08, mat_idx=4)
        add_box_t(bm, -1.95, 2.12, sz + side * 0.02, 0.82, 0.62, 0.06, mat_idx=5)
        # Wing mirror bracket & mirror head
        add_box_t(bm, -2.55, 2.02, side * 1.44, 0.08, 0.42, 0.06, mat_idx=4)
        add_box_t(bm, -2.58, 2.04, side * 1.49, 0.14, 0.36, 0.20, bevel=0.02, mat_idx=9)
        # Main camper side windows
        for wx in (-0.35, 1.15, 2.55):
            add_box_t(bm, wx, 2.16, sz, 1.08, 0.66, 0.08, mat_idx=4)
            add_box_t(bm, wx, 2.16, sz + side * 0.02, 0.96, 0.56, 0.06, mat_idx=5)
        # Rolled side canvas awning housing & chrome awning arms along upper eave!
        if side > 0:
            add_cylinder_t(bm, 0.75, 2.86, 1.31, 0.10, 0.10, 4.4, segs=12, rot_z=math.pi * 0.5, mat_idx=3)
            for ax in (-1.2, 0.75, 2.7):
                add_box_t(bm, ax, 2.22, 1.28, 0.06, 1.25, 0.06, mat_idx=4)
            # Camper side entrance door seam & step
            add_box_t(bm, -0.95, 1.65, 1.24, 0.82, 1.85, 0.05, mat_idx=2)
            add_box_t(bm, -0.95, 0.56, 1.32, 0.76, 0.08, 0.24, mat_idx=4)

        # Recessed wheel-arch fender flares (front X=-2.45, rear X=+1.75)
        for wx in (-2.45, 1.75):
            add_box_t(bm, wx, 0.92, side * 1.25, 1.22, 0.38, 0.12, bevel=0.03, mat_idx=2)

    # 4 Chunky Stylized Wheels resting cleanly on Y = 0.0 (radius = 0.48m, center Y = 0.48m)
    for wx in (-2.45, 1.75):
        for side in (-1.0, 1.0):
            # Tire cylinder along Z axis (rot_x = pi/2)
            add_cylinder_t(bm, wx, 0.48, side * 1.14, 0.48, 0.48, 0.36, segs=18, rot_x=math.pi * 0.5, mat_idx=6)
            # Vintage steel rim + chrome hubcap
            add_cylinder_t(bm, wx, 0.48, side * 1.19, 0.28, 0.28, 0.32, segs=16, rot_x=math.pi * 0.5, mat_idx=9)
            add_cylinder_t(bm, wx, 0.48, side * 1.24, 0.17, 0.14, 0.24, segs=14, rot_x=math.pi * 0.5, mat_idx=4)
        # Undercarriage axle bar
        add_cylinder_t(bm, wx, 0.48, 0.0, 0.09, 0.09, 2.1, segs=8, rot_x=math.pi * 0.5, mat_idx=9)

    # Rooftop Vintage Luggage Rack Rails & Side-Offset AC Box (iconic Trailer 00:29 / 00:41 silhouette!)
    # Keep central skate lane clear while placing detailed low-profile AC unit & rack trim along roof edges!
    for sz in (-1.12, 1.12):
        add_cylinder_t(bm, 0.65, 3.30, sz, 0.035, 0.035, 5.2, segs=8, rot_z=math.pi * 0.5, mat_idx=4)
        for px in (-1.8, -0.2, 1.4, 3.0):
            add_cylinder_t(bm, px, 3.18, sz, 0.035, 0.035, 0.24, segs=8, mat_idx=4)
    # Stylized vintage rooftop AC box / storage pods tucked neatly along the +Z roof shoulder (leaving center wide open!)
    add_box_t(bm, -0.65, 3.32, 0.80, 1.15, 0.44, 0.65, bevel=0.06, mat_idx=3)
    add_box_t(bm, -0.65, 3.32, 1.13, 0.92, 0.28, 0.05, mat_idx=9)  # AC vent louver grille
    add_box_t(bm, 0.95, 3.28, 0.85, 0.95, 0.36, 0.55, bevel=0.05, mat_idx=2)

    transform_bmesh_to_rv_world(bm)
    finalize_bmesh_object(
        "VIS_CamperRV_Body",
        bm,
        [
            pal["rv_body"],
            pal["rv_roof"],
            pal["rv_stripe"],
            pal["rv_cream"],
            pal["rv_chrome"],
            pal["rv_glass"],
            pal["rv_rubber"],
            pal["rv_headlight"],
            pal["rv_taillight"],
            pal["west_iron"],
        ],
        smooth=False,
        uv_scale=0.5,
    )

    # ------------------------------------------------------------------
    # 2. Skateable Roof Deck (COL_RV_Roof) + Invisible Solid Lower Hull (COL_ONLY_RV_Hull)
    #    Clean visible flat skateable roof at Y = 3.12m, zero Z-fighting with cabin walls!
    # ------------------------------------------------------------------
    bm_col = bmesh.new()
    # Flat top roof deck slab: X in [-2.52, +3.70], Y in [3.02, 3.12], Z in [-1.26, +1.26]
    add_box_t(bm_col, 0.59, 3.07, 0.0, 6.22, 0.10, 2.52, bevel=0.03, mat_idx=0)
    transform_bmesh_to_rv_world(bm_col)
    finalize_bmesh_object("COL_RV_Roof", bm_col, [pal["rv_roof"]], smooth=False, uv_scale=0.35)

    bm_hull = bmesh.new()
    add_box_t(bm_hull, 0.45, 1.50, 0.0, 6.15, 2.96, 2.38, mat_idx=0)
    transform_bmesh_to_rv_world(bm_hull)
    finalize_bmesh_object("COL_ONLY_RV_Hull", bm_hull, [pal["collider_only"]], smooth=False, uv_scale=0.35)

    # ------------------------------------------------------------------
    # 3. Weathered Wood & Steel Construction Bank Ramp (COL_RV_BankRamp)
    #    Leans seamlessly from ground Y=0 (local X=-8.6) up over front hood onto roof Y=3.10 (local X=-2.35)!
    # ------------------------------------------------------------------
    bm_ramp = bmesh.new()
    # Build smooth wedge ramp profile in local (X, Y) extruded along Z in [-1.32, +1.32]
    # Add slight curved transition kick at bottom so skating onto it from Y=0 is buttery smooth!
    ramp_pts_xy = [
        (-8.80, 0.00),
        (-7.90, 0.22),
        (-6.80, 0.65),
        (-5.40, 1.35),
        (-3.90, 2.22),
        (-2.35, 3.10),
        (-2.35, 2.86),
        (-4.05, 1.92),
        (-7.95, 0.00),
    ]
    z_a, z_b = -1.32, 1.32
    ring_a = [bm_ramp.verts.new(t2b(px, py, z_a)) for (px, py) in ramp_pts_xy]
    ring_b = [bm_ramp.verts.new(t2b(px, py, z_b)) for (px, py) in ramp_pts_xy]
    n_p = len(ramp_pts_xy)
    for i in range(n_p):
        j = (i + 1) % n_p
        f = bm_ramp.faces.new((ring_a[i], ring_a[j], ring_b[j], ring_b[i]))
        f.material_index = 0 if i < 5 else 1
    bm_ramp.faces.new(ring_a).material_index = 1
    bm_ramp.faces.new(list(reversed(ring_b))).material_index = 1

    # Steel scaffolding support legs & cross-braces holding up the ramp!
    for sx_leg, h_leg in [(-6.2, 0.82), (-4.6, 1.65), (-3.6, 2.20)]:
        for sz_leg in (-1.18, 1.18):
            add_box_t(bm_ramp, sx_leg, h_leg * 0.5, sz_leg, 0.14, h_leg, 0.14, mat_idx=1)
        add_box_t(bm_ramp, sx_leg, h_leg * 0.45, 0.0, 0.10, 0.10, 2.36, mat_idx=1)
    # Yellow/black hazard threshold plate at bottom lip & metal side rails
    add_box_t(bm_ramp, -8.55, 0.04, 0.0, 0.55, 0.06, 2.66, rot_z=0.22, mat_idx=2)

    transform_bmesh_to_rv_world(bm_ramp)
    finalize_bmesh_object(
        "COL_RV_BankRamp",
        bm_ramp,
        [pal["wood_ramp"], pal["west_iron"], pal["hazard"]],
        smooth=False,
        uv_scale=0.35,
    )

    # ------------------------------------------------------------------
    # 4. Dramatic Jagged Violet Energy Portal Slicing Rear Doors (FX_VioletRift_RV)
    #    Trailer 00:41 Homage: glowing purple dimensional fracture cutting vertically across RV rear!
    # ------------------------------------------------------------------
    bm_rift = bmesh.new()
    uv_l = bm_rift.loops.layers.uv.verify()

    # Build a dramatic jagged glowing vertical fracture ring/curtain wrapping X_local ~ +3.45
    # Two intersecting jagged planes so it reads vividly from EVERY camera angle!
    for plane_idx, (x_off, rot_a, h_top, z_span) in enumerate([
        (3.52, 0.14, 4.35, 2.35),
        (3.38, -0.18, 4.10, 2.15),
    ]):
        n_v = 8
        row_l = []
        row_r = []
        for k in range(n_v + 1):
            tv = k / n_v
            py = 0.05 + h_top * tv
            # Jagged flare wider in the middle, sharper lightning zigzags
            flare = 1.0 + 0.35 * math.sin(tv * math.pi)
            jag_l = 0.28 * math.sin(k * 2.4 + plane_idx)
            jag_r = 0.28 * math.cos(k * 2.1 - plane_idx)
            x_tilt = x_off + (py - 2.0) * math.sin(rot_a)
            zl = -z_span * flare + jag_l
            zr = z_span * flare + jag_r
            row_l.append((bm_rift.verts.new(t2b(x_tilt, py, zl)), tv))
            row_r.append((bm_rift.verts.new(t2b(x_tilt, py, zr)), tv))
        for k in range(n_v):
            v00, tv0 = row_l[k]
            v10, _ = row_r[k]
            v11, tv1 = row_r[k + 1]
            v01, _ = row_l[k + 1]
            f = bm_rift.faces.new((v00, v10, v11, v01))
            f.material_index = 0
            f.loops[0][uv_l].uv = (0.0, tv0)
            f.loops[1][uv_l].uv = (1.0, tv0)
            f.loops[2][uv_l].uv = (1.0, tv1)
            f.loops[3][uv_l].uv = (0.0, tv1)

    transform_bmesh_to_rv_world(bm_rift)
    finalize_bmesh_object(
        "FX_VioletRift_RV", bm_rift, [pal["violet_glow"]], smooth=False, preserve_uvs=True, skip_recalc=True
    )

    # 4 hovering severed rear-door / frame debris fragments around the RV rift!
    shard_local = [
        (4.25, 3.55, -1.15, 0.72, 0.42, 0.55, (0.4, 0.6, -0.3), pal["rv_body"]),
        (4.55, 2.25, 1.35, 0.62, 0.55, 0.42, (-0.3, 1.1, 0.5), pal["rv_cream"]),
        (3.95, 4.05, 0.45, 0.58, 0.28, 0.62, (0.5, -0.8, 0.2), pal["rv_chrome"]),
        (4.75, 1.15, -1.40, 0.55, 0.35, 0.48, (-0.4, 0.3, 0.6), pal["rv_stripe"]),
    ]
    for idx, (lx, ly, lz, sx, sy, sz, rot, mat) in enumerate(shard_local):
        wx, wy, wz = rv_local_to_world(lx, ly, lz)
        add_floating_shard(f"FX_FloatingShard_RV_{idx:02d}", wx, wy, wz, sx, sy, sz, rot, mat, seed=400 + idx)


def main():
    clear_scene()
    pal = get_palette()
    build_camper_rv(pal)
    export_glb("camper_rv.glb")


if __name__ == "__main__":
    main()
