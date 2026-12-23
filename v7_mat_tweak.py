"""Stage 2e material / look-dev tweak on a COPY of a blend (AvatarDiffuse only; other materials untouched).

  * less waxy skin: Roughness 0.46 + subtle noise variation (0.40..0.52),
  * small-radius Subsurface (weight 0.20, radius (1.0, 0.32, 0.18), scale 0.0035 m),
  * Specular IOR Level 0.32, IOR 1.45,
  * subtle pore micro-bump: two Noise Textures (pores ~0.7 mm, fine grain) -> Bump (strength 0.12, distance 0.0005) -> Normal,
  * scene view look 'AgX - Medium High Contrast' (optional, empty arg = keep).

Run: blender41 -b --factory-startup --python v7_mat_tweak.py -- <src.blend> <out.blend> [rough=0.46] [sss=0.20] [spec=0.32] [bump=0.12] [look='AgX - Medium High Contrast']
"""
import bpy, os, sys

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
ROUGH = float(argv[2]) if len(argv) > 2 else 0.46
SSS = float(argv[3]) if len(argv) > 3 else 0.20
SPEC = float(argv[4]) if len(argv) > 4 else 0.32
BUMP = float(argv[5]) if len(argv) > 5 else 0.12
LOOK = argv[6] if len(argv) > 6 else "AgX - Medium High Contrast"

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
mat = bpy.data.materials["AvatarDiffuse"]; nt = mat.node_tree
bs = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]

# remove any previous stage-2e helper nodes (idempotent re-run)
for n in list(nt.nodes):
    if n.name.startswith("SK_"):
        nt.nodes.remove(n)

def setin(name, val):
    if name in bs.inputs:
        bs.inputs[name].default_value = val
    else:
        print("  WARN missing input", name)

setin("Roughness", ROUGH)
setin("Specular IOR Level", SPEC)
setin("IOR", 1.45)
setin("Metallic", 0.0)
setin("Coat Weight", 0.0)
setin("Sheen Weight", 0.0)
setin("Subsurface Weight", SSS)
setin("Subsurface Radius", (1.0, 0.32, 0.18))
setin("Subsurface Scale", 0.0035)

# ---- texture coordinate (object space) + noises
tc = nt.nodes.new("ShaderNodeTexCoord"); tc.name = "SK_coords"; tc.location = (-900, -260)
# fine pores
n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.name = "SK_noise_pores"; n1.location = (-680, -180)
n1.noise_dimensions = "3D"; n1.inputs["Scale"].default_value = 1500.0; n1.inputs["Detail"].default_value = 2.0
n1.inputs["Roughness"].default_value = 0.55; n1.inputs["Distortion"].default_value = 0.0
# slightly larger skin grain / micro-relief
n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.name = "SK_noise_grain"; n2.location = (-680, -420)
n2.noise_dimensions = "3D"; n2.inputs["Scale"].default_value = 420.0; n2.inputs["Detail"].default_value = 3.0
n2.inputs["Roughness"].default_value = 0.5; n2.inputs["Distortion"].default_value = 0.15
nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
# combine noise heights (pores 0.55, grain 0.45)
mixh = nt.nodes.new("ShaderNodeMixRGB"); mixh.name = "SK_bump_mix"; mixh.location = (-420, -260)
mixh.blend_type = "MIX"; mixh.inputs["Fac"].default_value = 0.45
nt.links.new(n1.outputs["Fac"], mixh.inputs["Color1"])
nt.links.new(n2.outputs["Fac"], mixh.inputs["Color2"])
bmp = nt.nodes.new("ShaderNodeBump"); bmp.name = "SK_bump"; bmp.location = (-220, -260)
bmp.inputs["Strength"].default_value = BUMP; bmp.inputs["Distance"].default_value = 0.0005
nt.links.new(mixh.outputs["Color"], bmp.inputs["Height"])
nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])

# subtle roughness variation from the grain noise (ROUGH +- 0.06)
mr = nt.nodes.new("ShaderNodeMapRange"); mr.name = "SK_rough_range"; mr.location = (-420, -520)
mr.inputs["From Min"].default_value = 0.30; mr.inputs["From Max"].default_value = 0.70
mr.inputs["To Min"].default_value = max(0.05, ROUGH - 0.06); mr.inputs["To Max"].default_value = min(0.95, ROUGH + 0.06)
nt.links.new(n2.outputs["Fac"], mr.inputs["Value"])
# roughness driven by noise range
for l in list(bs.inputs["Roughness"].links):
    nt.links.remove(l)
nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

# viewport display colour
mat.diffuse_color = (0.72, 0.52, 0.42, 1.0)
mat.roughness = ROUGH

# ---- scene look
if LOOK:
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = LOOK
        print("view look set:", sc.view_settings.view_transform, "|", sc.view_settings.look)
    except Exception as e:
        print("look failed:", e)

print("MAT TWEAK: rough %.2f (noise +-0.06) sss %.2f radius (1.0,0.32,0.18) scale 0.0035 spec %.2f bump %.2f" % (ROUGH, SSS, SPEC, BUMP))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, os.path.getsize(OUT))
