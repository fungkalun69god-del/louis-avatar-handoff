p=r"C:\Users\user\AvatarProject\texture_work\face_rig\make_spec2.py"
s=open(p,encoding="utf-8").read()
a=s.index('K("F_eyeWide_L"'); b=s.index('# ---------------------------------------------------------------- mouth')
s=s[:a]+'''K("F_eyeWide_L",     {"t68": 1.15})   # v8: eyelid-only widening (no t20/t21 eyeball stretch, no negative t28/29)
K("F_eyeWide_R",     {"t69": 1.15})

'''+s[b:]
a=s.index('K("F_mouthSmile",'); b=s.index('K("F_mouthFrown",')
s=s[:a]+'''# v8 smile: less outer stretch (t42/43), add corner lift (t50/52) + cheek raise (t58/59) -> lifted, not wide
K("F_mouthSmile",    {"t32": 0.78, "t33": 0.78, "t10": 0.50, "t11": 0.50, "t50": 0.18, "t52": 0.18,
                      "t58": 0.22, "t59": 0.22, "t42": 0.09, "t43": 0.09, "t4": 0.28, "t5": 0.28})
K("F_mouthSmile_L",  {"t32": 0.85, "t10": 0.25, "t50": 0.15, "t58": 0.20, "t4": 0.18})
K("F_mouthSmile_R",  {"t33": 0.85, "t11": 0.25, "t52": 0.15, "t59": 0.20, "t5": 0.18})
# v8 smirk: strong one-sided corner lift + corner pull + upper-lip raise (t70/71) + nasolabial/cheek (t58/59)
K("F_mouthSmirk_L",  {"t50": 0.55, "t32": 0.20, "t10": 0.35, "t70": 0.15, "t58": 0.25, "t4": 0.12})
K("F_mouthSmirk_R",  {"t52": 0.55, "t33": 0.20, "t11": 0.35, "t71": 0.15, "t59": 0.25, "t5": 0.12})
'''+s[b:]
a=s.index('RECIPES = collections.OrderedDict(['); b=s.index('for name, rec in RECIPES.items():')
s=s[:a]+'''RECIPES = collections.OrderedDict([
    ("F_expr_neutral",  {"eyeSquint_L": 0.08, "eyeSquint_R": 0.08, "mouthSmile": 0.05}),
    ("F_expr_smile",    {"mouthSmile_R": 0.32, "mouthSmile_L": 0.32, "eyeSquint_L": 0.20, "eyeSquint_R": 0.20}),
    ("F_expr_smirk",    {"mouthSmirk_R": 0.60, "mouthSmirk_L": 0.08, "mouthSmile_L": 0.12,
                         "eyeSquint_L": 0.22, "eyeSquint_R": 0.20, "browRaise_L": 0.10}),
    ("F_expr_laugh",    {"mouthSmile": 0.95, "eyeBlink_L": 0.90, "eyeBlink_R": 0.90, "jawOpen": 0.34,
                         "lipUpperUp_L": 0.42, "lipUpperUp_R": 0.40, "lipLowerDown": 0.18,
                         "eyeSquint_L": 0.18, "eyeSquint_R": 0.18, "browRaise_L": 0.12, "browRaise_R": 0.12}),
    ("F_expr_surprise", {"browInnerUp": 0.55, "browOuterUp_L": 0.34, "browOuterUp_R": 0.34,
                         "eyeWide_L": 0.70, "eyeWide_R": 0.70, "jawOpen": 0.46, "mouthPucker": 0.48,
                         "lipLowerDown": 0.10}),
    ("F_expr_pout",     {"browInnerUp": 0.55, "browDown_L": 0.10, "browDown_R": 0.10,
                         "mouthPucker": 0.85, "lipLowerDown": 0.12, "lipPress": 0.18, "mouthFrown": 0.55,
                         "eyeWide_L": 0.18, "eyeWide_R": 0.18, "eyeSquint_L": 0.18, "eyeSquint_R": 0.18}),
    ("F_expr_angry",    {"browDown_L": 0.85, "browDown_R": 0.85, "eyeSquint_L": 0.42, "eyeSquint_R": 0.42,
                         "lipPress": 0.45, "mouthFrown": 0.65, "snarl_L": 0.18, "snarl_R": 0.18,
                         "lipUpperUp_L": 0.15, "lipUpperUp_R": 0.15}),
    ("F_expr_sad",      {"browInnerUp": 0.62, "mouthFrown": 0.40, "lipPress": 0.15, "mouthPucker": 0.10,
                         "eyeWide_L": 0.12, "eyeWide_R": 0.12, "eyeSquint_L": 0.10, "eyeSquint_R": 0.10}),
    ("F_expr_disgust",  {"snarl_L": 0.42, "snarl_R": 0.34, "browDown": 0.35, "eyeSquint_L": 0.35, "eyeSquint_R": 0.35,
                         "lipPress": 0.22, "mouthFrown": 0.22}),
])
'''+s[b:]
open(p,"w",encoding="utf-8").write(s)
print("make_spec2 patched")
