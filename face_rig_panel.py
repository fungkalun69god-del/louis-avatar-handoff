"""Face Rig UI panel for front_textured_v7_facerig.blend  (Blender 4.1, no dependencies).

HOW TO USE
  * Easiest: open this .blend with "Auto Run Python Scripts" enabled -> the panel appears
    automatically in 3D Viewport > Sidebar (N) > "Face Rig" tab.
  * Or: Text Editor -> choose "face_rig_panel.py" -> Run Script (Alt+P). Re-run any time.
  * Drag a slider = pose the face. Hover a slider and press I = keyframe it at the current
    frame. The "Key all (non-zero)" button keys every active control on the current frame.
  * Without this panel the same controls are reachable in Pose Mode: select one of the
    FACIAL_* bones (column beside the face) -> Sidebar (N) > Item > Custom Properties.
  * Every slider drives a shape key F_* on Mesh_0 (0..1, additive), so you can also mix
    them directly in Object Data Properties > Shape Keys, or add your own drivers.
"""
import bpy

GRID = __GRID__   # [[bone, [[prop, label], ...]], ...] filled in by v7_face_rig.py
ARM_NAME = "track00"
CATEGORY = "Face Rig"


def _arm():
    return bpy.data.objects.get(ARM_NAME)


class FACERIG_OT_key_all(bpy.types.Operator):
    bl_idname = "facerig.key_all"
    bl_label = "Key all (non-zero) controls on this frame"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        arm = _arm()
        if arm is None:
            return {"CANCELLED"}
        fr = context.scene.frame_current
        n = 0
        for bone, items in GRID:
            pb = arm.pose.bones.get(bone)
            if pb is None:
                continue
            for prop, _label in items:
                if abs(pb.get(prop, 0.0)) > 1e-6:
                    pb.keyframe_insert(data_path='["%s"]' % prop, frame=fr)
                    n += 1
        self.report({"INFO"}, "Keyed %d face controls at frame %d" % (n, fr))
        return {"FINISHED"}


class FACERIG_OT_reset(bpy.types.Operator):
    bl_idname = "facerig.reset"
    bl_label = "Reset all face controls to 0"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        arm = _arm()
        if arm is None:
            return {"CANCELLED"}
        for bone, items in GRID:
            pb = arm.pose.bones.get(bone)
            if pb is None:
                continue
            for prop, _label in items:
                pb[prop] = 0.0
        return {"FINISHED"}


class FACERIG_OT_select_bone(bpy.types.Operator):
    bl_idname = "facerig.select_bone"
    bl_label = "Select group bone"
    bl_options = {"REGISTER", "UNDO"}
    bone: bpy.props.StringProperty()

    def execute(self, context):
        arm = _arm()
        if arm is None:
            return {"CANCELLED"}
        for o in context.view_layer.objects:
            o.select_set(False)
        arm.select_set(True)
        context.view_layer.objects.active = arm
        b = arm.data.bones.get(self.bone)
        if b is not None:
            arm.data.bones.active = b
            b.select = True
        return {"FINISHED"}


class FACERIG_PT_panel(bpy.types.Panel):
    bl_label = "Face Rig (v7)"
    bl_idname = "FACERIG_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = CATEGORY

    def draw(self, context):
        layout = self.layout
        arm = _arm()
        if arm is None:
            layout.label(text="Armature '%s' not found" % ARM_NAME, icon="ERROR")
            return
        mode = arm.data.pose_position
        row = layout.row(align=True)
        row.label(text="Motion preview: %s" % mode, icon="ARMATURE_DATA")
        for bone, items in GRID:
            pb = arm.pose.bones.get(bone)
            box = layout.box()
            hdr = box.row(align=True)
            hdr.label(text=bone.replace("FACIAL_", ""))
            op = hdr.operator("facerig.select_bone", text="", icon="BONE_DATA")
            op.bone = bone
            if pb is None:
                box.label(text="bone missing", icon="ERROR")
                continue
            col = box.column(align=True)
            for prop, label in items:
                col.prop(pb, '["%s"]' % prop, text=label, slider=True)
        row = layout.row(align=True)
        row.operator("facerig.key_all", icon="KEY_HLT")
        row.operator("facerig.reset", icon="LOOP_BACK")


CLASSES = (FACERIG_OT_key_all, FACERIG_OT_reset, FACERIG_OT_select_bone, FACERIG_PT_panel)


def register():
    for c in CLASSES:
        try:
            bpy.utils.register_class(c)
        except Exception as e:  # already registered
            print("register", c.__name__, e)


def unregister():
    for c in reversed(CLASSES):
        try:
            bpy.utils.unregister_class(c)
        except Exception:
            pass


if __name__ == "__main__":
    register()
