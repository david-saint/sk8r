"""Shared Blender 5.2 procedural sculpting & export utilities for SK8R: INCURSION POINT characters & boards."""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


def clear_scene():
    """Completely reset the Blender scene to an empty state."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def srgb_to_linear_channel(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str, alpha=1.0):
    """Convert #RRGGBB hex color to linear RGBA tuple for Blender shader nodes."""
    h = hex_str.lstrip('#')
    r = srgb_to_linear_channel(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear_channel(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear_channel(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def make_material(
    name,
    hex_color,
    roughness=0.45,
    metallic=0.0,
    emission_hex=None,
    emission_strength=0.0,
    clearcoat=0.0,
    clearcoat_roughness=0.15,
    alpha=1.0,
    specular_ior_level=0.5,
):
    """Create a Blender 5.2 Principled BSDF material with guarded socket access."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True

    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    def set_sock(sock_name, val):
        if sock_name in bsdf.inputs:
            bsdf.inputs[sock_name].default_value = val

    rgba = hex_to_linear_rgba(hex_color, alpha)
    set_sock('Base Color', rgba)
    set_sock('Metallic', float(metallic))
    set_sock('Roughness', float(roughness))
    set_sock('Specular IOR Level', float(specular_ior_level))
    set_sock('Alpha', float(alpha))
    set_sock('Coat Weight', float(clearcoat))
    set_sock('Coat Roughness', float(clearcoat_roughness))

    if emission_hex is not None and emission_strength > 0.0:
        set_sock('Emission Color', hex_to_linear_rgba(emission_hex, 1.0))
        set_sock('Emission Strength', float(emission_strength))
    else:
        set_sock('Emission Strength', 0.0)

    if alpha < 0.999 and hasattr(mat, 'blend_method'):
        mat.blend_method = 'BLEND'

    return mat


def link_object(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def assign_material(obj, mat):
    if mat is None:
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def smooth_mesh(mesh, smooth=True):
    for p in mesh.polygons:
        p.use_smooth = smooth


def create_mesh_from_bmesh(name, bm, mat=None, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    smooth_mesh(mesh, smooth=smooth)
    obj = bpy.data.objects.new(name, mesh)
    link_object(obj)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def eval_catmull_rom(ctrl_pts, samples_per_seg=4):
    """Evaluate a smooth 3D Catmull-Rom spline through control points [(Vector, rx, ry), ...]."""
    n = len(ctrl_pts)
    if n < 2:
        return ctrl_pts

    def get_pt(idx):
        return ctrl_pts[max(0, min(n - 1, idx))]

    out = []
    for i in range(n - 1):
        p0, rx0, ry0 = get_pt(i - 1)
        p1, rx1, ry1 = get_pt(i)
        p2, rx2, ry2 = get_pt(i + 1)
        p3, rx3, ry3 = get_pt(i + 2)
        steps = samples_per_seg if i < n - 2 else samples_per_seg + 1
        for s in range(steps):
            t = s / float(samples_per_seg)
            t2 = t * t
            t3 = t2 * t
            pos = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            rx = max(1e-4, 0.5 * (
                (2.0 * rx1)
                + (-rx0 + rx2) * t
                + (2.0 * rx0 - 5.0 * rx1 + 4.0 * rx2 - rx3) * t2
                + (-rx0 + 3.0 * rx1 - 3.0 * rx2 + rx3) * t3
            ))
            ry = max(1e-4, 0.5 * (
                (2.0 * ry1)
                + (-ry0 + ry2) * t
                + (2.0 * ry0 - 5.0 * ry1 + 4.0 * ry2 - ry3) * t2
                + (-ry0 + 3.0 * ry1 - 3.0 * ry2 + ry3) * t3
            ))
            out.append((pos, rx, ry))
    return out


def compute_bishop_frames(points, initial_up=Vector((0, 0, 1))):
    """Parallel-transport (Bishop) frames along a 3D polyline to prevent twisting artifacts."""
    n = len(points)
    tangents = []
    for i in range(n):
        if i == 0:
            t = points[1] - points[0]
        elif i == n - 1:
            t = points[-1] - points[-2]
        else:
            t = points[i + 1] - points[i - 1]
        if t.length < 1e-7:
            t = Vector((0, 1, 0))
        tangents.append(t.normalized())

    t0 = tangents[0]
    ref = initial_up.normalized()
    if abs(t0.dot(ref)) > 0.95:
        ref = Vector((1, 0, 0)) if abs(t0.x) < 0.8 else Vector((0, 1, 0))
    u0 = (ref - t0 * ref.dot(t0)).normalized()
    v0 = t0.cross(u0).normalized()

    frames = [(t0, u0, v0)]
    for i in range(1, n):
        t_prev, u_prev, _ = frames[-1]
        t_curr = tangents[i]
        axis = t_prev.cross(t_curr)
        if axis.length > 1e-6:
            axis.normalize()
            angle = math.acos(max(-1.0, min(1.0, t_prev.dot(t_curr))))
            rot = Matrix.Rotation(angle, 3, axis)
            u_curr = (rot @ u_prev).normalized()
        else:
            u_curr = u_prev.copy()
        u_curr = (u_curr - t_curr * u_curr.dot(t_curr)).normalized()
        v_curr = t_curr.cross(u_curr).normalized()
        frames.append((t_curr, u_curr, v_curr))
    return frames


def create_lofted_tube(
    name,
    stations,
    segments=12,
    cap_start='dome',
    cap_end='tip',
    mat=None,
    profile_fn=None,
    initial_up=Vector((0, 0, 1)),
    smooth=True,
):
    """
    Create a smooth sculptural tube lofted along stations = [(Vector, r_u, r_v), ...].
    cap_start / cap_end: 'none', 'flat', 'dome', 'tip'
    """
    bm = bmesh.new()
    pts = [s[0] for s in stations]
    frames = compute_bishop_frames(pts, initial_up=initial_up)
    n_st = len(stations)
    rings = []

    for idx, (pos, ru, rv) in enumerate(stations):
        t = idx / float(max(1, n_st - 1))
        _, u, v = frames[idx]
        ring = []
        for s in range(segments):
            theta = (2.0 * math.pi * s) / segments
            if profile_fn is not None:
                cu, cv = profile_fn(theta, t, ru, rv)
            else:
                cu = math.cos(theta) * ru
                cv = math.sin(theta) * rv
            vert = bm.verts.new(pos + u * cu + v * cv)
            ring.append(vert)
        rings.append(ring)

    for i in range(n_st - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if cap_start == 'flat':
        bm.faces.new(list(reversed(rings[0])))
    elif cap_start == 'tip':
        t0 = frames[0][0]
        tip_pos = stations[0][0] - t0 * (0.5 * (stations[0][1] + stations[0][2]))
        tip_v = bm.verts.new(tip_pos)
        r0 = rings[0]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[sn], r0[s], tip_v))
    elif cap_start == 'dome':
        t0, u0, v0 = frames[0]
        pos0, ru0, rv0 = stations[0]
        r_avg = 0.5 * (ru0 + rv0)
        mid_ring = []
        for s in range(segments):
            theta = (2.0 * math.pi * s) / segments
            cu = math.cos(theta) * ru0 * 0.65
            cv = math.sin(theta) * rv0 * 0.65
            mid_ring.append(bm.verts.new(pos0 - t0 * (r_avg * 0.45) + u0 * cu + v0 * cv))
        tip_v = bm.verts.new(pos0 - t0 * (r_avg * 0.78))
        r0 = rings[0]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[sn], r0[s], mid_ring[s], mid_ring[sn]))
            bm.faces.new((mid_ring[sn], mid_ring[s], tip_v))

    if cap_end == 'flat':
        bm.faces.new(rings[-1])
    elif cap_end == 'tip':
        tn = frames[-1][0]
        r_avg = 0.5 * (stations[-1][1] + stations[-1][2])
        tip_pos = stations[-1][0] + tn * max(0.008, r_avg * 1.35)
        tip_v = bm.verts.new(tip_pos)
        rn = rings[-1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((rn[s], rn[sn], tip_v))
    elif cap_end == 'dome':
        tn, un, vn = frames[-1]
        posn, run, rvn = stations[-1]
        r_avg = 0.5 * (run + rvn)
        mid_ring = []
        for s in range(segments):
            theta = (2.0 * math.pi * s) / segments
            cu = math.cos(theta) * run * 0.65
            cv = math.sin(theta) * rvn * 0.65
            mid_ring.append(bm.verts.new(posn + tn * (r_avg * 0.45) + un * cu + vn * cv))
        tip_v = bm.verts.new(posn + tn * (r_avg * 0.78))
        rn = rings[-1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((rn[s], rn[sn], mid_ring[sn], mid_ring[s]))
            bm.faces.new((mid_ring[s], mid_ring[sn], tip_v))

    return create_mesh_from_bmesh(name, bm, mat=mat, smooth=smooth)


def create_sculpted_sphere(
    name,
    center=Vector((0, 0, 0)),
    radii=(0.1, 0.1, 0.1),
    u_segs=16,
    v_segs=12,
    deform_fn=None,
    mat=None,
    rotation=(0, 0, 0),
    smooth=True,
):
    """Create a smooth sculpted ellipsoid with optional custom vertex deformation in local unit space."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    rx, ry, rz = radii
    rot_m = Euler(rotation, 'XYZ').to_matrix().to_4x4()
    center_v = Vector(center)

    for v in bm.verts:
        p = v.co.copy()
        if deform_fn is not None:
            p = deform_fn(p)
        p = Vector((p.x * rx, p.y * ry, p.z * rz))
        p = (rot_m @ p) + center_v
        v.co = p

    return create_mesh_from_bmesh(name, bm, mat=mat, smooth=smooth)


def create_sculpted_torus(
    name,
    center=Vector((0, 0, 0)),
    major_rx=0.1,
    major_ry=0.1,
    minor_r=0.025,
    minor_z_scale=1.0,
    major_segs=16,
    minor_segs=8,
    rotation=(0, 0, 0),
    deform_fn=None,
    mat=None,
    smooth=True,
):
    """Create a sculpted elliptical ring/cuff torus."""
    bm = bmesh.new()
    rings = []
    rot_m = Euler(rotation, 'XYZ').to_matrix().to_4x4()
    center_v = Vector(center)

    for i in range(major_segs):
        phi = (2.0 * math.pi * i) / major_segs
        cp, sp = math.cos(phi), math.sin(phi)
        cx, cy = cp * major_rx, sp * major_ry
        rad = Vector((cp, sp, 0.0))
        ring = []
        for j in range(minor_segs):
            theta = (2.0 * math.pi * j) / minor_segs
            ct, st = math.cos(theta), math.sin(theta)
            p = Vector((cx, cy, 0.0)) + rad * (ct * minor_r) + Vector((0, 0, st * minor_r * minor_z_scale))
            if deform_fn is not None:
                p = deform_fn(p, phi, theta)
            p = (rot_m @ p) + center_v
            ring.append(bm.verts.new(p))
        rings.append(ring)

    for i in range(major_segs):
        r0 = rings[i]
        r1 = rings[(i + 1) % major_segs]
        for j in range(minor_segs):
            jn = (j + 1) % minor_segs
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))

    return create_mesh_from_bmesh(name, bm, mat=mat, smooth=smooth)


def create_beveled_box(
    name,
    center=Vector((0, 0, 0)),
    size=(0.1, 0.1, 0.1),
    bevel_width=0.008,
    bevel_segs=1,
    rotation=(0, 0, 0),
    mat=None,
    smooth=True,
):
    """Create a clean beveled block (great for buckles, goggle clasps, skateboard trucks)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel_width > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel_width,
            offset_type='OFFSET',
            segments=bevel_segs,
            profile=0.5,
            affect='EDGES',
            clamp_overlap=True,
        )
    rot_m = Euler(rotation, 'XYZ').to_matrix().to_4x4()
    center_v = Vector(center)
    for v in bm.verts:
        v.co = (rot_m @ v.co) + center_v
    return create_mesh_from_bmesh(name, bm, mat=mat, smooth=smooth)


def create_cylinder(
    name,
    p0,
    p1,
    r0,
    r1=None,
    segs=12,
    cap=True,
    bevel_ends=0.0,
    mat=None,
    smooth=True,
):
    """Create a smooth cylinder/frustum between world points p0 and p1."""
    if r1 is None:
        r1 = r0
    p0 = Vector(p0)
    p1 = Vector(p1)
    axis = p1 - p0
    length = axis.length
    if length < 1e-6:
        length = 1e-4
        axis = Vector((0, 0, 1))
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=segs,
        radius1=r0,
        radius2=r1,
        depth=length,
    )
    if bevel_ends > 0.0 and cap:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5]
        if cap_edges:
            bmesh.ops.bevel(
                bm,
                geom=cap_edges,
                offset=bevel_ends,
                offset_type='OFFSET',
                segments=1,
                profile=0.5,
                affect='EDGES',
                clamp_overlap=True,
            )
    mid = (p0 + p1) * 0.5
    q = Vector((0, 0, 1)).rotation_difference(axis.normalized())
    rot_m = q.to_matrix().to_4x4()
    for v in bm.verts:
        v.co = (rot_m @ v.co) + mid
    return create_mesh_from_bmesh(name, bm, mat=mat, smooth=smooth)


def create_pointed_ear(
    name,
    base_pos,
    tip_offset,
    width=0.09,
    depth=0.06,
    mat_outer=None,
    mat_inner=None,
    inner_scale=0.62,
    lean_fwd=0.02,
):
    """
    Create a sculpted stylized pointed ear (outer fur shell + clean proud inner hollow)
    with zero poke-through!
    """
    base = Vector(base_pos)
    tip = base + Vector(tip_offset)
    up_dir = (tip - base).normalized()
    fwd = Vector((0, 1, 0))
    fwd = (fwd - up_dir * fwd.dot(up_dir))
    if fwd.length < 1e-4:
        fwd = Vector((0, 0, 1))
    fwd.normalize()
    side = up_dir.cross(fwd).normalized()

    segs = 10
    rings_spec = [
        (0.00, 1.00, 1.00, 0.000),
        (0.24, 0.94, 0.90, 0.008),
        (0.52, 0.72, 0.70, 0.012),
        (0.78, 0.40, 0.44, 0.008),
        (0.94, 0.14, 0.18, 0.003),
    ]

    bm = bmesh.new()
    rings = []
    ear_len = (tip - base).length
    for frac, sw, sd, cup in rings_spec:
        center = base + up_dir * (frac * ear_len) + fwd * (frac * lean_fwd)
        ring = []
        for s in range(segs):
            th = (2.0 * math.pi * s) / segs
            c_side = math.cos(th) * (width * 0.5 * sw)
            st = math.sin(th)
            if st > 0:
                c_fwd = st * (depth * 0.28 * sd) - cup
            else:
                c_fwd = st * (depth * 0.68 * sd)
            ring.append(bm.verts.new(center + side * c_side + fwd * c_fwd))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    tip_v = bm.verts.new(tip + fwd * lean_fwd)
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((rings[-1][s], rings[-1][sn], tip_v))

    outer_obj = create_mesh_from_bmesh(name + '_Outer', bm, mat=mat_outer, smooth=True)
    objs = [outer_obj]

    if mat_inner is not None:
        # Clean proud triangular inner ear patch seated cleanly in front of the cupped front face
        bm2 = bmesh.new()
        inner_rings_spec = [
            (0.14, 0.68, 0.24),
            (0.38, 0.60, 0.22),
            (0.62, 0.40, 0.18),
            (0.82, 0.16, 0.12),
        ]
        irings = []
        for frac, sw, sd in inner_rings_spec:
            center = base + up_dir * (frac * ear_len) + fwd * (frac * lean_fwd + depth * 0.26 * (1.0 - frac * 0.30))
            ring = []
            for s in range(8):
                th = (2.0 * math.pi * s) / 8
                c_side = math.cos(th) * (width * 0.5 * sw * inner_scale / 0.62)
                c_fwd = math.sin(th) * (depth * 0.18 * sd)
                ring.append(bm2.verts.new(center + side * c_side + fwd * c_fwd))
            irings.append(ring)
        for i in range(len(irings) - 1):
            r0, r1 = irings[i], irings[i + 1]
            for s in range(8):
                sn = (s + 1) % 8
                bm2.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
        bm2.faces.new(list(reversed(irings[0])))
        itip = bm2.verts.new(base + up_dir * (0.90 * ear_len) + fwd * (0.90 * lean_fwd + depth * 0.12))
        for s in range(8):
            sn = (s + 1) % 8
            bm2.faces.new((irings[-1][s], irings[-1][sn], itip))
        inner_obj = create_mesh_from_bmesh(name + '_Inner', bm2, mat=mat_inner, smooth=True)
        objs.append(inner_obj)

    return objs


def create_speed_sneaker(
    prefix,
    ankle_x,
    sole_z,
    side_sign,
    shoe_len=0.31,
    shoe_w=0.145,
    shoe_h=0.135,
    mat_red=None,
    mat_white=None,
    mat_gold=None,
    mat_sole=None,
    mat_sole_rib=None,
    mat_glow=None,
    add_buckle=True,
    add_jet_anklet=False,
    toe_white_tip=False,
):
    """
    Sculpt iconic Sonic / Tails speed sneakers with razor-clean red/white color seams,
    ribbed grind soles, gleaming gold outer buckles (Volt) or glowing cyan Jet Anklets (Aero),
    and chunky rolled white sock cuffs!
    Grounded cleanly at exact Z = sole_z, facing +Y in Blender (-Z in glTF).
    """
    objs = []
    y_center = 0.052
    sole_h = 0.030

    # 1. Sculpted Sole Base (bottom at exact Z = sole_z)
    bm_sole = bmesh.new()
    segs_u = 18
    z_layers = [
        (0.000, 0.92),
        (0.006, 0.99),
        (0.022, 1.02),
        (sole_h, 0.98),
    ]
    rings = []
    for dz, scale_xy in z_layers:
        ring = []
        for s in range(segs_u):
            th = (2.0 * math.pi * s) / segs_u
            ct, st = math.cos(th), math.sin(th)
            y_norm = st
            if y_norm > 0.15:
                width_mod = 1.04 - 0.20 * max(0.0, (y_norm - 0.45) / 0.55) ** 2
            elif y_norm < -0.2:
                width_mod = 0.86
            else:
                width_mod = 0.90

            toe_lift = 0.0
            if dz > 0.004 and y_norm > 0.75:
                toe_lift = 0.009 * ((y_norm - 0.75) / 0.25) ** 2

            px = ankle_x + ct * (shoe_w * 0.5 * width_mod * scale_xy)
            py = y_center + st * (shoe_len * 0.5 * scale_xy)
            pz = sole_z + dz + toe_lift
            ring.append(bm_sole.verts.new((px, py, pz)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs_u):
            sn = (s + 1) % segs_u
            bm_sole.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm_sole.faces.new(list(reversed(rings[0])))
    bm_sole.faces.new(rings[-1])
    objs.append(create_mesh_from_bmesh(prefix + '_Sole', bm_sole, mat=mat_sole, smooth=True))

    # 2. Geometric Ribbed Grind Treads along bottom edge
    rib_count = 7
    for r_i in range(rib_count):
        frac = -0.76 + 1.52 * (r_i / float(rib_count - 1))
        ry = y_center + frac * (shoe_len * 0.44)
        w_at_y = shoe_w * (0.82 if frac < -0.2 else (0.86 if frac < 0.2 else 0.90 * (1.0 - 0.35 * max(0.0, frac - 0.4))))
        objs.append(create_beveled_box(
            f'{prefix}_Rib_{r_i}',
            center=Vector((ankle_x, ry, sole_z + 0.0045)),
            size=(w_at_y, 0.012, 0.009),
            bevel_width=0.0015,
            bevel_segs=1,
            mat=mat_sole_rib or mat_sole,
            smooth=False,
        ))

    # 3. Sculpted Speed Sneaker Upper built as longitudinal arch loft along Y!
    # Why longitudinal loft? Because cross-section rings run cleanly perpendicular to Y, so:
    # - Volt's crisp white midfoot stripe is an EXACT clean raised band wrapping 100% outside the crimson upper!
    # - Aero's iconic red-heel / white-toe split happens along an EXACT crisp vertical cross-section ring! ZERO jagged seam!
    bm_up = bmesh.new()
    arch_segs = 14  # around each cross-section from left sole -> over instep -> right sole -> flat underside
    # Longitudinal stations: (y_norm in [-1, 1], half_w_scale, height_scale, mat_hint)
    # y_norm = -1 (heel back), y_norm = +1 (sleek toe tip)
    y_stations = [
        (-0.98, 0.38, 0.46),
        (-0.88, 0.74, 0.80),
        (-0.68, 0.86, 0.96),
        (-0.42, 0.90, 1.00),
        (-0.18, 0.92, 0.97),  # Back edge of Volt white strap / Aero split!
        (+0.02, 0.97, 0.88),  # Center of midfoot strap!
        (+0.22, 1.01, 0.76),  # Front edge of Volt white strap!
        (+0.50, 0.98, 0.62),
        (+0.76, 0.84, 0.47),
        (+0.93, 0.56, 0.30),
        (+1.00, 0.24, 0.16),
    ]

    up_rings = []
    for yi, (yn, ws, hs) in enumerate(y_stations):
        py = y_center + yn * (shoe_len * 0.495)
        rx = shoe_w * 0.495 * ws
        rz = shoe_h * 0.84 * hs
        ring = []
        # 11 points over the dome arch from angle 0 (right) -> pi (left) + 1 bottom-center anchor
        for a_i in range(arch_segs):
            ang = math.pi * (a_i / float(arch_segs - 1))
            ca, sa = math.cos(ang), math.sin(ang)
            # Slight fuller shoulder on arch sides for sleek athletic sneaker cross-section
            px = ankle_x + ca * rx
            pz = sole_z + sole_h - 0.004 + (sa ** 0.86) * rz
            ring.append(bm_up.verts.new((px, py, pz)))
        up_rings.append(ring)

    # Material slots on upper: 0 = red, 1 = white
    for yi in range(len(up_rings) - 1):
        r0, r1 = up_rings[yi], up_rings[yi + 1]
        y_mid = 0.5 * (y_stations[yi][0] + y_stations[yi + 1][0])
        if toe_white_tip:
            # Aero / Tails iconic crisp crimson back half + snowy white front toe half!
            mat_idx = 1 if y_mid > 0.02 else 0
        else:
            # Volt / Sonic crimson body with bold crisp white midfoot stripe!
            mat_idx = 1 if (-0.18 <= y_mid <= 0.22) else 0

        for a_i in range(arch_segs - 1):
            f = bm_up.faces.new((r0[a_i], r0[a_i + 1], r1[a_i + 1], r1[a_i]))
            f.material_index = mat_idx
        # Close bottom underside cleanly inside sole
        f_bot = bm_up.faces.new((r0[-1], r0[0], r1[0], r1[-1]))
        f_bot.material_index = mat_idx

    # Cap heel & toe ends
    f_heel = bm_up.faces.new(list(reversed(up_rings[0])))
    f_heel.material_index = 0
    f_toe = bm_up.faces.new(up_rings[-1])
    f_toe.material_index = 1 if toe_white_tip else 0

    upper_obj = create_mesh_from_bmesh(prefix + '_Upper', bm_up, mat=mat_red, smooth=True)
    upper_obj.data.materials.append(mat_white)
    objs.append(upper_obj)

    # Raised sculpted white strap relief band wrapping OUTSIDE the instep (zero clipping!)
    if not toe_white_tip:
        # Raised Volt midfoot strap band for crisp 3D depth over the white midfoot zone
        bm_band = bmesh.new()
        band_rings = []
        for yn_b, ws_b, hs_b in [(-0.17, 0.94, 0.99), (+0.02, 0.99, 0.90), (+0.21, 1.03, 0.78)]:
            py = y_center + yn_b * (shoe_len * 0.495)
            rx = shoe_w * 0.515 * ws_b
            rz = shoe_h * 0.87 * hs_b
            ring = []
            for a_i in range(arch_segs):
                ang = math.pi * (a_i / float(arch_segs - 1))
                ca, sa = math.cos(ang), math.sin(ang)
                px = ankle_x + ca * rx
                pz = sole_z + sole_h - 0.002 + (sa ** 0.86) * rz
                ring.append(bm_band.verts.new((px, py, pz)))
            band_rings.append(ring)
        # Extrude slightly inward so strap has clean side edges!
        inner_r0 = [bm_band.verts.new(v.co + Vector((0, 0, -0.008))) for v in band_rings[0]]
        inner_r2 = [bm_band.verts.new(v.co + Vector((0, 0, -0.008))) for v in band_rings[2]]
        for a_i in range(arch_segs - 1):
            bm_band.faces.new((band_rings[0][a_i], band_rings[0][a_i + 1], band_rings[1][a_i + 1], band_rings[1][a_i]))
            bm_band.faces.new((band_rings[1][a_i], band_rings[1][a_i + 1], band_rings[2][a_i + 1], band_rings[2][a_i]))
            bm_band.faces.new((inner_r0[a_i], inner_r0[a_i + 1], band_rings[0][a_i + 1], band_rings[0][a_i]))
            bm_band.faces.new((band_rings[2][a_i], band_rings[2][a_i + 1], inner_r2[a_i + 1], inner_r2[a_i]))
        objs.append(create_mesh_from_bmesh(prefix + '_StrapRelief', bm_band, mat=mat_white, smooth=True))
    else:
        # Raised crisp white piping ridge right along Aero's red/white sneaker seam!
        bm_pipe = bmesh.new()
        pipe_rings = []
        for yn_p, ws_p, hs_p in [(-0.02, 0.98, 0.92), (+0.06, 1.00, 0.86)]:
            py = y_center + yn_p * (shoe_len * 0.495)
            rx = shoe_w * 0.515 * ws_p
            rz = shoe_h * 0.87 * hs_p
            ring = []
            for a_i in range(arch_segs):
                ang = math.pi * (a_i / float(arch_segs - 1))
                ca, sa = math.cos(ang), math.sin(ang)
                ring.append(bm_pipe.verts.new((ankle_x + ca * rx, py, sole_z + sole_h - 0.002 + (sa ** 0.86) * rz)))
            pipe_rings.append(ring)
        for a_i in range(arch_segs - 1):
            bm_pipe.faces.new((pipe_rings[0][a_i], pipe_rings[0][a_i + 1], pipe_rings[1][a_i + 1], pipe_rings[1][a_i]))
        objs.append(create_mesh_from_bmesh(prefix + '_SeamPipe', bm_pipe, mat=mat_white, smooth=True))

    # 4. Gleaming Gold Rectangular Side Buckle on Outer Side (seated cleanly on the white strap!)
    if add_buckle and mat_gold is not None:
        bx = ankle_x + side_sign * (shoe_w * 0.525)
        by = y_center + 0.006
        bz = sole_z + sole_h + 0.036
        fw, fh, ft = 0.058, 0.036, 0.011
        bar_t = 0.008
        objs.append(create_beveled_box(prefix + '_BuckleTop', Vector((bx, by, bz + fh * 0.5 - bar_t * 0.5)), (ft, fw, bar_t), 0.002, 1, mat=mat_gold))
        objs.append(create_beveled_box(prefix + '_BuckleBot', Vector((bx, by, bz - fh * 0.5 + bar_t * 0.5)), (ft, fw, bar_t), 0.002, 1, mat=mat_gold))
        objs.append(create_beveled_box(prefix + '_BuckleF', Vector((bx, by + fw * 0.5 - bar_t * 0.5, bz)), (ft, bar_t, fh), 0.002, 1, mat=mat_gold))
        objs.append(create_beveled_box(prefix + '_BuckleR', Vector((bx, by - fw * 0.5 + bar_t * 0.5, bz)), (ft, bar_t, fh), 0.002, 1, mat=mat_gold))
        objs.append(create_beveled_box(prefix + '_BuckleProng', Vector((bx + side_sign * 0.002, by, bz)), (ft * 0.8, 0.007, fh * 0.78), 0.0015, 1, mat=mat_gold))

    # 5. Chunky Folded White Sock Cuff
    cuff_z = sole_z + sole_h + shoe_h * 0.74
    cuff_y = -0.006
    objs.append(create_sculpted_torus(
        prefix + '_SockCuffLower',
        center=Vector((ankle_x, cuff_y, cuff_z)),
        major_rx=0.056,
        major_ry=0.062,
        minor_r=0.025,
        minor_z_scale=1.18,
        major_segs=14,
        minor_segs=8,
        rotation=(0.14, 0.0, 0.0),
        mat=mat_white,
        smooth=True,
    ))
    objs.append(create_sculpted_torus(
        prefix + '_SockCuffUpper',
        center=Vector((ankle_x, cuff_y - 0.004, cuff_z + 0.032)),
        major_rx=0.050,
        major_ry=0.054,
        minor_r=0.021,
        minor_z_scale=1.05,
        major_segs=14,
        minor_segs=8,
        rotation=(0.10, 0.0, 0.0),
        mat=mat_white,
        smooth=True,
    ))

    # 6. Glowing Cyan Jet Anklet Thruster Ring (Aero's passive buff!)
    if add_jet_anklet and mat_glow is not None:
        jet_z = cuff_z + 0.056
        objs.append(create_sculpted_torus(
            prefix + '_JetRingFrame',
            center=Vector((ankle_x, cuff_y - 0.006, jet_z)),
            major_rx=0.048,
            major_ry=0.052,
            minor_r=0.011,
            minor_z_scale=1.2,
            major_segs=14,
            minor_segs=6,
            mat=mat_gold or mat_sole,
            smooth=True,
        ))
        objs.append(create_sculpted_torus(
            prefix + '_JetRingGlow',
            center=Vector((ankle_x, cuff_y - 0.006, jet_z)),
            major_rx=0.054,
            major_ry=0.058,
            minor_r=0.0065,
            minor_z_scale=0.9,
            major_segs=14,
            minor_segs=6,
            mat=mat_glow,
            smooth=True,
        ))
        objs.append(create_cylinder(
            prefix + '_JetNozzle',
            Vector((ankle_x, cuff_y - 0.048, jet_z + 0.004)),
            Vector((ankle_x, cuff_y - 0.086, jet_z - 0.008)),
            r0=0.015,
            r1=0.020,
            segs=10,
            mat=mat_gold or mat_sole,
        ))
        objs.append(create_cylinder(
            prefix + '_JetNozzleGlow',
            Vector((ankle_x, cuff_y - 0.078, jet_z - 0.005)),
            Vector((ankle_x, cuff_y - 0.092, jet_z - 0.010)),
            r0=0.014,
            r1=0.011,
            segs=10,
            mat=mat_glow,
        ))

    return objs


def create_gloved_hand(
    prefix,
    wrist_pos,
    arm_dir,
    side_sign,
    hand_scale=1.0,
    mat_white=None,
    mat_gold=None,
    mat_glow=None,
    add_bounce_bracelet=False,
):
    """
    Sculpt chunky padded white fold-over glove cuff + sleek athletic stylized hand
    with flattened plush palm, distinct thumb, and 4 smoothly blended curled fingers!
    """
    objs = []
    wp = Vector(wrist_pos)
    ad = Vector(arm_dir).normalized()
    fwd = Vector((0, 1, 0))
    fwd = (fwd - ad * fwd.dot(ad))
    if fwd.length < 1e-4:
        fwd = Vector((0, 0, 1))
    fwd.normalize()
    out_x = Vector((side_sign, 0, 0))
    out_x = (out_x - ad * out_x.dot(ad))
    if out_x.length < 1e-4:
        out_x = fwd.cross(ad)
    out_x.normalize()
    fwd = (out_x.cross(ad) * (-side_sign)).normalized()
    if fwd.y < 0:
        fwd = -fwd

    s = hand_scale
    q_arm = Vector((0, 0, 1)).rotation_difference(ad)
    rot_e = q_arm.to_euler('XYZ')

    # Optional Kinetic Bounce Bracelet (glowing gold & cyan ring just above glove cuff!)
    if add_bounce_bracelet and mat_gold is not None:
        br_pos = wp - ad * (0.044 * s)
        objs.append(create_sculpted_torus(
            prefix + '_BounceGold',
            center=br_pos,
            major_rx=0.044 * s,
            major_ry=0.044 * s,
            minor_r=0.011 * s,
            minor_z_scale=1.35,
            major_segs=14,
            minor_segs=6,
            rotation=rot_e,
            mat=mat_gold,
        ))
        if mat_glow is not None:
            objs.append(create_sculpted_torus(
                prefix + '_BounceGlow',
                center=br_pos,
                major_rx=0.052 * s,
                major_ry=0.052 * s,
                minor_r=0.0055 * s,
                minor_z_scale=0.85,
                major_segs=14,
                minor_segs=6,
                rotation=rot_e,
                mat=mat_glow,
            ))

    # 1. Chunky Padded Fold-Over White Glove Cuff
    objs.append(create_sculpted_torus(
        prefix + '_GloveCuff1',
        center=wp - ad * (0.010 * s),
        major_rx=0.045 * s,
        major_ry=0.045 * s,
        minor_r=0.021 * s,
        minor_z_scale=1.18,
        major_segs=14,
        minor_segs=8,
        rotation=rot_e,
        mat=mat_white,
    ))
    objs.append(create_sculpted_torus(
        prefix + '_GloveCuff2',
        center=wp + ad * (0.016 * s),
        major_rx=0.042 * s,
        major_ry=0.040 * s,
        minor_r=0.017 * s,
        minor_z_scale=1.0,
        major_segs=14,
        minor_segs=8,
        rotation=rot_e,
        mat=mat_white,
    ))

    # 2. Sleek Flattened Stylized Gloved Palm (natural mitt proportions, NOT a sphere!)
    palm_center = wp + ad * (0.064 * s) + fwd * (0.006 * s)
    bm_palm = bmesh.new()
    bmesh.ops.create_uvsphere(bm_palm, u_segments=12, v_segments=8, radius=1.0)
    for v in bm_palm.verts:
        lx, ly, lz = v.co.x, v.co.y, v.co.z
        # Slightly wider at knuckle line (lz > 0), sleeker near wrist (lz < 0)
        knuckle_flare = 1.0 + 0.16 * max(0.0, lz)
        p_world = (
            palm_center
            + out_x * (lx * 0.024 * s)
            + fwd * (ly * 0.050 * knuckle_flare * s)
            + ad * (lz * 0.052 * s)
        )
        v.co = p_world
    objs.append(create_mesh_from_bmesh(prefix + '_Palm', bm_palm, mat=mat_white, smooth=True))

    # 3. Sculpted Expressive Thumb
    thumb_pts = [
        (palm_center + fwd * (0.028 * s) - ad * (0.012 * s) - out_x * (0.004 * s), 0.017 * s, 0.015 * s),
        (palm_center + fwd * (0.064 * s) + ad * (0.006 * s) - out_x * (0.016 * s), 0.015 * s, 0.014 * s),
        (palm_center + fwd * (0.084 * s) + ad * (0.030 * s) - out_x * (0.022 * s), 0.013 * s, 0.012 * s),
    ]
    objs.append(create_lofted_tube(
        prefix + '_Thumb',
        eval_catmull_rom(thumb_pts, samples_per_seg=2),
        segments=7,
        cap_start='dome',
        cap_end='dome',
        mat=mat_white,
    ))

    # 4. 4 Gracefully Curled Stylized Fingers blended smoothly from knuckle line
    finger_specs = [
        (0.036, 1.02, 0.0140, 0.026),   # Index (slightly poised!)
        (0.012, 1.08, 0.0145, 0.036),   # Middle
        (-0.012, 0.98, 0.0138, 0.040),  # Ring
        (-0.034, 0.84, 0.0126, 0.038),  # Pinky
    ]
    for fi, (foff, lsc, rad, curl) in enumerate(finger_specs):
        base = palm_center + ad * (0.032 * s) + fwd * (foff * s)
        mid = base + ad * (0.040 * lsc * s) - out_x * (curl * 0.40 * s) + fwd * (0.006 * s)
        tip = base + ad * (0.068 * lsc * s) - out_x * (curl * s) + fwd * (0.010 * s)
        f_pts = [
            (base, rad * 1.04 * s, rad * s),
            (mid, rad * 0.92 * s, rad * 0.92 * s),
            (tip, rad * 0.80 * s, rad * 0.80 * s),
        ]
        objs.append(create_lofted_tube(
            f'{prefix}_Finger_{fi}',
            eval_catmull_rom(f_pts, samples_per_seg=2),
            segments=7,
            cap_start='dome',
            cap_end='dome',
            mat=mat_white,
        ))

    return objs


def create_empty_node(name, world_pos, parent=None):
    """Create a clean Empty node at world_pos with zero rotation, unit scale, and clean parent offset."""
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = 'PLAIN_AXES'
    emp.empty_display_size = 0.08
    link_object(emp)
    wp = Vector(world_pos)
    if parent is not None:
        emp.parent = parent
        emp.matrix_parent_inverse = Matrix.Identity(4)
        p_pos = get_node_world_pos(parent)
        emp.location = wp - p_pos
    else:
        emp.location = wp
    emp.rotation_euler = (0.0, 0.0, 0.0)
    emp.scale = (1.0, 1.0, 1.0)
    return emp


def get_node_world_pos(obj):
    """Compute exact world location by walking parent chain."""
    pos = obj.location.copy()
    cur = obj.parent
    while cur is not None:
        pos = pos + cur.location
        cur = cur.parent
    return pos


def join_into_pivot_node(name, objects, pivot_world, parent=None):
    """
    Join multiple mesh objects into a single multi-material mesh object whose origin is
    at pivot_world, cleanly parented to parent with identity rotation/scale and identity parent_inverse.
    """
    valid = [o for o in objects if o is not None and o.type == 'MESH']
    if not valid:
        return create_empty_node(name, pivot_world, parent=parent)

    bpy.ops.object.select_all(action='DESELECT')
    for o in valid:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid[0]
    if len(valid) > 1:
        bpy.ops.object.join()

    joined = bpy.context.view_layer.objects.active
    joined.name = name
    joined.data.name = name + '_Mesh'

    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    pw = Vector(pivot_world)
    for v in joined.data.vertices:
        v.co = v.co - pw
    joined.data.update()

    if parent is not None:
        joined.parent = parent
        joined.matrix_parent_inverse = Matrix.Identity(4)
        p_pos = get_node_world_pos(parent)
        joined.location = pw - p_pos
    else:
        joined.location = pw
    joined.rotation_euler = (0.0, 0.0, 0.0)
    joined.scale = (1.0, 1.0, 1.0)

    return joined


def ground_root_children(root_obj, target_z=0.0):
    """
    Compute exact minimum Z across all meshes under root_obj and shift root_obj's direct
    children vertically so soles/wheels rest at exact Z = target_z while root stays at (0,0,0).
    """
    bpy.context.view_layer.update()
    min_z = float('inf')
    for obj in bpy.data.objects:
        if obj.type != 'MESH':
            continue
        mw = obj.matrix_world
        for v in obj.data.vertices:
            wz = (mw @ v.co).z
            if wz < min_z:
                min_z = wz

    if min_z == float('inf'):
        return 0.0

    dz = target_z - min_z
    for child in root_obj.children:
        child.location.z += dz
    bpy.context.view_layer.update()
    return dz


def print_scene_summary(label):
    """Print detailed hierarchy, world bounding box, and triangle budget."""
    bpy.context.view_layer.update()
    total_tris = 0
    gmin = Vector((1e9, 1e9, 1e9))
    gmax = Vector((-1e9, -1e9, -1e9))

    print(f'\n=== {label} SCENE SUMMARY ===')
    for obj in bpy.data.objects:
        pname = obj.parent.name if obj.parent else 'None'
        if obj.type == 'MESH':
            obj.data.calc_loop_triangles()
            tris = len(obj.data.loop_triangles)
            total_tris += tris
            mw = obj.matrix_world
            for v in obj.data.vertices:
                w = mw @ v.co
                gmin.x = min(gmin.x, w.x)
                gmin.y = min(gmin.y, w.y)
                gmin.z = min(gmin.z, w.z)
                gmax.x = max(gmax.x, w.x)
                gmax.y = max(gmax.y, w.y)
                gmax.z = max(gmax.z, w.z)
            print(f'  NODE {obj.name:12s} (parent={pname:10s}) | local_loc={tuple(round(c,3) for c in obj.location)} | tris={tris}')
        else:
            print(f'  EMPTY {obj.name:11s} (parent={pname:10s}) | local_loc={tuple(round(c,3) for c in obj.location)}')

    print(f'  TOTAL TRIS: {total_tris}')
    print(f'  BLENDER BOUNDS: X[{gmin.x:.4f}, {gmax.x:.4f}]  Y(fwd)[{gmin.y:.4f}, {gmax.y:.4f}]  Z(up)[{gmin.z:.4f}, {gmax.z:.4f}]')
    print(f'  GLTF    BOUNDS: X[{gmin.x:.4f}, {gmax.x:.4f}]  Y(up) [{gmin.z:.4f}, {gmax.z:.4f}]  Z(back)[{-gmax.y:.4f}, {-gmin.y:.4f}]')


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        use_selection=False,
        export_yup=True,
        export_apply=True,
        export_materials='EXPORT',
        export_lights=False,
    )
    size_kb = os.path.getsize(filepath) / 1024.0
    print(f'EXPORTED: {filepath} ({size_kb:.1f} KB)')
