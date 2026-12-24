import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v5rig.blend")
arm=bpy.data.objects["track00"]; ob=bpy.data.objects["Mesh_0"]
def setp(items):
    for pb in arm.pose.bones:
        if pb.name.startswith("FACIAL_"):
            for k in list(pb.keys()):
                if not k.startswith("_") and isinstance(pb[k],(int,float)): pb[k]=0.0
    for b,p,v in items: arm.pose.bones[b][p]=float(v)
    arm.update_tag(); bpy.context.view_layer.update()
def evalm():
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh(); co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); e.to_mesh_clear(); return co.reshape(-1,3)*1000.0, dg
me=ob.data
pock=[p.index for p in me.polygons if p.material_index==1]
pidx=sorted({v for i in pock for v in me.polygons[i].vertices})
for tag,items in (("REST",[]),("SMILE0.75",[("FACIAL_Mouth","smile",0.75)]),("LAUGH",[("FACIAL_Presets","laugh",1.0)]),("SURPRISE",[("FACIAL_Presets","surprise",1.0)]),("OPEN75",[("FACIAL_Jaw","open",0.75)])):
    setp(items); V,_=evalm(); P=V[pidx]
    # pocket rim x at each side, and z,y extents
    print("==",tag,"POCKET x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]"%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max()))
    # skin silhouette: mouth opening: for columns x in bins, skin verts with y<-40 that are inside |x|<35: find min z of upper lip lower margin? Instead: pocket rim = boundary edges of pocket faces
    fset=set(pock); from collections import defaultdict
    ecount=defaultdict(int)
    for fi in pock:
        vs=list(me.polygons[fi].vertices)
        for a,b in zip(vs,vs[1:]+vs[:1]):
            ecount[tuple(sorted((a,b)))]+=1
    rim=sorted({v for e,c in ecount.items() if c==1 for v in e}); R=V[rim]
    print("   RIM n=%d x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]"%(len(rim),R[:,0].min(),R[:,0].max(),R[:,1].min(),R[:,1].max(),R[:,2].min(),R[:,2].max()))
    # rightmost rim x vs y,z (corner)
    i=np.argmax(R[:,0]); print("   corner(+x) at (x %.1f, y %.1f, z %.1f); min x corner (x %.1f, y %.1f, z %.1f)"%(R[i,0],R[i,1],R[i,2],R[np.argmin(R[:,0]),0],R[np.argmin(R[:,0]),1],R[np.argmin(R[:,0]),2]))
    # upper lip bottom (min z) at centre |x-3|<8 among skin verts with y<-45 & z>1565
    s=V[(np.abs(V[:,0]-3)<6)&(V[:,1]<-45)&(V[:,2]>1560)&(V[:,2]<1600)]
    print("   centre strip skin z[%.1f,%.1f] y[%.1f,%.1f]"%(s[:,2].min(),s[:,2].max(),s[:,1].min(),s[:,1].max()))
    # front-most y per x bin for x 20..36 (cheek/lip surface)
    o=[]
    for x0 in range(18,37,3):
        q=V[(V[:,0]>=x0)&(V[:,0]<x0+3)&(V[:,2]>1565)&(V[:,2]<1585)]
        o.append("%d:[y %.1f..%.1f n%d]"%(x0, q[:,1].min() if len(q) else 0, q[:,1].max() if len(q) else 0, len(q)))
    print("   band z1565-1585:"," ".join(o))
