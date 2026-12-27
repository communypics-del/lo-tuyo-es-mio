// Clima: sol, nubes, lluvia, tormenta y niebla, con lo propio de cada zona (nieve arriba, bruma en el pantano, calor en el desierto)
import * as THREE from 'three';
import {clamp,damp,lerp,smooth} from './util.js';
import * as W from './world.js';
import {SKYU} from './fx.js';
// nubes, agua que cae, niebla, oleaje, luz
const K={sol:[.55,0,.0010,1,1],nubes:[.80,0,.0014,1.15,.82],lluvia:[.98,.6,.0030,1.45,.62],tormenta:[1.08,1,.0040,2.1,.46],niebla:[.72,0,.0120,.7,.80]};
const SIG={sol:['sol','nubes','nubes','niebla'],nubes:['sol','lluvia','lluvia','tormenta','niebla'],lluvia:['nubes','sol','tormenta'],tormenta:['lluvia','nubes'],niebla:['sol','nubes']};
const AVISO={lluvia:'Empieza a llover. Con el ruido, nadie te oye llegar.',tormenta:'Se viene una tormenta',niebla:'Baja la niebla. Buen día para esconderse.'};
export class Clima{
  constructor(G){this.G=G;const S=G.S;S.clima??={k:'sol',t:5};this.v=[...K[S.clima.k]];this.ag=0;this.ni=0;this.fl=0;this.tr=6;this.tc=0;this.techo=false;
    const N=700,p=new Float32Array(N*12),c=new Float32Array(N*8),ix=[];for(let i=0;i<N;i++){const s=[Math.random(),Math.random(),Math.random()];for(let k=0;k<4;k++){p.set(s,i*12+k*3);c[i*8+k*2]=k&1?1:-1;c[i*8+k*2+1]=k>1?1:0}ix.push(i*4,i*4+1,i*4+2,i*4+1,i*4+3,i*4+2)}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('c',new THREE.BufferAttribute(c,2));g.setIndex(ix);
    this.u={T:{value:0},C:{value:new THREE.Vector3()},S:{value:0},A:{value:0},K:{value:new THREE.Color()}};
    this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:`uniform float T,S;uniform vec3 C;attribute vec2 c;varying float a;
     void main(){vec3 B=vec3(26.,16.,26.),v=mix(vec3(1.5,-17.,.6),vec3(.8+sin(position.x*40.)*.4,-1.7,.5),S);vec3 q=(fract(position+(v*T-C)/B)-.5)*B;q.y+=2.;if(S>.5)q.x+=sin(T*1.3+position.y*30.)*.3;vec3 w=q+C;vec3 d=normalize(cross(normalize(q+vec3(.001)),vec3(0.,1.,0.)));w+=d*c.x*mix(.011,.035,S);w.y+=c.y*mix(.55,.07,S);w.x-=c.y*mix(.048,0.,S);a=smoothstep(13.,6.,length(q.xz))*smoothstep(.6,2.,length(q.xz));gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
     fragmentShader:`uniform vec3 K;uniform float A;varying float a;void main(){gl_FragColor=vec4(K,A*a);}`}));this.m.frustumCulled=false;this.m.renderOrder=20;this.m.visible=false;G.scene.add(this.m)}
  get lluvia(){return this.v[1]>.25}
  // al dormir pasa el tiempo
  salta(){const C=this.G.S.clima;C.k=['sol','sol','nubes','lluvia','niebla'][Math.random()*5|0];C.t=3+Math.random()*4;this.v=[...K[C.k]]}
  pon(k){const C=this.G.S.clima;C.k=k;C.t=5;this.v=[...K[k]]}
  paso(dt){const G=this.G,S=G.S,C=S.clima,p=G.player.p,dentro=G.dentro();C.t-=dt/42;if(C.t<0){const L=SIG[C.k]||SIG.sol;C.k=L[Math.random()*L.length|0];C.t=(C.k==='sol'?6:2.5)+Math.random()*4;if(AVISO[C.k]&&!dentro)G.toast(AVISO[C.k])}
    const z=this.z=W.zona(p.x,p.z),t=[...K[C.k]];if(z==='desierto'){t[0]=.5;t[1]=0;t[2]=.0016;t[4]=Math.max(t[4],.95)}if(z==='pantano')t[2]=Math.max(t[2],.0085);if(z==='selva')t[2]=Math.max(t[2],.0032);if(S.volc>1){t[0]=Math.max(t[0],.9);t[4]*=.85}
    for(let i=0;i<5;i++)this.v[i]=damp(this.v[i],t[i],.35,dt);const[cov,ag,ni,ol]=this.v;this.niebla=ni;G.nubes(cov);if(!G.escena())W.MAR.u.value=ol;
    // el techo tapa la lluvia
    this.tc-=dt;if(this.tc<0){this.tc=.4;this.techo=dentro||G.bajoTecho()}
    const nieve=p.y>62?1:0,ceniza=S.volc>2&&!nieve?1:0,a=dentro?0:nieve?Math.max(ag,.35):ceniza?Math.max(ag,.5):ag;this.ag=damp(this.ag,this.techo?0:a,3,dt);this.m.visible=this.ag>.03;if(this.m.visible){const u=this.u;u.T.value=G.T;u.C.value.copy(G.cam.position);u.S.value=nieve||ceniza&&ag<.2?1:0;u.A.value=this.ag*(u.S.value?.9:.42);if(u.S.value&&!nieve)u.K.value.setRGB(.16,.15,.15);else u.K.value.setRGB(.62,.72,.8).multiplyScalar(lerp(1.1,.28,SKYU.uNight.value)*(nieve?1.4:1));if(!nieve&&ag>.2&&!this.techo)for(let i=0;i<2;i++){const x=p.x+(Math.random()-.5)*12,q=p.z+(Math.random()-.5)*12,h=Math.max(W.at(x,q),0);if(Math.abs(h-p.y)<4)G.puff(x,h+.04,q,{c:['#cfe0ea','#a9c0cc'],sp:.9,up:1.1,g:7,l:.25,s:.03})}}
    // rayos
    if(C.k==='tormenta'&&ag>.6){this.tr-=dt;if(this.tr<0){this.tr=7+Math.random()*13;this.fl=1;setTimeout(()=>G.sfx('trueno'),300+Math.random()*1600)}}this.fl=damp(this.fl,0,7,dt);
    // calor
    const calor=z==='desierto'&&S.time>11&&S.time<16.5&&!this.techo&&!dentro&&!G.conduce();if(calor&&G.jugando()){if(!S.avc){S.avc=1;G.toast('El sol del desierto te quita vida. Lleva cocos o ven más tarde.')}if(S.hp>35){S.hp=Math.max(35,S.hp-dt*.85);G.vida()}}
    G.lluviaS(dentro?0:ag*(this.techo?.45:1))}
  // despues de la luz del cielo
  luz(sky){const k=lerp(1,this.v[4],1)+0,f=this.fl;sky.sun.intensity*=k*(1-.35*smooth(.5,1,1-k));SKYU.uKey.value.multiplyScalar(k*k);SKYU.uAmb.value.multiplyScalar(lerp(1,.86,1-k)+f*2.4);if(f>.05){sky.sun.intensity+=f*2;SKYU.uKey.value.addScalar(f*.5)}}
}
