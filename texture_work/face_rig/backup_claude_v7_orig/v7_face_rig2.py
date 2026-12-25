"""Stage 2e face rig builder v2 (Blender 4.1 headless).

Rebuilds the facial rig on top of a Stage 2d/2e blend (W3/W4 geometry, 72 raw targets):
  * removes old F_* keys / FACIAL_* bones / mouth-interior slot / old inner-mouth objects (idempotent),
  * builds the real-Louis F_* controls + composite presets from face_expr_spec2.json,
  * MouthInterior dark material on the hidden lip-pocket walls,
  * real inner-mouth geometry: FaceTeethUpper (teeth+gums, head bone), FaceTeethLower (teeth+gums, jaw
    helper bone FACIAL_JawMove), FaceTongue (2-bone chain FACIAL_TongueA -> FACIAL_TongueB under JawMove),
  * control bones FACIAL_Presets/Brows/Eyes/Mouth/Lips/Jaw with custom-prop sliders/drivers,
  * jaw helper rotation driven by F_jawOpen (simple expression, no Python needed at runtime),
  * embedded face_rig_panel.py UI panel.

Run: blender41 -b --factory-startup --python v7_face_rig2.py -- <src.blend> <spec.json> <out.blend>
"""
import bpy, bmesh, os, sys, json, math, time
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, SPEC, OUT = argv[0], argv[1], argv[2]
spec = json.load(open(SPEC, encoding="utf-8"))
KEYSPEC, GROUPS, UIMETA = spec["keys"], spec["groups"], spec.get("ui", {})

JAW_THETA_PER_UNIT = 0.43          # rad of jaw helper rotation per 1.0 raw t24 (hard max 0.75 -> 18.5 deg)
JAW_PIVOT = Vector((0.0, 0.004, 1.616))   # world TMJ centre (m)
TONGUE_A_HEAD = Vector((0.003, -0.036, 1.5695))
TONGUE_B_HEAD = Vector((0.003, -0.045, 1.5700))
X_COL, Y_COL, LEN = 0.175, -0.300, 0.032

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
arm = bpy.data.objects["track00"]
mesh_ob = bpy.data.objects["Mesh_0"]
me = mesh_ob.data
key = me.shape_keys
print("opened", SRC, "| bones", len(arm.data.bones), "| keys", len(key.key_blocks), "| verts", len(me.vertices))

# =====================================================================================
# 0. clean previous rig / inner-mouth additions (keep Basis + target_* raw keys)
# =====================================================================================
if key.animation_data:
    key.animation_data_clear()
removed = []
for kb in list(key.key_blocks):
    if kb.name.startswith("F_"):
        removed.append(kb.name); mesh_ob.shape_key_remove(kb)
print("removed old F_* keys:", len(removed))
for p in me.polygons:
    p.material_index = 0
while len(me.materials) > 1:   # slot 0 = AvatarDiffuse (skin), keep it
    me.materials.pop(index=len(me.materials) - 1)
assert len(me.materials) == 1 and me.materials[0].name != "MouthInterior", "skin material missing in slot 0"
for mn in ("MouthInterior", "MouthGap", "TeethIvory", "Gums", "Tongue"):
    m = bpy.data.materials.get(mn)
    if m is not None:
        bpy.data.materials.remove(m)
for on in ("FACIAL_widget_ring", "FaceTeethUpper", "FaceTeethLower", "FaceTongue"):
    o = bpy.data.objects.get(on)
    if o is not None:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.cameras).remove(d)
coll = bpy.data.collections.get("FaceRigWidgets")
if coll is not None:
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(coll)
txt = bpy.data.texts.get("face_rig_panel.py")
if txt is not None:
    bpy.data.texts.remove(txt)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = arm
for o in bpy.context.view_layer.objects:
    o.select_set(o == arm)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
for b in list(eb):
    if b.name.startswith("FACIAL_"):
        eb.remove(b)
bpy.ops.object.mode_set(mode="OBJECT")
for c in list(arm.data.collections):
    if c.name == "Face Controls":
        arm.data.collections.remove(c)
for pb in arm.pose.bones:
    for k in list(pb.keys()):
        if not k.startswith("_"):
            try: del pb[k]
            except Exception: pass
bpy.context.view_layer.update()
print("cleaned: bones", len(arm.data.bones), "keys", len(key.key_blocks))

kb = key.key_blocks
raw = {}
n = len(me.vertices)
B = np.empty(n * 3, np.float64); kb[0].data.foreach_get("co", B); B = B.reshape(-1, 3)
for k in kb[1:]:
    c = np.empty(n * 3, np.float64); k.data.foreach_get("co", c); c = c.reshape(-1, 3)
    raw[k.name] = c - B
print("raw targets:", len(raw), "first", list(raw)[0], "last", list(raw)[-1])
assert all(("target_" + t[1:]) in raw for ws in KEYSPEC.values() for t in ws),"missing raw target"

# =====================================================================================
# 1. expression shape keys (controls + composite presets)
# =====================================================================================
for name, ws in KEYSPEC.items():
    delta = np.zeros_like(B)
    for tag, w in ws.items():
        delta += float(w) * raw["target_" + tag[1:]]
    nk = mesh_ob.shape_key_add(name=name, from_mix=False)
    nk.relative_key = kb[0]
    nk.data.foreach_set("co", (B + delta).reshape(-1).astype(np.float32))
    nk.value = 0.0; nk.slider_min = 0.0; nk.slider_max = 1.0
    mag = np.linalg.norm(delta, axis=1)
print("built F_* keys:", len(KEYSPEC), "| total keys now", len(key.key_blocks))
kb = key.key_blocks

# =====================================================================================
# 2. MouthInterior on hidden lip-pocket faces (+ keep pocket info)
# =====================================================================================
from mathutils.bvhtree import BVHTree
tris = []
for p in me.polygons:
    vs = list(p.vertices)
    for i in range(1, len(vs) - 1):
        tris.append((vs[0], vs[i], vs[i + 1]))
bvh = BVHTree.FromPolygons([tuple(v) for v in B], tris, all_triangles=True)
cand = np.where((B[:, 2] > 1.470) & (B[:, 2] < 1.575) & (np.abs(B[:, 0]) < 0.060) & (B[:, 1] < -0.07))[0]
hid = np.zeros(n, bool)
for i in cand:
    v = B[i]; o = Vector((v[0], -0.5, v[2])); d = Vector(v) - o; L = d.length; d.normalize()
    if bvh.ray_cast(o, d, L - 1e-4)[0] is not None:
        hid[i] = True
cav = [p.index for p in me.polygons if all(hid[v] for v in p.vertices)]
assert len(cav) > 100, "pocket faces not found: %d" % len(cav)
m_mi = bpy.data.materials.new("MouthInterior"); m_mi.use_nodes = True
bs = m_mi.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.050, 0.014, 0.012, 1.0)
bs.inputs["Roughness"].default_value = 0.72
for nm in ("Specular IOR Level",):
    if nm in bs.inputs: bs.inputs[nm].default_value = 0.25
m_mi.diffuse_color = (0.09, 0.025, 0.022, 1.0)
me.materials.append(m_mi)
for i in cav:
    me.polygons[i].material_index = len(me.materials) - 1
# Pocket faces that stretch between the upper and lower lip on jaw open would hang like a
# curtain in front of the teeth: give those (and only those) a transparent material.
_a = np.empty(len(me.vertices) * 3); _b = np.empty(len(me.vertices) * 3)
key.key_blocks["target_24"].data.foreach_get("co", _a); key.key_blocks["Basis"].data.foreach_get("co", _b)
_dz = (_a - _b).reshape(-1, 3)[:, 2] * 1000.0
m_gap = bpy.data.materials.new("MouthGap"); m_gap.use_nodes = True
_nt = m_gap.node_tree; _tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
_nt.links.new(_tr.outputs[0], _nt.nodes.get("Material Output").inputs["Surface"])
if hasattr(m_gap, "blend_method"): m_gap.blend_method = "CLIP"
if hasattr(m_gap, "shadow_method"): m_gap.shadow_method = "NONE"
m_gap.diffuse_color = (0.0, 0.0, 0.0, 0.0)
me.materials.append(m_gap)
_gap = [i for i in cav if np.ptp(_dz[list(me.polygons[i].vertices)]) > 3.0
        and abs(np.mean([_b[3 * v] for v in me.polygons[i].vertices])) < 0.016]   # keep the corners closed
for i in _gap:
    me.polygons[i].material_index = len(me.materials) - 1
print("MouthGap faces:", len(_gap))

# Rigid eyes: the iris is painted on triangles spanning lid to lid, so moving a lid stretched it.
# Copy those triangles (neutral shape, no morphs) as eye surfaces, then hide them on the face.
import bmesh
from mathutils import Vector as _V
_rest = _b.reshape(-1, 3) * 1000.0
_bk = np.empty((2, len(me.vertices) * 3))
for _i, _k in enumerate(("F_eyeBlink_L", "F_eyeBlink_R")): key.key_blocks[_k].data.foreach_get("co", _bk[_i])
_shut = ((_bk - _b).sum(0).reshape(-1, 3) * 1000.0)[:, 2]
def _is_eye(f):
    P = _rest[list(f.vertices)]; c = P.mean(0)
    if not (10 < abs(c[0]) < 58 and 1612 < c[2] < 1644 and c[1] < -20): return False
    return (max(np.linalg.norm(P[i] - P[i - 1]) for i in range(len(P))) > 4.0
            and np.ptp(_shut[list(f.vertices)]) > 2.5)   # joins upper lid to lower lid
_eye = [f.index for f in me.polygons if _is_eye(f)]
_old = bpy.data.objects.get("FaceEyes")
if _old: bpy.data.objects.remove(_old)
eyes = mesh_ob.copy(); eyes.data = me.copy(); eyes.name = "FaceEyes"
bpy.context.scene.collection.objects.link(eyes)
eyes.shape_key_clear()
bm = bmesh.new(); bm.from_mesh(eyes.data); bm.faces.ensure_lookup_table()
keep = set(_eye)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
uvl = bm.loops.layers.uv.active
# tuck the top edge just under the upper lid so a small lift shows no gap
_bv = {v for e in bm.edges if e.is_boundary for v in e.verts}
_top = [v for v in _bv if any(o.co.x * v.co.x > 0 and abs(o.co.x - v.co.x) < 0.004 and o.co.z < v.co.z - 0.0025 for o in _bv)]
for v in _top:
    v.co.z += 0.0009; v.co.y += 0.0003
for v in bm.verts:
    v.co.y += 0.00012
bm.to_mesh(eyes.data); bm.free()
em = me.materials[0].copy(); em.name = "EyeSurface"
for _nd in em.node_tree.nodes:
    if _nd.type == "BSDF_PRINCIPLED" and not _nd.inputs["Roughness"].is_linked:
        _nd.inputs["Roughness"].default_value = 0.35
eyes.data.materials.clear(); eyes.data.materials.append(em)
for f in eyes.data.polygons: f.material_index = 0
for i in _eye:
    me.polygons[i].material_index = len(me.materials) - 1
print("eye faces:", len(_eye))
me.update()
cc = np.array([B[list(me.polygons[i].vertices)].mean(0) for i in cav])
print("MouthInterior: %d faces; rest-space centre bbox %s .. %s" % (len(cav), cc.min(0).round(4), cc.max(0).round(4)))

# =====================================================================================
# 3. neutral evaluated world coordinates of the head (posed + shape keys)
# =====================================================================================
for pb in arm.pose.bones:
    if pb.name.startswith("FACIAL_"):
        for k in list(pb.keys()):
            if not k.startswith("_"):
                try: pb[k] = 0.0
                except Exception: pass
arm.update_tag(); bpy.context.view_layer.update()
def eval_co_mm():
    dg = bpy.context.evaluated_depsgraph_get(); e = mesh_ob.evaluated_get(dg); m = e.to_mesh()
    co = np.empty(len(m.vertices) * 3, np.float64); m.vertices.foreach_get("co", co); e.to_mesh_clear()
    return co.reshape(-1, 3) * 1000.0
V0 = eval_co_mm()
print("neutral evaluated world bbox mm", V0.min(0).round(1), V0.max(0).round(1))

# =====================================================================================
# 4. inner mouth geometry generators (world mm; x0 = mouth centre, z up, -y = forward)
# =====================================================================================
X0 = 3.0

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t)

class Arch:
    def __init__(self, A, B, y0, x0=X0):
        self.A, self.B, self.x0, self.y0 = A, B, x0, y0
    def P(self, t):
        return np.array([self.x0 + self.A * math.sin(t), self.y0 + self.B * (1.0 - math.cos(t))])
    def T(self, t):
        v = np.array([self.A * math.cos(t), self.B * math.sin(t)]); return v / np.linalg.norm(v)
    def N(self, t):
        tt = self.T(t); return np.array([tt[1], -tt[0]])       # labial (outward/front) normal
    def speed(self, t):
        return math.hypot(self.A * math.cos(t), self.B * math.sin(t))
    def table(self, Tmax, n=400):
        ts = np.linspace(0.0, Tmax, n + 1)
        sp = np.array([self.speed(t) for t in ts])
        s = np.concatenate([[0.0], np.cumsum(0.5 * (sp[1:] + sp[:-1]) * np.diff(ts))])
        return ts, s
    def t_at(self, s_target, ts, s):
        return float(np.interp(s_target, s, ts))

def walk_teeth(arch, tmax, widths, gaps=0.25):
    """return list of (sign, t_c, half_dt, w) from midline outward, each side."""
    ts, s = arch.table(tmax)
    out = []
    for sgn in (1, -1):
        pos = 0.0
        for w in widths:
            s_c = pos + w * 0.5
            s0 = pos; s1 = pos + w
            t0 = arch.t_at(s0, ts, s); t1 = arch.t_at(min(s1, s[-1]), ts, s)
            out.append((sgn, sgn * 0.5 * (t0 + t1), 0.5 * (t1 - t0), w, sgn * (t0 * 0 + (t0 + t1) * 0.5)))
            pos += w + gaps
    return out

def make_tooth(arch, t_c, half_dt, z_edge, height, th_edge, th_cerv, p_exp=2.5, cusp=0.0, nphi=14, lean=0.35):
    vs = [0.0, 0.035, 0.09, 0.18, 0.32, 0.50, 0.70, 0.86, 1.0]
    verts, faces = [], []
    def ring(v):
        wf = (0.88 + 0.12 * float(ss(v, 0.0, 0.26))) * (1.0 - 0.075 * float(ss(v, 0.62, 1.0)))
        th = (th_edge + (th_cerv - th_edge) * (v ** 0.85)) * (0.62 + 0.38 * float(ss(v, 0.0, 0.22)))
        for j in range(nphi):
            phi = 2.0 * math.pi * j / nphi
            c, sn = math.cos(phi), math.sin(phi)
            s = (half_dt * arch.speed(t_c) * wf) * math.copysign(abs(c) ** (2.0 / p_exp), c)
            q = (0.5 * th) * math.copysign(abs(sn) ** (2.0 / p_exp), sn)
            dt = s / arch.speed(t_c)
            t = t_c + dt
            P = arch.P(t); Tv = arch.T(t); Nv = arch.N(t)
            q += lean * (1.0 - v) ** 1.5                      # edge sits slightly labial
            xy = P + q * Nv
            z = z_edge + v * height
            # cusp: tooth centre (c=0 = labial crest) stays low near the edge, corners rise
            z += cusp * (abs(c) ** 1.6) * (1.0 - v)
            verts.append((xy[0], xy[1], z))
    for v in vs: ring(v)
    R = len(vs)
    for i in range(R - 1):
        for j in range(nphi):
            a = i * nphi + j; b = i * nphi + (j + 1) % nphi
            c = (i + 1) * nphi + (j + 1) % nphi; d = (i + 1) * nphi + j
            faces.append((a, d, c, b))
    # caps (edge and cervical)
    P0 = arch.P(t_c)
    for end, zoff, row in ((0, 0.0, 0), (1, 0.0, R - 1)):
        ci = len(verts); verts.append((P0[0], P0[1], z_edge + zoff + (height * vs[row] if row else 0.0)))
        for j in range(nphi):
            a = row * nphi + j; b = row * nphi + (j + 1) % nphi
            faces.append((ci, b, a) if row == 0 else (ci, a, b))
    return np.array(verts), faces

UPPER = dict(A=24.0, B=25.0, y0=-46.5, tmax=2.02)
LOWER = dict(A=21.0, B=22.0, y0=-42.0, tmax=2.02)
W_UP = [8.5, 6.5, 7.4, 6.9, 6.4, 9.6, 8.8]
H_UP = [10.3, 8.9, 9.8, 8.4, 7.6, 7.2, 6.8]
ZE_UP = [1572.6, 1573.0, 1572.0, 1571.7, 1571.1, 1570.2, 1569.7]
TE_UP = [1.25, 1.2, 1.5, 2.2, 2.3, 2.8, 2.8]
TC_UP = [5.2, 4.9, 5.8, 6.6, 6.8, 8.0, 8.0]
P_UP = [2.7, 2.7, 2.6, 2.4, 2.3, 2.2, 2.2]
CU_UP = [0.0, 0.15, 0.75, 0.35, 0.35, 0.25, 0.25]
W_LO = [5.4, 5.8, 6.6, 6.8, 6.6, 10.2, 9.4]
H_LO = [8.8, 9.2, 10.0, 8.5, 7.7, 7.3, 7.0]
ZE_LO = [1574.2, 1574.4, 1574.0, 1573.6, 1573.0, 1572.2, 1571.8]
TE_LO = [1.15, 1.15, 1.4, 2.0, 2.1, 2.5, 2.5]
TC_LO = [4.0, 4.3, 5.2, 5.9, 6.1, 7.2, 7.2]
P_LO = [2.6, 2.6, 2.5, 2.3, 2.2, 2.2, 2.2]
CU_LO = [0.0, 0.2, 0.55, 0.25, 0.25, 0.3, 0.3]

def build_teeth(arch_kw, widths, heights, zedges, t_edges, t_cervs, p_exps, cusps, side_scale=1.0):
    arch = Arch(arch_kw["A"] * side_scale, arch_kw["B"], arch_kw["y0"])
    teeth = walk_teeth(arch, arch_kw["tmax"], widths)
    allv, allf, fmat = [], [], []
    nv = 0
    tooth_cerv = {}
    for idx, (sgn, tc, hdt, w, _) in enumerate(teeth):
        i = idx % 7
        v, f = make_tooth(arch, tc, hdt, zedges[i], heights[i], t_edges[i], t_cervs[i], p_exps[i], cusps[i],
                          lean=0.35 if i < 3 else 0.2)
        allv.append(v)
        for q in f:
            allf.append(tuple(nv + k for k in q)); fmat.append(0)
        nv += len(v)
        tooth_cerv[(sgn, i)] = (tc, hdt, zedges[i] + heights[i], t_cervs[i])
    return arch, teeth, tooth_cerv, allv, allf, fmat, nv

def build_gums(arch_kw, widths, heights, zedges, t_cervs, upper=True, side_scale=1.0):
    """scalloped gum band around the arch; returns (verts, faces)."""
    arch = Arch(arch_kw["A"] * side_scale, arch_kw["B"], arch_kw["y0"])
    teeth = walk_teeth(arch, arch_kw["tmax"], widths)
    # per side list sorted by |t|
    teeth = [(a[0], abs(a[1])) + a[2:] for a in teeth]
    sides = {1: sorted([t for t in teeth if t[0] > 0], key=lambda a: a[1]),
             -1: sorted([t for t in teeth if t[0] < 0], key=lambda a: a[1])}
    NT = 110
    tmaxg = arch_kw["tmax"] + 0.02
    rows = [0.0, 0.16, 0.34, 0.52, 0.70, 0.86, 1.0]
    R = len(rows)
    prof = [0.0, 0.55, 0.95, 1.12, 1.05, 0.72, 0.20]
    folds = [0.55, 0.25]      # extra rows curling inward (top for upper, bottom for lower)
    verts = []; faces = []
    cols = NT + 1
    for it in range(cols):
        t = -tmaxg + 2.0 * tmaxg * it / NT
        sgn = 1 if t >= 0 else -1
        at = abs(t)
        tob = sides[sgn]
        # find tooth containing t (or nearest) for cervical z & thickness
        best = None
        for (s_, tc, hdt, w, _) in tob:
            u = (at - tc) / max(hdt, 1e-6)
            if abs(u) <= 1.0:
                best = (tob.index((s_, tc, hdt, w, _)), u); break
        if best is None:
            # nearest tooth
            if at <= tob[0][1]:
                j = 0; u = (at - tob[0][1]) / tob[0][2]
            elif at >= tob[-1][1]:
                j = len(tob) - 1; u = (at - tob[-1][1]) / tob[-1][2]
            else:
                j = min(range(len(tob)), key=lambda k: abs(at - tob[k][1])); u = math.copysign(1.0, at - tob[j][1])
        else:
            j, u = best
        uc = max(-1.3, min(1.3, u)) if best is not None else math.copysign(1.0 + min(1.0, (abs(u) - 1.0)), u)
        if upper:
            zc = zedges[j] + heights[j]
            marg = zc + 0.35 * math.cos(math.pi * max(-1.0, min(1.0, uc))) + 0.10
            if best is None: marg = zc - 0.45
            top = marg + (5.3 - 0.9 * min(1.0, at / tmaxg))        # crest height above margin
        else:
            zc = zedges[j] - heights[j]
            marg = zc + 0.30 * math.cos(math.pi * max(-1.0, min(1.0, uc))) - 0.10
            if best is None: marg = zc + 0.35
            top = marg - (3.2 - 0.6 * min(1.0, at / tmaxg))
        q0 = t_cervs[j] * 0.5 + 0.15
        P = arch.P(t); Nv = arch.N(t)
        base = len(verts)
        for r in range(R):
            fr = rows[r]
            q = q0 + prof[r] * (0.75 if r > 0 else 0.5)
            z = marg + (top - marg) * fr
            xy = P + q * Nv
            verts.append((xy[0], xy[1], z))
        # fold rows curling inward
        for k, fo in enumerate(folds):
            q = q0 - 1.6 * (k + 1) / len(folds) + 0.2 * (1 if k == 0 else 0)
            fr = 1.0
            z = top + (0.25 if upper else -0.25) * (k + 1) * 0.5
            xy = P + q * Nv
            verts.append((xy[0], xy[1], z))
        tot = R + len(folds)
        if it < NT:
            for r in range(tot - 1):
                a = base + r; b = base + tot + r; c = base + tot + r + 1; d = base + r + 1
                if upper: faces.append((a, b, c, d))
                else: faces.append((a, d, c, b))
    return np.array(verts), faces

def build_teeth_object(name, arch_kw, widths, heights, zedges, t_edges, t_cervs, p_exps, cusps, upper, side_scale=1.0):
    widths = [w * 0.87 for w in widths]   # smaller arch, same tooth count
    heights = [h * (1.0, 0.86, 0.97, 0.88)[i % 4] for i, h in enumerate(heights)]
    sz = 1.0 if upper else -1.0
    arch, teeth, tooth_cerv, allv, allf, fmat, nv = build_teeth(arch_kw, widths, [sz * h for h in heights], zedges, t_edges, t_cervs, p_exps, [sz * c for c in cusps], side_scale)
    gv, gf = build_gums(arch_kw, widths, heights, zedges, t_cervs, upper, side_scale)
    V = np.vstack(allv + [gv]) / 1000.0
    faces = allf + [tuple(nv + k for k in q) for q in gf]
    mats = fmat + [1] * len(gf)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in V], [], faces)
    mesh.update()
    for p, mi in zip(mesh.polygons, mats):
        p.material_index = mi; p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.validate(); mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    return ob, len(allv), len(gv)

def build_tongue():
    """flattened tapered tongue loft along -y; returns verts(mm), faces, s per vertex."""
    Ns, Np = 25, 18
    verts, svals = [], []
    for i in range(Ns):
        s = i / (Ns - 1)                       # 0 = base, 1 = tip
        xc, yc, zc, hw, hh = tongue_section(s)
        for j in range(Np):
            a = 2.0 * math.pi * j / Np
            ca, sa = math.cos(a), math.sin(a)
            # superellipse cross-section (slightly flat top)
            px = xc + hw * math.copysign(abs(ca) ** 0.85, ca) * (0.45 + 0.55 * min(1.0, math.sin(min(math.pi, s * 1.25 + 0.15))))
            zz = zc + hh * math.copysign(abs(sa) ** 0.9, sa)
            # shallow median groove on the top surface
            if sa > 0.15: zz -= 0.85 * math.exp(-(ca / 0.30) ** 2) * (0.4 + 0.6 * math.sin(math.pi * min(1.0, s)))
            verts.append((px, yc, zz)); svals.append(s)
    faces = []
    for i in range(Ns - 1):
        for j in range(Np):
            a = i * Np + j; b = i * Np + (j + 1) % Np
            c = (i + 1) * Np + (j + 1) % Np; d = (i + 1) * Np + j
            faces.append((a, b, c, d))
    # caps
    c0 = len(verts); verts.append(tongue_section(0.0)[:3]); svals.append(0.0)
    c1 = len(verts); verts.append(tongue_section(1.0)[:3]); svals.append(1.0)
    for j in range(Np):
        faces.append((c0, (j + 1) % Np, j))
        faces.append((c1, (Ns - 1) * Np + j, (Ns - 1) * Np + (j + 1) % Np))
    return np.array(verts), faces, np.array(svals)

def tongue_section(s):
    """centre x,y,z (mm), half width, half height along s (0 base .. 1 tip)."""
    yc = -27.0 - 15.0 * s
    xc = 3.0 + 0.6 * math.sin(math.pi * s)
    zc = 1563.6 + 2.9 * (1.0 - (1.0 - s) ** 1.6) - 0.5 * ss(s, 0.86, 1.0)
    if s > 0.86:
        k = math.sqrt(max(0.0, 1.0 - ((s - 0.86) / 0.14) ** 2))
    else:
        k = 1.0
    hw = (12.6 * (0.93 + 0.07 * math.sin(math.pi * min(1.0, s * 1.3))) - 3.0 * ss(s, 0.55, 0.95)) * k
    hh = (3.7 + 0.5 * math.sin(math.pi * s) - 0.8 * ss(s, 0.7, 1.0)) * k
    if s < 0.10:  # rounded base
        kk = math.sqrt(max(0.0, 1.0 - ((0.10 - s) / 0.10) ** 2))
        hw *= kk; hh *= max(kk, 0.25)
    return xc, yc, zc, 0.85 * hw, hh

# --- materials
def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hex_lin(h):
    return tuple(srgb_to_lin(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)

def make_simple_mat(name, hexcol, rough, sss=0.0, radius=(0.6, 0.3, 0.2), scale=0.003, spec=0.4, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    col = hex_lin(hexcol)
    bs.inputs["Base Color"].default_value = col
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["IOR"].default_value = ior
    for nm in ("Specular IOR Level",):
        if nm in bs.inputs: bs.inputs[nm].default_value = spec
    if sss > 0:
        for nm in ("Subsurface Weight",):
            if nm in bs.inputs: bs.inputs[nm].default_value = sss
        if "Subsurface Radius" in bs.inputs: bs.inputs["Subsurface Radius"].default_value = radius
        if "Subsurface Scale" in bs.inputs: bs.inputs["Subsurface Scale"].default_value = scale
        for nm in ("Subsurface Method",):
            pass
    m.diffuse_color = col
    return m

mat_teeth = make_simple_mat("TeethIvory", "E4DACA", 0.30, sss=0.12, radius=(0.9, 0.55, 0.35), scale=0.0025, spec=0.45, ior=1.62)
mat_gums = make_simple_mat("Gums", "B0575D", 0.17, sss=0.22, radius=(1.0, 0.28, 0.18), scale=0.004, spec=0.5, ior=1.40)
mat_tongue = make_simple_mat("Tongue", "B45B60", 0.27, sss=0.22, radius=(1.0, 0.28, 0.18), scale=0.004, spec=0.45, ior=1.40)
def add_depth_shade(m, front=-0.046, back=-0.020, floor=0.40):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = tuple(b.inputs["Base Color"].default_value)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "SCALE"
    nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = front; mr.inputs["From Max"].default_value = back
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = floor
    mul.inputs[0].default_value = col[:3]
    nt.links.new(mr.outputs["Result"], mul.inputs["Scale"]); nt.links.new(mul.outputs[0], b.inputs["Base Color"])
for _m in (mat_teeth, mat_gums, mat_tongue):
    add_depth_shade(_m)

ZE_UP = [z + 2.0 for z in ZE_UP]   # upper edges higher: hidden in a rounded O
ob_up, nt_up, ng_up = build_teeth_object("FaceTeethUpper", UPPER, W_UP, H_UP, ZE_UP, TE_UP, TC_UP, P_UP, CU_UP, upper=True, side_scale=1.0)
ZE_LO = [z - 5.0 for z in ZE_LO]   # lower edges sit lower: open mouth shows mostly upper teeth
ob_lo, nt_lo, ng_lo = build_teeth_object("FaceTeethLower", LOWER, W_LO, H_LO, ZE_LO, TE_LO, TC_LO, P_LO, CU_LO, upper=False, side_scale=1.0)
for ob in (ob_up, ob_lo):
    ob.data.materials.append(mat_teeth); ob.data.materials.append(mat_gums)
print("teeth built: upper verts %d (teeth %d gums %d), lower verts %d (teeth %d gums %d)" % (
    len(ob_up.data.vertices), nt_up, ng_up, len(ob_lo.data.vertices), nt_lo, ng_lo))

# tongue geometry + weights
tv_mm, tf, tsv = build_tongue()
P113 = arm.pose.bones["bone_113"].matrix.copy()
R113 = arm.data.bones["bone_113"].matrix_local.copy()
D = P113 @ R113.inverted()
Dinv = D.inverted()
tv_world = tv_mm / 1000.0
tv_data = np.array([(Dinv @ Vector(v))[:] for v in tv_world])
tmesh = bpy.data.meshes.new("FaceTongue")
tmesh.from_pydata([tuple(v) for v in tv_data], [], tf); tmesh.update()
for p in tmesh.polygons: p.use_smooth = True
bm = bmesh.new(); bm.from_mesh(tmesh); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(tmesh); bm.free()
tmesh.validate(); tmesh.update()
ob_tg = bpy.data.objects.new("FaceTongue", tmesh); sc.collection.objects.link(ob_tg)
tmesh.materials.append(mat_tongue)
print("tongue built: verts %d faces %d" % (len(tmesh.vertices), len(tmesh.polygons)))

# =====================================================================================
# 5. bones: controls + deform helpers (JawMove, TongueA, TongueB)
# =====================================================================================
bpy.context.view_layer.objects.active = arm
for o in bpy.context.view_layer.objects:
    o.select_set(o == arm)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
head_eb = eb["bone_113"]
# control bones (same layout convention as Stage 2d)
for g in GROUPS:
    b = eb.new(g["bone"])
    b.head = (X_COL, Y_COL, float(g.get("z", 1.6))); b.tail = (X_COL, Y_COL - LEN, float(g.get("z", 1.6)))
    b.parent = head_eb; b.use_connect = False; b.use_deform = False; b.roll = 0.0
# helper bone frames: neutral pose frame = world frame T(H) @ M_n (X=-x, Y=-y, Z=+z) -> rest = D^-1 @ frame
Mn = Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
def add_world_bone(name, H_world, length, parent_eb, deform=True):
    frame = Matrix.Translation(H_world) @ Mn
    rest = Dinv @ frame
    b = eb.new(name)
    b.head = rest.translation
    rr = rest.to_3x3()
    b.tail = rest.translation + rr @ Vector((0.0, length, 0.0))
    b.align_roll(rr @ Vector((0.0, 0.0, 1.0)))
    b.parent = parent_eb; b.use_connect = False; b.use_deform = deform; b.roll = b.roll
    return b
b_jaw = add_world_bone("FACIAL_JawMove", JAW_PIVOT, 0.06, head_eb, True)
b_ta = add_world_bone("FACIAL_TongueA", TONGUE_A_HEAD, 0.010, b_jaw, True)
b_tb = add_world_bone("FACIAL_TongueB", TONGUE_B_HEAD, 0.010, b_ta, True)
bpy.ops.object.mode_set(mode="OBJECT")
arm.show_in_front = True
print("armature bones now", len(arm.data.bones))

# bone collections
bcoll = arm.data.collections.get("Face Controls") or arm.data.collections.new("Face Controls")
for g in GROUPS:
    bcoll.assign(arm.data.bones[g["bone"]])
# verify helper neutral frames
for nm, H in (("FACIAL_JawMove", JAW_PIVOT), ("FACIAL_TongueA", TONGUE_A_HEAD), ("FACIAL_TongueB", TONGUE_B_HEAD)):
    pb = arm.pose.bones[nm]; M3 = pb.matrix.to_3x3()
    print("  helper %-15s neutral head %s (want %s) X->%s Y->%s Z->%s" % (
        nm, [round(v, 4) for v in pb.matrix.translation], [round(v, 4) for v in H],
        [round(v, 2) for v in (M3 @ Vector((1, 0, 0)))], [round(v, 2) for v in (M3 @ Vector((0, 1, 0)))],
        [round(v, 2) for v in (M3 @ Vector((0, 0, 1)))]))

# ring widget mesh + custom shapes
WSEG, WMAJ, WMIN = 40, 0.0135, 0.0016
wv, wf = [], []
for i in range(WSEG):
    a = 2 * math.pi * i / WSEG
    cx, cz = WMAJ * math.cos(a), WMAJ * math.sin(a)
    for j in range(8):
        b = 2 * math.pi * j / 8
        wv.append((cx + WMIN * math.cos(b) * math.cos(a), WMIN * math.sin(b), cz + WMIN * math.cos(b) * math.sin(a)))
for i in range(WSEG):
    for j in range(8):
        a0 = i * 8 + j; a1 = i * 8 + (j + 1) % 8
        b0 = ((i + 1) % WSEG) * 8 + j; b1 = ((i + 1) % WSEG) * 8 + (j + 1) % 8
        wf.append((a0, b0, b1, a1))
wmesh = bpy.data.meshes.new("FACIAL_widget_ring")
wmesh.from_pydata(wv, [], wf); wmesh.update()
wobj = bpy.data.objects.new("FACIAL_widget_ring", wmesh)
wcoll = bpy.data.collections.new("FaceRigWidgets")
sc.collection.children.link(wcoll); wcoll.hide_render = True
wcoll.objects.link(wobj)
wobj.location = (X_COL, Y_COL, float(GROUPS[-1].get("z", 1.5)))
wobj.hide_render = True
for g in GROUPS:
    pb = arm.pose.bones[g["bone"]]
    pb.custom_shape = wobj; pb.use_custom_shape_bone_size = False; pb.rotation_mode = "QUATERNION"

# =====================================================================================
# 6. attach objects: upper teeth -> bone_113, lower teeth -> FACIAL_JawMove, tongue -> armature skin
# =====================================================================================
bpy.context.view_layer.update()
def bone_parent_identity(ob, bone_name):
    ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = bone_name
    ob.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
bone_parent_identity(ob_up, "bone_113")
bone_parent_identity(ob_lo, "FACIAL_JawMove")
print("upper teeth neutral world", [round(v, 4) for v in ob_up.matrix_world.translation], "| lower teeth neutral world", [round(v, 4) for v in ob_lo.matrix_world.translation])
ob_tg.parent = arm; ob_tg.matrix_world = Matrix.Identity(4)
mod = ob_tg.modifiers.new("Armature", "ARMATURE"); mod.object = arm
vgA = ob_tg.vertex_groups.new(name="FACIAL_TongueA"); vgB = ob_tg.vertex_groups.new(name="FACIAL_TongueB")
wB = ss(tsv, 0.42, 0.86)
for i in range(len(tv_mm)):
    wb = float(wB[i]); wa = 1.0 - wb
    if wa > 1e-4: vgA.add([i], wa, "REPLACE")
    if wb > 1e-4: vgB.add([i], wb, "REPLACE")
print("tongue skinned: weights A/B + modifier", mod.object.name, len(ob_tg.vertex_groups))

# =====================================================================================
# 7. custom properties + drivers (controls -> F_* keys), UI caps
# =====================================================================================
prop2key = {}
for g in GROUPS:
    pb = arm.pose.bones[g["bone"]]
    for prop, label, skey in g["controls"]:
        pb[prop] = 0.0
        soft, hard, desc = UIMETA.get(prop, [1.0, 1.0, ""])
        try:
            ui = pb.id_properties_ui(prop)
            ui.update(min=0.0, max=float(hard), soft_min=0.0, soft_max=float(soft), default=0.0,
                      description=f"{label} -> {skey}" + (" | " + desc if desc else ""))
        except Exception as e:
            print("  ui meta failed", g["bone"], prop, e)
        prop2key[skey] = (g["bone"], prop)
print("controls:", len(prop2key), "keys:", len(KEYSPEC), "missing:", [k for k in KEYSPEC if k not in prop2key])
assert not [k for k in KEYSPEC if k not in prop2key] and not [k for k in prop2key if k not in KEYSPEC]
for skey, (bone, prop) in prop2key.items():
    fc = key.driver_add('key_blocks["%s"].value' % skey)
    drv = fc.driver; drv.type = "SUM"
    v = drv.variables.new(); v.name = "v"; v.type = "SINGLE_PROP"
    t = v.targets[0]; t.id_type = "OBJECT"; t.id = arm
    t.data_path = 'pose.bones["%s"]["%s"]' % (bone, prop)
    for m in list(fc.modifiers): fc.modifiers.remove(m)
print("shape-key drivers added:", len(key.animation_data.drivers))

# jaw helper rotation driver from F_jawOpen shape key value (simple expression, runs without Python autoexec)
pbj = arm.pose.bones["FACIAL_JawMove"]; pbj.rotation_mode = "XYZ"
fj = pbj.driver_add("rotation_euler", 0); dj = fj.driver
dj.type = "SCRIPTED"; dj.expression = "%.4f*v" % (-JAW_THETA_PER_UNIT)
vj = dj.variables.new(); vj.name = "v"; vj.type = "SINGLE_PROP"
vj.targets[0].id_type = "KEY"; vj.targets[0].id = me.shape_keys
vj.targets[0].data_path = 'key_blocks["F_jawOpen"].value'
bpy.context.view_layer.update()
print("jaw driver: valid", dj.is_valid, "simple", dj.is_simple_expression, "expr", dj.expression)

# =====================================================================================
# 8. embed panel
# =====================================================================================
panel_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_rig_panel.py")
if os.path.exists(panel_path):
    txt = bpy.data.texts.get("face_rig_panel.py") or bpy.data.texts.new("face_rig_panel.py")
    src = open(panel_path, encoding="utf-8").read()
    src = src.replace("__GRID__", json.dumps([[g["bone"], [[p, l] for p, l, _ in g["controls"]]] for g in GROUPS], ensure_ascii=False))
    txt.clear(); txt.write(src)
    try: txt.use_module = True
    except Exception as e: print("use_module failed", e)
    print("embedded face_rig_panel.py (%d chars)" % len(src))

# =====================================================================================
# 9. verify: props -> drivers -> shape keys -> evaluated mesh; jaw helper -> lower teeth motion
# =====================================================================================
def eval_co():
    dg = bpy.context.evaluated_depsgraph_get(); e = mesh_ob.evaluated_get(dg); m = e.to_mesh()
    co = np.empty(len(m.vertices) * 3, np.float64); m.vertices.foreach_get("co", co); e.to_mesh_clear()
    return co.reshape(-1, 3)
def clear_controls():
    for g in GROUPS:
        pb = arm.pose.bones[g["bone"]]
        for prop, label, skey in g["controls"]:
            pb[prop] = 0.0
    arm.update_tag(); bpy.context.view_layer.update()
clear_controls()
rest = eval_co()
ok = 0
for skey, (bone, prop) in prop2key.items():
    pb = arm.pose.bones[bone]
    hard = UIMETA.get(prop, [1, 1, ""])[1]
    pb[prop] = float(hard); arm.update_tag(); bpy.context.view_layer.update()
    co = eval_co(); d = np.linalg.norm(co - rest, axis=1)
    c = np.empty(n * 3, np.float64); key.key_blocks[skey].data.foreach_get("co", c)
    exp = float(np.linalg.norm(c.reshape(-1, 3) - B, axis=1).max()) * float(hard)
    if d.max() > 0.0003: ok += 1
    pb[prop] = 0.0; arm.update_tag(); bpy.context.view_layer.update()
    print("  %-18s %s[%s] max=%.2f -> moved %5d verts, max %5.1f mm (expected %.1f mm) key=%.2f" % (
        skey, bone, prop, hard, int((d > 0.0002).sum()), d.max() * 1000, exp * 1000, key.key_blocks[skey].value))
print("drivers verified:", ok, "/", len(prop2key))
assert ok == len(prop2key), "some drivers did not fire"

# jaw helper motion check
def obj_world_pt(ob, local_pt):
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg)
    return np.array(e.matrix_world @ Vector(local_pt))
clear_controls()
low_pt_local = (0.003, -0.052, 0.1574)   # near lower incisor edge region in teeth-local coords? use actual mesh vertex instead
lo_v0 = ob_lo.data.vertices[0].co.copy()
up_v0 = ob_up.data.vertices[0].co.copy()
p_lo0 = obj_world_pt(ob_lo, lo_v0); p_up0 = obj_world_pt(ob_up, up_v0)
for val in (0.3, 0.5, 0.75):
    arm.pose.bones["FACIAL_Jaw"]["open"] = val; arm.update_tag(); bpy.context.view_layer.update()
    p_lo1 = obj_world_pt(ob_lo, lo_v0); p_up1 = obj_world_pt(ob_up, up_v0)
    dj = np.array([p_lo1 - p_lo0])[0] * 1000; du = (p_up1 - p_up0) * 1000
    print("  jaw open=%.2f -> F_jawOpen=%.3f rotX=%.4f rad | lower teeth v0 d(mm) (%+.1f, %+.1f, %+.1f) | upper d max %.2f mm" % (
        val, key.key_blocks["F_jawOpen"].value, arm.pose.bones["FACIAL_JawMove"].rotation_euler[0],
        dj[0], dj[1], dj[2], float(np.linalg.norm(du))))
clear_controls()
for g in GROUPS:
    pb = arm.pose.bones[g["bone"]]
    for prop, label, skey in g["controls"]:
        pb[prop] = 0.0
arm.update_tag(); bpy.context.view_layer.update()
sc.frame_set(sc.frame_current)

# Sculpted laugh correction: crescent eyes, raised cheeks, nose-to-mouth creases.
def _laugh_fix():
    n_ = len(me.vertices); base = np.empty(n_ * 3)
    key.key_blocks["Basis"].data.foreach_get("co", base); base = base.reshape(-1, 3)
    P = base * 1000.0; x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); sx = np.sign(x)
    front = (y < -80).astype(float)
    d = np.zeros((n_, 3))
    # closed eye line bows upward
    arc = np.clip(1.0 - ((ax - 31.0) / 19.0) ** 2, 0, 1)
    d[:, 2] += 2.6 * arc * np.exp(-((z - 1621.0) / 4.5) ** 2) * front
    # cheek apples up and forward
    g = np.exp(-((ax - 34.0) / 15.0) ** 2 - ((z - 1598.0) / 11.0) ** 2) * front
    d[:, 2] += 4.2 * g; d[:, 1] -= 3.0 * g; d[:, 0] += 1.0 * g * sx
    # crease from nostril to beyond the mouth corner
    pts = np.array([(18.0, 1586.0), (27.0, 1570.0), (33.0, 1554.0)])
    q = np.stack([ax, z], 1); dist = np.full(n_, 1e9); side = np.zeros(n_)
    for A_, B_ in zip(pts[:-1], pts[1:]):
        t = np.clip(((q - A_) @ (B_ - A_)) / ((B_ - A_) @ (B_ - A_)), 0, 1)
        c = A_ + t[:, None] * (B_ - A_); dd = np.linalg.norm(q - c, axis=1)
        m = dd < dist; dist[m] = dd[m]; side[m] = np.sign(q[m, 0] - c[m, 0])
    d[:, 1] += 2.8 * np.exp(-(dist / 2.2) ** 2) * front
    d[:, 1] -= 1.3 * np.exp(-((dist - 4.5) / 3.0) ** 2) * (side > 0) * front
    # mouth corners up and out
    h = np.exp(-((ax - 25.0) / 9.0) ** 2 - ((z - 1553.0) / 8.0) ** 2) * front
    d[:, 2] += 4.0 * h; d[:, 0] += 1.8 * h * sx
    kb = mesh_ob.shape_key_add(name="F_laughFix", from_mix=False)
    kb.data.foreach_set("co", (base + d / 1000.0).ravel())
    fc = kb.driver_add("value"); dr = fc.driver; dr.type = "AVERAGE"
    v = dr.variables.new(); v.name = "v"; v.type = "SINGLE_PROP"
    v.targets[0].id = arm; v.targets[0].data_path = 'pose.bones["FACIAL_Presets"]["laugh"]'
_laugh_fix()

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT, "%.1f MB" % (os.path.getsize(OUT) / 1e6))
