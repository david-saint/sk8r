"""
Build & export AERO (Switchable Hero — Twin-Tailed Fox Sky-Skater)
and SOLAR-GLIDE (Aero's Kinetic Skateboard)
into /home/saint/playground/sk8r/public/assets/characters/.

Run: /usr/bin/blender --background --python /home/saint/playground/sk8r/blender/characters/build_aero.py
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

from char_utils import (
    clear_scene,
    make_material,
    create_mesh_from_bmesh,
    eval_catmull_rom,
    compute_bishop_frames,
    create_lofted_tube,
    create_sculpted_sphere,
    create_cylinder,
    create_pointed_ear,
    create_speed_sneaker,
    create_gloved_hand,
    create_empty_node,
    join_into_pivot_node,
    ground_root_children,
    print_scene_summary,
    export_glb,
)
from build_volt import build_kinetic_skateboard

OUT_DIR = '/home/saint/playground/sk8r/public/assets/characters'


def build_aero_materials():
    return {
        'amber': make_material('Aero_AmberFur', '#f5a425', roughness=0.44, metallic=0.02, clearcoat=0.10, clearcoat_roughness=0.40),
        'cream': make_material('Aero_CreamWhite', '#fffaf0', roughness=0.42, metallic=0.0),
        'white': make_material('Aero_GlossWhite', '#f7f9fc', roughness=0.26, metallic=0.0, clearcoat=0.20, clearcoat_roughness=0.20),
        'red': make_material('Aero_SpeedRed', '#e3222d', roughness=0.24, metallic=0.05, clearcoat=0.48, clearcoat_roughness=0.14),
        'gold': make_material('Aero_BrushedGold', '#f0bc3a', roughness=0.22, metallic=0.90, clearcoat=0.22),
        'sky_blue': make_material('Aero_SkyBlueIris', '#2eb8ff', roughness=0.10, metallic=0.0, emission_hex='#2eb8ff', emission_strength=0.50, clearcoat=0.72),
        'cyan_glow': make_material('Aero_JetCyanGlow', '#00d8ff', roughness=0.08, metallic=0.10, emission_hex='#38f2ff', emission_strength=2.8, clearcoat=0.55),
        'black_gloss': make_material('Aero_BlackGloss', '#0c0e14', roughness=0.10, metallic=0.08, clearcoat=0.88, clearcoat_roughness=0.08),
        'mouth_dark': make_material('Aero_MouthDark', '#2b1316', roughness=0.55, metallic=0.0),
        'tongue': make_material('Aero_MouthPink', '#ef6c7e', roughness=0.42, metallic=0.0),
        'sole': make_material('Aero_SoleGrey', '#3d424f', roughness=0.72, metallic=0.05),
        'sole_rib': make_material('Aero_SoleRib', '#252933', roughness=0.80, metallic=0.05),
    }


def create_fluffy_fox_tail(name, ctrl_pts, mat_amber, mat_cream, segments=16):
    """
    Sculpt a plush teardrop-shaped curving fox tail with a TRUE GEOMETRIC 3D SAWTOOTH/ZIGZAG
    vertex ring seamlessly transitioning golden-amber fur into crisp creamy-white fluffy tip!
    Zero blocky quad transitions — razor-clean Sega/Pixar silhouette from every angle!
    """
    dense = eval_catmull_rom(ctrl_pts, samples_per_seg=8)
    dense_pts = [s[0] for s in dense]
    dense_frames = compute_bishop_frames(dense_pts, initial_up=Vector((0, 0, 1)))
    n_d = len(dense)

    def sample_curve(u_param):
        """Interpolate (pos, ru, rv, tan, u_axis, v_axis) at continuous u_param in [0, 1]."""
        u_clamped = max(0.0, min(1.0, u_param))
        f_idx = u_clamped * (n_d - 1)
        i0 = min(n_d - 2, int(f_idx))
        i1 = i0 + 1
        frac = f_idx - i0
        p0, ru0, rv0 = dense[i0]
        p1, ru1, rv1 = dense[i1]
        t0, u0, v0 = dense_frames[i0]
        t1, u1, v1 = dense_frames[i1]
        pos = p0.lerp(p1, frac)
        ru = ru0 + (ru1 - ru0) * frac
        rv = rv0 + (rv1 - rv0) * frac
        tan = t0.lerp(t1, frac).normalized()
        ua = u0.lerp(u1, frac).normalized()
        va = tan.cross(ua).normalized()
        return pos, ru, rv, tan, ua, va

    bm = bmesh.new()

    def make_ring_at(u_fn, radial_boost_fn=None):
        ring = []
        for s in range(segments):
            th = (2.0 * math.pi * s) / segments
            u_val = u_fn(s, th)
            pos, ru, rv, _, ua, va = sample_curve(u_val)
            boost = radial_boost_fn(s, th) if radial_boost_fn else 1.0
            fluff = 1.0 + 0.03 * math.sin(th * 4.0)
            cu = math.cos(th) * ru * fluff * boost
            cv = math.sin(th) * rv * fluff * boost
            ring.append(bm.verts.new(pos + ua * cu + va * cv))
        return ring

    # Amber rings up to seam
    amber_u = [0.00, 0.14, 0.28, 0.42, 0.51]
    rings = [make_ring_at(lambda s, th, u=u: u) for u in amber_u]

    # CRISP 3D GEOMETRIC ZIGZAG FUR CROWN RING!
    # Alternating vertices spike cleanly between u = 0.54 (valleys) and u = 0.67 (fur peaks)
    # with subtle 1.04x fluff lift on the fur tips for tactile 3D silhouette!
    zig_ring = make_ring_at(
        lambda s, th: 0.675 if (s % 2 == 1) else 0.545,
        radial_boost_fn=lambda s, th: 1.035 if (s % 2 == 1) else 1.0,
    )
    rings.append(zig_ring)
    zig_idx = len(rings) - 1

    # Creamy-white fluffy tip rings from seam to pointed tip!
    white_u = [0.73, 0.82, 0.91, 0.98]
    for u in white_u:
        rings.append(make_ring_at(lambda s, th, uu=u: uu))

    # Connect rings with crisp material split RIGHT on zig_idx!
    # Material 0 = amber, Material 1 = cream white
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        mat_idx = 1 if i >= zig_idx else 0
        for s in range(segments):
            sn = (s + 1) % segments
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx

    # Rounded start cap (amber)
    p0, ru0, rv0, t0, _, _ = sample_curve(0.0)
    tip_start = bm.verts.new(p0 - t0 * (0.50 * (ru0 + rv0)))
    for s in range(segments):
        sn = (s + 1) % segments
        f = bm.faces.new((rings[0][sn], rings[0][s], tip_start))
        f.material_index = 0

    # Crisp fluffy pointed white tail tip (cream)
    pn, run, rvn, tn, _, _ = sample_curve(1.0)
    tip_end = bm.verts.new(pn + tn * max(0.026, 0.90 * (run + rvn)))
    for s in range(segments):
        sn = (s + 1) % segments
        f = bm.faces.new((rings[-1][s], rings[-1][sn], tip_end))
        f.material_index = 1

    tail_obj = create_mesh_from_bmesh(name, bm, mat=mat_amber, smooth=True)
    tail_obj.data.materials.append(mat_cream)
    return [tail_obj]


def build_aero_skater(filepath):
    clear_scene()
    m = build_aero_materials()

    # Exact anatomical pivots (Blender Z-up, +Y forward, +X right)
    # Standing height ~1.38m
    hips_pivot = Vector((0.0, 0.0, 0.495))
    torso_pivot = Vector((0.0, 0.0, 0.530))
    head_pivot = Vector((0.0, 0.004, 0.825))
    arm_l_pivot = Vector((-0.116, 0.003, 0.768))
    arm_r_pivot = Vector((+0.116, 0.003, 0.768))
    leg_l_pivot = Vector((-0.082, 0.000, 0.495))
    leg_r_pivot = Vector((+0.082, 0.000, 0.495))
    tail_l_pivot = Vector((-0.032, -0.112, 0.535))
    tail_r_pivot = Vector((+0.032, -0.112, 0.535))

    root = create_empty_node('Root', Vector((0, 0, 0)), parent=None)
    hips = create_empty_node('Hips', hips_pivot, parent=root)

    # =========================================================================
    # 1. TORSO (child of Hips)
    # =========================================================================
    torso_parts = []

    def torso_deform(p):
        x, y, z = p.x, p.y, p.z
        taper = 1.0 - 0.16 * z
        x *= taper
        y *= taper
        if z < -0.25:
            x *= 1.06
        y += 0.05 * z
        return Vector((x, y, z))

    torso_parts.append(create_sculpted_sphere(
        'Torso_Body',
        center=Vector((0.0, -0.004, 0.650)),
        radii=(0.120, 0.108, 0.175),
        u_segs=16,
        v_segs=12,
        deform_fn=torso_deform,
        mat=m['amber'],
    ))

    # Creamy-white fluffy chest & belly fur patch
    def belly_deform(p):
        x, y, z = p.x, p.y, p.z
        if y < 0.0:
            y *= 0.22
        x *= (1.0 - 0.10 * z)
        return Vector((x, y, z))

    torso_parts.append(create_sculpted_sphere(
        'Torso_Belly',
        center=Vector((0.0, 0.054, 0.654)),
        radii=(0.084, 0.062, 0.130),
        u_segs=14,
        v_segs=10,
        deform_fn=belly_deform,
        mat=m['cream'],
    ))

    # Flush upward-sweeping fluffy collar fur tufts hugging the collarbone (NOT poking straight out!)
    chest_tufts = [
        (Vector((0.0, 0.084, 0.742)), Vector((0.0, 0.096, 0.806)), 0.025),
        (Vector((-0.036, 0.076, 0.736)), Vector((-0.054, 0.084, 0.794)), 0.021),
        (Vector((+0.036, 0.076, 0.736)), Vector((+0.054, 0.084, 0.794)), 0.021),
    ]
    for ci, (b_p, t_p, rad) in enumerate(chest_tufts):
        torso_parts.append(create_lofted_tube(
            f'Torso_ChestTuft_{ci}',
            [(b_p, rad, rad * 0.65), (b_p.lerp(t_p, 0.55), rad * 0.60, rad * 0.44), (t_p, 0.004, 0.004)],
            segments=7,
            cap_start='dome',
            cap_end='tip',
            mat=m['cream'],
        ))

    # Smooth golden-amber shoulder caps enveloping arm roots cleanly!
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        torso_parts.append(create_sculpted_sphere(
            f'Torso_ShoulderCap_{tag}',
            center=Vector((sx * 0.112, 0.003, 0.764)),
            radii=(0.042, 0.040, 0.042),
            u_segs=10,
            v_segs=8,
            rotation=(0.0, sx * 0.40, 0.0),
            mat=m['amber'],
        ))
    torso_parts.append(create_cylinder(
        'Torso_Neck',
        Vector((0.0, 0.002, 0.790)),
        Vector((0.0, 0.005, 0.875)),
        r0=0.050,
        r1=0.045,
        segs=10,
        mat=m['amber'],
    ))

    torso = join_into_pivot_node('Torso', torso_parts, torso_pivot, parent=hips)

    # =========================================================================
    # 2. HEAD (child of Torso) — Plush Fox Head + 3 Forehead Bangs + Cheek Tufts + Big Ears!
    # =========================================================================
    head_parts = []
    hc = Vector((0.0, 0.010, 1.048))

    def fox_head_deform(p):
        x, y, z = p.x, p.y, p.z
        if -0.45 < z < 0.15:
            x *= 1.07
        if y > 0.35 and -0.1 < z < 0.55:
            y = 0.35 + (y - 0.35) * 0.88
        return Vector((x, y, z))

    head_parts.append(create_sculpted_sphere(
        'Head_Cranium',
        center=hc,
        radii=(0.214, 0.212, 0.204),
        u_segs=18,
        v_segs=12,
        deform_fn=fox_head_deform,
        mat=m['amber'],
    ))

    # Creamy-white fox muzzle & lower face mask
    def fox_muzzle_deform(p):
        x, y, z = p.x, p.y, p.z
        y -= 0.34 * (x * x)
        if abs(x) < 0.40 and y > 0.15:
            y += 0.20 * (1.0 - abs(x) / 0.40) * max(0.0, 1.0 - abs(z - 0.15))
        if y < -0.35:
            y = -0.35 + (y + 0.35) * 0.22
        return Vector((x, y, z))

    head_parts.append(create_sculpted_sphere(
        'Head_Muzzle',
        center=Vector((0.0, 0.168, 0.968)),
        radii=(0.188, 0.095, 0.070),
        u_segs=16,
        v_segs=10,
        deform_fn=fox_muzzle_deform,
        mat=m['cream'],
    ))

    head_parts.append(create_sculpted_sphere(
        'Head_Chin',
        center=Vector((0.0, 0.170, 0.916)),
        radii=(0.088, 0.068, 0.036),
        u_segs=10,
        v_segs=8,
        mat=m['cream'],
    ))

    # Cute glossy black fox nose!
    head_parts.append(create_sculpted_sphere(
        'Head_Nose',
        center=Vector((0.0, 0.268, 1.006)),
        radii=(0.022, 0.028, 0.017),
        u_segs=10,
        v_segs=8,
        rotation=(0.10, 0.0, 0.0),
        mat=m['black_gloss'],
    ))

    # Joyful Prominent Tails Open-Grin Smile! (Clearly visible and adorable from Front 3/4!)
    head_parts.append(create_sculpted_sphere(
        'Head_MouthOpen',
        center=Vector((0.0, 0.244, 0.950)),
        radii=(0.052, 0.024, 0.025),
        u_segs=12,
        v_segs=8,
        rotation=(-0.18, 0.0, 0.0),
        mat=m['mouth_dark'],
    ))
    head_parts.append(create_sculpted_sphere(
        'Head_Tongue',
        center=Vector((0.0, 0.252, 0.939)),
        radii=(0.032, 0.018, 0.013),
        u_segs=10,
        v_segs=6,
        mat=m['tongue'],
    ))
    # Crisp upper happy smile lip line curving up at corners!
    smile_pts = eval_catmull_rom([
        (Vector((-0.058, 0.246, 0.966)), 0.0045, 0.0040),
        (Vector((0.000, 0.265, 0.964)), 0.0048, 0.0040),
        (Vector((+0.058, 0.246, 0.966)), 0.0045, 0.0040),
    ], samples_per_seg=2)
    head_parts.append(create_lofted_tube(
        'Head_SmileRim', smile_pts, segments=6, cap_start='tip', cap_end='tip', mat=m['mouth_dark']
    ))

    # FLUFFY SCALLOPED WHITE CHEEK TUFTS (3 iconic Tails tufts on BOTH cheeks!)
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        cheek_tuft_specs = [
            [
                (Vector((sx * 0.142, 0.095, 1.008)), 0.036, 0.030),
                (Vector((sx * 0.232, 0.068, 1.012)), 0.024, 0.020),
                (Vector((sx * 0.295, 0.045, 1.018)), 0.005, 0.005),
            ],
            [
                (Vector((sx * 0.140, 0.105, 0.968)), 0.038, 0.032),
                (Vector((sx * 0.242, 0.075, 0.960)), 0.024, 0.020),
                (Vector((sx * 0.312, 0.042, 0.954)), 0.005, 0.005),
            ],
            [
                (Vector((sx * 0.125, 0.112, 0.932)), 0.032, 0.026),
                (Vector((sx * 0.208, 0.085, 0.916)), 0.020, 0.016),
                (Vector((sx * 0.268, 0.058, 0.902)), 0.005, 0.005),
            ],
        ]
        for ti, pts in enumerate(cheek_tuft_specs):
            head_parts.append(create_lofted_tube(
                f'Head_CheekTuft_{tag}_{ti}',
                eval_catmull_rom(pts, samples_per_seg=2),
                segments=7,
                cap_start='dome',
                cap_end='tip',
                mat=m['cream'],
            ))

    # 3 SWEPT FOREHEAD HAIR BANGS
    bang_specs = [
        [
            (Vector((-0.010, 0.055, 1.228)), 0.034, 0.024),
            (Vector((-0.028, 0.145, 1.262)), 0.026, 0.018),
            (Vector((-0.045, 0.228, 1.258)), 0.014, 0.010),
            (Vector((-0.056, 0.278, 1.236)), 0.004, 0.004),
        ],
        [
            (Vector((0.022, 0.068, 1.225)), 0.030, 0.022),
            (Vector((0.042, 0.155, 1.248)), 0.022, 0.016),
            (Vector((0.058, 0.225, 1.232)), 0.011, 0.009),
            (Vector((0.068, 0.262, 1.206)), 0.004, 0.004),
        ],
        [
            (Vector((0.002, 0.025, 1.235)), 0.028, 0.020),
            (Vector((-0.018, 0.105, 1.298)), 0.021, 0.015),
            (Vector((-0.038, 0.185, 1.320)), 0.010, 0.008),
            (Vector((-0.052, 0.232, 1.312)), 0.004, 0.004),
        ],
    ]
    for fi, fpts in enumerate(bang_specs):
        head_parts.append(create_lofted_tube(
            f'Head_Bang_{fi}',
            eval_catmull_rom(fpts, samples_per_seg=2),
            segments=7,
            cap_start='dome',
            cap_end='tip',
            mat=m['amber'],
        ))

    # Big Bright Expressive Sky-Blue Fox Eyes
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        def fox_eye_deform(p):
            x, y, z = p.x, p.y, p.z
            y *= 0.44
            y -= 0.16 * (x * x)
            return Vector((x, y, z))

        head_parts.append(create_sculpted_sphere(
            f'Head_Sclera_{tag}',
            center=Vector((sx * 0.066, 0.186, 1.084)),
            radii=(0.068, 0.066, 0.094),
            u_segs=12,
            v_segs=10,
            deform_fn=fox_eye_deform,
            rotation=(0.0, 0.0, -sx * 0.28),
            mat=m['white'],
        ))

        head_parts.append(create_sculpted_sphere(
            f'Head_Iris_{tag}',
            center=Vector((sx * 0.056, 0.221, 1.074)),
            radii=(0.031, 0.014, 0.050),
            u_segs=12,
            v_segs=8,
            rotation=(0.0, 0.0, -sx * 0.20),
            mat=m['sky_blue'],
        ))

        head_parts.append(create_sculpted_sphere(
            f'Head_Pupil_{tag}',
            center=Vector((sx * 0.055, 0.231, 1.073)),
            radii=(0.017, 0.008, 0.030),
            u_segs=10,
            v_segs=6,
            rotation=(0.0, 0.0, -sx * 0.20),
            mat=m['black_gloss'],
        ))

        head_parts.append(create_sculpted_sphere(
            f'Head_Catch1_{tag}',
            center=Vector((sx * 0.048 - 0.007, 0.237, 1.092)),
            radii=(0.010, 0.005, 0.013),
            u_segs=6,
            v_segs=6,
            mat=m['white'],
        ))
        head_parts.append(create_sculpted_sphere(
            f'Head_Catch2_{tag}',
            center=Vector((sx * 0.061 + 0.006, 0.236, 1.055)),
            radii=(0.005, 0.0035, 0.006),
            u_segs=6,
            v_segs=6,
            mat=m['white'],
        ))

    # Soft friendly higher-arched fox eyebrows (cheerful, bright expression!)
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        bpts = eval_catmull_rom([
            (Vector((sx * 0.026, 0.200, 1.182)), 0.012, 0.010),
            (Vector((sx * 0.075, 0.194, 1.196)), 0.014, 0.011),
            (Vector((sx * 0.132, 0.152, 1.174)), 0.011, 0.010),
        ], samples_per_seg=2)
        head_parts.append(create_lofted_tube(
            f'Head_Brow_{tag}', bpts, segments=6, cap_start='dome', cap_end='dome', mat=m['amber']
        ))

    # LARGE POINTED AMBER FOX EARS with crisp creamy-white inner triangles
    head_parts.extend(create_pointed_ear(
        'Head_EarL',
        base_pos=Vector((-0.125, 0.014, 1.178)),
        tip_offset=Vector((-0.095, 0.018, 0.206)),
        width=0.142,
        depth=0.092,
        mat_outer=m['amber'],
        mat_inner=m['cream'],
        inner_scale=0.68,
        lean_fwd=0.022,
    ))
    head_parts.extend(create_pointed_ear(
        'Head_EarR',
        base_pos=Vector((+0.125, 0.014, 1.178)),
        tip_offset=Vector((+0.095, 0.018, 0.206)),
        width=0.142,
        depth=0.092,
        mat_outer=m['amber'],
        mat_inner=m['cream'],
        inner_scale=0.68,
        lean_fwd=0.022,
    ))

    head = join_into_pivot_node('Head', head_parts, head_pivot, parent=torso)

    # =========================================================================
    # 3. ARMS (ArmL, ArmR, children of Torso)
    # =========================================================================
    for sx, name, pivot in [(-1, 'ArmL', arm_l_pivot), (1, 'ArmR', arm_r_pivot)]:
        arm_parts = []
        sh = pivot.copy()
        elb = Vector((sx * 0.224, -0.020, 0.654))
        wri = Vector((sx * 0.296, +0.032, 0.546))

        arm_pts = eval_catmull_rom([
            (sh + Vector((-sx * 0.005, 0.0, -0.004)), 0.024, 0.024),
            (sh.lerp(elb, 0.45), 0.026, 0.026),
            (elb, 0.025, 0.025),
            (elb.lerp(wri, 0.55), 0.024, 0.024),
            (wri, 0.025, 0.025),
        ], samples_per_seg=2)
        arm_parts.append(create_lofted_tube(
            f'{name}_Tube',
            arm_pts,
            segments=10,
            cap_start='dome',
            cap_end='dome',
            mat=m['amber'],
        ))

        arm_dir = (wri - elb).normalized()
        arm_parts.extend(create_gloved_hand(
            name,
            wrist_pos=wri,
            arm_dir=arm_dir,
            side_sign=sx,
            hand_scale=0.96,
            mat_white=m['white'],
            mat_gold=m['gold'],
            mat_glow=m['cyan_glow'],
            add_bounce_bracelet=False,
        ))
        join_into_pivot_node(name, arm_parts, pivot, parent=torso)

    # =========================================================================
    # 4. LEGS & JET-ANKLET SPEED SNEAKERS (LegL, LegR, children of Hips)
    # =========================================================================
    for sx, name, pivot in [(-1, 'LegL', leg_l_pivot), (1, 'LegR', leg_r_pivot)]:
        leg_parts = []
        hip_p = pivot.copy()
        knee_p = Vector((sx * 0.096, 0.014, 0.335))
        ankle_p = Vector((sx * 0.106, -0.004, 0.155))

        leg_pts = eval_catmull_rom([
            (hip_p + Vector((-sx * 0.012, 0.0, 0.052)), 0.033, 0.033),
            (hip_p.lerp(knee_p, 0.45), 0.030, 0.030),
            (knee_p, 0.029, 0.030),
            (knee_p.lerp(ankle_p, 0.55), 0.027, 0.027),
            (ankle_p, 0.029, 0.029),
        ], samples_per_seg=2)
        leg_parts.append(create_lofted_tube(
            f'{name}_Limb',
            leg_pts,
            segments=10,
            cap_start='dome',
            cap_end='dome',
            mat=m['amber'],
        ))

        leg_parts.extend(create_speed_sneaker(
            name + '_Shoe',
            ankle_x=ankle_p.x,
            sole_z=0.0,
            side_sign=sx,
            shoe_len=0.295,
            shoe_w=0.140,
            shoe_h=0.130,
            mat_red=m['red'],
            mat_white=m['white'],
            mat_gold=m['gold'],
            mat_sole=m['sole'],
            mat_sole_rib=m['sole_rib'],
            mat_glow=m['cyan_glow'],
            add_buckle=False,
            add_jet_anklet=True,
            toe_white_tip=True,
        ))
        join_into_pivot_node(name, leg_parts, pivot, parent=hips)

    # =========================================================================
    # 5. TWIN ARTICULATED FLUFFY TAILS (TailL, TailR, children of Hips!)
    # =========================================================================
    for sx, tname, tpivot in [(-1, 'TailL', tail_l_pivot), (1, 'TailR', tail_r_pivot)]:
        tail_ctrl = [
            (tpivot + Vector((0.0, 0.012, 0.000)), 0.030, 0.030),
            (tpivot + Vector((sx * 0.085, -0.105, -0.025)), 0.068, 0.064),
            (tpivot + Vector((sx * 0.215, -0.235, -0.020)), 0.112, 0.100),
            (tpivot + Vector((sx * 0.345, -0.355, +0.038)), 0.100, 0.090),
            (tpivot + Vector((sx * 0.435, -0.425, +0.135)), 0.056, 0.050),
            (tpivot + Vector((sx * 0.478, -0.455, +0.228)), 0.014, 0.013),
        ]
        tail_parts = create_fluffy_fox_tail(tname, tail_ctrl, m['amber'], m['cream'], segments=16)
        join_into_pivot_node(tname, tail_parts, tpivot, parent=hips)

    dz = ground_root_children(root, target_z=0.0)
    print(f'Aero grounding shift dz = {dz:.6f}m')
    print_scene_summary('AERO SKATER')
    export_glb(filepath)


if __name__ == '__main__':
    build_aero_skater(os.path.join(OUT_DIR, 'aero_skater.glb'))
    build_kinetic_skateboard(os.path.join(OUT_DIR, 'skateboard_aero.glb'), theme='aero')
