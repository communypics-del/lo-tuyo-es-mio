// El barco de las diez piezas: grada junto al muelle, casco en tres etapas, piezas colocadas y botadura
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {make} from './assets.js';
import {clamp,damp} from './util.js';
import {PIEZAS} from './cosas.js';
import * as W from './world.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const ETAPAS=[['la quilla',{wood:60}],['el casco',{wood:90,iron:18}],['la cubierta y la cabina',{wood:80,iron:26}]];
// donde va cada pieza sobre el casco: x,y,z,giro,tamano
const SITIO={timon:[0,.42,-.78,0,.8],llave:[.5,.95,-.92,.4,.8],ancla:[.55,.42,3.4,.5,.75],motor:[0,.42,-3.75,0,.62],helice:[0,-.95,-4.65,0,1],bomba:[1.05,.42,.4,.3,.7],deposito:[-1.0,.42,.2,0,.75],brujula:[-.45,1.0,-.92,0,1],cartas:[.8,.42,1.9,1.2,.6],radio:[-.6,2.3,-2.4,0,.9]};
export class Barco{
  constructor(G){this.G=G;const S=G.S,g=this.g=new THREE.Group(),D=W.spots.dock,x=D.x-10.5;let z=W.CAMP.z-6;while(W.at(x,z)>.55&&z<470)z+=.3;this.b=V(x,W.at(x,z)+.95,z-2.2);g.position.copy(this.b);g.rotation.x=.05;G.scene.add(g);
    this.h=[0,1,2].map(i=>{const m=make('b_casco'+i);m.visible=false;g.add(m);return m});this.pz={};for(const k in PIEZAS){const m=make('z_'+k),s=SITIO[k];m.position.set(s[0],s[1],s[2]);m.rotation.y=s[3];m.scale.setScalar(s[4]);m.visible=false;g.add(m);this.pz[k]=m}
    // caballetes y cartel
    const c=this.ca=new THREE.Group();for(const q of[-3,0,3])for(const s of[-1,1]){const l=make('log');l.position.set(x+s*1.0,W.at(x+s,this.b.z+q)+.1,this.b.z+q);l.rotation.y=0;l.scale.set(.7,.8,.7);c.add(l)}const si=make('sign');si.position.set(x+3.6,W.at(x+3.6,this.b.z-5),this.b.z-5);si.rotation.y=2.6;c.add(si);G.scene.add(c);
    // lo que va en la chata
    this.ch=Object.keys(PIEZAS).map((k,i)=>{const m=make('z_'+k);m.k=k;m.visible=false;G.truck.g.add(m);return m});this.muelle=V(D.x-4.6,0,D.z+11);this.f=S.flota?1:0;this.pinta()}
  get p(){return this.f?V(W.spots.dock.x-1,1,this.muelle.z):V(this.b.x+2.6,0,this.b.z)}
  cerca(r=5.2){const p=this.G.player.p;if(this.f)return Math.abs(p.x-W.spots.dock.x)<2&&Math.abs(p.z-this.muelle.z)<4&&p.y>.5;return Math.hypot(Math.max(0,Math.abs(p.x-this.b.x)-1.7),Math.max(0,Math.abs(p.z-this.b.z)-4.5))<r-3}
  pinta(){const S=this.G.S;this.g.visible=!!S.reparto||S.casco>0;this.ca.visible=!!S.reparto&&!this.f;this.h.forEach((m,i)=>m.visible=S.casco===i+1);for(const k in this.pz)this.pz[k].visible=S.puesto.includes(k)&&S.casco>2;let n=0;for(const m of this.ch){m.visible=S.carga.includes(m.k);if(m.visible){m.position.set((n%3-1)*.5,(S.bed>0?(S.bed>30?.62:.33):0)-.10,n<3?-1.02:-1.78);m.scale.setScalar(.52);n++}}
    if(S.casco&&!this.f&&!this.col){const h=S.casco>2?1.6:.6;this.col=this.G.world.createCollider(RAPIER.ColliderDesc.cuboid(1.6,h,4.4).setTranslation(this.b.x,this.b.y-.9+h,this.b.z))}if(this.f&&this.col){this.G.world.removeCollider(this.col,false);this.col=null}}
  // piezas listas para colocar: las livianas en la mochila, las pesadas con la chata al lado
  lista(){const S=this.G.S,q=this.G.chataCerca(this.b,17),p=this.G.player.p;return S.barco.filter(k=>{const l=S.loc[k];return l&&(l.t==='mano'||l.t==='brazos'||l.t==='chata'&&q||l.t==='suelo'&&Math.hypot(l.x-p.x,l.z-p.z)<6)})}
  coloca(){const S=this.G.S,k=this.lista()[0];if(!k)return;S.loc[k]={t:'barco'};this.G.guerra.sinc();this.G.sfx('build');this.G.xp(30);this.G.toast(PIEZAS[k][0][0].toUpperCase()+PIEZAS[k][0].slice(1)+' en su lugar: '+S.puesto.length+' de 10');this.G.save()}
  bota(){this.f=1;this.G.S.flota=1;this.pinta();this.de=this.g.position.clone();this.k=0;this.G.sfx('ola')}
  paso(dt){const G=this.G;if(!this.f||this.sale)return;const m=this.muelle,t=G.T;if(this.k!=null&&this.k<1){this.k=Math.min(1,this.k+dt/5);const e=this.k*this.k*(3-2*this.k);this.g.position.lerpVectors(this.de,m,e)}else{this.g.position.x=m.x;this.g.position.z=m.z}const y=(W.waveH(m.x,m.z,t)*2+W.waveH(m.x,m.z+3,t)+W.waveH(m.x,m.z-3,t))/4;const e=this.k==null?1:clamp(this.k*1.6-.4);this.g.position.y=damp(this.g.position.y,(1-e)*this.b.y+e*(y+.42),6,dt);this.g.rotation.set(Math.sin(t*.8)*.02,0,Math.sin(t*1.1)*.03)}
}
