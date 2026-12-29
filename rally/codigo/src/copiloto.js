// El copiloto: lee el camino, arma la hoja de ruta y la canta.
import {rk,n,PASO,RASANTES,LARGO} from './camino.js';
const NUM=['','uno','dos','tres','cuatro','cinco','seis'];
export function hoja(sentido){const N=[],k=i=>rk[sentido>0?i:n-1-i]*sentido;let i=0;const U=1/105;while(i<n){if(Math.abs(k(i))<U){i++;continue}const sg=Math.sign(k(i));let j=i,h=0,e=i;while(j<n&&h<4){if(Math.sign(k(j))===sg&&Math.abs(k(j))>=U){h=0;e=j}else if(Math.sign(k(j))!==sg&&Math.abs(k(j))>=U)break;else h++;j++}
    let an=0,mx=0,m1=0,m2=0;const md=(i+e)/2;for(let q=i;q<=e;q++){const a=Math.abs(k(q));an+=a*PASO;mx=Math.max(mx,a);if(q<md)m1=Math.max(m1,a);else m2=Math.max(m2,a)}an*=57.3;const r=1/mx,L=(e-i)*PASO;
    if(an>13){const gr=r<15&&an>105?0:r<16?1:r<24?2:r<36?3:r<54?4:r<78?5:6,ab=v=>v<16?1:v<24?2:v<36?3:v<54?4:v<78?5:6;let mo='';if(gr>0&&L>34){if(m2>m1*1.35)mo='cierra';else if(m1>m2*1.45)mo='abre'}N.push({s:i*PASO,f:e*PASO,d:sg,g:gr,an,L,larga:L>62||an>95&&gr>0,corta:L<20&&an<32,mo,ini:mo==='cierra'?ab(1/m1):gr,fin:gr})}i=Math.max(e+1,i+1)}
  for(const r of RASANTES)N.push({s:(sentido>0?r:LARGO-r)-14,f:(sentido>0?r:LARGO-r)+6,ras:1,d:0,g:7});N.sort((a,b)=>a.s-b.s);
  N.forEach((o,i)=>{const p=N[i+1];o.sig=p?p.s-o.f:999;const l=o.d>0?'derecha':'izquierda';o.txt=o.ras?'rasante':o.g===0?`horquilla ${l}`:`${l} ${NUM[o.mo==='cierra'&&o.ini!==o.fin?o.ini:o.g]}${o.corta?' corta':o.larga?' larga':''}${o.mo==='cierra'?(o.ini!==o.fin?' cierra a '+NUM[o.fin]:' cierra'):o.mo==='abre'?' abre':''}`;const d=o.sig;o.dist=d<18?0:d<40?30:d<62?50:d<90?80:d<130?100:d<180?150:200});return N}
export class Voz{constructor(){this.on='speechSynthesis'in self;this.vol=1;this.v=null;this.busca();if(this.on)speechSynthesis.addEventListener?.('voiceschanged',()=>this.busca())}
  busca(){if(!this.on)return;const L=speechSynthesis.getVoices().filter(v=>/^es/i.test(v.lang)),p=v=>(/AR|UY/.test(v.lang)?5:/MX|419|US|CL|CO/.test(v.lang)?3:1)+(v.localService?4:0);this.v=L.sort((a,b)=>p(b)-p(a))[0]||null;this.n=L.length}
  di(t,ya){if(!this.on||this.vol<.02)return;try{if(ya)speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);if(this.v)u.voice=this.v;u.lang=this.v?.lang||'es-MX';u.rate=1.32;u.pitch=.95;u.volume=this.vol;this.ult=u;speechSynthesis.speak(u)}catch{}}
  calla(){try{this.on&&speechSynthesis.cancel()}catch{}}get habla(){return this.on&&(speechSynthesis.speaking||speechSynthesis.pending)}}
export class Copiloto{constructor(voz){this.voz=voz}
  prepara(sentido,ini){this.N=hoja(sentido);this.i=this.N.findIndex(o=>o.s>ini-5);this.c=this.i;if(this.i<0)this.i=this.c=this.N.length}
  salta(s){this.i=this.c=this.N.findIndex(o=>o.f>s+4);if(this.i<0)this.i=this.c=this.N.length;this.voz.calla()}
  repite(){const o=this.N[this.i];if(o)this.voz.di(o.txt,true)}
  pasa(s,v){const N=this.N;while(this.i<N.length&&N[this.i].f<s)this.i++;if(this.c<this.i)this.c=this.i;const o=N[this.c];if(o&&o.s-s<Math.max(34,v*4.4+16)&&!this.voz.habla){let t=o.txt,k=this.c+1,q=o;while(N[k]&&q.dist===0&&k<this.c+3){t+=(N[k].d&&N[k].d===q.d?', y ':', ')+N[k].txt;q=N[k];k++}if(q.dist>=50&&N[k])t+=', '+({50:'cincuenta',80:'ochenta',100:'cien',150:'ciento cincuenta',200:'doscientos'})[q.dist];this.c=k;this.voz.di(t);return t}return null}
  vista(m=3){return this.N.slice(this.i,this.i+m)}}
