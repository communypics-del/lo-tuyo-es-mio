"""Convierte grabaciones reales de motor (TORCS y VDrift) en vueltas perfectas a 8 regimenes.
Se separa el escape (envolvente del espectro) de las explosiones; se cambian las revoluciones y se vuelve a pasar por el mismo escape: no suena a ardilla.
python3 tools/motores.py carpeta_torcs carpeta_vdrift [auto...]"""
import numpy as np,wave,struct,sys,os
from multiprocessing import Pool
TO,VD=sys.argv[1],sys.argv[2];SR=24000;PTS=[900,1500,2300,3200,4200,5400,6700,7900]
M7=[(1081,'1k'),(2198,'2k'),(2927,'3k'),(3846,'4k'),(4979,'5k'),(5600,'6k'),(6637,'7k')]
# auto: archivo, ms del ciclo de 720 grados, brillo, aspereza, grave
F={'zonda':('lotus',36.5,1.0,.5,1.),'puma':('944',28.65,1.1,.6,1.),'chamame':('impreza2002_engine',28.6,1.0,.7,1.25),'tero':('206_engine',26.3,1.2,.5,1.),'hornero':('corolla1400hi2',22.7,1.5,.6,.9),
 'bolita':('alpha-romeo',29.9,1.4,.5,.8),'vinchuca':('porsche_engine',40.4,1.4,.5,1.),'vinchucak':('935',25.4,1.2,.6,1.),'torcaza':('M7',0,1.0,.4,1.),'torcaza2':('M7',0,1.5,.9,1.1),'yaguar':('M3',40.5,1.2,.4,1.1),
 'zorro':('evo7_engine',24.4,1.2,.7,1.1),'sky34':('350Z',20.9,1.3,.6,1.2),'calandria':('evo7_engine_f',24.4,1.3,.5,1.),'huron':('xj220',48.9,1.1,.5,1.),'tijereta':('XS',33.3,1.1,.7,1.),'carancho':('engine-1',27.1,1.2,.8,1.1),
 'benteveo':('CO',24.9,1.0,.5,1.1),'centella':('ferrarif355',23.0,1.4,.5,.95),'arana':('lamborghinidiablo',41.29,1.3,.5,1.05)}
def lee(f):
    w=wave.open(f);n=w.getnchannels();b=w.readframes(w.getnframes());a=np.frombuffer(b,'<i2').astype(float)/32768 if w.getsampwidth()==2 else (np.frombuffer(b,'u1').astype(float)-128)/128
    x=a.reshape(-1,n).mean(1);return x-x.mean(),w.getframerate()
def ciclo(x,sr,ms):
    N=2**int(np.ceil(np.log2(2*len(x))));r=np.fft.irfft(abs(np.fft.rfft(x,N))**2);a,b=int(sr*ms*.97/1000),int(sr*ms*1.03/1000);b=min(b,len(x)-8);i=a+np.argmax(r[a:b]/(1-np.arange(a,b)/len(x)*.98));return i if a<i<b-1 else int(sr*ms/1000)
def env(x,sr,an):
    """envolvente suave del espectro, en una grilla de 0 a 12 kHz"""
    N=1<<15;w=np.hanning(min(len(x),N));P=np.zeros(N//2+1);h=max(1,len(w)//2)
    for o in range(0,max(1,len(x)-len(w)+1),h):P+=abs(np.fft.rfft(x[o:o+len(w)]*w,N))**2
    f=np.fft.rfftfreq(N,1/sr);g=np.linspace(0,12000,1201);E=np.array([np.sqrt((P*(k:=np.exp(-.5*((f-c)/(an*(.7+c/2500)))**2))).sum()/k.sum()) for c in g]);return g,E/E.max()
def costura(x,sr,T):
    """vuelta sin corte: ciclos enteros y fundido de un ciclo"""
    n=len(x)//T
    if n<3:n=2
    L=(n-1)*T;y=x[:L].copy();m=min(T,len(x)-L);k=np.linspace(0,1,m);y[:m]=x[:m]*np.sqrt(k)+x[L:L+m]*np.sqrt(1-k);return y
def arma(x,sr,T,rp0,rp,br,asp,gr,E0,z,lope=0,E1=None):
    y=costura(x,sr,T);r=rp/rp0;nc=round(len(y)/T);Tn=SR*120/rp;K=max(int(np.ceil(.62*SR/Tn)),4)
    # ciclos de la grabacion, repetidos en otro orden si hace falta, siempre enganchando ciclo con ciclo
    L=int(round(K*Tn));cz=int(round(Tn));M=L+cz;pos=np.arange(M)/L*K;st=z.integers(0,nc);ph=(pos+st)%nc*T;i=ph.astype(int);fr=ph-i;c=lambda j:y[j%len(y)];s=c(i)*(1-fr)+c(i+1)*fr
    if lope:s=s*(1-lope*(1-min(1,rp/4600))*(.5-.5*np.cos(2*np.pi*pos))**2)
    k=np.linspace(0,1,cz);s=np.r_[s[:cz]*np.sqrt(k)+s[L:]*np.sqrt(1-k),s[cz:L]]
    X=np.fft.rfft(s);f=np.fft.rfftfreq(L,1/SR);g,E=E0;e=np.interp(f/r,g,E)+.004;X=X/e
    e2=np.interp(f/r**.28,g,E) if E1 is None else np.interp(f/(rp/3800)**.28,g,E1)+.0015;lo=.55+.45*min(1,rp/5200)
    X*=e2*(1+(br*lo)*np.clip(f/1800,0,2.2)**1.1)*np.where(f<160,gr*(1.25-.25*min(1,rp/5000)),1)*np.where(f<35,0,1)*np.where(f>10500,0,1)
    s=np.fft.irfft(X,L);s/=np.sqrt((s**2).mean())+1e-9
    # lo que la grabacion no trae arriba: aire del escape que sopla con cada explosion
    am=np.convolve(np.tile(np.maximum(s,0),3),np.hanning(max(8,int(SR*.0012))),'same')[L:2*L];am/=am.mean();no=np.fft.rfft(z.standard_normal(L));no*=np.exp(-.5*((f-2600)/1900)**2);no=np.fft.irfft(no,L);no/=no.std()
    s=np.tanh(s*(.55+.35*asp))/(.55+.35*asp)+no*am*.045*asp*(.6+.6*rp/6000);return s/np.sqrt((s**2).mean())*.17
def hace(a):
    n,ms,br,asp,gr=F[a];z=np.random.default_rng(len(a)*7+ord(a[0]));out=[]
    if n=='M7':src=[(lee(f'{VD}/M7/sounds/{k}behind.wav'),rp,60000/rp) for rp,k in M7]
    else:
        f=f'{TO}/{n}.wav';f=f if os.path.exists(f) else f'{VD}/{n}/engine.wav';d=lee(f);src=[(d,120000/ms,ms)]
    S=[]
    for (x,sr),rp,t in src:T=ciclo(x,sr,t);S.append((x,sr,T,rp if n=='M7' else 120*sr/T,env(x,sr,max(70,(rp/30)*.9))))
    E1=np.mean([q[4][1] for q in S],0) if n=='M7' else None;lope=.75 if a=='torcaza2' else 0
    for p in PTS:
        q=min(S,key=lambda s:abs(np.log(s[3]/p)));x,sr,T,rp,E0=q
        if n=='M7':T*=2 if len(x)>4*T else 1
        out.append(arma(x,sr,T,rp*(1 if n!='M7' or T==ciclo(x,sr,60000/rp) else 1),p,br,asp,gr,E0,z,lope,E1) if n!='M7' else arma(x,sr,T,120*sr/T if T>ciclo(x,sr,60000/rp) else 60*sr/T,p,br,asp,gr,E0,z,lope,E1))
    b=struct.pack('<I',len(PTS))+b''.join(struct.pack('<II',p,len(o)) for p,o in zip(PTS,out))+b''.join((np.clip(o,-1,1)*32767).astype('<i2').tobytes() for o in out)
    open(f'src/data/motores/{a}.mot','wb').write(b);pico=max(abs(o).max() for o in out);return f'{a} {n} {120*S[0][1]/S[0][2]:.0f} rpm, {len(b)//1024} KB, pico {pico:.2f}'
if __name__=='__main__':
    with Pool(4) as P:print('\n'.join(P.map(hace,sys.argv[3:] or list(F))))
