"""Buzo de carrera: malla de calzas de MakeHuman agrandada y dejada caer como tela sobre el cuerpo (arrugas de verdad)."""
from ve import *
import bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
V=mh.cuerpo({'caucasian-male-young':1,'universal-male-young-averagemuscle-averageweight':1});B=mh._b
def grupo(g):return [k for k,x in enumerate(B[4]) if x==g]
cu=malla('b',V,B[1],[B[2][k] for k in grupo('body')],[B[3][k] for k in grupo('body')])
tk=grupo('helper-tights');t=malla('t',V,B[1],[B[2][k] for k in tk],[B[3][k] for k in tk])
def limpia(o):
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
limpia(cu);limpia(t)
z=[v.co.z for v in t.data.vertices];x=[v.co.x for v in t.data.vertices];print('tights',len(z),min(z),max(z),min(x),max(x))
import time;T0=time.time()
ZC,ZT=.055,-.70 # cintura y tobillo
m=t.modifiers.new('s','SUBSURF');m.levels=1;bpy.context.view_layer.objects.active=t;bpy.ops.object.modifier_apply(modifier='s')
from mathutils import Vector as Q
N=[v.normal.copy() for v in t.data.vertices]
for v,n in zip(t.data.vertices,N):
    z=v.co.z;q=.013
    if z<ZT+.10:q=.013+.010*min(1,(ZT+.10-z)/.05)  # bota ancha sobre la botita
    v.co+=n*q
g=t.vertex_groups.new(name='pin')
for v in t.data.vertices:
    z=v.co.z;ax=abs(v.co.x);w=0
    if z>.605 and ax<.12:w=1                 # cuello
    d=(Q((ax,v.co.y,z))-Q((.431,-.176,.245))).length
    if d<.045:w=1                             # puno
    if abs(z-ZC-.03)<.018 and ax<.25:w=1         # cinto
    if z<ZT-.05:w=max(w,.6)
    if z>.50 and .10<ax<.2:w=max(w,.03)
    if w:g.add([v.index],w,'REPLACE')
co=cu.modifiers.new('c','COLLISION');cu.collision.thickness_outer=.004;cu.collision.cloth_friction=12
c=t.modifiers.new('cl','CLOTH');s=c.settings;s.quality=7;s.mass=.35;s.tension_stiffness=22;s.compression_stiffness=22;s.shear_stiffness=8;s.bending_stiffness=.35;s.vertex_group_mass='pin';s.pin_stiffness=1;s.shrink_min=-.085;s.air_damping=3;c.collision_settings.collision_quality=3;c.collision_settings.distance_min=.004;c.collision_settings.use_self_collision=False
sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=48;c.point_cache.frame_end=48
for f in range(1,49):sc.frame_set(f)
dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(t.evaluated_get(dg));t.modifiers.clear();t.data=me
print('tela',time.time()-T0,len(me.vertices))
for p in me.polygons:p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=S+'traje.blend')
if __name__=='__main__':
    t.data.materials[0].node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.75,.7,.6,1)
    escena(900,900,(1.6,-4.6,.3),(0,0,-.02),24);saca(S+'tr0.png')
