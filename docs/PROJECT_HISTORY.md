# Local rigged 3D human — SAM 3D Body / MHR pipeline

Status date: 2026-12-25 (Stage 2e v2 / `facerig_v8` delivered - Gemini + Nano Banana guided
expression de-creepification: mouth cavity (no slab), teeth/gums rebuilt, upper-lash ribbons,
smile / soft-smile / open-smile / laugh / surprise / wink+smirk rebalanced, new cheek-apple + dimple
controls and sculpted `F_smileFix`; friend's hair parked, old procedural hair kept. Awaiting user
confirmation; Stage 3 body IK not started)
Machine: RTX 4060 Laptop (8 GB VRAM), 16 GB RAM, Windows

## What this is

A fully local, free pipeline that turns the five studio photos in `photos\` into
rigged 3D human models using Meta's **SAM 3D Body** (MHR body representation),
running inside a private ComfyUI install. TRELLIS Studio was fully removed earlier.

## Stage 2e v2 (`facerig_v8`) - expression de-creepification with Gemini + Nano Banana (latest deliverable, 2026-12-25)

**Deliverable:** `results\front_textured_v7_facerig_v8.blend` (67.8 MB, Blender 4.1, compressed).
Built from `texture_work\face_rig\rebuild\test_v4.blend` + `texture_work\face_rig\face_expr_spec2.json`
by `v7_face_rig2.py` (Claude's `facerig_v7_scripts.zip` patched in place; originals backed up in
`texture_work\face_rig\backup_claude_v7_orig\`). All previously accepted files untouched, including
the Claude v7 baseline `results\front_textured_v7_facerig_v7.blend`.

**Why:** Stage 2e v1 (`front_textured_v7_facefix.blend`) was rejected on expression details only -
teeth looked rotten, smile/smirk/wink+smirk read as "vampire", laugh/smirk muscles weird, surprise
eyes stretched. The model itself was judged fine.

**Consultation trail** (all saved):
- `texture_work\face_rig\gemini_v7_advice.txt` - Gemini critique of Claude v7 renders (top-3
  priorities: mouth interior/teeth, lash line, expression/eyelid rebalance).
- `texture_work\face_rig\gemini_v8_advice.txt` + `gemini_v8_advice_round3.txt` - Gemini round-2/3
  art-direction on v8/v9: cheek-apple lift + dimple tuck + lip press for the smile, relaxed Duchenne
  eyes, laugh/surprise/wink weight fixes, and hair guidance for our old procedural hair (shape first:
  fringe break-up, crown +2 cm, gradient #2E1E2B -> #6E4B68 -> #9A7491).
- `texture_work\face_rig\expr_v8\nano_smile_target.png` - Nano Banana 3 (inside the Gemini app) edit
  of our 10_smile render into the warm closed-lip smile target we matched; comparison strip
  `expr_v8\consult_v9_smile.jpg` (TARGET | Nano Banana edit | ours) and `consult_v8_faces.jpg`.

**What changed vs Claude v7 / v8 first pass:**
1. **Mouth interior.** `MouthGap` transparent curtain removed; the 68 pure lip-pocket "gap" verts are
   shifted +45 mm in Y in every key, and the 188 cavity faces use opaque dark `MouthInterior` - no
   beige slab, no corner holes. Eye `_eye` faces (46) keep a transparent `EyeOverlay` material
   (slot 2, CLIP) so the static iris patch shows through - slot order `[AvatarDiffuse, MouthInterior, EyeOverlay]`.
2. **Teeth / gums / tongue.** Narrower parabolic arches (upper A=21.5 B=26.0, lower A=19.5 B=23.0),
   tooth widths x0.87, contact at incisal edge / narrow cervix (gaps 0.12), scalloped gum margins
   with hidden roots, upper teeth z+0.8 / lower z-5.6, enamel `DED3C0` rough 0.30, gums `B96C6B`,
   tongue `8C4449` resting on the cavity floor.
3. **`FaceLashes`** - dedicated upper-lid ribbon object (2 ribbons x 38 samples, rest from ray-cast
   on non-eye skin, `LashUpper` #1A1011), rebuilt per `F_*` key via per-key BVH ray-cast, drivers
   copied from Mesh_0, rigidly parented to `bone_113`. Lower ribbon disabled.
4. **Expression spec v2 -> v9c** (`make_spec2.py`): 46 controls now. Added `F_cheekSquint_L/R`
   (raw t4/t5) and `F_mouthDimple_L/R` (t2/t6 + lift) so smiles layer like Faceit. New recipes
   (viewer-side; `.L` = character left):
   - `smile` slider / preset = smile.L .78, smile.R .82, cheekSquint .85/.85, eyeSquint .45/.45,
     dimple .60/.60, lipPress .14, noseSneer .10 (+ additive `F_smileFix` x1.35: corners +1.5 mm up,
     nasolabial fold +1.2 mm in, cheek apple +1.0 mm out).
   - `31_mix_smile_soft` = smile .78/.80, cheek .58, squint .40, dimple .30, press .15, jaw .06.
   - `32_mix_wink_smirk` / `WINK_SMIRK` = blink.R .95, cheek.R .92, squint.R .65, browDown.R .22,
     smirk.L 1.00, smile.L .35, cheek.L .52, dimple.L .40, upperLip.L .12.
   - `34_mix_smile_open` = smile .92/.95, cheek .72, squint .62, dimple .28, upperLip .36, lowerLipDown .18, jaw .36.
   - `laugh` preset = mouthSmile_L/R .90, blink .90/.90, jaw .58, cheek .88, snarl .22, dimple .25,
     browDown .12, upperLip .42/.40, lowerLipDown .18, squint .18, browRaise .12 (+ `F_laughFix`).
   - `surprise` preset = browInnerUp .70, browOuterUp .60/.60, eyeWide .90/.90, jaw .60, pucker .32,
     upperLip .18, lowerLipDown .20. Pout/angry/sad/disgust augmented earlier.
5. **Verification** (`v7_face_verify.py`, log `texture_work\face_rig\verify_v8.log`): 136 bones (+3
   helper bones `FACIAL_JawMove/TongueA/TongueB`), Mesh_0 18,439 verts / 36,874 polys unchanged,
   slots AvatarDiffuse 36,640 / MouthInterior 188 / EyeOverlay 46 faces, 121 keys = Basis + 72 raw +
   48 `F_*`, 48/48 drivers valid (SUM + AVERAGE), FaceLashes 152 verts / 74 faces / 49 keys / 48
   drivers (48 valid), 5/5 functional driver test, Hair/HairCap/UVs/images identical to source.
6. **Hair.** The friend's `Louis_VII.blend` grooms were appended and fitted on top of v8
   (`texture_work\face_rig\add_hair_v8.py`) but the user rejected the shape ("airplane head"), so the
   experiment is parked at `texture_work\face_rig\hair_append_test\PARKED_v8_friendhair.blend`
   (renders in `look_v8_hair\`, fit sheets `hair_append_test\fit*\fit_sheet*.jpg`). The deliverable
   keeps our **old procedural hair** (`Hair` 1,371,384 verts / `HairCap`, untouched, visible) and its
   painted dark undercut. Gemini's hair fix list for the old hair is saved for a future hair pass.

**Rebuild / re-render commands** (from `C:\Users\user\AvatarProject`):
```
& 'C:\Program Files\Blender Foundation\Blender 4.1\blender.exe' -b --factory-startup --python v7_face_rig2.py -- texture_work\face_rig\rebuild\test_v4.blend texture_work\face_rig\face_expr_spec2.json results\front_textured_v7_facerig_v8.blend > texture_work\face_rig\claude_v8_build.log 2>&1
& 'C:\Program Files\Blender Foundation\Blender 4.1\blender.exe' -b --factory-startup --python v7_face_render.py -- 'C:\Users\user\AvatarProject\results\front_textured_v7_facerig_v8.blend' 'C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8' 'C:\Users\user\AvatarProject\texture_work\face_rig\look_v8'
```
(Render paths must be absolute - relative paths land in `C:\texture_work\...`.) Sheets:
`texture_work\face_rig\expr_v8\sheets\{sheet_1..4,look_sheet,big_*,mouth_zoom_v8}.jpg`,
`expr_v8\consult_v8_faces.jpg`, `expr_v8\consult_v9_smile.jpg`.

**Not done yet:** hair restyle/colour pass on the old procedural hair (Gemini's advice saved),
true 3D depth (FaceBuilder trial expired - do not touch its licensing state), friend's AI access to
the private handoff repo, Stage 3 body IK.

## Stage 2e (v7) - "facefix": graded TARGET look, expression spec v2, inner mouth + jaw/tongue rig (2026-12-24)

**Deliverable:** `results\front_textured_v7_facefix.blend` (60.6 MB, Blender 4.1, compressed).
Built from Stage 2d `results\front_textured_v7_rebuild.blend` (left untouched, stays as history).
Preview folder: `results\textured_preview\v7_facefix\` - `sheet_expressions_1..3.jpg` (38 close-ups),
`look\face_rig_{neutral,smile,laugh,angry,surprise,wink_smirk}.png` (with hair), `sheet_mouth_probe.jpg`
(mouth-camera close-ups: neutral / open30 / laugh / jaw75), `probe_grid_faces.jpg`,
`probe_grid_mouth.jpg`, `probe_crop_laugh_mouth.jpg`, `expr\` (38), `look\` (6).

### What changed vs Stage 2d

1. **Lips W4 + atlas re-bake with warm grade.** `v7_resculpt_field4.py` (`W4_mm`, `W(V)`): lips only -
   upper/lower lip forward 0.75 mm, upper vermilion border +0.30 mm, lower lip bottom -0.35 mm;
   326 verts moved, max 0.75 mm (evaluated neutral vs Stage 2d). The TARGET atlas was re-baked
   (`bake_atlas3.py --suffix 3w4gC --grade_r 1.15 --grade_g 1.10 --grade_b 1.04 --grade_sat 1.07
   --grade_off "4,2,-1"`, skin-only: eyes / brows / lips / buzz-cut scalp / dark-grey texels are
   protected in the baker) -> `rebuild\atlas_rebuild3w4gC.png`, packed by `rebuild_pack2.py` into
   `test_v5c.blend`. Earlier candidates kept for history: `3w4g`, `3w4gA`, `3w4gB`.
2. **Skin material / look-dev** (`v7_mat_tweak.py` on `test_v5c.blend` -> `test_v5c_m.blend`):
   `AvatarDiffuse` roughness 0.46, subsurface 0.20 with radius (1.0, 0.32, 0.18) / scale 0.0035,
   specular 0.32, IOR 1.45, pore micro-bump 0.12; scene look `AgX - Medium High Contrast`. Less waxy
   than Stage 2d, skin tone closer to the TARGET turnaround. (Hair/HairCap materials untouched.)
3. **Expression spec v2** (`texture_work\face_rig\make_spec2.py` -> `face_expr_spec2.json`):
   42 linear-combination `F_*` keys = 33 controls (brow / eye / lip / jaw per side) + 9 composite
   presets (`F_expr_{neutral,smile,smirk,laugh,surprise,pout,angry,sad,disgust}`). Eyelid fixes:
   `F_eyeBlink_L/R = {t12/t13:1.10, t28/t29:0.62}` (closes cleanly, no dark gap),
   `F_eyeSquint_L/R = {t28/t29:0.82, t68/t69:0.62}` (lower-lid-only squint, upper lids stay open),
   `F_eyeWide` unchanged. Laugh recipe: jawOpen 0.50, lipUpperUp_L 0.36 / _R 0.34, lipLowerDown 0.38,
   snarl 0.12 (+ smile 0.88, mouthSmile_R 0.08, eyeSquint 0.80 / 0.78). Warp / frownDeep / snarl
   clamped; jawOpen hard cap 0.75.
4. **Inner mouth** (built by `v7_face_rig2.py`):
   - `MouthInterior`: the existing 188 dark lip-pocket polys are assigned material slot 1
     (`MouthInterior`, dark matte) - one more material slot than Stage 2d (`AvatarDiffuse`, `MouthInterior`).
   - `FaceTeethUpper`: 5 teeth per side (10) on a narrower arch (A = 22.5, B = 25.5 mm, y0 = -54.2,
     tmax 1.55) + scalloped upper gum ribbon, rigidly parented to head bone `bone_113`.
     Widths 8.6/6.6/7.4/6.9/6.6 mm, heights 10.3/8.9/9.8/8.4/7.6 mm, gum `GUM_H = 4.0` mm.
   - `FaceTeethLower`: 5 teeth per side (10) on arch A = 20.5, B = 22.5, y0 = -52.2, tmax 1.50
     (lower gums intentionally not built - any lower ribbon read as gum over the lip); parented to
     helper bone `FACIAL_JawMove`.
   - `FaceTongue`: wide flat matte loft (25 x 18) skinned `FACIAL_TongueA -> FACIAL_TongueB` under
     the jaw; rest z ~1564 mm, stays on the mouth floor in laugh.
   - 3 new deform helper bones under `bone_113`: `FACIAL_JawMove` (TMJ pivot world (0, 0.004, 1.616) m),
     `FACIAL_TongueA`, `FACIAL_TongueB` -> armature 136 bones total.
   - Jaw driver: `FACIAL_JawMove.rotation_euler[0] = -0.43 * F_jawOpen.value` (simple expression, works
     with Python auto-exec disabled). Verified deltas lower teeth d = (0, +5.8, -6.7) / (0, +10.2, -10.7) /
     (0, +16.1, -15.1) mm at jawOpen 0.30 / 0.50 / 0.75; upper teeth 0.00.
   - Tooth arch geometry: `Arch.P(t) = (x0 + A sin t, y0 + B(1 - cos t))`, x0 = 3.0 mm; teeth full
     width along arch + overlap `gaps = -0.12` mm; tooth index `i = idx % len(widths)` (idx 0..4 = +x
     side = character left, 5..9 = -x side). Upper max buccal x = 28.8 mm right / -22.8 mm left, lower
     26.4 / -20.4, so smile-open / laugh / surprise corners stay inside the lip opening (dark buccal
     corridors, no teeth poking at the corners).
   - Materials: `TeethIvory` #DFD2BD (rough 0.28, sss 0.10, spec 0.42, IOR 1.62); `Gums` #AD6A64
     (rough 0.30, sss 0.20, spec 0.36); `Tongue` #8E4F52 (rough 0.44, sss 0.18, spec 0.30).
5. **Bugs fixed while iterating (v10 -> v12):** `make_tooth` multiplied the half-width by an extra 0.5
   (every tooth was half intended width -> "picket fence" look); `build_teeth` used `% 7` instead of
   `% len(widths)` (IndexError with 6 teeth). The GUM ribbon is built on both sides via signed arc
   parameter `tcs = sgn * tc`, upper only. Teeth were reduced 6 -> 5 per side and the arch narrowed
   (A 24.0 -> 22.5 upper, 21.5 -> 20.5 lower) so the smile-open / surprise corners show no white tooth
   slivers or pink gum slivers.

### Build / verify

- Build: `blender.exe -b --factory-startup --python v7_face_rig2.py -- texture_work\face_rig\rebuild\test_v5c_m.blend texture_work\face_rig\face_expr_spec2.json texture_work\face_rig\rebuild\test_v5rig.blend`
  (log `rig2_build.log`: "teeth built: upper verts 2490 (teeth 10 gums 1210), lower verts 1280
  (teeth 10 gums 0)", "drivers verified: 42 / 42", saved 60.6 MB).
- Deliverable: `texture_work\face_rig\finalize_facefix.py` renames the packed atlas image
  `front_diffuse_v7_facefix.png.001` -> `front_diffuse_v7_facefix.png` (filepath `//front_diffuse_v7_facefix.png`,
  packed) and saves `results\front_textured_v7_facefix.blend`.
- `v7_face_verify.py -- rebuild\test_v5c_m.blend results\front_textured_v7_facefix.blend`
  (`verify_final.log`): 136 bones (added `FACIAL_JawMove`, `FACIAL_TongueA`, `FACIAL_TongueB`),
  Mesh_0 18,439 verts / 36,874 polys, 115 shape keys = Basis + 72 raw targets byte-identical + 42
  `F_*`, UVs identical, Hair / HairCap / vertex groups identical, materials
  `['AvatarDiffuse', 'MouthInterior']` (188 polys on slot 1), drivers 42 / 42 valid (SUM),
  functional control -> key test 5 / 5 with auto-exec disabled, evaluated neutral diff vs
  `test_v5c_m` = 0.0. Against Stage 2d `front_textured_v7_rebuild.blend` the neutral mesh differs only
  by W4 lips (326 verts > 0.05 mm, z 1530-1600 mm); images differ as expected (new packed atlas).
- `v7_face_render.py -- results\front_textured_v7_facefix.blend texture_work\face_rig\expr_final texture_work\face_rig\look_final`
  (`final_render.log`): reopened file, 42 / 42 valid, driver + panel tests OK, 38 expression close-ups +
  6 beauty renders. Renders were copied into `results\textured_preview\v7_facefix\`.
- Probe camera (`render_rig_probe.py`, mouth cam at (0, -0.34, 1.565), lens 150, 900^2): 13 shots per
  iteration (`probe_v10` ... `probe_v12`), plus teeth-only renders (`render_probe_teethonly.py` ->
  `probe_v10b`, `probe_v11b`) hiding Mesh_0/Hair.

### Verified look

- Neutral with hair: graded warm skin, softer/less waxy material, lips W4 read; texture / hair
  silhouette unchanged from Stage 2d.
- Smile / smirk / soft mixes: eyes narrow via lower lid only (alert upper lids), asymmetric corners;
  neutral mouth closed, no teeth visible.
- Laugh: natural upper tooth row under the upper lip, at most ~0.5-1 mm gum edge peeking, corners
  clean, tongue low/flat on the floor; no lower teeth/fangs showing.
- jawOpen 0.30 / 0.45: upper teeth band + dark interior; jawOpen 0.75: upper teeth bumps peek under the
  upper lip, lower teeth hidden behind the lower lip, no tearing.
- Surprise: dark oval opening, no stray white teeth.

### Remaining limits / not done

- Inner mouth is a stylised approximation: 5+5 teeth, upper gum only, tongue does not protrude or
  touch the palate, teeth have no individual depth variation beyond arch; no saliva/occlusion shading.
- Face texture resolution / softness same as Stage 2d (atlas is the TARGET projection), collar / shirt
  specks on the body atlas unchanged.
- Stage 3 (body IK / box-control rig, reference-video motion in Cascadeur) not started - next after
  user confirmation of Stage 2e.

### Scripts (Stage 2e, `texture_work\face_rig\` unless noted)

- `../v7_resculpt_field4.py` - W4 lips displacement; `bake_atlas3.py` - graded atlas bake
  (`atlas_rebuild3w4gC.png`); `rebuild_pack2.py` - packs atlas into blend (`test_v5c.blend`);
  `../v7_mat_tweak.py` - skin material + look (`test_v5c_m.blend`).
- `make_spec2.py` -> `face_expr_spec2.json` - spec v2 generator.
- `../v7_face_rig2.py` - Stage 2e rig + inner-mouth builder (teeth arch params at lines ~245-275,
  materials ~445, jaw driver ~594); `finalize_facefix.py` - image rename + save deliverable.
- Diagnostic probes: `render_rig_probe.py` (13 shots), `render_probe_teethonly.py` (teeth-only),
  `probe_rim.py`, `probe_ray.py`, `probe_proj.py`, `probe_gaps.py`, `probe_margin.py`,
  `probe_blendcmp.py`, `probe_collar.py` (unused).
- `../v7_face_render.py` (38 + 6 renders + driver/panel tests), `../v7_face_verify.py` (structural).

## Stage 2b (v7) - Face texture alignment fix (2026-12-22; superseded by later stages; kept as reference)

**Deliverable:** `results\front_textured_v7_facerig_texfix.blend` (59.4 MB, Blender 4.1,
compressed). Built from `results\front_textured_v7_facerig.blend` (left untouched, stays as the
pre-fix reference). Superseded by Stage 2c `front_textured_v7_resculpt.blend` (same rig + aligned
texture + reshaped nose/face); the texfix file stays as the pre-reshape reference.
Previews + before/after sheets: `results\textured_preview\v7_texfix\` -
`compare_01_face.jpg` (old/new neutral), `compare_02_eyes.jpg` (old/new eyes close-up),
`compare_03_mouth.jpg` (old/new mouth close-up), `compare_04_blink.jpg` (old smeared blink vs
new blink vs clay geometry), `compare_05_views.jpg` (3/4 and profile views),
`sheet_expressions_1..4.png`, `sheet_look_with_hair.png`, `expr\` (38) and `look\` (6).

### Problem (confirmed with Gemini in the user's real browser + local measurement)

The v4 4096 atlas had been projected onto the head without fitting the projection to the MHR
geometry, so the painted face floated off the modelled features ("cramped" face, ~0.21 mm/px in
the 900 px diagnostic front frame):

- painted eyes ~22-25 px too high: the painted iris/opening straddled the moving upper lid (the
  ink was baked onto lid vertices), which is why blinking smeared the iris across the lid; the
  painted eyes were also ~20-37 px too far apart relative to the geometric apertures;
- painted mouth ~28-29 px too high - the geometric lip seam ran through the middle of the painted
  upper lip; painted chin crease at y~725 vs geometric 751; mouth ~7-8 px too far left;
- nose ~+5 px right / +2.5 px down to match the geometric nostrils; brows ~+2..3 px down (brows
  are mostly hidden under the fringe).

The face rig itself (34 shape keys, drivers, control bones, panel) was correct - only the
texture placement was wrong.

### Fix (texture only: mesh, UVs, weights, shape keys, bones, hair all untouched)

1. Front-projected the neutral atlas into a 2400x2400 unlit albedo G-buffer + UV / |N.V| EXR with
   the diagnostic camera (120 mm, 0.62 m, sensor_fit HORIZONTAL, square; `gbuffer_passes.py`).
2. `texture_work\face_rig\warp_field.py` - smooth 2D displacement field on the 900 px frame:
   centre profile dy 0 at the forehead -> +5 px at the eye line -> +2.6 px at the nose ->
   +35 px peak just above the upper lip -> +29 px stomion -> +26 px lower lip / chin crease
   (painted y 725 -> 751) -> 0 at the upper neck; per-eye rigid terms (+24 px down on the
   image-left eye; -10 px inward / +21.5 px down on the image-right eye); nose/mouth centre
   +8 px right; lateral smooth gate fading to 0 inside the face silhouette. Jacobian determinant
   stays positive (min 0.52) -> no folds or tears.
3. `reproject_atlas.py`: backward-warp the unlit front view (`warped(x) = albedo(x - D(x))`),
   then scatter every front-facing G-buffer pixel's warped colour into the atlas texel its own UV
   addresses (bilinear, weight = smooth ramp of |D| -> texels where D = 0 are untouched). Only
   true gutter texels (not covered by any `Mesh_0` UV triangle, within 2.5 texels of an updated
   texel) are repainted from the nearest updated texel; texels that are UV-overlap slivers shared
   with pure profile views (front pixel count <= 4 and seen by the side probes) are left old.
   Output: `texture_work\face_rig\atlas_v4d_facefix.png` (4096^2 RGBA, 229k face/halo texels
   changed out of 16.7M). Simulated front re-render of the new atlas vs the warped view:
   MAE 0.4-1.9 / 255 over cheeks / eyes / nose / mouth / chin.
4. `v7_texfix_blend.py`: only the `AvatarDiffuse` image node of `Mesh_0` is pointed at
   `front_diffuse_v4d_facefix.png` (packed, 4096^2, sRGB); `HairCapAtlas` deliberately keeps the
   old packed atlas.

### Result

- Painted eye openings now sit inside the geometric apertures (lash line on the upper-lid rim,
  iris in the static eyeball zone): neutral eyes read naturally and **blink is clean** - the lids
  close as skin with no iris smear. The optional Nano Banana closed-eyelid overlay was therefore
  NOT needed (`texture_work\face_rig\nano\` kept for reference only).
- Painted lips now straddle the geometric lip seam: the geometric crease line coincides with the
  painted stomion (before, it cut through the middle of the painted upper lip). Smile / smirk /
  open all read correctly (`sheet_expressions_*.png`).
- Nose / nostrils / chin crease moved 2-5 px onto the geometric landmarks; brows dropped 2-3 px.
- 3/4 views clean; pure profile views clean (the lower-neck texel specks seen during development
  were traced to UV-overlapping sliver texels and are gone).
- Structural verify (`v7_face_verify.py`, facerig vs texfix): 133 bones / 127 deform bones
  identical, 18,439 verts / 36,874 polys, UVs identical, `Basis` + 72 raw targets byte-identical,
  evaluated neutral mesh max diff 0.0 m, `Hair` / `HairCap` / vertex groups identical, 34/34
  drivers valid, prop -> key functional test 5/5. The only difference is the added packed image
  (3 image datablocks instead of 2).
- Full re-render of 38 expression close-ups + 6 beauty renders with hair from the saved file
  (`v7_face_render.py`) and the embedded panel test pass.

### Remaining limits (Stage 2b)

- Face sharpness is unchanged: the front-visible face still covers only ~170k texels of the v4
  atlas, so the face is as soft as in Stage 2. Alignment is fixed; sharper skin/eyes would need a
  new face UV unwrap or a high-res face layer (not done).
- The pre-existing diagonal atlas-stitch line on his right cheek (nostril -> mouth corner) is
  still there - it exists in the old atlas / source photos, not caused by the warp.
- Still **not applied / waiting for user go-ahead**: the earlier Stage 2 geometry request
  "wider top of head / temples + narrower jaw (inverted-triangle face)" and Stage 3 body IK.

### Scripts (Stage 2b, in `texture_work\face_rig\` unless noted)

- `warp_field.py` (displacement field + self-test: `python warp_field.py`), `warp_preview.py`
  (apply the field to the 900 lit front render for quick visual checks).
- `gbuffer_passes.py` (Blender 4.1: `gbuffer\gb_albedo.png` + `gb_uv.exr`), `export_uvlayout.py`
  (`gbuffer\uv_layout.npz`), `side_probe.py` / `side_probe3.py` (`gbuffer\probe_uv_*.exr`).
- `reproject_atlas.py` -> `atlas_v4d_facefix.png`; `../v7_texfix_blend.py` -> deliverable blend;
  `texfix_diag.py` -> `diag_texfix\` 900 px neutral / blink / smile / 3q / side renders;
  `texfix_report.py` -> metrics + `cmp_*.jpg`; `../v7_texfix_sheets.py` -> preview sheets.
- measurement / diagnostics history: `proj_points.py`, `eye_rims.py`, `eyeaperture.py`,
  `measure_eyes.py`, `blob_eyes.py`, `prof_mouth.py`, `mouth_extents.py`, `trace_clay.py`,
  `ov_*.py`, `mk_*.py`, `overlap_an*.py`, `prof_an.py`, `speck_an*.py`, `dot_an.py`, `ndv_map.py`,
  `front_poly_mask.py` (unused in the final pipeline), `dbg_vis*.py`.
- Re-bake from scratch: `blender41 -b --factory-startup --python texture_work\face_rig\gbuffer_passes.py`,
  then `python texture_work\face_rig\reproject_atlas.py`, then
  `blender41 -b --factory-startup --python v7_texfix_blend.py`.

## Stage 2d (v7) - "TARGET" rebuild: new face texture from the Nano Banana turnaround + gentle proportion fit (latest deliverable, 2026-12-22)

**Deliverable:** `results\front_textured_v7_rebuild.blend` (60.1 MB, Blender 4.1, compressed).
Supersedes the Stage 2c `front_textured_v7_resculpt.blend` (user: "even more weird" - kept only as
history; base for this rebuild is the Stage 2b `front_textured_v7_facerig_texfix.blend`).
Previews: `results\textured_preview\v7_rebuild\` - `compare_vs_target.jpg` (TARGET vs rebuild:
front, 3/4, profiles, with hair), `sheet_look_with_hair.png`, `sheet_expressions_1..4.png`,
`diag_rb_*.png` (900 px neutral / blink / smile / 3q / side diagnostics), `expr\` (38), `look\` (6),
`reference_turnaround_turn2.jpg`, `reference_turn2_vs_real.jpg`.

### Why

FaceBuilder (KeenTools) cannot be used on this PC (trial expired - licence state untouched, no
crack). The user called the Nano Banana "TARGET" character image perfect and asked to rebuild the
avatar from that picture and add the hair back. So the TARGET character itself became the source:

1. **New reference turnaround (Nano Banana in the user's browser, Gemini chat):** the TARGET image +
   the real online / studio photos of 放火 Louis (studio profile + front crops, IG 3/4 + close-ups)
   were fed back to Gemini; the user found the first turnaround's left profile too far from the
   real person, so the profile was regenerated against those references. Final set
   `texture_work\face_rig\nano\turn2\`: `F_front.png`, `Q_left.png`, `Q_right.png` (3/4),
   `P_left.png`, `P_right.png` (strong profile) - 1024x1024 each, same person, bald buzz-cut, clean
   skin (no dark under-eye bags, no heavy lid crease, tiny nostrils, no cheek scratch), fuller lips,
   straight high nose with a defined slightly down-turned tip. (Set `nano\turn\` = first, rejected
   version; `nano\nose_target_1.png` = first TARGET front/3q sheet.)
2. **Gentle geometry fit `v7_resculpt_field3.py`** on top of the texfix geometry (NOT the Stage 2c
   field): measured against `F_front` in IPD units - ours had eyes 6 % too far apart and a
   narrower, shorter lower face than the TARGET -> eye-zone squeeze (-6 %, IPD 69.7 -> 66.5 mm),
   cheekbones +3.5 %, jaw +4 %, chin pad +3 %, temples/cranium +5.5 %, nose base / philtrum down
   1.2 mm, chin bottom down 1.3 mm, mild nose refinement (bridge / alae -8..-12 %, tip +2.3 mm
   forward, 0.7 mm down, slight dorsal hump), lips +0.5 mm forward. Max displacement 4.62 mm,
   5,195 Mesh_0 vertices moved > 0.05 mm; applied to Basis + all 106 shape keys + Hair + HairCap
   with `v7_resculpt.py` (same per-vertex pre-pose map; hair stays fitted to the skull).
3. **Face texture rebuilt from the turnaround** (`texture_work\face_rig\rebuild_*.py`): for each of
   the 5 views a camera at the fitted azimuth (lens 135, 2 m) renders a UV / |N.V| / alpha G-buffer
   and a world-position EXR (1536^2); landmark-fitted similarity transforms (Nano px per render px
   1.02-1.06, rotation < 6 deg, rms 4-15 px) map G-buffer pixels into the Nano image; skin + buzz
   cut are sampled there (fake background / grey T-shirt / below-collar removed by the neutral-grey
   colour mask), weighted by |N.V|^2 x view bias, and bilinearly splatted into the 4096 atlas
   (front view strongest, Q_right, profiles, Q_left lowest). Zoom-cut under the old fringe zone
   (z = 1.70) is gone - the buzz-cut scalp is projected too, so the head is a clean shaved head
   under the purple hair. Not-fully-covered texels within 3 texels of covered ones (UV strip
   gaps / slivers of the v4 layout) are filled from the nearest covered texel to avoid old/new
   seams; texels with no projection (body, shirt, back of head) keep the old atlas.
   New atlas: `texture_work\face_rig\rebuild\atlas_rebuild.png`, packed as
   `front_diffuse_v7_rebuild.png` in `AvatarDiffuse` (HairCap still uses the original atlas).
   Result: 338k texels re-projected; painted eyes / brows / nose / lips / clean skin now come from
   the TARGET character, the old baked shadows, dark nostril blobs, eye bags, lid crease, cheek
   scratch and neck / collar specks are gone from the face.
4. **Hair**: v7 `Hair` (1,371,384 v) + `HairCap` (5,565 v) unchanged in topology / weights / material
   and reshaped with the skull - the purple fringe sits on the new forehead as before.

### Verified / not yet done

- Re-render from the saved file: 38 expression close-ups + 6 beauty renders with hair
  (`v7_face_render.py`), embedded panel test OK, drivers 34/34 valid.
- Neutral looks like the TARGET character (front + 3/4 + profiles, `compare_vs_target.jpg`).
- **Still pending (Stage 2e, agreed with the user earlier):** expression de-creepification -
  add upper/lower teeth arcs + gums + tongue geometry in the mouth pocket (upper on head, lower +
  tongue driven by jaw open), rebuild smile / laugh / surprise recipes (no upper-lid droop, lower-lid
  / cheek raise, keep lip volume), clamp or drop warp / snarl / frownDeep / disgust, optional
  forehead / nasolabial bump drivers. Current `jawOpen` / `laugh` / `surprise` still show the flat
  dark mouth pocket, `smile` / `squint` presets still droop the upper lids.
- Minor texture nits: a few thin light streaks at the lower jaw / neck boundary and slightly
  smeared mouth-corner pixels in close-ups; collar / shirt specks on the body atlas are unchanged
  from v4 (body region not re-projected).
- The delivered avatar is the TARGET AI-idealised likeness of Louis (cleaner / smoother than the
  raw studio photos); the studio-photo projection remains in the Stage 2b file if the photo-exact
  look is ever wanted.

### Scripts (Stage 2d, `texture_work\face_rig\` unless noted)

- `rebuild_align.py` - Nano landmark table + azimuth / similarity fit -> `rebuild\views_fit.json`;
  `ray_landmarks.py` - 3D landmarks from the 900 px front ray casts, mapped through W3
  (`rebuild\landmarks3d_w3.json`).
- `rebuild_gbuffer.py`, `rebuild_pos.py` - UV / nv / alpha and world-position EXRs for the 5 views
  (`rebuild\uv_*.exr`, `rebuild\pos_*.exr`); `rebuild_texture.py` - mask + projection + gap fill ->
  `rebuild\atlas_rebuild.png`; `rebuild_pack.py` - packs the atlas into the blend.
- `../v7_resculpt_field3.py` - W3 field + self-test; `../v7_resculpt.py -- <src> <dst> v7_resculpt_field3`
  applies it; `rebuild_diag.py` - 900 px diagnostics (`diag_rebuild\`); `dump_neutral_w3.py`,
  `geo_meas2.py`, `nose_prof.py`, `rebuild_probe.py` - measurements.
- Rebuild order: `v7_resculpt.py` (texfix -> rebuild blend with W3) -> `rebuild_gbuffer.py`,
  `rebuild_pos.py` -> `rebuild_texture.py` -> `rebuild_pack.py` -> `rebuild_diag.py` ->
  `v7_face_render.py -- results\front_textured_v7_rebuild.blend <expr> <look>`.

## Stage 2c (v7) - Face re-sculpt: slimmer aquiline nose + slimmer face (2026-12-22; superseded by Stage 2d - user feedback: "even more weird")

**Deliverable:** `results\front_textured_v7_resculpt.blend` (59.7 MB, Blender 4.1, compressed).
Built from `results\front_textured_v7_facerig_texfix.blend` (left untouched). Use this file from now on.
Previews: `results\textured_preview\v7_resculpt\` - `compare_01_front_old_new_target.jpg`,
`compare_02_3q_old_new_target.jpg` (old / new / Nano Banana TARGET), `compare_03_profiles_old_new.jpg`,
`compare_04_nose_clay_old_new.jpg`, `compare_05_silhouette.jpg`, `compare_06_look_old_new.jpg`,
`sheet_look_with_hair.png`, `sheet_expressions_1..4.png`, `expr\` (38), `look\` (6).

### Why

The user (who knows Louis from his videos) found the model's nose too fat / wide / bulbous and
asked for Louis's real slimmer, aquiline ("eagle") nose, and for a slimmer face (decision: follow
Gemini's "slim everything slightly" rather than the earlier widen-temples idea). Gemini (browser,
same conversation as the texture fix) analysed our renders against IG / studio references and
Nano Banana produced a sculpt target `texture_work\face_rig\nano\nose_target_1.png`
("TARGET front / TARGET 3/4": slimmer aquiline nose, slightly slimmer lower face).
Its numeric brief: nasal root +1.5-2.5 mm and cleaner break, bridge -12..-18 % width and
+2..3.5 mm height, slight dorsal convexity (+1.5-2.5 mm at the rhinion), tip +2.5-4 mm forward and
-1.5..-2.5 mm down, tip taper -15..-20 %, alar wings -15..-22 % with less flare, nostrils smaller;
temples/cranium -4..-7 %, cheekbones -4..-6 %, jaw -6..-10 %, chin pad -5..-8 %, face length
neutral, lips a little fuller, brow arch +1..2 mm.

### What was done (`v7_resculpt_field.py` + `v7_resculpt.py`)

- Smooth 3D displacement field W(p) (mm-scale, world space, C1 smooth, no topology / UV / weight /
  bone / driver change) applied to the neutral **Mesh_0** and to **all 107 shape keys** (Basis + 72
  raw + 34 `F_*`) with the same per-vertex pre-pose map, and to **Hair / HairCap** (100 % `bone_113`)
  so the hair follows the reshaped skull.
  - nose: lateral slim factor 0.11-0.13 for the nose (+0.055 alar wings, +0.045 tip), lateral
    fade at |x| 24 -> 42 mm; forward push along the dorsum 3.1-5.3 mm (max at z 1646 rhinion and
    z 1614 tip), lateral sigma 11-14 mm; tip/infratip droop 1.7 + 0.7 mm, infratip tucked back
    0.9 mm, nasion slightly deepened, columella lowered 0.6 mm;
  - face: cheekbones/bizygomatic -5 %, jaw line -6.5 %, chin pad -5.5 %, temples/cranium -5.5 %,
    lips +0.5 mm forward, brow ridge lifted 1.0 mm.
- Resulting geometry (neutral, measured on the mesh): nose tip +4.8 mm forward / -1.7 mm down
  (old z 1613.7, y -79.6 mm -> y -84.4 mm), mid-dorsum +4.5..+5.3 mm forward (gentle dorsal hump ->
  aquiline profile), nasion break kept at y -60.4 mm, nose half-widths -10..-20 % (e.g. alar level
  z 1608: 25.6 -> 20.8 mm), face half-width 74.9 -> 71.9 mm at cheekbones (-4 %), -5 % at
  z 1612-1600, -7..-8 % at jaw level, skull half-width -5.5 %; 5,098 of 18,439 Mesh_0 vertices
  move > 0.05 mm (max 7.08 mm); hair moved up to 5.75 mm.
- Because the texture is surface-attached, the painted face follows the new geometry
  automatically (the painted nostrils / lips / eyes stay aligned; the painted nose simply
  becomes slimmer with the mesh). Texture retouch (dark nostril blobs -> narrow slits, cheek
  scratch, eyelid crease, under-eye bags, neck/collar specks) is still to do (Stage 2d).
- Verify (`v7_face_verify.py` texfix vs resculpt): 133 bones / 127 deform identical, 18,439 v /
  36,874 p, UVs identical, materials identical, vertex groups identical, Hair (1,371,384 v) /
  HairCap (5,565 v) topology + modifiers identical, 3 images identical, 34/34 drivers valid,
  prop -> key functional test 5/5 (smile 4,587 v 18.8 mm, jaw open 3,326 v 39.7 mm, blink.L
  582 v 9.6 mm, brow raise 2,434 v 10.1 mm, snarl 3,235 v 15.0 mm). Only vertex/key coordinates
  differ (expected).
- Full re-render of 38 expression close-ups + 6 beauty renders with hair from the saved file
  and the embedded panel test pass.

### Gemini's diagnosis of the "creepy" expressions (input for Stage 2d, not yet implemented)

Ranked: (1) missing anatomy - open mouth is a flat dark polygon hole with no teeth / tongue / gums
(jawOpen, laugh, surprise, mix smile open); no wetline / eyelashes; (2) shape-key artefacts -
smile-squint is driven by dropping the upper lid instead of raising the lower lid + cheek
(squint, laugh, mix smile soft read as sedated); painted lips thin, twist and pinch flat
(smile, smirk, warp, snarl); nasolabial / cheek pillow bulge (3q smile); forehead stays smooth
when brows raise; (3) texture - baked static shadows (under-eye bags, dark nostril blobs, lower-lip
/ chin shadow, heavy brown upper-lid crease that smears on blink), diagonal scratch on the right
cheek, neck / collar specks.
Planned fixes agreed with the user: add procedural upper/lower teeth arcs + gums + tongue as new
geometry inside the mouth pocket (upper on head, lower + tongue driven by jaw open; Mesh_0
topology untouched); rebuild expression recipes (remove upper-lid squint from smile/laugh, add
lower-lid raise / cheek raise, keep lip volume, clamp / drop warp, snarl, frownDeep, disgust,
pucker etc.); retouch the atlas (nostrils, scratch, lid crease, under-eye bags, collar specks).

### Scripts (Stage 2c)

- `v7_resculpt_field.py` - displacement field W + self-test on the neutral mesh
  (`python v7_resculpt_field.py`).
- `v7_resculpt.py` - applies W to Mesh_0 keys + Hair/HairCap through the per-vertex armature
  pre-pose matrices and saves the deliverable:
  `blender41 -b --factory-startup --python v7_resculpt.py -- results\front_textured_v7_facerig_texfix.blend results\front_textured_v7_resculpt.blend`
- `texture_work\face_rig\resculpt_diag.py` -> `diag_resculpt\` 900 px neutral / clay / 3q / side
  renders; `texture_work\face_rig\dump_neutral.py`, `nose_prof.py`, `probe_pose.py` - mesh /
  pose measurements.
- `v7_resculpt_sheets` logic is in the inline build of `results\textured_preview\v7_resculpt\`
  (same grid helper as `v7_texfix_sheets.py`).

## Stage 2 (v7) - Face rig (2026-12-22; superseded by Stage 2b file, same rig)

Base = the accepted Stage 1 file `results\front_textured_v7_hair.blend` (left untouched).
**Deliverable (pre-texture-fix):** `results\front_textured_v7_facerig.blend` (Blender 4.1 format, compressed, 53.8 MB);
the current file with the aligned face texture is `results\front_textured_v7_facerig_texfix.blend` (Stage 2b above).
Previews: `results\textured_preview\v7_face\` - `sheet_expressions_1..3.png` (34 expression
close-ups, hair hidden), `sheet_3quarter.png`, `sheet_look_with_hair.png` (6 beauty renders
with hair), individual renders in `expr\` (38) and `look\` (6).

### What was added (all on top of the Stage 1 scene, nothing removed)

- **34 expression shape keys `F_*`** on `Mesh_0` (107 keys total = `Basis` + 72 raw
  `target_0..71` + 34 new), baked by `v7_face_rig.py` as linear combinations of the avatar's
  own raw targets (delta = sum of weights x raw target delta), each driven by one slider.
  The 72 raw identity targets are kept byte-identical so the face can still be re-shaped.
- **6 non-deforming controller bones** added to `track00` (127 -> 133 bones, all
  `use_deform=False`, parented to head bone `bone_113`, bone collection `Face Controls`, drawn
  as rings in the `FaceRigWidgets` collection): `FACIAL_Presets`, `FACIAL_Brows`,
  `FACIAL_Eyes`, `FACIAL_Mouth`, `FACIAL_Lips`, `FACIAL_Jaw`, parked in a vertical column at
  x=0.175, y=-0.30, z 1.525..1.735 beside the face so they follow the head.
- **34 custom-property sliders** (float 0..1, named per control) on those bones. Each drives
  one `F_*` shape key `value` through a `SUM` driver (no Python expression -> drivers evaluate
  even when Blender opens the file with Auto Run Python Scripts disabled; the dummy `all_tracks`
  action that pinned every shape key to 0 in the Stage 1 file was removed).
- **`MouthInterior` material** (second slot on `Mesh_0`, 188 faces / 122 verts): the small
  lip-pocket wall behind the closed lips was fully hidden from the front and painted as plain
  skin, so jaw opening used to stretch a flat beige patch into view. Those faces now use a dark
  warm Principled material -> `jawOpen`, `laugh`, `surprise`, `disgust` read as a real dark
  open mouth; neutral pose is unchanged (faces occluded), no vertex/UV/weight touched.
- **`face_rig_panel.py`** text block embedded in the .blend (and kept as a file in the project
  folder): adds a 3D Viewport sidebar tab **"Face Rig"** (N panel) with every slider grouped in
  boxes, plus "Key all (non-zero) controls on this frame" and "Reset all face controls"
  buttons. A "select group bone" icon next to each group header jumps to the bone.

### Controls (character's left = `.L` = +X = image-right when viewed from the front)

| Group bone | Sliders (prop name) | Shape key | Composition of raw targets |
|---|---|---|---|
| `FACIAL_Presets` | `laugh` | `F_expr_laugh` | t32 1.0, t33 1.0, t24 0.6, t14 0.5, t15 0.5, t22 0.3, t23 0.3 |
| | `surprise` | `F_expr_surprise` | t22 1.2, t23 1.2, t16 1.0, t19 1.0, t24 0.35 |
| | `angry` | `F_expr_angry` | t0 1.2, t1 1.2, t40 0.4, t41 0.4, t8 0.6 |
| | `sad` | `F_expr_sad` | t22 0.8, t23 0.8, t32 -0.3, t33 -0.3, t30 1.0, t31 1.0 |
| | `disgust` | `F_expr_disgust` | t40 0.7, t41 0.7, t9 0.8, t8 0.5, t0 0.6, t1 0.6 |
| `FACIAL_Brows` | `raise`, `raise.L`, `raise.R`, `innerUp`, `down` | `F_browRaise` | t22 1.0, t23 1.0, t16 0.6, t19 0.6 |
| | | `F_browRaise_L` / `_R` | t22 1.3 (+t16 0.6) / t23 1.3 (+t19 0.6) |
| | | `F_browInnerUp` | t22 1.0, t23 1.0, t6 0.6, t7 0.6 |
| | | `F_browDown` | t0 1.0, t1 1.0, t8 0.3 |
| `FACIAL_Eyes` | `blink.L`, `blink.R` | `F_eyeBlink_L` / `_R` | t12 1.0 / t13 1.0 |
| | `squint.L`, `squint.R` | `F_eyeSquint_L` / `_R` | t14 1.0 / t15 1.0 |
| | `wide.L`, `wide.R` | `F_eyeWide_L` / `_R` | t16 1.5, t14 -0.4 / t19 1.5, t15 -0.4 |
| `FACIAL_Mouth` | `smile` | `F_mouthSmile` | t32 1.0, t33 1.0, t14 0.25, t15 0.25, t22 0.3, t23 0.3 |
| | `smile.L`, `smile.R` | `F_mouthSmile_L` / `_R` | t32 1.0, t14 0.2, t60 0.35 / t33 1.0, t15 0.2, t61 0.35 |
| | `smirk.L`, `smirk.R` | `F_mouthSmirk_L` / `_R` | t50 1.0, t14 0.3, t22 0.3 / t52 1.0, t15 0.3, t23 0.3 |
| | `frown` | `F_mouthFrown` | t32 -0.6, t33 -0.6 |
| | `frownDeep` | `F_mouthFrownDeep` | t32 -0.65, t33 -0.65, t30 1.0, t31 1.0, t8 0.5, t0 0.4, t1 0.4 |
| | `pucker` | `F_mouthPucker` | t27 1.5, t32 -0.7, t33 -0.7, t9 0.5 |
| | `warp.L`, `warp.R` | `F_mouthWarp_L` / `_R` | t56 1.0, t14 0.3, t0 0.5 / t57 1.0, t15 0.3, t1 0.5 |
| `FACIAL_Lips` | `press` | `F_lipPress` | t8 1.0 |
| | `upperLip.L`, `upperLip.R` | `F_lipUpperUp_L` / `_R` | t35 1.0, t46 0.5 / t37 1.0, t48 0.5 |
| | `lowerLip.down` | `F_lipLowerDown` | t44 1.0, t46 1.0 |
| | `snarl.L`, `snarl.R`, `snarl` | `F_snarl_L` / `_R` / `F_snarl` | t40 1.0 / t41 1.0 / t40 0.8, t41 0.8, t0 0.4, t1 0.4, t6 0.5, t7 0.5 |
| `FACIAL_Jaw` | `open` | `F_jawOpen` | t24 1.0 |

Sliders are additive shape keys: mix presets with parts (e.g. `laugh` 0.6 + `blink.L` 1.0).
Typical mixes rendered in the previews: `mix_smile_soft` (smile 0.7 + squint L/R 0.6 + open 0.15),
`mix_wink_smirk` (blink.R 1 + smirk.L 0.85 + raise.R 0.7), `mix_annoyed` (down 0.8 + frown 0.7 +
press 0.5 + warp.L 0.3), `mix_smile_open` (smile 0.9 + open 0.45 + squint L/R 0.5).

### How to pose / animate

1. Open `results\front_textured_v7_facerig.blend` (Blender 4.1 or 4.4+).
2. UI: either allow scripts on open ("Auto Run Python Scripts" -> the embedded panel registers
   automatically; if Blender opened it with scripts disabled, open the Text Editor, pick
   `face_rig_panel.py`, press Run Script / Alt+P), then **3D Viewport > Sidebar (N) > Face Rig**.
   Without the panel: Pose Mode, select one of the `FACIAL_*` bones, **Sidebar (N) > Item >
   Custom Properties**.
3. Drag sliders to pose. Hover a slider and press **I** to keyframe it; **Key all (non-zero)**
   keys every active slider on the current frame into the `track00` action. **Reset** zeroes all.
4. The `F_*` keys can also be keyed/mixed directly in Object Data Properties > Shape Keys, or
   read by other drivers (e.g. a single "Face preset" driver). All controls are children of
   `bone_113`, so the face controls follow head motion.

### Verification (`v7_face_verify.py`, final file reopened in factory-startup Blender 4.1)

- Armature: 127 -> 133 bones; the 6 new bones are non-deforming, parented to `bone_113`;
  original 127 bones (head/tail/parent/deform flags), original pose, 127 deform bones identical.
- `Mesh_0`: 18,439 verts / 36,874 polys unchanged; UVs identical; only 188 polys changed
  material slot (0 -> `MouthInterior`); `Basis` + 72 raw targets byte-identical; evaluated
  neutral mesh vs Stage 1 file: max diff 0.0 m (moved verts > 0.2 mm: 0).
- `Hair` (1,371,384 verts / 609,504 quads) and `HairCap` (5,565 verts / 1,855 tris) unchanged,
  vertex groups incl. `bone_113` identical, images/atlases identical.
- Rig: 0 shape-key actions, 34 drivers, all type `SUM`, 34/34 valid when opened with
  auto-execution disabled; all raw targets and `F_*` keys at 0, all 34 custom props at 0.
- Functional prop -> driver -> shape key -> evaluated mesh test on the reopened file: smile
  (4,588 verts, 18.8 mm), jaw open (3,326 verts, 39.7 mm), blink.L (582 verts, 9.6 mm), brow
  raise (2,434 verts, 10.1 mm), snarl (3,235 verts, 15.0 mm) = 5/5; smile affects only the
  face (z 1.503..1.721).
- Embedded panel executed in memory: registers 6 groups / 34 sliders, `facerig.key_all` creates
  keyframes on the used custom properties, `facerig.reset` returns them to 0 (test keys were
  discarded, not saved).

### Known limits of the face rig

- The MHR head has **no modelled mouth cavity, teeth or tongue**. `MouthInterior` turns the
  hidden lip-pocket faces into a dark opening (reads well for jaw open / laugh / surprise /
  disgust up to ~0.6), but at full `open` it is a flat dark shape; the painted teeth only show
  through the smile stretch. No lip-roll / tongue controls.
- **No separate eyeballs** and no eye-look (gaze) bones: the eyes are part of the painted head
  mesh (`AvatarDiffuse`). Blink and squint are clean **with the Stage 2b texture fix**
  (`front_textured_v7_facerig_texfix.blend`; in the pre-fix file the painted iris smeared on the
  closing lid); `wide` mostly lifts the brows (eye opening moves only subtly - the MHR targets
  for it are weak).
- Expressions are rebuilt from this avatar's raw MHR morphs (mostly identity components, only
  ~20 read as clear action units), so brows / cheek / nose controls are subtler than in a
  FACS-scanned rig; the combinations above were tuned on this face. Sliders are clamped 0..1 in
  the UI; values >1 or <0 can be typed in the custom property field if a stronger pose is wanted
  (e.g. `raise` 1.5).
- Brows and eyelashes are painted into the atlas (no brow-hair geometry), so in beauty renders
  the fringe partly covers the brows; the expression sheets hide hair for a clear read.
- The face rig is shape-key based (no new weighted deform bones; face bones 114-126 keep their
  original zero weights). GLB export of the 34 `F_*` keys was not redone (the .glb stays at v5).
- Still **not applied** (awaiting user go-ahead): the earlier Stage 2 geometry request
  "wider top of head + narrower jaw" (cranium/temple widen + jaw taper, inverted-triangle face)
  was not baked into the mesh so the face stays identical to the accepted Stage 1 model.

### Scripts (Stage 2)

- `v7_face_rig.py` (Blender 4.1, ~30 s): opens stage-1 blend, clears `all_tracks`, bakes the 34
  `F_*` keys, adds `MouthInterior`, adds 6 control bones + ring widget, 34 custom props +
  `SUM` drivers, embeds the panel, verifies drivers, saves the deliverable.
  `blender41 -b --factory-startup --python v7_face_rig.py -- <src.blend> texture_work\face_rig\face_expr_spec.json results\front_textured_v7_facerig.blend`
- `texture_work\face_rig\face_expr_spec.json` - single source of truth for the 34 keys (raw
  target weights) and UI groups; edit + rerun the builder to re-tune any expression.
- `face_rig_panel.py` - sidebar panel source; `v7_face_rig.py` fills its `__GRID__` and embeds
  it as a text block (`use_module=True`).
- `v7_face_render.py` (Blender 4.1): reopens the saved deliverable, renders 38 expression
  close-ups + 6 beauty renders with hair, tests the embedded panel. `v7_face_verify.py` -
  structural + functional comparison against the Stage 1 file.
- Probe history in `texture_work\face_rig\`: `key_sheet.py` (all 72 raw targets rendered),
  `render_combos.py` + `probe_spec1..3.json` (expression-combination probes `probe1..3\`),
  `probe4.py` (mouth-interior material + laugh / frown variants `probe4\`), `probe_mouth.py`
  (found the 122 hidden lip-pocket verts). Driver experiments: `dbg_driver*.py`.

## Stage 1 (v7 R2) - realistic purple hair on the v4 base (2026-12-21)

Base = the user's own **v4** file (`results\previous_v4\front_textured.blend`, untouched).
The v6 face remake was rejected by the user, so v4 geometry/atlas remain the base; v7 only
replaces the cramped particle-hair experiment with real hair geometry.

**Round 2 (current deliverable):** after the user reviewed round 1 ("looks like grass / carpet,
thickness too even, hair randomly covering the forehead, wants a tidy flow closer to the photo
with thinner edges/tips and real bangs"), the hair generator was redesigned. A first attempt
with wide flat "lock sheets" (gen11-13) looked like paint strokes / a swim cap and was discarded;
the final approach keeps fine fibre ribbons but re-organises them into coherent clumped locks
(see below).

**Deliverable:** `results\front_textured_v7_hair.blend` (Blender 4.1 format, 49.8 MB, compressed,
EEVEE Legacy; Blender 4.4 opens it too). Round-1 file kept for rollback as
`results\previous_v7_hair\front_textured_v7_hair_round1_k.blend`. Previews:
`results\textured_preview\v7_hair\` (hair_front/3qL/3qR/sideL/sideR/back/back3q, bust_front/3q,
body_front/3q/side/back). Comparison sheets: `results\compare_hair_v7.jpg`
(photos / v4 original / v7) and `results\compare_hair_v7_closeup.jpg` (hair close-ups).

### What changed vs v4

- **Removed** the user's `Mesh_0.001` particle-hair scatter (1000 parent strands, no children)
  and its particle settings - that was the "cramped" hair. Nothing else on `Mesh_0`, the 127-bone
  `track00` armature, the 73 MHR shape keys or the lights/camera was modified.
- **New object `Hair`** - 1,307,880 verts / 581,280 quads (72,660 strand ribbons in 865 locks = 415 inner + 450 outer locks, plus 64 base-layer locks and 110 short nape/undercut fill locks) built by `v7_hair_gen19.py`:
  blue-noise lock guides sampled on the painted scalp (623 cm2 including the dark crown paint),
  84 child fibres per guide. Round-2 lock logic:
  - **clumped, pointed locks:** children converge strongly toward the guide tip
    (clump factor 0.80-0.96) instead of running parallel -> each lock narrows to a point instead
    of an even-thickness strip; outer fibres of a lock are up to 20% shorter (feathered,
    thinner lock edges); final ribbon width tapers with `(1-s)^0.92` to a ~0.03 mm hair tip;
  - **tidy flow:** gentle coherent waves only (0.2-0.8 mm), fly-away frizz cut from 5.5% to 1.2%
    with small amplitude, tip "flick" on only ~24% of locks and much smaller, tufts 3.5% - this
    removes the grass/straw halo of round 1;
  - **no carpet texture:** children inherit the lock tint (88%: lock colour +-1 ramp column,
    12% family centre) instead of per-strand salt-and-pepper, and the ramp streak noise was
    reduced -> flowing light/dark bands like combed hair;
  - **two layers:** 60% of locks are inner mass locks (ending at ~60-75% depth between scalp and
    outer shell, slightly narrower), 40% are outer silhouette locks, plus 30 crown base + 34
    front base scalp-hugging guides and 110 short nape/undercut fill guides, so gaps read as
    shadowed depth, not dark holes;
  - **bangs (fringe):** front guides (roots on the forehead hairline and top-front crown) sweep
    away from the off-centre part at x = -0.012 onto a fixed row of 14 pointed lock tips at brow
    level (x -0.088..+0.086, z 1.650-1.686) with a real forehead gap of 14 mm centred on the part
    (tips -0.019 / -0.005); crown locks cross the part line high up (45%) so the parting is a
    narrow shadowed line, not a bald groove; outer slots drop into long face-framing side locks
    (z ~ 1.64-1.66), ears stay exposed;
  - **crown / back / sides:** crown whorl swirls around the pole; back = shingled long locks
    from the crown down the occiput over mid locks; sides = two-block layers over the temples
    with a short dark undercut hugging the scalp around/below the ears; nape undercut locks now
    sit close to the skin (rho 0.87-0.89 instead of 0.94) so the hairline meets the skin instead
    of floating.
- **Material `HairStrands`** - ramp atlas `hair_ramp.png` (packed, 32 tone columns x 512 v):
  4 families dark/mid/light/pink keyed to the studio-photo palette, root-to-tip gradient
  (0.58 root -> 1.05 highlight -> 0.90 tip), smooth cross-section shading, light streak noise;
  matte Principled (Roughness 0.58, Specular 0.24). Render colour percentiles line up with the
  photos: front p10/30/50/70/90 = (93,57,78)/(109,69,92)/(121,77,102)/(134,85,111)/(150,96,123)
  vs photo (81,47,62)/(107,66,85)/(125,79,98)/(136,89,108)/(151,104,122); mean saturation
  92.3 vs 93.0; 3/4 and back within a similar margin.
- **Under-cap `HairCap`** - the 1,855 painted scalp triangles lifted 4.5 mm along their normals
  (5,565 verts) with matte `HairCapAtlas` (= copy of `AvatarDiffuse` multiplied by
  (0.92, 0.84, 0.90), i.e. the fixed painted-hair atlas slightly darkened). Shown only in the
  deepest gaps (parting, undercut, nape); because it now carries the painted hair texture it
  reads as short/shadowed hair instead of a black hole.
- **Rig binding** - both `Hair` and `HairCap` are parented to `track00` with an Armature modifier
  and a single vertex group `bone_113` (head) at weight 1.0. Geometry is stored in rest space, so
  it follows every head/neck pose with no double transform. Verified in Blender 4.1: after
  rotating `bone_113` by 28 deg yaw / -9 deg nod both objects move with the skull (pose test
  renders `texture_work\v7\render_pose2\pose_front|3q|back|side.png`, not saved into the blend).
- **Atlas repair** - the packed `front_diffuse_v4d.png` inside the v4 file had a ~93 x 89 px
  pure-black paint dab (RGB ~6,6,6) at rows 922-1011, cols 2545-2638 that rendered as a black blob
  on the shirt shoulder in every view. v7 swaps in `texture_work\v7\atlas_v4_fixed.png`
  (= v4 packed atlas with only that feature blended to the clean atlas `texture_work\front_diffuse_v4d.png`,
  ring alignment verified 0 px shift, 0.68 gray levels mean residual); packed in the file.
  The blob is gone in all v7 renders (compare row B vs C of `compare_hair_v7.jpg`).
- **Known limits of the round-2 hair:** the bang V-gap shows the darkened painted under-cap
  (deep purple shadow), not skin - the forehead under the original fringe is painted as hair in
  the atlas. The profile still shows a dark undercut hollow just behind the ear. The top has
  one small cowlick tuft like the photo's tousled crown. Strands are opaque ribbons (no
  per-strand transparency), so highlights are softer than real translucent hair.
- **Unchanged leftovers** from v4 that are NOT from the hair work: grey seam patches at the
  sleeve/back/shoulder of the T-shirt (already present in v4 and in the original reconstruction).

### Scripts

- `v7_hair_gen19.py` - current hair generator (numpy + cv2, ~50 s): writes
  `texture_work\v7\hair_data_v7.npz` + `hair_ramp.png`. Round-2 evolution: gen14 (clumped locks
  + bangs slots) -> gen15 (inner/outer layering) -> gen16 (narrower part gap, crown part crossing,
  fewer tufts) -> gen17/18 (nape & undercut hug the scalp, low fill guides) -> gen19 (110 low
  fill guides). gen8-10 (radial clump), gen11-13 (flat lock sheets - looked like paint, rejected),
  gen7 (round 1) kept for reference. Tunables via env vars (seed, guide/child counts, strand
  width, fly fraction, guide dmin).
- `v7_hair_build2.py` - Blender 4.4 builder (round-1 cap material). `v7_hair_build8.py` - current
  builder: opens a copy of the v4 file, strips particle hair, swaps the fixed atlas, builds
  `Hair` + `HairCap`, renders previews, saves a temp blend. Other builders 3-7 were the
  rejected/unused variants.
- `v7_finalize.py` - Blender **4.1** pass: re-renders previews with EEVEE Legacy, saves the
  compressed 4.1-format deliverable, runs the bone_113 pose test in memory.
- `v7_sheet.py` - builds the two comparison sheets. `texture_work\v7\diag\` holds the blob
  diagnosis images (atlas zooms, packed-vs-work diffs) and fringe/side close-up crops.

### Open items for next stages

- **Stage 2 face rig: DONE** (see the Stage 2 section at the top; deliverable
  `results\front_textured_v7_facerig.blend`).
- **Stage 2 geometry reshape (not started, needs user go-ahead):** user clarified the face
  direction = "Wider top of head + narrower jaw": widen the upper skull / temples / cranium
  (keep height, keep eyes/nose/mouth intact) and taper the jaw/chin inward into an
  inverted-triangle face. Needs geometry edit of `Mesh_0` in those zones with UV-consistent
  re-bake (`multiview_texture2.py`); the face rig's expression keys are built from the 72 raw
  MHR targets, so if the head shape is edited the `F_*` keys must be rebuilt on the new mesh
  (or the reshape stored as extra shape keys).
- **Stage 3:** body IK / control rig with easy-to-grab box custom shapes.
- **Stage 4:** reference-video motion via Cascadeur.
- GLB export is still at v4/v5 level; the strand hair is Blender-only and would need mesh/bake
  conversion for glTF.

## v6 - face remake on top of the user-edited scene (superseded: user rejected v6, v4 kept as base)

The user edited `results\front_textured.blend` in Blender 4.1: cut the old hair cap into
a scalp emitter (`Mesh_0.001`, 866 verts, 1597 polys, 73 shape keys, armature modifier)
with a **particle-system hair** (`ParticleSystem`: HAIR, count 1000, children
interpolated, length 0.08 m) and reshaped `Mesh_0` (chest/abdomen fix; posed y max
0.194 instead of 0.206). Saved 15:22. The saved file was copied to
`texture_work\v6\user_scene.blend`; **nothing in the user's files or open Blender
session was overwritten**.

- **Reference photos of ?? (??? / Louis, IG @louislyc0602)** downloaded from news
  articles into `ref_photos\` (21+13 images; best face refs: `42_d6305403.jpg`
  purple-hair selfie, `01_2661780-XXL.jpg` frontal, `04_2661782-XXL.jpg` 3/4 neutral,
  `08/09/10` close-ups).
- **Face remake (v6 atlas `texture_work\front_diffuse_v6.png`)**:
  - `v6_face_polish.py`: works on a 2? upscaled front photo, retouches the studio
    face toward ??'s look using the studio pixels themselves (no cross-photo
    smearing): brows darker/thicker with real brow-hair mask, eyes with stronger
    contrast (whiter sclera, darker iris/lash line), rosier/less-yellow skin tone,
    richer pink lips, lifted dark alar-crease smudges, local unsharp mask.
    ? `photos_v6/front_2x_face.png`.
  - `v6_face_donor.py` (experimental, not kept): TPS-warped transplant of ref 42's
    upper face onto the studio face ? produced paler/sleepier eyes and worse nose
    smudges, so the polish route was kept instead.
  - Re-bake: `multiview_texture2.py` with `HEAD_ALIGN=head_align_v6.json` (front
    view = `photos_v6/front_2x_face.png` at 2? scale s=1240, tx=861.6, ty=2379.0;
    profiles/back unchanged) ? all other texels identical to v5.
  - `v6_apply.py` (Blender **4.1** headless): opens the user's scene copy, swaps the
    `AvatarDiffuse` image to the v6 atlas, sets engine `BLENDER_EEVEE` (4.1 name),
    renders previews, saves `texture_work\v6\v6_scene.blend` ? copied to
    **`results\front_textured_v6.blend`** (4.1-compatible; `Mesh_0` local coords
    identical to the user's file = body fix kept; `Mesh_0.001` + particle hair kept;
    atlas packed).
- Preview note: the same atlas looks paler/harsher in **Blender 4.1 EEVEE Legacy**
  than in **4.4 EEVEE Next** (AgX); renders for comparison are in
  `results\textured_preview\v6_*.png` and `results\compare_face_v6.jpg`.
- The open Blender 4.1 session cannot be scripted externally (no remote addon /
  port); to use the result: close or keep the old window, open
  `results\front_textured_v6.blend` (or swap the `AvatarDiffuse` image in your
  current file to `results\avatar_diffuse_4096_v6.png` and set engine to EEVEE).
- glTF export is not redone for v6: particle hair is Blender-only and is not
  exported by Blender 4.1's glTF exporter, so the `.glb` stays at v5.

## Current status ? v5 "soft-blended texture + protruding hair cap"

The model stands upright (v3 head pitch +12?, v4 posture straightening) and now
has a real hair volume and a much cleaner, more coherent texture.

### Texture v5 (why it looked "stitched together" and what changed)

- **Soft cross-fading instead of hard photo switches** in `multiview_texture2.py`:
  - head views blend over ?5? (`BLEND_BAND=10`) around the front?profile?back
    hand-over (cheek line), so the vertical cheek seam is gone;
  - body front?profile hand-over is a smooth azimuth weight (`BODY_PROF_MIN=45`,
    `BODY_PROF_MAX=72`, fading back to `BODY_PROF_BACK0/1=112/128`), profile photos
    only on limbs/hips/upper shoulders (`|x|>0.205` or z<0.92 / z>1.455), and only
    on triangles that pass a 4-point depth-buffer occlusion test; torso sides are
    a smooth front/back mix ? no more checkerboard on sleeves/shoulders and no 3/4
    shirt patch;
  - neck-front overlay now fades out smoothly through the jaw (z 1.50?1.56) instead
    of a hard z=1.535 saw-tooth;
  - profile photos get a **2-D tone-gain map** (`TONE_2D=1`, 12?12 grid, smoothed)
    fitted on the overlap with the front photo, so the profile side matches the
    front lighting gradient (removes most of the cheek tone step).
- Bake settings: `front_diffuse_v5d.png` ? `avatar_diffuse_4096.png`,
  `DATA_NPZ=fixbody_data.npz`, `HEAD_ALIGN=head_align_fixbody.json`, `PREF_PROFILE=24`.

### Hair v5 (new protruding hair shell)

- `hair_build.py` builds a parametric ellipsoid cap over the skull in posed world
  space (centre (0.002, 0.040, 1.688), radii 0.110/0.126/0.111 m): wavy fringe
  with forward flip resting on the forehead, sideburn dip in front of the ear,
  hair passing over the ear tops and down to the nape (z?1.57), ~2.5?3 cm of
  volume on the crown, tapering to ~1 cm at the hairline; small radial bumps for
  a fluffy surface. 2,401 verts / 4,680 tris, skinned 100 % to `bone_113` with an
  Armature modifier (moves with the head; verified evaluated == designed to 1e-5 m).
- `bake_hair.py` bakes a 1024? hair atlas (`hair_diffuse.png`): per-triangle
  view choice by normal azimuth among front / right profile / left profile / back
  (band 26? blend, hair-only pixel validity mask, face-feature exclusion boxes,
  tone matched to the front hair, highlight compression to the base hair colour
  (median ? RGB 110,70,87), nearest-fill + slight blur).
- Exported as a second skinned mesh `Hair` with material `HairDiffuse`
  (single-sided) sharing the same 127-joint skin as the body.
- Older builds: `results\previous_v4\` (v4, painted hair, hard seams),
  `previous_v3\`, `previous_v2\`, `prototype_v1\`.

### Verified v5 GLB (re-imported in Blender 4.4)

- 10.4 MB; 1 skin `track00` (127 joints); **2 meshes**: `Mesh_0` 23,998 verts /
  36,874 tris, 73 shape keys (72 morph targets), material `AvatarDiffuse`
  (4096? atlas); `Hair` 2,401 verts / 4,680 tris, material `HairDiffuse`
  (1024? atlas). Both materials single-sided. Posed bounds: body x ?0.272,
  y ?0.085?+0.206, z 0.0125?1.768; hair x ?0.10, y ?0.075?+0.166, z 1.581?1.799.

### Known remaining limitations (v5)

- The hair is a smooth textured cap (no individual strands) ? silhouette and
  colour match the photos, close-up it reads as a stylised hair volume; the dark
  painted fringe on the scalp shows through the gap under the cap edge (reads as
  shadow under the fringe).
- Pure profile close-ups still show a small zigzag under the jaw (front overlay ?
  profile at the neck) and a patchwork bit at the nape/shoulder collar; the 3/4
  full-body still has a faint seam near the armpit.
- MHR face shape is approximate (flatter brow-to-nose profile, smaller occiput);
  `three_quarter_left.png` is still not used in the bake.
- KeenTools FaceBuilder trial is expired (unusable without a paid key); addon
  still installed in the Blender 4.4 profile, untouched licence files.

## Results (`results\`)

| File | What it is |
|---|---|
| `front_textured_v7_facerig_v8.blend` | **Stage 2e v2 (latest deliverable, 2026-12-25)**: Claude v7 + dark mouth interior (slab removed), rebuilt teeth/gums/tongue, `FaceLashes` lash ribbons, `EyeOverlay`, 46-control spec v9c (cheek/dimple keys, `F_smileFix`, rebalanced smile/laugh/surprise/wink), old procedural hair kept |
| `front_textured_v7_facerig_v7.blend` | Claude's v7 baseline (untouched) |
| `front_textured_v7_facefix.blend` | Stage 2e v1 (2026-12-24): Stage 2d + W4 lips + graded TARGET atlas + softer skin material + spec v2 (42 `F_*`) + inner mouth (teeth/gums/tongue, jaw/tongue helpers, 136 bones) - rejected on expressions, kept as history |
| `front_textured_v7_rebuild.blend` | Stage 2d: TARGET rebuild (W3 geometry, re-projected atlas, old 34-key rig) - history |
| `front_textured_v7_resculpt.blend`, `front_textured_v7_facerig_texfix.blend`, `front_textured_v7_facerig.blend`, `front_textured_v7_hair.blend` | Earlier v7 stages (2c, 2b, 2, 1) - history |
| `front.glb` | Rigged MHR body fitted to `front.png` (original, unposed) ? base |
| `back.glb`, `right.glb`, `left.glb`, `three_quarter_left.glb` | Same rig fitted to each other photo |
| `front_textured.glb` | **v5**: upright rig + straightened posture + soft-blended 4096? atlas + protruding `Hair` mesh (1024? hair atlas) |
| `front_textured.blend` | Blender scene for v5 (both atlases packed, `Hair` object included) |
| `avatar_diffuse_4096.png` | v5 body/facial atlas |
| `hair_diffuse_1024.png` | v5 hair-cap atlas |
| `compare_sheet.jpg` | Photo vs v5 full-body renders (front, 3/4, profile, back) |
| `compare_faces.jpg` | Photo vs v5 head close-ups (front, 3/4, profile ?2) |
| `textured_preview\textured_*.png` | v5 EEVEE full-body renders |
| `textured_preview\face_*.png` | v5 EEVEE head close-ups (front/threeq/side/left/back) |
| `preview\*` | Grey clay previews of the original untextured GLBs |
| `previous_v4\`, `previous_v3\`, `previous_v2\`, `prototype_v1\` | Earlier textured builds |

## Texture / geometry pipeline (scripts in this folder)

Base:
1. `texture_step1_prepare.py` (Blender): Smart-UV unwrap, export posed triangles
   + UVs + normals (`texture_work\front_data.npz`), save `front_uv.blend`.
2. `align_views.py` (embedded Python): whole-body front/back fits → `align.json`.

v3 head fix:
3. `head_pose_fix.py` (Blender): rotate pose bone `bone_113` +12° face-up about
   (0, −0.10, 1.60) → `texture_work\fix12_uv.blend` + `fix12_data.npz`.
4. `texture_work\head_align_fix12.json`: front s=620 tx=430.8 ty=1189.5; profiles
   s=560, ty=1103.53, tx 528.34/335.66.
5. Measurement helpers: `fix_landmarks.py`, `tilt_probe.py`, `pose_probe.py`,
   `model_landmarks.py`, `contour_dump.py`, `landmark_crops.py`, `head_debug.py`.

v4 posture fix:
6. `posture_shift.py` (system python): photo profile silhouette vs model slice
   extents under the head-fixed profile camera → required y shift g(z).
7. `posture_fix.py` (Blender): applies `y' = y + f(z)` to all pose bones on top of
   `fix12_uv.blend` → `texture_work\fixbody_uv.blend` + `fixbody_data.npz`.
   `texture_work\head_align_fixbody.json`: profile tx 406.26 / 457.74 (shifted by
   −560·0.218).

Bake + assemble:
8. `multiview_texture2.py` (system python: numpy, cv2, Pillow). Env vars:
   `DATA_NPZ` (fixbody_data.npz), `HEAD_ALIGN` (head_align_fixbody.json), `ATLAS`
   4096, `OUT_NAME`, `PREF_PROFILE` 24, `BLEND_BAND` 0.001, `Z_HEAD_MIN` 1.50,
   `HEAD_YMIN` −0.30, `HEAD_YMAX` 0.28, `NECK_ZMIN` 1.40, `NECK_XMAX` 0.16,
   `NECK_ZMAX` 1.535, `NECK_XMAX2` 0.085, `BODY_PROFILE` 1, `BODY_PROF_MIN` 55,
   `TONE_MATCH` 1, `TONE_ROW` 1, `USE_THREEQ` 0.
9. `texture_step2_assemble.py` (Blender): `TEX_PATH`, `OUT_SUFFIX`, `PREVIEW_TAG`,
   `FACE_VIEWS=1` → packs atlas, exports GLB/blend, renders previews.
10. `verify_glb.py`, `verify_v4d_pose.py` (Blender): rig stats & re-import check.

v5 additions:
- `hair_mask.py`, `hair_mask2.py`: classify purple hair triangles on the head from
  the v4 atlas (debug overlays `hair_mask_*.png`).
- `hair_build.py` (Blender): builds the parametric hair cap, adds `Hair` object
  (vertex group `bone_113`, Armature modifier) ? `texture_work\fixhair_uv.blend`
  + `fixhair_hair_data.npz`.
  `blender -b --factory-startup --python hair_build.py -- texture_work\fixbody_uv.blend texture_work\fixhair`
- `bake_hair.py` (system python): bakes `texture_work\hair_diffuse.png` (1024?).
- `multiview_texture2.py` v5 env: `BLEND_BAND=10`, `NECK_ZMIN=1.40`,
  `NECK_XMAX=0.16`, `NECK_ZMAX=1.56`, `NECK_XMAX2=0.085`, `BODY_PROFILE=1`,
  `BODY_PROF_MIN=45`, `BODY_PROF_MAX=72`, `BODY_PROF_BACK0=112`,
  `BODY_PROF_BACK1=128`, `TONE_2D=1`, `HEAD_YMIN=-0.30`, `HEAD_YMAX=0.28`,
  `PREF_PROFILE=24`.
- `texture_step2_assemble.py`: keeps `Hair*` objects, assigns `HairDiffuse`
  (`HAIR_TEX`), sets backface culling, exports both meshes.

```powershell
# v5 full rebuild (after fixbody_uv.blend exists)
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python hair_build.py -- C:\Users\user\AvatarProject\texture_work\fixbody_uv.blend C:\Users\user\AvatarProject\texture_work\fixhair
python bake_hair.py
$env:DATA_NPZ='fixbody_data.npz'; $env:HEAD_ALIGN='head_align_fixbody.json'
$env:ATLAS='4096'; $env:OUT_NAME='front_diffuse_v5d.png'; $env:PREF_PROFILE='24'; $env:BLEND_BAND='10'
$env:Z_HEAD_MIN='1.50'; $env:USE_THREEQ='0'; $env:HEAD_YMIN='-0.30'; $env:HEAD_YMAX='0.28'
$env:NECK_ZMIN='1.40'; $env:NECK_XMAX='0.16'; $env:NECK_ZMAX='1.56'; $env:NECK_XMAX2='0.085'
$env:BODY_PROFILE='1'; $env:BODY_PROF_MIN='45'; $env:BODY_PROF_MAX='72'
$env:BODY_PROF_BACK0='112'; $env:BODY_PROF_BACK1='128'; $env:TONE_2D='1'; $env:TONE_ROW='0'
python multiview_texture2.py
$env:TEX_PATH='C:\Users\user\AvatarProject\texture_work\front_diffuse_v5d.png'
$env:HAIR_TEX='C:\Users\user\AvatarProject\texture_work\hair_diffuse.png'
$env:OUT_SUFFIX='_v5i'; $env:PREVIEW_TAG='v5i'; $env:FACE_VIEWS='1'
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python texture_step2_assemble.py -- 'C:\Users\user\AvatarProject\texture_work\fixhair'
```

```powershell
# v4 full rebuild from texture_work\front_uv.blend (from C:\Users\user\AvatarProject)
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python head_pose_fix.py -- 12 -0.10 1.60 C:\Users\user\AvatarProject\texture_work\fix12
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python posture_fix.py -- C:\Users\user\AvatarProject\texture_work\fix12_uv.blend C:\Users\user\AvatarProject\texture_work\fixbody
$env:DATA_NPZ='fixbody_data.npz'; $env:HEAD_ALIGN='head_align_fixbody.json'
$env:ATLAS='4096'; $env:OUT_NAME='front_diffuse_v4d.png'; $env:PREF_PROFILE='24'
$env:BLEND_BAND='0.001'; $env:Z_HEAD_MIN='1.50'; $env:USE_THREEQ='0'
$env:HEAD_YMIN='-0.30'; $env:HEAD_YMAX='0.28'
$env:NECK_ZMIN='1.40'; $env:NECK_XMAX='0.16'; $env:NECK_ZMAX='1.535'; $env:NECK_XMAX2='0.085'
$env:BODY_PROFILE='1'; $env:BODY_PROF_MIN='55'; $env:TONE_MATCH='1'; $env:TONE_ROW='1'
python multiview_texture2.py
$env:TEX_PATH='C:\Users\user\AvatarProject\texture_work\front_diffuse_v4d.png'
$env:OUT_SUFFIX='_v4d'; $env:PREVIEW_TAG='v4d'; $env:FACE_VIEWS='1'
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup `
  --python texture_step2_assemble.py -- 'C:\Users\user\AvatarProject\texture_work\fixbody'
```

## Installed software / environment

- `ComfyUI_windows_portable\` — ComfyUI portable v0.49.0 (NVIDIA build, PyTorch
  cu130), ~7.9 GB including models; weights: `sam_3d_body_dinov3_bf16.safetensors`
  (2.70 GB), `rt_detr_v4-x-hgnet_fp32.safetensors` (236 MB),
  `moge_2_vitl_normal_fp16.safetensors` (631 MB, unused).
- **KeenTools FaceBuilder 2026.4.0** for Blender 4.4: addon + pykeentools core
  (~111 MB) in `tools\keentools\`, installed into the Blender 4.4 user profile
  (`bl_ext.user_default.keentools`). Licence/trial state on this PC is expired;
  untouched.
- Embedded Python (`ComfyUI_windows_portable\python_embeded\python.exe -s`) has
  numpy/scipy/PIL; system `python` has numpy/cv2/PIL (no scipy). Blender 4.4
  headless is used for all mesh/rig work. No system installs, PATH, registry or
  services; ComfyUI backend listens only on 127.0.0.1:8199 and is stopped.

## Possible next steps

- **Seam polish**: soft tone/feather hand-over at the cheek boundary (front↔profile)
  and under-jaw/nape transitions; possibly use `three_quarter_left.png` for the
  right-cheek zone once a better alignment is found.
- **Fix 3/4 shirt patch**: tighten the body front/profile hand-over.
- **KeenTools FaceBuilder**: only with a paid licence key; otherwise remove addon.
- **Clothing + hair geometry**: sculpt/fit T-shirt, jeans, shoes and hair onto the
  model, transfer weights from the 127-bone rig, re-bake textures.
