// Modelos nuevos hechos con cajas: cactus, ruinas, barco y sus diez piezas, tumba, cocina de camp
import {caja,fin} from './obra.js';
import {rng} from './util.js';
// clave: nombre, pesada (va en la chata), modelo, altura
export const PIEZAS={timon:['el timón',0],llave:['la llave de arranque',0],ancla:['el ancla',1],motor:['el motor',1],helice:['la hélice',1],bomba:['la bomba de agua',1],deposito:['el depósito',1],brujula:['la brújula',0],cartas:['las cartas de navegación',0],radio:['la radio',0]};
const V=[.42,.62,.30];
export function modelosCosas(){let L={};const f=n=>{fin(n,L);L={}};
  caja(L,'canvas',.46,2.6,.46,0,1.25,0,{c:V,k:1.6});caja(L,'canvas',.5,.12,.5,0,2.58,0,{c:[.5,.7,.36],k:1.6});for(const[s,y,h]of[[1,1.2,.9],[-1,1.65,.7]]){caja(L,'canvas',.7,.3,.3,s*.45,y,0,{c:V,k:1.6});caja(L,'canvas',.3,h,.3,s*.72,y+h/2,0,{c:V,k:1.6})}{const r=rng(4);for(let i=0;i<40;i++){const s=i%4,y=.2+r()*2.2;caja(L,'canvas',.03,.03,.03,s<2?(s?.24:-.24):(r()-.5)*.4,y,s<2?(r()-.5)*.4:(s>2?.24:-.24),{t:1.6})}}f('cactus');
  // ruinas
  for(let i=0;i<4;i++)caja(L,'rock',.95-(i===0?-.25:0),.9,.95-(i===0?-.25:0),(i%2)*.04,.45+i*.88,(i%3)*.03,{ry:i*.1,k:.5,t:1.15});caja(L,'rock',1.3,.35,1.3,0,3.8,0,{k:.5,t:1.2});f('columna');
  caja(L,'rock',1.2,.9,1.2,0,.45,0,{k:.5,t:1.15});caja(L,'rock',.95,.8,.95,.05,1.25,0,{k:.5,t:1.1,ry:.2});caja(L,'rock',.95,.95,2.2,1.6,.42,.9,{k:.5,t:1.05,ry:.7});f('columnar');
  caja(L,'rock',3.4,.4,3.4,0,.1,0,{k:.5});caja(L,'rock',2.4,.45,2.4,0,.5,0,{k:.5,t:1.1});caja(L,'rock',1.5,1,.9,0,1.2,0,{k:.5,t:1.2});for(const s of[-1,1])caja(L,'rock',.5,2.6,.5,s*1.1,1.9,-.6,{k:.5,t:1.1});caja(L,'rock',3.1,.5,.7,0,3.4,-.6,{k:.5,t:1.15});f('altar');
  // tumba
  for(let i=0;i<9;i++)caja(L,'rock',.4,.22,.35,((i%3)-1)*.38,.1,((i/3|0)-1)*.55,{ry:i,t:1.1});caja(L,'driftwood',.12,1.2,.1,0,.6,-.9,{v:1});caja(L,'driftwood',.7,.12,.09,0,.85,-.88);f('tumba');
  // piezas del barco
  const an=(n,f)=>{for(let i=0;i<n;i++)f(i/n*6.283)};
  an(8,a=>{caja(L,'darkwood',.07,.62,.06,Math.sin(a)*.3,.62+Math.cos(a)*.3,0,{rz:-a});caja(L,'wood',.09,.34,.09,Math.sin(a+.39)*.42,.62+Math.cos(a+.39)*.42,0,{rz:-a-.39+1.571})});caja(L,'chrome',.16,.16,.12,0,.62,0,{c:[1.2,.9,.4]});f('z_timon');
  caja(L,'chrome',.05,.05,.34,0,.3,0,{c:[1.3,.95,.4]});caja(L,'chrome',.05,.16,.16,0,.3,-.2,{c:[1.3,.95,.4]});caja(L,'chrome',.05,.1,.05,0,.24,.13,{c:[1.3,.95,.4]});f('z_llave');
  caja(L,'metal',.14,1.3,.14,0,.8,0,{t:.6});caja(L,'metal',.8,.1,.1,0,1.25,0,{t:.6});for(const s of[-1,1]){caja(L,'metal',.62,.15,.15,s*.27,.22,0,{rz:s*.5,t:.6});caja(L,'metal',.1,.34,.26,s*.55,.45,0,{t:.6,rz:s*-.3})}caja(L,'rust',.26,.26,.07,0,1.52,0);f('z_ancla');
  caja(L,'metal',.8,.55,1.15,0,.42,0,{c:[.5,.62,.6]});for(let i=0;i<4;i++)caja(L,'metal',.42,.24,.2,0,.8,-.4+i*.27,{t:.8});caja(L,'rust',.16,.16,.9,.46,.6,0);caja(L,'black',.36,.36,.12,0,.42,.64);caja(L,'darkwood',.9,.12,1.3,0,.08,0);f('z_motor');
  caja(L,'chrome',.22,.22,.3,0,.5,0,{c:[1.1,.8,.4]});an(3,a=>caja(L,'chrome',.3,.55,.07,Math.sin(a)*.34,.5+Math.cos(a)*.34,0,{rz:-a,ry:.4,c:[1.1,.8,.4]}));f('z_helice');
  caja(L,'metal',.46,.62,.46,0,.4,0,{c:[.4,.6,.8]});caja(L,'metal',.16,.5,.16,0,.9,0,{t:.7});caja(L,'rust',.7,.09,.09,.24,1.1,0,{rz:.3});caja(L,'metal',.3,.13,.13,-.34,.55,0,{t:.7});f('z_bomba');
  caja(L,'rust',.8,.66,1.2,0,.45,0,{c:[1,.7,.55]});for(const z of[-.35,.35])caja(L,'metal',.84,.7,.08,0,.45,z,{t:.7});caja(L,'metal',.16,.12,.16,.1,.84,.1);f('z_deposito');
  caja(L,'darkwood',.34,.14,.34,0,.3,0);caja(L,'chrome',.26,.05,.26,0,.39,0,{c:[1.3,1,.45]});caja(L,'red',.03,.02,.18,0,.425,0,{ry:.6});f('z_brujula');
  for(let i=0;i<3;i++)caja(L,'canvas',.12,.12,.8,(i-1)*.14,.28+(i===1?.1:0),0,{t:1.35,c:[1,.92,.75]});caja(L,'red',.44,.24,.05,0,.32,0);f('z_cartas');
  caja(L,'metal',.62,.38,.3,0,.42,0,{c:[.45,.5,.42]});caja(L,'black',.24,.24,.03,-.14,.42,.16);caja(L,'light',.18,.08,.03,.17,.5,.16);caja(L,'chrome',.02,.8,.02,.24,1,0);f('z_radio');
  // barco: eslora en z, proa hacia +z. tres etapas
  const w=z=>z>2?1.75*Math.sqrt(Math.max(.02,1-((z-2)/3.4)**2)):1.75-(z<-3.4?.12:0),N=14,z0=-4.4,dz=9.82/N;
  const casco=(filas,cub)=>{caja(L,'darkwood',.3,.34,9.2,0,-.75,.2);for(let i=0;i<=N;i+=2){const z=z0+i*dz,a=w(z);for(const s of[-1,1]){caja(L,'darkwood',.13,1.7,.13,s*a*.93,.1,z,{v:1,rz:s*-.18});caja(L,'darkwood',a,.13,.13,s*a*.45,-.66,z,{rz:s*.12})}}
    for(let f=0;f<filas;f++){const y=-.62+f*.27,q=.66+.34*Math.min(1,f/3.2);for(let i=0;i<N;i++){const a=z0+i*dz,b=a+dz,x0=w(a)*q,x1=w(b)*q,l=Math.hypot(dz,x1-x0);for(const s of[-1,1])caja(L,f>4?'red':f>2?'whitehull':'hull',.09,.27,l+.05,s*(x0+x1)/2,y,(a+b)/2,{ry:s*Math.atan2(x1-x0,dz),t:1.05,k:.6})}caja(L,f>2?'whitehull':'hull',3.3*q,.27,.1,0,y,z0-.02)}
    if(cub){for(let i=0;i<N;i++){const z=z0+(i+.5)*dz;caja(L,'wood',w(z)*1.92,.09,dz-.02,0,.42,z,{s:i*.3})}}};
  casco(0,0);f('b_casco0');casco(4,0);f('b_casco1');casco(7,1);
  caja(L,'whitehull',2.1,1.75,2.2,0,1.32,-2.1);caja(L,'glass',2.14,.6,1.4,0,1.6,-2);caja(L,'glass',1.6,.6,2.24,0,1.6,-2.1);caja(L,'red',2.5,.14,2.7,0,2.26,-2.1);caja(L,'metal',.42,1,.42,.4,2.8,-2.7,{t:.7});caja(L,'red',.46,.2,.46,.4,3.1,-2.7);caja(L,'bark',.14,3.6,.14,0,2.2,1.3,{v:1});for(let i=0;i<5;i++)caja(L,'canvas',1.7-i*.28,.42,.04,.85-i*.14,1.9+i*.42,1.3,{t:1.25});for(const s of[-1,1])for(let i=0;i<7;i++)caja(L,'chrome',.05,.5,.05,s*w(-3.8+i*1.25)*.96,.98,-3.8+i*1.25);f('b_casco2')}
