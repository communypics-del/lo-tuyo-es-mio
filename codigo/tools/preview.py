import bpy,sys,math,os
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=H+'/../models/props.blend'); S=bpy.context.scene
x=0; names=sys.argv[sys.argv.index('--')+1].split(','); cam=eval(sys.argv[-2]); out=sys.argv[-1]
for o in list(bpy.data.objects):
    if o.name not in names: o.hide_render=True
for n in names:
    o=bpy.data.objects[n]; w=o.dimensions.x/2+.6
    if n=='chata_wheel':
        for i,(a,b) in enumerate(((-.8,-1.5),(.8,-1.5),(-.8,1.38),(.8,1.38))):
            q=o if i==0 else o.copy(); q.location=(a,b,.46)
            if i: S.collection.objects.link(q)
        continue
    if len(names)>2 : x+=w; o.location.x=x; x+=w
for m in bpy.data.materials:
    m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Color'; mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; t=[k for k in nt.nodes if k.type=='TEX_IMAGE'][0]
    nt.links.new(t.outputs[0],mx.inputs[0]); nt.links.new(a.outputs[0],mx.inputs[1])
    if m.name=='paint': m2=nt.nodes.new('ShaderNodeVectorMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=(.6,.05,.035); nt.links.new(mx.outputs[0],m2.inputs[0]); mx=m2
    nt.links.new(mx.outputs[0],b.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=200); g=bpy.context.object; gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.42,.24,1); g.data.materials.append(gm)
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.5,.65,.85,1); W.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=4; l.data.angle=.02; l.rotation_euler=(.8,.3,-.6); S.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; mid=Vector((x/2,0,cam[3])); c.location=mid+Vector(cam[:3]); c.rotation_euler=(mid-c.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=False; S.render.resolution_x=1200; S.render.resolution_y=700; S.view_settings.view_transform='Standard'; S.render.filepath=out; bpy.ops.render.render(write_still=True)
