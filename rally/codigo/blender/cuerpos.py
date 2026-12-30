"""Prepara una carroceria libre: dice que es cada parte, saca lo que no se ve de afuera y recorta faros, rejillas y vidrios. python3 -I cuerpos.py ID ... -> libres/cuerpo/ID.npz"""
import sys,re,math,numpy as np
import bpy
from mathutils.bvhtree import BVHTree;from mathutils import Vector as V
D='./';B={}
def cuerpo(id,**k):B[id]=k
def dentro(px,py,Q):
    c=np.zeros(len(px),bool);n=len(Q)
    for i in range(n):
        (a,b),(e,f)=Q[i],Q[i-1];t=(b>py)!=(f>py)
        with np.errstate(divide='ignore',invalid='ignore'):x=(e-a)*(py-b)/(f-b if f!=b else 1e-12)+a
        c^=t&(px<x)
    return c
def suave(Q,r=.3,n=4):
    o=[]
    for i in range(len(Q)):
        p,q,s=np.array(Q[i-1],float),np.array(Q[i],float),np.array(Q[(i+1)%len(Q)],float);a=q+(p-q)*min(r,.5);b=q+(s-q)*min(r,.5)
        for k in range(n+1):t=k/n;o.append(tuple((1-t)**2*a+2*t*(1-t)*q+t*t*b))
    return o
redondo=lambda x,z,r,n=28,ax=1:[(x+r*ax*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
EJES={'f':(0,2),'t':(0,2),'r':(1,2),'l':(1,2),'a':(0,1)}
def mira(P,T,d,m=.15):
    a=P[T];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);n/=np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None];c=a.mean(1)
    # no se confia en el sentido de las caras: se usa de que lado del auto estan
    if d=='f':return (np.abs(n[:,1])>m)&(c[:,1]>.6)
    if d=='t':return (np.abs(n[:,1])>m)&(c[:,1]<-.6)
    if d=='r':return (np.abs(n[:,0])>m)&(c[:,0]>0)
    if d=='l':return (np.abs(n[:,0])>m)&(c[:,0]<0)
    return (np.abs(n[:,2])>m)&(c[:,2]>.4)
def corta(P,T,d,Q,m,lim=None):
    """parte los triangulos por el borde del poligono; devuelve P,T,adentro"""
    ax=EJES[d];Q=[tuple(map(float,q)) for q in Q];q=np.array(Q);lo,hi=q.min(0)-.002,q.max(0)+.002
    s=mira(P,T,d,m)
    if lim:c=P[T].mean(1);s&=np.all([(c[:,i]>=a)&(c[:,i]<=b) for i,(a,b) in lim.items()],0)
    f=P[T][:,:,ax];s&=(f[:,:,0].min(1)<hi[0])&(f[:,:,0].max(1)>lo[0])&(f[:,:,1].min(1)<hi[1])&(f[:,:,1].max(1)>lo[1])
    R=T[~s];X=T[s];P=P.copy()
    for i in range(len(Q)):
        a,b=np.array(Q[i-1]),np.array(Q[i]);u=b-a;L=np.hypot(*u)
        if L<1e-6:continue
        n=np.array([-u[1],u[0]])/L;f=P[X][:,:,ax];h=(f-a)@n;w=(f-a)@u/L;cr=(h.min(1)<-1e-5)&(h.max(1)>1e-5)&(w.min(1)<L+.004)&(w.max(1)>-.004)
        if not cr.any():continue
        nv=[];nt=[];k=len(P)
        for t,g in zip(X[cr],h[cr]):
            sg=[1 if v>1e-5 else -1 if v<-1e-5 else 0 for v in g];A=[];Bp=[]
            for j in range(3):
                p,r=t[j],t[(j+1)%3];gp,gr=g[j],g[(j+1)%3]
                if sg[j]>=0:A.append(p)
                if sg[j]<=0:Bp.append(p)
                if sg[j]*sg[(j+1)%3]<0:
                    z=gp/(gp-gr);nv.append(P[p]*(1-z)+P[r]*z);A.append(k);Bp.append(k);k+=1
            for G in(A,Bp):
                for j in range(1,len(G)-1):nt.append((G[0],G[j],G[j+1]))
        if nv:P=np.concatenate([P,np.array(nv)])
        X=np.concatenate([X[~cr],np.array(nt,int).reshape(-1,3)])
    c=P[X].mean(1);e=dentro(c[:,ax[0]],c[:,ax[1]],Q);return P,np.concatenate([R,X]),np.concatenate([np.zeros(len(R),bool),e])
def compo(TT,n):
    p=list(range(n))
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in TT.tolist():
        ra=f(a);p[f(b)]=ra;p[f(c)]=f(ra)
    return np.array([f(t) for t in TT[:,0].tolist()])
def visibles(L,n=70):
    """de cada triangulo, si desde afuera se lo puede ver (el vidrio cuenta como tapa)"""
    vs=[];fs=[];k=0
    for _,P,T in L:vs+=P.tolist();fs+=(T+k).tolist();k+=len(P)
    B_=BVHTree.FromPolygons(vs,fs);g=(1+5**.5)/2;DD=[]
    for i in range(n):
        z=1-1.35*(i+.5)/n;r=math.sqrt(max(0,1-z*z));a=2*math.pi*i/g;DD.append((r*math.cos(a),r*math.sin(a),z))
    DD=np.array(DD);rc=B_.ray_cast
    for q in L:
        a=q[1][q[2]];nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ar=np.linalg.norm(nn,axis=1);nn/=np.maximum(ar,1e-12)[:,None];ok=np.zeros(len(a),bool);pts=[a.mean(1),a@np.eye(3)[0]*0+(a[:,0]*.8+a[:,1]*.1+a[:,2]*.1),(a[:,0]*.1+a[:,1]*.8+a[:,2]*.1),(a[:,0]*.1+a[:,1]*.1+a[:,2]*.8)]
        cs=nn@DD.T
        for i in range(len(a)):
            if ar[i]<1e-10:continue
            o=np.argsort(-np.abs(cs[i]))
            for w,p in enumerate(pts):
                if w and ar[i]<2e-4:break
                for j in o[:34 if w==0 else 12]:
                    c=cs[i,j]
                    if abs(c)<.06:break
                    d=DD[j];e=p[i]+nn[i]*(.0015 if c>0 else -.0015)
                    if rc(V(e),V(d),9)[0] is None:ok[i]=1;break
                if ok[i]:break
        q[2]=q[2][ok]
    return [q for q in L if len(q[2])]
def pch(P):
    P=sorted(P);X=np.array([p[0] for p in P],float);Y=np.array([p[1] for p in P],float);h=np.diff(X);d=np.diff(Y)/h;m=np.zeros(len(X));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0:w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(x):
        x=np.asarray(x,float);c=np.clip(x,X[0],X[-1]);i=np.clip(np.searchsorted(X,c)-1,0,len(h)-1);t=(c-X[i])/h[i];r=(1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h[i]*m[i+1]
        return r+np.where(x<X[0],(x-X[0])*1.,0)+np.where(x>X[-1],(x-X[-1])*1.,0)
    return f
def lleva(L,w,ej):
    """lleva la silueta a la de otro auto. y: pares (origen,destino); hs/hd hombro (y,z) origen y destino; td techo/capo destino; fx ancho; tx ancho del techo"""
    vs=[];fs=[];k=0
    for q,P,T in L:
        if q!='naranja':T=T[(P[T][:,:,2].max(1)<1.6)];vs+=P.tolist();fs+=(T+k).tolist();k+=len(P)
    A=BVHTree.FromPolygons(vs,fs);fy=pch(w['y']);yl=[a for a,_ in w['y']];g=np.linspace(min(yl)+.02,max(yl)-.02,90);ts=[]
    for y in g:
        z=[h[0].z for x in(-.5,-.3,-.12,0,.12,.3,.5) for h in[A.ray_cast(V((x,y,1.62)),V((0,0,-1)))] if h[0]];ts.append(np.max(z) if z else np.nan)
    ts=np.array(ts);ok=~np.isnan(ts)&(np.nan_to_num(ts)>pch(w['hs'])(g)-.05);ts=np.interp(g,g[ok],ts[ok]);z0,z1=w.get('z0',(.30,.30));hs,hd,td=pch(w['hs']),pch(w['hd']),pch(w['td']);fx=pch(w.get('fx',[(-9,1),(9,1)]));tx=w.get('tx',1)
    dl=[(a,fy(a)) for a in(min(yl),max(yl))];rr=w.get('rr',.40)
    for e in ej:c_=float(fy(e));dl+=[(e-rr,c_-rr),(e+rr,c_+rr)]
    fl=pch([(float(a),float(b)) for a,b in dl]);pl=w.get('plan',(0,0));yn,yk=max(yl),min(yl)
    for q in L:
        P=q[1];y=P[:,1];m=np.clip((P[:,2]-hs(y)*.62)/(hs(y)*.36),0,1);m=m*m*(3-2*m);Yd=fl(y)*(1-m)+fy(y)*m;xx=np.minimum(np.abs(P[:,0])/.8,1)**2;cf=np.clip((y-(yn-.75))/.4,0,1);cb=np.clip(((yk+.75)-y)/.4,0,1);Yd=Yd+pl[0]*xx*cf-pl[1]*xx*cb;t=np.interp(y,g,ts);a=np.minimum(hs(y),t-.005);b=np.minimum(hd(Yd),td(Yd)-.005);z=P[:,2];e=.05
        zb=z1+(z-z0)*(b-z1)/(a-z0);zu=b+(z-a)*(td(Yd)-b+e)/(t-a+e);Zd=np.where(z<z0,z*z1/z0,np.where(z<a,zb,zu));c=np.clip((z-a)/np.maximum(.25,t-a),0,1)*np.clip((np.maximum(t-a,0)-.05)/.2,0,1)
        q[1]=np.stack([P[:,0]*fx(Yd)*(1+(tx-1)*c),Yd,Zd],1)
    return L,tuple(float(fy(e)) for e in ej)
def plancha(L,cx,cz,r,d,kd):
    """borra un escudo: lleva el redondel a la superficie de alrededor. kd: de que queda"""
    vs=[];fs=[];k=0;s=1 if d=='f' else -1
    for q,P,T in L:vs+=P.tolist();fs+=(T+k).tolist();k+=len(P)
    B_=BVHTree.FromPolygons(vs,fs);S=[]
    for f in(1.25,1.5,1.8):
        for a in np.linspace(0,2*math.pi,24,endpoint=False):
            x,z=cx+r*f*math.cos(a),cz+r*f*math.sin(a);h=B_.ray_cast(V((x,4*s,z)),V((0,-s,0)))
            if h[0]:S.append((x,z,h[0].y))
    S=np.array(S);M=lambda x,z:np.stack([np.ones_like(x),x*x,z-cz,(z-cz)**2],1);w=np.ones(len(S),bool)
    for _ in range(4):
        co=np.linalg.lstsq(M(S[w,0],S[w,1]),S[w,2],rcond=None)[0];e=(S[:,2]-M(S[:,0],S[:,1])@co)*s;w=np.abs(e-np.median(e[w]))<max(.006,np.std(e[w])*1.4)
    N=[]
    for q in L:
        P=q[1]=q[1].copy();f=M(P[:,0],P[:,2])@co;m=(np.hypot(P[:,0]-cx,P[:,2]-cz)<r)&(P[:,1]*s>f*s-.07);P[m,1]=f[m]-(.004*s if q[0]!=kd else 0)
        t=m[q[2]].all(1)
    n=20;X=[[cx,cz]]+[[cx+r*g*math.cos(2*math.pi*i/n),cz+r*g*math.sin(2*math.pi*i/n)] for g in(.5,1.0) for i in range(n)];X=np.array(X);P=np.stack([X[:,0],M(X[:,0],X[:,1])@co+.002*s,X[:,1]],1);T=[]
    for i in range(n):j=(i+1)%n;T+=[[0,1+i,1+j],[1+i,1+n+i,1+n+j],[1+i,1+n+j,1+j]]
    T=np.array(T);a=P[T[0]];nn=np.cross(a[1]-a[0],a[2]-a[0]);L.append([kd,P,T if nn[1]*s>0 else T[:,::-1]])
def agrega(L,mas):
    """piezas sueltas: ('caja',tipo,x0,x1,y0,y1,z0,z1) ('disco',tipo,x,y,z,r,largo) ('para',tipo,medio ancho,y,z,alto,largo,vuelta) y con signo: + trompa, - cola"""
    vs=[];fs=[];kk=0
    for q,P,T in L:vs+=P.tolist();fs+=(T+kk).tolist();kk+=len(P)
    BB=[BVHTree.FromPolygons(vs,fs)]
    def su(x,z,d):
        h=[q[0].y for q in(b.ray_cast(V((x,4*d,z)),V((0,-d,0))) for b in BB) if q[0]];return max(h,key=lambda y:y*d) if h else None
    def losa(k,Q,d,off,dep,bom=0,s=1):
        Q=np.array(Q,float);c=Q.mean(0);xa,xb=Q[:,0].min(),Q[:,0].max();zz=np.linspace(Q[:,1].min()+.01,Q[:,1].max()-.01,4);f=[]
        for x in np.linspace(xa+.01,xb-.01,5):
            v=[u for z in zz for u in[su(x*s,z,d)] if u is not None]
            if v:f.append((x,max(v,key=lambda u:u*d)))
        f=np.array(f);md=np.max(f[:,1]*d);f=f[f[:,1]*d>md-.35];co=np.polyfit(f[:,0],f[:,1],2 if xb-xa>.22 and len(f)>2 else 1 if len(f)>1 else 0);y=lambda x:np.polyval(co,x)+d*off-(d*(.13 if d>0 else .05)*max(0,(abs(x)-.56)/.2)**2 if off>=.04 and xb-xa>1.4 else 0)
        N=26 if xb-xa>.6 else 15;X=c[0]*0+(xa+xb)/2-(xb-xa)/2*np.cos(np.linspace(0,math.pi,N));X=.5*X+.5*np.linspace(xa,xb,N);zl=[];zh=[]
        for x in X:
            z=[]
            for i in range(len(Q)):
                (a,b),(e,g)=Q[i-1],Q[i]
                if min(a,e)-1e-6<=x<=max(a,e)+1e-6:
                    if abs(a-e)<1e-9:z+=[b,g]
                    else:t=min(max((x-a)/(e-a),0),1);z.append(b+(g-b)*t)
            zl.append(min(z));zh.append(max(z))
        zl,zh=np.array(zl),np.array(zh);me=(zl+zh)/2;P=[];FI=[(0,-dep),(0,0),(.05,.005+bom*.3),(.2,.005+bom*.75),(.5,.005+bom),(.8,.005+bom*.75),(.95,.005+bom*.3),(1,0),(1,-dep)];n=len(FI);u=(X-(xa+xb)/2)/((xb-xa)/2);ta=1-np.abs(u)**8
        for i,x in enumerate(X):
            for w,h in FI:P.append([x*s,y(x)+d*(h if h<=0 else h*ta[i]),zl[i]+(zh[i]-zl[i])*w])
        T=[]
        for i in range(N-1):
            for j in range(n-1):p=i*n+j;T+=[[p,p+n,p+n+1],[p,p+n+1,p+1]]
        for i in(0,N-1):
            for j in range(1,n-1):T.append([i*n,i*n+j,i*n+j+1])
        A=np.array(P);T=np.array(T);k0=(N//2)*(n-1)*2+8;t=T[k0-1 if False else ((N//2)*(n-1)+4)*2];w=np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]]);L.append([k,A,T if w[1]*d>0 else T[:,::-1]]);BB.append(BVHTree.FromPolygons(A.tolist(),T.tolist()))
    for m in mas:
        if m[0]=='losa': # ('losa',tipo,poligono,'f'|'t',saliente,fondo,comba,par)
            _,k,Q,d,off,dep,bom,par=(list(m)+[0,.05,0,1][len(m)-4:])[:8]
            for s_ in((1,-1) if par else (1,)):losa(k,Q,1 if d=='f' else -1,off,dep,bom,s_)
            continue
        if m[0]=='barras':
            _,k,x0,x1,z0,z1,n,d,off=m
            for i in range(n):
                z=z0+(z1-z0)*(i+.5)/n;h=min(.007,(z1-z0)/n*.3)
                for s_ in(1,-1):losa(k,[(x0,z-h),(x1,z-h),(x1,z+h),(x0,z+h)],1 if d=='f' else -1,off,.03,0,s_)
            continue
        k=m[1];a=m[2:]
        if m[0]=='caja':
            for s in((1,-1) if a[0]>0 or a[1]<0 else (1,)):
                x0,x1,y0,y1,z0,z1=a;x0,x1=sorted((x0*s,x1*s));P=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]);T=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]);L.append([k,P,T])
        elif m[0]=='disco':
            x,y,z,r,l=a;n=26;c=1 if y>0 else -1
            for s in((1,-1) if x else (1,)):
                w=[2*math.pi*i/n for i in range(n)];R_=[(1,-l),(1,0),(.95,.008),(.90,-.004),(.88,-.05)] if k=='cromo' else [(1,-l),(1,0),(.93,.006),(.6,.018),(0,.024)];P=[];T=[]
                h=[u for u in(su(s*x+dx,z+dz,c) for dx,dz in((0,0),(r*.7,0),(-r*.7,0),(0,r*.7),(0,-r*.7))) if u is not None]
                if h:y=float(np.median(h))+c*(.034 if k=='cromo' else .030)
                for rr,d in R_:P+=[[s*x+r*rr*math.cos(q),y+c*d,z+r*rr*math.sin(q)] for q in w]
                for j in range(4):
                    for i in range(n):p,q=j*n+i,j*n+(i+1)%n;T+=[[p,q,q+n],[p,q+n,p+n]] if j<3 else [[p,q,p+n]]
                T=np.array(T);T=T if s*0+c<0 else T[:,::-1];L.append([k,np.array(P),T])
        else:
            W,y,z,h,l,v=a;c=1 if y>0 else -1;S=[(-W,y-c*l)]+[(-W+.10*(1-math.cos(t)),y-c*v*(1-math.sin(t))-c*.0) for t in np.linspace(0,math.pi/2,7)]+[(W-.10*(1-math.cos(t)),y-c*v*(1-math.sin(t))) for t in np.linspace(math.pi/2,0,7)]+[(W,y-c*l)];pf=[(-.02,-.5),(.006,-.34),(.018,-.12),(.018,.12),(.006,.34),(-.02,.5)];P=[];T=[];n=len(pf);N=len(S)
            for i,(x,yy) in enumerate(S):
                t=np.array(S[min(i+1,N-1)])-np.array(S[max(i-1,0)]);t/=np.hypot(*t);nn=np.array([-t[1],t[0]])*c
                for d,e in pf:P.append([x+nn[0]*d,yy+nn[1]*d,z+h*e])
            for i in range(N-1):
                for j in range(n-1):p=i*n+j;T+=[[p,p+n,p+n+1],[p,p+n+1,p+1]]
            T=np.array(T);L.append([k,np.array(P),T[:,::-1] if c>0 else T])
    return L
def arma(id):
    o=B[id];Z=np.load(D+f'crudo/{o["f"]}.npz');L=[];ru=[]
    for k in [k[:-2] for k in Z if k.endswith('#P')]:
        n='|'.join(k.split('|')[1:3]);P=Z[k+'#P'].astype(float);T=Z[k+'#T'];q=o.get('otro','plastico')
        for r,v in o['k']:
            if re.search(r,n):q=v;break
        if q=='rueda':ru.append(P);continue
        if q is None:continue
        for a in o.get('fuera',[]): # cajas que se sacan
            if a[0]!='*' and not re.search(a[0],n+'#'+q):continue
            c=P[T].mean(1);b=a[1:];T=T[~((c[:,0]>=b[0])&(c[:,0]<=b[1])&(c[:,1]>=b[2])&(c[:,1]<=b[3])&(c[:,2]>=b[4])&(c[:,2]<=b[5]))]
        if len(T):L.append([q,P,T])
    if ru:
        r=np.concatenate(ru);fl=r[:,2].min();a,b=r[r[:,1]>0],r[r[:,1]<0];ej=((a[:,1].min()+a[:,1].max())/2,(b[:,1].min()+b[:,1].max())/2);R=(a[:,2].max()-a[:,2].min())/2
    else:ej,R,fl=o['eje'],o['R'],o.get('fl',0)
    if 'eje' in o:ej,R,fl=o['eje'],o['R'],o.get('fl',0)
    for q in L:q[1]=q[1]-[0,0,fl]
    if 'luz' in o: # el vidrio de los faros no es ventana
        yf,yt,zt=o['luz'];N=[]
        for q in L:
            if q[0] not in('vidrio','faro'):continue
            c=q[1][q[2]].mean(1);a=(c[:,1]>yf)&(c[:,2]<zt);b=(c[:,1]<yt)&(c[:,2]<zt+.12*(q[0]=='faro'));N+=[[k,q[1],q[2][m]] for k,m in((o.get('fa','faro'),a),(o.get('ro','rojo'),b)) if m.any()];q[2]=q[2][~(a|b)]
        L=[q for q in L+N if len(q[2])]
    n0=sum(len(q[2]) for q in L)
    for bx in o.get('fc',[]):
        for q in L:
            if not len(q[2]):continue
            k_=np.round(q[1]/5e-4).astype(np.int64);_,iv=np.unique(k_,axis=0,return_inverse=True);iv=iv.reshape(-1);c_=compo(iv[q[2]],iv.max()+1);ma=np.ones(len(q[2]),bool)
            for u in np.unique(c_):
                t=c_==u;p_=q[1][q[2][t].ravel()];lo,hi=p_.min(0),p_.max(0)
                if (lo>=np.array(bx[::2])).all() and (hi<=np.array(bx[1::2])).all():ma[t]=0
            q[2]=q[2][ma]
    if o.get('sr'):
        for q in L:
            a=q[1][q[2]];n=np.zeros(len(a),bool)
            for e in ej:n|=(np.hypot(a[:,:,1]-e,a[:,:,2]-R)<o.get('sp',o['sr'])*1.0 if q[0]=='plastico' else np.hypot(a[:,:,1]-e,a[:,:,2]-R)<o['sr']).all(1)&(np.abs(a[:,:,0]).min(1)>.5)
            q[2]=q[2][~n]
    if 'a' in o:L,ej=lleva(L,o['a'],ej)
    if o.get('ve',1):L=visibles(L)
    for d,Q,kd,*x in o.get('pinta',[]):
        x=x[0] if x else {};N=[]
        for s in((1,-1) if x.get('par',1) else (1,)):
            q=[(s*a,b) for a,b in Q] if d in('f','t','a') else Q;dd=d if s>0 or d in 'fta' else 'l'
            for it in L:
                if it[0] not in x.get('de',('piel','plastico')):continue
                P,T,e=corta(it[1],it[2],dd,q,x.get('m',.15),x.get('lim'))
                if e.any():
                    it[1]=P;it[2]=T[~e]
                    if kd:N.append([kd,P+np.array(x.get('mov',(0,0,0))),T[e]])
        L+=N
    for b in o.get('liso',[]):plancha(L,*b)
    L=agrega(L,o.get('mas',[]))
    s={};i=0
    for k,P,T in L:
        if not len(T):continue
        u,t=np.unique(T,return_inverse=True);s[f'{i:03d}|{k}P']=P[u].astype('f4');s[f'{i:03d}|{k}T']=t.reshape(-1,3).astype('i4');i+=1
    np.savez_compressed(D+f'cuerpo/{id}.npz',eje=np.array(ej),R=R,**s);c={}
    for k,P,T in L:c[k]=c.get(k,0)+len(T)
    print(id,'eje',np.round(ej,3).tolist(),'R %.3f'%R,'tri',n0,'->',c)
# ---------- que es cada parte
BAJO=('#plastico',-.62,.62,-3,3,-1,.30)
cuerpo('r04',f='r04',k=[('Wheel|Tire','rueda'),('Plate|Heating|Exhaust',None),('Glass','vidrio'),('Headl','faro'),('Taill','rojo'),('Indic','naranja'),('Chrome','cromo'),('Paint','piel')],fuera=[('*',-.1,.1,-1.2,-.2,1.32,2),('#plastico|#cromo',-1,1,-3,3,-1,.22),('#plastico',-.09,.09,1.75,2,.5,.72),('#plastico',-.09,.09,-2,-1.75,.5,.72)])
cuerpo('evo6',f='evo6',k=[('tire|wheel','rueda'),('disk|int1|mat0|material_19|phong1',None),('windows','vidrio'),('lights','faro'),('\\|material$','piel')],luz=(1.6,-1.6,1.02),fuera=[BAJO,('#plastico',-.1,.1,1.95,2.3,.5,.68)])
cuerpo('p206',f='p206',k=[('Material.023|\\|material$','rueda'),('material_33|Material.01[45]|Material.007|_salo|spalvos|FrontColor|Material.01[1-3]|material_5|\\|1$|M_96|Material.009',None),('remapelegybod1$','vidrio'),('Matte__FFFFFFFF1$|remapelegybod|material_25|kebulo','piel'),('Material.020|Material$|chraq','faro'),('Material.006','rojo')],fuera=[BAJO,('Matte',-.8,.8,-3,-1.2,0,2),('#piel|#plastico|#vidrio',-.12,.12,1.75,2.1,.6,.85)],
 pinta=[('t',suave([(.46,.82),(.52,1.0),(.74,1.0),(.86,.93),(.86,.84),(.62,.82)]),'rojo',{'de':('plastico','piel'),'m':.0,'lim':{1:(-3,-1.55)}})])
cuerpo('polo',f='polo',k=[('wheel','rueda'),('interior|antenna|chassis.8|chassis.17|chassis.6$|chassis.12|chassis.16|chassis.15|chassis.13|chassis.4$|chassis.2',None),('glass|light','vidrio'),('primary','piel')],luz=(1.4,-1.5,1.0),fuera=[BAJO,('#plastico',-.09,.09,-3,3,.55,.98),('#plastico',-.6,.6,-3,-1.6,.6,.95),('#plastico|#piel',-.3,.3,-1.6,-.8,1.40,2)],liso=[(0,.625,.10,'f','plastico'),(0,.905,.088,'t','piel')])
cuerpo('gol',f='gol',k=[('_glass_0','vidrio'),('^interior|^painel|carroceria.004|carroceria.008|_ok.004_interior.11|carroceria.0(19|17)|limpadores|boot_ok.007|bump_front_ok.009|carroceria.006',None),('glass|light','vidrio'),('lanterna','rojo'),('glass','vidrio'),('primary','piel')],eje=(1.16,-1.31),R=.30,fl=-.09,luz=(1.5,-1.55,.99),liso=[(0,.50,.10,'f','plastico'),(0,.86,.078,'t','piel')])
cuerpo('voyage',f='voyage',k=[('pneu|\\|material$','rueda'),('carpete|radio|Materiais|marca|metal',None),('farol','faro'),('lanterna','rojo'),('acetato','vidrio'),('\\|body','piel')])
cuerpo('chev',f='chev',k=[('Pneu|Rodas','rueda'),('Painel|Bancos|Internas|Carpet|Ponteiro|Logo',None),('Vidros','vidrio'),('Lataria','piel')])
cuerpo('p307',f='p307',k=[('Pneu|Roda','rueda'),('Freio|Interno',None),('Vidros','vidrio'),('Laranja','naranja'),('Pintura','piel'),('Refletor','faro'),('Cromado','cromo')],luz=(1.2,-1.5,1.0),fuera=[('#cromo',-1,1,-3,.5,-1,3),('#cromo',-.2,.2,1.5,3,.5,.8),('#vidrio|#faro',-.3,.3,1.1,1.5,.8,1),('#plastico',-.3,.3,-1.5,-.8,1.42,2)])
P205F=[(.37,.535),(.625,.535),(.625,.685),(.435,.690)]
cuerpo('p205',f='p205',k=[('uv_2','rueda'),('moquette|set_plast',None),('vitres','vidrio'),('uv_1','piel')],eje=(1.22,-1.265),R=.292,pinta=[('f',P205F,'faro',{'m':.05}),('f',[(.625,.535),(.80,.535),(.80,.685),(.625,.685)],'naranja',{'m':.0,'lim':{0:(.62,.80),1:(1.62,3)}}),
 ('f',suave([(-.40,.55),(.40,.55),(.43,.665),(-.43,.665)],.08),'plastico',{'par':0,'m':.0}),('t',[(.55,.62),(.80,.62),(.80,.70),(.55,.70)],'rojo',{'m':.0,'lim':{1:(-3,-1.66)}}),('t',[(.55,.555),(.80,.555),(.80,.62),(.55,.62)],'naranja',{'m':.0,'lim':{1:(-3,-1.66)}}),('t',[(-.54,.56),(.54,.56),(.54,.69),(-.54,.69)],'plastico',{'par':0,'m':.0})])
cuerpo('yaris',f='yaris',k=[('Whbody','rueda'),('Numberplate|addita',None),('Glass','vidrio'),('Intbody|Bonnet','piel')],luz=(1.2,-1.4,1.035),fuera=[('Puncheff',-.8,.8,-3,-1.5,0,1.2)],liso=[(0,.725,.10,'f','piel')])
H05=[('r',suave([(-.40,.925),(-.40,1.305),(.16,1.285),(.52,1.02),(.66,.905)],.10),'vidrio',{'par':1}),('r',suave([(-1.32,.945),(-1.02,1.29),(-.47,1.305),(-.47,.93)],.14),'vidrio'),
 ('a',suave([(-.55,.275),(.55,.275),(.68,.93),(.40,.965),(0,.975),(-.40,.965),(-.68,.93)],.08),'vidrio',{'par':0,'lim':{2:(.87,2)}}),('a',suave([(-.50,-1.16),(.50,-1.16),(.52,-1.62),(.44,-1.72),(-.44,-1.72),(-.52,-1.62)],.2),'vidrio',{'par':0,'lim':{2:(1.0,1.36)},'m':.05})]
cuerpo('h05',f='h05',k=[('Tire|Alloy','rueda'),('.','piel')],pinta=H05+[('f',suave([(.36,.575),(.74,.575),(.80,.60),(.80,.66),(.38,.665)],.12),'faro',{'m':0,'lim':{1:(1.55,3)}}),('f',suave([(-.30,.525),(.30,.525),(.33,.565),(-.33,.565)],.2),'plastico',{'par':0,'m':0}),('f',suave([(-.55,.225),(.55,.225),(.55,.315),(-.55,.315)],.2),'plastico',{'par':0,'m':0}),('f',suave([(-.26,.425),(.26,.425),(.26,.465),(-.26,.465)],.2),'plastico',{'par':0,'m':0}),
 ('f',suave([(.50,.37),(.76,.37),(.76,.455),(.50,.455)],.2),'faro',{'m':0}),('t',suave([(.50,.66),(.86,.66),(.84,.86),(.52,.86)],.12),'rojo',{'m':0,'lim':{1:(-3,-1.72)}}),('a',suave([(.29,1.42),(.44,1.42),(.44,1.72),(.29,1.72)],.45),'plastico',{'m':0})])
# ---------- los que salen de otra carroceria llevada a sus medidas
def lado(*v):return v
LOG=dict(sr=.318,fa='piel',ro='piel',f='logan',k=[('glass','vidrio'),('Salon',None),('.','piel')],eje=(1.32,-1.29),R=.30,luz=(1.6,-9,1.02),fuera=[('*',-.4,.4,-1,1.2,1.545,2)],fc=[(-.12,.12,1.8,2.3,.45,.95),(-.12,.12,-2.3,-1.9,.6,1.05)])
LHS=[(-2.1,1.02),(-1.65,1.05),(-1.0,1.04),(-.6,1.0),(.6,.95),(1.1,.95),(1.5,.88),(2.0,.72)]
FAR=lambda z:{'m':0,'lim':{1:z}}
FL=('piel','plastico','faro','rojo')
def cu(id,base,**k):b=dict(base);b.update(k);cuerpo(id,**b)
CH=lambda W,y,z,h=.085,l=.30,v=.05:('para','cromo',W,y,z,h,l,v)
def frente(z0,z1,x,**k): # borra lo de la trompa de origen (faros y parrilla) y la deja como chapa
    return ('f',[(-x,z0),(x,z0),(x,z1),(-x,z1)],'piel',{'par':0,'m':0,'de':FL,'lim':{1:(k.get('y',1.5),9)}})
DEL={'m':0,'lim':{1:(1.2,9)},'de':FL};TRA={'m':0,'lim':{1:(-9,-1.2)},'de':FL};DELU={**DEL,'par':0};TRAU={**TRA,'par':0}
cu('r12',LOG,a=dict(y=[(-2.12,-2.17),(-1.65,-1.36),(-1.29,-1.05),(-1.0,-.76),(.35,.24),(1.12,.86),(1.32,1.06),(1.62,1.38),(2.12,2.17)],hs=LHS,hd=[(-2.17,.79),(-1.4,.875),(-.7,.88),(.8,.87),(1.3,.83),(2.1,.73)],td=[(-2.17,.80),(-1.36,.985),(-.76,1.385),(-.3,1.425),(.24,1.385),(.86,.93),(1.4,.88),(2.0,.79),(2.17,.72)],fx=[(-2.17,.94),(0,.935),(2.17,.94)],plan=(.30,.24)),pinta=[frente(.50,.84,.46)],mas=[('losa','plastico',suave([(-.58,.21),(.58,.21),(.60,.40),(-.60,.40)],.15),'f',.022,.06,0,0),('losa','plastico',suave([(-.70,.585),(.70,.585),(.70,.745),(-.70,.745)],.12),'f',0.012,.08,0,0),('losa','cromo',suave([(.41,.592),(.69,.592),(.69,.738),(.41,.738)],.14),'f',0.007,.05),('losa','faro',suave([(.425,.606),(.675,.606),(.675,.724),(.425,.724)],.14),'f',0.007,.04,.02),('barras','cromo',.02,.40,.60,.73,5,'f',0.007),('losa','cromo',suave([(-.78,.44),(.78,.44),(.78,.535),(-.78,.535)],.3),'f',0.060,.34,.01,0),
 ('losa','cromo',suave([(-.76,.44),(.76,.44),(.76,.535),(-.76,.535)],.3),'t',0.060,.34,.01,0),('losa','rojo',suave([(.46,.60),(.74,.60),(.74,.695),(.46,.695)],.12),'t',.022,.05,.01),('losa','naranja',suave([(.62,.602),(.738,.602),(.738,.692),(.62,.692)],.1),'t',0.007,.05,.012)])
cu('r18',LOG,a=dict(y=[(-2.12,-2.18),(-1.65,-1.52),(-1.29,-1.11),(-1.0,-.86),(.35,.25),(1.12,.90),(1.32,1.33),(1.62,1.62),(2.12,2.19)],hs=LHS,hd=[(-2.17,.88),(-1.4,.895),(-.7,.89),(.8,.86),(1.3,.80),(2.1,.68)],td=[(-2.17,.92),(-1.52,.985),(-.86,1.355),(-.3,1.40),(.25,1.355),(.90,.92),(1.4,.84),(2.0,.73),(2.19,.67)],fx=[(-2.17,.965),(0,.965),(2.17,.965)],plan=(.28,.26)),pinta=[frente(.46,.78,.46)],mas=[('losa','plastico',suave([(-.58,.21),(.58,.21),(.60,.40),(-.60,.40)],.15),'f',.022,.06,0,0),('losa','plastico',suave([(-.76,.545),(.76,.545),(.75,.685),(-.75,.685)],.1),'f',0.012,.08,0,0),('losa','faro',suave([(.42,.560),(.565,.560),(.565,.672),(.42,.672)],.12),'f',0.007,.04,.012),('losa','faro',suave([(.580,.560),(.73,.560),(.725,.672),(.580,.672)],.12),'f',0.007,.04,.012),('barras','cromo',.01,.40,.555,.675,4,'f',0.007),('losa','plastico',suave([(-.77,.36),(.77,.36),(.77,.50),(-.77,.50)],.2),'f',0.055,.34,.012,0),('losa','naranja',suave([(.44,.41),(.57,.41),(.57,.455),(.44,.455)],.2),'f',0.062,.03),
 ('losa','plastico',suave([(-.78,.38),(.78,.38),(.78,.52),(-.78,.52)],.2),'t',0.055,.34,.012,0),('losa','rojo',suave([(.40,.60),(.78,.60),(.78,.745),(.40,.745)],.1),'t',.022,.06,.01),('losa','naranja',suave([(.62,.603),(.777,.603),(.777,.665),(.62,.665)],.1),'t',0.007,.05,.012),('losa','plastico',suave([(-.38,.60),(.38,.60),(.38,.745),(-.38,.745)],.05),'t',0.012,.04,0,0)])
cu('p504',LOG,a=dict(y=[(-2.12,-2.24),(-1.65,-1.44),(-1.29,-1.28),(-1.0,-.84),(.35,.26),(1.12,.88),(1.32,1.46),(1.62,1.76),(2.12,2.25)],hs=LHS,hd=[(-2.2,.82),(-1.7,.90),(-.7,.93),(.8,.92),(1.3,.88),(2.2,.78)],td=[(-2.24,.80),(-1.95,.93),(-1.72,1.005),(-1.44,1.05),(-.84,1.42),(-.3,1.46),(.26,1.42),(.88,.985),(1.5,.93),(2.1,.83),(2.25,.77)],fx=[(-2.2,.965),(0,.965),(2.2,.965)],plan=(.26,.22)),pinta=[frente(.52,.90,.46)],mas=[('losa','plastico',suave([(-.58,.21),(.58,.21),(.60,.40),(-.60,.40)],.15),'f',.022,.06,0,0),('losa','plastico',suave([(-.40,.655),(.40,.655),(.44,.80),(-.44,.80)],.1),'f',0.012,.08,0,0),('losa','piel',suave([(.385,.642),(.70,.665),(.775,.735),(.76,.82),(.455,.815)],.2),'f',0.007,.06),('losa','faro',suave([(.405,.658),(.69,.680),(.757,.74),(.744,.805),(.467,.80)],.2),'f',0.007,.05,.022),('barras','cromo',.01,.39,.665,.795,6,'f',0.007),('losa','cromo',suave([(-.77,.46),(.77,.46),(.77,.565),(-.77,.565)],.35),'f',0.065,.34,.014,0),('losa','naranja',suave([(.50,.585),(.68,.60),(.68,.635),(.50,.62)],.2),'f',0.012),
 ('losa','cromo',suave([(-.78,.46),(.78,.46),(.78,.565),(-.78,.565)],.35),'t',0.065,.34,.014,0)]+[('losa',c,suave([(x,.63),(x+.075,.63),(x+.095,.775),(x+.02,.775)],.2),'t',0.012,.05,.012) for x,c in((.44,'rojo'),(.535,'rojo'),(.63,'naranja'))])
MON=dict(sr=.33,sp=.43,f='monza',k=[('vidros','vidrio'),('metal','rueda'),('borrachas','plastico'),('base','piel'),('Materiais','rojo'),('orange','naranja'),('farol','faro')],eje=(1.385,-1.22),R=.30,luz=(9,-9,1),fuera=[('*',-.72,.72,-2,1.6,-1,.30)])
MHS=[(-2.1,.76),(-1.5,.82),(-1.2,.80),(.9,.80),(1.4,.75),(2.05,.66)]
cu('f131',MON,a=dict(y=[(-2.18,-2.09),(-1.5,-1.42),(-1.22,-1.21),(-1.0,-.95),(.34,.28),(.92,.82),(1.385,1.28),(1.7,1.59),(2.18,2.09)],hs=MHS,hd=[(-2.09,.88),(-1.4,.90),(-.9,.885),(.8,.87),(1.3,.84),(2.05,.76)],td=[(-2.09,.92),(-1.42,1.0),(-.95,1.335),(-.3,1.37),(.28,1.335),(.82,.94),(1.4,.90),(2.0,.81),(2.09,.77)],fx=[(-9,.99),(9,.99)],plan=(.0,.0)),fa='plastico',mas=[('losa','plastico',suave([(-.70,.55),(.70,.55),(.70,.745),(-.70,.745)],.08),'f',0.007,.10,0,0),('barras','plastico',.02,.27,.57,.73,6,'f',0.007)]+[('disco','cromo',x,2.10,.648,.088,.06) for x in(.585,.385)]+[('disco','faro',x,2.112,.648,.078,.06) for x in(.585,.385)])
cu('quattro',MON,a=dict(y=[(-2.18,-2.08),(-1.5,-1.62),(-1.22,-1.06),(-1.0,-.70),(.34,.12),(.92,.64),(1.385,1.16),(1.7,1.48),(2.18,2.08)],hs=MHS,hd=[(-2.09,.85),(-1.5,.87),(-.9,.88),(.6,.87),(1.2,.82),(2.05,.71)],td=[(-2.08,.90),(-1.62,.98),(-1.15,1.18),(-.70,1.30),(-.3,1.34),(.12,1.30),(.64,.92),(1.2,.87),(1.9,.77),(2.08,.72)],fx=[(-9,.99),(9,.99)],plan=(.0,.0)),mas=[('losa','plastico',suave([(-.76,.525),(.76,.525),(.74,.725),(-.74,.725)],.08),'f',0.007,.12,0,0),('losa','faro',suave([(.38,.545),(.735,.545),(.725,.705),(.40,.705)],.1),'f',0.045,.05,.014),('barras','cromo',.02,.36,.54,.71,5,'f',0.007),('losa','plastico',suave([(-.76,.53),(.76,.53),(.76,.745),(-.76,.745)],.05),'t',0.007,.10,0,0),('losa','rojo',suave([(.36,.555),(.745,.555),(.745,.72),(.36,.72)],.1),'t',0.007,.06,.012),('losa','naranja',suave([(.60,.558),(.742,.558),(.742,.62),(.60,.62)],.1),'t',0.007,.05,.013)])
GOL1=dict(f='golf1',k=[('Golf1_glass','vidrio'),('Golf1kuzov|potolok|hre|caliper|chrome.002|brake|dviglo|plasticpbr|inta|gauges|kovrolin|rul|shildiki|strelki|katafoti|Golf_chrome|etk800.001|_gti',None),('\\|Golf1$|hatch','piel'),('signallight|lightglass2','naranja'),('lightglass3|headlight|\\|\\.003','faro'),('lightglass|\\|material$|\\|\\.00[12]','rojo')],eje=(1.18,-1.24),R=.27,luz=(9,-9,1),fuera=[('*',-.72,.72,-2,1.6,-1,.26),('etk800',-.8,.8,-1.6,-1.2,1.17,2),('*',-1,1,-3,3,-1,.12),('#plastico',-1,1,-3,3,-1,.29)])
GHS=[(-1.7,.76),(-1.2,.77),(.6,.76),(1.0,.72),(1.8,.65)]
cu('mini',GOL1,k=[('Golf1.001$|signallight|lightglass2',None)]+[(a,None if b in('rojo','naranja') else b) for a,b in GOL1['k']],a=dict(y=[(-1.88,-1.525),(-1.72,-1.34),(-1.24,-1.01),(-1.15,-.93),(.36,.32),(.92,.64),(1.18,1.02),(1.88,1.525)],hs=GHS,hd=[(-1.5,.84),(-1.0,.87),(.5,.86),(1.0,.84),(1.5,.78)],td=[(-1.52,.86),(-1.34,.94),(-.93,1.27),(-.3,1.33),(.32,1.28),(.64,.92),(1.0,.885),(1.4,.84),(1.52,.80)],fx=[(-9,.85),(9,.85)],rr=.30),fa='piel',fuera=GOL1['fuera']+[('#plastico|#faro|#cromo',-1,1,1.25,3,.30,.80)],mas=[('losa','piel',suave([(-.63,.40),(.63,.40),(.61,.80),(-.61,.80)],.2),'t',0.012,.10,.014,0),('losa','cromo',suave([(.47,.50),(.58,.50),(.58,.735),(.47,.735)],.45),'t',0.007,.04,.004),('losa','rojo',suave([(.482,.515),(.568,.515),(.568,.64),(.482,.64)],.4),'t',0.007,.04,.012),('losa','naranja',suave([(.482,.645),(.568,.645),(.568,.722),(.482,.722)],.4),'t',0.007,.04,.012),('losa','piel',suave([(-.64,.44),(.64,.44),(.62,.79),(-.62,.79)],.2),'f',0.012,.10,.012,0),('losa','cromo',suave([(-.36,.445),(.36,.445),(.41,.545),(.30,.665),(-.30,.665),(-.41,.545)],.25),'f',0.007,.05,.004,0),('losa','plastico',suave([(-.345,.46),(.345,.46),(.385,.545),(.29,.65),(-.29,.65),(-.385,.545)],.25),'f',0.007,.05,.003,0),('barras','cromo',.0,.32,.47,.64,7,'f',0.046),('disco','cromo',.50,1.535,.635,.100,.10),('disco','faro',.50,1.548,.635,.088,.10),('disco','naranja',.50,1.535,.465,.034,.08),('losa','cromo',suave([(-.66,.335),(.66,.335),(.66,.395),(-.66,.395)],.4),'f',0.045,.08,.01,0),('losa','cromo',suave([(-.66,.335),(.66,.335),(.66,.395),(-.66,.395)],.4),'t',0.045,.08,.01,0)])
cu('s4',GOL1,a=dict(y=[(-1.88,-2.0),(-1.72,-1.78),(-1.24,-1.22),(-1.1,-.85),(.36,.30),(.92,.82),(1.18,1.22),(1.88,2.0)],hs=GHS,hd=[(-2.0,.92),(-1.0,.90),(.6,.86),(1.2,.80),(2.0,.68)],td=[(-2.0,.94),(-1.78,1.0),(-.85,1.34),(-.3,1.40),(.30,1.35),(.82,.92),(1.2,.84),(1.8,.74),(2.0,.69)],fx=[(-9,1.0),(9,1.0)],tx=.97,plan=(.0,.0)),fa='plastico',mas=[('losa','plastico',suave([(-.72,.49),(.72,.49),(.70,.665),(-.70,.665)],.1),'f',0.007,.12,0,0),('losa','faro',suave([(.42,.51),(.69,.51),(.68,.645),(.42,.645)],.1),'f',0.007,.05,.012),('barras','cromo',.02,.40,.51,.645,4,'f',0.007)])
CHV=dict(f='chev',k=[('Pneu|Rodas','rueda'),('Painel|Bancos|Internas|Carpet|Ponteiro|Logo',None),('Vidros','vidrio'),('Lataria','piel')],fuera=[('#plastico',-.75,.75,-3,3,-1,.44)])
cu('escort2',CHV,a=dict(y=[(-2.05,-1.99),(-1.40,-1.44),(-1.006,-1.165),(-.92,-.98),(.32,.24),(.83,.72),(1.365,1.24),(2.0,1.99)],hs=[(-2.05,.72),(-1.4,.84),(-.9,.86),(.8,.84),(1.4,.80),(1.95,.70)],hd=[(-1.99,.84),(-1.4,.875),(-.9,.88),(.7,.87),(1.2,.84),(1.95,.76)],td=[(-1.99,.90),(-1.44,.965),(-.98,1.33),(-.3,1.37),(.24,1.33),(.72,.935),(1.2,.90),(1.9,.82),(1.99,.78)],fx=[(-9,1.0),(9,1.0)],plan=(.0,.0)),mas=[('losa','piel',suave([(-.66,.26),(.66,.26),(.68,.44),(-.68,.44)],.12),'f',.010,.10,.012,0),('losa','plastico',suave([(-.70,.585),(.70,.585),(.70,.765),(-.70,.765)],.12),'f',0.012,.10,0,0),('barras','cromo',.02,.44,.60,.75,4,'f',0.007),('disco','cromo',.575,1.985,.675,.098,.10),('disco','faro',.575,1.998,.675,.088,.10),('losa','rojo',suave([(.42,.655),(.70,.655),(.70,.755),(.42,.755)],.12),'t',0.012,.06,.012),('losa','naranja',suave([(.62,.658),(.697,.658),(.697,.752),(.62,.752)],.12),'t',0.007,.05,.013)])
XF=[('f',suave([(.34,.595),(.60,.575),(.80,.625),(.77,.715),(.42,.665)],.2),'faro',{'m':0,'lim':{1:(1.5,3)}}),('f',suave([(-.28,.525),(.28,.525),(.31,.575),(-.31,.575)],.2),'plastico',{'par':0,'m':0}),('f',suave([(-.50,.22),(.50,.22),(.56,.40),(-.56,.40)],.2),'plastico',{'par':0,'m':0}),('f',suave([(.60,.25),(.76,.25),(.76,.38),(.60,.38)],.25),'plastico',{'m':0}),
 ('t',suave([(.60,.64),(.88,.64),(.84,.90),(.66,.90)],.2),'rojo',{'m':0,'lim':{1:(-3,-1.66)}})]
VX=[('r',suave([(-.40,.925),(-.40,1.29),(.12,1.27),(.50,1.02),(.66,.905)],.10),'vidrio'),('r',suave([(-1.30,.95),(-1.0,1.26),(-.47,1.29),(-.47,.93)],.2),'vidrio'),('a',suave([(-.55,.205),(.55,.205),(.68,.90),(.40,.93),(0,.94),(-.40,.93),(-.68,.90)],.08),'vidrio',{'par':0,'lim':{2:(.87,2)}}),('a',suave([(-.50,-1.10),(.50,-1.10),(.53,-1.62),(.44,-1.70),(-.44,-1.70),(-.53,-1.62)],.2),'vidrio',{'par':0,'lim':{2:(.95,1.36)},'m':.05})]
cuerpo('xsara',f='h05',k=[('Tire|Alloy','rueda'),('Wing',None),('.','piel')],a=dict(y=[(-2.1,-2.085),(-1.72,-1.72),(-1.246,-1.255),(-1.05,-1.0),(.22,.15),(.97,.93),(1.349,1.30),(2.1,2.085)],hs=[(-2.1,.93),(-1.6,.92),(.6,.90),(1.0,.84),(1.5,.76),(2.05,.62)],hd=[(-2.1,.93),(-1.6,.92),(.6,.90),(1.0,.85),(1.5,.78),(2.05,.66)],td=[(-2.085,.97),(-1.72,1.02),(-1.0,1.33),(-.4,1.39),(.15,1.345),(.93,.94),(1.5,.85),(2.0,.73),(2.085,.68)]),pinta=VX+XF)
cuerpo('c4',f='p307',k=B['p307']['k'],luz=B['p307']['luz'],fuera=B['p307']['fuera'],fc=[(-.2,.2,1.8,2.3,.55,.8)],a=dict(y=[(-2.1,-2.12),(-1.92,-1.86),(-1.45,-1.34),(-1.4,-1.22),(.40,.32),(1.22,1.16),(1.223,1.27),(2.1,2.14)],hs=[(-2.1,1.0),(-1.6,1.0),(.6,.93),(1.2,.88),(1.7,.76),(2.05,.62)],hd=[(-2.1,.98),(-1.6,.98),(.6,.92),(1.2,.86),(1.7,.75),(2.1,.62)],td=[(-2.12,1.0),(-1.86,1.06),(-1.22,1.31),(-.3,1.41),(.32,1.36),(1.16,.93),(1.7,.81),(2.0,.70),(2.14,.64)]) if 0 else None or dict(y=[(-2.1,-2.12),(-1.92,-1.86),(-1.4,-1.22),(.40,.32),(1.22,1.18),(2.1,2.14)],hs=[(-2.1,1.0),(-1.6,1.0),(.6,.93),(1.2,.88),(1.7,.76),(2.05,.62)],hd=[(-2.1,.98),(-1.6,.98),(.6,.92),(1.2,.86),(1.7,.75),(2.1,.62)],td=[(-2.12,1.0),(-1.86,1.06),(-1.22,1.31),(-.3,1.41),(.32,1.36),(1.16,.93),(1.7,.81),(2.0,.70),(2.14,.64)]))
cuerpo('puma1',f='yaris',k=B['yaris']['k'],luz=B['yaris']['luz'],fa='piel',fuera=B['yaris']['fuera'],liso=[(0,.80,.115,'f','piel')],a=dict(y=[(-1.99,-2.08),(-1.75,-1.84),(-1.35,-1.42),(.30,.32),(1.03,1.06),(1.99,2.08)],hs=[(-1.9,1.0),(-1.2,1.05),(.5,.98),(1.0,.94),(1.4,.88),(1.9,.72)],hd=[(-2.0,1.0),(-1.2,1.03),(.5,.98),(1.0,.96),(1.4,.93),(1.95,.82)],td=[(-2.08,1.02),(-1.84,1.12),(-1.42,1.36),(-.3,1.47),(.32,1.42),(1.06,1.04),(1.5,.99),(1.9,.88),(2.08,.80)],fx=[(-9,1.02),(9,1.02)]),
 mas=[('losa','plastico',suave([(-.52,.28),(.52,.28),(.60,.46),(.46,.60),(-.46,.60),(-.60,.46)],.15),'f',.012,.08,0,0),('barras','plastico',.02,.44,.33,.56,5,'f',.007),('losa','plastico',suave([(.47,.70),(.74,.72),(.79,.82),(.70,.885),(.50,.84)],.35),'f',.010,.06),('losa','faro',suave([(.495,.72),(.725,.738),(.765,.815),(.69,.868),(.52,.825)],.35),'f',.008,.05,.02)])
if __name__=='__main__':
    for i in sys.argv[1:]:arma(i)
