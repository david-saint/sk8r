"""
Generate /home/saint/playground/sk8r/public/assets/center/incursion_citadel.glb

THE HERO CENTERPIECE: Fractured Incursion Spire & Overlook Deck
- Center Overlook Terrace (X in [-20.5, 20.5], Z in [-32, -8], top deck Y = 4.0m, COL_OverlookDeck):
  * Grand dual staircases Z=2 (Y=0) -> Z=-8 (Y=4.0) with VIS_CenterStairs_* & smooth COL_ONLY_CenterStairs
  * Angled skateable Hubba ledges COL_Hubba_L (X=-2.5) & COL_Hubba_R (X=+2.5)
  * Central roll-in launch bank COL_CenterStairBank (X in [-2, 2])
  * Curved quarterpipe flank transitions COL_OverlookQP_L, COL_OverlookQP_R (flaring cleanly to X=+-24.0)
    plus front flanking quarterpipes COL_OverlookFrontQP_L/R
  * Central Warp Pad plinth at (0, 4.0, -24) (FX_WarpPad_Overlook)
- Hero Fractured Citadel Spire (X in [-18, 18], Z in [-58, -30], Y = 4m..54m, curtains to Y = 78m):
  * Wall-rideable curved base skirt COL_CitadelWallRide
  * West Half (X < 0): Gothic terracotta-brick & oxidized teal-copper fortress wings, pointed turret,
    arched recessed amber-lit windows, buttresses, trefoil gable, FX_VioletRift_Citadel*, FX_FloatingShard_West*
  * East Half & Center (X >= -3): Chamfered brushed-champagne & alabaster monoliths, iconic cantilevered
    cyan-lit glowing balcony with 3 circular medallions below, gold ribs, cobalt tech recesses
  * Crowning Blazing Fracture Top (Y=36..54m) engulfed in layered vertical FX_EnergyCurtain_Citadel_*
    rising to Y=78m with clean V=0..1 UVs + FX_GoldenCrack_CitadelCrown + FX_FloatingShard_Gold*
"""

import math
import os
import random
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
    add_floating_shard,
    export_glb,
)


def make_qp_profile_2d(x_foot, x_top, y_bot, y_top, segs=12):
    """
    Create a closed 2D cross-section polygon [(x, y), ...] for a smooth curved quarterpipe
    from (x_foot, y_bot) sweeping smoothly up to (x_top, y_top), with back vertical wall at x_top.
    """
    pts = []
    dx = x_foot - x_top
    dy = y_top - y_bot
    for i in range(segs + 1):
        # theta goes from 0 (foot, horizontal tangent) -> pi/2 - 0.14 (steep skateable lip)
        theta = (math.pi * 0.5 - 0.14) * (i / segs)
        s_max = math.sin(math.pi * 0.5 - 0.14)
        c_min = math.cos(math.pi * 0.5 - 0.14)
        # Normalize endpoints cleanly
        u = (1.0 - math.cos(theta)) / (1.0 - c_min)
        # Wait: at foot (i=0), we want horizontal slope (dy/dx = 0):
        # x(t) = x_top + dx * (1 - sin(t)/s_max), y(t) = y_top - dy * cos(t)
        # Let's check: at t=0: x = x_foot, y = y_bot! Tangent dx/dt = -dx/s_max, dy/dt = 0 -> HORIZONTAL!
        # At t=tmax: x = x_top, y = y_top - dy*c_min... let's normalize cos too:
        fx = 1.0 - (math.sin(theta) / s_max)
        fy = (1.0 - math.cos(theta)) / (1.0 - c_min)
        px = x_top + dx * fx
        py = y_bot + dy * fy
        pts.append((px, py))
    # Close back corner
    pts.append((x_top, y_bot))
    return pts


def build_overlook_terrace(pal):
    """Build Center Overlook Terrace, dual stairs, hubbas, center bank, QPs, and warp pad."""
    # ------------------------------------------------------------------
    # 1. Main Overlook Deck (COL_OverlookDeck): X in [-20.5, 20.5], Z in [-32, -8], Y = 0..4.0
    # ------------------------------------------------------------------
    bm_deck = bmesh.new()
    # West Half deck (X in [-20.5, 0], Z in [-32, -8], Y in [0, 4.0])
    add_box_t(bm_deck, -10.25, 2.0, -20.0, 20.5, 4.0, 24.0, mat_idx=0)
    # East Half deck (X in [0, 20.5], Z in [-32, -8], Y in [0, 4.0])
    add_box_t(bm_deck, 10.25, 2.0, -20.0, 20.5, 4.0, 24.0, mat_idx=1)
    # Decorative coping trim lip along front/sides of deck (slight visual cornice)
    add_box_t(bm_deck, -10.25, 3.88, -8.0, 20.6, 0.24, 0.35, bevel=0.04, mat_idx=2)
    add_box_t(bm_deck, 10.25, 3.88, -8.0, 20.6, 0.24, 0.35, bevel=0.04, mat_idx=3)
    finalize_bmesh_object(
        "COL_OverlookDeck",
        bm_deck,
        [pal["west_flagstone"], pal["east_travertine"], pal["west_teal_stone"], pal["east_gold"]],
        smooth=False,
        uv_scale=0.16,
    )

    # Decorative Overlook Deck Surface Medallions, Retaining Facade Arches & Cyan Strips
    bm_dec = bmesh.new()
    # Dual-reality compass border around Overlook Warp Pad at (0, 4.0, -24)
    n_c = 28
    for i in range(n_c):
        a0 = 2.0 * math.pi * i / n_c
        a1 = 2.0 * math.pi * (i + 1) / n_c
        am = 0.5 * (a0 + a1)
        ca, sa = math.cos(am), math.sin(am)
        seg = 4.2 * (a1 - a0) * 1.05
        m_i = 0 if ca < 0 else 1
        add_box_t(bm_dec, ca * 4.2, 4.02, -24.0 + sa * 4.2, seg, 0.04, 0.38, rot_y=-am - math.pi * 0.5, mat_idx=m_i)
        if ca >= 0:
            add_box_t(bm_dec, ca * 5.0, 4.025, -24.0 + sa * 5.0, seg * 1.18, 0.04, 0.14, rot_y=-am - math.pi * 0.5, mat_idx=2)

    # East Overlook glowing cyan floor accent strips
    add_box_t(bm_dec, 10.5, 4.02, -14.0, 18.0, 0.03, 0.16, mat_idx=2)
    add_box_t(bm_dec, 10.5, 4.02, -24.0, 11.0, 0.03, 0.16, mat_idx=2)
    add_box_t(bm_dec, 18.5, 4.02, -20.0, 0.25, 0.03, 22.0, mat_idx=1)
    # West Overlook stone border trim & low gothic balustrades at North/Side edges
    add_box_t(bm_dec, -18.5, 4.02, -20.0, 0.55, 0.04, 22.0, mat_idx=0)
    # Stair outer cheek walls at X = +-12.0 (Z: -8 .. 2)
    # West stair cheek wall (stepped gothic brick & teal stone cap)
    for k in range(5):
        zk = 1.0 - k * 2.0
        hk = 1.2 + k * 0.85
        add_box_t(bm_dec, -11.95, hk * 0.5, zk, 0.85, hk, 2.05, bevel=0.05, mat_idx=3)
        add_box_t(bm_dec, -11.95, hk + 0.09, zk, 0.98, 0.18, 2.12, bevel=0.03, mat_idx=0)
    # East stair cheek wall (sleek alabaster & gold stepped parapet with cyan strip)
    for k in range(5):
        zk = 1.0 - k * 2.0
        hk = 1.2 + k * 0.85
        add_box_t(bm_dec, 11.95, hk * 0.5, zk, 0.85, hk, 2.05, bevel=0.05, mat_idx=4)
        add_box_t(bm_dec, 11.95, hk + 0.08, zk, 0.96, 0.16, 2.10, bevel=0.03, mat_idx=1)
        add_box_t(bm_dec, 11.48, hk - 0.22, zk, 0.08, 0.10, 1.98, mat_idx=2)

    finalize_bmesh_object(
        "VIS_OverlookTrim",
        bm_dec,
        [pal["west_teal_stone"], pal["east_gold"], pal["cyan_glow"], pal["west_brick"], pal["east_alabaster"]],
        smooth=False,
        uv_scale=0.30,
    )

    # ------------------------------------------------------------------
    # 2. Grand Dual Staircases (Z=2 Y=0 -> Z=-8 Y=4.0)
    #    VIS_CenterStairs_L (X in [-11.5, -3.0]), VIS_CenterStairs_R (X in [3.0, 11.5])
    #    Plus smooth invisible COL_ONLY_CenterStairs covering both flights!
    # ------------------------------------------------------------------
    n_steps = 16
    step_dz = 10.0 / n_steps
    step_dy = 4.0 / n_steps

    bm_sl = bmesh.new()
    bm_sr = bmesh.new()
    for i in range(n_steps):
        z_front = 2.0 - i * step_dz
        z_back = -8.0
        y_top = (i + 1) * step_dy
        zc = 0.5 * (z_front + z_back)
        zs = z_front - z_back
        # West gothic stone step + dark nosing
        add_box_t(bm_sl, -7.25, y_top - step_dy * 0.5, zc, 8.5, step_dy, zs, mat_idx=0)
        add_box_t(bm_sl, -7.25, y_top - 0.03, z_front - 0.06, 8.52, 0.06, 0.14, bevel=0.015, mat_idx=1)
        # East travertine step + gold nosing + glowing cyan under-riser every 4th step
        add_box_t(bm_sr, 7.25, y_top - step_dy * 0.5, zc, 8.5, step_dy, zs, mat_idx=0)
        add_box_t(bm_sr, 7.25, y_top - 0.03, z_front - 0.06, 8.52, 0.06, 0.14, bevel=0.015, mat_idx=1)
        if i % 2 == 0:
            add_box_t(bm_sr, 7.25, y_top - step_dy * 0.55, z_front + 0.01, 8.2, 0.045, 0.03, mat_idx=2)

    finalize_bmesh_object(
        "VIS_CenterStairs_L", bm_sl, [pal["west_flagstone"], pal["west_teal_stone"]], smooth=False, uv_scale=0.25
    )
    finalize_bmesh_object(
        "VIS_CenterStairs_R",
        bm_sr,
        [pal["east_travertine"], pal["east_gold"], pal["cyan_glow"]],
        smooth=False,
        uv_scale=0.25,
    )

    # Smooth sloped invisible ramp collider over BOTH stair flights
    bm_scol = bmesh.new()
    ramp_profile_zy = [(2.15, 0.0), (-8.0, 4.02), (-8.0, 0.0)]
    add_extruded_profile_zy_t(bm_scol, ramp_profile_zy, -11.55, -2.95, mat_idx=0)
    add_extruded_profile_zy_t(bm_scol, ramp_profile_zy, 2.95, 11.55, mat_idx=0)
    finalize_bmesh_object("COL_ONLY_CenterStairs", bm_scol, [pal["collider_only"]], smooth=False, uv_scale=0.2)

    # ------------------------------------------------------------------
    # 3. Skateable Angled Hubba Ledges (COL_Hubba_L at X=-2.5, COL_Hubba_R at X=+2.5)
    #    Slopes smoothly from (Z=2.0, Y=0.72) -> (Z=-8.0, Y=4.72) matching @engine hubba rails!
    # ------------------------------------------------------------------
    hubba_zy = [(2.1, 0.0), (2.1, 0.72), (-8.0, 4.72), (-8.0, 0.0)]

    bm_hl = bmesh.new()
    add_extruded_profile_zy_t(bm_hl, hubba_zy, -3.0, -2.0, mat_idx=0)
    # Coping strip along top slope of Hubba L
    cop_zy = [(2.12, 0.66), (2.12, 0.76), (-8.02, 4.76), (-8.02, 4.66)]
    add_extruded_profile_zy_t(bm_hl, cop_zy, -3.04, -1.96, mat_idx=1)
    finalize_bmesh_object("COL_Hubba_L", bm_hl, [pal["west_teal_stone"], pal["coping_steel"]], smooth=False, uv_scale=0.3)

    bm_hr = bmesh.new()
    add_extruded_profile_zy_t(bm_hr, hubba_zy, 2.0, 3.0, mat_idx=0)
    add_extruded_profile_zy_t(bm_hr, cop_zy, 1.96, 3.04, mat_idx=1)
    # Cyan accent trim along East hubba side
    cyan_zy = [(2.0, 0.48), (2.0, 0.55), (-8.0, 4.55), (-8.0, 4.48)]
    add_extruded_profile_zy_t(bm_hr, cyan_zy, 3.01, 3.07, mat_idx=2)
    finalize_bmesh_object(
        "COL_Hubba_R", bm_hr, [pal["east_alabaster"], pal["east_gold"], pal["cyan_glow"]], smooth=False, uv_scale=0.3
    )

    # ------------------------------------------------------------------
    # 4. Central Roll-In Launch Bank (COL_CenterStairBank, X in [-2.0, 2.0])
    # ------------------------------------------------------------------
    bm_cb = bmesh.new()
    bank_zy = [(2.3, 0.0), (-8.0, 4.0), (-8.0, 0.0)]
    add_extruded_profile_zy_t(bm_cb, bank_zy, -2.0, 0.0, mat_idx=0)
    add_extruded_profile_zy_t(bm_cb, bank_zy, 0.0, 2.0, mat_idx=1)
    finalize_bmesh_object(
        "COL_CenterStairBank", bm_cb, [pal["bowl_concrete"], pal["east_travertine"]], smooth=False, uv_scale=0.22
    )

    # Seam glow strip running straight up the center bank & across Overlook Deck to Citadel
    bm_cs = bmesh.new()
    uv_l = bm_cs.loops.layers.uv.verify()
    seam_pts = [
        (0.0, 0.05, 2.2),
        (0.25, 2.05, -2.9),
        (-0.20, 4.04, -8.0),
        (0.30, 4.04, -14.0),
        (-0.25, 4.04, -19.5),
    ]
    prev_l = prev_r = None
    for idx, (px, py, pz) in enumerate(seam_pts):
        vl = bm_cs.verts.new(t2b(px - 0.28, py, pz))
        vr = bm_cs.verts.new(t2b(px + 0.28, py, pz))
        if prev_l is not None:
            f = bm_cs.faces.new((prev_l, prev_r, vr, vl))
            f.material_index = 0
            v0, v1 = (idx - 1) / (len(seam_pts) - 1), idx / (len(seam_pts) - 1)
            f.loops[0][uv_l].uv = (0.0, v0)
            f.loops[1][uv_l].uv = (1.0, v0)
            f.loops[2][uv_l].uv = (1.0, v1)
            f.loops[3][uv_l].uv = (0.0, v1)
        prev_l, prev_r = vl, vr
    finalize_bmesh_object(
        "FX_GoldenCrack_OverlookSeam", bm_cs, [pal["gold_glow"]], smooth=False, preserve_uvs=True, force_up=True
    )

    # ------------------------------------------------------------------
    # 5. Wide Curved Quarterpipe Flanks (COL_OverlookQP_L, COL_OverlookQP_R)
    #    Strictly inside X in [-24.0, 24.0]!
    # ------------------------------------------------------------------
    # West Flank QP: foot at X = -24.0 (Y=0) -> top at X = -20.5 (Y=4.0), Z in [-31.5, -8.0]
    bm_qpl = bmesh.new()
    prof_l = make_qp_profile_2d(-24.0, -20.5, 0.0, 4.0, segs=12)
    add_extruded_profile_t(bm_qpl, prof_l, -31.5, -8.0, mat_idx=0)
    # Coping cylinder along lip (-20.5, 4.0, Z in [-31.5, -8.0])
    add_cylinder_t(bm_qpl, -20.5, 4.02, -19.75, 0.08, 0.08, 23.5, segs=10, rot_x=math.pi * 0.5, mat_idx=1)
    finalize_bmesh_object("COL_OverlookQP_L", bm_qpl, [pal["west_concrete"], pal["coping_steel"]], smooth=True, uv_scale=0.22)

    # East Flank QP: foot at X = +24.0 (Y=0) -> top at X = +20.5 (Y=4.0), Z in [-31.5, -8.0]
    bm_qpr = bmesh.new()
    prof_r = make_qp_profile_2d(24.0, 20.5, 0.0, 4.0, segs=12)
    add_extruded_profile_t(bm_qpr, prof_r, -31.5, -8.0, mat_idx=0)
    add_cylinder_t(bm_qpr, 20.5, 4.02, -19.75, 0.08, 0.08, 23.5, segs=10, rot_x=math.pi * 0.5, mat_idx=1)
    finalize_bmesh_object("COL_OverlookQP_R", bm_qpr, [pal["east_alabaster"], pal["east_gold"]], smooth=True, uv_scale=0.22)

    # Front flanking quarterpipes on South face of Overlook (X in [-20.5, -12.4] and [12.4, 20.5])
    # Curves smoothly from Z = -4.2 (Y=0) up to Z = -8.0 (Y=4.0)
    prof_front_zy = make_qp_profile_2d(-4.2, -8.0, 0.0, 4.0, segs=12)

    bm_fql = bmesh.new()
    add_extruded_profile_zy_t(bm_fql, prof_front_zy, -20.5, -12.4, mat_idx=0)
    add_cylinder_t(bm_fql, -16.45, 4.02, -8.0, 0.08, 0.08, 8.1, segs=10, rot_z=math.pi * 0.5, mat_idx=1)
    finalize_bmesh_object("COL_OverlookFrontQP_L", bm_fql, [pal["west_concrete"], pal["coping_steel"]], smooth=True, uv_scale=0.22)

    bm_fqr = bmesh.new()
    add_extruded_profile_zy_t(bm_fqr, prof_front_zy, 12.4, 20.5, mat_idx=0)
    add_cylinder_t(bm_fqr, 16.45, 4.02, -8.0, 0.08, 0.08, 8.1, segs=10, rot_z=math.pi * 0.5, mat_idx=1)
    finalize_bmesh_object("COL_OverlookFrontQP_R", bm_fqr, [pal["east_alabaster"], pal["east_gold"]], smooth=True, uv_scale=0.22)

    # ------------------------------------------------------------------
    # 6. Central Overlook Warp Pad at (0, 4.0, -24)
    # ------------------------------------------------------------------
    add_warp_pad("Overlook", 0.0, 4.0, -24.0, radius=2.1, pal=pal)


def add_arched_window(bm, cx, cy, cz, width, height, depth, face_axis="Z", mat_frame=1, mat_glass=3):
    """Add a recessed stylized gothic arched window (stone frame + glowing warm amber glass + mullion)."""
    # Backing glowing glass pane slightly recessed
    if face_axis == "Z":
        add_box_t(bm, cx, cy, cz - depth * 0.35, width * 0.80, height * 0.84, depth * 0.3, mat_idx=mat_glass)
        # Side stone jambs + sill + arched top header
        add_box_t(bm, cx - width * 0.46, cy, cz, width * 0.14, height, depth, bevel=0.02, mat_idx=mat_frame)
        add_box_t(bm, cx + width * 0.46, cy, cz, width * 0.14, height, depth, bevel=0.02, mat_idx=mat_frame)
        add_box_t(bm, cx, cy - height * 0.50, cz + depth * 0.18, width * 1.18, 0.24, depth * 1.35, bevel=0.03, mat_idx=mat_frame)
        # Pointed gothic arch header (two angled stone bars)
        add_box_t(bm, cx - width * 0.22, cy + height * 0.48, cz + depth * 0.08, width * 0.58, 0.22, depth * 1.1, rot_z=0.38, mat_idx=mat_frame)
        add_box_t(bm, cx + width * 0.22, cy + height * 0.48, cz + depth * 0.08, width * 0.58, 0.22, depth * 1.1, rot_z=-0.38, mat_idx=mat_frame)
        # Vertical & horizontal cross mullion
        add_box_t(bm, cx, cy, cz - depth * 0.05, 0.10, height * 0.88, depth * 0.35, mat_idx=mat_frame)
        add_box_t(bm, cx, cy + height * 0.08, cz - depth * 0.05, width * 0.80, 0.10, depth * 0.35, mat_idx=mat_frame)
    else:
        # Facing -X (West facade)
        add_box_t(bm, cx + depth * 0.35, cy, cz, depth * 0.3, height * 0.84, width * 0.80, mat_idx=mat_glass)
        add_box_t(bm, cx, cy, cz - width * 0.46, depth, height, width * 0.14, bevel=0.02, mat_idx=mat_frame)
        add_box_t(bm, cx, cy, cz + width * 0.46, depth, height, width * 0.14, bevel=0.02, mat_idx=mat_frame)
        add_box_t(bm, cx - depth * 0.18, cy - height * 0.50, cz, depth * 1.35, 0.24, width * 1.18, bevel=0.03, mat_idx=mat_frame)
        add_box_t(bm, cx - depth * 0.08, cy + height * 0.48, cz, depth * 1.1, 0.28, width * 1.05, bevel=0.03, mat_idx=mat_frame)
        add_box_t(bm, cx + depth * 0.05, cy, cz, depth * 0.35, height * 0.88, 0.10, mat_idx=mat_frame)


def build_citadel_spire(pal):
    """
    Build the monumental Hero Fractured Incursion Citadel Spire:
    - Curved wall-rideable lower facade skirt (COL_CitadelWallRide)
    - Solid base collision core (COL_CitadelBody)
    - West Half: Gothic terracotta brick & oxidized teal-copper fortress + turret + violet rift + shards
    - East Half & Center: Chamfered champagne/alabaster monoliths + iconic cyan glowing cantilevered balcony + gold ribs
    - Crowning Blazing Fracture Top (Y = 34..54m) + layered vertical FX_EnergyCurtain_Citadel_* up to Y = 78m
    """
    # ------------------------------------------------------------------
    # 1. Wall-Rideable Curved Base Skirt (COL_CitadelWallRide)
    #    Sweeps from Overlook Deck (Y=4.0, Z=-28.2) smoothly up facade to (Y=10.2, Z=-31.4)
    # ------------------------------------------------------------------
    bm_wr = bmesh.new()
    wr_prof_zy = make_qp_profile_2d(-28.2, -31.4, 4.0, 10.2, segs=12)
    # West wall-ride wing (X in [-18.0, -4.5])
    add_extruded_profile_zy_t(bm_wr, wr_prof_zy, -18.0, -4.5, mat_idx=0)
    # East wall-ride wing (X in [4.5, 18.0])
    add_extruded_profile_zy_t(bm_wr, wr_prof_zy, 4.5, 18.0, mat_idx=1)
    # Flaring side wall-ride curves along X = -18 (West) and X = +18 (East)
    wr_side_l = make_qp_profile_2d(-20.2, -17.8, 4.0, 9.6, segs=10)
    add_extruded_profile_t(bm_wr, wr_side_l, -48.0, -31.4, mat_idx=0)
    wr_side_r = make_qp_profile_2d(20.2, 17.8, 4.0, 9.6, segs=10)
    add_extruded_profile_t(bm_wr, wr_side_r, -48.0, -31.4, mat_idx=1)
    finalize_bmesh_object(
        "COL_CitadelWallRide",
        bm_wr,
        [pal["west_teal_stone"], pal["east_champagne"]],
        smooth=True,
        uv_scale=0.22,
    )

    # Solid lower collision core so skaters don't clip into the Citadel interior
    bm_col = bmesh.new()
    add_box_t(bm_col, 0.0, 20.0, -44.5, 35.0, 36.0, 26.0, mat_idx=0)
    finalize_bmesh_object("COL_ONLY_CitadelCore", bm_col, [pal["collider_only"]], smooth=False, uv_scale=0.2)

    # ------------------------------------------------------------------
    # 2. WEST HALF — Gothic Terracotta-Brick & Oxidized Teal-Copper Fortress
    #    Mats: 0=west_brick, 1=west_teal_stone, 2=west_copper, 3=warm_window, 4=west_iron
    # ------------------------------------------------------------------
    bm_w = bmesh.new()

    # Main West fortress wing (X in [-17.5, -2.5], Z in [-54, -31.5], Y = 4..24m)
    add_box_t(bm_w, -10.5, 14.0, -42.5, 14.5, 20.0, 21.5, bevel=0.12, mat_idx=0)
    # Projecting West-Front Gabled Wing (X in [-16.5, -5.5], Z in [-37, -30.8], Y = 4..23m)
    add_box_t(bm_w, -11.0, 13.5, -33.8, 11.0, 19.0, 6.2, bevel=0.10, mat_idx=0)

    # Pitched Gothic Gable Roof on West-Front Wing (triangular gable + oxidized copper roof)
    gable_xy = [(-16.8, 22.8), (-11.0, 28.2), (-5.2, 22.8)]
    add_extruded_profile_t(bm_w, gable_xy, -37.2, -30.5, mat_idx=0)
    # Overhanging oxidized copper roof slabs on West-Front Gable (fractured asymmetrically!)
    add_box_t(bm_w, -14.1, 25.8, -33.8, 8.2, 0.45, 7.6, rot_z=0.73, bevel=0.06, mat_idx=2)
    add_box_t(bm_w, -8.3, 26.2, -34.2, 6.8, 0.45, 6.8, rot_z=-0.73, bevel=0.06, mat_idx=2)
    # Stone gable coping trim & iconic trefoil emblem medallion (Trailer 00:31 homage!)
    add_box_t(bm_w, -14.0, 25.5, -30.4, 8.3, 0.38, 0.55, rot_z=0.73, mat_idx=1)
    add_box_t(bm_w, -8.1, 25.6, -30.4, 7.2, 0.38, 0.55, rot_z=-0.73, mat_idx=1)
    for ox, oy in [(0.0, 0.65), (-0.58, -0.35), (0.58, -0.35)]:
        add_cylinder_t(bm_w, -11.0 + ox, 25.1 + oy, -30.45, 0.58, 0.58, 0.35, segs=14, rot_x=math.pi * 0.5, mat_idx=1)

    # Horizontal carved teal-stone stringcourses / cornices wrapping West wing
    for yc in (10.5, 17.2, 22.8):
        add_box_t(bm_w, -11.0, yc, -33.8, 11.7, 0.55, 6.9, bevel=0.06, mat_idx=1)
        add_box_t(bm_w, -10.5, yc, -42.5, 15.2, 0.55, 22.2, bevel=0.06, mat_idx=1)

    # Projecting Gothic Stone Buttresses along South & West faces
    for bx in (-16.2, -13.4, -8.6, -5.8):
        add_box_t(bm_w, bx, 13.0, -30.4, 1.15, 18.0, 1.35, bevel=0.08, mat_idx=1)
        # Buttress cap slopes
        add_box_t(bm_w, bx, 22.3, -30.4, 1.32, 0.65, 1.50, bevel=0.06, mat_idx=2)
    for bz in (-36.0, -42.0, -48.0, -53.0):
        add_box_t(bm_w, -17.9, 13.0, bz, 1.4, 18.0, 1.25, bevel=0.08, mat_idx=1)
        add_box_t(bm_w, -17.9, 22.3, bz, 1.55, 0.65, 1.40, bevel=0.06, mat_idx=2)

    # Recessed Gothic Arched Warm-Lit Windows on South & West facades
    for wx in (-14.8, -11.0, -7.2):
        add_arched_window(bm_w, wx, 13.8, -30.55, 2.1, 4.2, 0.55, face_axis="Z", mat_frame=1, mat_glass=3)
        add_arched_window(bm_w, wx, 19.9, -30.55, 1.9, 3.6, 0.55, face_axis="Z", mat_frame=1, mat_glass=3)
    for wz in (-39.0, -45.0, -50.5):
        add_arched_window(bm_w, -17.75, 13.8, wz, 2.2, 4.2, 0.55, face_axis="X", mat_frame=1, mat_glass=3)
        add_arched_window(bm_w, -17.75, 19.9, wz, 2.0, 3.6, 0.55, face_axis="X", mat_frame=1, mat_glass=3)

    # Tall West Gothic Corner Turret & Pointed Spire (X = -15.8, Z = -37.2, Y = 4..41m!)
    add_cylinder_t(bm_w, -15.8, 17.5, -37.2, 3.6, 3.4, 27.0, segs=8, mat_idx=0)
    # Stone machicolation / parapet crown ring
    add_cylinder_t(bm_w, -15.8, 30.8, -37.2, 3.9, 4.1, 1.8, segs=8, mat_idx=1)
    # Crenellations around turret top
    for k in range(8):
        a = k * (math.pi / 4.0)
        add_box_t(
            bm_w,
            -15.8 + math.cos(a) * 3.85,
            32.1,
            -37.2 + math.sin(a) * 3.85,
            1.1,
            1.1,
            0.7,
            rot_y=-a - math.pi * 0.5,
            bevel=0.04,
            mat_idx=1,
        )
    # Pointed oxidized-copper conical spire roof + finial
    add_cylinder_t(bm_w, -15.8, 36.8, -37.2, 3.85, 0.25, 10.5, segs=8, mat_idx=2)
    add_cylinder_t(bm_w, -15.8, 43.2, -37.2, 0.14, 0.04, 3.0, segs=8, mat_idx=4)
    # Warm glowing lancet windows around turret
    for k in range(4):
        a = k * (math.pi * 0.5) + math.pi * 0.25
        add_box_t(
            bm_w,
            -15.8 + math.cos(a) * 3.45,
            26.5,
            -37.2 + math.sin(a) * 3.45,
            0.9,
            3.2,
            0.3,
            rot_y=-a - math.pi * 0.5,
            mat_idx=3,
        )

    # Rear-West Stepped Brick Keep Rising into the Central Fracture (Y = 4..36m)
    add_box_t(bm_w, -8.8, 20.0, -47.0, 12.0, 32.0, 14.0, bevel=0.14, mat_idx=0)
    add_box_t(bm_w, -8.8, 35.8, -47.0, 12.6, 0.9, 14.6, bevel=0.08, mat_idx=1)
    # Angled broken oxidized copper roof slab ripping upward on rear keep
    add_box_t(bm_w, -11.5, 37.8, -47.0, 9.5, 0.6, 14.2, rot_z=0.42, bevel=0.06, mat_idx=2)

    finalize_bmesh_object(
        "VIS_Citadel_WestGothic",
        bm_w,
        [pal["west_brick"], pal["west_teal_stone"], pal["west_copper"], pal["warm_window"], pal["west_iron"]],
        smooth=False,
        uv_scale=0.22,
    )

    # ------------------------------------------------------------------
    # 3. EAST HALF & CENTRAL FUSED MONOLITH (Trailer 00:22, 00:33-00:36 Hero!)
    #    Mats: 0=east_champagne, 1=east_alabaster, 2=east_gold, 3=east_tech_slate, 4=cyan_glow, 5=gold_glow
    # ------------------------------------------------------------------
    bm_e = bmesh.new()

    # Main Central-East Brutalist-Futuristic Hero Tower Shaft (X in [-4.5, 10.5], Z in [-48, -31.5], Y=4..42m)
    add_box_t(bm_e, 3.0, 23.0, -39.5, 14.8, 38.0, 16.0, bevel=0.35, mat_idx=0)
    # Outer sleek chamfered alabaster armor cheek-fins framing the hero monolith
    add_box_t(bm_e, -4.4, 24.5, -36.5, 2.2, 41.0, 11.5, bevel=0.25, mat_idx=1)
    add_box_t(bm_e, 10.4, 25.5, -37.5, 2.4, 43.0, 13.0, bevel=0.25, mat_idx=1)

    # ICONIC CANTILEVERED CYAN-LIT GLOWING BALCONY (exact homage to 00:22 & 00:33-00:35!)
    # Boxy futuristic overhang jutting South at X in [-3.8, 9.8], Z in [-33.5, -28.2], Y = 17.5..24.5m
    # Recessed dark cobalt glass interior chamber
    add_box_t(bm_e, 3.0, 21.0, -31.2, 12.2, 5.6, 4.0, mat_idx=3)
    # Outer overhanging shell: top roof, bottom deck, left/right side cheeks
    add_box_t(bm_e, 3.0, 24.2, -30.5, 13.8, 1.15, 5.8, bevel=0.14, mat_idx=1)
    add_box_t(bm_e, 3.0, 17.8, -30.5, 13.8, 1.15, 5.8, bevel=0.14, mat_idx=1)
    add_box_t(bm_e, -3.55, 21.0, -30.5, 1.15, 6.4, 5.8, bevel=0.12, mat_idx=0)
    add_box_t(bm_e, 9.55, 21.0, -30.5, 1.15, 6.4, 5.8, bevel=0.12, mat_idx=0)
    # Glowing electric cyan perimeter trim framing the entire cantilevered balcony lip!
    add_box_t(bm_e, 3.0, 23.62, -27.58, 13.5, 0.24, 0.22, mat_idx=4)
    add_box_t(bm_e, 3.0, 18.38, -27.58, 13.5, 0.24, 0.22, mat_idx=4)
    add_box_t(bm_e, -3.02, 21.0, -27.58, 0.24, 5.4, 0.22, mat_idx=4)
    add_box_t(bm_e, 9.02, 21.0, -27.58, 0.24, 5.4, 0.22, mat_idx=4)
    # Glowing cyan under-soffit light bar beneath balcony
    add_box_t(bm_e, 3.0, 17.20, -29.8, 12.0, 0.16, 0.55, mat_idx=4)

    # 3 ICONIC CIRCULAR RECESSED MEDALLIONS directly beneath the balcony (00:22 & 00:33 homage!)
    for mx in (-0.8, 3.0, 6.8):
        add_cylinder_t(bm_e, mx, 13.8, -31.35, 1.35, 1.35, 0.55, segs=20, rot_x=math.pi * 0.5, mat_idx=2)
        add_cylinder_t(bm_e, mx, 13.8, -31.18, 1.02, 1.02, 0.45, segs=20, rot_x=math.pi * 0.5, mat_idx=3)
        add_cylinder_t(bm_e, mx, 13.8, -31.02, 0.42, 0.42, 0.35, segs=16, rot_x=math.pi * 0.5, mat_idx=4)

    # Hero Recessed Cobalt-Glass Curtain Bays & Vertical Brushed-Gold Ribs above balcony (Y = 25..41m)
    add_box_t(bm_e, 3.0, 32.8, -31.4, 11.4, 15.0, 0.8, mat_idx=3)
    for rx in (-2.2, 0.4, 3.0, 5.6, 8.2):
        add_box_t(bm_e, rx, 32.8, -30.9, 0.42, 15.8, 1.1, bevel=0.06, mat_idx=2)
    # Glowing horizontal gold & cyan accent bands
    add_box_t(bm_e, 3.0, 29.0, -30.9, 12.2, 0.28, 0.45, mat_idx=4)
    add_box_t(bm_e, 3.0, 35.5, -30.9, 12.2, 0.32, 0.45, mat_idx=5)

    # East Sweeping Stepped Wing (X in [9.5, 18.2], Z in [-52, -32], Y = 4..34m)
    add_box_t(bm_e, 14.0, 17.5, -42.0, 8.2, 27.0, 19.0, bevel=0.32, mat_idx=1)
    # Recessed dark-tech glass panels on East facade
    for ez in (-35.5, -42.0, -48.5):
        add_box_t(bm_e, 18.05, 18.5, ez, 0.6, 18.0, 4.2, mat_idx=3)
        add_box_t(bm_e, 18.28, 18.5, ez - 2.25, 0.45, 22.0, 0.42, bevel=0.05, mat_idx=2)
    # Cantilevered East Side Sky-Balcony (Y = 15..16.5m) with cyan neon edge
    add_box_t(bm_e, 18.8, 15.5, -41.5, 3.2, 1.1, 14.5, bevel=0.14, mat_idx=0)
    add_box_t(bm_e, 20.42, 15.5, -41.5, 0.18, 0.26, 14.2, mat_idx=4)
    # Angled sheared golden architectural fin slicing diagonally into the Gothic side!
    add_box_t(bm_e, -2.5, 24.0, -34.0, 2.0, 34.0, 4.2, rot_z=-0.14, bevel=0.16, mat_idx=2)

    # Rear Tallest Futuristic Monolith Core (X in [-2, 12], Z in [-57, -45], Y = 4..48m)
    add_box_t(bm_e, 5.0, 26.0, -51.0, 13.5, 44.0, 11.5, bevel=0.35, mat_idx=0)
    for rx in (0.5, 5.0, 9.5):
        add_box_t(bm_e, rx, 27.0, -56.7, 0.55, 42.0, 0.9, bevel=0.06, mat_idx=2)
    add_box_t(bm_e, 5.0, 32.0, -56.9, 12.0, 0.32, 0.35, mat_idx=4)

    # Central Portal Archway Threshold at Overlook Deck base (X in [-4.5, 4.5], Z = -31.2, Y = 4..12m)
    add_box_t(bm_e, 0.0, 8.2, -31.5, 8.6, 8.2, 1.2, mat_idx=3)
    add_box_t(bm_e, -4.4, 8.2, -31.0, 0.9, 8.6, 1.6, bevel=0.08, mat_idx=2)
    add_box_t(bm_e, 4.4, 8.2, -31.0, 0.9, 8.6, 1.6, bevel=0.08, mat_idx=2)
    add_box_t(bm_e, 0.0, 12.3, -31.0, 9.8, 1.0, 1.8, bevel=0.10, mat_idx=2)
    add_box_t(bm_e, 0.0, 8.0, -30.9, 0.35, 7.6, 0.4, mat_idx=5)

    # ------------------------------------------------------------------
    # 4. CROWNING BLAZING FRACTURE TOP (Y = 34m..54m)
    #    Jagged stepped monolith spires sheared cleanly into the ascending gold light!
    # ------------------------------------------------------------------
    crown_blocks = [
        # (cx, cz, sx, sz, y_bot, y_top, mat_idx)
        (-7.5, -43.5, 5.2, 6.0, 32.0, 42.5, 0),
        (-3.5, -39.5, 4.8, 5.5, 34.0, 46.0, 1),
        (1.2, -37.0, 5.5, 6.2, 36.0, 50.5, 0),
        (6.4, -38.5, 5.0, 5.8, 35.0, 48.0, 1),
        (11.5, -41.0, 4.6, 6.5, 31.0, 43.0, 0),
        (-1.5, -46.5, 6.2, 7.0, 36.0, 53.5, 1),  # Tallest blazing peak -> 53.5m!
        (4.5, -48.5, 5.8, 6.5, 36.0, 54.0, 0),   # Twin peak -> 54.0m!
        (9.8, -49.0, 4.8, 6.0, 34.0, 46.5, 2),
        (-6.2, -50.5, 5.0, 5.8, 32.0, 44.5, 0),
        (2.0, -43.0, 4.2, 5.0, 38.0, 51.8, 2),
        (-0.2, -34.5, 3.6, 4.2, 34.0, 44.0, 2),
        (7.5, -34.0, 3.8, 4.0, 32.0, 41.5, 1),
        (14.2, -45.0, 4.0, 5.5, 29.0, 38.5, 1),
    ]
    for (cx, cz, sx, sz, yb, yt, mi) in crown_blocks:
        h = yt - yb
        add_box_t(bm_e, cx, yb + h * 0.5, cz, sx, h, sz, bevel=0.14, mat_idx=mi)
        # Gleaming gold edge cap rim at fracture top
        add_box_t(bm_e, cx, yt + 0.15, cz, sx * 0.96, 0.35, sz * 0.96, bevel=0.05, mat_idx=5)

    finalize_bmesh_object(
        "VIS_Citadel_EastMonolith",
        bm_e,
        [
            pal["east_champagne"],
            pal["east_alabaster"],
            pal["east_gold"],
            pal["east_tech_slate"],
            pal["cyan_glow"],
            pal["gold_glow"],
        ],
        smooth=False,
        uv_scale=0.22,
    )

    # ------------------------------------------------------------------
    # 5. FX_GoldenCrack_CitadelCrown — Glowing molten crown fracture caps
    # ------------------------------------------------------------------
    bm_gc = bmesh.new()
    for (cx, cz, sx, sz, yb, yt, _) in crown_blocks:
        add_box_t(bm_gc, cx, yt + 0.42, cz, sx * 0.88, 0.45, sz * 0.88, bevel=0.06, mat_idx=0)
    # Jagged vertical molten seam down the center Citadel fracture line (X ~ -3.2, Z = -30.5)
    for k in range(10):
        yk = 10.0 + k * 3.1
        xk = -3.4 + 0.55 * math.sin(k * 1.4)
        add_box_t(bm_gc, xk, yk, -30.6, 0.48, 3.2, 0.55, rot_z=0.18 * math.cos(k), mat_idx=0)
    finalize_bmesh_object("FX_GoldenCrack_CitadelCrown", bm_gc, [pal["gold_glow"]], smooth=False, uv_scale=0.3)

    # ------------------------------------------------------------------
    # 6. FX_EnergyCurtain_Citadel_* — Towering Vertical Ascending Golden Curtains (Y = 36m..78m!)
    #    Multiple layered vertical planes with EXACT V=0 (base) -> V=1 (top) UVs for @fx-env's shader!
    # ------------------------------------------------------------------
    curtain_specs = [
        # (name, x0, z0, x1, z1, y_bot, y_top)
        ("FrontMain", -8.5, -35.0, 10.5, -34.2, 36.0, 76.0),
        ("CenterHero", -6.5, -41.5, 11.5, -41.0, 39.0, 78.0),
        ("RearPeak", -7.0, -49.5, 11.0, -49.0, 38.0, 77.0),
        ("CrossWest", -6.8, -34.0, -6.2, -51.0, 34.0, 72.0),
        ("CrossCenter", 1.8, -33.5, 2.2, -52.0, 38.0, 78.0),
        ("CrossEast", 9.8, -34.5, 10.5, -51.5, 35.0, 73.0),
        ("DiagA", -9.5, -36.5, 12.5, -48.5, 36.0, 75.0),
        ("DiagB", -8.0, -50.5, 11.5, -35.5, 36.0, 74.0),
    ]
    for cname, x0, z0, x1, z1, y_bot, y_top in curtain_specs:
        bm_c = bmesh.new()
        uv_layer = bm_c.loops.layers.uv.verify()
        segs_u = 8
        segs_v = 4
        grid = []
        for iv in range(segs_v + 1):
            tv = iv / segs_v
            row = []
            for iu in range(segs_u + 1):
                tu = iu / segs_u
                px = x0 + (x1 - x0) * tu
                pz = z0 + (z1 - z0) * tu
                # Jagged stepped bottom edge matching fractured skyline silhouette!
                jag_bot = y_bot + 3.2 * math.sin(iu * 1.7 + x0) + 1.5 * math.cos(iu * 3.1)
                jag_top = y_top - 4.0 * abs(tu - 0.5) * 2.0 + 1.8 * math.sin(iu * 2.3)
                py = jag_bot + (jag_top - jag_bot) * tv
                row.append((bm_c.verts.new(t2b(px, py, pz)), tu, tv))
            grid.append(row)
        for iv in range(segs_v):
            for iu in range(segs_u):
                v00, u0, vv0 = grid[iv][iu]
                v10, u1, _ = grid[iv][iu + 1]
                v11, _, vv1 = grid[iv + 1][iu + 1]
                v01, _, _ = grid[iv + 1][iu]
                f = bm_c.faces.new((v00, v10, v11, v01))
                f.material_index = 0
                f.loops[0][uv_layer].uv = (u0, vv0)
                f.loops[1][uv_layer].uv = (u1, vv0)
                f.loops[2][uv_layer].uv = (u1, vv1)
                f.loops[3][uv_layer].uv = (u0, vv1)
        finalize_bmesh_object(
            f"FX_EnergyCurtain_Citadel_{cname}",
            bm_c,
            [pal["energy_curtain"]],
            smooth=False,
            preserve_uvs=True,
            skip_recalc=True,
        )

    # ------------------------------------------------------------------
    # 7. FX_VioletRift_Citadel* — Crackling Violet Rift Energy Veils on West Fortress
    # ------------------------------------------------------------------
    violet_specs = [
        ("RoofFront", -17.5, -31.2, -4.5, -31.8, 22.0, 31.5),
        ("RoofWest", -17.8, -32.0, -17.4, -52.0, 21.5, 31.0),
        ("TurretTear", -18.5, -35.5, -12.2, -39.5, 29.0, 40.5),
        ("KeepFracture", -14.5, -45.0, -3.5, -47.0, 31.0, 42.5),
    ]
    for vname, x0, z0, x1, z1, y_bot, y_top in violet_specs:
        bm_v = bmesh.new()
        uv_layer = bm_v.loops.layers.uv.verify()
        segs_u = 8
        row_b = []
        row_t = []
        for iu in range(segs_u + 1):
            tu = iu / segs_u
            px = x0 + (x1 - x0) * tu
            pz = z0 + (z1 - z0) * tu + 0.65 * math.sin(iu * 2.1)
            yb = y_bot + 1.8 * math.sin(iu * 1.9)
            yt = y_top + 2.4 * math.cos(iu * 2.5)
            row_b.append((bm_v.verts.new(t2b(px, yb, pz)), tu))
            row_t.append((bm_v.verts.new(t2b(px, yt, pz)), tu))
        for iu in range(segs_u):
            v00, u0 = row_b[iu]
            v10, u1 = row_b[iu + 1]
            v11, _ = row_t[iu + 1]
            v01, _ = row_t[iu]
            f = bm_v.faces.new((v00, v10, v11, v01))
            f.material_index = 0
            f.loops[0][uv_layer].uv = (u0, 0.0)
            f.loops[1][uv_layer].uv = (u1, 0.0)
            f.loops[2][uv_layer].uv = (u1, 1.0)
            f.loops[3][uv_layer].uv = (u0, 1.0)
        finalize_bmesh_object(
            f"FX_VioletRift_Citadel_{vname}",
            bm_v,
            [pal["violet_glow"]],
            smooth=False,
            preserve_uvs=True,
            skip_recalc=True,
        )

    # ------------------------------------------------------------------
    # 8. Hovering Shattered Debris Chunks (FX_FloatingShard_West* & FX_FloatingShard_Gold*)
    # ------------------------------------------------------------------
    rng = random.Random(707)
    # 12 West Gothic fractured copper roof & brick shards
    for i in range(12):
        tx = rng.uniform(-19.5, -5.5)
        ty = rng.uniform(25.5, 43.0)
        tz = rng.uniform(-53.0, -30.5)
        sx = rng.uniform(1.4, 3.2)
        sy = rng.uniform(0.55, 1.45)
        sz = rng.uniform(1.2, 2.8)
        rot = (rng.uniform(-0.5, 0.5), rng.uniform(-3.14, 3.14), rng.uniform(-0.5, 0.5))
        mat = pal["west_copper"] if i % 2 == 0 else pal["west_brick"]
        add_floating_shard(f"FX_FloatingShard_West_{i:02d}", tx, ty, tz, sx, sy, sz, rot, mat, seed=100 + i)

    # 14 East/Crown blazing shattered golden & alabaster monolith blocks
    for i in range(14):
        tx = rng.uniform(-8.0, 16.5)
        ty = rng.uniform(43.0, 65.0)
        tz = rng.uniform(-54.0, -32.0)
        sx = rng.uniform(1.1, 2.8)
        sy = rng.uniform(0.8, 2.4)
        sz = rng.uniform(1.1, 2.6)
        rot = (rng.uniform(-0.6, 0.6), rng.uniform(-3.14, 3.14), rng.uniform(-0.6, 0.6))
        mat = pal["east_gold_bright"] if i % 2 == 0 else pal["east_alabaster"]
        add_floating_shard(f"FX_FloatingShard_Gold_{i:02d}", tx, ty, tz, sx, sy, sz, rot, mat, seed=200 + i)


def main():
    clear_scene()
    pal = get_palette()
    build_overlook_terrace(pal)
    build_citadel_spire(pal)
    export_glb("incursion_citadel.glb")


if __name__ == "__main__":
    main()
