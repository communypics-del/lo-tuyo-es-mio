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
        if q in('piel','vidrio'):vs+=P.tolist();fs+=(T+k).tolist();k+=len(P)
    A=BVHTree.FromPolygons(vs,fs);fy=pch(w['y']);yl=[a for a,_ in w['y']];g=np.linspace(min(yl)+.02,max(yl)-.02,90);ts=[]
    for y in g:
        z=[h[0].z for x in(-.12,-.04,.04,.12) for h in[A.ray_cast(V((x,y,1.62)),V((0,0,-1)))] if h[0]];ts.append(np.median(z) if z else np.nan)
    ts=np.array(ts);ok=~np.isnan(ts);ts=np.interp(g,g[ok],ts[ok]);z0,z1=w.get('z0',(.30,.30));hs,hd,td=pch(w['hs']),pch(w['hd']),pch(w['td']);fx=pch(w.get('fx',[(-9,1),(9,1)]));tx=w.get('tx',1)
    for q in L:
        P=q[1];y=P[:,1];Yd=fy(y);t=np.interp(y,g,ts);a=np.minimum(hs(y),t-.005);b=np.minimum(hd(Yd),td(Yd)-.005);z=P[:,2];e=.05
        zb=z1+(z-z0)*(b-z1)/(a-z0);zu=b+(z-a)*(td(Yd)-b+e)/(t-a+e);Zd=np.where(z<z0,z*z1/z0,np.where(z<a,zb,zu));c=np.clip((z-a)/np.maximum(.25,t-a),0,1)*np.clip((np.maximum(t-a,0)-.05)/.2,0,1)
        q[1]=np.stack([P[:,0]*fx(Yd)*(1+(tx-1)*c),Yd,Zd],1)
    return L,tuple(float(fy(e)) for e in ej)
def agrega(L,mas):
    """piezas sueltas: ('caja',tipo,x0,x1,y0,y1,z0,z1) ('disco',tipo,x,y,z,r,largo) ('para',tipo,medio ancho,y,z,alto,largo,vuelta) y con signo: + trompa, - cola"""
    for m in mas:
        k=m[1];a=m[2:]
        if m[0]=='caja':
            for s in((1,-1) if a[0]>0 or a[1]<0 else (1,)):
                x0,x1,y0,y1,z0,z1=a;x0,x1=sorted((x0*s,x1*s));P=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]);T=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]);L.append([k,P,T])
        elif m[0]=='disco':
            x,y,z,r,l=a;n=26;c=1 if y>0 else -1
            for s in((1,-1) if x else (1,)):
                w=[2*math.pi*i/n for i in range(n)];R_=[(1,-l),(1,0),(.93,.006),(.6,.022),(0,.03)];P=[];T=[]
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
    if 'eje' in o:ej,R=o['eje'],o['R']
    for q in L:q[1]=q[1]-[0,0,fl]
    if 'luz' in o: # el vidrio de los faros no es ventana
        yf,yt,zt=o['luz'];N=[]
        for q in L:
            if q[0] not in('vidrio','faro'):continue
            c=q[1][q[2]].mean(1);a=(c[:,1]>yf)&(c[:,2]<zt);b=(c[:,1]<yt)&(c[:,2]<zt+.12*(q[0]=='faro'));N+=[[k,q[1],q[2][m]] for k,m in(('faro',a),('rojo',b)) if m.any()];q[2]=q[2][~(a|b)]
        L=[q for q in L+N if len(q[2])]
    n0=sum(len(q[2]) for q in L)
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
cuerpo('polo',f='polo',k=[('wheel','rueda'),('interior|antenna|chassis.8|chassis.17|chassis.6$|chassis.12|chassis.16|chassis.15|chassis.13|chassis.4$|chassis.2',None),('glass|light','vidrio'),('primary','piel')],luz=(1.4,-1.5,1.0),fuera=[BAJO,('#plastico',-.09,.09,-3,3,.55,.98),('#plastico',-.6,.6,-3,-1.6,.6,.95),('#plastico|#piel',-.3,.3,-1.6,-.8,1.40,2)])
cuerpo('gol',f='gol',k=[('_glass_0','vidrio'),('^interior|^painel|carroceria.004|carroceria.008|_ok.004_interior.11|carroceria.0(19|17)|limpadores|boot_ok.007|bump_front_ok.009|carroceria.006',None),('glass|light','vidrio'),('lanterna','rojo'),('glass','vidrio'),('primary','piel')],eje=(1.16,-1.31),R=.30,luz=(1.5,-1.55,.9))
cuerpo('voyage',f='voyage',k=[('pneu|\\|material$','rueda'),('carpete|radio|Materiais|marca|metal',None),('farol','faro'),('lanterna','rojo'),('acetato','vidrio'),('\\|body','piel')])
cuerpo('chev',f='chev',k=[('Pneu|Rodas','rueda'),('Painel|Bancos|Internas|Carpet|Ponteiro|Logo',None),('Vidros','vidrio'),('Lataria','piel')])
cuerpo('p307',f='p307',k=[('Pneu|Roda','rueda'),('Freio|Interno',None),('Vidros','vidrio'),('Laranja','naranja'),('Pintura','piel'),('Refletor','faro'),('Cromado','cromo')],luz=(1.2,-1.5,1.0))
P205F=[(.37,.535),(.625,.535),(.625,.685),(.435,.690)]
cuerpo('p205',f='p205',k=[('uv_2','rueda'),('moquette|set_plast',None),('vitres','vidrio'),('uv_1','piel')],eje=(1.22,-1.265),R=.292,pinta=[('f',P205F,'faro',{'m':.05}),('f',[(.625,.535),(.80,.535),(.80,.685),(.625,.685)],'naranja',{'m':.0,'lim':{1:(1.58,3)}}),
 ('f',suave([(-.40,.55),(.40,.55),(.43,.665),(-.43,.665)],.08),'plastico',{'par':0,'m':.0}),('t',[(.55,.62),(.80,.62),(.80,.70),(.55,.70)],'rojo',{'m':.0,'lim':{1:(-3,-1.66)}}),('t',[(.55,.555),(.80,.555),(.80,.62),(.55,.62)],'naranja',{'m':.0,'lim':{1:(-3,-1.66)}}),('t',[(-.54,.56),(.54,.56),(.54,.69),(-.54,.69)],'plastico',{'par':0,'m':.0})])
cuerpo('yaris',f='yaris',k=[('Whbody','rueda'),('Numberplate|addita',None),('Glass','vidrio'),('Intbody|Bonnet','piel')],luz=(1.2,-1.4,1.035),fuera=[('Puncheff',-.8,.8,-3,-1.5,0,1.2)])
H05=[('r',suave([(-.40,.925),(-.40,1.305),(.16,1.285),(.52,1.02),(.66,.905)],.10),'vidrio',{'par':1}),('r',suave([(-1.32,.945),(-1.02,1.29),(-.47,1.305),(-.47,.93)],.14),'vidrio'),
 ('a',suave([(-.55,.275),(.55,.275),(.68,.93),(.40,.965),(0,.975),(-.40,.965),(-.68,.93)],.08),'vidrio',{'par':0,'lim':{2:(.87,2)}}),('a',suave([(-.50,-1.16),(.50,-1.16),(.52,-1.62),(.44,-1.72),(-.44,-1.72),(-.52,-1.62)],.2),'vidrio',{'par':0,'lim':{2:(1.0,1.36)},'m':.05})]
cuerpo('h05',f='h05',k=[('Tire|Alloy','rueda'),('.','piel')],pinta=H05+[('f',suave([(.36,.575),(.74,.575),(.80,.60),(.80,.66),(.38,.665)],.12),'faro',{'m':0,'lim':{1:(1.55,3)}}),('f',suave([(-.30,.525),(.30,.525),(.33,.565),(-.33,.565)],.2),'plastico',{'par':0,'m':0}),('f',suave([(-.55,.225),(.55,.225),(.55,.315),(-.55,.315)],.2),'plastico',{'par':0,'m':0}),('f',suave([(-.26,.425),(.26,.425),(.26,.465),(-.26,.465)],.2),'plastico',{'par':0,'m':0}),
 ('f',suave([(.50,.37),(.76,.37),(.76,.455),(.50,.455)],.2),'faro',{'m':0}),('t',suave([(.50,.66),(.86,.66),(.84,.86),(.52,.86)],.12),'rojo',{'m':0,'lim':{1:(-3,-1.72)}}),('a',suave([(.29,1.42),(.44,1.42),(.44,1.72),(.29,1.72)],.45),'plastico',{'m':0})])
# ---------- los que salen de otra carroceria llevada a sus medidas
def lado(*v):return v
LOG=dict(f='logan',k=[('glass','vidrio'),('Salon',None),('.','piel')],eje=(1.32,-1.29),R=.30,luz=(1.6,-9,1.02),fuera=[('*',-.4,.4,-1,1.2,1.545,2),('*',-1,1,-2.13,-2.0,.40,.62)])
LHS=[(-2.1,1.02),(-1.65,1.05),(-1.0,1.04),(-.6,1.0),(.6,.95),(1.1,.95),(1.5,.88),(2.0,.72)]
FAR=lambda z:{'m':0,'lim':{1:z}}
FL=('piel','plastico','faro','rojo')
def cu(id,base,**k):b=dict(base);b.update(k);cuerpo(id,**b)
cu('r12',LOG,a=dict(y=[(-2.12,-2.17),(-1.65,-1.36),(-1.29,-1.05),(-1.0,-.76),(.35,.24),(1.12,.86),(1.32,1.39-.33),(1.62,1.39),(2.12,2.17)],hs=LHS,hd=[(-2.17,.79),(-1.4,.875),(-.7,.88),(.8,.87),(1.3,.83),(2.1,.73)],td=[(-2.17,.80),(-1.36,.985),(-.76,1.385),(-.3,1.425),(.24,1.385),(.86,.93),(1.4,.88),(2.0,.79),(2.17,.72)],fx=[(-2.17,.94),(0,.935),(2.17,.94)]))
if __name__=='__main__':
    for i in sys.argv[1:]:arma(i)
