# corta la grabacion profesional segun el guion: profesional.py audio.wav carpeta
import sys,subprocess,numpy as np,json,re
F,O=sys.argv[1:3];SR=44100;K=json.load(open('voz/guion.json'))
x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',F,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
w=SR//200;e=np.sqrt((x[:len(x)//w*w].reshape(-1,w)**2).mean(1));db=20*np.log10(e+1e-7);on=np.where(db>-42)[0];S=[];a=p=on[0]
for i in on[1:]:
    if i-p>int(sys.argv[3]) if len(sys.argv)>3 else i-p>16:S.append([a,p]);a=i
    p=i
S.append([a,p]);n=len(S);m=len(K);g=[(S[i+1][0]-S[i][1])/200 for i in range(n-1)]+[2]
sil=lambda t:len(re.findall('[aeiouáéíóú]+',t.lower()))
# cuanto deberia durar cada una; se ajusta a la voz en tres vueltas
A,B=.16,.35
for v in range(4):
    C=np.full((m+1,n+1),1e9);P=np.zeros((m+1,n+1),int);C[0,0]=0
    for k in range(1,m+1):
        t=K[k-1][2];s=sil(t);com=len(re.findall(r'[,.!?] ',t))
        for j in range(k,n+1):
            for i in range(max(k-1,j-6),j):
                if C[k-1,i]>1e8:continue
                h=sum(g[i:j-1]);voz=(S[j-1][1]-S[i][0])/200-h;c=((voz-A*s-B*.3)/(.12+.035*s))**2+.35*abs((j-i-1)-com)-6*min(g[j-1],.5)+C[k-1,i]
                if c<C[k,j]:C[k,j]=c;P[k,j]=i
    j=n;R=[]
    for k in range(m,0,-1):i=P[k,j];R.append((i,j));j=i
    R.reverse();X=np.array([[sil(K[k][2]),.3] for k in range(m)]);Y=np.array([(S[j-1][1]-S[i][0])/200-sum(g[i:j-1]) for i,j in R]);(A,B),*_=np.linalg.lstsq(X,Y,rcond=None)
L=[]
for k,(i,j) in enumerate(R):
    a=max(S[i][0]*w-int(.03*SR),0);b=S[j-1][1]*w+int(.07*SR);L.append([a,b])
for k in range(m-1):
    if L[k][1]>L[k+1][0]:q=(L[k][1]+L[k+1][0])//2;L[k][1]=L[k+1][0]=q
print(n,'tramos',m,'frases, seg/silaba %.3f'%A);json.dump([[*K[k],a/SR,b/SR] for k,(a,b) in enumerate(L)],open(O+'/cortes.json','w'),ensure_ascii=False)
for k,(a,b) in enumerate(L):
    y=x[a:b].copy();f=int(.006*SR);y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f);y.astype(np.float32).tofile(f'{O}/{k+1:03}.f32')
# retoques a oido (segundos reales) y archivo final para el juego
MANO=json.load(open('voz/retoques.json'))
import os
b=b'';J={}
for k,(a,q) in enumerate(L):
    if str(k+1) in MANO:a,q=[int(v*SR) for v in MANO[str(k+1)]];a-=int(.03*SR);q=min(q+int(.07*SR),len(x))
    y=x[a:q].copy();f=int(.006*SR);y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f);p=f'{O}/{k+1:03}';y.astype(np.float32).tofile(p+'.f32')
    c=K[k][1];can=c[:2]=='n:' or re.match(r'd\d',c)
    # las curvas van un 12 % mas rapido, sin cambiar el tono: en carrera hay que llegar a decirlas
    r=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i',p+'.f32','-af',('atempo=1.12,' if can else '')+'highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90','-ar','24000','-f','f32le','-'],capture_output=True,check=True);y=np.frombuffer(r.stdout,np.float32)
    n=y[np.abs(y)>.01];y=y*(.17/np.sqrt((n**2).mean()));y=np.tanh(y*.95)/np.tanh(1.) if np.abs(y).max()>.98 else y
    d=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','24000','-ac','1','-i','-','-b:a','48k',p+'.mp3'],input=y.astype(np.float32).tobytes(),check=True);d=open(p+'.mp3','rb').read();J[c]=[len(b),len(d),round(len(y)/24000,2),K[k][2]];b+=d
open(O+'/voz.bin','wb').write(b);json.dump(J,open(O+'/voz.json','w'),ensure_ascii=False,separators=(',',':'));print(len(J),'frases',len(b)//1024,'KB')
