# SPDX-License-Identifier: GPL-3.0-only
bl_info = {"name":"Blender Cinematic Toolkit", "author":"PETO",
           "version":(0,1,0), "blender":(4,3,0), "category":"Lighting",
           "location":"View3D > Sidebar > Cinematic"}
import bpy
from mathutils import Vector

class BCT_OT_studio(bpy.types.Operator):
    bl_idname = 'bct.studio'
    bl_label = 'Build / Update Studio · 建立或更新燈組'
    bl_options = {'REGISTER','UNDO'}

    def execute(self, context):
        points = [obj.matrix_world @ Vector(p) for obj in context.selected_objects
                  if obj.type == 'MESH' for p in obj.bound_box]
        if not points:
            self.report({'WARNING'}, 'Select a mesh · 請選取模型')
            return {'CANCELLED'}
        lo = Vector(map(min, zip(*points)))
        hi = Vector(map(max, zip(*points)))
        center = (hi+lo)/2
        scale = max(hi-lo)
        if scale < 1e-6:
            return {'CANCELLED'}
        scene = context.scene
        # Fixed world axes, front faces -Y. Preserve illuminance across sizes.
        for role, offset, w, h, power in [
            ('Softbox',(-1.2,-1,1.4),1.25,1.7,100),
            ('Strip',(1.1,-.35,.25),.16,1.6,38),
            ('Rim',(-.3,1,.9),1.4,.22,80)]:
            lamp = next((o for o in scene.objects if o.type=='LIGHT'
                         and o.get('bct_v01')==role and o.data.type=='AREA'), None)
            if lamp is None:
                data = bpy.data.lights.new('BCT '+role,'AREA')
                lamp = bpy.data.objects.new(data.name,data)
                scene.collection.objects.link(lamp)
                lamp['bct_v01'] = role
            lamp.location = center + Vector(offset)*scale
            lamp.rotation_euler = (center-lamp.location).to_track_quat('-Z','Y').to_euler()
            data = lamp.data
            data.shape = 'RECTANGLE'
            data.size, data.size_y = w*scale, h*scale
            data.energy = power*scale**2*scene.bct_strength
        return {'FINISHED'}

class BCT_PT_panel(bpy.types.Panel):
    bl_label = 'Product Studio · 產品布光'
    bl_idname = 'BCT_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Cinematic'

    def draw(self, context):
        self.layout.prop(context.scene,'bct_strength')
        self.layout.operator('bct.studio')

def register():
    bpy.types.Scene.bct_strength = bpy.props.FloatProperty(
        name='Power · 亮度',default=1,min=0,max=20)
    bpy.utils.register_class(BCT_OT_studio)
    bpy.utils.register_class(BCT_PT_panel)

def unregister():
    bpy.utils.unregister_class(BCT_PT_panel)
    bpy.utils.unregister_class(BCT_OT_studio)
    del bpy.types.Scene.bct_strength
