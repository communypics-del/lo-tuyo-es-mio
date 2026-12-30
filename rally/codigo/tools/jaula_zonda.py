"""Mete para adentro los canos de la jaula del Zonda que asoman por la chapa. uso: python3 tools/jaula_zonda.py entrada.glb salida.glb"""
import sys,json,struct,numpy as np
from scipy.spatial import cKDTree
d=bytearray(open(sys.argv[1],'rb').read());jl=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+jl]);B=20+jl+8
def acc(i,w=None):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];o=B+v.get('byteOffset',0)+a.get('byteOffset',0);assert not v.get('byteStride') or v['byteStride']==n*int(t[2])
    if w is not None:w=w.astype(t).tobytes();d[o:o+len(w)]=w;return
    return np.frombuffer(bytes(d[o:o+a['count']*n*int(t[2])]),t).reshape(-1,n).copy()
M=[m['name'].split('.')[0] for m in J['materials']];me=J['meshes'][[n for n in J['nodes'] if n['name']=='auto'][0]['mesh']]
print({M[p['material']]:J['accessors'][p['attributes']['POSITION']]['count'] for p in me['primitives']})
T=[]
for p in me['primitives']:
    if M[p['material']] in('pintura','vidrio','negro','piel','azul','rojop','plastico'):
        P=acc(p['attributes']['POSITION']);I=acc(p['indices']).reshape(-1,3);T.append(P[I])
T=np.concatenate(T).astype(float) # y arriba, x costado, z largo
def ejes(p,k): # choque de la recta por p a lo largo del eje k: posiciones en ese eje
    a,b=[i for i in(0,1,2) if i!=k];A,Bb,C=T[:,0],T[:,1],T[:,2];d0=(Bb[:,a]-A[:,a])*(C[:,b]-A[:,b])-(C[:,a]-A[:,a])*(Bb[:,b]-A[:,b]);d0=np.where(abs(d0)<1e-12,1e-12,d0)
    u=((p[a]-A[:,a])*(C[:,b]-A[:,b])-(C[:,a]-A[:,a])*(p[b]-A[:,b]))/d0;v=((Bb[:,a]-A[:,a])*(p[b]-A[:,b])-(p[a]-A[:,a])*(Bb[:,b]-A[:,b]))/d0;q=(u>=0)&(v>=0)&(u+v<=1);return (A[:,k]+u*(Bb[:,k]-A[:,k])+v*(C[:,k]-A[:,k]))[q]
for p in me['primitives']:
    if M[p['material']]!='jaula':continue
    V=acc(p['attributes']['POSITION']).astype(float);N=np.zeros_like(V);HO=.022
    for i,v in enumerate(V):
        if v[1]<.35:continue
        t=ejes(v,1);dy=max(0,v[1]-(t.max()-HO)) if len(t) and v[1]>t.max()-HO else (0 if len(t) else 9)
        s=1 if v[0]>0 else -1;h=ejes(v,0)*s;dx=max(0,v[0]*s-(h.max()-HO)) if len(h) else 9
        if dy==0 and dx==0:continue
        if 0<dy<=.35 and (dy<=dx or dx==0):N[i,1]=-dy
        elif 0<dx<=.35:N[i,0]=-s*dx
    print('asoman',int((abs(N).max(1)>0).sum()),'de',len(V),'max',abs(N).max())
    K=cKDTree(V);L=K.query_ball_point(V,.055);D=np.array([[N[l][abs(N[l][:,k]).argmax(),k] for k in range(3)] for l in L])
    L2=K.query_ball_point(V,.10)
    for _ in range(3):D2=np.array([D[l].mean(0) for l in L2]);D=np.where(abs(D2)>abs(D),D2,D)
    acc(p['attributes']['POSITION'],V+D);a=J['accessors'][p['attributes']['POSITION']];a['min']=(V+D).min(0).tolist();a['max']=(V+D).max(0).tolist()
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);o=d[20+jl:];out=struct.pack('<III',0x46546C67,2,20+len(j)+len(o))+struct.pack('<II',len(j),0x4E4F534A)+j+bytes(o);open(sys.argv[2],'wb').write(out)
