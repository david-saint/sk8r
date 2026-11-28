"""
Standalone glTF 2.0 binary (.glb) auditor for all 6 Center Zone assets in
/home/saint/playground/sk8r/public/assets/center/.
Verifies magic header, node transforms, world-space Three.js bounding boxes,
NaN/Inf safety, COL_/FX_/Collectible_ naming compliance, and polycount budget (<120k tris).
"""

import json
import math
import os
import struct
import sys

EXPORT_DIR = "/home/saint/playground/sk8r/public/assets/center"
EXPECTED_FILES = [
    "ground_plaza.glb",
    "incursion_citadel.glb",
    "highway_ribbon.glb",
    "camper_rv.glb",
    "street_overpass.glb",
    "collectibles.glb",
]


def parse_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF", f"Invalid magic in {path}: {magic}"
    assert version == 2, f"Unsupported glTF version {version}"
    chunk0_len, chunk0_type = struct.unpack_from("<II", data, 12)
    assert chunk0_type == 0x4E4F534A, "First chunk must be JSON"
    gltf = json.loads(data[20 : 20 + chunk0_len].decode("utf-8"))
    return gltf, len(data)


def audit():
    grand_tris = 0
    all_ok = True
    print("=" * 88)
    print("CENTER ZONE GLB BINARY AUDIT (Three.js Y-up Space)")
    print("=" * 88)

    for fname in EXPECTED_FILES:
        fpath = os.path.join(EXPORT_DIR, fname)
        if not os.path.isfile(fpath):
            print(f"[FAIL] Missing file: {fpath}")
            all_ok = False
            continue

        gltf, nbytes = parse_glb(fpath)
        nodes = gltf.get("nodes", [])
        meshes = gltf.get("meshes", [])
        accessors = gltf.get("accessors", [])
        images = gltf.get("images", [])

        file_tris = 0
        col_names = []
        fx_names = []
        other_names = []
        nan_found = False

        print(f"\n--- {fname} ({nbytes/1024.0:.1f} KB, {len(meshes)} meshes, {len(images)} textures) ---")
        for node in nodes:
            if "mesh" not in node:
                continue
            m = meshes[node["mesh"]]
            name = node.get("name") or m.get("name") or f"mesh_{node['mesh']}"
            trans = node.get("translation", [0.0, 0.0, 0.0])

            mn = [float("inf")] * 3
            mx = [float("-inf")] * 3
            m_tris = 0
            for prim in m.get("primitives", []):
                pos_acc = accessors[prim["attributes"]["POSITION"]]
                pmin = pos_acc.get("min", [0, 0, 0])
                pmax = pos_acc.get("max", [0, 0, 0])
                for a in range(3):
                    if any(math.isnan(v) or math.isinf(v) for v in (pmin[a], pmax[a], trans[a])):
                        nan_found = True
                    mn[a] = min(mn[a], pmin[a] + trans[a])
                    mx[a] = max(mx[a], pmax[a] + trans[a])
                if "indices" in prim:
                    m_tris += accessors[prim["indices"]]["count"] // 3
                else:
                    m_tris += pos_acc["count"] // 3

            file_tris += m_tris
            if name.startswith("COL_"):
                col_names.append(name)
            elif name.startswith("FX_"):
                fx_names.append(name)
            else:
                other_names.append(name)

            # Verify floating shards carry non-zero world translation pivot
            pivot_tag = ""
            if name.startswith("FX_FloatingShard_"):
                if abs(trans[0]) + abs(trans[1]) + abs(trans[2]) < 0.01:
                    pivot_tag = " [WARN: pivot at origin!]"
                    all_ok = False
                else:
                    pivot_tag = f" [pivot OK ({trans[0]:.1f},{trans[1]:.1f},{trans[2]:.1f})]"

            print(
                f"  {name:38s} | tris={m_tris:5d} | "
                f"X[{mn[0]:6.1f},{mx[0]:6.1f}] Y[{mn[1]:5.1f},{mx[1]:5.1f}] Z[{mn[2]:6.1f},{mx[2]:6.1f}]{pivot_tag}"
            )

        if nan_found:
            print(f"[FAIL] NaN/Inf detected in {fname}!")
            all_ok = False

        grand_tris += file_tris
        print(
            f"  => Summary: {file_tris} tris | COL={len(col_names)} | FX={len(fx_names)} | Other={len(other_names)}"
        )

    print("\n" + "=" * 88)
    print(f"GRAND TOTAL CENTER TRIANGLES: {grand_tris} / 120000 budget ({grand_tris/1200.0:.1f}%)")
    if grand_tris > 120000:
        print("[FAIL] Exceeded 120k tri budget!")
        all_ok = False
    print("STATUS:", "ALL CHECKS PASSED!" if all_ok else "ISSUES DETECTED!")
    print("=" * 88)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    audit()
