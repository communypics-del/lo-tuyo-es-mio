"""banco de efectos grabados (CC0): python3 tools/ruiditos.py carpeta -> src/data/motores/efectos.mp3 + efectos.json"""
import sys,os,json,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from pista import lee,SR
D=sys.argv[1];S=[np.zeros(SR//10)];I={};o=SR//10
def fil(x,lo=0,hi=20000):X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=(1-np.exp(-(f/max(lo,1))**4) if lo else 1)*np.exp(-(f/hi)**8);return np.fft.irfft(X,len(x))
def pone(n,x,vuelta=0):
    global o
    if vuelta:
        m=int(.35*SR);k=np.linspace(0,1,m);y=x[:-m].copy();y[:m]=x[:m]*np.sqrt(k)+x[-m:]*np.sqrt(1-k);y=y/np.sqrt((y*y).mean())*.13;y=np.tanh(y*1.3)/1.3;p=SR//10;I.setdefault(n,[]).append([round((o+p)/SR,4),round(len(y)/SR,5)]);y=np.concatenate([y[-p:],y,y[:p]])
    else:
        a=int(.002*SR);b=int(min(.08*SR,len(x)*.4));x=x.copy();x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**2;y=x/np.abs(x).max()*.85;I.setdefault(n,[]).append([round(o/SR,4),round(len(y)/SR,4)]);y=np.concatenate([y,np.zeros(int(.06*SR))])
    S.append(y);o+=len(y)
def picos(x,n,sep,antes,dur):
    e=np.abs(x).copy();L=[]
    while len(L)<n and e.max()>0:
        i=int(e.argmax());e[max(0,i-int(sep*SR)):i+int(sep*SR)]=0
        a=i-int(antes*SR)
        if a>0 and a+int(dur*SR)<len(x):L.append(a)
    return [x[a:a+int(dur*SR)] for a in sorted(L)]
g=lambda i,a=0,b=None:lee(f'{D}/{i}.mp3',a,b)
for q in picos(fil(g('797835',1.2,8.2),60),6,.12,.004,.24):pone('petardo',q)
for q in picos(fil(g('556002',27.5,37),70),6,.45,.05,.42):pone('paso',q)
pone('abre',g('630562',.2,1.0));pone('cierra',g('630562',2.6,3.5));pone('cierraA',g('689226',1.38,2.1));pone('cinto',np.concatenate([g('170743',.6,2.3)*.9,g('429948',.9,1.3)*2.]));pone('arranca',g('472610',0,2.6))
pone('cambio',g('818294',3.8,4.3));pone('cambio',g('818294',5.5,6.05))
pone('ripioA',fil(g('784177',35,41),45),1);pone('ripio',fil(g('390798',.4,4.9),60),1);pone('patina',fil(np.tile(g('637161',.22,.86),2)[:int(1.1*SR)],120),1)
w=np.clip(np.concatenate(S+[np.zeros(SR//10)]),-1,1);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-map_metadata','-1','-c:a','libmp3lame','-b:a','96k','src/data/motores/efectos.mp3'],input=w.astype('<f4').tobytes());json.dump(I,open('src/data/motores/efectos.json','w'),separators=(',',':'));print(len(w)/SR,I)
