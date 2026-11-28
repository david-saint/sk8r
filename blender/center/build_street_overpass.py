"""
Generate /home/saint/playground/sk8r/public/assets/center/street_overpass.glb

South Dual-Reality Street Skate Park (X in [-65, 65], Z in [52, 98]) & Arena Perimeter Boundary:
- West Half (X < 0, Metropolis Street):
  * COL_StreetHip_W: concrete A-frame hip pyramid with upper grind spine & steel coping
  * COL_SubwayKicker: tilted NYC/Metropolis subway-entrance concrete roof kicker with signs & iron rails
  * COL_JerseySpine: double-sided concrete jersey-barrier spine with steel coping & hazard caps
  * COL_ManualPad_W1/W2: stepped terracotta-brick manual pads with metal coping
  * VIS_WestStreetProps: yellow/black hazard bolsters, NYC street signs, gothic-metro streetlamps
  * FX_WarpPad_SW at (-35, 0, 74)
- East Half (X > 0, Utopian Transit Boulevard):
  * COL_UtopiaWave_E: sweeping smooth alabaster & gold undulating wave-quarterpipes
  * COL_GoldArchJump: sculptural arched golden launch ramp framed by twin soaring gold arches
  * COL_UtopiaBench_E*: sleek backlit cyan floating manual benches with gold coping
  * VIS_EastLightPylons: curved futuristic alabaster/gold/cyan light pylons
  * FX_WarpPad_SE at (35, 0, 74)
- Perimeter Boundary Walls at X = +-116, Z = +-116:
  * COL_ArenaBoundary (solid dual-reality gothic/utopian boundary parapet)
  * VIS_ArenaBoundaryDecor (gothic iron railings & lantern piers West; glowing cyan glass balustrades & gold obelisks East)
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
    add_extruded_profile_t,
    add_extruded_profile_zy_t,
    add_warp_pad,
    export_glb,
)


def build_west_street_park(pal):
    """Build Metropolis Street Skate Park on South-West half (X in [-65, -4], Z in [52, 98])."""
    # ------------------------------------------------------------------
    # 1. Concrete A-Frame Hip Pyramid (COL_StreetHip_W) centered at (-20, 0, 84)
    # ------------------------------------------------------------------
    bm_hip = bmesh.new()
    cx, cz = -20.0, 84.0
    bw, bd = 7.2, 5.4   # Base half-widths: 14.4m x 10.8m
    tw, td = 2.6, 1.8   # Top plateau half-widths: 5.2m x 3.6m
    h_top = 1.65

    # Build clean 4-sided truncated pyramid with smooth sloped hips
    b_pts = [
        bm_hip.verts.new(t2b(cx - bw, 0.0, cz - bd)),
        bm_hip.verts.new(t2b(cx + bw, 0.0, cz - bd)),
        bm_hip.verts.new(t2b(cx + bw, 0.0, cz + bd)),
        bm_hip.verts.new(t2b(cx - bw, 0.0, cz + bd)),
    ]
    t_pts = [
        bm_hip.verts.new(t2b(cx - tw, h_top, cz - td)),
        bm_hip.verts.new(t2b(cx + tw, h_top, cz - td)),
        bm_hip.verts.new(t2b(cx + tw, h_top, cz + td)),
        bm_hip.verts.new(t2b(cx - tw, h_top, cz + td)),
    ]
    for i in range(4):
        j = (i + 1) % 4
        f = bm_hip.faces.new((b_pts[i], b_pts[j], t_pts[j], t_pts[i]))
        f.material_index = 0
    bm_hip.faces.new(t_pts).material_index = 0
    bm_hip.faces.new(list(reversed(b_pts))).material_index = 0

    # Central brick-and-steel grind hubba box across top of pyramid
    add_box_t(bm_hip, cx, h_top + 0.30, cz - 0.85, 5.1, 0.60, 0.95, bevel=0.04, mat_idx=1)
    add_box_t(bm_hip, cx, h_top + 0.61, cz - 0.85, 5.16, 0.08, 1.02, bevel=0.02, mat_idx=2)
    # Brushed steel coping trim around hip top rim
    for sgn in (-1.0, 1.0):
        add_box_t(bm_hip, cx, h_top + 0.02, cz + sgn * td, tw * 2.04, 0.08, 0.14, mat_idx=2)
        add_box_t(bm_hip, cx + sgn * tw, h_top + 0.02, cz, 0.14, 0.08, td * 2.04, mat_idx=2)

    finalize_bmesh_object(
        "COL_StreetHip_W",
        bm_hip,
        [pal["west_concrete"], pal["west_brick"], pal["coping_steel"]],
        smooth=False,
        uv_scale=0.25,
    )

    # ------------------------------------------------------------------
    # 2. Tilted Subway-Entrance Concrete Roof Kicker (COL_SubwayKicker) at (-52, 0, 84)
    #    Rises smoothly from Z=78.5 (Y=0.0) up to launch lip Z=88.5 (Y=2.85m), width 8.4m
    # ------------------------------------------------------------------
    bm_sub = bmesh.new()
    sx_c = -52.0
    sub_zy = [
        (78.2, 0.00),
        (80.5, 0.48),
        (83.2, 1.18),
        (86.0, 2.02),
        (88.5, 2.85),
        (88.5, 0.00),
    ]
    add_extruded_profile_zy_t(bm_sub, sub_zy, sx_c - 4.2, sx_c + 4.2, mat_idx=0)
    # Heavy side masonry cheek walls framing the subway entrance roof
    for sgn in (-4.28, 4.28):
        cheek_zy = [(78.4, 0.0), (88.6, 3.05), (88.6, 0.0)]
        add_extruded_profile_zy_t(bm_sub, cheek_zy, sx_c + sgn - 0.25, sx_c + sgn + 0.25, mat_idx=1)
    # Steel launch coping along top lip at Z=88.5, Y=2.85
    add_cylinder_t(bm_sub, sx_c, 2.86, 88.5, 0.075, 0.075, 8.6, segs=10, rot_z=math.pi * 0.5, mat_idx=2)
    # Recessed dark subway stairwell archway opening on back face (Z=88.6)
    add_box_t(bm_sub, sx_c, 1.25, 88.55, 6.2, 2.35, 0.45, mat_idx=3)
    # Iconic green NYC subway entrance sign header beam + glowing subway globe lamps!
    for sgn in (-3.6, 3.6):
        add_cylinder_t(bm_sub, sx_c + sgn, 3.65, 88.3, 0.11, 0.11, 1.65, segs=10, mat_idx=4)
        add_cylinder_t(bm_sub, sx_c + sgn, 4.65, 88.3, 0.34, 0.34, 0.58, segs=12, mat_idx=6)
    add_box_t(bm_sub, sx_c, 4.20, 88.3, 7.6, 0.68, 0.24, bevel=0.04, mat_idx=5)
    add_box_t(bm_sub, sx_c, 4.20, 88.44, 6.8, 0.14, 0.04, mat_idx=2)

    finalize_bmesh_object(
        "COL_SubwayKicker",
        bm_sub,
        [
            pal["west_concrete"],
            pal["west_teal_stone"],
            pal["coping_steel"],
            pal["west_dark_slate"],
            pal["west_iron"],
            pal["street_green"],
            pal["warm_window"],
        ],
        smooth=False,
        uv_scale=0.25,
    )

    # ------------------------------------------------------------------
    # 3. Concrete Jersey-Barrier Spine (COL_JerseySpine) aligned DIRECTLY beneath
    #    @engine's south_jersey_barrier rail: (-48, 1.2, 68) -> (-33, 1.2, 68) -> (-18, 1.2, 64)!
    # ------------------------------------------------------------------
    bm_jb = bmesh.new()
    # Smoothly sweep double-sided jersey barrier cross-section (top Y = 1.14m) along exact spline!
    jb_pts = [
        (-48.0, 68.0),
        (-40.5, 68.2),
        (-33.0, 68.0),
        (-25.5, 66.4),
        (-18.0, 64.0),
    ]
    # Profile offsets: (side_offset, y_height)
    jb_prof = [
        (-1.20, 0.00),
        (-0.82, 0.24),
        (-0.40, 0.62),
        (-0.18, 1.14),
        (0.18, 1.14),
        (0.40, 0.62),
        (0.82, 0.24),
        (1.20, 0.00),
    ]
    jb_rings = []
    for i, (px, pz) in enumerate(jb_pts):
        if i == 0:
            tx, tz = jb_pts[1][0] - px, jb_pts[1][1] - pz
        elif i == len(jb_pts) - 1:
            tx, tz = px - jb_pts[i - 1][0], pz - jb_pts[i - 1][1]
        else:
            tx, tz = jb_pts[i + 1][0] - jb_pts[i - 1][0], jb_pts[i + 1][1] - jb_pts[i - 1][1]
        ln = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / ln, tx / ln
        ring = [bm_jb.verts.new(t2b(px + nx * so, py, pz + nz * so)) for (so, py) in jb_prof]
        jb_rings.append(ring)

    n_jp = len(jb_prof)
    for i in range(len(jb_rings) - 1):
        for k in range(n_jp):
            kn = (k + 1) % n_jp
            f = bm_jb.faces.new((jb_rings[i][k], jb_rings[i + 1][k], jb_rings[i + 1][kn], jb_rings[i][kn]))
            f.material_index = 1 if k == 3 else 0
    bm_jb.faces.new(list(reversed(jb_rings[0]))).material_index = 2
    bm_jb.faces.new(jb_rings[-1]).material_index = 2

    # Hazard-striped concrete anchor end blocks at both ends of jersey barrier spine
    add_box_t(bm_jb, -48.35, 0.56, 68.0, 0.72, 1.12, 1.25, bevel=0.05, mat_idx=2)
    add_box_t(bm_jb, -17.65, 0.56, 63.88, 0.72, 1.12, 1.25, rot_y=0.28, bevel=0.05, mat_idx=2)

    finalize_bmesh_object(
        "COL_JerseySpine",
        bm_jb,
        [pal["west_concrete"], pal["coping_steel"], pal["hazard"]],
        smooth=False,
        uv_scale=0.32,
    )

    # ------------------------------------------------------------------
    # 4. Brick Manual Pads with Metal Coping (COL_ManualPad_W)
    # ------------------------------------------------------------------
    bm_mp = bmesh.new()
    # Pad 1: Dual-tier stepped manual pad at (-36, 0, 91)
    add_box_t(bm_mp, -36.0, 0.34, 91.0, 10.5, 0.68, 3.6, bevel=0.04, mat_idx=0)
    add_box_t(bm_mp, -36.0, 0.68, 91.0, 10.58, 0.06, 3.68, mat_idx=2)
    add_box_t(bm_mp, -38.2, 0.94, 91.0, 5.2, 0.52, 2.4, bevel=0.04, mat_idx=1)
    add_box_t(bm_mp, -38.2, 1.21, 91.0, 5.28, 0.06, 2.48, mat_idx=2)
    # Pad 2: Angled brick tech pad at (-36, 0, 58)
    add_box_t(bm_mp, -36.0, 0.42, 58.0, 9.6, 0.84, 3.0, rot_y=-0.12, bevel=0.04, mat_idx=0)
    add_box_t(bm_mp, -36.0, 0.85, 58.0, 9.68, 0.06, 3.08, rot_y=-0.12, mat_idx=2)

    finalize_bmesh_object(
        "COL_ManualPad_W",
        bm_mp,
        [pal["west_brick"], pal["west_concrete"], pal["coping_steel"]],
        smooth=False,
        uv_scale=0.30,
    )

    # ------------------------------------------------------------------
    # 5. Urban Props: Hazard Bolsters, NYC Street Signs & Gothic Streetlamps (VIS_WestStreetProps)
    # ------------------------------------------------------------------
    bm_wp = bmesh.new()
    # Yellow/black hazard concrete bolsters framing West street plaza
    for bx, bz, yaw in [(-10, 54, 0.0), (-54, 58, 0.25), (-61, 74, 1.57), (-28, 95, 0.0)]:
        add_box_t(bm_wp, bx, 0.42, bz, 3.2, 0.84, 0.72, rot_y=yaw, bevel=0.06, mat_idx=0)
        add_box_t(bm_wp, bx, 0.88, bz, 3.0, 0.10, 0.62, rot_y=yaw, mat_idx=1)

    # Stylized NYC Street Signs on iron poles
    for sx, sz in [(-11.5, 56.5), (-58.5, 64.0), (-29.5, 93.5)]:
        add_cylinder_t(bm_wp, sx, 2.1, sz, 0.07, 0.06, 4.2, segs=8, mat_idx=1)
        add_cylinder_t(bm_wp, sx, 0.12, sz, 0.24, 0.18, 0.24, segs=8, mat_idx=4)
        add_box_t(bm_wp, sx, 3.92, sz, 1.55, 0.30, 0.06, rot_y=0.15, bevel=0.01, mat_idx=2)
        add_box_t(bm_wp, sx, 3.60, sz, 0.06, 0.30, 1.55, rot_y=0.15, bevel=0.01, mat_idx=2)

    # 6 Stylized Gothic-Metropolis Streetlamps
    lamp_coords = [
        (-8.0, 68.0, -1.57),
        (-8.0, 92.0, -1.57),
        (-26.0, 52.0, 0.0),
        (-58.0, 54.0, 0.78),
        (-62.0, 88.0, 1.57),
        (-42.0, 96.0, 3.14),
    ]
    for lx, lz, lyaw in lamp_coords:
        add_cylinder_t(bm_wp, lx, 0.45, lz, 0.38, 0.26, 0.90, segs=8, mat_idx=4)
        add_cylinder_t(bm_wp, lx, 3.6, lz, 0.12, 0.075, 5.8, segs=10, mat_idx=1)
        arm_dx = math.sin(lyaw) * 0.95
        arm_dz = math.cos(lyaw) * 0.95
        add_box_t(bm_wp, lx + arm_dx * 0.5, 6.45, lz + arm_dz * 0.5, 0.10, 0.12, 1.05, rot_y=lyaw, mat_idx=1)
        add_cylinder_t(bm_wp, lx + arm_dx, 6.18, lz + arm_dz, 0.24, 0.32, 0.55, segs=6, mat_idx=3)
        add_cylinder_t(bm_wp, lx + arm_dx, 6.58, lz + arm_dz, 0.38, 0.06, 0.32, segs=6, mat_idx=1)

    finalize_bmesh_object(
        "VIS_WestStreetProps",
        bm_wp,
        [pal["hazard"], pal["west_iron"], pal["street_green"], pal["warm_window"], pal["west_teal_stone"]],
        smooth=False,
        uv_scale=0.45,
    )

    # Warp Pad Plinth SW at (-35, 0, 74)
    add_warp_pad("SW", -35.0, 0.0, 74.0, radius=1.70, pal=pal)


def build_east_utopia_park(pal):
    """Build Utopian Transit Boulevard Skate Park on South-East half (X in [4, 65], Z in [52, 98])."""
    # ------------------------------------------------------------------
    # 1. Sweeping Smooth Alabaster & Gold Wave-Quarterpipes (COL_UtopiaWave_E)
    #    Wave 1: East flank (X=52..60, Z=56..78, facing -X West) with undulating wave lip Y=2.6..4.0m!
    #    Wave 2: South flank (X=10..34, Z=86..94, facing -Z North) with undulating wave lip Y=2.4..3.7m!
    # ------------------------------------------------------------------
    bm_wave = bmesh.new()

    def build_wave_qp(bm, origin_x, origin_z, length, depth, h_min, h_max, dir_mode="west"):
        """
        Build a silky-smooth undulating wave-lip quarterpipe with solid back wall and gold coping!
        dir_mode='west': spans Z from origin_z to origin_z+length, foot at origin_x, wall at origin_x+depth.
        dir_mode='north': spans X from origin_x to origin_x+length, foot at origin_z, wall at origin_z+depth.
        """
        n_len = 24
        n_prof = 12
        grid_front = []
        grid_back_top = []
        grid_back_bot = []

        for il in range(n_len + 1):
            tl = il / n_len
            # Undulating sculptural wave height (high double crest!)
            wave_h = h_min + (h_max - h_min) * (0.5 + 0.5 * math.sin(tl * math.pi * 2.0 - math.pi * 0.5))
            # Smooth quarterpipe transition from foot -> crest
            col = []
            for ip in range(n_prof + 1):
                theta = (math.pi * 0.5 - 0.14) * (ip / n_prof)
                s_max = math.sin(math.pi * 0.5 - 0.14)
                c_min = math.cos(math.pi * 0.5 - 0.14)
                fx = 1.0 - math.sin(theta) / s_max   # 1 at foot, 0 at top lip
                fy = (1.0 - math.cos(theta)) / (1.0 - c_min)  # 0 at foot, 1 at top lip
                d_cur = depth * (1.0 - fx)
                y_cur = wave_h * fy
                if dir_mode == "west":
                    px = origin_x + d_cur
                    pz = origin_z + tl * length
                else:
                    px = origin_x + tl * length
                    pz = origin_z + d_cur
                col.append(bm.verts.new(t2b(px, y_cur, pz)))
            grid_front.append(col)

            # Back deck lip (0.9m wide coping top shelf) & back ground corner
            if dir_mode == "west":
                grid_back_top.append(bm.verts.new(t2b(origin_x + depth + 0.9, wave_h, origin_z + tl * length)))
                grid_back_bot.append(bm.verts.new(t2b(origin_x + depth + 0.9, 0.0, origin_z + tl * length)))
            else:
                grid_back_top.append(bm.verts.new(t2b(origin_x + tl * length, wave_h, origin_z + depth + 0.9)))
                grid_back_bot.append(bm.verts.new(t2b(origin_x + tl * length, 0.0, origin_z + depth + 0.9)))

        for il in range(n_len):
            # Curved skateable front ramp surface (mat 0 = alabaster)
            for ip in range(n_prof):
                v00 = grid_front[il][ip]
                v10 = grid_front[il + 1][ip]
                v11 = grid_front[il + 1][ip + 1]
                v01 = grid_front[il][ip + 1]
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = 0
            # Top gold coping shelf (mat 1 = east_gold)
            f_top = bm.faces.new((grid_front[il][-1], grid_front[il + 1][-1], grid_back_top[il + 1], grid_back_top[il]))
            f_top.material_index = 1
            # Back wall (mat 2 = east_champagne)
            f_back = bm.faces.new((grid_back_top[il], grid_back_top[il + 1], grid_back_bot[il + 1], grid_back_bot[il]))
            f_back.material_index = 2
            # Bottom closure
            f_bot = bm.faces.new((grid_back_bot[il], grid_back_bot[il + 1], grid_front[il + 1][0], grid_front[il][0]))
            f_bot.material_index = 2

        # End caps
        for end_i, rev in [(0, False), (n_len, True)]:
            poly = list(grid_front[end_i]) + [grid_back_top[end_i], grid_back_bot[end_i]]
            if rev:
                poly.reverse()
            try:
                f = bm.faces.new(poly)
                f.material_index = 2
            except ValueError:
                pass

    build_wave_qp(bm_wave, 53.0, 56.0, length=22.0, depth=4.2, h_min=2.5, h_max=4.0, dir_mode="west")
    build_wave_qp(bm_wave, 11.0, 88.0, length=24.0, depth=4.0, h_min=2.4, h_max=3.8, dir_mode="north")

    finalize_bmesh_object(
        "COL_UtopiaWave_E",
        bm_wave,
        [pal["east_alabaster"], pal["east_gold"], pal["east_champagne"]],
        smooth=True,
        uv_scale=0.22,
    )

    # ------------------------------------------------------------------
    # 2. Sculptural Arched Golden Launch Ramp (COL_GoldArchJump):
    #    - Wide smooth double-sided launch jump centered at (26.5, 0, 62.5) clear of SE Warp Pad (35,0,74)
    #    - PLUS soaring sculptural golden parabolic arch rib aligned DIRECTLY beneath @engine's
    #      south_utopia_arch rail: (16, 1.0, 66) -> (28, 3.6, 70) -> (40, 1.0, 74)!
    # ------------------------------------------------------------------
    bm_arch = bmesh.new()
    # A) Smooth skateable launch arch ramp centered at (26.5, 0, 61.5), angled parallel to arch rail!
    arch_yaw = math.atan2(-8.0, 24.0)  # Aligns local X along (16,66)->(40,74)
    n_arc = 20
    ramp_len = 16.5
    ramp_hw = 3.2
    c_yaw, s_yaw = math.cos(arch_yaw), math.sin(arch_yaw)
    rcx, rcz = 27.5, 62.2

    def ramp_local_w(lx, ly, lz):
        # Local X runs along arch direction (+24, +8)/25.3, local Z runs perpendicular (-8, +24)/25.3
        ux, uz = 24.0 / 25.2982, 8.0 / 25.2982
        nx, nz = -uz, ux
        return rcx + lx * ux + lz * nx, ly, rcz + lx * uz + lz * nz

    ring_l = []
    ring_r = []
    for k in range(n_arc + 1):
        t = k / n_arc
        lx = -ramp_len * 0.5 + ramp_len * t
        py = 2.60 * 0.5 * (1.0 - math.cos(2.0 * math.pi * t))
        ring_l.append(bm_arch.verts.new(t2b(*ramp_local_w(lx, py, -ramp_hw))))
        ring_r.append(bm_arch.verts.new(t2b(*ramp_local_w(lx, py, ramp_hw))))
    # Close base floor of ramp
    base_l0 = bm_arch.verts.new(t2b(*ramp_local_w(-ramp_len * 0.5, 0.0, -ramp_hw)))
    base_l1 = bm_arch.verts.new(t2b(*ramp_local_w(ramp_len * 0.5, 0.0, -ramp_hw)))
    base_r0 = bm_arch.verts.new(t2b(*ramp_local_w(-ramp_len * 0.5, 0.0, ramp_hw)))
    base_r1 = bm_arch.verts.new(t2b(*ramp_local_w(ramp_len * 0.5, 0.0, ramp_hw)))
    for k in range(n_arc):
        f = bm_arch.faces.new((ring_l[k], ring_l[k + 1], ring_r[k + 1], ring_r[k]))
        f.material_index = 0
    # Side walls of arch ramp
    poly_l = list(ring_l) + [base_l1, base_l0]
    poly_r = list(reversed(ring_r)) + [base_r0, base_r1]
    bm_arch.faces.new(poly_l).material_index = 1
    bm_arch.faces.new(poly_r).material_index = 1
    bm_arch.faces.new((base_l0, base_l1, base_r1, base_r0)).material_index = 1

    # B) Soaring Sculptural Golden Arch Rib directly beneath @engine's south_utopia_arch rail!
    #    Rail passes through (16, 1.0, 66) -> (28, 3.6, 70) -> (40, 1.0, 74)
    #    Arch rib follows exact parabola y(t) = 0.92 + 2.60 * 4 * t * (1 - t) -> peaks at 3.52m right under rail!
    n_rib = 20
    p0_x, p0_z = 16.0, 66.0
    p1_x, p1_z = 40.0, 74.0
    rib_dir_yaw = math.atan2(p1_x - p0_x, p1_z - p0_z)
    for k in range(n_rib):
        t0 = k / n_rib
        t1 = (k + 1) / n_rib
        x0, z0 = p0_x + (p1_x - p0_x) * t0, p0_z + (p1_z - p0_z) * t0
        x1, z1 = p0_x + (p1_x - p0_x) * t1, p0_z + (p1_z - p0_z) * t1
        # Arch legs drop smoothly to ground at ends (t=0,1) while cresting at Y=3.52 at t=0.5!
        y0 = 0.95 + 2.58 * math.sin(math.pi * t0)
        y1 = 0.95 + 2.58 * math.sin(math.pi * t1)
        xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        horiz = math.hypot(x1 - x0, z1 - z0)
        seg_l = math.hypot(horiz, y1 - y0) * 1.12
        pitch = math.atan2(y1 - y0, horiz)
        add_box_t(bm_arch, xm, ym - 0.25, zm, 0.52, 0.50, seg_l, rot_y=rib_dir_yaw, rot_x=-pitch, bevel=0.05, mat_idx=1)
        # Glowing cyan underside accent strip along golden arch rib
        add_box_t(bm_arch, xm, ym - 0.54, zm, 0.22, 0.14, seg_l * 1.02, rot_y=rib_dir_yaw, rot_x=-pitch, mat_idx=2)
    # Sculpted golden base plinth pedestals anchoring both arch rib ends at (16, 66) & (40, 74)
    add_box_t(bm_arch, 16.0, 0.48, 66.0, 0.95, 0.96, 0.95, rot_y=rib_dir_yaw, bevel=0.08, mat_idx=1)
    add_box_t(bm_arch, 40.0, 0.48, 74.0, 0.95, 0.96, 0.95, rot_y=rib_dir_yaw, bevel=0.08, mat_idx=1)

    finalize_bmesh_object(
        "COL_GoldArchJump",
        bm_arch,
        [pal["east_travertine"], pal["east_gold"], pal["cyan_glow"]],
        smooth=True,
        uv_scale=0.25,
    )

    # ------------------------------------------------------------------
    # 3. Sleek Backlit Cyan Floating Manual Benches (COL_UtopiaBench_E)
    # ------------------------------------------------------------------
    bm_bench = bmesh.new()
    bench_specs = [
        (46.0, 86.0, 9.5, 2.2, 0.0),
        (16.0, 56.0, 8.5, 2.0, -0.25),
        (54.0, 82.0, 2.2, 8.5, 0.18),
    ]
    for bx, bz, sx, sz, yaw in bench_specs:
        add_box_t(bm_bench, bx, 0.22, bz, sx * 0.72, 0.44, sz * 0.65, rot_y=yaw, mat_idx=2)
        add_box_t(bm_bench, bx, 0.48, bz, sx * 0.92, 0.10, sz * 0.88, rot_y=yaw, mat_idx=3)
        add_box_t(bm_bench, bx, 0.66, bz, sx, 0.26, sz, rot_y=yaw, bevel=0.04, mat_idx=0)
        add_box_t(bm_bench, bx, 0.78, bz, sx + 0.08, 0.06, sz + 0.08, rot_y=yaw, mat_idx=1)

    finalize_bmesh_object(
        "COL_UtopiaBench_E",
        bm_bench,
        [pal["east_alabaster"], pal["east_gold"], pal["east_tech_slate"], pal["cyan_glow"]],
        smooth=False,
        uv_scale=0.35,
    )

    # ------------------------------------------------------------------
    # 4. Futuristic Sleek Light-Pylons (VIS_EastLightPylons)
    # ------------------------------------------------------------------
    bm_ep = bmesh.new()
    pylon_coords = [
        (8.0, 68.0, 1.57),
        (8.0, 92.0, 1.57),
        (32.0, 52.0, 0.0),
        (58.0, 52.0, -0.78),
        (62.0, 90.0, -1.57),
        (42.0, 96.0, 3.14),
    ]
    for px, pz, pyaw in pylon_coords:
        add_box_t(bm_ep, px, 0.35, pz, 0.95, 0.70, 0.95, rot_y=pyaw, bevel=0.12, mat_idx=1)
        add_box_t(bm_ep, px, 3.6, pz, 0.48, 6.4, 0.72, rot_y=pyaw, bevel=0.10, mat_idx=0)
        add_box_t(bm_ep, px, 3.9, pz, 0.56, 4.8, 0.16, rot_y=pyaw, mat_idx=2)
        add_cylinder_t(bm_ep, px, 7.15, pz, 0.62, 0.62, 0.18, segs=16, rot_y=pyaw, mat_idx=1)
        add_cylinder_t(bm_ep, px, 7.15, pz, 0.36, 0.36, 0.24, segs=16, rot_y=pyaw, mat_idx=3)

    finalize_bmesh_object(
        "VIS_EastLightPylons",
        bm_ep,
        [pal["east_alabaster"], pal["east_gold"], pal["cyan_glow"], pal["gold_glow"]],
        smooth=False,
        uv_scale=0.40,
    )

    # Warp Pad Plinth SE at (35, 0, 74)
    add_warp_pad("SE", 35.0, 0.0, 74.0, radius=1.70, pal=pal)


def build_arena_boundary(pal):
    """
    Build stylized Perimeter Boundary Walls/Parapets around X = +-116 and Z = +-116
    (COL_ArenaBoundary + VIS_ArenaBoundaryDecor):
    - West Half (X < 0): gothic stone-and-brick wall + wrought-iron fence + stone lantern piers
    - East Half (X >= 0): sleek curved alabaster-gold promenade parapet + cyan balustrade + gold obelisks
    """
    bm_col = bmesh.new()
    bm_dec = bmesh.new()
    B = 116.0
    H = 2.4
    T = 1.4

    # COL_ArenaBoundary materials:
    # 0=west_brick, 1=west_teal_stone, 2=east_alabaster, 3=east_gold
    # West edge: X = -116, Z in [-116, 116]
    add_box_t(bm_col, -B, H * 0.5, 0.0, T, H, 2.0 * B + T, bevel=0.08, mat_idx=0)
    add_box_t(bm_col, -B, H + 0.12, 0.0, T + 0.32, 0.24, 2.0 * B + T, bevel=0.04, mat_idx=1)

    # East edge: X = +116, Z in [-116, 116]
    add_box_t(bm_col, B, H * 0.5, 0.0, T, H, 2.0 * B + T, bevel=0.14, mat_idx=2)
    add_box_t(bm_col, B, H + 0.12, 0.0, T + 0.26, 0.22, 2.0 * B + T, bevel=0.05, mat_idx=3)

    # North (Z = -116) & South (Z = +116) edges split cleanly at X = 0!
    for sgn_z in (-1.0, 1.0):
        zb = sgn_z * B
        # West half (X in [-116, 0])
        add_box_t(bm_col, -B * 0.5, H * 0.5, zb, B, H, T, bevel=0.08, mat_idx=0)
        add_box_t(bm_col, -B * 0.5, H + 0.12, zb, B, 0.24, T + 0.32, bevel=0.04, mat_idx=1)
        # East half (X in [0, +116])
        add_box_t(bm_col, B * 0.5, H * 0.5, zb, B, H, T, bevel=0.14, mat_idx=2)
        add_box_t(bm_col, B * 0.5, H + 0.12, zb, B, 0.22, T + 0.26, bevel=0.05, mat_idx=3)

    finalize_bmesh_object(
        "COL_ArenaBoundary",
        bm_col,
        [pal["west_brick"], pal["west_teal_stone"], pal["east_alabaster"], pal["east_gold"]],
        smooth=False,
        uv_scale=0.22,
    )

    # Decorative Piers, Gothic Wrought-Iron Cresting & East Cyan-Gold Promenade Railings
    # Mats: 0=west_teal_stone, 1=west_iron, 2=warm_window, 3=east_alabaster, 4=east_gold, 5=cyan_glow, 6=violet_glow, 7=gold_glow
    # West edge piers & iron rail (X = -116, every 16m)
    for k in range(-7, 8):
        zk = k * 16.0
        add_box_t(bm_dec, -B, 2.0, zk, 2.3, 4.0, 2.3, bevel=0.10, mat_idx=0)
        add_box_t(bm_dec, -B, 4.35, zk, 2.55, 0.45, 2.55, bevel=0.06, mat_idx=0)
        if k % 2 == 0:
            add_cylinder_t(bm_dec, -B, 4.95, zk, 0.34, 0.38, 0.65, segs=6, mat_idx=2)
            add_cylinder_t(bm_dec, -B, 5.42, zk, 0.44, 0.06, 0.35, segs=6, mat_idx=1)
    # Iron top rail along West wall
    add_box_t(bm_dec, -B, 3.55, 0.0, 0.14, 0.12, 2.0 * B, mat_idx=1)
    for k in range(-28, 29):
        add_box_t(bm_dec, -B, 3.02, k * 4.0, 0.10, 1.05, 0.10, mat_idx=1)

    # East edge obelisk piers & cyan promenade rail (X = +116, every 16m)
    for k in range(-7, 8):
        zk = k * 16.0
        add_box_t(bm_dec, B, 2.2, zk, 2.2, 4.4, 2.2, bevel=0.18, mat_idx=3)
        add_box_t(bm_dec, B, 4.65, zk, 1.4, 0.55, 1.4, bevel=0.12, mat_idx=4)
        if k % 2 == 0:
            add_box_t(bm_dec, B - 1.12, 2.4, zk, 0.12, 3.4, 0.32, mat_idx=5)
    add_box_t(bm_dec, B, 3.45, 0.0, 0.16, 0.14, 2.0 * B, mat_idx=4)
    add_box_t(bm_dec, B, 2.95, 0.0, 0.10, 0.16, 2.0 * B, mat_idx=5)

    # North & South wall piers (every 16m) + dramatic colliding seam pylons at X = 0!
    for sgn_z in (-1.0, 1.0):
        zb = sgn_z * B
        # West piers (-112 .. -16)
        for xk in range(-96, 0, 16):
            add_box_t(bm_dec, float(xk), 2.0, zb, 2.2, 4.0, 2.2, bevel=0.10, mat_idx=0)
            if abs(xk) % 32 == 0:
                add_cylinder_t(bm_dec, float(xk), 4.55, zb, 0.34, 0.38, 0.65, segs=6, mat_idx=2)
        add_box_t(bm_dec, -B * 0.5, 3.55, zb, B, 0.12, 0.14, mat_idx=1)
        # East piers (+16 .. +96)
        for xk in range(16, 112, 16):
            add_box_t(bm_dec, float(xk), 2.2, zb, 2.2, 4.4, 2.2, bevel=0.18, mat_idx=3)
            add_box_t(bm_dec, float(xk), 4.65, zb, 1.4, 0.55, 1.4, bevel=0.12, mat_idx=4)
        add_box_t(bm_dec, B * 0.5, 3.45, zb, B, 0.14, 0.16, mat_idx=4)
        add_box_t(bm_dec, B * 0.5, 2.95, zb, B, 0.16, 0.10, mat_idx=5)

        # Colliding Reality Seam Markers at (0, 0, +-116)
        add_box_t(bm_dec, -1.6, 3.2, zb, 2.4, 6.4, 2.8, rot_z=0.08, bevel=0.10, mat_idx=0)
        add_box_t(bm_dec, 1.6, 3.5, zb, 2.4, 7.0, 2.8, rot_z=-0.08, bevel=0.18, mat_idx=4)
        add_box_t(bm_dec, -0.35, 3.4, zb, 0.38, 6.2, 1.8, mat_idx=6)
        add_box_t(bm_dec, 0.35, 3.6, zb, 0.38, 6.6, 1.8, mat_idx=7)

    finalize_bmesh_object(
        "VIS_ArenaBoundaryDecor",
        bm_dec,
        [
            pal["west_teal_stone"],
            pal["west_iron"],
            pal["warm_window"],
            pal["east_alabaster"],
            pal["east_gold"],
            pal["cyan_glow"],
            pal["violet_glow"],
            pal["gold_glow"],
        ],
        smooth=False,
        uv_scale=0.30,
    )


def main():
    clear_scene()
    pal = get_palette()
    build_west_street_park(pal)
    build_east_utopia_park(pal)
    build_arena_boundary(pal)
    export_glb("street_overpass.glb")


if __name__ == "__main__":
    main()
