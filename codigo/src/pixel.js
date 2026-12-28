// Pixel art de verdad: la persona se dibuja en una grilla chica, con pocos tonos por color,
// contorno de un pixel y la cara puesta pixel por pixel. Debajo sigue estando el cuerpo 3D.
import * as THREE from 'three';
import {clamp,lerp,rng} from './util.js';
import {hex,mul,mix,LV} from './cel.js';
import {UNTONE} from './gente.js';
import {EL,ER} from './cara.js';
import {HAIR,SKIN,EYES} from './listas.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),SS=3,NEAR=.1,FAR=4.1;
const qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene();quad.frustumCulled=false;qs.add(quad);
const VS=`out vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const pass=(R,m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(qs,qc)};
const M=(fragmentShader,uniforms,o={})=>new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:VS,fragmentShader,uniforms,depthTest:false,depthWrite:false,blending:THREE.NoBlending,toneMapped:false,...o});
// 1) color, pieza, luz y profundidad. clase: 1 piel 2 cara 3 pelo 4 tela 5 dibujo sobre tela
const gm=(k,src,geo)=>{const m=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:k===1||k===2?THREE.FrontSide:THREE.DoubleSide,vertexColors:true,toneMapped:false,blending:THREE.NoBlending,defines:{K:k,...(src.map&&k>3&&{MAP:''}),...(!geo.attributes.color&&{NOC:''}),...(src.pal?{PAL:''}:!src.kind&&{POS:''})},uniforms:{map:{value:src.map||null},...(src.pal&&{uP:{value:src.pal}}),uK:{value:V()},uC:{value:V(...(src.color3||[255,255,255])).divideScalar(255)}},
vertexShader:`#include <common>
#include <skinning_pars_vertex>
in float gid;out vec3 vN,vC;out vec2 vT;flat out float vG;out float vS;void main(){
#ifdef NOC
vC=vec3(1.);
#else
vC=color.rgb;
#endif
vT=uv;vG=floor(gid);vS=fract(gid)/.6;vec3 transformed=position;
#include <beginnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vN=mat3(modelMatrix)*objectNormal;gl_Position=projectionMatrix*modelViewMatrix*vec4(transformed,1.);
#if K==5
gl_Position.z-=.0012;
#endif
}`,fragmentShader:`in vec3 vN,vC;in vec2 vT;flat in float vG;in float vS;uniform sampler2D map;uniform vec3 uK,uC;
#ifdef PAL
uniform vec3 uP[10];
#endif
layout(location=0) out vec4 A;layout(location=1) out vec4 B;
void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec3 c=vC;
#if K==2
c=uC;
#endif
#ifdef MAP
vec4 t=texture(map,vT);
#if K==5
if(t.a<.5)discard;t.rgb/=max(t.a,.01);
#endif
c*=t.rgb;
#endif

#ifdef PAL
{float e=9.;vec3 z=c;for(int i=0;i<10;i++){float v=distance(z,uP[i]);if(v<e){e=v;c=uP[i];}}}
#endif
#ifdef POS
c=floor(c*uC*11.+.5)/11.;
#endif
float l=clamp(dot(n,uK)*.5+.5+(vS-1.)*(K==3?.75:.62),0.,1.),d=gl_FragCoord.z*255.;A=vec4(c,(float(K==5?4:K)*32.+mod(vG,32.))/255.);B=vec4(l,floor(d)/255.,fract(d),1.);}`});return m};
// 2) de 3x3 muestras queda el pixel que gana por mayoria: bordes limpios, sin ruido
const red=M(`in vec2 q;uniform sampler2D tA,tB;layout(location=0) out vec4 A;layout(location=1) out vec4 B;void main(){ivec2 o=ivec2(gl_FragCoord.xy)*${SS};vec4 a[9],b[9];int e=0;for(int i=0;i<9;i++){ivec2 p=o+ivec2(i%3,i/3);a[i]=texelFetch(tA,p,0);b[i]=texelFetch(tB,p,0);if(b[i].a<.5)e++;}
if(e>4){A=B=vec4(0.);return;}float bs=-1.;int w=4;for(int i=0;i<9;i++){if(b[i].a<.5)continue;float s=i==4?.5:0.;for(int j=0;j<9;j++)if(b[j].a>.5&&abs(a[i].a-a[j].a)<.002&&distance(a[i].rgb,a[j].rgb)<.06)s+=1.;if(s>bs){bs=s;w=i;}}
float l=0.,n=0.;for(int j=0;j<9;j++)if(b[j].a>.5&&abs(a[w].a-a[j].a)<.002){l+=b[j].r;n+=1.;}A=a[w];B=vec4(l/n,b[w].gb,1.);}`,{tA:{value:null},tB:{value:null}});
// 3) tonos, sombras de una pieza sobre otra y contornos
const ART=`in vec2 q;uniform sampler2D tA,tB,tF;uniform ivec2 uF;uniform float uM;out vec4 O;
struct P{vec3 c;float k,i,l,d;bool on;};P at(ivec2 p){vec4 a=texelFetch(tA,p,0),b=texelFetch(tB,p,0);float g=floor(a.a*255.+.5);return P(a.rgb,floor(g/32.),g,b.r,(b.g*255.+b.b)/255.*${(FAR-NEAR).toFixed(2)},b.a>.5);}
bool piel(float k){return k<2.5;}
vec3 sat(vec3 c,float s){return mix(vec3(dot(c,vec3(.3,.59,.11))),c,s);}
vec3 tono(vec3 c,float k,int t){float y=dot(c,vec3(.3,.59,.11));if(piel(k)){if(t==3)return min(c*1.06+vec3(.05,.045,.03),1.);if(t==2)return c;if(t==1)return c*mix(vec3(.78,.60,.54),vec3(.88,.70,.62),smoothstep(.3,.8,y));return c*vec3(.64,.42,.38);}
 if(k<3.5){c=max(c,vec3(.115,.098,.118));float o=1.-smoothstep(.10,.34,y);if(t==3)c+=vec3(.055,.065,.105)*o;if(t==3)return min(sat(c,1.05)*1.38+.075,1.);if(t==2)return c;if(t==1)return sat(c,1.12)*vec3(.70,.64,.76);return sat(c,1.15)*vec3(.48,.42,.56);}
 if(t==3)return min(c*1.10+.035,1.);if(t==2)return c;if(t==1)return sat(c,1.10)*vec3(.74,.70,.79);return sat(c,1.15)*vec3(.53,.48,.60);}
vec3 raya(vec3 c,float k){if(piel(k))return c*vec3(.44,.21,.17);return sat(c,1.2)*vec3(.25,.20,.27)+vec3(.022,.012,.022);}
void main(){ivec2 p=ivec2(gl_FragCoord.xy),N[4]=ivec2[4](ivec2(0,1),ivec2(0,-1),ivec2(1,0),ivec2(-1,0));P m=at(p);
 if(!m.on){float d=9.;for(int i=0;i<4;i++){P n=at(p+N[i]);if(n.on&&n.d<d){d=n.d;O=vec4(raya(n.c,n.k),1.);}}if(d>8.)O=vec4(0.);return;}
 float l=m.l*2.,ln0=2.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){if(x==0&&y==0)continue;P n=at(p+ivec2(x,y));if(n.on&&n.i==m.i&&abs(n.d-m.d)<.02){l+=n.l;ln0+=1.;}}l/=ln0;if(m.k==3.)l=mix(l,m.l,.6);int t=l>(piel(m.k)?.935:.905)?3:l>.60?2:l>.36?1:0;
 // la pieza de adelante le hace sombra a la de atras
 for(int j=1;j<=4;j++){P n=at(p+ivec2(j/2*0-(j>2?1:0),j));if(n.on&&m.d-n.d>(piel(m.k)&&piel(n.k)?.006:.012)&&m.d-n.d<.30&&(n.i!=m.i||m.d-n.d>.05)){t=max(t-1,min(t,1));if(t==2)t=1;break;}}
 vec3 c=tono(m.c,m.k,t);
 bool ln=false;for(int i=0;i<4;i++){P n=at(p+N[i]);if(!n.on)continue;float g=m.d-n.d;bool pp=piel(n.k)&&piel(m.k);if((n.i!=m.i&&!pp&&g>.0015)||g>(pp?.022:.030))ln=true;}
 if(ln){c=raya(m.c,m.k);}
 ivec2 f=p-uF;ivec2 fs=textureSize(tF,0);if(m.k==2.&&!(ln&&false)&&f.x>=0&&f.y>=0&&f.x<fs.x&&f.y<fs.y){vec4 z=texelFetch(tF,f,0);if(z.a>.9)c=z.rgb;else if(z.a>.1&&!ln)c=mix(c,z.rgb,z.a);}
 O=vec4(c,1.);}`;
const FS=128,NV=[32,45,62,82,105,135,180,250,340];
const solo=new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:THREE.DoubleSide});solo.shared=true;
// el dibujo entra al mundo con su profundidad real: lo tapan los arboles, el pasto y la chata
const cartel=()=>new THREE.ShaderMaterial({lights:true,uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.lights),t:{value:null},b:{value:null},cO:{value:V()},cX:{value:V()},cY:{value:V()},cV:{value:V()},h:{value:1},...LV},vertexShader:`uniform vec3 cO,cX,cY;uniform float h;varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*viewMatrix*vec4(cO+(cX*position.x+cY*position.y)*h,1.);}`,
fragmentShader:`#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
varying vec2 q;uniform sampler2D t,b;uniform vec3 cO,cX,cY,cV,uL,uKeyD;uniform float h,uEx,uA;uniform mat4 projectionMatrix;
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
uniform mat4 directionalShadowMatrix[NUM_DIR_LIGHT_SHADOWS];
#endif
${UNTONE}
float D(ivec2 p){vec4 v=texelFetch(b,p,0);return v.a>.5?(v.g*255.+v.b)/255.:9.;}
void main(){ivec2 s=textureSize(t,0),p=ivec2(q*vec2(s));vec4 a=texelFetch(t,p,0);if(a.a<.5)discard;float d=D(p);if(d>8.)d=min(min(D(p+ivec2(1,0)),D(p-ivec2(1,0))),min(D(p+ivec2(0,1)),D(p-ivec2(0,1))));
vec2 e=((vec2(p)+.5)/vec2(s)*2.-1.)*h;vec3 w=cO+cX*e.x+cY*e.y+cV*(${((FAR-NEAR)/2).toFixed(3)}-d*${(FAR-NEAR).toFixed(3)}),c=a.rgb;
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
{vec4 sc=directionalShadowMatrix[0]*vec4(w+uKeyD*1.3,1.);float o=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,1.,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,sc);if(o<.5)c*=vec3(.74,.70,.80);}
#endif
vec3 k=c*uL;
#if NUM_POINT_LIGHTS > 0
{vec3 vp=(viewMatrix*vec4(w,1.)).xyz;for(int i=0;i<NUM_POINT_LIGHTS;i++){vec3 r=pointLights[i].position-vp;float g=getDistanceAttenuation(length(r),pointLights[i].distance,pointLights[i].decay)*.75;k+=c*min(pointLights[i].color*g*.16,vec3(.7));}}
#endif
gl_FragColor=vec4(untone(k),uA);vec4 z=projectionMatrix*viewMatrix*vec4(w+cV*.03,1.);gl_FragDepth=clamp(z.z/z.w*.5+.5,0.,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
export class Pixel{
  constructor(who,span=2.3){this.w=who;this.span=span;this.X=V();this.Y=V();this.cc=V();this.vv=V();this.sc=new THREE.Scene();this.sc.matrixWorldAutoUpdate=false;this.mesh=new THREE.Mesh(new THREE.PlaneGeometry(2,2),cartel());this.mesh.frustumCulled=false;this.mesh.castShadow=false;this.mesh.receiveShadow=true;this.F=new Uint8Array(FS*FS*4);this.tf=new THREE.DataTexture(this.F,FS,FS);this.tf.colorSpace=THREE.NoColorSpace;this.cam=new THREE.OrthographicCamera(-1,1,1,-1,NEAR,FAR);this.art=M(ART,{tA:{value:null},tB:{value:null},tF:{value:this.tf},uF:{value:new THREE.Vector2()}});this.den=0;this.quad=null}
  size(den,span){if(den===this.den&&span===this.sp0)return;this.den=den;this.sp0=span;this.n=Math.ceil(den*span/2)*2;for(const t of[this.a,this.b,this.c])t?.dispose();const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,generateMipmaps:false,colorSpace:THREE.NoColorSpace},n=this.n;this.a=new THREE.WebGLRenderTarget(n*SS,n*SS,{...o,count:2});this.b=new THREE.WebGLRenderTarget(n,n,{...o,count:2,depthBuffer:false});this.c=new THREE.WebGLRenderTarget(n,n,{...o,depthBuffer:false})}
  prep(){const L=[],w=this.w;w.root.traverse(q=>{if(!q.isMesh)return;if(q.material===solo||q.ink){if(!q.ink)L.push(q);return}if(q.layers.mask===2){q.ink=1;q.visible=false;return}const m=q.material,k=m.kind||4;if(k<0){q.ink=1;q.visible=false;return}let uC=m.color3;if(!m.kind&&m.color?.isColor)uC=[m.color.r,m.color.g,m.color.b].map(v=>Math.pow(v,1/2.2)*255);q.px=gm(k===6?2:k,Object.assign(m,{color3:uC}),q.geometry);q.toon=m;q.addEventListener?.('removed',()=>q.px.dispose());q.material=solo;q.receiveShadow=false;const g=q.geometry;q.onBeforeRender=()=>{if(q.material===solo){q._dr=g.drawRange.count;g.drawRange.count=0}};q.onAfterRender=()=>{if(q._dr!=null){g.drawRange.count=q._dr;q._dr=null}};L.push(q)});return L}
  // center: punto que se encuadra; view: hacia la camara; den: pixeles por metro
  draw(R,center,view,den,span=2.3){this.size(den,span);const w=this.w,c=this.cam,h=this.n/den/2;c.left=c.bottom=-h;c.right=c.top=h;c.updateProjectionMatrix();c.position.copy(center).addScaledVector(view,(NEAR+FAR)/2);c.up.set(0,1,0);c.lookAt(center);c.updateMatrixWorld();w.root.parent?.updateWorldMatrix(true,false);w.root.updateMatrixWorld(true);
    const X=this.X.setFromMatrixColumn(c.matrixWorld,0),Y=this.Y.setFromMatrixColumn(c.matrixWorld,1),K=V().addScaledVector(X,-.50).addScaledVector(Y,.62).addScaledVector(view,.60).normalize(),L=this.prep();for(const m of L){m.px.uniforms.uK.value.copy(K);m.material=m.px}
    const rt=R.getRenderTarget(),cc=R.getClearColor(new THREE.Color()),ca=R.getClearAlpha(),ac=R.autoClear,sh=R.shadowMap.autoUpdate;R.shadowMap.autoUpdate=false;R.setClearColor(0,0);R.autoClear=true;R.setRenderTarget(this.a);this.sc.children=[w.root];R.render(this.sc,c);this.sc.children=[];for(const m of L)m.material=solo;
    red.uniforms.tA.value=this.a.textures[0];red.uniforms.tB.value=this.a.textures[1];pass(R,red,this.b);const u=this.art.uniforms;if(w.fpt)this.cara(center,view,den);u.tA.value=this.b.textures[0];u.tB.value=this.b.textures[1];pass(R,this.art,this.c);R.setRenderTarget(rt);R.setClearColor(cc,ca);R.autoClear=ac;R.shadowMap.autoUpdate=sh;
    const q=this.mesh,m=q.material.uniforms;m.t.value=this.c.texture;m.b.value=this.b.textures[1];m.cO.value.copy(center);m.cX.value.copy(X);m.cY.value.copy(Y);m.cV.value.copy(view);m.h.value=h}
  // un cuadro del juego: elige la grilla segun la distancia, asi el pixel se ve siempre de un tamano parecido
  frame(R,cam,alto){const w=this.w,r=w.root;if(!r.visible){this.mesh.visible=false;return}const hb=w.J.hips||w.J.body,c=this.cc,v=this.vv;r.updateMatrixWorld(true);const H=V().setFromMatrixPosition(hb.matrixWorld);if(w.fpt){c.set(0,.93/w.sc,0).applyMatrix4(r.matrixWorld);if(c.distanceTo(H)>.4)c.copy(H)}else c.copy(H);const d=Math.max(.3,cam.position.distanceTo(c));
    v.set(0,0,-1).applyQuaternion(cam.quaternion);const to=V().copy(c).sub(cam.position);this.mesh.visible=r.visible&&to.dot(v)>-1.2&&d<140;if(!this.mesh.visible)return;if(this.lento){const cada=d>30?4:d>14?3:d>6?2:1;this.nf=(this.nf||0)+1;if(this.lv!=null&&(this.nf+this.lento)%cada)return}
    const ve=2*Math.tan(cam.fov*Math.PI/360)*d,pm=Math.min(alto/ve/1.7,470/Math.min(this.span,ve*(cam.view?.enabled&&cam.aspect<1?1.6:1.05)+.1));let i=this.lv??-1;const best=NV.reduce((a,x,j)=>Math.abs(Math.log(x/pm))<Math.abs(Math.log(NV[a]/pm))?j:a,0);if(i<0||(best!==i&&Math.abs(Math.log(NV[i]/pm))>Math.abs(Math.log(NV[best]/pm))+.09))i=best;this.lv=i;const den=NV[i];let sp=this.span;
    if(den*sp>480){sp=480/den;c.y=clamp(cam.position.y+v.y/Math.max(.2,Math.hypot(v.x,v.z))*Math.hypot(to.x,to.z),c.y-1,c.y+1)}
    v.copy(cam.position).sub(c).normalize();this.draw(R,c,v,den,sp)}
  // ---- la cara, pixel por pixel
  cara(center,view,den){const w=this.w,p=w.p,F=this.F,J=w.J,n=this.n;F.fill(0);const hb=J.head,mw=hb.matrixWorld,inv=w.sk0.boneInverses[w.sk0.bones.indexOf(hb)],B=mw.clone().multiply(inv),s0=V().setFromMatrixScale(B).x;
    const ax=(x,y,z)=>V(x,y,z).transformDirection(B),R=ax(1,0,0),U=ax(0,1,0),W=ax(0,0,1),X=this.X,Y=this.Y;
    const at=(x,y,z)=>{const v=V(x,y,z).applyMatrix4(B).sub(center);return[v.dot(X)*den+n/2,v.dot(Y)*den+n/2]};
    const id=w.fpt,c0=at(id.n[0],id.n[1],id.n[2]),ox=Math.round(c0[0])-FS/2,oy=Math.round(c0[1])-FS/2;this.art.uniforms.uF.value.set(ox,oy);this.tf.needsUpdate=true;if(W.dot(view)<-.15)return;
    const sk=hex(SKIN[p.skin]),hr=hex(HAIR[p.hairC]),ey=hex(EYES[p.eye]),eb=mix(mul(ey,1.35),[190,120,60],Math.max(0,.34-(ey[0]+ey[1]+ey[2])/900)),S=den*s0,fem=p.fem,lum=(sk[0]*.3+sk[1]*.59+sk[2]*.11)/255;
    const put=(x,y,c,a=1)=>{x=Math.round(x)-ox;y=Math.round(y)-oy;if(x<0||y<0||x>=FS||y>=FS)return;const i=(y*FS+x)*4;F[i]=clamp(c[0],0,255);F[i+1]=clamp(c[1],0,255);F[i+2]=clamp(c[2],0,255);F[i+3]=a*255};
    const roll=R.dot(Y)/Math.max(.3,Math.abs(R.dot(X))),sgn=R.dot(X)>=0?1:-1;
    const dk=mix(mul(hr,.62),[26,14,18],.55),ink=[30,18,24],line=mul(sk,[.50,.27,.23]),sh=mul(sk,[.80,.60,.54]),blu=mix(sk,[232,96,92],.42),mood=p.mood|0;
    let open=w.ab??1,M0=w.am??mood;const yaw=W.dot(view);
    for(const e of[1,-1]){// ojo del lado e (x positiva o negativa)
      const nx=V().copy(W).multiplyScalar(.90).addScaledVector(R,e*.44),f=nx.dot(view);if(f<.16)continue;const E=at(...(e>0?id.el:id.er)),k=clamp(f*1.08+.02,.3,1);
      let ew=Math.max(3,Math.round(S*lerp(.032,.040,p.eyeSize)*lerp(1.0,1.10,fem)*k)),eh=Math.max(2,Math.round(S*lerp(.016,.0245,p.eyeSize)*lerp(.80,1.12,fem)*(M0===3?1.18:M0===2?.86:M0===1?.9:1)));
      const cx=E[0],cy=E[1],x0=Math.round(cx-ew/2),yT=Math.round(cy+eh/2),out=e*sgn;// out: hacia donde queda la sien en pantalla
      const Yo=x=>Math.round((x-cx)*roll),big=eh>=5;const iw=clamp(Math.round(eh*(big?.80:1)),2,Math.max(2,Math.round(ew*.56))),lx=(w.gz||0)*(ew-iw)*.4,ix=Math.round(cx-iw/2+lx-out*(k<.75?-.2:.2)*k);
      const cl=open<.35;
      if(cl){for(let i=0;i<ew;i++){const x=x0+i,b=(i===0||i===ew-1)?1:0;put(x,yT-eh+1+b+Yo(x)+(M0===1?-b+ (i>0&&i<ew-1?1:0):0),ink)}if(fem>.4)put(out>0?x0+ew:x0-1,yT-eh+2+Yo(x0),ink)}
      else{const drop=open<.75?Math.round(eh*.35):0;for(let j=drop;j<eh;j++)for(let i=0;i<ew;i++){const x=x0+i,y=yT-j+Yo(x),L=i===0||i===ew-1,tl=j===drop;const inn=out>0?i===0:i===ew-1;
          if(L&&(j===eh-1||(j===drop&&inn)))continue;// esquinas redondeadas
          const I=x-ix,isI=I>=0&&I<iw;let c=j===drop+1&&eh>3?[212,204,214]:[250,247,242];if(L)c=mix(c,sh,.22);
          if(isI){const v=(j-drop)/(eh-1),edge=I===0||I===iw-1;c=v<.24?mul(eb,.40):edge?mul(eb,.58):v<.55?mul(eb,.86):v<.80?eb:mix(mul(eb,1.2),[255,236,190],.30);if(iw>=4&&I>0&&I<iw-1&&Math.abs(I-(iw-1)/2)<=(iw>5?1:iw%2?.1:.6)&&v>.2&&v<(iw>5?.70:.62))c=[22,14,20];if(iw<4)c=v>.6?mul(ey,.9):mul(ey,.42);}
          put(x,y,c)}
        // parpado: linea gruesa, con cola hacia la sien
        for(let i=-1;i<=ew;i++){const x=x0+i,o=out>0?i:ew-1-i;if(o<0)continue;const y=yT-drop+1+Yo(x)-(o>=ew-1?1:0)-(o===0?1:0);if(o===ew&&fem<.4)continue;put(x,y,ink);if(big&&fem>.4&&o>1&&o<ew)put(x,y-(o>=ew-1?1:1),ink);if(o===ew&&fem>.4)put(x,y+1,ink)}
        if(big&&iw>=4){const gx=ix+1,gy=yT-drop-1;put(gx,gy+Yo(gx),[255,255,255]);if(iw>=6){put(gx+1,gy+Yo(gx),[255,255,255]);put(gx,gy-1+Yo(gx),[255,255,255]);put(ix+iw-2,yT-eh+2+Yo(ix),mix(ey,[255,255,255],.6))}}
        for(let i=1;i<ew-1;i++)put(x0+i,yT-eh+Yo(x0+i),(i+x0)%2&&S<170?sh:mul(sk,[.68,.44,.40]))
        if(fem<.6||p.wrinkles>.3)for(let i=1;i<ew-1;i++)put(x0+i,yT-eh-1+Yo(x0+i),sh,.55)}
      // ceja
      const bt=clamp(Math.round(S*lerp(.0035,.0125,p.brow)*lerp(1.05,.62,fem)),1,6),by=yT+Math.max(2,Math.round(S*lerp(.0115,.0135,fem)))+(M0===3?Math.ceil(S*.007):M0===2?-Math.round(S*.004):0),bw=ew+Math.round(S*lerp(.006,.001,fem)),ti=(p.browTilt-.5)*-.35+(M0===2?.50:M0===4?-.42:0)+(fem>.5?.20:.05);
      for(let i=0;i<bw;i++){const o=i/(bw-1),x=out>0?x0+i+(fem>.5?1:0):x0+ew-1-i-(fem>.5?1:0),arc=o>.62?-(o-.62)*(bw*lerp(.5,.72,fem)):0,y=by+Math.round((o-.35)*ti*bw+arc)+Yo(x),t=o>.8?Math.max(1,bt-1-(bt>2?1:0)):o<.12&&bt>1?bt-1:bt;for(let j=0;j<t;j++)put(x,y+j,fem>.5?mix(mix(dk,hr,.45),sk,.12):mix(dk,hr,bt>2&&j===t-1?.55:.25))}
      // rubor
      if(fem>.3||M0===1){const rx=Math.round(S*.013*k),ry=Math.max(1,Math.round(S*.006)),qx=Math.round(cx+out*S*.006),qy=Math.round(yT-eh-S*.013);for(let j=-ry;j<=ry;j++)for(let i=-rx;i<=rx;i++)if((i/rx)**2+(j/(ry+.4))**2<=1)put(qx+i,qy+j+Yo(qx+i),blu,.42)}
      if(p.freckles>.05){const g=rng(5+e);for(let i=0;i<p.freckles*12;i++)put(cx+(g()-.45)*S*.040*k,yT-eh-S*(.006+g()*.014),mul(sk,[.74,.54,.46]),.8)}}
    if(yaw>.12){// nariz y boca
      const N=at(id.n[0],id.n[1],id.n[2]),side=clamp(W.dot(X)*1.4,-1,1),nw=Math.max(2,Math.round(S*lerp(.016,.027,p.noseW)*lerp(1,.72,fem))),nx=Math.round(N[0]-nw/2-side*1),ny=Math.round(N[1]-S*.006);for(let i=0;i<nw;i++)put(nx+i,ny,i===0||i===nw-1?mul(sk,[.62,.38,.34]):mul(sk,[.72,.50,.44]));
      if(fem<.6||S>200){const L=Math.round(S*lerp(.022,.034,1-fem)),sx=side>=0?nx+nw-1:nx;for(let j=1;j<L;j++)put(sx+(j>L*.6?(side>=0?-1:1):0),ny+j,sh,j>L*.7?.5:.9);put(nx+(nw>>1),ny+1,mix(sk,[255,250,236],.45));put(nx+(nw>>1),ny+2,mix(sk,[255,250,236],.3))}
      else put(nx+(nw>>1),ny+1,mix(sk,[255,250,236],.4));
      const C=at(...id.m),k=clamp(yaw*1.05,.35,1),mw=Math.max(3,Math.round(S*lerp(.034,.044,p.lips*.5+(1-fem)*.4)*k*(M0===1?1.22:M0===3?.62:1))),mx=Math.round(C[0]-mw/2),my=Math.round(C[1]),lip=mix(mul(sk,[.86,.60,.56]),[206,70,78],lerp(.10,.62,p.lips)*lerp(.25,1,fem)),dkm=mul(sk,[.44,.20,.20]);
      if(M0===3){const h=Math.max(3,Math.round(S*.020));for(let j=0;j<h;j++)for(let i=0;i<mw;i++){const L=(i===0||i===mw-1),t=j===0||j===h-1;if(L&&t)continue;put(mx+i,my-j+1,L||t?dkm:j>h*.55?[196,84,88]:[86,24,32])}}
      else{for(let i=0;i<mw;i++){const L=i===0||i===mw-1,y=my+Yo2(i,mw,M0)+Math.round((mx+i-C[0])*roll);put(mx+i,y,L?mix(dkm,sk,.35):fem>.5?mix(dkm,lip,.18):dkm);
          if(!L){if(M0===1&&S>120&&i>1&&i<mw-2){put(mx+i,y-1,[250,246,240]);put(mx+i,y-2,lip)}else{put(mx+i,y-1,lip);if(p.lips>.35&&S>190&&i>1&&i<mw-2)put(mx+i,y-2,mix(lip,[255,220,210],i<mw/2?.35:.12));if(p.lips>.3&&(fem>.4||S>190)&&i>1&&i<mw-2)put(mx+i,y+1,mul(lip,.84))}}}
        const uy=my-Math.round(S*.013);for(let i=0;i<Math.round(mw*.45);i++)put(mx+Math.round(mw*.28)+i,uy,sh,.55)}
      if(p.beard===1){for(let j=-Math.round(S*.045);j<S*.014;j++)for(let i=-Math.round(S*.05);i<S*.05;i++){const x=Math.round(C[0])+i,y=my+j,I=((y-oy)*FS+x-ox)*4;if(F[I+3]===0&&(x+y)%2===0)put(x,y,mix(sk,dk,.5),.55)}}
      if(p.scar){const a=[[0,0],[id.el[0]+.006,id.el[1]+.03,.020],[-id.el[0],id.el[1]-.03,.018],[-.008,id.el[1]-.013,.018]][p.scar],q=at(a[0],a[1],id.el[2]),L=Math.round(S*a[2]);for(let j=0;j<L;j++)put(q[0]+(p.scar===3?j:Math.round(j*.4)),q[1]-(p.scar===3?0:j),mix(sk,[214,104,96],.75))}}
    if(p.glasses===1||p.glasses===2){const fc=p.glasses===1?[196,146,66]:[34,28,34],Q=[];for(const e of[1,-1]){const f=V().copy(W).multiplyScalar(.9).addScaledVector(R,e*.44).dot(view);if(f<.16)continue;const E=at(...(e>0?id.el:id.er)),k=clamp(f*1.08+.02,.3,1),rx=Math.max(2,Math.round(S*.0245*k)),ry=Math.max(3,Math.round(S*.0215)),cx=Math.round(E[0]+e*sgn*S*.001),cy=Math.round(E[1]-S*.002);Q.push([cx,cy,rx,e*sgn]);const pw=p.glasses===1?2.3:7;for(let j=-ry-1;j<=ry+1;j++)for(let i=-rx-1;i<=rx+1;i++){const I=(a,b)=>Math.abs(a/(rx+.35))**pw+Math.abs(b/(ry+.35))**pw<=1;if(I(i,j)&&!(I(i-1,j)&&I(i+1,j)&&I(i,j-1)&&I(i,j+1)))put(cx+i,cy+j+Math.round(i*roll),fc)}put(cx-(rx>>1),cy+(ry>>1),[255,255,255],.7);put(cx-(rx>>1)-1,cy+(ry>>1)-1,[255,255,255],.45);
        const s=e*sgn;for(let i=1;i<S*.05*(1.15-k);i++)put(cx+s*(rx+i),cy+2+Math.round(s*(rx+i)*roll),fc)}
      if(Q.length===2){const[a,b]=Q[0][0]<Q[1][0]?Q:[Q[1],Q[0]];for(let x=a[0]+a[2]+1;x<b[0]-b[2];x++)put(x,Math.round((a[1]+b[1])/2)+2,fc)}}
    function Yo2(i,mw,m){const u=Math.abs(i/(mw-1)-.5)*2;return m===1?(u>.7?1:0):m===4?(u>.6?-1:0):0}
  }
}
