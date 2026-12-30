"""sigue la linea mas fuerte del motor en una grabacion (armonicos + camino de menor costo)"""
import numpy as np,subprocess
SR=44100
def lee(p,a=0,b=None):
    c=['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(b-a)] if b else [])+['-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,'<f4').astype(float)
def pista(x,lo,hi,arm=(1,2,3),salto=6,N=8192,dec=4):
    """f(t) en Hz de la linea que vive entre lo y hi; salto: cuantos pasos de 1% puede moverse por cuadro de 12 ms"""
    y=np.convolve(x,np.hanning(dec*4)/np.hanning(dec*4).sum(),'same')[::dec];sr=SR/dec;n=N//dec;h=int(sr*.012);W=np.hanning(n);M=max(1,(len(y)-n)//h)
    S=np.array([np.abs(np.fft.rfft(y[i*h:i*h+n]*W,4*n)) for i in range(M)]);S=np.log(S+1e-5);S-=np.median(S,1,keepdims=True)
    F=lo*1.01**np.arange(int(np.log(hi/lo)/np.log(1.01))+1);C=0
    for k,a in enumerate(arm):
        b=np.clip(F*a*4*n/sr,0,S.shape[1]-2);i=b.astype(int);C=C+np.maximum(0,S[:,i]*(1-b+i)+S[:,i+1]*(b-i))/(1+.4*k)
    P=np.zeros_like(C);D=C[0].copy();B=np.zeros(C.shape,int);K=np.arange(-salto,salto+1);pen=.10*np.abs(K)
    for t in range(1,M):
        Q=np.stack([np.roll(D,k)-p for k,p in zip(K,pen)])
        for j,k in enumerate(K):
            if k>0:Q[j,:k]=-1e9
            if k<0:Q[j,k:]=-1e9
        j=Q.argmax(0);B[t]=np.arange(len(F))-K[j];D=Q.max(0)+C[t]
    s=int(D.argmax());o=[s]
    for t in range(M-1,0,-1):s=B[t][s];o.append(s)
    f=F[np.array(o[::-1])];f=np.convolve(np.pad(f,4,'edge'),np.hanning(9)/np.hanning(9).sum(),'valid');t=(np.arange(M)*h+n/2)/sr;return t,f
