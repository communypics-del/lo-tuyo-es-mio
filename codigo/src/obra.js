// Construccion: casa, muebles, defensas, pozos y trampas. Piezas en una cuadricula, con apoyo estructural de verdad.
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {make,mat,props} from './assets.js';
import {clamp,rng} from './util.js';
import * as W from './world.js';
export const CEL=2.5,ALT=2.6,MAT=['Madera','Piedra','Hierro'],MK=['wood','stone','iron'],HP=[45,130,320];
// ---------- modelos hechos con cajas y las texturas del juego ----------
export function caja(L,m,w,h,d,x,y,z,o={}){const g=new THREE.BoxGeometry(w,h,d),u=g.attributes.uv,n=g.attributes.normal,p=g.attributes.position,k=o.k||.9,s=o.s??((x*7.3+y*3.1+z*5.7)%1);for(let i=0;i<p.count;i++){const X=p.getX(i),Y=p.getY(i),Z=p.getZ(i),a=Math.abs(n.getX(i))>.5?[Z,Y]:Math.abs(n.getY(i))>.5?[X,Z]:[X,Y];if(o.v)a.reverse();u.setXY(i,a[0]*k+s,a[1]*k+s*.7)}
  if(o.p){for(let i=0;i<p.count;i++)if(p.getY(i)>0){p.setX(i,p.getX(i)*o.p);p.setZ(i,p.getZ(i)*o.p)}g.computeVertexNormals()}
  if(o.rx)g.rotateX(o.rx);if(o.ry)g.rotateY(o.ry);if(o.rz)g.rotateZ(o.rz);g.translate(x,y,z);const t=(o.t??1)*(.9+.2*Math.abs((x*3.7+z*2.3+y*1.9)%1)),c=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const q=t*(p.getY(i)<.06&&!o.c?.72:1);for(let k=0;k<3;k++)c[i*3+k]=q*(o.c?o.c[k]:1)}g.setAttribute('color',new THREE.BufferAttribute(c,3));(L[m]??=[]).push(g)}
export const fin=(n,L)=>props[n]=Object.entries(L).map(([m,g])=>({geometry:mergeGeometries(g.map(x=>x.index?x.toNonIndexed():x)),material:mat(m)}));
const C2=CEL/2,GR=.16;
function tablas(L,m,x0,x1,y0,y1,n,o={}){const w=(x1-x0)/n;for(let i=0;i<n;i++)caja(L,m,w-.02,y1-y0-(i%3)*.012,o.d||.09,x0+w*(i+.5),(y0+y1)/2,(i%2)*.012+(o.z||0),{v:1,s:i*.37})}
function bloques(L,x0,x1,y0,y1,r){const h=(y1-y0)/Math.round((y1-y0)/.5);for(let y=y0,j=0;y<y1-.01;y+=h,j++){let x=x0;while(x<x1-.01){let w=.55+r()*.4;if(x1-x-w<.3)w=x1-x;if(j%2&&x===x0)w=Math.min(w,.45);w=Math.min(w,x1-x);caja(L,'rock',w-.025,h-.025,.22+r()*.07,x+w/2,y+h/2,(r()-.5)*.03,{s:r(),k:.6,t:.85+r()*.3});x+=w}}caja(L,'rock',x1-x0,y1-y0,.16,(x0+x1)/2,(y0+y1)/2,0,{t:.4})}
function chapas(L,x0,x1,y0,y1){caja(L,'metal',x1-x0,y1-y0,.07,(x0+x1)/2,(y0+y1)/2,0,{k:.7});for(let x=x0+.06;x<=x1;x+=Math.max(.3,(x1-x0-.12)/4))caja(L,'rust',.07,y1-y0,.15,Math.min(x,x1-.05),(y0+y1)/2,0)}
const lleno=(L,m,...a)=>m===0?tablas(L,'wood',a[0],a[1],a[2],a[3],Math.max(1,Math.round((a[1]-a[0])/.36))):m===1?bloques(L,...a,rng(a[0]*9+a[2]*31+7|0)):chapas(L,...a);
const viga=['darkwood','darkwood','rust'];
export function modelos(){
  for(let m=0;m<3;m++){let L={};
    const piso=(L,fondo)=>{if(m===0)for(let i=0;i<7;i++)caja(L,'wood',CEL-.02,.09,CEL/7-.02,0,-.045,-C2+CEL/7*(i+.5),{s:i*.31});else if(m===1){for(let i=0;i<3;i++)for(let j=0;j<3;j++)caja(L,'rock',CEL/3-.02,.1,CEL/3-.02,(i-1)*CEL/3,-.05,(j-1)*CEL/3,{s:(i*3+j)*.23,k:.6,t:.95})}else caja(L,'metal',CEL,.08,CEL,0,-.04,0,{k:.5});
      for(const s of[-1,1]){caja(L,viga[m],CEL,.14,.14,0,-.16,s*(C2-.1));caja(L,viga[m],.14,.14,CEL,s*(C2-.1),-.17,0)}if(fondo)for(const a of[-1,1])for(const b of[-1,1])caja(L,m===1?'rock':'darkwood',.2,1.9,.2,a*(C2-.12),-1.1,b*(C2-.12),{v:1})};
    piso(L,1);fin('p_piso'+m,L);L={};piso(L,0);fin('p_techo'+m,L);
    // pared: plano XY, centrada en x, desde y=0
    const marco=L=>{for(const s of[-1,1])caja(L,viga[m],.15,ALT-.03,GR,s*(C2-.07),(ALT-.03)/2,0,{v:1})};
    L={};lleno(L,m,-C2,C2,0,ALT-.01);marco(L);if(m===0)for(const y of[.45,1.95])caja(L,'darkwood',CEL-.1,.13,.05,0,y,.075);fin('p_pared'+m,L);
    L={};lleno(L,m,-C2,C2,0,.95);lleno(L,m,-C2,C2,1.85,ALT-.01);lleno(L,m,-C2,-.5,.95,1.85);lleno(L,m,.5,C2,.95,1.85);marco(L);for(const y of[.95,1.85])caja(L,viga[m],1.15,.09,.22,0,y,0);caja(L,viga[m],.06,.9,.06,0,1.4,0);caja(L,viga[m],1,.06,.06,0,1.4,0);fin('p_ventana'+m,L);
    L={};lleno(L,m,-C2,-.58,0,ALT-.01);lleno(L,m,.58,C2,0,ALT-.01);lleno(L,m,-.58,.58,2.12,ALT-.01);marco(L);for(const s of[-1,1])caja(L,viga[m],.1,2.15,.2,s*.58,1.07,0,{v:1});caja(L,viga[m],1.26,.1,.2,0,2.14,0);fin('p_puerta'+m,L);
    // hoja: el eje esta en x=0
    L={};if(m===2){caja(L,'metal',1.04,2.02,.08,.52,1.04,0,{k:.6});for(const y of[.3,1.04,1.78])caja(L,'rust',1.04,.1,.12,.52,y,0)}else{for(let i=0;i<4;i++)caja(L,m?'darkwood':'driftwood',.25,2.02,.07,.13+i*.26,1.04,0,{v:1,s:i*.4});for(const y of[.35,1.75])caja(L,m?'rust':'darkwood',1,.12,.11,.52,y,0)}caja(L,'chrome',.06,.12,.18,.93,1.02,0);fin('p_hoja'+m,L);
    // tejado: sube hacia -z
    L={};const an=Math.atan2(1.25,CEL),la=Math.hypot(1.25,CEL);const cub=['thatch','darkwood','metal'][m];if(m===2)caja(L,cub,CEL+.04,.07,la+.3,0,.68,.02,{rx:an});else for(let i=0;i<4;i++)caja(L,cub,CEL+.06,m?.07:.17,la/4+.14,0,.1+(3.5-i)*1.25/4+.06,-C2+CEL/4*(i+.5),{rx:an-.09,s:i*.3});for(const s of[-1,1])caja(L,viga[m],.1,.12,la,s*(C2-.06),.6,0,{rx:an});
    for(const s of[-1,1])for(let i=0;i<5;i++){const z=-C2+CEL/5*(i+.5),h=1.25*(1-(i+.5)/5);caja(L,m===2?'metal':m===1?'rock':'wood',.07,h,CEL/5-.02,s*(C2-.05),h/2,z,{v:1,s:i*.3})}fin('p_tejado'+m,L);
    L={};for(let i=0;i<9;i++)caja(L,['wood','rock','metal'][m],CEL*.62,.09,.34,0,ALT/9*(i+1)-.05,C2-CEL/9*(i+.5),{s:i*.3});for(const s of[-1,1])caja(L,viga[m],.1,.2,Math.hypot(ALT,CEL)-.1,s*CEL*.31,ALT/2-.13,0,{rx:Math.atan2(ALT,CEL)});fin('p_escalera'+m,L);
    L={};if(m===0)for(let i=0;i<7;i++)caja(L,'bark',.3,2.2+(i%3)*.16,.3,-C2+CEL/7*(i+.5),.85+(i%3)*.08,0,{v:1,ry:i*.5,p:.82});else lleno(L,m,-C2,C2,-.5,1.9);if(m===0)for(let i=0;i<7;i++)caja(L,'driftwood',.24,.34,.24,-C2+CEL/7*(i+.5),2.1+(i%3)*.16,0,{ry:i*.5,p:.05});if(m===0)for(const y of[.6,1.5])caja(L,'rope',CEL,.08,.36,0,y,0);if(m)for(let i=0;i<6;i++)caja(L,m===1?'rock':'rust',.2,.34,.2,-C2+CEL/6*(i+.5),2.05,0,{p:m===1?.8:.05});fin('p_empalizada'+m,L)}
  let L={};for(const[x,z]of[[-.45,-.9],[.45,-.9],[-.45,.9],[.45,.9]])caja(L,'darkwood',.12,z<0?.95:.55,.12,x,z<0?.47:.27,z,{v:1});caja(L,'wood',1,.12,1.9,0,.36,0);caja(L,'wood',.98,.4,.07,0,.68,-.92);caja(L,'canvas',.92,.16,1.76,0,.49,.02,{k:.8});caja(L,'canvas',.7,.12,.36,0,.6,-.66,{t:1.35});fin('p_cama',L);
  L={};caja(L,'wood',1.5,.08,.85,0,.78,0);for(const x of[-.65,.65])for(const z of[-.33,.33])caja(L,'darkwood',.1,.76,.1,x,.38,z,{v:1});caja(L,'darkwood',1.3,.08,.06,0,.6,.35);caja(L,'canvas',.4,.02,.3,-.3,.83,.05,{t:1.3,ry:.3});caja(L,'rust',.12,.16,.12,.4,.9,-.1);fin('p_mesa',L);
  L={};caja(L,'bark',.11,1.55,.11,0,.78,0,{v:1});caja(L,'rope',.17,.14,.17,0,1.5,0);caja(L,'light',.15,.2,.15,0,1.68,0,{p:.4});fin('p_antorcha',L);
  L={};for(let i=0;i<7;i++)caja(L,'driftwood',.13,1.75,.13,-1.05+i*.35,.55,(i%2?.2:-.2),{v:1,rx:(i%2?-.75:.75),p:.12});caja(L,'bark',2.4,.17,.17,0,.55,0);fin('p_estacas',L);
  L={};for(let i=0;i<9;i++){const a=i*2.4,q=i?.28+.05*i:0;caja(L,'driftwood',.11,1.25,.11,Math.cos(a)*q,.5,Math.sin(a)*q,{v:1,p:.08,rz:Math.cos(a)*.15,rx:-Math.sin(a)*.15})}fin('p_pinchos',L);
  L={};{const r=rng(3);for(let i=0;i<9;i++)caja(L,'driftwood',3.5-Math.abs(i-4)*.3,.06,.1,0,.03,-1.4+i*.35,{ry:(r()-.5)*.12});for(let i=0;i<26;i++){const a=r()*6.28,q=Math.sqrt(r())*1.45;caja(L,'thatch',.75,.03,.55,Math.cos(a)*q,.09+r()*.05,Math.sin(a)*q,{ry:r()*6.28,rx:(r()-.5)*.14,s:r()})}}fin('p_tapa',L);
  L={};for(let i=-4;i<=4;i++){const q=Math.sqrt(25-i*i)*.21;caja(L,'rope',q*2,.035,.04,0,.05,i*.2,{k:2});caja(L,'rope',.04,.035,q*2,i*.2,.055,0,{k:2})}for(let i=0;i<8;i++){const a=i*Math.PI/4;caja(L,'rock',.16,.12,.16,Math.cos(a)*1.05,.06,Math.sin(a)*1.05,{ry:a})}fin('p_red',L);L={};for(let i=0;i<9;i++){const a=i/9*6.283;for(let j=0;j<6;j++){const r=q=>.2+.42*Math.sin(Math.min(1,q/6*1.15)*2.4),r0=r(j),r1=r(j+1),y0=1.85-j*.3;caja(L,'canvas',.022,Math.hypot(.3,r1-r0)+.03,.022,Math.cos(a)*(r0+r1)/2,y0-.15,Math.sin(a)*(r0+r1)/2,{rz:0,k:3,t:1.2});const b=a+6.283/18;caja(L,'canvas',r1*.7,.022,.022,Math.cos(b)*r1*.94,y0-.3,Math.sin(b)*r1*.94,{ry:-b+Math.PI/2,k:3,t:1.2})}}fin('p_malla',L);L={};{const r=rng(5);for(let i=0;i<26;i++){const a=i/26*6.283+r()*.2,q=1.9+r()*.55,s=.16+r()*.26;caja(L,i%5?'t_dirt':'rock',s,s*.7,s,Math.cos(a)*q,-.02+r()*.08,Math.sin(a)*q,{ry:r()*6,rz:r()*.5,k:.5,t:.9})}}fin('p_borde',L);
  L={};for(const s of[-1,1])caja(L,'bark',.1,.75,.1,s*1.7,.35,0,{v:1});caja(L,'rope',3.4,.03,.03,0,.46,0,{k:2});for(let i=0;i<7;i++){const x=-1.35+i*.45;caja(L,'rope',.02,.14,.02,x,.4,0);caja(L,i%3?'chrome':'rust',.11,.15,.11,x,.27,0,{k:2,rz:(i%2?.2:-.15)})}fin('p_latas',L);
  L={};for(let i=0;i<3;i++)caja(L,'darkwood',.9,.18,.16,0,.1,(i-1)*.3,{ry:.1*i});caja(L,'rock',.4,.35,.4,0,.3,0,{p:.5});fin('p_pozo',L);
  // la balsa: entera y rota
  for(const rota of[0,1]){L={};for(let i=0;i<9;i++){if(rota&&(i===2||i===7))continue;const l=rota?[3.2,5.4,0,4.1,5.8,2.6,5,0,3.6][i]:6.2-(i%3)*.25;caja(L,'driftwood',.46,.4,l,-2+i*.5,rota?Math.sin(i*3)*.08:0,rota?Math.cos(i*5)*.7:(i%2)*.15,{ry:rota?Math.sin(i*7)*.12:0,v:1})}for(const z of rota?[-1.2,.9]:[-2.2,0,2.2]){caja(L,'darkwood',rota?3.1:4.4,.16,.26,rota?-.5:0,.26,z,{ry:rota?.14:0});caja(L,'rope',rota?2.6:4.2,.09,.1,rota?-.5:0,.36,z+.05)}
    if(!rota){caja(L,'bark',.2,4.6,.2,0,2.4,-.5,{v:1});caja(L,'darkwood',3.4,.14,.14,0,4.1,-.5);for(let i=0;i<6;i++)caja(L,'canvas',3-Math.abs(i%3-1)*.24,.44,.05,(i%2)*.1,3.85-i*.42,-.62-Math.sin((i+.5)/6*3.14)*.45,{t:1.25})}else{caja(L,'bark',.2,3.2,.2,1.6,.35,.6,{rz:1.35,ry:.6,v:1});caja(L,'canvas',1.9,.05,1.5,2.4,.14,1.2,{t:1.2,ry:.5,rx:.07})}
    fin(rota?'p_balsar':'p_balsa',L)}
  // veta de hierro
  {const q=props.rock_b.map(p=>({geometry:p.geometry,material:p.material}));L={};const r=rng(9);for(let i=0;i<16;i++){const a=r()*6.28,b=r()*1.25+.12,k=.78+r()*.16;caja(L,i%4?'rust':'metal',.24+r()*.2,.2+r()*.16,.24+r()*.2,Math.cos(a)*Math.cos(b)*k,Math.sin(b)*k*.92,Math.sin(a)*Math.cos(b)*k,{ry:a,rz:b,t:i%4?1.5:1.6,k:1.4})}fin('veta',L);props.veta.unshift(...q)}
}
// ---------- catalogo ----------
// g: grupo; e: va en un borde; f: ocupa el suelo de la celda; c: ocupa la celda; l: libre sobre el terreno; n: costo
export const CAT={
  piso:{g:0,n:3,f:1,t:'Piso',d:'La base. Todo lo demás se apoya acá.'},pared:{g:0,n:3,e:1,t:'Pared'},puerta:{g:0,n:4,e:1,t:'Puerta',d:'Solo tú la abres. Los demás tienen que romperla.'},ventana:{g:0,n:3,e:1,t:'Ventana'},techo:{g:0,n:3,f:1,t:'Techo plano',d:'Sirve también de segundo piso.'},tejado:{g:0,n:3,f:1,t:'Tejado'},escalera:{g:0,n:4,c:1,t:'Escalera'},
  baul:{g:1,cost:{wood:6},c:1,t:'Baúl',d:'Guarda tus cosas. Es lo que van a venir a robar.'},cama:{g:1,cost:{wood:5,coco:1},c:1,t:'Cama'},mesa:{g:1,cost:{wood:4},c:1,t:'Mesa'},antorcha:{g:1,cost:{wood:2},c:1,t:'Antorcha'},
  pozo:{g:2,cost:{},l:1,t:'Pozo',nec:'pala',d:'Hunde el terreno. Quien cae no puede salir solo.'},tapa:{g:2,cost:{wood:3},l:1,t:'Tapa de hojas',d:'Esconde un pozo.'},pinchos:{g:2,cost:{wood:4},l:1,t:'Estacas de pozo',d:'Se clavan en el fondo de un pozo.'},red:{g:2,cost:{wood:3,coco:1},l:1,t:'Trampa de red'},latas:{g:2,cost:{wood:2,stone:1},l:1,t:'Alarma de latas',d:'Suena si alguien la cruza.'},estacas:{g:2,cost:{wood:5},l:1,t:'Estacas'},empalizada:{g:2,n:4,e:1,t:'Empalizada'},
  axe:{g:3,cost:{wood:3,stone:3},h:1,t:'Hacha',d:'Tala árboles y también golpea.'},pico:{g:3,cost:{wood:4,stone:3},h:1,t:'Pico',d:'Rompe rocas y vetas de hierro.'},pala:{g:3,cost:{wood:4,stone:2},h:1,t:'Pala',d:'Cava pozos y desentierra tesoros.'},venda:{g:3,cost:{coco:1,wood:1},h:1,t:'Venda',d:'Cura heridas al instante.'},
  lanza:{g:4,cost:{wood:3,stone:2},h:1,t:'Lanza',d:'Llega más lejos y pega el doble que el hacha.'},lanzah:{g:4,cost:{wood:3,iron:4},h:1,t:'Lanza de hierro',d:'Un jabalí cae de un golpe.'},arco:{g:4,cost:{wood:5,coco:1},h:1,t:'Arco',d:'Dispara de lejos. Trae 6 flechas.'},flechas:{g:4,cost:{wood:2,stone:1},h:1,t:'8 flechas',nec:'arco',d:'Para el arco. Puedes llevar 40.'}};
export const GRUPOS=['Casa','Muebles','Defensa','Herramientas','Armas'];
export const costo=(t,m)=>{const c=CAT[t];if(c.cost)return c.cost;return m===0?{wood:c.n}:m===1?{stone:c.n+1,wood:1}:{iron:Math.ceil(c.n*.7),wood:1}};
const porMat=t=>!CAT[t].cost;export const modelo=(t,m)=>t==='baul'?'chest':'p_'+t+(porMat(t)?m:'');
const DIR=[[0,-1],[-1,0],[0,1],[1,0]];

export class Obra{
  constructor(o){Object.assign(this,o);this.L=this.S.obra;this.im={};this.fx=[];this.k=new Map();this.id=1;for(const q of this.L)this.id=Math.max(this.id,q.id+1);const p=this.L.filter(q=>q.t==='pozo');if(p.length)W.hundir(p.map(q=>[q.x,q.z]),-2.7);this.L.forEach(q=>{this.fis(q);this.k.set(this.clave(q),q)});this.dib();W.sinPasto.f=(x,z)=>this.L.some(q=>{const r=q.t==='pozo'?2.3:1.6;return Math.abs(q.x-x)<r&&Math.abs(q.z-z)<r})}
  clave(o){const c=CAT[o.t];return c.e?`e${o.i},${o.j},${o.l},${o.r}`:c.f?`f${o.i},${o.j},${o.l}`:c.c?`c${o.i},${o.j},${o.l}`:`l${o.id}`}
  suelo(i,j,l){const q=this.k.get(`f${i},${j},${l}`);return q&&q.t!=='tejado'?q:null}
  borde(i,j,l,r){return r===2?this.k.get(`e${i},${j+1},${l},0`):r===3?this.k.get(`e${i+1},${j},${l},1`):this.k.get(`e${i},${j},${l},${r}`)}
  // ---------- apoyo ----------
  apoyo(o){const c=CAT[o.t],{i,j,l,r}=o;if(c.l||o.t==='piso'||o.t==='empalizada'||l<0)return true;if(c.e){const b=r===0?[i,j-1]:[i-1,j];return this.suelo(i,j,l)||this.suelo(...b,l)}
    if(c.f){const pared=(a,b)=>[0,1,2,3].some(d=>{const q=this.borde(a,b,l-1,d);return q&&q.t!=='empalizada'});if(pared(i,j))return true;if(o.t==='tejado')return DIR.some(([a,b])=>{const q=this.k.get(`f${i+a},${j+b},${l}`);return q&&q!==o&&pared(i+a,j+b)});return DIR.some(([a,b])=>{const q=this.suelo(i+a,j+b,l);return q&&q!==o&&pared(i+a,j+b)})}
    return this.suelo(i,j,l)}
  // ---------- donde caeria la pieza ----------
  nivel(p){const i=Math.floor(p.x/CEL),j=Math.floor(p.z/CEL);let b=-1,d=.7;for(let l=0;l<4;l++){const q=this.suelo(i,j,l);if(q&&Math.abs(q.y-p.y)<d){d=Math.abs(q.y-p.y);b=l}}return b}
  objetivo(t,m,rot,p,yaw){const c=CAT[t],fx=-Math.sin(yaw),fz=-Math.cos(yaw),n0=this.nivel(p),l=Math.max(0,n0);let o={t,m:porMat(t)?m:0,r:0},no='';const at=W.at;
    if(c.l){const x=p.x+fx*2.6,z=p.z+fz*2.6;o.x=x;o.z=z;o.y=at(x,z);o.a=yaw+rot*Math.PI/4;if(this.hayPiso(x,z)&&t!=='latas'&&t!=='red')no='Va fuera de la casa, sobre la tierra';
      if(t==='pozo'){[o.x,o.z]=W.pozoXZ(p.x+fx*3.4,p.z+fz*3.4);o.y=at(o.x,o.z);if(this.L.some(q=>q.t==='pozo'&&Math.hypot(q.x-o.x,q.z-o.z)<3.9))no='Está muy pegado a otro pozo';else if(this.L.some(q=>q.t!=='pozo'&&q.l<=0&&Math.hypot(q.x-o.x,q.z-o.z)<(CAT[q.t].f?3:2.2)))no='Hay algo construido ahí';else if(o.y<1.3)no='Tan cerca del agua se inunda';else if(W.slope(o.x,o.z)>.5)no='Hay demasiada pendiente';else if(W.trees.some(q=>q.alive&&Math.hypot(q.x-o.x,q.z-o.z)<2.2)||W.rocks.some(q=>!q.off&&Math.hypot(q.x-o.x,q.z-o.z)<2+q.s))no='Hay un árbol o una roca';else if(this.veda?.(o.x,o.z))no='Aquí no se puede cavar'}
      if(t==='tapa'||t==='pinchos'){const z=this.L.filter(q=>q.t==='pozo'&&!q[t]).map(q=>[Math.hypot(q.x-p.x-fx*2.5,q.z-p.z-fz*2.5),q]).sort((a,b)=>a[0]-b[0])[0];if(z&&z[0]<4.5){o.en=z[1];o.x=z[1].x;o.z=z[1].z;o.y=t==='tapa'?z[1].y0+.02:z[1].y0-2.75;o.a=0;no=''}else no=t==='tapa'?'Acércate a un pozo sin tapar':'Acércate a un pozo'}
      if(at(x,z)<.3&&!no)no='Eso es agua';return{o,no}}
    let q={x:p.x+fx*2.1,z:p.z+fz*2.1};const cel=q=>[Math.floor(q.x/CEL),Math.floor(q.z/CEL)];let[i,j]=cel(q);
    if(c.e){const d=1.9;q={x:p.x+fx*d,z:p.z+fz*d};let b=null,bd=1e9;const[a0,b0]=cel(q);for(let a=-1;a<=1;a++)for(let e=-1;e<=1;e++)for(let r=0;r<2;r++){const I=a0+a,J=b0+e,mx=r?I*CEL:(I+.5)*CEL,mz=r?(J+.5)*CEL:J*CEL,al=Math.abs(r?fx:fz);let D=Math.hypot(mx-q.x,mz-q.z)+(1-al)*1.6;const s=t!=='empalizada'&&!(this.suelo(I,J,l)||this.suelo(I-(r?1:0),J-(r?0:1),l));if(s)D+=2.2;if(this.k.has(`e${I},${J},${l},${r}`))D+=1.1;if(D<bd){bd=D;b=[I,J,r,s]}}
      [i,j]=b;o.r=b[2];if(b[3])no='Primero pon un piso';const mx=o.r?i*CEL:(i+.5)*CEL,mz=o.r?(j+.5)*CEL:j*CEL;Object.assign(o,{i,j,l,x:mx,z:mz,a:o.r?Math.PI/2:0,s:rot%2});if(t==='empalizada'){o.l=0;o.y=Math.min(at(mx,mz),at(mx+(o.r?0:1),mz+(o.r?1:0)),at(mx-(o.r?0:1),mz-(o.r?1:0)))+.1;if(o.y<.2)no='Eso es agua'}else{const s=this.suelo(i,j,l)||this.suelo(i-(o.r?1:0),j-(o.r?0:1),l);o.y=s?s.y:at(mx,mz)+.2}}
    else{o.r=rot%4;o.a=o.r*Math.PI/2;if(t==='piso'){o.l=0}else if(c.f){o.l=l+1;if(n0<0){const w=this.pisoCerca(i,j);if(!w)no='Hace falta una pared debajo'}if(l>0&&!this.suelo(i,j,l)&&!this.k.has(`f${i},${j},${l}`)&&this.apoyo({...o,i,j,l}))o.l=l}else o.l=this.suelo(i,j,l)?l:-1;
      o.i=i;o.j=j;o.x=(i+.5)*CEL;o.z=(j+.5)*CEL;
      if(t==='piso'){const h=[[0,0],[1,0],[0,1],[1,1],[.5,.5]].map(([a,b])=>at((i+a)*CEL,(j+b)*CEL)),hi=Math.max(...h),lo=Math.min(...h);const v=DIR.map(([a,b])=>this.suelo(i+a,j+b,0)).find(Boolean);o.y=v?v.y:hi+.14;if(hi>o.y+.06||lo<o.y-1.7)no='El terreno está muy desnivelado';else if(lo<.25)no='Muy cerca del agua';else if(this.veda?.(o.x,o.z))no='Aquí no se puede construir';else if(this.L.some(q=>CAT[q.t].l&&Math.hypot(q.x-o.x,q.z-o.z)<(q.t==='pozo'?3:1.6)))no='Hay una trampa ahí';else if(W.trees.some(q=>q.alive&&Math.abs(q.x-o.x)<C2+.3&&Math.abs(q.z-o.z)<C2+.3))no='Primero tala el árbol';else if(W.rocks.some(q=>!q.off&&Math.abs(q.x-o.x)<C2+q.s*.6&&Math.abs(q.z-o.z)<C2+q.s*.6))no='Hay una roca. Rómpela con el pico'}
      else if(c.f){const s=[0,1,2,3].map(d=>this.borde(i,j,o.l-1,d)).find(q=>q&&q.t!=='empalizada')||DIR.map(([a,b])=>this.k.get(`f${i+a},${j+b},${o.l}`)).find(Boolean);o.y=s?(CAT[s.t].e?s.y+ALT:s.y):p.y+ALT;const e=this.k.get(`c${i},${j},${o.l-1}`);if(e?.t==='escalera')no='Taparía la escalera'}
      else{const s=this.suelo(i,j,l);o.y=s?s.y:at(o.x,o.z);if(t==='escalera'){if(!s)no='Primero pon un piso';else if(this.k.has(`f${i},${j},${l+1}`))no='Deja libre el techo de arriba'}else if(!s&&(W.slope(o.x,o.z)>.4||o.y<.3))no='Ponlo en un lugar más plano'}}
    if(!no&&this.k.has(this.clave(o)))no='Ya hay algo ahí';if(!no&&!this.apoyo(o))no=c.f?'Hace falta una pared debajo':'Falta apoyo';
    if(!no&&(c.c||t==='pared'||t==='ventana')&&this.L.length>=420)no='Llegaste al máximo de piezas';return{o,no}}
  pisoCerca(i,j){for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)if(this.suelo(i+a,j+b,0))return true}
  hayPiso(x,z){return!!this.suelo(Math.floor(x/CEL),Math.floor(z/CEL),0)}
  altoSuelo(x,z,y){const i=Math.floor(x/CEL),j=Math.floor(z/CEL);let h=W.at(x,z);for(let l=0;l<3;l++){const q=this.suelo(i,j,l);if(q&&q.y<y+1.3&&q.y>h)h=q.y}return h}
  // ---------- poner y quitar ----------
  pon(o){if(o.en){o.en[o.t]=1;this.dib();return o.en}delete o.en;o.id=this.id++;o.hp=this.max(o);if(o.t==='pozo'){o.y0=o.y;W.hundir([[o.x,o.z]],-2.7);o.y=o.y0-2.7}if(o.t==='baul')o.c??={wood:0,stone:0,iron:0,coco:0,oro:0};if(o.t==='red')o.on=1;this.L.push(o);this.k.set(this.clave(o),o);this.fis(o);this.dib();this.anim=[o,0];this.pasto?.();return o}
  max(o){return porMat(o.t)?HP[o.m]*(o.t==='puerta'||o.t==='ventana'?.6:1):40}
  saca(o){const n=this.L.indexOf(o);if(n<0)return;this.L.splice(n,1);this.k.delete(this.clave(o));for(const c of o._c||[])this.world.removeCollider(c,false);o._c=null;if(o._h){this.scene.remove(o._h);o._h=null}if(o.t==='pozo')W.hundir([[o.x,o.z]],2.7)}
  quita(o,golpe){const caen=[];this.saca(o);if(golpe)caen.push(o);for(let ok=false;!ok;){ok=true;for(const q of[...this.L])if(!this.apoyo(q)){ok=false;this.saca(q);if(q.t==='baul'){const n={...q,l:-1,y:W.at(q.x,q.z),i:q.i,j:q.j};delete n._c;delete n._h;if(!this.k.has(this.clave(n))){this.L.push(n);this.k.set(this.clave(n),n);this.fis(n)}continue}caen.push(q)}}for(const q of caen)this.escombro(q);this.dib();this.pasto?.();return caen.length-(golpe?1:0)}
  golpe(o,d){o.hp-=d;o._t=.25;if(o.hp<=0){this.quita(o,true);return true}return false}
  // la pieza rota cae como un cuerpo fisico y despues desaparece
  escombro(o){if(this.fx.length>26)return;const n=modelo(o.t,o.m);const g=make(n);const c=CAT[o.t],hy=c.e?1.15:.12;g.position.y=c.e?-1.2:0;const G=new THREE.Group();G.add(g);this.scene.add(G);const b=this.world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(o.x,o.y+(c.e?1.2:0),o.z).setRotation({x:0,y:Math.sin((o.a||0)/2),z:0,w:Math.cos((o.a||0)/2)}).setAngvel({x:Math.random()*2-1,y:Math.random()-.5,z:Math.random()*2-1}).setLinearDamping(.2));this.world.createCollider(RAPIER.ColliderDesc.cuboid(1.15,hy,c.e?.08:1.15).setDensity(60).setFriction(.8).setCollisionGroups(0x0008fff7),b);this.fx.push({G,b,t:0})}
  // ---------- fisica ----------
  fis(o){const a=o.a||0,qy=(x,y=0,z=0)=>{const q=new THREE.Quaternion().setFromEuler(new THREE.Euler(x,a,z,'YXZ'));return{x:q.x,y:q.y,z:q.z,w:q.w}},L=o._c=[];const c=(hx,hy,hz,x,y,z,rx=0)=>{const s=Math.sin(a),k=Math.cos(a);const d=this.world.createCollider(RAPIER.ColliderDesc.cuboid(hx,hy,hz).setTranslation(o.x+x*k+z*s,o.y+y,o.z-x*s+z*k).setRotation(qy(rx)).setFriction(.9));L.push(d);return d};const h=(ALT-.01)/2;
    switch(o.t){case'piso':c(C2,.5,C2,0,-.5,0);break;case'techo':c(C2,.09,C2,0,-.09,0);break;case'pared':case'ventana':c(C2,h,.1,0,h,0);break;
      case'puerta':for(const s of[-1,1])c((C2-.58)/2,h,.1,s*(C2+.58)/2,h,0);c(.58,.2,.1,0,2.28,0);o._p=c(.56,1.03,.06,0,1.03,0);o._p.setSensor(!!o.ab);if(!o._h){const g=make('p_hoja'+o.m),k=new THREE.Group();g.position.x=0;k.add(g);k.position.set(o.x-Math.cos(a)*.52,o.y,o.z+Math.sin(a)*.52);k.rotation.y=a+(o.ab?-1.65:0);this.scene.add(k);o._h=k}break;
      case'tejado':c(C2,.06,Math.hypot(1.25,CEL)/2,0,.62,0,Math.atan2(1.25,CEL));break;case'escalera':c(CEL*.31,.06,Math.hypot(ALT,CEL)/2,0,ALT/2-.04,0,Math.atan2(ALT,CEL));break;case'empalizada':c(C2,1.3,.14,0,.9,0);break;
      case'baul':c(.45,.35,.28,0,.35,0);break;case'cama':c(.5,.26,.95,0,.26,0);break;case'mesa':c(.75,.41,.42,0,.41,0);break;case'antorcha':c(.07,.8,.07,0,.8,0);break;case'estacas':c(1.15,.5,.35,0,.5,0);break}}
  abrir(o){o.ab=o.ab?0:1;o._p.setSensor(!!o.ab)}
  // ---------- dibujo: una sola llamada por tipo de pieza ----------
  dib(){const by={},q=new THREE.Quaternion(),e=new THREE.Euler(),p=new THREE.Vector3(),s=new THREE.Vector3(1,1,1),add=(n,o,y=o.y,z=1)=>(by[n]??=[]).push(new THREE.Matrix4().compose(p.set(o.x,y,o.z),q.setFromEuler(e.set(0,o.a||0,0)),s.setScalar(z)));
    for(const o of this.L){if(o.t==='pozo'){if(o.tapa)add('p_tapa',o,o.y0+.02);else add('p_borde',o,o.y0);if(o.pinchos)add('p_pinchos',o,o.y-.05);continue}if(o.t==='red'&&!o.on)continue;add(modelo(o.t,o.m),o)}
    for(const n in this.im)if(!by[n])this.im[n].forEach(m=>m.visible=false);
    for(const n in by){let M=this.im[n];const L=by[n];if(!M||M[0].cap<L.length){M?.forEach(m=>{this.scene.remove(m);m.dispose()});const cap=Math.max(16,L.length*2);M=this.im[n]=props[n].map(p=>{const m=new THREE.InstancedMesh(p.geometry,p.material,cap);m.cap=cap;m.castShadow=m.receiveShadow=true;this.scene.add(m);return m})}for(const m of M){m.visible=true;m.count=L.length;L.forEach((x,i)=>m.setMatrixAt(i,x));m.instanceMatrix.needsUpdate=true;m.computeBoundingSphere()}}}
  paso(dt){for(let i=this.fx.length-1;i>=0;i--){const f=this.fx[i];f.t+=dt;const t=f.b.translation(),r=f.b.rotation();f.G.position.set(t.x,t.y,t.z);f.G.quaternion.set(r.x,r.y,r.z,r.w);if(f.t>4.2)f.G.scale.setScalar(Math.max(.01,1-(f.t-4.2)*2));if(f.t>4.7){this.scene.remove(f.G);this.world.removeRigidBody(f.b);this.fx.splice(i,1)}}
    for(const o of this.L)if(o._h){const g=(o.a||0)+(o.ab?-1.65:0);o._h.rotation.y+=(g-o._h.rotation.y)*Math.min(1,dt*9)}}
  // ---------- camino mas barato para quien quiere entrar: puertas, paredes flojas, pozos conocidos ----------
  ruta(a,b,sabe=[]){const c=(p)=>[Math.floor(p.x/CEL),Math.floor(p.z/CEL)],[ai,aj]=c(a),[bi,bj]=c(b),x0=Math.min(ai,bi)-7,x1=Math.max(ai,bi)+7,z0=Math.min(aj,bj)-7,z1=Math.max(aj,bj)+7,w=x1-x0+1,n=w*(z1-z0+1);if(n>4000)return null;const D=new Float64Array(n).fill(1e9),P=new Int32Array(n).fill(-1),V=new Uint8Array(n),K=(i,j)=>(j-z0)*w+i-x0,mal=new Map();
    for(const o of this.L){if(o.t==='pozo'&&sabe.includes(o.id)||o.t==='pozo'&&!o.tapa||o.t==='estacas'||o.t==='red'&&sabe.includes(o.id)){const r=o.t==='pozo'?2:1.2;for(let i=Math.floor((o.x-r)/CEL);i<=Math.floor((o.x+r)/CEL);i++)for(let j=Math.floor((o.z-r)/CEL);j<=Math.floor((o.z+r)/CEL);j++)mal.set(i+','+j,60)}}
    D[K(ai,aj)]=0;const Q=[[0,ai,aj]];while(Q.length){let m=0;for(let k=1;k<Q.length;k++)if(Q[k][0]<Q[m][0])m=k;const[d,i,j]=Q.splice(m,1)[0],k=K(i,j);if(V[k])continue;V[k]=1;if(i===bi&&j===bj)break;
      for(let r=0;r<4;r++){const I=i+DIR[r][0],J=j+DIR[r][1];if(I<x0||I>x1||J<z0||J>z1)continue;const e=this.borde(i,j,0,r);let q=1+(mal.get(I+','+J)||0);if(e&&!(e.t==='puerta'&&e.ab))q+=e.hp/7;const y=W.at((I+.5)*CEL,(J+.5)*CEL);if(y<.2)q+=30;const kk=K(I,J);if(d+q<D[kk]){D[kk]=d+q;P[kk]=k;Q.push([d+q,I,J])}}}
    let k=K(bi,bj);if(P[k]<0&&k!==K(ai,aj))return null;const R=[];const costo=D[k];while(k>=0){const i=k%w+x0,j=(k/w|0)+z0;R.unshift({i,j,x:(i+.5)*CEL,z:(j+.5)*CEL});k=P[k]}R.costo=costo;return R}
  entre(a,b){const r=DIR.findIndex(([x,z])=>x===b.i-a.i&&z===b.j-a.j);const e=r<0?null:this.borde(a.i,a.j,0,r);return e&&!(e.t==='puerta'&&e.ab)?e:null}
  cuenta(){const c={};for(const o of this.L)c[o.t]=(c[o.t]||0)+1;c.pared=(c.pared||0)+(c.ventana||0);c.techo=(c.techo||0)+(c.tejado||0);return c}
}
// la partida no guarda los objetos de la fisica
export const limpia=L=>L.map(o=>{const q={};for(const k in o)if(k[0]!=='_')q[k]=o[k];return q});
