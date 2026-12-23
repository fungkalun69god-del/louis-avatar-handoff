"""Stage 2d displacement field W3(p): gentle 'TARGET turnaround' proportion fit on top of the texfix
geometry (user feedback: the Stage 2c resculpt overshot -> this one is mild and measured against the
Nano Banana turnaround front view F_front.png: IPD/head-height, cheek/jaw/temple widths, eye->chin).

Measured target ratios (Nano F_front, IPD = 202 px):
  temple width 2.28 IPD, cheek (eyes+0.8 IPD) 1.95 IPD, jaw (eyes+1.3 IPD) 1.61 IPD,
  eye->subnasale 0.76 IPD, eye->stomion 1.11 IPD, eye->chin bottom 1.72 IPD.
Ours (texfix, IPD 331 px): 2.01, 1.77, 1.43, 0.68, 1.06, ~1.61.
W3: eyes closer together (-6 %), cheeks +3.5 %, jaw +4 %, chin pad +3 %, temples/cranium +5.5 %,
nose subnasale/philtrum down 1.2 mm, chin bottom down 1.3 mm, mild nose refinement (slim bridge /
alae -8..-10 %, tip forward +2.3 mm, down 0.7 mm, slight dorsal hump), lips +0.5 mm forward.

Units: millimetres inside W_mm(), metres in/out.  x = character's left = image-right, y = back, z = up.
"""
import numpy as np


def ss(x, a, b):
    t = np.clip((np.asarray(x, dtype=np.float64) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def gauss(x, c, s):
    return np.exp(-((np.asarray(x, dtype=np.float64) - c) / s) ** 2)


def interp(z, pts):
    zs = np.array([p[0] for p in pts], dtype=np.float64); vs = np.array([p[1] for p in pts], dtype=np.float64)
    return np.interp(z, zs, vs)


_KZ = [(1588, 0.0), (1594, 0.03), (1598, 0.05), (1604, 0.06), (1610, 0.06), (1616, 0.06), (1622, 0.055),
       (1632, 0.06), (1640, 0.06), (1648, 0.06), (1654, 0.045), (1658, 0.02), (1664, 0.0)]
_XA = [(1588, 18.0), (1598, 22.0), (1608, 24.0), (1620, 22.0), (1635, 18.0), (1650, 16.0), (1664, 14.0)]
_XB = [(1588, 34.0), (1598, 38.0), (1608, 42.0), (1620, 38.0), (1635, 34.0), (1650, 32.0), (1664, 30.0)]
_FWD = [(1592, 0.0), (1596, 0.05), (1598, 0.2), (1602, 0.6), (1606, 1.1), (1610, 1.9), (1614, 2.3),
        (1618, 2.0), (1622, 1.5), (1626, 1.3), (1630, 1.4), (1636, 1.6), (1642, 1.8), (1648, 1.5),
        (1652, 0.8), (1656, 0.3), (1660, 0.0), (1668, 0.0)]
_SIG = [(1592, 9.0), (1602, 11.0), (1610, 12.0), (1618, 12.0), (1626, 13.0), (1640, 14.0), (1650, 14.0), (1668, 13.0)]

P = dict(
    eye_squeeze=0.060, alar_extra=0.032, tip_extra=0.024,
    cheek=0.035, jaw=0.040, chin=0.030, skull=0.055,
    tuck_back=0.40, nasion_back=0.20, lips_fwd=0.50, droop=0.70, droop_low=0.30, columella=0.25,
    nosebase_down=1.2, chin_down=1.3,
)


def W_mm(x, y, z, P=P):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64); z = np.asarray(z, dtype=np.float64)
    ax = np.abs(x)
    # ---------------- lateral: nose slim + eye squeeze (k>0 shrinks |x|), cheeks/jaw/skull widen (k<0)
    kz = interp(z, _KZ)
    wnose = 1.0 - ss(ax, interp(z, _XA), interp(z, _XB))
    k = kz * wnose
    k = k + P["alar_extra"] * gauss(z, 1606.0, 8.0) * ss(ax, 6.0, 14.0) * (1.0 - ss(ax, 26.0, 36.0))
    k = k + P["tip_extra"] * gauss(z, 1612.0, 9.0) * (1.0 - ss(ax, 18.0, 30.0))
    # eye-zone squeeze (IPD -6 %)
    k = k + P["eye_squeeze"] * ss(z, 1622.0, 1632.0) * (1.0 - ss(z, 1672.0, 1686.0)) * ss(ax, 6.0, 13.0) * (1.0 - ss(ax, 46.0, 60.0))
    # widen: cheekbones (below the eye squeeze band), jaw, chin pad, temples / cranium
    k = k - P["cheek"] * ss(z, 1548.0, 1568.0) * (1.0 - ss(z, 1648.0, 1672.0)) * ss(ax, 30.0, 42.0)
    wjz = ss(z, 1512.0, 1536.0) * (1.0 - ss(z, 1570.0, 1596.0))
    k = k - P["jaw"] * wjz * ss(ax, 24.0, 40.0)
    k = k - P["chin"] * wjz * gauss(x, 0.0, 20.0) * (1.0 - ss(ax, 28.0, 40.0))
    k = k - P["skull"] * ss(z, 1668.0, 1698.0) * ss(ax, 28.0, 48.0)
    dx = -k * x
    # ---------------- forward / back (y)
    dy = -interp(z, _FWD) * gauss(x, 0.0, interp(z, _SIG))
    dy = dy + P["tuck_back"] * gauss(z, 1602.0, 3.5) * gauss(x, 0.0, 8.0)
    dy = dy + P["nasion_back"] * gauss(z, 1657.0, 3.5) * gauss(x, 0.0, 9.0)
    dy = dy - P["lips_fwd"] * gauss(z, 1572.0, 11.0) * np.exp(-(x / 24.0) ** 4)
    # ---------------- vertical (z)
    dz = -(P["droop"] * gauss(z, 1613.0, 5.0) + P["droop_low"] * gauss(z, 1603.0, 4.5)) * gauss(x, 0.0, 9.0)
    dz = dz - P["columella"] * gauss(z, 1600.0, 4.0) * gauss(x, 0.0, 5.0)
    # nose base / philtrum top down 1.2 mm (slightly longer nose, philtrum shorter)
    dz = dz - P["nosebase_down"] * gauss(z, 1594.0, 5.5) * gauss(x, 0.0, 16.0)
    # chin bottom down 1.3 mm (slightly longer chin)
    dz = dz - P["chin_down"] * (1.0 - ss(z, 1548.0, 1568.0)) * ss(z, 1500.0, 1530.0) * gauss(x, 0.0, 24.0)
    return dx, dy, dz


def W(V, P=P):
    V = np.asarray(V, dtype=np.float64)
    dx, dy, dz = W_mm(V[:, 0] * 1000.0, V[:, 1] * 1000.0, V[:, 2] * 1000.0, P)
    return V + np.stack([dx, dy, dz], 1) * 0.001


if __name__ == "__main__":
    import os
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "texture_work", "face_rig", "gbuffer")
    V = np.load(os.path.join(base, "neutral_eval.npz"))["V"]; V2 = W(V)
    d = (V2 - V) * 1000.0
    print("|d| max %.2f mm; moved>0.05mm: %d of %d" % (np.linalg.norm(d, axis=1).max(), int((np.linalg.norm(d, axis=1) > 0.05).sum()), len(V)))
    for zc in [1656, 1646, 1632, 1618, 1604, 1590, 1576, 1560, 1546]:
        for nm, VV in (("old", V), ("new", V2)):
            m = np.abs(VV[:, 2] * 1000 - zc) < 1.6
            xs = VV[m, 0] * 1000; ys = VV[m, 1] * 1000
            sel = (np.abs(xs) < 95) & (ys < 10)
            nose = np.abs(xs[(np.abs(xs) < 40) & (ys < -52)]).max() if ((np.abs(xs) < 40) & (ys < -52)).any() else 0
            face = np.abs(xs[sel]).max() if sel.any() else 0
            if nm == "old": o = (nose, face)
            else: print("  z=%4d nose half %5.1f -> %5.1f (%+.0f%%) | face half %5.1f -> %5.1f (%+.1f%%)" % (zc, o[0], nose, 100 * (nose / o[0] - 1) if o[0] else 0, o[1], face, 100 * (face / o[1] - 1)))
    for nm, x9, y9, z9 in [("eyeL(geo)", -31.7, 1647, 0), ("eyeR(geo)", 35.1, 1647, 0), ("noseTip", 0, 1612, 0), ("subnasale", 0, 1596, 0), ("chinBottom", 0, 1536, 0)]:
        if z9: continue
        m = (np.abs(V[:, 0] * 1000 - x9) < 3.0) & (np.abs(V[:, 2] * 1000 - y9) < 2.5)
        if m.any():
            i = np.nonzero(m)[0][np.argmin(V[m, 1])]
            print("  %-11s old (x=%.1f,y=%.1f,z=%.1f) -> new (x=%.1f,y=%.1f,z=%.1f)" % (nm, V[i, 0] * 1000, V[i, 1] * 1000, V[i, 2] * 1000, V2[i, 0] * 1000, V2[i, 1] * 1000, V2[i, 2] * 1000))
