"""Piezas comunes para armar autos. Ejes: x derecha, y adelante, z arriba; suelo en z=0."""
import bpy,bmesh,math,sys
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
PI=math.pi
MAT={}
def mat(n,c=(.8,.8,.8),r=.5,m=0):
    if n not in MAT:
        k=bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;MAT[n]=k
    return MAT[n]
for a in [('pintura',(.8,.8,.8),.3),('negro',(.022,.022,.024),.6),('vidrio',(.03,.04,.045),.05),('faro',(.9,.9,.88),.1),('rojo',(.5,.01,.01),.2),('naranja',(.9,.28,.02),.2),('metal',(.55,.55,.56),.3,1),('goma',(.018,.018,.018),.9),('llanta',(.82,.82,.8),.35),('interior',(.035,.036,.04),.85),('jaula',(.75,.75,.74),.4),('buzo',(.05,.12,.42),.8),('casco',(.85,.85,.85),.25),('butaca',(.05,.05,.055),.9),('visor',(.01,.01,.012),.08),('cuero',(.03,.03,.03),.7),('tablero',(.03,.03,.033),.75),('luzdash',(.1,.1,.1),.4)]:mat(*a)
OBJ=[]
def nuevo(n,vs,fs,m,bev=0,seg=2,ang=35,liso=True):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(v) for v in vs],[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(mat(m))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    o['bev']=bev;o['seg']=seg;o['ang']=ang;o['liso']=liso;OBJ.append(o);return o
def caja(n,x0,x1,y0,y1,z0,z1,m,bev=.01,**k):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];return nuevo(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev,**k)
def loft(n,secs,m,cerrada=True,tapas=True,**k):
    N=len(secs[0]);v=[p for s in secs for p in s];f=[]
    for i in range(len(secs)-1):
        for j in range(N if cerrada else N-1):a=i*N+j;b=i*N+(j+1)%N;f.append((a,b,b+N,a+N))
    if tapas:f+=[tuple(range(N))[::-1],tuple((len(secs)-1)*N+j for j in range(N))]
    return nuevo(n,v,f,m,**k)
def tubo(n,pts,r,m,lados=8,cer=False):
    pts=[V(p) for p in pts];S=[];u=None
    for i,p in enumerate(pts):
        a=pts[i-1] if i or cer else p;b=pts[(i+1)%len(pts)] if i<len(pts)-1 or cer else p;t=(b-a).normalized();u=(u-t*u.dot(t)).normalized() if u else t.orthogonal().normalized();w=t.cross(u);S.append([p+(u*math.cos(q)+w*math.sin(q))*r for q in [2*PI*k/lados for k in range(lados)]])
    if cer:S.append(S[0])
    return loft(n,S,m,tapas=not cer)
def torno(n,perf,m,c=(0,0,0),eje='x',seg=32,**k):
    S=[]
    for i in range(seg+1):
        a=2*PI*i/seg;S.append([V((x,r*math.cos(a),r*math.sin(a))) if eje=='x' else V((r*math.cos(a),x,r*math.sin(a))) for x,r in perf])
    S=[[p+V(c) for p in s] for s in S];o=loft(n,S,m,cerrada=False,tapas=False,**k);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();return o
def aplica(o,t,**k):
    m=o.modifiers.new('m',t)
    for a,b in k.items():setattr(m,a,b)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='m')
def resta(o,c):
    aplica(o,'BOOLEAN',object=c,operation='DIFFERENCE',solver='EXACT');OBJ.remove(c);bpy.data.objects.remove(c)
def esp(f):
    for s in(-1,1):f(s)
EJ=[1.13,-1.36]
EJ=[1.13,-1.36]
def interior():
    caja('tab',-.64,.64,.27,.50,.70,.905,'tablero',.03);loft('visera',[[(x,y,.905+z) for y,z in((.50,0),(.24,0),(.25,.05),(.40,.055))] for x in(-.55,-.53,-.18,-.16)],'tablero',bev=.012);caja('relojes',-.51,-.2,.249,.262,.80,.945,'luzdash',.004)
    caja('consola',-.12,.12,-.35,.35,.32,.66,'tablero',.03);tubo('palanca',[(.02,.02,.6),(-.03,.0,.86)],.012,'metal');torno('pomo',[(-.02,0),(-.016,.02),(.016,.02),(.02,0)],'casco',(-.03,0,.875),'x',12);tubo('fmano',[(.08,-.1,.6),(.05,.06,.9)],.014,'jaula')
    esp(lambda s:loft('puerta',[[(s*.665,y,.35),(s*.635,y,.35),(s*.635,y,.88),(s*.70,y,.93)] for y in(.5,-1.55)],'interior',bev=0))
    J=.021
    for s in(-1,1):
        p=lambda x,y,z:(s*x,y,z)
        tubo('j',[p(.60,.44,.35),p(.625,.45,.85),p(.545,.0,1.285),p(.545,-.60,1.315),p(.545,-1.25,1.27)],J,'jaula');tubo('j',[p(.61,-.62,.35),p(.625,-.62,.93),p(.545,-.61,1.31)],J,'jaula');tubo('j',[p(.545,-.62,1.30),p(.52,-1.5,.72)],J,'jaula');tubo('j',[p(.6,-.6,.42),p(.62,.44,.62)],J,'jaula')
    tubo('j',[(-.545,-.61,1.315),(.545,-.61,1.315)],J,'jaula');tubo('j',[(-.545,.0,1.29),(.545,.0,1.29)],J,'jaula');tubo('j',[(-.6,-.63,.45),(.54,-.62,1.3)],J,'jaula');tubo('j',[(.6,-.64,.45),(-.54,-.63,1.3)],J,'jaula')
    for s in(-1,1):
        x=s*.35
        loft('asiento',[[(x+a*w,y+b,z) for a,b in((-1,.06),(-.8,-.07),(.8,-.07),(1,.06),(.7,.0),(-.7,.0))] for w,y,z in((.22,-.52,.45),(.25,-.58,.75),(.24,-.63,.98),(.13,-.65,1.02),(.13,-.66,1.17))],'butaca',bev=.012);loft('base',[[(x+a*.23,y,z) for a,z in((-1,.52),(-.8,.42),(.8,.42),(1,.52),(.7,.45),(-.7,.45))] for y in(-.55,-.12)],'butaca',bev=.012)
        T='p' if s<0 else 'c';loft('torso'+T,[[(x+w*math.cos(a),y+d*math.sin(a),z) for a in[2*PI*k/14 for k in range(14)]] for w,d,y,z in((.16,.11,-.40,.45),(.165,.12,-.42,.58),(.185,.125,-.46,.78),(.2,.115,-.49,.93),(.15,.09,-.5,.99),(.06,.06,-.5,1.03))],'buzo')
        for q in(-1,1):tubo('pierna'+T,[(x+q*.09,-.36,.51),(x+q*.12,.02,.62),(x+q*.10,.33,.42)],.068,'buzo',10)
        c=V((x,-.47,1.135));S=[]
        for i in range(11):
            a=-1.25+2.75*i/10;S.append([(c.x+.122*math.cos(a)*math.cos(t),c.y+.143*math.cos(a)*math.sin(t),c.z+.135*math.sin(a)) for t in[2*PI*k/20 for k in range(20)]])
        loft('casco'+T,S,'casco');S=[]
        for i in range(5):
            a=-.28+.62*i/4;S.append([(c.x+.126*math.cos(a)*math.cos(t),c.y+.148*math.cos(a)*math.sin(t),c.z+.138*math.sin(a)) for t in[PI*(.12+.76*k/12) for k in range(13)]])
        loft('visor'+T,S,'visor',cerrada=False,tapas=False);tubo('visera'+T,[(c.x-.09,c.y+.13,c.z+.075),(c.x,c.y+.19,c.z+.08),(c.x+.09,c.y+.13,c.z+.075)],.016,'casco',6)
    VO=V((-.35,.085,.83))
    for q in(-1,1):tubo('brazop',[(-.35+q*.19,-.48,.93),(-.35+q*.25,-.25,.76),(-.35+q*.165,.06,.85)],.045,'buzo',10);tubo('mano',[(-.35+q*.17,.03,.835),(-.35+q*.168,.085,.865)],.04,'cuero',8)
    caja('notas',.24,.47,-.13,-.10,.68,.84,'casco',.004);
    for q in(-1,1):tubo('brazoc',[(.35+q*.19,-.48,.93),(.35+q*.24,-.28,.72),(.35+q*.10,-.14,.73)],.045,'buzo',10)
    return VO
def volante():
    # volante (gira solo): centrado en el origen, plano xz
    n0=len(OBJ);tubo('v',[(.17*math.cos(a),0,.17*math.sin(a)) for a in[2*PI*k/28 for k in range(28)]],.0165,'cuero',10,True)
    for a in(0,PI,-PI/2):tubo('v',[(.03*math.cos(a),-.03,.03*math.sin(a)),(.165*math.cos(a),0,.165*math.sin(a))],.014,'metal',6)
    torno('v',[(-.05,0),(-.05,.045),(-.02,.05),(-.015,0)],'negro',(0,0,0),'y',18);caja('v',-.012,.012,-.018,.018,.155,.188,'naranja',.003)
    VOL=OBJ[n0:]
    return VOL
