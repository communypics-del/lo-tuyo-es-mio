"""Arma los archivos de persona: python3 genera.py h|m [foto]  -> ../src/data/gente/<s>.bin (geometria con esqueleto) """
import sys;SX=sys.argv[1];FO='foto' in sys.argv
from ve import *
import bmesh,json,struct,time
from mathutils import Vector as Q
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True);B=mh._b;s='male' if SX=='h' else 'female'
MZ={f'caucasian-{s}-young':1,f'universal-{s}-young-averagemuscle-averageweight':1}
V=mh.cuerpo(MZ);CZ=lambda a:np.stack([a[:,0]*.1,-a[:,2]*.1,a[:,1]*.1],1)  # a metros, z arriba, mira a -y
P=CZ(V)
# ---------- esqueleto chico
H=lambda b,e='head':CZ(mh.hueso(V,b,e)[None])[0]
HU=[('cad',None,H('spine05')*[0,1,1]+[0,0,-.03]),('es1','cad',H('spine04')),('es2','es1',H('spine02')),('es3','es2',(H('spine01')+H('spine02'))/2),('cue','es3',H('neck01')),('cab','cue',H('head'))]
for l in 'LR':
    HU+=[('cla'+l,'es3',H('clavicle.'+l)),('bra'+l,'cla'+l,H('upperarm01.'+l)),('ant'+l,'bra'+l,H('lowerarm01.'+l)),('gir'+l,'ant'+l,(H('lowerarm01.'+l)+H('wrist.'+l))/2),('man'+l,'gir'+l,H('wrist.'+l))]
    for f in range(1,6):
        for k in range(1,4):HU.append((f'd{f}{k}{l}','man'+l if k==1 else f'd{f}{k-1}{l}',H(f'finger{f}-{k}.{l}')))
    HU+=[('mus'+l,'cad',H('upperleg01.'+l)),('pan'+l,'mus'+l,H('lowerleg01.'+l)),('pie'+l,'pan'+l,H('foot.'+l)),('ded'+l,'pie'+l,H('toe1-1.'+l))]
for l in 'LR':HU.append(('hom'+l,'cla'+l,H('upperarm01.'+l)))
NH=[h[0] for h in HU];IH={n:i for i,n in enumerate(NH)}
def mapa(b):
    l=b[-1] if b[-2:] in('.L','.R') else '';c=b[:-2] if l else b
    if c.startswith('finger'):return f'd{c[6]}{c[8]}{l}'
    if c.startswith('metacarpal') or c=='wrist':return 'man'+l
    if c.startswith('toe'):return 'ded'+l
    for k,v in(('root','cad'),('pelvis','cad'),('spine05','cad'),('spine04','es1'),('spine03','es1'),('spine02','es2'),('spine01','es3'),('breast','es3'),('neck','cue'),('clavicle','cla'),('shoulder','cla'),('upperarm','bra'),('lowerarm01','ant'),('lowerarm02','gir'),('upperleg','mus'),('lowerleg','pan'),('foot','pie')):
        if c.startswith(k):return v+(l if v in('cla','bra','ant','gir','mus','pan','pie') else '')
    return 'cab'
nv=len(P);WB=np.zeros((nv,len(NH)),np.float32)
for b,q in mh.PW.items():
    j=IH[mapa(b)];a=np.array(q)
    if len(a):np.add.at(WB,(a[:,0].astype(int),j),a[:,1])
cuv=np.array(sorted({v for k,g in enumerate(B[4]) if g=='body' for v in B[2][k]}));WB/=np.maximum(1e-6,WB.sum(1,keepdims=True))
KB=KDTree(len(cuv))
for i,v in enumerate(cuv):KB.insert(P[v],int(v))
KB.balance()
def pesos(X,n=5):
    W=np.zeros((len(X),len(NH)),np.float32)
    for i,x in enumerate(X):
        for c,j,d in KB.find_n(x,n):W[i]+=WB[j]/(d*d+1e-6)
    return W/W.sum(1,keepdims=True)
def grupo(g):return [k for k,x in enumerate(B[4]) if x==g]
BC=grupo('body')
SAL=[]  # piezas: nombre, material, P, N, uv, W, tris, ao
def normales(X,T,gr=None):
    f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);N=np.zeros_like(X)
    for k in range(3):np.add.at(N,T[:,k],f)
    if gr is not None:
        u,iv=np.unique(gr,return_inverse=True);M=np.zeros((len(u),3));np.add.at(M,iv,N);N=M[iv]
    return N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
def suma(n,mat,X,Tv,UV=None,Tt=None,W=None,N=None,ao=1):
    """Tv: caras por vertice, Tt: caras por uv; parte los vertices que tienen mas de una uv"""
    Tv=np.asarray(Tv);X=np.asarray(X,float)
    if N is None:N=normales(X,Tv)
    if W is None:W=pesos(X)
    if UV is None:UV=np.zeros((len(X),2));Tt=Tv
    if Tt is None:Tt=Tv
    k=Tv.ravel().astype(np.int64)*(len(UV)+1)+Tt.ravel();u,ix,iv=np.unique(k,return_index=True,return_inverse=True);a=Tv.ravel()[ix];b=Tt.ravel()[ix]
    SAL.append(dict(n=n,m=mat,P=X[a],N=N[a],U=np.asarray(UV)[b],W=W[a],T=iv.reshape(-1,3),ao=ao if np.isscalar(ao) else ao[a]))
    print(n,mat,len(a),len(Tv))
def rigido(n,h):
    W=np.zeros((n,len(NH)),np.float32);W[:,IH[h]]=1;return W
# ---------- buzo: tela
def buzo():
    tk=grupo('helper-tights');t=malla('t',V,B[1],[B[2][k] for k in tk],[B[3][k] for k in tk]);cu=malla('b',V,B[1],[B[2][k] for k in BC],[B[3][k] for k in BC])
    for o in(cu,t):
        b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(b,faces=b.faces)
        if o is t:
            bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004);zt=H('foot.L')[2]+.035;bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<zt],context='VERTS');uvl=b.loops.layers.uv.active
        b.to_mesh(o.data);b.free()
    m=t.modifiers.new('s','SUBSURF');m.levels=1;bpy.context.view_layer.objects.active=t;bpy.ops.object.modifier_apply(modifier='s')
    CI=H('spine04')[2]-.045;CT=H('neck01')[2]+.017;PU=H('wrist.L');z0=min(v.co.z for v in t.data.vertices)
    nn=[v.normal.copy() for v in t.data.vertices]
    for v,n in zip(t.data.vertices,nn):v.co+=n*(.013+.007*max(0,min(1,(z0+.25-v.co.z)/.2)))
    for v in t.data.vertices:v.co.x=max(v.co.x,.003) if v.co.x>0 else v.co.x
    R0=np.array([v.co for v in t.data.vertices])
    g=t.vertex_groups.new(name='pin')
    for v in t.data.vertices:
        x,y,z=v.co;ax=abs(x);w=0
        if z>CT and ax<.12:w=1
        if (Q((ax,y,z))-Q(PU)).length<.05 and ax>PU[0]-.03:w=1
        if abs(z-CI)<.016 and ax<.25:w=1
        if z<z0+.012:w=.8
        if z>CT-.09 and .08<ax<.22:w=max(w,.04)
        if w:g.add([v.index],w,'REPLACE')
    cu.modifiers.new('c','COLLISION');cu.collision.thickness_outer=.004;cu.collision.cloth_friction=12
    c=t.modifiers.new('cl','CLOTH');q=c.settings;q.quality=7;q.mass=.35;q.tension_stiffness=22;q.compression_stiffness=22;q.shear_stiffness=8;q.bending_stiffness=.35;q.vertex_group_mass='pin';q.pin_stiffness=1;q.shrink_min=-.08;q.air_damping=3;c.collision_settings.collision_quality=3;c.collision_settings.distance_min=.004;c.collision_settings.use_self_collision=False
    sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=48;c.point_cache.frame_end=48
    for f in range(1,49):sc.frame_set(f)
    me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));X=np.array([v.co for v in me.vertices]);F=[list(p.vertices) for p in me.polygons]
    for o in(t,cu):bpy.data.objects.remove(o)
    # cinto: se marca un poco para adentro
    return R0,X,F,CI,CT,z0
fc='/tmp/juegos/buzo_'+SX+'.npz'
if os.path.exists(fc) and 'tela' not in sys.argv:d=np.load(fc,allow_pickle=True);R0,X,F,CI,CT,z0=[d[k] for k in('a','b','c','d','e','f')];F=[list(x) for x in F]
else:
    R0,X,F,CI,CT,z0=buzo();np.savez(fc,a=R0,b=X,c=np.array(F,object),d=CI,e=CT,f=z0)
CI,CT,z0=float(CI),float(CT),float(z0)
# las arrugas se suavizan (solo el corrimiento de la tela, no la forma del cuerpo)
_e=np.unique(np.sort(np.array([(a,b) for f in F for a,b in zip(f,f[1:]+f[:1])]),1),axis=0);_g=np.zeros(len(X));np.add.at(_g,_e[:,0],1);np.add.at(_g,_e[:,1],1)
def alisa(D,n):
    for _ in range(n):
        A=np.zeros_like(D);np.add.at(A,_e[:,0],D[_e[:,1]]);np.add.at(A,_e[:,1],D[_e[:,0]]);D=D*.5+.5*A/np.maximum(1,_g)[:,None]
    return D
_D=np.array(X)-np.array(R0);X=np.array(R0)+alisa(_D,6)*.45+alisa(_D,2)*.38
_q=(X[:,2]>CT-.004)&(abs(X[:,0])<.12);_c=X[_q].mean(0);X[_q,:2]=_c[:2]+(X[_q,:2]-_c[:2])*.93;X[_q,2]=np.minimum(X[_q,2],CT+.010)
# la manga entra en el puno del guante: en la muneca se afina
def eje_(P_,l):
    w,e=H('wrist.'+l),H('lowerarm01.'+l);d=(w-e)/np.linalg.norm(w-e);t=(P_-w)@d;q=P_-w-t[:,None]*d;return t,q,np.linalg.norm(q,axis=1),w,d
RM=1. if SX=='h' else .88
for l,sg in(('L',1),('R',-1)):
    t,q,rr_,w,d=eje_(X,l);k=(rr_<.12)&(X[:,0]*sg>.1)&(t>-.105);lim=np.interp(t,[-.105,-.068,-.03,.03],[.060,.0425,.030,.020])*RM;n_=k&(rr_>lim);X[n_]=w+t[n_,None]*d+q[n_]*(lim[n_]/rr_[n_])[:,None]
# mapa de pintura del buzo (0..1): torso [0,.56]x[0,.42], brazos, piernas. Todo a 1 m = .5
WX=pesos(R0,5)
def suaviza(W,F,n,mk=None):
    # reparte los pesos entre vecinos: el hombro y la ingle doblan sin escalones
    e=np.unique(np.sort(np.array([(a,b) for f in F for a,b in zip(f,f[1:]+f[:1])]),1),axis=0);g=np.zeros(len(W));np.add.at(g,e[:,0],1);np.add.at(g,e[:,1],1)
    for _ in range(n):
        A=np.zeros_like(W);np.add.at(A,e[:,0],W[e[:,1]]);np.add.at(A,e[:,1],W[e[:,0]]);A/=np.maximum(1,g)[:,None];k=.5 if mk is None else .5*mk[:,None];W=W*(1-k)+A*k
    return W/W.sum(1,keepdims=True)
WX0=WX.copy()
_h=H('upperarm01.L');_c=H('upperleg01.L');_ax=np.stack([abs(R0[:,0]),R0[:,1],R0[:,2]],1);_m=np.maximum(np.clip(1.6-np.linalg.norm(_ax-_h,axis=1)/.145,0,1),np.clip(1.5-np.linalg.norm(_ax-_c-[0,0,-.02],axis=1)/.15,0,1)*.7)
WX=suaviza(suaviza(WX,F,70,_m),F,6)
def muneca(Y,W):
    W=W.copy()
    for l,sg in(('L',1),('R',-1)):
        t,q,rr_,w,d=eje_(Y,l);k=(rr_<.10)&(Y[:,0]*sg>.1)&(t>-.13)&(t<.05);u=np.clip((t+.13)/.05,0,1);u=u*u*(3-2*u);m=np.clip((t+.045)/.06,0,1);m=m*m*(3-2*m);Z=np.zeros_like(W);Z[:,IH['gir'+l]]=1-m;Z[:,IH['man'+l]]=m;W[k]=W[k]*(1-u[k,None])+Z[k]*u[k,None]
    return W
WX=muneca(R0,WX)
IB=[IH[k+l] for l in 'LR' for k in('bra','ant','gir','man')];IP=[[IH[k+l] for k in('mus','pan','pie')] for l in 'LR']
ES=.52
def limbo(p,A,l,arr):
    """largo y angulo sobre una linea quebrada A; angulo 0 = afuera/arriba"""
    best=None;ac=0
    for a,b in zip(A[:-1],A[1:]):
        d=b-a;L=np.linalg.norm(d);d=d/L;t=np.dot(p-a,d);tt=max(0 if ac else -9,min(L if b is not A[-1] else 9,t));q=a+d*tt;r=p-q;D=np.linalg.norm(r)
        if best is None or D<best[0]:
            u=arr-d*np.dot(arr,d);u/=np.linalg.norm(u);w=np.cross(d,u);best=(D,ac+tt,math.atan2(np.dot(r,w),np.dot(r,u)))
        ac+=L
    return best[1],best[2]
xh=H('upperarm01.L')[0];reg=[];CR=.02+H('upperleg01.L')[2]-.075
def zona(f):
    c=R0[f].mean(0);w=WX0[f].mean(0);l=0 if c[0]>0 else 1
    if w[IB[:4]].sum()>.5:return 1
    if w[IB[4:]].sum()>.5:return 2
    if c[2]<CR+.0:return 3 if c[0]>0 else 4
    return 0
AR={1:([H('upperarm01.L'),H('lowerarm01.L'),H('wrist.L')],np.array([.7,0,.7])),2:([H('upperarm01.R'),H('lowerarm01.R'),H('wrist.R')],np.array([-.7,0,.7])),3:([H('upperleg01.L'),H('lowerleg01.L'),H('foot.L')],np.array([1.,0,0])),4:([H('upperleg01.R'),H('lowerleg01.R'),H('foot.R')],np.array([-1.,0,0]))}
UV=[];TV=[];TT=[];cx=np.array([0,R0[(abs(R0[:,2]-.35)<.1)&(abs(R0[:,0])<.05)][:,1].mean(),0])
# arco real del pecho para que las letras no se deformen
an=np.linspace(-math.pi,math.pi,361);rr=np.array([1/math.sqrt((math.sin(a)/.19)**2+(math.cos(a)/.125)**2) for a in an]);px=np.stack([rr*np.sin(an),rr*np.cos(an)],1);al=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(px,axis=0),axis=1))]);al-=al[180]
for f in F:
    z=zona(f);ps=R0[f];uv=[]
    if z==0:
        A=[math.atan2(p[0],-(p[1]-cx[1])) for p in ps];m=A[0]
        for p,a in zip(ps,A):
            if a-m>math.pi:a-=2*math.pi
            if a-m<-math.pi:a+=2*math.pi
            e=np.interp(a,an,al) if abs(a)<=math.pi else math.copysign(al[-1]+(abs(a)-math.pi)*.125,a)
            uv.append((.28+e*ES,(CT+.03-p[2])*ES+.01))
    else:
        A,ar=AR[z];r=.055 if z<3 else .088;q=[limbo(p,A,0,ar) for p in ps];m=q[0][1]
        for L,a in q:
            if a-m>math.pi:a-=2*math.pi
            if a-m<-math.pi:a+=2*math.pi
            sg=1 if z in(2,4) else -1
            if z<3:uv.append(({1:.70,2:.90}[z]+a*r*ES*sg,.05+L*ES))
            else:uv.append(({3:.20,4:.56}[z]+a*r*ES*sg,.47+L*ES))
    for k in range(1,len(f)-1):
        TV.append([f[0],f[k],f[k+1]]);n=len(UV);UV+=[uv[0],uv[k],uv[k+1]];TT.append([n,n+1,n+2])
UV=np.array(UV);print('uv',UV.min(0),UV.max(0));r_,iv=np.unique(np.round(UV,5),axis=0,return_inverse=True);TT=iv.reshape(-1)[np.array(TT)];UV=r_
TV=np.array(TV);f=np.cross(X[TV[:,1]]-X[TV[:,0]],X[TV[:,2]]-X[TV[:,0]])
if (f*(X[TV].mean(1)-[0,0,.1])*[1,1,0]).sum()<0:TV=TV[:,::-1];TT=TT[:,::-1]
def oclu(X,N,arb,n=26,L=.25):
    rng=np.random.default_rng(1);D=rng.normal(size=(n,3));D/=np.linalg.norm(D,axis=1,keepdims=True);r=np.ones(len(X))
    for i,(x,nn) in enumerate(zip(X,N)):
        k=t=0
        for d in D:
            w=d@nn
            if w<0:d=-d;w=-w
            h=arb.ray_cast(Q(x+nn*.003),Q(d),L);t+=w;k+=w*(1 if h[0] is None else .15+.6*h[3]/L)
        r[i]=k/t
    return r
arb=BVHTree.FromPolygons([Q(x) for x in X],[tuple(int(i) for i in t) for t in TV]);NX=normales(X,TV);suma('buzo','buzo',X,TV,UV,TT,WX,NX,.42+.58*oclu(X,NX,arb))
# cuello, puños, cinto: tiras con volumen
def anillo(sel,ex,alt,esp,n,mat,eje=(0,0,1),cen=None,m=40,pf=None):
    e=Q(eje).normalized();a=e.orthogonal().normalized();b=e.cross(a);C=Q(cen);pts=X[sel];S=[]
    r=np.zeros(m);
    for p in pts:
        q=Q(p)-C;k=int((math.atan2(q.dot(b),q.dot(a))/(2*math.pi)%1)*m)%m;r[k]=max(r[k],math.hypot(q.dot(a),q.dot(b)))
    for k in range(m):
        if r[k]==0:r[k]=max(r[k-1],r[(k+1)%m])
    r=(np.roll(r,1)+2*r+np.roll(r,-1))/4;r=(np.roll(r,1)+2*r+np.roll(r,-1))/4;vs=[];pf=pf or [(-alt/2,-.004),(-alt/2,esp*.7),(-alt/2+.003,esp),(alt/2-.003,esp),(alt/2,esp*.7),(alt/2,-.006)]
    for h,o in pf:
        for k in range(m):t=2*math.pi*k/m;vs.append(C+e*(h+ex)+(a*math.cos(t)+b*math.sin(t))*(r[k]+o))
    T=[];uv=[]
    for i in range(len(pf)-1):
        for k in range(m):
            p,q=i*m+k,i*m+(k+1)%m;T+=[[p,q,q+m],[p,q+m,p+m]]
    vs=np.array(vs);T=np.array(T);f=np.cross(vs[T[:,1]]-vs[T[:,0]],vs[T[:,2]]-vs[T[:,0]])
    if ((vs[T].mean(1)-np.array(C))*f).sum()<0:T=T[:,::-1]
    suma(n,mat,vs,T,W=pesos(vs))
anillo(abs(X[:,2]-CI)<.02,0,.040,.004,'cinto','cinto',cen=(0,cx[1],CI),m=56)
se=(X[:,2]>CT)&(abs(X[:,0])<.12);cc=X[se].mean(0);anillo(se,.0,.036,.002,'cuello','cinto',cen=(0,cc[1],CT+.012),m=56,pf=[(-.022,-.003),(-.020,.0035),(-.014,.0050),(-.004,.0030),(.006,.0),(.013,-.0025),(.017,-.005),(.018,-.0075),(.015,-.0095),(.0,-.0085)]);SAL[-1]['W']=suaviza_c=np.tile(np.eye(len(NH),dtype=np.float32)[IH['es3']]*.62+np.eye(len(NH),dtype=np.float32)[IH['cue']]*.38,(len(SAL[-1]['W']),1))
# terminacion elastica del pantalon, metida en la botita
for l,sg in(('L',1),('R',-1)):
    q=(X[:,2]<z0+.05)&(X[:,0]*sg>0);cc=X[q].mean(0);X[(X[:,2]<z0+.022)&(X[:,0]*sg>0)]*=1;anillo(q,.0,.040,.003,'tob'+l,'cinto',cen=(cc[0],cc[1],z0+.012),m=30)
# ---------- piel: cabeza+cuello, manos; uv original
Tb,Ttb=mh.tri([B[2][k] for k in BC],[B[3][k] for k in BC]);NB=normales(P,Tb);W3=WB[Tb].mean(1)
hd=W3[:,[IH['cab'],IH['cue']]].sum(1)>.35;suma('cabeza','piel',P,Tb[hd],B[1],Ttb[hd],WB,NB)
for l in 'LR':
    ii=[i for i,n in enumerate(NH) if n[-1]==l and(n[0]=='d' and n[1].isdigit() or n[:3]=='man')];hn=W3[:,ii].sum(1)>.42;hp=(W3[:,ii].sum(1)>.05);suma('mano'+l,'piel',P,Tb[hp],B[1],Ttb[hp],WB,NB)
    G=P+NB*.0022;ag=np.ones(len(G));ii=np.unique(Tb[hn]);ag[ii]=np.clip(oclu(G[ii],NB[ii],BVHTree.FromPolygons([Q(x) for x in G],[tuple(int(i) for i in t) for t in Tb[hn]]),30,.035)*1.15,0,1)**1.4;suma('guante'+l,'guante',G,Tb[hn],B[1],Ttb[hn],WB,None,ag)
    # puño del guante: tubo que tapa la muñeca
    w,e=H('wrist.'+l),H('lowerarm01.'+l);d=Q(w-e).normalized();mm=36;S=[];cen=Q(w)
    a=Q((0,1,0));a=(a-d*a.dot(d)).normalized();b=d.cross(a);pv=P[[v for v in cuv if WB[v,IH['man'+l]]+WB[v,IH['gir'+l]]>.6]]
    vs=[];pf=[(-.074,.0455),(-.078,.0480),(-.076,.0502),(-.066,.0500),(-.045,.0470),(-.02,.0418),(.0,.0368),(.012,.0372),(.022,.0360),(.028,.0325)]
    for h,r in pf:
        for k in range(mm):t=2*math.pi*k/mm;vs.append(cen+d*h+(a*math.cos(t)*1.0+b*math.sin(t)*(.82 if h>-.01 else .95))*r*(1 if SX=='h' else .88))
    T=[]
    for i in range(len(pf)-1):
        for k in range(mm):p,q=i*mm+k,i*mm+(k+1)%mm;T+=[[p,q,q+mm],[p,q+mm,p+mm]]
    vs=np.array(vs);T=np.array(T);f=np.cross(vs[T[:,1]]-vs[T[:,0]],vs[T[:,2]]-vs[T[:,0]])
    if ((vs[T].mean(1)-np.array(cen))*f).sum()<0:T=T[:,::-1]
    Wp=muneca(vs,pesos(vs));suma('punio'+l,'guante2',vs,T,W=Wp)
# pasamontanas: cabeza agrandada, la cara queda abierta en los ojos
hb=W3[:,[IH['cab'],IH['cue']]].sum(1)>.6;c=P[Tb].mean(1);oj=H('eye.L') if 'eye.L' in mh.SK['bones'] else None
ab=None
PP=P+NB*.0035;el=lambda q:np.sqrt((q[:,0]/.056)**2+((q[:,2]-oj[2]+.004)/.030)**2);fr_=(P[:,1]<oj[1]+.045);e_=el(PP);mv=0
ab=(c[:,1]<oj[1]+.045)&(el(PP[Tb].mean(1))<.999);suma('pasa','tela',PP,Tb[hb],B[1],Ttb[hb],WB)
ab=0&(c[:,1]<oj[1]+.018)&(abs(c[:,2]-oj[2]+.004)<.030)&(abs(c[:,0])<.058)
# ojos, cejas, pelos, calzado
def prenda(d,q,n,mat,rig=None):
    k=mh.ropa(mh.A+f'{d}/{q}/{q}.mhclo',V);T,Tt=mh.tri(k['F'],k['FT']);Y=CZ(k['V']);suma(n,mat,Y,T,k['T'],Tt,rigido(len(Y),rig) if rig else pesos(Y,3));return k
prenda('eyes','low-poly','ojos','ojos','cab');prenda('eyebrows','eyebrow001' if SX=='h' else 'eyebrow006','cejas','cejas','cab')
for i,q in enumerate(['short01','short02','short03','short04','afro01'] if SX=='h' else ['ponytail01','bob01','long01','short04','braid01']):prenda('hair',q,'pelo%d'%i,'pelo%d'%i,'cab' if SX=='h' or i==3 else None)
k=prenda('clothes','shoes05','zapa','zapa');tapz=set(k['bo'].tolist())
# caña de la botita: sigue el tobillo
for l in 'LR':
    c0=Q(H('foot.'+l));vs=[];mm=32;pf=[(-.030,1.12),(.0,1.06),(.03,1.0),(.05,.98),(.065,.96),(.072,.95),(.074,.93),(.07,.90)];sg=[v for v in cuv if WB[v,IH['pan'+l]]+WB[v,IH['pie'+l]]>.5]
    for h,e in pf:
        z=c0.z+h;q=P[sg];q=q[abs(q[:,2]-z)<.014];cc=q.mean(0);rx=(q[:,0].max()-q[:,0].min())/2;ry=(q[:,1].max()-q[:,1].min())/2;cy=(q[:,1].max()+q[:,1].min())/2;cxx=(q[:,0].max()+q[:,0].min())/2
        if h<.02:ry=min(ry,.052);cy=c0.y+.0 if h<0 else cy
        for k in range(mm):t=2*math.pi*k/mm;vs.append((cxx+math.cos(t)*(rx+.007)*e,cy+math.sin(t)*(ry+.008)*e,z))
    T=[]
    for i in range(len(pf)-1):
        for k in range(mm):p,q=i*mm+k,i*mm+(k+1)%mm;T+=[[p,q,q+mm],[p,q+mm,p+mm]]
    vs=np.array(vs);suma('cana'+l,'bota',vs,np.array(T),np.array([[k%mm/mm,k//mm/8] for k in range(len(vs))]),W=pesos(vs))
# ---------- cascos
cab=P[[v for v in cuv if WB[v,IH['cab']]>.9]];ct=Q((0,(cab[:,1].max()+cab[:,1].min())/2+.004,cab[:,2].max()-.108));print('cabeza',np.ptp(cab,axis=0),ct,'ojo',oj)
AX,AY,AZ=.127,.152,.140
def sup(x,y,z,ch=0):
    # deformacion del elipsoide: nuca mas llena, mentonera si ch
    if y<0 and z<0:y*=1+ch*min(1,-z/.05)*.13
    if z<-.03:x*=1-.10*min(1,(-z-.03)/.09)
    return x,y,z
def esfera(ch,nu=80,nv_=52):
    v=[];f=[]
    for j in range(nv_+1):
        for i in range(nu):a=2*math.pi*i/nu;b=math.pi*(j/nv_-.5);v.append(sup(AX*math.cos(b)*math.sin(a),-AY*math.cos(b)*math.cos(a),AZ*math.sin(b)*(1 if b>0 else 1.04),ch))
    for j in range(nv_):
        for i in range(nu):
            a,b=j*nu+i,j*nu+(i+1)%nu;q=[a,b,b+nu,a+nu];f.append(q)
    return v,f
def suav(p,n=5):
    r=[];N_=len(p)
    for i in range(N_):
        a,b,c,d=[np.array(p[(i+k)%N_],float) for k in(-1,0,1,2)]
        for k in range(n):t=k/n;r.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return r
def obje(n,v,f):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-6);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);return o
def corta(o,perf):
    n=len(perf);v=[(s,-y,z) for s in(-.3,.3) for y,z in perf];f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];c=obje('c',v,f);m=o.modifiers.new('b','BOOLEAN');m.object=c;m.operation='DIFFERENCE';m.solver='EXACT';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(c)
def tubo(pts,r,k=8,cer=False):
    pts=[Q(p) for p in pts];n=len(pts);v=[];u=None
    for i,p in enumerate(pts):
        t=((pts[(i+1)%n] if cer or i<n-1 else p)-(pts[i-1] if cer or i else p)).normalized();u=(u-t*u.dot(t)).normalized() if u else t.orthogonal().normalized();w=t.cross(u);rr=r(i/(n-1)) if callable(r) else r
        v+=[p+(u*math.cos(2*math.pi*j/k)+w*math.sin(2*math.pi*j/k))*rr for j in range(k)]
    f=[]
    for i in range(n if cer else n-1):
        for j in range(k):a=i*k+j;b=i*k+(j+1)%k;q=(i+1)%n*k;f+=[[a,b,q+(j+1)%k],[a,q+(j+1)%k,q+j]]
    return np.array([tuple(p) for p in v]),np.array(f)
def pon(n,mat,v,T,uv=None,N=None):
    v=np.asarray(v,float);suma(n,mat,v+np.array(ct),T,uv,None,rigido(len(v),'cab'),N)
def uvc(v):  # pintura del casco: angulo y alto
    v=np.asarray(v);return np.stack([np.arctan2(v[:,0],-v[:,1])/(2*math.pi)+.5,np.clip(.5-v[:,2]/.29,0,1)],1)
def casco(n,ab,ch,bajo):
    v,f=esfera(ch);o=obje(n,v,f);corta(o,[(-.3,-.4)]+[(.3,-.4)]+bajo[::-1]);corta(o,ab)
    me=o.data;b=bmesh.new();b.from_mesh(me);
    def fuera(p):
        x,y,z=p.x,p.y,p.z
        if z<-.03:x/=1-.10*min(1,(-z-.03)/.09)
        if y<0 and z<0:y/=1+ch*min(1,-z/.05)*.13
        return abs((x/AX)**2+(y/AY)**2+(z/(AZ*(1 if z>0 else 1.04)))**2-1)
    bmesh.ops.delete(b,geom=[q for q in b.faces if fuera(q.calc_center_median())>.06 or max(fuera(v.co) for v in q.verts)>.03],context='FACES');bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');bmesh.ops.triangulate(b,faces=b.faces);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0007);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.verts.ensure_lookup_table()
    v=np.array([x.co for x in b.verts]);T=np.array([[x.index for x in q.verts] for q in b.faces]);b.verts.index_update()
    # bordes en orden
    bo={}
    for e in b.edges:
        if len(e.link_faces)==1:
            for a,c in((e.verts[0],e.verts[1]),(e.verts[1],e.verts[0])):bo.setdefault(a.index,[]).append(c.index)
    lz=[];us=set()
    for a in bo:
        if a in us:continue
        l=[a];us.add(a)
        while True:
            q=[c for c in bo[l[-1]] if c not in us]
            if not q:break
            l.append(q[0]);us.add(q[0])
        if len(l)>12:lz.append(l)
    b.free();bpy.data.objects.remove(o)
    if (np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])*v[T].mean(1)).sum()<0:T=T[:,::-1]
    N=v/np.array([AX,AY,AZ])**2;N/=np.linalg.norm(N,axis=1,keepdims=True)
    if ch:N=normales(v,T)
    # uv con costura atras
    uv=uvc(v)[T.ravel()].reshape(-1,3,2);m=np.ptp(uv[:,:,0],axis=1)>.5;uv[m,:,0]=np.where(uv[m,:,0]<.5,uv[m,:,0]+1,uv[m,:,0]);uq,ui=np.unique(np.round(uv.reshape(-1,2),5),axis=0,return_inverse=True);suma(n,'casco',v+np.array(ct),T,uq,ui.reshape(-1,3),rigido(len(v),'cab'),N)
    vi=v-N*.020;pon(n+'_f','forro',vi,T[:,::-1],None,-N)
    for i,l in enumerate(lz):
        q=v[l]-N[l]*.009;q=(np.roll(q,1,0)+q*2+np.roll(q,-1,0))/4;keep=[0]
        for k in range(1,len(q)):
            if np.linalg.norm(q[k]-q[keep[-1]])>.007:keep.append(k)
        q=q[keep];k=8;m_=len(q);nn=N[np.array(l)[keep]];vv=[]
        for j in range(m_):
            t=q[(j+1)%m_]-q[j-1];t/=np.linalg.norm(t);w=np.cross(t,nn[j]);w/=np.linalg.norm(w)
            for a in range(k):A=2*math.pi*a/k;vv.append(q[j]+nn[j]*math.cos(A)*.0125+w*math.sin(A)*.0062)
        F_=[]
        for j in range(m_):
            for a in range(k):p,r=j*k+a,j*k+(a+1)%k;s_=(j+1)%m_*k;F_+=[[p,r,s_+(a+1)%k],[p,s_+(a+1)%k,s_+a]]
        vv=np.array(vv);F_=np.array(F_);ce=np.repeat(q,k,0)
        if (np.cross(vv[F_[:,1]]-vv[F_[:,0]],vv[F_[:,2]]-vv[F_[:,0]])*(vv[F_].mean(1)-ce[F_].mean(1))).sum()<0:F_=F_[:,::-1]
        pon(n+'_g%d'%i,'goma',vv,F_)
bajo=[(-.3,-.100),(-.16,-.104),(-.06,-.121),(.02,-.128),(.09,-.133),(.16,-.136),(.3,-.136)]
casco('jet',suav([(.30,.062),(.12,.060),(.070,.050),(.046,.020),(.045,-.030),(.062,-.075),(.088,-.110),(.100,-.18),(.2,-.25),(.30,-.2)]),0,bajo)
casco('inte',suav([(.30,.052),(.12,.052),(.066,.044),(.044,.016),(.047,-.016),(.075,-.036),(.13,-.044),(.30,-.044)]),1,[(-.3,-.100),(-.16,-.104),(-.06,-.121),(.02,-.132),(.09,-.142),(.16,-.146),(.3,-.146)])
def parche(e,a0,a1,z0f,z1f,nu=40,nv_=8,ch=0):
    v=[];uv=[]
    for j in range(nv_+1):
        for i in range(nu+1):
            a=a0+(a1-a0)*i/nu;z=z0f(a)+(z1f(a)-z0f(a))*j/nv_;r=math.sqrt(max(.02,1-(z/AZ)**2));x,y,zz=sup(AX*r*math.sin(a),-AY*r*math.cos(a),z,ch);n=Q((x/AX**2,y/AY**2,z/AZ**2)).normalized();v.append(Q((x,y,z))+n*e);uv.append((i/nu,j/nv_))
    T=[]
    for j in range(nv_):
        for i in range(nu):a=j*(nu+1)+i;T+=[[a,a+1,a+nu+2],[a,a+nu+2,a+nu+1]]
    v=np.array([tuple(p) for p in v]);T=np.array(T)
    if (np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])*v[T].mean(1)).sum()<0:T=T[:,::-1]
    return v,T,np.array(uv)
def grueso(v,T,uv,g):
    N=normales(v,T);n=len(v);e={}
    for t in T:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):e[(a,b)]=1
    B_=[(a,b) for a,b in e if (b,a) not in e];T2=np.concatenate([T,T[:,::-1]+n,np.array([[a,a+n,b+n] for a,b in B_]),np.array([[a,b+n,b] for a,b in B_])]);return np.concatenate([v,v-N*g]),T2,np.concatenate([uv,uv])
# visera (pico) con sus alas y tornillos
nu=48;v=[];uv=[];nt=9
for j in range(nt+1):
    t=j/nt
    for i in range(nu+1):
        a=-1.62+3.24*i/nu;c=max(0,math.cos(a*.93));zb=.020+.060*c**.8;z1=zb-.052+.030*c;L=.092*c**1.15
        if t<.45:q=t/.45;z=zb+.022*(1-q)*c**.5+(.0 if c else 0)-(1-c)*.055*q;e=.0125+.0015*q;ex=0
        else:q=(t-.45)/.55;z=zb-(1-c)*.055+q*(-.012*c);e=.014;ex=L*q
        r=math.sqrt(max(.02,1-(z/AZ)**2));x,y=(AX*r+e)*math.sin(a),-(AY*r+e)*math.cos(a);v.append((x*(1+ex*.10/.127),y-ex,z-ex*.16));uv.append((i/nu,t))
T=[]
for j in range(nt):
    for i in range(nu):a=j*(nu+1)+i;T+=[[a,a+1,a+nu+2],[a,a+nu+2,a+nu+1]]
v=np.array(v);T=np.array(T)
if (np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])*(v[T].mean(1)*[1,1,0]+[0,0,.1])).sum()<0:T=T[:,::-1]
v,T,uv=grueso(v,T,np.array(uv),.0035);pon('jet_p','pico',v,T,uv)
def tornillo(n,a,z,r=.0085):
    q=math.sqrt(1-(z/AZ)**2);p=Q((AX*q*math.sin(a),-AY*q*math.cos(a),z));d=Q((p.x/AX**2,p.y/AY**2,p.z/AZ**2)).normalized();u=d.orthogonal().normalized();w=d.cross(u);v=[];T=[];pf=[(.006,r),(.0165,r),(.018,r*.82),(.016,r*.6),(.016,0)]
    for h,rr in pf:v+=[tuple(p+d*h+(u*math.cos(2*math.pi*k/14)+w*math.sin(2*math.pi*k/14))*rr) for k in range(14)]
    for i in range(4):
        for k in range(14):a_,b=i*14+k,i*14+(k+1)%14;T+=[[a_,b,b+14],[a_,b+14,a_+14]]
    v=np.array(v);T=np.array(T)
    if (np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])@np.array(d)).sum()<0:T=T[:,::-1]
    return v,T
def junta(L):
    v=[];T=[];o=0
    for a,b in L:v.append(a);T.append(b+o);o+=len(a)
    return np.concatenate(v),np.concatenate(T)
pon('jet_t','metal',*junta([tornillo('',s*a,z) for s in(-1,1) for a,z in((1.52,.034),(1.22,-.008))]))
pon('jet_b','goma',*junta([tornillo('',s*a,z,.006) for s in(-1,1) for a,z in((1.50,-.088),(1.36,-.094))]))
v,T,uv=parche(.010,-1.16,1.16,lambda a:.055-.02*abs(a)/1.16,lambda a:-.050+.028*abs(a)/1.16);pon('jet_v','visor',v,T,uv)
# microfono y correa
v,T=tubo([(.088,-.075,-.060),(.082,-.100,-.066),(.060,-.128,-.070),(.034,-.140,-.071)],.0024,8);v2,T2=tubo([(.036,-.139,-.071),(.031,-.1405,-.071),(.022,-.142,-.071),(.012,-.142,-.071),(.007,-.142,-.071)],lambda t:.0115*math.sin(math.pi*min(.93,max(.12,t)))**.5);pon('jet_m','metal',v,T);pon('jet_e','goma',v2,T2)
v=[];T=[];n=24
for i in range(n+1):
    a=math.pi*i/n;c=(.098*math.cos(a),-.030-.030*math.sin(a),-.085-.052*math.sin(a))
    for y in(-.012,.012):v.append((c[0],c[1]+y,c[2]))
for i in range(n):a=2*i;T+=[[a,a+1,a+3],[a,a+3,a+2]]
v,T,_u=grueso(np.array(v),np.array(T),np.zeros((len(v),2)),.003);pon('correa','forro',v,T)
v,T,uv=parche(.004,-1.20,1.20,lambda a:.058-.012*abs(a)/1.2,lambda a:-.052+.030*abs(a)/1.2,48,8,1);v,T,uv=grueso(v,T,uv,.002);pon('inte_v','visor2',v,T,uv)
pon('inte_t','metal',*junta([tornillo('',s*1.24,.006,.013) for s in(-1,1)]))
# ---------- archivo
cj=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)  # three: y arriba, mira a +z
bl=[];of=0;PZ=[]
def mete(a):
    global of
    b=a.tobytes();b+=b'\0'*(-len(b)%4);bl.append(b);o=of;of+=len(b);return o
# el giro del brazo sobre su eje se reparte de a poco desde el hombro
for q in SAL:
    for l in 'LR':
        a,b=H('upperarm01.'+l),H('lowerarm01.'+l);d=b-a;L=np.linalg.norm(d);t=np.clip(((q['P']-a)@(d/L))/L,0,1);t=t*t*(3-2*t);w=q['W'][:,IH['bra'+l]].copy();q['W'][:,IH['hom'+l]]+=w*(1-t);q['W'][:,IH['bra'+l]]=w*t
for q in SAL:
    n=len(q['P']);p=np.round(cj(q['P'])*16000).astype('<i2');no=np.round(cj(q['N'])*127).astype('i1');A=np.zeros((n,4),'i1');A[:,:3]=no;A[:,3]=np.round(np.broadcast_to(q['ao'],(n,))*127);u=np.round(np.clip(q['U']/2,0,1)*65535).astype('<u2');i4=np.argsort(-q['W'],1)[:,:4];w=np.take_along_axis(q['W'],i4,1);w/=w.sum(1,keepdims=True);w8=np.round(w*255).astype(int);w8[:,0]+=255-w8.sum(1);P4=np.zeros((n,4),'<i2');P4[:,:3]=p
    PZ.append(dict(n=q['n'],m=q['m'],v=n,t=len(q['T'])*3,p=mete(P4),nn=mete(A),u=mete(u),i=mete(i4.astype('u1')),w=mete(w8.astype('u1')),x=mete(q['T'].astype('<u2').ravel())))
J=json.dumps(dict(med=[round(CT,4),round(CI,4),round(z0,4),round(float(al[-1]),4)],h=[[n,IH[p] if p else -1,*[round(float(x),4) for x in cj(c[None])[0]]] for n,p,c in HU],pz=PZ,ct=[round(float(x),4) for x in cj(np.array(ct)[None])[0]],ojo=[round(float(x),4) for x in cj(oj[None])[0]],piso=round(float(P[cuv,2].min()),4),alto=round(float(P[cuv,2].max()),4)),separators=(',',':')).encode();J+=b' '*(-len(J)%4)
os.makedirs('../src/data/gente',exist_ok=True);open(f'../src/data/gente/{SX}.bin','wb').write(struct.pack('<I',len(J))+J+b''.join(bl));print('KB',(len(J)+of)//1024,'tris',sum(len(q['T']) for q in SAL))
if FO:
    C=dict(buzo=(.72,.66,.55),cinto=(.55,.5,.42),piel=(.75,.5,.4),guante=(.85,.85,.85),guante2=(.8,.8,.8),tela=(.8,.8,.8),casco=(.9,.9,.9),forro=(.55,.02,.02),goma=(.015,.015,.015),pico=(.02,.02,.022),metal=(.6,.6,.6),bota=(.15,.15,.16),zapa=(.2,.2,.2),visor=(.4,.35,.3),visor2=(.03,.03,.03))
    ve_=set((sys.argv[3] if len(sys.argv)>3 else 'jet').split(','))
    def ver(q):
        n=q['n']
        if n.startswith(('jet','correa')):return 'jet' in ve_
        if n.startswith('inte'):return 'inte' in ve_
        if n.startswith('pelo'):return n in ve_
        if n.startswith('mano'):return 'desnudo' in ve_
        return True
    for q in SAL:
        if not ver(q):continue
        me=bpy.data.meshes.new(q['n']);me.from_pydata(q['P'].tolist(),[],q['T'].tolist());me.normals_split_custom_set_from_vertices(q['N'].tolist());o=bpy.data.objects.new(q['n'],me);bpy.context.collection.objects.link(o);m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*C.get(q['m'],(.2,.1,.05)),1);b.inputs['Roughness'].default_value=.12 if q['m'] in('casco','visor','visor2') else .7
        if q['m']=='visor':b.inputs['Alpha'].default_value=.25
        me.materials.append(m)
    if 'cabeza' in sys.argv:escena(1100,900,(.55,-1.0,ct.z+.10),(0,-.01,ct.z-.01),24)
    else:escena(800,1100,(1.3,-4.6,.3),(0,0,.0),23)
    saca('/tmp/juegos/ge_'+SX+('c' if 'cabeza' in sys.argv else '')+'.png')
