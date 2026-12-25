p=r"C:\Users\user\AvatarProject\texture_work\face_rig\add_hair_v8.py"
s=open(p,encoding="utf-8").read()
old='''for o in bpy.data.objects:
    if o.name in ("Hair","HairCap"):
        o.hide_render = True; o.hide_viewport = True'''
new='''for o in bpy.data.objects:
    if o.name in ("Hair","HairCap"):
        o.hide_render = True; o.hide_viewport = True
# The friend's dark 'Scalp | undercut' cap pokes through the compressed back/nape; our own painted dark
# undercut scalp (part of AvatarDiffuse) already gives the two-block look, so keep the cap in the file but hidden.
cap = bpy.data.objects.get("Scalp | undercut")
if cap is not None:
    cap.hide_render = True; cap.hide_viewport = True'''
assert old in s
s=s.replace(old,new,1)
open(p,"w",encoding="utf-8").write(s)
print("ok")
