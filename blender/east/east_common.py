"""
Shared Blender 5.2 LTS geometry, material, coordinate, and export toolkit
for SK8R: INCURSION POINT — Reality B (East Zone: Solar Utopia).

Coordinate convention:
  Three.js world space: +X East, +Y Up, +Z South (-Z North)
  Blender space:        bx = tx, by = -tz, bz = ty
  Export with export_yup=True maps (bx, by, bz) -> (bx, bz, -by) = (tx, ty, tz).
"""

import json
import math
import os
import struct
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


def srgb_to_linear_channel(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str: str, alpha: float = 1.0):
    h = hex_str.lstrip("#")
    r = srgb_to_linear_channel(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear_channel(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear_channel(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def to_bl(tx: float, ty: float, tz: float) -> Vector:
    """Convert Three.js world (tx, ty, tz) -> Blender (bx, by, bz)."""
    return Vector((tx, -tz, ty))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Ensure a clean scene collection exists
    if bpy.context.scene is None:
        bpy.data.scenes.new("Scene")


def set_socket(bsdf, name: str, value):
    sock = bsdf.inputs.get(name)
    if sock is not None:
        sock.default_value = value


def make_material(
    name: str,
    hex_color: str,
    metallic: float = 0.0,
    roughness: float = 0.45,
    emission_hex: str = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
    double_sided: bool = False,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = None
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            bsdf = node
            break
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    rgba = hex_to_linear_rgba(hex_color, 1.0)
    set_socket(bsdf, "Base Color", rgba)
    set_socket(bsdf, "Metallic", metallic)
    set_socket(bsdf, "Roughness", roughness)

    if alpha < 0.999:
        set_socket(bsdf, "Alpha", alpha)
        # Blender 4.2+/5.x transparency settings for glTF BLEND
        if hasattr(mat, "blend_method"):
            try:
                mat.blend_method = "BLEND"
            except Exception:
                pass
        if hasattr(mat, "surface_render_method"):
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                pass

    if emission_hex and emission_strength > 0.0:
        e_rgba = hex_to_linear_rgba(emission_hex, 1.0)
        set_socket(bsdf, "Emission Color", e_rgba)
        set_socket(bsdf, "Emission Strength", emission_strength)

    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = not double_sided

    return mat


def get_east_palette():
    """Return the curated Solar Utopia / Wakandan-solarpunk PBR material dictionary."""
    return {
        # Architectural stone & panels (zero emission so daylight bloom stays crisp)
        "alabaster": make_material("Mat_Alabaster", "#ece4d6", metallic=0.05, roughness=0.36),
        "alabaster_bright": make_material("Mat_AlabasterBright", "#f3ede2", metallic=0.06, roughness=0.30),
        "sandstone": make_material("Mat_Sandstone", "#cfb28b", metallic=0.04, roughness=0.50),
        "travertine": make_material("Mat_Travertine", "#d9c2a0", metallic=0.05, roughness=0.42),
        "travertine_dark": make_material("Mat_TravertineDark", "#b6966e", metallic=0.06, roughness=0.52),
        # Metals
        "gold": make_material("Mat_ChampagneGold", "#d4a259", metallic=0.82, roughness=0.26),
        "gold_deep": make_material("Mat_WarmBronzeGold", "#a8773c", metallic=0.78, roughness=0.32),
        "gold_bright": make_material("Mat_BrightGold", "#ecc16e", metallic=0.88, roughness=0.20),
        "chrome": make_material("Mat_BrushedChrome", "#cdd8e3", metallic=0.86, roughness=0.22),
        # Recessed tech / Holo-Chamber (bright enough for crisp readability inside vaulted dome!)
        "cobalt_slate": make_material("Mat_CobaltSlate", "#2b4660", metallic=0.25, roughness=0.38),
        "cobalt_deep": make_material("Mat_CobaltDeep", "#1c334a", metallic=0.22, roughness=0.40),
        "cobalt_seat": make_material("Mat_CobaltBanquette", "#296094", metallic=0.10, roughness=0.50),
        "slate_floor": make_material("Mat_SlateFloor", "#3c5870", metallic=0.18, roughness=0.34),
        "holo_wall": make_material("Mat_HoloWall", "#4c6a84", metallic=0.16, roughness=0.36),
        "holo_halfpipe": make_material("Mat_HoloHalfpipe", "#cfd8e2", metallic=0.18, roughness=0.30),
        # Emissives (tuned for ACES + Bloom threshold ~0.82)
        "cyan_glow": make_material(
            "Mat_CyanGlow", "#3be8ff", metallic=0.1, roughness=0.15,
            emission_hex="#3be8ff", emission_strength=2.6
        ),
        "cyan_soft": make_material(
            "Mat_CyanSoft", "#28b8d8", metallic=0.15, roughness=0.20,
            emission_hex="#3be8ff", emission_strength=1.35
        ),
        "gold_glow": make_material(
            "Mat_GoldCrackGlow", "#ffcc4d", metallic=0.25, roughness=0.15,
            emission_hex="#ffba33", emission_strength=3.2, double_sided=True
        ),
        "warm_window": make_material(
            "Mat_WarmWindow", "#ffe2a0", metallic=0.1, roughness=0.15,
            emission_hex="#ffc45c", emission_strength=2.2
        ),
        "holo_screen": make_material(
            "Mat_HoloScreen", "#1c5b80", metallic=0.1, roughness=0.18,
            emission_hex="#2ec8f0", emission_strength=1.5
        ),
        "warp_vortex": make_material(
            "Mat_WarpVortex", "#9b4dff", metallic=0.1, roughness=0.15,
            emission_hex="#b25cff", emission_strength=2.8, double_sided=True
        ),
        # Translucent glass & FX fallbacks
        "amber_glass": make_material(
            "Mat_AmberDomeGlass", "#e8a530", metallic=0.22, roughness=0.12,
            emission_hex="#d4881c", emission_strength=0.45, alpha=0.62, double_sided=True
        ),
        "amber_shard": make_material(
            "Mat_AmberGoldShard", "#f0b43c", metallic=0.40, roughness=0.14,
            emission_hex="#f5a623", emission_strength=0.85, alpha=0.82, double_sided=True
        ),
        "biopod_glass": make_material(
            "Mat_BioPodGlass", "#55f0ff", metallic=0.10, roughness=0.08,
            emission_hex="#35d8f0", emission_strength=0.65, alpha=0.34, double_sided=True
        ),
        "holo_globe": make_material(
            "Mat_HoloGlobe", "#42eeff", metallic=0.05, roughness=0.10,
            emission_hex="#42eeff", emission_strength=2.4, alpha=0.68, double_sided=True
        ),
        # Alien Botanicals
        "moss": make_material("Mat_Moss", "#2f7a4b", metallic=0.0, roughness=0.78),
        "leaf_emerald": make_material("Mat_AlienLeaf", "#1c6b58", metallic=0.04, roughness=0.48, double_sided=True),
        "leaf_teal": make_material("Mat_AlienLeafTeal", "#248073", metallic=0.04, roughness=0.44, double_sided=True),
        "blossom_coral": make_material(
            "Mat_BlossomCoral", "#ff5a82", metallic=0.02, roughness=0.38,
            emission_hex="#ff5a82", emission_strength=0.42, double_sided=True
        ),
        "blossom_peach": make_material(
            "Mat_BlossomPeach", "#ff9366", metallic=0.02, roughness=0.40,
            emission_hex="#ff9366", emission_strength=0.32, double_sided=True
        ),
        "bark_gold": make_material("Mat_AlienStem", "#6e4e44", metallic=0.05, roughness=0.65),
        # Skyline-specific warm atmospheric tones
        "sky_pearl": make_material("Mat_SkylinePearl", "#e6d4ba", metallic=0.22, roughness=0.38),
        "sky_gold": make_material("Mat_SkylineGold", "#cfa058", metallic=0.65, roughness=0.30),
        "sky_sand": make_material("Mat_SkylineSand", "#c29b70", metallic=0.18, roughness=0.46),
        "sky_glass": make_material("Mat_SkylineGlass", "#193046", metallic=0.32, roughness=0.24),
        "sky_bronze": make_material("Mat_SkylineBronze", "#6e523c", metallic=0.55, roughness=0.34),
        # Invisible collider placeholder material
        "col_only": make_material("Mat_ColliderOnly", "#ff00ff", metallic=0.0, roughness=1.0, alpha=0.2),
    }


def assign_materials_to_obj(obj, materials):
    obj.data.materials.clear()
    for m in materials:
        obj.data.materials.append(m)


def finalize_bmesh(
    bm: bmesh.types.BMesh,
    name: str,
    materials,
    smooth: bool = False,
    edge_split_deg: float = None,
    origin_at_center: bool = False,
    recalc_normals: bool = True,
):
    """Create a Blender mesh object from a bmesh with clean normals, materials, and optional center origin."""
    if not isinstance(materials, (list, tuple)):
        materials = [materials]

    if recalc_normals and len(bm.faces) > 0:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    center_bl = Vector((0.0, 0.0, 0.0))
    if origin_at_center and len(bm.verts) > 0:
        acc = Vector((0.0, 0.0, 0.0))
        for v in bm.verts:
            acc += v.co
        center_bl = acc / len(bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=-center_bl)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    # CRITICAL: populate mesh.materials BEFORE bm.to_mesh(mesh), otherwise Blender clamps all face material_index to 0!
    for m in materials:
        mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()

    if smooth and len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center_bl

    if edge_split_deg is not None:
        mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
        mod.split_angle = math.radians(edge_split_deg)
        mod.use_edge_angle = True

    return obj


# ---------------------------------------------------------------------------
# Three.js-space BMesh construction helpers
# ---------------------------------------------------------------------------

def add_box_tj(
    bm: bmesh.types.BMesh,
    cx: float, cy: float, cz: float,
    sx: float, sy: float, sz: float,
    rot_y_deg: float = 0.0,
    rot_x_deg: float = 0.0,
    rot_z_deg: float = 0.0,
    bevel: float = 0.0,
    bevel_segs: int = 1,
    mat_idx: int = 0,
):
    """Add an oriented box centered at Three.js (cx, cy, cz) with size (sx, sy, sz)."""
    # Build in local Blender coords where local box size is (sx, sz, sy)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, vec=Vector((sx, sz, sy)), verts=verts)

    if bevel > 0.0:
        edges = list({e for v in verts if v.is_valid for e in v.link_edges})
        res = bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel,
            offset_type="OFFSET",
            segments=bevel_segs,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )
        verts = [v for v in (set(verts) | set(res.get("verts", []))) if v.is_valid]

    # Rotation in Three.js -> Blender:
    # Three.js rot_y (around +Y) == Blender rot_z (around +Z)!
    # Three.js rot_x (around +X) == Blender rot_x (around +X)!
    # Three.js rot_z (around +Z) == Blender rot_y (-rot_z)!
    rot_mat = (
        Matrix.Rotation(math.radians(rot_y_deg), 4, "Z")
        @ Matrix.Rotation(math.radians(rot_x_deg), 4, "X")
        @ Matrix.Rotation(math.radians(-rot_z_deg), 4, "Y")
    )
    bmesh.ops.rotate(bm, cent=Vector((0, 0, 0)), matrix=rot_mat, verts=verts)
    bmesh.ops.translate(bm, vec=to_bl(cx, cy, cz), verts=verts)

    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    return verts, faces


def add_cylinder_tj(
    bm: bmesh.types.BMesh,
    cx: float, y_bot: float, cz: float,
    r_bot: float, r_top: float, height: float,
    segments: int = 24,
    cap_ends: bool = True,
    mat_idx: int = 0,
    rot_x_deg: float = 0.0,
    rot_y_deg: float = 0.0,
    rot_z_deg: float = 0.0,
):
    """Add a vertical cylinder/frustum with base at Three.js (cx, y_bot, cz)."""
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=cap_ends,
        cap_tris=False,
        segments=segments,
        radius1=r_bot,
        radius2=r_top,
        depth=height,
    )
    verts = ret["verts"]
    # create_cone is centered at z=0, move up by height/2 so base is at local z=0
    bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, height * 0.5)), verts=verts)
    if rot_x_deg or rot_y_deg or rot_z_deg:
        rot_mat = (
            Matrix.Rotation(math.radians(rot_y_deg), 4, "Z")
            @ Matrix.Rotation(math.radians(rot_x_deg), 4, "X")
            @ Matrix.Rotation(math.radians(-rot_z_deg), 4, "Y")
        )
        bmesh.ops.rotate(bm, cent=Vector((0, 0, 0)), matrix=rot_mat, verts=verts)
    bmesh.ops.translate(bm, vec=to_bl(cx, y_bot, cz), verts=verts)

    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    return verts, faces


def add_extruded_poly_tj(
    bm: bmesh.types.BMesh,
    pts_xz,
    y0: float,
    y1: float,
    mat_idx: int = 0,
    top_mat_idx: int = None,
    bevel_top: float = 0.0,
):
    """Extrude a 2D polygon in Three.js XZ plane from y0 to y1."""
    if top_mat_idx is None:
        top_mat_idx = mat_idx

    # Ensure counter-clockwise in Blender XY (which is (x, -z))
    pts_bl = [(x, -z) for (x, z) in pts_xz]
    area2 = 0.0
    n = len(pts_bl)
    for i in range(n):
        x1, y1_ = pts_bl[i]
        x2, y2_ = pts_bl[(i + 1) % n]
        area2 += (x1 * y2_ - x2 * y1_)
    if area2 < 0:
        pts_bl = list(reversed(pts_bl))

    bot_verts = [bm.verts.new(Vector((x, y, y0))) for (x, y) in pts_bl]
    top_verts = [bm.verts.new(Vector((x, y, y1))) for (x, y) in pts_bl]

    faces = []
    # Bottom face (facing down)
    f_bot = bm.faces.new(list(reversed(bot_verts)))
    f_bot.material_index = mat_idx
    faces.append(f_bot)

    # Top face (facing up)
    f_top = bm.faces.new(top_verts)
    f_top.material_index = top_mat_idx
    faces.append(f_top)

    # Side walls
    for i in range(n):
        ni = (i + 1) % n
        f_side = bm.faces.new([bot_verts[i], bot_verts[ni], top_verts[ni], top_verts[i]])
        f_side.material_index = mat_idx
        faces.append(f_side)

    if bevel_top > 0.0:
        top_edges = list(f_top.edges)
        res_b = bmesh.ops.bevel(
            bm,
            geom=top_edges,
            offset=bevel_top,
            offset_type="OFFSET",
            segments=2,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )
        for bf in res_b.get("faces", []):
            if bf.is_valid:
                bf.material_index = mat_idx

    valid_verts = [v for v in (bot_verts + top_verts) if v.is_valid]
    valid_faces = [f for f in faces if f.is_valid]
    return valid_verts, valid_faces


def add_loft_tj(
    bm: bmesh.types.BMesh,
    rings_tj,
    closed_u: bool = False,
    closed_v: bool = False,
    cap_start: bool = False,
    cap_end: bool = False,
    mat_idx: int = 0,
    flip_winding: bool = False,
):
    """
    Loft a smooth quad strip surface across a list of cross-section rings.
    rings_tj: list of M rings, each ring is a list of N (tx, ty, tz) tuples.
    """
    m = len(rings_tj)
    if m < 2:
        return [], []
    n = len(rings_tj[0])
    if n < 2:
        return [], []

    v_grid = []
    for ring in rings_tj:
        v_grid.append([bm.verts.new(to_bl(p[0], p[1], p[2])) for p in ring])

    faces = []
    i_count = m if closed_u else m - 1
    j_count = n if closed_v else n - 1

    for i in range(i_count):
        ni = (i + 1) % m
        for j in range(j_count):
            nj = (j + 1) % n
            v00 = v_grid[i][j]
            v10 = v_grid[ni][j]
            v11 = v_grid[ni][nj]
            v01 = v_grid[i][nj]
            quad = [v00, v01, v11, v10] if flip_winding else [v00, v10, v11, v01]
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_idx
                faces.append(f)
            except ValueError:
                pass

    if cap_start and closed_v and n >= 3:
        try:
            f0 = bm.faces.new(v_grid[0] if flip_winding else list(reversed(v_grid[0])))
            f0.material_index = mat_idx
            faces.append(f0)
        except ValueError:
            pass
    if cap_end and closed_v and n >= 3:
        try:
            f1 = bm.faces.new(list(reversed(v_grid[-1])) if flip_winding else v_grid[-1])
            f1.material_index = mat_idx
            faces.append(f1)
        except ValueError:
            pass

    all_verts = [v for row in v_grid for v in row]
    return all_verts, faces


def add_torus_ring_tj(
    bm: bmesh.types.BMesh,
    cx: float, cy: float, cz: float,
    major_r: float, minor_r: float,
    major_segs: int = 36, minor_segs: int = 10,
    tilt_x_deg: float = 0.0, tilt_y_deg: float = 0.0, tilt_z_deg: float = 0.0,
    flat_scale_y: float = 1.0,
    arc_start_deg: float = 0.0, arc_end_deg: float = 360.0,
    mat_idx: int = 0,
):
    """Add a horizontal ring/torus (or partial arc) centered at Three.js (cx, cy, cz)."""
    full_circle = abs((arc_end_deg - arc_start_deg) - 360.0) < 0.01
    rot_m = (
        Euler((math.radians(tilt_x_deg), math.radians(tilt_y_deg), math.radians(tilt_z_deg)), "YXZ").to_matrix()
    )

    rings = []
    steps = major_segs if full_circle else major_segs + 1
    for i in range(steps):
        t = i / major_segs
        ang = math.radians(arc_start_deg + t * (arc_end_deg - arc_start_deg))
        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for j in range(minor_segs):
            phi = 2.0 * math.pi * j / minor_segs
            cp, sp = math.cos(phi), math.sin(phi)
            r = major_r + minor_r * cp
            lx = r * ca
            ly = minor_r * sp * flat_scale_y
            lz = r * sa
            p = rot_m @ Vector((lx, ly, lz))
            ring.append((cx + p.x, cy + p.y, cz + p.z))
        rings.append(ring)

    return add_loft_tj(
        bm,
        rings,
        closed_u=full_circle,
        closed_v=True,
        cap_start=not full_circle,
        cap_end=not full_circle,
        mat_idx=mat_idx,
    )


def add_tube_along_points_tj(
    bm: bmesh.types.BMesh,
    points_tj,
    radius: float = 0.12,
    sides: int = 8,
    radius_end: float = None,
    cap_ends: bool = True,
    mat_idx: int = 0,
):
    """Sweep a circular tube along a 3D polyline in Three.js coordinates."""
    if radius_end is None:
        radius_end = radius
    m = len(points_tj)
    if m < 2:
        return [], []

    pts = [Vector(p) for p in points_tj]
    rings = []
    prev_n = None
    for i in range(m):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == m - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()
        if tangent.length < 1e-6:
            tangent = Vector((0, 1, 0))

        if prev_n is None:
            ref = Vector((0, 1, 0)) if abs(tangent.y) < 0.9 else Vector((1, 0, 0))
            n_vec = tangent.cross(ref).normalized()
        else:
            # Parallel transport to minimize twist
            n_vec = prev_n - tangent * prev_n.dot(tangent)
            if n_vec.length < 1e-5:
                ref = Vector((0, 1, 0)) if abs(tangent.y) < 0.9 else Vector((1, 0, 0))
                n_vec = tangent.cross(ref).normalized()
            else:
                n_vec.normalize()
        prev_n = n_vec
        b_vec = tangent.cross(n_vec).normalized()

        t = i / (m - 1)
        r = radius * (1.0 - t) + radius_end * t
        ring = []
        for j in range(sides):
            ang = 2.0 * math.pi * j / sides
            offset = (n_vec * math.cos(ang) + b_vec * math.sin(ang)) * r
            p = pts[i] + offset
            ring.append((p.x, p.y, p.z))
        rings.append(ring)

    return add_loft_tj(bm, rings, closed_u=False, closed_v=True, cap_start=cap_ends, cap_end=cap_ends, mat_idx=mat_idx)


def add_alien_flora_cluster_tj(
    bm_foliage: bmesh.types.BMesh,
    cx: float, cy: float, cz: float,
    scale: float = 1.0,
    seed: int = 0,
    mat_leaf: int = 0,
    mat_blossom: int = 1,
    mat_peach: int = 2,
    mat_moss: int = 3,
    include_mound: bool = True,
):
    """
    Build a stylized Marvel Rivals alien-botanical cluster (sweeping emerald fronds +
    vibrant coral-magenta & peach upright alien blooms + mossy cushion).
    """
    # Optional mossy cushion base
    if include_mound:
        ret = bmesh.ops.create_icosphere(bm_foliage, subdivisions=1, radius=1.0)
        m_verts = ret["verts"]
        for v in m_verts:
            if v.co.z < 0:
                v.co.z *= 0.15
            v.co.x *= 1.15 * scale
            v.co.y *= 1.15 * scale
            v.co.z *= 0.38 * scale
        bmesh.ops.translate(bm_foliage, vec=to_bl(cx, cy + 0.05 * scale, cz), verts=m_verts)
        for f in {f for v in m_verts for f in v.link_faces}:
            f.material_index = mat_moss

    # Sweeping broad curved leaves radiating outward
    num_leaves = 6
    for i in range(num_leaves):
        ang = (2.0 * math.pi * i / num_leaves) + (seed * 0.73)
        ca, sa = math.cos(ang), math.sin(ang)
        length = (1.25 + 0.35 * ((i + seed) % 3) / 2.0) * scale
        arch_h = (0.72 + 0.22 * (i % 2)) * scale
        width = 0.28 * scale

        # Build curved diamond blade with 4 lengthwise segments
        rings = []
        segs = 4
        for s in range(segs + 1):
            u = s / segs
            r_dist = u * length
            # Arch up then gracefully droop at tip
            h = math.sin(u * math.pi * 0.85) * arch_h + u * 0.12 * scale
            w = math.sin(u * math.pi) * width
            # Subtle V-fold along leaf center spine
            mid_dip = -0.05 * scale * math.sin(u * math.pi)
            px = cx + ca * r_dist
            pz = cz + sa * r_dist
            py = cy + 0.12 * scale + h
            # Perpendicular in XZ
            nx, nz = -sa, ca
            rings.append([
                (px - nx * w, py + 0.04 * scale, pz - nz * w),
                (px, py + mid_dip, pz),
                (px + nx * w, py + 0.04 * scale, pz + nz * w),
            ])
        add_loft_tj(bm_foliage, rings, closed_u=False, closed_v=False, mat_idx=mat_leaf)

    # Tall glowing coral-magenta & peach alien orchid spires in center
    num_spires = 3
    for k in range(num_spires):
        ang = (2.0 * math.pi * k / num_spires) + seed * 1.1 + 0.4
        ca, sa = math.cos(ang), math.sin(ang)
        h_spire = (1.45 + 0.38 * (k % 2)) * scale
        lean = 0.38 * scale
        m_idx = mat_blossom if k % 2 == 0 else mat_peach

        # Sweeping slender curved petal-spire (4-sided tapering tube/blade)
        rings = []
        segs = 4
        for s in range(segs + 1):
            u = s / segs
            rad = math.sin(u * math.pi) * (0.20 * scale) + (1.0 - u) * 0.05 * scale
            bx = cx + ca * (lean * (u ** 1.6))
            bz = cz + sa * (lean * (u ** 1.6))
            by = cy + 0.18 * scale + u * h_spire
            ring = []
            for j in range(4):
                phi = 2.0 * math.pi * j / 4.0 + ang
                ring.append((bx + math.cos(phi) * rad, by, bz + math.sin(phi) * rad))
            rings.append(ring)
        add_loft_tj(bm_foliage, rings, closed_u=False, closed_v=True, cap_start=True, cap_end=True, mat_idx=m_idx)


# ---------------------------------------------------------------------------
# Export & GLB Verification
# ---------------------------------------------------------------------------

def export_glb(filepath: str):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=False,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_lights=False,
    )
    print(f"[EXPORT] Wrote {filepath} ({os.path.getsize(filepath):,} bytes)")
    return inspect_glb(filepath)


def inspect_glb(filepath: str):
    """Parse exported GLB binary directly to verify Three.js world bounds, tri counts, and node names."""
    with open(filepath, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, f"Not a valid GLB file: {filepath}"
    chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
    assert chunk_type == 0x4E4F534A, "First GLB chunk must be JSON"
    gltf = json.loads(data[20 : 20 + chunk_len].decode("utf-8"))

    accessors = gltf.get("accessors", [])
    meshes = gltf.get("meshes", [])
    nodes = gltf.get("nodes", [])

    def node_world_matrix(idx, parent_map):
        n = nodes[idx]
        if "matrix" in n:
            m_flat = n["matrix"]
            # glTF is column-major
            mat = Matrix([
                [m_flat[0], m_flat[4], m_flat[8], m_flat[12]],
                [m_flat[1], m_flat[5], m_flat[9], m_flat[13]],
                [m_flat[2], m_flat[6], m_flat[10], m_flat[14]],
                [m_flat[3], m_flat[7], m_flat[11], m_flat[15]],
            ])
        else:
            t = Vector(n.get("translation", [0, 0, 0]))
            s = Vector(n.get("scale", [1, 1, 1]))
            q = n.get("rotation", [0, 0, 0, 1])  # xyzw
            from mathutils import Quaternion
            rot = Quaternion((q[3], q[0], q[1], q[2])).to_matrix().to_4x4()
            scale_m = Matrix.Diagonal((s.x, s.y, s.z, 1.0))
            mat = Matrix.Translation(t) @ rot @ scale_m
        if idx in parent_map:
            return node_world_matrix(parent_map[idx], parent_map) @ mat
        return mat

    parent_map = {}
    for pi, n in enumerate(nodes):
        for ci in n.get("children", []):
            parent_map[ci] = pi

    total_tris = 0
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]
    summary = []

    for ni, n in enumerate(nodes):
        if "mesh" not in n:
            continue
        m = meshes[n["mesh"]]
        wmat = node_world_matrix(ni, parent_map)
        tris = 0
        nmin = [1e9, 1e9, 1e9]
        nmax = [-1e9, -1e9, -1e9]
        for prim in m.get("primitives", []):
            if "indices" in prim:
                tris += accessors[prim["indices"]]["count"] // 3
            else:
                tris += accessors[prim["attributes"]["POSITION"]]["count"] // 3
            pos_acc = accessors[prim["attributes"]["POSITION"]]
            pmin = pos_acc.get("min", [0, 0, 0])
            pmax = pos_acc.get("max", [0, 0, 0])
            # Transform 8 corners of local AABB
            for cx in (pmin[0], pmax[0]):
                for cy in (pmin[1], pmax[1]):
                    for cz in (pmin[2], pmax[2]):
                        wp = wmat @ Vector((cx, cy, cz))
                        for a in range(3):
                            nmin[a] = min(nmin[a], wp[a])
                            nmax[a] = max(nmax[a], wp[a])
                            gmin[a] = min(gmin[a], wp[a])
                            gmax[a] = max(gmax[a], wp[a])
        total_tris += tris
        summary.append((n.get("name", f"node_{ni}"), tris, nmin, nmax))

    print(f"=== GLB AUDIT: {os.path.basename(filepath)} ===")
    print(f"  Meshes: {len(summary)} | Total Tris: {total_tris:,}")
    print(f"  World Bounds (Three.js XYZ): "
          f"X[{gmin[0]:.2f}, {gmax[0]:.2f}] Y[{gmin[1]:.2f}, {gmax[1]:.2f}] Z[{gmin[2]:.2f}, {gmax[2]:.2f}]")
    for name, tris, nmin, nmax in summary:
        print(f"    - {name:34s} | {tris:6d} tris | "
              f"X[{nmin[0]:6.1f},{nmax[0]:6.1f}] Y[{nmin[1]:5.1f},{nmax[1]:5.1f}] Z[{nmin[2]:6.1f},{nmax[2]:6.1f}]")
    return {"tris": total_tris, "min": gmin, "max": gmax, "nodes": summary}
