from ropa import *
def base(*c):return c
def wear(c,o,loose=0,**k):return prenda(molde(),o,loose,cut=lambda d:mn(*[f(d) for f in c]),**k)
cu=lambda d:np.hypot(d['x'],d['z']+.012-np.maximum(d['y']-.44,0)*.5)-.080
S2=lambda P:[P,[(-x,y) for x,y in P]]
def sew(m,P,**k):return [cinta(m,q,**k) for q in S2(P)]
# --- remeras
cint=lambda k:lambda d:k*np.exp(-((d['y']-.13)/.09)**2)*(1-d['arm'])
def tee(name,y0,h,u,o,f,loose,largo=None,neck=.458,rib=.013,seed=1,hide_u=None):
    m=base(crew(neck),hem(h),sleeve(u));m=wear(m,off(o,f,seed,ci=cint(.034 if name=='grande' else .006),b=lambda d:sm(.25,.0,d['y'])*(1-d['arm'])*o*.7),loose,largo=largo,hull=.004,zones=[(lambda d:rib-crew(neck)(d),1)]);return m
m=tee('camiseta',0,-.03,.66,.010,.0035,12);b=bv(m);fin('camiseta',m,hide='torso')
m=tee('larga',0,-.03,1.93,.010,.004,12,seed=2);fin('larga',m,hide='torso+brazo')
m=tee('grande',0,-.055,.98,.030,.008,70,largo=-.170,seed=4);fin('grande',m,hide='torso')
m=tee('interior',0,-.02,.35,.006,.001,8,neck=.436);fin('interior',m,hide='torso')
# --- tirantes y vestido
def tank(d,lo=.385,w0=.074,w1=.106,bk=.42):
    x=np.abs(d['x']);fr=d['z']>.0;line=np.where(fr,lo+np.clip(x/.10,0,1)**2*.045,bk);body=line-d['y'];strap=mn(x-w0,w1-x,d['y']-.34,cu(d));arm=.30-d['arm'];a2=np.where(d['y']>.36,.126-x+np.clip(.43-d['y'],0,.1)*.35,.3);return mx(mn(body,arm,a2),strap)
m=wear(base(tank,hem(-.03)),off(.008,.0025,5),6,fino=3,zones=[]);fin('tirantes',m,hide='tank')
m=wear(base(lambda d:tank(d,.375,.080,.094,.36),hem(-.03)),off(.008,.0012,6),4,fino=3);fin('corpino',m,*sew(m,[(.045,.02),(.052,.16),(.075,.30)],w=.0022,z=1),hide='tank')
# --- bikini (tela opaca, corte deportivo)
def bk(d):
    x=np.abs(d['x']);y=d['y'];cup=mn(.392-np.abs(x-.075)*.55-y,y-.268)*1.;band=.011-np.abs(y-.279);st=mn(.0075-np.abs(x-(.080+(y-.385)*.10)),y-.36,cu(d));bck=np.where(d['z']>0,cup,-1);return mx(mn(mx(np.where(d['z']>.02,cup,-1),band),.30-d['arm']),st)
m=wear(base(bk),off(.0075,0),4,fino=3,zones=[(lambda d:.010-np.abs(d['y']-.278),1)],rim=.004);fin('bikini',m)
brief=lambda d:mn(.052-d['y'],d['y']-(-.092+np.clip(np.abs(d['x'])-.02,0,1)*.78))
m=wear(base(brief),off(.0075,0),14,fino=3,zones=[(lambda d:d['y']-.036,1)],rim=.004);fin('malla',m)
# --- sueter corto con faja
def crop(d):
    a=np.where(d['arm']>.45,mn(1.90-d['u'],d['u']+.02+.0*d['x']),mn(.425-d['y'],d['y']-.318));return a
m=wear(base(crop),off(.014,.005,7,p=lambda d:d['arm']*.020*np.sin(np.clip(d['u'],0,2)/2*np.pi)**.6),16,zones=[(lambda d:np.where(d['arm']>.45,d['u']-1.78,-1),1)])
i=wear(base(lambda d:mn(.36-d['y'],d['y']-.24,.3-d['arm'])),off(.006,0),4);i.z[:]=2
c=wear(base(lambda d:mn(.262+.012*np.cos(d['x']*40)-d['y'],d['y']-.055,.3-d['arm'])),off(.011,.0012),8);c.z[:]=3;b=bv(c);L=[]
for k in range(7):y=.235-k*.024;L+=[cinta(c,[(-.022,y),(.022,y-.024)],w=.005,z=4,th=.002,b=b),cinta(c,[(.022,y),(-.022,y-.024)],w=.005,z=4,th=.002,b=b)]
L+=sew(c,[(.030,.255),(.030,.065)],w=.004,z=5,b=b)+sew(c,[(.085,.25),(.075,.16),(.09,.07)],w=.0025,z=5,b=b);fin('sueter',m,i,c,*L,hide='bajo')
# --- pantalones
def pants(leg0,o,f,loose,top=.075,seed=1,extra=None,cuff=None,zones=()):
    m=base(lambda d:mn(top-d['y'],d['y']-leg0));k={'e':extra} if extra else {};return wear(m,off(o,f,seed,**k),loose,zones=[(lambda d:d['y']-(top-.026),1)]+list(zones))
def jean(m,cargo=False,knee=False):
    b=bv(m);L=[cinta(m,[(0,.050),(.002,-.005),(.0,-.045)],w=.003,z=2,b=b)]+sew(m,[(.045,.048),(.062,.012),(.105,-.002)],w=.003,z=2,b=b)
    L+=sew(m,[(.030,.030),(.032,-.045),(.095,-.045),(.097,.030)],w=.003,z=2,dir=(0,0,1),b=b);L+=[cinta(m,[(x,.078),(x,.046)],w=.009,z=1,th=.003,b=b) for x in(.06,-.06)];return L
heb=lambda m:[pegar(m,0,.062,.014,3,h=.006,k=4)]
low=lambda a,y0,y1:lambda d:a*sm(y0,y1,d['y'])*d['leg']
m=pants(-.800,.008,.0045,10,seed=1,extra=low(.010,-.30,-.78));fin('largo',m,*jean(m),*heb(m),hide='pierna')
m=pants(-.215,.010,.004,10,seed=2,extra=low(.010,-.05,-.21));fin('corto',m,*jean(m),*heb(m),hide='muslo')
m=pants(-.565,.009,.0045,10,seed=3,extra=low(.008,-.2,-.5),zones=[(lambda d:-.540-d['y'],1)]);fin('pescador',m,*jean(m),*heb(m),hide='rodilla')
m=pants(-.828,.012,.007,26,seed=4,extra=low(.045,-.05,-.55));fin('ancho',m,*jean(m),*heb(m),hide='pierna')
jog=lambda d:d['leg']*.040*np.exp(-((d['y']+.50)/.22)**2)
m=pants(-.800,.013,.007,20,seed=5,extra=jog,zones=[(lambda d:-.765-d['y'],1)]);b=bv(m);L=[]
for s in(1,-1):# bolsillos laterales
    p,n,_,_=b.ray_cast(Vector((s*.6,-.21,.0)),Vector((-s,0,0)));p=np.array(p);X=s*np.array([1,0,0.]);Y=np.array([s*.05,1,0]);Zv=np.array([0,0,1.])
    def caja(c,h,w,t,z):
        V=[];T=[];
        for a in(0,1):
            for u in np.linspace(0,2*np.pi,24,endpoint=False):
                q=np.array([np.sign(np.cos(u))*abs(np.cos(u))**.35,np.sign(np.sin(u))*abs(np.sin(u))**.35]);V.append(c+X*(t*a-.02*(1-a))+Zv*q[0]*w*(1-.06*a)+Y*q[1]*h*(1-.06*a))
        for k in range(24):a,b=k,(k+1)%24;T+=[(a,b,b+24),(a,b+24,a+24)]
        V.append(c+X*(t+.004));T+=[(48,24+k,24+(k+1)%24) for k in range(24)];r=M(np.array(V),T);r.z=np.full(len(T),z);N=r.nrm();
        if N[48]@X<0:r.T=r.T[:,::-1]
        return r
    L+=[caja(p,.066,.056,.020,0),caja(p+np.array([0,.052,0]),.022,.062,.027,1)]
for s in(1,-1):L.append(tubo([(s*.004,.052,.118),(s*.016,.030,.136),(s*.022,-.01,.140),(s*.026,-.055,.138),(s*.026,-.072,.137)],[.0032,.0032,.0032,.0032,.0045],4))
fin('cargo',m,*jean(m)[1:],*L,hide='pierna')
# --- abrigos abiertos
def coat(h0,u,o,f,loose,gap,neck=.452,seed=1,extra={},zones=(),lo=None):
    h=max(h0,-.055);m=base(crew(neck,.085),hem(h),sleeve(u),front(gap));return wear(m,off(o,f,seed,**extra),loose,zones=zones,hull=.006 if h<.05 else 0,largo=h0 if h0<-.06 else None)
def cuello(m,r0,h,fall,open_,z=1,neck=.500,n=28,lift=.0):
    b=bv(m);V=[];prof=[(0,0),(.35,.55),(.6,1.),(1.05,.80),(1.35,.25),(1.45,-.05)]
    for i in range(n+1):
        a=open_+(2*np.pi-2*open_)*i/n;d=np.array([np.sin(a),0,np.cos(a)]);qx,qz=d[0]*.090,-.012+d[2]*.088;p,_,_,_=bvB.ray_cast(Vector((qx,.75,qz)),Vector((0,-1,0)));y=(p[1] if p else .46)+.006;r=.090
        for f,g in prof:e=min(1,min(i,n-i)/3+.55);V.append(np.array([d[0]*(r-.012+(f-.1)*fall*.9),y+g*h*(e if g>0 else 1)+.012,-.012+d[2]*(r-.012+(f-.1)*fall*.9)]))
    k=len(prof);T=[]
    for i in range(n):
        for j in range(k-1):a=i*k+j;T+=[(a,a+k,a+k+1),(a,a+k+1,a+1)]
    r=M(np.array(V),T);N=r.nrm();r.z=np.full(len(T),z);mid=(n//2)*k+3
    if N[mid]@np.array([0,.2,-1])<0:r.T=r.T[:,::-1]
    return r
def capucha(sc=1.,z=0):
    V=[];n,k=40,14;T=[]
    for i in range(n+1):
        a=.36+(2*np.pi-.72)*i/n;s,c=np.sin(a),np.cos(a);bk=sm(.1,-1,c)
        for j in range(k):
            t=j/(k-1)*2*np.pi*.92-.5;rr=.030+.016*bk;R=.098+.012*bk;dr=np.cos(t)*rr*(1+.5*bk);dy=np.sin(t)*rr*(.95+.55*bk)-.022*bk-(1-bk)*.012*(1+c)
            e=min(1,(min(i,n-i)/4)*.5+.5);V.append([s*(R+dr*e),.522+dy*e-.030*max(c,0),-.004+c*(R*.92+dr*e)-.012*bk])
    for i in range(n):
        for j in range(k-1):a=i*k+j;T+=[(a,a+k,a+k+1),(a,a+k+1,a+1)]
    r=M(np.array(V),T);N=r.nrm();r.z=np.full(len(T),z);C=r.V-np.array([0,.51,0]);C[:,1]*=.3
    if (N*C).sum(1).mean()<0:r.T=r.T[:,::-1]
    return r
cuff=lambda u,z=1:(lambda d:np.where(d['arm']>.45,d['u']-u,-1),z)
hemz=lambda y,z=1:(lambda d:np.where(d['arm']>.45,-1,y-d['y']),z)
def bols(m,x0,x1,y0,y1,flap=True,z=2,b=None):
    b=b or bv(m);return sew(m,[(x0,y1),(x0,y0),((x0+x1)/2,y0-.008),(x1,y0),(x1,y1)],w=.003,z=z,b=b)+(sew(m,[(x0-.003,y1-.012),(x1+.003,y1-.012)],w=.022,z=z+1 if False else 1,th=.002,b=b))
# chaqueta larga
g=lambda y:.030+sm(.30,.47,y)*.030+sm(.15,-.05,y)*.012
m=coat(-.055,1.93,.017,.006,18,g,seed=8,zones=[cuff(1.80),hemz(-.030)]);b=bv(m);fin('chaqueta',m,cuello(m,.09,.040,.034,.50),*bols(m,.062,.115,.02,.085,b=b),*bols(m,.068,.115,.285,.34,b=b),*sew(m,[(.040,.44),(.036,.30),(.036,.0)],w=.003,z=2,b=b),*[pegar(m,.044*s,y,.0055,3) for s in(1,) for y in(.02,.10,.18,.26)],hide='brazo+abrigo')
# camisa abierta, manga corta
g=lambda y:.048+sm(.28,.47,y)*.022+sm(.2,-.05,y)*.020
m=coat(-.115,1.06,.015,.006,18,g,seed=9,zones=[]);b=bv(m);fin('camisa',m,cuello(m,.09,.028,.030,.62),*sew(m,[(.062,.42),(.056,.28),(.066,-.08)],w=.0025,z=2,b=b),*bols(m,.085,.128,.27,.325,b=b)[:2],hide='hombro+abrigo')
# campera corta de cuero
g=lambda y:.055+sm(.25,.46,y)*.012+sm(.25,.1,y)*.018
m=coat(.125,1.62,.016,.006,14,g,seed=10,zones=[cuff(1.50),hemz(.148)]);b=bv(m);fin('campera',m,cuello(m,.09,.045,.046,.52),*sew(m,[(.066,.43),(.062,.30),(.075,.13)],w=.006,z=3,b=b),*sew(m,[(.088,.215),(.125,.245)],w=.005,z=3,b=b),*sew(m,[(.075,.375),(.140,.372)],w=.003,z=2,b=b),*[cinta(m,[(-.14,.37),(0,.385),(.14,.37)],w=.003,z=2,dir=(0,0,1))],hide='codo+corta')
# cardigan
g=lambda y:.058+sm(.25,.46,y)*.006
m=coat(-.235,1.70,.019,.008,34,g,seed=11,zones=[cuff(1.56),hemz(-.205),(lambda d:np.where((d['z']>0)&(d['arm']<.45),.022-(np.abs(d['x'])-g(d['y'])),-1),1)]);fin('cardigan',m,hide='codo+abrigo')
# buzos con capucha
rib=[cuff(1.80),hemz(.0)]
m=wear(base(crew(.452,.085),hem(-.035),sleeve(1.94)),off(.021,.007,12,ci=cint(.014)),26,zones=rib,hull=.004);b=bv(m);cor=[tubo([(s*.030,.492,.095),(s*.034,.455,.128),(s*.036,.40,.150),(s*.037,.345,.163)],[.0036]*3+[.005],4) for s in(1,-1)]
def cord(m,x):# cordones apoyados sobre la tela
    return [cinta(m,[(s*x,.455),(s*(x+.006),.40),(s*(x+.007),.335)],w=.008,z=4,th=.004) for s in(1,-1)]
fin('buzo',m,capucha(),*cord(m,.030),*[cinta(m,P,w=.0035,z=2,b=b) for P in([(-.105,.0),(-.105,.045),(-.055,.125),(.055,.125),(.105,.045),(.105,.0)],)],hide='torso+brazo')
g=lambda y:.030+sm(.12,.44,y)*.034
m=coat(-.095,1.94,.021,.007,24,g,seed=13,zones=[cuff(1.80),hemz(-.068),(lambda d:np.where((d['z']>0)&(d['arm']<.45),.008-(np.abs(d['x'])-g(d['y'])),-1),4)]);b=bv(m);fin('buzoabierto',m,capucha(),*sew(m,[(.075,-.03),(.085,.055),(.13,.095)],w=.004,z=2,b=b),hide='brazo+abrigo')
# correas de la mochila: siguen el torso por encima de cualquier abrigo
def cor(d):
    x,y,z=np.abs(d['x']),d['y'],d['z'];xc=.092+.30*np.clip(.36-y,0,.2)+.55*np.clip(.27-y,0,.1);f=mn(.0125-np.abs(x-xc)*.9,y-.196,z+.004);b=mn(.0125-np.abs(x-.088),y-.36,.004-z);l=mn(.0105-np.abs(y-.207),x-.075,mx(.03-z,x-.118));return mn(mx(f,b,l),.62-d['arm'])
m=wear((cor,),off(.029,0),10,fino=2,rim=.006);fin('correas',m)
