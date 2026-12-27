import sys;sys.path.insert(0,'.')
import numpy as np,mh;from t1 import rend
z=np.load('../models/cuerpo.npz');F,M=z['F'],z['M'];D=dict(zip(z['names'],z['D']))
b=[f for f,g in zip(mh.F,mh.G) if g in('body','helper-l-eye','helper-r-eye')]
C=F+.9*D['chi']+.8*D['waisthi']+.9*D['hiphi']
T='/tmp/isla/'
rend([(F,b,-14,0),(C,b,-5,0),(C,b,3,1.57),(M,b,11,0)],T+'bl_b2.png',res=(1700,800),scale=38)
h=[f for f in b if min(F[f][:,1])>4.6]
up=lambda v:v-np.array([0,6.7,0])
B=lambda v,**k:up(v+sum(w*D['e_'+n] for n,w in k.items()))
rend([(up(F),h,-6,0),(up(F),h,-3.6,.6),(up(F),h,-1.4,1.57),(B(F,blink=1),h,1,0),(B(F,smile=1),h,3.4,0),(up(M),h,6,0)],T+'bl_b3.png',res=(1700,430),scale=14.5)
