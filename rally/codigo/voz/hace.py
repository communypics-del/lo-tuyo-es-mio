"""Graba las frases del copiloto con una voz argentina libre y les da tonada cordobesa:
la vocal anterior al acento se estira y sube de tono, y las eses finales se aspiran.
uso: python3 voz/hace.py MODELO.onnx NOTAS.json  ->  src/data/voz.bin, src/data/voz.json"""
import sys,json,os,re,subprocess,hashlib,numpy as np,onnx,onnxruntime as ort,pyworld as pw,unicodedata
from onnx import helper,TensorProto
from concurrent.futures import ThreadPoolExecutor
from piper.phonemize_espeak import EspeakPhonemizer
M,NO=sys.argv[1:3];D=os.path.dirname(os.path.abspath(__file__));cf=json.load(open(M+'.json'));ids=cf['phoneme_id_map'];SR=22050;HOP=256
P2='/tmp/voz_tonada.onnx'
if not os.path.exists(P2):
    m=onnx.load(M);g=m.graph;i=[k for k,n in enumerate(g.node) if n.name=='/Ceil'][0];n=g.node[i];g.node.insert(i,helper.make_node('Mul',[n.input[0],'estira'],['est_o'],name='est'));g.node[i+1].input[0]='est_o'
    g.input.append(helper.make_tensor_value_info('estira',TensorProto.FLOAT,[1,1,'phonemes']));g.output.append(helper.make_tensor_value_info('/Ceil_output_0',TensorProto.FLOAT,None));onnx.save(m,P2)
o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession(P2,o);E=EspeakPhonemizer();VOC='aeiouɑɛɔ'
def fon(t):
    f=[p for s in E.phonemize('es-419',t) for p in s+[' ']][:-1];return f
def habla(t,fuerte=1.,vel=.80,semilla=0):
    f=fon(t);n=len(f);K=[1.]*n;T=[0.]*n;pal=[];a=0
    for i in range(n+1):
        if i==n or f[i]==' ':
            if i>a:pal.append((a,i))
            a=i+1
    ult=[k for k,(a,b) in enumerate(pal) if 'ˈ' in f[a:b]]
    # la tonada va en cada palabra con acento; mas fuerte al final de cada tramo
    for k,(a,b) in enumerate(pal):
        if 'ˈ' not in f[a:b]:continue
        st=a+f[a:b].index('ˈ');v=[i for i in range(a,st) if f[i] in VOC];tn=next((i for i in range(st,b) if f[i] in VOC),None)
        fin=k==ult[-1] or any(c in ',.!?;' for c in f[b-1:b+1]);w=(1. if fin else .55)*fuerte
        if v:K[v[-1]]=1+1.5*w;T[v[-1]]=4.2*w
        elif tn is not None:K[tn]=1+.55*w;T[tn]=2.2*w
    # eses aspiradas ante consonante o a fin de palabra
    g=[]
    for i,c in enumerate(f):
        nx=next((q for q in f[i+1:] if q!='ˈ'),' ');g.append('h' if c=='s' and i and f[i-1] in VOC and nx in ' tkpbdɡmnlfβðɣ' and nx!=' ' and 0 else c)
    g=['ɡ' if c=='ɣ' else 'd' if c=='ð' and i and g[i-1]==' ' else c for i,c in enumerate(g)]
    X=[ids['^'][0],ids['_'][0]];Kx=[1.,1.];Tx=[0,0]
    for c,k,q in zip(g,K,T):
        if c not in ids:continue
        X+=[ids[c][0],ids['_'][0]];Kx+=[k,1+(k-1)*.8];Tx+=[q,q]
    X+=[ids['$'][0]];Kx+=[1.];Tx+=[0]
    au,du=S.run(None,{'input':np.array([X],np.int64),'input_lengths':np.array([len(X)],np.int64),'scales':np.array([.45,vel,.5],np.float32),'estira':np.array([[Kx]],np.float32)})
    au=au.squeeze().astype(np.float64);du=du.squeeze();f0,tt=pw.harvest(au,SR,f0_floor=90,f0_ceil=420,frame_period=5);sp=pw.cheaptrick(au,f0,tt,SR);ap=pw.d4c(au,f0,tt,SR)
    s=np.zeros(len(f0));c=0
    for d,q in zip(du,Tx):
        a,b=int(c*HOP/SR/.005),int((c+d)*HOP/SR/.005);c+=d
        if q:s[a:b+1]=q
    w=np.hanning(23);s=np.convolve(s,w/w.sum(),'same');y=pw.synthesize(f0*2**((s-.8)/12),sp,ap,SR,5);return y/(np.abs(y).max()+1e-9)*.9
def recorta(y):
    e=np.convolve(np.abs(y),np.ones(220)/220,'same');k=np.where(e>.008)[0];return y[max(0,k[0]-1500):k[-1]+1300]
def parecido(a,b):
    import difflib
    q=lambda t:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',t.lower()));N={'1':'uno','2':'dos','3':'tres','4':'cuatro','5':'cinco','50':'cincuenta','30':'treinta','80':'ochenta','100':'cien','150':'cientocincuenta','200':'doscientos'}
    b=re.sub(r'\d+',lambda m:N.get(m[0],m[0]),b);return difflib.SequenceMatcher(None,q(a),q(b)).ratio()
def main():
    F=json.load(open(D+'/frases.json'));L=[('n:'+t,t,.9) for t in json.load(open(NO))]+[(f'{k}:{i}',t,1.05) for k,v in F.items() for i,t in enumerate(v)]
    W=os.environ.get('OIDO');TO=int(os.environ.get('TOMAS','1'));pa,de=map(int,os.environ.get('PARTE','0/1').split('/'));O=f'/tmp/voz{pa}';os.makedirs(O,exist_ok=True);L=L[pa::de]
    if W:
        import sherpa_onnx as so;W+='/small-';r=so.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='es',task='transcribe',num_threads=2)
    R=[]
    for i,(k,t,f) in enumerate(L):
        v=1.16 if k[:2]=='n:' or k[0]=='d' and k[1].isdigit() else 1.14;me=None
        for q in range(TO):
            y=recorta(habla(t,f,v*(1+.05*q)));w=f'{O}/{i}';(y*32000).astype(np.int16).tofile(w+'.raw')
            subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i',w+'.raw','-af','highpass=f=95,lowpass=f=7400,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=4,alimiter=limit=.93','-ar','22050','-b:a','40k',w+'.mp3'],check=True);d=open(w+'.mp3','rb').read();p=1;tx=''
            if W:
                a=np.interp(np.arange(0,len(y),SR/16000),np.arange(len(y)),y).astype(np.float32);z=np.zeros(8000,np.float32);st=r.create_stream();st.accept_waveform(16000,np.concatenate([z,a,z]));r.decode_stream(st);tx=st.result.text;p=parecido(t,tx)
            if me is None or p>me[0]:me=(p,d,len(y)/SR,tx)
            if p>.93:break
        R.append((k,t,me[1],me[2]));print(f'{me[0]:.2f} {me[2]:.2f} {t} => {me[3]}',flush=True);open(f'{O}/{i}.fin','wb').write(me[1])
    json.dump([(k,t,round(s,2)) for k,t,_,s in R],open(O+'/lista.json','w'))
def junta(de):
    b=b'';J={}
    for pa in range(de):
        for i,(k,t,s) in enumerate(json.load(open(f'/tmp/voz{pa}/lista.json'))):d=open(f'/tmp/voz{pa}/{i}.fin','rb').read();J[k]=[len(b),len(d),s,t];b+=d
    open('src/data/voz.bin','wb').write(b);json.dump(J,open('src/data/voz.json','w'),ensure_ascii=False,separators=(',',':'));print(len(J),'frases',len(b)//1024,'KB')
if __name__=='__main__':
    if os.environ.get('JUNTA'):junta(int(os.environ['JUNTA']))
    else:main()
