"""Llantas intercambiables para todos los autos. Cara hacia +x, radio de goma .325 (se escala por auto)."""
import sys,os;sys.path.insert(0,os.path.dirname(__file__));from base import *
import numpy as np
from mathutils.bvhtree import BVHTree
mat('cromo',(.8,.8,.8),.1,1);mat('rojop',(.4,.02,.02),.6)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
C,S=math.cos,math.sin
def pol(x,r,a):return (x,r*C(a),r*S(a))
def aro(prof=.052):
    torno('l',[(-.10,.196),(-.104,.206),(-.09,.200),(.055,.190),(.088,.196),(.100,.207),(.103,.200),(.094,.190),(.070,.182),(prof,.178),(prof-.02,.180),(-.09,.186)],'llanta',seg=56)
def cubo(x=.058,r=.045,tapa='llanta',bul=5,rb=.033):
    torno('l',[(x-.04,r*1.25),(x-.006,r*1.18),(x,r*.95),(x,r*.55),(x+.010,r*.46),(x+.012,0)],tapa,seg=30)
    for i in range(bul):
        a=2*PI*(i+.5)/bul;torno('t',[(x+.012,0),(x+.011,.0065),(x-.004,.008)],'cromo',(0,rb*C(a),rb*S(a)),'x',6)
def rayo(a,w0,w1,x0,x1,r0=.036,r1=.184,g=.020,giro=0,cur=0,n=7,comb=.0):
    """un rayo: ancho w0->w1, cara x0->x1, giro en angulo a lo largo, comb: hundido al medio"""
    L=[]
    for i in range(n):
        t=i/(n-1);r=r0+(r1-r0)*t;w=(w0+(w1-w0)*t)/2;x=x0+(x1-x0)*(t**1.4)-comb*S(PI*t);aa=a+giro*t+cur*S(PI*t);u=(C(aa),S(aa));v=(-S(aa),C(aa));P=lambda dx,q:(x+dx,r*u[0]+q*v[0],r*u[1]+q*v[1])
        L.append([P(-g,-w*.8),P(-.004,-w),P(0,-w*.72),P(0,w*.72),P(-.004,w),P(-g,w*.8)])
    loft('l',L,'llanta',ang=50)
def disco():
    torno('d',[(-.012,.05),(-.012,.150),(.004,.150),(.004,.05)],'metal',seg=40);caja('d',-.03,.022,.07,.145,-.13,-.02,'rojop',.01)
def sectores(n,rh,rc,r0,r1,prof,m='llanta',K=20):
    vs=[];fs=[]
    for i in range(n):
        am=2*PI*(i+.5)/n;o=len(vs)
        for ring in range(4):
            for k in range(K):
                q=2*PI*k/K;c,s=C(q),S(q);hx,hy=rc+rh*c,rh*s;d=1/max(abs(c)/(((r1-rc) if c>0 else (rc-r0))),abs(s)/(math.tan(PI/n)*rc)+1e-9);br=rc+d*c;ba=d*s/rc;t=min(ring/3,1);an=math.atan2(hy,hx);ra=math.hypot(hx,hy);r=ra+(br-ra)*t;a=an+(ba-an)*t;vs.append(pol(prof(r),r,am+a))
        for k in range(K):
            q=2*PI*k/K;hx,hy=rc+rh*.93*C(q),rh*.93*S(q);ra=math.hypot(hx,hy);vs.append(pol(prof(ra)-.016,ra,am+math.atan2(hy,hx)))
        for ring in range(3):
            for k in range(K):a=o+ring*K+k;b=o+ring*K+(k+1)%K;fs.append((a,b,b+K,a+K))
        for k in range(K):a=o+k;b=o+(k+1)%K;fs.append((b,a,o+4*K+k,o+4*K+(k+1)%K))
    nuevo('l',vs,fs,m)
G={}
def grupo(n,f):
    a=len(OBJ);aro();disco();f();G[n]=OBJ[a:]
A=lambda n:[2*PI*i/n for i in range(n)]
grupo('doce',lambda:(sectores(12,.0205,.142,.095,.182,lambda r:.052+.020*ss(.178,.12,r)-.014*ss(.10,.06,r)),torno('l',[(.058,.096),(.060,.080),(.050,.060),(.056,.040),(.070,.034),(.072,.0)],'llanta',seg=30),cubo(.060,.040)))
grupo('cinco',lambda:([rayo(a,.050,.038,.062,.070,comb=.006) for a in A(5)],cubo(.066,.048)))
grupo('ocho',lambda:([rayo(a,.024,.030,.050,.074,g=.03) for a in A(8)],cubo(.056,.046)))
grupo('malla',lambda:([rayo(a+s*.0,.012,.011,.040,.064,giro=s*2*PI/20,r0=.05) for a in A(10) for s in(-1,1)]+[rayo(a+2*PI/20,.010,.010,.052,.064,giro=s*2*PI/20,r0=.115) for a in A(10) for s in(-1,1)],torno('l',[(.02,.066),(.040,.064),(.044,.054),(.040,.0)],'llanta',seg=36),cubo(.046,.034,'cromo',1,.0)))
grupo('seis',lambda:([rayo(a,.044,.026,.050,.078,g=.034,comb=.008) for a in A(6)],cubo(.054,.050)))
grupo('dobles',lambda:([rayo(a+s*.085,.017,.017,.056,.072,giro=s*.035,r0=.040) for a in A(5) for s in(-1,1)],cubo(.062,.046)))
grupo('chapa',lambda:(sectores(16,.0115,.158,.140,.182,lambda r:.030+.012*ss(.182,.15,r)),torno('l',[(.042,.141),(.050,.125),(.044,.100),(.020,.075),(.022,.058)],'llanta',seg=44),torno('l',[(.018,.060),(.040,.056),(.050,.044),(.053,.0)],'cromo',seg=32)))
def turbo():
    torno('l',[(.060,.184),(.070,.176),(.074,.150),(.060,.070),(.058,.045)],'llanta',seg=56);cubo(.060,.045)
    for a in A(18):
        L=[]
        for i in range(5):
            t=i/4;r=.066+.110*t;x=.058+.016*t;q=a+.35*t;w=.0035;v=(-S(q),C(q));L.append([(x-.006,r*C(q)-w*v[0],r*S(q)-w*v[1]),(x+.011,r*C(q)-w*v[0]+.004*v[0],r*S(q)-w*v[1]+.004*v[1]),(x+.011,r*C(q)+w*v[0]+.004*v[0],r*S(q)+w*v[1]+.004*v[1]),(x-.006,r*C(q)+w*v[0],r*S(q)+w*v[1])])
        loft('l',L,'llanta')
grupo('turbina',turbo)
rng=np.random.default_rng(4);D=[V(d/np.linalg.norm(d)) for d in rng.normal(size=(40,3))]
for n,L in G.items():
    for o in L:
        bpy.context.view_layer.objects.active=o
        for p in o.data.polygons:p.use_smooth=True
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35));o.data.uv_layers.new(name='UVMap')
    vs,fs=[],[]
    for o in L:k=len(vs);vs+=[v.co.copy() for v in o.data.vertices];fs+=[tuple(k+i for i in p.vertices) for p in o.data.polygons]
    k=len(vs);m=40;vs+=[V(pol(x,.31,2*PI*i/m)) for x in(-.11,.11) for i in range(m)];fs+=[(k+i,k+(i+1)%m,k+m+(i+1)%m,k+m+i) for i in range(m)];k=len(vs);vs+=[V((-.05,y,z)) for y,z in((-.2,-.2),(.2,-.2),(.2,.2),(-.2,.2))];fs.append((k,k+1,k+2,k+3));T=BVHTree.FromPolygons(vs,fs)
    for o in L:
        c=o.data.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
        for i,v in enumerate(o.data.vertices):
            t=h=0
            for d in D:
                q=d if d.dot(v.normal)>0 else -d;w=q.dot(v.normal)
                if w<.05:continue
                r=T.ray_cast(v.co+v.normal*.002+q*.001,q,.35);t+=w;h+=w*(1 if r[0] is None else (r[3]/.35)**.7*.75)
            a=h/t if t else 1;c.data[i].color=(a,a,a,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.object;o.name=n;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.triangulate(b,faces=b.faces);b.to_mesh(o.data);b.free();print(n,len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath='src/data/ruedas.glb',export_format='GLB',export_yup=True,export_apply=False,export_normals=True,export_texcoords=False,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Col')
