"""Arma Jesus Maria: calles, edificios, plazas, rio, vias (Overture Maps / OpenStreetMap) + alturas -> src/data/tramos/jesusmaria.tr
uso: python3 tools/ciudad.py carpeta_con_json   (los json los baja tools/ciudad_baja.py)"""
import sys,math,io,json,struct,heapq,urllib.request,collections,numpy as np,shapely
from shapely.geometry import shape,Polygon,LineString,box,Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D=sys.argv[1];LA,LO=-30.9795,-64.0945;KX=111320*math.cos(math.radians(LA));KY=111000;M_=1680
L=lambda n:json.load(open(f'{D}/{n}.json'));f=lambda p:((p[0]-LO)*KX,-(p[1]-LA)*KY);tr=lambda g:shapely.transform(shape(g),lambda a:np.c_[(a[:,0]-LO)*KX,-(a[:,1]-LA)*KY]);B=box(-M_,-M_,M_,M_)
nom=lambda r:(r.get('names') or {}).get('primary')
polis=lambda g:[g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon'];lins=lambda g:[g] if g.geom_type=='LineString' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='LineString']
# ---- edificios
E=[]
for r in L('building'):
    for g in polis(tr(r['g'])):
        g=g.simplify(.35);
        if g.area>9 and B.contains(g):E.append([g,nom(r),r['class']])
T=STRtree([e[0] for e in E])
# ---- calles
HW={'trunk':5.2,'secondary':4.6,'tertiary':4.3,'residential':3.7,'living_street':3.4,'unclassified':3.6,'service':2.6,'unknown':2.8,'track':2.2,'footway':1.1,'path':1.0,'cycleway':1.2,'steps':1.}
C=[];V=[]
for r in L('segment'):
    g=tr(r['g']).intersection(B)
    for q in lins(g):
        if q.length<4:continue
        if r['subtype']=='rail':V.append(q.simplify(.3));continue
        c=r['class'];s=(r['road_surface'] or [{}])[0].get('value') if r['road_surface'] else None;hw=HW.get(c,3)
        if c in('footway','path','cycleway','steps','service','track'):pea=c in('footway','path','cycleway','steps')
        else:
            pea=False;ds=[]
            for k in np.arange(3,q.length,6):
                p=q.interpolate(k);d=min((E[i][0].distance(p) for i in T.query(p.buffer(9))),default=9);ds.append(d)
            if ds:
                m=float(np.percentile(ds,12));hw=min(hw,max(2.6,m-1.5))
        C.append(dict(g=q.simplify(.25),hw=hw,n=nom(r),t=2 if pea else 1 if s in('unpaved','dirt','gravel') or c in('track','path') else 0,c=c,m=bool(1)))
# nada construido arriba de una calle
A=STRtree([c['g'] for c in C if c['t']<2]);cc=[c for c in C if c['t']<2]
def libre(e):
    g=e[0];I=[i for i in A.query(g.buffer(6)) if cc[i]['c'] not in('service','track')]
    q=max((cc[i]['hw']+.9-g.distance(cc[i]['g']) for i in I),default=0)
    if q<=0:return e
    z=unary_union([cc[i]['g'].buffer(cc[i]['hw']+.9,quad_segs=2) for i in I]);h=polis(g.difference(z));h=max(h,key=lambda a:a.area,default=None)
    if h is None or h.area<14 or h.area<.35*g.area:return None
    h=h.simplify(.4);return [h,e[1],e[2]] if h.geom_type=='Polygon' else None
n0=len(E);E=[e for e in map(libre,E) if e];print('edificios',n0,'->',len(E),'calles',len(C))
# ---- recorrido: camino mas corto por las calles entre paradas
P_=[(-300,-1290),(-318,-1035),(-168,-725),(150,-560),(232,-540),(60,-160),(-95,215),(-270,150),(-720,-30),(-960,535),(-480,1040),(-130,300)]
G=collections.defaultdict(dict);kk=lambda p:(round(p[0]*2),round(p[1]*2))
for r in L('segment'):
    if r['subtype']!='road' or r['class'] not in('trunk','secondary','tertiary','residential','living_street','unclassified'):continue
    q=[f(p) for p in r['g']['coordinates']];co={'secondary':.8,'tertiary':.9,'trunk':4}.get(r['class'],1.6)
    for a,b in zip(q,q[1:]):
        d=math.dist(a,b)*co
        if d>0:G[kk(a)][kk(b)]=min(d,G[kk(a)].get(kk(b),9e9));G[kk(b)][kk(a)]=G[kk(a)][kk(b)]
N=list(G);NA=np.array(N)/2;cerca=lambda p:N[int(np.argmin(np.hypot(*(NA-p).T)))]
def va(a,b,usa):
    Q=[(0,a)];d={a:0};pr={}
    while Q:
        k,u=heapq.heappop(Q)
        if u==b:break
        if k>d[u]:continue
        for v,w in G[u].items():
            w=w*(30 if v in usa else 1)
            if k+w<d.get(v,9e18):d[v]=k+w;pr[v]=u;heapq.heappush(Q,(k+w,v))
    o=[b]
    while o[-1]!=a:o.append(pr[o[-1]])
    return o[::-1]
R=[cerca(P_[0])];usa=set()
for p in P_[1:]:
    q=va(R[-1],cerca(p),usa);R+=q[1:];usa|=set(q[:-1])
# saca idas y vueltas
o=[]
for p in R:
    if len(o)>1 and o[-2]==p:o.pop()
    elif not o or o[-1]!=p:o.append(p)
R=LineString([(a/2,b/2) for a,b in o]);print('recorrido',round(R.length),'simple',R.is_simple)
u=np.arange(0,R.length,8.);X=np.array([R.interpolate(k).x for k in u]);Z=np.array([R.interpolate(k).y for k in u])
dd=np.hypot(X[:,None]-X,Z[:,None]-Z);I=np.arange(len(X));dd[np.abs(I[:,None]-I)<8]=1e9;i,j=np.unravel_index(dd.argmin(),dd.shape);print('brazos',round(dd.min(),1),(X[i],Z[i]),i*8,j*8)
# ---- alturas
def grilla(z,x0,z0,n,paso):
    N=256*2**z;gx,gz=np.meshgrid(x0+np.arange(n)*paso,z0+np.arange(n)*paso);lo=LO+gx/KX;S=np.sin(np.radians(LA-gz/KY));px=(lo+180)/360*N-.5;py=(.5-np.log((1+S)/(1-S))/(4*math.pi))*N-.5;i,j=np.floor(px).astype(int),np.floor(py).astype(int);a,b=i.min()//256,j.min()//256;c,e=(i.max()+1)//256,(j.max()+1)//256;M=np.zeros(((e-b+1)*256,(c-a+1)*256))
    def g(q):
        u,v=q;r=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{u}/{v}.png',timeout=30).read();t=np.asarray(Image.open(io.BytesIO(r)).convert('RGB')).astype(float);M[(v-b)*256:(v-b+1)*256,(u-a)*256:(u-a+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    with ThreadPoolExecutor(8) as ex:list(ex.map(g,[(u,v) for u in range(a,c+1) for v in range(b,e+1)]))
    i-=a*256;j-=b*256;fx,fy=px-np.floor(px),py-np.floor(py);return (M[j,i]*(1-fx)+M[j,i+1]*fx)*(1-fy)+(M[j+1,i]*(1-fx)+M[j+1,i+1]*fx)*fy
def suave(A,s):
    r=int(s*3);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
    for ax in(0,1):A=np.apply_along_axis(lambda q:np.convolve(np.pad(q,r,'edge'),k,'valid'),ax,A)
    return A
paso=16;H=2400;n=2*H//paso+1;A=grilla(13,-H,-H,n,paso)
# el dato trae techos y arboles: para una ciudad pareja se queda con lo bajo y se suaviza
from PIL import ImageFilter
lo=A.copy()
for ax in(0,1):lo=np.min([np.roll(lo,k,ax) for k in(-2,-1,0,1,2)],0)
A=suave(lo,7.);nl=201;pl=200;Lj=grilla(10,-nl//2*pl,-nl//2*pl,nl,pl);b=float(np.floor(min(A.min(),Lj.min())));sp=lambda M:np.clip(((M-b)*10).round(),-32000,32000);print('alto',A.min(),A.max(),'sierras',Lj.max())
bil=lambda x,z:(lambda u,v:(lambda i,j,f,g:(A[j,i]*(1-f)+A[j,i+1]*f)*(1-g)+(A[j+1,i]*(1-f)+A[j+1,i+1]*f)*g)(u.astype(int),v.astype(int),u-u.astype(int),v-v.astype(int)))((x+H)/paso,(z+H)/paso)
# ---- empaque
W=[];q10=lambda g:[round(v*10) for p in g for v in p[:2]];NM=[];ni={}
def nn(s):
    if not s:return 0
    if s not in ni:NM.append(s);ni[s]=len(NM)
    return ni[s]
for c in C:p=list(c['g'].coords);W+=[len(p),round(c['hw']*10),c['t']+(4 if c['c']=='trunk' else 8 if c['c'] in('secondary','tertiary') else 0),nn(c['n'])]+q10(p)
nE=0;esp=[];cen=np.array([-60,-20])
for g,nm,cl in E:
    p=list(shapely.geometry.polygon.orient(g,1).exterior.coords)[:-1]
    if len(p)>60:p=list(shapely.geometry.polygon.orient(g.simplify(1.2),1).exterior.coords)[:-1]
    k=0
    if nm or cl in('school','hospital','stadium','train_station','supermarket'):esp.append(dict(i=nE,n=nm,c=cl,a=round(g.area)))
    W+=[len(p)]+q10(p);nE+=1
Pq=[];tip={'park':1,'recreation':1,'agriculture':2,'cemetery':1,'managed':1,'campground':1,'education':3}
for r in L('land_use'):
    if r['subtype'] in tip:
        for g in polis(tr(r['g']).intersection(B)):
            if g.area>60:Pq.append((tip[r['subtype']],nn(nom(r) if nom(r) and any(w in nom(r) for w in('Plaz','Parque','Pinar','Paseo','Club','Deportiva')) else ''),list(g.simplify(.6).exterior.coords)[:-1]))
for r in L('water'):
    if r['g']['type']!='LineString' and r['class'] in('river','water'):
        for g in polis(tr(r['g']).intersection(B)):Pq.append((9 if r['class']=='river' else 8,0,list(g.simplify(1.).exterior.coords)[:-1]))
for t,k,p in Pq:W+=[len(p),t,k]+q10(p)
for v in V:p=list(v.coords);W+=[len(p)]+q10(p)
pt=[]
for r in L('infrastructure'):
    if r['class'] in('traffic_signals','bus_stop','water_tower','fountain','communication_tower'):
        g=tr(r['g']).centroid
        if B.contains(g):pt.append([['traffic_signals','bus_stop','water_tower','fountain','communication_tower'].index(r['class']),round(g.x,1),round(g.y,1)])
pu=[]
for r in L('segment'):
    for x in r.get('road_flags') or []:
        if 'is_bridge' in (x.get('values') or []):
            g=tr(r['g']);a,b_=(x.get('between') or [0,1]);g=shapely.ops.substring(g,a,b_,normalized=True).intersection(B)
            for q in [w for w in lins(g) if len(w.coords)>1]:pu.append([round(HW.get(r['class'],3.5),1),nom(r) or '']+[round(v,1) for p in (q.coords[0],q.coords[-1]) for v in p[:2]])
lug=[]
for r in L('land_use')+L('building'):
    if nom(r):
        g=tr(r['g']).centroid
        if B.contains(g) and r.get('class') not in('industrial','works','retail'):lug.append([nom(r),round(g.x),round(g.y)])
OK=('Bomberos','Terminal','Museo','Cooperativa','Torre Cespedes','Estaci','Tribunales','Registro','I.P.E.M')  # nada de comercios
for e in esp:e['n']=e['n'] if e['n'] and any(w in e['n'] for w in OK) else None
esp=[e for e in esp if e['n'] or e['c']];lug=[]
J=dict(n=n,paso=paso,x0=-H,z0=-H,base=b,nl=nl,pl=pl,xl=-nl//2*pl,zl=-nl//2*pl,cam=[[round(float(x),2),round(float(z),2),round(float(h-b),2)] for x,z,h in zip(X,Z,bil(X,Z))],ciudad=dict(m=M_,nc=len(C),ne=nE,np=len(Pq),nv=len(V),nom=NM,esp=esp,pt=pt,pu=pu,lug=lug))
j=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4);by=np.concatenate([sp(A).ravel(),sp(Lj).ravel(),np.array(W)]).astype('<i2').tobytes();open('src/data/tramos/jesusmaria.tr','wb').write(struct.pack('<I',len(j))+j+by)
print('KB',(len(j)+len(by))>>10,'puentes',pu,'especiales',[(e['n'],e['c'],e['a']) for e in esp],'max',max(map(abs,W)))
