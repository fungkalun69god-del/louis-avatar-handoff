p=r"C:\Users\user\AvatarProject\texture_work\face_rig\make_spec2.py"
s=open(p,encoding="utf-8").read()
def rep(old,new):
    global s
    assert old in s, old[:80]
    s=s.replace(old,new,1)
rep('("cheekSquint_L", 0.72), ("cheekSquint_R", 0.72),','("cheekSquint_L", 0.85), ("cheekSquint_R", 0.85),')
rep('("mouthDimple_L", 0.48), ("mouthDimple_R", 0.48),','("mouthDimple_L", 0.60), ("mouthDimple_R", 0.60),')
open(p,"w",encoding="utf-8").write(s)
p=r"C:\Users\user\AvatarProject\v7_face_render.py"
s=open(p,encoding="utf-8").read()
rep('("31_mix_smile_soft", [(M, "smile.L", 0.68), (M, "smile.R", 0.70),','("31_mix_smile_soft", [(M, "smile.L", 0.78), (M, "smile.R", 0.80),')
rep('(M, "cheek.R", 0.82), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.88), (M, "smile.L", 0.35), (M, "cheek.L", 0.52),','(M, "cheek.R", 0.92), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 1.00), (M, "smile.L", 0.35), (M, "cheek.L", 0.52),')
rep('WINK_SMIRK = [(E, "blink.R", 0.95), (M, "cheek.R", 0.82), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.88),','WINK_SMIRK = [(E, "blink.R", 0.95), (M, "cheek.R", 0.92), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 1.00),')
open(p,"w",encoding="utf-8").write(s)
p=r"C:\Users\user\AvatarProject\v7_face_rig2.py"
s=open(p,encoding="utf-8").read()
rep('''    kb = mesh_ob.shape_key_add(name="F_smileFix", from_mix=False)
    kb.data.foreach_set("co", (base + d / 1000.0).ravel())''','''    d *= 1.35   # Gemini round-4: F_smileFix 1.0 -> 1.35
    kb = mesh_ob.shape_key_add(name="F_smileFix", from_mix=False)
    kb.data.foreach_set("co", (base + d / 1000.0).ravel())''')
open(p,"w",encoding="utf-8").write(s)
print("round4 patched")
