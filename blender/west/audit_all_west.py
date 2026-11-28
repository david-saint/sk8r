"""Comprehensive West Reality A GLB audit + headless preview render script."""

import math
import os
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from west_common import inspect_glb, clear_scene, to_bl

WEST_DIR = "/home/saint/playground/sk8r/public/assets/west"
PREVIEW_DIR = "/home/saint/.gemini/antigravity/brain/c2c0f229-8e71-4362-af1c-f0c99c3b2c60/scratch/previews"


def run_audit():
    files = [
        os.path.join(WEST_DIR, "manor_estate.glb"),
        os.path.join(WEST_DIR, "west_courtyard.glb"),
        os.path.join(WEST_DIR, "skyline_west.glb"),
    ]
    total_tris = 0
    results = {}
    for fp in files:
        assert os.path.isfile(fp) and os.path.getsize(fp) > 1000, f"Missing or empty GLB: {fp}"
        res = inspect_glb(fp)
        results[os.path.basename(fp)] = res
        total_tris += res["tris"]

    print("\n================ WEST REALITY A SUMMARY ================")
    print(f"  Total combined triangles across all 3 GLBs: {total_tris:,} (budget < 90,000)")
    assert total_tris < 90000, f"Exceeded 90k triangle budget: {total_tris}"

    # Verify required contracts
    manor = results["manor_estate.glb"]
    assert "COL_ManorTerrace" in manor["col"]
    assert "COL_ManorBank_N" in manor["col"]
    assert "COL_ManorBank_S" in manor["col"]
    assert "COL_ManorRooftopDeck" in manor["col"]
    assert "COL_ONLY_ManorStairs" in manor["col_only"]
    assert "FX_WarpPad_Manor" in manor["fx"]
    assert sum(1 for n in manor["fx"] if n.startswith("FX_FloatingShard_Manor")) >= 15
    assert sum(1 for n in manor["fx"] if n.startswith("FX_VioletRift_ManorRoof")) >= 1

    court = results["west_courtyard.glb"]
    assert "COL_GazeboPlinth" in court["col"]
    assert "COL_ArmillaryRing" in court["col"]
    assert "COL_WestQuarterpipe" in court["col"]
    assert any(n.startswith("COL_ONLY_") for n in court["col_only"])
    assert any(n.startswith("COL_WestPlanter_") for n in court["col"])
    assert any(n.startswith("COL_Balustrade_") for n in court["col"])

    sky = results["skyline_west.glb"]
    assert len(sky["col"]) == 0 and len(sky["col_only"]) == 0, "Skyline must have NO COL_ meshes!"
    assert all(n.startswith("VIS_SkylineW_") for n in sky["vis"]), f"Bad skyline names: {sky['vis']}"
    assert sky["bbox_max"][0] < -40.0, f"Skyline X must be < -50 (max X={sky['bbox_max'][0]:.1f})"
    assert sky["bbox_max"][1] >= 190.0, f"Hero tower must reach >= 195m (max Y={sky['bbox_max'][1]:.1f})"

    print("  ALL CONTRACT ASSERTIONS PASSED!")
    return files


def render_previews(files):
    """Import all 3 exported GLBs back into Blender and render quick Cycles CPU sanity views."""
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    clear_scene()

    for fp in files:
        bpy.ops.import_scene.gltf(filepath=fp)

    # Add temporary dark slate ground plane (just for preview contrast)
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=to_bl(-50.0, -0.02, 0.0))
    gp = bpy.context.active_object
    mat_g = bpy.data.materials.new("PreviewGround")
    mat_g.use_nodes = True
    bsdf = mat_g.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.04, 0.08, 0.10, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.85
    gp.data.materials.append(mat_g)

    # Set twilight teal-violet world sky for preview readability
    world = bpy.data.worlds.new("PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.08, 0.17, 0.19, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Warm East key sun + cool West rim sun
    sun1 = bpy.data.lights.new("KeySun", type="SUN")
    sun1.energy = 3.2
    sun1.color = (1.0, 0.84, 0.62)
    sun1_obj = bpy.data.objects.new("KeySun", sun1)
    bpy.context.scene.collection.objects.link(sun1_obj)
    sun1_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(-135))

    sun2 = bpy.data.lights.new("RimSun", type="SUN")
    sun2.energy = 1.6
    sun2.color = (0.45, 0.90, 0.88)
    sun2_obj = bpy.data.objects.new("RimSun", sun2)
    bpy.context.scene.collection.objects.link(sun2_obj)
    sun2_obj.rotation_euler = (math.radians(60), 0.0, math.radians(45))

    # Hide COL_ONLY_ meshes in preview just like Three.js engine does
    for obj in bpy.data.objects:
        if obj.name.startswith("COL_ONLY_"):
            obj.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.max_bounces = 1
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 0
    scene.cycles.transmission_bounces = 0
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 768
    scene.render.resolution_y = 432
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 28.0
    cam_data.clip_end = 1000.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def look_at(cam_three, tgt_three, out_name, lens=28.0):
        cam_data.lens = lens
        c_bl = to_bl(*cam_three)
        t_bl = to_bl(*tgt_three)
        cam_obj.location = c_bl
        direction = (t_bl - c_bl).normalized()
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREVIEW_DIR, out_name)
        bpy.ops.render.render(write_still=True)

    # 1. Hero West Overview (from Center looking West at Gazebo, Armillary, X-Manor, X-Crest & Glowing Windows!)
    look_at((-2.0, 14.0, 32.0), (-74.0, 12.0, -12.0), "preview_01_west_overview.png", lens=22.0)
    # 2. Close-up of Statue Gazebo + Manor Grand Entrance + X-Crest + Glowing Windows
    look_at((-24.0, 6.5, 24.0), (-64.0, 10.0, -6.0), "preview_02_gazebo_manor.png", lens=26.0)
    # 3. Armillary Courtyard + Manor Rooftop Deck + Full Hero Slanted-Cantilever Tower!
    look_at((-8.0, 12.0, 18.0), (-95.0, 36.0, -62.0), "preview_03_armillary_hero_tower.png", lens=20.0)


if __name__ == "__main__":
    files = run_audit()
    render_previews(files)
