// El copiloto: lee el camino, arma la hoja de ruta y la canta.
import {rk,n,PASO,RASANTES,LARGO} from './camino.js';
import VB from './data/voz.bin';import VJ from './data/voz.json';
const NUM=['','uno','dos','tres','cuatro','cinco','seis'];
export function hoja(sentido){const N=[],k=i=>rk[sentido>0?i:n-1-i]*sentido;let i=0;const U=1/105;while(i<n){if(Math.abs(k(i))<U){i++;continue}const sg=Math.sign(k(i));let j=i,h=0,e=i;while(j<n&&h<4){if(Math.sign(k(j))===sg&&Math.abs(k(j))>=U){h=0;e=j}else if(Math.sign(k(j))!==sg&&Math.abs(k(j))>=U)break;else h++;j++}
    let an=0,mx=0,m1=0,m2=0;const md=(i+e)/2;for(let q=i;q<=e;q++){const a=Math.abs(k(q));an+=a*PASO;mx=Math.max(mx,a);if(q<md)m1=Math.max(m1,a);else m2=Math.max(m2,a)}an*=57.3;const r=1/mx,L=(e-i)*PASO;
    if(an>13){const gr=r<15&&an>105?0:r<16?1:r<24?2:r<36?3:r<54?4:r<78?5:6,ab=v=>v<16?1:v<24?2:v<36?3:v<54?4:v<78?5:6;let mo='';if(gr>0&&L>34){if(m2>m1*1.35)mo='cierra';else if(m1>m2*1.45)mo='abre'}N.push({s:i*PASO,f:e*PASO,d:sg,g:gr,an,L,larga:L>62||an>95&&gr>0,corta:L<20&&an<32,mo,ini:mo==='cierra'?ab(1/m1):gr,fin:gr})}i=Math.max(e+1,i+1)}
  for(const r of RASANTES)N.push({s:(sentido>0?r:LARGO-r)-14,f:(sentido>0?r:LARGO-r)+6,ras:1,d:0,g:7});N.sort((a,b)=>a.s-b.s);
  N.forEach((o,i)=>{const p=N[i+1];o.sig=p?p.s-o.f:999;const l=o.d>0?'derecha':'izquierda';o.txt=o.ras?'rasante, agarrate':o.g===0?`mansa horquilla ${l}`:`${l} ${NUM[o.mo==='cierra'&&o.ini!==o.fin?o.ini:o.g]}${o.corta?' corta':o.larga?' larga':''}${o.mo==='cierra'?(o.ini!==o.fin?' cierra fiero a '+NUM[o.fin]:' cierra fiero'):o.mo==='abre'?', abre':''}${o.g>4?', dale nomás':''}`;const d=o.sig;o.dist=d<18?0:d<40?30:d<62?50:d<90?80:d<130?100:d<180?150:200});return N}
// Voz grabada con tonada; si falta una frase habla la voz del aparato.
export class Voz{constructor(){this.on='speechSynthesis'in self;this.vol=1;this.v=null;this.fin=0;this.B={};this.src=[];this.ul={};this.busca();if(this.on)speechSynthesis.addEventListener?.('voiceschanged',()=>this.busca())}
  busca(){if(!this.on)return;const L=speechSynthesis.getVoices().filter(v=>/^es/i.test(v.lang)),p=v=>(/AR|UY/.test(v.lang)?5:/MX|419|US|CL|CO/.test(v.lang)?3:1)+(v.localService?4:0);this.v=L.sort((a,b)=>p(b)-p(a))[0]||null;this.n=L.length}
  async conecta(C){if(this.C)return;this.C=C;this.g=C.createGain();this.g.connect(C.destination);const K=Object.keys(VJ);for(const k of K){const[o,l]=VJ[k],b=VB.buffer.slice(VB.byteOffset+o,VB.byteOffset+o+l);await new Promise(s=>C.decodeAudioData(b,x=>{this.B[k]=x;s()},()=>s()))}}
  // claves: 'n:derecha dos', 'd50', o un grupo de frases como 'golpe'
  clave(k){if(VJ[k])return k;let n=0;while(VJ[k+':'+n])n++;if(!n)return null;let i=Math.random()*n|0;if(n>1&&this.ul[k]===i)i=(i+1)%n;this.ul[k]=i;return k+':'+i}
  di(L,ya){if(this.vol<.02)return;L=[].concat(L).map(k=>this.clave(k)||k);const C=this.C;if(C&&C.state==='running'&&L.every(k=>this.B[k])){if(ya)this.calla();this.g.gain.value=this.vol*1.25;let t=Math.max(C.currentTime+.01,this.fin);for(const k of L){const s=C.createBufferSource();s.buffer=this.B[k];s.connect(this.g);s.start(t);this.src.push(s);s.onended=()=>this.src=this.src.filter(x=>x!==s);t+=this.B[k].duration-.09}this.fin=t;this.ult=L;return}
    if(!this.on)return;try{if(ya)speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(L.map(k=>VJ[k]?.[3]||k).join(', '));if(this.v)u.voice=this.v;u.lang=this.v?.lang||'es-AR';u.rate=1.25;u.volume=this.vol;speechSynthesis.speak(u)}catch{}}
  calla(){for(const s of this.src)try{s.stop()}catch{}this.src=[];this.fin=0;try{this.on&&speechSynthesis.cancel()}catch{}}get habla(){return this.C&&this.fin>this.C.currentTime||this.on&&(speechSynthesis.speaking||speechSynthesis.pending)}}
export class Copiloto{constructor(voz){this.voz=voz}
  prepara(sentido,ini){this.N=hoja(sentido);this.i=this.N.findIndex(o=>o.s>ini-5);this.c=this.i;if(this.i<0)this.i=this.c=this.N.length}
  salta(s){this.i=this.c=this.N.findIndex(o=>o.f>s+4);if(this.i<0)this.i=this.c=this.N.length;this.voz.calla()}
  repite(){const o=this.N[this.i];if(o)this.voz.di('n:'+o.txt,true)}
  pasa(s,v){const N=this.N;while(this.i<N.length&&N[this.i].f<s)this.i++;if(this.c<this.i)this.c=this.i;const o=N[this.c];if(o&&o.s-s<Math.max(34,v*4.4+16)&&!this.voz.habla){let t=['n:'+o.txt],k=this.c+1,q=o;while(N[k]&&q.dist===0&&k<this.c+3){t.push('n:'+N[k].txt);q=N[k];k++}if(q.dist>=50&&N[k])t.push('d'+q.dist);this.c=k;this.voz.di(t);return t}return null}
  vista(m=3){return this.N.slice(this.i,this.i+m)}}
