import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
OUT = Path(__file__).resolve().parent / "warehouse"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
random.seed(7)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, roughness=0.5, metallic=0.0, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat


blue = material("saddle", (0.035, 0.19, 0.58), 0.3)
cyan = material("cradle", (0.02, 0.66, 0.71), 0.32)
beam = material("beam", (0.85, 0.32, 0.04), 0.45, 0.2)
upright = material("upright", (0.06, 0.12, 0.26), 0.45, 0.3)
deck = material("deck", (0.42, 0.44, 0.46), 0.6, 0.6)
floor = material("floor", (0.30, 0.31, 0.33), 0.75)
wall = material("wall", (0.14, 0.17, 0.22), 0.9)
stripe = material("stripe", (0.85, 0.7, 0.05), 0.6)
device = material("sensor", (0.08, 0.095, 0.115), 0.42)
led = material("led", (0.1, 1.0, 0.3), 0.3, emission=(0.1, 1.0, 0.35), strength=40)
screen = material("screen", (0.05, 0.3, 0.35), 0.2, emission=(0.2, 0.9, 1.0), strength=3)
panel = material("panel", (1, 1, 1), 0.5, emission=(1.0, 0.95, 0.85), strength=12)
cardboard = [material(f"box{i}", c, 0.85) for i, c in enumerate([(0.55, 0.38, 0.2), (0.62, 0.45, 0.26), (0.48, 0.33, 0.18)])]


def box(location, dims, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj


def import_part(filename, mat):
    bpy.ops.wm.stl_import(filepath=str(EXPORTS / filename))
    obj = bpy.context.object
    obj.data.materials.append(mat)
    return obj


FLOOR = -1212
LEVELS = [FLOOR + 140, -12, 588]
TOP = 612


def unit(front_x, y0, sign, hero=False):
    back_x = front_x - sign * 588
    for x in (front_x, back_x):
        for y in (y0 - 910, y0 + 910):
            box((x, y, (FLOOR + TOP) / 2), (40, 40, TOP - FLOOR), upright, 2)
    for z in LEVELS:
        for x in (front_x, back_x):
            if not (hero and x == front_x and z == -12):
                box((x, y0, z), (24, 1800, 24), beam, 1.5)
        dx = (front_x + back_x) / 2
        box((dx, y0, z + 12 - 2 - 6), (548, 1800, 12), deck)
        y = y0 - 860
        while y < y0 + 860:
            w = random.uniform(240, 420)
            if y + w > y0 + 880:
                break
            skip = hero and z == -12 and abs(y + w / 2 - y0) < 260
            if not skip and random.random() < 0.85:
                h = random.uniform(180, 420) if z != LEVELS[-1] else random.uniform(160, 360)
                d = random.uniform(380, 520)
                box((front_x - sign * (40 + d / 2), y + w / 2, z + 4 + h / 2), (d, w - 14, h), random.choice(cardboard), 3)
            y += w


for k in (-2, -1, 0, 1, 2):
    unit(-12, k * 1840, 1, hero=(k == 0))
    unit(3000, k * 1840 + 600, -1)
box((-12, 0, -12), (24, 1800, 24), beam, 1.5)
box((0, 0, FLOOR - 5), (30000, 30000, 10), floor)
box((-1400, 0, 1500), (40, 30000, 6000), wall)
for x in (380, 2620):
    box((x, 0, FLOOR + 1), (60, 30000, 2), stripe)
for y in range(-6000, 6001, 2400):
    box((1500, y, 3600), (300, 1400, 20), panel)

saddle = import_part("rail_saddle.stl", blue)
cradle = import_part("sensor_cradle.stl", cyan)
sensor = box((26, 0, -11.5), (22, 20, 12), device, 1.2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.3, location=(37.2, -5, -8))
bpy.context.object.data.materials.append(led)
box((37.1, 3, -10.5), (0.6, 9, 5), screen)

sun_data = bpy.data.lights.new("sun", "SUN")
sun = bpy.data.objects.new("sun", sun_data)
bpy.context.collection.objects.link(sun)
sun_data.energy = 3.2
sun_data.angle = 0.2
sun.rotation_euler = Vector((-1.0, 0.6, -1.6)).to_track_quat("-Z", "Y").to_euler()


def area_light(name, location, energy, size, target):
    data = bpy.data.lights.new(name, "AREA")
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


area_light("key", (140, -110, 120), 45000, 90, (15, 0, -15))
area_light("rim", (-60, 120, 90), 20000, 70, (15, 0, -15))
area_light("aisle", (1500, -800, 2500), 9e6, 1500, (800, 0, FLOOR))

look = bpy.data.objects.new("look", None)
bpy.context.collection.objects.link(look)
bpy.ops.object.camera_add(location=(2700, -2200, 420))
camera = bpy.context.object
camera.data.lens = 26
camera.data.clip_start = 1
camera.data.clip_end = 60000
con = camera.constraints.new("TRACK_TO")
con.target = look
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"
scene = bpy.context.scene
scene.camera = camera


def shot(frame, cam, target, lens):
    camera.location = cam
    camera.keyframe_insert("location", frame=frame)
    look.location = target
    look.keyframe_insert("location", frame=frame)
    camera.data.lens = lens
    camera.data.keyframe_insert("lens", frame=frame)


shot(1, (2700, -2200, 420), (-300, 300, -500), 26)
shot(40, (2650, -2150, 400), (-300, 300, -500), 26)
shot(250, (205, -135, 85), (6, -21, -20), 40)
shot(330, (190, -150, 70), (8, -23, -20), 40)

for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
try:
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
    scene.eevee.taa_render_samples = 24
except AttributeError:
    pass
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.fps = 30
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.06, 0.07, 0.09, 1.0)
bg.inputs["Strength"].default_value = 1.0
scene.frame_start, scene.frame_end = 1, 330

OUT.mkdir(exist_ok=True)
if "--test" in args:
    for f in (330,):
        scene.frame_set(f)
        scene.render.filepath = str(OUT / f"test_{f}.jpg")
        bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(OUT / "w_")
    scene.render.use_overwrite = False
    bpy.ops.render.render(animation=True)
