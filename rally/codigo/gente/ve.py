import sys;sys.path.insert(0,'.');import mh,numpy as np,bpy,math,os
from PIL import Image
S='/tmp/juegos/'
def malla(n,V,T,F,FT,tx=None,nm=None,off=0):
    me=bpy.data.meshes.new(n);P=np.stack([V[:,0]*.1+off,-V[:,2]*.1,V[:,1]*.1],1);me.from_pydata(P.tolist(),[],[list(f) if len(set(f))>2 else f[:3] for f in F]);uv=me.uv_layers.new().data
    k=0
    for f,t in zip(F,FT):
        for j in t:uv[k].uv=T[j];k+=1
    o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;b=N.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.7
    if tx:
        i=N.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tx);N.links.new(i.outputs[0],b.inputs[0]);N.links.new(i.outputs[1],b.inputs['Alpha'])
    if nm:
        i=N.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(nm);i.image.colorspace_settings.name='Non-Color';q=N.nodes.new('ShaderNodeNormalMap');N.links.new(i.outputs[0],q.inputs[1]);N.links.new(q.outputs[0],b.inputs['Normal'])
    me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
def tex(mat):
    d={}
    for l in open(mat):
        a=l.split()
        if len(a)>1 and a[0].endswith('Texture'):d[a[0]]=os.path.join(os.path.dirname(mat),a[1])
    return d
def escena(w,h,cam,tgt,fov=30):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=w;s.render.resolution_y=h;W=bpy.data.worlds.new('w');W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.68,1);W.node_tree.nodes['Background'].inputs[1].default_value=.7;s.world=W
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);co.location=cam;from mathutils import Vector as Q;co.rotation_euler=(Q(tgt)-Q(cam)).to_track_quat('-Z','Y').to_euler();c.angle=math.radians(fov);s.camera=co
    l=bpy.data.lights.new('s','SUN');l.energy=2.5;l.angle=.3;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.8,.3,-.4);bpy.context.collection.objects.link(lo)
def saca(p):bpy.context.scene.render.filepath=p;bpy.ops.render.render(write_still=True)
