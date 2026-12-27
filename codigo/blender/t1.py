import sys;sys.path.insert(0,'.')
import mh,numpy as np,bpy
def rend(items,out,res=(1500,900),cam=(0,-46,0),scale=20,smp=24):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=smp;S.cycles.use_denoising=False;S.render.resolution_x,S.render.resolution_y=res
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
    S.view_settings.view_transform='Standard'
    m=bpy.data.materials.new('c');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.72,.47,.36,1);b.inputs['Roughness'].default_value=.7
    for v,fs,dx,ry in items:
        me=bpy.data.meshes.new('m');q=np.c_[v[:,0],-v[:,2],v[:,1]];me.from_pydata(q.tolist(),[],fs);me.shade_smooth();me.materials.append(m);o=bpy.data.objects.new('o',me);S.collection.objects.link(o);o.location.x=dx;o.rotation_euler.z=ry
    l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.angle=.2;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.9,.15,.6);S.collection.objects.link(lo)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=scale;co=bpy.data.objects.new('c',c);co.location=cam;co.rotation_euler=(np.pi/2,0,0);S.collection.objects.link(co);S.camera=co
    S.render.filepath=out;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    fs=[f for f,g in zip(mh.F,mh.G) if g=='helper-tights']
    A=mh.body('female',weight=.5,cup=.62,firm=.85,extra={'hip/hip-scale-horiz-incr':.3,'torso/measure-waist-circ-decr':.3})
    B=mh.body('male',muscle=.6)
    T='/tmp/isla/'
    head=[f for f,g in zip(mh.F,mh.G) if g in('body','helper-l-eye','helper-r-eye') and A[f,1].min()>5.3]
    rend([(A,fs+head,-9,0),(A,fs+head,0,1.57),(B,fs+[f for f in head],9,0)],T+'bl_b1.png',scale=30)
    for n in('l-shoulder','l-elbow','l-hand','l-upper-leg','l-knee','l-ankle','pelvis','head','neck'):
        k=[i for f,g in zip(mh.F,mh.G) if g=='joint-'+n for i in f];print(n,A[k].mean(0).round(2) if k else None)
