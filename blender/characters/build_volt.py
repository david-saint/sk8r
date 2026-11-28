"""
Build & export VOLT (Primary Hero) and RIFT-RUNNER (Volt's Kinetic Skateboard)
into /home/saint/playground/sk8r/public/assets/characters/.

Run: /usr/bin/blender --background --python /home/saint/playground/sk8r/blender/characters/build_volt.py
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
    create_lofted_tube,
    create_sculpted_sphere,
    create_sculpted_torus,
    create_beveled_box,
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

OUT_DIR = '/home/saint/playground/sk8r/public/assets/characters'


def build_volt_materials():
    return {
        'cobalt': make_material('Volt_CobaltFur', '#2346e8', roughness=0.40, metallic=0.04, clearcoat=0.14, clearcoat_roughness=0.32),
        'cobalt_dark': make_material('Volt_CobaltAccent', '#162eb0', roughness=0.38, metallic=0.08),
        'peach': make_material('Volt_PeachSkin', '#f2c496', roughness=0.50, metallic=0.0),
        'white': make_material('Volt_GlossWhite', '#f5f7fa', roughness=0.26, metallic=0.0, clearcoat=0.20, clearcoat_roughness=0.20),
        'red': make_material('Volt_SpeedRed', '#e3222d', roughness=0.24, metallic=0.05, clearcoat=0.48, clearcoat_roughness=0.14),
        'gold': make_material('Volt_MetalGold', '#f4be37', roughness=0.18, metallic=0.92, clearcoat=0.25),
        'emerald': make_material('Volt_EmeraldIris', '#1ee86a', roughness=0.10, metallic=0.0, emission_hex='#1ee86a', emission_strength=0.55, clearcoat=0.75),
        'cyan_glow': make_material('Volt_CyanGlow', '#00d8ff', roughness=0.08, metallic=0.12, emission_hex='#38f2ff', emission_strength=2.4, clearcoat=0.65),
        'black_gloss': make_material('Volt_BlackGloss', '#0c0e14', roughness=0.10, metallic=0.08, clearcoat=0.88, clearcoat_roughness=0.08),
        'smile_dark': make_material('Volt_SmileDark', '#241818', roughness=0.55, metallic=0.0),
        'goggle_frame': make_material('Volt_GoggleFrame', '#1a2236', roughness=0.26, metallic=0.70),
        'sole': make_material('Volt_SoleGrey', '#3d424f', roughness=0.72, metallic=0.05),
        'sole_rib': make_material('Volt_SoleRib', '#252933', roughness=0.80, metallic=0.05),
    }


def quill_profile(theta, t, ru, rv):
    """Aerodynamic slightly crested teardrop cross-section for Volt's iconic quills."""
    ct = math.cos(theta)
    st = math.sin(theta)
    ridge = 1.0 + 0.14 * max(0.0, ct) * (1.0 - 0.35 * t)
    return ct * ru * ridge, st * rv


def build_volt_skater(filepath):
    clear_scene()
    m = build_volt_materials()

    # Exact anatomical pivots (Blender Z-up, +Y forward, +X right)
    hips_pivot = Vector((0.0, 0.0, 0.545))
    torso_pivot = Vector((0.0, 0.0, 0.585))
    head_pivot = Vector((0.0, 0.005, 0.915))
    quills_pivot = Vector((0.0, -0.040, 1.175))
    arm_l_pivot = Vector((-0.128, 0.004, 0.848))
    arm_r_pivot = Vector((+0.128, 0.004, 0.848))
    leg_l_pivot = Vector((-0.086, 0.000, 0.545))
    leg_r_pivot = Vector((+0.086, 0.000, 0.545))

    root = create_empty_node('Root', Vector((0, 0, 0)), parent=None)
    hips = create_empty_node('Hips', hips_pivot, parent=root)

    # =========================================================================
    # 1. TORSO (child of Hips)
    # =========================================================================
    torso_parts = []

    def torso_deform(p):
        x, y, z = p.x, p.y, p.z
        # Athletic pear-shaped torso with smooth hip fullness wrapping cleanly over leg roots
        taper = 1.0 - 0.15 * z
        x *= taper
        y *= taper
        if z < -0.25:
            x *= 1.06
        y += 0.06 * z
        return Vector((x, y, z))

    torso_parts.append(create_sculpted_sphere(
        'Torso_Body',
        center=Vector((0.0, -0.004, 0.712)),
        radii=(0.132, 0.116, 0.196),
        u_segs=16,
        v_segs=12,
        deform_fn=torso_deform,
        mat=m['cobalt'],
    ))

    # Warm peach oval chest/belly patch flush across front of torso
    def belly_deform(p):
        x, y, z = p.x, p.y, p.z
        if y < 0.0:
            y *= 0.25
        x *= (1.0 - 0.12 * z)
        return Vector((x, y, z))

    torso_parts.append(create_sculpted_sphere(
        'Torso_Belly',
        center=Vector((0.0, 0.058, 0.712)),
        radii=(0.088, 0.066, 0.134),
        u_segs=14,
        v_segs=10,
        deform_fn=belly_deform,
        mat=m['peach'],
    ))

    # Cobalt shoulder sleeve caps cleanly enveloping the upper peach arm root (zero seam Z-fighting!)
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        torso_parts.append(create_sculpted_sphere(
            f'Torso_ShoulderCap_{tag}',
            center=Vector((sx * 0.124, 0.003, 0.844)),
            radii=(0.048, 0.045, 0.046),
            u_segs=10,
            v_segs=8,
            rotation=(0.0, sx * 0.42, 0.0),
            mat=m['cobalt'],
        ))

    # Sleek cobalt neck
    torso_parts.append(create_cylinder(
        'Torso_Neck',
        Vector((0.0, 0.002, 0.875)),
        Vector((0.0, 0.006, 0.965)),
        r0=0.056,
        r1=0.050,
        segs=12,
        mat=m['cobalt'],
    ))

    # 2 bold aerodynamic BACK TORSO QUILLS
    back_quill_1 = eval_catmull_rom([
        (Vector((0.0, -0.075, 0.805)), 0.056, 0.048),
        (Vector((0.0, -0.175, 0.800)), 0.045, 0.040),
        (Vector((0.0, -0.275, 0.768)), 0.025, 0.022),
        (Vector((0.0, -0.345, 0.735)), 0.006, 0.006),
    ], samples_per_seg=2)
    torso_parts.append(create_lofted_tube(
        'Torso_BackQuill_Upper',
        back_quill_1,
        segments=10,
        cap_start='dome',
        cap_end='tip',
        mat=m['cobalt'],
        profile_fn=quill_profile,
    ))

    back_quill_2 = eval_catmull_rom([
        (Vector((0.0, -0.082, 0.685)), 0.052, 0.044),
        (Vector((0.0, -0.170, 0.672)), 0.038, 0.034),
        (Vector((0.0, -0.255, 0.642)), 0.020, 0.018),
        (Vector((0.0, -0.312, 0.614)), 0.005, 0.005),
    ], samples_per_seg=2)
    torso_parts.append(create_lofted_tube(
        'Torso_BackQuill_Lower',
        back_quill_2,
        segments=10,
        cap_start='dome',
        cap_end='tip',
        mat=m['cobalt'],
        profile_fn=quill_profile,
    ))

    # Cute short pointed speed tail
    sonic_tail = eval_catmull_rom([
        (Vector((0.0, -0.095, 0.578)), 0.032, 0.028),
        (Vector((0.0, -0.165, 0.565)), 0.022, 0.020),
        (Vector((0.0, -0.228, 0.552)), 0.006, 0.006),
    ], samples_per_seg=2)
    torso_parts.append(create_lofted_tube(
        'Torso_Tail',
        sonic_tail,
        segments=8,
        cap_start='dome',
        cap_end='tip',
        mat=m['cobalt'],
    ))

    torso = join_into_pivot_node('Torso', torso_parts, torso_pivot, parent=hips)

    # =========================================================================
    # 2. HEAD (child of Torso)
    # =========================================================================
    head_parts = []
    hc = Vector((0.0, 0.012, 1.158))

    def head_deform(p):
        x, y, z = p.x, p.y, p.z
        if y > 0.35 and -0.15 < z < 0.55:
            y = 0.35 + (y - 0.35) * 0.88
        if y < -0.2:
            z *= 1.03
        if -0.4 < z < 0.15:
            x *= 1.04
        return Vector((x, y, z))

    head_parts.append(create_sculpted_sphere(
        'Head_Cranium',
        center=hc,
        radii=(0.228, 0.232, 0.222),
        u_segs=20,
        v_segs=14,
        deform_fn=head_deform,
        mat=m['cobalt'],
    ))

    # Sculpted curved V-dipped determined brow ridge
    brow_pts = eval_catmull_rom([
        (Vector((-0.175, 0.145, 1.242)), 0.026, 0.022),
        (Vector((-0.100, 0.214, 1.278)), 0.032, 0.026),
        (Vector((0.000, 0.236, 1.242)), 0.028, 0.024),
        (Vector((+0.100, 0.214, 1.278)), 0.032, 0.026),
        (Vector((+0.175, 0.145, 1.242)), 0.026, 0.022),
    ], samples_per_seg=2)
    head_parts.append(create_lofted_tube(
        'Head_BrowRidge',
        brow_pts,
        segments=8,
        cap_start='dome',
        cap_end='dome',
        mat=m['cobalt'],
    ))

    # Warm peach curved peanut-shaped muzzle
    def muzzle_deform(p):
        x, y, z = p.x, p.y, p.z
        cheek_swell = 1.0 + 0.18 * math.sin(min(1.0, abs(x)) * math.pi)
        z *= cheek_swell * (0.94 if abs(x) < 0.25 and z > 0.2 else 1.0)
        if abs(x) < 0.45 and y > 0.2 and z > -0.1:
            y += 0.16 * (1.0 - abs(x) / 0.45) * max(0.0, 1.0 - abs(z - 0.25))
        y -= 0.32 * (x * x)
        if y < -0.35:
            y = -0.35 + (y + 0.35) * 0.25
        return Vector((x, y, z))

    head_parts.append(create_sculpted_sphere(
        'Head_Muzzle',
        center=Vector((0.0, 0.195, 1.066)),
        radii=(0.175, 0.095, 0.072),
        u_segs=18,
        v_segs=12,
        deform_fn=muzzle_deform,
        mat=m['peach'],
    ))

    head_parts.append(create_sculpted_sphere(
        'Head_Chin',
        center=Vector((0.0, 0.188, 1.016)),
        radii=(0.092, 0.068, 0.036),
        u_segs=12,
        v_segs=8,
        mat=m['peach'],
    ))

    # Sleek shiny black aerodynamic nose tip
    head_parts.append(create_sculpted_sphere(
        'Head_Nose',
        center=Vector((0.0, 0.295, 1.112)),
        radii=(0.025, 0.044, 0.022),
        u_segs=12,
        v_segs=8,
        rotation=(0.14, 0.0, 0.0),
        mat=m['black_gloss'],
    ))

    # Confident Sonic-style side smirk
    smirk_pts = eval_catmull_rom([
        (Vector((0.035, 0.278, 1.040)), 0.0055, 0.0045),
        (Vector((0.088, 0.264, 1.044)), 0.0060, 0.0050),
        (Vector((0.132, 0.236, 1.058)), 0.0055, 0.0045),
        (Vector((0.156, 0.214, 1.072)), 0.0035, 0.0030),
    ], samples_per_seg=2)
    head_parts.append(create_lofted_tube(
        'Head_Smirk',
        smirk_pts,
        segments=6,
        cap_start='dome',
        cap_end='tip',
        mat=m['smile_dark'],
    ))

    # Large Expressive Stylized Eyes (fused white sclera + glowing emerald irises + pupils + catchlights!)
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        def eye_sclera_deform(p):
            x, y, z = p.x, p.y, p.z
            y *= 0.45
            y -= 0.18 * (x * x)
            if z > 0.3:
                x *= (1.0 - 0.14 * (z - 0.3))
            return Vector((x, y, z))

        head_parts.append(create_sculpted_sphere(
            f'Head_Sclera_{tag}',
            center=Vector((sx * 0.068, 0.205, 1.196)),
            radii=(0.078, 0.072, 0.098),
            u_segs=14,
            v_segs=10,
            deform_fn=eye_sclera_deform,
            rotation=(0.0, 0.0, -sx * 0.26),
            mat=m['white'],
        ))

        head_parts.append(create_sculpted_sphere(
            f'Head_Iris_{tag}',
            center=Vector((sx * 0.056, 0.244, 1.186)),
            radii=(0.032, 0.014, 0.052),
            u_segs=12,
            v_segs=8,
            rotation=(0.0, 0.0, -sx * 0.18),
            mat=m['emerald'],
        ))

        head_parts.append(create_sculpted_sphere(
            f'Head_Pupil_{tag}',
            center=Vector((sx * 0.055, 0.254, 1.185)),
            radii=(0.017, 0.009, 0.031),
            u_segs=10,
            v_segs=8,
            rotation=(0.0, 0.0, -sx * 0.18),
            mat=m['black_gloss'],
        ))

        head_parts.append(create_sculpted_sphere(
            f'Head_Catchlight1_{tag}',
            center=Vector((sx * 0.048 - 0.008, 0.261, 1.204)),
            radii=(0.0095, 0.005, 0.0125),
            u_segs=8,
            v_segs=6,
            mat=m['white'],
        ))
        head_parts.append(create_sculpted_sphere(
            f'Head_Catchlight2_{tag}',
            center=Vector((sx * 0.060 + 0.006, 0.260, 1.168)),
            radii=(0.005, 0.0035, 0.006),
            u_segs=6,
            v_segs=6,
            mat=m['white'],
        ))

    head_parts.append(create_sculpted_sphere(
        'Head_ScleraBridge',
        center=Vector((0.0, 0.214, 1.178)),
        radii=(0.044, 0.032, 0.056),
        u_segs=10,
        v_segs=8,
        mat=m['white'],
    ))

    # Pointed triangular cobalt ears with crisp peach inner hollows
    head_parts.extend(create_pointed_ear(
        'Head_EarL',
        base_pos=Vector((-0.148, 0.018, 1.318)),
        tip_offset=Vector((-0.072, 0.012, 0.162)),
        width=0.115,
        depth=0.082,
        mat_outer=m['cobalt'],
        mat_inner=m['peach'],
        inner_scale=0.62,
        lean_fwd=0.018,
    ))
    head_parts.extend(create_pointed_ear(
        'Head_EarR',
        base_pos=Vector((+0.148, 0.018, 1.318)),
        tip_offset=Vector((+0.072, 0.012, 0.162)),
        width=0.115,
        depth=0.082,
        mat_outer=m['cobalt'],
        mat_inner=m['peach'],
        inner_scale=0.62,
        lean_fwd=0.018,
    ))

    # Sleek Futuristic Skater Goggles pushed up on forehead!
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        g_center = Vector((sx * 0.076, 0.194, 1.325))
        head_parts.append(create_sculpted_torus(
            f'Head_GoggleRim_{tag}',
            center=g_center,
            major_rx=0.056,
            major_ry=0.040,
            minor_r=0.012,
            minor_z_scale=1.25,
            major_segs=14,
            minor_segs=6,
            rotation=(math.pi * 0.5 - 0.58, sx * 0.10, -sx * 0.30),
            mat=m['goggle_frame'],
        ))
        head_parts.append(create_sculpted_torus(
            f'Head_GoggleGold_{tag}',
            center=g_center + Vector((sx * 0.002, 0.005, 0.004)),
            major_rx=0.060,
            major_ry=0.044,
            minor_r=0.005,
            minor_z_scale=0.9,
            major_segs=14,
            minor_segs=6,
            rotation=(math.pi * 0.5 - 0.58, sx * 0.10, -sx * 0.30),
            mat=m['gold'],
        ))
        head_parts.append(create_sculpted_sphere(
            f'Head_GoggleLens_{tag}',
            center=g_center + Vector((0.0, 0.006, 0.004)),
            radii=(0.050, 0.016, 0.036),
            u_segs=12,
            v_segs=8,
            rotation=(-0.58, -sx * 0.10, -sx * 0.30),
            mat=m['cyan_glow'],
        ))

    head_parts.append(create_beveled_box(
        'Head_GoggleBridge',
        center=Vector((0.0, 0.214, 1.326)),
        size=(0.046, 0.018, 0.020),
        bevel_width=0.004,
        bevel_segs=1,
        rotation=(-0.52, 0.0, 0.0),
        mat=m['gold'],
    ))

    for sx, tag in [(-1, 'L'), (1, 'R')]:
        strap_pts = eval_catmull_rom([
            (Vector((sx * 0.128, 0.162, 1.318)), 0.007, 0.016),
            (Vector((sx * 0.216, 0.088, 1.278)), 0.007, 0.016),
            (Vector((sx * 0.228, -0.020, 1.242)), 0.007, 0.016),
            (Vector((sx * 0.175, -0.145, 1.222)), 0.007, 0.015),
        ], samples_per_seg=2)
        head_parts.append(create_lofted_tube(
            f'Head_GoggleStrap_{tag}',
            strap_pts,
            segments=6,
            cap_start='dome',
            cap_end='dome',
            mat=m['goggle_frame'],
        ))

    head = join_into_pivot_node('Head', head_parts, head_pivot, parent=torso)

    # =========================================================================
    # 3. QUILLS (child of Head) — 6 BOLD SWEPT-BACK AERODYNAMIC SPINES!
    # =========================================================================
    quill_parts = []

    q_top = eval_catmull_rom([
        (Vector((0.0, 0.020, 1.320)), 0.112, 0.096),
        (Vector((0.0, -0.135, 1.372)), 0.104, 0.088),
        (Vector((0.0, -0.310, 1.358)), 0.076, 0.064),
        (Vector((0.0, -0.475, 1.300)), 0.036, 0.030),
        (Vector((0.0, -0.580, 1.242)), 0.007, 0.006),
    ], samples_per_seg=3)
    quill_parts.append(create_lofted_tube(
        'Quill_TopCenter',
        q_top,
        segments=12,
        cap_start='dome',
        cap_end='tip',
        mat=m['cobalt'],
        profile_fn=quill_profile,
    ))

    for sx, tag in [(-1, 'L'), (1, 'R')]:
        q_up = eval_catmull_rom([
            (Vector((sx * 0.092, -0.025, 1.258)), 0.092, 0.082),
            (Vector((sx * 0.165, -0.170, 1.272)), 0.080, 0.070),
            (Vector((sx * 0.232, -0.335, 1.228)), 0.054, 0.048),
            (Vector((sx * 0.275, -0.468, 1.158)), 0.022, 0.020),
            (Vector((sx * 0.296, -0.538, 1.112)), 0.006, 0.006),
        ], samples_per_seg=2)
        quill_parts.append(create_lofted_tube(
            f'Quill_Upper_{tag}',
            q_up,
            segments=10,
            cap_start='dome',
            cap_end='tip',
            mat=m['cobalt'],
            profile_fn=quill_profile,
        ))

    for sx, tag in [(-1, 'L'), (1, 'R')]:
        q_side = eval_catmull_rom([
            (Vector((sx * 0.145, -0.020, 1.125)), 0.076, 0.068),
            (Vector((sx * 0.235, -0.125, 1.110)), 0.064, 0.056),
            (Vector((sx * 0.305, -0.245, 1.072)), 0.040, 0.036),
            (Vector((sx * 0.348, -0.348, 1.032)), 0.016, 0.015),
            (Vector((sx * 0.366, -0.398, 1.008)), 0.005, 0.005),
        ], samples_per_seg=2)
        quill_parts.append(create_lofted_tube(
            f'Quill_Cheek_{tag}',
            q_side,
            segments=10,
            cap_start='dome',
            cap_end='tip',
            mat=m['cobalt'],
            profile_fn=quill_profile,
        ))

    q_low = eval_catmull_rom([
        (Vector((0.0, -0.095, 1.075)), 0.088, 0.078),
        (Vector((0.0, -0.225, 1.052)), 0.072, 0.064),
        (Vector((0.0, -0.360, 1.002)), 0.044, 0.038),
        (Vector((0.0, -0.455, 0.955)), 0.018, 0.016),
        (Vector((0.0, -0.505, 0.930)), 0.005, 0.005),
    ], samples_per_seg=2)
    quill_parts.append(create_lofted_tube(
        'Quill_LowerNeck',
        q_low,
        segments=10,
        cap_start='dome',
        cap_end='tip',
        mat=m['cobalt'],
        profile_fn=quill_profile,
    ))

    quills = join_into_pivot_node('Quills', quill_parts, quills_pivot, parent=head)

    # =========================================================================
    # 4. ARMS (ArmL, ArmR, children of Torso, pivoted cleanly at shoulders!)
    # =========================================================================
    for sx, name, pivot in [(-1, 'ArmL', arm_l_pivot), (1, 'ArmR', arm_r_pivot)]:
        arm_parts = []
        sh = pivot.copy()
        elb = Vector((sx * 0.245, -0.022, 0.728))
        wri = Vector((sx * 0.326, +0.036, 0.608))

        # Start slightly tucked inside cobalt shoulder cap (smaller radius 0.028) so ZERO Z-fighting!
        arm_pts = eval_catmull_rom([
            (sh + Vector((-sx * 0.006, 0.0, -0.004)), 0.027, 0.027),
            (sh.lerp(elb, 0.45), 0.029, 0.029),
            (elb, 0.028, 0.028),
            (elb.lerp(wri, 0.55), 0.028, 0.028),
            (wri, 0.029, 0.029),
        ], samples_per_seg=2)
        arm_parts.append(create_lofted_tube(
            f'{name}_Tube',
            arm_pts,
            segments=10,
            cap_start='dome',
            cap_end='dome',
            mat=m['peach'],
        ))

        arm_dir = (wri - elb).normalized()
        arm_parts.extend(create_gloved_hand(
            name,
            wrist_pos=wri,
            arm_dir=arm_dir,
            side_sign=sx,
            hand_scale=1.04,
            mat_white=m['white'],
            mat_gold=m['gold'],
            mat_glow=m['cyan_glow'],
            add_bounce_bracelet=True,
        ))
        join_into_pivot_node(name, arm_parts, pivot, parent=torso)

    # =========================================================================
    # 5. LEGS & SPEED SNEAKERS (LegL, LegR, children of Hips, pivoted at hips!)
    # =========================================================================
    for sx, name, pivot in [(-1, 'LegL', leg_l_pivot), (1, 'LegR', leg_r_pivot)]:
        leg_parts = []
        hip_p = pivot.copy()
        knee_p = Vector((sx * 0.104, 0.016, 0.365))
        ankle_p = Vector((sx * 0.114, -0.004, 0.165))

        # Tuck hip start smoothly up inside pelvis with sleek natural hip taper!
        leg_pts = eval_catmull_rom([
            (hip_p + Vector((-sx * 0.014, 0.0, 0.055)), 0.036, 0.036),
            (hip_p.lerp(knee_p, 0.45), 0.034, 0.034),
            (knee_p, 0.032, 0.033),
            (knee_p.lerp(ankle_p, 0.55), 0.030, 0.030),
            (ankle_p, 0.032, 0.032),
        ], samples_per_seg=2)
        leg_parts.append(create_lofted_tube(
            f'{name}_Limb',
            leg_pts,
            segments=10,
            cap_start='dome',
            cap_end='dome',
            mat=m['cobalt'],
        ))

        leg_parts.extend(create_speed_sneaker(
            name + '_Shoe',
            ankle_x=ankle_p.x,
            sole_z=0.0,
            side_sign=sx,
            shoe_len=0.315,
            shoe_w=0.148,
            shoe_h=0.138,
            mat_red=m['red'],
            mat_white=m['white'],
            mat_gold=m['gold'],
            mat_sole=m['sole'],
            mat_sole_rib=m['sole_rib'],
            mat_glow=m['cyan_glow'],
            add_buckle=True,
            add_jet_anklet=False,
            toe_white_tip=False,
        ))
        join_into_pivot_node(name, leg_parts, pivot, parent=hips)

    dz = ground_root_children(root, target_z=0.0)
    print(f'Volt grounding shift dz = {dz:.6f}m')
    print_scene_summary('VOLT SKATER')
    export_glb(filepath)


# =============================================================================
# SHARED KINETIC SKATEBOARD BUILDER (Rift-Runner & Solar-Glide)
# =============================================================================
def build_kinetic_skateboard(filepath, theme='volt'):
    clear_scene()

    if theme == 'volt':
        m_grip = make_material('RR_GripTape', '#161a24', roughness=0.90, metallic=0.0)
        m_deck_top_stripe = make_material('RR_TopCobalt', '#1e42f0', roughness=0.28, metallic=0.20, clearcoat=0.45)
        m_deck_bot_primary = make_material('RR_BotCobalt', '#1936d6', roughness=0.22, metallic=0.22, clearcoat=0.70)
        m_deck_bot_secondary = make_material('RR_BotViolet', '#6f2cf2', roughness=0.22, metallic=0.26, clearcoat=0.70)
        m_deck_edge = make_material('RR_MapleEdge', '#d4a359', roughness=0.42, metallic=0.10)
        m_metal_truck = make_material('RR_TruckSilver', '#cfd8e8', roughness=0.22, metallic=0.92)
        m_gold = make_material('RR_GoldAccent', '#f4be37', roughness=0.18, metallic=0.94, clearcoat=0.25)
        m_tire = make_material('RR_WheelTire', '#1c2130', roughness=0.48, metallic=0.05)
        m_glow = make_material('RR_CyanEnergy', '#00d8ff', roughness=0.08, metallic=0.10, emission_hex='#38f2ff', emission_strength=3.0, clearcoat=0.55)
        m_bushing = make_material('RR_Bushing', '#7e3ff2', roughness=0.38, metallic=0.0)
    else:
        m_grip = make_material('SG_GripTape', '#22242c', roughness=0.88, metallic=0.0)
        m_deck_top_stripe = make_material('SG_TopAmber', '#f5a425', roughness=0.24, metallic=0.22, clearcoat=0.50)
        m_deck_bot_primary = make_material('SG_BotPearl', '#f7f5ee', roughness=0.16, metallic=0.12, clearcoat=0.82)
        m_deck_bot_secondary = make_material('SG_BotAmber', '#f5a425', roughness=0.22, metallic=0.28, clearcoat=0.68)
        m_deck_edge = make_material('SG_GoldEdge', '#e6b245', roughness=0.26, metallic=0.78)
        m_metal_truck = make_material('SG_BrushedGold', '#e8b944', roughness=0.24, metallic=0.92)
        m_gold = make_material('SG_PearlAccent', '#fff8e6', roughness=0.20, metallic=0.45, clearcoat=0.50)
        m_tire = make_material('SG_WheelTire', '#2b2d36', roughness=0.44, metallic=0.05)
        m_glow = make_material('SG_AmberEnergy', '#ffaa18', roughness=0.08, metallic=0.10, emission_hex='#ffba33', emission_strength=3.0, clearcoat=0.55)
        m_bushing = make_material('SG_Bushing', '#38f2ff', roughness=0.35, metallic=0.0)

    half_len = 0.525
    half_w = 0.150
    deck_top_z = 0.140
    deck_thick = 0.017
    wheel_r = 0.036
    wheel_w = 0.044
    truck_y = 0.285
    wheel_x = 0.118

    board_root = create_empty_node('BoardRoot', Vector((0, 0, 0)), parent=None)

    def deck_z_profile(y, x_abs):
        concave = 0.009 * ((x_abs / half_w) ** 2)
        ay = abs(y)
        kick = 0.0
        if ay > 0.305:
            t = (ay - 0.305) / (half_len - 0.305)
            kick = 0.048 * (t ** 1.75)
            if y > 0:
                kick *= 1.06
        zt = deck_top_z + concave + kick
        zb = zt - deck_thick
        return zt, zb

    def deck_half_width(y):
        """Butter-smooth pro twin-tip popsicle curve (true semicircular rounded nose & tail!)."""
        ay = abs(y)
        straight_end = half_len - half_w  # 0.375m -> radius 0.150m semicircular tips!
        if ay <= straight_end:
            return half_w * (0.975 + 0.025 * (ay / straight_end))
        u = min(0.996, (ay - straight_end) / half_w)
        return half_w * math.sqrt(max(0.003, 1.0 - u * u))

    # =========================================================================
    # 1. DECK
    # =========================================================================
    deck_parts = []

    # Non-uniform Y samples clustered cleanly around both rounded tips for silky curves!
    straight_end = half_len - half_w
    tail_angles = [math.pi * 0.5 * (1.0 - i / 8.0) for i in range(8)]  # pi/2 -> >0
    y_list = [-straight_end - half_w * math.sin(a) for a in tail_angles]
    for i in range(13):
        y_list.append(-straight_end + (2.0 * straight_end) * (i / 12.0))
    nose_angles = [math.pi * 0.5 * (i / 8.0) for i in range(1, 9)]
    y_list.extend([straight_end + half_w * math.sin(a) for a in nose_angles])

    bm = bmesh.new()
    x_fracs = [-1.0, -0.92, -0.64, -0.30, 0.0, 0.30, 0.64, 0.92, 1.0]
    nx = len(x_fracs)

    top_grid = []
    bot_grid = []
    for y in y_list:
        hw = deck_half_width(y)
        top_row = []
        bot_row = []
        for fx in x_fracs:
            x = fx * hw
            zt, zb = deck_z_profile(y, abs(x))
            if abs(fx) > 0.99:
                zm = 0.5 * (zt + zb)
                zt = zm + deck_thick * 0.24
                zb = zm - deck_thick * 0.24
            top_row.append(bm.verts.new((x, y, zt)))
            bot_row.append(bm.verts.new((x, y, zb)))
        top_grid.append(top_row)
        bot_grid.append(bot_row)

    ny = len(y_list) - 1
    for iy in range(ny):
        for ix in range(nx - 1):
            f_top = bm.faces.new((
                top_grid[iy][ix],
                top_grid[iy][ix + 1],
                top_grid[iy + 1][ix + 1],
                top_grid[iy + 1][ix],
            ))
            f_top.material_index = 1 if (0 < ix < nx - 2) else 0
            f_bot = bm.faces.new((
                bot_grid[iy][ix + 1],
                bot_grid[iy][ix],
                bot_grid[iy + 1][ix],
                bot_grid[iy + 1][ix + 1],
            ))
            f_bot.material_index = 2 if (0 < ix < nx - 2) else 0

        f_l = bm.faces.new((bot_grid[iy][0], top_grid[iy][0], top_grid[iy + 1][0], bot_grid[iy + 1][0]))
        f_l.material_index = 0
        f_r = bm.faces.new((top_grid[iy][-1], bot_grid[iy][-1], bot_grid[iy + 1][-1], top_grid[iy + 1][-1]))
        f_r.material_index = 0

    for ix in range(nx - 1):
        f_tail = bm.faces.new((top_grid[0][ix], bot_grid[0][ix], bot_grid[0][ix + 1], top_grid[0][ix + 1]))
        f_tail.material_index = 0
        f_nose = bm.faces.new((bot_grid[-1][ix], top_grid[-1][ix], top_grid[-1][ix + 1], bot_grid[-1][ix + 1]))
        f_nose.material_index = 0

    deck_core = create_mesh_from_bmesh('Deck_Core', bm, mat=m_deck_edge, smooth=True)
    deck_core.data.materials.append(m_grip)
    deck_core.data.materials.append(m_deck_bot_primary)
    deck_parts.append(deck_core)

    def build_surface_strip(name, y0, y1, w_fn, is_top, offset_z, mat_strip, steps=12):
        bms = bmesh.new()
        rows = []
        for i in range(steps + 1):
            t = i / float(steps)
            y = y0 + (y1 - y0) * t
            w = min(w_fn(t), deck_half_width(y) * 0.88)
            zt_c, zb_c = deck_z_profile(y, 0.0)
            zt_e, zb_e = deck_z_profile(y, w)
            z_c = (zt_c + offset_z) if is_top else (zb_c - offset_z)
            z_e = (zt_e + offset_z) if is_top else (zb_e - offset_z)
            rows.append([
                bms.verts.new((-w, y, z_e)),
                bms.verts.new((0.0, y, z_c)),
                bms.verts.new((+w, y, z_e)),
            ])
        for i in range(steps):
            r0, r1 = rows[i], rows[i + 1]
            if is_top:
                bms.faces.new((r0[0], r0[1], r1[1], r1[0]))
                bms.faces.new((r0[1], r0[2], r1[2], r1[1]))
            else:
                bms.faces.new((r0[1], r0[0], r1[0], r1[1]))
                bms.faces.new((r0[2], r0[1], r1[1], r1[2]))
        return create_mesh_from_bmesh(name, bms, mat=mat_strip, smooth=True)

    # Top sleek racing center graphic stripe + forward glowing kinetic arrow!
    deck_parts.append(build_surface_strip(
        'Deck_TopStripe', -0.45, 0.46,
        lambda t: 0.032 if t < 0.78 else 0.032 * (1.0 - 0.72 * ((t - 0.78) / 0.22)),
        is_top=True, offset_z=0.0022, mat_strip=m_deck_top_stripe,
    ))
    deck_parts.append(build_surface_strip(
        'Deck_NoseGlowAccent', 0.34, 0.465,
        lambda t: 0.017 * (1.0 - 0.80 * t),
        is_top=True, offset_z=0.0038, mat_strip=m_glow, steps=6,
    ))
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        pts_pin = []
        for i in range(9):
            y = -0.34 + 0.68 * (i / 8.0)
            zt, _ = deck_z_profile(y, 0.044)
            pts_pin.append((Vector((sx * 0.044, y, zt + 0.0022)), 0.0035, 0.0020))
        deck_parts.append(create_lofted_tube(
            f'Deck_TopPin_{tag}', pts_pin, segments=6, cap_start='dome', cap_end='dome', mat=m_gold
        ))

    # Underside graphic armor panel + contoured rounded nose/tail grind guards!
    deck_parts.append(build_surface_strip(
        'Deck_BotGraphicCenter', -0.45, 0.45,
        lambda t: 0.068 * (0.65 + 0.35 * math.sin(t * math.pi)),
        is_top=False, offset_z=0.0022, mat_strip=m_deck_bot_secondary,
    ))
    for sy, tag in [(-1, 'Tail'), (1, 'Nose')]:
        y_a = sy * 0.380
        y_b = sy * 0.485
        deck_parts.append(build_surface_strip(
            f'Deck_SkidGuard_{tag}', min(y_a, y_b), max(y_a, y_b),
            lambda t, s=sy: 0.072 * (1.0 - 0.55 * (t if s > 0 else (1.0 - t))),
            is_top=False, offset_z=0.0038, mat_strip=m_gold, steps=6,
        ))

    # TWIN GLOWING UNDERSIDE KINETIC ENERGY RAILS
    for sx, tag in [(-1, 'L'), (1, 'R')]:
        rail_pts = []
        for i in range(8):
            y = -0.255 + 0.510 * (i / 7.0)
            _, zb = deck_z_profile(y, 0.108)
            rail_pts.append((Vector((sx * 0.108, y, zb - 0.007)), 0.009, 0.0075))
        deck_parts.append(create_lofted_tube(
            f'Deck_KineticRail_{tag}', rail_pts, segments=8, cap_start='tip', cap_end='tip', mat=m_glow
        ))
        for by in [-0.16, 0.0, 0.16]:
            _, zb = deck_z_profile(by, 0.108)
            deck_parts.append(create_beveled_box(
                f'Deck_RailClamp_{tag}_{by:.2f}',
                center=Vector((sx * 0.108, by, zb - 0.005)),
                size=(0.022, 0.024, 0.015),
                bevel_width=0.003,
                bevel_segs=1,
                mat=m_metal_truck,
            ))

    # Solar-Glide integrated flush side winglet fins (curving smoothly directly from rear deck edge!)
    if theme == 'aero':
        for sx, tag in [(-1, 'L'), (1, 'R')]:
            fin_pts = eval_catmull_rom([
                (Vector((sx * 0.136, -0.08, 0.133)), 0.008, 0.006),
                (Vector((sx * 0.156, -0.25, 0.137)), 0.013, 0.007),
                (Vector((sx * 0.152, -0.40, 0.155)), 0.007, 0.005),
            ], samples_per_seg=2)
            deck_parts.append(create_lofted_tube(
                f'Deck_SolarFin_{tag}', fin_pts, segments=8, cap_start='tip', cap_end='tip', mat=m_glow
            ))

    # Center underside kinetic core pod
    deck_parts.append(create_sculpted_sphere(
        'Deck_CorePodFrame',
        center=Vector((0.0, 0.0, deck_top_z - deck_thick - 0.006)),
        radii=(0.044, 0.088, 0.013),
        u_segs=12,
        v_segs=8,
        mat=m_metal_truck,
    ))
    deck_parts.append(create_sculpted_sphere(
        'Deck_CorePodGlow',
        center=Vector((0.0, 0.0, deck_top_z - deck_thick - 0.013)),
        radii=(0.028, 0.064, 0.008),
        u_segs=10,
        v_segs=6,
        mat=m_glow,
    ))

    # 8 Gold Hardware Mounting Bolts
    for ty in [-truck_y, truck_y]:
        for bx in [-0.032, 0.032]:
            for by_off in [-0.034, 0.034]:
                zt, _ = deck_z_profile(ty + by_off, abs(bx))
                deck_parts.append(create_cylinder(
                    f'Deck_Bolt_{ty:.2f}_{bx:.2f}_{by_off:.2f}',
                    Vector((bx, ty + by_off, zt - 0.001)),
                    Vector((bx, ty + by_off, zt + 0.003)),
                    r0=0.0055,
                    r1=0.0055,
                    segs=6,
                    mat=m_gold,
                ))

    join_into_pivot_node('Deck', deck_parts, Vector((0.0, 0.0, 0.132)), parent=board_root)

    # =========================================================================
    # 2. TRUCKS (TruckF at +Y / glTF -Z, TruckR at -Y / glTF +Z)
    # =========================================================================
    for sy, tname in [(+1, 'TruckF'), (-1, 'TruckR')]:
        ty = sy * truck_y
        truck_pivot = Vector((0.0, ty, 0.088))
        t_parts = []

        t_parts.append(create_beveled_box(
            f'{tname}_Baseplate',
            center=Vector((0.0, ty, deck_top_z - deck_thick - 0.007)),
            size=(0.084, 0.098, 0.016),
            bevel_width=0.004,
            bevel_segs=1,
            mat=m_metal_truck,
        ))
        t_parts.append(create_cylinder(
            f'{tname}_PivotArm',
            Vector((0.0, ty + sy * 0.030, deck_top_z - deck_thick - 0.012)),
            Vector((0.0, ty, wheel_r + 0.004)),
            r0=0.018,
            r1=0.015,
            segs=8,
            mat=m_metal_truck,
        ))
        t_parts.append(create_cylinder(
            f'{tname}_Bushing',
            Vector((0.0, ty - sy * 0.012, deck_top_z - deck_thick - 0.014)),
            Vector((0.0, ty - sy * 0.004, wheel_r + 0.014)),
            r0=0.017,
            r1=0.015,
            segs=10,
            mat=m_bushing,
        ))
        t_parts.append(create_cylinder(
            f'{tname}_KingpinNut',
            Vector((0.0, ty - sy * 0.003, wheel_r + 0.006)),
            Vector((0.0, ty - sy * 0.002, wheel_r + 0.018)),
            r0=0.011,
            r1=0.011,
            segs=6,
            mat=m_gold,
        ))
        t_parts.append(create_cylinder(
            f'{tname}_HangerCore',
            Vector((-0.095, ty, wheel_r)),
            Vector((+0.095, ty, wheel_r)),
            r0=0.016,
            r1=0.016,
            segs=10,
            bevel_ends=0.003,
            mat=m_metal_truck,
        ))
        t_parts.append(create_sculpted_sphere(
            f'{tname}_HangerCenter',
            center=Vector((0.0, ty, wheel_r + 0.006)),
            radii=(0.032, 0.022, 0.022),
            u_segs=10,
            v_segs=6,
            mat=m_metal_truck,
        ))
        t_parts.append(create_cylinder(
            f'{tname}_Axle',
            Vector((-wheel_x - 0.012, ty, wheel_r)),
            Vector((+wheel_x + 0.012, ty, wheel_r)),
            r0=0.0065,
            r1=0.0065,
            segs=8,
            mat=m_gold,
        ))

        join_into_pivot_node(tname, t_parts, truck_pivot, parent=board_root)

    # =========================================================================
    # 3. 4 WHEELS (WheelFL, WheelFR, WheelRL, WheelRR) — pivoted at axle centers!
    # =========================================================================
    wheel_specs = [
        ('WheelFL', -1, +1),
        ('WheelFR', +1, +1),
        ('WheelRL', -1, -1),
        ('WheelRR', +1, -1),
    ]

    for wname, sx, sy in wheel_specs:
        wx = sx * wheel_x
        wy = sy * truck_y
        w_pivot = Vector((wx, wy, wheel_r))
        w_parts = []

        bm_w = bmesh.new()
        radial_segs = 18
        prof = [
            (-wheel_w * 0.50, wheel_r * 0.72),
            (-wheel_w * 0.44, wheel_r * 0.94),
            (-wheel_w * 0.30, wheel_r * 1.00),
            (+wheel_w * 0.30, wheel_r * 1.00),
            (+wheel_w * 0.44, wheel_r * 0.94),
            (+wheel_w * 0.50, wheel_r * 0.72),
        ]
        rings = []
        for dx, rad in prof:
            ring = []
            for s in range(radial_segs):
                th = (2.0 * math.pi * s) / radial_segs
                ring.append(bm_w.verts.new((wx + dx, wy + math.cos(th) * rad, wheel_r + math.sin(th) * rad)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for s in range(radial_segs):
                sn = (s + 1) % radial_segs
                bm_w.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
        bm_w.faces.new(list(reversed(rings[0])))
        bm_w.faces.new(rings[-1])
        w_parts.append(create_mesh_from_bmesh(f'{wname}_Tire', bm_w, mat=m_tire, smooth=True))

        for face_sign, ftag in [(-1, 'In'), (1, 'Out')]:
            w_parts.append(create_sculpted_torus(
                f'{wname}_GlowRim_{ftag}',
                center=Vector((wx + face_sign * (wheel_w * 0.48), wy, wheel_r)),
                major_rx=wheel_r * 0.68,
                major_ry=wheel_r * 0.68,
                minor_r=0.0048,
                minor_z_scale=1.0,
                major_segs=14,
                minor_segs=6,
                rotation=(0.0, math.pi * 0.5, 0.0),
                mat=m_glow,
            ))

        w_parts.append(create_cylinder(
            f'{wname}_Hub',
            Vector((wx - wheel_w * 0.52, wy, wheel_r)),
            Vector((wx + wheel_w * 0.52, wy, wheel_r)),
            r0=wheel_r * 0.34,
            r1=wheel_r * 0.34,
            segs=10,
            bevel_ends=0.002,
            mat=m_gold,
        ))
        for sp_i in range(4):
            ang = sp_i * (math.pi * 0.5)
            w_parts.append(create_beveled_box(
                f'{wname}_Spoke_{sp_i}',
                center=Vector((wx + sx * (wheel_w * 0.49), wy, wheel_r)),
                size=(0.006, wheel_r * 1.18, 0.007),
                bevel_width=0.001,
                bevel_segs=1,
                rotation=(ang, 0.0, 0.0),
                mat=m_metal_truck,
            ))

        join_into_pivot_node(wname, w_parts, w_pivot, parent=board_root)

    dz = ground_root_children(board_root, target_z=0.0)
    print(f'{theme.upper()} Skateboard grounding shift dz = {dz:.6f}m')
    print_scene_summary(f'SKATEBOARD ({theme.upper()})')
    export_glb(filepath)


if __name__ == '__main__':
    build_volt_skater(os.path.join(OUT_DIR, 'volt_skater.glb'))
    build_kinetic_skateboard(os.path.join(OUT_DIR, 'skateboard_volt.glb'), theme='volt')
