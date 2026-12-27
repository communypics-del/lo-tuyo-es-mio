"""Cuerpo base de MakeHuman (CC0) con numpy. Solo se usan formas de personas adultas (young = 25 anios en MakeHuman)."""
import numpy as np,gzip,json,functools,os
D=os.environ.get('MH','/tmp/isla/mh/src/src/mpfb/data/')
def load():
    V=[];VT=[];F=[];FT=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]];F.append([int(x[0])-1 for x in q]);FT.append([int(x[1])-1 for x in q]);G.append(g)
    return np.array(V),np.array(VT),F,FT,G
@functools.lru_cache(None)
def target(n):
    a=np.zeros((19158,3))
    for l in gzip.open(D+'targets/'+n+'.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#':a[int(p[0])]=[float(x) for x in p[1:]]
    return a
def tri(x,lo,mid,hi):# 0..1 -> pesos de tres formas
    return {lo:max(0,1-2*x),mid:1-abs(2*x-1),hi:max(0,2*x-1)}
def body(sex='female',muscle=.5,weight=.5,height=.5,prop=.75,cup=.5,firm=.7,race=(('caucasian',.5),('african',.25),('asian',.25)),extra={}):
    v=V0.copy()
    for r,w in race:v+=w*target(f'macrodetails/{r}-{sex}-young')
    M=tri(muscle,'minmuscle','averagemuscle','maxmuscle');W=tri(weight,'minweight','averageweight','maxweight')
    for m,a in M.items():
        for w,b in W.items():
            k=a*b
            if k<=0:continue
            v+=k*target(f'macrodetails/universal-{sex}-young-{m}-{w}')
            if height!=.5:v+=k*abs(2*height-1)*target(f'macrodetails/height/{sex}-young-{m}-{w}-'+('maxheight' if height>.5 else 'minheight'))
            if prop!=.5:v+=k*abs(2*prop-1)*target(f'macrodetails/proportions/{sex}-young-{m}-{w}-'+('ideal' if prop>.5 else 'uncommon')+'proportions')
            if sex=='female':
                for c,cw in tri(cup,'mincup','averagecup','maxcup').items():
                    for f,fw in tri(firm,'minfirmness','averagefirmness','maxfirmness').items():
                        if cw*fw>0 and not(c=='averagecup' and f=='averagefirmness'):v+=k*cw*fw*target(f'breast/female-young-{m}-{w}-{c}-{f}')
    for n,k in extra.items():v+=k*target(n)
    return v
V0,VT,F,FT,G=load()
