"""Arma los recorridos nuevos siguiendo los caminos de Overture Maps -> rutas.json (id -> lista de lon,lat)
uso: python3 tools/rutas.py zon.json rutas.json"""
import sys,json,math,heapq,collections,numpy as np
from pyproj import Transformer
from scipy.interpolate import splprep,splev
O=json.load(open(sys.argv[1]));d=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111000
def ruta(z,W,pen={}):
    G=collections.defaultdict(list);k=lambda p:(round(p[0],6),round(p[1],6))
    for r in O[z]:
        if r['s']!='road':continue
        f=pen.get(r['c'],1)
        for a,b in zip(r['p'],r['p'][1:]):a,b=k(a),k(b);w=d(a,b);G[a].append((b,w*f));G[b].append((a,w*f))
    N=list(G);o=[]
    ini=[min(N,key=lambda n:d(n,w)) for w in W]
    for s,t in zip(ini,ini[1:]):
        D={s:0};P={};q=[(0,s)]
        while q:
            c,n=heapq.heappop(q)
            if n==t:break
            if c>D[n]:continue
            for m,w in G[n]:
                if c+w<D.get(m,1e18):D[m]=c+w;P[m]=n;heapq.heappush(q,(c+w,m))
        assert t in D,(z,s,t);l=[t]
        while l[-1]!=s:l.append(P[l[-1]])
        o+=l[::-1][1 if o else 0:]
    return o
R={}
R['clavero']=ruta('clavero',[(-64.956,-31.6415),(-64.914,-31.611)])
R['capilla']=ruta('capilla',[(-64.628,-30.790),(-64.602,-30.832)])
R['cumbre']=ruta('cumbre',[(-64.432,-30.957),(-64.360,-30.937)])
R['portugal']=ruta('fafe',[(-8.0846,41.4895),(-8.0775,41.4973),(-8.0868537,41.5031915),(-8.0905519,41.5072051),(-8.0945,41.5083)],{'secondary':3,'residential':1.1})
R['zelanda']=ruta('whaanga',[(174.7685,-37.842),(174.7655,-37.891)])
R['gales']=ruta('gales',[(-3.7215,52.470),(-3.694,52.4745),(-3.676,52.462)],{'path':9,'footway':9})
R['suecia']=ruta('suecia',[(12.776,60.206),(12.765,60.172),(12.79,60.165)])
# parque tematico: calcado de la mediana de 96 pasadas del Sentinel-2 (Copernicus); metros dentro de la ventana
C=[(553,185),(556,215),(561,250),(568,285),(575,318),(583,350),(583,385),(578,420),(570,455),(569,490),(582,522),(612,541),(650,546),(684,552),(698,580),(702,615),(705,650),(701,695),(703,738),(726,762),(750,786),(768,825),(778,862),(797,888),(819,874),(832,840),(842,800),(844,750),(842,718),(828,696),(808,668),(799,635),(788,605),(775,575),(763,550),(759,527),(770,507),(783,485),(772,461),(746,448),(722,430),(701,409),(683,386),(674,350),(672,312),(655,289),(626,274),(604,263),(589,273),(592,298),(601,325),(606,360),(606,400),(603,440),(597,475),(601,502),(622,511),(655,511),(690,519),(714,541),(727,572),(733,610),(737,650),(732,688),(727,722),(742,746),(764,768),(783,798),(796,828),(809,829),(808,800),(794,772),(781,740),(773,700),(770,655),(766,617),(756,585),(743,555),(736,526),(724,500),(716,470),(702,447),(680,427),(660,402),(651,366),(646,332),(640,300)]
C=np.array(C,float);t,_=splprep(C.T,s=len(C)*3.0,k=3);u=np.linspace(0,1,700);x,y=splev(u,t)[:2] if len(splev(u,t))==2 else splev(u,t);lo,la=Transformer.from_crs(32720,4326,always_xy=True).transform(361720-700+np.array(x),6524330+700-np.array(y));R['tematico']=[[a,b] for a,b in zip(lo,la)]
for k,p in R.items():
    s=np.r_[0,np.cumsum([d(a,b) for a,b in zip(p,p[1:])])];q=np.array(p);v=np.arange(0,s[-1],20);X=np.interp(v,s,q[:,0])*math.cos(math.radians(p[0][1]))*111320;Y=np.interp(v,s,q[:,1])*111000;h=np.unwrap(np.arctan2(np.diff(Y),np.diff(X)));D=np.hypot(X[:,None]-X,Y[:,None]-Y);i=np.arange(len(X));D[np.abs(i[:,None]-i)<5]=1e9;print(k,'largo',round(s[-1]),'giro/km',round(np.abs(np.diff(h)).sum()*57.3/s[-1]*1000),'brazos',round(D.min()),p[0],p[-1])
json.dump(R,open(sys.argv[2],'w'))
