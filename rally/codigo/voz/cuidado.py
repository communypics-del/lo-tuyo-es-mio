# saca un "¡Cuidado!" limpio de la frase golpe:0 y lo suma como nocortar:0, hasta tener grabado "no cortar" con la misma voz
import json,subprocess,numpy as np
J=json.load(open('src/data/voz.json'));B=open('src/data/voz.bin','rb').read();SR=44100
assert 'nocortar:0' not in J;o,l,*_=J['golpe:0'];ff=lambda a,i:subprocess.run(['ffmpeg','-loglevel','error',*a],input=i,capture_output=True,check=True).stdout
x=np.frombuffer(ff(['-i','-','-ac','1','-ar',str(SR),'-f','f32le','-'],B[o:o+l]),np.float32);y=x[int(.885*SR):int(1.238*SR)].copy();f=int(.005*SR);y[:f]*=np.linspace(0,1,f);y[-5*f:]*=np.linspace(1,0,5*f)
y=np.frombuffer(ff(['-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','atempo=.86','-ar','24000','-f','f32le','-'],y.tobytes()),np.float32);n=y[np.abs(y)>.01];y=np.concatenate([np.zeros(1700),np.tanh(y*(.19/np.sqrt((n**2).mean()))),np.zeros(1200)]).astype(np.float32)
d=ff(['-f','f32le','-ar','24000','-ac','1','-i','-','-b:a','48k','-f','mp3','-'],y.tobytes());J['nocortar:0']=[len(B),len(d),round(len(y)/24000,2),'No cortar'];open('src/data/voz.bin','wb').write(B+d);json.dump(J,open('src/data/voz.json','w'),ensure_ascii=False,separators=(',',':'));print(J['nocortar:0'])
