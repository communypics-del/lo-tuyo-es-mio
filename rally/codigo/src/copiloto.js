// El copiloto: lee el camino, arma la hoja de ruta y la canta.
import {rk,n,PASO,RASANTES,LARGO,rx,rz,ry,tx as tgx,tz as tgz,rw,PUENTES} from './camino.js';
import VB from './data/voz.bin';import VJ from './data/voz.json';
const NUM=['','uno','dos','tres','cuatro','cinco','seis'];
export function hoja(sentido){const N=[],k=i=>rk[sentido>0?i:n-1-i]*sentido;let i=0;const U=1/105;while(i<n){if(Math.abs(k(i))<U){i++;continue}const sg=Math.sign(k(i));let j=i,h=0,e=i;while(j<n&&h<4){if(Math.sign(k(j))===sg&&Math.abs(k(j))>=U){h=0;e=j}else if(Math.sign(k(j))!==sg&&Math.abs(k(j))>=U)break;else h++;j++}
    let an=0,mx=0,m1=0,m2=0;const md=(i+e)/2;for(let q=i;q<=e;q++){const a=Math.abs(k(q));an+=a*PASO;mx=Math.max(mx,a);if(q<md)m1=Math.max(m1,a);else m2=Math.max(m2,a)}an*=57.3;const r=1/mx,L=(e-i)*PASO;
    if(an>13){const gr=r<15&&an>105?0:r<16?1:r<24?2:r<36?3:r<54?4:r<78?5:6,ab=v=>v<16?1:v<24?2:v<36?3:v<54?4:v<78?5:6;let mo='';if(gr>0&&L>34){if(m2>m1*1.35)mo='cierra';else if(m1>m2*1.45)mo='abre'}N.push({s:i*PASO,f:e*PASO,d:sg,g:gr,an,L,larga:L>62||an>95&&gr>0,corta:L<20&&an<32,mo,ini:mo==='cierra'?ab(1/m1):gr,fin:gr})}i=Math.max(e+1,i+1)}
  for(const r of RASANTES)N.push({s:(sentido>0?r:LARGO-r)-14,f:(sentido>0?r:LARGO-r)+6,ras:1,d:0,g:7});N.sort((a,b)=>a.s-b.s);
  N.forEach((o,i)=>{const p=N[i+1];o.sig=p?p.s-o.f:999;const l=o.d>0?'derecha':'izquierda';o.txt=o.ras?'rasante, agarrate':o.g===0?`mansa horquilla ${l}`:`${l} ${NUM[o.mo==='cierra'&&o.ini!==o.fin?o.ini:o.g]}${o.corta?' corta':o.larga?' larga':''}${o.mo==='cierra'?(o.ini!==o.fin?' cierra fiero a '+NUM[o.fin]:' cierra fiero'):o.mo==='abre'?', abre':''}${o.g>4?', dale nomás':''}`;const d=o.sig;o.dist=d<18?0:d<40?30:d<62?50:d<90?80:d<130?100:d<180?150:200});return N}
// los puentes van en la hoja como una nota mas, sin voz hasta que este grabada
const conPuentes=(N,se)=>{for(const b of PUENTES)N.push({s:se>0?b.a:LARGO-b.b,f:se>0?b.b:LARGO-b.a,pue:1,k:b.k,d:0,g:7,sig:999,dist:0,txt:'puente'});return N.sort((a,b)=>a.s-b.s)};
// curvas que no se pueden cortar: por adentro, pegado al camino, hay algo que frena el auto en seco (una piedra grande, un tronco, un poste grueso)
export function noCortar(N,rocas,sentido){if(!rocas)return N;for(const o of N){o.nc=0;if(o.ras||!o.d)continue;const l=o.d*sentido,a=Math.max(0,Math.floor((o.s-5)/PASO)),b=Math.min(n-1,Math.ceil((o.f+5)/PASO));
  for(let q=a;q<=b&&!o.nc;q+=2){const i=sentido>0?q:n-1-q,w=rw[i],X=rx[i]-tgz[i]*l*(w+.8),Z=rz[i]+tgx[i]*l*(w+.8);for(const r of rocas(X,Z)){if(r.bl||r.roto||r.fr||!(r.mu||r.p&&r.r>.06||r.du&&r.r>.42))continue;const dx=r.x-rx[i],dz=r.z-rz[i],la=(-dx*tgz[i]+dz*tgx[i])*l,lo=dx*tgx[i]+dz*tgz[i];if(Math.abs(lo)<PASO*1.2&&la>0&&la-r.r<w+1.2&&Math.abs(r.y-ry[i])<2){o.nc=1;break}}}}return N}
// unidades sueltas: con estas pocas se arma cualquier curva de cualquier tramo
export const UNID=[...['derecha','izquierda'].flatMap(l=>[...NUM.slice(1).map(n=>l+' '+n),'mansa horquilla '+l]),'larga','corta','abre','cierra fiero','a uno','a dos','a tres','a cuatro','a cinco','dale nomás','rasante, agarrate'];
export function parte(t){if(UNID.includes(t))return[t];const o=[];let q=t;const b=UNID.filter(u=>/^(der|izq|mansa)/.test(u)&&q.startsWith(u)).sort((a,b)=>b.length-a.length)[0];if(!b)return[t];o.push(b);q=q.slice(b.length);for(const m of[...q.matchAll(/corta|larga|cierra fiero|a (?:uno|dos|tres|cuatro|cinco)|abre|dale nomás/g)])o.push(m[0]);return o}
// lo que hay que grabar, con el texto sugerido
export const LISTA=()=>[...UNID.map(u=>['n:'+u,u,'Curvas']),...['30','50','80','100','150','200'].map(d=>['d'+d+':0',VJ['d'+d+':0']?.[3]||d,'Distancias']),...Object.keys(VJ).filter(k=>/^[a-z]+\d?:\d+$/.test(k)&&!/^d\d/.test(k)&&k[1]!==':').map(k=>[k,VJ[k][3],'Frases'])];
// las grabaciones propias viven solo en este aparato
const bd=()=>new Promise((s,n)=>{const r=indexedDB.open('sierras-voz',1);r.onupgradeneeded=()=>r.result.createObjectStore('v');r.onsuccess=()=>s(r.result);r.onerror=()=>n(r.error)}),tx=async(m,f)=>{const d=await bd();return new Promise((s,n)=>{const t=d.transaction('v',m),r=f(t.objectStore('v'));t.oncomplete=()=>{s(r?.result);d.close()};t.onerror=()=>{n(t.error);d.close()}})};
// La voz grabada del copiloto.
export class Voz{constructor(){this.vol=1;this.v=null;this.fin=0;this.B={};this.P={};this.propia=true;this.src=[];this.leeP();this.ul={};}
  async leeP(){try{const K=await tx('readonly',o=>o.getAllKeys()),V_=await tx('readonly',o=>o.getAll());this.P={};const Q=this.quien||'';K.forEach((k,i)=>{const j=k.indexOf('|'),q=j<0?'':k.slice(0,j);if(q===Q)this.P[j<0?k:k.slice(j+1)]={d:V_[i].d,sr:V_[i].sr}})}catch{}}
  cl(k){return this.quien?this.quien+'|'+k:k}
  get cuantas(){return Object.keys(this.P).length}
  async guarda(k,d,sr){this.P[k]={d,sr};await tx('readwrite',o=>o.put({d,sr},this.cl(k)))}
  async borra(k){if(k){delete this.P[k];await tx('readwrite',o=>o.delete(this.cl(k)))}else{const K=Object.keys(this.P).map(k=>this.cl(k));this.P={};await tx('readwrite',o=>{for(const k of K)o.delete(k)})}}
  buf(k){const p=this.P[k];if(!p)return null;if(!p.b){p.b=this.C.createBuffer(1,p.d.length,p.sr);const f=p.b.getChannelData(0);for(let i=0;i<f.length;i++)f[i]=p.d[i]/32768}return p.b}
  // copia para guardar aparte o pasar a otro aparato
  copia(){const K=Object.keys(this.P),j=JSON.stringify(K.map(k=>[k,this.P[k].sr,this.P[k].d.length]));const h=new TextEncoder().encode(j);return new Blob([new Uint32Array([0x5a4f5631,h.length]),h,...K.map(k=>this.P[k].d)],{type:'application/octet-stream'})}
  async trae(ab){const u=new DataView(ab);if(u.getUint32(0,true)!==0x5a4f5631)throw 0;const n=u.getUint32(4,true),L=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,8,n)));let o=8+n;for(const[k,sr,l]of L){await this.guarda(k,new Int16Array(ab.slice(o,o+l*2)),sr);o+=l*2}return L.length}
  // recorta el silencio y empareja el volumen de una toma
  limpia(x,sr){const w=sr*.02|0,E=[];for(let i=0;i+w<x.length;i+=w){let e=0;for(let j=0;j<w;j++)e+=x[i+j]**2;E.push(Math.sqrt(e/w))}const mx=Math.max(...E),pi=[...E].sort((a,b)=>a-b)[E.length*.1|0]||0,um=Math.max(mx*.07,pi*2.2);let a=E.findIndex(e=>e>um),b=E.length-1-[...E].reverse().findIndex(e=>e>um);if(mx<.004||a<0)return null;a=Math.max(0,a-3)*w;b=Math.min(x.length,(b+5)*w);const y=x.slice(a,b);let hp=0,ux=0,pk=0,r=0;for(let i=0;i<y.length;i++){hp=.985*(hp+y[i]-ux);ux=y[i];y[i]=hp;r+=hp*hp}r=Math.sqrt(r/y.length);const g=.17/(r+1e-6),d=new Int16Array(y.length),F=sr*.012;for(let i=0;i<y.length;i++)d[i]=Math.tanh(y[i]*g)*Math.min(1,i/F,(y.length-i)/F)*31000;return d}
  conecta(C){return this.pr||(this.pr=this.conecta_(C))}
  async conecta_(C){this.C=C;this.g=C.createGain();
    // intercomunicador del casco: recorta graves y agudos y aprieta un poco
    {const f=(t,h,q)=>{const n=C.createBiquadFilter();n.type=t;n.frequency.value=h;n.Q.value=q;return n},w=C.createWaveShaper(),k=C.createDynamicsCompressor(),cu=new Float32Array(1025);for(let i=0;i<1025;i++){const x=i/512-1;cu[i]=Math.tanh(x*1.7)/Math.tanh(1.7)}w.curve=cu;k.threshold.value=-22;k.ratio.value=4;k.attack.value=.004;k.release.value=.12;const pr=f('peaking',2300,.9);pr.gain.value=4;this.g.connect(f('highpass',230,.7)).connect(w).connect(pr).connect(f('lowpass',5200,.6)).connect(k);this.sal=C.createGain();this.sal.gain.value=.8;k.connect(this.sal).connect(C.destination)}
    // primero lo que se dice apenas se abre el juego; el resto de a seis
    const K=Object.keys(VJ),ya=k=>/^(menu|prepara|n\d|ya):/.test(k)?0:1;K.sort((a,b)=>ya(a)-ya(b));let i=0;await Promise.all([...Array(6)].map(async()=>{while(i<K.length)await this.carga(K[i++])}))}
  carga(k){const Z=this.Z||(this.Z={});return Z[k]||(Z[k]=new Promise(s=>{const[o,l]=VJ[k];this.C.decodeAudioData(VB.buffer.slice(VB.byteOffset+o,VB.byteOffset+o+l),x=>{this.B[k]=x;s()},()=>s())}))}
  // claves: 'n:derecha dos', 'd50', o un grupo de frases como 'golpe'
  clave(k){if(VJ[k])return k;let n=0;while(VJ[k+':'+n])n++;if(!n)return null;let i=Math.random()*n|0;if(n>1&&this.ul[k]===i)i=(i+1)%n;this.ul[k]=i;return k+':'+i}
  // si la frase esta grabada con la voz propia usa esa; las curvas se arman por partes
  arma(L){const o=[];for(const k of L){const u=k.startsWith('n:')?parte(k.slice(2)).map(t=>'n:'+t):[k];if(this.propia&&this.cuantas&&u.every(x=>this.P[x]))u.forEach((x,i)=>o.push([this.buf(x),i<u.length-1?-.03:.02]));else if(this.B[k])o.push([this.B[k],-.09]);else if(u.every(x=>this.B[x]))u.forEach(x=>o.push([this.B[x],-.09]));else return null}return o}
  // si la persona grabo una de las frases del grupo, sale una de las suyas
  clave2(k){if(this.propia&&!VJ[k]&&this.cuantas){const M=Object.keys(this.P).filter(x=>x.startsWith(k+':'));if(M.length)return M[Math.random()*M.length|0]}return this.clave(k)||k}
  di(L,ya){if(this.vol<.02)return;L=[].concat(L).map(k=>this.clave2(k));const C=this.C,A=C&&C.state==='running'?this.arma(L):null,nu=this.turno=(this.turno||0)+1;if(A){if(ya)this.calla();this.g.gain.value=this.vol*1.25;let t=Math.max(C.currentTime+.01,this.fin);for(const[b,pau]of A){const s=C.createBufferSource();s.buffer=b;s.connect(this.g);s.start(t);this.src.push(s);s.onended=()=>this.src=this.src.filter(x=>x!==s);t+=b.duration+pau}this.fin=t;this.ult=L;return}
    // todavia no cargo o el sonido recien se esta abriendo: se espera un momento. Nunca habla la voz del aparato: es robotica y en iPhone y iPad baja el volumen de todo lo demas
    if(C&&!this.esp){this.esp=1;const t0=performance.now(),re=()=>{if(this.turno!==nu){this.esp=0;return}if(performance.now()-t0>2500){this.esp=0;return}if(C.state==='running'&&this.arma(L)){this.esp=0;this.turno--;return this.di(L,ya)}setTimeout(re,60)};for(const k of L)for(const q of k.startsWith('n:')&&!VJ[k]?parte(k.slice(2)).map(t=>'n:'+t):[k])if(VJ[q])this.carga(q);re()}}
  calla(){for(const s of this.src)try{s.stop()}catch{}this.src=[];this.fin=0;this.turno=(this.turno||0)+1}get habla(){return!!this.C&&this.fin>this.C.currentTime}}
export class Copiloto{constructor(voz){this.voz=voz}
  prepara(sentido,ini){this.N=conPuentes(noCortar(hoja(sentido),this.rocas,sentido),sentido);this.i=this.N.findIndex(o=>o.s>ini-5);this.c=this.i;if(this.i<0)this.i=this.c=this.N.length}
  salta(s){this.i=this.c=this.N.findIndex(o=>o.f>s+4);if(this.i<0)this.i=this.c=this.N.length;this.voz.calla()}
  repite(){const o=this.N.slice(this.i).find(o=>!o.pue);if(o)this.voz.di(['n:'+o.txt,...(o.nc?['nocortar']:[])],true)}
  pasa(s,v){const N=this.N;while(this.i<N.length&&N[this.i].f<s)this.i++;if(this.c<this.i)this.c=this.i;while(N[this.c]?.pue)this.c++;const o=N[this.c],sal=k=>{while(N[k]?.pue)k++;return k};if(o&&o.s-s<Math.max(34,v*4.4+16)&&!this.voz.habla){const nc=o=>o.nc?['nocortar']:[];let t=['n:'+o.txt,...nc(o)],k=sal(this.c+1),q=o;while(N[k]&&q.dist===0&&k<this.c+3){t.push('n:'+N[k].txt,...nc(N[k]));q=N[k];k=sal(k+1)}if(q.dist>=50&&N[k])t.push('d'+q.dist);this.c=k;this.voz.di(t);return t}return null}
  vista(m=3){return this.N.slice(this.i,this.i+m)}}
