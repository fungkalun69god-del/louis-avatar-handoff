"""Fit per-view camera azimuth + 2D similarity (Nano turnaround pixel -> our G-buffer pixel) from landmarks."""
import json, os, numpy as np

L3 = json.load(open(r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\landmarks3d_w3.json"))
L3 = {k: np.array(v, dtype=np.float64) for k, v in L3.items()}

# Nano turnaround landmark pixels (read from grid overlays)
NANO = {
    "F_front": {"eyeR": (405, 405), "eyeL": (607, 403), "nose_tip": (507, 526), "subnasale": (507, 557), "stomion_c": (508, 628), "cornerR": (424, 630), "cornerL": (592, 627), "chin_bottom": (507, 752)},
    "Q_left": {"eyeR": (285, 402), "eyeL": (432, 398), "nose_tip": (305, 521), "subnasale": (345, 557), "cornerR": (300, 632), "cornerL": (415, 629), "chin_bottom": (360, 757)},
    "Q_right": {"eyeL": (725, 403), "eyeR": (553, 403), "nose_tip": (672, 528), "subnasale": (663, 557), "cornerL": (700, 620), "cornerR": (575, 633), "chin_bottom": (640, 746)},
    "P_left": {"eyeL": (332, 398), "nose_tip": (215, 512), "subnasale": (252, 556), "stomion_c": (250, 617), "chin_bottom": (300, 750)},
    "P_right": {"eyeR": (690, 402), "nose_tip": (806, 506), "subnasale": (760, 557), "stomion_c": (779, 621), "chin_bottom": (735, 745)},
}
RES = 1536; LENS = 135.0; SENSOR = 36.0; FPX = RES * LENS / SENSOR
D = 2.0; Y0 = -0.02; Z0 = 1.60


def cam_axes(az_deg):
    a = np.radians(az_deg)
    C = np.array([D * np.sin(a), Y0 - D * np.cos(a), Z0])
    f = np.array([-np.sin(a), np.cos(a), 0.0])           # forward (towards target)
    r = np.array([np.cos(a), np.sin(a), 0.0])            # image right
    u = np.array([0.0, 0.0, 1.0])                         # image up
    return C, f, r, u


def project(P, az_deg):
    C, f, r, u = cam_axes(az_deg)
    d = np.atleast_2d(P) - C
    zc = d @ f
    return np.stack([RES / 2 + FPX * (d @ r) / zc, RES / 2 - FPX * (d @ u) / zc], 1)


def fit_sim(p, q):
    """complex least squares q = a p + b; returns s, phi_deg, t."""
    pc = p[:, 0] + 1j * p[:, 1]; qc = q[:, 0] + 1j * q[:, 1]
    p0 = pc - pc.mean(); q0 = qc - qc.mean()
    a = np.sum(q0 * np.conj(p0)) / np.sum(np.abs(p0) ** 2)
    b = qc.mean() - a * pc.mean()
    res = np.abs(a * pc + b - qc)
    return abs(a), np.degrees(np.angle(a)), np.array([b.real, b.imag]), res


if __name__ == "__main__":
    import sys as _sys
    _lm = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rebuild", "landmarks3d_w3.json")
    _out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rebuild", "views_fit.json")
    if "--lm" in _sys.argv: _lm = _sys.argv[_sys.argv.index("--lm") + 1]
    if "--out" in _sys.argv: _out = _sys.argv[_sys.argv.index("--out") + 1]
    L3 = json.load(open(_lm)); L3 = {k: np.array(v, dtype=np.float64) for k, v in L3.items()}
    ranges = {"F_front": (-12, 12), "Q_left": (15, 50), "Q_right": (-50, -15), "P_left": (55, 88), "P_right": (-88, -55)}
    out = {}
    for tag, lm in NANO.items():
        keys = list(lm.keys())
        q = np.array([lm[k] for k in keys], dtype=np.float64)
        P = np.array([L3[k] for k in keys])
        best = None
        for az in np.arange(ranges[tag][0], ranges[tag][1] + 0.01, 0.5):
            p = project(P, az)
            s, phi, t, res = fit_sim(p, q)
            rms = float(np.sqrt((res ** 2).mean()))
            if best is None or rms < best[0]:
                best = (rms, float(az), s, phi, t, res)
        rms, az, s, phi, t, res = best
        print("%-8s az=%+5.1f deg  scale(Nano px per render px)=%.4f  rot=%+.2f deg  t=(%.1f, %.1f)  rms=%.2f px" % (tag, az, s, phi, t[0], t[1], rms))
        print("         residuals per landmark:", {k: round(float(r), 1) for k, r in zip(keys, res)})
        out[tag] = {"az": az, "scale": s, "rot_deg": phi, "t": [float(t[0]), float(t[1])], "rms": rms}
    json.dump(out, open(_out, "w"), indent=1)
    print("wrote", _out)

