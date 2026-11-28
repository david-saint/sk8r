"""
Generate /home/saint/playground/sk8r/public/assets/center/ground_plaza.glb

Unified Colliding-Realities Ground Deck & Sunken Incursion Bowl:
- Covers X in [-120, 120], Z in [-120, 120] at Y = 0 (COL_Ground_West, COL_Ground_East)
  with a jagged organic dimensional seam along X ~ 0.
- Clean exact circular cutout around Sunken Incursion Bowl centered at (0, 0, 16),
  radius 12.0m, floor Y = -2.8m (zero Z-fighting, zero blocking floor).
- Smooth curved 360-deg COL_IncursionBowl, bevelled metallic coping ring,
  central curved COL_BowlVolcano with FX_WarpPad_Bowl at (0, -2.4, 16),
  and glowing FX_GoldenCrack_* / FX_VioletRift_* seams & bowl fissures.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_utils import (
    t2b,
    clear_scene,
    get_palette,
    finalize_bmesh_object,
    add_box_t,
    add_warp_pad,
    export_glb,
)


BOWL_CX = 0.0
BOWL_CZ = 16.0
BOWL_R = 12.0
BOWL_FLOOR_Y = -2.8
COLLAR_HALF = 18.0  # Square bounding collar: X in [-18, 18], Z in [-2, 34]
WORLD_HALF = 120.0


def seam_x(z):
    """Deterministic jagged organic incursion seam offset along X ~ 0."""
    # Keep seam cleanly at X=0 across the bowl collar Z in [-2, 34] so collar joins seamlessly
    if -2.5 <= z <= 34.5:
        return 0.0
    # Smoothly ramp amplitude away from collar edges
    if z < -2.5:
        d = min(1.0, (-2.5 - z) / 8.0)
    else:
        d = min(1.0, (z - 34.5) / 8.0)
    # Multi-frequency angular/jagged wave
    v = (
        1.85 * math.sin(z * 0.095 + 0.4)
        + 1.15 * math.sin(z * 0.27 - 0.8)
        + 0.65 * math.cos(z * 0.53 + 1.1)
    )
    return v * d


def ray_to_square(cos_a, sin_a, half_size):
    """Intersect unit ray (cos_a, sin_a) from origin with square [-half_size, half_size]^2."""
    ax = abs(cos_a)
    az = abs(sin_a)
    t = half_size / max(ax, az, 1e-8)
    return cos_a * t, sin_a * t


def ensure_upward_faces(bm):
    """Force all ground/bowl faces to have upward (+Z in Blender / +Y in Three.js) normal."""
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0.0:
            f.normal_flip()
    bm.normal_update()


def build_ground_decks(pal):
    """Build watertight COL_Ground_West and COL_Ground_East with exact bowl cutout."""
    bm_w = bmesh.new()
    bm_e = bmesh.new()

    # ------------------------------------------------------------------
    # 1. Square-to-Circle Collar around Bowl: X in [-18, 18], Z in [-2, 34]
    #    Use 64 angular segments so indices 0, 16, 32, 48 hit exact cardinal axes:
    #      0 -> +X (East), 16 -> +Z (South), 32 -> -X (West), 48 -> -Z (North)
    # ------------------------------------------------------------------
    n_seg = 64
    # Store outer square boundary vertices along each side for exact stitching
    # Angle a = 2*pi*i / 64, dx = cos(a), dz = sin(a)
    # East half: i in [48..64) and [0..16]  (cos >= 0)
    # West half: i in [16..48]              (cos <= 0)
    def build_collar_half(bm, idx_list, mat_idx):
        ring_in = []
        ring_mid = []
        ring_out = []
        for idx in idx_list:
            a = (2.0 * math.pi * (idx % n_seg)) / n_seg
            ca, sa = math.cos(a), math.sin(a)
            # Snap exact zeros for seam poles (idx 16 and 48)
            if idx % n_seg in (16, 48):
                ca = 0.0
                sa = 1.0 if (idx % n_seg == 16) else -1.0
            ix = BOWL_CX + ca * BOWL_R
            iz = BOWL_CZ + sa * BOWL_R
            ox, oz = ray_to_square(ca, sa, COLLAR_HALF)
            ox += BOWL_CX
            oz += BOWL_CZ
            mx = 0.5 * (ix + ox)
            mz = 0.5 * (iz + oz)
            ring_in.append(bm.verts.new(t2b(ix, 0.0, iz)))
            ring_mid.append(bm.verts.new(t2b(mx, 0.0, mz)))
            ring_out.append(bm.verts.new(t2b(ox, 0.0, oz)))

        for k in range(len(idx_list) - 1):
            f1 = bm.faces.new((ring_in[k], ring_mid[k], ring_mid[k + 1], ring_in[k + 1]))
            f2 = bm.faces.new((ring_mid[k], ring_out[k], ring_out[k + 1], ring_mid[k + 1]))
            f1.material_index = mat_idx
            f2.material_index = mat_idx

    # West: angles from pi/2 (16) -> 3*pi/2 (48)
    build_collar_half(bm_w, list(range(16, 49)), 0)
    # East: angles from 3*pi/2 (48) -> 5*pi/2 (80)
    build_collar_half(bm_e, list(range(48, 81)), 0)

    # ------------------------------------------------------------------
    # 2. Outer Ground Bands (North: Z in [-120, -2], Mid-Sides: Z in [-2, 34],
    #    South: Z in [34, 120]) stitched seamlessly to the collar square!
    # ------------------------------------------------------------------
    def add_strip_grid(bm, z_vals, x_left_fn, x_right_fn, nx_cols, mat_idx=0):
        grid = []
        for z in z_vals:
            xl = x_left_fn(z)
            xr = x_right_fn(z)
            row = []
            for ix in range(nx_cols + 1):
                t = ix / nx_cols
                x = xl + (xr - xl) * t
                row.append(bm.verts.new(t2b(x, 0.0, z)))
            grid.append(row)
        for iz in range(len(z_vals) - 1):
            for ix in range(nx_cols):
                v00 = grid[iz][ix]
                v10 = grid[iz][ix + 1]
                v11 = grid[iz + 1][ix + 1]
                v01 = grid[iz + 1][ix]
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = mat_idx

    # North Z steps: -120 to -2 in 3.5m-ish steps for crisp jagged seam
    z_north = [-120.0 + i * (118.0 / 32.0) for i in range(33)]
    z_north[-1] = -2.0
    # South Z steps: 34 to 120 in ~3.5m steps
    z_south = [34.0 + i * (86.0 / 24.0) for i in range(25)]
    z_south[0] = 34.0
    z_south[-1] = 120.0
    # Middle Z steps: -2 to 34
    z_mid = [-2.0 + i * (36.0 / 12.0) for i in range(13)]

    # West ground strips
    add_strip_grid(bm_w, z_north, lambda z: -WORLD_HALF, seam_x, 8, 0)
    add_strip_grid(bm_w, z_mid, lambda z: -WORLD_HALF, lambda z: -COLLAR_HALF, 6, 0)
    add_strip_grid(bm_w, z_south, lambda z: -WORLD_HALF, seam_x, 8, 0)

    # East ground strips
    add_strip_grid(bm_e, z_north, seam_x, lambda z: WORLD_HALF, 8, 0)
    add_strip_grid(bm_e, z_mid, lambda z: COLLAR_HALF, lambda z: WORLD_HALF, 6, 0)
    add_strip_grid(bm_e, z_south, seam_x, lambda z: WORLD_HALF, 8, 0)

    # Weld close seam/collar vertices & force upward normals
    bmesh.ops.remove_doubles(bm_w, verts=bm_w.verts, dist=0.005)
    bmesh.ops.remove_doubles(bm_e, verts=bm_e.verts, dist=0.005)
    ensure_upward_faces(bm_w)
    ensure_upward_faces(bm_e)

    # UV scale: 1 tile = ~6m for bold readable stylized flagstones & travertine slabs
    uv_layer_w = bm_w.loops.layers.uv.verify()
    for f in bm_w.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer_w].uv = (co.x * 0.16, co.y * 0.16)

    uv_layer_e = bm_e.loops.layers.uv.verify()
    for f in bm_e.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer_e].uv = (co.x * 0.125, co.y * 0.125)

    obj_w = finalize_bmesh_object(
        "COL_Ground_West", bm_w, [pal["west_flagstone"]], smooth=False, preserve_uvs=True, skip_recalc=True, force_up=True
    )
    obj_e = finalize_bmesh_object(
        "COL_Ground_East", bm_e, [pal["east_travertine"]], smooth=False, preserve_uvs=True, skip_recalc=True, force_up=True
    )
    return obj_w, obj_e


def build_sunken_bowl(pal):
    """
    Build the Sunken Incursion Skate Bowl centered at (0, 0, 16), radius 12.0m,
    floor Y = -2.8m, with smooth transition walls, central curved volcano pyramid,
    bevelled metallic coping ring, and glowing bowl fissures.
    """
    bm_bowl = bmesh.new()
    n_seg = 64

    # Profile from outer rim (r=12.0, y=0.0) down smooth quarterpipe transition to floor (r=8.2, y=-2.8)
    # and flat bottom inward to volcano base (r=3.2, y=-2.8).
    # Note: bowl wall curves smoothly with elliptical arc so skating in/out is silky!
    profile = []
    n_curve = 14
    r_flat_edge = 8.0
    trans_dx = BOWL_R - r_flat_edge  # 4.0m horizontal run
    trans_dy = -BOWL_FLOOR_Y         # 2.8m vertical depth

    for k in range(n_curve + 1):
        # t goes 0 (rim) -> 1 (floor bottom)
        # Angle theta goes 0 -> pi/2: r = r_flat + dx*cos(theta), y = -dy*sin(theta)
        # Wait: at theta=0, tangent is vertical (-y); let's start at theta=0.12 rad (~83 deg lip, super skateable!)
        theta = 0.12 + (math.pi * 0.5 - 0.12) * (k / n_curve)
        # Normalize so k=0 gives exact (r=BOWL_R, y=0.0) and k=n_curve gives exact (r=r_flat_edge, y=BOWL_FLOOR_Y)
        c0, s0 = math.cos(0.12), math.sin(0.12)
        u_r = math.cos(theta) / c0
        u_y = (math.sin(theta) - s0) / (1.0 - s0)
        r = r_flat_edge + trans_dx * u_r
        y = -trans_dy * u_y
        profile.append((r, y))

    # Flat bowl bottom rings down to volcano skirt r = 3.2m
    profile.append((5.6, BOWL_FLOOR_Y))
    profile.append((3.2, BOWL_FLOOR_Y))

    rings = []
    for (r, y) in profile:
        ring = []
        for i in range(n_seg):
            a = (2.0 * math.pi * i) / n_seg
            vx = BOWL_CX + math.cos(a) * r
            vz = BOWL_CZ + math.sin(a) * r
            ring.append(bm_bowl.verts.new(t2b(vx, y, vz)))
        rings.append(ring)

    # Connect rings into smooth quad strips, dual-material West vs East
    for p_idx in range(len(profile) - 1):
        r0 = rings[p_idx]
        r1 = rings[p_idx + 1]
        for i in range(n_seg):
            j = (i + 1) % n_seg
            f = bm_bowl.faces.new((r0[i], r0[j], r1[j], r1[i]))
            # Determine side by midpoint X
            mid_x = 0.25 * (r0[i].co.x + r0[j].co.x + r1[j].co.x + r1[i].co.x)
            f.material_index = 0 if mid_x < 0.0 else 1

    # Ensure normals point UP/INWARD into the bowl
    bm_bowl.normal_update()
    for f in bm_bowl.faces:
        c = f.calc_center_median()
        # Vector from face center toward bowl axis above rim (BOWL_CX, -BOWL_CZ, +2.0)
        to_in = t2b(BOWL_CX, 2.0, BOWL_CZ) - c
        if f.normal.dot(to_in) < 0.0:
            f.normal_flip()
    bm_bowl.normal_update()

    # Smooth cylindrical UVs
    uv_layer = bm_bowl.loops.layers.uv.verify()
    for f in bm_bowl.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer].uv = (co.x * 0.22, co.y * 0.22)

    obj_bowl = finalize_bmesh_object(
        "COL_IncursionBowl",
        bm_bowl,
        [pal["bowl_concrete"], pal["east_travertine"]],
        smooth=True,
        preserve_uvs=True,
        skip_recalc=True,
        force_up=True,
    )

    # ------------------------------------------------------------------
    # Central Curved Volcano Pyramid (COL_BowlVolcano) at (0, -2.8..-2.4, 16)
    # Flared smooth transition from r=3.4m (Y=-2.8) up to flat plateau r=1.8m (Y=-2.42)
    # ------------------------------------------------------------------
    bm_vol = bmesh.new()
    v_seg = 40
    vol_profile = [
        (3.40, BOWL_FLOOR_Y - 0.02),
        (3.15, BOWL_FLOOR_Y + 0.03),
        (2.80, BOWL_FLOOR_Y + 0.11),
        (2.42, BOWL_FLOOR_Y + 0.22),
        (2.08, BOWL_FLOOR_Y + 0.33),
        (1.82, BOWL_FLOOR_Y + 0.39),
        (1.60, BOWL_FLOOR_Y + 0.40),
    ]
    v_rings = []
    for (r, y) in vol_profile:
        ring = []
        for i in range(v_seg):
            a = (2.0 * math.pi * i) / v_seg
            ring.append(bm_vol.verts.new(t2b(BOWL_CX + math.cos(a) * r, y, BOWL_CZ + math.sin(a) * r)))
        v_rings.append(ring)

    for p_idx in range(len(vol_profile) - 1):
        for i in range(v_seg):
            j = (i + 1) % v_seg
            f = bm_vol.faces.new((v_rings[p_idx][i], v_rings[p_idx + 1][i], v_rings[p_idx + 1][j], v_rings[p_idx][j]))
            mid_x = 0.25 * (v_rings[p_idx][i].co.x + v_rings[p_idx][j].co.x + v_rings[p_idx + 1][i].co.x + v_rings[p_idx + 1][j].co.x)
            f.material_index = 0 if mid_x < 0.0 else 1

    # Cap top plateau
    top_center = bm_vol.verts.new(t2b(BOWL_CX, BOWL_FLOOR_Y + 0.40, BOWL_CZ))
    for i in range(v_seg):
        j = (i + 1) % v_seg
        f = bm_vol.faces.new((top_center, v_rings[-1][j], v_rings[-1][i]))
        f.material_index = 2

    ensure_upward_faces(bm_vol)
    obj_vol = finalize_bmesh_object(
        "COL_BowlVolcano",
        bm_vol,
        [pal["west_teal_stone"], pal["east_champagne"], pal["west_dark_slate"]],
        smooth=True,
        uv_scale=0.35,
        skip_recalc=True,
        force_up=True,
    )

    # Warp Pad right at peak of volcano: (0, -2.40, 16)
    add_warp_pad("Bowl", BOWL_CX, BOWL_FLOOR_Y + 0.40, BOWL_CZ, radius=1.45, pal=pal)

    # ------------------------------------------------------------------
    # Crisp Bevelled Metallic Coping Ring around Bowl Lip (VIS_BowlCoping)
    # ------------------------------------------------------------------
    bm_cop = bmesh.new()
    cop_major = BOWL_R + 0.04
    cop_minor = 0.09
    n_maj = 64
    n_min = 10
    c_rings = []
    for i in range(n_maj):
        a = (2.0 * math.pi * i) / n_maj
        ca, sa = math.cos(a), math.sin(a)
        cx = BOWL_CX + ca * cop_major
        cz = BOWL_CZ + sa * cop_major
        cy = 0.02
        ring = []
        for k in range(n_min):
            b = (2.0 * math.pi * k) / n_min
            rr = cop_minor * math.cos(b)
            ry = cop_minor * math.sin(b)
            ring.append(bm_cop.verts.new(t2b(cx + ca * rr, cy + ry, cz + sa * rr)))
        c_rings.append(ring)

    for i in range(n_maj):
        j = (i + 1) % n_maj
        mid_x = 0.5 * (math.cos(2.0 * math.pi * i / n_maj) + math.cos(2.0 * math.pi * j / n_maj))
        m_idx = 0 if mid_x < 0.0 else 1
        for k in range(n_min):
            kn = (k + 1) % n_min
            f = bm_cop.faces.new((c_rings[i][k], c_rings[j][k], c_rings[j][kn], c_rings[i][kn]))
            f.material_index = m_idx

    obj_cop = finalize_bmesh_object(
        "VIS_BowlCoping", bm_cop, [pal["coping_steel"], pal["east_gold"]], smooth=True, uv_scale=1.0
    )

    # ------------------------------------------------------------------
    # Glowing Energy Fissures inlaid in the Bowl Concrete
    # ------------------------------------------------------------------
    bm_bg = bmesh.new()  # FX_GoldenCrack_Bowl
    bm_bv = bmesh.new()  # FX_VioletRift_Bowl

    def add_bowl_radial_crack(bm, angle_rad, width=0.22):
        uv_layer = bm.loops.layers.uv.verify()
        prev_l = prev_r = None
        perp_x = -math.sin(angle_rad)
        perp_z = math.cos(angle_rad)
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        steps = len(profile)
        for idx, (r, y) in enumerate(profile):
            jitter = 0.32 * math.sin(idx * 1.35 + angle_rad * 3.0)
            cx = BOWL_CX + ca * r + perp_x * jitter
            cz = BOWL_CZ + sa * r + perp_z * jitter
            # Slight offset inward/upward above bowl concrete to avoid Z-fighting
            ny = y + 0.04
            nr = r - 0.04 if idx < n_curve else r
            cx = BOWL_CX + ca * nr + perp_x * jitter
            cz = BOWL_CZ + sa * nr + perp_z * jitter
            w_cur = width * (0.45 + 0.55 * (1.0 - idx / steps))
            vl = bm.verts.new(t2b(cx - perp_x * w_cur, ny, cz - perp_z * w_cur))
            vr = bm.verts.new(t2b(cx + perp_x * w_cur, ny, cz + perp_z * w_cur))
            if prev_l is not None:
                f = bm.faces.new((prev_l, prev_r, vr, vl))
                f.material_index = 0
                v0 = (idx - 1) / steps
                v1 = idx / steps
                f.loops[0][uv_layer].uv = (0.0, v0)
                f.loops[1][uv_layer].uv = (1.0, v0)
                f.loops[2][uv_layer].uv = (1.0, v1)
                f.loops[3][uv_layer].uv = (0.0, v1)
            prev_l, prev_r = vl, vr

    # Golden cracks radiating on East & North/South seam inside bowl
    for ang_deg in (-90, 90, -35, 20, 62):
        add_bowl_radial_crack(bm_bg, math.radians(ang_deg), width=0.24)
    # Violet rifts radiating on West inside bowl
    for ang_deg in (180, 138, -142, -108, 108):
        add_bowl_radial_crack(bm_bv, math.radians(ang_deg), width=0.24)

    ensure_upward_faces(bm_bg)
    ensure_upward_faces(bm_bv)
    finalize_bmesh_object("FX_GoldenCrack_Bowl", bm_bg, [pal["gold_glow"]], smooth=False, preserve_uvs=True, skip_recalc=True, force_up=True)
    finalize_bmesh_object("FX_VioletRift_Bowl", bm_bv, [pal["violet_glow"]], smooth=False, preserve_uvs=True, skip_recalc=True, force_up=True)

    return obj_bowl, obj_vol, obj_cop


def build_seam_fx_and_plaza_inlays(pal):
    """
    Build the dramatic jagged golden-and-violet dimensional crack strips along X ~ 0,
    plus West stone courtyard trim bands & East gold/cyan illuminated seam conduits.
    """
    bm_gold = bmesh.new()
    bm_violet = bmesh.new()

    def build_ribbon(bm, pts_xz, half_w_fn, y_height):
        uv_layer = bm.loops.layers.uv.verify()
        prev_l = prev_r = None
        n = len(pts_xz)
        for i, (px, pz) in enumerate(pts_xz):
            if i == 0:
                tx, tz = pts_xz[1][0] - px, pts_xz[1][1] - pz
            elif i == n - 1:
                tx, tz = px - pts_xz[i - 1][0], pz - pts_xz[i - 1][1]
            else:
                tx, tz = pts_xz[i + 1][0] - pts_xz[i - 1][0], pts_xz[i + 1][1] - pts_xz[i - 1][1]
            ln = math.hypot(tx, tz) or 1.0
            nx, nz = -tz / ln, tx / ln
            hw = half_w_fn(i, n)
            vl = bm.verts.new(t2b(px - nx * hw, y_height, pz - nz * hw))
            vr = bm.verts.new(t2b(px + nx * hw, y_height, pz + nz * hw))
            if prev_l is not None:
                f = bm.faces.new((prev_l, prev_r, vr, vl))
                f.material_index = 0
                v0 = (i - 1) / max(n - 1, 1)
                v1 = i / max(n - 1, 1)
                f.loops[0][uv_layer].uv = (0.0, v0)
                f.loops[1][uv_layer].uv = (1.0, v0)
                f.loops[2][uv_layer].uv = (1.0, v1)
                f.loops[3][uv_layer].uv = (0.0, v1)
            prev_l, prev_r = vl, vr

    # North seam segment: Z from -115 to 3.8 (stops cleanly at bowl rim!)
    # Note: skip under Citadel/Overlook interior (Z in [-58, -8]) so seam doesn't poke weirdly,
    # actually keeping it up to Z=-2 and behind Citadel Z in [-115, -58] looks super clean!
    for z_start, z_end, steps in [(-115.0, -56.0, 24), (2.2, 4.0, 4), (28.0, 115.0, 36)]:
        pts_g = []
        pts_v = []
        for k in range(steps + 1):
            z = z_start + (z_end - z_start) * (k / steps)
            sx = seam_x(z)
            # Golden crack rides slightly East of seam, Violet slightly West
            jag = 0.25 * math.sin(z * 1.1)
            pts_g.append((sx + 0.38 + jag, z))
            pts_v.append((sx - 0.38 - jag, z))
        build_ribbon(bm_gold, pts_g, lambda i, n: 0.32 + 0.14 * math.sin(i * 0.9), 0.032)
        build_ribbon(bm_violet, pts_v, lambda i, n: 0.32 + 0.14 * math.cos(i * 0.8), 0.036)

    # Branching fracture lightning veins radiating off the main South & North seam
    branch_specs = [
        # (z0, side, length, angle_deg, is_gold)
        (36.0, 1, 9.5, 32, True),
        (46.0, 1, 11.0, 48, True),
        (60.0, 1, 8.5, 25, True),
        (78.0, 1, 12.0, 40, True),
        (96.0, 1, 9.0, 35, True),
        (-68.0, 1, 10.5, -38, True),
        (-90.0, 1, 12.0, -28, True),
        (38.0, -1, 10.0, 145, False),
        (50.0, -1, 11.5, 132, False),
        (66.0, -1, 9.0, 152, False),
        (84.0, -1, 11.0, 138, False),
        (100.0, -1, 8.5, 148, False),
        (-72.0, -1, 11.0, -142, False),
        (-94.0, -1, 10.0, -150, False),
    ]
    for z0, side, length, ang_deg, is_gold in branch_specs:
        sx0 = seam_x(z0)
        rad = math.radians(ang_deg)
        pts = []
        n_b = 7
        for k in range(n_b + 1):
            t = k / n_b
            jag = math.sin(k * 2.1 + z0) * 0.55 * (1.0 - t)
            px = sx0 + math.cos(rad) * length * t - math.sin(rad) * jag
            pz = z0 + math.sin(rad) * length * t + math.cos(rad) * jag
            pts.append((px, pz))
        bm_target = bm_gold if is_gold else bm_violet
        build_ribbon(bm_target, pts, lambda i, n: 0.24 * (1.0 - 0.85 * (i / max(n - 1, 1))), 0.034)

    ensure_upward_faces(bm_gold)
    ensure_upward_faces(bm_violet)
    finalize_bmesh_object("FX_GoldenCrack_Seam", bm_gold, [pal["gold_glow"]], smooth=False, preserve_uvs=True, skip_recalc=True, force_up=True)
    finalize_bmesh_object("FX_VioletRift_Seam", bm_violet, [pal["violet_glow"]], smooth=False, preserve_uvs=True, skip_recalc=True, force_up=True)

    # ------------------------------------------------------------------
    # West Courtyard Stone Trim Bands & Cobble Borders (VIS_PlazaWestTrim)
    # ------------------------------------------------------------------
    bm_wt = bmesh.new()
    # Raised stone pathway curbs leading from center plaza toward West X-Manor & South street
    # Path 1: West avenue Z = 16 (X from -18 to -55), flanked by twin stone border strips
    add_box_t(bm_wt, -36.0, 0.015, 22.0, 36.0, 0.03, 0.75, mat_idx=0)
    add_box_t(bm_wt, -36.0, 0.015, 10.0, 36.0, 0.03, 0.75, mat_idx=0)
    # Cross avenue stone borders along X = -24 (Z from 32 to 112)
    add_box_t(bm_wt, -24.0, 0.015, 72.0, 0.85, 0.03, 76.0, mat_idx=0)
    add_box_t(bm_wt, -68.0, 0.015, 72.0, 0.85, 0.03, 76.0, mat_idx=0)
    # Subtle gothic stone medallion ring around spawn West half (radius 6m)
    n_arc = 20
    for i in range(n_arc):
        a0 = math.pi * 0.5 + math.pi * (i / n_arc)
        a1 = math.pi * 0.5 + math.pi * ((i + 1) / n_arc)
        am = 0.5 * (a0 + a1)
        r_m = 6.2
        seg_len = r_m * (a1 - a0) * 1.05
        add_box_t(
            bm_wt,
            math.cos(am) * r_m,
            0.014,
            42.0 + math.sin(am) * r_m,
            seg_len,
            0.028,
            0.65,
            rot_y=-am - math.pi * 0.5,
            mat_idx=0,
        )
    finalize_bmesh_object("VIS_PlazaWestTrim", bm_wt, [pal["west_stone_border"]], smooth=False, uv_scale=0.3)

    # ------------------------------------------------------------------
    # East Luminous Gold Trim Strips & Cyan Illuminated Seam Conduits (VIS_PlazaEastInlays)
    # Homage to Trailer 00:41 sweeping cyan floor lines!
    # ------------------------------------------------------------------
    bm_et = bmesh.new()
    # Concentric sweeping cyan & gold inlaid arcs fanning out from the Sunken Bowl into East Utopia
    for r_arc, mat_idx, width, y_h in [
        (13.6, 0, 0.28, 0.016),   # Brushed gold outer rim around East side of bowl
        (15.2, 1, 0.16, 0.022),   # Bright cyan glowing conduit arc around East side of bowl
        (17.8, 0, 0.22, 0.016),   # Outer gold geometric frame arc
    ]:
        n_a = 28
        for i in range(n_a):
            a0 = -math.pi * 0.48 + math.pi * 0.96 * (i / n_a)
            a1 = -math.pi * 0.48 + math.pi * 0.96 * ((i + 1) / n_a)
            am = 0.5 * (a0 + a1)
            seg_len = r_arc * (a1 - a0) * 1.04
            add_box_t(
                bm_et,
                BOWL_CX + math.cos(am) * r_arc,
                y_h,
                BOWL_CZ + math.sin(am) * r_arc,
                seg_len,
                0.024,
                width,
                rot_y=-am - math.pi * 0.5,
                mat_idx=mat_idx,
            )

    # East Spawn half glowing gold + cyan semi-circle medallion at (0, 0, 42)
    for r_m, mat_idx, w_m in [(6.2, 0, 0.50), (5.5, 1, 0.15)]:
        n_a = 18
        for i in range(n_a):
            a0 = -math.pi * 0.5 + math.pi * (i / n_a)
            a1 = -math.pi * 0.5 + math.pi * ((i + 1) / n_a)
            am = 0.5 * (a0 + a1)
            seg_len = r_m * (a1 - a0) * 1.05
            add_box_t(
                bm_et,
                math.cos(am) * r_m,
                0.018,
                42.0 + math.sin(am) * r_m,
                seg_len,
                0.026,
                w_m,
                rot_y=-am - math.pi * 0.5,
                mat_idx=mat_idx,
            )

    # Sweeping geometric East promenade cyan conduit & brushed gold inlays
    conduit_lines = [
        # (cx, cz, sx, sz, mat_idx)  0=gold, 1=cyan
        (24.0, 72.0, 0.30, 74.0, 0),
        (25.2, 72.0, 0.14, 74.0, 1),
        (52.0, 72.0, 0.30, 74.0, 0),
        (50.8, 72.0, 0.14, 74.0, 1),
        (38.0, 50.0, 44.0, 0.28, 0),
        (38.0, 51.0, 44.0, 0.14, 1),
        (38.0, 4.0, 38.0, 0.28, 0),
        (38.0, 5.0, 38.0, 0.14, 1),
        (16.0, 42.0, 20.0, 0.16, 1),
        (24.0, -40.0, 0.25, 62.0, 0),
        (25.0, -40.0, 0.14, 62.0, 1),
    ]
    for cx, cz, sx, sz, m_idx in conduit_lines:
        add_box_t(bm_et, cx, 0.018 if m_idx == 0 else 0.024, cz, sx, 0.024, sz, mat_idx=m_idx)

    finalize_bmesh_object(
        "VIS_PlazaEastInlays",
        bm_et,
        [pal["east_gold"], pal["cyan_glow"]],
        smooth=False,
        uv_scale=0.35,
    )


def main():
    clear_scene()
    pal = get_palette()
    build_ground_decks(pal)
    build_sunken_bowl(pal)
    build_seam_fx_and_plaza_inlays(pal)
    export_glb("ground_plaza.glb")


if __name__ == "__main__":
    main()
