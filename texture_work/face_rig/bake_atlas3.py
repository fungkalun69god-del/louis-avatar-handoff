"""Stage 2e atlas bake v3: direct per-texel multi-view projection (no G-buffer splatting holes).

Every atlas texel inside the head/neck skin UV footprint is assigned its exact world position by
barycentric interpolation of its UV triangle, then each of the 5 Nano Banana TARGET views is
sampled at the projected position with:
  * z-buffer visibility check against the rendered pos EXR of that view,
  * world-space ownership masks (F_front owns the whole central face; 3/4 views own cheeks, jaw
    sides, temples, alar sides; profiles own ears, gonion, lateral neck) with smooth feathers,
  * weight  |N.V|^4 * bias * ownership,
  * F_front 2D RBF landmark lock (target pixels warped onto our 3D landmark projections),
  * low-frequency colour equalisation of side views toward F_front (high-pass detail kept),
  * F_front mild albedo contrast / saturation restore.
Padding around every UV island is filled from its own nearest texel, so UV seams never show the old atlas.

Reads : rebuild/uvtris2.npz, views_fit.json, landmarks3d_w3.json, uv_*.exr, pos2_*.exr,
        nano/turn2/*.png, gbuffer/atlas_new_rgba.npy
Writes: rebuild/atlas_rebuild3.png, atlas_rebuild3_rgba.npy, owner_rebuild3.png, bake3_meta.json
"""
import os, json, time, sys
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import numpy as np, cv2
from PIL import Image

ROOT = r"C:\Users\user\AvatarProject"
R = os.path.join(ROOT, "texture_work", "face_rig", "rebuild")
T = os.path.join(ROOT, "texture_work", "face_rig", "nano", "turn2")
ATLAS_OLD = os.path.join(ROOT, "texture_work", "face_rig", "gbuffer", "atlas_new_rgba.npy")
import argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--lm", default=os.path.join(R, "landmarks3d_w3.json")); _ap.add_argument("--fit", default=os.path.join(R, "views_fit.json"))
_ap.add_argument("--tris", default=os.path.join(R, "uvtris2.npz")); _ap.add_argument("--suffix", default="3")
_ap.add_argument("--grade_r", type=float, default=0.0); _ap.add_argument("--grade_g", type=float, default=1.0); _ap.add_argument("--grade_b", type=float, default=1.0)
_ap.add_argument("--grade_sat", type=float, default=1.0); _ap.add_argument("--grade_off", default="0,0,0")
_ap.add_argument("--grade_lum", default="75,115"); _ap.add_argument("--grade_satgate", default="10,24")
ARGS, _ = _ap.parse_known_args(); SUF = ARGS.suffix
OUT_PNG = os.path.join(R, f"atlas_rebuild{SUF}.png"); OUT_NPY = os.path.join(R, f"atlas_rebuild{SUF}_rgba.npy")
H = W = 4096; T0 = time.time()
FITS = json.load(open(ARGS.fit))
LM3 = json.load(open(ARGS.lm))
print("BAKE cfg: suffix", SUF, "lm", os.path.basename(ARGS.lm), "fit", os.path.basename(ARGS.fit), "tris", os.path.basename(ARGS.tris), "az", {k: round(v["az"], 2) for k, v in FITS.items()})
NANO2 = {
    "F_front": {"eyeR": (413, 402), "eyeL": (611, 401), "nose_tip": (507, 524), "subnasale": (506, 557),
                "stomion_c": (509, 630), "cornerR": (425, 628), "cornerL": (595, 628), "chin_bottom": (507, 752)},
    "Q_left":  {"eyeR": (285, 402), "eyeL": (432, 398), "nose_tip": (305, 521), "subnasale": (345, 557),
                "cornerR": (300, 632), "cornerL": (415, 629), "chin_bottom": (360, 757)},
    "Q_right": {"eyeL": (725, 403), "eyeR": (553, 403), "nose_tip": (672, 528), "subnasale": (663, 557),
                "cornerL": (700, 620), "cornerR": (575, 633), "chin_bottom": (640, 746)},
    "P_left":  {"eyeL": (332, 398), "nose_tip": (215, 512), "subnasale": (252, 556), "stomion_c": (250, 617),
                "chin_bottom": (300, 750)},
    "P_right": {"eyeR": (690, 402), "nose_tip": (806, 506), "subnasale": (760, 557), "stomion_c": (779, 621),
                "chin_bottom": (735, 745)},
}
FILES = {"F_front": "F_front.png", "Q_left": "Q_left.png", "Q_right": "Q_right.png", "P_left": "P_left.png", "P_right": "P_right.png"}
EQ_SIGMA = 16.0; WARP_SIGMA = 58.0
ZMAX = 1.44
PAD = 6

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t)

def project(P, az_deg, res=1536.0, D=2.0, Y0=-0.02, Z0=1.60, lens=135.0, sensor=36.0):
    P = np.atleast_2d(np.asarray(P, dtype=np.float64)); a = np.radians(az_deg)
    C = np.array([D * np.sin(a), Y0 - D * np.cos(a), Z0]); f = np.array([-np.sin(a), np.cos(a), 0.0])
    r = np.array([np.cos(a), np.sin(a), 0.0]); u = np.array([0.0, 0.0, 1.0])
    d = P - C; zc = d @ f; fpx = res * lens / sensor
    return np.stack([res / 2 + fpx * (d @ r) / zc, res / 2 - fpx * (d @ u) / zc], 1)

def residuals_for(tag, fit):
    keys = list(NANO2[tag].keys()); q = np.array([NANO2[tag][k] for k in keys], dtype=np.float64)
    P = np.array([LM3[k] for k in keys], dtype=np.float64)
    p = project(P, fit["az"]); sc = fit["scale"]; ph = np.radians(fit["rot_deg"]); c, s = np.cos(ph), np.sin(ph); t = fit["t"]
    qx = sc * (c * p[:, 0] - s * p[:, 1]) + t[0]; qy = sc * (s * p[:, 0] + c * p[:, 1]) + t[1]
    return q, np.stack([q[:, 0] - qx, q[:, 1] - qy], 1), keys

def rbf_corr(qx, qy, anchors, res, sigma=WARP_SIGMA, floor=0.05):
    ax = anchors[:, 0][:, None]; ay = anchors[:, 1][:, None]
    d2 = (qx[None] - ax) ** 2 + (qy[None] - ay) ** 2
    w = np.exp(-d2 / (2.0 * sigma * sigma)).astype(np.float32); sw = w.sum(0) + floor
    cx = (w * res[:, 0].astype(np.float32)[:, None]).sum(0) / sw
    cy = (w * res[:, 1].astype(np.float32)[:, None]).sum(0) / sw
    return cx.astype(np.float32), cy.astype(np.float32)

def build_skin_mask(nano):
    mn = nano.min(2).astype(np.int32); mx = nano.max(2).astype(np.int32)
    grey = (mx - mn) < 15; fg = (~grey).astype(np.uint8)
    m = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    ncc, lbl, st, cen = cv2.connectedComponentsWithStats(m, 8)
    m = (lbl == (1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])))).astype(np.uint8)
    return cv2.erode(m, np.ones((7, 7), np.uint8))

def grade_face(nano, mask, clahe_blend=0.35, sat=1.08, clip=1.3):
    lab = cv2.cvtColor(nano, cv2.COLOR_BGR2LAB); L, A, B = cv2.split(lab)
    Lc = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(L)
    L2 = cv2.addWeighted(L, 1.0 - clahe_blend, Lc, clahe_blend, 0)
    A2 = np.clip(128 + (A.astype(np.float32) - 128) * sat, 0, 255).astype(np.uint8)
    B2 = np.clip(128 + (B.astype(np.float32) - 128) * sat, 0, 255).astype(np.uint8)
    out = cv2.cvtColor(cv2.merge([L2, A2, B2]), cv2.COLOR_LAB2BGR)
    mf = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2.0)[..., None]
    return np.clip(nano * (1 - mf) + out * mf, 0, 255).astype(np.uint8)

def lf_field(img_bgr, mask, sigma=EQ_SIGMA):
    m = mask.astype(np.float32); mb = cv2.GaussianBlur(m, (0, 0), sigma)
    lv = cv2.GaussianBlur(img_bgr.astype(np.float32) * m[..., None], (0, 0), sigma, borderType=cv2.BORDER_REFLECT) / np.maximum(mb, 0.03)[..., None]
    return lv.astype(np.float32), mb

def sample(img, x, y, nearest=False):
    n = int(np.size(x)); cols = min(n, 8192); rows = (n + cols - 1) // cols; pad = rows * cols - n
    xa = np.ascontiguousarray(x, dtype=np.float32).ravel(); ya = np.ascontiguousarray(y, dtype=np.float32).ravel()
    if pad:
        xa = np.concatenate([xa, np.zeros(pad, np.float32)]); ya = np.concatenate([ya, np.zeros(pad, np.float32)])
    r = cv2.remap(img, xa.reshape(rows, cols), ya.reshape(rows, cols),
                  cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    r = r.reshape(-1, *r.shape[2:])
    return r[:n]

# ---------------------------------------------------------------- targets, masks, LF fields
limg = {}; lmask = {}; lf = {}; mblur = {}
for tag, fn in FILES.items():
    im = cv2.imread(os.path.join(T, fn)); m = build_skin_mask(im)
    if tag == "F_front": im = grade_face(im, m)
    limg[tag] = im; lmask[tag] = m; lf[tag], mblur[tag] = lf_field(im, m)
    print("target %-8s loaded  mask %.1f%%" % (tag, 100.0 * m.mean()))
qf_anchor, rf_res, rf_keys = residuals_for("F_front", FITS["F_front"])
fF = FITS["F_front"]

# ---------------------------------------------------------------- rasterise UV triangles -> texel table
d = np.load(ARGS.tris); tuv = d["tuv"].astype(np.float64); tpos = d["tpos"].astype(np.float64)
tnrm = d["tnrm"].astype(np.float64); tm = d["tm"]; tz = d["tz"]
sel = np.nonzero((tm == 0) & (tz > 1.455) & ((np.abs(tpos[:, :, 0].mean(1)) < 0.088) | (tz > 1.56)))[0]
print("head/neck skin triangles selected:", len(sel), "of", int(((tm == 0) & (tz > 1.44)).sum()))
tid = np.full(H * W, -1, np.int32)
lam = np.zeros((H * W, 3), np.float32)
for ti in sel:
    a = tuv[ti]; x = a[:, 0] * W - 0.5; y = (1.0 - a[:, 1]) * H - 0.5
    x0 = max(int(np.floor(x.min())) - 0, 0); x1 = min(int(np.ceil(x.max())), W - 1)
    y0 = max(int(np.floor(y.min())), 0); y1 = min(int(np.ceil(y.max())), H - 1)
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1, dtype=np.float64), np.arange(y0, y1 + 1, dtype=np.float64))
    den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
    if abs(den) < 1e-12: continue
    l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
    l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
    l2 = 1.0 - l0 - l1
    eps = -0.02
    ins = (l0 >= eps) & (l1 >= eps) & (l2 >= eps)
    if not ins.any(): continue
    yy = gy[ins].astype(np.int64); xx = gx[ins].astype(np.int64); flat = yy * W + xx
    L = np.stack([l0[ins], l1[ins], l2[ins]], 1).clip(0.0, 1.0); L /= L.sum(1, keepdims=True)
    tid[flat] = ti; lam[flat] = L.astype(np.float32)
cov = tid >= 0
print("rasterised tessels: %d (%.1fs)" % (int(cov.sum()), time.time() - T0))
flat = np.nonzero(cov)[0]; T3 = tid[flat]; L = lam[flat].astype(np.float64)
P = np.einsum("ni,nij->nj", L, tpos[T3])                       # world m (N,3)
Nn = np.einsum("ni,nij->nj", L, tnrm[T3]); Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)
X = P[:, 0] * 1000.0; Y = P[:, 1] * 1000.0; Z = P[:, 2] * 1000.0

# ---------------------------------------------------------------- world-space ownership masks
fy = 1.0 - ss(Y, -22.0, -4.0)
eye_brow = fy * ss(Z, 1618.0, 1630.0) * (1.0 - ss(Z, 1691.0, 1703.0)) * (1.0 - ss(np.abs(X), 64.0, 78.0))
nose_wide = ss(Z, 1607.0, 1615.0) * (1.0 - ss(Z, 1658.0, 1672.0)) * (1.0 - ss(np.abs(X), 20.0, 33.0))
nose_base = ss(Z, 1588.0, 1598.0) * (1.0 - ss(Z, 1612.0, 1620.0)) * (1.0 - ss(np.abs(X), 12.0, 23.0))
nose = fy * np.maximum(nose_wide, nose_base)
mouth = fy * ss(Z, 1545.0, 1557.0) * (1.0 - ss(Z, 1600.0, 1611.0)) * (1.0 - ss(np.abs(X), 33.0, 46.0))
chin = fy * ss(Z, 1505.0, 1520.0) * (1.0 - ss(Z, 1552.0, 1564.0)) * (1.0 - ss(np.abs(X), 26.0, 40.0))
forehead = fy * ss(Z, 1658.0, 1672.0) * (1.0 - ss(Z, 1728.0, 1743.0)) * (1.0 - ss(np.abs(X), 44.0, 58.0))
cheek_front = 0.62 * fy * ss(Z, 1548.0, 1566.0) * (1.0 - ss(Z, 1640.0, 1656.0)) * (1.0 - ss(np.abs(X), 36.0, 56.0))
central = np.clip(np.maximum.reduce([eye_brow, nose, mouth, chin, forehead, cheek_front]), 0.0, 1.0)
sideL = ss(X, -8.0, 22.0); lat = ss(np.abs(X), 32.0, 58.0); supp = 1.0 - 0.995 * central
VM = {"F_front": np.ones_like(central),
      "Q_left": supp * (0.12 + 0.88 * sideL), "Q_right": supp * (0.12 + 0.88 * (1.0 - sideL)),
      "P_left": supp * lat * sideL, "P_right": supp * lat * (1.0 - sideL)}
for k in VM: VM[k] = np.clip(VM[k], 0.0, 1.0).astype(np.float32)

# ---------------------------------------------------------------- per-view sample + visibility
def proj_to_q(tag, P):
    fit = FITS[tag]; p = project(P, fit["az"]).astype(np.float32); N = 1536.0
    sc = fit["scale"] * (N / 1536.0); ph = np.radians(fit["rot_deg"]); c, s = np.cos(ph), np.sin(ph); t = fit["t"]
    qx = sc * (c * p[:, 0] - s * p[:, 1]) + t[0]; qy = sc * (s * p[:, 0] + c * p[:, 1]) + t[1]
    return p, qx.astype(np.float32), qy.astype(np.float32)

accW = np.zeros(len(flat), np.float64); accC = np.zeros((len(flat), 3), np.float64); wv = {}
# F_front RBF-warped q for all texels
pF, qFx0, qFy0 = proj_to_q("F_front", P)
cfx, cfy = rbf_corr(qFx0, qFy0, qf_anchor, rf_res); qF = (qFx0 + cfx, qFy0 + cfy)
LF_F = sample(lf["F_front"], qF[0], qF[1]).reshape(-1, 3); MB_F = sample(mblur["F_front"], qF[0], qF[1])
okFmask = sample(lmask["F_front"], qF[0], qF[1], True) > 0
VIEWS = [("F_front", 1.20, 0.24), ("Q_left", 1.15, 0.25), ("Q_right", 1.15, 0.25), ("P_left", 1.00, 0.26), ("P_right", 1.00, 0.26)]
EQG = (1.0 - ss(np.abs(X), 54.0, 78.0)) * ss(-Y, -15.0, 0.0) * ss(Z, 1460.0, 1500.0) * (1.0 - ss(Z, 1730.0, 1760.0))
vis_all = {}
tag_data = {}
for tag, bias, nvmin in VIEWS:
    fit = FITS[tag]; ex = cv2.imread(os.path.join(R, f"uv_{tag}.exr"), cv2.IMREAD_UNCHANGED); N = ex.shape[0]
    pex = cv2.imread(os.path.join(R, f"pos2_{tag}.exr"), cv2.IMREAD_UNCHANGED)
    p = project(P, fit["az"]).astype(np.float32)
    sc = fit["scale"] * (N / 1536.0); ph = np.radians(fit["rot_deg"]); c, s = np.cos(ph), np.sin(ph); t = fit["t"]
    qx = (sc * (c * p[:, 0] - s * p[:, 1]) + t[0]).astype(np.float32); qy = (sc * (s * p[:, 0] + c * p[:, 1]) + t[1]).astype(np.float32)
    if tag == "F_front": qx, qy = qF
    # visibility via pos2 EXR + alpha
    pxs, pys = p[:, 0], p[:, 1]
    def samp_ex(ch, x, y, border=0.0):
        xx = np.ascontiguousarray(x, dtype=np.float32); yy = np.ascontiguousarray(y, dtype=np.float32)
        n = xx.size; cols = min(n, 8192); rows = (n + cols - 1) // cols; pad = rows * cols - n
        if pad:
            xx = np.concatenate([xx, np.zeros(pad, np.float32)]); yy = np.concatenate([yy, np.zeros(pad, np.float32)])
        r = cv2.remap(ch, xx.reshape(rows, cols), yy.reshape(rows, cols), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=border)
        return r.reshape(-1)[:n]
    z = samp_ex(pex[..., 0], pxs, pys); y = samp_ex(pex[..., 1], pxs, pys) - 1.0; x = samp_ex(pex[..., 2], pxs, pys) - 1.0
    al = samp_ex(ex[..., 3], pxs, pys); nv_r = samp_ex(ex[..., 0], pxs, pys)
    err = np.sqrt((x - P[:, 0]) ** 2 + (y - P[:, 1]) ** 2 + (z - P[:, 2]) ** 2)
    vis = (al > 0.9) & (err < 0.004) & (nv_r > nvmin) & (pxs > 1) & (pxs < N - 2) & (pys > 1) & (pys < N - 2)
    # target sample
    mx = sample(lmask[tag], qx, qy, True) > 0
    col = sample(limg[tag], qx, qy).reshape(-1, 3).astype(np.float64)[:, ::-1]     # RGB
    # view vector & nv from smooth normal
    a = np.radians(fit["az"]); C = np.array([2.0 * np.sin(a), -0.02 - 2.0 * np.cos(a), 1.60])
    V = C - P; V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
    nv = np.clip((Nn * V).sum(1), 0.0, 1.0).astype(np.float32)
    vis_all[tag] = vis & mx & okFmask if tag == "F_front" else vis & mx
    tag_data[tag] = dict(qx=qx, qy=qy, col=col, nv=nv, vis=vis & mx, bias=bias, nvmin=nvmin)
    print("view %-8s visible+mask texels %d (%.1f%%)  %.1fs" % (tag, int((vis & mx).sum()), 100.0 * (vis & mx).mean(), time.time() - T0))

# side-view low-frequency colour equalisation toward F_front
dm = {}
for tag, bias, nvmin in VIEWS:
    if tag == "F_front": continue
    D = tag_data[tag]; qx, qy = D["qx"], D["qy"]
    LF_s = sample(lf[tag], qx, qy).reshape(-1, 3); MB_s = sample(mblur[tag], qx, qy)
    gate = EQG * ss(MB_s, 0.25, 0.65) * ss(MB_F, 0.25, 0.65)
    BGRdiff = (LF_F - LF_s)                     # note: LF arrays are BGR! LF_F sampled from BGR arrays -> BGR
    both = (gate > 0.6) & D["vis"] & vis_all["F_front"]
    dmean = np.median(BGRdiff[both], axis=0) if both.sum() > 500 else np.zeros(3)
    dm[tag] = dmean[::-1].round(2).tolist()     # store RGB
    corr = dmean[None, :] + (BGRdiff - dmean[None, :]) * gate[:, None]
    colrgb = D["col"] + corr[:, ::-1] * (D["vis"] & ((gate > 0.01) | both))[:, None]
    D["col_eq"] = np.clip(colrgb, 0, 255)
    print("  eq %-8s dmean(RGB) %s  both=%d  gate>0.5=%d" % (tag, dm[tag], int(both.sum()), int((gate > 0.5).sum())))
tag_data["F_front"]["col_eq"] = tag_data["F_front"]["col"]

for tag, bias, nvmin in VIEWS:
    D = tag_data[tag]; sel_ = D["vis"]
    w = (D["nv"].astype(np.float64) ** 4) * bias * VM[tag].astype(np.float64) * sel_
    wv[tag] = w
    accW += w; accC += D["col_eq"] * w[:, None]
print("weighted accumulation done %.1fs ; zero-weight texels %d (%.1f%%)" % (time.time() - T0, int((accW <= 1e-9).sum()), 100.0 * (accW <= 1e-9).mean()))
okw = accW > 1e-9
colT = np.zeros((len(flat), 3), np.float32); colT[okw] = (accC[okw] / accW[okw, None]).astype(np.float32)

# fill zero-weight texels (hidden/occluded in all 5 views) from nearest weighted texel
full = np.zeros((H, W, 3), np.float32)
full[flat[okw] // W, flat[okw] % W] = colT[okw]
hm = np.zeros((H, W), bool); hm.flat[flat] = True
wimg = np.zeros((H, W), np.uint8); wimg.flat[flat[okw]] = 1
wsrc = (1 - wimg)                                    # zeros at weighted texels
dist_w, lab_w = cv2.distanceTransformWithLabels(wsrc, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
wy, wx = np.nonzero(wimg)
lutw = np.zeros((int(lab_w.max()) + 1, 3), np.float32); lutw[lab_w[wy, wx]] = full[wy, wx]
hmfill = hm & (wimg == 0)
print("zero-weight headmask texels: %d ; max dist to weighted %.1f px ; filled via nearest (<=64px): %d" % (
    int(hmfill.sum()), float(dist_w[hmfill].max()) if hmfill.any() else 0.0, int((hmfill & (dist_w <= 64)).sum())))
sel_fill = hmfill & (dist_w <= 64)
full[sel_fill] = lutw[lab_w[sel_fill]]
deep = hmfill & (dist_w > 64)
if deep.any(): full[deep] = lutw[lab_w[deep]]; print("   deep fill:", int(deep.sum()))

# ---------------------------------------------------------------- compose final atlas: old outside, new head, padding from own nearest head texel
atlas = np.load(ATLAS_OLD); old = atlas[..., :3].astype(np.float32)
head_col = full  # valid on hm

# ---------------------------------------------------------------- optional final skin albedo grade (warm/brighten toward TARGET photos)
if ARGS.grade_r > 0.0:
    ga = np.array([ARGS.grade_r, ARGS.grade_g, ARGS.grade_b], np.float32); offs = np.array([float(v) for v in ARGS.grade_off.split(",")], np.float32)
    frontY = ss(-Y, 20.0, 32.0)
    def _eye(cx, cz):
        e = ((X - cx) / 20.0) ** 2 + ((Z - cz) / 10.0) ** 2
        return frontY * (1.0 - ss(e, 0.72, 1.35))                     # 1 inside painted eye zone
    prot_eye = np.maximum(_eye(36.5, 1656.5), _eye(-35.0, 1655.5))
    prot_brow = frontY * ss(Z, 1661.0, 1669.0) * (1.0 - ss(Z, 1688.0, 1698.0)) * ss(np.abs(X), 6.0, 12.0) * (1.0 - ss(np.abs(X), 58.0, 70.0))
    prot_lip = frontY * ss(Z, 1550.0, 1556.0) * (1.0 - ss(Z, 1581.0, 1590.0)) * (1.0 - ss(np.abs(X - 3.0), 24.0, 35.0))
    allow = (1.0 - prot_eye) * (1.0 - 0.88 * prot_brow) * (1.0 - 0.85 * prot_lip) * (1.0 - 0.55 * ss(Z, 1735.0, 1760.0))
    ws = np.zeros((H, W), np.float32); ws.flat[flat] = allow
    hc = head_col[hm].astype(np.float32)                                  # (Nhm, 3) RGB sRGB 0..255
    lum = hc @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = hc.max(1) - hc.min(1)
    l0, l1 = [float(v) for v in ARGS.grade_lum.split(",")]; s0, s1 = [float(v) for v in ARGS.grade_satgate.split(",")]
    gate = ss(lum, l0, l1) * ss(sat, s0, s1)
    w = (ws[hm] * gate)[:, None]
    gm = lum[:, None] + (hc - lum[:, None]) * ARGS.grade_sat
    gm = gm * ga[None, :] + offs[None, :]
    newc = hc * (1.0 - w) + np.clip(gm, 0.0, 255.0) * w
    head_col[hm] = newc.astype(np.float32)
    print("SKIN GRADE on=%d texels (mean w %.3f) ga %s off %s sat %.2f | hm median %s -> %s" % (
        int(hm.sum()), float(w.mean()), ga.round(3).tolist(), offs.tolist(), ARGS.grade_sat,
        np.median(hc, 0).round(1).tolist(), np.median(newc, 0).round(1).tolist()))
dist_p, lab_p = cv2.distanceTransformWithLabels((~hm).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
hy, hx = np.nonzero(hm)
luth = np.zeros((int(lab_p.max()) + 1, 3), np.float32); luth[lab_p[hy, hx]] = head_col[hy, hx]
out_rgb = old.copy(); out_rgb[hm] = head_col[hm]
ring = (~hm) & (dist_p <= PAD)
out_rgb[ring] = luth[lab_p[ring]]
out = np.concatenate([np.clip(out_rgb + 0.5, 0, 255).astype(np.uint8), atlas[..., 3:4]], axis=-1)
Image.fromarray(out, "RGBA").save(OUT_PNG); np.save(OUT_NPY, out)
print("SAVED", OUT_PNG, os.path.getsize(OUT_PNG), "replaced texels", int(hm.sum()), "+ padding", int(ring.sum()), "%.1fs" % (time.time() - T0))

# debug owner map
wt = np.stack([wv[tag] for tag, _, _ in VIEWS], 1)
dom = np.argmax(wt, 1).astype(np.uint8) + 1; dom[accW <= 1e-9] = 0
om = np.zeros((H * W, 3), np.uint8)
pal = np.array([[230, 230, 230], [90, 180, 255], [255, 170, 80], [120, 220, 140], [220, 130, 220], [80, 220, 220]], np.uint8)  # BGR; 0=none,1..5=views
om[flat] = pal[dom]
for zlo, zhi in [(1.44, 1.48), (1.48, 1.53), (1.53, 1.60), (1.60, 1.70), (1.70, 1.80)]:
    m = (Z >= zlo * 1000) & (Z < zhi * 1000) & (np.abs(X) < 85)
    print("   z %.2f-%.2f: texels %d  weighted %.1f%%" % (zlo, zhi, int(m.sum()), 100.0 * (accW[m] > 1e-9).mean() if m.any() else 0))
Image.fromarray(om.reshape(H, W, 3)).save(os.path.join(R, f"owner_rebuild{SUF}.png"))
for i, (tag, _, _) in enumerate(VIEWS): print("  owner texels %-8s: %d" % (tag, int((dom == i + 1).sum())))
json.dump({"dmean_rgb": dm, "f_res": {k: [round(float(a), 2), round(float(b), 2)] for k, (a, b) in zip(rf_keys, rf_res)},
           "coverage": {"footprint": int(hm.sum()), "zero_weight_filled": int(hmfill.sum())}}, open(os.path.join(R, f"bake{SUF}_meta.json"), "w"), indent=1)
