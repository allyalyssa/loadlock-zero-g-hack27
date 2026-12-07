import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
OUT = Path(__file__).resolve().parent / "anim"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


blue = material("saddle", (0.035, 0.19, 0.58), 0.3)
cyan = material("cradle", (0.02, 0.66, 0.71), 0.32)
steel = material("rail", (0.30, 0.36, 0.43), 0.42, 0.45)
device = material("sensor", (0.08, 0.095, 0.115), 0.42)


def import_part(filename, mat):
    bpy.ops.wm.stl_import(filepath=str(EXPORTS / filename))
    obj = bpy.context.object
    obj.data.materials.append(mat)
    return obj


def box(location, dims, mat, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = bevel
    mod.segments = 3
    obj.modifiers.new("normals", "WEIGHTED_NORMAL")
    return obj


saddle = import_part("rail_saddle.stl", blue)
cradle = import_part("sensor_cradle.stl", cyan)
rail = box((-12, 0, -12), (24, 110, 24), steel, 0.8)
sensor = box((26, 0, -11.5), (22, 20, 12), device, 1.2)


def area_light(name, location, energy, size):
    data = bpy.data.lights.new(name, "AREA")
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj.rotation_euler = (Vector((4, 0, -9)) - obj.location).to_track_quat("-Z", "Y").to_euler()


area_light("key", (65, -70, 100), 60000, 90)
area_light("rim", (-70, 35, 65), 45000, 75)
area_light("fill", (90, 60, -20), 12000, 60)

target = Vector((3, 0, -9))
pivot = bpy.data.objects.new("pivot", None)
bpy.context.collection.objects.link(pivot)
pivot.location = target
bpy.ops.object.camera_add(location=(98, -135, 88))
camera = bpy.context.object
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 128
camera.parent = pivot
camera.location = camera.location - target
scene = bpy.context.scene
scene.camera = camera

for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
scene.render.resolution_x = 1260
scene.render.resolution_y = 900
scene.render.fps = 30
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
try:
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
except AttributeError:
    pass
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.52, 0.62, 0.72, 1.0)
bg.inputs["Strength"].default_value = 0.75


def key(obj, frame, offset=(0, 0, 0)):
    obj.location = Vector(obj["home"]) + Vector(offset)
    obj.keyframe_insert("location", frame=frame)


for obj in (saddle, cradle, sensor):
    obj["home"] = tuple(obj.location)

key(saddle, 1, (0, 0, 70)); key(saddle, 30, (0, 0, 70)); key(saddle, 75)
key(cradle, 1, (0, 0, 140)); key(cradle, 82, (0, 0, 140)); key(cradle, 140)
key(sensor, 1, (0, 0, 170)); key(sensor, 142, (0, 0, 170)); key(sensor, 192)
pivot.rotation_euler = (0, 0, 0)
pivot.keyframe_insert("rotation_euler", frame=200)
pivot.rotation_euler = (0, 0, math.radians(40))
pivot.keyframe_insert("rotation_euler", frame=330)
scene.frame_start, scene.frame_end = 1, 330
if "--upto" in args:
    scene.frame_end = int(args[args.index("--upto") + 1])

OUT.mkdir(exist_ok=True)
if "--test" in args:
    for f in (100, 200, 330):
        scene.frame_set(f)
        scene.render.filepath = str(OUT / f"test_{f}.png")
        bpy.ops.render.render(write_still=True)
elif "--stills" in args:
    scene.frame_set(200)
    for obj in (saddle, cradle, sensor):
        obj.animation_data_clear()
    pivot.animation_data_clear()
    pivot.rotation_euler = (0, 0, 0)
    scene.render.filepath = str(OUT / "still_assembled.png")
    bpy.ops.render.render(write_still=True)
    cradle.location += Vector((24, 0, 16))
    sensor.location += Vector((24, 0, 16))
    camera.data.ortho_scale = 140
    scene.render.filepath = str(OUT / "still_exploded.png")
    bpy.ops.render.render(write_still=True)
    cradle.location -= Vector((24, 0, 16))
    sensor.location -= Vector((24, 0, 16))
    sensor.hide_render = True
    camera.parent = None
    camera.location = (66, 100, 130)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 118
    scene.render.filepath = str(OUT / "still_top.png")
    bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(OUT / "f_")
    bpy.ops.render.render(animation=True)
