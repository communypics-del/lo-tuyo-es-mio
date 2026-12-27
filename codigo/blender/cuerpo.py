"""Arma el cuerpo base del juego: formas, controles, huesos y pesos. Guarda models/cuerpo.npz y gente.bin"""
import bpy,numpy as np,json,sys;sys.path.insert(0,'.')
import mh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
T=mh.target;W=json.load(open(mh.D+'rigs/standard/weights.game_engine.json'))['weights']
GR={}
for f,g in zip(mh.F,mh.G):GR.setdefault(g,set()).update(f)
IDX={g:np.array(sorted(s)) for g,s in GR.items()}
def ex(d):return sum((k*T(n) for n,k in d.items()),np.zeros((19158,3)))
both=lambda n,k=1.:{f'{s}-{n}':k for s in'lr'}
pre=lambda p,d:{p+'/'+k:v for k,v in d.items()}
# ---------- estilo: ojos grandes, nariz y boca chicas, mandibula fina
STY={**pre('eyes',both('eye-height2-incr',.5)),'nose/nose-scale-depth-decr':.6,'nose/nose-scale-horiz-decr':.45,'nose/nose-scale-vert-decr':.35,'nose/nose-point-up':.35,'nose/nose-volume-decr':.4,'nose/nose-hump-decr':.3,
 'mouth/mouth-scale-horiz-decr':.45,'mouth/mouth-trans-up':.15,'head/head-oval':.35,'chin/chin-width-decr':.25,**pre('cheek',both('cheek-volume-incr',.25)),'head/head-scale-horiz-incr':.25}
def eyes(v,k,ky):# agranda parpados y globo alrededor de cada ojo
    d=np.zeros_like(v)
    for s,g in((1,'helper-l-eye'),(-1,'helper-r-eye')):
        c=v[IDX[g]].mean(0);q=v-c;r=np.sqrt((q[:,0]/.20)**2+(q[:,1]/.13)**2);x=v[:,0]*s
        f=np.where(r<1,1,np.exp(-((r-1)/1.15)**2))*np.exp(-(np.maximum(0,np.abs(q[:,2])-.25)/.30)**2)*np.clip(x/.12,0,1)**.7
        t=np.clip(x/.24,0,1);t=t*t*(3-2*t);g2=np.where(q[:,0]*s<0,t,1)
        d[:,0]+=(q[:,0]*k*g2+s*.035*k/.4*t)*f;d[:,1]+=q[:,1]*ky*f*(.25+.75*t)
    return d
def base(sex,**k):return mh.body(sex,**k)
BF=dict(weight=.47,muscle=.5,cup=.5,firm=.85,prop=.8);BM=dict(weight=.5,muscle=.62,prop=.75)
F0=base('female',**BF);M0=base('male',**BM)
NB=[set() for _ in range(19158)]
for f,g in zip(mh.F,mh.G):
    if g=='body':
        for a,b in zip(f,f[1:]+f[:1]):NB[a].add(b);NB[b].add(a)
def style(v,k,ky):
    v=v+ex(STY);v=v+eyes(v,k,ky)
    # alisa el pomulo, la sien y la ceja alrededor del parpado
    m=np.zeros(19158)
    for s,g in((1,'helper-l-eye'),(-1,'helper-r-eye')):
        c=v[IDX[g]].mean(0);q=v-c;r=np.sqrt((q[:,0]/.215)**2+(q[:,1]/.155)**2);x=v[:,0]*s
        m=np.maximum(m,np.clip((r-1.25)/.5,0,1)*np.clip((4.6-r)/1.2,0,1)*np.clip((x-.13)/.10,0,1)*(q[:,2]>-.55)*np.clip((q[:,1]+.62)/.2,0,1))
    R=[i for i in np.nonzero(m>.01)[0] if NB[i]]
    L=[np.array(list(NB[i])) for i in R]
    for _ in range(28):
        n=np.array([v[l].mean(0) for l in L]);v[R]+=(m[R]*.55)[:,None]*(n-v[R])
    return v
LEG=ex({'legs/upperlegs-height-incr':.35,'legs/lowerlegs-height-incr':.45})
F1=style(F0,.46,.86)+ex({'mouth/mouth-lowerlip-volume-incr':.05,'mouth/mouth-scale-horiz-decr':.25,'mouth/mouth-scale-vert-decr':.55,'mouth/mouth-lowerlip-height-decr':.35,'mouth/mouth-upperlip-height-decr':.3,'chin/chin-height-decr':.3,'chin/chin-width-decr':.35,'head/head-scale-vert-decr':.25,'nose/nose-scale-horiz-decr':.25,'legs/measure-calf-circ-decr':.45,'feet/measure-ankle-circ-decr':.5,'legs/measure-knee-circ-decr':.35,'arms/measure-upperarm-circ-decr':.2})+LEG;M1=style(M0,.30,.46)+LEG
D={}# control -> delta
for sex,B,b in(('f',F0,BF),('m',M0,BM)):
    S={'f':'female','m':'male'}[sex]
    for n,kw in(('wlo',dict(weight=.12)),('whi',dict(weight=.95)),('mlo',dict(muscle=.12)),('mhi',dict(muscle=.98))):D[sex+n]=base(S,**{**b,**kw})-B
D['clo']=base('female',**{**BF,'cup':.05})-F0;D['chi']=base('female',**{**BF,'cup':.92})-F0
t=pre
D['waistlo']=ex({'torso/measure-waist-circ-incr':.5});D['waisthi']=ex({'torso/measure-waist-circ-decr':.75})
D['hiplo']=ex({'torso/measure-hips-circ-decr':.6});D['hiphi']=ex({'torso/measure-hips-circ-incr':.55,'buttocks/buttocks-volume-incr':.35,'legs/measure-thigh-circ-incr':.45})
D['shlo']=ex({'torso/measure-shoulder-dist-decr':.7});D['shhi']=ex({'torso/measure-shoulder-dist-incr':.8})
D['leglo']=ex({'legs/upperlegs-height-decr':.5,'legs/lowerlegs-height-decr':.5});D['leghi']=ex({'legs/upperlegs-height-incr':.5,'legs/lowerlegs-height-incr':.5})
D['jawlo']=ex({'chin/chin-width-decr':.7,'chin/chin-triangle':.5,**t('cheek',both('cheek-volume-decr',.2))});D['jawhi']=ex({'chin/chin-width-incr':.9,'chin/chin-bones-incr':.8,'head/head-square':.4})
D['chinlo']=ex({'chin/chin-height-decr':.6,'chin/chin-prominent-decr':.4});D['chinhi']=ex({'chin/chin-height-incr':.6,'chin/chin-prominent-incr':.5})
D['cheeklo']=ex(t('cheek',{**both('cheek-bones-decr',.6),**both('cheek-volume-decr',.7)}));D['cheekhi']=ex(t('cheek',{**both('cheek-bones-incr',.8),**both('cheek-volume-incr',.8)}))
D['noselo']=ex({'nose/nose-scale-depth-decr':.5,'nose/nose-scale-vert-decr':.4});D['nosehi']=ex({'nose/nose-scale-depth-incr':1.,'nose/nose-scale-vert-incr':.6,'nose/nose-hump-incr':.4})
D['nwlo']=ex({'nose/nose-scale-horiz-decr':.5});D['nwhi']=ex({'nose/nose-scale-horiz-incr':1.1,'nose/nose-volume-incr':.6})
import os
ear=[f[:-10] for f in os.listdir(mh.D+'targets/ears') if 'scale' in f]
D['earlo']=ex({'ears/'+n:.6 for n in ear if n.endswith('ear-scale-decr')});D['earhi']=ex({'ears/'+n:.8 for n in ear if n.endswith('ear-scale-incr')})
D['eyehi']=eyes(F1,.17,.24);D['eyelo']=-eyes(F1,.17,.24)
D['gaplo']=ex(t('eyes',both('eye-trans-in',.35)));D['gaphi']=ex(t('eyes',both('eye-trans-out',.35)))
D['liplo']=ex({'mouth/mouth-lowerlip-volume-decr':.6,'mouth/mouth-upperlip-volume-decr':.6,'mouth/mouth-scale-horiz-decr':.2});D['liphi']=ex({'mouth/mouth-lowerlip-volume-incr':.8,'mouth/mouth-upperlip-volume-incr':.8,'mouth/mouth-lowerlip-height-incr':.5,'mouth/mouth-upperlip-height-incr':.5,'mouth/mouth-scale-horiz-incr':.3})
D['old']=ex({'head/head-age-incr':.9,**t('eyes',both('eye-bag-incr',.6))})
U=lambda d:sum((k*np.mean([T(f'expression/units/{r}/{n}') for r in('caucasian','african','asian')],0) for n,k in d.items()),np.zeros((19158,3)))
lr=lambda n,k=1.:{n%'left':k,n%'right':k}
D['e_blink']=U(lr('eye-%s-closure',1.));D['e_squint']=U(lr('eye-%s-slit',.8));D['e_wide']=U(lr('eye-%s-opened-up',1.))
D['e_smile']=U({'mouth-corner-puller':.75,'mouth-retraction':.15});D['e_sad']=U({'mouth-depression':.8,**lr('eyebrows-%s-inner-up',.8)});D['e_open']=U({'mouth-open':.55});D['e_grit']=U({'mouth-part-later':.7,'mouth-retraction':.5});D['e_angry']=U({**lr('eyebrows-%s-down',.8),**lr('eyebrows-%s-inner-up',-1.35),'mouth-compression':.4})
# el parpadeo debe cerrar el ojo agrandado: se mide la apertura y se escala
BODY=IDX['body'];TI=IDX['helper-tights'];EL,ER=IDX['helper-l-eye'],IDX['helper-r-eye'];LA=np.concatenate([IDX[g] for g in IDX if 'eyelashes' in g]);TE=np.concatenate([IDX['helper-upper-teeth'],IDX['helper-lower-teeth']]);SK=IDX['helper-skirt']
D['e_open'][TE,2]-=.030 # al abrir la boca los dientes no asoman
print({k:len(v) for k,v in dict(body=BODY,tights=TI,eye=EL,lash=LA,teeth=TE).items()})
# ---------- maniqui liso: el torso del cuerpo sigue a la malla de ropa, sin detalle anatomico
WT=np.zeros((19158,8));names=['hips','spine','neck','head','sh','el','th','kn'];
BN=['hips','spine','neck','head','shL','shR','elL','elR','haL','haR','thL','thR','knL','knR','foL','foR'];BI={b:i for i,b in enumerate(BN)};WB=np.zeros((19158,16))
def add(n,bs):
    if n not in W:return
    for i,w in W[n]:
        for b,k in bs:WB[i,BI[b]]+=w*k
add('pelvis',[('hips',1)]);add('spine_01',[('hips',.5),('spine',.5)]);add('spine_02',[('spine',1)]);add('spine_03',[('spine',1)]);add('neck_01',[('neck',.75),('spine',.25)]);add('head',[('head',1)]);add('Root',[('hips',1)])
for s in'lr':
    S=s.upper();add('clavicle_'+s,[('spine',.82),('sh'+S,.18)]);add('upperarm_'+s,[('sh'+S,1)]);add('lowerarm_'+s,[('el'+S,1)]);add('hand_'+s,[('ha'+S,1)])
    for k in W:
        if k.endswith('_'+s) and k.split('_')[0] in('index','middle','ring','pinky','thumb'):add(k,[('ha'+S,1)])
    add('thigh_'+s,[('th'+S,1)]);add('calf_'+s,[('kn'+S,1)]);add('foot_'+s,[('fo'+S,1)]);add('ball_'+s,[('fo'+S,1)])
q=WB.sum(1);
for g,b in(('helper-l-eye','head'),('helper-r-eye','head'),('helper-upper-teeth','head'),('helper-lower-teeth','head')):WB[IDX[g]]=0;WB[IDX[g],BI['head']]=1
WB[LA]=0;WB[LA,BI['head']]=1
q=WB.sum(1,keepdims=True);WB=np.where(q>0,WB/np.maximum(q,1e-9),0)
tf=[f for f,g in zip(mh.F,mh.G) if g=='helper-tights'];tt=[(f[0],f[1],f[2]) for f in tf]+[(f[0],f[2],f[3]) for f in tf if len(f)>3]
tn=[set() for _ in range(19158)]
for f in tf:
    for a,b in zip(f,f[1:]+f[:1]):tn[a].add(b);tn[b].add(a)
def soft(d,it=5,ref=F1):
    d=d.copy();R=[i for i in TI if ref[i,2]>.75 and 2.2<ref[i,1]<4.3 and abs(ref[i,0])<1.7]
    for _ in range(it):
        n={i:d[list(tn[i])].mean(0) for i in R}
        for i in R:d[i]+=.5*(n[i]-d[i])
    return d
F1=soft(F1);D={k:(soft(v) if k in('clo','chi','fwhi','fwlo') else v) for k,v in D.items()}
bvh=BVHTree.FromPolygons([Vector(x) for x in F1],tt);
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
s=WB[:,0]+WB[:,1]*sm(4.9,4.55,F1[:,1])*sm(2.0,1.55,np.abs(F1[:,0]))+(WB[:,BI['thL']]+WB[:,BI['thR']])*sm(-2.4,-.9,F1[:,1]);s=np.clip(s,0,1);bd=np.zeros(19158,bool);bd[BODY]=1;s*=bd
# suavizar la mezcla
nb=[[] for _ in range(19158)]
for f in mh.F:
    for a,b in zip(f,f[1:]+f[:1]):nb[a].append(b);nb[b].append(a)
bind={}
for i in np.nonzero(s>.01)[0]:
    p,n,ti,di=bvh.find_nearest(Vector(F1[i]));a,b,c=tt[ti];M=np.array([F1[a],F1[b],F1[c]]).T
    uv,*_=np.linalg.lstsq(np.vstack([M,[1,1,1]]),np.append(np.array(p),1),rcond=None);bind[i]=(a,b,c,uv)
ii=np.array(list(bind));A=np.array([bind[i][:3] for i in ii]);Bc=np.array([bind[i][3] for i in ii]);si=s[ii][:,None]
def slick(d):
    d=d.copy();d[ii]=d[ii]*(1-si)+(d[A]*Bc[:,:,None]).sum(1)*si;return d
F2,M2=slick(F1),slick(M1);D={k:slick(v) for k,v in D.items()}
WB[ii]=WB[ii]*(1-si)+(WB[A]*Bc[:,:,None]).sum(1)*si
# dedos relajados: cada falange gira un poco hacia la palma
def dedos(v):
    v=v.copy()
    for s,sg in(('l',1),('r',-1)):
        L=lambda a:v[IDX[f'joint-{s}-{a}']].mean(0)
        wr=L('hand');pal=np.cross(L('finger-2-1')-wr,L('finger-5-1')-wr)*sg;pal/=np.linalg.norm(pal)
        md=L('finger-3-2')-L('finger-3-1');md/=np.linalg.norm(md)
        for f,nm in((2,'index'),(4,'ring'),(5,'pinky')):# junta los dedos
            a=L(f'finger-{f}-1');d=L(f'finger-{f}-2')-a;d/=np.linalg.norm(d);d2=d-pal*(d@pal);m2=md-pal*(md@pal);d2/=np.linalg.norm(d2);m2/=np.linalg.norm(m2);c=np.cross(d2,m2)@pal;t=np.arcsin(np.clip(c,-1,1))*.82;w=np.zeros(19158)
            for q in(1,2,3):
                for i,x in W.get(f'{nm}_0{q}_{s}',[]):w[i]+=x
            for q in range(2,5):w[IDX[f'joint-{s}-finger-{f}-{q}']]=1
            for i in np.nonzero(w>.01)[0]:
                r=v[i]-a;th=t*min(w[i],1);v[i]=a+r*np.cos(th)+np.cross(pal,r)*np.sin(th)+pal*(pal@r)*(1-np.cos(th))
        for f,nm,an in((2,'index',(.22,.30,.22)),(3,'middle',(.30,.36,.26)),(4,'ring',(.36,.40,.28)),(5,'pinky',(.42,.42,.28)),(1,'thumb',(.10,.15,.12))):
            for k in(3,2,1):
                a=L(f'finger-{f}-{k}');b=L(f'finger-{f}-{k+1}');d=(b-a)/np.linalg.norm(b-a);ax=np.cross(d,pal);
                if f==1:ax=np.cross(d,(L('finger-3-2')-a)/np.linalg.norm(L('finger-3-2')-a))
                ax/=np.linalg.norm(ax);t=an[k-1];w=np.zeros(19158)
                for q in range(k,4):
                    for i,x in W.get(f'{nm}_0{q}_{s}',[]):w[i]+=x
                for i in np.nonzero(w>.01)[0]:
                    r=v[i]-a;th=t*min(w[i],1);v[i]=a+r*np.cos(th)+np.cross(ax,r)*np.sin(th)+ax*(ax@r)*(1-np.cos(th))
                for q in range(k+1,5):
                    n=f'joint-{s}-finger-{f}-{q}'
                    if n in IDX:
                        for i in IDX[n]:r=v[i]-a;v[i]=a+r*np.cos(t)+np.cross(ax,r)*np.sin(t)+ax*(ax@r)*(1-np.cos(t))
    return v
print([k for k in W if 'index' in k],[k for k in IDX if 'finger-2' in k])
F2,M2=dedos(F2),dedos(M2)
# pestanas finas: la de abajo desaparece, la de arriba se acorta hacia el parpado
def pest(v):
    v=v.copy()
    for s,g in((1,'helper-l-eye'),(-1,'helper-r-eye')):
        c=v[IDX[g]].mean(0);side=[i for i in LA if v[i,0]*s>0];L=np.array(side);kd=[i for i in BODY if np.linalg.norm(v[i]-c)<.42];K=np.array(kd)
        for i in L:
            d=v[K]-v[i];n=v[K[np.argmin((d**2).sum(1))]];k=.0 if v[i,1]<c[1]+.02 else .30;v[i]=n+(v[i]-n)*k+np.array([0,.004,.006])
    return v
F2,M2=pest(F2),pest(M2)
for v in(F2,M2):# el globo ocular no asoma por el parpado
    for g in('helper-l-eye','helper-r-eye'):c=v[IDX[g]].mean(0);v[IDX[g]]=c+(v[IDX[g]]-c)*[.985,.985,.96]-[0,0,.012]
# parpadeo a medida
def lid(v,g):
    c=v[IDX[g]].mean(0);r=v[BODY];m=(np.abs(r[:,0]-c[0])<.12)&(np.abs(r[:,1]-c[1])<.5)&(r[:,2]>c[2]);u=r[m];return c,u
np.savez_compressed('../models/cuerpo.npz',F=F2,M=M2,names=np.array(list(D)),D=np.stack(list(D.values())).astype(np.float32),WB=WB,**{'i_'+k.replace('-','_'):v for k,v in IDX.items() if k.startswith('helper') or k=='body'})
J={}
for n,g in dict(hips='pelvis',spine='spine-3',neck='neck',head='head',shL='l-shoulder',shR='r-shoulder',elL='l-elbow',elR='r-elbow',haL='l-hand',haR='r-hand',thL='l-upper-leg',thR='r-upper-leg',knL='l-knee',knR='r-knee',foL='l-ankle',foR='r-ankle').items():J[n]=[int(x) for x in IDX['joint-'+g]]
json.dump(J,open('../models/joints.json','w'))
for n in J:print(n,F2[J[n]].mean(0).round(2),M2[J[n]].mean(0).round(2))
print('alto',F2[BODY][:,1].min(),F2[BODY][:,1].max(),M2[BODY][:,1].max())
