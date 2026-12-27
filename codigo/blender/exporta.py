"""Pasa el cuerpo a un archivo compacto para el juego (src/data/cuerpo.bin)"""
import bpy,numpy as np,json,zlib,sys;sys.path.insert(0,'.')
import mh,os
z=np.load('../models/cuerpo.npz');J=json.load(open('../models/joints.json'));F,M,WB=z['F'],z['M'],z['WB'];D=dict(zip([str(x) for x in z['names']],z['D']))
yy=lambda g:np.mean([F[i,1] for f,q in zip(mh.F,mh.G) if q==g for i in f])
UP=[max([f'helper-{s}-eyelashes-1',f'helper-{s}-eyelashes-2'],key=yy) for s in 'lr'];print(UP)
parts=[('body',['body']),('eyeL',['helper-l-eye']),('eyeR',['helper-r-eye']),('lash',UP),('teeth',['helper-upper-teeth','helper-lower-teeth']),('tights',['helper-tights'])]
ids=[];new=-np.ones(19158,int);face={}
for n,gs in parts:
    fs=[f for f,g in zip(mh.F,mh.G) if g in gs]
    for i in sorted({i for f in fs for i in f}):
        if new[i]<0:new[i]=len(ids);ids.append(i)
    face[n]=np.array([[new[i] for i in (f if len(f)==4 else f+[f[2]])] for f in fs],np.uint16)
ids=np.array(ids);JN=list(J);jm=lambda a:np.stack([a[J[n]].mean(0) for n in JN])
full=lambda a:np.vstack([a[ids],jm(a)]);Q=3000.
# uv y mascara de labios desde el atlas original
uv=np.zeros((19158,2))
for f,t in zip(mh.F,mh.FT):
    for i,k in zip(f,t):uv[i]=mh.VT[k]
def mask(n):
    im=bpy.data.images.load(mh.D+'textures/'+n+'.jpg');w,h=im.size;px=np.array(im.pixels[:]).reshape(h,w,4)[:,:,:3].mean(2)
    return px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
lip=mask('mpfb_lips');nail=np.maximum(mask('mpfb_fingernails'),mask('mpfb_toenails'));ear=mask('mpfb_ears')
print('labios',(lip>.5).sum(),'unias',(nail>.5).sum(),lip.min(),lip.max())
out=[];hdr={'n':len(ids),'joints':JN,'q':Q,'ctl':[],'arr':{}};off=0
def put(n,a):
    global off
    b=a.tobytes();b+=b'\0'*(-len(b)%4);hdr['arr'][n]=[off,int(a.size),a.dtype.name];out.append(b);off+=len(b)
put('F',np.round(full(F)*Q).astype(np.int16));put('M',np.round(full(M)*Q).astype(np.int16))
o=np.argsort(-WB[ids],1)[:,:4];w=np.take_along_axis(WB[ids],o,1);w/=w.sum(1,keepdims=True);w8=np.round(w*255).astype(int);w8[:,0]+=255-w8.sum(1);put('si',o.astype(np.uint8));put('sw',w8.astype(np.uint8))
put('mask',np.stack([np.clip(lip[ids],0,1),np.clip(nail[ids],0,1)],1).__mul__(255).astype(np.uint8))
for n,f in face.items():put('f_'+n,f)
for n,d in D.items():
    a=full(d);m=np.abs(a).max(1)>.0025;i=np.nonzero(m)[0];put('i_'+n,i.astype(np.uint16));put('d_'+n,np.round(a[i]*Q).astype(np.int16));hdr['ctl'].append(n)
h=json.dumps(hdr).encode();h+=b' '*(-len(h)%4);raw=np.uint32(len(h)).tobytes()+h+b''.join(out);os.makedirs('../src/data',exist_ok=True);open('../src/data/cuerpo.bin','wb').write(zlib.compress(raw,9));print('KB',len(raw)//1024,'comprimido',os.path.getsize('../src/data/cuerpo.bin')//1024,'verts',len(ids),{k:len(v) for k,v in face.items()})
np.save('../models/ids.npy',ids)
