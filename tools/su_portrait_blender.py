"""A close-up portrait of Sú for the channel (profile picture / thumbnails).

    blender -b --python tools/su_portrait_blender.py -- <out.png> [size] [close|full]

Renders on a transparent background; tools/su_portrait.py puts it on the orange background.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "blender"))
import rbx_import  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
SIZE = int(args[1]) if len(args) > 1 else 1080
MODE = args[2] if len(args) > 2 else "close"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
R = scene.render
R.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
for attr, val in (("use_shadows", True), ("use_raytracing", True), ("use_fast_gi", True)):
    try:
        setattr(scene.eevee, attr, val)
    except Exception:
        pass
R.film_transparent = True
R.resolution_x = SIZE
R.resolution_y = SIZE if MODE == "close" else SIZE * 16 // 9
R.image_settings.file_format = "PNG"
R.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (1.0, 0.75, 0.5, 1)      # warm bounce from the orange background
bg.inputs["Strength"].default_value = 0.6

rig = rbx_import.import_avatar(os.path.join(ROOT, "assets", "avatars_classic", "su"), "su")
J = rig["joints"]
for side, s in (("Left Arm", -1), ("Right Arm", 1)):
    J[side].rotation_mode = "XYZ"
    J[side].rotation_euler = (math.radians(-10), math.radians(s * (62 if MODE == "close" else 25)), 0)
J["Head"].rotation_mode = "XYZ"
J["Head"].rotation_euler = (math.radians(4), math.radians(-11), math.radians(-12 if MODE == "close" else -6))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 50
if MODE == "close":
    cam.location, target = Vector((0.9, 4.9, 4.55)), Vector((0.0, 0.0, 4.65))
else:
    cam.data.sensor_fit = "VERTICAL"
    cam.location, target = Vector((3.6, 19.5, 3.4)), Vector((0.0, 0.0, 3.1))
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = (target - cam.location).to_track_quat("-Z", "Y")


def sun(energy, direction, angle=6.0, color=(1, 0.97, 0.92)):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy, ld.angle, ld.color = energy, math.radians(angle), color
    ob = bpy.data.objects.new("sun", ld)
    scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (-Vector(direction).normalized()).to_track_quat("-Z", "Y")


sun(2.6, (-0.8, 1.0, 1.1))                                  # key, from camera-left and above
sun(0.8, (1.0, 0.8, 0.2), 20, (1.0, 0.85, 0.7))              # warm fill
sun(3.0, (0.9, -1.0, 0.6), 3, (1.0, 0.9, 0.75))              # rim

R.filepath = OUT
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
