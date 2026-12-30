"""Generador de autos: ficha -> modelo compacto (src/data/autos/ID.bin) y mapa de piezas (ID.json). uso: python3 blender/coche.py ID"""
import sys,os,json,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from base import *
import base,numpy as np
from mathutils.bvhtree import BVHTree
from fichas import C as FI
ID=sys.argv[1];F=FI[ID];IMP=ATL=None
if 'src' in F:
    import importa;IMP,ATL=importa.completa(F);print({k:(round(v,2) if isinstance(v,float) else v) for k,v in F.items() if k in('L','W','H','cow','fr','rr','bas','cin','tec','lat','ej','R')})
for a in [('lente',(.9,.9,.9),.05),('reflector',(.9,.9,.9),.1,1),('forro',(.05,.05,.05),.9),('piel',(.8,.8,.8),.3),('cromo',(.8,.8,.8),.1,1),('foco',(1,1,.9),.2),('azul',(.02,.05,.2),.35),('rojop',(.4,.02,.02),.6),('plastico',(.03,.03,.03),.55),('caucho',(.02,.02,.02),.8)]:mat(*a)
E_=max(1,F['L']/3.80,F['W']/1.72,max(z for _,z in F['cen'])/1.40);K=1/E_
wb=F['ej'][1]-F['ej'][0];nose=(F['ej'][0]+wb*(1-F['cg']))      # y=0 en el centro de masa
Y=lambda t:(nose-t)*K
def pch(P):
    P=sorted(P);X=np.array([p[0] for p in P],float);Yv=np.array([p[1] for p in P],float);h=np.diff(X);d=np.diff(Yv)/h;m=np.zeros(len(X));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0:w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(x):
        x=min(max(x,X[0]),X[-1]);i=min(max(int(np.searchsorted(X,x))-1,0),len(h)-1);t=(x-X[i])/h[i];return float((1+2*t)*(1-t)**2*Yv[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*Yv[i+1]+t*t*(t-1)*h[i]*m[i+1])
    return f
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1));mix=lambda a,b,t:a+(b-a)*t
P=lambda L:pch([(Y(t),z*K) for t,z in L])
y1,y0=Y(0),Y(F['L']);W=F['W']/2*K;R=F['R']*K;EJ=[Y(F['ej'][0]),Y(F['ej'][1])];cen=P(F['cen']);cin=P(F['cin']);gua=P(F['gua']);yc,yf,yr,yb=(Y(F[k]) for k in('cow','fr','rr','bas'));tec=F['tec']*K;zw=R
an=pch([(y0,W-.07*K),(y0+.18*K,W-.025*K),(EJ[1],W-.006),(0,W-.012),(EJ[0],W-.01),(y1-.30*K,W-.035*K),(y1-.08*K,W-.075*K),(y1,W-.12*K)])
cab=lambda y:ss(yc+.10*K,yc-.06*K,y)*ss(yb-.16*K,yb+.10*K,y)
def rails(y):
    w=an(y);c=cab(y);zc=cen(y);ed=zc+gua(y);zg=mix(ed-.022*K,cin(y),c);zh=zg-mix(.045,.055,c)*K;xh=w-.028*K;xg=w-mix(.15,.085,c)*K
    # riel del techo: parante, techo, luneta; afuera de la cabina corre por el capo
    g=xg-.05*K;k=ss(yc-.04*K,yf,y) if y>yf else ss(yb+.02*K,yr,y) if y<yr else 1
    xin=mix(g,tec,k);cr=mix(.022,.042,k)*K;zin=max(zc-cr,zg+.012*K);xo=w*.60;zo=zc+gua(y)*.45-.008*K
    return w,zh,xh,zg,xg,mix(xo,xin,c),mix(zo,zin,c),zc
zbt=pch([(y0,.30*K),(y0+.18*K,.20*K),(EJ[1]+.1,.165*K),(EJ[0],.165*K),(y1-.15*K,.18*K),(y1,.20*K)])
fl=F['fl']
def bul(y,z):
    r=0
    for yw,a in zip(EJ,fl):r=max(r,a*K*ss(R*1.95,R*1.2,abs(y-yw))*ss(R*2.75,R*2.05,z)*ss(.02,.16,z))
    return r
NR=5;NIN=[2,5,6,2,8,9]
def seccion(y):
    w,zh,xh,zg,xg,xr,zr,zc=rails(y);zb=zbt(y);zm=mix(zb,zh,.46)
    PT=[(0,zb),(w-.045*K,zb),(w,zm),(xh,zh),(xg,zg),(xr,zr),(0,zc)];rad=[0,.04,.05,.028,.022,.07,0];blg=[0,.012,.010,.0,.014,.012];o=[];z=[];PT=[np.array(p) for p in PT];ent=PT[0]
    for i in range(6):
        a,b=PT[i],PT[i+1];d=b-a;L=max(np.hypot(*d),1e-6);u=d/L;L2=max(np.hypot(*(PT[i+2]-b)),1e-6) if i<5 else 9;r1=min(rad[i+1]*K,.45*L,.45*L2);fin=b-u*r1;n=np.array([u[1],-u[0]])
        for k in range(NIN[i]):
            t=k/NIN[i];q=ent+(fin-ent)*t;tt=np.dot(q-a,u)/L;o.append(q+n*blg[i]*K*4*tt*(1-tt));z.append(0 if i==0 else 1 if i<5 else 2)
        if i<5:
            v=(PT[i+2]-b)/L2;s=b+v*r1;tb=np.dot(fin-a,u)/L;fb=fin+n*blg[i]*K*4*tb*(1-tb);t2=r1/L2;n2=np.array([v[1],-v[0]]);sb=s+n2*blg[i+1]*K*4*t2*(1-t2)
            for k in range(NR):t=k/NR;o.append((1-t)**2*fb+2*t*(1-t)*b+t*t*sb);z.append(0 if i==0 and k<1 else 1 if i<4 or k<2 else 2)
            ent=s
        else:o.append(b);z.append(2)
    return o,z
pf_,pt_=F['plan'];sf,st=F['frente']
def curF(x):q=abs(x)/W;return K*(pf_*(.62*q*q+.38*q**6))
def curT(x):q=abs(x)/W;return K*(pt_*(.7*q*q+.3*q**6))
def deforma(x,y,z):
    f=ss(y1-.75*K,y1,y);b=ss(y0+.55*K,y0,y);zt=cen(y1);return x,y-f*(curF(x)+(z-.42*K)*sf*(1 if z>.42*K else -.4))+b*(curT(x)+(z-.5*K)*st*(-1)*-1),z
S=set(np.linspace(y0+.09*K,y1-.09*K,74))
for a,b,n in((yf-.05,yc+.12*K,20),(yb-.10*K,yr+.05,20),(y1-.55*K,y1-.09*K,10),(y0+.08*K,y0+.4*K,9)):S|=set(np.linspace(a,b,n))
for yw in EJ:S|=set(np.linspace(yw-R*1.3,yw+R*1.3,24))
S|={y0,y0+.004,y0+.013,y0+.028,y0+.048,y1-.045,y1-.026,y1-.012,y1-.004,y1};S=sorted(y for y in S if y0<=y<=y1);YS=[]
for y in S:
    if not YS or y-YS[-1]>.0032 or y==y1:YS.append(float(y))
SEC=[]
for y in YS:
    o,ZON=seccion(y);e=min(1,max(0,(y-(y1-.05))/.05,(y0+.045-y)/.045));k=1-math.sqrt(max(0,1-e*e));q=[]
    for x,z in o:
        if x>.3*K:x+=bul(y,z)
        cz=.52*K;q.append(deforma(x-k*.035*min(1,x/.3),y,z+(cz-z)*k*.085))
    SEC.append(q)
NP=len(SEC[0]);YA=np.array(YS)
ix=lambda y:int(np.argmin(np.abs(YA-y)))
def xlado(y,z):q=[p for p,s in zip(SEC[ix(y)],ZON) if s==1];return float(np.interp(z,[p[2] for p in q],[p[0] for p in q]))
def zarr(x,y):q=[p for p,s in zip(SEC[ix(y)],ZON) if s==2 or p[2]>rails(y)[3]-.004][::-1];q=sorted(q,key=lambda p:p[0]);return float(np.interp(abs(x),[p[0] for p in q],[p[2] for p in q]))
def uvl(x,y,z,zona,lado):
    if zona!=2:z=max(z,.158) # abajo de todo repite el borde: sino toma pintura de la zona vecina
    if zona==1:return (((1.98-y)/4*2048,(1.45-z)/1.3*640) if lado<0 else ((y+2.02)/4*2048,640+(1.45-z)/1.3*640))
    if zona==2:return ((1.98-y)/4*2048,1280+(.9-x)/1.8*768)
    if zona==3:return ((.9-x)/1.8*1024,2048+(1.05-z)/.9*512)
    return (1024+(x+.9)/1.8*1024,2048+(1.45-z)/1.3*512)
def piel(nombre,m,dentro=0):
    vs=[];fs=[];uv=[];idx={}
    def v(i,j,s):
        k=(i,j,s if 0<j<NP-1 else 1)
        if k not in idx:
            x,y,z=SEC[i][j]
            if dentro:x-=dentro*min(1,x/.2);z-=dentro*(1 if ZON[j]==2 else .2)
            idx[k]=len(vs);vs.append((k[2]*x,y,z))
        return idx[k]
    for i in range(len(YS)-1):
        ym=(YS[i]+YS[i+1])/2
        for j in range(NP-1):
            zo=ZON[j]
            if zo==0 and (min(abs(ym-w) for w in EJ)<R*1.3 or j<3):continue
            if dentro and (zo==0 or ym<yb-.05 or ym>yc-.02 and zo==2 or ym>yc+.05):continue
            for s in(-1,1):
                f=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if (s<0)!=bool(dentro):f=f[::-1]
                fs.append([v(a,b,s) for a,b in f]);uv.append([uvl(s*SEC[a][b][0],SEC[a][b][1],SEC[a][b][2],max(zo,1),s) for a,b in f])
    if not dentro:
        for i,zo in((len(YS)-1,3),(0,4)):
            M=26;cu=curF if zo==3 else curT
            for j in range(3,NP-1):
                def p(j,k):
                    x,y,z=SEC[i][j];xx=x*(k/M*2-1);return xx,(y+cu(x)-cu(xx)) if zo==3 else (y-cu(x)+cu(xx)),z
                for k in range(M):
                    L=[p(j,k),p(j,k+1),p(j+1,k+1),p(j+1,k)];L=L[::-1] if zo==3 else L;n=len(vs);vs.extend(L);fs.append([n,n+1,n+2,n+3]);uv.append([uvl(*c,zo,0) for c in L])
    me=bpy.data.meshes.new(nombre);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o);me.materials.append(mat(m));u=me.uv_layers.new(name='UVMap').data
    for p,q in zip(me.polygons,uv):
        for l,(a,b) in zip(p.loop_indices,q):u[l].uv=(a/2048,1-b/2560)
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004);b.to_mesh(me);b.free();o['bev']=0;o['seg']=0;o['ang']=0;o['liso']=True;o['uv']=1;OBJ.append(o);return o
def trae():
    ydel=EJ[0]
    """malla importada -> objetos del juego; devuelve los triangulos para medir"""
    vs=[];fs=[]
    for kk,Pq,Uq,Tq,pzq in IMP:
        Q=np.stack([Pq[:,0]*K,(Pq[:,1]-F['_y1']+nose)*K,Pq[:,2]*K],1);ta=Tq[pzq==0];n=len(vs);vs+=[V(p) for p in Q];fs+=[tuple(int(x)+n for x in t) for t in ta]
        for zq in np.unique(pzq):
            T=Tq[pzq==zq];grupos=[(kk,T)]
            C=Q[T].mean(1)
            if kk=='vidrio':
                m=(C[:,1]<yc+.12)&(C[:,1]>yb-.12)&(C[:,2]>cin(0)-.14*K)&(np.abs(C[:,0])<W);grupos=[('vidrio',T[m]),('lente',T[~m])]
            elif kk=='faro':
                if F['src']=='T930':m=C[:,1]<0;l=~m&((C[:,2]<.47*K)&(C[:,2]>.33*K)|(C[:,1]<ydel));b_=~m&~l&(C[:,1]<EJ[0]+.535*K)&(C[:,2]>.55*K);grupos=[('rojo',T[m]),('naranja',T[l]),('foco',T[b_]),('faro',T[~m&~l&~b_])]
            for mt,T in grupos:
                if not len(T):continue
                u,inv=np.unique(T,return_inverse=True);inv=inv.reshape(-1,3);me=bpy.data.meshes.new('imp');me.from_pydata(Q[u].tolist(),[],inv.tolist());me.update();mm='piel' if mt=='resto' else mt
                o=bpy.data.objects.new('imp',me);bpy.context.collection.objects.link(o);me.materials.append(mat(mm))
                if Uq is not None and mm=='piel':
                    d=me.uv_layers.new(name='DET').data;ux=Uq[T.reshape(-1)]
                    for i,(a,b) in enumerate(ux):d[i].uv=(a,b)
                bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006)
                if mm=='piel':
                    for _ in range(4):
                        e=[x for x in bm.edges if x.calc_length()>.14]
                        if not e:break
                        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
                if mm=='piel' and zq==0 and F.get('arco'):
                    ro=R*F['arco'];cerca=lambda p:min(abs(math.hypot(p.y-e,p.z-R)-ro) for e in EJ)
                    for _ in range(7):
                        e=[x for x in bm.edges if x.calc_length()>.014 and min(abs(x.verts[0].co.x),abs(x.verts[1].co.x))>W-.62*K and min(cerca(x.verts[0].co),cerca(x.verts[1].co),cerca((x.verts[0].co+x.verts[1].co)/2))<x.calc_length()*.6]
                        if not e:break
                        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
                    q=[f for f in bm.faces if (lambda c:abs(c.x)>W-.60*K and min(math.hypot(c.y-e,c.z-R) for e in EJ)<ro+.012)(f.calc_center_median())];bmesh.ops.delete(bm,geom=q,context='FACES')
                bm.to_mesh(me);bm.free()
                o['bev']=0;o['seg']=0;o['ang']=0;o['liso']=True;o['pz']=int(zq);o['imp']=1;OBJ.append(o)
                if len(me.polygons)>14000 and mm!='piel':aplica(o,'DECIMATE',ratio=(22000 if mm=='plastico' else 9000)/len(me.polygons))
                elif len(me.polygons)>60000:aplica(o,'DECIMATE',ratio=50000/len(me.polygons))
                if mm=='faro' and o.get('pz')==0:
                    # optica: vidrio afuera, cuenco espejado adentro. Se corre entera por pieza: por normales sueltas se hacia astillas
                    if F['src']!='T930':
                        bm=bmesh.new();bm.from_mesh(me);vis=set()
                        for v0 in bm.verts:
                            if v0 in vis:continue
                            pi=[v0];vis.add(v0)
                            for v in pi:
                                for e in v.link_edges:
                                    w=e.other_vert(v)
                                    if w not in vis:vis.add(w);pi.append(w)
                            c=sum((v.co for v in pi),V((0,0,0)))/len(pi);d=V((-.012 if c.x>0 else .012,0,0)) if abs(c.y)<ydel and abs(c.x)>W*.85 else V((0,-.03*K if c.y>0 else .03*K,0))
                            for v in pi:v.co=c+(v.co-c)*.95+d
                        c2=bpy.data.meshes.new('cuenco');bm.to_mesh(c2);bm.free();o2=bpy.data.objects.new('cuenco',c2);bpy.context.collection.objects.link(o2);c2.materials.append(mat('reflector'))
                        for k_i in('bev','seg','ang','liso','pz','imp'):o2[k_i]=o[k_i]
                        OBJ.append(o2)
                    me.materials.clear();me.materials.append(mat('lente'))
    return vs,fs
if IMP is None:
    cuerpo=piel('cuerpo','piel');piel('forro','forro',.018);vid=piel('vidrio','vidrio',.004);b=bmesh.new();b.from_mesh(vid.data);bmesh.ops.reverse_faces(b,faces=b.faces);bmesh.ops.delete(b,geom=[f for f in b.faces if (lambda c:c.z<cin(c.y)-.05 or c.y<yb-.04 or c.y>yc+.02)(f.calc_center_median())],context='FACES');b.to_mesh(vid.data);b.free()
    BV=BVHTree.FromPolygons([v.co.copy() for v in cuerpo.data.vertices],[tuple(p.vertices) for p in cuerpo.data.polygons])
else:
    BV=BVHTree.FromPolygons(*trae());_xl,_za=xlado,zarr
    def xlado(y,z):
        h=BV.ray_cast(V((3,y,z)),V((-1,0,0)))
        return h[0].x if h[0] is not None and h[0].x>W*.6 else _xl(y,z) if h[0] is None else W-.02
    def zarr(x,y):h=BV.ray_cast(V((x,y,3)),V((0,0,-1)));return h[0].z if h[0] is not None else _za(x,y)
PZ=0
def pz(n,f):
    a=len(OBJ);f()
    for o in OBJ[a:]:o['pz']=n
def pega(dirn,a,b):
    """punto de la piel: dirn f/t: (x,z); a: (y,x); l+/l-: (y,z)"""
    o,d={'f':(V((a,4,b)),V((0,-1,0))),'t':(V((a,-4,b)),V((0,1,0))),'a':(V((b,a,3)),V((0,0,-1))),'r':(V((3,a,b)),V((-1,0,0))),'l':(V((-3,a,b)),V((1,0,0)))}[dirn];h=BV.ray_cast(o,d);return (h[0],h[1]) if h[0] is not None else (None,None)
def dentro(p,Q):
    x,y=p;c=False
    for i in range(len(Q)):
        (a,b),(e,f)=Q[i],Q[i-1]
        if (b>y)!=(f>y) and x<(e-a)*(y-b)/(f-b)+a:c=not c
    return c
def suave(Q,r=.35,n=5):
    o=[]
    for i in range(len(Q)):
        p,q,s=np.array(Q[i-1]),np.array(Q[i]),np.array(Q[(i+1)%len(Q)]);a=q+(p-q)*r;b=q+(s-q)*r
        for k in range(n+1):t=k/n;o.append(tuple((1-t)**2*a+2*t*(1-t)*q+t*t*b))
    return o
def parche(d,Q,m,alt=.004,panza=0,anillos=6,borde=0):
    """lamina con la forma Q pegada sobre la piel; panza: cuanto se infla al medio"""
    c=np.mean(np.array(Q),0);vs=[];fs=[];n=len(Q)
    for r in range(anillos+1):
        t=r/anillos
        for q in Q:
            p=c+(np.array(q)-c)*t;h,no=pega(d,*p)
            if h is None:
                # fuera de la piel: se toma el punto mas cercano hacia el centro
                for s in range(1,14):
                    h,no=pega(d,*(p+(c-p)*s/14))
                    if h is not None:break
            if h is None:return None
            vs.append(h+no*(alt+panza*(1-t*t)))
    if borde:
        for i in range(n):vs.append(vs[anillos*n+i]-V((0,1 if d=='f' else -1 if d=='t' else 0,0))*borde)
    for r in range(anillos+(1 if borde else 0)):
        for i in range(n):fs.append((r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i))
    o=nuevo('par',vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(o.data)
    s=sum((1 if f.normal.dot({'f':V((0,1,0)),'t':V((0,-1,0)),'a':V((0,0,1)),'r':V((1,0,0)),'l':V((-1,0,0))}[d])>0 else -1) for f in bm.faces)
    if s<0:bmesh.ops.reverse_faces(bm,faces=bm.faces);bm.to_mesh(o.data)
    bm.free();return o
circ=lambda x,z,r,n=22,ax=1,g=0:[(x+r*ax*math.cos(2*PI*i/n+g),z+r*math.sin(2*PI*i/n+g)) for i in range(n)]
k_=lambda *a:[v*K for v in a]
# ---------- pasarruedas
RC=R*1.14
for yw,ro in((EJ[0],RC),(EJ[1],RC*1.02)):
    for s in(-1,1):
        A1=[];A2=[]
        for i in range(37):
            a=math.radians(-25+230*i/36);co,si=math.cos(a),math.sin(a);f=lambda r,dx:(s*(xlado(yw+r*co,R+r*si)+dx),yw+r*co,R+r*si);A1.append([f(ro+.012,-.002),f(ro+.004,.006),f(ro-.006,.005),f(ro-.010,-.006),f(ro-.008,-.035)]);x0=xlado(yw+ro*co,R+ro*si)-.01;xi=W-.36*K;q=yw+(ro+.012)*co;zq=R+(ro+.012)*si;A2.append([(s*x0,q,min(zq,zarr(x0*.97,q)-.012)),(s*xi,q,min(zq,zarr(xi,q)-.02))])
        if IMP is None:loft('labio',A1,'pintura',cerrada=False,tapas=False)
        if IMP is None or F.get('tun',1):loft('tunel',A2,'plastico',cerrada=False,tapas=False);nuevo('fondo',[(s*xi,yw+ro*1.05*math.cos(q),min(R+ro*1.05*math.sin(q),zarr(xi,yw+ro*1.05*math.cos(q))-.022)) for q in[2*PI*k/20 for k in range(20)]],[tuple(range(20))],'plastico')
        if F.get('arco'):
            ra=R*F['arco'];n=56;A=[math.radians(-20+220*i/n) for i in range(n+1)];pt=lambda r,a:(yw+r*math.cos(a),R+r*math.sin(a));X=np.array([max(xlado(*pt(ra+q*K,a)) for q in(.012,.03,.045)) for a in A]);X=np.array([np.median(X[max(0,i-3):i+4]) for i in range(n+1)]);h=np.hanning(9)[1:-1];X=np.convolve(np.pad(X,3,mode='edge'),h/h.sum(),'valid')
            loft('arco',[[(s*x,*pt(ra+r*K,a)) for r,x in((.034,X[i]-.010),(.030,X[i]+.004),(.016,X[i]+.012*K),(.002,X[i]+.012*K),(-.006,X[i]+.004),(-.006,X[i]-.06*K))] for i,a in enumerate(A)],'plastico',cerrada=False,tapas=False)
        # ensanche remachado: se pone y se saca
        kit=F.get('kit',.065)*K
        def ens():
            # arco liso: la base sigue la piel pero alisada, asi no copia sus quiebres
            n=48;A=[math.radians(-14+208*i/n) for i in range(n+1)];pt=lambda r,a:(yw+(ro+(r-ro)*F.get('ensr',1))*math.cos(a),R+(ro+(r-ro)*F.get('ensr',1))*math.sin(a));xl=lambda r,a:min(W+.03,max(W-.16*K,xlado(*pt(r,a))))
            bo=np.array([xl(ro+.105*K,a) for a in A]);ba=np.array([max(xl(ro+q*K,a) for q in(.0,.03,.06,.09)) for a in A])
            def liso(v,w):v=np.pad(v,w,mode='edge');v=np.array([v[i:i+2*w+1].max() for i in range(len(v)-2*w)]) if w>3 else v[w:-w];h=np.hanning(2*w+3)[1:-1];return np.convolve(np.pad(v,w,mode='edge'),h/h.sum(),'valid')
            ba=liso(ba,5);L=[]
            for i,a in enumerate(A):
                t=i/n;q=.10+.90*min(1,math.sin(PI*t)*1.7)**.8;e=ba[i]+kit*q;bx=min(bo[i],ba[i]);g=lambda r,x:(s*x,*pt(ro+r*K,a))
                L.append([g(.108,bx-.012),g(.088,mix(bx,e,.22)),g(.066,mix(ba[i],e,.55)),g(.042,mix(ba[i],e,.84)),g(.018,mix(ba[i],e,.97)),g(.0,e),g(-.012,e-.004),g(-.014,e-.016),g(-.004,ba[i]-.04)])
            if F.get('baja'):
                D_=np.array([[max(0,p[2]-zarr(min(abs(p[0]),W-.03*K)*.985,p[1])-.010*K) for p in q] for q in L]).max(1);D_=np.array([D_[max(0,i-3):i+4].max() for i in range(len(D_))]);h=np.hanning(11)[1:-1];D_=np.convolve(np.pad(D_,4,mode='edge'),h/h.sum(),'valid');L=[[(p[0],p[1],p[2]-d*(1 if j<4 else max(0,1-(j-3)/3))) for j,p in enumerate(q)] for q,d in zip(L,D_)]
            loft('ens',L,'pintura',cerrada=False,tapas=False)
        pz(25,ens)
n_,m_=14,40;xp=W-.22*K;nuevo('piso',[(-xp+2*xp*i/n_,y0+.36*K+(y1-y0-.70*K)*j/m_,.180*K) for j in range(m_+1) for i in range(n_+1)],[(j*(n_+1)+i,(j+1)*(n_+1)+i,(j+1)*(n_+1)+i+1,j*(n_+1)+i+1) for j in range(m_) for i in range(n_)],'plastico')
pz(5,lambda:None)
# ---------- frente
NEG=[]     # zonas negras que pinta el juego: [lugar, poligono, tipo]
for i,(a,b,c,d) in enumerate(F['rej']):NEG.append(['f',suave([(a*K,c*K),(b*K,c*K),(b*K*.97,d*K),(a*K*.97,d*K)],.18),'rejilla'])
for a,b,c,d in F['tomas']:
    for s in(-1,1):NEG.append(['f',suave([(s*a*K,c*K),(s*b*K,(c+.01)*K),(s*b*K*.98,d*K),(s*a*K,d*K)],.2),'rejilla'])
def rej3d(a,b,c,d,n):
    for i in range(n):
        z=(c+(d-c)*(i+.5)/n)*K;L=[]
        for x in np.linspace(a*K*.97,b*K*.97,9):
            h,no=pega('f',x,z)
            if h is None:return
            L.append([h+V((0,q,w)) for q,w in((-.01,-.003),(.006,-.004),(.006,.002),(-.01,.003))])
        loft('lama',L,'plastico')
for r in F['rej']:pz(5,lambda:rej3d(*r,max(2,int((r[3]-r[2])/.032))))
def optica(p,r,aro='cromo',prof=.05,dy=0,pata=0):
    x,y,z=p;torno('cuenco',[(-prof,.012),(-prof*.95,r*.35),(-prof*.62,r*.72),(-.004,r*.97)],'reflector',(x,y,z),'y',30);torno('bulbo',[(-prof,0),(-prof*.35,.010),(-prof*.3,0)],'foco',(x,y,z),'y',12);torno('lente',[(.014,0),(.012,r*.45),(.007,r*.8),(-.001,r*.98)],'lente',(x,y,z),'y',30);torno('aro',[(-.03,r*.97),(.004,r*.97),(.009,r*1.02),(.006,r*1.09),(-.05,r*1.13)],aro,(x,y,z),'y',34)
tl,lx,lz,lr=F['luz'];lx,lz,lr=lx*K,lz*K,lr*K
def faro(Q,s,foc,am=1):
    parche('f',Q,'negro',.0015);
    for x,z,r in foc:
        parche('f',circ(x,z,r*1.12),'cromo',.004,0,2);parche('f',circ(x,z,r),'reflector',.0045,-.018,4);parche('f',circ(x,z,r*.42),'foco',.0,.012,3)
    parche('f',[(q[0],q[1]) for q in Q],'lente',.012,.006)
for s in(-1,1):
    x=s*lx
    if tl=='redondo':
        h,no=pega('f',x,lz);
        # huevo de faro montado sobre el guardabarro
        y=h.y-.01;optica((x,y+.045*K,lz+.012),lr,'pintura',.06);loft('huevo',[[(x+lr*1.13*q*math.cos(a),y+.045*K-dy,lz+.012+zz+lr*1.13*q*math.sin(a)) for a in[2*PI*i/24 for i in range(24)]] for dy,q,zz in((.02,1,0),(.10*K,1.0,.006),(.22*K,.92,.02*K),(.36*K,.70,.045*K))],'pintura',tapas=False)
    elif tl=='ojo':
        # faro redondo metido en la trompa, con aro cromado
        ym=max(pega('f',x+dx,lz+dz)[0].y for dx,dz in((0,0),(-s*lr*.95,0),(0,-lr*.95),(0,lr*.9)));y=ym+.012;optica((x,y,lz),lr,'cromo',.028)
        loft('vaso',[[(x+lr*1.12*q*math.cos(a),y-dy,lz+lr*1.12*q*math.sin(a)) for a in[2*PI*i/28 for i in range(28)]] for dy,q in((.022,1),(.05,1.01),(.14,.99))],'pintura',tapas=False);torno('fondo',[(-.027,0),(-.026,lr*.6),(-.012,lr*1.0)],'reflector',(x,y,lz),'y',30)
    elif tl=='bajo':
        Q=suave([(x-s*lr*1.5,lz-lr*.35),(x+s*lr*1.2,lz-lr*.30),(x+s*lr*1.2,lz+lr*.42),(x-s*lr*1.5,lz+lr*.38)],.22);faro(Q,s,[(x-s*lr*.75,lz+.002,lr*.33),(x+s*lr*.35,lz+.004,lr*.33)])
    elif tl=='gota':
        Q=suave([(x-s*lr*1.05,lz-lr*.38),(x+s*lr*.75,lz-lr*.42),(x+s*lr*1.02,lz+lr*.05),(x+s*lr*.62,lz+lr*.62),(x-s*lr*.55,lz+lr*.42)],.34);faro(Q,s,[(x-s*lr*.42,lz-lr*.02,lr*.32),(x+s*lr*.38,lz+lr*.06,lr*.36)])
    elif tl=='filo':
        Q=suave([(x-s*lr*1.2,lz-lr*.25),(x+s*lr*.7,lz-lr*.42),(x+s*lr*1.1,lz+lr*.45),(x-s*lr*.2,lz+lr*.30)],.22);faro(Q,s,[(x-s*lr*.45,lz-lr*.02,lr*.25),(x+s*lr*.32,lz+lr*.02,lr*.30)])
    elif tl=='gajo':
        Q=suave([(x-s*lr*1.25,lz-lr*.42),(x+s*lr*.6,lz-lr*.55),(x+s*lr*1.02,lz+lr*.25),(x+s*lr*.85,lz+lr*.72),(x-s*lr*.5,lz+lr*.30)],.28);faro(Q,s,[(x-s*lr*.5,lz-lr*.12,lr*.27),(x+s*lr*.35,lz+lr*.03,lr*.36)])
    elif tl in('cuadro','trapecio'):
        d=.35 if tl=='trapecio' else 0;Q=suave([(x-s*lr*1.25,lz-lr*.72),(x+s*lr*1.1,lz-lr*.72),(x+s*lr*(1.1+d*.3),lz+lr*.72),(x-s*lr*(1.25-d*.4),lz+lr*.72)],.12);parche('f',[(x+(q[0]-x)*1.08,lz+(q[1]-lz)*1.1) for q in Q],'plastico',.003);parche('f',Q,'reflector',.006,-.012);parche('f',circ(x-s*lr*.1,lz,lr*.24),'foco',.004,.012,3);parche('f',Q,'lente',.014,.010)
        if d:parche('f',suave([(x+s*lr*1.2,lz-lr*.72),(x+s*lr*1.85,lz-lr*.70),(x+s*lr*1.80,lz+lr*.66),(x+s*lr*1.3,lz+lr*.72)],.12),'naranja',.010,.004)
    # giro en el paragolpe
    def gi():
        zz=(F['pf']-.07)*K if tl in('cuadro','trapecio') else (F['pf']-.045)*K;Q=suave([(s*.50*K,zz-.018*K),(s*.66*K,zz-.018*K),(s*.66*K,zz+.018*K),(s*.50*K,zz+.018*K)],.2);parche('f',Q,'naranja',.006,.003)
    if tl in('cuadro','trapecio','redondo','bajo'):pz(5,gi)
    def ganF():
            h=next((q for q in(pega('f',s*.30*K,z*K)[0] for z in(.27,.31,.35,.40,.46)) if q is not None),None)
            if h is None:return
            y=h.y;tubo('gancho',[(s*.30*K,y-.03,.255*K),(s*.30*K,y+.035,.255*K),(s*.30*K,y+.04,.285*K),(s*.30*K,y-.02,.288*K)],.008,'rojop',8)
    pz(21,ganF)
def labY(x):
    h,no=pega('f',x*.98,.22*K);return (h.y if h is not None else y1-curF(x))-.02
def labio():
    L=[];wl=(W-.03*K)*(1 if IMP is None else F.get('lab',.80))
    for x in np.linspace(-wl,wl,21):y=(y1-curF(x)*1.02) if IMP is None else labY(x);L.append([(x,y-.12,.150*K),(x,y+.05*K,.148*K),(x,y+.058*K,.157*K),(x,y+.05*K,.167*K),(x,y-.10,.200*K)])
    loft('labio_d',L,'plastico')
    for s in(-1,1) if IMP is None else():x=s*wl;y=y1-curF(x);nuevo('canard',[(x*.985,y-.02,.30*K),(x*.985,y-.20*K,.33*K),(x*1.05,y-.19*K,.335*K),(x*1.05,y-.05*K,.315*K)],[(0,1,2,3)],'plastico')
pz(24,labio)
if IMP is not None:
    for s in(-1,1):
        for x,z,r in F.get('foc',[]):
            x,z,r=x*K*s,z*K,r*K;h,no=pega('f',x,z)
            if h is None:continue
            al=-.017*K if F['src'] in('IMP','SKY','RX7') else .0025;parche('f',circ(x,z,r*1.0,24),'plastico',al,0,3);parche('f',circ(x,z,r*.90,24),'reflector',al+.0015,-.0015,4);parche('f',circ(x,z,r*.40,16),'foco',al+.003,.006*K,3)
if F.get('cromos'):
    def par_(d,n,z0):
        a=len(OBJ);w=W*.90;sg=1 if d=='f' else -1;L=[]
        for i in range(25):
            x=-w+2*w*i/24;h,no=pega(d,x*.98,z0);y=(h.y if h is not None else (y1 if d=='f' else y0))+sg*.030*K
            if abs(x)>w*.9:y-=sg*.045*K*((abs(x)/w-.9)/.1)**2
            L.append([(x,y+sg*q*K,z0+z*K) for q,z in((-.012,-.036),(.004,-.030),(.014,-.012),(.016,.004),(.010,.024),(-.004,.036),(-.012,.036))])
        loft('paragolpe',L,'cromo',cerrada=False,tapas=False)
        for o in OBJ[a:]:o['pz']=n
    par_('f',5,.335*K);par_('t',6,.345*K)
    h,no=pega('f',0,.575*K);torno('insignia',[(.010,0),(.009,.030),(.003,.040),(-.01,.042)],'cromo',(0,h.y,.575*K),'y',24)
    for s in(-1,1):tubo('bigote',[(s*(.06+.24*i/8)*K,pega('f',s*(.06+.24*i/8)*K,.575*K)[0].y+.006,.575*K) for i in range(9)],.0065,'cromo',6)
# barral de cuatro faros largos
zl=.66*K if cen(y1-.12*K)<.70*K else .74*K
def barral():
    zc=max(cen(y1-.10*K)+.035*K,.60*K);r=.088*K;yl=y1+.03*K;L=[]
    for x,h in((-.50,.6),(-.485,.85),(-.45,1),(-.2,1.03),(0,1.04),(.2,1.03),(.45,1),(.485,.85),(.50,.6)):x*=K;L.append([(x,yl-.115*K+dy*K,zc+dz*K*h) for dy,dz in((.085,-.055),(.105,.0),(.10,.085),(.075,.108),(.02,.112),(-.06,.085),(-.12,.02),(-.10,-.03))])
    loft('barral',L,'pintura',ang=30,bev=.004)
    for i in range(4):optica((K*(-.348+i*.232),yl,zc+.023*K),r,'plastico',.06)
    for s in(-1,1):tubo('soporte',[(s*.3*K,yl-.10*K,zc-.03*K),(s*.3*K,yl-.16*K,zc-.10*K)],.012,'plastico')
pz(8,barral)
# ---------- capo, limpiaparabrisas, techo
ca,cb,cx=F['cap'];
def persiana(ya,yb_,x0,x1,n,m='plastico'):
    for i in range(n):
        y=ya+(yb_-ya)*(i+.5)/n;d=abs(yb_-ya)/n*.42;L=[]
        for x in np.linspace(x0,x1,7):z=zarr(x,y);L.append([(x,y-d,z+.001),(x,y-d*.2,z+.011),(x,y+d,z+.003),(x,y+d,z-.004)])
        loft('pers',L,m,ang=30)
if F.get('capt'):
    yy=Y(mix(ca,cb,.62))
    for s in(-1,1):pz(3,lambda:persiana(yy-.10*K,yy+.10*K,s*.20*K-.09*K,s*.20*K+.09*K,4))
for t,b_,x in F.get('persianas',[]):pz(4,lambda:persiana(Y(b_),Y(t),-x*K,x*K,9))
def trabas():
    for s in(-1,1):x=s*.38*K;y=Y(ca+.10);z=zarr(x,y);caja('traba',x-.012,x+.012,y-.022,y+.022,z-.003,z+.007,'cromo',.003)
pz(3,trabas)
if F.get('scoop'):
    def sc():
        L=[];ya=Y(.70);yz=Y(1.10)
        for y,h,w in((ya,.052,.19),(ya-.03,.060,.20),(mix(ya,yz,.6),.045,.19),(yz,.002,.17)):L.append([(q*w*K,y,zarr(q*w*K,y)-.006+(h*K+.006)*p) for q,p in((-1,0),(-.97,.6),(-.90,.92),(-.75,1),(0,1.03),(.75,1),(.90,.92),(.97,.6),(1,0))])
        loft('scoop',L,'pintura',cerrada=False,tapas=False,ang=35);z=zarr(0,ya);nuevo('boca',[(-.18*K,ya-.004,z),(.18*K,ya-.004,z),(.16*K,ya-.004,z+.05*K),(-.16*K,ya-.004,z+.05*K)],[(0,1,2,3)],'negro')
    pz(3,sc)
for x in(-.36,.20) if IMP is None or F.get('limp') else ():
    Pn=[]
    for t in(0,.35,.7,1):px=(x+.44*t)*K;py=yc+.015*K-.045*K*t;Pn.append(V((px,py,zarr(px,py)+.012)))
    tubo('limp',Pn,.0055,'plastico',6)
def toma():
    ya=yf-.10*K;L=[]
    for y,h,w in((ya,.050,.11),(ya-.02,.058,.118),(ya-.14,.05,.115),(ya-.28,.004,.10)):z=zarr(0,y);L.append([(q*w,y,z-.004+h*p) for q,p in((-1,0),(-.93,.75),(-.75,1),(0,1.06),(.75,1),(.93,.75),(1,0))])
    loft('toma_techo',L,'pintura',cerrada=False,tapas=False,ang=30);z=zarr(0,ya);nuevo('boca',[(-.10,ya-.006,z),(.10,ya-.006,z),(.085,ya-.006,z+.045),(-.085,ya-.006,z+.045)],[(0,1,2,3)],'negro')
pz(22,toma)
pz(23,lambda:tubo('antena',[(.22*K,yr+.05,zarr(.22*K,yr+.05)-.01),(.22*K,yr,zarr(.2*K,yr)+.13),(.22*K,yr-.08,zarr(.2*K,yr)+.33)],.003,'plastico',5))
# ---------- lateral
pu0,pu1=Y(F['pu'][0]),Y(F['pu'][1]);ym=Y(F['lat'][0])-.07*K
for s in(-1,1):
    d='r' if s>0 else 'l'
    def esp_():
        L=[];zb_=cin(ym)+.055*K;xb=rails(ym)[4]
        for a,k in((0,.55),(.02,.86),(.06,1),(.11,1),(.135,.85),(.147,.5)):L.append([(s*(xb+.055*K+a*K),ym+.048*K*k*math.cos(q)*(1 if math.cos(q)<0 else 1.5),zb_+.048*K*k*math.sin(q)) for q in[2*PI*i/16 for i in range(16)]])
        loft('espejo',L,'pintura');caja('luna',s*(xb+.122*K)-.045*K,s*(xb+.122*K)+.045*K,ym-.055*K,ym-.049*K,zb_-.037*K,zb_+.037*K,'cromo',.008);tubo('brazo',[(s*(xb-.02),ym+.01,cin(ym)),(s*(xb+.09*K),ym+.01,zb_-.02)],.012,'plastico',8)
    if IMP is None:pz(14 if s>0 else 13,esp_)
    def mani(a,b_,p):
        z=(cin(a)-.11*K);x=xlado(a,z);caja('manija',s*x-.006,s*x+.007,b_,a,z-.02*K,z+.02*K,'plastico',.004);loft('tirador',[[(s*(x+.006+q),y,z+w) for q,w in((0,-.010),(.012,-.007),(.012,.007),(0,.010))] for y in(a-.01,a-.03,b_+.03,b_+.01)],'pintura',bev=.002)
    if IMP is None:pz(2 if s>0 else 1,lambda:mani(pu1+.20*K,pu1+.07*K,0))
    if F.get('pu2'):ye=Y(F['pu2'][1]);mani(ye+.24*K,ye+.11*K,0)
    if s>0 and IMP is None:
        yt=mix(pu1,EJ[1],.55);zt=min(cin(yt)-.10*K,R*2+.13*K);torno('tapa',[(.010,0),(.011,.034),(.007,.042),(-.01,.045)],'pintura',(xlado(yt,zt),yt,zt),'x',26)
    def bar():
        for y in(EJ[0]-RC-.05*K,EJ[1]-RC-.04*K):
            w=xlado(max(y,y0+.03),.26*K);caja('barrero',*sorted((s*(w-.19*K),s*(w-.006*K))),y,y+.006,.075,.27*K,'rojop',.003)
    pz(20,bar)
    # zocalo
    L=[]
    for y in np.linspace(EJ[1]+RC+.03,EJ[0]-RC-.03,9):x=xlado(y,.22*K);L.append([(s*(x-.03),y,.155*K),(s*(x+.022*K),y,.158*K),(s*(x+.026*K),y,.175*K),(s*(x-.005),y,.215*K)])
    if IMP is None:loft('zocalo',L,'plastico',cerrada=False,tapas=False)
    # tomas laterales y NACA
    for t,za,zb_ in F.get('naca',[]):
        y=Y(t);Q=suave([(y+.16*K,za*K+(zb_-za)*K*.5),(y-.12*K,zb_*K),(y-.14*K,za*K)],.12);parche(d,Q,'negro',.002)
    if F.get('latp'):
        y=pu1-.13*K;L=[]
        for q,h in((0,.0),(.03,.055),(.10,.075),(.20,.06),(.30,.0)):
            yy=y-q*K;L.append([(s*(xlado(yy,z*K)+h*K*w-.004),yy,z*K) for z,w in((.46,0),(.50,.8),(.60,1),(.74,1),(.82,.7),(.85,0))])
        loft('toma_lat',L,'pintura',cerrada=False,tapas=False);nuevo('boca',[(s*(xlado(y-.02*K,z*K)+.002),y-.012*K,z*K) for z in(.48,.82)]+[(s*(xlado(y-.02*K,z*K)+.052*K),y-.022*K,z*K) for z in(.76,.53)],[(0,1,2,3)],'negro')
# ---------- cola
tc,cx_,cz_=F['cola'];cx_*=K;cz_*=K
if tc=='barra':
    zc=cz_;zc=(F['pt']+.095)*K;h=.045*K;Q=suave([(-W*.90,zc-h),(W*.90,zc-h),(W*.90,zc+h),(-W*.90,zc+h)],.05);parche('t',Q,'rojo',.006,.002,8)
    for s in(-1,1):parche('t',suave([(s*W*.70,zc-h*.9),(s*W*.88,zc-h*.9),(s*W*.88,zc+h*.9),(s*W*.70,zc+h*.9)],.1),'naranja',.009,.002)
for s in(-1,1):
    x=s*cx_
    if tc=='ovalo':parche('t',suave([(x-s*.15*K,cz_-.05*K),(x+s*.17*K,cz_-.045*K),(x+s*.17*K,cz_+.045*K),(x-s*.15*K,cz_+.05*K)],.42),'negro',.003);[parche('t',circ(x+s*q*K,cz_,.040*K),m,.008,.006,4) for q,m in((-.08,'rojo'),(.02,'rojo'),(.11,'naranja'))]
    if tc=='redondos':
        for q,r,m in((.10,.058,'rojo'),(-.06,.052,'rojo')):
            h,no=pega('t',x+s*q*K,cz_);torno('luz',[(-.018,0),(-.0165,r*K*.45),(-.011,r*K*.8),(.006,r*K)],m,(x+s*q*K,h.y-.004,cz_),'y',26);torno('aro',[(-.012,r*K*.98),(-.012,r*K*1.1),(.02,r*K*1.14)],'plastico',(x+s*q*K,h.y-.003,cz_),'y',28)
    if tc=='parado':
        Q=suave([(x-s*.055*K,cz_-.13*K),(x+s*.05*K,cz_-.13*K),(x+s*.05*K,cz_+.13*K),(x-s*.03*K,cz_+.13*K)],.2);parche('t',Q,'rojo',.008,.006);parche('t',suave([(x-s*.045*K,cz_-.055*K),(x+s*.045*K,cz_-.055*K),(x+s*.045*K,cz_-.02*K),(x-s*.045*K,cz_-.02*K)],.15),'naranja',.017,.001)
    if tc=='cuadros':Q=suave([(x-s*.12*K,cz_-.075*K),(x+s*.13*K,cz_-.075*K),(x+s*.13*K,cz_+.075*K),(x-s*.12*K,cz_+.075*K)],.1);parche('t',Q,'rojo',.008,.004);parche('t',suave([(x+s*.05*K,cz_-.07*K),(x+s*.125*K,cz_-.07*K),(x+s*.125*K,cz_+.07*K),(x+s*.05*K,cz_+.07*K)],.1),'naranja',.013,.001)
    if tc=='gajo':Q=suave([(x-s*.17*K,cz_-.02*K),(x+s*.06*K,cz_-.075*K),(x+s*.16*K,cz_-.03*K),(x+s*.15*K,cz_+.07*K),(x-s*.10*K,cz_+.05*K)],.25);parche('t',Q,'rojo',.009,.007);parche('t',circ(x+s*.03*K,cz_-.005,.026*K),'lente',.018,.003,3)
    def ganT():h,no=pega('t',s*.5*K,.36*K);y=h.y;tubo('gancho',[(s*.5*K,y+.03,.345*K),(s*.5*K,y-.04,.345*K),(s*.5*K,y-.04,.375*K),(s*.5*K,y+.03,.38*K)],.008,'rojop',8)
    pz(21,ganT)
if IMP is None:NEG.append(['t',suave([(-.50*K,.24*K),(.50*K,.24*K),(.46*K,.36*K),(-.46*K,.36*K)],.15),'negro'])
for x in F['esc']:h,no=pega('t',x*K,.33*K);y=h.y;pz(6,lambda:torno('escape',[(.10,.0),(.10,.032),(-.045,.032),(-.052,.036),(-.045,.039),(.12,.039)],'cromo',(x*K,y,.305*K),'y',22))
for i in range(5 if IMP is None else 0):x=(-.40+i*.20)*K;pz(6,lambda:nuevo('aleta',[(x+d,y0+y*K,z*K) for d in(-.004,.004) for y,z in((.33,.16),(.02,.18),(.0,.26),(.28,.25))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'plastico'))
# alerones
def ala(yc_,z,w,c,placa=.17,pie=.40,base=None,inc=.03,m='pintura'):
    L=[]
    for x in np.linspace(-w,w,11):L.append([(x,yc_+dy*c,z+dz*c+inc*q) for dy,dz,q in((.50,-.03,0),(.52,.02,0),(.34,.09,.2),(-.1,.13,.6),(-.5,.13,1),(-.52,.10,1),(-.1,.05,.6))])
    loft('aleron',L,m,ang=40)
    for s in(-1,1):
        if placa:loft('placa',[[(s*(w+a),y,zz) for y,zz in((yc_+.58*c,z-.06),(yc_+.55*c,z+.05),(yc_+.4*c,z+.075),(yc_-.55*c,z+.085+inc),(yc_-.62*c,z+.06+inc),(yc_-.6*c,z-placa*.45),(yc_-.4*c,z-placa*.6))] for a in(0,.012)],'azul',bev=.003,ang=50)
        if pie:
            x=s*pie;za=lambda y:zarr(x,max(y,y0+.03))-.01;nuevo('pie',[(x+d,y,zz) for d in(-.007,.007) for y,zz in((yc_+.42*c+base,za(yc_+.42*c+base)),(yc_+.30*c,z+.012),(yc_-.25*c,z+.02),(yc_-.10*c+base,za(yc_-.10*c+base)))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'plastico',.002)
def alerones(t):
    if t=='gt':ala(y0+.14*K,min(cen(y0+.2*K)+.32*K,1.30*K),W*.92,.26*K,.20*K,.38*K,.05*K)
    if t=='alto':
        if F['cen'][-1][1]>.78 and F['rr']>3.0 and F['cow']<1.1:ala(yb+.06*K,cen(yr)+.045*K,W*.80,.27*K,.16*K,.34*K,.10*K)
        else:ala(y0+.12*K,cen(y0+.2*K)+.20*K,W*.88,.30*K,.16*K,.42*K,.06*K)
    if t=='pato':
        ya=y0+.16*K;L=[]
        for x in np.linspace(-W*.80,W*.80,15):
            q=1-abs(x/(W*.80))**4;z=zarr(x,ya+.16*K);z2=zarr(x,ya);L.append([(x,ya+.20*K,z-.006),(x,ya+.05*K,z2+.045*K*q),(x,ya-.10*K,z2+.095*K*q),(x,ya-.115*K,z2+.088*K*q),(x,ya-.06*K,z2-.02*K)])
        loft('pato',L,'pintura',cerrada=False,tapas=False)
    if t=='techo':
        L=[]
        for x in np.linspace(-tec*1.0,tec*1.0,13):z=zarr(x,yr);q=1-.25*abs(x/tec)**3;L.append([(x,yr+.02*K,z-.004),(x,yr-.05*K,z+.018*K),(x,yr-.25*K*q,z+.010*K),(x,yr-.265*K*q,z-.0),(x,yr-.10*K,z-.030*K)])
        loft('techo',L,'pintura')
    if t=='lazo':
        # aleron unido a los costados
        L=[];z=cen(y0+.2*K)+.175*K;ya=y0+.13*K
        for s,x,zz in((0,-W*.90,-.20),(0,-W*.895,-.08),(0,-W*.86,-.01),(0,-W*.76,.01),(0,0,.015),(0,W*.76,.01),(0,W*.86,-.01),(0,W*.895,-.08),(0,W*.90,-.20)):
            v=abs(x)>W*.87;L.append([(x+(dz*(-1 if x>0 else 1) if v else 0),ya+dy*K,z+zz*K+(0 if v else dz)) for dy,dz in((.15,-.004),(.15,.008),(.0,.022),(-.15,.030),(-.155,.022),(.0,.002))])
        loft('lazo',L,'pintura')
# tapa lisa que cierra el baul cuando se saca el aleron de fabrica (pieza 27)
def tapa_ala(ya,yb_,xw):
    n,m=20,14;xs=np.linspace(-xw,xw,n+1);ys=np.linspace(ya,yb_,m+1)
    def z_(x,y,dx,dy): # altura de la chapa justo afuera del hueco
        for k in range(1,9):
            z=zarr(x+dx*k*.012,y+dy*k*.012)
            if z>.5*K:return z
        return zarr(x,y)
    f=np.array([z_(x,ya,0,1) for x in xs]);t=np.array([z_(x,yb_,0,-1) for x in xs]);l=np.array([z_(-xw,y,-1,0) for y in ys]);r=np.array([z_(xw,y,1,0) for y in ys]);md=lambda v:np.array([np.median(v[max(0,i-2):i+3]) for i in range(len(v))]);f,t,l,r=map(md,(f,t,l,r));P=[]
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            u,v=i/n,j/m;z=(1-v)*f[i]+v*t[i]+(1-u)*l[j]+u*r[j]-((1-u)*(1-v)*f[0]+u*(1-v)*f[-1]+(1-u)*v*t[0]+u*v*t[-1]);P.append((x,y,z-.002+.012*K*16*u*(1-u)*v*(1-v)))
    o=nuevo('tapa_ala',P,[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(m) for i in range(n)],'pintura')
    if sum(q.normal.z for q in o.data.polygons)<0:
        b=bmesh.new();b.from_mesh(o.data);bmesh.ops.reverse_faces(b,faces=b.faces);b.to_mesh(o.data);b.free()
if isinstance(F.get('tapa'),tuple):
    a_,b_,w_=F['tapa'];pz(27,lambda:tapa_ala((a_-F['_y1']+nose)*K,(b_-F['_y1']+nose)*K,w_*K))
elif F.get('tapa'):
    # el aleron era parte de la chapa: se copia su contorno aplastado contra la cola
    for o in [o for o in OBJ if o.get('pz')==7 and o.data.materials[0].name=='piel']:
        c=[v.co for v in o.data.vertices];print('ala',ID,[round(float(q),3) for q in(min(v.x for v in c),max(v.x for v in c),min(v.y for v in c),max(v.y for v in c),min(v.z for v in c),max(v.z for v in c))],file=sys.stderr)
if F.get('ale'):pz(7,lambda:alerones(F['ale']))
if F.get('ala2'):pz(26,lambda:alerones(F['ala2']))
# ---------- interior a medida
import base as _B
_B.DIG=F.get('dig',ID not in('vinchuca','bolita','torcaza','yaguar'))
n0=len(OBJ)
# burlete: tapa las ranuras entre el techo y los costados por donde se veia el interior
if IMP is not None and F.get('bur',1):
    vt,ft=[],[]
    for o in OBJ[:n0]:
        if o.data.materials[0].name in('goma','llanta','metal','interior','forro'):continue
        a=len(vt);vt+=[v.co.copy() for v in o.data.vertices];ft+=[tuple(a+i for i in q.vertices) for q in o.data.polygons]
    TT=BVHTree.FromPolygons(vt,ft);n=0;ys=np.arange(yr-.10*K,yf+.12*K,.03)
    for s in(1,-1):
        A=[]
        for y in ys:
            zc=cen(y);bs=None
            for ang in(0,.35):
                d=V((-s*math.sin(ang),0,-math.cos(ang)));pv=None;ab=None
                for k in range(0,int((W-tec*.4)/.003)):
                    x=s*(tec*.4+k*.003);h=TT.ray_cast(V((x,y,zc))-d*.4,d,.62);ok=h[0] is not None and h[0].z>zc-.17*K
                    if ok:
                        if ab is not None and (h[0]-ab).length>.004:
                            if (h[0]-ab).length<.11 and abs(h[0].x)>abs(ab.x)-.004 and (bs is None or abs(ab.x)<abs(bs[0].x)-.004 or abs(abs(ab.x)-abs(bs[0].x))<.02 and (h[0]-ab).length>(bs[1]-bs[0]).length):bs=(ab,h[0].copy())
                        pv=h[0].copy();ab=None
                    elif pv is not None and ab is None:ab=pv
            A.append(bs)
        idx=[i for i,q in enumerate(A) if q]
        if len(idx)<6:continue
        P=np.array([[*A[i][0],*A[i][1]] for i in idx]);Yq=ys[idx[0]:idx[-1]+1]
        for c in(0,2,3,5): # mediana corrida: una punta suelta no manda
            v=P[:,c].copy();P[:,c]=[np.median(v[max(0,i-3):i+4]) for i in range(len(v))]
        C=[np.interp(Yq,ys[idx],P[:,c]) for c in(0,2,3,5)];S=[]
        for y,xa,za,xb,zb in zip(Yq,*C):
            xm,zm=(xa+xb)/2,(za+zb)/2;S.append([(xa-s*.025,y,za-.006),(xm,y,zm-.007),(xb+s*.012,y,zb-.012),(xb+s*.010,y,zb-.018),(xm,y,zm-.014),(xa-s*.025,y,za-.012)])
        n+=len(S);loft('burlete',S,'negro')
    print('burlete',ID,n,file=sys.stderr)
n0=len(OBJ);VO=interior();VOL=volante();INT=[o for o in OBJ[n0:] if o not in VOL];roof=max(z for _,z in F['cen'])*K;kz=(roof-.17-.012)/(1.24-.17)*.885;wi=min(1.0,(W-.055*K)/.845);lar=(yc-(yb+.02))/(.66+.93)
xt=tec-.012;xb0=rails(mix(yc,yb,.5))[4]
def aj(p):
    x,y,z=p;z2=.17+(z-.17)*kz;t=ss(cin(0)-.02,roof-.03,z2);y2=y+.02
    if y2>-.30:y2=min(y2,.52)
    y3=yc-.66*K+y2*K if y2>-.62 else yc-.66*K-.62*K+(y2+.62)*min(1.0,max(.10,(yc-.66*K-.62*K-(yb+.10*K))/.90));lim=mix(xb0-.03,xt,t)
    return (x*mix(1,min(1,lim/.60),t) if abs(x)>.40 else x*(1 if wi>.9 else wi)*1.0)*(wi if abs(x)>.40 else 1),y3,z2
for o in INT:
    for v in o.data.vertices:v.co=aj(v.co)
    if IMP is not None and o.name.split('.')[0] not in('j','acol','cinta','oreja','asiento','cinto','base','puerta'):
        for v in o.data.vertices:
            if v.co.y<yc-.75*K:continue
            h=BV.ray_cast(V((v.co.x,v.co.y,3)),V((0,0,-1)))
            mg=(.03+.03*ss(yc-.45*K,yc-.15*K,v.co.y))*K
            if h[0] is not None and v.co.z>h[0].z-mg:v.co.z=h[0].z-mg
            if o.name.split('.')[0]=='tab':v.co.z=min(v.co.z,cin(v.co.y)+.10*K*max(0,1-(abs(v.co.x)/xb0)**3))
    if o.name.split('.')[0]=='puerta':
        c=sum((v.co.x for v in o.data.vertices))
        for v in o.data.vertices:v.co.y=pu0-.03 if v.co.y>pu1+.3*K else pu1+.03
        o['pz']=2 if c>0 else 1
        if IMP is not None:
            # el tapizado no pasa la linea de la ventanilla ni asoma por la chapa
            for v in o.data.vertices:
                v.co.z=min(v.co.z,cin(v.co.y)-.045*K);v.co.y=min(v.co.y,yc-.06*K);x=xlado(v.co.y,v.co.z)-.05*K
                if abs(v.co.x)>x>W*.6:v.co.x=math.copysign(x,v.co.x)
if IMP is not None:
    # estante negro entre el tablero y la base del parabrisas: tapa piernas y piso
    P=[];n,m=16,10;ya_=yc-.66*K+.46*K;yz_=yc+.16*K
    for j in range(m+1):
        for i in range(n+1):
            y=mix(ya_,yz_,j/m);x=(xb0-.02)*(2*i/n-1);h=BV.ray_cast(V((x,y,3)),V((0,0,-1)));P.append((x,y,min(cin(0)-.05*K,(h[0].z if h[0] is not None else 9)-.045*K)))
    nuevo('estante',P,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],'tablero')
# la jaula (y lo que la acompana) queda siempre del lado de adentro de la chapa
_v,_f=[],[]
for o in OBJ[:n0]:
    if o.data.materials[0].name in('goma','llanta','rueda','metal','cuero') or o.get('pz',0) in(7,8,26,27):continue
    a=len(_v);_v+=[v.co.copy() for v in o.data.vertices];_f+=[tuple(a+i for i in q.vertices) for q in o.data.polygons]
_T=BVHTree.FromPolygons(_v,_f);_mov=0;_mx=0
def adentro(c,r):
    ho=r+.034;tot=V((0,0,0))
    C=[]
    for d in(V((1 if c.x>0 else -1,0,0)),V((0,0,1))):
        if d.z==0 and abs(c.x)<.25*K or d.z and c.z<cin(min(max(c.y,yb),yc)):continue
        h=_T.ray_cast(c,d,.9)
        if h[0] is not None:
            if h[3]<ho:c=c-d*(ho-h[3])
        else:
            h=_T.ray_cast(c,-d,.30)
            if h[0] is not None:C.append((h[3]+ho,d))
    if C:h,d=min(C,key=lambda q:q[0]);c=c-d*h
    q=_T.find_nearest(c)
    if q[0] is not None and q[3]<ho and q[3]>1e-5:
        n=(c-q[0])/q[3];t=V((-c.x,0,.75*roof-c.z))
        if n.dot(t)>0:c=c+n*(ho-q[3])
    return c
if F.get('singoma'): # parabrisas muy acostado: la goma del parante taparia la vista de adentro
    for o in [o for o in INT if o.name.split('.')[0] in('acol','cinta')]:
        INT.remove(o)
        if o in OBJ:OBJ.remove(o)
        bpy.data.objects.remove(o)
CANO=[] # caminos de los canos: (antes, despues)
for o in sorted(INT,key=lambda o:o.name.split('.')[0]!='j'):
    n=o.name.split('.')[0]
    if n not in('j','acol','cinta','oreja','asiento'):continue
    if n in('acol','cinta'):
        # la goma y las cintas abrazan al cano: siguen su camino ya corregido
        vs_=o.data.vertices;N=16;R_=[[vs_[i+k].co.copy() for k in range(N)] for i in range(0,len(vs_)-N+1,N)];C=[sum(q,V((0,0,0)))/N for q in R_]
        def lugar(c):
            m=None
            for A,B in CANO:
                for i in range(len(A)-1):
                    d=A[i+1]-A[i];t=max(0,min(1,(c-A[i]).dot(d)/max(1e-9,d.length_squared)));e=(A[i]+d*t-c).length
                    if m is None or e<m[0]:m=(e,B[i]+(B[i+1]-B[i])*t)
            return m[1]
        P=[lugar(c) for c in C]
        for i,q in enumerate(R_):
            a_,b_=max(0,i-1),min(len(C)-1,i+1);t0=C[b_]-C[a_];t1=P[b_]-P[a_];ro_=max((x-C[i]).length for x in q);rq=t0.rotation_difference(t1) if t1.length>1e-5 and t0.length>1e-5 else None;nr=(.036 if n=='acol' else .0385)
            tt=t0.normalized()
            for k,x in enumerate(q):
                d=x-C[i];d=d-tt*d.dot(tt)
                if rq is not None:d=rq@d
                vs_[i*N+k].co=P[i]+d.normalized()*(nr if ro_>.01 else ro_)
        continue
    vs_=o.data.vertices;N={'j':14,'acol':16,'cinta':16,'oreja':4,'asiento':6}[n]
    G=[]
    for i in range(0,len(vs_)-N+1,N):
        q=[vs_[i+k].co.copy() for k in range(N)];c=sum(q,V((0,0,0)))/N;r=.021 if n=='j' else max((x-c).length for x in q)*(1 if n in('acol','cinta') else .7);G.append((adentro(c.copy(),r)-c) if n in('j','acol','cinta') else V((0,0,0)))
    if n in('j','acol') and len(G)>3: # un pico suelto no vale: manda la mediana de los vecinos
        G=[sorted([G[max(0,i-1)],G[i],G[min(len(G)-1,i+1)]],key=lambda v:v.length)[1].copy() for i in range(len(G))]
        for _ in range(3):
            H=[g.copy() for g in G]
            for i in range(len(G)):
                m=(H[max(0,i-1)]+H[min(len(G)-1,i+1)])/2
                if m.length>G[i].length:G[i]=m
        if n=='j':
            A_=[sum((vs_[i*N+k].co for k in range(N)),V((0,0,0)))/N for i in range(len(G))];CANO.append((A_,[a+g for a,g in zip(A_,G)]))
    for i,e in enumerate(G):
        if e.length>1e-4:
            _mov+=1;_mx=max(_mx,e.length)
            for k in range(N):vs_[i*N+k].co+=e
print('jaula',ID,'anillos corridos',_mov,'max %.3f'%_mx,file=sys.stderr)
VO=V(aj(VO));FMA=V(aj((-.002,.054,.90)))
ybk=yb+.10*K;zk=cen(ybk)-.03
if IMP is not None:
    zt_=min(cin(ybk),zk)-.02;P=[]
    for i in range(9):
        z=mix(.3*K,zt_,i/8);x=min(min(xlado(ybk+q,z) for q in(-.05,0,.05))-.05*K,mix(W-.14*K,rails(ybk)[4]-.02,i/8));P+=[(-x,ybk,z),(x,ybk,z)]
    nuevo('mampara',P,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(8)],'interior')
else:nuevo('mampara',[(-(W-.14*K),ybk,.3*K),((W-.14*K),ybk,.3*K),(rails(ybk)[4]-.02,ybk,min(cin(ybk),zk)-.02),(-(rails(ybk)[4]-.02),ybk,min(cin(ybk),zk)-.02)],[(0,1,2,3)],'interior')
if yb-.0<yr-.35*K:nuevo('bandeja',[(-(xb0-.05),ybk,cin(ybk)-.03),((xb0-.05),ybk,cin(ybk)-.03),((xb0-.05),yr+.0,cin(yr)-.05),(-(xb0-.05),yr+.0,cin(yr)-.05)],[(0,1,2,3)],'interior')
# ---------- mapa para la pintura y los danos
def ventana(a,b,pi,po):
    """vidrio lateral entre y=a (adelante) y y=b (atras)"""
    up=[];lo=[]
    for y in np.linspace(a,b,18):
        zg=cin(y)+.016*K;zr=rails(y)[6]-.030*K;
        if zr-zg<.022*K:continue
        up.append((y,zr));lo.append((y,zg))
    return up+lo[::-1]
la,lb=Y(F['lat'][0]),Y(F['lat'][1]);cuts=[la]+[Y(t) for p in F['pil'] for t in p]+[lb];LAT=[ventana(cuts[i],cuts[i+1],0,0) for i in range(0,len(cuts),2)];LAT=[q for q in LAT if len(q)>5]
FRE=[];n=12
for i in range(n+1):y=mix(yc-.045*K,yf+.045*K,i/n);FRE.append((y,rails(y)[5]-.035*K))
FRE=[(yc-.022*K,FRE[0][1]*.55)]+FRE;FRE=[(y,-x) for y,x in FRE]+[(FRE[-1][0]-.03*K,0)]+[(y,x) for y,x in FRE[::-1]]+[(yc-.012*K,0)]
TRA=[]
for i in range(n+1):y=mix(yb+.05*K,yr-.05*K,i/n);TRA.append((y,rails(y)[5]-.045*K))
TRA=[(y,-x) for y,x in TRA]+[(TRA[-1][0]+.02*K,0)]+[(y,x) for y,x in TRA[::-1]]+[(TRA[0][0]-.02*K,0)]
tp=lambda y:rails(y)[6]-.008*K
def puerta(a,b):return [(y,tp(y)) for y in np.linspace(min(a,la+.02*K) if a>la else a,b,9)]+[(b-.01*K,cin(b)-.12*K),(b+.0,.50*K),(b+.09*K,.245*K),(a-.06*K,.245*K),(a-.005,.42*K),(a,.62*K),(a-.01,cin(a)-.03*K)]
pa=min(pu1,EJ[1]+RC+.03) if 0 else pu1
J=dict(id=ID,e=E_,K=K,L=[y0,y1],W=W,H=roof,ej=EJ,R=R,rc=RC,lat=LAT,fre=FRE,tra=TRA,lunetap=F.get('lunetap',0),pu=puerta(pu0,pu1),pu2=puerta(Y(F['pu2'][0]),Y(F['pu2'][1])) if F.get('pu2') else None,capo=[Y(ca),Y(cb),cx*K],bau=[Y(F['bau'][0]),Y(F['bau'][1]),F['bau'][2]*K],pf=F['pf']*K,pt=F['pt']*K,neg=[[a,[[float(u),float(v)] for u,v in q],t] for a,q,t in NEG],
 cin=[[y,cin(y)] for y in np.linspace(yb-.2*K,yc+.2*K,14)],cen=[[y,cen(y)] for y in np.linspace(y0,y1,40)],yc=yc,yf=yf,yr=yr,yb=yb,tec=tec,ojo=[VO.x,VO.y,VO.z],rfen=F.get('rfen',0),capz=float(cen(Y((ca+cb)/2))))
rd=lambda o:round(o,4) if isinstance(o,float) else [rd(x) for x in o] if isinstance(o,(list,tuple)) else {k:rd(v) for k,v in o.items()} if isinstance(o,dict) else float(round(o,4)) if isinstance(o,np.floating) else o
# ---------- oclusion, normales, uv y archivo compacto
rng=np.random.default_rng(3);D=[V(d/np.linalg.norm(d)) for d in rng.normal(size=(34,3))]
grupo=lambda o:'volante' if o in VOL else 'piloto' if o.name.split('.')[0] in('torsop','cascop','visorp','viserap','piernap') else 'brazos' if o.name.split('.')[0] in('brazop','mano') else 'auto'
vs,fs=[],[]
for o in OBJ:
    if o in VOL or o.data.materials[0].name in('vidrio','lente') or o.get('pz',0) in(7,8,20,22,24,25,26,27):continue
    n=len(vs);vs+=[v.co.copy() for v in o.data.vertices];fs+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
n=len(vs);vs+=[V((-9,-9,0)),V((9,-9,0)),V((9,9,0)),V((-9,9,0))];fs.append((n,n+1,n+2,n+3));AR=BVHTree.FromPolygons(vs,fs)
SAL={}
for o in OBJ:
    bpy.context.view_layer.objects.active=o
    if o['bev']>0:aplica(o,'BEVEL',width=o['bev'],segments=1,limit_method='ANGLE',angle_limit=math.radians(o['ang']),harden_normals=False)
    for p in o.data.polygons:p.use_smooth=True
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38));me=o.data
    if not o.get('uv'):
        uv=me.uv_layers.new(name='UVMap').data
        for p in me.polygons:
            N=p.normal
            for l in p.loop_indices:
                x,y,z=me.vertices[me.loops[l].vertex_index].co;zo=1 if IMP is not None and abs(p.center.x)>W*.45 and p.center.z>cin(p.center.y) and yf-.02<p.center.y<yc+.05*K and abs(N.x)>.25*abs(N.z) else 1 if IMP is not None and abs(p.center.x)>W*.80 and p.center.z<cin(p.center.y) and abs(N.x)>.30*N.z and abs(N.x)>abs(N.y)*(.45 if F.get('src')=='HI' else .9) else 3 if F.get('src') in('HI','ES') and p.center.y>EJ[0]+R*1.05 and p.center.z<.59*K and N.z>.3 and abs(N.x)<.75 else 4 if F.get('src') in('HI','ES') and p.center.y<EJ[1]-R*1.05 and p.center.z<.59*K and abs(N.z)>.3 and abs(N.x)<.75 else 1 if abs(N.x)>max(abs(N.y)*.9,abs(N.z)*.75) else 2 if N.z>abs(N.y)*.62 else 3 if N.y>0 else 4;a,b=uvl(x,y,z,zo,-1 if N.x<0 else 1);uv[l].uv=(a/2048,1-b/2560)
    inv=-1 if o.name.startswith('forro') else 1;AO=np.ones(len(me.vertices))
    if o not in VOL:
        for i,v in enumerate(me.vertices):
            nn=v.normal;k=t=0;p=v.co+nn*.004
            for d in D:
                q=d if d.dot(nn)>0 else -d;w=q.dot(nn)
                if w<.05:continue
                h=AR.ray_cast(p+q*.003,q,1.1);t+=w;k+=w*(1 if h[0] is None else min(1,h[3]/1.1)**.7*.8+.08*(h[0].z<.001))
            AO[i]=k/t if t else 1
    me.calc_loop_triangles();nl=len(me.loops);lv=np.zeros(nl,np.int32);me.loops.foreach_get('vertex_index',lv);co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);nr=np.zeros(nl*3,np.float32);me.corner_normals.foreach_get('vector',nr);nr=nr.reshape(-1,3);u=np.zeros(nl*2,np.float32);me.uv_layers['UVMap'].data.foreach_get('uv',u);u=u.reshape(-1,2);tr=np.zeros(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',tr)
    dt=me.uv_layers.get('DET');u2=np.zeros(nl*2,np.float32)
    if dt:dt.data.foreach_get('uv',u2)
    u2=u2.reshape(-1,2)
    c=co[lv];A=np.zeros((nl,12),np.int32);A[:,10:12]=np.clip(np.round(u2*65535),0,65535);A[:,0]=np.round(c[:,0]*8000);A[:,1]=np.round(c[:,2]*8000);A[:,2]=np.round(-c[:,1]*8000);A[:,3]=np.round(nr[:,0]*127);A[:,4]=np.round(nr[:,2]*127);A[:,5]=np.round(-nr[:,1]*127);A[:,6]=np.clip(np.round(u[:,0]*65535),0,65535);A[:,7]=np.clip(np.round((1-u[:,1])*65535),0,65535);A[:,8]=np.round(np.clip(AO[lv],0,1)*255);A[:,9]=o.get('pz',0)
    SAL.setdefault((grupo(o),me.materials[0].name),[]).append((A,tr))
out=b'';H=[]
for (g,m),L in SAL.items():
    A=np.concatenate([a for a,_ in L]);k=0;T=[]
    for a,t in L:T.append(t+k);k+=len(a)
    T=np.concatenate(T);U,inv=np.unique(A,axis=0,return_inverse=True);T=inv.reshape(-1)[T].reshape(-1,3);T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    # orden por primer uso, comprime mejor
    pr=np.full(len(U),-1,np.int64);orden,idx=np.unique(T.reshape(-1),return_index=True);o2=orden[np.argsort(idx)];pr[o2]=np.arange(len(o2));U=U[o2];T=pr[T]
    b=U[:,0:3].astype('<i2').tobytes()+U[:,6:8].astype('<u2').tobytes()+U[:,3:6].astype('i1').tobytes()+U[:,8:10].astype('u1').tobytes()+(U[:,10:12].astype('<u2').tobytes() if ATL is not None and m=='piel' else b'');big=len(U)>65535;b+=b'\0'*(-len(b)%4);ib=T.reshape(-1).astype('<u4' if big else '<u2').tobytes();ib+=b'\0'*(-len(ib)%4);H.append([g,m,len(U),T.size,int(big),len(out)]+([1] if ATL is not None and m=='piel' else []));out+=b+ib
J['mallas']=H
if IMP is not None:
    J['mod']=1
    if ATL is not None:
        import io;from PIL import Image;w=io.BytesIO();Image.fromarray((np.clip(ATL,0,1)*255).astype('u1')).save(w,'WEBP',quality=86);w=w.getvalue();J['det']=[len(out),len(w)];out+=w+b'\0'*(-len(w)%4)
J['dig']=int(_B.DIG);J['fm']=[FMA.x,FMA.y,FMA.z];J['vol']=[VO.x,VO.z,-VO.y,math.radians(-22)];j=json.dumps(rd(J),separators=(',',':')).encode();j+=b' '*(-len(j)%4);DST=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/autos/');open(DST+ID+'.auto','wb').write(struct.pack('<I',len(j))+j+out);print(ID,'e=%.3f'%E_,'tri',sum(h[3] for h in H)//3,'KB',(len(j)+len(out))//1024)
