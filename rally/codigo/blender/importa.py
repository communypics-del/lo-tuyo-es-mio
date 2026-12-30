"""Trae una carroceria libre, la lleva a las medidas de la ficha y saca de ella las lineas que usa coche.py. Metros; y adelante, z arriba, piso en 0."""
import sys,os,re,io;sys.path.insert(0,'.')
import numpy as np
from ogre import mallas
from otros import ac,joe
from PIL import Image
S='./stuntrally3/data/cars/';V='./vd/vdrift/data/cars/';D='./sd/base/data/cars/models/'
def _im(f,m=None):
    a=Image.open(f);return np.asarray(a.convert(m) if m else a).astype('f4')/255
def tex(c):
    """devuelve (color, mascara de pintura) cuadrados de 1024"""
    r=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((1024,1024),Image.LANCZOS)).astype('f4')/255
    if c=='ES':
        a=_im(S+'ES/textures/ES_body_red.png','RGBA')[...,3];w=_im(S+'ES/textures/ES_body_white2.jpg','RGB');g=w.min(2);m=((a>.5)&(w.max(2)-w.min(2)<.12)).astype('f4')*np.clip((g-.25)/.3,0,1);return r(w),r(m)
    if c in('SX','HI','FN'):
        g=_im(S+f'{c}/textures/{c}_body_red.png','RGB').max(2);g=np.clip(g/np.percentile(g[g>.5],60),0,1);return r(np.repeat(g[...,None],3,2)),np.ones((1024,1024),'f4')
    if c=='YG': # mitad izquierda de la foto: la chapa con sus sombras; se borran las siglas
        a=_im(S+'YG/textures/YG_diff.jpg','RGB');h,w=a.shape[:2];k=w/2576;g=a[:,:w//2].max(2)/(62/255)
        for x,y,d,e in((437,187,30,20),(435,745,30,20),(1110,467,13,13)):Y0,Y1,X0,X1=int((y-e)*k),int((y+e)*k),int((x-d)*k),int((x+d)*k);t=np.linspace(0,1,X1-X0)[None,:];g[Y0:Y1,X0:X1]=g[Y0:Y1,X0-1:X0]*(1-t)+g[Y0:Y1,X1:X1+1]*t
        g=np.clip(g,0,1);return r(np.repeat(g[...,None],3,2)),np.ones((1024,1024),'f4')
    if c=='XZ':
        f=[x for x in sorted(os.listdir(S+'XZ/textures')) if 'body' in x];a=_im(S+'XZ/textures/'+[x for x in f if 'red' in x][0],'RGBA');g=a[...,:3].max(2);return r(np.repeat(g[...,None],3,2)),np.ones((1024,1024),'f4')
    if c in('CS','TC6','TL2'):
        a=_im(V+c+'/body00.png','RGBA');m=1-a[...,3];w=a[...,:3]*(1-m[...,None])+m[...,None];return r(w),r(m)
    f={'NSX':'sc-murasama-nsx','Z35':'sc-kanagawa-z35gts','B96':'sc-boxer-96'}[c];a=_im(D+f'{f}/{f}.png','RGBA');ref=np.array({'NSX':(219,146,48),'Z35':(180,181,192),'B96':(0,62,134)}[c])/255.
    w=a[...,:3];n=w/np.maximum(.02,np.linalg.norm(w,axis=2,keepdims=True));rn=ref/np.linalg.norm(ref);d=np.linalg.norm(n-rn,axis=2);g=(w@ref)/(ref@ref);m=np.clip((.30-d)/.12,0,1)*np.clip((g-.12)/.25,0,1)
    if c=='Z35':m=np.clip((.10-d)/.05,0,1)*np.clip((g-.45)/.25,0,1)
    sh=np.clip(g,0,1.15)[...,None];return r(w*(1-m[...,None])+np.repeat(sh,3,2)*m[...,None]),r(m)
def crudo(c):
    """[(tipo,P,N,UV,T)] tipo: chapa vidrio negro luz"""
    L=[]
    if c=='YG':return [(k if k!='resto' else 'negro',P,None,U,T) for k,_,P,U,T in partes(c)]
    if c in('ES','SX','HI','FN','XZ'):
        q=(lambda P:np.stack([P[:,2],P[:,0],-P[:,1]],1)) if c!='XZ' else (lambda P:np.stack([-P[:,0],-P[:,2],P[:,1]],1))
        for n,k in(('body','chapa'),('glass','vidrio'),('interior','negro')):
            f=S+f'{c}/{c}_{n}.mesh'
            if not os.path.exists(f):continue
            for m,P,N,U,t in mallas(f):
                if N is None or N.shape[1]<3 or len(P)<4:continue
                P=q(P);NN=None;L.append((k,P,NN,U if U is not None and U.shape[1]>=2 else np.zeros((len(P),2)),np.asarray(t)))
    elif c in('CS','TC6','TL2'):
        for n,k in(('body','chapa'),('glass','vidrio')):
            for a in joe(V+c+'/'+n+'.joe'):L.append((k,a[2],None,a[4],a[5]))
    else:
        f={'NSX':'sc-murasama-nsx','Z35':'sc-kanagawa-z35gts','B96':'sc-boxer-96'}[c]
        for nm,tx,P,N,U,T in ac(D+f'{f}/{f}.acc'):
            if 'driver' in tx or 'ANTENNA' in nm or 'WIPER' in nm:continue
            it='-int' in tx;k='negro' if it else 'vidrio' if re.match(r'WI(?!PER|O|NG)|WIS|WIGLASS|WIFRONT',nm) else 'chapa'
            if it and re.match('SEAT|PEDAL|DRIVER|HEADS|STEER|COLU|DIAL|KNOB|SHIFT|DASH|CLUSTER|CONSOLE|THING|SCREEN|BEZEL|FACE|TS_|PB_|REST|LIGHTER|RADIO|CENTER|SPEAK|HANDLES|INTFLOOR|DOORP|PULLS|INT01|BRAKEH|INTRVM|PIGT',nm):continue
            L.append((k,np.stack([P[:,2],P[:,0],P[:,1]],1),None,np.stack([U[:,0],1-U[:,1]],1),T))
    return L
def partes(c):
    """[(tipo,color,P,UV,T)] con el color ya leido; tipo chapa / resto / vidrio"""
    r=lambda f,m='RGB':_im(f,m)
    if c=='YG':
        L=[];q=lambda P:np.stack([-P[:,0],P[:,2],P[:,1]],1);tx=np.clip(r(S+'YG/textures/YG_diff.jpg')*1.5,0,1)
        for n in('body','glass','interior'):
            for m,P,N,U,t in mallas(S+f'YG/YG_{n}.mesh'):
                if N is None:continue
                t=np.asarray(t)
                if n=='body':a=U[t][:,:,0].max(1)<=.5;L.append(('chapa',tex(c)[0],q(P),U*[2,1],t[a]));L.append(('resto',tx,q(P),U,t[~a]))
                else:L.append(('vidrio' if n=='glass' else 'resto',tx,q(P),U,t))
        return L
    if c in('ES','SX','HI','FN','XZ'):
        q=(lambda P:np.stack([P[:,2],-P[:,0],-P[:,1]],1)) if c!='XZ' else (lambda P:np.stack([-P[:,0],-P[:,2],P[:,1]],1))
        L=[];d=S+c+'/textures/'
        for n in('body','glass','interior'):
            for m,P,N,U,t in mallas(S+f'{c}/{c}_{n}.mesh'):
                if N is None or len(P)<4:continue
                k={'body':'chapa','glass':'vidrio','interior':'resto'}[n];tx=None
                if n=='interior':
                    f=d+(m if os.path.exists(d+m+'.png') else c+'_interior')+'.png'
                    if c=='SX' and m=='SX_exterior':f=d+'SX_exterior.png'
                    tx=r(f)
                    if m.endswith('interior') and c in('ES','SX'):k='cabina'
                elif n=='body':tx=tex(c)[0]
                L.append((k,tx,q(P),U,np.asarray(t)[:,::-1] if c!='XZ' else np.asarray(t)))
        return L
    tx=tex(c)[0];return [('chapa' if k=='negro' else k,tx,P,U,np.asarray(T)) for k,P,_,U,T in crudo(c)]
def suelda(P,T,e=5e-4):
    k=np.round(P/e).astype(np.int64);_,i=np.unique(k,axis=0,return_inverse=True);return i.reshape(-1)[T]
def compo(TT,n):
    p=np.arange(n)
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in TT:
        ra,rb,rc=f(a),f(b),f(c);p[rb]=ra;p[f(rc)]=ra
    return np.array([f(t[0]) for t in TT])
def junta(c):
    L=crudo(c);P=[];U=[];T=[];K=[];n=0
    for k,p,_,u,t in L:P.append(p);U.append(u[:,:2]);T.append(t+n);K+=[k]*len(t);n+=len(p)
    return np.concatenate(P).astype(float),np.concatenate(U).astype(float),np.concatenate(T),np.array(K)

def limpia(m,c):
    if c=='ES': # puntitos blancos sueltos en las juntas de las puertas
        from scipy import ndimage as N
        g=tex(c)[0].min(2);b=m<.8;b=b&~N.binary_dilation(N.binary_opening(b,np.ones((5,5))),iterations=2)&(g>.18);r=m.copy();r[b]=1;return r
    return limpia_(m,c)
def limpia_(m,c):
    """tapa con pintura las manchas chicas (escudos y letras) que quedan adentro de la pintura"""
    if c not in('CS','TC6','TL2','NSX','Z35','B96'):return m
    from scipy import ndimage as N
    b=m<.5;b=N.binary_dilation(b,iterations=2);l,n=N.label(b);a=N.sum(b,l,range(1,n+1));o=N.find_objects(l);r=m.copy();mm=N.minimum(m,l,range(1,n+1))
    for i in range(n):
        if a[i]<1500 and max(o[i][0].stop-o[i][0].start,o[i][1].stop-o[i][1].start)<90:r[l==i+1]=1
    r[(m>=.5)&(r<1)]=1;return r
LP={'IMP':'imp','SKY':'sky','T930':'t930','RX7':'rx7'}
RE=lambda t,m:re.search(t,m,re.I) is not None
def claro(P,T,rueda):
    """triangulos que no son parte de una rueda"""
    C=P[T].mean(1);k=np.ones(len(T),bool)
    for y,z,R,W in rueda:k&=~((np.hypot(C[:,1]-y,C[:,2]-z)<R*.985)&(np.abs(C[:,0])>W-.33))
    return k
def comps(P,T):
    return compo(suelda(P,T),len(P)) if len(T) else np.zeros(0,int)
def carga(o):
    """o: ficha con src, escala, ej, R... -> piezas [(tipo,P,UV|None,T,pz)], textura y medidas"""
    c=o['src'];L=[];at=None
    if c[0]=='@':
        Z=np.load(f'./cuerpo/{c[1:]}.npz');o.setdefault('eje',tuple(float(x) for x in Z['eje']));o.setdefault('R',float(Z['R']))
        for k in Z:
            if k.endswith('P'):L.append([k.split('|')[1][:-1],Z[k].astype(float),None,Z[k[:-1]+'T']])
    elif c in LP:
        Z=np.load(f'./lp/{LP[c]}.npz')
        for k in Z:
            if not k.endswith('P'):continue
            m=k.split('|')[1];P=Z[k].astype(float);T=Z[k[:-1]+'T'];L.append([m,P,None,T])
        ti=np.concatenate([P for m,P,_,T in L if RE('tire',m)]);dx=(ti[:,0].min()+ti[:,0].max())/2;dz=ti[:,2].min();fr=ti[ti[:,1]>0];tr=ti[ti[:,1]<0]
        o.setdefault('eje',((fr[:,1].min()+fr[:,1].max())/2,(tr[:,1].min()+tr[:,1].max())/2));o.setdefault('R',float((fr[:,2].max()-fr[:,2].min())/2))
        q=[]
        for m,P,U,T in L:
            P=P-[dx,0,dz]
            if RE('tire|rim|disk|caliper|plate|sticker|wunder|interior|^material|int0|refraction',m):continue
            k='piel' if RE('paint',m) else 'vidrio' if RE('window|glass__',m) else 'rojo' if RE('red|R_light',m) else 'naranja' if RE('orange|_Y_',m) else 'faro' if RE('W_light|white|930_lights',m) else 'cromo' if RE('mirror|chrome',m) else 'plastico'
            if c=='RX7' and RE('Dark_grey_2|Front_W',m):k='faro'
            q.append([k,P,U,T])
        L=q
    else:
        A=[];mk=limpia(tex(c)[1],c);sf=o['suelo'];q=[];ex=None
        for k,tx,P,U,T in partes(c):
            if k=='cabina':continue
            P=np.asarray(P,float)-[0,0,sf];U=np.asarray(U,float)
            if k=='vidrio':q.append(['vidrio',P,None,T]);continue
            U=U%1.0001
            if k=='resto':
                ex=tx if ex is None else ex;U=np.stack([(1+np.clip(U[:,0],.004,.996))/3,U[:,1]],1)
            else:body=tx;U=np.stack([np.clip(U[:,0],.003,.997)/3,U[:,1]],1)
            q.append(['piel' if k=='chapa' else 'resto',P,U,T])
        r=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((1024,1024),Image.LANCZOS)).astype('f4')/255
        m0=tex(c)[1];ta=np.clip(mk-m0,0,1)[...,None];body=body*(1-ta)+.97*ta;at=np.concatenate([r(body),r(ex) if ex is not None else np.zeros((1024,1024,3),'f4'),np.repeat(r(mk)[...,None],3,2)],1);L=q
    if at is not None:
        at=at.copy()
        for x0,x1,z0,z1,ld,col in o.get('borra',[]):
            for k,P,U,T in L:
                if k!='piel':continue
                a=P[T];c0=a.mean(1);nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ym=np.abs(P[:,1]).max();m=(a[:,:,0].min(1)<x1)&(a[:,:,0].max(1)>x0)&(a[:,:,2].min(1)<z1)&(a[:,:,2].max(1)>z0)&((c0[:,1]<-ym*.55) if ld=='t' else (c0[:,1]>ym*.5))
                g=np.linspace(0,1,170);u,v=np.meshgrid(g,g);b=u+v<=1;w=np.stack([1-u[b]-v[b],u[b],v[b]],1)
                for t in T[m]:
                    p=w@P[t];q=(p[:,0]>x0)&(p[:,0]<x1)&(p[:,2]>z0)&(p[:,2]<z1);uv=w[q]@U[t];X=(uv[:,0]*3072).astype(int);Y_=(uv[:,1]*1024).astype(int)
                    for dx in(-1,0,1):
                        for dy in(-1,0,1):
                            xx=np.clip(X+dx,0,3071);yy=np.clip(Y_+dy,0,1023);at[yy,xx]=col or (.97,.97,.97);at[yy,np.clip(xx+2048,0,3071)]=0 if col else 1
    # escala a las medidas reales
    pi=np.concatenate([P[np.unique(T)] for k,P,_,T in L if k in('piel','plastico','resto')]);e0,e1=o['eje'];R=o['R'];h=pi[:,2]
    x=np.abs(pi[:,0]);W=float(np.percentile(x[(h>.25)&(h<.62)],99.5));sx,sy,sz=o.get('esc',(1,1,1));de=o.get('def')
    ru=[(e,R,R,W) for e in(e0,e1)];S=[]
    for k,P,U,T in L:
        t=claro(P,T,ru);T=T[t]
        if k in('resto','plastico') or c not in LP and c[0]!='@':
            C=P[T].mean(1)
            ca=o.get('cabr',o['cab'])
            if k!='piel' and k!='vidrio':T=T[~((np.abs(C[:,0])<W-.13)&(C[:,1]<ca[0])&(C[:,1]>ca[1])&(C[:,2]>.30))]
        if o.get('sacap') and k in('piel','resto'):
            co=comps(P,T);ma=np.ones(len(T),bool)
            for a in np.unique(co):
                t=co==a;q=P[T[t].ravel()];l,h=q.min(0),q.max(0)
                for x0,x1,y_0,y_1,z0,z1 in o['sacap']:
                    if l[0]>=x0 and h[0]<=x1 and l[1]>=y_0 and h[1]<=y_1 and l[2]>=z0 and h[2]<=z1:ma[t]=0
            T=T[ma]
        for x0,x1,y_0,y_1,z0,z1 in o.get('saca',[]):
            if k in('plastico','cromo'):q=P[T].mean(1);T=T[~((q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y_0)&(q[:,1]<y_1)&(q[:,2]>z0)&(q[:,2]<z1))]
        if not len(T):continue
        if k!='vidrio' or 1:
            a=P[T];nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);cc=a.mean(1)-[0,0,.45]
            if (nn*cc).sum()<0:T=T[:,::-1]
        P=P*[sx,sy,sz]
        if de:P=np.array([de(*p) for p in P])
        S.append([k,P,U,T])
    o['eje']=(e0*sy,e1*sy);o['R']=R*o.get('er',1);W*=sx
    # piezas: aleron, espejos y resto por componentes
    out=[];al=o.get('ala')
    for k,P,U,T in S:
        if k in('vidrio',):out.append((k,P,U,T,np.zeros(len(T),int)));continue
        co=comps(P,T);pz=np.zeros(len(T),int);C=P[T].mean(1)
        for a in np.unique(co):
            t=co==a;q=P[T[t].ravel()];m=(q.min(0)+q.max(0))/2
            if al and q[:,2].min()>al[1]-o.get('alt',.13) and q[:,1].max()<al[0]+.1 and q[:,2].max()>al[1]:pz[t]=7
            elif abs(m[0])>W-o.get('espm',.10) and m[2]>o['cin']-.12 and m[1]>0 and q[:,1].max()-q[:,1].min()<.5 and np.abs(q[:,0]).min()>W-.35:pz[t]=13 if m[0]<0 else 14
        if al and o.get('altri'):
            t=(pz==0)&(C[:,1]<al[0])&(C[:,2]>al[1]);pz[t]=7
        t=(pz==0)&(np.abs(C[:,0])>W+.015)&(C[:,2]>o['cin']-.10)&(C[:,1]>0);pz[t]=np.where(C[t][:,0]<0,13,14)
        if o.get('esp'): # espejos soldados a la chapa: caja (x minimo, y desde, y hasta, z minimo)
            e=o['esp'];t=(np.isin(pz,(0,13,14)))&((np.abs(C[:,0])>e[0])|((np.abs(P[T][:,:,0]).max(1)>e[0]+.015)&(P[T][:,:,2].min(1)>e[3]-.015)))&(C[:,1]>e[1])&(C[:,1]<e[2])&(C[:,2]>e[3]);pz[t]=np.where(C[t][:,0]<0,13,14)
        out.append((k,P,U,T,pz))
    return out,at,W

def completa(F):
    """agrega a la ficha lo que el generador mide del modelo"""
    from mathutils.bvhtree import BVHTree;from mathutils import Vector as V
    S,at,W=carga(F);vs=[];fs=[];n=0
    for k,P,U,T,pz in S:
        t=T[pz==0];vs+=P.tolist();fs+=(t+n).tolist();n+=len(P)
    B=BVHTree.FromPolygons(vs,fs);PP=np.concatenate([P[np.unique(T[pz==0])] for k,P,U,T,pz in S if (pz==0).any()]);y1,y0=float(PP[:,1].max()),float(PP[:,1].min());L=y1-y0;t_=lambda y:float(y1-y)
    def arr(x,y):h=B.ray_cast(V((x,y,3)),V((0,0,-1)));return h[0].z if h[0] else None
    C=[]
    for t in sorted(set(np.round(np.concatenate([[.03,.08,.15],np.linspace(.25,L-.25,20),[L-.12,L-.03]]),3))):
        z=[q for q in(arr(x,y1-t) for x in(.0,.05,-.05)) if q];C.append((float(t),float(np.median(z)) if z else None))
    C=[(t,z) for t,z in C if z and z>.35];C=[(0,C[0][1]-.05)]+C+[(L,C[-1][1]-.06)]
    gl=[P[T] for k,P,U,T,pz in S if k=='vidrio'];G=np.concatenate(gl);N=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]);A=np.linalg.norm(N,axis=1)/2;N=np.abs(N/np.maximum(1e-9,2*A)[:,None]);c=G.mean(1);cab=(c[:,1]<F['cab'][0])&(c[:,1]>F['cab'][1])&(c[:,2]>F['cin']-.12)
    ym=(F['cab'][0]+F['cab'][1])/2;q=lambda m:G[m].reshape(-1,3);fr=q(cab&(N[:,0]<.75)&(c[:,1]>ym+.15)&(np.abs(c[:,0])<.55));tr=q(cab&(N[:,0]<.75)&(c[:,1]<ym-.1)&(np.abs(c[:,0])<.5));la=q(cab&(N[:,0]>.6))
    pf=lambda a,p:float(np.percentile(a,p)) if len(a) else -1.;cin=pf(la[:,2],6);hi=la[la[:,2]>pf(la[:,2],90)];tec=pf(np.abs(hi[:,0]),50)+.01
    D=dict(L=L,W=2*W,H=max(z for _,z in C),cen=C,cow=t_(pf(fr[:,1],99)),fr=t_(pf(fr[:,1],1)),rr=t_(pf(tr[:,1],99)),bas=t_(pf(tr[:,1],1)),cin=[(0,cin),(L,cin)],gua=[(0,0),(L,0)],tec=tec,fl=(0,0),pil=[],lat=(t_(la[:,1].max()),t_(la[:,1].min())),plan=(.12,.08),frente=(0,0),ej=(t_(F['eje'][0]),t_(F['eje'][1])),luz=('nada',.6,.6,.1),cola=('nada',.6,.7),rej=[],tomas=[],esc=[],pf=.5,pt=.52,cg=.51)
    D['cap']=(.25,D['cow']-.12,.56);D['bau']=(D['bas']+.05,L-.06,.55)
    for k,v in D.items():F.setdefault(k,v) if k!='esc' else F.__setitem__('esc',[])
    F['cin']=D['cin'];F['_y1']=y1;return S,at
if __name__=='__main__':
    for c in sys.argv[1:]:
        P,U,T,K=junta(c);b=P[np.unique(T[K=='chapa'])];print(c,b.min(0).round(3),b.max(0).round(3),{k:int((K==k).sum()) for k in set(K)})
        x=np.abs(b[:,0]);W=np.percentile(x[(b[:,2]<b[:,2].mean()+.1)],99);q=P[T[K=='chapa']];
        # perfil de abajo del costado
        bv=np.linspace(b[:,1].min(),b[:,1].max(),60);o=[]
        for i in range(59):
            s=b[(b[:,1]>=bv[i]-.03)&(b[:,1]<bv[i+1]+.03)&(x>W*.86)];o.append(round(float(s[:,2].min()),2) if len(s) else None)
        print('  W',round(W,3),[(round(float(a),2),z) for a,z in zip(bv,o)])
