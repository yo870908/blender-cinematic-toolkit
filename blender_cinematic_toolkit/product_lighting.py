import bpy
from mathutils import Vector, Quaternion
from .presets import LOOKS, ROLES, POSITIONS
from .reflection import card, sweep, shade

def bounds(context):
    deps=context.evaluated_depsgraph_get()
    meshes=[o.evaluated_get(deps) for o in context.selected_objects
            if o.type=='MESH' and not o.get('bct03')]
    pts=[o.matrix_world @ Vector(p) for o in meshes for p in o.bound_box]
    if pts:
        lo,hi=[Vector(map(f,zip(*pts))) for f in (min,max)]
        if max(hi-lo)>1e-6:
            return (hi+lo)/2,max(hi-lo),lo.z

ALL=(*ROLES,*('soft_'+k for k in ROLES),'gradient','flag','backdrop')

def rgb(k):
    from math import log
    t=k/100
    c=(255 if t<=66 else 329.7*(t-60)**-.133,
       99.47*log(t)-161.12 if t<=66 else 288.12*(t-60)**-.0755,
       255 if t>=66 else 138.52*log(t-10)-305.04)
    return tuple(min(1,max(0,v/255))**2.2 for v in c)

def update(p,context):
    scene=p.id_data
    if p.busy or not p.rig or not p.rig.get('bct_collection'):
        return
    q=Quaternion((0,0,1),p.angle)
    if p.camera and scene.camera:
        q=scene.camera.matrix_world.to_quaternion() @ Quaternion((1,0,0),-1.570796327) @ q
    s=p.radius
    center=Vector(p.center)
    key,strip,rim,fill,width,glow=LOOKS[p.look]
    cycles=scene.render.engine=='CYCLES'
    soft=cycles and p.soft
    dims=[(width,1.9,85*key),(.19,1.95,32*strip),(1.65,.24,70*rim),(1.75,1,37*fill)]
    for ob in p.rig.objects:
        tag=ob.get('bct03')
        if tag not in ALL:
            continue
        k=tag.removeprefix('soft_')
        if k=='backdrop':
            ob.hide_render=ob.hide_viewport=not p.backdrop
            ob.location=(center.x,center.y,p.bottom-.001*s)
            ob.rotation_euler.z=q.to_euler().z
            ob.scale=(s,s,s)
            bs=next(n for n in ob.active_material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value=(*p.bg,1)
            continue
        if k in ROLES:
            i=ROLES.index(k)
            v=Vector(POSITIONS[p.look][i])+Vector(getattr(p,k+'_offset'))
            w,h,power=dims[i]
            size=getattr(p,k+'_size')
            w*=size
            h*=size
            power*=p.power*getattr(p,k)
            temp=getattr(p,k+'_temp')
            if tag==k:
                ob.visible_glossy=not soft
                ob.data.energy=power*s*s
                ob.data.color=rgb(temp)
                ob.data.size=w*s
                ob.data.size_y=h*s
            else:
                ob.hide_render=ob.hide_viewport=not soft
                ob.scale=(w*s*p.width,h*s*p.length,s)
                shade(ob,p,power/(w*h*3.14159),temp)
                v*=.992
        else:
            flag=k=='flag'
            v=Vector((.89,-.83,.06) if flag else (-1.15,-.62,-.18))+Vector(getattr(p,k+'_offset'))
            ob.hide_render=ob.hide_viewport=not (cycles and getattr(p,k))
            ob.scale=((.28 if flag else .84)*s*p.card_width,1.65*s*p.card_length,s)
            if not flag:
                shade(ob,p,glow*p.glow*p.power,p.key_temp)
        ob.location=center+(q@v)*s
        ob.rotation_euler=(q@(-v).to_track_quat('-Z','Y')@Quaternion((0,0,1),getattr(p,k+'_roll'))).to_euler()
def build(context,box):
    scene=context.scene
    p=scene.bct03
    if not p.rig or not p.rig.get('bct_collection'):
        col=bpy.data.collections.new('BCT • Product Studio')
        col['bct_collection']=True
        scene.collection.children.link(col)
        p.rig=col
    p.center,p.radius,p.bottom=box
    for role in ALL:
        if any(o.get('bct03')==role for o in p.rig.objects):
            continue
        name='BCT '+role.title()
        if role in ROLES:
            light=bpy.data.lights.new(name,'AREA')
            light.shape='RECTANGLE'
            ob=bpy.data.objects.new(name,light)
        else:
            ob=sweep(name) if role=='backdrop' else card(name,role=='flag')
        ob['bct03']=role
        p.rig.objects.link(ob)
    update(p,context)

def remove(scene):
    p=scene.bct03
    col=p.rig
    if not col or not col.get('bct_collection'):
        return
    for ob in list(col.objects):
        if ob.get('bct03') in ALL:
            col.objects.unlink(ob)
            if not ob.users:
                bpy.data.objects.remove(ob)
    p.rig=None
    if not col.objects and not col.children:
        scene.collection.children.unlink(col) if col.name in scene.collection.children else None
        if not col.users:
            bpy.data.collections.remove(col)
