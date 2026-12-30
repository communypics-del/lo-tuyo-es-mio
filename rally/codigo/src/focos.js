// Las luces del garage. En movimiento prenden todas, con sombra solo la principal. Quieto, cada cuadro usa una sola luz corrida un poquito
// y con su sombra; al sumarlos, todas terminan con sombra blanda propia, y el cielo del cuarto tambien.
import * as THREE from 'three';import {hal} from './quieto.js';
const PI=Math.PI,V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),a=V(),b=V(),q=V();
export class Focos{constructor(S,{Q,lx=11,lz=8}){this.L=[];this.sol=0;this.solP=V(16,8,3);this.solC=new THREE.Color(1,1,1);this.hem=null;this.hb=0;this.fr=.6;this.techo=[];this.man=[];this.s=-1;this.air=0;this.caja=[lx,lz,5];const t=Q>2?2048:1024;
  const rv=this.rv=new THREE.SpotLight(0xffffff,0,0,.6,.8,2);rv.castShadow=true;rv.shadow.mapSize.set(t,t);rv.shadow.camera.near=.12;rv.shadow.camera.far=26;rv.shadow.bias=-.0005;rv.shadow.normalBias=.018;
  const D=this.D=new THREE.DirectionalLight(0xffffff,0);D.castShadow=true;D.shadow.mapSize.set(t,t);Object.assign(D.shadow.camera,{left:-lx-3,right:lx+3,top:lz+4,bottom:-lz-4,near:1,far:46});D.shadow.bias=-.0006;D.shadow.normalBias=.03;
  for(const l of[rv,D]){l.shadow.autoUpdate=false;l.target.userData.nada=1;S.add(l,l.target)}}
  // guarda como quedo cada luz: lo llama quien cambia las intensidades
  fija(){for(const l of this.L)l.userData.b=l.intensity;if(this.hem)this.hb=this.hem.intensity;this.s=-1;this.luces(0)}
  copia(l,k){const r=this.rv;r.position.copy(l.position);r.target.position.copy(l.target.position);r.color.copy(l.color);r.angle=Math.min(l.angle,1.35);r.penumbra=l.penumbra;r.decay=l.decay;r.intensity=l.userData.b*k;r.shadow.needsUpdate=true}
  solEn(x,y){a.copy(this.solP).normalize();b.set(0,1,0).cross(a).normalize();q.copy(a).cross(b);this.D.position.copy(a).addScaledVector(b,x).addScaledVector(q,y).multiplyScalar(22);this.D.color.copy(this.solC);this.D.shadow.needsUpdate=true;for(const m of this.techo)m.castShadow=true;this.esSol=1}
  sombra(){this.rv.shadow.needsUpdate=this.D.shadow.needsUpdate=true}
  luces(n){const L=this.L.filter(l=>l.visible&&l.userData.b>0&&!l.userData.fija);
    if(!n){if(this.s===0)return;this.s=0;for(const l of this.L)l.intensity=l.userData.b||0;if(this.hem)this.hem.intensity=this.hb;if(L.length){this.copia(L[0],1);L[0].intensity=0}else this.rv.intensity=0;this.D.intensity=this.sol;if(this.sol>0)this.solEn(0,0);else this.esSol=0;for(const[m,o]of this.man)m.opacity=o;return}
    this.s=n;if(n===1){for(const l of L)l.intensity=0;for(const[m,o]of this.man)m.opacity=o*.6}
    if(L.length){const i=(n-1)%L.length,k=Math.floor((n-1)/L.length)+1,l=L[i],u=(hal(k,2)+i*.382)%1,v=hal(k,3),R=l.userData.rect;this.copia(l,L.length);if(R){this.rv.position.x+=(u-.5)*R[0];this.rv.position.y+=(v-.5)*R[1];this.rv.position.z+=((hal(k,5)+u*.5)%1-.5)*R[2];this.rv.target.position.z+=(this.rv.position.z-l.position.z)*.8}else{const r=(l.userData.rad||.16)*Math.sqrt(v),t=u*2*PI;this.rv.position.x+=Math.cos(t)*r;this.rv.position.z+=Math.sin(t)*r}}
    const so=this.sol>0,f=this.fr;if(this.hem)this.hem.intensity=this.hb*(1-f);
    if(so&&n%3===0){const k=n/3,t=hal(k,2)*2*PI,r=Math.sqrt(hal(k,3))*.022;this.solEn(Math.cos(t)*r,Math.sin(t)*r);this.D.intensity=this.sol*3}
    else{const k=so?n-Math.floor(n/3):n,t=hal(k,2)*2*PI,h=hal(k,3),y=Math.max(.12,Math.sqrt(1-h)),r=Math.sqrt(Math.max(0,1-y*y));this.D.position.set(Math.cos(t)*r,y,Math.sin(t)*r).multiplyScalar(20);this.D.intensity=this.hb*f*1.5*(so?1.5:1);if(this.hem)this.D.color.copy(this.hem.color);for(const m of this.techo)m.castShadow=false;this.D.shadow.needsUpdate=true;this.esSol=0}}
  get aire(){if(!this.air)return null;const[x,z,y]=this.caja;if(this.sol>0)return this.esSol?{l:this.D,k:this.D.intensity*this.air,x,z,y}:null;return this.rv.intensity>0&&this.rv.angle<1.1?{l:this.rv,k:this.rv.intensity*this.air*.12,x,z,y,foco:1}:null}}
