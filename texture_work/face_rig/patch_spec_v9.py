p=r"C:\Users\user\AvatarProject\texture_work\face_rig\make_spec2.py"
s=open(p,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)>=1, old[:80]
    s=s.replace(old,new,cnt)

# 1) remove old combined F_mouthSmile definition (moved to presets section as a recipe)
old_smile = '''K("F_mouthSmile",    {"t32": 0.78, "t33": 0.78, "t10": 0.50, "t11": 0.50, "t50": 0.18, "t52": 0.18,
                      "t58": 0.22, "t59": 0.22, "t42": 0.09, "t43": 0.09, "t4": 0.28, "t5": 0.28})
'''
assert old_smile in s
s=s.replace(old_smile,'',1)

# 2) add new keys after mouthWarp_R
old = '''K("F_mouthWarp_R",   {"t57": 1.0})
'''
new = '''K("F_mouthWarp_R",   {"t57": 1.0})
# v9 (Gemini round-2 advice): dedicated cheek-apple / dimple controls so smiles can be layered like Faceit
K("F_cheekSquint_L", {"t4": 1.0})                  # raw t4 = cheek apple push + lower-lid rise
K("F_cheekSquint_R", {"t5": 1.0})
K("F_mouthDimple_L", {"t2": 0.55, "t6": 0.45, "t50": 0.20})   # corner forward + inward tuck + slight lift
K("F_mouthDimple_R", {"t3": 0.55, "t7": 0.45, "t52": 0.20})
'''
assert old in s; s=s.replace(old,new,1)

# 3) presets section: build F_mouthSmile + F_expr_smile from the Gemini target weights
old = '''# ---------------------------------------------------------------- real-Louis presets (composite recipes)
# viewer-side recipes mapped to anatomical controls (.L = character left = viewer right)
RECIPES = collections.OrderedDict([
    ("F_expr_neutral",  {"eyeSquint_L": 0.08, "eyeSquint_R": 0.08, "mouthSmile": 0.05}),
    ("F_expr_smile",    {"mouthSmile_R": 0.32, "mouthSmile_L": 0.32, "eyeSquint_L": 0.20, "eyeSquint_R": 0.20}),
'''
new = '''# ---------------------------------------------------------------- real-Louis presets (composite recipes)
# viewer-side recipes mapped to anatomical controls (.L = character left = viewer right)
# v9 smile target (Gemini round-2 advice, validated against the Nano-Banana edit nano_smile_target.png):
#   mouthSmile_L/R .62/.65 (slight asymmetry), cheek apple .55, eye squint .45, dimple .35, lip press .22, nose sneer .10
SMILE_TARGET = collections.OrderedDict([
    ("mouthSmile_L", 0.62), ("mouthSmile_R", 0.65),
    ("cheekSquint_L", 0.55), ("cheekSquint_R", 0.55),
    ("eyeSquint_L", 0.45), ("eyeSquint_R", 0.45),
    ("mouthDimple_L", 0.35), ("mouthDimple_R", 0.35),
    ("lipPress", 0.22),
    ("snarl_L", 0.10), ("snarl_R", 0.10),
])
# the combined "smile" slider now IS the target smile at 1.0 (so 10_smile = preset smile)
recipe_key("F_mouthSmile", SMILE_TARGET)
RECIPES = collections.OrderedDict([
    ("F_expr_neutral",  {"eyeSquint_L": 0.08, "eyeSquint_R": 0.08, "mouthSmile": 0.05}),
    ("F_expr_smile",    dict(SMILE_TARGET)),
'''
assert old in s; s=s.replace(old,new,1)

old_laugh = '''    ("F_expr_laugh",    {"mouthSmile": 0.95, "eyeBlink_L": 0.90, "eyeBlink_R": 0.90, "jawOpen": 0.34,
                         "lipUpperUp_L": 0.42, "lipUpperUp_R": 0.40, "lipLowerDown": 0.18,
                         "eyeSquint_L": 0.18, "eyeSquint_R": 0.18, "browRaise_L": 0.12, "browRaise_R": 0.12}),
'''
new_laugh = '''    ("F_expr_laugh",    {"mouthSmile_L": 0.90, "mouthSmile_R": 0.90, "eyeBlink_L": 0.90, "eyeBlink_R": 0.90,
                         "jawOpen": 0.50, "lipUpperUp_L": 0.42, "lipUpperUp_R": 0.40, "lipLowerDown": 0.18,
                         "eyeSquint_L": 0.18, "eyeSquint_R": 0.18, "browRaise_L": 0.12, "browRaise_R": 0.12,
                         "cheekSquint_L": 0.78, "cheekSquint_R": 0.78, "snarl": 0.22,
                         "mouthDimple_L": 0.25, "mouthDimple_R": 0.25, "browDown_L": 0.12, "browDown_R": 0.12}),
'''
assert old_laugh in s; s=s.replace(old_laugh,new_laugh,1)

old_sur = '''    ("F_expr_surprise", {"browInnerUp": 0.55, "browOuterUp_L": 0.34, "browOuterUp_R": 0.34,
                         "eyeWide_L": 0.70, "eyeWide_R": 0.70, "jawOpen": 0.45, "mouthPucker": 0.62,
                         "lipUpperUp_L": 0.20, "lipUpperUp_R": 0.20, "lipLowerDown": 0.04}),
'''
new_sur = '''    ("F_expr_surprise", {"browInnerUp": 0.70, "browOuterUp_L": 0.60, "browOuterUp_R": 0.60,
                         "eyeWide_L": 0.80, "eyeWide_R": 0.80, "jawOpen": 0.60, "mouthPucker": 0.43,
                         "lipUpperUp_L": 0.18, "lipUpperUp_R": 0.18, "lipLowerDown": 0.20}),
'''
assert old_sur in s; s=s.replace(old_sur,new_sur,1)

# 4) UI controls for the new keys
old = '''        ["warp.L", "Warp L (defect probe)", "F_mouthWarp_L"],
        ["warp.R", "Warp R (defect probe)", "F_mouthWarp_R"]]},
'''
new = '''        ["warp.L", "Warp L (defect probe)", "F_mouthWarp_L"],
        ["warp.R", "Warp R (defect probe)", "F_mouthWarp_R"],
        ["cheek.L", "Cheek apple L", "F_cheekSquint_L"],
        ["cheek.R", "Cheek apple R", "F_cheekSquint_R"],
        ["dimple.L", "Dimple L (corner tuck)", "F_mouthDimple_L"],
        ["dimple.R", "Dimple R (corner tuck)", "F_mouthDimple_R"]]},
'''
assert old in s; s=s.replace(old,new,1)
open(p,"w",encoding="utf-8").write(s)
print("spec patched")
