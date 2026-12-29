import bpy
print(bpy.app.version_string)
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.device='CPU'
s.render.resolution_x=320; s.render.resolution_y=240
s.render.filepath='/tmp/juegos/smoke.png'
print([o.name for o in bpy.data.objects])
bpy.ops.render.render(write_still=True)
bpy.ops.export_scene.gltf(filepath='/tmp/juegos/smoke.glb')
