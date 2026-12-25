import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\results\front_textured_v7_facerig_v8.blend")
ob=bpy.data.objects["Mesh_0"]; kb=ob.data.shape_keys.key_blocks; n=len(ob.data.vertices)
def co(k):
    a=np.empty(n*3,np.float32); k.data.foreach_get("co",a); return a.reshape(-1,3)*1000.0
B=co(kb["Basis"])
for t in ["2","3","4","5","6","7","8","9","10","11","42","43","50","51","52","53","58","59","60","61","70","71","0","22","28","29","66"]:
    name="target_"+t
    k=kb.get(name)
    if k is None: print(t,"missing"); continue
    D=co(k)-B; m=np.linalg.norm(D,axis=1)>0.05
    if not m.any(): print(t,"no move"); continue
    c=B[m]; d=D[m]
    print("%-4s moved %5d  bbox x[%.1f,%.1f] y[%.1f,%.1f] z[%.1f,%.1f]  mean d=(%.2f,%.2f,%.2f)  max %.2f mm"%(t,m.sum(),c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max(),d[:,0].mean(),d[:,1].mean(),d[:,2].mean(),np.linalg.norm(d,axis=1).max()))

