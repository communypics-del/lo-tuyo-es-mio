// Personas modeladas en Blender: cuerpo continuo con esqueleto, controles de forma y gestos
import * as THREE from 'three';
import {unzlibSync} from 'fflate';
import RAW from './data/cuerpo.bin';
import {clamp,lerp,smooth} from './util.js';
import {LV} from './cel.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),TY={int16:Int16Array,uint16:Uint16Array,uint8:Uint8Array,float32:Float32Array};
export function unpack(raw){const b=unzlibSync(raw),n=new DataView(b.buffer,b.byteOffset).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(b.subarray(4,4+n))),A={};const o=b.byteOffset+4+n,B=o%4?b.slice(4+n).buffer:b.buffer,o0=o%4?0:o;for(const k in h.arr){const[a,l,t]=h.arr[k];A[k]=new TY[t](B,o0+a,l)}h.A=A;return h}
export const H=unpack(RAW),A=H.A,N=H.n,NJ=H.joints.length,Q=H.q*10;/* a metros */
export const ji=Object.fromEntries(H.joints.map((k,i)=>[k,i]));
const quads=f=>{const o=[];for(let i=0;i<f.length;i+=4){o.push(f[i],f[i+1],f[i+2]);if(f[i+3]!==f[i+2])o.push(f[i],f[i+2],f[i+3])}return o};
export const TRI={};for(const k of['body','eyeL','eyeR','lash','teeth','tights'])TRI[k]=quads(A['f_'+k]);
const two=(x,lo,hi)=>x<.5?[[lo,1-2*x]]:[[hi,2*x-1]];
export function controls(p){const f=p.fem,w=[];for(const[s,k]of[['f',f],['m',1-f]]){if(k<=0)continue;for(const[c,x]of[...two(p.weight,s+'wlo',s+'whi'),...two(p.muscle,s+'mlo',s+'mhi')])w.push([c,x*k])}
  w.push(...two(p.chest,'clo','chi').map(([c,x])=>[c,x*f]));for(const[k,c]of[['waist','waist'],['hips','hip'],['shoulders','sh'],['legs','leg'],['jaw','jaw'],['chin','chin'],['cheek','cheek'],['nose','nose'],['noseW','nw'],['ears','ear'],['eyeSize','eye'],['eyeGap','gap'],['lips','lip']])w.push(...two(p[k],c+'lo',c+'hi'));if(p.wrinkles>0)w.push(['old',p.wrinkles]);return w}
export function addTo(P,list){for(const[c,k]of list){if(Math.abs(k)<.001)continue;const I=A['i_'+c],d=A['d_'+c],q=k/Q;for(let i=0,j=0;i<I.length;i++,j+=3){const o=I[i]*3;P[o]+=d[j]*q;P[o+1]+=d[j+1]*q;P[o+2]+=d[j+2]*q}}return P}
export function shapeOf(p){const P=new Float32Array((N+NJ)*3),f=p.fem;for(let i=0;i<P.length;i++)P[i]=lerp(A.M[i],A.F[i],f)/Q;return addTo(P,controls(p))}
export const REF=Float32Array.from(A.F,v=>v/Q);// posicion de referencia para pintar
export function normals(P,tri,n=P.length/3){const O=new Float32Array(n*3);for(let t=0;t<tri.length;t+=3){const a=tri[t]*3,b=tri[t+1]*3,c=tri[t+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const i of[a,b,c]){O[i]+=x;O[i+1]+=y;O[i+2]+=z}}for(let i=0;i<O.length;i+=3){const l=Math.hypot(O[i],O[i+1],O[i+2])||1;O[i]/=l;O[i+1]/=l;O[i+2]/=l}return O}
// ---------- acabado: colores planos con borde de sombra limpio
export const UNTONE=`vec3 untone(vec3 c){float g=dot(c,vec3(.3,.59,.11));c=clamp(mix(vec3(g),c,.90),0.,.97);c=pow(c,vec3(2.2));
 const mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
 vec3 y=clamp(inverse(B)*c,0.,.93),a=1.-.983729*y,b=.0245786-.4329510*y,k=-(.000090537+.238081*y);vec3 v=(-b+sqrt(max(b*b-4.*a*k,0.)))/(2.*a);return max(inverse(A)*v,0.)/uEx;}
`;
export function toon({color=[255,255,255],sh=[.72,.66,.76],hi=.10,map=null,side=THREE.FrontSide,soft=.05,spec=0,decal=false}={}){const m=new THREE.ShaderMaterial({lights:true,side,vertexColors:true,defines:{...(map&&{MAP:''}),...(decal&&{DECAL:''})},uniforms:THREE.UniformsUtils.merge([THREE.UniformsLib.lights,{map:{value:null},uC:{value:new THREE.Vector3(...color).divideScalar(255)},uSh:{value:new THREE.Vector3(...sh)},uHi:{value:hi},uSo:{value:soft},uSp:{value:spec}}]),
  vertexShader:`#include <common>
#include <skinning_pars_vertex>
varying vec2 vT;varying vec3 vN,vW,vC;void main(){vT=uv;vC=color.rgb;vec3 transformed=position;
#include <beginnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vN=mat3(modelMatrix)*objectNormal;vec4 w=modelMatrix*vec4(transformed,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
varying vec2 vT;varying vec3 vN,vW,vC;uniform sampler2D map;uniform vec3 uC,uSh,uL,uKeyD;uniform float uHi,uEx,uA,uSo,uSp;
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
uniform mat4 directionalShadowMatrix[NUM_DIR_LIGHT_SHADOWS];
#endif
${UNTONE}void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec3 c=uC*vC;float add=0.;
#ifdef MAP
 vec4 t=texture2D(map,vT);
#ifdef DECAL
 if(t.a<.5)discard;t.rgb/=max(t.a,.01);
#endif
 c*=t.rgb;
#endif
 vec3 vd=normalize(cameraPosition-vW),k=normalize(uKeyD*.75+vd*.5+vec3(0.,.45,0.));float l=dot(n,k)*.5+.5+add;
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
 if(receiveShadow){vec4 sc=directionalShadowMatrix[0]*vec4(vW+uKeyD*.05+n*.03,1.);l-=(1.-getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,1.,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,sc))*.22;}
#endif
 float w=max(fwidth(l)*1.2,uSo);float s1=smoothstep(.60-w,.60+w,l),s2=smoothstep(.36-w,.36+w,l);vec3 q=c*mix(uSh*mix(vec3(.84,.80,.86),vec3(1.),s2),vec3(1.),s1);
 q=mix(q,min(q*1.12+.05,vec3(1.)),uHi*4.*smoothstep(.90-w,.90+w,l));float rim=1.-max(dot(n,vd),0.);q+=c*smoothstep(.62,.80,rim)*s1*.16;
 if(uSp>0.){vec3 h=normalize(k+vd);q=mix(q,vec3(1.),uSp*smoothstep(.965,.985,dot(n,h)));}
 q*=uL;
#if NUM_POINT_LIGHTS > 0
 {vec3 vp=(viewMatrix*vec4(vW,1.)).xyz,vn=(viewMatrix*vec4(n,0.)).xyz;for(int i=0;i<NUM_POINT_LIGHTS;i++){vec3 r=pointLights[i].position-vp;float a=getDistanceAttenuation(length(r),pointLights[i].distance,pointLights[i].decay)*smoothstep(-.2,.2,dot(normalize(r),vn));q+=c*min(pointLights[i].color*a*.16,vec3(.7));}}
#endif
 gl_FragColor=vec4(untone(q),uA);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`});m.uniforms.map.value=map;m.map=map;Object.assign(m.uniforms,LV);return m}
let ink;export const inkM=()=>ink??=(()=>{const m=new THREE.ShaderMaterial({side:THREE.BackSide,vertexColors:true,uniforms:LV,vertexShader:`#include <common>
#include <skinning_pars_vertex>
varying vec3 vC;void main(){vC=color.rgb;vec3 transformed=position;
#include <beginnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vec4 p=modelViewMatrix*vec4(transformed,1.);float s=length(modelMatrix[0].xyz);p.xyz+=normalize(normalMatrix*objectNormal)*s*(.0009+.00052*min(-p.z,12.));gl_Position=projectionMatrix*p;}`,fragmentShader:`uniform vec3 uL;varying vec3 vC;void main(){gl_FragColor=vec4((vec3(.0050,.0028,.0050)+vC*vC*.012)*uL,1.);}`});m.shared=true;return m})();
// ---------- esqueleto: mismos nombres que usa el movimiento
const PAR={spine:'hips',neck:'spine',head:'neck',shL:'spine',shR:'spine',elL:'shL',elR:'shR',haL:'elL',haR:'elR',thL:'hips',thR:'hips',knL:'thL',knR:'thR',foL:'knL',foR:'knR'};
const REFH=[0,1,2].map(k=>A.F[(N+3)*3+k]/Q);
export function skeleton(P,anc){const j={},J={};H.joints.forEach((k,i)=>j[k]=V(P[(N+i)*3],P[(N+i)*3+1],P[(N+i)*3+2]));
  j.spine.set(0,j.hips.y+.06,j.hips.z);let sole=9;for(let i=0;i<N;i++)sole=Math.min(sole,P[i*3+1]);const d=(a,b)=>j[a].distanceTo(j[b]),thigh=d('thL','knL'),shin=d('knL','foL'),foot=j.foL.y-sole,arm=d('shL','elL'),fore=d('elL','haL'),hy=thigh+shin+foot-(j.thL.y-j.hips.y);
  for(const k of H.joints){const g=J[k]=new THREE.Group();g.name=k;const q=PAR[k];if(q){J[q].add(g);const c=k.slice(0,2);if(c==='kn')g.position.set(0,-thigh,0);else if(c==='fo')g.position.set(0,-shin,0);else if(c==='el')g.position.set(0,-arm,0);else if(c==='ha')g.position.set(0,-fore,0);else g.position.copy(j[k]).sub(j[q])}else g.position.set(0,hy,0)}
  // dos huesos extra para el pelo largo, la cola y las trenzas
  const an=anc||[[0,.6,-.05]],hp=[0,1].map(i=>{const a=an[i]||an[0],q=J['pelo'+i]=new THREE.Group(),v=V(a[0],a[1]-REFH[1]+j.head.y,a[2]-REFH[2]+j.head.z);q.position.copy(v).sub(j.head);J.head.add(q);return v});
  const inv=H.joints.map(k=>{const q=new THREE.Quaternion(),c=k.slice(0,2),t={sh:['el',c],th:['kn',c],kn:['fo',c],el:['ha',c],ha:['el','ha']}[c];if(t){const s=k.slice(2),v=c==='ha'?j[k].clone().sub(j['el'+s]):j[t[0]+s].clone().sub(j[k]);q.setFromUnitVectors(V(0,-1,0),v.normalize())}return new THREE.Matrix4().compose(j[k],q,V(1,1,1)).invert()});
  for(const v of hp)inv.push(new THREE.Matrix4().makeTranslation(-v.x,-v.y,-v.z));const sk=new THREE.Skeleton([...H.joints.map(k=>J[k]),J.pelo0,J.pelo1],inv);return{J,sk,j,hy,D:{thigh,shin,foot,arm,fore},sole}}
export function skinned(geo,mat,sk,root,{line=true,shadow=true}={}){const L=[];for(const[m,ly]of line?[[mat,0],[inkM(),1]]:[[mat,0]]){const q=new THREE.SkinnedMesh(geo,m);q.bind(sk,new THREE.Matrix4());q.frustumCulled=false;if(ly){q.layers.set(1)}else{q.castShadow=shadow;q.receiveShadow=true}root.add(q);L.push(q)}return L}
// junta muchas piezas en una sola malla: menos trabajo para el iPad
export class Junta{
  constructor(){this.p=[];this.n=[];this.u=[];this.c=[];this.s=[];this.w=[];this.i=[];this.gi=[];this.gn=0;this.k=0}
  add(P,Nn,tri,si,sw,col,uv,zone,sh){const M=new Map(),gi=++this.gn;for(let t=0;t<tri.length;t++){const v=tri[t],z=zone?zone[t/3|0]:0,key=v*16+z;let k=M.get(key);if(k===undefined){k=this.k++;M.set(key,k);this.p.push(P[v*3],P[v*3+1],P[v*3+2]);this.n.push(Nn[v*3],Nn[v*3+1],Nn[v*3+2]);const c=typeof col==='function'?col(v,z):col,f=1/255;this.gi.push(gi%31+clamp((sh?sh[v]/160:1)*.6,0,.98));this.c.push(c[0]*f,c[1]*f,c[2]*f);const q=uv?uv(v):[0,0];this.u.push(q[0],q[1]);if(typeof si==='number'){this.s.push(si,0,0,0);this.w.push(1,0,0,0)}else for(let j=0;j<4;j++){this.s.push(si[v*4+j]);this.w.push(sw[v*4+j]/255)}}this.i.push(k)}return M}
  geo(){const g=new THREE.BufferGeometry(),F=(n,a,k)=>g.setAttribute(n,new THREE.Float32BufferAttribute(a,k));F('position',this.p,3);F('normal',this.n,3);F('uv',this.u,2);F('gid',this.gi,1);F('color',this.c,3);g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(this.s,4));F('skinWeight',this.w,4);g.setIndex(this.i);return g}
}
