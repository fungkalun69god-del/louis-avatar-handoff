"""Stage 2e rig close-up probe renders (hair hidden, 900x900 or 700x700).
Run: blender41 -b --factory-startup --python render_rig_probe.py -- <blend> <out_dir> [tag]
Renders: neutral front, neutral mouth zoom, smile, smile+open (0.5), laugh, surprise, jaw 0.75, 3q laugh.
"""
import bpy, os, math, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
TAG = argv[2] if len(argv) > 2 else "p"
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; arm = bpy.data.objects["track00"]; ob = bpy.data.objects["Mesh_0"]
os.makedirs(OUT, exist_ok=True)
sc.render.engine = "BLENDER_EEVEE"
for o in bpy.data.objects:
    if o.name in ("Hair", "HairCap"): o.hide_render = True
cd = bpy.data.cameras.new("PCam"); cam = bpy.data.objects.new("PCam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"
sc.eevee.taa_render_samples = 32; sc.render.image_settings.file_format = "PNG"
def aim(pos, tgt):
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
def clear():
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in list(pb.keys()):
                if not k.startswith("_") and isinstance(pb[k], (int, float)): pb[k] = 0.0
    arm.update_tag(); bpy.context.view_layer.update()
def apply(sets):
    clear()
    for b, p, v in sets: arm.pose.bones[b][p] = float(v)
    arm.update_tag(); bpy.context.view_layer.update()
M, B, E, L, J, P = "FACIAL_Mouth", "FACIAL_Brows", "FACIAL_Eyes", "FACIAL_Lips", "FACIAL_Jaw", "FACIAL_Presets"
def shot(name, sets, cam_kind="face", res=(900, 900)):
    apply(sets)
    if cam_kind == "face":
        cd.lens = 120; aim((0.0, -0.60, 1.625), (0.0, -0.060, 1.625))
    elif cam_kind == "mouth":
        cd.lens = 150; aim((0.0, -0.34, 1.565), (0.0, -0.050, 1.565))
    elif cam_kind == "mouthlow":
        cd.lens = 150; aim((0.0, -0.34, 1.565), (0.0, -0.050, 1.565))
    elif cam_kind == "eyes":
        cd.lens = 150; aim((0.0, -0.34, 1.652), (0.0, -0.045, 1.652))
    elif cam_kind == "3q":
        cd.lens = 120; a = math.radians(-32.0); D = 0.60
        aim((math.sin(a) * D, -0.060 - math.cos(a) * D, 1.625), (0.0, -0.060, 1.625))
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUT, f"{TAG}_{name}.png"); bpy.ops.render.render(write_still=True)
    print("SHOT", name, flush=True)

shot("neutral", [], "face")
shot("neutral_mouth", [], "mouth")
shot("smile", [(M, "smile", 1.0)], "face")
shot("smileopen", [(M, "smile", 0.75), (J, "open", 0.45), (E, "squint.L", 0.35), (E, "squint.R", 0.35)], "face")
shot("laugh", [(P, "laugh", 1.0)], "face")
shot("laugh_mouth", [(P, "laugh", 1.0)], "mouth")
shot("surprise", [(P, "surprise", 1.0)], "face")
shot("jaw75", [(J, "open", 0.75)], "mouth")
shot("open30_mouth", [(J, "open", 0.30)], "mouth")
shot("laugh_3q", [(P, "laugh", 1.0)], "3q")
shot("neutral_eyes", [], "eyes")
shot("smile_eyes", [(M, "smile", 0.8), (E, "squint.L", 0.45), (E, "squint.R", 0.40), (B, "raise.L", 0.1), (B, "raise.R", 0.1)], "eyes")
shot("blink", [(E, "blink.L", 1.0), (E, "blink.R", 1.0)], "eyes")
clear()
print("PROBE DONE", OUT)
