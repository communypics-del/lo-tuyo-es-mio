// Sonido del motor: cada explosion de cada cilindro, con sus diferencias, pasa por la respuesta de un escape real (impulsos de engine-sim, MIT).
// Se arman vueltas perfectas a varias revoluciones, con carga y soltando, y se mezclan segun lo que hace el auto.
import IG from './data/motores/indice.json';import EF from './data/motores/efectos.json';import IR from './data/escapes.bin';import IJ from './data/escapes.json';
// fases en grados de cada cilindro (0-720), demora del multiple en ms, fuerza; ir: escape; cuerpo: grave extra; admision: ruido de aire; silbido: engranajes rectos
const L4={f:[0,180,360,540],d:[0,.35,.6,.2],g:[1,.94,1.03,.9]};
export const MOTORES={
  l4:{...L4,ir:0,mez:.35,adm:.5,sil:.5,gra:1},l4t:{...L4,ir:0,mez:.55,adm:.7,sil:1,gra:1.1},
  box4:{f:[0,180,360,540],d:[0,2.6,.3,3.1],g:[1,.72,1.08,.66],ir:0,mez:.25,adm:.6,sil:.8,gra:1.25},
  box6:{f:[0,120,240,360,480,600],d:[0,.5,.2,.7,.35,.1],g:[1,.93,1.05,.9,1.02,.96],ir:1,mez:.5,adm:.7,sil:.6,gra:.9},
  v6:{f:[0,120,240,360,480,600],d:[0,.6,.2,.8,.4,.1],g:[1,.9,1.06,.88,1.03,.95],ir:1,mez:.5,adm:.9,sil:.4,gra:.95},l5:{f:[0,144,288,432,576],d:[0,.5,.2,.7,.3],g:[1,.9,1.05,.93,1.02],ir:0,mez:.6,adm:.7,sil:1,gra:1.1},
  l6:{f:[0,120,240,360,480,600],d:[0,.25,.5,.3,.15,.4],g:[1,.97,1.02,.95,1,.98],ir:0,mez:.7,adm:.6,sil:.4,gra:1},
  v8p:{f:[0,90,180,270,360,450,540,630],d:[0,.6,.2,.8,.3,.5,.1,.7],g:[1,.9,1.05,.94,1.02,.88,1,.95],ir:1,mez:.7,adm:.7,sil:.5,gra:.85},
  v12:{f:[0,60,120,180,240,300,360,420,480,540,600,660],d:[0,.5,.2,.7,.3,.6,.1,.8,.25,.55,.15,.65],g:[1,.95,1.03,.92,1.02,.96,1,.94,1.04,.93,1.01,.97],ir:0,mez:.75,adm:.7,sil:.3,gra:.8},
  rota:{f:[0,180,360,540],d:[0,.15,.05,.2],g:[1,.98,1.02,.97],ir:1,mez:.8,adm:.8,sil:.4,gra:.8,rota:1},
  l2:{f:[0,360],d:[0,.4],g:[1,.95],ir:0,mez:.2,adm:.5,sil:.2,gra:1.3}};
export function fft(re,im,inv){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}for(let l=2;l<=n;l<<=1){const h=l>>1,a=(inv?2:-2)*Math.PI/l,C=new Float64Array(h),S=new Float64Array(h);for(let k=0;k<h;k++){C[k]=Math.cos(a*k);S[k]=Math.sin(a*k)}for(let i=0;i<n;i+=l)for(let k=0;k<h;k++){const p=i+k,q=p+h,x=re[q]*C[k]-im[q]*S[k],y=re[q]*S[k]+im[q]*C[k];re[q]=re[p]-x;im[q]=im[p]-y;re[p]+=x;im[p]+=y}}if(inv)for(let i=0;i<n;i++){re[i]/=n;im[i]/=n}}
export const PUNTOS=[900,1500,2300,3200,4200,5400,6700],azar=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const irs=(sr,N)=>IJ.map(([o,n])=>{const a=new Int16Array(IR.buffer.slice(IR.byteOffset+o,IR.byteOffset+o+n*2)),re=new Float64Array(N),im=new Float64Array(N),r=44100/sr;let e=0;for(let i=0;i<N&&i*r<n-1;i++){const x=i*r,k=x|0,v=(a[k]+(a[k+1]-a[k])*(x-k))/32768;re[i]=v;e+=v*v}e=1/Math.sqrt(e+1e-9);for(let i=0;i<N;i++)re[i]*=e;fft(re,im);return[re,im]});
// una vuelta de N muestras a unas rpm, carga 0 o 1
export function vuelta(m,rpm,carga,sr,N,H,sem=1){const z=azar(sem*977+rpm+carga*31),K=Math.max(2,Math.round(N/(120/rpm*sr))),T=N/K,real=120*sr/T,x=new Float64Array(N),fl=new Float64Array(N),ms=sr/1000,u=(rpm-900)/5800;
  const tau=(m.rota?.42:.62)*ms*(1-.35*u),A=carga?1:.20+.06*u,des=T*180/720*(m.rota?1.15:.95),vara=carga?.07+.10*(1-u):.22+.12*(1-u);
  for(let k=0;k<K;k++)for(let c=0;c<m.f.length;c++){const g=m.g[c]*(1+(z()-.5)*2*vara)*(carga?1:z()<.10?1.9:z()<.16?.25:1),t0=(k+m.f[c]/720)*T+m.d[c]*ms+(z()-.5)*T*.0022*(carga?1:2.2),i0=Math.ceil(t0),L=Math.ceil(Math.max(tau*9,des));for(let q=0;q<L;q++){const t=i0+q-t0,a=t/tau,p=A*a*Math.exp(1-a),h=t<des?Math.sin(Math.PI*t/des)**2*(.10+.05*carga)*m.gra*(carga?1:.7):0,i=((i0+q)%N+N)%N;x[i]+=(p+h)*g;fl[i]+=(p*.8+h*1.6)*g}}
  // turbulencia: soplido que acompana a cada pulso
  let b=0;const ru=new Float64Array(N);for(let i=0;i<N;i++){b+=((z()*2-1)-b)*.55;ru[i]=b;x[i]+=b*fl[i]*(carga?.34:.5)}
  // derivada parcial: la onda que sale del cano es el cambio de presion
  const re=new Float64Array(N),im=new Float64Array(N);for(let i=0;i<N;i++)re[i]=(x[i]-x[(i-1+N)%N])*2.2+x[i]*.16;fft(re,im);const a=H[m.ir],c=H[2],w=m.mez*(carga?1:.35);
  for(let i=0;i<N;i++){const f=Math.min(i,N-i)*sr/N,hp=f*f/(f*f+28*28),lp=1/(1+(f/(carga?6500:3600))**2),k=hp*lp,hr=(a[0][i]+c[0][i]*w)*k,hi=(a[1][i]+c[1][i]*w)*k,r=re[i];re[i]=r*hr-im[i]*hi;im[i]=r*hi+im[i]*hr}fft(re,im,true);
  let e=0;for(let i=0;i<N;i++)e+=re[i]*re[i];e=Math.sqrt(e/N);const G=(carga?.20+.05*u:.115+.05*u)/e,o=new Float32Array(N);for(let i=0;i<N;i++){const y=re[i]*G;o[i]=Math.tanh(y*1.35)/1.35}return{o,rpm:real}}
export async function hazVueltas(sr,tipo='l4t',pausa){const m=MOTORES[tipo]||MOTORES.l4t,N=65536,H=irs(sr,N),R=[];for(const p of PUNTOS){const r=[];for(const c of[0,1]){r.push(vuelta(m,p,c,sr,N,H,c+3));if(pausa)await pausa()}R.push(r)}return R}
// motores grabados de verdad (tools/grabaciones.py): vueltas a revoluciones fijas, unas acelerando y otras soltando.
// auto: grabacion, cuanto se corren las revoluciones, y el caracter de su escape: graves, medios (Hz y dB) y agudos en dB

export const VOCES={zonda:['bordo',1,3,900,3,4],puma:['cuatroa',1,0,1100,7,4],chamame:['boxer',1,1,1050,9,6],bolita:['escarabajo',1,1,800,2,-2],vinchuca:['plano',1,2,1200,3,3],
  torcaza:['agudo',.95,0,1100,6,5],yaguar:['turbo',.95,3,800,3,1],zorro:['turbo',1.08,4,650,4,2],sky34:['seis',1,2,700,1,0],benteveo:['frs',1,1,900,1,0],centella:['sport',.94,0,1500,2,1],arana:['ocho',1,3,600,2,1],
  grillo:['cuatroa',1.12,-2,1500,5,5],colibri:['cuatroa',1.05,-1,1300,6,5],halcon:['sport',.90,2,1000,5,3],torito:['cuatroa',1,1,1000,6,4],galgo:['cuatroa',1.10,0,1700,7,7],condor:['seis',1.06,3,850,5,4],yarara:['turbo',1.06,2,1300,4,4],chimango:['bordo',1.05,3,1100,5,4],gavilan:['bordo',.98,3,800,4,3],aguila:['turbo',.98,4,750,4,2],cimarron:['turbo',1.05,4,650,5,3],gatomontes:['turbo',1.02,2,1100,2,3],tatu:['bordo',1.03,3,1300,4,4],zorzal:['mini',1.02,4,800,3,2],cardenal:['mini',.97,4,750,3,1],liebre:['mini',1.05,3,1000,3,1],tucan:['mini',1.08,2,1500,3,2],jilguero:['bordo',.94,4,650,4,2],ocelote:['mini',1,5,650,4,1],chingolo:['cuatroa',.92,2,750,4,1],pampero:['cuatroa',.96,0,1200,3,2],quebracho:['cuatroa',.88,4,600,4,0],potrillo:['mini',1.0,1,1300,4,3]};
// para que todos los autos suenen igual de fuerte (tools/mezcla.cjs)
export const NIV={zonda:1.6,puma:0.87,chamame:1.6,bolita:0.94,vinchuca:1.4,torcaza:1.14,yaguar:1.0,zorro:0.89,sky34:0.91,benteveo:0.86,centella:0.84,arana:0.76,grillo:0.91,colibri:0.91,halcon:0.72,torito:0.95,galgo:1.1,condor:0.7,yarara:1.07,chimango:1.36,gavilan:1.36,aguila:0.94,cimarron:0.86,gatomontes:1.07,tatu:1.6,zorzal:0.75,cardenal:0.7,liebre:0.7,tucan:0.78,jilguero:1.36,ocelote:0.7,chingolo:1.3,pampero:1.29,quebracho:0.98,potrillo:0.7};
// cuanto silba el turbo de cada uno; los que no estan, no tienen
export const TURBO={zonda:.5,chamame:1,torcaza:.9,yaguar:1,zorro:1,sky34:1,centella:1,condor:1.1,yarara:1,chimango:1.1,gavilan:1,aguila:1.1,cimarron:1,gatomontes:.6,tatu:1,zorzal:1,cardenal:1,liebre:1,tucan:1.1,jilguero:1.1,ocelote:.9};
export const abreAudio=(C,b)=>new Promise((s,n)=>{const p=C.decodeAudioData(b,s,n);p?.catch?.(n)});
export async function grabado(C,id){const v=VOCES[id];if(!v||!IG[v[0]])throw new Error('sin grabacion');const r=await fetch('motores/'+v[0]+'.mp3');if(!r.ok)throw new Error('motor '+r.status);return{b:await abreAudio(C,await r.arrayBuffer()),L:IG[v[0]],v}}
export async function efectos(C){const r=await fetch('motores/efectos.mp3');if(!r.ok)throw 0;return{b:await abreAudio(C,await r.arrayBuffer()),I:EF}}
// explosion suelta del escape al soltar
export function estallido(sr,H0){const N=32768,H=H0||irs(sr,N),z=azar(91),re=new Float64Array(N),im=new Float64Array(N);for(let i=0;i<sr*.012;i++)re[i]=(z()*2-1)*Math.exp(-i/(sr*.0028));fft(re,im);const a=H[1];for(let i=0;i<N;i++){const r=re[i];re[i]=r*a[0][i]-im[i]*a[1][i];im[i]=r*a[1][i]+im[i]*a[0][i]}fft(re,im,true);let mx=0;for(const v of re)mx=Math.max(mx,Math.abs(v));return Float32Array.from(re.subarray(0,sr*.45|0),(v,i)=>v/mx*(1-i/(sr*.45)))}
