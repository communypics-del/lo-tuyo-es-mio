# Texturas pixel art generadas por codigo. 64 px = 2 m
import numpy as np, os
from PIL import Image
OUT=os.path.join(os.path.dirname(__file__),'..','models','tex'); os.makedirs(OUT,exist_ok=True)
R=np.random.default_rng(7)
def noise(n,cells,oct=3):
    out=np.zeros((n,n)); amp=1; tot=0
    for o in range(oct):
        c=min(n,cells*2**o); g=R.random((c,c)); xs=np.arange(n)*c/n; i=xs.astype(int); f=xs-i; f=f*f*(3-2*f); j=(i+1)%c
        a=g[np.ix_(i,i)]*(1-f)[None]+g[np.ix_(i,j)]*f[None]; b=g[np.ix_(j,i)]*(1-f)[None]+g[np.ix_(j,j)]*f[None]
        out+=amp*(a*(1-f)[:,None]+b*f[:,None]); tot+=amp; amp*=.55
    out/=tot; return (out-out.min())/(np.ptp(out)+1e-9)
def ramp(v,cols):
    c=np.array([[int(h[i:i+2],16) for i in (1,3,5)] for h in cols],float); k=np.clip((v*len(cols)).astype(int),0,len(cols)-1); return c[k]
def save(n,a,alpha=None):
    a=np.clip(a,0,255).astype(np.uint8)
    if alpha is not None: a=np.dstack([a,(alpha*255).astype(np.uint8)])
    Image.fromarray(a).save(f'{OUT}/{n}.png')
def dith(n,s): return (R.random((n,n))-.5)*s
N=64
def planks(cols,w=8,name='wood',gap=.45):
    a=np.zeros((N,N,3))
    for p in range(N//w):
        base=R.random()*.35+.3
        grain=np.repeat(noise(N,4,3)[:, :1],w,1)*.25+R.random((N,w))*.16+np.repeat(R.random((1,w)),N,0)*.22
        v=np.clip(base+grain-.2,0,.999); a[:,p*w:(p+1)*w]=ramp(v,cols)
        a[:,p*w]*=gap; a[:,p*w+1]*=1.12
        y=int(R.integers(0,N)); a[y,p*w:(p+1)*w]*=.55
        for q in(1,3):
            a[(y+q)%N,p*w+2]*=.4; a[(y+q)%N,p*w+w-2]*=.4
        if R.random()<.7:
            ky=int(R.integers(4,N-4)); kx=p*w+w//2; a[ky-1:ky+2,kx-1:kx+2]*=.72; a[ky,kx]*=.6
    save(name,a)
planks(['#4a3020','#5f3f28','#765033','#8c6240','#a37650','#b88a61'])
planks(['#54493d','#6b5e4f','#817262','#978875','#ab9d89','#bdb09b'],name='driftwood')
planks(['#2c1d15','#38261b','#463022','#553b2a','#654833'],name='darkwood')
v=noise(N,8,3)*.7+dith(N,.18)+.15; save('paint',ramp(v,['#c9c4bd','#dcd8d2','#e9e6e1','#f3f1ed','#fbfaf8']))
g=np.linspace(0,1,N)[:,None]; m=noise(N,6,4)
a=ramp(v,['#c9c4bd','#dcd8d2','#e9e6e1','#f3f1ed','#fbfaf8']); mud=(m+g*.5+dith(N,.2))>.86; a[mud]=ramp(m,['#5b4430','#6e5339','#816445'])[mud]; save('paintmud',a)
v=noise(N,10,3)*.6+dith(N,.2)+.2; save('metal',ramp(v,['#3b3e42','#474b50','#54585e','#62676d','#72777d']))
save('black',ramp(v,['#17181a','#1d1f21','#242629','#2c2f32']))
save('chrome',ramp(v,['#8f959b','#a5abb0','#bbc0c4','#d3d6d8','#eceded']))
save('rubber',ramp(noise(N,16,2)*.7+dith(N,.3)+.15,['#141414','#1b1b1b','#232322','#2c2b29','#3a352e']))
h=noise(N,5,4)
a=ramp(noise(N,8,3)*.6+dith(N,.15)+.2,['#29424c','#30505b','#385d69','#436b77']); r=h+dith(N,.18)>.56; a[r]=ramp(noise(N,12,3),['#5a2d1a','#7a3c1f','#985027','#b5672f','#c97f40'])[r]
for y in (0,32): a[y]*=.6; a[y+1]*=1.15; a[(y+3),::6]*=.5
a[:,0]*=.65; save('hull',a)
a=ramp(noise(N,8,4)*.8+dith(N,.2)+.1,['#4a2415','#63301a','#7e4122','#9a552b','#b56b38']); a[0]*=.6; a[:,0]*=.7; save('rust',a)
a=ramp(noise(N,8,3)*.6+dith(N,.12)+.2,['#a9a598','#c0bcae','#d5d1c3','#e6e2d5']); r=h+dith(N,.15)>.68; a[r]=ramp(noise(N,12,3),['#7a3c1f','#985027','#b5672f'])[r]; a[0]*=.7; save('whitehull',a)
save('glass',ramp(np.clip(np.add.outer(np.arange(N),np.arange(N))%64/64*.5+dith(N,.08)+.2,0,1),['#18242b','#213139','#2b3f49','#3a535e','#587783']))
save('canvas',ramp(noise(N,6,3)*.6+(np.indices((N,N)).sum(0)%2)*.12+.15,['#a08c66','#b7a27a','#cbb78d','#dbc9a1','#e8d9b6']))
save('rope',ramp((np.indices((N,N)).sum(0)%6)/6*.7+dith(N,.2)+.1,['#6b5433','#866b43','#a28557','#bd9f6e']))
save('light',np.full((N,N,3),255.)*np.array([1,.93,.72])); save('red',np.full((N,N,3),1.)*np.array([200,32,24])); save('orange',np.full((N,N,3),1.)*np.array([238,130,30]))
def bark(cols,name):
    v=np.repeat(R.random((1,N)),N,0)*.4+noise(N,8,4)*.5+dith(N,.25)+.05; save(name,ramp(v,cols))
bark(['#2f2118','#3d2b1f','#4d3727','#5f4531','#73563d'],'bark')
y=np.arange(N)[:,None]; v=((y%8)/8)*.45+noise(N,12,2)*.35+dith(N,.2)+.1; a=ramp(v,['#5a4631','#705840','#876c50','#9f8364','#b59a78']); a[::8]*=.7; save('palmbark',a)
v=noise(N,5,5)*.85+dith(N,.14)+.06; save('rock',ramp(v,['#4d4c4b','#5d5b59','#6e6b67','#807c76','#938e86','#a8a298']))
save('thatch',ramp(np.repeat(R.random((1,N)),N,0)*.5+dith(N,.3)+.25-((np.arange(N)[:,None]%16)/16)*.2,['#6d5a2f','#87703a','#a18848','#bba158','#d1b96e']))
save('fire',ramp(noise(N,8,2),['#200c08','#3a120a','#7b230d','#d2571a']))
# hojas con transparencia
def frond():
    W,H=128,48; al=np.zeros((H,W)); c=np.zeros((H,W,3)); cols=['#24541f','#2f6b27','#3f8430','#559a3a','#77b04a']
    for x in range(W):
        t=x/W; half=(np.sin(np.pi*min(1,t*1.05)**.6)*21+1) if t<.98 else 1
        for s in(-1,1):
            for d in range(int(half)):
                xx=x+int(d*.75); 
                if xx>=W: continue
                if (x%6)<4 or d<3:
                    yy=H//2+s*d
                    if 0<=yy<H:
                        al[yy,xx]=1; v=.35+.35*(d/22)+(x%6)*.06+(R.random()-.5)*.15+(.12 if s<0 else -.05); c[yy,xx]=ramp(np.array([v]),cols)[0]
    al[H//2-1:H//2+1,:W-4]=1; c[H//2-1:H//2+1]=[150,160,80]; save('palmleaf',c,al)
frond()
def pine():
    W=64;al=np.zeros((W,W));c=np.zeros((W,W,3));cols=['#16331f','#1d4327','#275531','#33683c','#457d49']
    for k in range(520):
        y=int(R.random()**.8*W); half=(y/W)*30+2; x=int(32+(R.random()*2-1)*half); L=int(R.integers(4,9)); s=1 if x>32 else -1; v=R.random()*.6+.3*(1-y/W)
        for d in range(L):
            yy=y+d;xx=x+s*(d//2)
            if 0<=yy<W and 0<=xx<W: al[yy,xx]=1;c[yy,xx]=ramp(np.array([v+d*.03]),cols)[0]
    save('pineleaf',c,al)
pine()
def leaf(name,cols,n=230):
    W=64;al=np.zeros((W,W));c=np.zeros((W,W,3))
    for k in range(n):
        r=R.random()**.6*27;t=R.random()*6.283;x=int(32+np.cos(t)*r);y=int(32+np.sin(t)*r);v=.75-(y/W)*.6+R.random()*.25
        for dx,dy in[(0,0),(1,0),(0,1),(1,1),(2,1),(1,2),(-1,1)]:
            xx,yy=x+dx,y+dy
            if 0<=xx<W and 0<=yy<W: al[yy,xx]=1;c[yy,xx]=ramp(np.array([v-(dx+dy)*.06]),cols)[0]
    save(name,c,al)
leaf('bushleaf',['#244a1f','#2f5e26','#3d7430','#50893a','#6ba048']); leaf('jungleleaf',['#1a4224','#22552c','#2d6b36','#3f8242','#5a9a50'],320)
print(len(os.listdir(OUT)),'texturas')
N=128
v=noise(N,7,5)*.6+dith(N,.22)+.18; save('t_sand',ramp(v,['#c2a06a','#d0b07a','#dcbf8a','#e6cb98','#eed7a8']))
v=noise(N,6,5)*.65+dith(N,.3)+.16; save('t_grass',ramp(v,['#53642c','#617233','#71813b','#828f46','#969f54','#aaae62']))
v=noise(N,8,5)*.7+dith(N,.22)+.12; a=ramp(v,['#6a4a30','#7b583a','#8c6746','#9d7752','#ae8961']); 
for k in range(26):
    y,x=R.integers(1,N-2,2); a[y:y+2,x:x+2]=[176,160,140]; a[y+2,x:x+2]=[80,58,40]
save('t_dirt',a)
v=noise(N,5,6)*.8+dith(N,.12)+.08; v+=np.sin(np.arange(N)/N*6.283*7)[:,None]*.05; save('t_cliff',ramp(v,['#585450','#6b655f','#7e776f','#91897f','#a59c90','#b8af a1'.replace(' ','')]))
v=noise(N,6,4)*.5+dith(N,.1)+.35; save('t_snow',ramp(v,['#c3d0de','#d5dfe9','#e6edf3','#f5f8fb']))
W=64;H=32;al=np.zeros((H,W));c=np.zeros((H,W,3))
for k in range(30):
    x=float(R.integers(5,W-5)); h=int(R.integers(12,31)); s=(R.random()-.5)*.6
    for y in range(h):
        xx=int(x+s*y*y/18); yy=H-1-y
        if 0<=xx<W:
            for q in range(2 if y<h*.6 else 1):
                if xx+q<W: al[yy,xx+q]=1; c[yy,xx+q]=ramp(np.array([.15+y/h*.75+R.random()*.1]),['#50622b','#617333','#77853c','#929a4a','#b0b060'])[0]
save('grassblade',c,al)
