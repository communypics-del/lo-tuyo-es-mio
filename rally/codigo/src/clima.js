// Los climas: luz, cielo, neblina, piso mojado. Un solo juego de valores compartido por todos los materiales.
import * as THREE from 'three';
const fijo=o=>{o.clone=()=>o;return o},V=(...a)=>new THREE.Vector3(...a);
export const SOL=fijo(V(-.62,.56,.48).normalize()),GLOW=fijo(V(.93,.82,.66)),MOJ=fijo(new THREE.Vector4(0,0,0,0)); // MOJ: mojado, noche, viento, tiempo
for(const k of['standard','physical','lambert','basic','phong'])Object.assign(THREE.ShaderLib[k].uniforms,{uSol:{value:SOL},uGlow:{value:GLOW},uMoj:{value:MOJ}});
THREE.ShaderChunk.fog_pars_vertex='#ifdef USE_FOG\nvarying vec3 vFw;\n#endif';THREE.ShaderChunk.fog_vertex='#ifdef USE_FOG\nvFw=(modelMatrix*vec4(transformed,1.)).xyz;\n#ifdef USE_INSTANCING\nvFw=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;\n#endif\n#endif';
THREE.ShaderChunk.fog_pars_fragment='#ifdef USE_FOG\nuniform vec3 fogColor,uSol,uGlow;varying vec3 vFw;uniform float fogDensity;\n#endif';
THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG
vec3 fd=vFw-cameraPosition;float fl=length(fd);float fs=pow(max(0.,dot(fd/fl,uSol)),5.);float ff=1.-exp(-fl*fogDensity);gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(fogColor,uGlow,fs*.7),ff);
#endif`;
import {T} from './camino.js';
export const climaDe=k=>{const c=CLIMAS[k]||CLIMAS.tarde;return{...c,...(T.pol?{pol:T.pol.map(v=>v.map(x=>x*(c.noc>.5?.2:c.moj>.5?.45:1)))}:{}),...(T.clima[k]||{})}};
export const CLIMAS={
  tarde:{n:'Atardecer',sol:[-.86,.27,.42],luz:0xffc08a,li:4.2,arr:0x8ea6d8,aba:0x6f5a40,hi:.80,nie:0xaa9ba0,de:.00026,glow:[1.12,.72,.42],cen:[.10,.20,.44],hor:[.80,.60,.46],nc:[1.45,.86,.50],ns:[.27,.29,.38],cu:.47,exp:.98,moj:0,noc:0,env:.70,pol:[[.36,.26,.18],[1.05,.76,.52]],sue:0x5e4630,sat:1.0,con:1.12,ton:[1.03,1.0,.95]},
  dia:{n:'Mañana',sol:[-.62,.56,.48],luz:0xffedd2,li:3.7,arr:0xb5cce4,aba:0x8a7450,hi:.55,nie:0xa3bbd0,de:.00017,glow:[.93,.82,.66],cen:[.13,.30,.60],hor:[.60,.72,.83],nc:[1.05,1.01,.95],ns:[.56,.60,.67],cu:.53,exp:.92,moj:0,noc:0,env:.62,pol:[[.58,.46,.32],[1.08,.87,.62]],sue:0x7d7055,sat:1.08,con:1.07,ton:[1.02,1,.97]},
  lluvia:{n:'Lluvia',sol:[-.52,.60,-.60],luz:0xc6d2e2,li:.75,arr:0x9fb2c8,aba:0x4a4438,hi:1.0,nie:0x76848f,de:.0021,glow:[.52,.58,.62],cen:[.10,.135,.19],hor:[.56,.61,.64],nc:[.66,.70,.74],ns:[.10,.13,.18],cu:.30,exp:1.02,moj:1,noc:.25,env:.95,pol:[[.16,.14,.12],[.46,.45,.43]],sue:0x3d3a33,sat:.86,con:1.12,ton:[.95,1,1.06]},
  noche:{n:'Noche',sol:[.55,.42,-.72],luz:0x7d93d8,li:.42,arr:0x3c4a78,aba:0x1c1a20,hi:.55,nie:0x1a2036,de:.0016,glow:[.16,.18,.30],cen:[.018,.026,.062],hor:[.115,.115,.20],nc:[.20,.20,.32],ns:[.030,.034,.068],cu:.44,exp:1.12,moj:.62,noc:1,env:.75,pol:[[.05,.045,.05],[.20,.18,.18]],sue:0x15161c,sat:.98,con:1.10,ton:[.98,.99,1.08]}};
