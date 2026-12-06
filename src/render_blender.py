"""Render the exact STL exports in Blender (rail and sensor are visual aids)."""

from pathlib import Path
import sys
import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
RENDERS = ROOT / "renders"
RENDERS.mkdir(exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


blue = material("LoadLock saddle / PETG concept", (0.035, 0.19, 0.58), 0.3)
cyan = material("Removable cradle / PETG concept", (0.02, 0.66, 0.71), 0.32)
steel = material("Reference rail, not printed", (0.30, 0.36, 0.43), 0.42, 0.45)
device = material("Sample device, not printed", (0.08, 0.095, 0.115), 0.42)


def import_part(filename, name, mat):
    bpy.ops.wm.stl_import(filepath=str(EXPORTS / filename))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = False
    return obj


saddle = import_part("rail_saddle.stl", "Printed rail saddle", blue)
cradle = import_part("sensor_cradle.stl", "Printed sensor cradle", cyan)

bpy.ops.mesh.primitive_cube_add(size=1, location=(-12, 0, -12))
rail = bpy.context.object
rail.name = "24 mm square rack rail - reference only"
rail.dimensions = (24, 78, 24)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
rail.data.materials.append(steel)
mod = rail.modifiers.new("Soft reference edges", "BEVEL")
mod.width = 0.8
mod.segments = 3
rail.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

bpy.ops.mesh.primitive_cube_add(size=1, location=(26, 0, -11.5))
sensor = bpy.context.object
sensor.name = "Sample sensor - reference only"
sensor.dimensions = (22, 20, 12)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
sensor.data.materials.append(device)
mod = sensor.modifiers.new("Rounded housing", "BEVEL")
mod.width = 1.2
mod.segments = 4
sensor.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")


def area_light(name, location, energy, size):
    data = bpy.data.lights.new(name, "AREA")
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    direction = Vector((4, 0, -9)) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


area_light("Large softbox", (65, -70, 100), 60000, 90)
area_light("Rim light", (-70, 35, 65), 45000, 75)

bpy.ops.object.camera_add(location=(98, -135, 88))
camera = bpy.context.object
camera.name = "Isometric camera"
target = Vector((3, 0, -9))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 113
bpy.context.scene.camera = camera

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1400
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.52, 0.62, 0.72, 1.0)
background.inputs["Strength"].default_value = 0.75
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"


def render(filename):
    scene.render.filepath = str(RENDERS / filename)
    bpy.ops.render.render(write_still=True)


if "--top-only" in sys.argv:
    # Useful when memory is limited: render just the additional angle without
    # rerendering the established gallery. Avoid OIDN's large memory buffer.
    scene.cycles.use_denoising = False
    scene.cycles.samples = 64
    sensor.hide_render = True
    camera.location = (66, 100, 130)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 112
    render("assembly_top.png")
    sys.exit(0)

render("assembly.png")

# A distinct top-side angle reveals the tray geometry and air vents. Hide the
# sample sensor in this view so it does not cover the printed load shelf.
sensor.hide_render = True
camera.location = (66, 100, 130)
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.ortho_scale = 112
render("assembly_top.png")
sensor.hide_render = False
camera.location = (98, -135, 88)
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()

# Exploded view: move the cradle and sample device together; the rail and
# saddle stay in the installed position so the dovetail connection is clear.
cradle.location += Vector((24, 0, 16))
sensor.location += Vector((24, 0, 16))
camera.data.ortho_scale = 135
render("exploded.png")

sensor.hide_render = True
rail.hide_render = True
cradle.hide_render = True
camera.data.ortho_scale = 80
camera.location = (80, -100, 65)
camera.rotation_euler = (Vector((-8, 0, -10)) - camera.location).to_track_quat("-Z", "Y").to_euler()
render("rail_saddle.png")

saddle.hide_render = True
cradle.hide_render = False
cradle.location = (0, 0, 0)
camera.rotation_euler = (Vector((23, 0, -8)) - camera.location).to_track_quat("-Z", "Y").to_euler()
render("sensor_cradle.png")
