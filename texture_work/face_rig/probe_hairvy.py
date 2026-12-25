import bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\user\AvatarProject\results\front_textured_v7_facerig_v8.blend")
for n in ("Hair","HairCap"):
    o=bpy.data.objects.get(n)
    if not o: print(n,"missing"); continue
    me=o.data
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    print("OBJ",n,o.type,"parent",o.parent.name if o.parent else None,o.parent_type,o.parent_bone,"loc",[round(v,4) for v in o.location],"scale",[round(v,3) for v in o.scale],"hide_render",o.hide_render)
    print("   verts",len(me.vertices),"polys",len(me.polygons),"mats",[m.name for m in me.materials],"mods",[(m.name,m.type,m.show_render) for m in o.modifiers],"vg",[g.name for g in o.vertex_groups][:10],"keys",[k.name for k in me.shape_keys.key_blocks][:8] if me.shape_keys else None)
    print("   bbox",[round(min(v[i] for v in bb),4) for i in range(3)],[round(max(v[i] for v in bb),4) for i in range(3)])
    for m in me.materials:
        if not m: continue
        print("   MAT",m.name, m.use_nodes)
        if m.use_nodes:
            for nd in m.node_tree.nodes:
                print("      NODE",nd.name,nd.bl_idname, getattr(nd,"image",None) and nd.image.name, [(i.name, (tuple(round(x,3) for x in i.default_value) if hasattr(i.default_value,"__len__") and not isinstance(i.default_value,str) else i.default_value)) for i in nd.inputs if hasattr(i,"default_value") and not i.is_linked and i.name in ("Base Color","Color","Roughness","Specular IOR Level","Anisotropic","Anisotropic Rotation","Scale","Detail","Roughness","Randomness","Radius","Coat Weight","Sheen Weight","Emission Strength","Strength","Alpha","Fac","Rotation","Tangent","Coat Tint","Transmission Weight","Subsurface Weight")][:16])
