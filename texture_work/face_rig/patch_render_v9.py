p=r"C:\Users\user\AvatarProject\v7_face_render.py"
s=open(p,encoding="utf-8").read()
def rep(old,new):
    global s
    assert old in s, old[:70]
    s=s.replace(old,new,1)
rep('''    ("31_mix_smile_soft", [(M, "smile", 0.60), (M, "smirk.L", 0.15), (M, "smirk.R", 0.15), (E, "squint.L", 0.55), (E, "squint.R", 0.55), (J, "open", 0.12)]),''',
    '''    ("31_mix_smile_soft", [(M, "smile.L", 0.55), (M, "smile.R", 0.58), (M, "cheek.L", 0.45), (M, "cheek.R", 0.45), (E, "squint.L", 0.40), (E, "squint.R", 0.40), (M, "dimple.L", 0.25), (M, "dimple.R", 0.25), (L, "press", 0.15), (J, "open", 0.06)]),''')
rep('''    ("32_mix_wink_smirk", [(E, "blink.R", 0.97), (M, "smirk.L", 0.90), (E, "squint.R", 0.55), (B, "down.R", 0.18), (M, "smile.L", 0.15)]),''',
    '''    ("32_mix_wink_smirk", [(E, "blink.R", 0.95), (M, "cheek.R", 0.70), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.75), (M, "smile.L", 0.35), (M, "cheek.L", 0.40), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]),''')
rep('''    ("34_mix_smile_open", [(M, "smile", 0.90), (J, "open", 0.42), (E, "squint.L", 0.55), (E, "squint.R", 0.55), (L, "upperLip.L", 0.15), (L, "upperLip.R", 0.15)]),''',
    '''    ("34_mix_smile_open", [(M, "smile.L", 0.82), (M, "smile.R", 0.85), (M, "cheek.L", 0.72), (M, "cheek.R", 0.72), (E, "squint.L", 0.62), (E, "squint.R", 0.62), (M, "dimple.L", 0.28), (M, "dimple.R", 0.28), (L, "upperLip.L", 0.28), (L, "upperLip.R", 0.28), (L, "lowerLip.down", 0.18), (J, "open", 0.36)]),''')
rep('''WINK_SMIRK = [(E, "blink.R", 0.97), (M, "smirk.L", 0.90), (E, "squint.R", 0.55), (B, "down.R", 0.18), (M, "smile.L", 0.15)]''',
    '''WINK_SMIRK = [(E, "blink.R", 0.95), (M, "cheek.R", 0.70), (E, "squint.R", 0.65), (B, "down.R", 0.22), (M, "smirk.L", 0.75), (M, "smile.L", 0.35), (M, "cheek.L", 0.40), (M, "dimple.L", 0.40), (L, "upperLip.L", 0.12)]''')
open(p,"w",encoding="utf-8").write(s)
print("render recipes patched")
