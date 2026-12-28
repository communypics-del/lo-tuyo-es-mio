import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {tex,nrm,instanced,make,wind,windU,thin} from './assets.js';
import {SKYU,SKYG,Sky,skyJS,trans} from './fx.js';
import {clamp,lerp,smooth,rng,noise,fbm} from './util.js';
export const SIZE=1000,N=500,STEP=SIZE/N,HALF=SIZE/2;
export const H=new Float32Array((N+1)*(N+1));const S=new Float32Array((N+1)*(N+1)*4);const roadD=new Float32Array((N+1)*(N+1)).fill(99);
const coast=a=>{let q=Math.atan2(Math.sin(a-Math.PI/2),Math.cos(a-Math.PI/2));return 352+27*Math.sin(a*3+1)+17*Math.sin(a*5+2)+8*Math.sin(a*11)-40*Math.exp(-((q/.28)**2))};
export const MONT={x:-75,z:-90,r:170};
// zonas: centro y radio. El relieve, el color, las plantas, los animales y el clima salen de aca
export const ZONAS={playa:['la playa',0,250,62],montana:['la montaña',-75,-90,120],volcan:['el volcán',146,-42,60],pantano:['el pantano',-152,96,56],desierto:['el desierto',246,18,74],selva:['la selva',-222,-196,66],acantilado:['el acantilado',-66,-314,64],ruinas:['las ruinas',96,-284,30],pradera:['la pradera',158,142,52],islote:['el islote',-150,386,30]};
export const zona=(x,z)=>{let b=null,m=1;for(const k in ZONAS){const[,a,c,r]=ZONAS[k],d=Math.hypot(x-a,z-c)/r;if(d<m){m=d;b=k}}return b};
export const enZona=(k,x,z)=>1-Math.hypot(x-ZONAS[k][1],z-ZONAS[k][2])/ZONAS[k][3];
export const CRATER=17,LAVA=31;
function raw(x,z){
  const r=Math.hypot(x,z),a=Math.atan2(z,x),d=coast(a)-r;let h;
  if(d<0)h=Math.max(-15,d*.1-.0);else h=d<34?d*.055:1.87;
  h+=smooth(34,120,d)*(3+13*fbm(x*.014+5,z*.014+9,4));
  const m=1-Math.hypot(x-MONT.x,z-MONT.z)/MONT.r;if(m>0)h+=Math.pow(m,1.7)*108*(.72+.56*(1-Math.abs(fbm(x*.022+40,z*.022,2)*2-1)));
  if(d>8)h+=(fbm(x*.08,z*.08,2)-.5)*.7*smooth(8,40,d);
  let e=enZona('volcan',x,z);if(e>0){const D=(1-e)*60,c=D>CRATER?lerp(3,48,Math.pow(clamp((60-D)/(60-CRATER)),1.25)):lerp(LAVA-1.2,48,smooth(9,CRATER,D));h=lerp(h,c+(fbm(x*.09,z*.09,3)-.5)*5*smooth(0,.12,e)*(D>14?1:.1),smooth(0,.16,e))}
  e=enZona('pantano',x,z);if(e>0)h=lerp(h,-1.05+2.5*fbm(x*.085+8,z*.085,3),smooth(0,.52,e));
  e=enZona('desierto',x,z);if(e>0&&d>20)h=lerp(h,4.2+2.6*Math.abs(Math.sin(x*.07+Math.sin(z*.05)*1.4))+fbm(x*.03,z*.03,2)*2,smooth(0,.4,e));
  e=enZona('acantilado',x,z);if(e>0&&d>0)h=lerp(h,19+fbm(x*.05,z*.05,3)*4,smooth(0,.62,e)*smooth(2,13,d));
  e=enZona('ruinas',x,z);if(e>0&&d>12)h=lerp(h,6.5,smooth(0,.4,e));
  e=enZona('islote',x,z);if(e>0)h=Math.max(h,lerp(-6,4.6,smooth(0,.62,e))+(fbm(x*.1,z*.1,2)-.5)*1.2);
  return h}
let zc=420;while(raw(0,zc)<1.45)zc-=.5;
export const CAMP=new THREE.Vector3(0,1.7,zc-4);
export const at=(x,z)=>{const u=clamp((x+HALF)/STEP,0,N-.001),v=clamp((z+HALF)/STEP,0,N-.001),i=u|0,j=v|0,f=u-i,g=v-j,W=N+1,a=H[j*W+i],b=H[j*W+i+1],c=H[(j+1)*W+i],d=H[(j+1)*W+i+1];return f+g<1?a+(b-a)*f+(c-a)*g:d+(c-d)*(1-f)+(b-d)*(1-g)};
export const slope=(x,z)=>Math.hypot(at(x+1,z)-at(x-1,z),at(x,z+1)-at(x,z-1))/2;
export const roadAt=(x,z)=>roadD[Math.round((z+HALF)/STEP)*(N+1)+Math.round((x+HALF)/STEP)]??99;
let zs=CAMP.z;
export const spots={};
// donde puede instalarse cada vecino: cambia en cada partida, siempre lejos del campamento y entre si
export const SITIOS=[[-285,60,'la costa oeste'],[-300,-70,'el noroeste'],[-150,-290,'el norte, detrás de la selva'],[10,-335,'el borde del acantilado'],[180,-240,'el noreste, detrás de las ruinas'],[300,-95,'la costa este'],[265,120,'el sur del desierto'],[170,225,'el sureste'],[-215,215,'el suroeste'],[45,-190,'el valle del norte'],[70,55,'el llano del centro']];
let SEM=1,EVITA=[];export const semilla=(n,ev=[])=>{SEM=n;EVITA=ev};
function casas(flat){const r=rng(SEM),T=SITIOS.map(q=>[r(),q]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]),L=spots.casas=[];const nr=(q,x,z,d)=>Math.hypot(q.x-x,q.z-z)<d;
  for(const paso of[1,.8,.55])for(const[ax,az,t]of T){if(L.length>=8||L.some(q=>q.t===t))continue;let b=null,m=1e9;const f=r()*6.28;for(let k=0;k<520;k++){const R=Math.sqrt(k)*2.6,a=k*2.4+f,x=Math.round((ax+Math.cos(a)*R)/2.5)*2.5+1.25,z=Math.round((az+Math.sin(a)*R)/2.5)*2.5+1.25,h=at(x,z);if(h<2.6||h>46||roadAt(x,z)<20*paso||nr(CAMP,x,z,150*paso)||nr(spots.solar,x,z,120*paso)||nr(spots.silas,x,z,105*paso)||nr(spots.mina,x,z,45)||enZona('volcan',x,z)>-.25||enZona('ruinas',x,z)>-.5||enZona('pantano',x,z)>0||L.some(q=>nr(q,x,z,105*paso))||EVITA.some(q=>nr(q,x,z,34)))continue;
      let lo=h,hi=h;for(let i=0;i<12;i++)for(const d of[6,12]){const y=at(x+Math.cos(i*.524)*d,z+Math.sin(i*.524)*d);lo=Math.min(lo,y);hi=Math.max(hi,y)}if(lo<1.6)continue;const n=(hi-lo)*3+R*.05+Math.max(0,roadAt(x,z)-60)*.03+r()*2;if(n<m){m=n;b={x,z,y:(lo+hi+h*2)/4,t}}}if(b){L.push(b);flat(b.x,b.z,13.5,22,b.y)}}}
const near2=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
let TG,hfA,hfC,WL;
export function buildTerrain(scene,world){
  const W=N+1;for(let j=0;j<W;j++)for(let i=0;i<W;i++){const x=i*STEP-HALF,z=j*STEP-HALF;let h=raw(x,z);const c=Math.hypot(x-CAMP.x,z-CAMP.z);h=lerp(CAMP.y,h,smooth(12,30,c));H[j*W+i]=h}
  // camino que da la vuelta a la isla y baja al campamento
  const P=[],NP=20;for(let i=0;i<NP;i++){const a=Math.PI/2+i/NP*Math.PI*2,r=i?(i===1||i===NP-1?CAMP.z-34:232+20*Math.sin(i*2.3)):CAMP.z-26;P.push(new THREE.Vector3(Math.cos(a)*r,0,Math.sin(a)*r))}
  const paint=(curve,n,closed,w=3)=>{const p=curve.getSpacedPoints(n),h=p.map(q=>Math.max(1.5,at(q.x,q.z))),hs=h.map((_,i)=>{let s=0,k=0;for(let d=-34;d<=34;d++){let q=i+d;if(closed)q=(q+h.length)%h.length;else q=clamp(q,0,h.length-1);s+=h[q];k++}return s/k});
    const best=new Map();p.forEach((q,i)=>{const ci=Math.round((q.x+HALF)/STEP),cj=Math.round((q.z+HALF)/STEP);for(let b=-6;b<=6;b++)for(let a=-6;a<=6;a++){const I=ci+a,J=cj+b;if(I<0||J<0||I>N||J>N)continue;const d=Math.hypot(I*STEP-HALF-q.x,J*STEP-HALF-q.z),k=J*W+I,o=best.get(k);if(!o||d<o[0])best.set(k,[d,hs[i]])}});
    for(const[k,[d,y]]of best){H[k]=lerp(y,H[k],smooth(w,w+7,d));roadD[k]=Math.min(roadD[k],d)}};
  paint(new THREE.CatmullRomCurve3(P,true),1700,true);
  // subida en espiral: camino ancho hasta la mina y sendero hasta la cima
  const M=MONT,a0=-2.27,pol=(a,r)=>new THREE.Vector3(M.x+Math.cos(a)*r,0,M.z+Math.sin(a)*r),U=[P.reduce((b,q)=>near2(q,pol(a0,108))<near2(b,pol(a0,108))?q:b)],V=[];
  for(let i=1;i<=12;i++)U.push(pol(a0+i/12*4.15,lerp(112,74,i/12)));for(let i=0;i<=22;i++)V.push(pol(a0+4.15+i/22*7.6,lerp(74,13,i/22)));
  const flat=(x,z,r0,r1,y)=>{for(let j=0;j<W;j++)for(let i=0;i<W;i++){const c=Math.hypot(i*STEP-HALF-x,j*STEP-HALF-z);if(c<r1)H[j*W+i]=lerp(y,H[j*W+i],smooth(r0,r1,c))}};
  let top=0;for(let i=0;i<24;i++)top+=at(M.x+Math.cos(i*.262)*19,M.z+Math.sin(i*.262)*19)/24;flat(M.x,M.z,15,24,top);paint(new THREE.CatmullRomCurve3(U),560,false,2.6);paint(new THREE.CatmullRomCurve3(V),620,false,1.1);flat(M.x,M.z,13,17,top);
  const m0=pol(a0+4.15,74);m0.y=at(m0.x,m0.z);flat(m0.x,m0.z,8.5,12.5,m0.y);const mi=pol(a0+4.15,68);spots.mina=new THREE.Vector3(mi.x,m0.y,mi.z);spots.minaA=Math.atan2(m0.x-mi.x,m0.z-mi.z);spots.minaP=m0;spots.cima=new THREE.Vector3(M.x,top,M.z);spots.senda=V;
  // solar para la casa del jugador y playa de Silas
  spots.solar=new THREE.Vector3(CAMP.x-35,0,CAMP.z-7);spots.solar.y=Math.max(1.8,at(spots.solar.x,spots.solar.z));flat(spots.solar.x,spots.solar.z,10,17,spots.solar.y);
  {const a=Math.PI/2-.46,px=q=>Math.cos(a)*q,pz=q=>Math.sin(a)*q;let r=390;while(at(px(r),pz(r))<1.5)r-=.5;r-=16;spots.silas=new THREE.Vector3(px(r),0,pz(r));spots.silas.y=Math.max(1.9,at(px(r),pz(r)));flat(px(r),pz(r),9,16,spots.silas.y)}
  casas(flat);
  paint(new THREE.CatmullRomCurve3([P[0],new THREE.Vector3(9,0,CAMP.z-14),new THREE.Vector3(18,0,CAMP.z-4),new THREE.Vector3(30,0,CAMP.z-3)]),50,false,2);
  const geo=new THREE.PlaneGeometry(SIZE,SIZE,N,N).rotateX(-Math.PI/2),pos=geo.attributes.position;for(let i=0;i<pos.count;i++)pos.setY(i,H[i]);
  // PlaneGeometry divide cada celda por la diagonal b-c, igual que at()
  geo.computeVertexNormals();const nor=geo.attributes.normal;
  for(let k=0;k<pos.count;k++){const x=pos.getX(k),z=pos.getZ(k),h=H[k],n=nor.getY(k),j=fbm(x*.06,z*.06,3);
    S[k*4]=clamp(1.15-(h-1.9-j*1.6)*.9);S[k*4+1]=clamp(1.25-roadD[k]/3.4)*(h>.8?1:0);S[k*4+2]=clamp((.86-n)*7);S[k*4+3]=clamp((h-70-j*16)/7)*clamp((n-.45)*5);if(enZona('volcan',x,z)>.04)S[k*4+3]=0}
  geo.setAttribute('splat',new THREE.BufferAttribute(S,4));
  const m=new THREE.MeshStandardMaterial({roughness:1,metalness:0});m.onBeforeCompile=s=>{for(const[k,n]of[['tG','t_grass'],['tS','t_sand'],['tD','t_dirt'],['tR','t_cliff'],['tN','t_snow']]){s.uniforms[k]={value:tex[n]};s.uniforms[k+'n']={value:nrm[n]}}s.uniforms.uTime=SKYU.uTime;
    s.vertexShader='attribute vec4 splat;varying vec4 vS;varying vec3 vW,vNw;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvS=splat;vW=position;vNw=normal;');
    s.fragmentShader='varying vec4 vS;varying vec3 vW,vNw;uniform sampler2D tG,tS,tD,tR,tN,tGn,tSn,tDn,tRn,tNn;uniform float uTime;vec3 gN;float gR;float zo(vec3 z){return 1.-smoothstep(.80,1.,length(vW.xz-z.xy)/z.z);}float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}\n'+s.fragmentShader.replace('#include <map_fragment>',`
      vec2 uv=vW.xz/5.;vec2 q=vNw.y>.72?floor(uv*128.):floor((abs(vNw.x)>abs(vNw.z)?vW.zy:vW.xy)/5.*128.);float dist=length(vW-cameraPosition);float n=(hh(q*.37+.5)-.5)*.75*(1.-smoothstep(25.,110.,dist));
      vec3 c=texture2D(tG,uv).rgb;float mac=texture2D(tG,uv*.043).g;c*=.72+mac*1.1;
      vec2 ruv=abs(vNw.x)>abs(vNw.z)?vW.zy/6.:vW.xy/6.;vec3 rk=mix(texture2D(tR,ruv).rgb,texture2D(tR,ruv.yx*.37+.3).rgb,.5)*(.7+.65*texture2D(tR,ruv*.071+.2).g);
      gR=.96;vec2 nt=vec2(0.);float ns=1.;int k=0;
      if(vS.x+n>.5){c=texture2D(tS,uv).rgb*(.86+mac*.45);k=1;}
      if(vS.y+n>.5){c=texture2D(tD,uv).rgb;k=2;}
      if(vS.z+n*.8>.5){c=rk;k=3;}
      if(vS.w+n>.5){c=texture2D(tN,uv).rgb;k=4;}
      float zd=zo(vec3(246.,18.,74.))+n*.5,zv=zo(vec3(146.,-42.,60.))+n*.5,zp=zo(vec3(-152.,96.,50.))+n*.4,zs=zo(vec3(-222.,-196.,66.));
      if(zd>.5&&k==0){c=texture2D(tS,uv).rgb*vec3(1.06,.86,.62)*(.86+mac*.45);k=1;}else if(zd>.5&&k==3)c*=vec3(1.5,1.0,.68);
      if(zv>.5&&k!=2){c=rk*vec3(.44,.38,.40);k=3;float lj=smoothstep(26.,17.,length(vW.xz-vec2(146.,-42.)));c+=lj*vec3(.35,.06,.0)*step(.62,texture2D(tR,uv*.5).r+n*.3);}
      if(zp>.5&&k<2){c=mix(texture2D(tD,uv).rgb*vec3(.52,.58,.40),texture2D(tG,uv).rgb*vec3(.62,.66,.40),step(.52,mac+n*.4)*step(.4,vW.y));k=1;}if(k==0)c*=mix(vec3(1.),vec3(.78,1.02,.72),zs);
      vec2 dx=dFdx(uv),dy=dFdy(uv);if(k==0)nt=textureGrad(tGn,uv,dx,dy).xy;else if(k==1){nt=textureGrad(tSn,uv,dx,dy).xy;ns=.8;gR=.88;}else if(k==2)nt=textureGrad(tDn,uv,dx,dy).xy;else if(k==4){nt=textureGrad(tNn,uv,dx,dy).xy;ns=.7;gR=.55;}else{nt=textureGrad(tRn,ruv,dFdx(ruv),dFdy(ruv)).xy;ns=1.5;gR=.86;}
      nt=(nt*2.-1.)*ns;gN=vec3(nt.x,0.,nt.y);if(k==3)gN=abs(vNw.x)>abs(vNw.z)?vec3(0.,nt.y,nt.x):vec3(nt.x,nt.y,0.);
      float wet=1.-smoothstep(.15,.75,vW.y+n*.3);c*=mix(1.,.5,wet);gR=mix(gR,.16,wet);gN*=1.-wet*.7;
      if(vW.y<.05&&dist<55.){vec2 p=mod(floor(vW.xz*18.)/18.*1.5,6.2832)-250.,i=p;float cs=1.;for(int k=0;k<3;k++){float t=uTime*.75*(1.-3.5/float(k+1));i=p+vec2(cos(t-i.x)+sin(t+i.y),sin(t-i.y)+cos(t+i.x));cs+=1./length(vec2(p.x/(sin(i.x+t)/.005),p.y/(cos(i.y+t)/.005)));}cs=pow(abs(1.17-pow(cs/3.,1.4)),8.);c*=1.+min(cs,1.6)*1.1*smoothstep(.05,-.5,vW.y)*smoothstep(-7.,-1.,vW.y)*(1.-smoothstep(25.,55.,dist));}
      diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(normalize(vNw)+gN,0.)).xyz);')};
  const ix=geo.index.array,TL=50;for(let b=0;b<N;b+=TL)for(let a=0;a<N;a+=TL){const I=new Uint32Array(TL*TL*6);let o=0,lo=1e9,hi=-1e9;for(let j=b;j<b+TL;j++){const q=(j*N+a)*6;I.set(ix.subarray(q,q+TL*6),o);o+=TL*6}for(let j=b;j<=b+TL;j++)for(let i=a;i<=a+TL;i++){const h=H[j*W+i];lo=Math.min(lo,h);hi=Math.max(hi,h)}
    if(hi<-9)continue;const g=new THREE.BufferGeometry();for(const k in geo.attributes)g.setAttribute(k,geo.attributes[k]);g.setIndex(new THREE.BufferAttribute(I,1));const r=TL*STEP/2;g.boundingSphere=new THREE.Sphere(new THREE.Vector3(a*STEP-HALF+r,(lo+hi)/2,b*STEP-HALF+r),Math.hypot(r,r,(hi-lo)/2)+1);const t=new THREE.Mesh(g,m);t.receiveShadow=true;scene.add(t)}
  TG=geo;WL=world;const hf=hfA=new Float32Array(W*W);for(let j=0;j<W;j++)for(let i=0;i<W;i++)hf[i*W+j]=H[j*W+i];
  hfC=world.createCollider(RAPIER.ColliderDesc.heightfield(N,N,hf,{x:SIZE,y:1,z:SIZE}).setFriction(1));
  let sx=-15;zs=CAMP.z;while(at(sx,zs)>.75)zs+=.25;spots.dock=new THREE.Vector3(sx,1.0,zs+1);
  let wz=CAMP.z;while(at(44,wz)>-.5)wz+=.5;spots.wreck=new THREE.Vector3(44,-.9,wz+2);
}
// ---------- pozos: el terreno se hunde de verdad, en la malla, en la fisica y en at() ----------
export const pozoXZ=(x,z)=>[Math.round((x+HALF)/STEP)*STEP-HALF,Math.round((z+HALF)/STEP)*STEP-HALF];
export function hundir(list,dy){const W=N+1,p=TG.attributes.position,n=TG.attributes.normal,s=TG.attributes.splat;for(const[x,z]of list){const i=Math.round((x+HALF)/STEP),j=Math.round((z+HALF)/STEP),k=j*W+i;H[k]+=dy;p.setY(k,H[k]);hfA[i*W+j]=H[k];
    for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const q=k+b*W+a;const gx=(H[q-1]-H[q+1])/(2*STEP),gz=(H[q-W]-H[q+W])/(2*STEP),l=1/Math.hypot(gx,1,gz);n.setXYZ(q,gx*l,l,gz*l);n.addUpdateRange(q*3,3)}
    if(dy<0){s.setXYZW(k,0,3.2,0,0)}else s.setXYZW(k,0,1.1,0,0);s.addUpdateRange(k*4,4);p.addUpdateRange(k*3,3)}
  p.needsUpdate=n.needsUpdate=s.needsUpdate=true;WL.removeCollider(hfC,false);hfC=WL.createCollider(RAPIER.ColliderDesc.heightfield(N,N,hfA,{x:SIZE,y:1,z:SIZE}).setFriction(1))}
// ---------- 4. olas de Gerstner: la misma formula mueve el agua en la GPU y lo que flota en la CPU ----------
const WAV=[[.80,.60,36,.19],[-.32,.95,22,.12],[.96,-.27,13,.075],[.5,-.86,7.6,.045],[-.75,.66,4.6,.027],[.2,.98,2.8,.016]].map(w=>[w[0],w[1],6.2832/w[2],w[3],Math.sqrt(9.8*6.2832/w[2])*.8]);
const shoal=d=>lerp(.12,1,smooth(.2,9,d));
export const MAR={u:{value:1}};
export function waveH(x,z,t){const a=shoal(-at(x,z))*MAR.u.value;let y=0;for(const[dx,dz,k,A,w]of WAV)y+=A*Math.sin((dx*x+dz*z)*k-w*t);return y*a}
export function buildSea(scene){
  const d=new Uint8Array((N+1)*(N+1));for(let i=0;i<d.length;i++)d[i]=clamp((H[i]+12)/16)*255;
  const t=new THREE.DataTexture(d,N+1,N+1,THREE.RedFormat);t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;
  const u={...SKYU,uA:MAR.u,uH:{value:t},uFog:{value:0},uMir:{value:null},uMM:{value:new THREE.Matrix4()},uMO:{value:0},uC:{value:new THREE.Vector2()}};
  const arr=`const vec4 WV[6]=vec4[6](${WAV.map(w=>`vec4(${w.slice(0,4).map(v=>v.toFixed(5)).join()})`).join()});const float WW[6]=float[6](${WAV.map(w=>w[4].toFixed(5)).join()});`;
  const dp=`float depth(vec2 p){return abs(p.x)<${HALF-1}.&&abs(p.y)<${HALF-1}.?-(texture2D(uH,p/${SIZE}.+.5).r*16.-12.):12.;}`;
  const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,vertexShader:`varying vec3 w;varying vec2 g;varying float hy;uniform float uTime;uniform float uA;uniform sampler2D uH;uniform vec2 uC;${arr}${dp}
   void main(){vec2 p=position.xz+uC;g=p;float r=length(position.xz),at=uA*mix(.12,1.,smoothstep(.2,9.,depth(p)));vec3 o=vec3(p.x,0.,p.y);for(int i=0;i<6;i++){vec4 v=WV[i];float L=6.2832/v.z,f=at*v.w*(1.-smoothstep(L*9.,L*28.,r)),a=dot(v.xy,p)*v.z-WW[i]*uTime;o.y+=f*sin(a);o.xz+=v.xy*cos(a)*f*1.1;}hy=o.y;w=o;gl_Position=projectionMatrix*viewMatrix*vec4(o,1.);}`,
  fragmentShader:SKYG+`varying vec3 w;varying vec2 g;varying float hy;uniform float uFog,uMO,uA;uniform sampler2D uH,uMir;uniform mat4 uMM;${arr}${dp}
  float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+1.),f.x),f.y);}
  float rp(vec2 p){return vn(p*1.3+uTime*vec2(.5,.3))+.55*vn(p*2.9-uTime*vec2(.6,.7))+.3*vn(p*6.1+uTime*vec2(-.9,.8));}
  void main(){vec3 V=cameraPosition-w;float dist=length(V);V/=dist;float d0=depth(g),dep=d0+hy,at=uA*mix(.12,1.,smoothstep(.2,9.,d0));
    vec2 s=vec2(0.);float cr=0.;for(int i=0;i<6;i++){vec4 v=WV[i];float L=6.2832/v.z,f=at*v.w*(1.-smoothstep(L*14.,L*70.,dist)*.85),a=dot(v.xy,g)*v.z-WW[i]*uTime;s+=v.xy*v.z*f*cos(a);cr+=f*v.z*sin(a);}
    float e=.09,rf=1.-smoothstep(12.,170.,dist);if(rf>.01){float a=rp(g);s+=vec2(rp(g+vec2(e,0.))-a,rp(g+vec2(0.,e))-a)/e*.055*rf*mix(.5,1.,at);}
    s+=(vec2(vn(g*.33+uTime*.3),vn(g*.33+40.-uTime*.27))-.5)*.16*smoothstep(30.,200.,dist);
    vec3 n=normalize(vec3(-s.x,1.,-s.y));if(dot(n,V)<.02)n=normalize(n+V*.25);
    float fr=.02+.98*pow(1.-max(dot(n,V),0.),5.);fr*=mix(1.,.72,smoothstep(60.,400.,dist));vec3 r=reflect(-V,n);r.y=abs(r.y);
    vec3 sky=skyFull(normalize(r+vec3(0.,.02,0.)));
    if(uMO>.5){vec4 q=uMM*vec4(w.x,0.,w.z,1.);vec2 uv=q.xy/q.w+s*vec2(.35,.55)*min(1.,9./dist+.12);vec4 mr=texture2D(uMir,clamp(uv,.002,.998));sky=mix(sky,mr.rgb,mr.a);}
    vec3 li=uKey*max(uSunD.y,.12)+uAmb*1.1;
    vec3 sh=exp(-max(dep,0.)*vec3(.62,.16,.12)*(1.+.6/max(V.y,.25)));vec3 body=mix(vec3(.006,.062,.085),vec3(.10,.40,.37),sh.g)*li;
    body+=vec3(.02,.20,.17)*uKey*at*smoothstep(.02,.42,hy)*pow(max(dot(-V.xz,uSunD.xz),0.),2.)*.55;
    vec3 col=mix(body,sky,fr);
    vec3 hv=normalize(V+uSunD);float nh=max(dot(n,hv),0.),rg=mix(420.,70.,smoothstep(20.,300.,dist));col+=uKey*pow(nh,rg)*rg*.022*(.05+.95*pow(1.-max(dot(hv,V),0.),5.))*3.;
    vec2 pf=floor(g*14.)/14.;float line=sin(d0*4.2-uTime*1.1+vn(pf*.25)*5.);float foam=smoothstep(.30,.0,dep+.16*vn(pf*1.1+uTime*.3))*step(.28,vn(pf*3.1+uTime*.25))+smoothstep(.72,.95,line)*(1.-smoothstep(.5,1.7,d0))*step(.5,vn(pf*2.3-uTime*.2))*.8;
    foam+=smoothstep(.13,.24,cr)*smoothstep(.45,.75,vn(pf*1.7+uTime*.4))*at*.55*(1.-smoothstep(40.,140.,dist));foam=clamp(foam,0.,.85);
    col=mix(col,vec3(.8)*li*.75,foam);
    float al=max(max(1.-sh.g*.86,fr),foam);if(dep<-.05)al=0.;al*=smoothstep(-.05,.06,dep);if(al<.004)discard;
    float f=1.-exp(-uFog*uFog*dist*dist);col=mix(col,skyBase(normalize(vec3(-V.x,.02,-V.z))),f);gl_FragColor=vec4(col,al);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`});
  // malla polar: mucho detalle cerca, poco en el horizonte
  const A=220,B=150,P=new Float32Array((A+1)*(B+1)*3),I=[];for(let j=0,k=0;j<=B;j++){const r=j?.5*Math.pow(1.0585,j)+j*.18:0;for(let i=0;i<=A;i++,k+=3){const a=i/A*Math.PI*2;P[k]=Math.cos(a)*r;P[k+2]=Math.sin(a)*r;if(i<A&&j<B){const q=j*(A+1)+i;I.push(q,q+1,q+A+1,q+1,q+A+2,q+A+1)}}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setIndex(I);m.side=THREE.DoubleSide;const s=new THREE.Mesh(g,m);s.renderOrder=2;s.frustumCulled=false;scene.add(s);
  const bed=new THREE.Mesh(new THREE.PlaneGeometry(4000,4000).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x02080a}));bed.position.y=-15.2;scene.add(bed);return{u,mesh:s,bed}}
// ---------- 3. cielo fisico y ciclo del dia ----------
const SUNI=5.6;
export function buildSky(scene,sea,R){
  const fx=new Sky(R);scene.add(fx.dome);
  const sun=new THREE.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);const c=sun.shadow.camera;c.left=c.bottom=-46;c.right=c.top=46;c.near=1;c.far=260;sun.shadow.bias=-.0006;sun.shadow.normalBias=.05;scene.add(sun,sun.target);
  const hemi=new THREE.HemisphereLight(0xffffff,0x8a7350,1);scene.add(hemi);scene.fog=new THREE.FogExp2(0xffffff,0);
  const S=SKYU.uTrue.value,M=SKYU.uMoonD.value,L=SKYU.uSunD.value,snap=new THREE.Vector3(),z=new THREE.Color(),hz=new THREE.Color(),tmp=new THREE.Vector3();let lh=-99;
  return{sun,fx,dome:fx.dome,night:0,ex:1,set(h,center,cam,draw){
    const an=(h-6)/12.9*Math.PI;S.set(Math.cos(an)*.85,Math.sin(an),.5).normalize();const ma=((h+24-19.4)%24)/11*Math.PI;M.set(-Math.cos(ma)*.8,Math.max(.16,Math.sin(ma)),.62).normalize();
    this.night=1-smooth(5,6.4,h)+smooth(18.9,20.3,h);SKYU.uNight.value=smooth(.25,1,this.night);
    const T=trans(400,S.y),day=smooth(-.035,.03,S.y),moon=smooth(.55,1,this.night)*.42;if(h>5.2&&h<19.35)L.copy(S);else L.copy(M);
    const K=SKYU.uKey.value;if(h>5.2&&h<19.35)K.setRGB(T[0],T[1],T[2]).multiplyScalar(SUNI*day);else K.setRGB(.56,.70,1).multiplyScalar(moon*2.1);
    sun.color.copy(K);sun.intensity=1;K.multiplyScalar(.46);const l=tmp.copy(L);if(l.y<.13){l.y=.13;l.normalize()}
    skyJS(new THREE.Vector3(0,1,0),S,z);skyJS(new THREE.Vector3(-S.x,.12,-S.z).normalize(),S,hz);const nq=SKYU.uNight.value;z.r+=.030*nq;z.g+=.046*nq;z.b+=.092*nq;hz.r+=.048*nq;hz.g+=.068*nq;hz.b+=.125*nq;SKYU.uAmb.value.copy(z).lerp(hz,.55).multiplyScalar(1.1);
    this.ex=lerp(lerp(.79,1.3,1-smooth(.05,.42,S.y)),2.5,this.night);
    snap.set(Math.round(center.x/2)*2,Math.round(center.y/2)*2,Math.round(center.z/2)*2);sun.target.position.copy(snap);sun.position.copy(snap).addScaledVector(l,120);
    hemi.color.copy(z).lerp(hz,.4);hemi.intensity=.55;scene.fog.color.copy(hz);fx.dome.position.copy(cam);sea.u.uC.value.set(cam.x,cam.z);
    if(draw){fx.update(h,scene,lh<0||(Math.abs(h-lh)>.4&&Math.abs(h-lh)<23.6));lh=h}}}}
// ---------- vegetacion ----------
export const trees=[],rocks=[];let lods=[];
// lejos: el arbol pasa a ser un dibujo de dos caras
export function lod(c){for(const l of lods){const d=Math.hypot(c.x-l.x,c.z-l.z)<150;if(d!==l.d){l.d=d;l.a.forEach(m=>m.visible=d);l.b.visible=!d}}}
const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),E=new THREE.Euler();
export const mtx=(x,y,z,ry,s,rx=0,rz=0)=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),Q.setFromEuler(E.set(rx,ry,rz)),new THREE.Vector3(s,s,s));
export function buildNature(scene,world,cut,foto){
  const R=rng(11),L={palm_a:[],palm_b:[],palm_c:[],cactus:[],pine_a:[],pine_b:[],tree_a:[],tree_b:[]},taken=[];
  const free=(x,z,d)=>{for(const t of taken)if((t[0]-x)**2+(t[1]-z)**2<(d+t[2])**2)return false;return true};
  const D=spots.dock,Wk=spots.wreck;taken.push([CAMP.x,CAMP.z,13],[D.x,D.z,8],[Wk.x,Wk.z,17],[30,CAMP.z-3,8],[spots.solar.x,spots.solar.z,12],[spots.mina.x,spots.mina.z,13],[spots.minaP.x,spots.minaP.z,12],[spots.cima.x,spots.cima.z,19],[spots.silas.x,spots.silas.z,15],...spots.casas.map(q=>[q.x,q.z,14]),[ZONAS.ruinas[1],ZONAS.ruinas[2],15],[ZONAS.islote[1],ZONAS.islote[2],5]);
  const put=(k,x,z,s,r)=>{const y=at(x,z)-.1,ry=R()*6.28,m=mtx(x,y,z,ry,s);const id=trees.length;trees.push({id,k,i:L[k].length,x,y,z,s,ry,r,m,hp:3,alive:true});L[k].push(m);taken.push([x,z,1.1])};
  for(const[x,z,k]of[[-9,-13,'palm_a'],[-14,-9,'palm_c'],[10,-19,'palm_b'],[15,-12,'palm_a'],[-19,-3,'palm_b'],[23,8,'palm_c'],[-24,5,'palm_a'],[-4,-18,'palm_c'],[21,-14,'palm_b']]){const X=CAMP.x+x,Z=CAMP.z+z;if(roadAt(X,Z)>3)put(k,X,Z,.9+R()*.25,.24)}
  for(let n=0;n<20000&&trees.length<1500;n++){const x=(R()-.5)*750,z=(R()-.5)*750,h=at(x,z);if(h<1.3||slope(x,z)>.62||roadAt(x,z)<6||!free(x,z,1.6))continue;const f=fbm(x*.02+3,z*.02,3);
    const zn=zona(x,z);if(zn==='volcan')continue;if(zn==='desierto'){if(h>2&&R()<.3)put('cactus',x,z,.8+R()*.7,.3);continue}if(zn==='selva'&&h>2){put(R()<.45?['palm_a','palm_b','palm_c'][R()*3|0]:'tree_a',x,z,.95+R()*.6,.3);continue}if(zn==='pradera'&&R()<.82||zn==='acantilado'&&R()<.6)continue;
    if(h<3.4){if(R()<.3)put(['palm_a','palm_b','palm_c'][R()*3|0],x,z,.85+R()*.35,.24)}else if(h>82)continue;else if(f<.4&&R()<.8)continue;
    else if(h>17||x<-120||z<-170){put(R()<.5?'pine_a':'pine_b',x,z,.75+R()*.55,.26)}else put(R()<.55?'tree_a':'tree_b',x,z,.75+R()*.5,.34)}
  const cell=m=>Math.floor((m.elements[12]+440)/110)+','+Math.floor((m.elements[14]+440)/110);
  const plots=(k,list)=>{const C={},ref=[];list.forEach(m=>{const c=C[cell(m)]??=[];ref.push([c,c.length]);c.push(m)});const M=new Map();for(const c of Object.values(C)){const q=instanced(k,c);q.forEach(m=>scene.add(m));M.set(c,q)}return ref.map(([c,i])=>[M.get(c),i])};
  const im={},small=[];for(const k in L){im[k]=plots(k,L[k]);const F=foto(k),C={};im[k].forEach((r,i)=>(C[cell(L[k][i])]??={r:r[0],l:[]}).l.push(L[k][i]));for(const c in C){const{r,l}=C[c],b=new THREE.InstancedMesh(F.g,F.m,l.length);l.forEach((m,i)=>b.setMatrixAt(i,m));b.computeBoundingSphere();b.visible=false;b.layers.mask=r[0].layers.mask;scene.add(b);const[u,v]=c.split(',').map(Number);lods.push({x:u*110-385,z:v*110-385,a:r,b,d:true});r.lej=b}}
  const zero=new THREE.Matrix4().makeScale(0,0,0);
  for(const t of trees){t.col=world.createCollider(RAPIER.ColliderDesc.cylinder(2,t.r*t.s).setTranslation(t.x,t.y+2,t.z))}
  const hide=t=>{t.alive=false;const[ms,i]=im[t.k][t.i];[...ms,ms.lej].forEach(m=>{m.setMatrixAt(i,zero);m.instanceMatrix.needsUpdate=true});if(t.col){world.removeCollider(t.col,false);t.col=null}};
  cut.forEach(i=>trees[i]&&hide(trees[i]));
  const rk={rock_a:[],rock_b:[],rock_c:[]};let n=0;
  for(let q=0;q<9000&&n<380;q++){const x=(R()-.5)*760,z=(R()-.5)*760,h=at(x,z);if(h<-2.5||roadAt(x,z)<7)continue;const s=.35+R()**2.5*2.6;if(!free(x,z,s*1.2+.5))continue;const k=['rock_a','rock_b','rock_c'][R()*3|0];const ry=R()*6.28;rk[k].push(mtx(x,h-.25*s,z,ry,s));taken.push([x,z,s*1.2]);n++;
    rocks.push({id:rocks.length,k,i:rk[k].length-1,x,z,y:h,s,hp:Math.ceil(2+s*2),n:Math.ceil(2+s*2.4),col:world.createCollider(RAPIER.ColliderDesc.ball(s*.92).setTranslation(x,h+.05*s,z))})}
  const rm={};for(const k in rk)rm[k]=plots(k,rk[k]);
  // vetas de hierro: solo en la montana
  const fe=[];for(let q=0;q<4000&&fe.length<26;q++){const a=R()*6.28,d=18+R()*105,x=MONT.x+Math.cos(a)*d,z=MONT.z+Math.sin(a)*d,h=at(x,z);if(h<20||roadAt(x,z)<4||roadAt(x,z)>22||!free(x,z,3))continue;const s=.7+R()*.5;fe.push(mtx(x,h-.2*s,z,R()*6.28,s));taken.push([x,z,s*1.3]);rocks.push({id:rocks.length,k:'fe',i:fe.length-1,x,z,y:h,s,hp:4,n:3,fe:true,col:world.createCollider(RAPIER.ColliderDesc.ball(s*.92).setTranslation(x,h+.05*s,z))})}
  rm.fe=plots('veta',fe);const hideR=o=>{o.off=true;const[ms,i]=rm[o.k][o.i];ms.forEach(m=>{m.setMatrixAt(i,zero);m.instanceMatrix.needsUpdate=true});if(o.col){world.removeCollider(o.col,false);o.col=null}};
  const bs=[];for(let q=0;q<9000&&bs.length<1000;q++){const x=(R()-.5)*730,z=(R()-.5)*730,h=at(x,z);if(h<2.5||h>70||zona(x,z)==='desierto'||zona(x,z)==='volcan'||slope(x,z)>.6||roadAt(x,z)<4||!free(x,z,.6))continue;bs.push(mtx(x,h-.1,z,R()*6.28,.7+R()*.9))}
  for(const[q]of plots('bush',bs))q.forEach(m=>small.includes(m)||small.push(m));
  return{hide,hideR,free,small}}
export const sinPasto={f:null};const seco=(x,z)=>enZona('desierto',x,z)>.1||enZona('volcan',x,z)>.1;const libre=(x,z)=>sinPasto.f?.(x,z);
export function buildGrass(scene,count=11000){
  const L=64,g=new THREE.PlaneGeometry(1.1,.62,1,1).translate(0,.29,0),g2=g.clone().rotateY(1.57);const pos=[],uv=[],idx=[];[g,g2].forEach((q,k)=>{pos.push(...q.attributes.position.array);uv.push(...q.attributes.uv.array);idx.push(...[...q.index.array].map(i=>i+k*4))});
  const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));G.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));G.setAttribute('normal',new THREE.Float32BufferAttribute(new Array(8).fill([0,1,0]).flat(),3));G.setIndex(idx);
  const m=new THREE.MeshStandardMaterial({roughness:.9,metalness:0,map:tex.grassblade,alphaTest:.5,side:THREE.DoubleSide});m.onBeforeCompile=s=>{thin(s);s.uniforms.uT=windU;s.vertexShader='uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vec3 ip=instanceMatrix[3].xyz;float fd=1.-smoothstep(22.,31.,distance(ip.xz,cameraPosition.xz));transformed*=fd;transformed.xz+=(sin(uT*2.+ip.x*.5+ip.z*.35)*.09+sin(uT*4.3+ip.x)*.03)*uv.y;`)
    .replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);');s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=mix(vec3(.6,.66,.58),vec3(1.16,1.12,.92),smoothstep(0.,.85,vMapUv.y));').replace('#include <normal_fragment_begin>','float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')};
  const im=new THREE.InstancedMesh(G,m,count);im.frustumCulled=false;im.receiveShadow=true;scene.add(im);const R=rng(5),b=new Float32Array(count*4),cell=new Int32Array(count*2).fill(1e6);for(let i=0;i<count;i++){b[i*4]=R()*L;b[i*4+1]=R()*L;b[i*4+2]=R()*3.14;b[i*4+3]=.6+R()*.9}
  const C=new THREE.Color();let lx=1e9,lz=1e9;
  return{mesh:im,redo(){lx=1e9;cell.fill(1e6)},update(px,pz){if(Math.hypot(px-lx,pz-lz)<2)return;lx=px;lz=pz;let ch=false;for(let i=0;i<count;i++){const cx=Math.round((px-b[i*4])/L),cz=Math.round((pz-b[i*4+1])/L);if(cx===cell[i*2]&&cz===cell[i*2+1])continue;cell[i*2]=cx;cell[i*2+1]=cz;ch=true;const x=b[i*4]+cx*L,z=b[i*4+1]+cz*L,h=at(x,z),j=fbm(x*.06,z*.06,3),d=noise(x*.12,z*.12);const ok=h>2.35+j*1.6&&h<76&&!libre(x,z)&&slope(x,z)<.5&&roadAt(x,z)>3.1&&d>.22&&!seco(x,z);im.setMatrixAt(i,mtx(x,h-.03,z,b[i*4+2],ok?b[i*4+3]*(.6+d*.7):0));C.setHSL(.22+j*.05,.5,.55+d*.2);im.setColorAt(i,C)}
    if(ch){im.instanceMatrix.needsUpdate=true;im.instanceColor.needsUpdate=true}}}}
export function mapCanvas(){const c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d'),I=g.createImageData(N,N);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=j*(N+1)+i,h=H[k],q=(j*N+i)*4,s=clamp(1+(H[k]-H[k+1])*.16,.65,1.3);let r=h<-3?[42,120,138]:h<0?[74,164,168]:S[k*4+1]>.5?[196,156,104]:S[k*4+3]>.5?[238,242,246]:S[k*4+2]>.5?[128,120,112]:S[k*4]>.5?[226,202,150]:h>16?[72,112,58]:[110,146,62];const zx=i*STEP-HALF,zz=j*STEP-HALF;if(h>0&&S[k*4+1]<=.5){if(enZona('volcan',zx,zz)>.1)r=enZona('volcan',zx,zz)>.76?[226,92,34]:[72,62,64];else if(enZona('desierto',zx,zz)>.1)r=[222,176,108];else if(enZona('pantano',zx,zz)>.1)r=[92,104,64];else if(enZona('selva',zx,zz)>.1)r=[54,112,56]}const d=(h>0?s:1)*((i+j)%2?1:.96);I.data[q]=r[0]*d;I.data[q+1]=r[1]*d;I.data[q+2]=r[2]*d;I.data[q+3]=255}g.putImageData(I,0,0);return c}
