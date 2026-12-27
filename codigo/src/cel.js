// Personajes 3D con acabado de pixel art: colores planos, sombra en bloques calculada por pixel de la textura y contorno
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {clamp,lerp,noise} from './util.js';
export const hex=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
export const mul=(c,k)=>c.map((v,i)=>clamp(v*(k[i]??k),0,255)),mix=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
// f(u,v,x,y) => [r,g,b,luz] con luz -1..1 (0 neutro); luz null = hueco
export function tex(w,h,f){w=Math.max(2,Math.round(w));h=Math.max(2,Math.round(h));const D=new Uint8Array(w*h*4);for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i+=4){const q=f((x+.5)/w,(y+.5)/h,x,y);D[i]=q[0];D[i+1]=q[1];D[i+2]=q[2];D[i+3]=q[3]===null?0:clamp(Math.round(128+(q[3]||0)*127),2,255)}
  const t=new THREE.DataTexture(D,w,h);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.needsUpdate=true;return t}
export const LV={uL:{value:new THREE.Vector3(1,1,1)},uEx:{value:1},uA:{value:0},uKeyD:{value:new THREE.Vector3(.4,.7,.5)}};
export const setLight=(sun,night,col,ex,post)=>{LV.uA.value=post?0:1;const m=Math.max(col.r,col.g,col.b,1e-4),w=.42*(1-night),d=lerp(1,.40,night);LV.uL.value.set(d*lerp(1,col.r/m,w)*lerp(1,.72,night),d*lerp(1,col.g/m,w)*lerp(1,.86,night),d*lerp(1,col.b/m,w)*lerp(1,1.2,night));LV.uEx.value=ex;LV.uKeyD.value.copy(sun).normalize()};
export function cel(map,{sh=[.70,.60,.70],hi=.2,side=THREE.FrontSide,gain=1}={}){return new THREE.ShaderMaterial({lights:true,side,uniforms:THREE.UniformsUtils.merge([THREE.UniformsLib.lights,{map:{value:null},uSh:{value:new THREE.Vector3(...sh)},uHi:{value:hi},uG:{value:gain}}]),
  vertexShader:`varying vec2 vT;varying vec3 vN,vW;void main(){vT=uv;vN=mat3(modelMatrix)*normal;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
varying vec2 vT;varying vec3 vN,vW;uniform sampler2D map;uniform vec3 uSh,uL,uKeyD;uniform float uHi,uEx,uG,uA;
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
uniform mat4 directionalShadowMatrix[NUM_DIR_LIGHT_SHADOWS];
#endif
vec3 untone(vec3 c){float g=dot(c,vec3(.3,.59,.11));c=clamp(mix(vec3(g),c,.88),0.,.97);c=pow(c,vec3(2.2));
 const mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
 vec3 y=clamp(inverse(B)*c,0.,.93),a=1.-.983729*y,b=.0245786-.4329510*y,k=-(.000090537+.238081*y);vec3 v=(-b+sqrt(max(b*b-4.*a*k,0.)))/(2.*a);return max(inverse(A)*v,0.)/uEx;}
void main(){vec2 rs=vec2(textureSize(map,0)),d=(floor(vT*rs)+.5)/rs-vT;vec2 ux=dFdx(vT),uy=dFdy(vT);float D=ux.x*uy.y-ux.y*uy.x;vec2 o=abs(D)>1e-12?vec2(uy.y*d.x-uy.x*d.y,-ux.y*d.x+ux.x*d.y)/D:vec2(0.);o=clamp(o,-40.,40.);
 vec3 n=normalize(vN+dFdx(vN)*o.x+dFdy(vN)*o.y),w=vW+dFdx(vW)*o.x+dFdy(vW)*o.y;if(!gl_FrontFacing)n=-n;
 vec4 t=texelFetch(map,ivec2(mod(floor(vT*rs),rs)),0);if(t.a<.004)discard;
 vec3 vd=normalize(cameraPosition-w),k=normalize(uKeyD*.75+vd*.55+vec3(0.,.55,0.));float l=dot(n,k)*.5+.5+(t.a*2.-1.)*.42;float s=1.;
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
 if(receiveShadow){vec4 sc=directionalShadowMatrix[0]*vec4(w+uKeyD*.16+n*.02,1.);s=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,1.,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,sc);l-=step(s,.5)*.2;}
#endif
 vec3 c=t.rgb;if(l>.93)c=mix(c,vec3(1.,.96,.86),uHi);else if(l<.36)c*=uSh*uSh*vec3(.92,.86,.98);else if(l<.60)c*=uSh;
 vec3 q=c*uL*uG;
#if NUM_POINT_LIGHTS > 0
 {vec3 vp=(viewMatrix*vec4(w,1.)).xyz,vn=(viewMatrix*vec4(n,0.)).xyz;for(int i=0;i<NUM_POINT_LIGHTS;i++){vec3 r=pointLights[i].position-vp;float a=getDistanceAttenuation(length(r),pointLights[i].distance,pointLights[i].decay)*step(-.1,dot(normalize(r),vn));vec3 e=pointLights[i].color*a*.16;q+=c*min(e,vec3(.7));}}
#endif
 gl_FragColor=vec4(untone(q),uA);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`})._map(map)}
THREE.ShaderMaterial.prototype._map=function(t){this.uniforms.map.value=t;this.map=t;Object.assign(this.uniforms,LV);return this};
let ink;const inkM=()=>ink??=(()=>{const m=new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:LV,vertexShader:`void main(){vec4 p=modelViewMatrix*vec4(position,1.);float s=length(modelMatrix[0].xyz);p.xyz+=normalize(normalMatrix*normal)*s*(.0028+.0010*min(-p.z,12.));gl_Position=projectionMatrix*p;}`,fragmentShader:`uniform vec3 uL;void main(){gl_FragColor=vec4(vec3(.0050,.0028,.0050)*uL,1.);}`});m.shared=true;return m})();
// por hueso: una pieza por material y un solo contorno
export function fuse(root,merge=true){const G=[];root.traverse(o=>{if(o.isGroup)G.push(o)});for(const g of G){const by=new Map(),all=[];for(const o of[...g.children])if(o.isMesh&&!o.material.cut&&!o.material.shared){o.updateMatrix();const q=o.geometry.clone();if(!q.index)q.setIndex([...Array(q.attributes.position.count).keys()]);q.applyMatrix4(o.matrix);all.push(q);if(merge){o.geometry.dispose();if(!by.has(o.material))by.set(o.material,[]);by.get(o.material).push(q);g.remove(o)}}
  if(!all.length)continue;for(const[m,L]of by){const q=new THREE.Mesh(L.length>1?mergeGeometries(L):L[0],m);q.castShadow=q.receiveShadow=true;g.add(q)}
  const q=new THREE.Mesh(mergeGeometries(all.map(q=>{const c=q.clone();c.deleteAttribute('uv');return c})),inkM());q.layers.set(1);g.add(q)}}
// pliegues: [x0,y0,x1,y1,fuerza,ancho] en coordenadas 0..1 (y hacia arriba)
export const crease=(L,u,v,a)=>{let s=0;for(const[x0,y0,x1,y1,k,w=.03]of L){const dx=(x1-x0)*a,dy=y1-y0,px=(u-x0)*a,py=v-y0,t=clamp((px*dx+py*dy)/(dx*dx+dy*dy)),d=Math.hypot(px-dx*t,py-dy*t),W=w*(1.15-Math.abs(t-.35)*1.1);if(d<W)s-=k;else if(d<W*2.2&&py-dy*t>0)s+=k*.45}return s};
export const blot=(x,y,s,k=.3,q=.17)=>{const n=noise(x*q+s,y*q*.8+s*3);return n>.66?k:n<.32?-k:0};
