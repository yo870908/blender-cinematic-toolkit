# blender -b --factory-startup --python-exit-code 1 -P test_studio.py
import sys, os, bpy
sys.path.insert(0,os.path.dirname(__file__))
import cinematic_toolkit as addon
addon.register()
scene=bpy.context.scene
assert bpy.ops.bct.studio()=={'FINISHED'}
scene.bct_strength=.5
bpy.context.object.location.x=3
bpy.context.view_layer.update()
assert bpy.ops.bct.studio()=={'FINISHED'}
assert len([o for o in scene.objects if o.get('bct_v01')])==3
assert scene.objects['BCT Softbox'].data.energy==200
assert abs(scene.objects['BCT Softbox'].location.x-.6)<.001
assert scene.objects['Light'].type=='LIGHT'
addon.unregister()
print('PASS')
