import bpy, os, sys, math
from mathutils import Vector
SRC=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend"; OUT=r"C:\Users\user\AvatarProject\texture_work\face_rig\probe_v11b"; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene; arm=bpy.data.objects["track00"]; ob=bpy.data.objects["Mesh_0"]
for o in bpy.data.objects:
    if o.name in ("Mesh_0","Hair","HairCap"): o.hide_render=True
cd=bpy.data.cameras.new("PCam"); cam=bpy.data.objects.new("PCam",cd); sc.collection.objects.link(cam); sc.camera=cam
cd.sensor_width=36; cd.sensor_fit="HORIZONTAL"; sc.eevee.taa_render_samples=24
def aim(pos,tgt):
    cam.location=pos; cam.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
def clear():
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in list(pb.keys()):
                if not k.startswith("_") and isinstance(pb[k],(int,float)): pb[k]=0.0
    arm.update_tag(); bpy.context.view_layer.update()
def apply(sets):
    clear()
    for b,p,v in sets: arm.pose.bones[b][p]=float(v)
    arm.update_tag(); bpy.context.view_layer.update()
M,B,E,L,J,P="FACIAL_Mouth","FACIAL_Brows","FACIAL_Eyes","FACIAL_Lips","FACIAL_Jaw","FACIAL_Presets"
shots=[("neutral",[]),("open30",[(J,"open",0.30)]),("laugh",[(P,"laugh",1.0)]),("surprise",[(P,"surprise",1.0)]),("smileopen",[(M,"smile",0.75),(J,"open",0.45),(E,"squint.L",0.35),(E,"squint.R",0.35)])]
for name,sets in shots:
    apply(sets)
    for view,pos,tgt,lens in (("front",(0.0,-0.30,1.567),(0.0,-0.050,1.567),150),("side",(0.30,-0.05,1.567),(0.0,-0.05,1.567),150),("3q",(0.16,-0.25,1.567),(0.0,-0.05,1.567),150)):
        cd.lens=lens; aim(pos,tgt); sc.render.resolution_x=640; sc.render.resolution_y=480
        sc.render.filepath=os.path.join(OUT,f"t_{name}_{view}.png"); bpy.ops.render.render(write_still=True)
    print("SHOT",name,flush=True)
print("DONE")




