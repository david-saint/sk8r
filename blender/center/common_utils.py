"""
Shared Blender 5.2 utilities, coordinate transforms, procedural stylized PBR
textures, and bmesh architectural primitives for SK8R: INCURSION POINT (Center Zone).

Coordinate convention:
- Three.js world space: +X East, +Y Up, -Z North, +Z South (1 unit = 1m).
- Blender world space:  bx = tx, by = -tz, bz = ty
  so glTF export with export_yup=True maps (bx, by, bz) -> (bx, bz, -by) = (tx, ty, tz).
"""

import math
import os
import random
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler


EXPORT_DIR = "/home/saint/playground/sk8r/public/assets/center"


def t2b(tx, ty, tz):
    """Convert Three.js (x, y, z) to Blender (x, -z, y)."""
    return Vector((float(tx), float(-tz), float(ty)))


def b2t(bx, by, bz):
    """Convert Blender (x, y, z) to Three.js (x, z, -y)."""
    return Vector((float(bx), float(bz), float(-by)))


def clear_scene():
    """Completely reset the Blender scene and purge orphaned data blocks."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene is None:
        bpy.data.scenes.new("Scene")
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")


def hex_to_linear(hex_str):
    """Convert '#rrggbb' sRGB hex string to linear RGBA tuple for Blender."""
    s = hex_str.lstrip("#")
    r = int(s[0:2], 16) / 255.0
    g = int(s[2:4], 16) / 255.0
    b = int(s[4:6], 16) / 255.0

    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (s2l(r), s2l(g), s2l(b), 1.0)


def _set_input(bsdf, name, value):
    sock = bsdf.inputs.get(name)
    if sock is not None:
        sock.default_value = value
    return sock


def make_image_from_rgba_array(name, arr_srgb_01):
    """
    Create a packed Blender image from a numpy float32 array of shape (H, W, 4)
    with values in [0, 1] (sRGB space).
    """
    h, w, _ = arr_srgb_01.shape
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "sRGB"
    flat = np.clip(arr_srgb_01, 0.0, 1.0).astype(np.float32).ravel()
    img.pixels.foreach_set(flat)
    img.pack()
    return img


def _tile_noise(w, h, freq_x, freq_y, seed=42):
    """Fast tileable smooth value noise on (h, w) grid in [0, 1]."""
    rng = np.random.default_rng(seed)
    grid = rng.random((freq_y, freq_x), dtype=np.float32)
    y = np.linspace(0, freq_y, h, endpoint=False, dtype=np.float32)
    x = np.linspace(0, freq_x, w, endpoint=False, dtype=np.float32)
    yi = np.floor(y).astype(np.int32)
    xi = np.floor(x).astype(np.int32)
    yf = y - yi
    xf = x - xi
    # Smoothstep
    yf = yf * yf * (3.0 - 2.0 * yf)
    xf = xf * xf * (3.0 - 2.0 * xf)

    y0 = yi % freq_y
    y1 = (yi + 1) % freq_y
    x0 = xi % freq_x
    x1 = (xi + 1) % freq_x

    g00 = grid[np.ix_(y0, x0)]
    g10 = grid[np.ix_(y0, x1)]
    g01 = grid[np.ix_(y1, x0)]
    g11 = grid[np.ix_(y1, x1)]

    top = g00 * (1.0 - xf[None, :]) + g10 * xf[None, :]
    bot = g01 * (1.0 - xf[None, :]) + g11 * xf[None, :]
    return top * (1.0 - yf[:, None]) + bot * yf[:, None]


def gen_flagstone_texture(name="tex_west_flagstone", size=256):
    """Stylized dark emerald-slate gothic plaza flagstones."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)

    rows = 4
    cols = 4
    row_idx = np.floor(vv * rows).astype(np.int32)
    shift = (row_idx % 2) * 0.5
    u_shifted = (uu * cols + shift) % cols
    col_idx = np.floor(u_shifted).astype(np.int32)
    fu = u_shifted - col_idx
    fv = (vv * rows) - row_idx

    # Mortar mask
    edge = np.minimum(np.minimum(fu, 1.0 - fu), np.minimum(fv, 1.0 - fv))
    mortar = np.clip((edge - 0.035) / 0.03, 0.0, 1.0)
    bevel_hi = np.clip((edge - 0.05) / 0.07, 0.0, 1.0)

    # Per-stone deterministic variation
    rng = np.random.default_rng(101)
    tile_var = rng.uniform(-0.08, 0.09, size=(rows, cols)).astype(np.float32)
    per_stone = tile_var[row_idx % rows, col_idx % cols]

    n1 = _tile_noise(w, h, 8, 8, seed=11) * 0.6 + _tile_noise(w, h, 24, 24, seed=12) * 0.4
    # Base slate-teal palette (#24353b .. #344d55)
    base_r = 0.165 + per_stone * 0.55 + (n1 - 0.5) * 0.055 + (1.0 - bevel_hi) * 0.025
    base_g = 0.245 + per_stone * 0.72 + (n1 - 0.5) * 0.07 + (1.0 - bevel_hi) * 0.035
    base_b = 0.275 + per_stone * 0.78 + (n1 - 0.5) * 0.07 + (1.0 - bevel_hi) * 0.04

    # Dark grout
    r = base_r * mortar + 0.085 * (1.0 - mortar)
    g = base_g * mortar + 0.125 * (1.0 - mortar)
    b = base_b * mortar + 0.140 * (1.0 - mortar)

    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def gen_travertine_texture(name="tex_east_travertine", size=256):
    """Luminous sunlit warm travertine & alabaster slabs with inlaid gold seams."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)

    # Geometric large square tiles with subtle gold trim borders
    n_tiles = 2
    fu = (uu * n_tiles) % 1.0
    fv = (vv * n_tiles) % 1.0
    ti = np.floor(uu * n_tiles).astype(np.int32)
    tj = np.floor(vv * n_tiles).astype(np.int32)

    edge = np.minimum(np.minimum(fu, 1.0 - fu), np.minimum(fv, 1.0 - fv))
    # Outer thin recessed joint
    seam = np.clip((edge - 0.015) / 0.012, 0.0, 1.0)
    # Brushed gold inlay band right inside tile edge
    gold_band = np.exp(-(((edge - 0.055) / 0.012) ** 2))

    # Subtle directional travertine marble veins
    n1 = _tile_noise(w, h, 4, 12, seed=21) * 0.65 + _tile_noise(w, h, 16, 32, seed=22) * 0.35
    checker = ((ti + tj) % 2) * 0.045 - 0.02

    base_r = 0.87 + checker + (n1 - 0.5) * 0.06
    base_g = 0.82 + checker + (n1 - 0.5) * 0.055
    base_b = 0.73 + checker * 0.8 + (n1 - 0.5) * 0.05

    # Mix gold inlay (#d6a24a)
    r = base_r * (1.0 - gold_band) + 0.85 * gold_band
    g = base_g * (1.0 - gold_band) + 0.66 * gold_band
    b = base_b * (1.0 - gold_band) + 0.32 * gold_band

    # Mix warm mortar seam
    r = r * seam + 0.62 * (1.0 - seam)
    g = g * seam + 0.56 * (1.0 - seam)
    b = b * seam + 0.47 * (1.0 - seam)

    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def gen_brick_texture(name="tex_west_brick", size=256):
    """Stylized gothic terracotta-sienna weathered brick masonry."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)

    rows = 8
    cols = 4
    row_idx = np.floor(vv * rows).astype(np.int32)
    shift = (row_idx % 2) * 0.5
    u_s = (uu * cols + shift) % cols
    col_idx = np.floor(u_s).astype(np.int32)
    fu = u_s - col_idx
    fv = (vv * rows) - row_idx

    mx = np.clip((np.minimum(fu, 1.0 - fu) - 0.03) / 0.025, 0.0, 1.0)
    my = np.clip((np.minimum(fv, 1.0 - fv) - 0.07) / 0.05, 0.0, 1.0)
    brick_mask = mx * my

    rng = np.random.default_rng(303)
    bvar = rng.uniform(-0.08, 0.09, size=(rows, cols)).astype(np.float32)
    pv = bvar[row_idx % rows, col_idx % cols]
    n1 = _tile_noise(w, h, 8, 16, seed=31)

    br = 0.49 + pv * 0.9 + (n1 - 0.5) * 0.07
    bg = 0.25 + pv * 0.45 + (n1 - 0.5) * 0.05
    bb = 0.22 + pv * 0.35 + (n1 - 0.5) * 0.05

    r = br * brick_mask + 0.19 * (1.0 - brick_mask)
    g = bg * brick_mask + 0.21 * (1.0 - brick_mask)
    b = bb * brick_mask + 0.22 * (1.0 - brick_mask)

    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def gen_asphalt_texture(name="tex_west_asphalt", size=256):
    """Weathered urban asphalt / concrete with subtle aggregate speckle."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    n1 = _tile_noise(w, h, 8, 8, seed=41) * 0.5 + _tile_noise(w, h, 32, 32, seed=42) * 0.5
    rng = np.random.default_rng(43)
    speck = rng.uniform(-0.035, 0.035, size=(h, w)).astype(np.float32)

    r = 0.19 + (n1 - 0.5) * 0.07 + speck
    g = 0.22 + (n1 - 0.5) * 0.07 + speck
    b = 0.25 + (n1 - 0.5) * 0.08 + speck
    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def gen_concrete_texture(name="tex_skate_concrete", size=256):
    """Smooth architectural skatepark concrete with subtle expansion joints."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)

    edge = np.minimum(np.minimum(uu, 1.0 - uu), np.minimum(vv, 1.0 - vv))
    seam = np.clip((edge - 0.012) / 0.012, 0.0, 1.0)
    n1 = _tile_noise(w, h, 6, 6, seed=51) * 0.6 + _tile_noise(w, h, 24, 24, seed=52) * 0.4

    base_r = 0.40 + (n1 - 0.5) * 0.06
    base_g = 0.44 + (n1 - 0.5) * 0.06
    base_b = 0.47 + (n1 - 0.5) * 0.06

    r = base_r * seam + 0.26 * (1.0 - seam)
    g = base_g * seam + 0.29 * (1.0 - seam)
    b = base_b * seam + 0.31 * (1.0 - seam)
    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def gen_hazard_texture(name="tex_hazard_stripes", size=128):
    """Bold yellow-black diagonal street hazard stripes."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)
    stripe = (((uu + vv) * 4.0) % 1.0) < 0.5
    r = np.where(stripe, 0.92, 0.11).astype(np.float32)
    g = np.where(stripe, 0.72, 0.12).astype(np.float32)
    b = np.where(stripe, 0.12, 0.14).astype(np.float32)
    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def gen_wood_texture(name="tex_wood_ramp", size=256):
    """Weathered skate ramp plywood/planks."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    w = h = size
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)
    grain = _tile_noise(w, h, 3, 32, seed=61) * 0.65 + _tile_noise(w, h, 8, 64, seed=62) * 0.35
    plank = (uu * 4.0) % 1.0
    seam = np.clip((np.minimum(plank, 1.0 - plank) - 0.015) / 0.015, 0.0, 1.0)
    r = (0.58 + (grain - 0.5) * 0.14) * seam + 0.25 * (1.0 - seam)
    g = (0.41 + (grain - 0.5) * 0.11) * seam + 0.18 * (1.0 - seam)
    b = (0.24 + (grain - 0.5) * 0.08) * seam + 0.11 * (1.0 - seam)
    arr = np.stack([r, g, b, np.ones_like(r)], axis=-1)
    return make_image_from_rgba_array(name, arr)


def make_mat(
    name,
    color="#888888",
    metallic=0.0,
    roughness=0.55,
    emission=None,
    emission_strength=0.0,
    alpha=1.0,
    image=None,
    double_sided=False,
):
    """Create or fetch a Blender 5.2 Principled BSDF material safe for glTF export."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided

    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if image is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = image
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        _set_input(bsdf, "Base Color", hex_to_linear(color))

    _set_input(bsdf, "Metallic", float(metallic))
    _set_input(bsdf, "Roughness", float(roughness))

    if emission is not None and emission_strength > 0.0:
        _set_input(bsdf, "Emission Color", hex_to_linear(emission))
        _set_input(bsdf, "Emission Strength", float(emission_strength))

    if alpha < 0.999:
        _set_input(bsdf, "Alpha", float(alpha))
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    return mat


def get_palette():
    """Return the complete shared stylized PBR material dictionary."""
    return {
        # West Reality A
        "west_flagstone": make_mat(
            "M_WestFlagstone", roughness=0.76, metallic=0.04, image=gen_flagstone_texture()
        ),
        "west_stone_border": make_mat("M_WestStoneBorder", "#31474e", metallic=0.05, roughness=0.72),
        "west_brick": make_mat(
            "M_WestBrick", roughness=0.80, metallic=0.02, image=gen_brick_texture()
        ),
        "west_brick_dark": make_mat("M_WestBrickDark", "#5b2d29", metallic=0.02, roughness=0.82),
        "west_teal_stone": make_mat("M_WestTealStone", "#38605f", metallic=0.08, roughness=0.66),
        "west_copper": make_mat("M_WestCopper", "#2d6562", metallic=0.40, roughness=0.45),
        "west_asphalt": make_mat(
            "M_WestAsphalt", roughness=0.84, metallic=0.02, image=gen_asphalt_texture()
        ),
        "west_concrete": make_mat(
            "M_WestConcrete", roughness=0.72, metallic=0.04, image=gen_concrete_texture()
        ),
        "west_iron": make_mat("M_WestIron", "#242e35", metallic=0.78, roughness=0.40),
        "west_dark_slate": make_mat("M_WestDarkSlate", "#1d2c33", metallic=0.10, roughness=0.74),
        # East Reality B
        "east_travertine": make_mat(
            "M_EastTravertine", roughness=0.40, metallic=0.06, image=gen_travertine_texture()
        ),
        "east_alabaster": make_mat("M_EastAlabaster", "#eee7da", metallic=0.08, roughness=0.34),
        "east_champagne": make_mat("M_EastChampagne", "#d6be98", metallic=0.28, roughness=0.36),
        "east_warm_stone": make_mat("M_EastWarmStone", "#cbb08a", metallic=0.10, roughness=0.48),
        "east_gold": make_mat("M_EastGold", "#dfa849", metallic=0.88, roughness=0.25),
        "east_gold_bright": make_mat(
            "M_EastGoldBright", "#f5c452", metallic=0.92, roughness=0.18,
            emission="#ffbe3b", emission_strength=0.45
        ),
        "east_tech_slate": make_mat("M_EastTechSlate", "#1f3548", metallic=0.48, roughness=0.22),
        # Emissives & FX fallbacks
        "cyan_glow": make_mat(
            "M_CyanGlow", "#3ee6ff", metallic=0.1, roughness=0.2,
            emission="#3ee6ff", emission_strength=3.2
        ),
        "gold_glow": make_mat(
            "M_GoldGlow", "#ffbe3d", metallic=0.2, roughness=0.2,
            emission="#ffbe3d", emission_strength=3.6
        ),
        "violet_glow": make_mat(
            "M_VioletGlow", "#c44eff", metallic=0.1, roughness=0.2,
            emission="#c44eff", emission_strength=3.6, double_sided=True
        ),
        "warm_window": make_mat(
            "M_WarmWindow", "#ffc166", metallic=0.05, roughness=0.25,
            emission="#ffad42", emission_strength=2.4
        ),
        "energy_curtain": make_mat(
            "M_EnergyCurtain", "#ffbe44", metallic=0.0, roughness=0.1,
            emission="#ffae33", emission_strength=3.8, alpha=0.72, double_sided=True
        ),
        "warp_pad": make_mat(
            "M_WarpPad", "#9d46ff", metallic=0.2, roughness=0.15,
            emission="#b54eff", emission_strength=3.2, double_sided=True
        ),
        # Camper RV & Street Props
        "rv_body": make_mat("M_RVBody", "#4c6254", metallic=0.22, roughness=0.46),
        "rv_roof": make_mat("M_RVRooftop", "#637669", metallic=0.18, roughness=0.52),
        "rv_stripe": make_mat("M_RVStripe", "#2d3c34", metallic=0.15, roughness=0.50),
        "rv_cream": make_mat("M_RVCream", "#cfc6ae", metallic=0.10, roughness=0.48),
        "rv_chrome": make_mat("M_RVChrome", "#ced8df", metallic=0.90, roughness=0.20),
        "rv_glass": make_mat("M_RVGlass", "#1c313f", metallic=0.30, roughness=0.12),
        "rv_rubber": make_mat("M_RVRubber", "#1a1d20", metallic=0.0, roughness=0.88),
        "rv_headlight": make_mat(
            "M_RVHeadlight", "#fff3cc", metallic=0.1, roughness=0.15,
            emission="#ffe7a3", emission_strength=2.5
        ),
        "rv_taillight": make_mat(
            "M_RVTaillight", "#ff3b2f", metallic=0.1, roughness=0.2,
            emission="#ff3b2f", emission_strength=2.2
        ),
        "wood_ramp": make_mat(
            "M_WoodRamp", roughness=0.78, metallic=0.02, image=gen_wood_texture()
        ),
        "hazard": make_mat(
            "M_Hazard", roughness=0.55, metallic=0.05, image=gen_hazard_texture()
        ),
        "street_green": make_mat("M_StreetSignGreen", "#1c6b43", metallic=0.25, roughness=0.42),
        "bowl_concrete": make_mat(
            "M_BowlConcrete", roughness=0.48, metallic=0.05, image=gen_concrete_texture()
        ),
        "coping_steel": make_mat("M_CopingSteel", "#c2cfd6", metallic=0.88, roughness=0.24),
        "collider_only": make_mat("M_ColliderOnly", "#808080", metallic=0.0, roughness=0.8),
        "rift_crystal": make_mat(
            "M_RiftCrystal", "#a846ff", metallic=0.35, roughness=0.15,
            emission="#b94eff", emission_strength=2.6
        ),
    }


def box_project_uvs(bm, scale=0.25):
    """Apply clean world-space triplanar box UV projection to every face in bmesh."""
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)


def finalize_bmesh_object(
    name, bm, materials, smooth=False, uv_scale=0.25, preserve_uvs=False, force_up=False, skip_recalc=False
):
    """
    Recalculate outward normals, generate UVs (unless preserve_uvs=True),
    create Mesh & Object, link to scene, assign materials, and set shading.
    If force_up=True, ensures open surface normals point +Z in Blender (+Y in Three.js).
    """
    if not skip_recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if force_up and len(bm.faces) > 0:
        avg_nz = sum(f.normal.z for f in bm.faces) / len(bm.faces)
        if avg_nz < 0.0:
            for f in bm.faces:
                f.normal_flip()
            bm.normal_update()
    if not preserve_uvs:
        box_project_uvs(bm, scale=uv_scale)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    if isinstance(materials, (list, tuple)):
        for m in materials:
            mesh.materials.append(m)
    elif materials is not None:
        mesh.materials.append(materials)

    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    else:
        for p in mesh.polygons:
            p.use_smooth = False

    mesh.update()
    return obj


def add_box_t(bm, cx, cy, cz, sx, sy, sz, rot_y=0.0, rot_x=0.0, rot_z=0.0, bevel=0.0, bevel_segs=1, mat_idx=0):
    """
    Add a box centered at Three.js (cx, cy, cz) with Three.js sizes (sx, sy, sz).
    Rotation angles are in radians in Three.js space (rot_y = yaw around Three.js +Y = Blender +Z).
    """
    prev_faces = set(bm.faces)
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]

    # In Blender coords: X=sx, Y=sz, Z=sy
    scale_m = Matrix.Diagonal((sx, sz, sy, 1.0))
    rot_m = Euler((rot_x, -rot_z, rot_y), "XYZ").to_matrix().to_4x4()
    trans_m = Matrix.Translation(t2b(cx, cy, cz))
    xf = trans_m @ rot_m @ scale_m

    bmesh.ops.transform(bm, matrix=xf, verts=verts)

    if bevel > 0.0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel,
            segments=bevel_segs,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )

    for f in bm.faces:
        if f not in prev_faces:
            f.material_index = mat_idx
    return True


def add_cylinder_t(bm, cx, cy, cz, r1, r2, height, segs=16, rot_x=0.0, rot_y=0.0, rot_z=0.0, cap_ends=True, mat_idx=0):
    """
    Add a cylinder/cone centered at Three.js (cx, cy, cz) with axis along Three.js +Y (Blender +Z).
    """
    prev_faces = set(bm.faces)
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=cap_ends,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=height,
    )
    verts = res["verts"]
    rot_m = Euler((rot_x, -rot_z, rot_y), "XYZ").to_matrix().to_4x4()
    trans_m = Matrix.Translation(t2b(cx, cy, cz))
    bmesh.ops.transform(bm, matrix=trans_m @ rot_m, verts=verts)

    for f in bm.faces:
        if f not in prev_faces:
            f.material_index = mat_idx
    return True


def add_extruded_profile_t(bm, points_2d_xy, z_start, z_end, mat_idx=0, cap_ends=True):
    """
    Extrude a 2D polygon given in Three.js (X, Y) coordinates along Three.js Z from z_start to z_end.
    points_2d_xy: ordered list of (tx, ty).
    """
    ring_a = [bm.verts.new(t2b(px, py, z_start)) for (px, py) in points_2d_xy]
    ring_b = [bm.verts.new(t2b(px, py, z_end)) for (px, py) in points_2d_xy]
    n = len(points_2d_xy)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        try:
            f = bm.faces.new((ring_a[i], ring_a[j], ring_b[j], ring_b[i]))
            f.material_index = mat_idx
            faces.append(f)
        except ValueError:
            pass
    if cap_ends and n >= 3:
        try:
            fa = bm.faces.new(ring_a)
            fa.material_index = mat_idx
            faces.append(fa)
        except ValueError:
            pass
        try:
            fb = bm.faces.new(list(reversed(ring_b)))
            fb.material_index = mat_idx
            faces.append(fb)
        except ValueError:
            pass
    return faces


def add_extruded_profile_zy_t(bm, points_2d_zy, x_start, x_end, mat_idx=0, cap_ends=True):
    """
    Extrude a 2D polygon given in Three.js (Z, Y) coordinates along Three.js X from x_start to x_end.
    """
    ring_a = [bm.verts.new(t2b(x_start, py, pz)) for (pz, py) in points_2d_zy]
    ring_b = [bm.verts.new(t2b(x_end, py, pz)) for (pz, py) in points_2d_zy]
    n = len(points_2d_zy)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        try:
            f = bm.faces.new((ring_a[i], ring_a[j], ring_b[j], ring_b[i]))
            f.material_index = mat_idx
            faces.append(f)
        except ValueError:
            pass
    if cap_ends and n >= 3:
        try:
            fa = bm.faces.new(ring_a)
            fa.material_index = mat_idx
            faces.append(fa)
        except ValueError:
            pass
        try:
            fb = bm.faces.new(list(reversed(ring_b)))
            fb.material_index = mat_idx
            faces.append(fb)
        except ValueError:
            pass
    return faces


def add_warp_pad(name, tx, ty, tz, radius=1.9, pal=None):
    """
    Create a stylized circular Warp Pad plinth (base collar + FX_WarpPad_* glowing portal disc).
    Returns (base_obj, fx_obj).
    """
    if pal is None:
        pal = get_palette()

    # Plinth ring (visual trim)
    bm_base = bmesh.new()
    add_cylinder_t(bm_base, tx, ty + 0.08, tz, radius * 1.15, radius * 1.05, 0.16, segs=24, mat_idx=0)
    add_cylinder_t(bm_base, tx, ty + 0.18, tz, radius * 1.02, radius * 0.96, 0.06, segs=24, mat_idx=1)
    # 4 decorative anchor tabs around rim
    for k in range(4):
        ang = k * (math.pi / 2.0) + math.pi / 4.0
        px = tx + math.cos(ang) * radius * 1.08
        pz = tz + math.sin(ang) * radius * 1.08
        add_box_t(bm_base, px, ty + 0.13, pz, 0.45, 0.24, 0.28, rot_y=-ang, bevel=0.03, mat_idx=1)
    base_obj = finalize_bmesh_object(
        f"VIS_WarpPlinth_{name}", bm_base, [pal["west_iron"], pal["east_gold"]], smooth=False, uv_scale=0.5
    )

    # FX Warp Pad glowing vortex disc with clean [0, 1] planar UVs
    bm_fx = bmesh.new()
    uv_layer = bm_fx.loops.layers.uv.verify()
    segs = 28
    center_v = bm_fx.verts.new(t2b(tx, ty + 0.23, tz))
    ring_v = []
    for i in range(segs):
        a = (2.0 * math.pi * i) / segs
        vx = tx + math.cos(a) * radius * 0.92
        vz = tz + math.sin(a) * radius * 0.92
        ring_v.append(bm_fx.verts.new(t2b(vx, ty + 0.22, vz)))
    for i in range(segs):
        j = (i + 1) % segs
        # Counter-clockwise looking down from +Y (Blender +Z)
        f = bm_fx.faces.new((center_v, ring_v[j], ring_v[i]))
        f.material_index = 0
        a_i = (2.0 * math.pi * i) / segs
        a_j = (2.0 * math.pi * j) / segs
        f.loops[0][uv_layer].uv = (0.5, 0.5)
        f.loops[1][uv_layer].uv = (0.5 + 0.5 * math.cos(a_j), 0.5 + 0.5 * math.sin(a_j))
        f.loops[2][uv_layer].uv = (0.5 + 0.5 * math.cos(a_i), 0.5 + 0.5 * math.sin(a_i))

    bm_fx.normal_update()
    for f in bm_fx.faces:
        if f.normal.z < 0.0:
            f.normal_flip()
    fx_obj = finalize_bmesh_object(
        f"FX_WarpPad_{name}", bm_fx, [pal["warp_pad"]], smooth=True, preserve_uvs=True, skip_recalc=True, force_up=True
    )
    return base_obj, fx_obj


def add_floating_shard(name, tx, ty, tz, sx, sy, sz, rot_xyz=(0, 0, 0), mat=None, seed=1):
    """
    Create a sculpted angular jagged hovering architectural shard named FX_FloatingShard_*.
    Vertices stay centered at local (0,0,0) and obj.location is placed at t2b(tx, ty, tz)
    so @fx-env bobbing and tilting rotates smoothly around the shard's own center!
    """
    bm = bmesh.new()
    rng = random.Random(seed)
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    for v in verts:
        v.co.x *= sx * rng.uniform(0.72, 1.18)
        v.co.y *= sz * rng.uniform(0.72, 1.18)
        v.co.z *= sy * rng.uniform(0.70, 1.20)
        if v.co.z < 0:
            v.co.x *= 0.65
            v.co.y *= 0.65
    edges = list(bm.edges)
    bmesh.ops.bevel(bm, geom=edges, offset=min(sx, sy, sz) * 0.08, segments=1, affect="EDGES", clamp_overlap=True)

    rot_m = Euler((rot_xyz[0], -rot_xyz[2], rot_xyz[1]), "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot_m, verts=bm.verts)

    obj = finalize_bmesh_object(name, bm, mat, smooth=False, uv_scale=0.35)
    obj.location = t2b(tx, ty, tz)
    return obj


def export_glb(filename):
    """Export the current Blender scene to /home/saint/playground/sk8r/public/assets/center/<filename>."""
    os.makedirs(EXPORT_DIR, exist_ok=True)
    out_path = os.path.join(EXPORT_DIR, filename)
    bpy.context.view_layer.update()

    # Print summary of Three.js-space bounding boxes & tri counts
    total_tris = 0
    print(f"\n=== Exporting {out_path} ===")
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            mesh = obj.data
            mesh.calc_loop_triangles()
            tris = len(mesh.loop_triangles)
            total_tris += tris
            if len(mesh.vertices) > 0:
                pts = [b2t(*(obj.matrix_world @ v.co)) for v in mesh.vertices]
                mn = (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
                mx = (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
                print(
                    f"  {obj.name:36s} | tris={tris:6d} | "
                    f"X[{mn[0]:6.1f},{mx[0]:6.1f}] Y[{mn[1]:5.1f},{mx[1]:5.1f}] Z[{mn[2]:6.1f},{mx[2]:6.1f}]"
                )
    print(f"  TOTAL TRIS: {total_tris}")

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=False,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_lights=False,
    )
    size_kb = os.path.getsize(out_path) / 1024.0
    print(f"  WRITTEN: {out_path} ({size_kb:.1f} KB)\n")
    return out_path
