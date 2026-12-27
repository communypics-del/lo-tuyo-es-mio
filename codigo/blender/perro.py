"""El perro: una sola malla continua, con huesos. Escribe src/data/perro.bin"""
import bpy,numpy as np,json,zlib,os
bpy.ops.wm.read_factory_settings(use_empty=True)
BN=['body','neck','head','jaw','earL','earR','fl','fl2','fr','fr2','bl','bl2','br','br2','tail'];JP={'body':(0,.46,0),'neck':(0,.50,.29),'head':(0,.69,.375),'jaw':(0,.655,.445),'earL':(.05,.74,.355),'earR':(-.05,.74,.355),'tail':(0,.51,-.29)}
for k,x,z in(('fl',.062,.2),('fr',-.062,.2),('bl',.062,-.21),('br',-.062,-.21)):JP[k]=(x,.43,z);JP[k+'2']=(x,.24,z)
JP={k:np.array(v,float) for k,v in JP.items()};PR=[]# (hueso, a, b, ra, rb, aplastar)
def cap(b,a,c,ra,rc,sq=(1,1,1)):PR.append((b,np.array(a,float),np.array(c,float),ra,rc,sq))
cap('body',(0,.475,.20),(0,.47,.02),.112,.095,(.88,1,1));cap('body',(0,.47,.02),(0,.490,-.22),.085,.092,(.88,1,1));cap('body',(0,.43,.27),(0,.44,.20),.075,.095,(.85,1,1))
cap('neck',(0,.52,.26),(0,.665,.355),.083,.060,(.86,1,1));cap('head',(0,.700,.375),(0,.695,.425),.074,.062,(1,.94,1));cap('head',(0,.680,.45),(0,.674,.535),.038,.027,(1,.88,1));cap('jaw',(0,.655,.450),(0,.652,.520),.022,.016)
for s,k in((1,'l'),(-1,'r')):
    e='ear'+k.upper();cap(e,(s*.050,.745,.352),(s*.056,.800,.350),.027,.014,(.95,1,.45));cap(e,(s*.056,.800,.350),(s*.058,.832,.352),.014,.004,(1,1,.5));cap('head',(s*.030,.705,.41),(s*.032,.70,.42),.040,.038)
    x=s*.062;cap('f'+k,(x*.92,.47,.20),(x,.33,.195),.055,.030,(.8,1,1));cap('f'+k,(x,.33,.195),(x,.24,.2),.030,.024);cap('f'+k+'2',(x,.24,.2),(x,.055,.203),.023,.018);cap('f'+k+'2',(x,.030,.208),(x,.026,.238),.024,.021,(1,.85,1))
    cap('b'+k,(x*.90,.47,-.20),(x*1.02,.33,-.185),.075,.042,(.72,1,1));cap('b'+k,(x*1.02,.33,-.185),(x,.24,-.21),.040,.027);cap('b'+k+'2',(x,.24,-.21),(x,.14,-.225),.026,.019);cap('b'+k+'2',(x,.14,-.225),(x,.05,-.205),.019,.018);cap('b'+k+'2',(x,.030,-.200),(x,.026,-.172),.024,.021,(1,.85,1))
cap('tail',(0,.50,-.28),(0,.60,-.305),.028,.026);cap('tail',(0,.60,-.305),(0,.72,-.325),.027,.021);cap('tail',(0,.72,-.325),(0,.80,-.312),.021,.006)
def dist(P,p):
    b,a,c,ra,rc,sq=p;q=np.array(sq);A,C,X=a/q,c/q,P/q;d=C-A;t=np.clip(((X-A)@d)/(d@d),0,1);return (np.linalg.norm(X-A-t[:,None]*d,axis=1)-(ra+(rc-ra)*t))*min(sq)
V=[];F=[]
for p in PR:
    b,a,c,ra,rc,sq=p;n=14;d=c-a;L=np.linalg.norm(d);w=d/L;u=np.cross(w,[1,0,0] if abs(w[0])<.9 else [0,1,0]);u/=np.linalg.norm(u);v=np.cross(w,u);o=len(V);R=[]
    for i in range(1,6):t=-np.pi/2+np.pi/2*i/5;R.append((a+w*ra*np.sin(t),ra*np.cos(t)))
    for i in range(0,5):t=np.pi/2*i/5;R.append((c+w*rc*np.sin(t),rc*np.cos(t)))
    cc=(a+c)/2
    for q,r in R:
        for j in range(n):e=j/n*6.2832;x=q+(u*np.cos(e)+v*np.sin(e))*r;ax=a+w*np.clip((x-a)@w,0,L);V.append(ax+(x-ax)*np.array(sq))
    V+=[a-w*ra*.98,c+w*rc*.98];m=len(V)
    for i in range(len(R)-1):
        for j in range(n):A,B=o+i*n+j,o+i*n+(j+1)%n;F.append((A,B,B+n,A+n))
    for j in range(n):F+=[(m-2,o+(j+1)%n,o+j),(m-1,o+(len(R)-1)*n+j,o+(len(R)-1)*n+(j+1)%n)]
me=bpy.data.meshes.new('perro');me.from_pydata([list(map(float,v)) for v in V],[],F);o=bpy.data.objects.new('Perro',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.0055;s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=9;d=o.modifiers.new('d','DECIMATE');d.ratio=.22;s=o.modifiers.new('s2','SMOOTH');s.factor=.4;s.iterations=2;t=o.modifiers.new('t','TRIANGULATE')
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev);P=np.array([v.co[:] for v in m.vertices]);T=np.array([p.vertices[:] for p in m.polygons]);vol=(P[T[:,0]]*np.cross(P[T[:,1]],P[T[:,2]])).sum()
if vol<0:T=T[:,::-1]
W=np.zeros((len(P),len(BN)));D=np.full((len(P),len(BN)),9.)
for p in PR:i=BN.index(p[0]);D[:,i]=np.minimum(D[:,i],dist(P,p))
W=np.exp(-(D-D.min(1,keepdims=True))/.011)
for i,b in enumerate(BN):# cada lado con su lado
    if b in('fl','fl2','bl','bl2','earL'):W[P[:,0]<-.004,i]=0
    if b in('fr','fr2','br','br2','earR'):W[P[:,0]>.004,i]=0
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));W/=W.sum(1,keepdims=True)
h=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float);x,y,zz=P.T;n=np.sin(zz*17+1)+np.sin(zz*31+y*14)*.5+np.sin(x*40+zz*9)*.35;w=lambda b:W[:,BN.index(b)]
C=np.tile(h('#d09a58'),(len(P),1));mix=lambda c,k:C.__setitem__(slice(None),C*(1-k[:,None])+h(c)*k[:,None]);head=w('head')+w('jaw');leg2=sum(w(b) for b in('fl2','fr2','bl2','br2'))
mix('#7a4b2a',sm(.505,.525,y+n*.012)*(1-head)*(1-w('neck')*.4));mix('#f3e4c6',sm(.415,.395,y+n*.004)*w('body'));mix('#f3e4c6',sm(.335,.355,zz)*sm(.60,.57,y)*w('neck'));mix('#f3e4c6',sm(.13,.115,y+n*.006)*leg2);mix('#f3e4c6',np.maximum(w('jaw'),w('head')*sm(.690,.680,y-(zz-.45)*.14)*sm(.40,.42,zz)));mix('#f3e4c6',w('head')*sm(.011,.007,abs(x))*sm(.44,.45,zz+.0*y)*0);mix('#4a2f1f',np.clip((w('earL')+w('earR'))*1.3-.2,0,1));mix('#f3e4c6',w('tail')*sm(.755,.765,y))
# piezas sueltas
def bola(c,r,b,col,sq=(1,1,1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);q=bpy.context.object;v=np.array([i.co[:] for i in q.data.vertices]);t=np.array([p.vertices[:] for p in q.data.polygons]);return np.array(c)+v*r*np.array(sq),t,b,h(col)
X=[bola((0,.690,.560),.0155,'head','#241a1c',(1.1,.85,.8)),bola((0,.664,.492),.011,'jaw','#e8808c',(1.15,.35,3.2))]
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([tuple(v) for v in P],T.tolist())
for s in(1,-1):
    d=np.array([s*.62,.16,.77]);d/=np.linalg.norm(d);q=np.array(bv.ray_cast(tuple(np.array([0,.700,.415])+d*.3),tuple(-d))[0]);X+=[bola(q-d*.004,.0135,'head','#20130f',(1,1.15,1)),bola(q+d*.0085+np.array([s*-.002,.005,0]),.0038,'head','#ffffff')]
def anillo(c,R,r,tilt,b,col):
    v=[];t=[];n,k=26,8
    for i in range(n):
        a=i/n*6.2832
        for j in range(k):e=j/k*6.2832;q=np.array([np.cos(a)*(R[0]+r*np.cos(e)),r*1.9*np.sin(e),np.sin(a)*(R[1]+r*np.cos(e))]);v.append([q[0]+c[0],q[1]*np.cos(tilt)-q[2]*np.sin(tilt)+c[1],q[1]*np.sin(tilt)+q[2]*np.cos(tilt)+c[2]])
    for i in range(n):
        for j in range(k):A,B=i*k+j,((i+1)%n)*k+j;c2=(j+1)%k-j;t+=[(A,A+c2,B+c2),(A,B+c2,B)]
    return np.array(v),np.array(t),b,h(col)
col=[anillo((0,.600,.314),(.0605,.070),.0065,-.55+1.1,'neck','#c23f2e'),bola((0,.565,.384),.0135,'neck','#e0b450',(1,1,.35))]
out=[];hd={'arr':{},'bones':BN,'jp':[JP[b].tolist() for b in BN]};off=0
def put(k,a):
    global off;b=a.tobytes();b+=b'\0'*(-len(b)%4);hd['arr'][k]=[off,int(a.size),a.dtype.name];out.append(b);off+=len(b)
def saca(pre,L):
    PP=[];TT=[];SI=[];SW=[];CC=[];n=0
    for v,t,wt,c in L:
        wt=np.eye(len(BN))[[BN.index(wt)]*len(v)] if isinstance(wt,str) else wt;i=np.argsort(-wt,1)[:,:4];s=np.take_along_axis(wt,i,1);s/=s.sum(1,keepdims=True);s8=np.round(s*255).astype(int);s8[:,0]+=255-s8.sum(1)
        g=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);vol=((v[t[:,0]]-v.mean(0))*g).sum()
        if vol<0:t=t[:,::-1]
        PP.append(v);TT.append(t+n);SI.append(i);SW.append(s8);CC.append(np.broadcast_to(c,(len(v),3)));n+=len(v)
    put(pre+'p',np.round(np.vstack(PP)*30000).astype(np.int16));put(pre+'t',np.vstack(TT).astype(np.uint16));put(pre+'si',np.vstack(SI).astype(np.uint8));put(pre+'sw',np.vstack(SW).astype(np.uint8));put(pre+'c',np.vstack(CC).astype(np.uint8));print(pre,n,sum(map(len,TT)))
saca('a',[(P,T,W,C)]+X[:1]+X[2:]);saca('l',X[1:2]);saca('c',col)
j=json.dumps(hd).encode();j+=b' '*(-len(j)%4);open('../src/data/perro.bin','wb').write(zlib.compress(np.uint32(len(j)).tobytes()+j+b''.join(out),9));print('KB',os.path.getsize('../src/data/perro.bin')//1024)
