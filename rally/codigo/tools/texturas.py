"""Texturas repetibles: grava, pasto seco, roca y matas. Salen a src/data/*.webp"""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
rng=np.random.default_rng(7);N=1024
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/N
def fbm(f,o=5,g=.5,s=0):
    r=np.random.default_rng(s);t=np.zeros((N,N),np.float32);a=1;n=0
    for k in range(o):
        q=f*2**k
        if q>N//2:break
        G=r.random((q,q),dtype=np.float32);u,v=xx*q,yy*q;i,j=u.astype(int)%q,v.astype(int)%q;fu,fv=u%1,v%1;fu=fu*fu*(3-2*fu);fv=fv*fv*(3-2*fv);i2,j2=(i+1)%q,(j+1)%q
        t+=a*((G[j,i]*(1-fu)+G[j,i2]*fu)*(1-fv)+(G[j2,i]*(1-fu)+G[j2,i2]*fu)*fv);n+=a;a*=g
    return t/n
def piedras(c,s,ocup=1.):
    """piedras redondeadas en grilla c x c: alto, id"""
    r=np.random.default_rng(s);px,py,R,I=r.random((c,c)),r.random((c,c)),r.random((c,c))*.5+.35,r.random((c,c));el=r.random((c,c))*.7+.65;an=r.random((c,c))*6.28;on=r.random((c,c))<ocup;H=np.zeros((N,N),np.float32);ID=np.zeros((N,N),np.float32);u,v=xx*c,yy*c;i,j=u.astype(int),v.astype(int)
    for a in(-1,0,1):
        for b in(-1,0,1):
            I2,J2=(i+a)%c,(j+b)%c;dx=u-(i+a)-px[J2,I2];dy=v-(j+b)-py[J2,I2];ca,sa=np.cos(an[J2,I2]),np.sin(an[J2,I2]);ex=(dx*ca+dy*sa)*el[J2,I2];ey=(-dx*sa+dy*ca)/el[J2,I2];d=(np.abs(ex)**2.4+np.abs(ey)**2.4)**(1/2.4)/(R[J2,I2]*.85);h=np.where((d<1)&on[J2,I2],np.sqrt(np.clip(1-d*d,0,1))*R[J2,I2],0);m=h>H;H[m]=h[m];ID[m]=I[J2,I2][m]
    return H,ID
def normal(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;L=np.sqrt(dx*dx+dy*dy+1);return np.stack([-dx/L,dy/L,1/L],-1)*.5+.5
def guarda(n,a,q=82):Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'src/data/{n}.webp',quality=q,method=6)
mezcla=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
C=lambda *c:np.array(c,np.float32)
# grava: tierra fina + tres tamanos de piedra
f=fbm(8,7,.6,1);h=f*.10;col=mezcla(C(.50,.41,.31),C(.64,.55,.43),np.clip((f-.3)*2.2,0,1))
for c,s,k,oc in((90,3,.16,.8),(44,4,.30,.5),(20,5,.52,.28)):
    H,I=piedras(c,s,oc);m=np.clip(H*9,0,1);t=np.where(I[...,None]<.5,mezcla(C(.47,.43,.39),C(.63,.59,.54),I*2),mezcla(C(.60,.50,.40),C(.74,.66,.56),I*2-1));t=t*(.82+.36*fbm(64,3,.5,s+9)[...,None])*(.72+.5*np.clip(H*1.6,0,1)[...,None]);col=mezcla(col,t,m);h=np.maximum(h,H*k+f*.04)
somb=np.clip(1-(np.asarray(Image.fromarray((np.clip(h,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)),np.float32)/255-h)*2.4,.55,1.1)
guarda('grava',col*somb[...,None]);guarda('grava_n',np.dstack([normal(h,16),np.clip(h*1.8,0,1)])[...,:3],88)
# pasto seco: miles de hojas
im=Image.new('RGB',(N*2,N*2),(104,92,58));d=ImageDraw.Draw(im)
for k in range(52000):
    x,y=rng.random(2)*N*2;a=rng.normal(-1.57,.9);L=rng.uniform(18,62);t=k/52000;b=rng.uniform(.62,1.1)*(.62+.5*t);c=[(201,176,112),(176,152,88),(150,140,80),(214,196,140),(118,116,62)][rng.integers(5)];c=tuple(int(min(255,v*b)) for v in c)
    for ox in(-2*N,0,2*N):
        for oy in(-2*N,0,2*N):
            if -70<x+ox<2*N+70 and -70<y+oy<2*N+70:d.line([(x+ox,y+oy),(x+ox+L*np.cos(a),y+oy+L*np.sin(a))],fill=c,width=int(rng.integers(2,4)))
im=im.resize((N,N),Image.LANCZOS);p=np.asarray(im,np.float32)/255;p=p*(.8+.4*fbm(6,4,.5,21))[...,None];guarda('pasto',p,80)
# roca: granito con grietas y liquenes
f=fbm(5,8,.58,31);g=fbm(40,5,.6,32);cr=np.abs(fbm(6,6,.55,33)-.5)*2;gr=np.clip(1-cr*13,0,1)*.8;h=f*1.4+g*.25-gr*.35;col=mezcla(C(.40,.375,.35),C(.66,.62,.57),np.clip((f-.25)*2,0,1))*(.75+.5*g)[...,None]
col=mezcla(col,C(.60,.56,.36),np.clip((fbm(9,6,.6,35)-.60)*9,0,.6));col=mezcla(col,C(.20,.19,.18),np.clip((fbm(12,6,.6,36)-.62)*8,0,.7));col=col*(1-gr*.6)[...,None];sp=np.random.default_rng(3).random((N,N));col=col*(.93+.14*sp)[...,None]
guarda('roca',col,80);guarda('roca_n',normal(h,14),86)
# matas de paja (4 en fila), con transparencia
A=Image.new('RGBA',(2048,1024),(150,130,78,0));d=ImageDraw.Draw(A)
for m in range(4):
    cx=256+512*m;n=[330,250,360,190][m]
    for k in range(n):
        t=k/n;an=rng.normal(0,.42 if m!=2 else .6);L=rng.uniform(420,930)*(1-.35*abs(an))*(.75 if m==3 else 1);x=cx+rng.normal(0,38);b=.72+.5*t;c=[(206,180,112),(182,156,88),(160,146,84),(224,206,150),(128,124,66)][rng.integers(5)];P=[];cur=an*rng.uniform(.5,1.5)
        for i in range(12):
            u=i/11;P.append((x+np.sin(an+cur*u*.8)*L*u*.62,1020-np.cos(an*.6+cur*u*.5)*L*u))
        for i in range(11):
            u=i/11;s=b*(.5+.62*u);xx0=min(max(P[i][0],512*m+3),512*m+508),P[i][1];x1=min(max(P[i+1][0],512*m+3),512*m+508),P[i+1][1];d.line([xx0,x1],fill=(*[int(min(255,v*s)) for v in c],255),width=max(2,int(6*(1-u)+1.5)))
A=A.resize((1024,512),Image.LANCZOS);a=np.asarray(A).copy();al=a[...,3:]/255.;rgb=np.where(al>.02,a[...,:3],(140,122,74));Image.fromarray(np.dstack([rgb,a[...,3]]).astype(np.uint8)).save('src/data/matas.webp',quality=80,method=6)
# humo de polvo
q=512;Y,X=np.mgrid[0:q,0:q]/q*2-1.;r=np.hypot(X,Y);f=fbm(5,6,.6,51)[:q,:q];al=np.clip((1-r)*1.25-.95+f*1.55,0,1)**1.25*np.clip((1-r)*3,0,1);sh=np.clip(.30+1.5*(fbm(5,6,.62,52)[:q,:q]-.32)-.22*Y,0,1)
Image.fromarray(np.dstack([np.clip(sh[...,None].repeat(3,2),0,1)*255,al*255]).astype(np.uint8)).resize((256,256)).save('src/data/polvo.webp',quality=80)
