import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import glb from '../models/props.glb';
import * as TX from './texlist.js';
// relieve y rugosidad sacados del dibujo de cada textura
export const nrm={},rgh={};
function relief(n,im){const w=im.width,h=im.height,mk=()=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c},c=mk(),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);const s=g.getImageData(0,0,w,h).data,L=(x,y)=>{const i=(((y+h)%h)*w+(x+w)%w)*4;return(s[i]*.3+s[i+1]*.59+s[i+2]*.11)/255},A=g.createImageData(w,h),r=mk(),rg=r.getContext('2d'),B=rg.createImageData(w,h);let av=0;for(let i=0;i<w*h;i++)av+=L(i%w,i/w|0)/(w*h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,k=2.4,a=(L(x-1,y)-L(x+1,y))*k,b=(L(x,y+1)-L(x,y-1))*k,l=1/Math.hypot(a,b,1);A.data[i]=(a*l*.5+.5)*255;A.data[i+1]=(b*l*.5+.5)*255;A.data[i+2]=(l*.5+.5)*255;A.data[i+3]=255;const q=Math.max(.45,Math.min(1,.82-(L(x,y)-av)*1.1));B.data[i]=B.data[i+1]=B.data[i+2]=q*255;B.data[i+3]=255}
  g.putImageData(A,0,0);rg.putImageData(B,0,0);const T=c=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;return t};nrm[n]=T(c);rgh[n]=T(r)}
const PBR={paint:[.34,.25,.12],glass:[.07,0,0],chrome:[.18,1,.15],metal:[.5,.75,.6],rust:[.85,.35,1],rubber:[.95,0,.8],black:[.7,0,.4],orange:[.35,0,.2],light:[.2,0,0],red:[.25,0,0],whitehull:[.6,0,.7],hull:[.7,.1,.8],canvas:[.95,0,.7],rope:[1,0,1],bark:[1,0,1.3],palmbark:[1,0,1.3],rock:[.92,0,1.3],wood:[.85,0,1],darkwood:[.85,0,1],driftwood:[.95,0,1.1],paintmud:[.8,.1,.8]};
const cache={},mats={};export const tex={};export const props={};
export async function loadAssets(){
  await Promise.all(Object.entries(TX).map(([n,url])=>new Promise((ok,no)=>{const im=new Image();im.onload=()=>{
    const t=new THREE.Texture(im);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true;tex[n]=t;if(!/leaf|blade/.test(n))relief(n,im);ok()};im.onerror=no;im.src=url})));
  // el recorte de hojas y pasto no se repite
  for(const n of['palmleaf','pineleaf','bushleaf','jungleleaf','grassblade'])tex[n].wrapS=tex[n].wrapT=THREE.ClampToEdgeWrapping;
  const g=await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
  for(const o of g.scene.children){const L=[];o.traverse(m=>{if(m.isMesh)L.push({geometry:m.geometry,material:mat(m.material.name)})});props[o.name]=L}
}
const pbr=(n,o)=>{const p=PBR[n]||[.9,0,1];return new THREE.MeshStandardMaterial({...o,roughness:p[0]/(p[0]<.6?1:.82),metalness:p[1],roughnessMap:p[0]<.3?null:rgh[n],normalMap:p[2]?nrm[n]:null,normalScale:new THREE.Vector2(p[2],p[2])})};
export function mat(n){
  if(mats[n])return mats[n];const leaf=n.includes('leaf'),o={map:tex[n],vertexColors:true};let m;
  if(leaf){Object.assign(o,{alphaTest:.5,side:THREE.DoubleSide});m=new THREE.MeshStandardMaterial({...o,roughness:.72,metalness:0,envMapIntensity:.75});wind(m,n==='pineleaf'?.05:.13);m.leaf=1}
  else if(n==='glass')m=pbr(n,o);
  else if(n==='light'||n==='red'){m=pbr(n,o);m.emissive.set(n==='red'?0xaa0800:0xffd58a);m.emissiveIntensity=.25}
  else m=pbr(n,o);
  if(n==='canvas')m.side=THREE.DoubleSide;
  if(!['paint','glass','light','red'].includes(n))m.leaf?m.color.setRGB(1.55,1.22,.95):m.color.setScalar(1.25);m.name=n;return mats[n]=m;
}
export const windU={value:0};
// hojas y hierba: sombra de una sola muestra, no se nota en formas tan finas
export const thin=s=>{s.fragmentShader='#undef SHADOWMAP_TYPE_PCF_SOFT\n'+s.fragmentShader};
export function wind(m,amp){m.onBeforeCompile=s=>{thin(s);s.uniforms.uT=windU;s.vertexShader='uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
  #ifdef USE_INSTANCING
  vec3 ip=instanceMatrix[3].xyz;
  #else
  vec3 ip=modelMatrix[3].xyz;
  #endif
  float wv=sin(uT*1.7+ip.x*.3+ip.z*.2+position.x*.8)+.5*sin(uT*3.1+position.z*1.3+ip.x);transformed.xz+=wv*${amp.toFixed(3)}*vec2(.8,.5)*min(1.,position.y*.2);`);
  // la luz atraviesa las hojas
  s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
  #if NUM_DIR_LIGHTS>0
  reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.1,1.15,.5)*directionalLights[0].color*.055*(.35+pow(max(dot(-normalize(vViewPosition),-directionalLights[0].direction)*-1.,0.),3.)*2.2);
  #endif`)};m.customProgramCacheKey=()=>'w'+amp}
export function make(name,cast=true){const g=new THREE.Group();for(const p of props[name]){const m=new THREE.Mesh(p.geometry,p.material);m.castShadow=cast;m.receiveShadow=true;g.add(m)}g.name=name;return g}
export function instanced(name,mats4,cast=true){return props[name].map(p=>{const m=new THREE.InstancedMesh(p.geometry,p.material,mats4.length);mats4.forEach((x,i)=>m.setMatrixAt(i,x));m.castShadow=cast;m.receiveShadow=true;m.computeBoundingSphere();return m})}
