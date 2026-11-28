"""
Generate /home/saint/playground/sk8r/public/assets/center/collectibles.glb

Local-Origin Collectible Assets (both meshes centered cleanly at (0, 0, 0)):
1. Collectible_GoldRing:
   - Beveled gleaming golden speed-ring (radius 0.55m, standing vertically in XY plane)
     with octagonal chamfered profile and faceted bright inner shine strip!
2. Collectible_RiftShard:
   - Levitating multi-faceted crystalline purple-and-gold dimensional shard (height 1.10m)
     with brushed-gold filigree collar facets and a tilted orbiting golden-cyan energy ring!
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
    make_mat,
    finalize_bmesh_object,
    export_glb,
)


def build_gold_ring():
    """
    Build Collectible_GoldRing centered at (0, 0, 0), radius 0.55m, lying vertically in Three.js XY plane.
    Octagonal beveled cross-section with radiant inner facet shine!
    """
    mat_gold = make_mat(
        "M_RingGold",
        color="#ffd24d",
        metallic=0.95,
        roughness=0.14,
        emission="#ffbe33",
        emission_strength=0.65,
    )
    mat_shine = make_mat(
        "M_RingInnerShine",
        color="#fff2b2",
        metallic=0.75,
        roughness=0.10,
        emission="#ffdf6e",
        emission_strength=2.2,
    )

    bm = bmesh.new()
    r_maj = 0.55
    n_maj = 32

    # Crisp beveled octagonal cross-section in (radial_dr, axial_dz)
    # Outer facets slightly wider for chunky stylized Sonic ring readability!
    cross = [
        (0.115, 0.032),   # 0: outer-front chamfer
        (0.055, 0.088),   # 1: front peak
        (-0.055, 0.088),  # 2: inner-front chamfer
        (-0.105, 0.036),  # 3: inner face front (bright shine!)
        (-0.105, -0.036), # 4: inner face back  (bright shine!)
        (-0.055, -0.088), # 5: inner-back chamfer
        (0.055, -0.088),  # 6: back peak
        (0.115, -0.032),  # 7: outer-back chamfer
    ]
    n_c = len(cross)

    rings = []
    for i in range(n_maj):
        a = (2.0 * math.pi * i) / n_maj
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for (dr, dz) in cross:
            rr = r_maj + dr
            # Ring stands vertically in Three.js XY plane (centered at 0,0,0), thickness along Z
            tx = ca * rr
            ty = sa * rr
            tz = dz
            ring.append(bm.verts.new(t2b(tx, ty, tz)))
        rings.append(ring)

    for i in range(n_maj):
        j = (i + 1) % n_maj
        for k in range(n_c):
            kn = (k + 1) % n_c
            f = bm.faces.new((rings[i][k], rings[j][k], rings[j][kn], rings[i][kn]))
            # Inner faceted bevel gets gleaming inner shine material!
            f.material_index = 1 if k in (2, 3, 4) else 0

    finalize_bmesh_object("Collectible_GoldRing", bm, [mat_gold, mat_shine], smooth=False, uv_scale=1.5)


def build_rift_shard():
    """
    Build Collectible_RiftShard centered at (0, 0, 0), height 1.10m (Y in [-0.55, +0.55]),
    with multi-faceted purple crystal core, gold dimensional filigree fins, and orbiting energy ring!
    """
    mat_crystal = make_mat(
        "M_ShardVioletCrystal",
        color="#a442ff",
        metallic=0.30,
        roughness=0.14,
        emission="#bd4eff",
        emission_strength=2.6,
    )
    mat_gold = make_mat(
        "M_ShardGoldTrim",
        color="#f2be49",
        metallic=0.92,
        roughness=0.18,
        emission="#ffbf38",
        emission_strength=1.1,
    )
    mat_orbit = make_mat(
        "M_ShardOrbitEnergy",
        color="#4cf0ff",
        metallic=0.45,
        roughness=0.12,
        emission="#5cf4ff",
        emission_strength=2.8,
    )

    bm = bmesh.new()

    # 1. Multi-faceted double-terminated asymmetric crystal prism (Y in [-0.55, +0.55])
    n_sides = 6
    v_top = bm.verts.new(t2b(0.0, 0.55, 0.0))
    v_bot = bm.verts.new(t2b(0.0, -0.55, 0.0))

    ring_upper = []
    ring_waist = []
    ring_lower = []
    for i in range(n_sides):
        a = (2.0 * math.pi * i) / n_sides
        # Subtle faceted crystalline asymmetry
        scale_r = 1.08 if (i % 2 == 0) else 0.88
        ru = 0.16 * scale_r
        rw = 0.25 * scale_r
        rl = 0.14 * scale_r
        a_twist = a + 0.14
        ring_upper.append(bm.verts.new(t2b(math.cos(a) * ru, 0.24, math.sin(a) * ru)))
        ring_waist.append(bm.verts.new(t2b(math.cos(a_twist) * rw, 0.02, math.sin(a_twist) * rw)))
        ring_lower.append(bm.verts.new(t2b(math.cos(a) * rl, -0.24, math.sin(a) * rl)))

    for i in range(n_sides):
        j = (i + 1) % n_sides
        # Top spire facets
        bm.faces.new((v_top, ring_upper[j], ring_upper[i])).material_index = 0
        # Upper bevel facets
        bm.faces.new((ring_upper[i], ring_upper[j], ring_waist[j], ring_waist[i])).material_index = 0
        # Lower bevel facets
        bm.faces.new((ring_waist[i], ring_waist[j], ring_lower[j], ring_lower[i])).material_index = 0
        # Bottom point facets
        bm.faces.new((ring_lower[i], ring_lower[j], v_bot)).material_index = 0

    # 2. Three sculpted brushed-gold filigree collar fins hugging the crystal waist!
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + 0.25
        ca, sa = math.cos(a), math.sin(a)
        px, pz = -sa, ca
        fin_pts = [
            (ca * 0.22, 0.26, sa * 0.22),
            (ca * 0.34, 0.08, sa * 0.34),
            (ca * 0.24, -0.22, sa * 0.24),
            (ca * 0.16, -0.02, sa * 0.16),
        ]
        # Give each gold fin thin 3D faceted diamond thickness
        v_f = [bm.verts.new(t2b(x + px * 0.025, y, z + pz * 0.025)) for (x, y, z) in fin_pts]
        v_b = [bm.verts.new(t2b(x - px * 0.025, y, z - pz * 0.025)) for (x, y, z) in fin_pts]
        bm.faces.new(v_f).material_index = 1
        bm.faces.new(list(reversed(v_b))).material_index = 1
        for m in range(4):
            mn = (m + 1) % 4
            bm.faces.new((v_f[m], v_b[m], v_b[mn], v_f[mn])).material_index = 1

    # 3. Tilted Orbiting Energy Ring (radius = 0.48m, tilted 26 deg around X & 14 deg around Z)
    tilt_m = Euler((math.radians(26.0), math.radians(-14.0), 0.0), "XYZ").to_matrix()
    r_orb = 0.48
    n_omaj = 28
    # Diamond 4-sided cross section for crisp energy halo ring
    o_cross = [(0.036, 0.0), (0.0, 0.028), (-0.036, 0.0), (0.0, -0.028)]
    o_rings = []
    for i in range(n_omaj):
        a = (2.0 * math.pi * i) / n_omaj
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for (dr, dy) in o_cross:
            rr = r_orb + dr
            # Ring initially lies in Three.js XZ plane, then rotated by tilt_m
            pt_t = Vector((ca * rr, dy, sa * rr))
            pt_rot = tilt_m @ pt_t
            ring.append(bm.verts.new(t2b(pt_rot.x, pt_rot.y, pt_rot.z)))
        o_rings.append(ring)

    for i in range(n_omaj):
        j = (i + 1) % n_omaj
        for k in range(4):
            kn = (k + 1) % 4
            f = bm.faces.new((o_rings[i][k], o_rings[j][k], o_rings[j][kn], o_rings[i][kn]))
            # Alternate gold and glowing cyan facets for dimensional energy look!
            f.material_index = 1 if (k in (0, 2)) else 2

    # 4. Two tiny orbiting crystal satellite octahedrons riding on the ring!
    for ang_s in (0.0, math.pi):
        sat_center = tilt_m @ Vector((math.cos(ang_s) * r_orb, 0.0, math.sin(ang_s) * r_orb))
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.075)
        for v in res["verts"]:
            v.co = v.co + t2b(sat_center.x, sat_center.y, sat_center.z)
        vset = set(res["verts"])
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = 1

    finalize_bmesh_object("Collectible_RiftShard", bm, [mat_crystal, mat_gold, mat_orbit], smooth=False, uv_scale=2.0)


def main():
    clear_scene()
    build_gold_ring()
    build_rift_shard()
    export_glb("collectibles.glb")


if __name__ == "__main__":
    main()
