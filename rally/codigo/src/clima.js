// Los climas: luz, cielo, neblina, piso mojado. Un solo juego de valores compartido por todos los materiales.
import * as THREE from 'three';
const fijo=o=>{o.clone=()=>o;return o},V=(...a)=>new THREE.Vector3(...a);
export const SOL=fijo(V(-.62,.56,.48).normalize()),GLOW=fijo(V(.93,.82,.66)),MOJ=fijo(new THREE.Vector4(0,0,0,0)); // MOJ: mojado, noche, viento, tiempo
// el color del aire en cada direccion: lo llena cielo.js y lo leen todas las cosas para perderse a lo lejos
export const LW=128,LH=48,LUT=fijo(new THREE.DataTexture(new Uint16Array(LW*LH*4),LW,LH,THREE.RGBAFormat,THREE.HalfFloatType));LUT.magFilter=LUT.minFilter=THREE.LinearFilter;LUT.wrapS=THREE.RepeatWrapping;LUT.needsUpdate=true;
for(const k of['standard','physical','lambert','basic','phong'])Object.assign(THREE.ShaderLib[k].uniforms,{uSol:{value:SOL},uGlow:{value:GLOW},uMoj:{value:MOJ},uLut:{value:LUT}});
THREE.ShaderChunk.fog_pars_vertex='#ifdef USE_FOG\nvarying vec3 vFw;\n#endif';THREE.ShaderChunk.fog_vertex='#ifdef USE_FOG\nvFw=(modelMatrix*vec4(transformed,1.)).xyz;\n#ifdef USE_INSTANCING\nvFw=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;\n#endif\n#endif';
THREE.ShaderChunk.fog_pars_fragment='#ifdef USE_FOG\nuniform vec3 fogColor,uSol,uGlow;varying vec3 vFw;uniform float fogDensity;\n#endif';
THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG
vec3 fd=vFw-cameraPosition;float fl=length(fd);float fs=pow(max(0.,dot(fd/fl,uSol)),5.);float ff=1.-exp(-fl*fogDensity);gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(fogColor,uGlow,fs*.7),ff);
#endif`;
// desde calidad media, la lejania toma el color del cielo que tiene atras y los azules se van primero: asi se ve la profundidad
export const neblina=()=>{THREE.ShaderChunk.fog_pars_fragment='#ifdef USE_FOG\nuniform vec3 fogColor,uSol,uGlow;varying vec3 vFw;uniform float fogDensity;uniform sampler2D uLut;\n#endif';THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG
{vec3 fd=vFw-cameraPosition;float fl=length(fd);fd/=fl;float fy=fd.y*fl,fk=.012;float fo=fl*fogDensity*(abs(fy)>.5?clamp((1.-exp(-fy*fk))/(fy*fk),.15,2.5):1.);float fe=asin(clamp(max(fd.y,.035),0.,1.))/1.5707963;vec3 fc=textureLod(uLut,vec2(atan(fd.z,fd.x)/6.2831853+.5,sqrt(fe)),0.).rgb;fc=mix(fc,fogColor,.25);fc+=uGlow*pow(max(0.,dot(fd,uSol)),12.)*.10;gl_FragColor.rgb=gl_FragColor.rgb*exp(-fo*vec3(.80,1.,1.30))+fc*(1.-exp(-fo));}
#endif`};
import {T} from './camino.js';
export const climaDe=k=>{const c=CLIMAS[k]||CLIMAS.tarde;return{...c,...(T.pol?{pol:T.pol.map(v=>v.map(x=>x*(c.noc>.5?.2:c.moj>.5?.45:1)))}:{}),...(T.clima[k]||k==='dorada'&&T.clima.tarde||{}),...(k==='dorada'&&T.clima.tarde?{nie:c.nie}:{})}};
export const CLIMAS={
  dorada:{n:'Hora dorada',sol:[-.90,.205,.40],luz:0xffcfa2,li:4.7,arr:0xa9b4cc,aba:0x8a6a42,hi:.62,nie:0xd2b290,de:.00052,nub:.30,cie:.98,glow:[1.35,.92,.55],cen:[.16,.26,.44],hor:[.98,.80,.60],nc:[1.45,1.0,.68],ns:[.46,.42,.42],cu:.57,exp:1.0,moj:0,noc:0,env:1.0,vel:1,pol:[[.62,.46,.31],[1.35,1.0,.68]],sue:0x7a5c3c,sat:1.0,con:1.0,ton:[1.03,1.0,.95]},
  tarde:{n:'Atardecer',sol:[-.86,.27,.42],luz:0xffc08a,li:4.2,arr:0x8ea6d8,aba:0x6f5a40,hi:.80,nie:0xaa9ba0,de:.00026,nub:.52,vel:.8,glow:[1.12,.72,.42],cen:[.10,.20,.44],hor:[.80,.60,.46],nc:[1.45,.86,.50],ns:[.27,.29,.38],cu:.47,exp:.98,moj:0,noc:0,env:.70,pol:[[.36,.26,.18],[1.05,.76,.52]],sue:0x5e4630,sat:1.0,con:1.12,ton:[1.03,1.0,.95]},
  dia:{n:'Mañana',sol:[-.62,.56,.48],luz:0xffedd2,li:3.7,arr:0xb5cce4,aba:0x8a7450,hi:.55,nie:0xa3bbd0,de:.00017,nub:.50,vel:.55,glow:[.93,.82,.66],cen:[.13,.30,.60],hor:[.60,.72,.83],nc:[1.05,1.01,.95],ns:[.56,.60,.67],cu:.53,exp:.92,moj:0,noc:0,env:.62,pol:[[.58,.46,.32],[1.08,.87,.62]],sue:0x7d7055,sat:1.08,con:1.07,ton:[1.02,1,.97]},
  lluvia:{n:'Lluvia',sol:[-.52,.60,-.60],luz:0xc6d2e2,li:.75,arr:0x9fb2c8,aba:0x4a4438,hi:1.0,nie:0x76848f,de:.0021,nub:.98,glow:[.52,.58,.62],cen:[.10,.135,.19],hor:[.56,.61,.64],nc:[.66,.70,.74],ns:[.10,.13,.18],cu:.30,exp:1.18,moj:1,noc:.25,env:.95,pol:[[.16,.14,.12],[.46,.45,.43]],sue:0x3d3a33,sat:.80,con:1.12,ton:[.95,1,1.06]},
  arco:{n:'Sol y lluvia',sol:[-.80,.33,.50],luz:0xffdcae,li:3.6,arr:0x9db4d2,aba:0x5c5242,hi:.70,nie:0x9aa7b4,de:.00048,nub:.60,glow:[1.02,.80,.55],cen:[.11,.23,.46],hor:[.62,.66,.70],nc:[1.15,.98,.80],ns:[.30,.34,.42],cu:.45,exp:.98,moj:.82,noc:0,env:.80,vel:.7,seco:1,arco:1,llo:.45,pol:[[.40,.38,.35],[1.0,.95,.86]],sue:0x54483a,sat:1.06,con:1.12,ton:[1.01,1.0,.98]},
  noche:{n:'Noche',sol:[.55,.42,-.72],luz:0x7d93d8,li:.42,arr:0x3c4a78,aba:0x1c1a20,hi:.55,nie:0x1a2036,de:.0016,nub:.46,glow:[.16,.18,.30],cen:[.018,.026,.062],hor:[.115,.115,.20],nc:[.20,.20,.32],ns:[.030,.034,.068],cu:.44,exp:1.5,moj:.62,noc:1,env:.75,pol:[[.05,.045,.05],[.20,.18,.18]],sue:0x15161c,sat:.84,con:1.10,ton:[.98,.99,1.08]}};
