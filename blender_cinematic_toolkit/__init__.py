# SPDX-License-Identifier: GPL-3.0-only
bl_info = {'name': 'BCT – Product Lighting Studio', 'author': 'PETO', 'version': (0, 3, 0), 'blender': (4, 3, 0), 'category': 'Lighting', 'location': '3D View > Sidebar > Cinematic'}

import bpy
from bpy.props import FloatProperty,FloatVectorProperty,EnumProperty,BoolProperty,PointerProperty
from .product_lighting import update, bounds, build, remove
from .presets import LOOKS, ROLES

def slider(name,minimum=0):
    return FloatProperty(name=name,default=1,min=minimum,max=10,soft_max=3,update=update)

import json
from math import radians
from bpy.props import StringProperty

def reset(p):
    p.busy=True
    try:
        for k in fields():
            if k!='look':
                p.property_unset(k)
        if p.look=='Metallic V2':
            p.power=.8
            p.angle=radians(25)
            p.key,p.strip,p.rim,p.fill=.65,.85,.7,.15
            p.key_size,p.strip_size,p.rim_size,p.fill_size=1.8,1.2,1.5,2.5
            p.flag=True
            p.glow=.65
            p.card_width=1.25
    finally:
        p.busy=False
    update(p,None)

def switch(p,context):
    if not p.busy:
        reset(p)

def angle():
    return FloatProperty(subtype='ANGLE',soft_min=-3.142,soft_max=3.142,update=update)

class BCT_Settings(bpy.types.PropertyGroup):
    rig: PointerProperty(type=bpy.types.Collection)
    center: FloatVectorProperty(size=3)
    radius: FloatProperty(default=1)
    bottom: FloatProperty()
    busy: BoolProperty(options={'SKIP_SAVE'})
    lang: EnumProperty(items=[('zh','繁中',''),('en','EN','')])
    title: StringProperty(default='Studio 01')
    library: StringProperty(default='{}')
    look: EnumProperty(items=[(k,k,'') for k in LOOKS],update=switch)
    power: slider('Power')
    angle: angle()
    camera: BoolProperty(update=update)
    gradient: BoolProperty(default=True,update=update)
    flag: BoolProperty(update=update)
    glow: slider('Glow')
    card_width: slider('Width',.05)
    card_length: slider('Length',.05)
    soft: BoolProperty(default=True,update=update)
    width: slider('Width',.05)
    length: slider('Length',.05)
    feather: FloatProperty(default=.36,min=.01,max=.49,update=update)
    fade: FloatProperty(default=.46,min=0,max=1,update=update)
    backdrop: BoolProperty(update=update)
    bg: FloatVectorProperty(subtype='COLOR',default=(.09,.1,.12),min=0,max=1,update=update)

A=BCT_Settings.__annotations__
for k in (*ROLES,'gradient','flag'):
    A[k+'_offset']=FloatVectorProperty(size=3,soft_min=-2,soft_max=2,update=update)
    A[k+'_roll']=angle()
    if k in ROLES:
        A[k]=slider(k)
        A[k+'_size']=slider('Size',.05)
        A[k+'_temp']=FloatProperty(default=6500,min=2000,max=10000,update=update)
sections=(*ROLES,'cards','stage','save')
for k in sections:
    A['show_'+k]=BoolProperty()

def fields():
    return list(A)[list(A).index('look'):-len(sections)]

class BCT_OT_action(bpy.types.Operator):
    bl_idname='bct03.action'
    bl_label='BCT Studio'
    bl_options={'REGISTER','UNDO'}
    mode: EnumProperty(items=[(k,k,'') for k in ('BUILD','RESET','REMOVE','SAVE','LOAD')])
    slot: StringProperty()

    def execute(self,context):
        p=context.scene.bct03
        if self.mode=='REMOVE':
            remove(context.scene)
        elif self.mode=='RESET':
            reset(p)
        elif self.mode in ('SAVE','LOAD'):
            lib=json.loads(p.library)
            if self.mode=='SAVE':
                name=p.title.strip()
                if not name:
                    return {'CANCELLED'}
                lib[name]={k:list(v) if hasattr(v,'__len__') and not isinstance(v,str) else v
                           for k in fields() for v in [getattr(p,k)]}
                p.library=json.dumps(lib)
            else:
                p.busy=True
                try:
                    for k,v in lib[self.slot].items():
                        if k in fields():
                            setattr(p,k,v)
                    p.title=self.slot
                finally:
                    p.busy=False
                update(p,context)
        else:
            box=bounds(context)
            if not box:
                self.report({'WARNING'},'Select product mesh · 請選取產品網格')
                return {'CANCELLED'}
            build(context,box)
        return {'FINISHED'}

class BCT_PT_studio(bpy.types.Panel):
    bl_label='BCT Studio  0.3'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Cinematic'

    def draw(self,context):
        ui=self.layout
        p=context.scene.bct03
        def t(zh,en):
            return zh if p.lang=='zh' else en
        def prop(box,k,z,e):
            box.prop(p,k,text=t(z,e))
        def button(box,m,z,e):
            box.operator('bct03.action',text=t(z,e)).mode=m
        ui.row().prop(p,'lang',expand=True)
        prop(ui,'look','風格','Look')
        button(ui,'BUILD','建立 / 重新定位','Build / Refit')
        if not p.rig:
            return
        prop(ui,'power','總亮度','Power')
        prop(ui,'angle','環繞','Orbit')
        prop(ui,'camera','依相機方向','Camera axes')
        for k,z,e in zip(sections,['主光','條光','輪廓光','補光','反射設計','無縫背景','個人預設'],
                         ['Key','Strip','Rim','Fill','Reflections','Backdrop','Presets']):
            box=ui.box()
            opened=getattr(p,'show_'+k)
            box.prop(p,'show_'+k,text=t(z,e),emboss=False,icon='TRIA_DOWN' if opened else 'TRIA_RIGHT')
            if not opened:
                continue
            if k in ROLES:
                prop(box,k,'功率','Power')
                prop(box,k+'_size','尺寸','Size')
                prop(box,k+'_temp','色溫 K','Kelvin')
                prop(box,k+'_offset','位移','Offset')
                prop(box,k+'_roll','自轉','Roll')
            elif k=='cards':
                if context.scene.render.engine!='CYCLES':
                    box.label(text='Cycles only')
                    continue
                for f,a,b in [('soft','柔光箱','Softboxes'),('width','反射寬','Width'),('length','反射長','Length'),
                              ('feather','邊緣柔化','Feather'),('fade','右側亮度','Right gain'),
                              ('glow','漸層亮度','Glow'),('card_width','板寬','Card width'),('card_length','板長','Card length')]:
                    prop(box,f,a,b)
                for f,a,b in [('gradient','漸層板','Gradient'),('flag','黑旗','Flag')]:
                    prop(box,f,a,b)
                    if getattr(p,f):
                        prop(box,f+'_offset','位移','Offset')
                        prop(box,f+'_roll','自轉','Roll')
            elif k=='stage':
                prop(box,'backdrop','啟用','Enable')
                prop(box,'bg','顏色','Color')
            else:
                prop(box,'title','名稱','Name')
                button(box,'SAVE','儲存 / 覆寫','Save / Overwrite')
                for name in json.loads(p.library):
                    op=box.operator('bct03.action',text=name,icon='IMPORT')
                    op.mode='LOAD'
                    op.slot=name
        row=ui.row()
        button(row,'RESET','重設','Reset')
        button(row,'REMOVE','移除','Remove')

classes=(BCT_Settings,BCT_OT_action,BCT_PT_studio)
def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.bct03=PointerProperty(type=BCT_Settings)

def unregister():
    del bpy.types.Scene.bct03
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
