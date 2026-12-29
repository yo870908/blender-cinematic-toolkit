import bpy
from math import sin, cos, pi

def surface(name,verts,faces):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    mat=bpy.data.materials.new(name)
    mesh.materials.append(mat)
    mat.use_nodes=True
    return obj

def sweep(name):
    path=[(-6,0)]+[(1.6+sin(t*pi/48),1-cos(t*pi/48)) for t in range(25)]+[(2.6,6)]
    obj=surface(name,[(x,y,z) for y,z in path for x in (-7,7)],
                [(i,i+1,i+3,i+2) for i in range(0,len(path)*2-2,2)])
    for f in obj.data.polygons:
        f.use_smooth=True
    return obj

def card(name,black=False):
    obj=surface(name,[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[(0,1,2,3)])
    obj.visible_camera=obj.visible_shadow=obj.visible_diffuse=False
    obj.visible_transmission=obj.visible_volume_scatter=False
    obj.display_type='WIRE'
    tree=obj.active_material.node_tree
    tree.nodes.clear()
    def node(kind,x,y=0):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    link=tree.links.new
    emit=node('Emission',520)
    emit.name='Energy'
    link(emit.outputs[0],node('OutputMaterial',740).inputs[0])
    if black:
        emit.inputs[0].default_value=(0,0,0,1)
        return obj
    sep=node('SeparateXYZ',-550)
    link(node('TexCoord',-750).outputs['Generated'],sep.inputs[0])
    mix=node('Math',50)
    mix.operation='MULTIPLY'
    for i,k in enumerate('XY'):
        ramp=node('ValToRGB',-320,-320*i)
        ramp.name=k
        r=ramp.color_ramp
        r.interpolation='EASE'
        r.elements[1].color=(0,0,0,1)
        for pos in (.25,.75):
            r.elements.new(pos).color=(1,1,1,1)
        link(sep.outputs[k],ramp.inputs[0])
        link(ramp.outputs[0],mix.inputs[i])
    temp=node('Blackbody',0,-300)
    temp.name='Kelvin'
    link(temp.outputs[0],emit.inputs[0])
    output=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    output.location=(1050,0)
    blend=node('MixShader',800)
    link(mix.outputs[0],blend.inputs[0])
    link(node('BsdfTransparent',500,-320).outputs[0],blend.inputs[1])
    link(emit.outputs[0],blend.inputs[2])
    link(blend.outputs[0],output.inputs[0])
    return obj

def shade(obj,p,energy,temp):
    nodes=obj.active_material.node_tree.nodes
    nodes['Energy'].inputs[1].default_value=energy
    nodes['Kelvin'].inputs[0].default_value=temp
    for k in 'XY':
        e=nodes[k].color_ramp.elements
        e[1].position=p.feather
        e[2].position=1-p.feather
        e[1].color=(1,1,1,1)
        v=p.fade if k=='X' else .92
        e[2].color=(v,v,v,1)
