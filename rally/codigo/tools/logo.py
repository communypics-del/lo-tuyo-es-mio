"""logo LILMO RALLY con letras propias: LILMO geometrica cortada, RALLY pintada a pincel seco. python3 tools/logo.py -> web/logo.webp"""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
W,H=3500,1500;K=6.0;R=np.random.default_rng(12)
NA=(255,84,28)
def lilmo(col):
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);sk=.21
    def P(x,pts,f=255):d.polygon([((x+a)*K+90+(100-b)*K*sk,b*K+80) for a,b in pts],fill=f)
    x=0;L=[(0,0),(27,0),(27,73),(76,73),(68,100),(0,100)]
    P(x,L);x+=84-27*.0;P(x-4,[(0,0),(27,0),(27,100),(0,100)]);x+=40;P(x,L);x+=84
    P(x-2,[(0,100),(0,0),(29,0),(60,45),(91,0),(120,0),(120,100),(93,100),(93,45),(68,80),(52,80),(27,45),(27,100)]);x+=130
    P(x,[(20,0),(96,0),(116,20),(116,80),(96,100),(20,100),(0,80),(0,20)]);P(x,[(30,26),(86,26),(89,29),(89,71),(86,74),(30,74),(27,71),(27,29)],0)
    # un corte fino que cruza toda la palabra, como el filo de una huella
    w=(x+130)*K+200;d.polygon([(0,H*.40+20),(w,H*.21),(w,H*.21+17),(0,H*.40+37)],fill=0)
    return m,x
def curva(p,n=140):
    p=np.array(p,float);p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(p)-2):
        t=np.linspace(0,1,n)[:,None];a,b,c,d=p[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o)
def pincel(d,p,g,seco=.5):
    c=curva(p);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-6;nn=np.stack([-t[:,1],t[:,0]],1);n=len(c);s=np.linspace(0,1,n)
    pr=.80+.28*np.sin(np.clip(s*1.15+.12,0,1)*np.pi)**.6
    for b in np.linspace(-1,1,86):
        o=b*g/2*pr+R.normal(0,g*.006)+np.interp(s,np.linspace(0,1,7),R.normal(0,g*.012,7));ini=int(abs(R.normal(0,.022))*n+abs(b)**3*.03*n);fi=n-int((abs(R.normal(0,.05))+R.random()**4*.14*seco)*n);car=R.random()*.55+.62-seco*.32*(abs(b)**2);q=c+nn*o[:,None];w=max(2,int(g/86*R.uniform(1.5,3.1)));on=True;k=ini;ul=k
        while k<fi:
            L=int(n*R.uniform(.03,.12));x=k/n;f=R.random()<car*1.25-x**2*.75*seco
            if f:d.line([tuple(z) for z in q[k:min(fi,k+L+1)]],fill=255,width=w)
            k+=L if f else max(2,L//2)
    for _ in range(13):# salpicado
        i=R.integers(n//2,n);r=min(11,R.exponential(3)+1.5);x,y=c[i]+nn[i]*R.normal(0,g*.75)+t[i]*R.exponential(g*.5);d.ellipse((x-r,y-r,x+r,y+r),fill=255)
def rally():
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);g=80
    S=[ # trazos de cada letra, en unidades de 100 de alto
     (0,[[(22,4),(14,50),(4,104)],[(2,14),(44,-4),(66,16),(50,42),(16,54)],[(22,52),(46,76),(76,108)]]),
     (70,[[(42,0),(24,50),(-2,104)],[(42,0),(54,52),(64,106)],[(8,70),(36,64),(72,60)]]),
     (142,[[(26,-6),(16,50),(6,96)],[(4,97),(30,96),(58,88)]]),
     (198,[[(28,-10),(16,50),(6,97)],[(4,98),(34,97),(66,86)]]),
     (262,[[(4,2),(16,30),(36,50)],[(76,-14),(48,40),(22,92),(-14,138)]])]
    e=5.0
    for x,T in S:
        for t in T:pincel(d,[((x+a)*e+1330,b*e+640-(x+a)*.10*e) for a,b in t],g)
    return m
A,x=lilmo(None);B=rally();im=Image.new('RGBA',(W,H),(0,0,0,0))
halo=B.filter(ImageFilter.GaussianBlur(5)).point(lambda v:255 if v>70 else 0).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(2))
A=ImageChops.subtract(A,halo)# la pincelada se come un borde de LILMO: asi se leen las dos
im.paste((250,247,240,255),(0,0),A);n=(R.random((H//3,W//3))*34).astype('i2');im2=Image.new('RGBA',(W,H),NA+(255,));im.paste(im2,(0,0),B)
bb=im.getbbox();im=im.crop(bb);im=im.resize((1200,round(1200*im.height/im.width)),Image.LANCZOS);im.save('web/logo.webp',quality=80,method=6,alpha_quality=70);print(im.size)
f=Image.new('RGB',(1500,im.height+100),(40,38,40));f.paste(im,(100,50),im);f.save('/tmp/juegos/logo.png')
