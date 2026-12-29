// Jugar en la tele: navegadores mas viejos, mandos que llegan con los botones cambiados y control remoto.
export const TELE=/Tizen|SMART-?TV|SmartTV|Web0S|webOS|NetCast|BRAVIA|GoogleTV|Android TV|\bAFT[A-Z]|HbbTV|VIDAA|Hisense|Viera|\bTV\b/i.test(navigator.userAgent)&&!/iPad|iPhone/.test(navigator.userAgent)||/[?&]tele\b/.test(location.search);
if(!Array.prototype.findLast)Object.defineProperty(Array.prototype,'findLast',{value(f){for(let i=this.length-1;i>=0;i--)if(f(this[i],i,this))return this[i]}});
for(const C of[Array,String])if(!C.prototype.at)Object.defineProperty(C.prototype,'at',{value(i){i=Math.trunc(i)||0;return this[i<0?this.length+i:i]}});
if(!Object.fromEntries)Object.fromEntries=L=>{const o={};for(const[k,v]of L)o[k]=v;return o};
if(!Promise.allSettled)Promise.allSettled=L=>Promise.all([...L].map(p=>Promise.resolve(p).then(value=>({status:'fulfilled',value}),reason=>({status:'rejected',reason}))));
const cl=v=>v<0?0:v>1?1:v;
// un control: {b:n} boton, {a:n,d:1|-1,r:reposo} eje
const lee=(g,s)=>s.b!==undefined?(g.buttons[s.b]?.value||(g.buttons[s.b]?.pressed?1:0)):cl(((g.axes[s.a]||0)-s.r)/((s.d-s.r)||1));
const vivos=new Map();
// devuelve el mando como si fuera siempre el estandar: B(i) de 0 a 1, on(i) apretado, x e y del stick izquierdo, u y v del derecho
export function traduce(g,mapa){const m=mapa?.[g.id],n=g.axes.length,std=g.mapping==='standard'||n<=4;let B,E=i=>g.axes[i]||0,ej=[0,1,2,3];
  if(std)B=i=>g.buttons[i]?.value||(g.buttons[i]?.pressed?1:0);
  else{ // mando crudo: los de Sony traen triangulo y cuadrado al reves, gatillos y cruz como ejes
    const so=/054c|sony|wireless controller|dualshock|playstation/i.test(g.id),h=n>=8?[n-2,n-1]:null;let V=vivos.get(g.id);if(!V)vivos.set(g.id,V={});for(const a of[2,5])if(Math.abs(E(a))>.02)V[a]=1;
    const ga=n>=6&&n!==10,tr=(b,a)=>Math.max(g.buttons[b]?.value||(g.buttons[b]?.pressed?1:0),ga&&V[a]?cl((E(a)+1)/2):0),cr=(b,e,s)=>Math.max(b<17&&!h?(g.buttons[b]?.pressed?1:0):0,h&&s*E(e)>.5?1:0);ej=ga?[0,1,3,4]:[0,1,2,5];
    B=i=>i===6?tr(6,2):i===7?tr(7,5):i===12?cr(12,h?.[1],-1):i===13?cr(13,h?.[1],1):i===14?cr(14,h?.[0],-1):i===15?cr(15,h?.[0],1):(i=so&&n!==10&&(i===2||i===3)?5-i:i,g.buttons[i]?.value||(g.buttons[i]?.pressed?1:0))}
  const b=m?i=>m[i]?lee(g,m[i]):B(i):B,x=m?.x?(E(m.x.a)-m.x.r)*m.x.d:E(ej[0]);return{B:b,on:i=>b(i)>.4,x:Math.abs(x)>1?Math.sign(x):x,y:E(ej[1]),u:E(ej[2]),v:E(ej[3])}}
// el que ensena que boton es cada cosa
export const PASOS=[[7,'Acelerar'],[6,'Frenar'],[0,'Freno de mano (y aceptar)'],['x','Doblar a la derecha'],[3,'Cambiar la cámara'],[5,'Volver al camino'],[9,'Pausa'],[1,'Volver atrás en los menús']];
export class Ensena{constructor(g){this.id=g.id;this.m={};this.i=0;this.t=0;this.base=null;this.suelta=1}
  pasa(g,dt){this.t+=dt;const quiet=!g.buttons.some(b=>b.pressed||b.value>.3);if(this.suelta){if(quiet&&this.t>.35&&(!this.base||g.axes.every((v,i)=>Math.abs(v-this.base[i])<.25))){this.base=[...g.axes];this.suelta=0;this.t=0}return 0}
    const k=PASOS[this.i][0];let s=null;const e=g.axes.findIndex((v,i)=>Math.abs(v-this.base[i])>.55);if(k==='x'){if(e>=0)s={a:e,d:Math.sign(g.axes[e]-this.base[e]),r:Math.abs(this.base[e])<.3?this.base[e]:0}}else{const b=g.buttons.findIndex(b=>b.pressed);if(b>=0)s={b};else if(e>=0)s={a:e,d:Math.sign(g.axes[e]-this.base[e]),r:this.base[e]}}
    if(!s)return 0;this.m[k]=s;this.i++;this.suelta=1;this.t=0;return this.i>=PASOS.length?2:1}}
