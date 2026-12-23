"""Diagnostic renders (900x900, exact landmark-diagnostic front camera, hair hidden) for ANY blend.
Run: blender41 -b --factory-startup --python rebuild_diag2.py -- <src.blend> <out_dir> [tag] [with_teeth]
Renders: neutral tex/clay, blink both/L, smile, smile+open, 3/4 L/R, side L/R, low angle.
Extra: optional side-by-side target/comparison handled elsewhere."""
import bpy, os, math, sys
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
TAG = argv[2] if len(argv) > 2 else "rb"
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
arm = bpy.data.objects["track00"]; ob = bpy.data.objects["Mesh_0"]; me = ob.data; key = me.shape_keys
os.makedirs(OUT, exist_ok=True)
sc.render.engine = "BLENDER_EEVEE"
for o in bpy.data.objects:
    if o.name in ("Hair", "HairCap"): o.hide_render = True
cd = bpy.data.cameras.new("DiagCam"); cam = bpy.data.objects.new("DiagCam", cd); sc.collection.objects.link(cam)
cd.lens = 120; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"
def aim(pos, tgt):
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam; sc.eevee.taa_render_samples = 32; sc.render.image_settings.file_format = "PNG"
sc.render.resolution_x = 900; sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
def setp(pose):
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in list(pb.keys()):
                if not k.startswith("_"): pb[k] = 0.0
    for b, p, v in pose: arm.pose.bones[b][p] = v
    arm.update_tag(); bpy.context.view_layer.update()
clay = bpy.data.materials.new("DiagClay"); clay.use_nodes = True
bs = clay.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value = (0.6, 0.6, 0.6, 1.0); bs.inputs["Roughness"].default_value = 0.7
me.materials.append(clay); CLAY = len(me.materials) - 1
orig = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", orig)
def matmode(clay_on):
    a = np.full(len(me.polygons), CLAY, np.int32) if clay_on else orig
    me.polygons.foreach_set("material_index", a); me.update()
aim((0.0, -0.060 - 0.62, 1.625), (0.0, -0.060, 1.625))
setp([])
for pose, ptag in [([], "neutral"), ([("FACIAL_Eyes", "blink.L", 1.0), ("FACIAL_Eyes", "blink.R", 1.0)], "blinkboth"),
                   ([("FACIAL_Eyes", "blink.L", 1.0)], "blinkL"), ([("FACIAL_Mouth", "smile", 1.0)], "smile"),
                   ([("FACIAL_Jaw", "open", 0.6), ("FACIAL_Mouth", "smile", 0.6)], "smileopen")]:
    setp(pose)
    for clay_on, ctag in [(False, "tex"), (True, "clay")]:
        matmode(clay_on); sc.render.filepath = os.path.join(OUT, f"{TAG}_{ptag}_{ctag}.png"); bpy.ops.render.render(write_still=True)
matmode(False); setp([])
for az, el, tag in [(-35.0, 0.0, "3qL"), (38.0, 0.0, "3qR"), (90.0, 0.0, "sideL"), (-90.0, 0.0, "sideR"), (0.0, -22.0, "low")]:
    a = math.radians(az); e = math.radians(el); D = 0.62
    pos = (math.sin(a) * D, -0.060 - math.cos(a) * math.cos(e) * D, 1.625 + math.sin(e) * D)
    aim(pos, (0.0, -0.060, 1.625)); setp([]); matmode(False)
    sc.render.filepath = os.path.join(OUT, f"{TAG}_neutral_{tag}_tex.png"); bpy.ops.render.render(write_still=True)
matmode(False); setp([])
print("DIAG2 DONE", OUT)
