"""
Generate /home/saint/playground/sk8r/public/assets/center/highway_ribbon.glb

North Fractured Rollercoaster Sky-Highway (Nightcrawler Trailer Homage!):
- Continuous, wide (9.0m), buttery-smooth elevated ribbon highway (COL_HighwayDeck):
  * Connects flush to West Manor Rooftop at (-62, 16.0, -24)
  * (-56, 18.5, -52) -> (-32, 22.0, -78) -> (0, 18.0, -88) [Colossal Fractured Archway]
  * -> (34, 21.0, -76) -> (56, 16.5, -50) -> lands cleanly onto East Golden Dome Upper Terrace at (62, 12.0, -22)
- Plus smooth wide (7.5m) return descent ramp (COL_HighwayReturnRamp) spiraling gently from
  (60, 12.0, -18) through (54, 12.0, -14) smoothly down to ground level (42, 0.0, 4)!
- Fractured asphalt/concrete West half morphing into sleek white-and-gold futuristic skyway East half,
  low chamfered curb bumpers, glowing cyan/gold speed boost strips embedded in deck,
  underside support piers/struts, Colossal Fractured Incursion Archway at (0, 18, -88),
  and hovering broken rebar/concrete/gold floating edge debris (FX_FloatingShard_Hwy*).
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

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


def eval_catmull_rom_chain(ctrl_pts, n_samples, alpha=0.5):
    """
    Evaluate a smooth centripetal Catmull-Rom spline passing EXACTLY through all ctrl_pts.
    Returns list of (pos_vec3, tangent_vec3, t_global) in Three.js coordinates.
    """
    pts = [Vector(p) for p in ctrl_pts]
    # Extrapolate phantom start/end points for clean end tangents
    p_start = pts[0] + (pts[0] - pts[1])
    p_end = pts[-1] + (pts[-1] - pts[-2])
    ext = [p_start] + pts + [p_end]

    n_segs = len(pts) - 1

    def cr_segment(p0, p1, p2, p3, u):
        def tj(ti, pa, pb):
            d = (pb - pa).length
            return ti + max(d, 1e-4) ** alpha

        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        t = t1 + (t2 - t1) * u

        def lerp_pt(va, vb, ta, tb, tv):
            if abs(tb - ta) < 1e-6:
                return va.copy()
            return ((tb - tv) / (tb - ta)) * va + ((tv - ta) / (tb - ta)) * vb

        a1 = lerp_pt(p0, p1, t0, t1, t)
        a2 = lerp_pt(p1, p2, t1, t2, t)
        a3 = lerp_pt(p2, p3, t2, t3, t)
        b1 = lerp_pt(a1, a2, t0, t2, t)
        b2 = lerp_pt(a2, a3, t1, t3, t)
        return lerp_pt(b1, b2, t1, t2, t)

    # First compute dense arc-length table for uniform spacing
    dense = []
    per_seg = 40
    for s in range(n_segs):
        p0, p1, p2, p3 = ext[s], ext[s + 1], ext[s + 2], ext[s + 3]
        for k in range(per_seg):
            u = k / per_seg
            dense.append(cr_segment(p0, p1, p2, p3, u))
    dense.append(pts[-1].copy())

    cum_len = [0.0]
    for i in range(1, len(dense)):
        cum_len.append(cum_len[-1] + (dense[i] - dense[i - 1]).length)
    total_len = cum_len[-1]

    # Resample uniformly by arc length
    out_pts = []
    idx = 0
    for i in range(n_samples + 1):
        target = total_len * (i / n_samples)
        while idx < len(cum_len) - 2 and cum_len[idx + 1] < target:
            idx += 1
        d0, d1 = cum_len[idx], cum_len[idx + 1]
        frac = 0.0 if (d1 - d0) < 1e-6 else (target - d0) / (d1 - d0)
        p = dense[idx].lerp(dense[idx + 1], frac)
        out_pts.append(p)

    # Compute smooth tangents
    results = []
    for i in range(n_samples + 1):
        if i == 0:
            tang = (out_pts[1] - out_pts[0]).normalized()
        elif i == n_samples:
            tang = (out_pts[-1] - out_pts[-2]).normalized()
        else:
            tang = (out_pts[i + 1] - out_pts[i - 1]).normalized()
        results.append((out_pts[i], tang, i / n_samples))
    return results


def compute_ribbon_frame(tang, bank_rad=0.0):
    """
    Compute orthonormal (right, up, forward) frame in Three.js coordinates (+Y up)
    given forward tangent and subtle banking roll angle (radians).
    """
    world_up = Vector((0.0, 1.0, 0.0))
    right = tang.cross(world_up)
    if right.length < 1e-5:
        right = Vector((1.0, 0.0, 0.0))
    else:
        right.normalize()
    up = right.cross(tang).normalized()
    if abs(bank_rad) > 1e-5:
        cb, sb = math.cos(bank_rad), math.sin(bank_rad)
        r_new = right * cb + up * sb
        u_new = -right * sb + up * cb
        return r_new.normalized(), u_new.normalized()
    return right, up


def build_swept_road_mesh(
    name,
    samples,
    half_width,
    bank_fn,
    materials,
    split_x_dual=True,
    curb_h=0.40,
    curb_w=0.55,
    deck_depth=1.25,
    start_ramp_taper=False,
    end_ramp_taper=False,
):
    """
    Sweep a watertight smooth box-girder road cross-section with low chamfered curb bumpers
    along `samples` (list of (pos_t, tang_t, t_global)).
    Returns (obj, frame_list) where frame_list holds (pos, right, up, tang, t_global) for detailing.
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()

    # Cross-section profile points in local (r_offset, u_offset) going CCW looking along +tang:
    # Let's order points carefully so outward normals point UP on the riding deck and OUTWARD on sides/bottom!
    # Riding deck surface: from left inner curb edge (-hw) to center (0) to right inner curb edge (+hw)
    # Wait: let's list 12 cross-section points around the closed perimeter:
    #   0: (-hw, 0.0)                      left road edge
    #   1: (0.0, 0.0)                      center road spine (for clean UV & dual-material split!)
    #   2: (+hw, 0.0)                      right road edge
    #   3: (+hw + 0.16, curb_h)            right curb inner bevel top
    #   4: (+hw + curb_w, curb_h)          right curb outer top
    #   5: (+hw + curb_w + 0.12, -0.25)    right fascia outer bevel
    #   6: (+hw * 0.68, -deck_depth)       right underside girder bevel
    #   7: (0.0, -deck_depth - 0.12)       bottom keel center
    #   8: (-hw * 0.68, -deck_depth)       left underside girder bevel
    #   9: (-hw - curb_w - 0.12, -0.25)    left fascia outer bevel
    #  10: (-hw - curb_w, curb_h)          left curb outer top
    #  11: (-hw - 0.16, curb_h)            left curb inner bevel top
    hw = half_width
    rings = []
    frames = []
    arc_v = 0.0
    prev_pos = None

    for idx, (pos, tang, t) in enumerate(samples):
        if prev_pos is not None:
            arc_v += (pos - prev_pos).length
        prev_pos = pos

        bank = bank_fn(t)
        right, up = compute_ribbon_frame(tang, bank)
        frames.append((pos, right, up, tang, t, arc_v))

        # Optional curb & underside depth taper at ground landing ends so skater never hits a vertical step!
        c_scale = 1.0
        d_scale = 1.0
        if start_ramp_taper and t < 0.08:
            c_scale = t / 0.08
            d_scale = 0.25 + 0.75 * c_scale
        if end_ramp_taper and t > 0.88:
            c_scale = max(0.0, (1.0 - t) / 0.12)
            d_scale = 0.08 + 0.92 * c_scale

        ch = curb_h * c_scale
        dd = deck_depth * d_scale

        prof = [
            (-hw, 0.0),
            (0.0, 0.0),
            (hw, 0.0),
            (hw + 0.18, ch),
            (hw + curb_w, ch),
            (hw + curb_w + 0.12, -0.22 * d_scale),
            (hw * 0.68, -dd),
            (0.0, -dd - 0.10 * d_scale),
            (-hw * 0.68, -dd),
            (-hw - curb_w - 0.12, -0.22 * d_scale),
            (-hw - curb_w, ch),
            (-hw - 0.18, ch),
        ]

        ring_v = []
        for (ro, uo) in prof:
            wp = pos + right * ro + up * uo
            ring_v.append(bm.verts.new(t2b(wp.x, wp.y, wp.z)))
        rings.append((ring_v, arc_v, pos.x))

    # Material mapping:
    # 0=west_asphalt, 1=west_concrete(curb), 2=west_iron(girder),
    # 3=east_alabaster(deck), 4=east_gold(curb), 5=east_champagne(girder)
    n_p = 12
    for i in range(len(rings) - 1):
        r0, v0, x0 = rings[i]
        r1, v1, x1 = rings[i + 1]
        is_east = (0.5 * (x0 + x1) >= 0.0) if split_x_dual else True
        for k in range(n_p):
            kn = (k + 1) % n_p
            # Winding: (r0[k], r1[k], r1[kn], r0[kn])
            f = bm.faces.new((r0[k], r1[k], r1[kn], r0[kn]))
            if k in (0, 1):
                # Riding deck surface
                f.material_index = 3 if is_east else 0
            elif k in (2, 3, 4, 9, 10, 11):
                # Curb bumpers & side fascias
                f.material_index = 4 if is_east else 1
            else:
                # Underside girder belly
                f.material_index = 5 if is_east else 2

            # Clean longitudinal UVs
            u0 = k / n_p * 2.0
            u1 = (k + 1) / n_p * 2.0
            f.loops[0][uv_layer].uv = (u0, v0 * 0.18)
            f.loops[1][uv_layer].uv = (u0, v1 * 0.18)
            f.loops[2][uv_layer].uv = (u1, v1 * 0.18)
            f.loops[3][uv_layer].uv = (u1, v0 * 0.18)

    # Cap start and end cleanly
    try:
        bm.faces.new(list(reversed(rings[0][0]))).material_index = 2
    except ValueError:
        pass
    try:
        bm.faces.new(rings[-1][0]).material_index = 5
    except ValueError:
        pass

    # Recalc outward normals on closed manifold tube, then verify top deck faces point +Z (Blender up)!
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()

    # Check riding deck faces (those with material 0 or 3)
    deck_nz = [f.normal.z for f in bm.faces if f.material_index in (0, 3)]
    if deck_nz and (sum(deck_nz) / len(deck_nz)) < 0.0:
        for f in bm.faces:
            f.normal_flip()
        bm.normal_update()

    obj = finalize_bmesh_object(
        name, bm, materials, smooth=True, preserve_uvs=True, skip_recalc=True
    )
    return obj, frames


def build_highway_and_ramp(pal):
    """Build main North Rollercoaster Highway Deck & East Return Descent Ramp."""
    road_mats = [
        pal["west_asphalt"],
        pal["west_concrete"],
        pal["west_iron"],
        pal["east_alabaster"],
        pal["east_gold"],
        pal["east_champagne"],
    ]

    # EXACT REQUIRED WAYPOINTS
    main_ctrl = [
        (-62.0, 16.0, -24.0),   # West Manor Rooftop Deck flush connection
        (-56.0, 18.5, -52.0),
        (-32.0, 22.0, -78.0),
        (0.0, 18.0, -88.0),     # Colossal Fractured Incursion Archway
        (34.0, 21.0, -76.0),
        (56.0, 16.5, -50.0),
        (62.0, 12.0, -22.0),    # East Golden Dome Upper Terrace flush connection
    ]
    main_samples = eval_catmull_rom_chain(main_ctrl, n_samples=96, alpha=0.5)

    def main_bank(t):
        # Smooth rollercoaster banking inward on the NW & NE sweeping turns; flat (0) at ends & center arch
        # Curves peak around t=0.28 and t=0.72; center arch at t=0.50 is level!
        b1 = math.sin(math.pi * max(0.0, min(1.0, (t - 0.06) / 0.38))) ** 2 * 0.14
        b2 = math.sin(math.pi * max(0.0, min(1.0, (t - 0.56) / 0.38))) ** 2 * 0.14
        return -(b1 + b2)  # Bank inward toward arena center!

    _, main_frames = build_swept_road_mesh(
        "COL_HighwayDeck",
        main_samples,
        half_width=4.5,
        bank_fn=main_bank,
        materials=road_mats,
        split_x_dual=True,
        curb_h=0.40,
        curb_w=0.55,
        deck_depth=1.30,
        start_ramp_taper=True,
        end_ramp_taper=True,
    )

    # ------------------------------------------------------------------
    # Smooth Wide Return Descent Ramp spiraling from Golden Dome Upper Terrace
    # (62, 12, -22) -> (54, 12.0, -14) -> smoothly down to ground (42, 0.0, 4)!
    # ------------------------------------------------------------------
    ramp_ctrl = [
        (61.0, 12.0, -21.0),    # Connects seamlessly right into East Golden Dome terrace / highway end
        (54.0, 12.0, -14.0),    # Exact waypoint from brief
        (50.5, 9.2, -7.5),
        (47.2, 5.2, -2.0),
        (44.2, 1.8, 1.8),
        (42.0, 0.02, 4.0),      # Ground landing!
        (40.2, 0.0, 6.8),       # Smooth horizontal roll-out apron onto plaza Y=0!
    ]
    ramp_samples = eval_catmull_rom_chain(ramp_ctrl, n_samples=48, alpha=0.5)

    _, ramp_frames = build_swept_road_mesh(
        "COL_HighwayReturnRamp",
        ramp_samples,
        half_width=3.6,
        bank_fn=lambda t: -0.05 * math.sin(math.pi * t),
        materials=road_mats,
        split_x_dual=False,  # All East Solar Utopia styling!
        curb_h=0.34,
        curb_w=0.45,
        deck_depth=0.95,
        start_ramp_taper=True,
        end_ramp_taper=True,
    )

    # ------------------------------------------------------------------
    # Glowing Speed Boost Strips & Edge Neon Trim embedded in Highway Deck
    # ------------------------------------------------------------------
    bm_boost = bmesh.new()
    # Mats: 0=cyan_glow, 1=gold_glow, 2=violet_glow
    def add_boost_chevrons(frames, half_w, stride=6):
        for idx in range(3, len(frames) - 3, stride):
            pos, right, up, tang, t, _ = frames[idx]
            is_east = pos.x >= 0.0
            m_i = 1 if is_east else 0
            # Center glowing boost strip aligned to road tangent & up
            for side_sign in (-1.0, 1.0):
                # Angled chevron wings forming a forward-pointing arrow strip
                p_c = pos + up * 0.045
                p_l = p_c + right * (side_sign * 0.20) + tang * 0.85
                p_r = p_c + right * (side_sign * 2.35) - tang * 0.65
                p_r2 = p_r - tang * 0.58
                p_l2 = p_l - tang * 0.58
                v0 = bm_boost.verts.new(t2b(*p_l))
                v1 = bm_boost.verts.new(t2b(*p_r))
                v2 = bm_boost.verts.new(t2b(*p_r2))
                v3 = bm_boost.verts.new(t2b(*p_l2))
                f = bm_boost.faces.new((v0, v1, v2, v3))
                f.material_index = m_i

        # Continuous glowing cyan/violet side edge trim strips along road shoulder
        for side_sign in (-1.0, 1.0):
            for idx in range(len(frames) - 1):
                p0, r0, u0, _, _, _ = frames[idx]
                p1, r1, u1, _, _, _ = frames[idx + 1]
                is_east = 0.5 * (p0.x + p1.x) >= 0.0
                m_edge = 0 if is_east else 2
                off_a = side_sign * (half_w + 0.04)
                off_b = side_sign * (half_w + 0.14)
                q0 = p0 + r0 * off_a + u0 * 0.12
                q1 = p0 + r0 * off_b + u0 * 0.24
                q2 = p1 + r1 * off_b + u1 * 0.24
                q3 = p1 + r1 * off_a + u1 * 0.12
                f = bm_boost.faces.new((
                    bm_boost.verts.new(t2b(*q0)),
                    bm_boost.verts.new(t2b(*q1)),
                    bm_boost.verts.new(t2b(*q2)),
                    bm_boost.verts.new(t2b(*q3)),
                ))
                f.material_index = m_edge

    add_boost_chevrons(main_frames, 4.5, stride=7)
    add_boost_chevrons(ramp_frames, 3.6, stride=6)
    finalize_bmesh_object(
        "VIS_HighwayBoostStrips",
        bm_boost,
        [pal["cyan_glow"], pal["gold_glow"], pal["violet_glow"]],
        smooth=False,
        uv_scale=0.5,
        force_up=True,
    )

    # ------------------------------------------------------------------
    # Underside Support Struts & Dramatic Sculpted Highway Pylons
    # ------------------------------------------------------------------
    bm_sup = bmesh.new()
    # Mats: 0=west_concrete, 1=west_iron, 2=east_alabaster, 3=east_gold, 4=cyan_glow
    support_indices = [12, 24, 36, 60, 72, 84]
    for idx in support_indices:
        pos, right, up, tang, t, _ = main_frames[idx]
        yaw = math.atan2(tang.x, tang.z)
        h_top = pos.y - 1.15
        if h_top < 2.0:
            continue
        if pos.x < 0.0:
            # West: Gothic-industrial concrete & riveted iron double-pier trestle
            for sgn in (-2.5, 2.5):
                px = pos.x + right.x * sgn
                pz = pos.z + right.z * sgn
                add_box_t(bm_sup, px, h_top * 0.5, pz, 1.35, h_top, 1.65, rot_y=yaw, bevel=0.08, mat_idx=0)
                add_box_t(bm_sup, px, 1.0, pz, 2.2, 2.0, 2.5, rot_y=yaw, bevel=0.10, mat_idx=0)
            # Cross-beam cap & steel X-brace beneath road deck
            add_box_t(bm_sup, pos.x, h_top - 0.6, pos.z, 8.2, 1.25, 1.9, rot_y=yaw, bevel=0.08, mat_idx=1)
            add_box_t(bm_sup, pos.x, h_top * 0.52, pos.z, 5.2, 0.85, 0.85, rot_y=yaw, mat_idx=1)
        else:
            # East: Sleek Y-shaped curved Utopian alabaster & brushed-gold skyway pylon!
            add_box_t(bm_sup, pos.x, h_top * 0.36, pos.z, 2.2, h_top * 0.72, 2.4, rot_y=yaw, bevel=0.22, mat_idx=2)
            add_box_t(bm_sup, pos.x, 1.1, pos.z, 3.4, 2.2, 3.4, rot_y=yaw, bevel=0.22, mat_idx=3)
            # Flared upper Y-arms cradling the highway deck
            for sgn in (-1.0, 1.0):
                arm_x = pos.x + right.x * sgn * 1.9
                arm_z = pos.z + right.z * sgn * 1.9
                add_box_t(
                    bm_sup,
                    arm_x,
                    h_top * 0.84,
                    arm_z,
                    1.35,
                    h_top * 0.36,
                    1.8,
                    rot_y=yaw,
                    rot_z=-sgn * 0.42,
                    bevel=0.14,
                    mat_idx=2,
                )
            # Gold collar & glowing cyan light stripe
            add_box_t(bm_sup, pos.x, h_top - 0.45, pos.z, 8.0, 0.85, 1.8, rot_y=yaw, bevel=0.10, mat_idx=3)
            add_box_t(bm_sup, pos.x, h_top * 0.45, pos.z, 2.38, h_top * 0.55, 0.25, rot_y=yaw, mat_idx=4)

    # Support struts for the East Return Descent Ramp
    for idx in (12, 22, 32):
        pos, right, up, tang, _, _ = ramp_frames[idx]
        h_top = pos.y - 0.85
        if h_top > 1.5:
            yaw = math.atan2(tang.x, tang.z)
            add_box_t(bm_sup, pos.x, h_top * 0.5, pos.z, 1.6, h_top, 1.8, rot_y=yaw, bevel=0.18, mat_idx=2)
            add_box_t(bm_sup, pos.x, h_top - 0.3, pos.z, 6.2, 0.65, 1.4, rot_y=yaw, bevel=0.08, mat_idx=3)

    finalize_bmesh_object(
        "VIS_HighwaySupports",
        bm_sup,
        [pal["west_concrete"], pal["west_iron"], pal["east_alabaster"], pal["east_gold"], pal["cyan_glow"]],
        smooth=False,
        uv_scale=0.22,
    )

    # ------------------------------------------------------------------
    # Hovering Broken Rebar / Concrete / Gold Edge Debris (FX_FloatingShard_Hwy*)
    # ------------------------------------------------------------------
    rng = random.Random(909)
    shard_indices = [8, 16, 22, 30, 38, 44, 48, 52, 58, 66, 74, 82, 88]
    for i, f_idx in enumerate(shard_indices):
        pos, right, up, tang, _, _ = main_frames[f_idx]
        side = -1.0 if (i % 2 == 0) else 1.0
        dist = rng.uniform(5.6, 8.2)
        h_off = rng.uniform(-1.2, 3.2)
        sp = pos + right * (side * dist) + up * h_off
        sx = rng.uniform(1.0, 2.6)
        sy = rng.uniform(0.45, 1.2)
        sz = rng.uniform(1.0, 2.4)
        rot = (rng.uniform(-0.6, 0.6), rng.uniform(-3.14, 3.14), rng.uniform(-0.6, 0.6))
        mat = pal["west_concrete"] if pos.x < 0.0 else pal["east_gold_bright"]
        add_floating_shard(f"FX_FloatingShard_Hwy_{i:02d}", sp.x, sp.y, sp.z, sx, sy, sz, rot, mat, seed=300 + i)

    return main_frames


def build_colossal_incursion_archway(pal):
    """
    Build the Colossal Fractured Incursion Archway framing the highway at (0, 18.0, -88.0):
    - West Half (X < 0): Monumental gothic stone & brick pier + ribbed arched stone span + buttresses
    - East Half (X > 0): Soaring futuristic alabaster & burnished-gold ring arch with glowing cyan conduits
    - Crown Energy Bridge: FX_EnergyCurtain_HwyArch, FX_GoldenCrack_HwyArch, FX_VioletRift_HwyArch
    """
    az = -88.0
    road_y = 18.0

    # ------------------------------------------------------------------
    # West Half — Gothic Stone & Terracotta Brick Arch Pier (X in [-18, -1])
    # ------------------------------------------------------------------
    bm_aw = bmesh.new()
    # Massive West pier tower rising from Y=0 to Y=34m at X=-11.5, Z=-88
    add_box_t(bm_aw, -11.5, 17.0, az, 5.4, 34.0, 6.8, bevel=0.18, mat_idx=0)
    # Stone plinth & carved cornice moldings
    add_box_t(bm_aw, -11.5, 2.0, az, 7.2, 4.0, 8.4, bevel=0.16, mat_idx=1)
    for yc in (12.0, 20.0, 28.0, 33.8):
        add_box_t(bm_aw, -11.5, yc, az, 6.2, 0.85, 7.6, bevel=0.08, mat_idx=1)
    # Flying outer gothic buttress fin at X=-15.5
    add_box_t(bm_aw, -15.4, 11.5, az, 2.8, 23.0, 4.2, bevel=0.12, mat_idx=1)
    add_box_t(bm_aw, -14.2, 23.5, az, 5.6, 1.8, 2.8, rot_z=0.58, bevel=0.08, mat_idx=1)
    # Pointed oxidized-copper turret pinnacle atop West arch pier (Y=34..43m)
    add_cylinder_t(bm_aw, -11.5, 38.5, az, 3.4, 0.25, 9.2, segs=6, mat_idx=2)

    # Sweeping Gothic Ribbed Arch Arm curving from (-10.5, 24.0) up & inward to fractured crown (-1.2, 36.5)
    n_arch = 12
    for i in range(n_arch):
        t0 = i / n_arch
        t1 = (i + 1) / n_arch
        tm = 0.5 * (t0 + t1)
        ang = math.pi * (1.0 - 0.44 * tm)  # 180 deg -> ~100 deg (stops just before X=0 fracture!)
        r_a = 12.2
        px = 0.8 + math.cos(ang) * r_a
        py = road_y + 6.5 + math.sin(ang) * r_a * 1.05
        tangent_ang = ang - math.pi * 0.5
        seg_len = (r_a * 0.44 * math.pi / n_arch) * 1.18
        add_box_t(bm_aw, px, py, az, 2.6, seg_len, 4.8, rot_z=tangent_ang + math.pi * 0.5, bevel=0.10, mat_idx=1)
        # Decorative protruding stone voussoir ribs every other block
        if i % 2 == 0:
            add_box_t(bm_aw, px, py, az, 3.05, seg_len * 0.45, 5.4, rot_z=tangent_ang + math.pi * 0.5, bevel=0.06, mat_idx=0)

    finalize_bmesh_object(
        "VIS_HighwayArch_WestGothic",
        bm_aw,
        [pal["west_brick"], pal["west_teal_stone"], pal["west_copper"]],
        smooth=False,
        uv_scale=0.22,
    )

    # ------------------------------------------------------------------
    # East Half — Futuristic Alabaster & Gleaming Golden Ring Arch (X in [+1, +18])
    # ------------------------------------------------------------------
    bm_ae = bmesh.new()
    # Sleek tapered sculptural East pylon rising from Y=0 to Y=27m at X=+11.5
    add_box_t(bm_ae, 11.8, 13.5, az, 4.6, 27.0, 6.2, bevel=0.35, mat_idx=0)
    add_box_t(bm_ae, 11.8, 2.0, az, 6.8, 4.0, 8.0, bevel=0.30, mat_idx=1)
    # Sweeping vertical gold rib & cyan neon conduit along pylon
    add_box_t(bm_ae, 9.45, 14.5, az, 0.55, 25.0, 2.8, bevel=0.08, mat_idx=2)
    add_box_t(bm_ae, 9.20, 14.5, az, 0.22, 23.0, 0.55, mat_idx=3)
    # Outer sleek parabolic aerodynamic fin
    add_box_t(bm_ae, 15.2, 14.0, az, 2.4, 24.0, 3.8, rot_z=0.14, bevel=0.25, mat_idx=1)

    # Soaring Futuristic Concentric Golden Ring Arch curving from (+11.5, 24) up to fractured crown (+1.2, 38.5)
    n_ring = 16
    for i in range(n_ring):
        tm = (i + 0.5) / n_ring
        ang = 0.0 + (math.pi * 0.46) * tm  # 0 deg -> ~83 deg
        r_inner = 11.8
        r_outer = 14.6
        seg_in = (r_inner * 0.46 * math.pi / n_ring) * 1.15
        seg_out = (r_outer * 0.46 * math.pi / n_ring) * 1.15
        # Main alabaster swept arc
        px = -0.6 + math.cos(ang) * r_inner
        py = road_y + 6.5 + math.sin(ang) * r_inner * 1.12
        add_box_t(bm_ae, px, py, az, 2.2, seg_in, 4.4, rot_z=ang, bevel=0.14, mat_idx=0)
        # Outer gleaming golden halo arc floating slightly above!
        ox = -0.6 + math.cos(ang) * r_outer
        oy = road_y + 6.5 + math.sin(ang) * r_outer * 1.15
        add_box_t(bm_ae, ox, oy, az, 1.1, seg_out, 2.2, rot_z=ang, bevel=0.10, mat_idx=2)
        # Glowing cyan inner-arch light ribbon
        cx = -0.6 + math.cos(ang) * (r_inner - 1.15)
        cy = road_y + 6.5 + math.sin(ang) * (r_inner - 1.15) * 1.12
        add_box_t(bm_ae, cx, cy, az, 0.35, seg_in * 1.05, 0.9, rot_z=ang, mat_idx=3)

    finalize_bmesh_object(
        "VIS_HighwayArch_EastGoldRing",
        bm_ae,
        [pal["east_alabaster"], pal["east_champagne"], pal["east_gold"], pal["cyan_glow"]],
        smooth=False,
        uv_scale=0.22,
    )

    # ------------------------------------------------------------------
    # Energy Fracture Bridging the Arch Crown (FX_EnergyCurtain_HwyArch, FX_GoldenCrack, FX_VioletRift)
    # ------------------------------------------------------------------
    bm_curt = bmesh.new()
    uv_l = bm_curt.loops.layers.uv.verify()
    # Two crossed glowing golden ascending energy curtains rising from crown (Y=33..52m)
    for (x0, z0, x1, z1) in [(-4.2, az, 4.2, az), (0.0, az - 3.6, 0.0, az + 3.6)]:
        v0 = bm_curt.verts.new(t2b(x0, 32.5, z0))
        v1 = bm_curt.verts.new(t2b(x1, 32.5, z1))
        v2 = bm_curt.verts.new(t2b(x1 * 0.75, 52.0, z1))
        v3 = bm_curt.verts.new(t2b(x0 * 0.75, 52.0, z0))
        f = bm_curt.faces.new((v0, v1, v2, v3))
        f.material_index = 0
        f.loops[0][uv_l].uv = (0.0, 0.0)
        f.loops[1][uv_l].uv = (1.0, 0.0)
        f.loops[2][uv_l].uv = (1.0, 1.0)
        f.loops[3][uv_l].uv = (0.0, 1.0)
    finalize_bmesh_object(
        "FX_EnergyCurtain_HwyArch", bm_curt, [pal["energy_curtain"]], smooth=False, preserve_uvs=True, skip_recalc=True
    )

    # Violet rift crackling along West fractured arch lip
    bm_vr = bmesh.new()
    add_box_t(bm_vr, -1.6, 36.2, az, 2.2, 4.2, 4.8, rot_z=0.35, bevel=0.08, mat_idx=0)
    finalize_bmesh_object("FX_VioletRift_HwyArch", bm_vr, [pal["violet_glow"]], smooth=False, uv_scale=0.4)

    # Golden crack glowing along East fractured arch lip + highway center seam line
    bm_gc = bmesh.new()
    add_box_t(bm_gc, 1.4, 37.5, az, 2.2, 4.4, 4.4, rot_z=-0.28, bevel=0.08, mat_idx=0)
    # Glowing dimensional seam slashing right across the highway road deck at X=0, Z=-88!
    add_box_t(bm_gc, 0.0, road_y + 0.06, az, 0.55, 0.10, 9.4, rot_y=0.18, mat_idx=0)
    finalize_bmesh_object("FX_GoldenCrack_HwyArch", bm_gc, [pal["gold_glow"]], smooth=False, uv_scale=0.4)

    # Solid base pier colliders so skaters can't pass through the massive archway piers
    bm_ac = bmesh.new()
    add_box_t(bm_ac, -11.5, 17.0, az, 5.8, 34.0, 7.2, mat_idx=0)
    add_box_t(bm_ac, 11.8, 13.5, az, 5.0, 27.0, 6.6, mat_idx=0)
    finalize_bmesh_object("COL_ONLY_HighwayArchPiers", bm_ac, [pal["collider_only"]], smooth=False, uv_scale=0.2)


def main():
    clear_scene()
    pal = get_palette()
    build_highway_and_ramp(pal)
    build_colossal_incursion_archway(pal)
    export_glb("highway_ribbon.glb")


if __name__ == "__main__":
    main()
