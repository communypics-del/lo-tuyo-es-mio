// La carrera por el barco: de quien es cada pieza, los fuertes de los vecinos, espiar, entrar de noche, ruido, bombas y noticias
import * as THREE from 'three';
import {make} from './assets.js';
import {clamp,rng} from './util.js';
import {Obra,CEL,ALT,CAT,GUARDA,MAT} from './obra.js';
import {PIEZAS} from './cosas.js';
import {VIDAS} from './vidas.js';
import * as W from './world.js';
const near=(a,x,z)=>Math.hypot(a.x-x,a.z-z),V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),C=CEL;
export const hash=(...a)=>{let h=2166136261;for(const c of a.join('|'))h=Math.imul(h^c.charCodeAt(0),16777619);h^=h>>>13;h=Math.imul(h,1274126177);return((h^h>>>16)>>>0)/4294967296};
export const pesa=k=>!!PIEZAS[k][1],nom=k=>PIEZAS[k][0],Nom=k=>nom(k)[0].toUpperCase()+nom(k).slice(1),corto=k=>nom(k).replace(/^(el|la|las) /,'');
const y2=L=>L.length<2?L.join(''):L.slice(0,-1).join(', ')+' y '+L[L.length-1];export {y2};
const BASE={bruna:0,olga:1,teo:0,maura:1,ciro:0,vera:1,nico:0,fausto:1},TRAMPAS={bruna:['red','pozo','latas','red'],olga:['latas','ballesta','cepo','mina'],teo:['latas','latas','red','cepo'],maura:['red','cepo','pozo','latas'],ciro:['latas','cepo','red','pozo'],vera:['cepo','red','mina','pozo'],nico:['latas','pozo','red','cepo'],fausto:['latas','cepo','ballesta','red']};
const NT={latas:'alarma de latas',red:'red',cepo:'cepo',pozo:'pozo tapado',ballesta:'ballesta automática',mina:'mina de azufre'};
export const MAXCH=3;
export class Guerra{
  constructor(G){const S=G.S;this.G=G;G.guerra=this;this.cer=new Set();this.ruido=0;this.bombas=[];this.tq=0;this.te=0;
    const F=this.F=new Obra({scene:G.scene,world:G.world,S:{obra:S.fort},ajena:1,ve:o=>this.cer.has(o.d)});G.obra.otra=F;G.obra.fuera=o=>this.derrama(o);F.fuera=o=>this.derrama(o);
    this.pm={};for(const k in PIEZAS){const m=make('z_'+k);m.visible=false;G.scene.add(m);this.pm[k]=m}
    this.rb=[0,1,2].map(i=>{const m=make('b_casco'+i);m.visible=false;G.scene.add(m);return m});
    // marcas rojas sobre las trampas que ya descubriste
    const g=new THREE.OctahedronGeometry(.13),mt=new THREE.MeshBasicMaterial({color:0xff5a3c});this.mk=Array.from({length:14},()=>{const m=new THREE.Mesh(g,mt);m.visible=false;G.scene.add(m);return m});
    this.migra()}
  get S(){return this.G.S}
  // ---------- de quien es cada pieza y donde esta ----------
  migra(){const S=this.S;if(!S.due||!Object.keys(S.due).length){S.due={};for(const id in VIDAS)S.due[VIDAS[id].pieza]=id;S.due.timon=S.reparto?'yo':'nadie';for(const k of S.barco){S.due[k]='yo';S.loc[k]=S.puesto.includes(k)?{t:'barco'}:S.carga.includes(k)?{t:'chata'}:{t:'mano'}}}this.sinc()}
  sinc(){const S=this.S,L=Object.keys(PIEZAS).filter(k=>S.due[k]==='yo');for(const k of L)S.loc[k]??={t:'mano'};S.barco=L;S.carga=L.filter(k=>S.loc[k].t==='chata');S.puesto=L.filter(k=>S.loc[k].t==='barco');const a=S.due.llave!=='silas';S.sil.llave=a?1:0;for(const v of this.G.gen||[])v.s.llevo=S.due[v.pieza]!==v.id?1:0;S.sil.llevo=a?1:0;this.pinta();this.G.barco?.pinta()}
  de(id){const S=this.S;return Object.keys(PIEZAS).filter(k=>S.due[k]===id)}
  get brazos(){const S=this.S;return S.barco.find(k=>S.loc[k]?.t==='brazos')}
  get mano(){const S=this.S;return S.barco.filter(k=>S.loc[k]?.t==='mano')}
  vec(id){return this.G.vec().find(v=>v.id===id)}
  // en el fuerte: siempre el mismo lugar mientras el duenio no cambie
  cont(k){const S=this.S,id=S.due[k],L=this.F.L.filter(o=>o.d===id&&GUARDA[o.t]&&!(o.t!=='tarima'&&o.t!=='caja'&&pesa(k)));if(!L.length)return null;const t=this.vec(id)?.s.tier||0;const P=L.map(o=>({caja:1.4,escondite:.7+t*.2,baul:1,tarima:.9-t*.15})[o.t]);let r=hash(S.seed,k,id,'c')*P.reduce((a,b)=>a+b,0);return L[P.findIndex(p=>(r-=p)<0)]||L[0]}
  lugar(k){const S=this.S,l=S.loc[k],d=S.due[k];if(l?.t==='suelo')return l;if(d==='yo'){if(l.t==='caja'){const o=this.G.obra.L.find(q=>q.id===l.id);return o||null}return l.t==='chata'?this.G.truck.p1:l.t==='barco'?this.G.barco.b:this.G.player.p}if(d==='silas'&&k==='llave')return this.G.silas.p;return this.cont(k)}
  pinta(){const G=this.G,S=this.S;if(!S.reparto){for(const k in this.pm)this.pm[k].visible=false;return}const oc={};for(const k in this.pm){const m=this.pm[k],l=S.loc[k],d=S.due[k];m.visible=false;m.scale.setScalar(1);m.rotation.set(0,hash(k)*6,0);
      if(l?.t==='suelo'){m.position.set(l.x,l.y,l.z);m.visible=true}else{const o=d==='yo'?l?.t==='caja'&&G.obra.L.find(q=>q.id===l.id):d!=='silas'||k!=='llave'?this.cont(k):null;if(o?.t==='tarima'&&(d==='yo'||this.cer.has(o.d))){const n=oc[o.id+d]=(oc[o.id+d]||0)+1;m.position.set(o.x+(n-2)*.55,o.y+.46,o.z);m.scale.setScalar(.62);m.visible=true}}}
    const rv=S.riv,v=rv&&this.vec(rv.id);this.rb.forEach((m,i)=>{m.visible=!!v&&!!v.casa&&i===(rv.p>.7?2:rv.p>.35?1:0);if(m.visible){const q=this.astillero(v);m.position.set(q.x,q.y+1.15,q.z);m.rotation.y=q.a}})}
  astillero(v){if(v._as)return v._as;const c=v.casa0||v.casa;let b=null,m=1e9;for(let a=0;a<6.28;a+=.2)for(let r=10;r<170;r+=4){const x=c.x+Math.cos(a)*r,z=c.z+Math.sin(a)*r,h=W.at(x,z);if(h>.4&&h<1.3&&r<m&&r>17){m=r;b={x,z,y:h,a:a+1.57}}}return v._as=b||{x:c.x+19,z:c.z,y:W.at(c.x+19,c.z),a:0}}
  // si se rompe un mueble, lo de adentro queda en el suelo
  derrama(o){const S=this.S;if(!GUARDA[o.t])return;let i=0;for(const k in PIEZAS){const mia=S.due[k]==='yo'&&S.loc[k]?.t==='caja'&&S.loc[k].id===o.id&&!o.d,suya=o.d&&S.due[k]===o.d&&S.loc[k]?.t!=='suelo'&&this._c?.[k]===o.id;if(mia||suya){const a=i++*2.1;S.loc[k]={t:'suelo',x:o.x+Math.cos(a)*.7,y:o.y+.05,z:o.z+Math.sin(a)*.7}}}if(o.c&&o.t!=='tarima'&&!o.d)for(const q in o.c)if(o.c[q]>0)this.G.give(q,o.c[q]);if(i)this.sinc()}
  // cambia de manos
  toma(k,a,loc){const S=this.S,de=S.due[k];S.due[k]=a;if(a==='yo'){S.loc[k]=loc||(pesa(k)?{t:'chata'}:{t:'mano'});const v=this.vec(de);if(v){v.s.da=0}}else delete S.loc[k];this.sinc();if(a==='yo'){this.G.sfx('level');this.G.xp(80)}this.G.save()}
  // ---------- el fuerte de cada vecino ----------
  sitio(v,i){const q=W.spots.casas[i]||W.spots.casas[0];v.casa0=V((Math.floor(q.x/C)+.5)*C,W.at(q.x,q.z),(Math.floor(q.z/C)+.5)*C);v.giro=hash(this.S.seed,v.id,'g')*4|0;v.q.zona=[0,0,q.t];v.duerme=21.6+hash(this.S.seed,v.id,'d')*2;v.casa=this.loc(v,-4.6,4.4);v.casa.y=v.casa0.y}
  loc(v,x,z){for(let i=0;i<v.giro;i++)[x,z]=[-z,x];return V(v.casa0.x+x,v.casa0.y,v.casa0.z+z)}
  inv(v,p){let x=p.x-v.casa0.x,z=p.z-v.casa0.z;for(let i=0;i<v.giro;i++)[x,z]=[z,-x];return[x,z]}
  plano(v,t){const S=this.S,r=rng(hash(S.seed,v.id,t)*1e9|0),L=[],Y=v.casa0.y,i0=Math.floor(v.casa0.x/C),j0=Math.floor(v.casa0.z/C),q=v.giro,rot=(a,b)=>{for(let i=0;i<q;i++)[a,b]=[-b,a];return[i0+a,j0+b]},b1=BASE[v.id]||0;
    const mH=[0,0,1,2][t]+(b1&&t?1:0),mD=Math.min(2,mH),mR=t<2?0:t===2?b1:1+b1,Wd=t?3:2,Dp=t>1?3:2,a0=-1,a1=a0+Wd-1,bf=-3+Dp-1,dx=a0+(r()*Wd|0),gx=(r()*5|0)-2;
    const ed=(a,b,d,o,x={})=>{let[i,j]=rot(a,b);d=(d+3*q)%4;if(d===2){j++;d=0}if(d===3){i++;d=1}L.push({t:o,m:0,r:d,i,j,l:0,x:d?i*C:(i+.5)*C,z:d?(j+.5)*C:j*C,a:d?Math.PI/2:0,y:Y+(o==='empalizada'||o==='porton'?.1:.14),d:v.id,...x})};
    const ce=(a,b,o,m=0,x={})=>{const[i,j]=rot(a,b);L.push({t:o,m,r:0,i,j,l:0,x:(i+.5)*C,z:(j+.5)*C,a:-q*Math.PI/2,y:Y+.14,d:v.id,...x})};
    const li=(o,x,z,e={})=>{let p=this.loc(v,x,z);if(o==='pozo'){const[X,Z]=W.pozoXZ(p.x,p.z);p=V(X,Y,Z)}L.push({t:o,m:0,r:0,x:p.x,z:p.z,y:Y,a:-q*Math.PI/2,d:v.id,...e})};
    for(let a=a0;a<=a1;a++)for(let b=-3;b<=bf;b++){ce(a,b,'piso',t>1?1:0);ce(a,b,'techo',Math.min(2,mH),{l:1,y:Y+.14+ALT})}
    for(let a=a0;a<=a1;a++){ed(a,bf,2,a===dx?'puerta':'ventana',{m:a===dx?mD:mH,...(a===dx&&t===3?{tranca:1}:{})});ed(a,-3,0,'pared',{m:mH})}for(let b=-3;b<=bf;b++){ed(a0,b,1,'pared',{m:mH});ed(a1,b,3,'pared',{m:mH})}
    let dy=null;if(t>1){dy=a0+((dx-a0+1+(r()*2|0))%3);for(let a=a0;a<=a1;a++)ed(a,-3,2,a===dy?'puerta':'pared',{m:a===dy?Math.min(1,mD):Math.max(0,mH-1)})}
    // muebles: la cama adelante, lo valioso al fondo
    const at=[];for(let a=a0;a<=a1;a++)for(let b=-3;b<=bf;b++)if(!(a===dx&&b===bf)&&!(a===dy&&b<=-2))at.push([a,b,b*2+r()*1.5]);at.sort((p,s)=>p[2]-s[2]);const cama=at.pop();ce(cama[0],cama[1],'cama');for(const o of t>1?['caja','tarima','baul']:['tarima','baul'])if(at.length)ce(...at.shift().slice(0,2),o,0,o==='tarima'?{}:{c:{}});
    if(t)for(let k=-3;k<=3;k++){ed(k,3,2,k===gx?'porton':'empalizada',{m:mR});ed(k,-3,0,'empalizada',{m:mR});ed(-3,k,1,'empalizada',{m:mR});ed(3,k,3,'empalizada',{m:mR})}
    li('antorcha',dx*C+1.5,bf*C+1.7);if(t)li('antorcha',gx*C+1.6,10.2);
    const es=[[-7.2,-1.2],[7.2,-2.6],[6.9,7.2],[-7.2,-6.4]][r()*4|0];li('escondite',es[0],es[1],{oc:1,c:{}});
    // trampas: en los pasos obligados primero
    const ps=[[dx*C,bf*C+3],[gx*C,6.3],[gx*C+(gx>0?-3:3),10.8],[5.6,.4],[-5.8,-1],[0,-10.6],[dx===0?3.6:0,3.4]],us=[];const n=Math.min(4,t+1+(v.id==='vera'?1:0));for(let k=0;k<n;k++){let ty=TRAMPAS[v.id][(k+(r()*2|0))%4];const p=ps[(k+(r()*2|0))%ps.length];if(us.some(u=>Math.hypot(u[0]-p[0],u[1]-p[1])<3.9)||Math.hypot(p[0]-es[0],p[1]-es[1])<3)continue;if(ty==='pozo'&&(Math.abs(p[1]-(bf*C+1.25))<2.4||Math.abs(p[1]-8.75)<2.2))ty='red';us.push(p);li(ty,p[0],p[1],ty==='pozo'?{tapa:1,...(t>1&&b1?{pinchos:1}:{})}:ty==='ballesta'?{a:-q*Math.PI/2}:{})}
    v.fd={dx,gx,bf,dy,t};return L}
  // los puntos por donde pasa: puerta de la casa y porton
  puntos(v){const f=v.fd,z=f.bf*C+1.25,p=(x,q)=>this.loc(v,x,q);v.D=[p(f.dx*C,z-1.05),p(f.dx*C,z+1.05)];v.E=[p(f.gx*C,7.5),p(f.gx*C,10.1)];const c=this.F.L.find(o=>o.d===v.id&&o.t==='cama');v.cama=c?{x:c.x,z:c.z}:v.casa}
  levanta(v,t){this.F.borra(o=>o.d===v.id);this.F.pone(this.plano(v,t));v.s.tier=t;v.s.roto=0;this.puntos(v);v._ls=0;this.pinta();this.G.obra.pasto?.()}
  arma(v){if(v.id==='silas'){v.casa0=v.casa;if(!this.F.L.some(o=>o.d==='silas')){const c=v.casa,a=Math.atan2(-c.x,-c.z)+Math.PI,p=(x,z)=>({x:c.x+x*Math.cos(a)+z*Math.sin(a),z:c.z-x*Math.sin(a)+z*Math.cos(a)}),q=(t,x,z,e)=>{const s=p(x,z);return{t,m:0,r:0,l:-1,...s,y:W.at(s.x,s.z),a,d:'silas',...e}};this.F.pone([q('tarima',4.6,.2,{i:1e4,j:1}),q('latas',-1,7.5),q('cepo',4.4,2.6),q('red',2,-6.4)])}return}
    if(!this.F.L.some(o=>o.d===v.id))this.levanta(v,v.s.tier||0);else{this.plano(v,v.s.tier||0);this.puntos(v)}}
  zona(v,p){const[x,z]=this.inv(v,p),f=v.fd;if(!f)return 0;const Wd=f.t?3:2;if(x>-3.75&&x<-3.75+Wd*C&&z>-8.75&&z<f.bf*C+1.25)return 2;return f.t&&Math.abs(x)<8.75&&Math.abs(z)<8.75?1:0}
  // siguiente punto del camino, por las puertas
  guia(v,p,to){if(!v.fd||!v.D||near(v.casa0,p.x,p.z)>26&&near(v.casa0,to.x,to.z)>26)return to;const a=this.zona(v,p),b=this.zona(v,to);if(a===b)return to;const paso=(q,w)=>near(p,w.x,w.z)<near(q,w.x,w.z)+.3?w:q;const[D0,D1]=v.D,[E0,E1]=v.E;if(a===2)return paso(D0,D1);if(b===2&&(a===1||!v.fd.t))return paso(D1,D0);if(a===1)return paso(E0,E1);return paso(E1,E0)}
  libre(v){return v.s.muerto||v.st==='caido'||v.s.da||v.s.ali||v.s.conf>=80}
  get noche(){const t=this.S.time;return t>20.4||t<5.4}
  dentroDe(){const p=this.G.player.p;let b=null,m=19;for(const v of this.G.vec())if(v.casa0){const d=near(v.casa0,p.x,p.z);if(d<m){m=d;b=v}}return b}
  // ---------- cada cuadro ----------
  paso(dt){const G=this.G,S=this.S,p=G.player.p;if(!S.reparto)return;
    this.tq-=dt;if(this.tq<0){this.tq=.6;const c=new Set();for(const v of G.vec())if(v.casa0&&!G.dentro()&&near(v.casa0,G.cam.position.x,G.cam.position.z)<150)c.add(v.id);if([...c].join()!==[...this.cer].join()){this.cer=c;this.F.dib();this.pinta()}this._c={};for(const k in PIEZAS)this._c[k]=S.due[k]!=='yo'?this.cont(k)?.id:null;this.marcas()}
    this.F.paso(dt);const b=this.brazos;if(b){const m=this.pm[b],f=G.player.face;m.visible=!G.dentro();m.position.set(p.x+Math.sin(f)*.5,p.y+.62,p.z+Math.cos(f)*.5);m.scale.setScalar(.55);m.rotation.y=f}
    // puertas ajenas: se abren para su duenio
    this.tp=(this.tp||0)-dt;if(this.tp<0){this.tp=.15;for(const v of G.vec())if(v.fd&&!v.s.muerto&&this.cer.has(v.id))for(const o of this.F.L)if(o.d===v.id&&o._p){const n=near(o,v.p.x,v.p.z)<1.5&&v.sp>.2&&v.st!=='caido';if(n&&!o.ab){this.F.abrir(o,1);o._au=1}else if(!n&&o.ab&&o._au){this.F.abrir(o,0);o._au=0}}}
    // ruido
    const v=this.aq=G.dentro()||G.conduce()?null:this.dentroDe();let sube=0;const at=v&&!v.s.muerto&&v.st!=='caido'&&v.st!=='pelea'&&!this.libre(v);if(at&&this.noche){const s=G.player.sp||0;sube=s>3.6?17:s>1.5?5:s>.2?.7:0;if(S.luz)sube+=2;sube*=this.sordo()}
    this.ruido=clamp(this.ruido+(sube-(at?4.5:14))*dt,0,110);if(at&&this.ruido>=100&&G.jugando()){this.ruido=0;this.despierta(v)}
    if(v)this.pisadas(v,p);this.ballestas(dt);this.espia(dt);this.fuegos(dt)}
  sordo(){const k=this.S.clima?.k;return k==='tormenta'?.35:k==='lluvia'?.55:k==='niebla'?.85:1}
  suena(n){this.ruido=Math.min(110,this.ruido+n*this.sordo())}
  despierta(v){const G=this.G;if(v.s.muerto||v.st==='caido'||v.st==='pelea')return;if(v.st!=='rutina')return;v.st='pelea';v.tm=0;v.enc=null;G.sfx('no');G.toast(v.n+': «¿Quién anda ahí?». Pelea o corre.');v.s.falta=0;v.s.conf=clamp(v.s.conf-14,0,100);v.s.reb=(v.s.reb||0)+1}
  marcas(){const p=this.G.player.p,S=this.S;let i=0;if(!this.G.dentro())for(const o of this.F.L){if(i>=14)break;if(!NT[o.t]||!o.vi||o.t==='red'&&!o.on||o.off||near(o,p.x,p.z)>34)continue;const m=this.mk[i++];m.position.set(o.x,(o.y0||o.y)+1.25,o.z);m.visible=true}for(;i<14;i++)this.mk[i].visible=false}
  // ---------- trampas ajenas ----------
  pisadas(v,p){const G=this.G;if(G.player.rag||!G.jugando()||p.y>v.casa0.y+1.6)return;for(const o of this.F.L){if(o.d!==v.id||!NT[o.t]||o.off||o.t==='pozo'||Math.abs(o.x-p.x)>2.2||Math.abs(o.z-p.z)>2.2||this.libre(v)&&!v.s.muerto)continue;const d=near(o,p.x,p.z);
      if(o.t==='red'&&o.on&&d<.85){o.on=0;o.vi=1;this.F.dib();G.sfx('crash');G.toast('¡Una red! '+v.n+' sabe poner trampas.');G.enreda();this.suena(45)}
      else if(o.t==='latas'&&d<1.3&&!(o._t>this.G.T)){o._t=this.G.T+8;o.vi=1;G.sfx('latas');G.toast('¡Latas! Quédate quieto un momento.');this.suena(62)}
      else if(o.t==='cepo'&&d<.6){o.off=1;o.vi=1;this.F.dib();G.sfx('crash');G.toast('¡Un cepo! Te muerde la pierna.');G.dano(24);G.enreda();this.suena(35)}
      else if(o.t==='mina'&&d<.7){this.F.quita(o);G.toast('¡Una mina!');this.explota(o.x,o.y+.2,o.z,42)}}}
  ballestas(dt){const G=this.G,S=this.S,tira=(o,q,fn)=>{const dx=q.x-o.x,dz=q.z-o.z,d=Math.hypot(dx,dz);if(d>7.5||d<.5||(dx*Math.sin(o.a)+dz*Math.cos(o.a))/d<.72||o._r>0)return;o._r=3.4;o.vi=1;G.sfx('jump');for(let i=1;i<7;i++)G.puff(o.x+dx*i/7,o.y+1+(q.y+1-o.y-1)*i/7,o.z+dz*i/7,{c:['#efe6d2'],sp:.1,l:.25,s:.05});fn()};const p=G.player.p,v=this.aq;
    if(v&&!this.libre(v)&&G.jugando()&&(this.noche||v.st==='pelea'))for(const o of this.F.L)if(o.t==='ballesta'&&o.d===v.id&&!o.off){o._r=(o._r||0)-dt;tira(o,p,()=>{G.toast('Una ballesta automática te da en el hombro');G.dano(17);this.suena(25)})}
    for(const o of G.obra.L)if(o.t==='ballesta'){o._r=(o._r||0)-dt;for(const w of G.vec())if(['entrar','robo','huir'].includes(w.st))tira(o,w.p,()=>w.recibe(38,o))}}
  // ---------- espiar de dia ----------
  espia(dt){const G=this.G,S=this.S,p=G.player.p;this.esp=null;if(this.noche||G.conduce()||G.dentro()||(G.player.sp||0)>.8||!G.jugando())return;const R=S.prisma?88:46,y=G.yaw();let b=null,m=.78;for(const v of G.vec())if(v.casa0&&!v.s.muerto&&v.id!=='silas'){const dx=v.casa0.x-p.x,dz=v.casa0.z-p.z,d=Math.hypot(dx,dz);if(d>R||d<13)continue;const c=(-dx*Math.sin(y)-dz*Math.cos(y))/d;if(c>m){m=c;b=v}}if(!b)return;const I=S.int[b.id]??={n:0};if(I.n>=1&&(I.t!==b.s.tier||S.day-I.d>5))I.n=0;if(I.n>=1)return;this.esp=b;I.n=Math.min(1,I.n+dt/(S.prisma?11:22)*(G.clima?.niebla>.007?.4:1));if(I.n>=1){I.d=S.day;I.t=b.s.tier;for(const o of this.F.L)if(o.d===b.id){if(NT[o.t])o.vi=1;if(o.t==='escondite')o.oc=0}this.F.dib();this.pinta();G.xp(30);G.sfx('level');G.save();this.informe(b)}}
  sabe(v){const I=this.S.int[v.id];return I?.n>=1}
  texto(v){const f=this.F.L.filter(o=>o.d===v.id),mp=f.find(o=>o.t==='pared')?.m||0,pu=f.find(o=>o.t==='puerta'),mu=f.find(o=>o.t==='empalizada'),tr={};for(const o of f)if(NT[o.t]&&!o.off&&!(o.t==='red'&&!o.on))tr[o.t]=(tr[o.t]||0)+1;const pz=this.de(v.id),H=h=>String(h|0).padStart(2,'0')+':'+(h%1>.5?'30':'00');
    const dn={tarima:'a la vista, sobre una tarima',baul:'en el baúl',caja:'en una caja fuerte: hace falta un explosivo o la combinación',escondite:'en un cajón enterrado en el patio'};
    return'Paredes de '+MAT[mp].toLowerCase()+', puerta de '+MAT[pu?.m||0].toLowerCase()+(pu?.tranca?' con tranca':'')+(mu?', muralla de '+MAT[mu.m].toLowerCase():', sin muralla')+'.\nTrampas: '+(Object.entries(tr).map(([k,n])=>n>1?n+' × '+NT[k]:NT[k]).join(', ')||'ninguna')+'.\nSe acuesta a las '+H(v.duerme)+'.\n'+(pz.length?pz.map(k=>Nom(k)+': '+(dn[this.cont(k)?.t]||'no la viste')).join('.\n')+'.':'No tiene ninguna pieza del barco.')}
  consejo(v){const f=this.F.L.filter(o=>o.d===v.id),pu=f.find(o=>o.t==='puerta'),T=[];if(pu?.m===2)T.push('cizalla o explosivo para la puerta');else if(pu?.tranca)T.push('algo que rompa la tranca');else T.push('ganzúas para la puerta');if(f.find(o=>o.t==='piso')?.m===0)T.push('una pala: el piso de madera se puede pasar por abajo');if(this.de(v.id).some(k=>this.cont(k)?.t==='caja'))T.push('un explosivo para la caja fuerte');if(this.de(v.id).some(pesa))T.push('la chata cerca, porque hay piezas pesadas');return'Conviene llevar: '+y2(T)+'.'}
  async informe(v){const G=this.G;await G.pausa(()=>G.card('Espiaste el fuerte de '+v.n,this.texto(v)+'\n\n'+this.consejo(v)+'\n\nLas trampas quedan marcadas. Vuelve de noche.',['Guardar el dato']))}
  // ---------- entrar ----------
  acciones(L,add,p){const G=this.G,S=this.S,b=this.brazos;
    // piezas sueltas y la que llevas en brazos
    for(const k in PIEZAS){const l=S.loc[k];if(l?.t==='suelo'&&Math.abs(l.y-p.y)<1.8)add(l.x,l.z,1.9,'Levantar '+corto(k).split(' ')[0],()=>this.levantar(k),-.3)}
    if(b){const t=G.truck.p1;if(S.truck&&near(t,p.x,p.z)<4.2)L.push([-.5,'Cargar en la chata',()=>{if(S.carga.length>=MAXCH){G.toast('La chata lleva '+MAXCH+' piezas pesadas por viaje. Descarga primero.');return}G.act('crouch',.9,.6,()=>{S.loc[b]={t:'chata'};this.sinc();G.sfx('wood');G.toast(Nom(b)+' en la chata ('+S.carga.length+' de '+MAXCH+')');G.save()})}]);else L.push([.9,'Soltar '+corto(b).split(' ')[0],()=>this.suelta(b)])}
    const v=this.aq;if(!v)return;const lib=this.libre(v);
    for(const o of this.F.L){if(o.d!==v.id||Math.abs(o.x-p.x)>3||Math.abs(o.z-p.z)>3||Math.abs((o.y0||o.y)-p.y)>1.7)continue;
      if(o._p){if(lib||o.ab)add(o.x,o.z,1.8,o.ab?'Cerrar puerta':'Abrir puerta',()=>{this.F.abrir(o);o._au=0;G.sfx('wood')},.12);else add(o.x,o.z,1.9,this.gm===o?'Golpear':'Forzar puerta',()=>this.fuerza(v,o),.05)}
      else if(CAT[o.t].e&&!lib)add(o.x,o.z,1.7,this.gm===o?'Golpear':'Atravesar muro',()=>this.fuerza(v,o),.35);
      else if(GUARDA[o.t]&&!o.oc)add(o.x,o.z,1.9,{tarima:'Revisar tarima',baul:'Abrir baúl ajeno',caja:'Caja fuerte',escondite:'Desenterrar'}[o.t],()=>this.revisa(v,o),-.12);
      else if(NT[o.t]&&o.vi&&!o.off&&o.t!=='pozo'&&!(o.t==='red'&&!o.on)&&!(lib&&!v.s.muerto))add(o.x,o.z,2,'Desarmar '+({latas:'latas',red:'red',cepo:'cepo',ballesta:'ballesta',mina:'mina'}[o.t]),()=>{G.face(o.x,o.z);G.act('crouch',1.7,1.4,()=>{o.off=1;if(o.t==='red')o.on=0;this.F.quita(o);const r={cepo:['iron',3],latas:['wood',1],red:['wood',2],ballesta:['iron',3],mina:['azu',2]}[o.t];const n=G.give(...r);G.sfx('pick');G.xp(8);G.toast('Desarmada'+(n?': +'+n+' de '+G.NAMES[r[0]].toLowerCase():''))})},-.2)}
    const rv=S.riv;if(rv?.id===v.id||rv){const w=this.vec(rv.id),q=w?.casa&&this.astillero(w);if(q&&near(q,p.x,p.z)<4.6)L.push([-.1,'Sabotear el barco',()=>this.sabotea(w,q)])}}
  sabotea(w,q){const G=this.G,S=this.S;if(!this.noche&&!w.s.muerto&&w.st!=='caido'){G.toast('De día te verían desde la casa. Vuelve de noche.');return}if(!S.axe){G.toast('Hace falta un hacha');return}G.face(q.x,q.z);G.act('chop',3.1,2.8,()=>{S.riv.p=Math.max(0,S.riv.p-.4);S.riv.av=0;this.pinta();G.sfx('crash');G.xp(50);this.suena(40);G.toast(S.riv.p>0?'Le rompes el casco. '+w.n+' tiene para varios días más.':'El barco de '+w.n+' queda hecho leña');w.s.conf=clamp(w.s.conf-12,0,100);G.save()},t=>{const n=t/.62|0;if(n!==this.kk){this.kk=n;G.sfx('chop')}})}
  levantar(k){const G=this.G,S=this.S;if(pesa(k)&&this.brazos){G.toast('Ya llevas una pieza en brazos');return}const l=S.loc[k];G.face(l.x,l.z);G.act('crouch',.9,.6,()=>{const de=S.due[k];this.toma(k,'yo',{t:pesa(k)?'brazos':'mano'});const v=this.vec(de);if(v&&!v.s.muerto&&!v.s.ali)v.s.falta=1;G.toast(pesa(k)?'Cargas '+nom(k)+' en brazos. Vas a caminar lento: llega a la chata.':'Tienes '+nom(k)+': '+S.barco.length+' de 10')})}
  suelta(k,x,z){const G=this.G,p=G.player.p,f=G.player.face;x??=p.x+Math.sin(f)*.8;z??=p.z+Math.cos(f)*.8;this.S.loc[k]={t:'suelo',x,y:Math.max(0,G.obra.altoSuelo(x,z,p.y)),z};this.sinc();G.sfx('wood');G.save()}
  opciones(v,o){const S=this.S,I=S.inv,O=[],pt=!!o._p,hp=Math.ceil(o.hp),add=(t,f)=>O.push([t,f]);
    if(pt&&S.ganzua>0&&o.m<2&&!o.tranca)add('Ganzúa (tienes '+S.ganzua+'): en silencio',()=>this.gan(v,o));
    if(pt&&S.cizalla&&o.m===2)add('Cizalla: poco ruido, unos segundos',()=>this.corta(v,o));
    if(S.axe&&o.m===0)add('Hacha: '+Math.ceil(hp/15)+' golpes, se oye',()=>this.pega(v,o,'axe'));if(S.pico&&(o.m===1||o.m===2&&S.picoh||o.m===3&&S.picoh||o.m===0&&!S.axe)){const d=this.dan(o,'pico');add('Pico: '+Math.ceil(hp/d)+' golpes, se oye mucho',()=>this.pega(v,o,'pico'))}
    if(S.pala&&!(this.zona(v,this.G.player.p)===2)){const f=this.F.L.find(q=>q.d===v.id&&q.t==='piso');add(CAT[o.t].e&&(o.t==='empalizada'||o.t==='porton')||f?.m===0?'Pala: pasar por debajo, casi sin ruido':'Pala: el piso es de piedra, no se puede',()=>this.tunel(v,o,f))}
    if(S.bomba>0)add('Explosivo (tienes '+S.bomba+'): se oye en toda la zona',()=>this.pone(o));add('Dejarlo',null);return O}
  dan(o,t){return t==='axe'?15:o.m===3?26:o.m===2?20:S_(this).picoh?34:17}
  async fuerza(v,o){const G=this.G;if(this.gm===o&&this.gt){this.pega(v,o,this.gt);return}if(!this.noche&&!['caido'].includes(v.st)&&near(v.p,o.x,o.z)<22){G.toast('De día '+v.n+' te vería. Espía ahora y vuelve cuando duerma.');return}const O=this.opciones(v,o);if(O.length<2){G.toast('No traes nada para pasar por aquí. Una ganzúa, un hacha, un pico, una pala o un explosivo.');return}
    const r=await G.pausa(()=>G.card((o._p?CAT[o.t].t:'Muro')+' de '+MAT[o.m].toLowerCase()+(o.tranca?' con tranca':''),'¿Cómo quieres pasar?',O.map(q=>q[0])));O[r][1]?.()}
  gan(v,o){const G=this.G,S=this.S;G.face(o.x,o.z);G.act('crouch',2.6,2.3,()=>{const ok=Math.random()<.72;if(Math.random()<.4){S.ganzua--;G.toast(ok?'La ganzúa se rompe, pero la puerta abre':'La ganzúa se rompe adentro')}if(ok){this.F.abrir(o,1);o._au=0;G.sfx('wood');G.xp(12)}else{G.sfx('no');this.suena(14)}this.suena(4)})}
  corta(v,o){const G=this.G;G.face(o.x,o.z);G.act('crouch',5,4.6,()=>{this.F.abrir(o,1);o._au=0;o.roto=1;G.sfx('roca');G.xp(15);this.suena(24)},t=>{const n=t|0;if(n!==this.kk){this.kk=n;G.sfx('roca');this.suena(7)}})}
  pega(v,o,t){const G=this.G;this.gm=o;this.gt=t;G.face(o.x,o.z);const m=o.m;G.act('chop',.62,.4,()=>{if(!this.F.L.includes(o)){this.gm=null;return}G.sfx(m?'roca':'chop');G.tiembla(.05);this.suena(m===0?15:m===1?12:17);G.puff(o.x,o.y+1.1,o.z,{c:m?['#9a938a','#6f6a63']:['#c79a62','#8c6240'],sp:3,up:1.5,g:9,l:.6,s:.06});if(this.F.golpe(o,this.dan(o,t))){G.sfx('crash');v.s.roto=1;this.gm=null;G.xp(10);this.suena(18)}});G.tool(t==='axe'?'axe':'pico')}
  tunel(v,o,f){const G=this.G,muro=o.t==='empalizada'||o.t==='porton';if(!muro&&f?.m){G.toast('El piso es de piedra: por abajo no se pasa');return}const p=G.player.p;G.face(o.x,o.z);G.act('chop',6,5.7,()=>{const c=Math.abs(Math.sin(o.a))>.5,s=c?Math.sign(o.x-p.x)||1:0,k=c?0:Math.sign(o.z-p.z)||1,x=o.x+s*1.15,z=o.z+k*1.15;G.player.tp(x,G.obra.altoSuelo(x,z,o.y+1)+.1,z);G.act('getup',.8,.1,()=>{});G.xp(15);this.suena(10)},t=>{const n=t*2|0;if(n!==this.kk){this.kk=n;G.sfx('step');this.suena(1.5);for(let i=0;i<5;i++)G.puff(p.x,p.y+.1,p.z,{c:['#8c6a42','#b89c6c'],sp:2.2,up:2,g:8,l:.6})}});G.tool('pala')}
  async revisa(v,o){const G=this.G,S=this.S,ks=this.de(v.id).filter(k=>S.loc[k]?.t!=='suelo'&&!(k==='llave'&&v.id==='silas')&&this.cont(k)===o),lib=this.libre(v),des=v.s.muerto||v.st==='caido';G.face(o.x,o.z);
    if(o.t==='caja'&&!v.s.comb&&!v.s.ali){if(S.bomba>0){const r=await G.pausa(()=>G.card('Caja fuerte','No hay ganzúa que sirva. Hace falta la combinación o un explosivo.',['Usar un explosivo ('+S.bomba+')','Dejarla']));if(r===0)this.pone(o)}else G.toast('La caja fuerte pide una combinación. O un explosivo.');return}
    if(!lib&&!des&&!this.noche&&v.ve){v.pillado&&await G.pausa(()=>v.pillado());return}
    const O=[],F=[];for(const k of ks){O.push('Llevarte '+nom(k)+(pesa(k)?' (en brazos)':''));F.push(()=>this.roba(v,k))}
    if(o.t!=='tarima'&&v.s.hd!==S.day){O.push('Llevarte sus cosas');F.push(()=>v.saquea())}O.push('Cerrar');
    if(O.length<2){G.toast('No hay nada adentro');return}G.act('crouch',o.t==='escondite'?2.6:.8,o.t==='escondite'?2.3:.6,async()=>{this.suena(o.t==='escondite'?12:6);const r=await G.pausa(()=>G.card(o.t==='escondite'?'Un cajón enterrado':CAT[o.t].t+' de '+v.n,ks.length?'Aquí está lo que buscabas.':'Ninguna pieza del barco aquí.',O));F[r]?.()});if(o.t==='escondite')G.tool('pala')}
  roba(v,k){const G=this.G,S=this.S,des=v.s.muerto||v.st==='caido',da=v.s.da===k||v.s.da===1&&k===v.pieza||v.s.ali&&v.s.da;if(!da&&!des&&!this.noche){G.toast('De día es imposible: '+v.n+' anda cerca. Espía, prepárate y vuelve de noche.');G.sfx('no');return}if(pesa(k)&&this.brazos){G.toast('Ya llevas una pieza en brazos');return}
    this.toma(k,'yo',{t:pesa(k)?'brazos':'mano'});if(!da&&!v.s.muerto){v.s.falta=1;v.s.rob++;v.s.conf=clamp(v.s.conf-24,0,100);this.suena(8)}G.toast((da?'Te llevas ':'¡Es tuya! ')+Nom(k)+': '+S.barco.length+' de 10'+(pesa(k)?'. Llévala hasta la chata.':''))}
  // ---------- explosivos ----------
  pone(o){const G=this.G,S=this.S;G.face(o.x,o.z);G.act('crouch',1,.7,()=>{S.bomba--;const p=G.player.p;this.bomba(p.x+(o.x-p.x)*.6,o.y,p.z+(o.z-p.z)*.6);G.toast('¡Aléjate! Tres segundos.')})}
  bomba(x,y,z){const m=make('p_mina');m.position.set(x,y,z);this.G.scene.add(m);this.bombas.push({m,x,y,z,t:3.2})}
  fuegos(dt){for(let i=this.bombas.length-1;i>=0;i--){const b=this.bombas[i];b.t-=dt;if(Math.random()<dt*40)this.G.puff(b.x,b.y+.3,b.z,{c:['#ffd76a','#ff8a2a'],sp:1.4,up:1.6,l:.3,s:.04,e:4});if(b.t<=0){this.G.scene.remove(b.m);this.bombas.splice(i,1);this.explota(b.x,b.y+.5,b.z,70)}}}
  explota(x,y,z,dm){const G=this.G,S=this.S,p=G.player.p;G.sfx('bum');G.tiembla(.5);for(let i=0;i<46;i++)G.puff(x,y,z,{c:i%3?['#ffb040','#ff6a1c','#ffe08a']:['#4a4340','#6d6664'],w:1,sp:9,up:4,g:i%3?4:-1,l:i%3?.6:2.4,s:i%3?.3:.5,gr:2.4,e:i%3?3:0});this._c={};for(const k in PIEZAS)this._c[k]=S.due[k]!=='yo'?this.cont(k)?.id:null;
    for(const O of[this.F,G.obra])for(const o of[...O.L]){if(o.t==='pozo'||o.t==='piso'||!O.L.includes(o))continue;const d=Math.hypot(o.x-x,(o.y+(CAT[o.t].e?1:.3)-y)*.6,o.z-z);if(d<3.3){const v=o.d&&this.vec(o.d);if(v)v.s.roto=1;if(o.t==='mina'){O.quita(o);setTimeout(()=>this.explota(o.x,o.y+.2,o.z,42),220);continue}O.golpe(o,d<2.1?760:240)}}
    const d=Math.hypot(p.x-x,p.y+.8-y,p.z-z);if(d<5.5&&!G.conduce()){const f=1-d/5.5;G.dano(dm*f);if(f>.2)G.vuela((p.x-x)/d*7*f,4*f,(p.z-z)/d*7*f)}
    for(const v of G.vec()){if(v.s.muerto||!v.casa)continue;const e=near(v.p,x,z);if(e<4.5)v.recibe(dm*1.3*(1-e/6),{x,z});else if(e<48&&v.st==='rutina'&&!v.s.ali&&near(p,x,z)<30)this.despierta(v)}for(const b of G.fauna.L)if(b.act&&near(b.p,x,z)<5)G.fauna.golpea(b,6)}
  // ---------- la isla se mueve sola ----------
  noti(t){const S=this.S;S.noti.unshift('Día '+S.day+'. '+t);S.noti.length=Math.min(S.noti.length,14);this.nn=1}
  amb(id){return hash(this.S.seed,id,'a')}
  amanece(){const G=this.G,S=this.S,d=S.day-S.dr,V9=G.vec(),viv=V9.filter(v=>!v.s.muerto),R=Math.random;for(const k in S.loc)if(S.due[k]!=='yo'&&S.loc[k]?.t==='suelo'){const v=this.vec(S.due[k]);if(v&&!v.s.muerto)delete S.loc[k]}
    for(const v of viv){v.s.hp=Math.min(100,(v.s.hp??100)+45);if(v.id==='silas'||!v.casa0)continue;const t=Math.min(3,((d+this.amb(v.id)*3)/4.2|0)+(v.s.rob>1?1:0));const lejos=near(v.casa0,G.player.p.x,G.player.p.z)>70;if(lejos&&(t>v.s.tier||v.s.roto&&!v.s.mal)){this.levanta(v,Math.max(t,v.s.tier))}}
    if(d<1)return;
    // se roban entre ellos: los mas ambiciosos juntan cada vez mas
    let n=0;for(const v of[...viv].sort(()=>R()-.5)){if(n>=(d<9?1:2))break;if(v.s.preso||v.s.mal>=S.day||v.st==='caido')continue;const pr=.12+VIDAS[v.id].mano*.16+(this.amb(v.id)>.6?.24:0)+this.de(v.id).length*.05;if(R()>pr)continue;let T=Object.keys(PIEZAS).filter(k=>S.due[k]!=='yo'&&S.due[k]!=='nadie'&&S.due[k]!==v.id);if(v.s.sosp){const q=T.filter(k=>S.due[k]===v.s.sosp);if(q.length)T=q;v.s.sosp=null}if(!T.length)continue;const k=T[R()*T.length|0],o=this.vec(S.due[k]);if(!o)continue;if(!o.s.muerto&&R()<.3+(o.s.tier||0)*.1-(this.amb(v.id)>.6?.15:0)+(S.riv?.id===o.id?.22:0)+(d<12&&this.de(v.id).length>3?.45:0)){if(R()<.5)this.noti(v.n+' quiso entrar en lo de '+o.n+' y salió corriendo.');continue}
      S.due[k]=v.id;delete S.loc[k];o.s.falta=1;o.s.sosp=v.id;n++;this.noti('A '+o.n+' le falta '+nom(k)+'. Dicen que fue '+v.n+'.')}
    // con el tiempo se juntan de a dos: una pieza a cambio de un lugar en el barco
    {const A=viv.filter(v=>v.id!=='silas'&&!v.s.ali&&!v.s.preso&&v.st!=='caido').sort((a,b)=>this.de(b.id).length-this.de(a.id).length),v=S.riv&&A.find(q=>q.id===S.riv.id)||A[0],o=v&&A.filter(q=>q!==v&&this.de(q.id).length&&q.s.conf<70).sort(()=>R()-.5)[0];if(o&&d>=14&&d-(S.ual||0)>3&&R()<.16+(d-14)*.018){const k=this.de(o.id)[0];S.ual=d;S.due[k]=v.id;delete S.loc[k];this.noti(o.n+' le dio '+nom(k)+' a '+v.n+' a cambio de un lugar en su barco.')}}
    // el que va ganando empieza su propio barco
    const lid=viv.map(v=>[this.de(v.id).length,v]).sort((a,b)=>b[0]-a[0])[0];
    if(lid&&lid[0]>=5&&(!S.riv||this.de(S.riv.id).length<4)){S.riv={id:lid[1].id,p:S.riv?.id===lid[1].id?S.riv.p:0,av:0};if(!S.riv.p)this.noti(lid[1].n+' junta '+lid[0]+' piezas y armó un astillero en la orilla. Construye su propio barco.')}
    if(S.riv){const v=this.vec(S.riv.id),c=this.de(S.riv.id).length;if(!v||v.s.muerto){S.riv=null}else if(c>=5&&!(v.s.mal>=S.day)){S.riv.p=Math.min(1,S.riv.p+.05+(c-5)*.02);if(S.riv.p>=1){if(S.riv.av){S.riv.fin=1}else{S.riv.av=1;this.noti('¡'+v.n+' termina su barco! Zarpa mañana al amanecer. Rómpele el casco o quítale piezas esta noche.')}}else if(S.riv.p>.5&&!S.riv.m){S.riv.m=1;G.foto();this.noti('El barco de '+v.n+' ya va por la mitad.')}}else if(c<5)S.riv.av=0}
    this.sinc()}
  resumen(){const S=this.S,L=this.G.vec().filter(v=>!v.s.muerto).map(v=>[v.n,this.de(v.id).length]).sort((a,b)=>b[1]-a[1]);return{yo:S.barco.length,L}}
  // ---------- lo tuyo tambien corre peligro ----------
  blancos(){const G=this.G,S=this.S,L=[];for(const k of S.barco){const l=S.loc[k];if(l.t==='caja'){const o=G.obra.L.find(q=>q.id===l.id);if(o)L.push({k,o,w:{tarima:1.6,baul:1.3,caja:.5,escondite:.12}[o.t]})}else if(l.t==='suelo')L.push({k,x:l.x,y:l.y,z:l.z,w:2.2});else if(l.t==='chata'&&near(G.truck.p1,G.player.p.x,G.player.p.z)>9)L.push({k,x:G.truck.p1.x,y:G.truck.p1.y-.8,z:G.truck.p1.z,w:1.5});else if(l.t==='barco'&&!S.flota)L.push({k,x:G.barco.b.x+2.4,y:W.at(G.barco.b.x+2.4,G.barco.b.z),z:G.barco.b.z,w:.7})}return L}
  elige(v){const L=this.blancos();if(!L.length)return null;let r=Math.random()*L.reduce((a,b)=>a+b.w,0);return L.find(q=>(r-=q.w)<=0)||L[0]}
  pierde(k,v){const S=this.S;S.due[k]=v.id;delete S.loc[k];v.s.sosp=null;this.sinc();this.noti(v.n+' te robó '+nom(k)+'.');this.G.save()}
}
const S_=g=>g.S;
