"""Suelos, ramas y cortezas de foto -> src/data/suelo/*.webp
uso: python3 -I tools/suelos.py <carpeta stuntrally3> <carpeta Assets> <carpeta ez-tree/package>
Suelos: yughues/CryHam (CC0). Asfalto y cortezas: Poly Haven (CC0). Ramas: yughues (CC0) y ez-tree (MIT)."""
import sys,os
import numpy as np
from PIL import Image,ImageFilter
SR,BA,EZ=sys.argv[1:4];T=SR+'/data/textures/terrain/';TW=SR+'/data/models/trees2/'
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/');O=D+'suelo/';os.makedirs(O,exist_ok=True)
op=lambda f,n=1024:np.asarray(Image.open(f).convert('RGB').resize((n,n),Image.LANCZOS),float)/255
def sale(a,f,q=74):Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(O+f+'.webp',quality=q,method=6);return os.path.getsize(O+f+'.webp')//1024
def como(a,ref,cr=.75,con=1.0):
    """mismo promedio y contraste parecido al del suelo viejo: asi siguen valiendo los tonos de cada tramo"""
    m=a.mean((0,1));l=a.mean(2,keepdims=True);r=a/m;gr=r.mean(2,keepdims=True);r=gr+(r-gr)*cr;v=ref.mean((0,1));lo=np.asarray(Image.fromarray((np.clip(gr[...,0]/2,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(120)),float)/255*2
    r=r/np.maximum(.5,(lo[...,None]*.8+.2));r/=r.mean();s=r.mean(2).std();sr=(ref.mean(2)/ref.mean()).std();k=min(1.5,max(.55,sr/s*con));return np.clip(v*(1+(r-1)*k),0,1)
P0,R0,G0=(op(D+f+'.webp') for f in('pasto','roca','grava'))
kb={}
for n in('savanna_yellow','grass_mix','savanna_dry','grass_ground','ground_dry2','grass_green2y'):kb['p_'+n]=sale(como(op(T+n+'_d.jpg'),P0,.8,1.9),'p_'+n,66)
for n in('grass_ground2y','ground_leaves','grass_rocky','ground_ferns','ground_white'):kb['q_'+n]=sale(como(op(T+n+'_d.jpg'),P0,.8,1.9),'q_'+n,66)
for n in('mntn_white','mntn_yellow2','mntn_forest','adesert_stone'):kb['r_'+n]=sale(como(op(T+n+'_d.jpg'),R0,.6,1.25),'r_'+n,72)
for n in('stones_brown','stones_gray','ground_mud','desert_mud'):kb['g_'+n]=sale(como(op(T+n+'_d.jpg'),G0,.7,1.0),'g_'+n,72)
def nor(src,f,n=512):
    q=T+src+'_n.jpg'
    if not os.path.exists(q):print('falta',src);return
    a=op(q,n)*2-1;a/=np.linalg.norm(a,axis=2,keepdims=True)+1e-6;kb[f]=sale(a*.5+.5,f,82)
for a,b in(('savanna_yellow','n_pasto'),('grass_rocky','n_monte'),('ground_ferns','n_helecho'),('jungle_stone','n_blanca'),('adesert_stone','n_colorada'),('mntn_canyon','n_laja'),('stones_gray','n_piedras'),('ground_mud','n_barro'),('snow_bumpy','n_nieve'),('ground_dry','n_seca')):nor(a,b)
# asfalto: sin las rajas grandes, que se repetirian
a=op(BA+'/meshes/TrafficCone/asphalt_02_diff_1k.jpg');a=a[256:768,260:772];w=np.minimum(1,np.minimum(np.arange(512),np.arange(512)[::-1])/90.)
b=np.roll(a,(256,256),(0,1));k=(w[:,None]*w[None,:])[...,None];k=k*k*(3-2*k);a=a*k+b*(1-k);g=a.mean(2);g=g/np.asarray(Image.fromarray((g*255).astype('u1')).filter(ImageFilter.GaussianBlur(40)),float)*255;kb['asfalto']=sale(np.repeat((.5+(g-1)*1.6)[...,None],3,2),'asfalto',80)
# ramas: color corrido por debajo del recorte para que no queden bordes oscuros
def rama(f,n,gira=0,t=512,br=1.0,sat=1.0,hue=None):
    im=Image.open(f).convert('RGBA');bb=im.getchannel('A').point(lambda v:255*(v>60)).getbbox();x0,y0,x1,y1=bb;L=max(x1-x0,y1-y0);c=(x0+x1)//2;q=Image.new('RGBA',(L,L));q.paste(im.crop(bb),((L-(x1-x0))//2,L-(y1-y0)));im=q.resize((t,t),Image.LANCZOS);a=np.asarray(im,float)/255;c=a[...,:3];al=a[...,3:];ac=c*al;w=al.copy();cc,ww=ac,w
    for r in(2,6,18,60):
        F=lambda z:np.stack([np.asarray(Image.fromarray((np.clip(z[...,i],0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),float)/255 for i in range(z.shape[2])],2);cc=cc+F(ac)*.02/r;ww=ww+F(w)*.02/r
    c=cc/np.maximum(ww,1e-6);m=c.mean(2,keepdims=True);c=m+(c-m)*sat
    if hue is not None:c=m*np.array(hue)+(c-m*np.array(hue))*.45
    al=np.clip((al-.12)/.6,0,1);im=Image.fromarray((np.clip(np.concatenate([c*br,al],2),0,1)*255).astype('u1'),'RGBA');im.save(O+n+'.webp',quality=80,method=6,exact=True);kb[n]=os.path.getsize(O+n+'.webp')//1024;print(n,'medio',(c*al).sum((0,1))/al.sum(),'cubre %.2f'%al.mean())
rama(TW+'twig33g1.png','h_acacia',br=1.42,sat=.85);rama(TW+'twig21g1.png','h_redonda');rama(TW+'twig26_1g.png','h_arce');rama(EZ+'/src/lib/assets/leaves/oak_color.png','h_roble');rama(EZ+'/src/lib/assets/leaves/ash_color.png','h_fresno');rama(EZ+'/src/lib/assets/leaves/pine_color.png','h_pino')
for n,f in(('birch','c_abedul'),('oak','c_roble'),('pine','c_pino'),('willow','c_sauce')):
    im=Image.open(EZ+f'/src/lib/assets/bark/{n}_color_1k.jpg').convert('RGB').resize((512,512),Image.LANCZOS);im.save(O+f+'.webp',quality=74,method=6);kb[f]=os.path.getsize(O+f+'.webp')//1024
print(kb,sum(kb.values()),'KB')
