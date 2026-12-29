"""Terreno real + camino: saca del GPX y de las alturas abiertas los datos que usa el juego.
uso: python3 datos.py tramo.gpx kmDesde kmHasta"""
import sys,re,math,io,json,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
f,k0,k1=sys.argv[1],float(sys.argv[2])*1000,float(sys.argv[3])*1000
P=np.array([(float(a),float(b)) for a,b in re.findall(r'lat="(.*?)" lon="(.*?)"',open(f).read())])
s=np.arange(len(P))*10.;m=(s>=k0)&(s<=k1);P=P[m]
la0,lo0=P.mean(0);KX=111320*math.cos(math.radians(la0));KY=110850
X=(P[:,1]-lo0)*KX;Z=-(P[:,0]-la0)*KY
def grilla(z,x0,z0,n,paso):
    N=256*2**z;T={}
    gx,gz=np.meshgrid(x0+np.arange(n)*paso,z0+np.arange(n)*paso);lo=lo0+gx/KX;la=np.radians(la0-gz/KY);S=np.sin(la)
    px=(lo+180)/360*N-.5;py=(.5-np.log((1+S)/(1-S))/(4*math.pi))*N-.5
    i,j=np.floor(px).astype(int),np.floor(py).astype(int);a,b=i.min()//256,j.min()//256;c,d=(i.max()+1)//256,(j.max()+1)//256
    M=np.zeros(((d-b+1)*256,(c-a+1)*256))
    def g(q):
        u,v=q;t=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{u}/{v}.png',timeout=30).read())).convert('RGB')).astype(float);M[(v-b)*256:(v-b+1)*256,(u-a)*256:(u-a+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    with ThreadPoolExecutor(8) as E:list(E.map(g,[(u,v) for u in range(a,c+1) for v in range(b,d+1)]))
    i-=a*256;j-=b*256;fx,fy=px-np.floor(px),py-np.floor(py)
    return (M[j,i]*(1-fx)+M[j,i+1]*fx)*(1-fy)+(M[j+1,i]*(1-fx)+M[j+1,i+1]*fx)*fy
cx,cz=(X.min()+X.max())/2,(Z.min()+Z.max())/2;R=max(np.ptp(X),np.ptp(Z))/2+1000;paso=16;n=int(2*R/paso)+1
A=grilla(13,cx-R,cz-R,n,paso)
nl=161;pl=200;L=grilla(10,cx-nl//2*pl,cz-nl//2*pl,nl,pl)
def bil(A,x,z):
    u,v=(x-cx+R)/paso,(z-cz+R)/paso;i,j=u.astype(int),v.astype(int);f,g=u-i,v-j;return (A[j,i]*(1-f)+A[j,i+1]*f)*(1-g)+(A[j+1,i]*(1-f)+A[j+1,i+1]*f)*g
h=bil(A,X,Z);w=np.hanning(37);w/=w.sum();h=np.convolve(np.pad(h,18,'reflect',reflect_type='odd'),w,'valid')
b=float(np.floor(A.min()))
np.concatenate([((A-b)*10).round().ravel(),((L-b)*10).round().ravel()]).astype('<i2').tofile('src/data/terreno.bin')
json.dump(dict(n=n,paso=paso,x0=round(cx-R,2),z0=round(cz-R,2),base=b,nl=nl,pl=pl,xl=round(cx-nl//2*pl,2),zl=round(cz-nl//2*pl,2),km0=k0/1000,cam=[[round(float(a),2),round(float(c),2),round(float(q-b),2)] for a,c,q in zip(X,Z,h)]),open('src/data/camino.json','w'))
print('grilla',n,'camino',len(X),'alto',h.min(),h.max(),'pend%',np.abs(np.diff(h)).max()*10,'ext',np.ptp(X),np.ptp(Z),'terreno',A.min(),A.max(),'lejos',L.min(),L.max())
