"""Update 3D landmarks for W4 = W3 + W4_mm displacement on the W3 surface points."""
import json, sys, os
import numpy as np
sys.path.insert(0, r"C:\Users\user\AvatarProject")
from v7_resculpt_field4 import W4_mm
R = r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild"
L3 = json.load(open(os.path.join(R, "landmarks3d_w3.json")))
L4 = {}
for k, v in L3.items():
    p = np.array(v, dtype=np.float64)
    dx, dy, dz = W4_mm(p[0] * 1000.0, p[1] * 1000.0, p[2] * 1000.0)
    L4[k] = (p + np.array([float(dx), float(dy), float(dz)]) * 0.001).tolist()
    if abs(dx) + abs(dy) + abs(dz) > 0.02: print("lm %-12s W4 delta mm (%.2f, %.2f, %.2f)" % (k, float(dx), float(dy), float(dz)))
json.dump(L4, open(os.path.join(R, "landmarks3d_w4.json"), "w"), indent=1)
print("wrote landmarks3d_w4.json")
