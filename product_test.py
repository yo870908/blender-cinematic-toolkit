import bpy,sys,os
from mathutils import Vector
sys.path.insert(0,os.path.dirname(__file__))
import blender_cinematic_toolkit as b
b.register()
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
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
o.hide_render=True
c.location=(3,-6,3.3)
c.rotation_euler=(-c.location).to_track_quat('-Z','Y').to_euler()
c.data.lens=72
s.render.resolution_x=600
s.render.resolution_y=440
s.cycles.samples=24
dark=m.copy()
dark.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.036,.044,.06,1)
def part(loc,dims,r,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    a=bpy.context.object
    a.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    a.data.materials.append(mat)
    mod=a.modifiers.new('Radius','BEVEL')
    mod.width=r
    mod.segments=8
    mod.harden_normals=True
    a.modifiers.new('Normals','WEIGHTED_NORMAL')
    return a
part((0,0,0),(2.6,1.64,.76),.18,m)
part((0,0,.36),(2.38,1.43,.09),.04,dark)
part((0,0,.49),(2.54,1.58,.2),.09,m)
for i in range(9):
    part((-.94+i*.135,-.817,.015),(.065,.025,.31),.012,dark)
for r,z,h,mat in [(.53,.59,.08,dark),(.47,.69,.17,m),(.4,.779,.02,dark),(.35,.795,.02,m)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=(.54,0,z))
    a=bpy.context.object
    a.data.materials.append(mat)
    mod=a.modifiers.new('Bevel','BEVEL')
    mod.width=.009
    mod.segments=4
    mod.harden_normals=True
    a.modifiers.new('Normals','WEIGHTED_NORMAL')
for a in s.objects:
    if a.type=='MESH' and not a.hide_render:
        a.select_set(True)
op(mode='BUILD')
for i,k in enumerate(['Metallic V2','Technology','Dark Cinematic']):
    p.look=k
    p.backdrop=True
    s.render.filepath='/tmp/device%d.png'%i
    bpy.ops.render.render(write_still=True)
