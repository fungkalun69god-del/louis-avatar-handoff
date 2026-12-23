"""Stage 2e displacement field W4 = W3 + conservative lip refinement measured against the accepted
Nano Banana TARGET turnaround (F_front overlay):
  * mouth corners outward +1.15 mm / side (total lip width +2.3 mm, target lips are slightly wider),
  * upper + lower vermilion forward +0.80 mm (fuller lips in 3/4 and profile),
  * upper vermilion border up +0.35 mm, lower lip bottom down -0.40 mm (slightly fuller lip bodies).
Everything else stays exactly W3 (accepted profile untouched).
World metres in/out; mm inside W4_mm(). x = character left = image right, y = back, z = up.
"""
import numpy as np
from v7_resculpt_field3 import W as W3


def gauss(x, c, s):
    return np.exp(-((np.asarray(x, dtype=np.float64) - c) / s) ** 2)


def W4_mm(x, y, z):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64); z = np.asarray(z, dtype=np.float64)
    ax = np.abs(x)
    lipw = np.exp(-(x / 23.0) ** 4); lipwl = np.exp(-(x / 21.0) ** 4)
    dx = np.zeros_like(x)                                  # mouth width already matches TARGET (no widening)
    dy = -0.75 * gauss(z, 1580.5, 3.4) * lipw - 0.75 * gauss(z, 1565.5, 4.3) * lipwl
    dz = +0.30 * gauss(z, 1582.5, 2.8) * lipw - 0.35 * gauss(z, 1561.0, 3.6) * lipwl
    return dx, dy, dz


def W(V):
    """Incremental W4 field (src mesh is ALREADY the W3 result): returns W4 positions directly."""
    V = np.asarray(V, dtype=np.float64)
    dx, dy, dz = W4_mm(V[:, 0] * 1000.0, V[:, 1] * 1000.0, V[:, 2] * 1000.0)
    return V + np.stack([dx, dy, dz], 1) * 0.001


def W_full(V):
    """W3 followed by W4 (only for reference / tests starting from the pre-W3 texfix mesh)."""
    V3 = W3(np.asarray(V, dtype=np.float64))
    dx, dy, dz = W4_mm(V3[:, 0] * 1000.0, V3[:, 1] * 1000.0, V3[:, 2] * 1000.0)
    return V3 + np.stack([dx, dy, dz], 1) * 0.001


if __name__ == "__main__":
    import json, os
    L3 = json.load(open(r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\landmarks3d_w3.json"))
    for k, v in L3.items():
        p = W(np.array([v], dtype=np.float64))[0]
        d = (p - np.array(v)) * 1000.0
        if np.linalg.norm(d) > 0.02: print("lm %-12s W3->W4 d(mm) %s" % (k, [round(float(a), 2) for a in d]))
