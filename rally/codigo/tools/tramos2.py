"""Arma los tramos: camino (Overture Maps / OpenStreetMap) + alturas reales -> src/data/tramos/ID.tr
uso: python3 tools/tramos2.py rutas.json [ids]"""
import sys,math,io,json,struct,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R=json.load(open(sys.argv[1]))
VEN={'clavero':4200,'capilla':4000,'cumbre':4200,'portugal':(1450,5750),'zelanda':4200,'gales':4200,'suecia':4200,'tematico':(0,9e9),'condor':(2450,10500)}
# pais, pedazos (indice, dado vuelta), desde, hasta en metros
T={'monaco':([626],6450,10150),'espana':([1482],1900,5700),'finlandia':([3311,3310,3330,3352,2576,2606],150,4350),'mexico':(None,0,4032)}
def d(a,b):return math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111000
def junta(L):
    P=L[0]
    for q in L[1:]:
        if d(P[-1],q[0])>5 and d(P[-1],q[-1])<5:q=q[::-1]
        elif d(P[-1],q[0])>5:
            P=P[::-1]
            if d(P[-1],q[0])>5:q=q[::-1]
        assert d(P[-1],q[0])<5,d(P[-1],q[0]);P=P+q[1:]
    return P
# vegetacion real: ESA WorldCover 2021 (10 m, CC BY 4.0). Por celda: arboles, arbustos y piedra de 0 a 1, tres capas de n*n bytes
SAT={'condor'}
def satelite(x0,z0,n,paso,lo0,la0,KX,KY):
    import rasterio
    from rasterio.windows import from_bounds
    a0,a1=lo0+x0/KX-.002,lo0+(x0+n*paso)/KX+.002;b1,b0=la0-z0/KY+.002,la0-(z0+n*paso)/KY-.002
    f=lambda v,l,p,q:(p if v>=0 else q)+str(abs(int(v//3*3))).zfill(l)
    with rasterio.open('/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_'+f(la0,2,'N','S')+f(lo0,3,'E','W')+'_Map.tif') as r:
        w=from_bounds(a0,b0,a1,b1,r.transform);M=r.read(1,window=w);t=r.window_transform(w)
    gx,gz=np.meshgrid(x0+np.arange(n)*paso,z0+np.arange(n)*paso);u=(lo0+gx/KX-t.c)/t.a-.5;v=(la0-gz/KY-t.f)/t.e-.5;o=[]
    for c in((10,),(20,),(60,)):
        B=np.isin(M,c).astype(float);i,j=np.floor(u).astype(int),np.floor(v).astype(int);p,q=u-i,v-j
        g=(B[j,i]*(1-p)+B[j,i+1]*p)*(1-q)+(B[j+1,i]*(1-p)+B[j+1,i+1]*p)*q;o.append((g*255).round().astype('u1').tobytes())
    return b''.join(o)
def haz(id):
    P=np.array(R[id]);lo0,la0=P.mean(0);KX=111320*math.cos(math.radians(la0));KY=111000
    X=(P[:,0]-lo0)*KX;Z=-(P[:,1]-la0)*KY;s=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))];v=VEN[id];u=np.arange(0,s[-1],10.);xu,zu=np.interp(u,s,X),np.interp(u,s,Z)
    if isinstance(v,tuple):k0,k1=v[0],min(v[1],s[-1])
    else:
        # la parte mas divertida: donde el camino mas dobla
        g=np.abs(np.diff(np.unwrap(np.arctan2(np.diff(zu),np.diff(xu)))));c=np.r_[0,np.cumsum(np.minimum(g,.35))];m=int(v/10);k0=int(np.argmax(c[m:]-c[:-m]))*10;k0=min(k0,s[-1]-v);k1=k0+v
    u=np.arange(k0,k1,10.);X,Z=np.interp(u,s,X),np.interp(u,s,Z)
    def grilla(z,x0,z0,n,paso):
        N=256*2**z;gx,gz=np.meshgrid(x0+np.arange(n)*paso,z0+np.arange(n)*paso);lo=lo0+gx/KX;S=np.sin(np.radians(la0-gz/KY))
        px=(lo+180)/360*N-.5;py=(.5-np.log((1+S)/(1-S))/(4*math.pi))*N-.5;i,j=np.floor(px).astype(int),np.floor(py).astype(int);a,b=i.min()//256,j.min()//256;c,e=(i.max()+1)//256,(j.max()+1)//256;M=np.zeros(((e-b+1)*256,(c-a+1)*256))
        def g(q):
            u,v=q
            for t in range(4):
                try:r=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{u}/{v}.png',timeout=30).read();break
                except Exception:
                    if t==3:raise
            t=np.asarray(Image.open(io.BytesIO(r)).convert('RGB')).astype(float);M[(v-b)*256:(v-b+1)*256,(u-a)*256:(u-a+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
        with ThreadPoolExecutor(8) as E:list(E.map(g,[(u,v) for u in range(a,c+1) for v in range(b,e+1)]))
        i-=a*256;j-=b*256;fx,fy=px-np.floor(px),py-np.floor(py);return (M[j,i]*(1-fx)+M[j,i+1]*fx)*(1-fy)+(M[j+1,i]*(1-fx)+M[j+1,i+1]*fx)*fy
    cx,cz=(X.min()+X.max())/2,(Z.min()+Z.max())/2;H=max(np.ptp(X),np.ptp(Z))/2+1000;paso=16;n=int(2*H/paso)+1
    A=grilla(13,cx-H,cz-H,n,paso)
    # quita escalones del dato de altura
    k=np.array([1,4,6,4,1.])/16
    for _ in range(2 if id=='finlandia' else 1):A=np.apply_along_axis(lambda r:np.convolve(np.pad(r,2,'edge'),k,'valid'),0,A);A=np.apply_along_axis(lambda r:np.convolve(np.pad(r,2,'edge'),k,'valid'),1,A)
    nl=161;pl=200;L=grilla(10,cx-nl//2*pl,cz-nl//2*pl,nl,pl)
    def bil(x,z):
        u,v=(x-cx+H)/paso,(z-cz+H)/paso;i,j=u.astype(int),v.astype(int);f,g=u-i,v-j;return (A[j,i]*(1-f)+A[j,i+1]*f)*(1-g)+(A[j+1,i]*(1-f)+A[j+1,i+1]*f)*g
    if id=='zelanda':A=np.where(A<=.6,-9.,A);L=np.where(L<=2,-30.,L)
    h=bil(X,Z);m=37 if id not in('finlandia','suecia','gales') else 21;w=np.hanning(m);w/=w.sum();h=np.convolve(np.pad(h,m//2,'reflect',reflect_type='odd'),w,'valid')
    # pendiente maxima creible para una ruta: 13 %
    for _ in range(400):
        q=np.diff(h);e=np.clip(q,-1.3,1.3)-q
        if np.abs(e).max()<.01:break
        h[1:]+=e/2;h[:-1]-=e/2
    b=float(np.floor(min(A.min(),L.min() if id!='monaco' else A.min())));L=np.clip(L,b-3000,b+3200);sp=lambda M:np.clip(((M-b)*10).round(),-32000,32000)
    J=dict(n=n,paso=paso,x0=round(cx-H,2),z0=round(cz-H,2),base=b,nl=nl,pl=pl,xl=round(cx-nl//2*pl,2),zl=round(cz-nl//2*pl,2),cam=[[round(float(a),2),round(float(c),2),round(float(q-b),2)] for a,c,q in zip(X,Z,h)])
    extra=b''
    # puentes reales (Overture Maps / OpenStreetMap): punta, punta y numero de colgante (0: puente comun)
    if id=='condor':J['pu']=[[round(v,2) for v in((a-lo0)*KX,-(b-la0)*KY,(c-lo0)*KX,-(e-la0)*KY)]+[t] for a,b,c,e,t in json.load(open('tools/puentes_copina.json'))]
    if id in SAT:extra=satelite(cx-H,cz-H,n,paso,lo0,la0,KX,KY);J['veg']=1
    guarda(id,J,np.concatenate([sp(A).ravel(),sp(L).ravel()]).astype('<i2').tobytes()+extra)
    dd=np.hypot(X[:,None]-X,Z[:,None]-Z);I=np.arange(len(X));dd[np.abs(I[:,None]-I)<6]=1e9
    ps=[u[np.argmin(np.hypot(X-(a-lo0)*KX,Z+(c-la0)*KY))]-k0 for a,c in[(-8.0868537,41.5031915)]] if id=='portugal' else ''
    return id,'desde',round(k0),'salto',ps,'base',b,'largo',len(X)*10,'grilla',n,'alto',round(h.min()),round(h.max()),'pend',round(np.abs(np.diff(h)).max()*10,1),'brazos mas cerca',round(dd.min(),1)
def guarda(id,J,B):
    j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(f'src/data/tramos/{id}.tr','wb').write(struct.pack('<I',len(j))+j+B)
for r in ThreadPoolExecutor(3).map(haz,sys.argv[2:] or VEN):print(*r)
