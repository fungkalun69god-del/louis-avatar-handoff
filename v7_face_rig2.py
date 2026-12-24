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
        nm = kb.name
        mesh_ob.shape_key_remove(kb); removed.append(nm)
print("removed old F_* keys:", len(removed))
# keep the skin material (slot 0 = AvatarDiffuse) — popping it would orphan it and lose it on save
assert len(me.materials) >= 1 and me.materials[0].name == "AvatarDiffuse", [m.name if m else None for m in me.materials]
for p in me.polygons:
    p.material_index = 0
while len(me.materials) > 1:
    me.materials.pop(index=len(me.materials) - 1)
for mn in ("MouthInterior", "TeethIvory", "Gums", "Tongue"):
    m = bpy.data.materials.get(mn)
    if m is not None and m.name != "AvatarDiffuse":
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
MI_SLOT = len(me.materials)
me.materials.append(m_mi)                 # slot 1 = MouthInterior (slot 0 = AvatarDiffuse)
for i in cav:
    me.polygons[i].material_index = MI_SLOT
me.update()
print("MouthInterior slot:", MI_SLOT, "faces assigned:", sum(1 for p in me.polygons if p.material_index == MI_SLOT))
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

def walk_teeth(arch, tmax, widths, gaps=-0.12):
    """return list of (sign, t_c, half_dt, w) from midline outward, each side."""
    ts, s = arch.table(tmax)
    out = []
    for sgn in (1, -1):
        pos = 0.0
        for w in widths:
            s_c = pos + w * 0.5
            s0 = pos; s1 = pos + w
            t0 = arch.t_at(s0, ts, s); t1 = arch.t_at(min(s1, s[-1]), ts, s)
            out.append((sgn, 0.5 * (t0 + t1), 0.5 * (t1 - t0), w, sgn * (t0 * 0 + (t0 + t1) * 0.5)))
            pos += w + gaps
    return out

def make_tooth(arch, t_c, half_dt, z_edge, height, th_edge, th_cerv, p_exp=2.5, cusp=0.0, nphi=14, lean=0.35):
    vs = [0.0, 0.035, 0.09, 0.18, 0.32, 0.50, 0.70, 0.86, 1.0]
    verts, faces = [], []
    def ring(v):
        wf = 1.0 - 0.02 * float(ss(v, 0.70, 1.0))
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

UPPER = dict(A=22.5, B=25.5, y0=-54.2, tmax=1.55)
LOWER = dict(A=20.5, B=22.5, y0=-52.2, tmax=1.50)
# 5 teeth per side (central, lateral, canine, pm1, pm2); widths in mm along the arch
W_UP = [8.6, 6.6, 7.4, 6.9, 6.6]
H_UP = [10.3, 8.9, 9.8, 8.4, 7.6]
ZE_UP = [1570.6, 1571.6, 1570.1, 1569.8, 1569.2]
TE_UP = [1.25, 1.2, 1.5, 2.2, 2.3]
TC_UP = [5.2, 4.9, 5.8, 6.6, 6.8]
P_UP = [3.2, 3.2, 3.0, 2.8, 2.6]
CU_UP = [0.0, 0.15, 0.75, 0.35, 0.35]
W_LO = [5.4, 5.8, 6.6, 7.0, 6.8]
H_LO = [8.8, 9.2, 10.0, 8.5, 7.7]
ZE_LO = [1574.2, 1574.4, 1574.0, 1573.6, 1573.0]
TE_LO = [1.15, 1.15, 1.4, 2.0, 2.1]
TC_LO = [4.0, 4.3, 5.2, 5.9, 6.1]
P_LO = [3.2, 3.2, 3.0, 2.8, 2.6]
CU_LO = [0.0, 0.2, 0.55, 0.25, 0.25]

def build_teeth(arch_kw, widths, heights, zedges, t_edges, t_cervs, p_exps, cusps, side_scale=1.0):
    arch = Arch(arch_kw["A"] * side_scale, arch_kw["B"], arch_kw["y0"])
    teeth = walk_teeth(arch, arch_kw["tmax"], widths)
    allv, allf, fmat = [], [], []
    nv = 0
    tooth_cerv = {}
    for idx, (sgn, tc, hdt, w, _) in enumerate(teeth):
        i = idx % len(widths)
        tcs = sgn * tc                                   # place teeth on BOTH sides of the arch
        v, f = make_tooth(arch, tcs, hdt, zedges[i], heights[i], t_edges[i], t_cervs[i], p_exps[i], cusps[i],
                          lean=0.35 if i < 3 else 0.2)
        allv.append(v)
        for q in f:
            allf.append(tuple(nv + k for k in q)); fmat.append(0)
        nv += len(v)
        tooth_cerv[(sgn, i)] = (tcs, hdt, zedges[i] + heights[i], t_cervs[i])
    return arch, teeth, tooth_cerv, allv, allf, fmat, nv

def build_gums(arch_kw, widths, heights, zedges, t_cervs, upper=True, side_scale=1.0):
    """Gingiva band.  Upper: scalloped marginal edge hugging the tooth necks, smooth tall crest that
    tucks behind the upper lip (fills the inter-tooth spaces with pink instead of dark cavity).
    Lower: not built - the lower lip / tongue cover the lingual side in every pose, and any visible
    free-standing lower band read as a ribbon across the lip."""
    if not upper:
        return np.zeros((0, 3)), []
    arch = Arch(arch_kw["A"] * side_scale, arch_kw["B"], arch_kw["y0"])
    teeth = walk_teeth(arch, arch_kw["tmax"], widths)
    tob = sorted([t for t in teeth if t[0] > 0], key=lambda a: a[1])      # tooth 0..n-1 from midline outward
    nT = len(tob)
    zc = [zedges[k] + heights[k] for k in range(nT)]                      # cervical zenith per tooth
    def local(at):
        """tooth index k, local coord u (-1..1 inside), interpolated cervical z, clamped u."""
        for k in range(nT):
            s_, tc, hdt, w, _ = tob[k]
            if at < tc - hdt:
                zu = 0.5 * (zc[k] + zc[k - 1]) if k > 0 else zc[0]
                return k, -1.0, zu, -1.0
            if at <= tc + hdt:
                u = (at - tc) / max(hdt, 1e-6)
                if u < 0:
                    zb = 0.5 * (zc[k] + zc[k - 1]) if k > 0 else zc[k]
                    return k, u, zc[k] + (zb - zc[k]) * (-u), u
                zb = 0.5 * (zc[k] + zc[k + 1]) if k < nT - 1 else zc[k]
                return k, u, zc[k] + (zb - zc[k]) * u, u
        k = nT - 1
        return k, 1.0, zc[k], 1.0
    NT = 120
    tmaxg = arch_kw["tmax"] + 0.02
    rows = [0.0, 0.10, 0.22, 0.36, 0.52, 0.68, 0.84, 1.0]
    R = len(rows)
    GUM_H = 4.0                                                            # crest height above the cervical line
    qbase = -0.55                                                          # flush / just behind labial tooth surface
    prof = [0.0, 0.18, 0.32, 0.42, 0.46, 0.42, 0.30, 0.10]
    folds = [1.4, 2.8]                                                     # rows curling lingually at the crest
    verts = []; faces = []
    for it in range(NT + 1):
        t = -tmaxg + 2.0 * tmaxg * it / NT
        at = abs(t)
        k, u, zu, uc = local(at)
        # smooth crest height: interpolate zc between adjacent tooth centres
        tc_k = tob[k][1]
        if u < 0 and k > 0:
            r = (at - tc_k) / max(tc_k - tob[k - 1][1], 1e-6)             # -1 at previous centre .. 0 at this one
            zc_s = zc[k - 1] + (zc[k] - zc[k - 1]) * (r + 1.0)
        elif u > 0 and k < nT - 1:
            r = (at - tc_k) / max(tob[k + 1][1] - tc_k, 1e-6)
            zc_s = zc[k] + (zc[k + 1] - zc[k]) * r
        else:
            zc_s = zc[k]
        marg = zu + 0.35 * math.cos(math.pi * uc)                          # scalloped gingival margin (continuous)
        crest = zc_s + GUM_H
        q0 = t_cervs[k] * 0.5 + qbase
        P = arch.P(t); Nv = arch.N(t)
        base = len(verts)
        for r, fr in enumerate(rows):
            q = q0 + prof[r] * (0.5 if r == 0 else 1.0)
            z = marg + (crest - marg) * fr
            xy = P + q * Nv
            verts.append((xy[0], xy[1], z))
        for fo in folds:
            xy = P + (q0 - fo) * Nv
            verts.append((xy[0], xy[1], crest + 0.25 * fo))
        tot = R + len(folds)
        if it < NT:
            for r in range(tot - 1):
                a = base + r; b = base + tot + r; c = base + tot + r + 1; d = base + r + 1
                faces.append((a, b, c, d))
    return np.array(verts), faces

def build_teeth_object(name, arch_kw, widths, heights, zedges, t_edges, t_cervs, p_exps, cusps, upper, side_scale=1.0):
    arch, teeth, tooth_cerv, allv, allf, fmat, nv = build_teeth(arch_kw, widths, heights, zedges, t_edges, t_cervs, p_exps, cusps, side_scale)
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
        kt = math.sqrt(max(0.0, 1.0 - ((s - 0.86) / 0.14) ** 2)) if s > 0.86 else 1.0
        for j in range(Np):
            a = 2.0 * math.pi * j / Np
            ca, sa = math.cos(a), math.sin(a)
            # superellipse cross-section (slightly flat top)
            px = xc + hw * math.copysign(abs(ca) ** 0.85, ca) * (0.45 + 0.55 * min(1.0, math.sin(min(math.pi, s * 1.25 + 0.15))))
            zz = zc + hh * math.copysign(abs(sa) ** 0.9, sa)
            # shallow median groove on the top surface (fades out at the rounded tip)
            if sa > 0.15: zz -= 1.10 * math.exp(-(ca / 0.38) ** 2) * (0.30 + 0.70 * math.sin(math.pi * min(1.0, s))) * kt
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
    yc = -35.0 - 19.5 * s
    xc = 3.0 + 0.5 * math.sin(math.pi * s)
    zc = 1563.9 + 1.9 * (1.0 - (1.0 - s) ** 1.6) - 0.4 * ss(s, 0.86, 1.0)
    if s > 0.86:
        k = math.sqrt(max(0.0, 1.0 - ((s - 0.86) / 0.14) ** 2))
    else:
        k = 1.0
    hw = (16.6 * (0.92 + 0.08 * math.sin(math.pi * min(1.0, s * 1.3))) - 3.0 * ss(s, 0.55, 0.95)) * k
    hh = (2.1 + 0.5 * math.sin(math.pi * s) - 0.6 * ss(s, 0.7, 1.0)) * k
    if s < 0.10:  # rounded base
        kk = math.sqrt(max(0.0, 1.0 - ((0.10 - s) / 0.10) ** 2))
        hw *= kk; hh *= max(kk, 0.25)
    return xc, yc, zc, hw, hh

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

mat_teeth = make_simple_mat("TeethIvory", "DFD2BD", 0.28, sss=0.10, radius=(0.9, 0.55, 0.35), scale=0.0025, spec=0.42, ior=1.62)
mat_gums = make_simple_mat("Gums", "AD6A64", 0.30, sss=0.20, radius=(1.0, 0.28, 0.18), scale=0.004, spec=0.36, ior=1.40)
mat_tongue = make_simple_mat("Tongue", "8E4F52", 0.44, sss=0.18, radius=(1.0, 0.28, 0.18), scale=0.004, spec=0.30, ior=1.40)

ob_up, nt_up, ng_up = build_teeth_object("FaceTeethUpper", UPPER, W_UP, H_UP, ZE_UP, TE_UP, TC_UP, P_UP, CU_UP, upper=True, side_scale=1.0)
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

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT, "%.1f MB" % (os.path.getsize(OUT) / 1e6))
