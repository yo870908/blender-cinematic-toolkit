import bpy,sys,os
from mathutils import Vector
sys.path.insert(0,os.path.dirname(__file__))
import blender_cinematic_toolkit as b
b.register()
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=24
s.cycles.use_denoising=False
s.render.resolution_x=420
s.render.resolution_y=340
s.render.resolution_percentage=100
bpy.ops.object.select_all(action='DESELECT')
s.objects['Cube'].hide_render=True
s.objects['Light'].hide_render=True
c=s.camera
c.location=(0,-5,.3)
c.rotation_euler=(-c.location).to_track_quat('-Z','Y').to_euler()
c.data.lens=62
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64)
o=bpy.context.object
bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('Silver')
m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF')
bs.inputs['Metallic'].default_value=1
bs.inputs['Roughness'].default_value=.21
o.data.materials.append(m)
p=s.bct03
op=bpy.ops.bct03.action
for _ in range(2):
    assert op(mode='BUILD')=={'FINISHED'}
assert len(p.rig.objects)==11
l=next(x for x in p.rig.objects if x.get('bct03')=='key')
a=l.location.copy()
p.angle=1
assert (a-l.location).length>1
p.power=.5
print(p.radius,l.data.energy); assert abs(l.data.energy-170)<.1
p.camera=True
p.flag=True
op(mode='RESET')
assert p.power==1 and not p.flag
p.look="Metallic V2"
op(mode="SAVE")
p.look="Luxury"
op(mode="LOAD",slot=p.title)
assert p.flag and abs(p.key-.65)<.001
p.look="Commercial"
for i,k in enumerate(b.LOOKS):
    p.look=k
    if '--preview' in sys.argv:
        s.render.filepath='/tmp/new%d.png'%i
        bpy.ops.render.render(write_still=True)
op(mode='REMOVE')
assert not p.rig and 'Light' in s.objects and not any(x.get('bct03') for x in s.objects)
b.unregister()
print('PASS')
