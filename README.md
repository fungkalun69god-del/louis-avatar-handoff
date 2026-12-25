# Louis Avatar - Stage 2e v2 handoff (`facerig_v8`: Gemini/Nano-Banana guided expressions, lash ribbons, rebuilt mouth)

Handoff repo for continuing the work with another AI. **Stage 2e v2 is built and verified on the
original machine, and is waiting for the user's confirmation before Stage 3.** The current
deliverable is `results/front_textured_v7_facerig_v8.blend` (67.8 MB, Blender 4.1 compressed).
Stage 2e v1 (`results/front_textured_v7_facefix.blend`) and Claude's v7 baseline
(`results/front_textured_v7_facerig_v7.blend`) stay as history and are never overwritten.

Project: extremely accurate, textured, rigged 3D human of Taiwanese YouTuber 放火 Louis
(@louislyc0602), built locally on Windows (Blender 4.1 headless + system Python with numpy/cv2/PIL).
Identity source = five AI-generated TARGET turnaround views of the character
(`texture_work/face_rig/nano/turn2/`). After Stage 2e comes Stage 3: body IK / box-control rig +
Cascadeur motion.

## Hard constraints (do not break)

- Local execution only; keep the accepted files untouched: `results/front_textured_v7_hair.blend`
  (Stage 1 hair, not in this repo), `results/front_textured_v7_rebuild.blend` (Stage 2d base, in this
  repo), `results/front_textured_v7_facerig_texfix.blend`, `results/previous_v4/front_textured.blend`.
- **KeenTools FaceBuilder** trial is expired on the original machine - cannot be used or bypassed; do
  not tamper with its licensing. Everything is built with plain Blender Python.
- Never overwrite the Stage 2d base/history; Stage 2e work is in a new file
  (`results/front_textured_v7_facefix.blend`).
- Character's left = +x = viewer's right on a front view. Bones/props use `.L` = character left (+x),
  `.R` = character right (-x). Recipes in `make_spec2.py` are written viewer-side and mapped accordingly.
- No secrets in the repo (tokens, API keys). Blends are the only large binaries; no temp renders.

## Current state (Stage 2e v2 / `facerig_v8`, verified 2026-12-25)

**Deliverable:** `results/front_textured_v7_facerig_v8.blend` (67.8 MB). Built from the same base as
Claude's v7 baseline (`texture_work/face_rig/rebuild/test_v4.blend`) by the patched
`v7_face_rig2.py` (Claude's `facerig_v7_scripts.zip`; pre-patch originals in
`texture_work/face_rig/backup_claude_v7_orig/`).

**User feedback that drove v8:** v7 was rejected on expression details only - teeth looked rotten,
smile/smirk/wink+smirk read as "vampire", laugh/smirk muscles weird, surprise eyes stretched; the
model itself was fine. Later: "smile is creepy" -> keep asking Gemini + Nano Banana; friend's hair
was rejected ("airplane head") -> **old procedural hair kept** (`Hair` / `HairCap` untouched).

**Consultation trail (all saved in the project under `texture_work/face_rig/`):**
- `gemini_v7_advice.txt` - Gemini critique of Claude v7 (mouth interior/teeth, lash line, eyelid/expression rebalance).
- `gemini_v8_advice.txt`, `gemini_v8_advice_round3.txt` - Gemini art-direction (weights expressed on
  Faceit-style muscles): smile = smile.L/R .62/.65 -> .78/.82 + cheekSquint .55 -> .85 + eyeSquint
  .45 + dimple .35 -> .60 + lipPress .22 -> .14 + noseSneer .10, plus geometric correctives
  (corners +1.5 mm up, nasolabial fold +1.2 mm in, cheek apple +1.0 mm out); laugh/surprise/wink
  fixes; hair advice for the old procedural hair (crown +2 cm, fringe 7.5-9.0 cm staggered tips,
  gradient #2E1E2B -> #6E4B68 -> #9A7491).
- `expr_v8/nano_smile_target.png` - Nano Banana 3 (inside the Gemini web app) edit of our v8
  `10_smile` render into the warm closed-lip smile target; `expr_v8/consult_v9_smile.jpg` =
  TARGET | Nano Banana edit | ours. (The OpenCode `generate_image` provider is out of free quota;
  Nano Banana was used through the Gemini app tab instead. Gemini's own chat has image generation.)

**What changed vs Claude v7 / v8 first pass:**
1. **Mouth interior:** `MouthGap` transparent curtain removed. The 68 pure lip-pocket "gap" verts are
   shifted +45 mm in Y in every shape key; the 188 cavity faces use opaque dark `MouthInterior` (slot 1).
   Eye `_eye` faces (46) were switched to a dedicated transparent `EyeOverlay` material (slot 2, CLIP,
   shadow NONE) - assigning `MouthInterior` to them rendered the eyes as black holes. Slots:
   `['AvatarDiffuse', 'MouthInterior', 'EyeOverlay']` -> 36,640 / 188 / 46 faces.
2. **Teeth / gums / tongue:** narrower parabolic arches (UPPER A=21.5 B=26.0 y0=-46.5 tmax 2.02; LOWER
   A=19.5 B=23.0 y0=-42.0 tmax 2.02), widths x0.87, contact only at incisal edge with narrow cervix
   (`walk_teeth gaps=0.12`, tooth ring `wf=(0.94+0.06*ss(v,0,0.18))*(1-0.13*ss(v,0.30,1))`), scalloped
   gum margins with hidden roots (upper `marg=zc-0.90+0.55*cos(pi*uc)`, top `+(4.7-1.25*at/tmaxg)`;
   lower `marg=zc+0.80-0.50*cos(pi*uc)`, top `-(3.2-0.75*at/tmaxg)`), `ZE_UP +0.8`, `ZE_LO -5.6`,
   enamel `DED3C0` rough .30 sss .08 spec .34, gums `B96C6B` rough .40, tongue `8C4449` z base 1561.6
   (rests on the floor). Tongue object = `FaceTongue` (skinned `FACIAL_TongueA/B`); upper teeth+gums
   `FaceTeethUpper` -> `bone_113`; lower teeth `FaceTeethLower` -> `FACIAL_JawMove`.
3. **`FaceLashes`:** dedicated upper-lid lash ribbon object (2 ribbons x 38 samples; rest points from
   ray-casting non-eye skin at `zrim+0.05` and `zrim+h`, `h=0.35+0.95*sin(pi*u)^0.55+0.12*u`, forward
   gap `_LGAP=0.80` mm; material `LashUpper` #1A1011 rough .50 spec .20). One shape key per `F_*` key
   (49 keys incl. Basis), recomputed per key by BVH ray-cast, drivers copied from Mesh_0, rigidly
   parented to `bone_113`. Lower ribbon disabled (looked bad). 152 verts / 74 faces.
4. **Expression spec v9c** (`texture_work/face_rig/make_spec2.py` + `face_expr_spec2.json`): 46
   controls. Added `F_cheekSquint_L/R` (raw t4/t5) and `F_mouthDimple_L/R` (t2 .55 + t6 .45 + t50/.52 .20).
   Recipes (viewer-side; `.L` = character left = +x):
   - `F_mouthSmile` (slider `smile`) == `F_expr_smile` == SMILE_TARGET: smile.L .78, smile.R .82,
     cheekSquint .85/.85, eyeSquint .45/.45, dimple .60/.60, lipPress .14, snarl .10/.10 (raw:
     t32 .663 t33 .697 t10 .195 t11 .205 t50 .276 t52 .282 t58 .156 t59 .164 t4 .990 t5 .998 t28/.29
     .369 t68/.69 .279 t2/.3 .330 t6/.7 .354 t70/.71 .100 ...).
   - `F_smileFix` (additive sculpted key, SUM driver on `FACIAL_Presets["smile"]` + `FACIAL_Mouth["smile"]`,
     amplitude x1.35): mouth corners +1.5 mm up (+0.5 out), nasolabial fold +1.2 mm in (+0.5 lateral
     swell), cheek apple +1.0 mm out (-0.4 forward). Only the pure smile slider/preset uses it.
   - `31_mix_smile_soft` (renderer): smile.L .78 / smile.R .80, cheek .58/.58, squint .40/.40,
     dimple .30/.30, lipPress .15, jaw .06.
   - `32_mix_wink_smirk` == `WINK_SMIRK`: blink.R .95, cheek.R .92, squint.R .65, browDown.R .22,
     smirk.L 1.00, smile.L .35, cheek.L .52, dimple.L .40, upperLip.L .12.
   - `34_mix_smile_open`: smile.L .92/.95, cheek .72/.72, squint .62/.62, dimple .28/.28,
     upperLip .36/.36, lowerLip.down .18, jaw .36.
   - `F_expr_laugh`: mouthSmile_L/R .90, blink .90/.90, jaw .58, cheek .88/.88, snarl .22, dimple .25/.25,
     browDown .12/.12, upperLip .42/.40, lowerLipDown .18, squint .18/.18, browRaise .12/.12 (+ `F_laughFix`).
   - `F_expr_surprise`: browInnerUp .70, browOuterUp .60/.60, eyeWide .90/.90, jaw .60, mouthPucker .32,
     upperLip .18/.18, lowerLipDown .20.
   - `F_eyeWide_L/R = {t68/t69: 1.15}` (eyelid-only; the old t20/t21 eyeball stretch was removed).
5. **Hair:** the deliverable keeps our **old procedural hair** (`Hair` 1,371,384 verts `HairStrands`,
   `HairCap` 5,565 verts `HairCapAtlas`, identical to the base). The friend's `Louis_VII.blend` grooms
   (4.5 file, appended fine in 4.1) were fitted with `add_hair_v8.py` but rejected by the user; parked
   at `texture_work/face_rig/hair_append_test/PARKED_v8_friendhair.blend` (not in repo). Gemini's
   fix list for the old hair is saved for a future hair pass: shape first (fringe break-up 7.5-9 cm
   staggered tips, crown lift +2 cm), then colour stops #2E1E2B -> #6E4B68 -> #9A7491, softer
   roughness / more specular.

**Verification** (`v7_face_verify.py -- texture_work/face_rig/rebuild/test_v4.blend
results/front_textured_v7_facerig_v8.blend`, log `verify_v8.log`): 136 bones (+ `FACIAL_JawMove`,
`FACIAL_TongueA`, `FACIAL_TongueB`), Mesh_0 18,439 verts / 36,874 polys, material slots `AvatarDiffuse`
36,640 / `MouthInterior` 188 / `EyeOverlay` 46 faces, UVs identical, 121 shape keys = Basis + 72 raw
targets + 48 `F_*` keys, 48/48 drivers valid (SUM + AVERAGE), evaluated neutral diff vs base = 68
verts moved (the +45 mm pocket-vert shift), `FaceLashes` 152 verts / 74 faces / 49 keys / 48 drivers
(48 valid), Hair/HairCap/vertex groups/images identical, auto-exec-disabled functional test 5/5
(`smile` -> 5,018 verts, max 16.6 mm, keys `F_mouthSmile` + `F_smileFix`; `open` 39.7 mm; `raise`
11.0 mm; `snarl` 7.8 mm; blink OK). Render log: `reopen driver test OK`, `panel script executed`,
38 expression close-ups + 4 3/4 + 6 look renders, `RENDER DONE`.

**Rebuild / preview:**
```
blender -b --factory-startup --python v7_face_rig2.py -- texture_work\face_rig\rebuild\test_v4.blend texture_work\face_rig\face_expr_spec2.json results\front_textured_v7_facerig_v8.blend
blender -b --factory-startup --python v7_face_render.py -- <ABS path to v8.blend> <ABS expr dir> <ABS look dir>
```
(render dirs must be absolute - relative paths land in `C:\texture_work\...`). Sheets:
`texture_work/face_rig/expr_v8/sheets/{sheet_1..4,look_sheet,big_*,mouth_zoom_v8}.jpg`,
`expr_v8/consult_v8_faces.jpg`, `expr_v8/consult_v9_smile.jpg`; previews also copied to
`docs/renders/v8/`.

**Not done yet:** hair restyle/colour pass on the old procedural hair; per-key lash wording in
READMEs; true 3D depth (FaceBuilder expired trial - never touch licensing); friend's AI access to
this private repo; Stage 3 body IK.

## Stage 2e v1 (facefix) history (2026-12-24) - superseded by v8 above

### Done and verified (visually + structurally)

1. **Base:** Stage 2d `results/front_textured_v7_rebuild.blend` - W3 geometry + TARGET atlas
   (18,439 verts / 36,874 polys, 133 bones, 72 raw morph targets `target_0..71` + 34 old Stage 2d
   `F_*` keys). Side profile accepted by the user as "perfect".
2. **W4 geometry = lips only** (`v7_resculpt_field4.py`, `W4_mm`, `W(V)`): upper/lower lip forward
   0.75 mm, upper vermilion border +0.30 mm, lower lip bottom -0.35 mm. 326 verts moved, max 0.75 mm.
   Evaluated neutral vs Stage 2d differs only in the mouth region (z 1530-1600 mm).
3. **Graded TARGET atlas v4c** (`texture_work/face_rig/bake_atlas3.py --suffix 3w4gC --grade_r 1.15
   --grade_g 1.10 --grade_b 1.04 --grade_sat 1.07 --grade_off "4,2,-1"`, skin-only: eyes, brows, lips,
   buzz-cut scalp and dark/grey texels are protected in the baker) -> `rebuild/atlas_rebuild3w4gC.png`,
   packed into `test_v5c.blend` by `rebuild_pack2.py`. Earlier candidates `3w4g`, `3w4gA`, `3w4gB` kept.
4. **Skin material / look-dev** (`v7_mat_tweak.py` -> `test_v5c_m.blend`): `AvatarDiffuse` roughness
   0.46, subsurface 0.20 radius (1.0, 0.32, 0.18) scale 0.0035, specular 0.32, IOR 1.45, pore
   micro-bump 0.12; scene look `AgX - Medium High Contrast`. Less waxy than Stage 2d, warmer skin.
   Hair / HairCap materials untouched.
5. **Expression spec v2** (`make_spec2.py` -> `face_expr_spec2.json`): 42 `F_*` keys = 33 controls
   (brow / eye / lip / jaw per side) + 9 composite presets
   (`F_expr_{neutral,smile,smirk,laugh,surprise,pout,angry,sad,disgust}`).
   - `F_eyeBlink_L/R = {t12/t13: 1.10, t28/t29: 0.62}` - closes cleanly, only a lash line remains.
   - `F_eyeSquint_L/R = {t28/t29: 0.82, t68/t69: 0.62}` - lower-lid-only squint, upper lids stay open
     (real-Louis smile squint).
   - `F_eyeWide` unchanged.
   - Laugh recipe: jawOpen 0.50, lipUpperUp_L 0.36, lipUpperUp_R 0.34, lipLowerDown 0.38, snarl 0.12
     (+ smile 0.88, mouthSmile_R 0.08, eyeSquint_L/R 0.80 / 0.78).
   - Clamps: warp 0 (hard 0.35), snarl <= 0.20 (hard 0.50), frownDeep <= 0.35 (hard 0.60), jawOpen
     hard 0.75 (laugh 0.45-0.55, surprise 0.40-0.50).
6. **Inner mouth** (built by `v7_face_rig2.py`):
   - `MouthInterior`: the existing 188 dark lip-pocket polys are assigned material slot 1
     (`MouthInterior`, dark matte) - materials are now `['AvatarDiffuse', 'MouthInterior']`.
   - `FaceTeethUpper`: 5 teeth per side (10) + scalloped upper gum ribbon, rigidly bone-parented to
     `bone_113` (head bone). Arch A = 22.5, B = 25.5 mm, y0 = -54.2, tmax 1.55; widths
     8.6/6.6/7.4/6.9/6.6 mm; heights 10.3/8.9/9.8/8.4/7.6 mm; `GUM_H = 4.0` mm. 2490 verts
     (1280 teeth + 1210 gums).
   - `FaceTeethLower`: 5 teeth per side (10), no gums, parented to helper bone `FACIAL_JawMove`.
     Arch A = 20.5, B = 22.5, y0 = -52.2, tmax 1.50; widths 5.4/5.8/6.6/7.0/6.8; heights
     8.8/9.2/10.0/8.5/7.7 mm. 1280 verts.
   - `FaceTongue`: wide/flat/matte loft (25 x 18), skinned `FACIAL_TongueA -> FACIAL_TongueB`,
     rest z ~1564 mm, stays on the mouth floor in laugh.
   - 3 new deform helper bones under `bone_113`: `FACIAL_JawMove` (TMJ pivot world (0, 0.004, 1.616) m),
     `FACIAL_TongueA`, `FACIAL_TongueB` -> armature 136 bones. Bone collection `Face Controls`.
   - Jaw driver: `FACIAL_JawMove.rotation_euler[0] = -0.43 * F_jawOpen.value` (simple expression,
     works with Python auto-exec disabled). Lower teeth delta at jawOpen 0.30 / 0.50 / 0.75 =
     (0, +5.8, -6.7) / (0, +10.2, -10.7) / (0, +16.1, -15.1) mm; upper teeth 0.00.
   - Tooth arch: `Arch.P(t) = (x0 + A sin t, y0 + B(1 - cos t))`, x0 = 3.0 mm; tooth width along arch
     + overlap `gaps = -0.12` mm; tooth index `i = idx % len(widths)` (0..4 = +x side, 5..9 = -x).
     Upper max buccal x = 28.8 right / -22.8 left, lower 26.4 / -20.4, so the smile-open / laugh /
     surprise lip corners stay clear (no white tooth slivers or gum slivers at the corners).
   - Materials: `TeethIvory` #DFD2BD (rough 0.28, sss 0.10, spec 0.42, IOR 1.62); `Gums` #AD6A64
     (rough 0.30, sss 0.20, spec 0.36); `Tongue` #8E4F52 (rough 0.44, sss 0.18, spec 0.30).
   - Bugs fixed while iterating: `make_tooth` multiplied the half-width by an extra 0.5 (picket-fence
     teeth); `build_teeth` used `% 7` instead of `% len(widths)`; 6 -> 5 teeth per side with a narrower
     arch (A 24.0 -> 22.5 upper, 21.5 -> 20.5 lower) removed corner artifacts.
7. **Deliverable** `results/front_textured_v7_facefix.blend` (60.6 MB, Blender 4.1, compressed):
   packed image `front_diffuse_v7_facefix.png` (4096^2, the graded atlas), `front_diffuse_v4d.png`
   (HairCapAtlas), `hair_ramp.png`; 136 bones, 115 shape keys, 42 / 42 valid SUM drivers.
   Built by `v7_face_rig2.py` from `test_v5c_m.blend` -> `rebuild/test_v5rig.blend`, then
   `finalize_facefix.py` renamed the packed atlas image (`...png.001` -> `front_diffuse_v7_facefix.png`,
   filepath `//front_diffuse_v7_facefix.png`) and saved to `results/`.

### Verification run on the deliverable

- `v7_face_verify.py -- rebuild/test_v5c_m.blend results/front_textured_v7_facefix.blend`:
  136 bones (added `FACIAL_JawMove`, `FACIAL_TongueA`, `FACIAL_TongueB`), Mesh_0 18,439 verts /
  36,874 polys, 115 shape keys = Basis + 72 raw targets byte-identical + 42 `F_*`, UVs identical,
  Hair / HairCap / vertex groups identical, 188 polys on material slot 1, drivers 42 / 42 valid,
  functional control -> key test 5 / 5 with auto-exec disabled, evaluated neutral diff vs
  `test_v5c_m` = 0.0. (`images identical: False` is expected: the packed face atlas was replaced.)
- `v7_face_render.py -- results/front_textured_v7_facefix.blend <expr_dir> <look_dir>`: reopened the
  deliverable, 42 / 42 drivers valid, reopen driver test OK, embedded panel OK, 38 expression
  close-ups + 6 beauty renders saved.
- Probe camera (`render_rig_probe.py`, mouth cam (0, -0.34, 1.565), lens 150, 900^2) and teeth-only
  renders (`render_probe_teethonly.py`) confirmed: neutral closed with no teeth visible; smile /
  smirk use lower-lid squint; laugh shows a natural upper tooth row under the upper lip with the
  tongue low/flat (no lower fangs); jawOpen 0.75 shows upper teeth peeking under the lip and lower
  teeth hidden behind the lower lip; surprise is a clean dark oval with no stray white teeth.
- Preview files: `docs/renders/facefix/` (expression sheets 1-3, 6 look renders, mouth probe sheet
  and probe grids) and in the original project `results/textured_preview/v7_facefix/`.

### Not done yet / remaining limits

- Inner mouth is a stylised approximation: 5 + 5 teeth, upper gum only, tongue does not protrude or
  touch the palate, teeth have no per-tooth depth variation beyond the arch, no saliva / occlusion
  shading. Hidden in neutral; fine for laugh / jaw-open / surprise.
- Face texture softness is unchanged from Stage 2d (TARGET projection atlas); collar / shirt specks
  on the body atlas are unchanged from v4 (body region not re-projected).
- Stage 3 (body IK / box-control rig + reference-video motion in Cascadeur) not started - next step
  after user confirmation of Stage 2e.

## Next steps (Stage 3)

1. Wait for user confirmation of Stage 2e (and any expression / mouth tweaks they ask for - params
   in `make_spec2.py` + `v7_face_rig2.py` lines ~245-275, materials ~445).
2. Stage 3: full-body IK / box-control rig on `track00` (hands, arms, legs, torso), plus reference
   video motion work (Cascadeur). Save Stage 3 as a new file; never overwrite Stage 2e deliverable.

## Repo layout

```
README.md                              this handoff
docs/PROJECT_HISTORY.md                original project README (Stages 1-2e history, environment notes)
docs/chat_record.md                    exported chat record (tokens redacted)
docs/renders/                          Stage 2e v4 renders (neutral, 3q, side, clay, blink, smile, smile+open),
                                       comparison sheet vs v3, mouth zoom, eyelid tests
docs/renders/facefix/                  Stage 2e final previews: expression sheets 1-3, look renders (with hair),
                                       mouth probe sheet + probe grids
v7_face_rig2.py                        Stage 2e v2 rig builder: inner mouth (teeth/gums/tongue), EyeOverlay,
                                       MouthGap removal, _laugh_fix + _smile_fix, FaceLashes (7b), 46 controls
face_rig_panel.py                      UI panel source embedded by the builder
v7_face_render.py                      expression/look renderer (v9c recipes for 31/32/34/WINK) + driver/panel test
v7_face_verify.py                      structural comparison vs base + v8 checks (slots, FaceLashes)
v7_mat_tweak.py                        skin material + view-look tweak
v7_resculpt_field4.py / field3.py      W4 (lips-only) and W3 displacement fields; w4_landmarks.py
texture_work/face_rig/
  make_spec2.py  face_expr_spec2.json  spec v2 generator + output (42 keys, 42 controls, 9 presets, UI caps)
  bake_atlas3.py                       direct per-texel multi-view atlas baker (+ skin grade)
  rebuild_pack2.py  finalize_facefix.py  pack atlas into blend; rename image + save deliverable
  render_rig_probe.py  render_probe_teethonly.py  probe_margin.py  probe_rim.py  probe_proj.py
  probe_gaps.py  probe_blendcmp.py     Stage 2e diagnostics
  rebuild_align.py  dump_uvtris2.py  w4_landmarks.py  rebuild_diag2.py  (Stage 2d pipeline helpers)
  probe_mouthgeo2.py  probe_targets2.py  probe_jawbone.py   (measurement probes used for rig numbers)
  nano/turn2/                          TARGET turnaround: F_front, Q_left, Q_right, P_left, P_right (+sheet)
  nano/expr_ref/                       target expression sheet, real-Louis signature expressions, muscle map
  rebuild/test_v4.blend                W4 geometry + atlas v4 + raw targets + old Stage 2d F_*/FACIAL_* remnants
  rebuild/atlas_rebuild3w4gC.png       graded TARGET atlas packed in the Stage 2e deliverable
  rebuild/owner_rebuild3w4(g).png      view-ownership maps (debug / masks)
  rebuild/bake3w4(g)_meta.json         bake metadata (colour equalization deltas, coverage)
  rebuild/uvtris2_w4.npz               evaluated UV triangles (uv, world pos, normal) for W4  [bake input]
  rebuild/landmarks3d_w4.json, landmarks3d_w3.json, views_fit_w4.json    landmarks + per-view camera fit
results/front_textured_v7_facerig_v8.blend STAGE 2e v2 DELIVERABLE (136 bones, 121 keys, 48/48 drivers,
                                       FaceLashes 49 keys/48 drivers, 3 material slots, old hair kept)
results/front_textured_v7_facerig_v7.blend Claude v7 baseline (untouched)
results/front_textured_v7_facefix.blend    Stage 2e v1 history (136 bones, 115 keys, 42/42 drivers)
results/front_textured_v7_rebuild.blend    Stage 2d base/history (W3 + old 34-key rig; DO NOT EDIT)
docs/renders/v8/                       v8 sheets: sheet_1..4, look_sheet, big_*, mouth_zoom_v8,
                                       consult_v8_faces, consult_v8_hair, consult_v9_smile, nano_smile_target
texture_work/face_rig/                 live v8 sources: make_spec2.py, face_expr_spec2.json, gemini_v7_advice.txt,
                                       gemini_v8_advice*.txt, expr_v8/ (renders), look_v8/ (renders), mk_v8_*.py
```

## Working blend facts (`front_textured_v7_facerig_v8.blend`)

- Objects: `track00` (armature, 136 bones = 130 deform + 6 non-deform `FACIAL_Presets/Brows/Eyes/
  Mouth/Lips/Jaw`), `Mesh_0` (18,439 verts / 36,874 polys, Armature modifier, materials
  `AvatarDiffuse` + `MouthInterior` + `EyeOverlay`), `FaceTeethUpper`, `FaceTeethLower`, `FaceTongue`
  (bone-parented / skinned helper objects), `FaceLashes` (upper lash ribbons, rigid to `bone_113`),
  `Hair` (1,371,384 verts, `HairStrands`), `HairCap` (5,565 verts, `HairCapAtlas`), `Plane`/`Floor`,
  camera `Cam`, lights `Key` 75 W / `Fill` 32 W / `Rim` 45 W. EEVEE (`BLENDER_EEVEE`), view AgX, look
  `AgX - Medium High Contrast`, exposure 0.
- `Mesh_0` shape keys: `Basis` + `target_0..71` (raw morphs) + 48 `F_*` (46 controls/presets +
  `F_laughFix` + `F_smileFix`). `EyeOverlay` must stay transparent (CLIP) on the 46 `_eye` faces.
- **Rest/bind coordinates are NOT world coordinates.** `me.vertices[i].co` and shape-key data are in
  rest space; the armature has a non-identity posture on `bone_113` (head bone; parent `bone_110`).
  Always use depsgraph-evaluated world coords (`ob.evaluated_get(dg).to_mesh()`, metres) for
  placement, projection, baking and teeth. New rigid objects bone-parented to existing bones keep
  world-neutral mesh data by setting `ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = name;
  ob.matrix_world = Identity`. New skinned objects are pre-transformed; helper bones use world-aligned
  neutral frames (`add_world_bone` in `v7_face_rig2.py`).
- Drivers: every `F_*` key is driven by a SUM driver reading `track00.pose.bones["FACIAL_*"]["<prop>"]`.
  The jaw helper uses a SCRIPTED simple-expression driver reading `F_jawOpen.value` directly - it
  works with Python auto-exec disabled (`v7_face_verify.py` checks this). Custom-prop UI metadata
  sets soft/hard limits (`hard` is used as the test value in builder verification, so `open` is
  tested at 0.75).
- `v7_face_rig.py` (Stage 2d builder) refuses to run when `F_*` keys already exist; use
  `v7_face_rig2.py` (cleans/rebuilds teeth, helper bones, F_* keys, drivers, panel). Build command:
  `blender -b --factory-startup --python v7_face_rig2.py -- <src.blend> texture_work/face_rig/face_expr_spec2.json <out.blend>`.
- `AvatarDiffuse`: Principled BSDF, single Image Texture -> Base Color (packed `front_diffuse_v7_facefix.png`),
  roughness 0.46, subsurface 0.20, specular 0.32, IOR 1.45, pore bump 0.12.
- Mouth pocket rim / lip opening reference (evaluated world mm, x0 = 3.0): REST x[-20.1, 26.2]
  z[1574.2, 1576.7]; SMILE0.75 x[-27.1, 32.7] z[1579.2, 1584.0]; LAUGH x[-28.0, 32.7]
  y[-58.8, -35.2] z[1561.5, 1584.0]; SURPRISE x[-18.7, 24.8]; OPEN75 x[-18.1, 24.1] z[1552.4, 1574.1].

## Rig design / real-Louis reference

Raw target semantics (world-mm motion per target at value 1.0, character-left = +x; see
`probe_targets2.py` and `make_spec2.py`): `t0/t1` browDown L/R, `t2/t3` corner forward, `t4/t5`
cheek-squint (cheek + lower lid), `t6/t7` corner inward, `t8` chin/mentalis raise, `t9` upper lip up,
`t10/t11` mild smile, `t12/t13` blink (upper lid down up to ~9 mm), `t14/t15` whole-eye drop,
`t16..19` small lid lateral shifts, `t20/t21` eyeWide, `t22/t23` brow raise inner, `t24` jawOpen,
`t25/26` jaw L/R, `t27` pucker (lips forward), `t28/t29` Duchenne/crescent squint (lower lid/cheek up
~3 mm + upper lid down ~1.2-1.8 mm + brow -1), `t30/t31` frown, `t32/t33` big smile, `t34..39`
asymmetric lip/teeth-show pairs, `t40/t41` snarl, `t42/t43` stretch, `t44..49` lower-lip/corner up,
upper lip down (small), `t50/t52` lower-lip/chin up (smirk lift), `t51/t53` upper lip down, `t54/t55`
lower lip down, `t56/t57` mouth warp (huge asymmetric pull - defect probe only, recipes clamp to 0),
`t58/59` mild cheek raise, `t60/61` strong nose/cheek raise, `t62..65` nostril, `t66/t67` brow outer
up, `t68/t69` upper lid raise, `t70/t71` alar/cheek/upper-lip/corner up (snarl side).

Design rules (from Gemini consultations, see `docs/PROJECT_HISTORY.md` and `nano/expr_ref/louis_*.png`):
- Real-Louis smile signature: elastic **lower-lid-driven** squint + wide horizontal mouth pull
  (AU12+AU20) before corner curl; alert open upper lids in soft smiles; inner-brow dominance (AU1) in
  surprise/pout; asymmetric brows; viewer-left / anatomical-right corner slightly higher on closed
  smirk; broad upper teeth arc on full laugh; controlled oval O jaw drop; slight chin tuck/head tilt
  in smirk.
- Clamps: `warp` 0 (hard 0.35), `snarl` <= 0.20 (hard 0.50), `frownDeep` <= 0.35 (hard 0.60),
  `jawOpen` hard 0.75 (laugh 0.45-0.55, surprise 0.40-0.50), blink must fully close, squint must
  not droop the upper lid.
- Numeric recipes are in `make_spec2.py` (regenerate JSON with system
  `python texture_work\face_rig\make_spec2.py`).

## Environment / pitfalls

- Blender 4.1 at `C:\Program Files\Blender Foundation\Blender 4.1\blender.exe`, run headless:
  `-b --factory-startup --python <script.py> -- <args>`. Benign `TBBmalloc` / non-zero exit noise
  happens even on success; read stdout. Blender's bundled Python has **no cv2** - `bake_atlas3.py`
  must run with system Python 3.11 (numpy, cv2 4.13, PIL; no scipy).
- Scripts contain the original absolute project root `C:\Users\user\AvatarProject` in a few places
  (`bake_atlas3.py` `ROOT`, `rebuild_align.py`, `w4_landmarks.py`, probes). Adjust if the repo is
  cloned elsewhere. Paths of files passed on the command line are relative to the repo root.
- The builder expects raw `target_0..71` keys in its source blend. It can be re-run on
  `results/front_textured_v7_facefix.blend` itself (tested: rebuilt 136 bones / 42/42 drivers /
  identical keys, evaluated neutral diff 0.0000 mm) or on a look-dev blend like `test_v5c_m.blend`.
- Re-baking the atlas from scratch additionally needs the old atlas and G-buffer EXRs from the
  original machine (~200 MB, not in this repo). The baked atlas PNGs are included, so re-baking is
  optional; grading can be done as a post-step on `atlas_rebuild3w4.png`.
- `v7_face_verify.py` prints Stage 2d-era expectations in places; it is a diff tool - read the numbers.
- Windows PowerShell: quote paths with spaces; redirect logs to files (`>` writes UTF-16; read with
  `-Encoding Unicode`); avoid piping Blender stdout into `Select-Object -First N`.
