# Louis Avatar - Stage 2e handoff (graded TARGET look + expression spec v2 + inner mouth + jaw/tongue rig)

Handoff repo for continuing the work with another AI. **Stage 2e is built and verified on the
original machine, and is waiting for the user's confirmation before Stage 3.** The Stage 2e
deliverable is `results/front_textured_v7_facefix.blend` (60.6 MB, Blender 4.1 compressed).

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

## Current state (Stage 2e, verified)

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
v7_face_rig2.py                        Stage 2e rig + inner-mouth builder (teeth arch params ~245-275,
                                       materials ~445, jaw driver ~594) - verified
face_rig_panel.py                      UI panel source embedded by the builder
v7_face_render.py                      expression/look renderer + driver + panel test
v7_face_verify.py                      structural comparison vs Stage 2d base / look-dev source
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
results/front_textured_v7_facefix.blend    STAGE 2e DELIVERABLE (136 bones, 115 keys, 42/42 drivers)
results/front_textured_v7_rebuild.blend    Stage 2d base/history (W3 + old 34-key rig; DO NOT EDIT)
```

## Working blend facts (`front_textured_v7_facefix.blend`)

- Objects: `track00` (armature, 136 bones = 130 deform + 6 non-deform `FACIAL_Presets/Brows/Eyes/
  Mouth/Lips/Jaw`), `Mesh_0` (18,439 verts / 36,874 polys, Armature modifier, materials
  `AvatarDiffuse` + `MouthInterior`), `FaceTeethUpper`, `FaceTeethLower`, `FaceTongue` (bone-parented
  or skinned helper objects), `Hair` (1,371,384 verts, `HairStrands`), `HairCap` (5,565 verts,
  `HairCapAtlas`), `Plane`/`Floor`, camera `Cam`, lights `Key` 75 W / `Fill` 32 W / `Rim` 45 W.
  EEVEE (`BLENDER_EEVEE`), view AgX, look `AgX - Medium High Contrast`, exposure 0.
- `Mesh_0` shape keys: `Basis` + `target_0..71` (raw morphs) + 42 `F_*` (spec v2).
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
