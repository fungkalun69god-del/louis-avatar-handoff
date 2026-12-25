"""Verify + render the v7 face rig from a SAVED blend (end-to-end: pose-bone custom properties -> drivers -> F_* shape keys).

Run: blender41 -b --factory-startup --python v7_face_render.py -- <blend> <out_expr_dir> <out_look_dir>
"""
import bpy, os, sys, math, time
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, EXPR_DIR, LOOK_DIR = argv[0], argv[1], argv[2]
os.makedirs(EXPR_DIR, exist_ok=True); os.makedirs(LOOK_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
arm = bpy.data.objects["track00"]; ob = bpy.data.objects["Mesh_0"]; key = ob.data.shape_keys
print("REOPENED", SRC, "bones", len(arm.data.bones), "shape keys", len(key.key_blocks), "drivers", len(key.animation_data.drivers) if key.animation_data else 0)
print("drivers types:", sorted({d.driver.type for d in key.animation_data.drivers}), "valid:", sum(d.driver.is_valid for d in key.animation_data.drivers), "/", len(key.animation_data.drivers))
print("armature action:", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
print("texts:", [t.name for t in bpy.data.texts], "use_module:", [(t.name, t.use_module) for t in bpy.data.texts])

# ---------------------------------------------------------------- helpers
def ev_co():
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg); m = e.to_mesh()
    co = np.empty(len(m.vertices) * 3, np.float64); m.vertices.foreach_get("co", co); e.to_mesh_clear()
    return co.reshape(-1, 3)
def ev_keys():
    dg = bpy.context.evaluated_depsgraph_get()
    ek = ob.evaluated_get(dg).data.shape_keys.key_blocks
    return {k.name: k.value for k in ek if k.name.startswith("F_") and abs(k.value) > 1e-4}
def apply(sets):
    for bone, prop, val in sets:
        arm.pose.bones[bone][prop] = float(val)
    arm.update_tag(); bpy.context.view_layer.update()
def clear():
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in pb.keys():
                if not k.startswith("_") and isinstance(pb[k], (int, float)):
                    pb[k] = 0.0
    arm.update_tag(); bpy.context.view_layer.update()

clear()
rest = ev_co()
print("neutral bbox", rest.min(0).round(4), rest.max(0).round(4))
# quick driver sanity on the reopened file
apply([("FACIAL_Mouth", "smile", 1.0)])
d = np.linalg.norm(ev_co() - rest, axis=1)
print("reopen driver test: smile=1 -> moved", int((d > 0.0002).sum()), "max %.1f mm; active F keys %s" % (d.max() * 1000, ev_keys()))
clear()

# ---------------------------------------------------------------- scene setup for renders
try: sc.render.engine = "BLENDER_EEVEE"
except Exception: sc.render.engine = "BLENDER_EEVEE_NEXT"
hair = [bpy.data.objects.get("Hair"), bpy.data.objects.get("HairCap")]
cd = bpy.data.cameras.new("FaceCam"); cam = bpy.data.objects.new("FaceCam", cd); sc.collection.objects.link(cam)
cd.lens = 110; cd.sensor_width = 36
def aim(pos, tgt):
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
def orbit(az_deg, D, tz, y0=-0.060):
    a = math.radians(az_deg)
    return (math.sin(a) * D, y0 - math.cos(a) * D + 0.0, tz)
sc.camera = cam
try: sc.eevee.taa_render_samples = 24
except Exception: pass
sc.render.image_settings.file_format = "PNG"

M = "FACIAL_Mouth"; B = "FACIAL_Brows"; E = "FACIAL_Eyes"; L = "FACIAL_Lips"; J = "FACIAL_Jaw"; P = "FACIAL_Presets"
EXPRS = [
    ("01_neutral", []),
    ("02_blink_L", [(E, "blink.L", 1.0)]),
    ("03_blink_R", [(E, "blink.R", 1.0)]),
    ("04_blink_both", [(E, "blink.L", 1.0), (E, "blink.R", 1.0)]),
    ("05_squint_both", [(E, "squint.L", 1.0), (E, "squint.R", 1.0)]),
    ("06_browRaise", [(B, "raise", 1.0)]),
    ("07_browRaise_L", [(B, "raise.L", 1.0)]),
    ("08_browInnerUp", [(B, "innerUp", 1.0)]),
    ("09_browDown", [(B, "down", 1.0)]),
    ("10_smile", [(M, "smile", 1.0)]),
    ("11_smile_L", [(M, "smile.L", 1.0)]),
    ("12_smile_R", [(M, "smile.R", 1.0)]),
    ("13_smirk_L", [(M, "smirk.L", 1.0)]),
    ("14_smirk_R", [(M, "smirk.R", 1.0)]),
    ("15_frown", [(M, "frown", 1.0)]),
    ("16_frownDeep", [(M, "frownDeep", 1.0)]),
    ("17_pucker", [(M, "pucker", 1.0)]),
    ("18_warp_L", [(M, "warp.L", 1.0)]),
    ("19_warp_R", [(M, "warp.R", 1.0)]),
    ("20_jawOpen", [(J, "open", 1.0)]),
    ("21_lipPress", [(L, "press", 1.0)]),
    ("22_upperLip_L", [(L, "upperLip.L", 1.0)]),
    ("23_lowerLip_down", [(L, "lowerLip.down", 1.0)]),
    ("24_snarl", [(L, "snarl", 1.0)]),
    ("25_snarl_L", [(L, "snarl.L", 1.0)]),
    ("26_laugh", [(P, "laugh", 1.0)]),
    ("27_surprise", [(P, "surprise", 1.0)]),
    ("28_angry", [(P, "angry", 1.0)]),
    ("29_sad", [(P, "sad", 1.0)]),
    ("30_disgust", [(P, "disgust", 1.0)]),
    ("31_mix_smile_soft", [(M, "smile.L", 0.78), (M, "smile.R", 0.80), (M, "cheek.L", 0.58), (M, "cheek.R", 0.58), (E, "squint.L", 0.40), (E, "squint.R", 0.40), (M, "dimple.L", 0.30), (M, "dimple.R", 0.30), (L, "press", 0.15), (J, "open", 0.06)]),
    ("32_mix_wink_smirk", [(E, "blink.R", 0.95), (M, "cheek.R", 0.92), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 1.00), (M, "smile.L", 0.35), (M, "cheek.L", 0.52), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]),
    ("33_mix_annoyed", [(B, "down", 0.8), (M, "frown", 0.7), (L, "press", 0.5), (M, "warp.L", 0.3)]),
    ("34_mix_smile_open", [(M, "smile.L", 0.92), (M, "smile.R", 0.95), (M, "cheek.L", 0.72), (M, "cheek.R", 0.72), (E, "squint.L", 0.62), (E, "squint.R", 0.62), (M, "dimple.L", 0.28), (M, "dimple.R", 0.28), (L, "upperLip.L", 0.36), (L, "upperLip.R", 0.36), (L, "lowerLip.down", 0.18), (J, "open", 0.36)]),
]
WINK_SMIRK = [(E, "blink.R", 0.95), (M, "cheek.R", 0.92), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 1.00), (M, "smile.L", 0.35), (M, "cheek.L", 0.52), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]

# ---- expression close-ups (hair hidden so brows / lids are fully visible)
for h in hair:
    if h: h.hide_render = True
D, TZ, TGT = 0.74, 1.60, (0.0, -0.060, 1.590)
aim(orbit(0.0, D, TZ), TGT)
sc.render.resolution_x = 400; sc.render.resolution_y = 440
for name, sets in EXPRS:
    clear(); apply(sets)
    sc.render.filepath = os.path.join(EXPR_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    if name in ("02_blink_L", "10_smile", "26_laugh", "27_surprise", "34_mix_smile_open"):
        print("  ", name, "-> active F keys", ev_keys())
clear()

# ---- 3/4 view of a few
aim(orbit(-32.0, D, TZ), TGT)
for name, sets in [("35_3q_smile", [(M, "smile", 1.0)]), ("36_3q_laugh", [(P, "laugh", 1.0)]), ("37_3q_surprise", [(P, "surprise", 1.0)]), ("38_3q_jawOpen", [(J, "open", 0.8)])]:
    clear(); apply(sets)
    sc.render.filepath = os.path.join(EXPR_DIR, name + ".png"); bpy.ops.render.render(write_still=True)
clear()

# ---- beauty renders WITH hair (look-dev / previews)
for h in hair:
    if h: h.hide_render = False
cd.lens = 85; D2 = 0.98
def orbit2(az_deg):
    a = math.radians(az_deg)
    return (math.sin(a) * D2, -0.02 - math.cos(a) * D2, 1.66)
for name, sets, az in [("face_rig_neutral", [], 0.0), ("face_rig_smile", [(M, "smile", 1.0)], 0.0), ("face_rig_laugh", [(P, "laugh", 1.0)], 0.0),
                       ("face_rig_surprise", [(P, "surprise", 1.0)], -18.0), ("face_rig_angry", [(P, "angry", 1.0)], 18.0),
                       ("face_rig_wink_smirk", WINK_SMIRK, 0.0)]:
    clear(); apply(sets)
    aim(orbit2(az), (0.0, -0.02, 1.635))
    sc.render.resolution_x = 760; sc.render.resolution_y = 860
    sc.render.filepath = os.path.join(LOOK_DIR, name + ".png"); bpy.ops.render.render(write_still=True)
clear()

# ---------------------------------------------------------------- embedded panel text test
txt = bpy.data.texts.get("face_rig_panel.py")
if txt:
    g = {"__name__": "__main__"}
    try:
        exec(compile(txt.as_string(), "face_rig_panel.py", "exec"), g)
        print("panel script executed; Panel registered:", "FACERIG_PT_panel" in dir(bpy.types), "| Grid groups:", [b for b, _ in g["GRID"]])
        arm.pose.bones[M]["smile"] = 0.5; arm.pose.bones[E]["blink.L"] = 1.0
        r = bpy.ops.facerig.key_all()
        act = arm.animation_data.action if arm.animation_data else None
        print("facerig.key_all ->", r, "action:", act.name if act else None, "fcurves:", len(act.fcurves) if act else 0,
              [fc.data_path for fc in act.fcurves][:4] if act else None)
        # rewind: clear the test keyframes so nothing lingers
        if arm.animation_data:
            arm.animation_data_clear()
        r = bpy.ops.facerig.reset()
        print("facerig.reset ->", r, "smile now", arm.pose.bones[M]["smile"])
    except Exception as e:
        import traceback; traceback.print_exc(); print("PANEL TEST FAILED", e)
else:
    print("no panel text block")
print("RENDER DONE")
