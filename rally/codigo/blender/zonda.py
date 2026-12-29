"""Coupe de rally de los 80, motor central. Carroceria: una sola piel con curvas suaves; los vidrios y los pasarruedas se recortan con la textura."""
import sys,os;sys.path.insert(0,os.path.dirname(__file__));from base import *
import numpy as np
from mathutils.bvhtree import BVHTree
for a in [('lente',(.9,.9,.9),.05),('reflector',(.9,.9,.9),.1,1),('forro',(.05,.05,.05),.9),('piel',(.8,.8,.8),.3),('cromo',(.8,.8,.8),.1,1),('foco',(1,1,.9),.2),('azul',(.02,.05,.2),.35),('rojop',(.4,.02,.02),.6),('plastico',(.03,.03,.03),.55),('caucho',(.02,.02,.02),.8)]:mat(*a)
def pch(X,Y):
    X,Y=np.array(X,float),np.array(Y,float);h=np.diff(X);d=np.diff(Y)/h;m=np.zeros(len(X));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0:w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(x):
        x=min(max(x,X[0]),X[-1]);i=min(max(np.searchsorted(X,x)-1,0),len(h)-1);t=(x-X[i])/h[i];return float((1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h[i]*m[i+1])
    return f
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
T=lambda *p:pch([a for a,b in p],[b for a,b in p])
# rieles: y de atras (-1.88) a adelante (1.92)
xs1=T((-1.88,.70),(-1.7,.78),(-1.36,.80),(-.8,.80),(.6,.80),(1.13,.80),(1.6,.77),(1.80,.73),(1.92,.68))
zb=T((-1.88,.30),(-1.72,.20),(-1.3,.165),(1.4,.165),(1.75,.175),(1.92,.19))
xm=T((-1.88,.775),(-1.7,.825),(-1.36,.845),(-.6,.845),(.5,.84),(1.13,.835),(1.6,.805),(1.80,.775),(1.92,.725))
zm=T((-1.88,.49),(0,.465),(1.92,.46))
xh=T((-1.88,.745),(-1.7,.785),(-1.36,.80),(-.6,.79),(.5,.775),(1.13,.755),(1.6,.72),(1.80,.69),(1.92,.65))
zh=T((-1.88,.865),(-1.4,.87),(-.8,.845),(0,.815),(.55,.808),(1.13,.765),(1.6,.69),(1.92,.625))
xg=T((-1.88,.67),(-1.4,.72),(-.6,.725),(.3,.70),(.56,.665),(.72,.60),(1.13,.57),(1.92,.50))
zg=T((-1.88,.895),(-1.4,.905),(-.6,.885),(.3,.855),(.58,.838),(1.13,.785),(1.6,.71),(1.92,.638))
xr=T((-1.88,.53),(-1.5,.545),(-.9,.535),(-.45,.53),(-.05,.52),(.25,.545),(.52,.575),(.68,.46),(1.13,.42),(1.92,.38))
zr=T((-1.88,.915),(-1.6,.965),(-1.2,1.055),(-.8,1.15),(-.55,1.195),(-.3,1.205),(-.08,1.19),(.1,1.115),(.30,1.005),(.50,.888),(.60,.845),(.72,.828),(1.13,.795),(1.6,.72),(1.92,.645))
zc=T((-1.88,.925),(-1.6,.975),(-1.2,1.07),(-.8,1.175),(-.55,1.228),(-.3,1.24),(-.02,1.228),(.14,1.165),(.34,1.055),(.55,.93),(.66,.864),(.74,.843),(1.13,.812),(1.6,.735),(1.92,.655))
def bul(y,z):
    r=0
    for yw,a in((1.13,.078),(-1.36,.092)):r=max(r,a*ss(.64,.40,abs(y-yw))*ss(.90,.66,z)*ss(.10,.30,z+.12))
    return r
NR=5
def seccion(y):
    """mitad derecha: piso->techo. devuelve puntos y zona (0 piso,1 lado,2 arriba)"""
    P=[(0,zb(y)),(xs1(y),zb(y)),(xm(y),zm(y)),(xh(y),zh(y)),(xg(y),zg(y)),(xr(y),zr(y)),(0,zc(y))];rad=[0,.04,.045,.026,.022,.07,0];nin=[2,5,6,2,7,8];blg=[0,.012,.012,.0,.016,.012]
    P=[np.array(p) for p in P];o=[];z=[];ent=P[0]
    for i in range(6):
        a,b=P[i],P[i+1];d=b-a;L=np.hypot(*d);u=d/L;r1=min(rad[i+1],.45*L,.45*np.hypot(*(P[i+2]-b)) if i<5 else 9);fin=b-u*r1;n=np.array([u[1],-u[0]]);
        for k in range(nin[i]):
            t=k/nin[i];q=ent+(fin-ent)*t;tt=np.dot(q-a,u)/L;o.append(q+n*blg[i]*4*tt*(1-tt));z.append(0 if i==0 else 1 if i<5 else 2)
        if i<5:
            v=(P[i+2]-b);v=v/np.hypot(*v);s=b+v*r1;tb=np.dot(fin-a,u)/L;fb=fin+n*blg[i]*4*tb*(1-tb);L2=np.hypot(*(P[i+2]-b));t2=r1/L2;n2=np.array([v[1],-v[0]]);sb=s+n2*blg[i+1]*4*t2*(1-t2)
            for k in range(NR):
                t=k/NR;o.append((1-t)**2*fb+2*t*(1-t)*b+t*t*sb);z.append(0 if i==0 and k<1 else 1 if i<4 or k<2 else 2)
            ent=s
        else:o.append(b);z.append(2)
    # la entrada de cada tramo ya incluye la panza
    return o,z
def deforma(x,y,z):
    f=ss(1.35,1.92,y);b=ss(-1.45,-1.88,y);yy=y-f*(.085*(x/.8)**2+.02*(x/.8)**6+(z-.43)*.10*(1 if z>.43 else -.12))+b*(.05*(x/.8)**2-.02*(x/.8)**6+(z-.5)*-.10)
    return x,yy,z
YS=sorted(set([round(v,4) for v in list(np.linspace(-1.80,1.80,66))+list(np.linspace(.42,.80,14))+list(np.linspace(-.1,.42,12))+list(np.linspace(.75,1.5,16))+list(np.linspace(-1.74,-.98,18))+[-1.88,-1.876,-1.866,-1.85,-1.83,1.83,1.86,1.885,1.903,1.914,1.92]]))
YS=[y for i,y in enumerate(YS) if i==0 or y-YS[i-1]>.003]
SEC=[];ZON=None
for y in YS:
    o,ZON=seccion(y);e=max(0,(y-1.86)/.06,(-1.835-y)/.045);e=min(e,1);k=1-math.sqrt(max(0,1-e*e));q=[]
    for x,z in o:
        if x>.3:x+=bul(y,z)
        cz=.52;x=x-k*.035*min(1,x/.3);z=z+(cz-z)*k*.085
        q.append(deforma(x,y,z))
    SEC.append(q)
NP=len(SEC[0])
def xlado(y,z):
    i=min(range(len(YS)),key=lambda i:abs(YS[i]-y));q=[p for p,s in zip(SEC[i],ZON) if s==1];zz=[p[2] for p in q];return float(np.interp(z,zz,[p[0] for p in q]))
def zarriba(x,y):
    i=min(range(len(YS)),key=lambda i:abs(YS[i]-y));q=[p for p,s in zip(SEC[i],ZON)][-30:][::-1];return float(np.interp(abs(x),[p[0] for p in q],[p[2] for p in q]))
def uvl(x,y,z,zona,lado):
    if zona==1:return (((1.98-y)/4*2048,(1.45-z)/1.3*640) if lado<0 else ((y+2.02)/4*2048,640+(1.45-z)/1.3*640))
    if zona==2:return ((1.98-y)/4*2048,1280+(.9-x)/1.8*768)
    if zona==3:return ((.9-x)/1.8*1024,2048+(1.05-z)/.9*512)
    return (1024+(x+.9)/1.8*1024,2048+(1.45-z)/1.3*512)
def piel(nombre,m,dentro=0):
    vs=[];fs=[];uv=[];idx={}
    def v(i,j,s):
        k=(i,j,s if j<NP-1 and j>0 else 1)
        if k not in idx:
            x,y,z=SEC[i][j]
            if dentro:x-=dentro*min(1,x/.2);z-=dentro*(1 if ZON[j]==2 else .2)
            idx[k]=len(vs);vs.append((k[2]*x,y,z))
        return idx[k]
    for i in range(len(YS)-1):
        for j in range(NP-1):
            zo=ZON[j]
            if zo==0 and (min(abs((YS[i]+YS[i+1])/2-w) for w in EJ)<.42 or j<3):continue
            if dentro and (zo==0 or YS[i]<-.98 or YS[i]>.60 and zo==2 or YS[i]>.7):continue
            for s in(-1,1):
                f=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if (s<0)!=bool(dentro):f=f[::-1]
                fs.append([v(a,b,s) for a,b in f]);uv.append([uvl(s*SEC[a][b][0],SEC[a][b][1],SEC[a][b][2],max(zo,1),s) for a,b in f])
    if not dentro:
        for i,zo in((len(YS)-1,3),(0,4)):
            M=26
            for j in range(3,NP-1):
                def p(j,k):
                    x,y,z=SEC[i][j];t=k/M*2-1;xx=x*t;q=.085*((xx/.8)**2-(x/.8)**2)+.02*((xx/.8)**6-(x/.8)**6);yy=y-q if zo==3 else y+q*.55;return xx,yy,z
                for k in range(M):
                    L=[p(j,k),p(j,k+1),p(j+1,k+1),p(j+1,k)];
                    if zo==3:L=L[::-1]
                    n=len(vs);vs.extend(L);fs.append([n,n+1,n+2,n+3]);uv.append([uvl(*c,zo,0) for c in L])
    me=bpy.data.meshes.new(nombre);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o);me.materials.append(mat(m));u=me.uv_layers.new(name='UVMap').data;n=0
    for p,q in zip(me.polygons,uv):
        for l,(a,b) in zip(p.loop_indices,q):u[l].uv=(a/2048,1-b/2560)
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004);b.to_mesh(me);b.free();o['bev']=0;o['seg']=0;o['ang']=0;o['liso']=True;o['uv']=1;OBJ.append(o);return o
cuerpo=piel('cuerpo','piel');piel('forro','forro',.018)
vid=piel('vidrio','vidrio',.004)
# el vidrio mira hacia afuera
b=bmesh.new();b.from_mesh(vid.data);bmesh.ops.reverse_faces(b,faces=b.faces)
bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median().z<.80 or f.calc_center_median().y<-1.75 or f.calc_center_median().y>.70],context='FACES');b.to_mesh(vid.data);b.free()
# vidrio trasero: persiana oscura
# ---------- pasarruedas: labio y tunel
for yw,rr in((EJ[0],.372),(EJ[1],.380)):
    for s in(-1,1):
        S=[];S2=[]
        for i in range(37):
            a=math.radians(-25+230*i/36);co,si=math.cos(a),math.sin(a);f=lambda r,dx:(s*(xlado(yw+r*co,.325+r*si)+dx),yw+r*co,.325+r*si);S.append([f(rr+.012,-.002),f(rr+.004,.006),f(rr-.006,.005),f(rr-.010,-.006),f(rr-.008,-.035)]);x0=xlado(yw+rr*co,.325+rr*si)-.01;S2.append([(s*x0,yw+(rr+.012)*co,.325+(rr+.012)*si),(s*.52,yw+(rr+.012)*co,.325+(rr+.012)*si)])
        loft('labio',S,'pintura',cerrada=False,tapas=False);loft('tunel',S2,'plastico',cerrada=False,tapas=False)
        nuevo('fondo',[(s*.52,yw+.40*math.cos(q),.325+.40*math.sin(q)) for q in[2*PI*k/20 for k in range(20)]],[tuple(range(20))],'plastico')
_n=14;_m=40;nuevo('piso',[(-.62+1.24*i/_n,-1.8+3.58*j/_m,.166) for j in range(_m+1) for i in range(_n+1)],[(j*(_n+1)+i,(j+1)*(_n+1)+i,(j+1)*(_n+1)+i+1,j*(_n+1)+i+1) for j in range(_m) for i in range(_n)],'plastico')
# ---------- frente: faros dobles hundidos, parrilla, trompa
yf=lambda x,z:1.92-(.085*(x/.8)**2+.02*(x/.8)**6+(z-.43)*.10*(1 if z>.43 else -.12))
def optica(x,y,z,r,aro='plastico',ribs=0,prof=.05):
    torno('cuenco',[(-prof,.012),(-prof*.95,r*.35),(-prof*.62,r*.72),(-.004,r*.97)],'reflector',(x,y,z),'y',30);torno('bulbo',[(-prof,0),(-prof*.35,.010),(-prof*.3,0)],'foco',(x,y,z),'y',12)
    torno('lente',[(.012,0),(.0105,r*.45),(.006,r*.8),(-.001,r*.98)],'lente',(x,y,z),'y',30);torno('aro',[(-.02,r*.97),(.004,r*.97),(.009,r*1.02),(.006,r*1.09),(-.02,r*1.11)],aro,(x,y,z),'y',34)
for s in(-1,1):
    for x,r in((.545,.072),(.385,.064)):optica(s*x,yf(x,.565)+.004,.565,r,'cromo')
    loft('giro',[[(s*x,yf(x,.44)+dy,z) for dy,z in((-.02,.425),(.008,.428),(.008,.462),(-.02,.465))] for x in(.47,.53,.60)],'naranja',bev=.004)
    tubo('gancho',[(s*.30,1.90,.235),(s*.30,1.955,.235),(s*.30,1.96,.262),(s*.30,1.905,.265)],.008,'rojop',8)
for i in range(6):
    z=.512+i*.021;loft('lama',[[(x,yf(x,z)+dy,z+dz) for dy,dz in((-.012,-.002),(.004,-.003),(.004,.002),(-.012,.002))] for x in np.linspace(-.29,.29,9)],'plastico',bev=0)
loft('marco',[[(x,yf(x,z)+dy,z+dz) for dy,dz in((-.01,-.004),(.009,-.004),(.009,.004),(-.01,.004))] for x,z in((-.30,.565),(-.29,.635),(-.05,.64),(0,.60),(.05,.64),(.29,.635),(.30,.565),(.29,.50),(0,.495),(-.29,.50),(-.30,.565))],'cromo',bev=0)
S=[]
for x in np.linspace(-.74,.74,17):y=yf(x*.94,.2);S.append([(x,y-.06,.150),(x,y+.055,.150),(x,y+.062,.158),(x,y+.055,.166),(x,y-.06,.180)])
loft('labio_d',S,'plastico')
# barral de cuatro largos
S=[]
for x,h in((-.50,.6),(-.485,.85),(-.45,1),(-.2,1.03),(0,1.04),(.2,1.03),(.45,1),(.485,.85),(.50,.6)):
    zc0=.685;S.append([(x,1.80+dy,zc0+dz*h) for dy,dz in((.085,-.055),(.105,.0),(.10,.085),(.075,.108),(.02,.112),(-.10,.075),(-.21,.012),(-.21,-.02))])
loft('barral',S,'pintura',ang=30,bev=.004)
for i in range(4):x=-.348+i*.232;optica(x,1.905,.708,.088,'plastico',prof=.06)
# ---------- capo: rejillas en relieve
def persiana(x0,x1,y0,y1,n,m='plastico'):
    for i in range(n):
        y=y0+(y1-y0)*(i+.5)/n;d=(y1-y0)/n*.42;S=[]
        for x in np.linspace(x0,x1,5):z=zarriba(x,y);S.append([(x,y-d,z+.001),(x,y-d*.2,z+.010),(x,y+d,z+.003),(x,y+d,z-.004)])
        loft('pers',S,m,ang=30)
for x0,x1 in((-.46,-.18),(-.14,.14),(.18,.46)):persiana(x0,x1,.80,.89,4)
for s in(-1,1):
    for y in(1.52,.98):caja('traba',s*.40-.012,s*.40+.012,y-.022,y+.022,zarriba(.4,y)-.003,zarriba(.4,y)+.006,'cromo',.003)
# limpiaparabrisas
for x in(-.36,.22):
    a=V((x,.68,.868));P=[a]
    for t in(.35,.7,1):px=x+.42*t;py=.70-.10*t;P.append(V((px,py,zarriba(px,py)+.016)))
    tubo('limp',P,.0055,'plastico',6);tubo('goma_l',[V((x+.10,.665,zarriba(x+.1,.665)+.008)),V((x+.27,.625,zarriba(x+.27,.625)+.008)),V((x+.44,.585,zarriba(x+.44,.585)+.008))],.004,'caucho',5)
# ---------- techo: toma, antena
S=[]
for y,h,w in((-.16,.050,.11),(-.18,.058,.118),(-.30,.05,.115),(-.44,.004,.10)):z=zarriba(0,y);S.append([(x*w,y,z-.004+h*q) for x,q in((-1,0),(-.93,.75),(-.75,1),(0,1.06),(.75,1),(.93,.75),(1,0))])
loft('toma_techo',S,'pintura',cerrada=False,tapas=False,ang=30);z=zarriba(0,-.16);nuevo('boca',[(-.10,-.166,z),(.10,-.166,z),(.085,-.166,z+.045),(-.085,-.166,z+.045)],[(0,1,2,3)],'negro')
tubo('antena',[(.25,-.75,1.17),(.25,-.80,1.32),(.25,-.88,1.52)],.003,'plastico',5)
# ---------- lateral: espejos, manijas, tapa de nafta, canaletas
for s in(-1,1):
    S=[]
    for a,k in((0,.55),(.02,.86),(.06,1),(.11,1),(.135,.85),(.147,.5)):S.append([(s*(.745+a),.355+.048*k*math.cos(q)*(1 if math.cos(q)<0 else 1.5),.925+.048*k*math.sin(q)) for q in[2*PI*i/16 for i in range(16)]])
    loft('espejo',S,'pintura');caja('luna',s*.812-.045,s*.812+.045,.300,.306,.888,.962,'cromo',.008);tubo('brazo',[(s*.70,.38,.86),(s*.76,.365,.90)],.012,'plastico',8)
    x=xlado(-.40,.765);caja('manija',s*x-.006,s*x+.007,-.46,-.33,.745,.785,'plastico',.004);loft('tirador',[[(s*(x+.006+d),y,.765+dz) for d,dz in((0,-.010),(.012,-.007),(.012,.007),(0,.010))] for y in(-.45,-.43,-.36,-.34)],'cromo',bev=.002)
    if s>0:
        x=xlado(-.80,.80);torno('tapa',[(.012,0),(.013,.030),(.010,.042),(-.01,.045)],'cromo',(x,-.80,.80),'x',26)
    # toma lateral trasera
    for i in range(5):
        z=.905+i*.030;pass
    tubo('burlete',[(s*(xlado(y,.80)+.0),y,zh(y)+.012) for y in np.linspace(-.52,.52,9)],.0045,'caucho',6)
    for y,c in((.655,0),(-.95,0)):
        S=[[(s*(x+q),y+d,z) for q,d in((0,0),(.004,.012),(.002,-.03))] for x,z in((.70,.05),(.90,.05),(.90,.30),(.72,.30))]
        w=.84 if y>0 else .855;caja('barrero',s*w-.115,s*w+.115,y,y+.006,.045,.30,'rojop',.003)
# ---------- aleron trasero alto
S=[]
for x in np.linspace(-.70,.70,11):S.append([(x,-1.62+dy,1.150+dz) for dy,dz in((.02,-.006),(.025,.004),(-.02,.018),(-.12,.030),(-.235,.052),(-.25,.050),(-.24,.040),(-.12,.012))])
loft('aleron',S,'pintura',ang=40)
for s in(-1,1):
    S=[[(s*(.70+a),y,z) for y,z in((-1.52,1.02),(-1.55,1.215),(-1.60,1.235),(-1.86,1.250),(-1.90,1.225),(-1.88,1.09),(-1.82,1.03))] for a in(0,.014)];loft('placa',S,'azul',bev=.003,ang=50)
    S=[[(s*.36+dx,y,z) for dx in(-.009,.009) for y,z in(((q,h),) if 0 else ((q,h),))] for q,h in()]
    nuevo('pie',[(s*.40+d,y,z) for d in(-.008,.008) for y,z in((-1.56,.97),(-1.60,1.165),(-1.76,1.17),(-1.80,.92))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'plastico',.002)
# ---------- cola: panel negro, luces redondas, escape, difusor
yt=lambda x,z:-1.892+.047*(x/.8)**2-(z-.5)*.10
for s in(-1,1):
    for x,m,r in((.58,'rojo',.060),(.445,'rojo',.052)):
        torno('luz',[(-.018,0),(-.0165,r*.45),(-.011,r*.8),(.004,r)],m,(s*x,yt(x,.70)-.004,.70),'y',26)
for s in(-1,1):
    for x,r in((.58,.060),(.445,.052)):torno('aro',[(-.012,r*.98),(-.012,r*1.08),(.012,r*1.12)],'cromo',(s*x,yt(x,.70)-.003,.70),'y',28)
    caja('luz_n',s*.70-.028,s*.70+.028,yt(.7,.7)-.012,yt(.7,.7)+.02,.652,.748,'naranja',.006)
for i in range(7):
    z=.795+i*.0125
for s in(-1,1):
    for i in range(9):x=s*(.33+i*.032);caja('ran',x-.006,x+.006,yt(x,.57)-.004,yt(x,.57)+.01,.525,.60,'plastico',.002)
for x in(-.33,-.25):torno('escape',[(.10,.0),(.10,.030),(-.05,.030),(-.056,.033),(-.05,.036),(.12,.036)],'cromo',(x,-1.90,.345),'y',22)
tubo('silenc',[(-.20,-1.83,.36),(.15,-1.84,.37),(.40,-1.82,.35)],.055,'metal',16);tubo('silenc',[(-.42,-1.80,.36),(-.20,-1.83,.36)],.032,'metal',12)
for i in range(5):x=-.40+i*.20;nuevo('aleta',[(x+d,y,z) for d in(-.004,.004) for y,z in((-1.55,.16),(-1.88,.18),(-1.90,.27),(-1.6,.25))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'plastico')
tubo('gancho',[(.55,-1.86,.33),(.55,-1.93,.33),(.55,-1.93,.36),(.55,-1.86,.365)],.008,'rojop',8)
# motor visible detras
caja('motor',-.28,.28,-1.45,-.95,.45,.86,'metal',.03);[tubo('admision',[(-.2+i*.13,-1.05,.86),(-.2+i*.13,-1.15,.92),(-.2+i*.13,-1.35,.90)],.028,'cromo',10) for i in range(4)];tubo('barra',[(-.55,-.95,1.05),(.5,-1.55,.80)],.016,'jaula');tubo('barra',[(.55,-.95,1.05),(-.5,-1.55,.80)],.016,'jaula')
# ---------- interior comun, ajustado a esta cabina mas baja
n0=len(OBJ);VO=interior();VOL=volante();INT=[o for o in OBJ[n0:] if o not in VOL]
def baja(p):
    x,y,z=p;t=ss(.75,1.25,z);z2=.17+(z-.17)*.885;y2=y+.02;return(x*(1-.085*t),y2 if y2>-.92 else -.92+(y2+.92)*.12,z2)
for o in INT:
    for v in o.data.vertices:v.co=baja(v.co)
VO=V(baja(VO))
nuevo('mampara',[(-.66,-.91,.3),(.66,-.91,.3),(.62,-.91,.86),(.47,-.93,1.08),(-.47,-.93,1.08),(-.62,-.91,.86)],[(0,1,2,3,4,5)],'interior')
# ---------- rueda: llanta con doce agujeros
n0=len(OBJ);R=.325
torno('g',[(-.10,.200),(-.112,.225),(-.118,.262),(-.114,.292),(-.102,.309),(-.088,.315),(.088,.315),(.102,.309),(.114,.292),(.118,.262),(.112,.225),(.10,.200)],'goma',seg=56)
for i in range(34):
    a=2*PI*i/34
    for x0,x1,da,sk in((-.108,-.064,0,.02),(-.054,-.004,.5,-.03),(.004,.054,0,.03),(.064,.108,.5,-.02)):
        b=a+da*2*PI/34;w=.066;v=[(x,r*math.cos(b+d+sk*k),r*math.sin(b+d+sk*k)) for k,x in((-1,x0),(1,x1)) for d in(-w,w) for r in(.309,R)];nuevo('g',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3)],'goma')
torno('l',[(-.10,.196),(-.104,.206),(-.09,.200),(.055,.190),(.088,.196),(.100,.207),(.103,.200),(.094,.190),(.070,.182),(.052,.178)],'llanta',seg=56)
prof=lambda r:.052+.020*ss(.178,.12,r)-.014*ss(.10,.06,r)
def sectores(n,rh,rc,r0,r1,m):
    vs=[];fs=[];K=24
    for i in range(n):
        am=2*PI*(i+.5)/n;o=len(vs)
        for ring in range(4):
            for k in range(K):
                q=2*PI*k/K;c,s=math.cos(q),math.sin(q);hx,hy=rc+rh*c,rh*s
                # borde del sector en esa direccion
                d=1/max(abs(c)/(((r1-rc) if c>0 else (rc-r0))),abs(s)/(math.tan(PI/n)*rc)+1e-9);br=rc+d*c;ba=d*s/rc
                t=ring/3 if ring<3 else 1;ang=math.atan2(hy,hx);rad=math.hypot(hx,hy);r=rad+(br-rad)*t;a=ang+(ba-ang)*t;x=prof(r)-(.0 if ring else 0);vs.append((x,r*math.cos(am+a),r*math.sin(am+a)))
        for k in range(K):
            q=2*PI*k/K;hx,hy=rc+rh*.93*math.cos(q),rh*.93*math.sin(q);rad=math.hypot(hx,hy);a=math.atan2(hy,hx);vs.append((prof(rad)-.016,rad*math.cos(am+a),rad*math.sin(am+a)))
        for ring in range(3):
            for k in range(K):a=o+ring*K+k;b=o+ring*K+(k+1)%K;fs.append((a,b,b+K,a+K))
        for k in range(K):a=o+k;b=o+(k+1)%K;fs.append((b,a,o+4*K+k,o+4*K+(k+1)%K))
    return nuevo('l',vs,fs,m)
sectores(12,.0205,.142,.095,.180,'llanta')
torno('l',[(.058,.096),(.060,.080),(.050,.060),(.056,.040),(.070,.034),(.072,.0)],'llanta',seg=30);torno('d',[(-.01,.05),(-.01,.150),(.006,.150),(.006,.05)],'metal',seg=36);caja('d',-.03,.03,.07,.145,-.13,-.02,'rojop',.01)
for i in range(5):
    a=2*PI*i/5;torno('t',[(.076,0),(.075,.0075),(.056,.0095)],'cromo',(0,.054*math.cos(a),.054*math.sin(a)),'x',6)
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
        if o.get('uv'):continue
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
def limpia(o):
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.triangulate(b,faces=b.faces);b.to_mesh(o.data);b.free()
def sombra(objs,rue):
    # oclusion por vertice: cuanta luz del cielo llega a cada punto
    rng=np.random.default_rng(3);D=[];
    while len(D)<44:
        d=rng.normal(size=3);d/=np.linalg.norm(d);D.append(V(d))
    def arbol(L,suelo):
        vs,fs=[],[]
        for o in L:
            if o.data.materials[0].name in('vidrio','lente'):continue
            n=len(vs);vs+=[o.matrix_world@v.co for v in o.data.vertices];fs+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
        if suelo:n=len(vs);vs+=[V((-9,-9,0)),V((9,-9,0)),V((9,9,0)),V((-9,9,0))];fs.append((n,n+1,n+2,n+3))
        return BVHTree.FromPolygons(vs,fs)
    for L,s in((objs,1),(rue,0)):
        A=arbol(L,s)
        for o in L:
            c=o.data.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT');inv=-1 if o.name.startswith('forro') else 1
            for i,v in enumerate(o.data.vertices):
                n=v.normal;k=t=0;p=v.co+n*.004
                for d in D:
                    q=d if d.dot(n)>0 else -d;w=q.dot(n)
                    if w<.05:continue
                    h=A.ray_cast(p+q*.003,q,1.1);t+=w
                    k+=w*(1 if h[0] is None else min(1,h[3]/1.1)**.7*.8+.08*(h[0].z<.001))
                a=k/t if t else 1;c.data[i].color=(a,a,a,1)
r=[o for o in OBJ if o not in VOL and o not in RUE];pil=[o for o in r if o.name.split('.')[0] in('torsop','cascop','visorp','viserap','piernap')];br=[o for o in r if o.name.split('.')[0] in('brazop','mano')]
sombra([o for o in OBJ if o not in RUE and o not in VOL],RUE)
une([o for o in r if o not in pil and o not in br],'auto');une(pil,'piloto');une(br,'brazos');v=une(VOL,'volante');v.location=VO;v.rotation_euler=(math.radians(-22),0,0);une(RUE,'rueda')
for o in bpy.data.objects:print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions])
bpy.ops.export_scene.gltf(filepath='src/data/zonda.glb',export_format='GLB',export_yup=True,export_apply=False,export_normals=True,export_texcoords=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Col')
