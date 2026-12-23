import bpy, math, numpy as np
from mathutils import Matrix, Vector
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\texture_work\face_rig\rebuild\test_v4.blend")
arm=bpy.data.objects["track00"]; ob=bpy.data.objects["Mesh_0"]
pb113=arm.pose.bones["bone_113"]; rb113=arm.data.bones["bone_113"]
P=pb113.matrix.copy(); R=rb113.matrix_local.copy()
print("pose113 head", [round(x,4) for x in P.translation], "rest113 head", [round(x,4) for x in R.translation])
D=P@R.inverted(); print("D=pose@rest^-1 translation", [round(x,4) for x in D.translation], "rot quat", [round(x,4) for x in D.to_quaternion()])
# add test bone under bone_113 with head_rest chosen so neutral pose head = (0,0.005,1.615)
piv=Vector((0.0,0.005,1.615)); head_rest=D.inverted()@piv
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode="EDIT")
eb=arm.data.edit_bones.new("TEST_JAW"); eb.head=head_rest; eb.tail=head_rest+Vector((0,-0.03,0)); eb.parent=arm.data.edit_bones["bone_113"]; eb.use_connect=False; eb.use_deform=True
eb.roll=0.0
bpy.ops.object.mode_set(mode="OBJECT")
pb=arm.pose.bones["TEST_JAW"]; print("TEST_JAW neutral pose head", [round(x,4) for x in pb.matrix.translation], "X", [round(x,3) for x in pb.matrix.to_3x3()@Vector((1,0,0))], "Y", [round(x,3) for x in pb.matrix.to_3x3()@Vector((0,1,0))], "Z", [round(x,3) for x in pb.matrix.to_3x3()@Vector((0,0,1))])
# driver: rotation_euler[0] from shape key F_jawOpen value via simple expression
pb.rotation_mode="XYZ"
fc=pb.driver_add("rotation_euler",0); drv=fc.driver; drv.type="SCRIPTED"; drv.expression="v*0.43"
var=drv.variables.new(); var.name="v"; var.type="SINGLE_PROP"; var.targets[0].id_type="KEY"; var.targets[0].id=ob.data.shape_keys; var.targets[0].data_path='key_blocks["F_jawOpen"].value'
bpy.context.view_layer.update()
print("driver valid", drv.is_valid, "simple", drv.is_simple_expression, "expr", drv.expression)
for val in [0.0,0.5,1.0]:
    arm.pose.bones["FACIAL_Jaw"]["open"]=val; arm.update_tag(); bpy.context.view_layer.update()
    print("open=%.2f -> F_jawOpen key=%.3f  TEST_JAW rot=%.4f  pose head %s  tailY %s"%(val, ob.data.shape_keys.key_blocks["F_jawOpen"].value, pb.rotation_euler[0], [round(x,4) for x in pb.matrix.translation], [round(x,3) for x in (pb.matrix.to_3x3()@Vector((0,1,0)))]))
