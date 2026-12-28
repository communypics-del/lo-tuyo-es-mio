// La primera parte: diez personas levantan un pueblo. Cada cuadrilla tala, carga y martilla lo suyo; tu te sumas donde quieras
import {funde} from './funde.js';
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {make} from './assets.js';
import {clamp} from './util.js';
import {CEL,ALT} from './obra.js';
import * as W from './world.js';
const near=(a,x,z)=>Math.hypot(a.x-x,a.z-z),c=CEL/2,P=Math.PI/2,f=.18,A=ALT;
const casita=(m,ox,oz,v)=>[['p_piso'+m,ox-c,f,oz],['p_piso'+m,ox+c,f,oz],['p_pared'+m,ox-c,f,oz-c],['p_pared'+m,ox+c,f,oz-c],['p_pared'+m,ox-CEL,f,oz,P],['p_ventana'+m,ox+CEL,f,oz,P],['p_puerta'+m,ox-c,f,oz+c],[v?'p_ventana'+m:'p_pared'+m,ox+c,f,oz+c],['p_tejado0',ox-c,f+A,oz],['p_tejado0',ox+c,f+A,oz]];
export const OBRAS={
 chozas:{n:'las chozas',N:'Chozas',q:['olga','maura'],r:6.5,d:[-17,-12],pz:[...casita(0,0,-2.6,1),...casita(0,0,3.4,0),['p_cama',-1.5,f,-2.7],['p_cama',1.4,f,3.2]]},
 cocina:{n:'la cocina',N:'Cocina',q:['ciro'],r:4,d:[9,-15],pz:[['p_piso0',-c,f,0],['p_piso0',c,f,0],['p_pared0',-c,f,-c],['p_pared0',c,f,-c],['p_pared0',CEL,f,0,P],['p_fogon',-1.2,f,-.2],['p_techo0',-c,f+A,0],['p_techo0',c,f+A,0],['p_mesa',1.2,f,-.4],['log',-1.6,0,2.6,.2],['log',1.4,0,2.9,-.2],['barrel',3.2,0,.6]]},
 almacen:{n:'el almacén',N:'Almacén',q:['silas','vera'],r:4.5,d:[21,-11],pz:[...casita(0,0,0,0),['crate',-1.5,f,-.4],['crate',1.6,f,-.6,.4],['barrel',.6,f,-.7],['crate',1.5,f+.9,-.6,.1,.8]]},
 torre:{n:'la torre de vigía',N:'Torre',q:['teo','fausto'],r:4,d:[-5,-24],pz:[['p_piso1',0,f,0],['p_pared1',0,f,-c],['p_pared1',-c,f,0,P],['p_pared1',c,f,0,P],['p_puerta0',0,f,c],['p_techo0',0,f+A,0],['p_ventana0',0,f+A,-c],['p_ventana0',-c,f+A,0,P],['p_ventana0',c,f+A,0,P],['p_ventana0',0,f+A,c],['p_techo0',0,f+A*2,0],['p_antorcha',.8,f+A*2,.8]]},
 muelle:{n:'el muelle',N:'Muelle',q:['bruna','nico'],r:3,pz:[]}};
const K=Object.keys(OBRAS);
export class Aldea{
  constructor(G){this.G=G;const S=G.S;S.ald??={p:Object.fromEntries(K.map(k=>[k,0])),yo:0,e:0};this.o={};this.t=0;for(const k of K){const o=this.o[k]={...OBRAS[k],k};if(k==='muelle')continue;let b=null,m=1e9;const[dx,dz]=o.d;for(let i=0;i<700;i++){const r=Math.sqrt(i)*.7,a=i*2.4,x=W.CAMP.x+dx+Math.cos(a)*r,z=W.CAMP.z+dz+Math.sin(a)*r;if(W.trees.some(t=>near(t,x,z)<o.r+.4)||W.rocks.some(t=>near(t,x,z)<o.r+t.s)||near(W.CAMP,x,z)<o.r+6||near(W.spots.solar,x,z)<o.r+12||G.obst.some(t=>near({x:t[0],z:t[1]},x,z)<o.r+t[2])||K.some(q=>this.o[q]?.x!=null&&near(this.o[q],x,z)<o.r+this.o[q].r+1.5)||W.at(x,z)<1.1||S.obra.some(t=>near(t,x,z)<o.r+2.5))continue;let lo=9,hi=-9;for(let j=0;j<8;j++){const y=W.at(x+Math.cos(j*.785)*o.r*.8,z+Math.sin(j*.785)*o.r*.8);lo=Math.min(lo,y);hi=Math.max(hi,y)}const n=(hi-lo)*7+r*.5;if(n<m){m=n;b=[x,z,hi]}}if(!b)b=[W.CAMP.x+dx,W.CAMP.z+dz,W.at(W.CAMP.x+dx,W.CAMP.z+dz)];o.x=b[0];o.z=b[1];o.y=b[2]-.1;o.a=Math.atan2(W.CAMP.x-o.x,W.CAMP.z-o.z);
      const g=o.g=new THREE.Group();g.position.set(o.x,o.y,o.z);g.rotation.y=o.a;o.m=o.pz.map(([n,x,y,z,ry=0,s=1])=>{const q=make(n);q.position.set(x,y,z);q.rotation.y=ry;q.scale.setScalar(s);q.visible=false;g.add(q);return q});g.updateMatrixWorld(true);G.scene.add(g);o.c=0;if(S.ald.e<4)G.obst.push([o.x,o.z,o.r-.6])}
    this.her=[];this.pinta(true)}
  get S(){return this.G.S}
  get viva(){return this.S.ald.e===1}
  // en que obra anda cada quien
  de(v){const p=this.S.ald.p;let k=K.find(k=>OBRAS[k].q.includes(v.q?.id||v.id));if(p[k]>=1)k=K.filter(k=>p[k]<1).sort((a,b)=>p[a]-p[b])[v.i%2]||K.filter(k=>p[k]<1)[0];return k}
  obraDe(v){const k=this.viva&&this.de(v.q?v:this.G.gen.find(q=>q.aj));return k?OBRAS[k].n:null}
  sitio(k){return k==='muelle'?this.G.dockPt():this.o[k]}
  mas(k,n){const p=this.S.ald.p;if(p[k]>=1)return;p[k]=Math.min(1,p[k]+n);if(p[k]>.995)p[k]=1;if(k==='muelle')while(this.S.dock<Math.floor(p[k]*5+.001))this.G.tramo();if(p[k]===1){this.G.sfx('level');this.G.toast('¡Terminan '+OBRAS[k].n+'!');this.G.xp(20)}this.pinta();if(K.every(k=>p[k]>=1)&&this.S.ald.e===1){this.S.ald.e=2;setTimeout(()=>this.G.toast('El pueblo está en pie. Todos se juntan en la hoguera.'),2600)}}
  pinta(){const S=this.S,p=S.ald.p,e=S.ald.e;for(const k of K){const o=this.o[k];if(!o.m)continue;const n=e===3?Math.ceil(o.m.length*.72):Math.ceil(p[k]*o.m.length-.001);if(o.n===n)continue;o.n=n;o.f?.deshace();for(let i=0;i<o.m.length;i++){const v=i<n;o.m[i].visible=v;if(v&&i>=o.c)this.fis(o,o.m[i],o.pz[i][0])}o.c=Math.max(o.c,n);o.f=n?funde(o.g,o.m.slice(0,n)):null}}
  fis(o,m,n){const w=this.G.world,q=new THREE.Quaternion(),v=new THREE.Vector3(),C=(hx,hy,hz,x,y,z)=>{m.updateWorldMatrix(true,false);v.set(x,y,z).applyMatrix4(m.matrixWorld);m.getWorldQuaternion(q);w.createCollider(RAPIER.ColliderDesc.cuboid(hx,hy,hz).setTranslation(v.x,v.y,v.z).setRotation({x:q.x,y:q.y,z:q.z,w:q.w}))},h=A/2;if(n.startsWith('p_piso'))C(c,.5,c,0,-.5,0);else if(/p_(pared|ventana)/.test(n))C(c,h,.1,0,h,0);else if(n.startsWith('p_puerta')){for(const s of[-1,1])C((c-.58)/2,h,.1,s*(c+.58)/2,h,0)}else if(n.startsWith('p_techo'))C(c,.08,c,0,-.08,0);else if(n==='p_fogon'||n==='p_mesa'||n==='barrel'||n==='crate')C(.45,.4,.45,0,.4,0)}
  suelo(x,z,y){let h=-99;for(const k of K){const o=this.o[k];if(!o.m||near(o,x,z)>o.r)continue;for(let i=0;i<o.c;i++){const n=o.pz[i][0];if(!n.startsWith('p_piso'))continue;const m=o.m[i].matrixWorld.elements,dx=x-m[12],dz=z-m[14],s=Math.sin(o.a),q=Math.cos(o.a);if(Math.abs(dx*q-dz*s)<c&&Math.abs(dx*s+dz*q)<c&&m[13]<y+1.2)h=Math.max(h,m[13])}}return h}
  // el siguiente paso de cada quien: buscar, traer, martillar
  sig(v){const S=this.S,k=this.de(v),R=Math.random;if(S.ald.e!==1||!k){const a=v.i*.698+.35;return{x:W.CAMP.x+Math.sin(a)*3,z:W.CAMP.z+Math.cos(a)*3,l:W.CAMP,m:v.i%3?'crouch':'idle',t:9,v:1.7}}const o=this.sitio(k);if(v.pa===0&&v.kk&&v.arr)this.mas(v.kk,v.kk==='cocina'?.075:.045);v.pa=((v.pa??v.i)+1)%3;v.kk=k;v.arr=0;
    if(v.pa===1){let b=null,m=1e9;for(const t of W.trees)if(t.alive){const d=near(t,o.x,o.z)+near(t,W.CAMP.x,W.CAMP.z)*.3+R()*14;if(d<m&&near(t,o.x,o.z)>6){m=d;b=t}}v.car=0;if(!b)return{x:o.x+3,z:o.z+3,m:'crouch',t:4};const a=Math.atan2(o.x-b.x,o.z-b.z);return{x:b.x+Math.sin(a)*1.15,z:b.z+Math.cos(a)*1.15,l:b,m:'chop',t:4.5+R()*2,v:1.9,ha:1}}
    const a=(v.i*2.1+S.ald.p[k]*5)%6.28,r=(o.r||2)-.1,q=k==='muelle'?{x:o.x+(v.i%2?.7:-.7),z:Math.min(o.z-1.2,W.spots.dock.z-1.4)+R()*.5}:{x:o.x+Math.sin(a)*r,z:o.z+Math.cos(a)*r};if(v.pa===2){v.car=1;return{...q,l:o,m:'crouch',t:1.3,v:1.75}}v.car=0;return{...q,l:o,m:'chop',t:5+R()*2,v:1.6,ma:1}}
  // lo que llevan en la mano y en el hombro
  viste(v,dt,mode){if(!v.ch)return;const H=v._h??={};if(this.S.ald.e!==1){if(H.l)H.l.visible=false;if(H.h)H.h.visible=false;return}if(!H.l){H.l=make('log');H.l.scale.set(.62,.62,.62);H.l.position.set(.24,1.42,0);H.l.rotation.y=P;v.ch.root.add(H.l);H.h=this.G.hacha();v.ch.J.haR.add(H.h);H.h.position.set(0,-.08,.02);H.h.rotation.set(1.35,0,0)}if(H.h.parent!==v.ch.J.haR)v.ch.J.haR.add(H.h);H.l.visible=!!v.car;H.h.visible=mode==='chop';
    if(mode==='chop'){v.go=(v.go||0)+dt;if(v.go>.62){v.go=0;const d=near(v.p,this.G.player.p.x,this.G.player.p.z);if(d<40&&v.w?.l)this.G.puff(v.p.x+Math.sin(v.h)*.9,v.p.y+1,v.p.z+Math.cos(v.h)*.9,{c:['#c79a62','#e0bd86'],sp:2.4,up:1.2,g:8,l:.5,s:.05});if(d<13&&Math.random()<.6)this.G.sfx(v.w?.ha?'chop':'wood')}}}
  acciones(L,add,p){const G=this.G,S=this.S;if(S.ald.e===2){if(near(W.CAMP,p.x,p.z)<6)L.push([-.6,'Sentarte con todos',()=>G.asamblea()]);return}if(!this.viva)return;for(const k of K){if(S.ald.p[k]>=1)continue;const o=this.sitio(k);if(near(o,p.x,p.z)>(o.r||2)+2.4)continue;const n=Math.min(5,S.inv.wood);if(n>=2)L.push([.05,'Aportar '+n+' maderas',()=>{G.face(o.x,o.z);G.act('chop',1.3,1,()=>{const q=Math.min(n,S.inv.wood);S.inv.wood-=q;G.drawInv();G.sfx('build');S.ald.yo+=q;G.xp(8);for(const v of G.gen)if(this.de(v)===k)v.s.conf=clamp(v.s.conf+1.5,0,100);this.mas(k,q*.017)})}]);else L.push([.5,'Martillar',()=>{G.face(o.x,o.z);G.act('chop',1.86,1.7,()=>{G.sfx('wood');G.xp(2);S.ald.yo+=1;this.mas(k,.012)},t=>{const n=t/.62|0;if(n!==this.q){this.q=n;G.sfx('wood')}})}])}}
  paso(dt){const c=this.G.cam.position;for(const k of K){const o=this.o[k];if(o.g)o.g.visible=!this.G.dentro()&&near(o,c.x,c.z)<190}}
  barras(){return K.map(k=>[OBRAS[k].N,this.S.ald.p[k]])}
  // la que mas te necesita y queda cerca
  meta(){const S=this.S,k=S.ald.t&&S.ald.p[S.ald.t]<1?S.ald.t:K.filter(k=>S.ald.p[k]<1).sort((a,b)=>S.ald.p[a]-S.ald.p[b])[0];if(!k)return null;return[k,this.sitio(k)]}
}
export {K as TAREAS};
