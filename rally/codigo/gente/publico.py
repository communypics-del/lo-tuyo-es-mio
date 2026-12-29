"""El publico: gente con ropa de calle, liviana. python3 publico.py [foto] -> ../src/data/gente/publico.bin y publico.webp (todo MakeHuman CC0, sin sus logos)"""
import sys;FO='foto' in sys.argv
from ve import *
import json,struct,cv2
from scipy.spatial import cKDTree
B=mh._b;CZ=lambda a:np.stack([a[:,0]*.1,-a[:,2]*.1,a[:,1]*.1],1);YA=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)
HN=['cad','es2','es3','cue','cab']+[a+l for l in'LR' for a in('bra','ant','man','mus','pan','pie')]
PAD={'cad':-1,'es2':0,'es3':1,'cue':2,'cab':3}
for l in'LR':PAD.update({'bra'+l:2,'ant'+l:HN.index('bra'+l),'man'+l:HN.index('ant'+l),'mus'+l:0,'pan'+l:HN.index('mus'+l),'pie'+l:HN.index('pan'+l)})
def mapa(b):
    l=b[-1] if b[-2:] in('.L','.R') else '';c=b[:-2] if l else b
    if c.startswith(('finger','metacarpal','wrist')):return 'man'+l
    if c.startswith('toe'):return 'pie'+l
    for k,v in(('root','cad'),('pelvis','cad'),('spine05','cad'),('spine04','es2'),('spine03','es2'),('spine02','es2'),('spine01','es3'),('breast','es3'),('neck','cue'),('clavicle','es3'),('shoulder','es3'),('upperarm','bra'),('lowerarm','ant'),('upperleg','mus'),('lowerleg','pan'),('foot','pie')):
        if c.startswith(k):return v+(l if v in('bra','ant','mus','pan','pie') else '')
    return 'cab'
WB=np.zeros((len(B[0]),len(HN)),np.float32)
for b,q in mh.PW.items():
    a=np.array(q)
    if len(a):np.add.at(WB,(a[:,0].astype(int),HN.index(mapa(b))),a[:,1])
CU=np.array(sorted({v for k,g in enumerate(B[4]) if g=='body' for v in B[2][k]}));WB/=np.maximum(1e-6,WB.sum(1,keepdims=True))
def E(*a):return a
# sexo, mezcla (edad, peso), piel, ropa, calzado, pelo, gorra, dibujo de la remera, tinte del pelo
Y,M,O,K=({'young':1},{'young':.5,'old':.5},{'old':1},{'child':1})
L=[('h',Y,0,'young_caucasian_male','male_casualsuit02','shoes06','short02','gorra','PAMPA',(1,1,1)),
('h',M,.75,'middleage_caucasian_male','male_casualsuit04','shoes02','short01','gorra','AGUANTE\nEL RALLY',(.7,.6,.5)),
('h',Y,.2,'young_caucasian_male2','male_casualsuit03','shoes01','short03',None,None,(.8,.7,.6)),
('h',M,.3,'middleage_caucasian_male','male_casualsuit05','shoes02','short04','lana',None,(1,1,1)),
('h',O,.1,'old_caucasian_male','male_casualsuit01','shoes04','short04','gorra',None,(1.9,1.9,1.95)),
('h',Y,-.2,'young_african_male','male_casualsuit06','shoes05','afro01',None,'SIERRAS',(1,1,1)),
('h',M,.4,'middleage_asian_male','male_worksuit01','shoes02','short02','gorra',None,(.6,.6,.6)),
('m',Y,0,'young_caucasian_female','female_casualsuit01','shoes05','ponytail01',None,'CÓNDOR',(1,1,1)),
('m',Y,.15,'young_caucasian_female2','female_casualsuit02','shoes06','bob01','gorra','franjas',(1.2,.9,.6)),
('m',Y,-.1,'young_asian_female','female_sportsuit01','shoes05','braid01',None,'YERBA\nNORTE',(.5,.45,.45)),
('m',O,.5,'old_caucasian_female','female_casualsuit01','shoes04','bob02',None,None,(1.7,1.65,1.6)),
('h',K,0,'young_caucasian_male','male_casualsuit04','shoes06','short02','gorra','7',(1.1,1,.9)),
('m',K,0,'young_caucasian_female','female_casualsuit01','shoes06','ponytail01',None,'franjas',(1,.9,.8))]
from PIL import ImageDraw,ImageFont
import glob
TT=[f for f in glob.glob('./**/*ondensed*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*old*.ttf',recursive=True)]
AT=np.zeros((2048,2048,4),np.uint8)
def remera(a,su,di):
    """saca el logo, deja la tela gris clara para poder teñirla y estampa lo nuestro. Devuelve imagen y mascara de tela"""
    h=a.shape[0];f=a[...,:3].astype(np.float32);hsv=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2HSV);z=np.zeros(a.shape[:2],bool)
    u=h/360;R=lambda x0,y0,x1,y1:(slice(int(y0*u),int(y1*u)),slice(int(x0*u),int(x1*u)));q=None
    if su in('female_casualsuit01','female_casualsuit02','female_sportsuit01'):z[R(0,8,360,152)]=1;z[R(262,200,360,310)]=1;q=(255,52,316,112);ce=(262,83,90)
    elif su=='male_casualsuit02':z[R(0,0,360,148)]=1;z[R(280,0,360,360)]=1;q=(176,34,226,86);ce=(202,62,0)
    elif su=='male_casualsuit04':z[R(0,8,250,140)]=1;z[R(256,30,360,140)]=1;q=(174,34,228,84);ce=(201,60,0)
    elif su=='male_casualsuit06':z[R(0,20,360,150)]=1;q=(150,38,222,78);ce=(186,62,0)
    elif su=='male_worksuit01':pass
    if q is None:return a,(np.zeros_like(z) if su!='male_worksuit01' else (hsv[...,0]>95)&(hsv[...,0]<125)&(hsv[...,1]>70))
    v=f.max(2)
    if su=='male_casualsuit06':v=v*.95
    m=np.zeros(z.shape,np.uint8);m[R(*q)]=255
    if su=='male_casualsuit06':m[R(68,40,104,66)]=255
    s=cv2.resize(v,(512,512),interpolation=cv2.INTER_AREA).astype(np.uint8);ms=cv2.resize(m,(512,512),interpolation=cv2.INTER_NEAREST);s=cv2.inpaint(s,ms,5,cv2.INPAINT_TELEA).astype(np.float32);v2=cv2.resize(s,(h,h),interpolation=cv2.INTER_CUBIC);v=np.where(m>0,v2,v)
    me=np.median(v[z&(hsv[...,1]>90)]) if su!='male_casualsuit06' else np.median(v[z]);v=np.clip(v/me*205,0,255)
    na=(hsv[...,0]<30)&(hsv[...,1]>120)&(m==0);v=np.where(na,120,v)
    g=np.where(z[...,None],v[...,None],f).astype(np.uint8);im=Image.fromarray(g).convert('RGB');cx,cy,gi=ce;W=int(84*u)
    if di=='franjas':
        o=np.asarray(im).copy();yy,xx=np.mgrid[0:h,0:h];k=(((yy if gi else xx)/u/9).astype(int)%2==0);zz=z.copy();zz[R(250,160,360,360)]=0;o[zz&k]=(o[zz&k]*.45).astype(np.uint8);im=Image.fromarray(o)
    elif di:
        t=Image.new('L',(W,W),0);d=ImageDraw.Draw(t);n=max(len(x) for x in di.split('\n'));fo=ImageFont.truetype(TT[0],int((W*1.38/n) if n>2 else W*.8));d.multiline_text((W/2,W/2),di,fill=255,font=fo,anchor='mm',align='center',spacing=2);t=t.rotate(-gi);im.paste((28,28,32),(int(cx*u-W/2),int(cy*u-W/2)),t)
    return np.dstack([np.asarray(im),a[...,3]]),z
def lod(V,T,F,FT,n):
    me=bpy.data.meshes.new('x');me.from_pydata(V.tolist(),[],[list(f) if len(set(f))>2 else f[:3] for f in F]);uv=me.uv_layers.new().data;k=0
    for f,t in zip(F,FT):
        for j in t:uv[k].uv=T[j];k+=1
    o=bpy.data.objects.new('x',me);bpy.context.collection.objects.link(o);m=o.modifiers.new('t','TRIANGULATE');nt=sum(len(f)-2 for f in F);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,n/nt);m.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();P=np.array([v.co for v in e.vertices]);Tv=np.array([p.vertices[:] for p in e.polygons]);U=np.array([l.uv for l in e.uv_layers[0].data]).reshape(-1,3,2);return P,Tv,U
def nor(X,T):
    f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);N=np.zeros_like(X)
    for k in range(3):np.add.at(N,T[:,k],f)
    return N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
BIN=bytearray();J=dict(h=[[n,PAD[n]] for n in HN],p=[]);
for ci,(sx,ed,pe,piel,su,za,pl,go,di,tp) in enumerate(L):
    bpy.ops.wm.read_factory_settings(use_empty=True);s='male' if sx=='h' else 'female';MZ={}
    for e,w in ed.items():
        MZ[f'caucasian-{s}-{e}']=w;u=f'universal-{s}-{e}-averagemuscle-';MZ[u+'averageweight']=w*(1-abs(pe));MZ[u+('maxweight' if pe>0 else 'minweight')]=w*abs(pe)
    V=mh.cuerpo(MZ);P=CZ(V);z0=P[CU][:,2].min();x0,y0=ci%4*512,ci//4*512;kd=cKDTree(P[CU])
    def pega(im,x,y,w,h):AT[y0+y:y0+y+h,x0+x:x0+x+w]=np.asarray(Image.fromarray(im).convert('RGBA').resize((w,h),Image.LANCZOS))
    def lee(f):return np.asarray(Image.open(f).convert('RGBA')).copy()
    PZ=[] # V,T,F,FT, caja uv origen (u0,v0,u1,v1), destino px, n0,n1, teñible
    def agrega(X,T,F,FT,im,de,n0,n1,mk=None,rec=False,tin=None):
        T=np.asarray(T)[:,:2];us=np.array(sorted({j for t in FT for j in t}));lo=np.clip(T[us].min(0)-.004,0,1) if rec else np.zeros(2);hi=np.clip(T[us].max(0)+.004,0,1) if rec else np.ones(2)
        # solo queda la parte de la foto que se usa; el resto se pinta de un color parejo
        im=im.copy();H,W=im.shape[:2];ma=np.zeros((H,W),np.uint8)
        for t in FT:cv2.fillPoly(ma,[np.round(np.stack([T[t][:,0]*W,(1-T[t][:,1])*H],1)).astype(np.int32)],255)
        mm=cv2.dilate(ma,np.ones((9,9),np.uint8))>0;al=im[...,3].copy();im[~mm,:3]=np.median(im[(ma>0)&(al>128)][:,:3],0);im[...,3]=np.where(mm,al,0 if al.min()<128 else 255)
        c=im[int((1-hi[1])*H):max(1,int((1-lo[1])*H)),int(lo[0]*W):int(hi[0]*W)]
        if tin is not None:c=c.copy();c[...,:3]=np.clip(c[...,:3]*np.array(tin),0,255)
        pega(c,*de);PZ.append((X,T,F,FT,lo,hi,de,n0,n1,mk))
    tap=set();co=mh.ropa(mh.A+f'clothes/{su}/{su}.mhclo',V);tap|=set(co['bo'].tolist());im,mk=remera(lee(tex(co['mat'])['diffuseTexture']),su,di);im[...,3]=255
    agrega(CZ(co['V']),co['T'],co['F'],co['FT'],im,(0,0,352,352),1250,230,mk)
    if za:
        c=mh.ropa(mh.A+f'clothes/{za}/{za}.mhclo',V);tap|=set(c['bo'].tolist());i=lee(tex(c['mat'])['diffuseTexture']);i[...,3]=255
        if za=='shoes06':i[int(.86*1024):int(.9*1024),int(.5*1024):int(.56*1024)]=i[int(.8*1024),int(.5*1024)]
        agrega(CZ(c['V']),c['T'],c['F'],c['FT'],i,(352,320,160,160),260,40)
    c=mh.ropa(mh.A+f'hair/{pl}/{pl}.mhclo',V);X=CZ(c['V']);
    if go:  # el pelo no asoma por arriba de la gorra
        zc=P[CU][:,2].max();m=X[:,2]>zc-.10;X=X.copy();ctr=np.array([0,P[mh.SK['joints'][mh.SK['bones']['head']['head']]].mean(0)[1]-.01,zc-.10]);d=X-ctr;r=np.linalg.norm(d,axis=1);X[m]=ctr+d[m]*np.minimum(1,.088/np.maximum(r[m],1e-5))[:,None]
    agrega(X,c['T'],c['F'],c['FT'],lee(tex(c['mat'])['diffuseTexture']),(0,352,160,160),420,70,None,True,tp)
    sk=mh.A+f'skins/{piel}/';si=lee([sk+f for f in sorted(os.listdir(sk)) if f.endswith('.png') and 'diffuse' in f][0]);si[...,3]=255
    kk=[k for k,g in enumerate(B[4]) if g=='body' and not all(v in tap for v in B[2][k])];ca=[k for k in kk if WB[B[2][k]][:,[3,4]].sum(1).mean()>.6];sc=set(ca);re=[k for k in kk if k not in sc];uvc=lambda k:np.mean([B[1][j] for j in B[3][k]],0);bo=lambda c:c[0]<.16 or (.25<c[0]<.45 and .14<c[1]<.38);re+=[k for k in ca if min(B[1][j][0] for j in B[3][k])<=.6 and not bo(uvc(k))];ca=[k for k in ca if min(B[1][j][0] for j in B[3][k])>.6]
    agrega(P,B[1],[B[2][k] for k in ca],[B[3][k] for k in ca],si,(352,0,160,320),620,90,None,True)
    if re:agrega(P,B[1],[B[2][k] for k in re],[B[3][k] for k in re],si,(160,352,192,160),620,90,None,True)
    ic=ca and None
    # ojos: van pintados en la piel (de lejos alcanza)
    H=lambda b,e='head':CZ(mh.hueso(V,b,e)[None])[0];R={'cad':H('spine05')*[0,1,1]+[0,0,-.03],'es2':H('spine04'),'es3':(H('spine01')+H('spine02'))/2,'cue':H('neck01'),'cab':H('head')}
    for l in'LR':R.update({'bra'+l:H('upperarm01.'+l),'ant'+l:H('lowerarm01.'+l),'man'+l:H('wrist.'+l),'mus'+l:H('upperleg01.'+l),'pan'+l:H('lowerleg01.'+l),'pie'+l:H('foot.'+l)})
    LO=[]
    for q in(0,1):
        aP=[];aN=[];aU=[];aW=[];aT=[];aC=[];o=0
        for X,T,F,FT,lo,hi,de,n0,n1,mk in PZ:
            p,tv,uu=lod(X,T,F,FT,(n0,n1)[q]);N=nor(p,tv);d,i=kd.query(p,k=4);w=1/(d*d+1e-6);W=(WB[CU[i]]*w[...,None]).sum(1);W/=W.sum(1,keepdims=True)
            key=np.concatenate([np.repeat(np.arange(len(tv)*3)[:,None]*0+tv.reshape(-1,1),1,1),np.round(uu.reshape(-1,2)*4096)],1);_,ix,iv=np.unique(key,axis=0,return_index=True,return_inverse=True);iv=iv.reshape(-1,3);a=tv.reshape(-1)[ix];u=uu.reshape(-1,2)[ix]
            t=np.zeros(len(a))
            if mk is not None:
                # la tela teñible se decide por triangulo para que no se mezcle en las costuras
                c=uu.mean(1);h=mk.shape[0];tt=mk[np.clip(((1-c[:,1])*h).astype(int),0,h-1),np.clip((c[:,0]*h).astype(int),0,h-1)];np.maximum.at(t,iv.reshape(-1),np.repeat(tt,3).astype(float))
            v=np.clip((u-lo)/(hi-lo),.004,.996);U=np.stack([(x0+de[0]+v[:,0]*de[2])/2048,(y0+de[1]+(1-v[:,1])*de[3])/2048],1)
            aP.append(p[a]);aN.append(N[a]);aU.append(U);aW.append(W[a]);aT.append(iv+o);aC.append(t);o+=len(a)
        if go:
            c0=R['cab'];top=P[CU][:,2].max();cab=P[CU][WB[CU][:,4]>.9];rx=np.abs(cab[cab[:,2]>top-.12][:,0]).max()+.010;yy=cab[cab[:,2]>top-.10][:,1];cy=(yy.min()+yy.max())/2;ry=(yy.max()-yy.min())/2+.012;h=.100 if go=='gorra' else .125;n=14 if q==0 else 7;m=4 if q==0 else 2;p=[];
            for j in range(m+1):
                f=j/m*math.pi/2
                for k in range(n):a=k/n*2*math.pi;p.append([math.cos(a)*rx*math.cos(f)**.75,cy+math.sin(a)*ry*math.cos(f)**.75,top-h+.012+math.sin(f)*(h+.004)-(.012*math.sin(a) if go=='gorra' else 0)])
            t=[[j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n] for j in range(m) for k in range(n)]+[[j*n+k,(j+1)*n+(k+1)%n,(j+1)*n+k] for j in range(m) for k in range(n)]
            if go=='gorra':
                b=len(p);w=7 if q==0 else 3
                for k in range(w):
                    a=-math.pi/2+(k/(w-1)-.5)*1.9;c,z=math.cos(a),math.sin(a);p.append([c*rx*.98,cy+z*ry*.98,top-h+.030]);f=1-(abs(k/(w-1)-.5)*2)**2.5;p.append([c*rx*1.02,cy+z*ry-.068*f,top-h+.026])
                for k in range(w-1):i=b+k*2;t+=[[i,i+1,i+3],[i,i+3,i+2]]
            p=np.array(p);t=np.array(t);W=np.zeros((len(p),len(HN)));W[:,4]=1;aP.append(p);aN.append(nor(p,t));aU.append(np.tile([[(x0+430)/2048,(y0+496)/2048]],(len(p),1)));aW.append(W);aT.append(t+o);aC.append(np.full(len(p),2.));o+=len(p)
        PP=np.concatenate(aP);PP=PP-[0,0,z0];NN=np.concatenate(aN);UU=np.concatenate(aU);WW=np.concatenate(aW);TV=np.concatenate(aT);CC=np.concatenate(aC)
        i=np.argsort(-WW,1)[:,:2];w=np.take_along_axis(WW,i,1);w/=w.sum(1,keepdims=True);f=len(BIN)
        for a in((YA(PP)*8192).round().astype('<i2'),(YA(NN)*127).round().astype('i1'),(UU*65535).round().astype('<u2'),i.astype('u1'),(w[:,0]*255).round().astype('u1'),CC.astype('u1'),TV.astype('<u2')):
            BIN+=a.tobytes()
            while len(BIN)%4:BIN+=b'\0'
        LO.append([f,len(PP),len(TV)])
    pega(np.full((8,8,4),235,np.uint8),352,480,160,32)
    J['p'].append(dict(s=sx,ni=int(ed is K),h=[[round(float(x),4) for x in YA((R[n]-[0,0,z0])[None])[0]] for n in HN],lod=LO));print(ci,su,LO,flush=True)
O='../src/data/gente/';j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(O+'publico.bin','wb').write(struct.pack('<I',len(j))+j+BIN)
# margen alrededor de los pedazos transparentes del pelo para que no se vean bordes negros
al=AT[...,3];AT[al<8,:3]=60;Image.fromarray(AT).save(O+'publico.webp',quality=82,alpha_quality=70,method=6);Image.fromarray(AT).convert('RGB').save(S+'publico.jpg');print(os.path.getsize(O+'publico.bin')//1024,os.path.getsize(O+'publico.webp')//1024)
