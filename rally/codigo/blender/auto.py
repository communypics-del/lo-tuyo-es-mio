"""Auto inventado de rally, 4x4 de los 90. Ejes: x derecha, y adelante, z arriba; suelo en z=0. Sale src/data/auto.glb"""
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
# ---------- carroceria baja
def sec(y,z0,z1,w0,w1,w2,cor=.035):
    """seccion: z0 piso, z1 hombro, w0 abajo, w1 linea media, w2 hombro"""
    zm=z0+(z1-z0)*.52;h=[(w0-.05,z0),(w0,z0+.05),(w1,zm-.03),(w1-.004,zm+.03),(w2+.012,z1-cor),(w2-.012,z1-.008),(w2-.05,z1+.004),(w2*.5,z1+.016),(0,z1+.02)]
    return [(x,y,z) for x,z in h]+[(-x,y,z) for x,z in h[-2::-1]]
ST=[(1.955,.30,.70,.70,.735,.69),(1.93,.25,.735,.735,.775,.715),(1.86,.22,.755,.765,.805,.74),(1.5,.2,.80,.785,.825,.755),(1.0,.2,.855,.795,.83,.765),(.66,.2,.90,.8,.83,.77),(.55,.2,.915,.8,.832,.77),(0,.2,.925,.8,.835,.77),(-.8,.2,.935,.8,.835,.768),(-1.3,.21,.945,.795,.83,.76),(-1.7,.24,.945,.785,.815,.745),(-1.86,.27,.935,.765,.795,.725),(-1.9,.32,.92,.74,.77,.705)]
cuerpo=loft('cuerpo',[sec(*s) for s in ST],'pintura',bev=.012,seg=2,ang=32)
for y in EJ:
    c=torno('c',[(-1.2,0),(-1.2,.385),(-.52,.385),(-.52,0)],'negro',(0,y,.335),seg=40);resta(cuerpo,c);c=torno('c',[(.52,0),(.52,.385),(1.2,.385),(1.2,0)],'negro',(0,y,.335),seg=40);resta(cuerpo,c)
c=caja('c',-.665,.665,-1.62,.5,.32,1.4,'negro',0);resta(cuerpo,c)
# guardabarros ensanchados
for y in EJ:
    def f(s,y=y):
        S=[]
        for i in range(25):
            a=math.radians(-14+208*i/24);co,si=math.cos(a),math.sin(a);r0,r1,r2=.375,.40,.475+.02*abs(co)
            S.append([(s*.72,y+r0*co,.335+r0*si),(s*.885,y+r0*co,.335+r0*si),(s*.893,y+r1*co,.335+r1*si),(s*.880,y+(r1+.035)*co,.335+(r1+.035)*si),(s*.815,y+r2*co,.335+min(r2*si,.50)),(s*.72,y+r2*co,.335+min(r2*si,.47))])
        loft('flare',S,'pintura',bev=.006,seg=2,ang=40)
    esp(f)
# zocalos, paragolpes
esp(lambda s:loft('zocalo',[[(s*a,y,z) for a,z in((.74,.19),(.845,.19),(.862,.23),(.862,.30),(.835,.335),(.74,.335))] for y in(.70,-.93)],'pintura',bev=.008))
def par(y,d,z0,z1,w):   # paragolpe con esquinas curvas
    S=[]
    for i in range(15):
        t=-1+2*i/14;x=w*math.copysign(1-(1-abs(t))**1.0,t);yy=y-d*.20*max(0,(abs(t)-.62)/.38)**2
        S.append([(x,yy-d*.16,z0),(x,yy,z0+.02),(x,yy+d*.028,(z0+z1)/2),(x,yy,z1-.02),(x,yy-d*.16,z1)])
    return S
loft('parag',par(1.985,1,.215,.50,.815),'pintura',bev=.01,ang=30);loft('parat',par(-1.935,-1,.24,.54,.80),'pintura',bev=.01,ang=30)
caja('labio',-.70,.70,1.90,2.03,.185,.222,'negro',.008);caja('toma',-.42,.42,1.95,2.012,.265,.405,'negro',.012)
for i in range(4):caja('rej',-.41,.41,2.008,2.018,.285+i*.032,.292+i*.032,'negro',0)
esp(lambda s:(torno('niebla',[(0,.0),(.0,.055),(.02,.062),(.0,.066),(-.05,.066)],'faro',(s*.58,2.012,.335),'y',20)))
# frente: parrilla y faros redondos dobles
caja('frente',-.665,.665,1.94,1.968,.525,.695,'negro',.012)
for i in range(5):caja('lama',-.25,.25,1.966,1.978,.545+i*.029,.554+i*.029,'interior',0)
for s in(-1,1):
    for x,r in((.575,.074),(.40,.064)):torno('faro',[(-.03,0),(.012,.0),(.010,r*.6),(0,r)],'faro',(s*x,1.968,.61),'y',28);torno('aro',[(-.01,r),(.016,r),(.016,r+.009),(-.01,r+.009)],'metal',(s*x,1.968,.61),'y',28)
    caja('giro',s*.665-.03,s*.665+.03,1.90,1.955,.545,.675,'naranja',.01)
# barral con cuatro faros largos
loft('barral',[[(x,1.80+y,.80+z) for y,z in((.0,-.03),(.13,-.03),(.15,.0),(.15,.125),(.13,.15),(-.02,.14),(-.17,.02))] for x in(-.52,-.5,.5,.52)],'pintura',bev=.012)
for i in range(4):
    x=-.375+i*.25;torno('largo',[(-.02,0),(.022,0),(.017,.06),(.004,.096)],'faro',(x,1.95,.872),'y',28);torno('aro',[(-.02,.096),(.02,.096),(.02,.108),(-.02,.108)],'negro',(x,1.95,.872),'y',28)
# capo: toma y salidas
loft('scoop',[[(x*k,y,z+h) for x,z in((-.2,0),(-.17,.05),(.17,.05),(.2,0))] for y,z,h,k in((1.12,.845,0,1),(1.02,.865,.012,1),(.78,.885,-.02,.95))],'pintura',bev=.008);caja('boca',-.155,.155,1.118,1.126,.857,.898,'negro',.004)
for s in(-1,1):
    for i in range(4):
        y=1.36-i*.055;z=.822+(1.36-y)*.11;caja('salida',s*.44-.13,s*.44+.13,y-.014,y+.014,z-.01,z+.007,'negro',0)
    caja('traba',s*.6-.022,s*.6+.022,1.58,1.64,.79,.812,'metal',.006)
# ---------- cabina
Ab,At,Ct,Cb=(.725,.60,.915),(.585,.02,1.345),(.575,-1.33,1.335),(.70,-1.80,.935);Bt,Bb=(.588,-.55,1.362),(.755,-.55,.93)
def viga(n,a,b,w,h,m='pintura',nor=(1,0,0),bev=.008):
    a,b=V(a),V(b);t=(b-a).normalized();n1=(V(nor)-t*V(nor).dot(t)).normalized();u=t.cross(n1);q=lambda p,k:[p+u*(x*w*k)+n1*(z*h) for x,z in((-.5,-1),(.5,-1),(.5,0),(-.5,0))];return loft(n,[q(a,1.15),q(b,1)],m,bev=bev)
for s in(-1,1):
    m=lambda p:(s*p[0],p[1],p[2]);nn=(s*.93,0,.36)
    viga('pA',m(Ab),m(At),.075,.045,nor=(s*.8,.4,.4));viga('pB',m(Bb),m(Bt),.085,.03,nor=nn)
    P=[m(p) for p in((.718,-1.18,.94),(.583,-1.10,1.35),Ct,Cb)]     # parante trasero ancho
    I=[(x-s*.035,y,z) for x,y,z in P];nuevo('pC',P+I,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'pintura',.008)
    def pano(n,q,h=.006,mt='vidrio'):
        q=[V(p) for p in q];nuevo(n,q,[(0,1,2,3)] if len(q)==4 else [tuple(range(len(q)))],mt)
    pano('vidrio_lat',[m(p) for p in((.738,.50,.93),(.597,.02,1.325),(.597,-.52,1.345),(.752,-.52,.94))]);pano('vidrio_lat',[m(p) for p in((.750,-.58,.94),(.597,-.58,1.345),(.585,-1.10,1.335),(.722,-1.18,.945))])
    tubo('marco',[m(p) for p in((.748,.56,.925),(.752,-.55,.94),(.72,-1.2,.945))],.011,'negro',6);tubo('canal',[m(p) for p in((.60,.02,1.352),(.603,-.55,1.37),(.592,-1.33,1.345))],.012,'negro',6)
    # espejos, manijas
    loft('espejo',[[(s*(.80+a),.40+b*k,1.0+c*k) for b,c in((-.03,-.05),(.04,-.04),(.045,.04),(-.03,.055))] for a,k in((-.03,.7),(.03,1),(.12,1),(.145,.8))],'pintura',bev=.008);caja('luna',s*.88-.052,s*.88+.052,.362,.369,.965,1.04,'metal',0);tubo('brazo',[(s*.75,.42,.95),(s*.80,.41,.98)],.014,'negro',6)
    caja('manija',s*.822-.012,s*.822+.012,-.50,-.36,.80,.828,'negro',.006)
# techo con curva
T=[]
for y,z,w in((.045,1.338,.585),(.0,1.352,.59),(-.25,1.366,.595),(-.7,1.374,.597),(-1.1,1.366,.592),(-1.33,1.350,.585),(-1.37,1.336,.58)):
    T.append([(x*w,y,z-.026*abs(x)**2.5) for x in(-1,-.92,-.6,-.3,0,.3,.6,.92,1)]+[(x*w,y,z-.026*abs(x)**2.5-.03) for x in(1,0,-1)])
loft('techo',T,'pintura',bev=0)
caja('forro',-.555,.555,-1.3,-.02,1.283,1.293,'interior',0)
nuevo('parabrisas',[(-.70,.585,.92),(.70,.585,.92),(.565,.035,1.33),(-.565,.035,1.33),(0,.63,.925),(0,.06,1.345)],[(0,4,5,3),(4,1,2,5)],'vidrio');nuevo('luneta',[(-.66,-1.765,.96),(.66,-1.765,.96),(.55,-1.375,1.315),(-.55,-1.375,1.315)],[(1,0,3,2)],'vidrio')
caja('gomaPB',-.69,.69,.575,.61,.905,.925,'negro',.006)
loft('toma_techo',[[(x*k,y,1.36+z*h) for x,z in((-.16,0),(-.13,.075),(.13,.075),(.16,0))] for y,h,k in((-.12,1,1),(-.22,1.0,1),(-.42,.2,.9))],'pintura',bev=.008);caja('boca',-.12,.12,-.121,-.114,1.372,1.427,'negro',.004)
# aleron
loft('aleron',[[(x,-1.33+y,1.40+z) for y,z in((.04,-.0),(-.06,.034),(-.27,.062),(-.275,.045),(-.06,.0))] for x in(-.60,-.58,.58,.60)],'pintura',bev=.006);esp(lambda s:caja('pie',s*.5-.02,s*.5+.02,-1.52,-1.33,1.32,1.415,'pintura',.008));esp(lambda s:caja('placa',s*.605-.008,s*.605+.008,-1.63,-1.30,1.355,1.475,'pintura',.006))
# cola
for s in(-1,1):caja('luz_r',s*.60-.13,s*.60+.13,-1.925,-1.88,.64,.80,'rojo',.012);caja('luz_n',s*.60-.13,s*.60+.13,-1.928,-1.88,.60,.638,'naranja',.006)
caja('patente',-.27,.27,-1.935,-1.90,.615,.79,'negro',.01);torno('escape',[(-.12,.0),(-.12,.038),(.0,.038),(.0,.046),(-.14,.046)],'metal',(-.5,-1.98,.26),'y',18);caja('difusor',-.5,.5,-1.93,-1.75,.2,.245,'negro',.01)
caja('chapon',-.55,.55,.7,1.92,.165,.2,'metal',.01);caja('piso',-.6,.6,-1.75,.7,.17,.21,'negro',0)
esp(lambda s:[caja('barrero',s*.79-.10,s*.79+.10,y,y+.008,.075,.34,'negro',0) for y in(EJ[0]-.44,EJ[1]-.44)])
# ---------- interior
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
# volante (gira solo): centrado en el origen, plano xz
vol=[]
def marca(L):vol.extend(L)
n0=len(OBJ);tubo('v',[(.17*math.cos(a),0,.17*math.sin(a)) for a in[2*PI*k/28 for k in range(28)]],.0165,'cuero',10,True)
for a in(0,PI,-PI/2):tubo('v',[(.03*math.cos(a),-.03,.03*math.sin(a)),(.165*math.cos(a),0,.165*math.sin(a))],.014,'metal',6)
torno('v',[(-.05,0),(-.05,.045),(-.02,.05),(-.015,0)],'negro',(0,0,0),'y',18);caja('v',-.012,.012,-.018,.018,.155,.188,'naranja',.003)
VOL=OBJ[n0:]
# rueda: centrada, eje x, cara externa hacia +x
n0=len(OBJ);R=.325;torno('g',[(-.085,.205),(-.1,.23),(-.103,.285),(-.095,.305),(-.08,.313),(.08,.313),(.095,.305),(.103,.285),(.1,.23),(.085,.205)],'goma',seg=40)
for i in range(30):
    a=2*PI*i/30
    for x0,x1,da in((-.098,-.055,0),(-.045,-.005,.5),(.005,.045,0),(.055,.098,.5)):
        b=a+da*2*PI/30;q=lambda x,d,r:(x,r*math.cos(b+d),r*math.sin(b+d));w=.075;v=[q(x,d,r) for x in(x0,x1) for d in(-w,w) for r in(.309,R)];nuevo('g',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3)],'goma')
torno('l',[(-.08,.19),(-.085,.212),(-.07,.205),(.06,.198),(.088,.214),(.092,.206),(.075,.186),(.052,.176)],'llanta',seg=40)
for i in range(8):
    a=2*PI*i/8;q=lambda x,r,d:(x,r*math.cos(a)-d*math.sin(a),r*math.sin(a)+d*math.cos(a));loft('l',[[q(x-.02,r,-d),q(x,r,-d*.75),q(x,r,d*.75),q(x-.02,r,d)] for x,r,d in((.062,.04,.028),(.070,.10,.033),(.056,.18,.045))],'llanta',bev=.004)
torno('l',[(.03,.05),(.066,.055),(.078,.045),(.08,0)],'llanta',seg=20);torno('d',[(.0,.05),(.0,.155),(.012,.155),(.012,.05)],'metal',seg=28);caja('d',-.03,.04,.06,.13,-.12,-.02,'rojo',.01)
for i in range(5):
    a=2*PI*i/5;torno('t',[(.075,0),(.086,.007),(.074,.009)],'metal',(0,.032*math.cos(a),.032*math.sin(a)),'x',6)
RUE=OBJ[n0:]
# ---------- biseles, normales, uv y union por grupo
def une(objs,n,mov=None):
    for o in objs:
        bpy.context.view_layer.objects.active=o
        if o['bev']>0:aplica(o,'BEVEL',width=o['bev'],segments=o['seg'],limit_method='ANGLE',angle_limit=math.radians(o['ang']),harden_normals=False)
        for p in o.data.polygons:p.use_smooth=True
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
        if o['liso']:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
        if o['bev']>0:aplica(o,'WEIGHTED_NORMAL',keep_sharp=True)
        uv=o.data.uv_layers.new(name='UVMap').data
        for p in o.data.polygons:
            N=p.normal
            for l in p.loop_indices:
                x,y,z=o.data.vertices[o.data.loops[l].vertex_index].co
                if abs(N.x)>max(abs(N.y)*.9,abs(N.z)*.75):r=0 if N.x<0 else 640;px,py=((1.98-y)/4 if N.x<0 else (y+2.02)/4)*2048,r+(1.45-z)/1.3*640
                elif N.z>abs(N.y)*.62:px,py=(1.98-y)/4*2048,1280+(.9-x)/1.8*768
                elif N.y>0:px,py=(.9-x)/1.8*1024,2048+(1.05-z)/.9*512
                else:px,py=1024+(x+.9)/1.8*1024,2048+(1.45-z)/1.3*512
                uv[l].uv=(px/2048,1-py/2560)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=n;o.data.name=n
    if mov:o.location=mov
    return o
r=[o for o in OBJ if o not in VOL and o not in RUE];pil=[o for o in r if o.name.split('.')[0] in('torsop','cascop','visorp','viserap','piernap')];br=[o for o in r if o.name.split('.')[0] in('brazop','mano')]
une([o for o in r if o not in pil and o not in br],'auto');une(pil,'piloto');une(br,'brazos');v=une(VOL,'volante');v.location=VO;v.rotation_euler=(math.radians(-22),0,0);une(RUE,'rueda')
for o in bpy.data.objects:print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions])
bpy.ops.export_scene.gltf(filepath='src/data/auto.glb',export_format='GLB',export_yup=True,export_apply=False,export_normals=True,export_texcoords=True,export_animations=False)
