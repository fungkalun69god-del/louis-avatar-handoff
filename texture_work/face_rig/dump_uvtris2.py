"""Dump Mesh_0 UV triangles with UV, EVALUATED world positions and normals (armature pose + shape keys applied)
for direct atlas baking.
Run: blender41 -b --factory-startup --python dump_uvtris2.py -- <src.blend> <out.npz>"""
import bpy, sys, os
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects["Mesh_0"]; me = ob.data; uv = me.uv_layers.active.data
dg = bpy.context.evaluated_depsgraph_get(); obe = ob.evaluated_get(dg); mee = obe.data
me.calc_loop_triangles()
mw = np.array(obe.matrix_world, dtype=np.float64)
R = mw[:3, :3]; t = mw[:3, 3]
Nrm = np.linalg.inv(R).T
nt = len(me.loop_triangles)
tuv = np.zeros((nt, 3, 2), np.float32); tpos = np.zeros((nt, 3, 3), np.float32); tnrm = np.zeros((nt, 3, 3), np.float32)
tm = np.zeros(nt, np.int16); tz = np.zeros(nt, np.float32)
vco = np.array([v.co[:] for v in mee.vertices], np.float64)
vnr = np.array([v.normal[:] for v in mee.vertices], np.float64)
pmat = [p.material_index for p in me.polygons]
for i, lt in enumerate(me.loop_triangles):
    for k, li in enumerate(lt.loops):
        tuv[i, k] = uv[li].uv[:]
    vi = list(lt.vertices)
    P = vco[vi] @ R.T + t
    Nw = vnr[vi] @ Nrm.T; Nw /= np.maximum(np.linalg.norm(Nw, axis=1, keepdims=True), 1e-9)
    tpos[i] = P; tnrm[i] = Nw; tz[i] = P[:, 2].mean(); tm[i] = pmat[lt.polygon_index]
np.savez_compressed(OUT, tuv=tuv, tpos=tpos, tnrm=tnrm, tz=tz, tm=tm)
print("UVTRIS2", nt, "tris; skin", int((tm == 0).sum()), "head tris", int(((tm == 0) & (tz > 1.455)).sum()), "zmax", float(tz.max()))
