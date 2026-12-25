p=r"C:\Users\user\AvatarProject\v7_face_rig2.py"
s=open(p,encoding="utf-8").read()
def rep(old,new):
    global s
    assert old in s, old[:70]
    s=s.replace(old,new,1)
rep("    zc = 1565.8 + 2.9 * (1.0 - (1.0 - s) ** 1.6) - 0.5 * ss(s, 0.86, 1.0)",
    "    zc = 1561.6 + 2.7 * (1.0 - (1.0 - s) ** 1.6) - 0.4 * ss(s, 0.86, 1.0)   # v8: tongue rests on the floor, well below the upper incisal edges")
rep("    hh = (4.1 + 0.5 * math.sin(math.pi * s) - 0.8 * ss(s, 0.7, 1.0)) * k",
    "    hh = (3.7 + 0.5 * math.sin(math.pi * s) - 0.7 * ss(s, 0.7, 1.0)) * k")
rep('mat_tongue = make_simple_mat("Tongue", "A8575C", 0.36, sss=0.20, radius=(1.0, 0.28, 0.18), scale=0.004, spec=0.32, ior=1.40)',
    'mat_tongue = make_simple_mat("Tongue", "8C4449", 0.38, sss=0.16, radius=(1.0, 0.28, 0.18), scale=0.004, spec=0.30, ior=1.40)')
open(p,"w",encoding="utf-8").write(s)
p2=r"C:\Users\user\AvatarProject\texture_work\face_rig\make_spec2.py"
t=open(p2,encoding="utf-8").read()
old3='''"eyeWide_L": 0.70, "eyeWide_R": 0.70, "jawOpen": 0.45, "mouthPucker": 0.66,
                         "lipLowerDown": 0.06}),'''
new3='''"eyeWide_L": 0.70, "eyeWide_R": 0.70, "jawOpen": 0.45, "mouthPucker": 0.62,
                         "lipUpperUp_L": 0.20, "lipUpperUp_R": 0.20, "lipLowerDown": 0.04}),'''
assert old3 in t
t=t.replace(old3,new3,1)
open(p2,"w",encoding="utf-8").write(t)
print("patched tongue + surprise")
