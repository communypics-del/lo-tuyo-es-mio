"""Ropa modelada sobre la malla maniqui: cortes limpios, grosor, pliegues, costuras. Escribe src/data/ropa.bin"""
import bpy,numpy as np,json,zlib,sys,os;sys.path.insert(0,'.')
import mh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
z=np.load('../models/cuerpo.npz');F0,WB=z['F']/10,z['WB'];BASE=F0+(.35*z['D'][list(z['names']).index('chi')]+.2*z['D'][list(z['names']).index('hiphi')])/10
J=json.load(open('../models/joints.json'));JP={k:F0[v].mean(0) for k,v in J.items()};BI={k:i for i,k in enumerate(['hips','spine','neck','head','shL','shR','elL','elR','haL','haR','thL','thR','knL','knR','foL','foR'])}
tf=[f for f,g in zip(mh.F,mh.G) if g=='helper-tights'];TT=np.array([t for f in tf for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))])
bvR=BVHTree.FromPolygons([Vector(p) for p in F0],TT.tolist());bvB=BVHTree.FromPolygons([Vector(p) for p in BASE],TT.tolist())
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
R0=np.random.RandomState(3)
def noise(P,s,seed=0):# ruido suave con senos
    r=np.random.RandomState(seed);o=0
    for k in range(5):
        d=r.normal(size=3);d/=np.linalg.norm(d);o=o+np.sin(P@d*s*(1+k*.55)+r.uniform(0,6.28))/(1+k*.4)
    return o/2.6
# ---------- molde: maniqui subdividido
def mold():
    used=sorted({i for f in tf for i in f});m={i:k for k,i in enumerate(used)};me=bpy.data.meshes.new('t');me.from_pydata(BASE[used].tolist(),[],[[m[i] for i in f] for f in tf]);o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
    s=o.modifiers.new('s','SUBSURF');s.levels=1;s.subdivision_type='CATMULL_CLARK';e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.array([v.co[:] for v in e.vertices]);Q=[list(p.vertices) for p in e.polygons];bpy.data.objects.remove(o);return V,Q
MV,MQ=mold();MT=np.array([t for f in MQ for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))])
def bind(P,bv=bvB,S=BASE):# punto -> triangulo del maniqui y peso
    I=np.zeros(len(P),int);U=np.zeros((len(P),3))
    for k,p in enumerate(P):
        q,n,t,d=bv.find_nearest(Vector(p));a,b,c=S[TT[t]];v0,v1,v2=b-a,c-a,np.array(q)-a;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;D=d00*d11-d01*d01 or 1e-12;v=(d11*d20-d01*d21)/D;w=(d00*d21-d01*d20)/D;I[k]=t;U[k]=[1-v-w,v,w]
    return I,np.clip(U,0,1)/np.clip(U,0,1).sum(1,keepdims=True)
I0,U0=bind(MV);RP=(F0[TT[I0]]*U0[:,:,None]).sum(1);MW=(WB[TT[I0]]*U0[:,:,None]).sum(1)# posicion de referencia y pesos
def armu(P):# 0 hombro, 1 codo, 2 muneca
    X=P.copy();s=np.where(X[:,0]>=0,1,-1);X[:,0]=np.abs(X[:,0]);a,b,c=JP['shL'],JP['elL'],JP['haL'];d1,d2=b-a,c-b;t1=((X-a)@d1)/(d1@d1);t2=((X-b)@d2)/(d2@d2);return np.where(t1<1,t1,1+np.maximum(t2,0))
class M:# malla con atributos
    def __init__(self,V,T,**a):self.V,self.T,self.a=V,np.asarray(T),a
    def cut(s,f,fn=None):# deja f>0 cortando los triangulos justo en el borde
        f=np.asarray(f,float);tt={}
        if fn is not None:
            e=np.concatenate([s.T[:,[0,1]],s.T[:,[1,2]],s.T[:,[2,0]]]);e=np.unique(np.sort(e,1),axis=0);e=e[(f[e[:,0]]>0)!=(f[e[:,1]]>0)];i=np.where(f[e[:,0]]>0,e[:,0],e[:,1]);j=np.where(f[e[:,0]]>0,e[:,1],e[:,0]);lo,hi=np.zeros(len(i)),np.ones(len(i))
            for _ in range(9):
                t=(lo+hi)/2;L=lambda A:(A[i].T*(1-t)+A[j].T*t).T;g=fn(M(L(s.V),np.zeros((0,3),int),**{k:L(v) for k,v in s.a.items()}))>0;lo=np.where(g,t,lo);hi=np.where(g,hi,t)
            tt={(a,b):x for a,b,x in zip(i,j,(lo+hi)/2)}
        V,T=list(s.V),[];A={k:list(v) for k,v in s.a.items()};f=list(f);E={}
        def mid(i,j):
            k=(min(i,j),max(i,j))
            if k not in E:
                t=np.clip(tt[(i,j)] if (i,j) in tt else 1-tt[(j,i)] if (j,i) in tt else f[i]/(f[i]-f[j]),.02,.98);E[k]=len(V);V.append(s.V[i]*(1-t)+s.V[j]*t)
                for n in A:A[n].append(s.a[n][i]*(1-t)+s.a[n][j]*t)
            return E[k]
        for a,b,c in s.T:
            p=[f[a]>0,f[b]>0,f[c]>0];n=sum(p)
            if n==3:T.append((a,b,c))
            elif n:
                while not(p[0] and not p[2]) if n==1 else not(p[0] and p[1]):a,b,c=b,c,a;p=p[1:]+p[:1]
                if n==1:
                    while p[1]:a,b,c=b,c,a;p=p[1:]+p[:1]
                    T.append((a,mid(a,b),mid(c,a)))
                else:x,y=mid(b,c),mid(c,a);T+=[(a,b,x),(a,x,y)]
        m=M(np.array(V),np.array(T).reshape(-1,3),**{k:np.array(v) for k,v in A.items()});return m.clean()
    def refine(s,fn,n=2,tol=.007):# subdivide solo cerca del corte
        for _ in range(n):
            f=fn(s);T=s.T;L={};V=[s.V];A={k:[v] for k,v in s.a.items()};c=len(s.V);E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);i,j=E[:,0],E[:,1];ln=np.linalg.norm(s.V[i]-s.V[j],axis=1);k=(np.minimum(np.abs(f[i]),np.abs(f[j]))<ln*.8)&(ln>tol);i,j=i[k],j[k]
            for q,(a,b) in enumerate(zip(i,j)):L[(a,b)]=c+q
            V.append((s.V[i]+s.V[j])/2)
            for n_,v in A.items():v.append((s.a[n_][i]+s.a[n_][j])/2)
            g=lambda a,b:L.get((min(a,b),max(a,b)));R=[]
            for a,b,d in T:
                x,y,w=g(a,b),g(b,d),g(d,a);m=[x is not None,y is not None,w is not None];q=sum(m)
                if q==0:R.append((a,b,d))
                elif q==3:R+=[(a,x,w),(x,b,y),(w,y,d),(x,y,w)]
                elif q==1:
                    while not m[0]:a,b,d=b,d,a;x,y,w=y,w,x;m=m[1:]+m[:1]
                    R+=[(a,x,d),(x,b,d)]
                else:
                    while m[2]:a,b,d=b,d,a;x,y,w=y,w,x;m=m[1:]+m[:1]
                    R+=[(x,b,y),(a,x,y),(a,y,d)]
            s=M(np.vstack(V),np.array(R),**{k:np.concatenate(v) for k,v in A.items()})
        return s
    def clean(s):
        u=np.unique(s.T);n=-np.ones(len(s.V),int);n[u]=range(len(u));return M(s.V[u],n[s.T],**{k:v[u] for k,v in s.a.items()})
    def nrm(s):
        N=np.zeros_like(s.V);a,b,c=(s.V[s.T[:,i]] for i in range(3));n=np.cross(b-a,c-a)
        for i in range(3):np.add.at(N,s.T[:,i],n)
        return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    def edges(s):
        c={};
        for a,b,d in s.T:
            for x,y in((a,b),(b,d),(d,a)):c[(x,y)]=1
        return [(x,y) for x,y in c if (y,x) not in c]
    def smooth(s,X,it,k=.5,fix=None):
        e=np.concatenate([s.T[:,[0,1]],s.T[:,[1,2]],s.T[:,[2,0]]]);n=np.zeros(len(X));np.add.at(n,e[:,0],1);np.add.at(n,e[:,1],1)
        for _ in range(it):
            A=np.zeros_like(X);np.add.at(A,e[:,0],X[e[:,1]]);np.add.at(A,e[:,1],X[e[:,0]]);A/=n.reshape(-1,*[1]*(X.ndim-1));Y=X+k*(A-X)
            if fix is not None:Y[fix]=X[fix]
            X=Y
        return X
OUT={}
def nose2(m):
    d=nose(m);d.update(x=m.V[:,0],y=m.V[:,1],z=m.V[:,2],u=armu(m.V));return d
def molde():return M(MV.copy(),MT,r=RP.copy(),w=MW.copy())
def nose(m):return dict(x=m.a['r'][:,0],y=m.a['r'][:,1],z=m.a['r'][:,2],u=armu(m.a['r']),arm=m.a['w'][:,[4,5,6,7,8,9]].sum(1),leg=m.a['w'][:,10:16].sum(1))
def casco(X,d,o):# por debajo de la cadera la tela cae recta, no se mete entre las piernas
    X=X.copy();t=(d['arm']<.3)&(d['y']<.10)&(d['y']>-.17);zc=.01;a=np.arange(96)/96*2*np.pi;sn,cs=np.sin(a),np.cos(a);lv=np.linspace(-.17,.10,14);R=[]
    P=X[(d['arm']<.3)]
    for y in lv:
        q=P[np.abs(P[:,1]-max(y,-.075))<.014];R.append((q[:,0:1]*sn+(q[:,2:3]-zc)*cs).max(0))
    R=np.array(R)
    for k in range(len(lv)-2,-1,-1):R[k]=np.maximum(R[k],R[k+1]*.985)
    i=np.nonzero(t)[0];an=np.arctan2(X[i,0],X[i,2]-zc)%(2*np.pi);k=an/(2*np.pi)*96;k0=k.astype(int)%96;k1=(k0+1)%96;f=k-np.floor(k);j=np.clip((X[i,1]-lv[0])/(lv[1]-lv[0]),0,12.999);j0=j.astype(int);g=j-j0
    D=np.gradient(R,axis=1)/(2*np.pi/96);S=lambda A:(A[j0,k0]*(1-f)+A[j0,k1]*f)*(1-g)+(A[j0+1,k0]*(1-f)+A[j0+1,k1]*f)*g
    # radio en la direccion an de la envolvente
    h,dh=S(R),S(D);x,z=h*np.sin(an)+dh*np.cos(an),h*np.cos(an)-dh*np.sin(an);r=np.hypot(X[i,0],X[i,2]-zc);w=sm(.09,.0,d['y'][i])*(d['y'][i]>-.12)
    rr=np.hypot(x,z)+o*w;tx,tz=np.sin(an)*np.maximum(r,rr*.97),np.cos(an)*np.maximum(r,rr*.97);X[i,0]+=(tx-X[i,0])*w;X[i,2]+=(tz+zc-X[i,2])*w;return X
def alarga(m,y1,n=7):# continua la tela hacia abajo como un tubo, sin seguir cada pierna
    y0=m.V[:,1].min();E=[(a,b) for a,b in m.edges() if m.V[a,1]<y0+.006 and m.V[b,1]<y0+.006];ids=sorted({i for e in E for i in e});mp=[{i:i for i in ids}];V=[m.V];A={k:[v] for k,v in m.a.items()};c=len(m.V);T=[m.T];P=m.V[ids]
    for k in range(1,n+1):
        t=k/n;Q=P.copy();an=np.arctan2(P[:,0],P[:,2]);Q[:,1]=y0+(y1-y0)*t;f=1+.05*t+.018*t*np.sin(an*7+1);Q[:,0]*=f;Q[:,2]=.01+(Q[:,2]-.01)*f;V.append(Q)
        for q in A:
            v=m.a[q][ids].copy()
            if q=='r':v[:,1]=Q[:,1]
            if q=='b':v=Q*[.97,1,.97]
            if q=='w':
                l=sm(-.10,.10,Q[:,0]);h=.75-.35*t;v[:]=0;v[:,BI['hips']]=h;v[:,BI['thL']]=(1-h)*l;v[:,BI['thR']]=(1-h)*(1-l)
            A[q].append(v)
        mp.append({i:c+j for j,i in enumerate(ids)});c+=len(ids);u,d=mp[-2],mp[-1]
        for a,b in E:T.append(np.array([(b,a,d[a])if 0 else (u[b],u[a],d[a]),(u[b],d[a],d[b])]))
    r=M(np.vstack(V),np.vstack(T),**{k:np.concatenate(v) for k,v in A.items()});r.z=np.zeros(len(r.T),int);return r
def prenda(m,off,loose=0,zones=(),rim=.012,pin=None,keep=.6,cut=None,hull=0,largo=None,fino=1):
    """off(d)->separacion en metros; loose=iteraciones de caida; zones=[(campo,indice)] cambia de color donde campo>0"""
    B=m.V.copy();N=m.nrm();N=m.smooth(N,3);N/=np.linalg.norm(N,axis=1,keepdims=True);d=nose(m);o=off(d);X=B+N*o[:,None]
    if loose:
        for _ in range(4):
            X=m.smooth(X,loose//4,.5);h=((X-B)*N).sum(1);X+=N*np.maximum(0,o*keep-h)[:,None]
    if hull:
        X=casco(X,d,hull);Y=m.smooth(X,14);w=sm(.09,.0,d['y'])*(d['arm']<.3)*sm(.075,.035,np.abs(d['x']));X=X+(Y-X)*w[:,None]
    m=M(X,m.T,b=B,**m.a)
    if cut is not None:
        m=m.refine(lambda q:cut(nose2(q)),fino,.0035 if fino>2 else .007);m=m.cut(cut(nose2(m)),lambda q:cut(nose2(q)));m.z=np.zeros(len(m.T),int)
    if largo is not None:m=alarga(m,largo)
    Z=np.zeros(len(m.T),int)
    for f,k in zones:
        zo=getattr(m,'z',None)
        if zo is None or not zo.any():m=m.refine(lambda q:f(nose2(q)),fino);m.z=np.zeros(len(m.T),int)
        g=f(nose2(m));p=m.cut(g,lambda q:f(nose2(q)));q=m.cut(-g,lambda q:-f(nose2(q)));p.zo=getattr(p,'zo',None);V=np.vstack([q.V,p.V]);a={n:np.concatenate([q.a[n],p.a[n]]) for n in q.a}
        # conservar zonas previas por centro mas cercano
        zq=getattr(m,'z',np.zeros(len(m.T),int));cen=m.V[m.T].mean(1);from mathutils.kdtree import KDTree;kd=KDTree(len(cen));[kd.insert(c,i) for i,c in enumerate(cen)];kd.balance()
        zz=[zq[kd.find(c)[1]] for c in q.V[q.T].mean(1)] if len(q.T) else [];r=M(V,np.vstack([q.T,p.T+len(q.V)]),**a);r.z=np.array(list(zz)+[k]*len(p.T),int);r=weld(r);m=r
    if not hasattr(m,'z'):m.z=np.zeros(len(m.T),int)
    if rim:# dobladillo hacia adentro
        E=m.edges();ids=sorted({i for e in E for i in e});mp={i:len(m.V)+k for k,i in enumerate(ids)};In=m.a['b'][ids]+(m.V[ids]-m.a['b'][ids])*.15;ez={}
        for t,zv in zip(m.T,m.z):
            for x,y in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):ez[(x,y)]=zv
        nt=[];nz=[]
        for a,b in E:nt+=[(b,a,mp[a]),(b,mp[a],mp[b])];nz+=[ez[(a,b)]]*2
        a={k:np.concatenate([v,v[ids]]) for k,v in m.a.items()};r=M(np.vstack([m.V,In]),np.vstack([m.T,nt]),**a);r.z=np.concatenate([m.z,nz]);m=r
    return m
def weld(m,e=1e-6):
    k=np.round(m.V/1e-5).astype(np.int64);_,i,j=np.unique(k,axis=0,return_index=True,return_inverse=True);j=j.reshape(-1);T=j[m.T];ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);r=M(m.V[i],T[ok],**{n:v[i] for n,v in m.a.items()});r.z=m.z[ok] if hasattr(m,'z') else np.zeros(ok.sum(),int);return r
def join(*L):
    V=[];T=[];Z=[];n=0
    X=[]
    for m in L:
        V.append(m.V);T.append(m.T+n);Z.append(m.z);n+=len(m.V)
        if 'w' in m.a:X.append(m.a['w'])
        else:
            I,U=bind(m.V);X.append((WB[TT[I]]*U[:,:,None]).sum(1))
    k=max(x.shape[1] for x in X);X=[np.hstack([x,np.zeros((len(x),k-x.shape[1]))]) for x in X]
    r=M(np.vstack(V),np.vstack(T),w=np.vstack(X))
    r.z=np.concatenate(Z)
    if any('s' in m.a for m in L):r.a['s']=np.concatenate([m.a.get('s',np.ones(len(m.V))) for m in L])
    return r
def bv(m):return BVHTree.FromPolygons([Vector(p) for p in m.V],m.T.tolist())
def cinta(m,P,w=.004,z=1,h=.0012,dir=(0,0,-1),org=None,step=.006,th=0,b=None):
    """tira fina pegada a la prenda: costuras, cierres, cordones. P=[(x,y)] mirado de frente (o de espaldas)"""
    b=b or bv(m);P=np.array(P,float);Q=[]
    for a,c in zip(P[:-1],P[1:]):
        n=max(1,int(np.linalg.norm(c-a)/step))
        Q+=[a+(c-a)*i/n for i in range(n)]
    Q.append(P[-1]);S=[];Ns=[];d=np.array(dir,float)
    for q in Q:
        p,n,_,_=b.ray_cast(Vector((q[0],q[1],0))-Vector(d)*.6 if abs(d[2])>.5 else Vector((-d[0]*.6,q[1],q[0])),Vector(d))
        if p is None:continue
        S.append(np.array(p));Ns.append(np.array(n)*(1 if n.dot(Vector(d))<0 else -1))
    if len(S)<2:return None
    S=np.array(S);N=np.array(Ns)
    for _ in range(2):N[1:-1]=(N[:-2]+N[1:-1]*2+N[2:])/4
    N/=np.linalg.norm(N,axis=1,keepdims=True);t=np.gradient(S,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);s=np.cross(t,N);s/=np.linalg.norm(s,axis=1,keepdims=True);h2=h+th
    V=np.stack([S-s*w/2+N*h*.2,S-s*w*.35+N*h2,S+s*w*.35+N*h2,S+s*w/2+N*h*.2],1).reshape(-1,3);T=[]
    for i in range(len(S)-1):
        for k in range(3):a=i*4+k;T+=[(a,a+1,a+5),(a,a+5,a+4)]
    r=M(V,T);r.z=np.full(len(T),z);return r
def tubo(P,r,z=1,n=8,flat=1.):# cordon libre
    P=np.array(P,float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);up=np.array([0,0,1.]);V=[];T=[];r=np.broadcast_to(r,len(P))
    for i,(p,d) in enumerate(zip(P,t)):
        a=np.cross(d,up);a/=max(np.linalg.norm(a),1e-6);b=np.cross(a,d)
        for k in range(n):c=k/n*2*np.pi;V.append(p+r[i]*(a*np.cos(c)+b*np.sin(c)*flat))
    for i in range(len(P)-1):
        for k in range(n):a,b=i*n+k,i*n+(k+1)%n;T+=[(a,a+n,b+n),(a,b+n,b)]
    for e,o in((0,1),(len(P)-1,0)):
        V.append(P[e]);c=len(V)-1
        for k in range(n):x,y=e*n+k,e*n+(k+1)%n;T.append((c,x,y) if o else (c,y,x))
    m=M(np.array(V),T);m.z=np.full(len(T),z);return m
def disco(p,n,r,z=1,h=.003,k=10):
    n=np.array(n)/np.linalg.norm(n);a=np.cross(n,[0,1,.01]);a/=np.linalg.norm(a);b=np.cross(n,a);p=np.array(p);V=[p+n*h]+[p+n*h*.8+r*.8*(a*np.cos(c)+b*np.sin(c)) for c in np.arange(k)/k*6.2832]+[p+r*(a*np.cos(c)+b*np.sin(c)) for c in np.arange(k)/k*6.2832];T=[]
    for i in range(k):j=(i+1)%k;T+=[(0,1+i,1+j),(1+i,1+k+i,1+k+j),(1+i,1+k+j,1+j)]
    m=M(np.array(V),T);m.z=np.full(len(T),z);c=np.cross(m.V[1]-m.V[0],m.V[2]-m.V[0])
    if c@n<0:m.T=m.T[:,::-1]
    return m
def pegar(m,x,y,r,z=1,back=False,**k):
    p,n,_,_=bv(m).ray_cast(Vector((x,y,-.6 if back else .6)),Vector((0,0,1 if back else -1)));return disco(p,n,r,z,**k)
def fin(name,*L,hide=None,w=None,uv='body'):
    L=[l for l in L if l is not None];m=join(*L);OUT[name]=(m,hide,w);print(name,len(m.V),len(m.T),flush=True)
# ---------- pliegues
def fold(d,P,amp=.004,seed=1):
    u,y,arm,leg=d['u'],d['y'],d['arm'],d['leg'];x=np.abs(d['x']);n=noise(P,26,seed);e=np.exp(-((u-1.0)/.34)**2)*arm+.8*np.exp(-((u-1.86)/.16)**2)*arm;k=np.exp(-((y+.385)/.075)**2)*leg+.9*np.exp(-((y+.765)/.06)**2)*leg;w=np.exp(-((y-.10)/.07)**2)*(1-arm)*(1-leg)
    return amp*(np.sin(u*34+n*2.6)*e+np.sin(y*150+n*2.4+d['z']*22)*k+.6*np.sin(y*110+n*2.6+x*26)*w+.45*n)
def off(b_,f=.004,seed=1,**k):
    def g(d):
        P=np.c_[d['x'],d['y'],d['z']];o=np.full(len(P),float(b_))
        for q in k.values():o=o+q(d)
        return np.maximum(o+fold(d,P,f,seed),.003)
    return g
# campos
mn=lambda *a:np.minimum.reduce(a);mx=lambda *a:np.maximum.reduce(a)
rn=lambda d:np.hypot(d['x'],d['z']+.012)
def crew(y0=.444,r=.083):
    def f(d):
        zc=-.012+np.maximum(d['y']-.44,0)*.5;c=np.hypot(d['x'],d['z']-zc)-r+.024*sm(-.005,-.055,d['z']);sc=y0+6*d['x']**2-d['y'];w=sm(-.005,.040,d['z']);return mn(mx(c*(1-w)+sc*w,.40-d['y']),.525-d['y'])
    return f
sleeve=lambda u0:lambda d:np.where(d['arm']>.45,u0-d['u'],.5)
hem=lambda y0:lambda d:np.where(d['arm']>.6,.3,d['y']-y0)
front=lambda g:lambda d:np.where(d['z']>.0,np.abs(d['x'])-g(d['y']),.2)
bf=[f for f,g in zip(mh.F,mh.G) if g=='body'];BT=np.array([t for f in bf for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))]);BASEB=F0
def guardar(path='../src/data/ropa.bin',cuerpo=False):
    """cada vertice se ata a un triangulo del maniqui, asi la ropa sigue cualquier cuerpo"""
    ids=np.load('../models/ids.npy');new=-np.ones(19158,int);new[ids]=range(len(ids));hdr={'g':{},'arr':{},**globals().get('EX',{})};out=[];off=0
    global TT,WB
    if cuerpo:TT=BT;S=F0
    else:S=BASE
    for n,(m,hide,wf) in OUT.items():
        bv_=BVB_[0] if cuerpo else bvB;I,U=bind(m.V,wf(m.V) if callable(wf) else bv_,S);t=TT[I];q=(S[t]*U[:,:,None]).sum(1);o=m.V-q;w=m.a['w']
        k=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,k,1);ww/=ww.sum(1,keepdims=True);w8=np.round(ww*255).astype(int);w8[:,0]+=255-w8.sum(1)
        zs=np.argsort(m.z,kind='stable');T=m.T[zs];Z=m.z[zs];grp=[[int(k),int((Z==k).sum()*3)] for k in np.unique(Z)]
        A=dict(t=new[t].astype(np.uint16),u=np.round(U[:,:2]*65535).astype(np.uint16),o=np.round(o*30000).astype(np.int16),si=k.astype(np.uint8),sw=w8.astype(np.uint8),i=T.astype(np.uint16));hdr['g'][n]={'n':len(m.V),'z':grp,'h':hide}
        if 's' in m.a:A['s']=np.clip(m.a['s']*160,0,255).astype(np.uint8)
        for a,v in A.items():b=v.tobytes();b+=b'\0'*(-len(b)%4);hdr['arr'][n+'.'+a]=[off,int(v.size),v.dtype.name];out.append(b);off+=len(b)
    h=json.dumps(hdr).encode();h+=b' '*(-len(h)%4);raw=np.uint32(len(h)).tobytes()+h+b''.join(out);open(path,'wb').write(zlib.compress(raw,9));print('ropa KB',os.path.getsize(path)//1024)
