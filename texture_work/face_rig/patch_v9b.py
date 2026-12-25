p=r"C:\Users\user\AvatarProject\texture_work\face_rig\make_spec2.py"
s=open(p,encoding="utf-8").read()
def rep(old,new):
    global s
    assert old in s, old[:80]
    s=s.replace(old,new,1)
rep('''SMILE_TARGET = collections.OrderedDict([
    ("mouthSmile_L", 0.62), ("mouthSmile_R", 0.65),
    ("cheekSquint_L", 0.55), ("cheekSquint_R", 0.55),
    ("eyeSquint_L", 0.45), ("eyeSquint_R", 0.45),
    ("mouthDimple_L", 0.35), ("mouthDimple_R", 0.35),
    ("lipPress", 0.22),
    ("snarl_L", 0.10), ("snarl_R", 0.10),
])''','''SMILE_TARGET = collections.OrderedDict([
    ("mouthSmile_L", 0.78), ("mouthSmile_R", 0.82),
    ("cheekSquint_L", 0.72), ("cheekSquint_R", 0.72),
    ("eyeSquint_L", 0.45), ("eyeSquint_R", 0.45),
    ("mouthDimple_L", 0.48), ("mouthDimple_R", 0.48),
    ("lipPress", 0.14),
    ("snarl_L", 0.10), ("snarl_R", 0.10),
])''')
rep('''"jawOpen": 0.50, "lipUpperUp_L": 0.42, "lipUpperUp_R": 0.40, "lipLowerDown": 0.18,
                         "eyeSquint_L": 0.18, "eyeSquint_R": 0.18, "browRaise_L": 0.12, "browRaise_R": 0.12,
                         "cheekSquint_L": 0.78, "cheekSquint_R": 0.78, "snarl": 0.22,''','''"jawOpen": 0.58, "lipUpperUp_L": 0.42, "lipUpperUp_R": 0.40, "lipLowerDown": 0.18,
                         "eyeSquint_L": 0.18, "eyeSquint_R": 0.18, "browRaise_L": 0.12, "browRaise_R": 0.12,
                         "cheekSquint_L": 0.88, "cheekSquint_R": 0.88, "snarl": 0.22,''')
rep('''"eyeWide_L": 0.80, "eyeWide_R": 0.80, "jawOpen": 0.60, "mouthPucker": 0.43,''','''"eyeWide_L": 0.90, "eyeWide_R": 0.90, "jawOpen": 0.60, "mouthPucker": 0.32,''')
open(p,"w",encoding="utf-8").write(s)

p=r"C:\Users\user\AvatarProject\v7_face_render.py"
s=open(p,encoding="utf-8").read()
rep('''("31_mix_smile_soft", [(M, "smile.L", 0.55), (M, "smile.R", 0.58), (M, "cheek.L", 0.45), (M, "cheek.R", 0.45), (E, "squint.L", 0.40), (E, "squint.R", 0.40), (M, "dimple.L", 0.25), (M, "dimple.R", 0.25), (L, "press", 0.15), (J, "open", 0.06)]),''',
    '''("31_mix_smile_soft", [(M, "smile.L", 0.68), (M, "smile.R", 0.70), (M, "cheek.L", 0.58), (M, "cheek.R", 0.58), (E, "squint.L", 0.40), (E, "squint.R", 0.40), (M, "dimple.L", 0.30), (M, "dimple.R", 0.30), (L, "press", 0.15), (J, "open", 0.06)]),''')
rep('''("34_mix_smile_open", [(M, "smile.L", 0.82), (M, "smile.R", 0.85), (M, "cheek.L", 0.72), (M, "cheek.R", 0.72), (E, "squint.L", 0.62), (E, "squint.R", 0.62), (M, "dimple.L", 0.28), (M, "dimple.R", 0.28), (L, "upperLip.L", 0.28), (L, "upperLip.R", 0.28), (L, "lowerLip.down", 0.18), (J, "open", 0.36)]),''',
    '''("34_mix_smile_open", [(M, "smile.L", 0.92), (M, "smile.R", 0.95), (M, "cheek.L", 0.72), (M, "cheek.R", 0.72), (E, "squint.L", 0.62), (E, "squint.R", 0.62), (M, "dimple.L", 0.28), (M, "dimple.R", 0.28), (L, "upperLip.L", 0.36), (L, "upperLip.R", 0.36), (L, "lowerLip.down", 0.18), (J, "open", 0.36)]),''')
rep('''(M, "cheek.R", 0.70), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.75), (M, "smile.L", 0.35), (M, "cheek.L", 0.40), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]),''',
    '''(M, "cheek.R", 0.82), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.88), (M, "smile.L", 0.35), (M, "cheek.L", 0.52), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]),''')
rep('''WINK_SMIRK = [(E, "blink.R", 0.95), (M, "cheek.R", 0.70), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.75), (M, "smile.L", 0.35), (M, "cheek.L", 0.40), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]''',
    '''WINK_SMIRK = [(E, "blink.R", 0.95), (M, "cheek.R", 0.82), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.88), (M, "smile.L", 0.35), (M, "cheek.L", 0.52), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]''')
open(p,"w",encoding="utf-8").write(s)

p=r"C:\Users\user\AvatarProject\v7_face_rig2.py"
s=open(p,encoding="utf-8").read()
old='''_laugh_fix()

# =====================================================================================
# 7b. FaceLashes'''
new='''_laugh_fix()

# Sculpted smile correction (Gemini round-3 advice): the smash of weights still leaves the
# lip arc a little flat, no nasolabial line and a shallow cheek apple.  Additive key F_smileFix
# driven by SUM(preset smile, mouth smile) so 10_smile / face_rig_smile get:
#   mouth corners +1.5 mm up, nasolabial fold -1.2 mm in (+ faint cheek swell lateral),
#   cheek apple +1.0 mm out.  Only the pure smile slider/preset uses it (smile.L/.R mixes don't).
def _smile_fix():
    n_ = len(me.vertices); base = np.empty(n_ * 3)
    key.key_blocks["Basis"].data.foreach_get("co", base); base = base.reshape(-1, 3)
    P = base * 1000.0; x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); sx = np.sign(x)
    front = (y < -80).astype(float)
    d = np.zeros((n_, 3))
    # cheek apple +1.0 mm out (lateral) with a hint of forward push
    g = np.exp(-((ax - 34.0) / 15.0) ** 2 - ((z - 1598.0) / 11.0) ** 2) * front
    d[:, 0] += 1.0 * g * sx; d[:, 1] -= 0.4 * g
    # nasolabial fold: -1.2 mm in along the alar-to-corner curve, faint +0.5 mm swell just lateral
    pts = np.array([(18.0, 1586.0), (27.0, 1570.0), (33.0, 1554.0)])
    q = np.stack([ax, z], 1); dist = np.full(n_, 1e9); side = np.zeros(n_)
    for A_, B_ in zip(pts[:-1], pts[1:]):
        t = np.clip(((q - A_) @ (B_ - A_)) / ((B_ - A_) @ (B_ - A_)), 0, 1)
        c = A_ + t[:, None] * (B_ - A_); dd = np.linalg.norm(q - c, axis=1)
        m = dd < dist; dist[m] = dd[m]; side[m] = np.sign(q[m, 0] - c[m, 0])
    d[:, 1] += 1.2 * np.exp(-(dist / 2.2) ** 2) * front
    d[:, 1] -= 0.5 * np.exp(-((dist - 4.5) / 3.0) ** 2) * (side > 0) * front
    # mouth corners +1.5 mm up, +0.5 mm out
    h = np.exp(-((ax - 25.0) / 9.0) ** 2 - ((z - 1553.0) / 8.0) ** 2) * front
    d[:, 2] += 1.5 * h; d[:, 0] += 0.5 * h * sx
    kb = mesh_ob.shape_key_add(name="F_smileFix", from_mix=False)
    kb.data.foreach_set("co", (base + d / 1000.0).ravel())
    fc = kb.driver_add("value"); dr = fc.driver; dr.type = "SUM"
    for dp in ('pose.bones["FACIAL_Presets"]["smile"]', 'pose.bones["FACIAL_Mouth"]["smile"]'):
        v = dr.variables.new(); v.name = "v"; v.type = "SINGLE_PROP"
        v.targets[0].id = arm; v.targets[0].data_path = dp
_smile_fix()

# =====================================================================================
# 7b. FaceLashes'''
assert old in s
s=s.replace(old,new,1)
open(p,"w",encoding="utf-8").write(s)
print("v9b patched")
