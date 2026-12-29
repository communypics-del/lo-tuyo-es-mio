"""Lee las personas de MakeHuman (todo CC0): cuerpo, medidas, ropa ajustada, esqueleto y pesos. Ejes de salida: x derecha, y arriba, z adelante, en metros."""
import numpy as np,json,os,re
G='./gh/';B=G+'makehuman/makehuman/data/';A=G+'mhc/data/'
def obj(p):
    V=[];T=[];F=[];FT=[];GR=[];g=''
    for l in open(p,errors='ignore'):
        a=l.split()
        if not a:continue
        if a[0]=='v':V.append([float(x) for x in a[1:4]])
        elif a[0]=='vt':T.append([float(x) for x in a[1:3]])
        elif a[0]=='g':g=a[1] if len(a)>1 else ''
        elif a[0]=='f':
            q=[x.split('/') for x in a[1:]];F.append([int(x[0])-1 for x in q]);FT.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]);GR.append(g)
    return np.array(V),np.array(T) if T else np.zeros((1,2)),F,FT,GR
_b=obj(B+'3dobjs/base.obj')
def tgt(n):
    I=[];D=[]
    for l in open(B+'targets/macrodetails/'+n+'.target'):
        a=l.split()
        if len(a)==4 and l[0]!='#':I.append(int(a[0]));D.append([float(x) for x in a[1:]])
    return np.array(I,int),np.array(D).reshape(-1,3)
def cuerpo(mezcla):
    V=_b[0].copy()
    for n,w in mezcla.items():
        i,d=tgt(n);V[i]+=d*w
    return V
def ropa(p,V):
    """p: archivo mhclo -> vertices ajustados, uv, caras, borra(verts del cuerpo tapados), refs y pesos"""
    esc=[1,1,1];R=[];W=[];O=[];ob=None;bo=[];m=None;mt=None
    for l in open(p,errors='ignore'):
        a=l.split()
        if not a or a[0][0]=='#':continue
        if a[0] in('x_scale','y_scale','z_scale'):k='xyz'.index(a[0][0]);esc[k]=abs(V[int(a[1])][k]-V[int(a[2])][k])/float(a[3])
        elif a[0]=='obj_file':ob=a[1]
        elif a[0]=='material':mt=a[1]
        elif a[0] in('verts','#verts'):m='v'
        elif a[0]=='delete_verts':m='d'
        elif m=='v':
            try:
                if len(a)>=9:R.append([int(x) for x in a[:3]]);W.append([float(x) for x in a[3:6]]);O.append([float(x) for x in a[6:9]])
                elif len(a)==1:i=int(a[0]);R.append([i,i,i]);W.append([1,0,0]);O.append([0,0,0])
                elif R:m=None
            except ValueError:m=None if R else 'v'
        elif m=='d':
            t=[x for x in a]
            i=0
            while i<len(t):
                if t[i]=='-':i+=1;continue
                if i+2<len(t) and t[i+1]=='-':bo+=range(int(t[i]),int(t[i+2])+1);i+=3
                else:bo.append(int(t[i]));i+=1
    R=np.array(R);W=np.array(W);O=np.array(O)*esc;C=(V[R]*W[...,None]).sum(1)+O;_,T,F,FT,_g=obj(os.path.join(os.path.dirname(p),ob));return dict(V=C,T=T,F=F,FT=FT,bo=np.array(bo,int),R=R,W=W,mat=os.path.join(os.path.dirname(p),mt) if mt else None)
SK=json.load(open(B+'rigs/default.mhskel'));PW=json.load(open(B+'rigs/default_weights.mhw'))['weights']
def hueso(V,b,ex='head'):
    j=SK['joints'][SK['bones'][b][ex]];return V[j].mean(0)
def tri(F,FT):
    a=[];b=[]
    for f,t in zip(F,FT):
        for k in range(1,len(f)-1):a.append([f[0],f[k],f[k+1]]);b.append([t[0],t[k],t[k+1]])
    return np.array(a),np.array(b)
