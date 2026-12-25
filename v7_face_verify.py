"""Structural check: results\front_textured_v7_facerig.blend vs results\front_textured_v7_hair.blend.

Run: blender41 -b --factory-startup --python v7_face_verify.py -- <src.blend> <final.blend>
"""
import bpy, sys, os
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, FIN = argv[0], argv[1]


def _wsum(o):
    sums = [0.0] * len(o.vertex_groups)
    for v in o.data.vertices:
        for g in v.groups:
            sums[g.group] += g.weight
    return [round(x, 3) for x in sums]


def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    arm = bpy.data.objects["track00"]
    ob = bpy.data.objects["Mesh_0"]
    me = ob.data
    key = me.shape_keys
    n = len(me.vertices)
    kb = key.key_blocks
    co = {}
    for k in kb:
        a = np.empty(n * 3, np.float32); k.data.foreach_get("co", a); co[k.name] = a.copy()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg); m = ev.to_mesh()
    e = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", e); ev.to_mesh_clear()
    uva = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uva)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    out = {
        "co": co, "eval": e.copy(), "nverts": len(me.vertices), "npolys": len(me.polygons),
        "uv": uva.copy(), "mat_index": mi.copy(),
        "bones": {b.name: (tuple(round(x, 6) for x in b.head_local), tuple(round(x, 6) for x in b.tail_local),
                          b.parent.name if b.parent else None, b.use_deform) for b in arm.data.bones},
        "deform": sorted(b.name for b in arm.data.bones if b.use_deform),
        "pose": {pb.name: (tuple(round(x, 5) for x in pb.matrix.translation), tuple(round(x, 5) for x in pb.matrix.to_quaternion()))
                 for pb in arm.pose.bones},
        "vgroups": {o.name: ([(g.name, g.index) for g in o.vertex_groups], _wsum(o))
                    for o in bpy.data.objects if o.type == "MESH" and o.name in ("Hair", "HairCap", "Mesh_0")},
        "hair_stats": {o.name: (len(o.data.vertices), len(o.data.polygons), [mm.name for mm in o.data.materials],
                                [(md.type, getattr(md, "object", None).name if getattr(md, "object", None) else None) for md in o.modifiers])
                       for o in bpy.data.objects if o.name in ("Hair", "HairCap")},
        "obj_mats": [mm.name for mm in me.materials],
        "images": {i.name: tuple(i.size) for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")},
        "exec": getattr(bpy.app, "autoexec_fail", None),
    }
    return out


A = snapshot(SRC)
B = snapshot(FIN)
print("== ARMATURE ==")
print("bones: src %d -> final %d; added %s" % (len(A["bones"]), len(B["bones"]), sorted(set(B["bones"]) - set(A["bones"]))))
print("removed bones:", sorted(set(A["bones"]) - set(B["bones"])))
changed = [k for k in A["bones"] if k in B["bones"] and A["bones"][k] != B["bones"][k]]
print("original bones changed (head/tail/parent/deform):", changed)
print("deform bones: src %d -> final %d; identical: %s" % (len(A["deform"]), len(B["deform"]), A["deform"] == B["deform"]))
new_b = sorted(set(B["bones"]) - set(A["bones"]))
print("new bones parent/deform:", {k: (B["bones"][k][2], B["bones"][k][3]) for k in new_b})
chg = [k for k in A["pose"] if A["pose"][k] != B["pose"].get(k)]
print("original pose bones changed:", chg)

arm = bpy.data.objects["track00"]; ob = bpy.data.objects["Mesh_0"]; me = ob.data; key = me.shape_keys
print("== MESH_0 ==")
print("verts %d -> %d ; polys %d -> %d" % (A["nverts"], B["nverts"], A["npolys"], B["npolys"]))
print("materials:", A["obj_mats"], "->", B["obj_mats"])
miA, miB = A["mat_index"], B["mat_index"]
chg_polys = np.where(miA != miB)[0]
print("polys using new material slot:", int((miB > 0).sum()), "of", len(miB), "; min/max mat index", miB.min(), miB.max(),
      "; changed vs src:", len(chg_polys), "(all were slot 0 -> %d: %s)" % (miB.min(), bool((miB[chg_polys] == 1).all())))
print("UVs identical:", bool(np.array_equal(A["uv"], B["uv"])))
print("shape keys: src %d -> final %d" % (len(A["co"]), len(B["co"])))
raw_same = all(np.array_equal(A["co"][k], B["co"][k]) for k in A["co"] if not k.startswith("F_") and k != "Basis")
print("Basis + 72 raw targets byte-identical:", raw_same, "; Basis identical:", np.array_equal(A["co"]["Basis"], B["co"]["Basis"]))
fks = [k for k in B["co"] if k.startswith("F_")]
print("F_* keys:", len(fks), fks[:4], "...", fks[-2:])
print("evaluated neutral mesh max diff (src vs final, m): %.2e ; moved>0.2mm: %d"
      % (float(np.abs(A["eval"] - B["eval"]).max()), int((np.linalg.norm((A["eval"] - B["eval"]).reshape(-1, 3), axis=1) > 0.0002).sum())))

print("== HAIR ==")
for k in sorted(B["hair_stats"]):
    print(" ", k, "src", A["hair_stats"].get(k), "-> final", B["hair_stats"][k], "identical:", A["hair_stats"].get(k) == B["hair_stats"][k])
print("vertex groups identical (Hair/HairCap/Mesh_0):", A["vgroups"] == B["vgroups"])
for k in sorted(A["vgroups"]):
    if A["vgroups"][k] != B["vgroups"][k]:
        print("   DIFF", k, A["vgroups"][k], "->", B["vgroups"][k])
print("images identical:", A["images"] == B["images"], "| n images", len(A["images"]), len(B["images"]))
print("Auto-exec disabled on open (drivers must still work): autoexec_fail =", B["exec"])

print("== FACE RIG ==")
kb = key.key_blocks
act = key.animation_data.action if key.animation_data else None
print("shape-key action:", act.name if act else None, "| drivers:", len(key.animation_data.drivers),
      "| types:", sorted({d.driver.type for d in key.animation_data.drivers}), "| valid:", sum(d.driver.is_valid for d in key.animation_data.drivers))
print("all raw targets at 0:", all(abs(kb["target_%d" % i].value) < 1e-6 for i in range(72)))
print("all F_* at 0:", all(abs(kb[k].value) < 1e-6 for k in fks))
props = []
for pb in arm.pose.bones:
    if pb.name.startswith("FACIAL_"):
        props += [(pb.name, k, pb[k]) for k in pb.keys() if not k.startswith("_")]
print("custom props:", len(props), "non-zero:", sum(abs(v) > 1e-6 for _, _, v in props))
print("armature action:", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
print("bone collection 'Face Controls':", [b.name for b in arm.data.collections["Face Controls"].bones] if "Face Controls" in arm.data.collections else None)
print("texts:", [(t.name, t.use_module, len(t.as_string())) for t in bpy.data.texts])
# functional driver test: set a few props, evaluate
def ev():
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); m = e.to_mesh()
    a = np.empty(len(m.vertices) * 3, np.float64); m.vertices.foreach_get("co", a); e.to_mesh_clear(); return a.reshape(-1, 3)
r0 = ev(); ok = 0
for prop in ("smile", "open", "blink.L", "raise", "snarl"):
    bone = {"smile": "FACIAL_Mouth", "open": "FACIAL_Jaw", "blink.L": "FACIAL_Eyes", "raise": "FACIAL_Brows", "snarl": "FACIAL_Lips"}[prop]
    pb = arm.pose.bones[bone]; pb[prop] = 1.0; arm.update_tag(); bpy.context.view_layer.update()
    d = np.linalg.norm(ev() - r0, axis=1)
    act_keys = {k: round(kb[k].value, 2) for k in fks if abs(kb[k].value) > 1e-4}
    print("  %-8s -> moved %5d verts, max %5.1f mm, keys %s" % (prop, int((d > 0.0002).sum()), d.max() * 1000, act_keys))
    ok += int(d.max() > 0.001)
    pb[prop] = 0.0; arm.update_tag(); bpy.context.view_layer.update()
print("functional driver test:", ok, "/ 5")
# check none of the new F_* / raw keys write to hair or body: moved vertex indices must lie in the face region of Mesh_0
arm.pose.bones["FACIAL_Mouth"]["smile"] = 1.0; arm.update_tag(); bpy.context.view_layer.update()
d = np.linalg.norm(ev() - r0, axis=1); mv = d > 0.0002
R = r0.reshape(-1, 3)[mv]
print("smile moved region bbox: x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f] (face only)" % (R[:, 0].min(), R[:, 0].max(), R[:, 1].min(), R[:, 1].max(), R[:, 2].min(), R[:, 2].max()))
# ---- v8 extras: material slots, lash ribbons
miB = B["mat_index"]
print("v8 material slots:", B["obj_mats"], "| faces per slot:", {B["obj_mats"][i]: int((miB == i).sum()) for i in range(len(B["obj_mats"]))})
las = bpy.data.objects.get("FaceLashes")
if las is not None:
    lk = las.data.shape_keys
    ldr = lk.animation_data.drivers if lk.animation_data else []
    print("FaceLashes: verts %d faces %d materials %s bones/parent %s/%s keys %d drivers %d valid %d"
          % (len(las.data.vertices), len(las.data.polygons), [m.name for m in las.data.materials],
             las.parent.name if las.parent else None, las.parent_bone, len(lk.key_blocks), len(ldr), sum(d.driver.is_valid for d in ldr)))
else:
    print("FaceLashes: ABSENT")
print("VERIFY DONE")
