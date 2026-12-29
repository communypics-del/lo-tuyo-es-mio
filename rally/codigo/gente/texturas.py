from PIL import Image;import os,numpy as np
A='./gh/mhc/data/';D='../src/data/gente/';os.makedirs(D,exist_ok=True)
def g(o,n,s,q=82,al=False):
    i=Image.open(A+o).convert('RGBA' if al else 'RGB').resize((s,s),Image.LANCZOS)
    i.save(D+n+'.webp',quality=q,method=6);print(n,os.path.getsize(D+n+'.webp')//1024)
sk='skins/'
for n,f in dict(piel_h0='young_caucasian_male/young_lightskinned_male_diffuse',piel_h1='young_african_male/young_darkskinned_male_diffuse',piel_h2='young_asian_male/young_lightskinned_male_diffuse3',piel_h3='old_caucasian_male/old_lightskinned_male_diffuse',piel_m0='young_caucasian_female/young_lightskinned_female_diffuse',piel_m1='young_african_female/young_darkskinned_female_diffuse',piel_m2='young_asian_female/young_lightskinned_female_diffuse3',piel_m3='old_caucasian_female/old_lightskinned_female_diffuse').items():g(sk+f+'.png',n,1024,78)
g('eyes/materials/brown_eye.png','ojos',256);g('eyebrows/eyebrow001/eyebrow001.png','cejas_h',256,80,True);g('eyebrows/eyebrow006/eyebrow006.png','cejas_m',256,80,True)
for x in('short01','short02','short03','short04','bob01','long01','braid01','ponytail01'):g(f'hair/{x}/{x}_diffuse.png','pelo_'+x,512,80,True)
g('hair/afro01/afro_diffuse.png','pelo_afro01',512,80,True);g('clothes/shoes05/shoes05_diffuse.png','zapa',512)
# de la piel solo hacen falta cara, cuello y manos: el resto se pinta parejo
from PIL import ImageFilter
for s in'hm':
    for i in range(4):
        f=f'{D}piel_{s}{i}.webp';a=Image.open(f).convert('RGB');W,H=a.size;q=np.asarray(a);c=tuple(int(x) for x in np.median(q[int(.10*H):int(.20*H),int(.25*W):int(.5*W)].reshape(-1,3),0));m=Image.new('L',a.size,0)
        for x0,y0,x1,y1 in((0,.10,.635,.64),(0,.6,.27,1),(.44,.6,.635,.80),(0,.02,.25,.2),(.52,.02,.635,.2),(.965,.70,1,1)):m.paste(255,(int(x0*W),int(y0*H),int(x1*W),int(y1*H)))
        a.paste(c,mask=m.filter(ImageFilter.GaussianBlur(6)));a.save(f,quality=80,method=6)
