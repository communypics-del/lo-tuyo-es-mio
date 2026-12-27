"""Pelo, barba, calzado, sombreros, anteojos y mochila. Escribe src/data/cosas.bin"""
from ropa import *
import ropa
NB=18;HB=np.array([i for i in z['i_body'] if F0[i,1]>.57]);C=np.array([0,.688,.040])
# pesos: 16 huesos del cuerpo + 2 de pelo
def wt(n,b='head'):w=np.zeros((n,NB));w[:,BI[b]]=1;return w
bodyM=lambda f:(lambda T:M(F0.copy(),T,r=F0.copy(),w=np.hstack([WB,np.zeros((len(WB),2))])).clean())(BT[f(F0[BT].mean(1))])
headT=BT[(F0[BT][:,:,1].min(1)>.57)];bvH=BVHTree.FromPolygons([Vector(p) for p in F0],headT.tolist())
# craneo liso sin orejas
_a=np.radians(np.arange(0,360,6));_e=np.radians(np.arange(-60,91,5));RR=np.zeros((len(_e),len(_a)))
def dirv(a,e):a,e=np.asarray(a,float),np.asarray(e,float);return np.stack([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)],-1)
for i,e in enumerate(_e):
    for j,a in enumerate(_a):
        d=dirv(a,e);p,_,_,_=bvH.ray_cast(Vector(C),Vector(d));el=1/np.sqrt((d[0]/.083)**2+(d[1]/.104)**2+(d[2]/.104)**2);RR[i,j]=min(np.linalg.norm(np.array(p)-C),el*1.06) if p else el
def rad(a,e):
    a=np.mod(np.degrees(a),360)/6;e=(np.clip(np.degrees(e),-60,90)+60)/5;i=np.minimum(e.astype(int),len(_e)-2);j=a.astype(int)%60;f=e-i;g=a-np.floor(a);k=(j+1)%60;return (RR[i,j]*(1-g)+RR[i,k]*g)*(1-f)+(RR[i+1,j]*(1-g)+RR[i+1,k]*g)*f
def on(a,e,o=0.):# punto sobre el craneo (grados) + separacion
    a,e=np.radians(np.asarray(a,float)),np.radians(np.asarray(e,float));return C+dirv(a,e)*(rad(a,e)+o)[...,None]
def mal(P,T,s=1.,z=0,b='head',hair=None):
    m=M(np.array(P,float),np.array(T),w=wt(len(P),b),s=np.broadcast_to(np.asarray(s,float),(len(P),)).copy());m.z=np.full(len(T),z)
    if hair:colgar(m,*hair)
    return m
def colgar(m,k,y0,y1):# por debajo de y0 el pelo pasa al hueso que se balancea
    t=sm(y0,y1,m.V[:,1])*.92;m.a['w'][:,16+k]=t;m.a['w'][:,3]=1-t;return m
def mecha(P,w,th=.35,z=0,sh=1.,up=None,hair=None,n=None,tip=.0,root=.55):
    """mechon: cinta con volumen que se afina en la punta"""
    P=np.array(P,float)
    n=n or max(6,int(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/.014));u=np.linspace(0,1,len(P));t=np.linspace(0,1,n);Q=np.stack([np.interp(t,u,P[:,k]) for k in range(3)],1)
    for _ in range(3):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    g=np.gradient(Q,axis=0);g/=np.linalg.norm(g,axis=1,keepdims=True);o=(Q-C)*[1,.35,1] if up is None else np.broadcast_to(up,Q.shape);N=o-(o*g).sum(1,keepdims=True)*g;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);S=np.cross(g,N)
    wd=w*np.interp(t,[0,.12,.45,.75,.93,1],[root,.85,1,.80,.34,tip+.03]);V=[];sh_=[];sec=[(-1,-.1),(-.62,.62),(0,1),(.62,.62),(1,-.1),(0,-.35)]
    for i in range(n):
        for x,y in sec:V.append(Q[i]+S[i]*x*wd[i]+N[i]*y*wd[i]*th);sh_.append(sh*(np.interp(t[i],[0,.25,.55,1],[.80,1.06,1.0,.84]))*(.90 if abs(x)==1 or y<0 else 1))
    k=len(sec);T=[]
    for i in range(n-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;T+=[(a,b,b+k),(a,b+k,a+k)]
    m=mal(V,T,sh_,z,hair=hair);nn=m.nrm();c=(nn*np.repeat(N,k,0)).reshape(n,k,3).sum(2)[n//2,2]
    if c<0:m.T=m.T[:,::-1]
    return m
def gorro(o,lim,sh=.92,step=5,rim=.0,z=0,f=None):
    """casco de pelo sobre el craneo; lim(a)=elevacion minima en grados"""
    A=np.arange(0,360,step);n=13;V=[];s=[]
    for j in range(n):
        t=j/(n-1);e=90-(90-np.array([lim(a if a<=180 else a-360) for a in A]))*t;oo=o*np.clip((1-t)*6,0,1)**.5*(1)+(f(A,e) if f else 0);oo=np.maximum(oo,.0015) if t<1 else np.full(len(A),-.004);V.append(on(A,e,oo));s.append(np.full(len(A),sh*(1.05-.25*t)))
    V=np.vstack(V);k=len(A);T=[]
    for j in range(n-1):
        for i in range(k):a,b=j*k+i,j*k+(i+1)%k;T+=[(a,a+k,b+k),(a,b+k,b)]
    m=mal(V,T,np.concatenate(s),z);N=m.nrm()
    if ((m.V-C)*N).sum(1).mean()<0:m.T=m.T[:,::-1]
    return m
# linea del pelo: frente alta, patilla, detras de la oreja, nuca
HL=lambda f=38,sd=2,nu=-34:lambda a:float(np.interp(abs(a),[0,30,52,66,76,92,108,130,180],[f,f-2,f-10,14,sd-8,sd+4,-16,nu+4,nu]))
rs=np.random.RandomState
def caida(a,e0,e1,o0,o1,drop=0,out=.0,wave=0,ph=0,n=22,az1=None,freq=2.2,back=0.):
    """sigue el craneo desde e0 hasta e1 y despues cae drop metros"""
    t=np.linspace(0,1,n);e=e0+(e1-e0)*t;az=a+((az1 if az1 is not None else a)-a)*t;P=on(az,e,o0+(o1-o0)*np.sin(t*np.pi/2))
    if drop:
        k=max(4,int(drop/.016));L=P[-1];d=np.array([np.sin(np.radians(az[-1])),0,np.cos(np.radians(az[-1]))]);Q=[]
        for i in range(1,k+1):s=i/k;Q.append(L+np.array([0,-drop*s,0])+d*(out*np.sin(s*np.pi*.5))+np.array([0,0,-back*s])+np.array([d[2],0,-d[0]])*wave*np.sin(s*6.28*freq+ph)*min(1,s*3)+d*wave*.5*np.cos(s*6.28*freq+ph)*min(1,s*3))
        P=np.vstack([P,Q])
    return P
def manto(a0,a1,e,o,drop,z=0,sh=.80,out=.0,hair=None,wave=0,back=0.):# capa interior para que no se vea la nuca
    A=np.linspace(a0,a1,34);R=[caida(a,70,e,.006,o,drop*(1-.10*abs(np.sin(i*1.9))),out,wave,i*.5,back=back) for i,a in enumerate(A)];n=min(map(len,R));R=[np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r[:,k]) for k in range(3)],1) for r in R];V=np.vstack(R);T=[]
    for i in range(len(R)-1):
        for j in range(n-1):a=i*n+j;T+=[(a,a+1,a+n+1),(a,a+n+1,a+n)]
    m=mal(V,T,np.tile(np.linspace(1,.86,n)*sh,len(R)),z,hair=hair);N=m.nrm()
    if ((m.V-C)*[1,0,1]*N).sum()<0:m.T=m.T[:,::-1]
    # doble cara
    q=mal(m.V-N*np.sign(((m.V-C)*[1,0,1]*N).sum())*.010,m.T[:,::-1],m.a['s']*.8,z,hair=hair);return join(m,q)
def st(r):return 1 if r.rand()<.16 else 0
def flequillo(r,n=9,e1=3,w=.017,o=.017,side=0,w0=62):
    L=[]
    for i in range(n):
        a=-w0+2*w0*i/(n-1)+r.uniform(-2,2);end=e1-7*(abs(a)/w0)**2*1.0+r.uniform(-3,3);L.append(mecha(caida(a*.55+side,72,end+4,.012,o+r.uniform(0,.004),0,az1=a*.92+r.uniform(-5,5)),w*r.uniform(.9,1.15),.32,st(r),r.uniform(.93,1.07)))
    return L
def anillo(r,n,e0,e1,o0,o1,drop,w,az=(70,290),out=.0,wave=0,hair=None,j=4,th=.34,back=0.,dj=.12):
    L=[]
    for i in range(n):
        a=az[0]+(az[1]-az[0])*(i+.5)/n+r.uniform(-j,j);L.append(mecha(caida(a*1.,e0+r.uniform(-6,6),e1,o0,o1+r.uniform(-.002,.004),drop*r.uniform(1-dj,1+dj) if drop else 0,out,wave,r.uniform(0,6),back=back),w*r.uniform(.85,1.2),th,st(r),r.uniform(.90,1.08),hair=hair))
    return L
def frente(r,n,part,e1,o,drop,w,out=.004,wave=0,sides=(1,-1),a1=78,hair=None):# mechones que enmarcan la cara
    L=[]
    for s in sides:
        for i in range(n):
            a=s*(46+(a1-46)*i/max(1,n-1));P=caida(part+s*6,80-i*3,e1,.012,o+.002*i,drop*r.uniform(.9,1.08),out,wave,r.uniform(0,6),az1=a);L.append(mecha(P,w*r.uniform(1.0,1.2),.36,st(r),r.uniform(.94,1.08),hair=hair,root=.85))
    return L
def bola(c,r,n=3,noise_=.0,sh=1.,z=0,seed=0,sq=(1,1,1),fr=60):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n,radius=1);o=bpy.context.object;V=np.array([v.co[:] for v in o.data.vertices]);T=np.array([p.vertices[:] for p in o.data.polygons]);bpy.data.objects.remove(o);q=V*(1+noise_*noise(V*r,fr,seed)[:,None]);return mal(np.array(c)+q*r*np.array(sq),T,sh*(.92+.12*V[:,1]),z)
hair={}
def pelo(n,*L,anc=None):
    q=[]
    for l in L:q+=l if isinstance(l,list) else [l]
    fin('pelo%d'%n,*q);hair[n]=anc
r=rs(1);pelo(0,gorro(.0025,HL(40),.95))
# corto: volumen arriba, costados prolijos
r=rs(2);pelo(1,gorro(.010,HL(40,0,-30),.88),[mecha(caida(a0,62-abs(a1)*.1,e,.014,.020,0,az1=a1),.017*r.uniform(.9,1.2),.42,st(r),r.uniform(.92,1.08)) for a0,a1,e in[(r.uniform(-30,30)-20,-58+116*i/11,30-8*abs(i-5.5)/5.5+r.uniform(-3,3)) for i in range(12)]],anillo(r,16,66,2,.012,.013,0,.016,(74,286),dj=0),anillo(r,12,30,-26,.010,.009,0,.015,(104,256)),[mecha(caida(-60+r.uniform(-20,20)+i*30,84,46,.010,.016,0,az1=-60+i*30+30),.018,.45,st(r),r.uniform(.95,1.1)) for i in range(12)])
# despeinado
r=rs(3)
def pua(a,e,l,w,b=12):
    P=caida(a,min(88,e+34),e-10,.006,.024,0,az1=a+r.uniform(-b,b),n=10);d=P[-1]-C;d/=np.linalg.norm(d);g=P[-1]-P[-3];g/=np.linalg.norm(g);d=d*r.uniform(.35,.8)+g*.9;return mecha(np.vstack([P,[P[-1]+d*l*.45,P[-1]+d*l*.85+[0,-l*.12,0]]]),w,.42,st(r),r.uniform(.9,1.1))
pelo(2,gorro(.012,HL(40,2,-34),.84),[pua(a,e,r.uniform(.026,.048),r.uniform(.015,.021)) for e,n in((72,7),(52,12),(32,14),(12,11),(-8,8),(-24,7)) for a in [x for x in np.arange(n)/n*360+r.uniform(0,30) if e>30 or 72<x%360<288]],flequillo(r,8,12,.017,.022,-14))
# rizado y afro: rulos apretados
def rulos(r,n,o,rr,el=-20,seed=0,face=36):
    L=[];g=np.pi*(3-5**.5)
    for i in range(n):
        y=1-(1+np.sin(np.radians(-el)))*(i+.5)/n;e=np.degrees(np.arcsin(np.clip(y,-1,1)));a=np.degrees(i*g)%360;aa=a if a<180 else a-360
        if e<HL(face,4,-32)(aa)+4:continue
        L.append(bola(on(a,e,o*r.uniform(.8,1.15)),rr*r.uniform(.85,1.2),2,.16,r.uniform(.84,1.10),st(r),i,(1,.95,1),130))
    return L
r=rs(4);pelo(3,gorro(.016,HL(40,4,-32),.74),rulos(r,150,.017,.0185))
r=rs(5)
def af(a):return float(np.interp(abs(a),[0,40,60,78,95,120,180],[34,30,16,-4,-20,-30,-34]))
pelo(7,gorro(.062,af,.86,4,f=lambda A,e:.012*np.sin(np.radians(A*9))*np.cos(np.radians(e*9))*.4),rulos(r,210,.062,.0165,-30,0,33))
# largo
r=rs(6);bk=dict(hair=(0,.60,.50))
pelo(4,gorro(.011,HL(39,2,-32),.86),manto(78,282,-12,.016,.24,back=.02,**bk),anillo(r,19,78,-12,.012,.020,.25,.021,(80,280),back=.02,**bk),frente(r,3,0,4,.014,.15,.017),anc=[[0,.60,-.05]])
r=rs(7);pelo(11,gorro(.011,HL(39,2,-32),.86),manto(80,280,-12,.016,.25,back=.02,**bk),anillo(r,19,78,-12,.012,.020,.26,.021,(84,276),back=.02,**bk),frente(r,2,0,2,.016,.13,.016,a1=74),flequillo(r,9,6),anc=[[0,.60,-.05]])
r=rs(8);pelo(13,gorro(.013,HL(39,2,-32),.86),manto(76,284,-10,.020,.24,out=.012,wave=.006,back=.02,**bk),anillo(r,20,78,-10,.014,.024,.26,.023,(78,282),out=.014,wave=.013,back=.02,**bk),frente(r,4,-22,6,.017,.15,.018,out=.010,wave=.010),[mecha(caida(-24,84,30,.016,.026,0,az1=x),.020,.4,st(r),1.03) for x in(-6,14,34,50)],anc=[[0,.60,-.05]])
# melena con flequillo
r=rs(9);pelo(10,gorro(.012,HL(39,2,-30),.86),manto(72,288,-14,.020,.060,out=-.004),anillo(r,20,80,-10,.013,.024,.062,.022,(66,294),out=-.008,dj=.05),anillo(r,14,60,-6,.016,.026,.052,.019,(72,288),out=-.012,dj=.06),flequillo(r,10,5,.0165),frente(r,2,0,0,.020,.055,.015,out=-.010,a1=68))
# coleta
r=rs(10);hc=on(180,34,.012)
def cola(r,c,n,L,w,spread,wave,k):
    q=[]
    for i in range(n):
        a=i/n*6.28;d=np.array([np.cos(a)*spread,np.sin(a)*spread*.5,-abs(np.sin(a))*spread*.4]);P=[c+d*.1]
        for j in range(1,15):t=j/14;P.append(c+np.array([0,.012*np.sin(t*3.1)-L*t**1.25*r.uniform(.98,1.02),-.052*np.sin(min(1,t*1.5)*1.57)-.012*t])+d*np.sin(t*2.7+.2)+np.array([np.sin(t*5+a)*wave,0,0]))
        q.append(mecha(P,w*r.uniform(.9,1.15),.45,st(r),r.uniform(.9,1.08),up=d+np.array([0,.01,-.012]),hair=(k,c[1]+.012,c[1]-.05)))
    return q
def tira(r,c,n=22,w=.0165):# pelo peinado hacia la gomita
    q=[]
    for i in range(n):
        a=-172+344*i/(n-1);e=HL(39,2,-30)(a);P0=on(a,e+2,.004);M0=on(a+(np.sign(a)*180-a)*.42,e+(34-e)*.55+16*np.cos(np.radians(a)),.013);q.append(mecha([P0,P0*.55+M0*.45+(M0-C)*.05,M0,M0*.4+c*.6+(c-C)*.03,c],w,.26,st(r),r.uniform(.92,1.06),root=.7,tip=.5))
    return q
liga=lambda c,R,z=2:(lambda m:m)(mal(*(lambda V,T:(V,T))(*[np.array(x) for x in(lambda n,k:([c+np.array([np.cos(i/n*6.2832)*(R+.0045*np.cos(j/k*6.2832)),np.sin(i/n*6.2832)*(R+.0045*np.cos(j/k*6.2832))*.9,.0055*np.sin(j/k*6.2832)]) for i in range(n) for j in range(k)],[t for i in range(n) for j in range(k) for t in((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k),(i*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))]))(14,6)]),1.,z))
pelo(5,gorro(.0075,HL(39,2,-32),.90),tira(r,hc),cola(r,hc,9,.25,.021,.024,.006,0),liga(hc+[0,0,-.004],.017),frente(r,1,0,6,.010,.075,.010,a1=60),anc=[hc.tolist()])
# mohicano
r=rs(11);pelo(6,gorro(.0025,HL(40),.80),[mecha([on(az,e0,.002),on(az,e0,.03)+[r.uniform(-.004,.004),0,0],on(az,e0,.075*k)+[r.uniform(-.008,.008),.006,-.022]],.019,.55,st(r),r.uniform(.92,1.1),up=np.array([x,0,.02]),n=8,root=1.) for e0,az,k in [(a if a<=90 else 180-a,180*(a>90),.75+.35*np.sin(np.radians(a))) for a in np.linspace(42,196,30)] for x in(1,-1)])
# trenzas
def trenza(c,L,w,k,d=(0,-1,-.12)):
    d=np.array(d)/np.linalg.norm(d);q=[];n=int(L/.0135)
    for i in range(n):
        t=i/n;p=c+d*L*t;s=1 if i%2 else -1;R=w*(1-.45*t);b=bola(p+np.array([s*R*.34,0,0]),R,2,.05,1.04-.12*(i%2),0,i,(.82,1.05,.72),90);colgar(b,k,c[1]+.005,c[1]-.05);q.append(b)
    e=bola(c+d*(L+.004),w*.62,2,0,1,2,0,(1,.5,1));colgar(e,k,c[1]+.005,c[1]-.05);q.append(e);P=[c+d*(L+.004),c+d*(L+.02),c+d*(L+.040)];q.append(colgar(mecha(P,w*.8,.7,0,1,up=np.array([0,0,1.])),k,c[1]+.005,c[1]-.05));return q
r=rs(12);cl,cr=np.array([.070,.592,-.012]),np.array([-.070,.592,-.012])
def raya(r):
    q=[]
    for s in(1,-1):
        c=cl if s>0 else cr
        for i in range(12):
            t=i/11;a=s*(2+176*t);e=np.interp(t,[0,.25,.6,1],[86,88,84,70]);e0=HL(38,2,-30)(a);P=[on(s*3,40+50*t if t<.9 else 86,.010) if t<.45 else on(180-s*3,90-60*(t-.45),.010)];tgt=c;m1=on(s*62 if t<.5 else s*118,46-20*t,.014);m2=on(s*92 if t<.5 else s*120,10-12*t,.013);q.append(mecha([P[0],(P[0]+m1)/2+((P[0]+m1)/2-C)*.12,m1,m2,tgt],.0165,.30,st(r),r.uniform(.92,1.07),root=.8,tip=.5))
    return q
pelo(8,gorro(.008,HL(39,2,-30),.88),raya(r),trenza(cl,.21,.0185,0,(.10,-1,.10)),trenza(cr,.21,.0185,1,(-.10,-1,.10)),frente(r,1,0,8,.010,.05,.008,a1=56),anc=[cl.tolist(),cr.tolist()])
# rodete
r=rs(13);bc=on(180,52,.030)
def rod(r,c,R):
    q=[bola(c,R*.86,3,.03,.86,0,1)]
    for i in range(9):
        a=i/9*6.28;P=[]
        for j in range(12):t=j/11*3.6;P.append(c+R*(np.array([np.cos(a+t)*np.cos(t*.45-.8),np.sin(t*.45-.8)*.95,np.sin(a+t)*np.cos(t*.45-.8)])))
        q.append(mecha(P,.0125,.45,st(r),r.uniform(.92,1.1),up=np.array(P[5])-c,root=.6))
    return q
pelo(12,gorro(.0075,HL(39,2,-32),.90),tira(r,on(180,46,.012)),rod(r,bc,.043),frente(r,2,0,6,.011,.075,.0095,wave=.004,a1=64),[mecha(caida(168+i*12,-10,-30,.006,.008,.03),.006,.4,0,1) for i in range(3)])
# ---------- barba: sale de la propia piel de la cara
mth=lambda V:np.hypot(V[:,0]/.026,(V[:,1]-MY)/.0095);lipv=np.array([.0,0,0])
EY=F0[z['i_helper_l_eye']].mean(0);import json as _j
lipi=[i for i in z['i_body'] if F0[i,2]>.09 and abs(F0[i,0])<.03 and EY[1]-.085<F0[i,1]<EY[1]-.045];MY=EY[1]-.0625
def barba(fn,o,seed,grow=0):
    m=bodyM(lambda c:(c[:,1]>.55)&(c[:,1]<EY[1])&(c[:,2]>-.02));m=m.refine(lambda q:fn(q.V),2,.004).cut(fn(m.refine(lambda q:fn(q.V),2,.004).V)) if 0 else m
    for _ in range(1):m=m.refine(lambda q:fn(q.V),3,.0035)
    f=fn(m.V);m=m.cut(f,lambda q:fn(q.V));f=fn(m.V);N=m.smooth(m.nrm(),4);N/=np.linalg.norm(N,axis=1,keepdims=True);t=np.clip(f/.008,0,1)**.6;h=o*t*(1+.35*np.sin(m.V[:,0]*520+noise(m.V,90,seed)*3)*t)+grow*np.clip(f/.02,0,1)*sm(MY-.01,MY-.045,m.V[:,1]);m=M(m.V+N*h[:,None]+np.array([0,-1,0])*(grow*.4*np.clip(f/.02,0,1)*sm(MY-.01,MY-.045,m.V[:,1]))[:,None],m.T,**m.a);m.a.pop('r');m.a['s']=.90+.16*np.sin(m.V[:,0]*520+noise(m.V,90,seed)*3)*.6;m.z=np.zeros(len(m.T),int);return m
big=lambda V:np.abs(V[:,0]);y_=lambda V:V[:,1]-MY
mus=lambda V:mn(.0065-np.abs(y_(V)-.0125+big(V)*.30+(big(V)/.030)**4*.004),.031-big(V),(V[:,2]-.10)*1)
ouL=lambda V:(np.hypot(V[:,0]/.027,y_(V)/.0085)-1)*.008
goa=lambda V:mn(mx(mus(V),mn(.030-big(V)-np.clip(-.03-y_(V),0,1)*.3,.004-y_(V)-0*V[:,0])),ouL(V),V[:,2]-.055)
ful=lambda V:mn(mx(mus(V),mn((-.002+np.clip((big(V)-.030)/.05,0,1)**1.5*.062)-y_(V),V[:,2]+.004+np.clip(y_(V),0,1)*.0,mx(.079-big(V),V[:,2]-.055),V[:,2]-.026)),ouL(V),V[:,1]-.572,np.where(V[:,1]<MY-.05,V[:,2]-.045,.1))
fin('barba2',barba(mus,.0045,1));fin('barba3',barba(goa,.0045,2,.006));fin('barba4',barba(ful,.0060,3,.012))
# ---------- sombreros
def dome(o,e0,sh=1.,z=0,flat=0,f=None):
    m=gorro(o,lambda a:e0(a) if callable(e0) else e0,sh,6,z=z,f=f);return m
def aro(P,r,z=0,n=7,flat=1.,s=1.,b='head',closed=False):
    if closed:P=np.vstack([P,P[:2]])
    t=tubo(P,r,z,n,flat);t.a.pop('w',None);t.a.update(w=wt(len(t.V),b),s=np.full(len(t.V),float(s)));N=t.nrm();return t
bandE=lambda a,e,o:on(a,e,o)
def cinta2(e0,e1,o,z=1,a0=0,a1=360,s=1.,tilt=0,n=60,th=.004):
    A=np.linspace(a0,a1,n);E=[(e0,o-.006),(e0,o),((e0+e1)/2,o+th),(e1,o),(e1,o-.006)];V=[];T=[]
    for a in A:
        for e,q in E:V.append(on(a,e+tilt*np.cos(np.radians(a)),q))
    k=len(E)
    for i in range(n-1):
        for j in range(k-1):a=i*k+j;T+=[(a,a+k,a+k+1),(a,a+k+1,a+1)]
    m=mal(V,T,s,z);N=m.nrm()
    if ((m.V-C)*N).sum()<0:m.T=m.T[:,::-1]
    return m
def visera():
    V=[];T=[];n,k=22,7
    for up in(0,1):
        for i in range(n):
            a=-62+124*i/(n-1)
            for j in range(k):
                t=j/(k-1);b=on(a,24,.016);L=.085*np.cos(np.radians(a*1.12))**.8;p=b+np.array([np.sin(np.radians(a))*.25*L*t,-.010*t-.020*t*t*.7-.018*(np.sin(np.radians(a))**2)*(.4+t),L*t]);p[1]+=(.0045 if up else 0);V.append(p)
    for u in(0,1):
        for i in range(n-1):
            for j in range(k-1):
                a=u*n*k+i*k+j;q=[(a,a+k,a+k+1),(a,a+k+1,a+1)];T+=q if not u else [x[::-1] for x in q]
    e=[i*k+k-1 for i in range(n)];
    for a,b in zip(e[:-1],e[1:]):T+=[(a,b,b+n*k),(a,b+n*k,a+n*k)]
    m=mal(V,T,.92,0);N=m.nrm();
    if N[n*k+n//2*k+3][1]<0:m.T=m.T[:,::-1]
    return m
sea=[mecha(np.vstack([on(a,e,.0215) for e in range(24,90,6)]),.0016,.5,1,.8,n=12,root=1,tip=.9) for a in range(30,390,60)]
fin('gorra',dome(.022,23,1.,0,f=lambda A,e:.006*np.cos(np.radians(e))*np.cos(np.radians(A))),visera(),cinta2(21,28,.0225,1,th=.0015),*sea,bola(on(0,90,.024),.007,2,0,.9,1,0,(1,.5,1)))
def ala(R0,R1,y,dy,z=0,n=64,k=9,w=.010):
    V=[];s=[];T=[]
    for u in(0,1):
        for i in range(n):
            a=i/n*6.2832
            for j in range(k):t=j/(k-1);R=R0+(R1-R0)*t;V.append([np.sin(a)*R*.92,y-dy*t*t+w*np.sin(a*3+1)*t*t-(0 if u else .004),C[2]-.008+np.cos(a)*R]);s.append(.93+.10*((i//2+j)%2))
    for u in(0,1):
        for i in range(n):
            for j in range(k-1):
                a=u*n*k+i*k+j;b=u*n*k+((i+1)%n)*k+j;q=[(a,b,b+1),(a,b+1,a+1)];T+=q if u else [x[::-1] for x in q]
    for i in range(n):a=i*k+k-1;b=((i+1)%n)*k+k-1;T+=[(a,a+n*k,b+n*k),(a,b+n*k,b)]
    m=mal(V,T,s,z);N=m.nrm()
    if N[n*k+3][1]<0:m.T=m.T[:,::-1]
    return m
pd=dome(.026,20,1.,0,f=lambda A,e:np.where(e>62,-.012,0));pd.a['s']=.93+.10*(np.arange(len(pd.V))%2)
yb=on(90,22,.02)[1];fin('paja',pd,ala(.100,.215,yb+.004,.022),cinta2(21,34,.0275,1,th=.002))
fin('panuelo',dome(.020,lambda a:float(np.interp(abs(a),[0,60,100,150,180],[34,26,6,-2,-4])),1.,0,f=lambda A,e:.0025*np.sin(np.radians(A*7+e*4))),cinta2(33,40,.0215,1,-62,62,th=.002,n=30),bola(on(180,-4,.022),.014,2,.06,.95,0,3),*[mecha([on(180,-4,.024),on(180+s*6,-14,.036),on(180+s*10,-14,.036)+[0,-.035,-.006],on(180+s*12,-14,.036)+[0,-.075,0]],.019,.18,0,.95,root=.4,tip=.6) for s in(1,-1)])
fin('vincha',cinta2(26,36,.0175,0,th=.003,tilt=6),bola(on(180,26,.022),.011,2,.05,.92,0,2),*[mecha([on(180,26,.022),on(180+s*8,18,.034),on(180+s*9,10,.036)+[0,-.030,0],on(180+s*12,10,.036)+[0,-.070,.0]],.010,.2,0,.95,root=.5,tip=.7) for s in(1,-1)])
# ---------- anteojos
ez=F0[z['i_helper_l_eye']][:,2].max()+.017
def marco(rx,ry,sq,tr=.0019):
    L=[]
    for s in(1,-1):
        c=np.array([s*(EY[0]+.001),EY[1]-.003,ez]);a=np.linspace(0,2*np.pi,28,endpoint=False);cs,sn=np.cos(a),np.sin(a);P=np.stack([c[0]+rx*np.sign(cs)*np.abs(cs)**sq,c[1]+ry*np.sign(sn)*np.abs(sn)**sq,c[2]-.10*(np.abs(c[0]+rx*cs)-.03)],1);P[:,2]=ez-np.clip(np.abs(P[:,0])-.030,0,1)*.28;L.append(aro(P,tr,0,6,closed=True))
        o=np.array([s*(EY[0]+rx+.001),EY[1]+.004,ez-(EY[0]+rx-.030)*.28]);L.append(aro(np.array([o,o+[s*.006,0,-.012],[s*.0835,EY[1]+.004,.055],[s*.0865,EY[1]-.002,.022],[s*.084,EY[1]-.016,.006]]),.0017,0,6))
    g=EY[0]+.001-rx;L.append(aro(np.array([[g,EY[1]+.002,ez],[g*.4,EY[1]+.006,ez+.003],[-g*.4,EY[1]+.006,ez+.003],[-g,EY[1]+.002,ez]]),.0017,0,6));return L
fin('gafas1',*marco(.0245,.0235,1.));fin('gafas2',*marco(.0265,.0200,.55))
pp=np.array([-EY[0],EY[1]-.001,ez+.001]);pt=[]
A=np.linspace(0,2*np.pi,20,endpoint=False);V=[pp+[0,0,.006]]+[pp+[np.cos(a)*.016,np.sin(a)*.013,.004] for a in A]+[pp+[np.cos(a)*.026,np.sin(a)*(.021 if np.sin(a)<0 else .018),-.008*abs(np.cos(a))-.002] for a in A];Tt=[]
for i in range(20):j=(i+1)%20;Tt+=[(0,1+i,1+j),(1+i,21+i,21+j),(1+i,21+j,1+j)]
fin('parche',mal(V,Tt,1.,0),cinta2(-2,1.5,.0125,0,0,360,1,th=.001,tilt=0) if 0 else aro(np.vstack([on(a,8+18*np.cos(np.radians(a+38)),.013) for a in np.linspace(-20,300,40)]),.0022,0,6,.5))
# ---------- aros y collar
ear=F0[HB][(np.abs(F0[HB][:,0])>.082)&(F0[HB][:,1]<EY[1]-.005)&(F0[HB][:,1]>EY[1]-.06)&(F0[HB][:,2]<.05)];lob=ear[np.argmin(ear[:,1])];print('lobulo',lob,'ojo',EY)
fin('aros',*[aro(np.array([[s*(abs(lob[0])+.002),lob[1]-.010+.0125*np.cos(a),lob[2]+.0125*np.sin(a)] for a in np.linspace(0,2*np.pi,16,endpoint=False)]),.0017,0,6,closed=True) for s in(1,-1)])
def collar():
    P=[]
    for a in np.linspace(0,2*np.pi,48,endpoint=False):
        d=np.array([np.sin(a),0,np.cos(a)]);R=.074+.012*max(0,d[2])**2;x=np.array([d[0]*R,.75,-.008+d[2]*R*.98]);p,_,_,_=BVHTree.FromPolygons([Vector(q) for q in F0],BT[F0[BT][:,:,1].max(1)<.53].tolist()).ray_cast(Vector(x),Vector((0,-1,0)));y=p[1] if p else .47;P.append([x[0],max(y,.418)+.003,x[2]+(.004 if d[2]>0 else 0)])
    P=np.array(P)
    for _ in range(4):P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    return P
Pc=collar();cq=aro(Pc,.0019,0,6,closed=True);cq.a['w']=np.tile(np.eye(NB)[1],(len(cq.V),1));f0=Pc[0];dj=bola(f0+[0,-.013,.006],.0085,1,0,1.1,1,0,(.8,1.2,.6));dj.a['w']=np.tile(np.eye(NB)[1],(len(dj.V),1));fin('collar',cq,dj)
# ---------- calzado
FT=F0[z['i_body']];FT=FT[(FT[:,1]<JP['foL'][1]+.02)&(FT[:,0]>0)];G0=FT[:,1].min();zz0,zz1=FT[:,2].min(),FT[:,2].max();AN=JP['foL'];print('pie',G0,zz0,zz1,AN)
LG=F0[z['i_body']];LG=LG[(LG[:,0]>0)&(LG[:,1]<-.45)]
def sec(zv,h=.013):
    q=FT[np.abs(FT[:,2]-zv)<h];return q[:,0].min(),q[:,0].max(),q[:,1].max()
Zs=np.linspace(zz0+.006,zz1-.006,16);SC=np.array([sec(v) for v in Zs])
for _ in range(2):SC[1:-1]=(SC[:-2]+2*SC[1:-1]+SC[2:])/4
def horma(o=.007,top=.062,toe=.004,z=0,capz=None,ycut=None):# empeine cerrado
    n=20;V=[];T=[];ZZ=np.concatenate([[Zs[0]-.012],Zs,[Zs[-1]+.010,Zs[-1]+.016]]);X0=np.interp(ZZ,Zs,SC[:,0]);X1=np.interp(ZZ,Zs,SC[:,1]);H=np.minimum(np.interp(ZZ,Zs,SC[:,2])-G0,top)+toe;K=np.ones(len(ZZ));K[0]=.72;K[-2]=.72;K[-1]=.30
    for i,v in enumerate(ZZ):
        c=(X0[i]+X1[i])/2;w=((X1[i]-X0[i])/2+o)*K[i];h=H[i]*(.55+.45*K[i])
        for j in range(n):a=j/n*6.2832;cs,sn=np.cos(a),np.sin(a);V.append([c+w*np.sign(cs)*abs(cs)**.80,G0+.004+max(0,(sn*.5+.5))**.9*h,v])
    for i in range(len(ZZ)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;T+=[(a,a+n,b+n),(a,b+n,b)]
    for i,f in((0,1),(len(ZZ)-1,0)):
        c=len(V);V.append(np.mean(V[i*n:i*n+n],0))
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;T.append((c,a,b) if f else (c,b,a))
    m=mal(V,T,1.,z,'foL');N=m.nrm()
    if ((m.V-m.V.mean(0))*N).sum()<0:m.T=m.T[:,::-1]
    if capz is not None:m.z=np.where(m.V[m.T].mean(1)[:,2]>capz,1,z)
    return m
def suela(o,y0,y1,z=2,heel=0,grow=0):
    ZZ=np.concatenate([[Zs[0]-.014],Zs,[Zs[-1]+.014]]);X0=np.interp(ZZ,Zs,SC[:,0])-o;X1=np.interp(ZZ,Zs,SC[:,1])+o;m_=(X0+X1)/2;k=np.ones(len(ZZ));k[0]=.62;k[1]=.92;k[-1]=.52;k[-2]=.88;X0=m_+(X0-m_)*k;X1=m_+(X1-m_)*k;O=np.vstack([np.c_[X0,ZZ],np.c_[X1,ZZ][::-1]]);n=len(O);V=[];T=[]
    for y,s in((y0,.97),(y0+.003,1.),(y1-.003,1.),(y1,.97)):
        c=O.mean(0)
        for q in O:p=c+(q-c)*s;V.append([p[0],G0+y,p[1]])
    for r_ in range(3):
        for i in range(n):a,b=r_*n+i,r_*n+(i+1)%n;T+=[(a,b,b+n),(a,b+n,a+n)]
    N=len(ZZ)
    for L_,f in((0,1),(3,0)):
        for i in range(N-1):a,b=L_*n+i,L_*n+i+1;c,d=L_*n+n-1-i,L_*n+n-2-i;q=[(a,b,d),(a,d,c)];T+=q if f else [t[::-1] for t in q]
    m=mal(V,T,1.,z,'foL');NN=m.nrm()
    if ((m.V-m.V.mean(0))*NN).sum()<0:m.T=m.T[:,::-1]
    return m
def cana(y0,y1,o,z=0,flare=0,rim=1,front=0,n=22,lo=.0):# cana de la bota siguiendo la pierna
    V=[];T=[];Y=np.concatenate([np.linspace(y0,y1,9),[y1+.002,y1-.012]]);R=[]
    for i,y in enumerate(Y):
        q=LG[np.abs(LG[:,1]-(AN[1]+max(y,.012)))<.024];c=(q.min(0)+q.max(0))/2;rx,rz=(q[:,0].max()-q[:,0].min())/2,(q[:,2].max()-q[:,2].min())/2;t=min(i/8,1);e=o+flare*t*t-(.006 if i>=10 else 0);bl=sm(.030,-.02,y)*lo
        for j in range(n):a=j/n*6.2832;V.append([c[0]+(rx+e)*np.sin(a),AN[1]+y,c[2]+(rz+e)*np.cos(a)+bl*max(0,np.cos(a))])
    for i in range(len(Y)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;T+=[(a,a+n,b+n),(a,b+n,b)]
    m=mal(V,T,1.,z,'foL');N=m.nrm();c=m.V.mean(0)
    if ((m.V[:n*9]-c)*[1,0,1]*N[:n*9]).sum()<0:m.T=m.T[:,::-1]
    t=sm(AN[1]+.012,AN[1]+.05,m.V[:,1])*.94;m.a['w'][:,BI['foL']]=1-t;m.a['w'][:,BI['knL']]=t
    if rim:m.z=np.where(np.arange(len(m.T))//(2*n)>=7,1,z)
    return m
def cordon(P0,k,dx,dy,dz,m,z=4,r=.0021,b=None):# cordones cruzados
    b=b or bv(m);q=[]
    for i in range(k):
        for s in(1,-1):
            a,c=[P0+np.array([s*dx*(1-0*u),dy*(i+u),dz*(i+u)])*[(-1)**u if 1 else 1,1,1] for u in(0,1)];W=[]
            for t in np.linspace(0,1,6):
                p=a+(c-a)*t;h,_n,_,_=b.find_nearest(Vector(p));W.append(np.array(h)+np.array(_n)*.0022)
            q.append(aro(np.array(W),r,z,5,b='foL'))
    return q
def espejo(L):# el pie derecho es el espejo del izquierdo
    m=join(*L);V=m.V*[-1,1,1];w=m.a['w'].copy()
    for a,b in(('foL','foR'),('knL','knR')):w[:,BI[b]]=m.a['w'][:,BI[a]];w[:,BI[a]]=0
    q=M(V,m.T[:,::-1],w=w,s=m.a['s']);q.z=m.z;return [m,q]
cx=(SC[8,0]+SC[8,1])/2;tz=lambda t:zz0+(zz1-zz0)*t;I0=np.array([cx,AN[1]+.03,tz(.47)])
def zap(n,L,hide):fin(n,*espejo(L),hide=hide)
up=horma(.006,.066,.006);ca=cana(-.045,.155,.017,0,.006,lo=.022);zap('botas',[up,ca,suela(.010,-.004,.020,2),*cordon(np.array([cx,AN[1]-.006,tz(.56)]),3,.013,.014,-.008,up,4),*cordon(np.array([AN[0],AN[1]+.035,AN[2]+.05]),6,.012,.016,-.001,ca,4),cana(.110,.122,.0225,5,0,0)],'bota')
up=horma(.006,.062,.005,capz=tz(.80));ca=cana(-.045,.022,.010,0,.003,lo=.026);zap('zapatillas',[up,ca,suela(.011,-.004,.026,3),suela(.0118,.010,.0135,1),*cordon(np.array([cx,AN[1]-.012,tz(.62)]),4,.013,.012,-.011,up,4)],'pie')
up=horma(.005,.060,.004);ca=cana(-.045,.085,.011,0,.003,lo=.024);zap('botines',[up,ca,suela(.007,-.002,.010,2),*[mal(b.V*[1,.62,1]+[0,G0*.38+.0,0],b.T,1,2,'foL') for b in[bola([AN[0],G0+.010,tz(.13)],.036,2,0,1,2,0,(.95,.5,.95))]]],'botin')
def banda(fn,o=.004):
    m=bodyM(lambda c:(c[:,1]<AN[1]+.09)&(c[:,0]>0));m=m.refine(lambda q:fn(q.V),2,.004);m=m.cut(fn(m.V),lambda q:fn(q.V));N=m.smooth(m.nrm(),4);N/=np.linalg.norm(N,axis=1,keepdims=True);X=m.smooth(m.V,14,.5);h=((X-m.V)*N).sum(1);X=X+N*(np.maximum(0,.002-h)+o)[:,None];m=M(X,m.T,w=m.a['w'],s=np.ones(len(X)));m.z=np.zeros(len(m.T),int);return m
def cruz(s):return lambda V:mn(.0085-np.abs((V[:,2]-tz(.68))*.8+s*(V[:,0]-cx)*.55),V[:,1]-G0-.004)
zap('sandalias',[suela(.006,-.004,.008,2),banda(cruz(1)),banda(cruz(-1),.005),banda(lambda V:.007-np.abs(V[:,1]-AN[1]-.030)),disco([AN[0]+.036,AN[1]+.030,AN[2]],[1,0,0],.006,3) if 0 else banda(lambda V:mn(.007-np.abs((V[:,2]-AN[2]+.004)),V[:,1]-G0-.004,AN[1]+.03-V[:,1]))],None)
# ---------- mochila (cuelga de la columna)
def caja(c,h,z=0,e=.38,n=28,k=14,s=1.):
    V=[];T=[]
    for j in range(k+1):
        p=-np.pi/2+np.pi*j/k
        for i in range(n):a=i/n*6.2832;f=lambda q:np.sign(q)*abs(q)**e;V.append([c[0]+h[0]*f(np.cos(p))*f(np.sin(a)),c[1]+h[1]*f(np.sin(p)),c[2]+h[2]*f(np.cos(p))*f(np.cos(a))])
    for j in range(k):
        for i in range(n):a,b=j*n+i,j*n+(i+1)%n;T+=[(a,b,b+n),(a,b+n,a+n)]
    m=mal(V,T,s,z,'spine');N=m.nrm()
    if ((m.V-np.array(c))*N).sum()<0:m.T=m.T[:,::-1]
    return m
bz=-.185;ho=lambda P,r,z=1,n=7,f=1.:aro(np.array(P,float),r,z,n,f,b='spine')
roll=[caja((0,.468,bz+.004),(.135,.036,.036),4,.9)]+[ho([[s*.07,.468+.039*np.cos(a),bz+.004+.039*np.sin(a)] for a in np.linspace(0,6.2832,18)],.005,5) for s in(1,-1)]
fin('mochila',caja((0,.270,bz),(.118,.155,.062),0,.42),caja((0,.375,bz-.012),(.124,.060,.064),1,.45),caja((0,.205,bz-.062),(.085,.062,.026),0,.45),caja((0,.252,bz-.066),(.088,.018,.028),1,.5),*[caja((s*.118,.215,bz),(.022,.060,.040),0,.55) for s in(1,-1)],*[ho([[s*.055,.330,bz-.078],[s*.055,.300,bz-.090],[s*.055,.262,bz-.097]],.0065,5,6,.4) for s in(1,-1)],*[caja((s*.055,.300,bz-.092),(.011,.009,.004),3,.5,12,6) for s in(1,-1)],*roll)
# guardado: la mochila va suelta; lo demas se ata a la piel
import ropa
ropa.BVB_=[None]
bvBody=BVHTree.FromPolygons([Vector(p) for p in F0],BT.tolist())
hd=[t for t in BT.tolist() if min(F0[i,1] for i in t)>.60];bvHead=BVHTree.FromPolygons([Vector(p) for p in F0],[t if min(F0[i,1] for i in t)>.60 and max(abs(F0[i,0]) for i in t)<.0865 else [t[0]]*3 for t in BT.tolist()])
ropa.BVB_[0]=bvBody
for n in list(OUT):
    m,h,w=OUT[n]
    if m.a['w'].shape[1]==16:m.a['w']=np.hstack([m.a['w'],np.zeros((len(m.V),2))])
    if n.startswith('pelo') or n in('gorra','paja','panuelo','vincha','gafas1','gafas2','parche'):OUT[n]=(m,h,lambda V:bvHead)
ropa.EX={'hair':{str(k):v for k,v in hair.items()}}
guardar('../src/data/cosas.bin',True)
