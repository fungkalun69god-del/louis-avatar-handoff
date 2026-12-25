"""Stage 2e expression spec (v2) for the real-Louis face rig.

Raw targets were decoded empirically from the avatar's own morph deltas (world mm, character-left = +x):
  t0/t1 browDown L/R            t2/t3 corner forward L/R        t4/t5 cheekSquint (cheek+lower lid) L/R
  t6/t7 corner inward L/R       t8 chin raiser (mentalis)       t9 upper lip up (central)
  t10/t11 mild smile L/R        t12/t13 blink L/R               t14/t15 whole-eye squint L/R (sleepy drop)
  t16..t19 gaze                  t20/t21 eye wide (lids up) L/R  t22/t23 brow raise L/R
  t24 jaw open                  t25/t26 jaw left/right           t27 pucker (lips forward)
  t28/t29 Duchenne crescent squint L/R (lower lid UP 2.3, upper lid down 1.6, brow -1)
  t30/t31 corner pull down/out L/R (frown)                      t32/t33 full smile L/R
  t42/t43 stretch L/R           t50/t52 lower-lip/chin up (smirk lift) L/R
  t51/t53 upper lip down L/R    t54/t55 lower lip down L/R       t56/t57 mouth warp L/R
  t58/t59 cheek raise mild L/R  t60/t61 cheek/nose raise strong  t62..t65 nostril
  t66/t67 brow outer up L/R     t68/t69 upper lid raise L/R      t70/t71 snarl / upper-lip raise L/R

Rig naming: .L/.R = CHARACTER left (+x, viewer right) / character right (-x, viewer left).
Recipes (real-Louis, observed on camera) are written in VIEWER-left/right and mapped here.

UI caps (hard/soft):  warp soft 0 (hard 0.35), snarl soft 0.20, frownDeep soft 0.35, jawOpen hard 0.75.
"""
import json, os, collections

KEYS = collections.OrderedDict()
RAW = {}      # key -> raw target weights
UI = {}       # prop -> (soft_max, hard_max, description)

def K(name, raw):
    RAW[name] = raw

def recipe_key(name, controls):
    raw = collections.OrderedDict()
    for c, v in controls.items():
        ck = c if c.startswith("F_") else "F_" + c
        for t, w in RAW[ck].items():
            raw[t] = raw.get(t, 0.0) + v * w
    RAW[name] = raw
    return raw

# ---------------------------------------------------------------- brows
K("F_browRaise",     {"t22": 0.95, "t23": 0.95, "t66": 0.55, "t67": 0.55})
K("F_browRaise_L",   {"t22": 0.95, "t66": 0.60})
K("F_browRaise_R",   {"t23": 0.95, "t67": 0.60})
K("F_browOuterUp_L", {"t66": 1.00, "t22": 0.25})
K("F_browOuterUp_R", {"t67": 1.00, "t23": 0.25})
K("F_browInnerUp",   {"t22": 0.90, "t23": 0.90})
K("F_browDown",      {"t0": 1.0, "t1": 1.0})
K("F_browDown_L",    {"t0": 1.0})
K("F_browDown_R",    {"t1": 1.0})

# ---------------------------------------------------------------- eyes
# blink: raw blink moves upper lid; Duchenne target adds lower-lid rise so the lids meet
# eyelid test (eyetest/sheet.jpg): t12 alone leaves a dark opening; +t28 lifts the lower lid so the lids meet with only a lash line
K("F_eyeBlink_L",    {"t12": 1.10, "t28": 0.62})
K("F_eyeBlink_R",    {"t13": 1.10, "t29": 0.62})
# lower-lid-driven squint: lower lid up ~+2.3 mm, upper lid droop ~-0.2 mm only (countered with t68/69)
K("F_eyeSquint_L",   {"t28": 0.82, "t68": 0.62})
K("F_eyeSquint_R",   {"t29": 0.82, "t69": 0.62})
# alert wide eye: upper lid up ~+4.5 mm, lower lid down relative (net +1.5 mm)
K("F_eyeWide_L",     {"t68": 1.15})   # v8: eyelid-only widening (no t20/t21 eyeball stretch, no negative t28/29)
K("F_eyeWide_R",     {"t69": 1.15})

# ---------------------------------------------------------------- mouth
# v8 smile: less outer stretch (t42/43), add corner lift (t50/52) + cheek raise (t58/59) -> lifted, not wide
K("F_mouthSmile_L",  {"t32": 0.85, "t10": 0.25, "t50": 0.15, "t58": 0.20, "t4": 0.18})
K("F_mouthSmile_R",  {"t33": 0.85, "t11": 0.25, "t52": 0.15, "t59": 0.20, "t5": 0.18})
# v8 smirk: strong one-sided corner lift + corner pull + upper-lip raise (t70/71) + nasolabial/cheek (t58/59)
K("F_mouthSmirk_L",  {"t50": 0.55, "t32": 0.20, "t10": 0.35, "t70": 0.15, "t58": 0.25, "t4": 0.12})
K("F_mouthSmirk_R",  {"t52": 0.55, "t33": 0.20, "t11": 0.35, "t71": 0.15, "t59": 0.25, "t5": 0.12})
K("F_mouthFrown",    {"t30": 0.50, "t31": 0.50, "t32": -0.22, "t33": -0.22})
K("F_mouthFrownDeep",{"t30": 0.90, "t31": 0.90, "t32": -0.45, "t33": -0.45, "t8": 0.25, "t0": 0.25, "t1": 0.25, "t27": 0.12})
K("F_mouthPucker",   {"t27": 1.0, "t6": 0.60, "t7": 0.60, "t50": 0.12, "t52": 0.12})
K("F_mouthWarp_L",   {"t56": 1.0})
K("F_mouthWarp_R",   {"t57": 1.0})
# v9 (Gemini round-2 advice): dedicated cheek-apple / dimple controls so smiles can be layered like Faceit
K("F_cheekSquint_L", {"t4": 1.0})                  # raw t4 = cheek apple push + lower-lid rise
K("F_cheekSquint_R", {"t5": 1.0})
K("F_mouthDimple_L", {"t2": 0.55, "t6": 0.45, "t50": 0.20})   # corner forward + inward tuck + slight lift
K("F_mouthDimple_R", {"t3": 0.55, "t7": 0.45, "t52": 0.20})

# ---------------------------------------------------------------- lips
K("F_lipPress",      {"t50": 0.28, "t52": 0.28, "t51": 0.28, "t53": 0.28, "t6": 0.60, "t7": 0.60, "t8": 0.12})
K("F_lipUpperUp_L",  {"t9": 0.75, "t70": 0.45})
K("F_lipUpperUp_R",  {"t9": 0.75, "t71": 0.45})
K("F_lipLowerDown",  {"t54": 1.0, "t55": 1.0})
K("F_snarl_L",       {"t70": 1.0})
K("F_snarl_R",       {"t71": 1.0})
K("F_snarl",         {"t70": 0.85, "t71": 0.85, "t28": 0.20, "t29": 0.20, "t0": 0.15, "t1": 0.15})

# ---------------------------------------------------------------- jaw
K("F_jawOpen",       {"t24": 1.0})

# ---------------------------------------------------------------- real-Louis presets (composite recipes)
# viewer-side recipes mapped to anatomical controls (.L = character left = viewer right)
# v9 smile target (Gemini round-2 advice, validated against the Nano-Banana edit nano_smile_target.png):
#   mouthSmile_L/R .62/.65 (slight asymmetry), cheek apple .55, eye squint .45, dimple .35, lip press .22, nose sneer .10
SMILE_TARGET = collections.OrderedDict([
    ("mouthSmile_L", 0.78), ("mouthSmile_R", 0.82),
    ("cheekSquint_L", 0.85), ("cheekSquint_R", 0.85),
    ("eyeSquint_L", 0.45), ("eyeSquint_R", 0.45),
    ("mouthDimple_L", 0.60), ("mouthDimple_R", 0.60),
    ("lipPress", 0.14),
    ("snarl_L", 0.10), ("snarl_R", 0.10),
])
# the combined "smile" slider now IS the target smile at 1.0 (so 10_smile = preset smile)
recipe_key("F_mouthSmile", SMILE_TARGET)
RECIPES = collections.OrderedDict([
    ("F_expr_neutral",  {"eyeSquint_L": 0.08, "eyeSquint_R": 0.08, "mouthSmile": 0.05}),
    ("F_expr_smile",    dict(SMILE_TARGET)),
    ("F_expr_smirk",    {"mouthSmirk_R": 0.60, "mouthSmirk_L": 0.08, "mouthSmile_L": 0.12,
                         "eyeSquint_L": 0.22, "eyeSquint_R": 0.20, "browRaise_L": 0.10}),
    ("F_expr_laugh",    {"mouthSmile_L": 0.90, "mouthSmile_R": 0.90, "eyeBlink_L": 0.90, "eyeBlink_R": 0.90,
                         "jawOpen": 0.58, "lipUpperUp_L": 0.42, "lipUpperUp_R": 0.40, "lipLowerDown": 0.18,
                         "eyeSquint_L": 0.18, "eyeSquint_R": 0.18, "browRaise_L": 0.12, "browRaise_R": 0.12,
                         "cheekSquint_L": 0.88, "cheekSquint_R": 0.88, "snarl": 0.22,
                         "mouthDimple_L": 0.25, "mouthDimple_R": 0.25, "browDown_L": 0.12, "browDown_R": 0.12}),
    ("F_expr_surprise", {"browInnerUp": 0.70, "browOuterUp_L": 0.60, "browOuterUp_R": 0.60,
                         "eyeWide_L": 0.90, "eyeWide_R": 0.90, "jawOpen": 0.60, "mouthPucker": 0.32,
                         "lipUpperUp_L": 0.18, "lipUpperUp_R": 0.18, "lipLowerDown": 0.20}),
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
for name, rec in RECIPES.items():
    raw = recipe_key(name, rec)

for name, raw in RAW.items():
    KEYS[name] = {t: round(float(w), 4) for t, w in raw.items() if abs(w) > 1e-6}

# ---------------------------------------------------------------- groups / panel layout
GROUPS = [
    {"bone": "FACIAL_Presets", "title": "Presets", "z": 1.790, "controls": [
        [n[7:], n[7:].replace("_", " ").title(), n] for n in RECIPES]},
    {"bone": "FACIAL_Brows", "title": "Brows", "z": 1.736, "controls": [
        ["raise", "Raise both", "F_browRaise"],
        ["raise.L", "Raise L", "F_browRaise_L"],
        ["raise.R", "Raise R", "F_browRaise_R"],
        ["outerUp.L", "Outer up L", "F_browOuterUp_L"],
        ["outerUp.R", "Outer up R", "F_browOuterUp_R"],
        ["innerUp", "Inner up", "F_browInnerUp"],
        ["down", "Down / frown", "F_browDown"],
        ["down.L", "Down L", "F_browDown_L"],
        ["down.R", "Down R", "F_browDown_R"]]},
    {"bone": "FACIAL_Eyes", "title": "Eyes", "z": 1.674, "controls": [
        ["blink.L", "Blink L", "F_eyeBlink_L"],
        ["blink.R", "Blink R", "F_eyeBlink_R"],
        ["squint.L", "Squint L (lower lid)", "F_eyeSquint_L"],
        ["squint.R", "Squint R (lower lid)", "F_eyeSquint_R"],
        ["wide.L", "Wide L", "F_eyeWide_L"],
        ["wide.R", "Wide R", "F_eyeWide_R"]]},
    {"bone": "FACIAL_Mouth", "title": "Mouth", "z": 1.604, "controls": [
        ["smile", "Smile (both)", "F_mouthSmile"],
        ["smile.L", "Smile L", "F_mouthSmile_L"],
        ["smile.R", "Smile R", "F_mouthSmile_R"],
        ["smirk.L", "Smirk L", "F_mouthSmirk_L"],
        ["smirk.R", "Smirk R", "F_mouthSmirk_R"],
        ["frown", "Frown", "F_mouthFrown"],
        ["frownDeep", "Frown deep", "F_mouthFrownDeep"],
        ["pucker", "Pucker", "F_mouthPucker"],
        ["warp.L", "Warp L (defect probe)", "F_mouthWarp_L"],
        ["warp.R", "Warp R (defect probe)", "F_mouthWarp_R"],
        ["cheek.L", "Cheek apple L", "F_cheekSquint_L"],
        ["cheek.R", "Cheek apple R", "F_cheekSquint_R"],
        ["dimple.L", "Dimple L (corner tuck)", "F_mouthDimple_L"],
        ["dimple.R", "Dimple R (corner tuck)", "F_mouthDimple_R"]]},
    {"bone": "FACIAL_Lips", "title": "Lips", "z": 1.556, "controls": [
        ["press", "Press", "F_lipPress"],
        ["upperLip.L", "Upper lip up L", "F_lipUpperUp_L"],
        ["upperLip.R", "Upper lip up R", "F_lipUpperUp_R"],
        ["lowerLip.down", "Lower lip down", "F_lipLowerDown"],
        ["snarl.L", "Snarl L", "F_snarl_L"],
        ["snarl.R", "Snarl R", "F_snarl_R"],
        ["snarl", "Snarl both", "F_snarl"]]},
    {"bone": "FACIAL_Jaw", "title": "Jaw", "z": 1.514, "controls": [
        ["open", "Open (max 0.75)", "F_jawOpen"]]},
]

# UI caps: prop -> [soft_max, hard_max, description]
UI = {
    "open":       [0.75, 0.75, "Jaw open, hard-capped at raw t24 = 0.75 (no yawn tearing)"],
    "snarl":      [0.20, 0.50, "Recommended <= 0.20 (real-Louis uses 0.12-0.15 inside laughs)"],
    "snarl.L":    [0.20, 0.50, "Recommended <= 0.20"],
    "snarl.R":    [0.20, 0.50, "Recommended <= 0.20"],
    "frownDeep":  [0.35, 0.60, "Recommended <= 0.35"],
    "warp.L":     [0.0, 0.35, "Defect probe only: recipes clamp warp to 0"],
    "warp.R":     [0.0, 0.35, "Defect probe only: recipes clamp warp to 0"],
}

spec = {
    "stage": "2e-v2",
    "naming": ".L/.R = character left (+x, viewer right) / character right (-x, viewer left); recipes written viewer-side and mapped",
    "keys": KEYS,
    "groups": GROUPS,
    "ui": UI,
    "recipes": {n: {cc: vv for cc, vv in v.items()} for n, v in RECIPES.items()},
    "raw_semantics": {
        "t0": "browDownL", "t1": "browDownR", "t2": "cornerFwdL", "t3": "cornerFwdR",
        "t4": "cheekSquintL", "t5": "cheekSquintR", "t6": "cornerInL", "t7": "cornerInR",
        "t8": "chinUp", "t9": "upperLipUpCenter", "t10": "smileMildL", "t11": "smileMildR",
        "t12": "blinkL", "t13": "blinkR", "t14": "eyeDropL", "t15": "eyeDropR",
        "t20": "eyeWideL", "t21": "eyeWideR", "t22": "browUpL", "t23": "browUpR",
        "t24": "jawOpen", "t25": "jawLeft", "t26": "jawRight", "t27": "pucker",
        "t28": "crescentSquintL", "t29": "crescentSquintR", "t30": "frownL", "t31": "frownR",
        "t32": "smileL", "t33": "smileR", "t42": "stretchL", "t43": "stretchR",
        "t50": "smirkLiftL", "t52": "smirkLiftR", "t51": "upperLipDownL", "t53": "upperLipDownR",
        "t54": "lowerLipDownL", "t55": "lowerLipDownR", "t56": "warpL", "t57": "warpR",
        "t58": "cheekMildL", "t59": "cheekMildR", "t60": "cheekStrongL", "t61": "cheekStrongR",
        "t66": "browOuterUpL", "t67": "browOuterUpR", "t68": "lidUpL", "t69": "lidUpR",
        "t70": "snarlL", "t71": "snarlR",
    },
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_expr_spec2.json")
json.dump(spec, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("wrote", out, "keys", len(KEYS), "controls", sum(len(g["controls"]) for g in GROUPS))
for n, raw in RAW.items():
    print("  %-18s %s" % (n, " ".join("%s*%.3f" % (t, w) for t, w in raw.items())))
