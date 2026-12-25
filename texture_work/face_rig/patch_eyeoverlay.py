p=r"C:\Users\user\AvatarProject\v7_face_rig2.py"
s=open(p,encoding="utf-8").read()
# 1. cleanup list: add EyeOverlay
s=s.replace('for mn in ("MouthInterior", "MouthGap", "TeethIvory", "Gums", "Tongue", "LashUpper", "LashLower"):',
            'for mn in ("MouthInterior", "MouthGap", "EyeOverlay", "TeethIvory", "Gums", "Tongue", "LashUpper", "LashLower"):')
# 2. create EyeOverlay right after MouthInterior assignment loop
old='''mi_idx = len(me.materials) - 1
for i in cav:
    me.polygons[i].material_index = mi_idx
'''
new='''mi_idx = len(me.materials) - 1
for i in cav:
    me.polygons[i].material_index = mi_idx
# The lid-to-lid 'eye' triangles must stay see-through while the eye is open (FaceEyes sits 0.12 mm
# behind them); when the lids close they become the eyelid skin surface.  v7 used MouthGap for this
# and the eyes rendered correctly, so keep a dedicated transparent overlay material for them only.
m_eo = bpy.data.materials.new("EyeOverlay"); m_eo.use_nodes = True
_eont = m_eo.node_tree; _etr = _eont.nodes.new("ShaderNodeBsdfTransparent")
_eont.links.new(_etr.outputs[0], _eont.nodes.get("Material Output").inputs["Surface"])
if hasattr(m_eo, "blend_method"): m_eo.blend_method = "CLIP"
if hasattr(m_eo, "shadow_method"): m_eo.shadow_method = "NONE"
m_eo.diffuse_color = (0.0, 0.0, 0.0, 0.0)
me.materials.append(m_eo)
eo_idx = len(me.materials) - 1
'''
assert old in s
s=s.replace(old,new,1)
old2='''for i in _eye:
    me.polygons[i].material_index = mi_idx
print("eye faces:", len(_eye))'''
new2='''for i in _eye:
    me.polygons[i].material_index = eo_idx
print("eye faces:", len(_eye), "-> EyeOverlay slot", eo_idx)'''
assert old2 in s
s=s.replace(old2,new2,1)
open(p,"w",encoding="utf-8").write(s)

# spec tweak: surprise more funnel
p2=r"C:\Users\user\AvatarProject\texture_work\face_rig\make_spec2.py"
t=open(p2,encoding="utf-8").read()
old3='''"eyeWide_L": 0.70, "eyeWide_R": 0.70, "jawOpen": 0.46, "mouthPucker": 0.48,
                         "lipLowerDown": 0.10}),'''
new3='''"eyeWide_L": 0.70, "eyeWide_R": 0.70, "jawOpen": 0.45, "mouthPucker": 0.66,
                         "lipLowerDown": 0.06}),'''
assert old3 in t
t=t.replace(old3,new3,1)
open(p2,"w",encoding="utf-8").write(t)
print("patched")
