"""De grabaciones CC0 de Freesound (carpeta con id.mp3) a vueltas parejas por regimen, acelerando y soltando.
python3 tools/grabaciones.py carpeta [fuente...]  ->  src/data/motores/<fuente>.mp3 + indice.json"""
import sys,os,json,subprocess,numpy as np
from concurrent.futures import ProcessPoolExecutor as P
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from pista import lee,pista,SR
# fuente: tomas [(id, desde, hasta, Hz min, Hz max, orden de la linea, armonicos, salto)], si la toma va acelerando (s), soltando (b) o las dos (a, segun suba o baje)
# dos numeros mas al final: la toma solo se usa entre esas revoluciones y se acerca al timbre de la primera
VIN=lambda a,b:('472610',0,36,20,170,2,(1,2,3,4),4,'a',a,b)
F={'frs':[('183654',5,22.6,70,260,2,(1,2,3,4),1,'s'),('183654',22.7,26,60,260,2,(1,2,3),5,'b'),('369797',0,21,18,170,2,(1,2,3,4,5),6,'a',500,1900)],
 'bordo':[('141459',10,55,60,240,2,(1,2,3),6,'a'),('141267',18,60,60,300,2,(1,2,3),6,'a'),VIN(700,1600)],
 'seis':[('496171',2,32,60,440,3,(1,2,3),6,'a')],
 'mini':[('669623',0,54,55,230,2,(1,2,3),6,'a'),VIN(700,1500)],
 'boxer':[('369797',0,21,18,170,2,(1,2,3,4,5),6,'a'),('273334',4,30,18,170,2,(1,2,3,4,5),6,'a')],
 'cuatroa':[('243634',19,45,70,300,2,(1,2,3),6,'a'),('509627',0,None,200,320,4,(1,2,3),2,'s',3000,5000),VIN(700,2600)],
 'agudo':[('243634',19,45,70,300,2,(1,2,3),6,'a'),VIN(700,2600)],
 'plano':[('675268',0,12,90,400,3,(1,2,3),4,'a'),('808983',10,60,20,130,2,(1,2,3,4,5),6,'a',500,1600)],
 'sport':[('457560',.5,12.5,60,340,3,(1,2,3),6,'a'),('112075',1,16,80,200,5,(1,2,3),3,'b',700,2000)],
 'ocho':[('339703',0,14,100,270,2,(1,2,3),6,'a'),('112075',1,16,80,200,5,(1,2,3),3,'a',700,1700),VIN(1700,3600)],
 'turbo':[('540179',1.7,15,60,240,2,(1,2,3),6,'a'),VIN(700,2900)],
 'escarabajo':[('331707',18,48,28,130,2,(2,3,4,5,6),3,'a'),('808983',10,60,20,130,2,(1,2,3,4,5),6,'a',500,1300)]}
ON=[1000,1700,2400,3100,3900,4800,5700,6600,7600];OF=[1000,1900,2900,4000,5200,6500]
def suave(y,w):
    n=len(y);N=1<<int(np.ceil(np.log2(n+w)));k=np.hanning(w);return np.maximum(0,np.fft.irfft(np.fft.rfft(y,N)*np.fft.rfft(k/k.sum(),N),N)[w//2:w//2+n])
def env(X,f,an):
    E=np.abs(X)**2;g=np.linspace(0,14000,561);c=np.concatenate([[0],np.cumsum(E)]);d=f[1];o=[]
    for q in g:
        w=an*(.8+q/2500);a=int(max(0,(q-w)/d));b=int(min(len(E),(q+w)/d+1));o.append((c[b]-c[a])/max(1,b-a))
    return g,np.sqrt(o)
def trozo(T,p,mod,anc):
    """el pedazo mas largo cerca de p, ya estirado a revoluciones fijas"""
    B=None
    for x,t,rp,ok,_e in T[mod]:
        for tol in(.05,.09,.15,.24):
            m=(np.abs(np.log(rp/p))<tol)&ok;i=0;best=None
            while i<len(m):
                if m[i]:
                    j=i
                    while j<len(m) and m[j]:j+=1
                    L=t[j-1]-t[i]
                    if best is None or L>best[0]:best=(L,i,j)
                    i=j
                else:i+=1
            if best and best[0]>anc*(1 if tol<.2 else .45):
                q=(min(best[0],2.4)/2.4)-tol*2.2
                if B is None or q>B[0]:B=(q,x,t,rp,best[1],best[2],tol,_e)
                break
    if B is None:return None
    _,x,t,rp,i,j,tol,ee=B
    if t[j-1]-t[i]>2.6:
        k=i+int(np.argmin([abs(np.log(rp[a:a+200]/p)).mean() for a in range(i,max(i+1,j-215),10)]))*10;i,j=k,min(j,k+215)
    tt=t[i:j];ph=np.concatenate([[0],np.cumsum((rp[i:j-1]+rp[i+1:j])/2/p*np.diff(tt))]);n=int(ph[-1]*SR);tn=np.interp(np.arange(n)/SR,ph,tt)*SR;a=tn.astype(int);a=np.clip(a,1,len(x)-3);u=tn-a
    c=[x[a-1],x[a],x[a+1],x[a+2]];y=c[1]+.5*u*(c[2]-c[0]+u*(2*c[0]-5*c[1]+4*c[2]-c[3]+u*(3*(c[1]-c[2])+c[3]-c[0])))
    w=int(.25*SR);r=np.sqrt(suave(np.pad(y*y,w//2,'reflect'),w)[w//2:w//2+len(y)])+1e-5;y=y/r;return y,ee,1.
def cerca(T,p,mod):
    r=trozo(T,p,mod,.35)
    if r:return r
    # no hay de ese regimen: el mas parecido, corrido, con el cuerpo del escape en su lugar
    c=[]
    for k in range(1,34):
        for s in(1,-1):
            q=p*1.04**(k*s);r=trozo(T,q,mod,.35)
            if r:c.append((min(len(r[0])/SR,.7)*1.1-k*.045,q,r[0],r[1]))
    if not c:return None
    c.sort(key=lambda w:-w[0]);k,q,y,ee=c[0];f=p/q;n=int(len(y)/f);z=np.interp(np.arange(n)*f,np.arange(len(y)),y);X=np.fft.rfft(z);fr=np.fft.rfftfreq(n,1/SR);g,E=env(X,fr,max(60,p/30*.8));e=np.interp(fr,g,E)+E.max()*.004;e2=np.interp(fr*f**.7,g,E)+E.max()*.004;return np.fft.irfft(X*np.clip(e2/e,.12,6),n),ee,f
def aire(v,p,z):
    """si la grabacion no trae agudos, el soplido del escape late con cada explosion"""
    n=len(v);fr=np.fft.rfftfreq(n,1/SR);X=np.fft.rfft(v);b=(fr>2500)&(fr<9000);hay=np.sqrt(2*(np.abs(X[b])**2).sum())/n;falta=max(0,.07+.03*p/7000-hay)
    if falta<.01:return v
    am=np.maximum(v,0);w=int(SR*.002);am=np.fft.irfft(np.fft.rfft(am)*np.exp(-(fr/220)**2),n);am=np.maximum(am,0)+.15;q=np.fft.rfft(z.standard_normal(n))*np.exp(-.5*((fr-3600)/2300)**2);q=np.fft.irfft(q,n)*am;return v+q/np.sqrt((q*q).mean())*falta
def vuelta(y,p,dur,z):
    """arma la vuelta con pedazos que empiezan siempre en el mismo punto del ciclo"""
    T=120/p*SR;m=int(.035*SR);K=max(4,round(dur*SR/T));L=int(round(K*T));o=np.zeros(L+m);pos=0;ult=-1
    nmax=int((len(y)-m*2)/T)
    while pos<L:
        lar=max(2,round(z.uniform(.22,.5)*SR/T));lar=min(lar,max(1,nmax-1),round((L-pos)/T) or 1);tope=max(0,nmax-lar)
        a=0
        for _ in range(8):
            a=int(z.integers(0,tope+1))
            if abs(a-ult)>1:break
        ult=a+lar;A=int(round(a*T));n=int(round(lar*T))
        # afina el enganche mirando lo que ya esta puesto
        if pos and m:
            R=int(T*.10);ref=o[pos:pos+m];b=-1e9;bi=A
            for s in range(max(0,A-R),min(len(y)-n-m,A+R),6):
                v=float(np.dot(ref,y[s:s+m]))
                if v>b:b,bi=v,s
            A=bi
        n=min(n,L-pos);g=y[A:A+n+m].copy()
        if len(g)<n+m:g=np.pad(g,(0,n+m-len(g)))
        k=.5-.5*np.cos(np.pi*np.arange(m)/m);
        if pos:g[:m]*=k
        else:g[:m]*=k
        g[-m:]*=1-k;o[pos:pos+n+m]+=g;pos+=n
    o[:m]+=o[L:L+m];return o[:L]
def hace(n,D):
    T={'s':[],'b':[]};z=np.random.default_rng(7)
    for u,(i,a,b,lo,hi,od,ar,sa,md,*lim) in enumerate(F[n]):
        x=lee(f'{D}/{i}.mp3',a,b);x=x/(np.abs(x).max()+1e-9);t,f=pista(x,lo,hi,ar,sa);rp=f*60/od;s=np.gradient(np.convolve(np.pad(rp,8,'edge'),np.ones(17)/17,'valid'),t)
        e=np.sqrt(suave(x*x,8192))[(t*SR).astype(int)];vi=e>np.median(e)*.18
        if lim:vi&=(rp>lim[0])&(rp<lim[1])
        pk=np.abs(s)/rp<2.6
        if md in'sa':T['s'].append((x,t,rp,vi&pk&((s>-rp*.05) if md=='a' else True),u))
        if md in'ba':T['b'].append((x,t,rp,vi&pk&((s<-rp*.06) if md=='a' else True),u))
    C=[];inf=[];Q=[]
    for p in ON[3:7]:
        r=cerca(T,p,'s')
        if r and not r[1]:X=np.fft.rfft(r[0]);g,E=env(X,np.fft.rfftfreq(len(r[0]),1/SR),150);Q.append(E/np.sqrt((E**2).mean()))
    Em=np.mean(Q,0) if Q else None
    # los oscuros se acercan un poco al brillo de un escape abierto
    if Em is not None:
        g=np.linspace(0,14000,561);q=np.maximum(g,60);ab=(q/300)**-.45*np.where(q>1500,(q/1500)**-1.5,1);ab/=np.sqrt((ab**2).mean());Em=np.exp(.4*np.log(Em+1e-3)+.6*np.log(ab+1e-3))
    for mod,R in(('s',ON),('b',OF)):
        for p in R:
            r=cerca(T,p,mod)
            if r is None:inf.append(f'{mod}{p}:-');continue
            y,u,f=r;X=np.fft.rfft(y);fr=np.fft.rfftfreq(len(y),1/SR);X*=np.where(fr<28,0,1);g,E=env(X,fr,150);E/=np.sqrt((E**2).mean());
            if Em is not None:X*=np.clip((np.interp(fr,g,Em)+.004)/(np.interp(fr,g,E)+.004),.12,8)**(.85 if u else .7)
            y=np.fft.irfft(X,len(y));v=vuelta(y,p,1.5 if mod=='s' else 1.2,z);v=v/np.sqrt(np.mean(v*v)+1e-12);v=aire(v,p,z);v=np.tanh(v*.42)/.42;v=v/np.sqrt(np.mean(v*v))*.16;C.append((mod,p,v));inf.append(f'{mod}{p}:{len(y)/SR:.1f}s'+(f'x{f:.2f}' if f!=1 else '')+('*' if u else ''))
    pad=int(.12*SR);S=[np.zeros(SR//20)];I=[];o=SR//20
    for mod,p,v in C:
        g=np.concatenate([v[-pad:],v,v[:pad]]);I.append([1 if mod=='s' else 0,p,round((o+pad)/SR,5),round(len(v)/SR,6)]);S.append(g);o+=len(g)
    w=np.clip(np.concatenate(S+[np.zeros(SR//10)]),-1,1);os.makedirs('src/data/motores',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-map_metadata','-1','-c:a','libmp3lame','-b:a','112k',f'src/data/motores/{n}.mp3'],input=w.astype('<f4').tobytes());return n,I,' '.join(inf)
if __name__=='__main__':
    D=sys.argv[1];L=sys.argv[2:] or list(F);J='src/data/motores/indice.json';K=json.load(open(J)) if os.path.exists(J) else {}
    with P(4) as e:
        for n,I,s in e.map(hace,L,[D]*len(L)):K[n]=I;print(n,os.path.getsize(f'src/data/motores/{n}.mp3')//1024,'KB',s)
    json.dump(K,open(J,'w'),separators=(',',':'))
