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
    if m=='jaula' or n=='acol': # muchos tramos cortos: despues la jaula se amolda al techo y a las puertas de cada auto
        q=[pts[0]]
        for a,b in zip(pts,pts[1:]):k=max(1,int((b-a).length/.06));q+=[a+(b-a)*(i+1)/k for i in range(k)]
        pts=q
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
DIG=False
def interior():
    def zt(x):return .034*math.exp(-((x+.35)/.21)**2)+.012*math.exp(-((x-.33)/.25)**2)
    S=[]
    for k in range(41):
        x=-.645+1.29*k/40;h=zt(x);e=max(0,abs(x)-.56)/.085;S.append([(x,y+.05*e*e*(y<.45),z+h*(z>.84)*1.0-.02*e) for y,z in((.52,.70),(.52,.895),(.46,.912),(.40,.918),(.34,.917),(.29,.908),(.262,.893),(.252,.872),(.258,.850),(.285,.832),(.292,.80),(.292,.745),(.285,.715),(.30,.690),(.36,.675))])
    loft('tab',S,'tablero')
    if DIG:
        caja('relojes',-.425,-.275,.150,.162,.905,.990,'luzdash',.003);caja('pantalla',-.434,-.266,.163,.182,.897,.998,'negro',.006);tubo('soporte',[(-.35,.18,.94),(-.35,.27,.90)],.012,'negro',8)
        caja('relojc',.26,.44,.243,.252,.775,.835,'negro',.004)
    else:caja('relojes',-.51,-.2,.249,.262,.775,.90,'luzdash',.004)
    # consola con llaves, tapa roja y perillas
    caja('panel',-.115,.115,.225,.30,.675,.800,'negro',.008)
    for r in range(2):
        for k in range(5):x=-.085+.0425*k;z=.765-.045*r;caja('baseb',x-.012,x+.012,.220,.227,z-.014,z+.014,'plastico',.002);tubo('llave',[(x,.222,z),(x,.200,z+.008*(1 if (k*7+r*3)%3 else -1))],.0042,'metal',8)
    torno('perilla',[(-.03,0),(-.03,.013),(-.004,.016),(0,.016)],'rojo',(.088,.226,.697),'y',16)
    caja('consola',-.12,.12,-.35,.35,.32,.66,'tablero',.03);tubo('palanca',[(.075,-.06,.6),(.06,-.07,.80)],.010,'metal',12);torno('pomo',[(-.022,0),(-.018,.014),(-.008,.021),(.006,.021),(.017,.014),(.021,0)],'plastico',(.06,-.07,.815),'x',18);tubo('fmano',[(.03,-.02,.58),(.0,.05,.93)],.013,'metal',12);tubo('fmang',[(.012,.022,.80),(-.002,.054,.945)],.0185,'cuero',14)
    esp(lambda s:loft('puerta',[[(s*.665,y,.35),(s*.635,y,.35),(s*.635,y,.88),(s*.70,y,.93)] for y in(.5,-1.55)],'interior',bev=0))
    J=.021
    for s in(-1,1):
        p=lambda x,y,z:(s*x,y,z)
        tubo('j',[p(.60,.44,.35),p(.625,.45,.85),p(.545,.0,1.285),p(.545,-.60,1.315),p(.545,-1.25,1.27)],J,'jaula',14);tubo('j',[p(.61,-.62,.35),p(.625,-.62,.93),p(.545,-.61,1.31)],J,'jaula',14);tubo('j',[p(.545,-.62,1.30),p(.36,-1.42,.72)],J,'jaula',14);tubo('j',[p(.6,-.6,.42),p(.62,.44,.62)],J,'jaula',14)
    for s in(-1,1):
        a,b=V((s*.625,.45,.85)),V((s*.545,.0,1.285));tubo('acol',[a+(b-a)*.10,a+(b-a)*.94],.036,'negro',16)
        for t in(.10,.94,.32,.62):p=a+(b-a)*t;tubo('cinta',[p-(b-a)*.018,p+(b-a)*.018],.0385,'cuero',16)
    tubo('j',[(-.545,-.61,1.315),(.545,-.61,1.315)],J,'jaula',14);tubo('j',[(-.545,.0,1.29),(.545,.0,1.29)],J,'jaula',14);tubo('j',[(-.6,-.63,.45),(.54,-.62,1.3)],J,'jaula',14);tubo('j',[(.6,-.64,.45),(-.54,-.63,1.3)],J,'jaula',14)
    for s in(-1,1):
        x=s*.35
        loft('asiento',[[(x+a*w,y+b,z) for a,b in((-1,.06),(-.8,-.07),(.8,-.07),(1,.06),(.7,.0),(-.7,.0))] for w,y,z in((.22,-.52,.45),(.25,-.58,.75),(.24,-.63,.98),(.13,-.65,1.02),(.13,-.66,1.17))],'butaca',bev=.012);loft('base',[[(x+a*.23,y,z) for a,z in((-1,.52),(-.8,.42),(.8,.42),(1,.52),(.7,.45),(-.7,.45))] for y in(-.55,-.12)],'butaca',bev=.012)
        for q in(-1,1):caja('cinto',x+q*.075-.024,x+q*.075+.024,-.612,-.604,.80,1.06,'rojop',.002)
        # orejas de la butaca, a los lados del casco
        for q in(-1,1):loft('oreja',[[(x+q*a,y,z) for a,y in((.150,-.66),(.178,-.655),(.192,-.44),(.176,-.43))] for z in(1.05,1.08,1.20,1.225)],'butaca',bev=.01)
    VO=V((-.35,.085,.83))
    return VO
def volante():
    # volante (gira solo): centrado en el origen, plano xz
    n0=len(OBJ);R=.172 if DIG else .178;P=[]
    for k in range(64):
        a=2*PI*k/64;x,z=R*math.cos(a),R*math.sin(a)
        if DIG:z=max(z,-.128+.0*x);x*=1.0
        P.append((x,0,z))
    if DIG:P=[tuple((V(P[k-1])+V(P[k])*2+V(P[(k+1)%64]))/4) for k in range(64)]
    tubo('v',P,.0172 if DIG else .0160,'cuero',16,True)
    if DIG:
        B=[(-.075,.050),(-.045,.062),(.045,.062),(.075,.050),(.088,.022),(.158,.020),(.158,-.012),(.085,-.026),(.062,-.062),(.040,-.082),(.036,-.128),(-.036,-.128),(-.040,-.082),(-.062,-.062),(-.085,-.026),(-.158,-.012),(-.158,.020),(-.088,.022)]
        loft('v',[[(x,y,z) for x,z in B] for y in(-.020,-.004)],'negro',bev=.003);loft('v',[[(x*.62,y,z*.80-.004) for x,z in B if abs(x)<.1] for y in(-.034,-.020)],'plastico',bev=.003)
        for i,(x,z,m) in enumerate([(-.082,.034,'rojo'),(.082,.034,'azul'),(-.060,.005,'naranja'),(.060,.005,'llanta'),(-.052,-.030,'metal'),(.052,-.030,'rojop'),(-.030,.040,'llanta'),(.030,.040,'naranja')]):torno('v',[(-.043,0),(-.043,.0072),(-.036,.0085),(-.018,.0085)],m,(x,0,z),'y',14);torno('v',[(-.0375,.0090),(-.0375,.0118),(-.018,.0118)],'metal',(x,0,z),'y',14)
        for s in(-1,1):loft('v',[[(s*x,y,z) for x,z in((.060,.030),(.150,.040),(.156,.006),(.060,.006))] for y in(.018,.022)],'metal',bev=.001)
        torno('v',[(-.040,0),(-.040,.017),(-.036,.021),(-.034,.021)],'metal',(0,0,-.012),'y',22)
    else:
        for a in(0,PI,-PI/2):
            c,s=math.cos(a),math.sin(a);loft('v',[[(c*r-s*w,-.022+.022*(r/.17)**2+t,s*r+c*w) for w,t in((-b,-.0025),(b,-.0025),(b,.0025),(-b,.0025))] for r,b in((.03,.017),(.08,.0145),(.13,.0125),(.168,.0135))],'metal',bev=.001)
        torno('v',[(-.052,0),(-.050,.020),(-.040,.036),(-.024,.042),(-.018,0)],'negro',(0,0,0),'y',26)
        for k in range(6):a=PI/3*k;torno('v',[(-.030,0),(-.030,.0035),(-.020,.0035)],'cromo',(.046*math.cos(a),.006,.046*math.sin(a)),'y',8)
    q=V((0,0,R));tubo('v',[(math.sin(a)*R,0,math.cos(a)*R) for a in[-.075+.03*k for k in range(6)]],.0180 if DIG else .0168,'naranja',16)
    VOL=OBJ[n0:]
    return VOL
