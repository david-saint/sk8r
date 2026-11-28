"""Shared Blender 5.2 utilities, coordinate helpers, gothic builders, and PBR material palette for West Reality A."""

import math
import os
import json
import struct
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


# ---------------------------------------------------------------------------
# Coordinate conversion: Three.js (+Y up, -Z north) <-> Blender (+Z up, +Y north)
# With glTF export_yup=True: (bx, by, bz) -> (bx, bz, -by)
# Therefore Three.js (tx, ty, tz) maps to Blender (tx, -tz, ty).
# ---------------------------------------------------------------------------

def to_bl(tx, ty, tz):
    return Vector((float(tx), float(-tz), float(ty)))


def to_three(bx, by, bz):
    return Vector((float(bx), float(bz), float(-by)))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_to_rgba(hex_str, alpha=1.0):
    s = hex_str.lstrip("#")
    r = int(s[0:2], 16) / 255.0
    g = int(s[2:4], 16) / 255.0
    b = int(s[4:6], 16) / 255.0
    # Convert sRGB hex to linear RGB for Blender Principled BSDF
    def srgb_to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), float(alpha))


def set_bsdf_input(bsdf, name, value):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value


def make_material(
    name,
    color_hex,
    roughness=0.65,
    metallic=0.0,
    emission_hex=None,
    emission_strength=0.0,
    alpha=1.0,
    double_sided=False,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    nt = mat.node_tree
    bsdf = None
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            bsdf = node
            break
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_bsdf_input(bsdf, "Base Color", hex_to_rgba(color_hex, 1.0))
    set_bsdf_input(bsdf, "Roughness", float(roughness))
    set_bsdf_input(bsdf, "Metallic", float(metallic))
    if emission_hex is not None and emission_strength > 0.0:
        set_bsdf_input(bsdf, "Emission Color", hex_to_rgba(emission_hex, 1.0))
        set_bsdf_input(bsdf, "Emission Strength", float(emission_strength))
    if alpha < 0.999:
        set_bsdf_input(bsdf, "Alpha", float(alpha))
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    return mat


def create_west_palette():
    """Marvel Rivals Reality A (West Gothic X-Manor & Metropolis) stylized PBR palette."""
    return {
        # Manor Terracotta Bricks
        "brick_main": make_material("M_West_BrickMain", "#783d36", roughness=0.78, metallic=0.02),
        "brick_dark": make_material("M_West_BrickDark", "#5e2e2a", roughness=0.82, metallic=0.02),
        "brick_warm": make_material("M_West_BrickWarm", "#8a483e", roughness=0.74, metallic=0.02),
        # Aged Verdigris-Teal Stone & Moldings
        "stone_teal": make_material("M_West_StoneTeal", "#3c6866", roughness=0.68, metallic=0.05),
        "stone_dark": make_material("M_West_StoneDark", "#2a4b4c", roughness=0.72, metallic=0.05),
        "stone_light": make_material("M_West_StoneLight", "#53807c", roughness=0.62, metallic=0.06),
        "stone_paving": make_material("M_West_StonePaving", "#2d454a", roughness=0.66, metallic=0.04),
        "stone_trim": make_material("M_West_StoneTrim", "#477370", roughness=0.58, metallic=0.08),
        "stone_plinth": make_material("M_West_StonePlinth", "#345759", roughness=0.65, metallic=0.06),
        # Oxidized Copper Roofs
        "copper_roof": make_material("M_West_CopperRoof", "#2c605e", roughness=0.50, metallic=0.35),
        "copper_bright": make_material("M_West_CopperBright", "#3f827c", roughness=0.42, metallic=0.42),
        "copper_dark": make_material("M_West_CopperDark", "#1d4445", roughness=0.56, metallic=0.30),
        # Metals: Bronze, Gold, Wrought Iron, Coping Steel
        "bronze_dark": make_material("M_West_BronzeDark", "#3a4947", roughness=0.38, metallic=0.78),
        "bronze_statue": make_material("M_West_BronzeStatue", "#4b5d5a", roughness=0.34, metallic=0.82),
        "gold_armillary": make_material("M_West_GoldArmillary", "#d6a44b", roughness=0.26, metallic=0.90),
        "gold_dark": make_material("M_West_GoldDark", "#9a7130", roughness=0.35, metallic=0.85),
        "iron_dark": make_material("M_West_IronDark", "#1b262b", roughness=0.42, metallic=0.80),
        "coping_metal": make_material("M_West_CopingMetal", "#7d9997", roughness=0.28, metallic=0.85),
        # Wood / Interior Accents
        "wood_dark": make_material("M_West_WoodDark", "#3c2820", roughness=0.72, metallic=0.0),
        "soil_dark": make_material("M_West_SoilDark", "#1d2922", roughness=0.92, metallic=0.0),
        # Botanicals: Lush Dark Emerald Cypress & Shrubs
        "foliage_deep": make_material("M_West_FoliageDeep", "#133b30", roughness=0.78, metallic=0.0),
        "foliage_mid": make_material("M_West_FoliageMid", "#1e5846", roughness=0.74, metallic=0.0),
        "foliage_bright": make_material("M_West_FoliageBright", "#2d755c", roughness=0.70, metallic=0.0),
        # Emissives & Glass
        "window_amber": make_material(
            "M_West_WindowAmber", "#ffb85c", roughness=0.18, metallic=0.1,
            emission_hex="#ffb85c", emission_strength=2.2
        ),
        "window_warm_soft": make_material(
            "M_West_WindowWarmSoft", "#e89c46", roughness=0.22, metallic=0.1,
            emission_hex="#ffab4c", emission_strength=1.35
        ),
        "window_dark": make_material("M_West_WindowDark", "#162830", roughness=0.15, metallic=0.45),
        "lantern_teal": make_material(
            "M_West_LanternTeal", "#5cf2e8", roughness=0.15, metallic=0.05,
            emission_hex="#5cf2e8", emission_strength=2.6
        ),
        "water_teal": make_material(
            "M_West_WaterTeal", "#287d7d", roughness=0.12, metallic=0.25,
            emission_hex="#2fa39e", emission_strength=0.35
        ),
        "x_crest_gold": make_material(
            "M_West_XCrestGold", "#e0b354", roughness=0.25, metallic=0.88,
            emission_hex="#e0a942", emission_strength=0.45
        ),
        # FX Materials (upgraded at runtime by @fx-env enhanceLoadedScene)
        "fx_violet_rift": make_material(
            "M_West_FX_VioletRift", "#b44cff", roughness=0.2, metallic=0.1,
            emission_hex="#b44cff", emission_strength=3.2, alpha=0.82, double_sided=True
        ),
        "fx_warp_pad": make_material(
            "M_West_FX_WarpPad", "#9a3cff", roughness=0.2, metallic=0.2,
            emission_hex="#b85aff", emission_strength=2.8, double_sided=True
        ),
        # Invisible collider placeholder material
        "col_only": make_material("M_West_ColOnly", "#00ff88", roughness=0.9, metallic=0.0, alpha=0.25),
        # Skyline Materials (luminous cool slate-teal for lush atmospheric depth!)
        "sky_slate_dark": make_material("M_Sky_SlateDark", "#2d4a5a", roughness=0.66, metallic=0.14),
        "sky_slate_mid": make_material("M_Sky_SlateMid", "#385869", roughness=0.60, metallic=0.18),
        "sky_slate_light": make_material("M_Sky_SlateLight", "#44687a", roughness=0.54, metallic=0.22),
        "sky_steel": make_material("M_Sky_Steel", "#4f778a", roughness=0.40, metallic=0.45),
        "sky_glass": make_material("M_Sky_Glass", "#2d566b", roughness=0.24, metallic=0.48),
        "sky_hero_hull": make_material("M_Sky_HeroHull", "#365b6e", roughness=0.34, metallic=0.52),
        "sky_hero_trim": make_material("M_Sky_HeroTrim", "#648fa3", roughness=0.28, metallic=0.68),
        "sky_win_warm": make_material(
            "M_Sky_WinWarm", "#e8b468", roughness=0.25, metallic=0.1,
            emission_hex="#ffb95e", emission_strength=1.25
        ),
        "sky_win_cyan": make_material(
            "M_Sky_WinCyan", "#5ad4eb", roughness=0.25, metallic=0.1,
            emission_hex="#4ed8f5", emission_strength=1.40
        ),
        "sky_beacon": make_material(
            "M_Sky_Beacon", "#ff5268", roughness=0.2, metallic=0.1,
            emission_hex="#ff4560", emission_strength=3.0
        ),
        "sky_emblem": make_material(
            "M_Sky_Emblem", "#9af6ff", roughness=0.15, metallic=0.2,
            emission_hex="#7ceeff", emission_strength=3.4
        ),
    }


# ---------------------------------------------------------------------------
# Mesh Builder Wrapper (works in Three.js world coordinates directly!)
# ---------------------------------------------------------------------------

class ThreeMeshBuilder:
    """Builds a multi-material Blender mesh directly from Three.js world coordinates (X, Y-up, Z)."""

    def __init__(self, name, smooth=False):
        self.name = name
        self.smooth = smooth
        self.bm = bmesh.new()
        self.materials = []
        self._mat_index = {}

    def mat_idx(self, mat):
        if mat.name not in self._mat_index:
            self._mat_index[mat.name] = len(self.materials)
            self.materials.append(mat)
        return self._mat_index[mat.name]

    def _apply_face_props(self, faces, mat_idx, smooth=None):
        sm = self.smooth if smooth is None else smooth
        for f in faces:
            if f.is_valid:
                f.material_index = mat_idx
                f.smooth = sm

    def add_box(self, cx, cy, cz, sx, sy, sz, mat, rot_euler=(0.0, 0.0, 0.0), bevel=0.0, smooth=False):
        """Add an axis-aligned or rotated box centered at Three.js (cx, cy, cz) with size (sx, sy, sz)."""
        mi = self.mat_idx(mat)
        ret = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = ret["verts"]
        # Scale in Three.js space then rotate then translate, then map to Blender space
        rot_m = Euler(rot_euler, "YXZ").to_matrix()
        center = Vector((cx, cy, cz))
        for v in verts:
            p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
            p = rot_m @ p + center
            v.co = to_bl(p.x, p.y, p.z)
        vert_set = set(verts)
        faces = [f for f in self.bm.faces if all(v in vert_set for v in f.verts)]
        if bevel > 0.0:
            edges = list({e for f in faces for e in f.edges})
            bev = bmesh.ops.bevel(
                self.bm,
                geom=edges,
                offset=bevel,
                offset_type="OFFSET",
                segments=1,
                profile=0.5,
                affect="EDGES",
                clamp_overlap=True,
            )
            all_faces = set(faces) | set(bev.get("faces", []))
            self._apply_face_props(all_faces, mi, smooth=smooth)
        else:
            self._apply_face_props(faces, mi, smooth=smooth)

    def add_box_bounds(self, x0, x1, y0, y1, z0, z1, mat, bevel=0.0, smooth=False):
        """Add an axis-aligned box spanning [x0..x1], [y0..y1], [z0..z1] in Three.js space."""
        self.add_box(
            0.5 * (x0 + x1),
            0.5 * (y0 + y1),
            0.5 * (z0 + z1),
            abs(x1 - x0),
            abs(y1 - y0),
            abs(z1 - z0),
            mat,
            bevel=bevel,
            smooth=smooth,
        )

    def add_prism_y(self, pts_xz, y0, y1, mat, smooth=False, cap_bottom=True, cap_top=True):
        """Extrude a 2D polygon [(x, z), ...] vertically from Three.js y0 to y1."""
        mi = self.mat_idx(mat)
        n = len(pts_xz)
        if n < 3:
            return
        # Ensure consistent winding in XZ
        area = 0.0
        for i in range(n):
            x0, z0 = pts_xz[i]
            x1, z1 = pts_xz[(i + 1) % n]
            area += (x0 * z1 - x1 * z0)
        pts = list(pts_xz) if area >= 0 else list(reversed(pts_xz))
        bot_v = [self.bm.verts.new(to_bl(x, y0, z)) for (x, z) in pts]
        top_v = [self.bm.verts.new(to_bl(x, y1, z)) for (x, z) in pts]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            try:
                f = self.bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
                faces.append(f)
            except ValueError:
                pass
        if cap_top:
            try:
                faces.append(self.bm.faces.new(top_v))
            except ValueError:
                pass
        if cap_bottom:
            try:
                faces.append(self.bm.faces.new(list(reversed(bot_v))))
            except ValueError:
                pass
        self._apply_face_props(faces, mi, smooth=smooth)

    def add_prism_axis(self, pts_2d, axis, c0, c1, mat, smooth=False):
        """Extrude a 2D polygon along 'x' (pts in (y, z)), 'y' (pts in (x, z)), or 'z' (pts in (x, y))."""
        mi = self.mat_idx(mat)
        n = len(pts_2d)
        if n < 3:
            return
        def make_pt(u, v, c):
            if axis == "x":
                return to_bl(c, u, v)
            elif axis == "y":
                return to_bl(u, c, v)
            else:
                return to_bl(u, v, c)
        v0 = [self.bm.verts.new(make_pt(u, v, c0)) for (u, v) in pts_2d]
        v1 = [self.bm.verts.new(make_pt(u, v, c1)) for (u, v) in pts_2d]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            try:
                faces.append(self.bm.faces.new((v0[i], v0[j], v1[j], v1[i])))
            except ValueError:
                pass
        try:
            faces.append(self.bm.faces.new(v1))
        except ValueError:
            pass
        try:
            faces.append(self.bm.faces.new(list(reversed(v0))))
        except ValueError:
            pass
        self._apply_face_props(faces, mi, smooth=smooth)

    def add_cylinder(
        self, cx, y0, cz, r_bot, r_top, height, segments, mat,
        smooth=True, cap_bottom=True, cap_top=True, rot_euler=(0.0, 0.0, 0.0)
    ):
        """Add a vertical (or rotated) cylinder/frustum with base at Three.js (cx, y0, cz) rising by height."""
        mi = self.mat_idx(mat)
        rot_m = Euler(rot_euler, "YXZ").to_matrix()
        base = Vector((cx, y0, cz))
        bot_v = []
        top_v = []
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            ca, sa = math.cos(ang), math.sin(ang)
            pb = rot_m @ Vector((r_bot * ca, 0.0, r_bot * sa)) + base
            bot_v.append(self.bm.verts.new(to_bl(pb.x, pb.y, pb.z)))
            if r_top > 1e-4:
                pt = rot_m @ Vector((r_top * ca, height, r_top * sa)) + base
                top_v.append(self.bm.verts.new(to_bl(pt.x, pt.y, pt.z)))
        faces = []
        if r_top > 1e-4:
            for i in range(segments):
                j = (i + 1) % segments
                faces.append(self.bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i])))
            if cap_top:
                faces.append(self.bm.faces.new(top_v))
        else:
            apex_p = rot_m @ Vector((0.0, height, 0.0)) + base
            apex = self.bm.verts.new(to_bl(apex_p.x, apex_p.y, apex_p.z))
            for i in range(segments):
                j = (i + 1) % segments
                faces.append(self.bm.faces.new((bot_v[i], bot_v[j], apex)))
        if cap_bottom and r_bot > 1e-4:
            faces.append(self.bm.faces.new(list(reversed(bot_v))))
        self._apply_face_props(faces, mi, smooth=smooth)

    def add_sphere(self, cx, cy, cz, rx, ry, rz, u_seg, v_seg, mat, smooth=True, rot_euler=(0.0, 0.0, 0.0)):
        """Add an ellipsoid centered at Three.js (cx, cy, cz)."""
        mi = self.mat_idx(mat)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=u_seg, v_segments=v_seg, radius=1.0)
        verts = ret["verts"]
        rot_m = Euler(rot_euler, "YXZ").to_matrix()
        center = Vector((cx, cy, cz))
        for v in verts:
            p = Vector((v.co.x * rx, v.co.z * ry, -v.co.y * rz))
            p = rot_m @ p + center
            v.co = to_bl(p.x, p.y, p.z)
        vert_set = set(verts)
        faces = [f for f in self.bm.faces if all(v in vert_set for v in f.verts)]
        self._apply_face_props(faces, mi, smooth=smooth)

    def add_torus_band(
        self, cx, cy, cz, major_r, radial_thick, height_thick, segs, mat,
        rot_euler=(0.0, 0.0, 0.0), smooth=True, bevel_profile=True
    ):
        """Add a crisp chamfered or rectangular metallic ring centered at Three.js (cx, cy, cz)."""
        mi = self.mat_idx(mat)
        rot_m = Euler(rot_euler, "YXZ").to_matrix()
        center = Vector((cx, cy, cz))
        hr = radial_thick * 0.5
        hh = height_thick * 0.5
        if bevel_profile:
            ch = min(hr, hh) * 0.25
            prof = [
                (major_r - hr, -hh + ch),
                (major_r - hr + ch, -hh),
                (major_r + hr - ch, -hh),
                (major_r + hr, -hh + ch),
                (major_r + hr, hh - ch),
                (major_r + hr - ch, hh),
                (major_r - hr + ch, hh),
                (major_r - hr, hh - ch),
            ]
        else:
            prof = [
                (major_r - hr, -hh),
                (major_r + hr, -hh),
                (major_r + hr, hh),
                (major_r - hr, hh),
            ]
        np = len(prof)
        rings = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            ring = []
            for (r, y) in prof:
                p = rot_m @ Vector((r * ca, y, r * sa)) + center
                ring.append(self.bm.verts.new(to_bl(p.x, p.y, p.z)))
            rings.append(ring)
        faces = []
        for i in range(segs):
            ni = (i + 1) % segs
            for j in range(np):
                nj = (j + 1) % np
                faces.append(self.bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj])))
        self._apply_face_props(faces, mi, smooth=smooth)

    def add_loft(self, rings_three, mat, closed_u=False, closed_v=False, cap_ends=True, smooth=True):
        """Loft a surface through a list of vertex rings (each ring is a list of (tx, ty, tz))."""
        mi = self.mat_idx(mat)
        nr = len(rings_three)
        if nr < 2:
            return
        np = len(rings_three[0])
        bm_rings = [[self.bm.verts.new(to_bl(*p)) for p in ring] for ring in rings_three]
        faces = []
        u_count = nr if closed_u else nr - 1
        v_count = np if closed_v else np - 1
        for i in range(u_count):
            ni = (i + 1) % nr
            for j in range(v_count):
                nj = (j + 1) % np
                try:
                    faces.append(self.bm.faces.new((bm_rings[i][j], bm_rings[ni][j], bm_rings[ni][nj], bm_rings[i][nj])))
                except ValueError:
                    pass
        if cap_ends and not closed_u and closed_v and np >= 3:
            try:
                faces.append(self.bm.faces.new(list(reversed(bm_rings[0]))))
            except ValueError:
                pass
            try:
                faces.append(self.bm.faces.new(bm_rings[-1]))
            except ValueError:
                pass
        self._apply_face_props(faces, mi, smooth=smooth)

    def add_quad(self, p0, p1, p2, p3, mat, smooth=False):
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(to_bl(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = mi
            f.smooth = smooth
        except ValueError:
            pass

    def add_tri(self, p0, p1, p2, mat, smooth=False):
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(to_bl(*p)) for p in (p0, p1, p2)]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = mi
            f.smooth = smooth
        except ValueError:
            pass

    def add_gothic_arch_window(
        self, face_x, cy, cz, width, height, depth, facing_sign, mat_frame, mat_glass, mat_mullion, pointed=True
    ):
        """Build a pointed gothic arched window proud of an X-facing wall (+1 faces +X, -1 faces -X) so glass is never occluded."""
        hw = width * 0.5
        spring_y = cy - height * 0.5 + height * 0.62
        y_bot = cy - height * 0.5
        y_top = cy + height * 0.5
        # Keep glass slightly PROUD of face_x (+0.07) so solid COL_ManorBase wall behind face_x never occludes it!
        x_back = face_x + facing_sign * 0.02
        x_glass = face_x + facing_sign * 0.09
        x_mull = face_x + facing_sign * 0.16
        x_outer = face_x + facing_sign * 0.28

        # Stone sill + projecting jambs
        self.add_box_bounds(
            min(x_back, x_outer + facing_sign * 0.10), max(x_back, x_outer + facing_sign * 0.10),
            y_bot - 0.18, y_bot + 0.06, cz - hw - 0.24, cz + hw + 0.24, mat_frame
        )
        for s in (-1, 1):
            self.add_box_bounds(
                min(x_back, x_outer), max(x_back, x_outer),
                y_bot, spring_y,
                cz + s * (hw + 0.09) - 0.13, cz + s * (hw + 0.09) + 0.13,
                mat_frame
            )

        # Build arch profile points (y, z)
        arch_pts_in = [(y_bot, cz - hw), (spring_y, cz - hw)]
        arch_pts_out = [(y_bot, cz - hw - 0.22), (spring_y, cz - hw - 0.22)]
        steps = 6
        arch_h = y_top - spring_y
        for i in range(1, steps):
            t = i / steps
            if pointed:
                ang = t * math.pi
                z_off = -hw * math.cos(ang)
                peak = 1.0 - abs(2.0 * t - 1.0)
                y_off = arch_h * (math.sin(ang) * 0.65 + (peak ** 0.72) * 0.35)
            else:
                ang = t * math.pi
                z_off = -hw * math.cos(ang)
                y_off = arch_h * math.sin(ang)
            arch_pts_in.append((spring_y + y_off, cz + z_off))
            scale = (hw + 0.22) / max(hw, 0.1)
            arch_pts_out.append((spring_y + y_off * scale + 0.06, cz + z_off * scale))
        arch_pts_in.extend([(spring_y, cz + hw), (y_bot, cz + hw)])
        arch_pts_out.extend([(spring_y, cz + hw + 0.22), (y_bot, cz + hw + 0.22)])

        # Glowing amber glass slab proud of wall face!
        g0 = x_back
        g1 = x_glass
        self.add_prism_axis(arch_pts_in, "x", min(g0, g1), max(g0, g1), mat_glass, smooth=False)

        # Outer stone arch hood molding projecting proudly around glass
        for i in range(1, len(arch_pts_in) - 2):
            p_in0, p_in1 = arch_pts_in[i], arch_pts_in[i + 1]
            p_out0, p_out1 = arch_pts_out[i], arch_pts_out[i + 1]
            quad_2d = [p_in0, p_out0, p_out1, p_in1]
            self.add_prism_axis(quad_2d, "x", min(x_back, x_outer), max(x_back, x_outer), mat_frame, smooth=False)

        # Crisp gothic stone mullions sitting cleanly in front of the glowing glass
        xm0 = min(x_glass, x_mull)
        xm1 = max(x_glass, x_mull)
        self.add_box_bounds(xm0, xm1, y_bot + 0.05, y_top - 0.14, cz - 0.06, cz + 0.06, mat_mullion)
        for frac in (0.34, 0.62):
            ym = y_bot + height * frac
            self.add_box_bounds(xm0, xm1, ym - 0.055, ym + 0.055, cz - hw + 0.04, cz + hw - 0.04, mat_mullion)

    def finalize(self, collection=None, recalc_normals=True):
        if recalc_normals and len(self.bm.faces) > 0:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.materials:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        if collection is None:
            bpy.context.scene.collection.objects.link(obj)
        else:
            collection.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# Export & Binary GLB Verification
# ---------------------------------------------------------------------------

def export_glb(filepath):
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


def inspect_glb(filepath):
    """Parse an exported GLB directly to verify Three.js bounding boxes, tris, and node/mesh names."""
    with open(filepath, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF", f"Not a valid GLB: {filepath}"
    chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
    assert chunk_type == 0x4E4F534A, "Missing JSON chunk"
    gltf = json.loads(data[20 : 20 + chunk_len].decode("utf-8"))

    accessors = gltf.get("accessors", [])
    meshes = gltf.get("meshes", [])
    nodes = gltf.get("nodes", [])

    total_tris = 0
    gmin = [float("inf")] * 3
    gmax = [float("-inf")] * 3
    col_names = []
    col_only_names = []
    fx_names = []
    vis_names = []
    mesh_reports = []

    for node in nodes:
        if "mesh" not in node:
            continue
        name = node.get("name", f"node_{node['mesh']}")
        mesh = meshes[node["mesh"]]
        tris = 0
        mmin = [float("inf")] * 3
        mmax = [float("-inf")] * 3
        for prim in mesh.get("primitives", []):
            pos_acc = accessors[prim["attributes"]["POSITION"]]
            pmin = pos_acc.get("min", [0, 0, 0])
            pmax = pos_acc.get("max", [0, 0, 0])
            for k in range(3):
                assert not math.isnan(pmin[k]) and not math.isnan(pmax[k]), f"NaN in {name}"
                mmin[k] = min(mmin[k], pmin[k])
                mmax[k] = max(mmax[k], pmax[k])
            if "indices" in prim:
                tris += accessors[prim["indices"]]["count"] // 3
            else:
                tris += pos_acc["count"] // 3
        # Apply simple node translation if present
        t = node.get("translation", [0.0, 0.0, 0.0])
        mmin = [mmin[k] + t[k] for k in range(3)]
        mmax = [mmax[k] + t[k] for k in range(3)]
        for k in range(3):
            gmin[k] = min(gmin[k], mmin[k])
            gmax[k] = max(gmax[k], mmax[k])
        total_tris += tris
        if name.startswith("COL_ONLY_"):
            col_only_names.append(name)
        elif name.startswith("COL_"):
            col_names.append(name)
        elif name.startswith("FX_"):
            fx_names.append(name)
        elif name.startswith("VIS_"):
            vis_names.append(name)
        mesh_reports.append((name, tris, mmin, mmax))

    size_kb = os.path.getsize(filepath) / 1024.0
    print(f"\n=== GLB AUDIT: {os.path.basename(filepath)} ({size_kb:.1f} KB) ===")
    print(f"  Total Meshes: {len(mesh_reports)} | Total Triangles: {total_tris:,}")
    print(
        f"  World BBox (Three.js): X=[{gmin[0]:.2f}, {gmax[0]:.2f}] "
        f"Y=[{gmin[1]:.2f}, {gmax[1]:.2f}] Z=[{gmin[2]:.2f}, {gmax[2]:.2f}]"
    )
    print(f"  COL_ ({len(col_names)}): {col_names}")
    print(f"  COL_ONLY_ ({len(col_only_names)}): {col_only_names}")
    print(f"  FX_ ({len(fx_names)}): {fx_names}")
    print(f"  VIS_ ({len(vis_names)}): {len(vis_names)} meshes")
    for name, tris, mmin, mmax in mesh_reports:
        if name.startswith(("COL_", "FX_")):
            print(
                f"    - {name:34s} | {tris:5d} tris | "
                f"X[{mmin[0]:6.1f},{mmax[0]:6.1f}] Y[{mmin[1]:5.1f},{mmax[1]:5.1f}] Z[{mmin[2]:6.1f},{mmax[2]:6.1f}]"
            )
    return {
        "file": filepath,
        "size_kb": size_kb,
        "tris": total_tris,
        "bbox_min": gmin,
        "bbox_max": gmax,
        "col": col_names,
        "col_only": col_only_names,
        "fx": fx_names,
        "vis": vis_names,
    }
