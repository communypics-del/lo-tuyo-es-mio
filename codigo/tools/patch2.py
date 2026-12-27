import re
def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
# ---- 2. PBR
sub('src/assets.js',[
("tex[n]=t;ok()}","tex[n]=t;if(!/leaf|blade/.test(n))relief(n,im);ok()}"),
("const cache={},mats={};","""// relieve y rugosidad sacados del dibujo de cada textura
export const nrm={},rgh={};
function relief(n,im){const w=im.width,h=im.height,mk=()=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c},c=mk(),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);const s=g.getImageData(0,0,w,h).data,L=(x,y)=>{const i=(((y+h)%h)*w+(x+w)%w)*4;return(s[i]*.3+s[i+1]*.59+s[i+2]*.11)/255},A=g.createImageData(w,h),r=mk(),rg=r.getContext('2d'),B=rg.createImageData(w,h);let av=0;for(let i=0;i<w*h;i++)av+=L(i%w,i/w|0)/(w*h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,k=2.4,a=(L(x-1,y)-L(x+1,y))*k,b=(L(x,y+1)-L(x,y-1))*k,l=1/Math.hypot(a,b,1);A.data[i]=(a*l*.5+.5)*255;A.data[i+1]=(b*l*.5+.5)*255;A.data[i+2]=(l*.5+.5)*255;A.data[i+3]=255;const q=Math.max(.45,Math.min(1,.82-(L(x,y)-av)*1.1));B.data[i]=B.data[i+1]=B.data[i+2]=q*255;B.data[i+3]=255}
  g.putImageData(A,0,0);rg.putImageData(B,0,0);const T=c=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;return t};nrm[n]=T(c);rgh[n]=T(r)}
const PBR={paint:[.34,.25,.12],glass:[.07,0,0],chrome:[.18,1,.15],metal:[.5,.75,.6],rust:[.85,.35,1],rubber:[.95,0,.8],black:[.7,0,.4],orange:[.35,0,.2],light:[.2,0,0],red:[.25,0,0],whitehull:[.6,0,.7],hull:[.7,.1,.8],canvas:[.95,0,.7],rope:[1,0,1],bark:[1,0,1.3],palmbark:[1,0,1.3],rock:[.92,0,1.3],wood:[.85,0,1],darkwood:[.85,0,1],driftwood:[.95,0,1.1],paintmud:[.8,.1,.8]};
const cache={},mats={};"""),
("m=new THREE.MeshLambertMaterial(o);wind(m,n==='pineleaf'?.05:.13)}","m=new THREE.MeshStandardMaterial({...o,roughness:.72,metalness:0,envMapIntensity:.75});wind(m,n==='pineleaf'?.05:.13)}"),
("m=new THREE.MeshPhongMaterial({...o,shininess:120,specular:0x445560});\n  else if(n==='chrome'||n==='paint')m=new THREE.MeshPhongMaterial({...o,shininess:60,specular:0x555555});\n  else if(n==='light'||n==='red')m=new THREE.MeshLambertMaterial({...o,emissive:n==='red'?0x550000:0xffe0a0,emissiveIntensity:.25});\n  else m=new THREE.MeshLambertMaterial(o);",
 "m=pbr(n,o);\n  else if(n==='light'||n==='red'){m=pbr(n,o);m.emissive.set(n==='red'?0xaa0800:0xffd58a);m.emissiveIntensity=.25}\n  else m=pbr(n,o);"),
("export function mat(n){","const pbr=(n,o)=>{const p=PBR[n]||[.9,0,1];return new THREE.MeshStandardMaterial({...o,roughness:p[0]/(p[0]<.6?1:.82),metalness:p[1],roughnessMap:p[0]<.3?null:rgh[n],normalMap:p[2]?nrm[n]:null,normalScale:new THREE.Vector2(p[2],p[2])})};\nexport function mat(n){"),
("m.color.setScalar(1.4)","m.color.setScalar(1.25)"),
("*min(1.,position.y*.2);`)}","*min(1.,position.y*.2);`);\n  // la luz atraviesa las hojas\n  s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n  #if NUM_DIR_LIGHTS>0\n  reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.1,1.15,.5)*directionalLights[0].color*.055*(.35+pow(max(dot(-normalize(vViewPosition),-directionalLights[0].direction)*-1.,0.),3.)*2.2);\n  #endif`)}"),
])
s=open('src/character.js').read();s=s.replace('new THREE.MeshLambertMaterial({map,...o})','new THREE.MeshStandardMaterial({map,roughness:.82,metalness:0,...o})').replace('new THREE.MeshLambertMaterial({map:c,...o})','new THREE.MeshStandardMaterial({map:c,roughness:.9,metalness:0,...o})').replace('new THREE.MeshLambertMaterial({map:canvas(16','new THREE.MeshStandardMaterial({roughness:.8,map:canvas(16');open('src/character.js','w').write(s)
# ---- mundo
s=open('src/world.js').read()
s=s.replace("import {tex,instanced,make,wind,windU} from './assets.js';","import {tex,nrm,instanced,make,wind,windU} from './assets.js';\nimport {SKYU,SKYG,Sky,skyJS,trans} from './fx.js';")
s=s.replace("new THREE.MeshLambertMaterial();m.onBeforeCompile=s=>{for(const[k,n]of[['tG','t_grass'],['tS','t_sand'],['tD','t_dirt'],['tR','t_cliff'],['tN','t_snow']])s.uniforms[k]={value:tex[n]};","new THREE.MeshStandardMaterial({roughness:1,metalness:0});m.onBeforeCompile=s=>{for(const[k,n]of[['tG','t_grass'],['tS','t_sand'],['tD','t_dirt'],['tR','t_cliff'],['tN','t_snow']]){s.uniforms[k]={value:tex[n]};s.uniforms[k+'n']={value:nrm[n]}}")
s=s.replace("uniform sampler2D tG,tS,tD,tR,tN;","uniform sampler2D tG,tS,tD,tR,tN,tGn,tSn,tDn,tRn,tNn;vec3 gN;float gR;")
a=s.index("      if(vS.x+n>.5)c=");b=s.index("      diffuseColor.rgb=c;`)")
s=s[:a]+"""      gR=.96;vec2 nt=vec2(0.);float ns=1.;int k=0;
      if(vS.x+n>.5){c=texture2D(tS,uv).rgb*(.86+mac*.45);k=1;}
      if(vS.y+n>.5){c=texture2D(tD,uv).rgb;k=2;}
      if(vS.z+n*.8>.5){c=rk;k=3;}
      if(vS.w+n>.5){c=texture2D(tN,uv).rgb;k=4;}
      vec2 dx=dFdx(uv),dy=dFdy(uv);if(k==0)nt=textureGrad(tGn,uv,dx,dy).xy;else if(k==1){nt=textureGrad(tSn,uv,dx,dy).xy;ns=.8;gR=.88;}else if(k==2)nt=textureGrad(tDn,uv,dx,dy).xy;else if(k==4){nt=textureGrad(tNn,uv,dx,dy).xy;ns=.7;gR=.55;}else{nt=textureGrad(tRn,ruv,dFdx(ruv),dFdy(ruv)).xy;ns=1.5;gR=.86;}
      nt=(nt*2.-1.)*ns;gN=vec3(nt.x,0.,nt.y);if(k==3)gN=abs(vNw.x)>abs(vNw.z)?vec3(0.,nt.y,nt.x):vec3(nt.x,nt.y,0.);
      float wet=1.-smoothstep(.15,.75,vW.y+n*.3);c*=mix(1.,.5,wet);gR=mix(gR,.16,wet);gN*=1.-wet*.7;
"""+s[b:]
s=s.replace("diffuseColor.rgb=c;`).replace('#include <common>','#include <common>')","diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(normalize(vNw)+gN,0.)).xyz);')")
a=s.index("export function buildSea");b=s.index("// ---------- vegetacion")
s=s[:a]+r'''// ---------- 4. olas de Gerstner: la misma formula mueve el agua en la GPU y lo que flota en la CPU ----------
const WAV=[[.80,.60,36,.19],[-.32,.95,22,.12],[.96,-.27,13,.075],[.5,-.86,7.6,.045],[-.75,.66,4.6,.027],[.2,.98,2.8,.016]].map(w=>[w[0],w[1],6.2832/w[2],w[3],Math.sqrt(9.8*6.2832/w[2])*.8]);
const shoal=d=>lerp(.12,1,smooth(.2,9,d));
export function waveH(x,z,t){const a=shoal(-at(x,z));let y=0;for(const[dx,dz,k,A,w]of WAV)y+=A*Math.sin((dx*x+dz*z)*k-w*t);return y*a}
export function buildSea(scene){
  const d=new Uint8Array((N+1)*(N+1));for(let i=0;i<d.length;i++)d[i]=clamp((H[i]+12)/16)*255;
  const t=new THREE.DataTexture(d,N+1,N+1,THREE.RedFormat);t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;
  const u={...SKYU,uH:{value:t},uFog:{value:0},uMir:{value:null},uMM:{value:new THREE.Matrix4()},uMO:{value:0},uC:{value:new THREE.Vector2()}};
  const arr=`const vec4 WV[6]=vec4[6](${WAV.map(w=>`vec4(${w.slice(0,4).map(v=>v.toFixed(5)).join()})`).join()});const float WW[6]=float[6](${WAV.map(w=>w[4].toFixed(5)).join()});`;
  const dp='float depth(vec2 p){return abs(p.x)<299.&&abs(p.y)<299.?-(texture2D(uH,p/600.+.5).r*16.-12.):12.;}';
  const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,vertexShader:`varying vec3 w;varying vec2 g;varying float hy;uniform float uTime;uniform sampler2D uH;uniform vec2 uC;${arr}${dp}
   void main(){vec2 p=position.xz+uC;g=p;float r=length(position.xz),at=mix(.12,1.,smoothstep(.2,9.,depth(p)));vec3 o=vec3(p.x,0.,p.y);for(int i=0;i<6;i++){vec4 v=WV[i];float L=6.2832/v.z,f=at*v.w*(1.-smoothstep(L*9.,L*28.,r)),a=dot(v.xy,p)*v.z-WW[i]*uTime;o.y+=f*sin(a);o.xz+=v.xy*cos(a)*f*1.1;}hy=o.y;w=o;gl_Position=projectionMatrix*viewMatrix*vec4(o,1.);}`,
  fragmentShader:SKYG+`varying vec3 w;varying vec2 g;varying float hy;uniform float uFog,uMO;uniform sampler2D uH,uMir;uniform mat4 uMM;${arr}${dp}
  float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+1.),f.x),f.y);}
  float rp(vec2 p){return vn(p*1.3+uTime*vec2(.5,.3))+.55*vn(p*2.9-uTime*vec2(.6,.7))+.3*vn(p*6.1+uTime*vec2(-.9,.8));}
  void main(){vec3 V=cameraPosition-w;float dist=length(V);V/=dist;float d0=depth(g),dep=d0+hy,at=mix(.12,1.,smoothstep(.2,9.,d0));
    vec2 s=vec2(0.);float cr=0.;for(int i=0;i<6;i++){vec4 v=WV[i];float L=6.2832/v.z,f=at*v.w*(1.-smoothstep(L*14.,L*70.,dist)*.85),a=dot(v.xy,g)*v.z-WW[i]*uTime;s+=v.xy*v.z*f*cos(a);cr+=f*v.z*sin(a);}
    float e=.09,rf=1.-smoothstep(12.,170.,dist);if(rf>.01){float a=rp(g);s+=vec2(rp(g+vec2(e,0.))-a,rp(g+vec2(0.,e))-a)/e*.055*rf*mix(.5,1.,at);}
    s+=(vec2(vn(g*.33+uTime*.3),vn(g*.33+40.-uTime*.27))-.5)*.16*smoothstep(30.,200.,dist);
    vec3 n=normalize(vec3(-s.x,1.,-s.y));if(dot(n,V)<.02)n=normalize(n+V*.25);
    float fr=.02+.98*pow(1.-max(dot(n,V),0.),5.);fr*=mix(1.,.72,smoothstep(60.,400.,dist));vec3 r=reflect(-V,n);r.y=abs(r.y);
    vec3 sky=skyFull(normalize(r+vec3(0.,.02,0.)));
    if(uMO>.5){vec4 q=uMM*vec4(w.x,0.,w.z,1.);vec2 uv=q.xy/q.w+s*vec2(.35,.55)*min(1.,9./dist+.12);vec4 mr=texture2D(uMir,clamp(uv,.002,.998));sky=mix(sky,mr.rgb,mr.a);}
    vec3 li=uKey*max(uSunD.y,.12)+uAmb*1.1;
    vec3 sh=exp(-max(dep,0.)*vec3(.62,.16,.12)*(1.+.6/max(V.y,.25)));vec3 body=mix(vec3(.006,.050,.072),vec3(.085,.30,.28),sh.g)*li;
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
  const bed=new THREE.Mesh(new THREE.PlaneGeometry(6000,6000).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x02080a}));bed.position.y=-15.2;scene.add(bed);return{u,mesh:s,bed}}
// ---------- 3. cielo fisico y ciclo del dia ----------
const SUNI=7;
export function buildSky(scene,sea,R){
  const fx=new Sky(R);scene.add(fx.dome);
  const sun=new THREE.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);const c=sun.shadow.camera;c.left=c.bottom=-46;c.right=c.top=46;c.near=1;c.far=260;sun.shadow.bias=-.0006;sun.shadow.normalBias=.05;scene.add(sun,sun.target);
  const hemi=new THREE.HemisphereLight(0xffffff,0x8a7350,1);scene.add(hemi);scene.fog=new THREE.FogExp2(0xffffff,0);
  const S=SKYU.uTrue.value,M=SKYU.uMoonD.value,L=SKYU.uSunD.value,snap=new THREE.Vector3(),z=new THREE.Color(),hz=new THREE.Color(),tmp=new THREE.Vector3();let lh=-99;
  return{sun,fx,dome:fx.dome,night:0,ex:1,set(h,center,cam,draw){
    const an=(h-6)/12.9*Math.PI;S.set(Math.cos(an)*.85,Math.sin(an),.5).normalize();const ma=((h+24-19.4)%24)/11*Math.PI;M.set(-Math.cos(ma)*.8,Math.max(.16,Math.sin(ma)),.62).normalize();
    this.night=1-smooth(5,6.4,h)+smooth(18.9,20.3,h);SKYU.uNight.value=smooth(.25,1,this.night);
    const T=trans(400,S.y),day=smooth(-.035,.03,S.y),moon=smooth(.55,1,this.night)*.42;if(h>5.2&&h<19.35)L.copy(S);else L.copy(M);
    const K=SKYU.uKey.value;if(h>5.2&&h<19.35)K.setRGB(T[0],T[1],T[2]).multiplyScalar(SUNI*day);else K.setRGB(.52,.68,1).multiplyScalar(moon);
    sun.color.copy(K);sun.intensity=1;K.multiplyScalar(.38);const l=tmp.copy(L);if(l.y<.13){l.y=.13;l.normalize()}
    skyJS(new THREE.Vector3(0,1,0),S,z);skyJS(new THREE.Vector3(-S.x,.12,-S.z).normalize(),S,hz);const nq=SKYU.uNight.value;z.r+=.012*nq;z.g+=.020*nq;z.b+=.05*nq;hz.r+=.022*nq;hz.g+=.032*nq;hz.b+=.07*nq;SKYU.uAmb.value.copy(z).lerp(hz,.55).multiplyScalar(1.25);
    this.ex=lerp(lerp(.98,1.5,smooth(.42,.05,S.y)),2.5,this.night);
    snap.set(Math.round(center.x/2)*2,Math.round(center.y/2)*2,Math.round(center.z/2)*2);sun.target.position.copy(snap);sun.position.copy(snap).addScaledVector(l,120);
    hemi.color.copy(z).lerp(hz,.4);hemi.intensity=.9;scene.fog.color.copy(hz);fx.dome.position.copy(cam);sea.u.uC.value.set(cam.x,cam.z);
    if(draw){fx.update(h,scene,Math.abs(h-lh)>.4&&Math.abs(h-lh)<23.6);lh=h}}}}
'''+s[b:]
s=s.replace("new THREE.MeshLambertMaterial({map:tex.grassblade,","new THREE.MeshStandardMaterial({roughness:.9,metalness:0,map:tex.grassblade,")
open('src/world.js','w').write(s)
# ---- principal
s=open('src/main.js').read()
s=s.replace("import {$,clamp","import {Post,Mirror,Particles,motes,SKYU} from './fx.js';\nimport {$,clamp",1)
a=s.index("const P={n:360");b=s.index("// ---------- jugador")
s=s[:a]+"""let parts,mot;
// o: c colores, s tamano, sp dispersion, up impulso, g gravedad, l vida, gr crecimiento (humo y polvo), e brillo propio
function puff(x,y,z,o){const r=()=>Math.random()-.5,s=o.sp||.5,soft=o.gr||o.e?1:0;parts.add(x+r()*(o.w||.2),y+r()*(o.h||.1),z+r()*(o.w||.2),r()*s*1.3,(o.up||0)*1.25+r()*s*.5,r()*s*1.3,(o.l||1)*(.75+Math.random()*.5),o.c[Math.random()*o.c.length|0],o.e||0,(o.s||.08)*(.6+Math.random()*.8)*(soft?2.7:1),o.gr||0,o.g||0,soft)}
"""+s[b:]
s=s.replace("sea=W.buildSea(scene);sky=W.buildSky(scene,sea);","sea=W.buildSea(scene);sky=W.buildSky(scene,sea,R);").replace("initParts();","parts=new Particles(scene);mot=motes(scene);post=new Post(R);mirror=new Mirror();")
s=s.replace("antialias:true,alpha:true","antialias:S.q==='low',alpha:true").replace("sea.uT.value=T;","SKYU.uTime.value=T;parts.u.uT.value=T;mot.uT.value=T;").replace("  stepParts(dt);stepCam","  stepCam")
s=s.replace("new THREE.MeshLambertMaterial({color:m})","new THREE.MeshStandardMaterial({color:m,roughness:.5,metalness:m==='#8c6240'?0:.7})").replace("new THREE.MeshLambertMaterial({color:c})","new THREE.MeshStandardMaterial({color:c,roughness:.6})")
s=s.replace("c,cam.position);grass.update","c,cam.position,draw);grass.update").replace("if(draw)R.render(scene,cam)}","if(draw)drawFrame(dt)}")
s=s.replace("function size(){R.setSize(innerWidth,innerHeight,false);","function size(){R.setSize(innerWidth,innerHeight,false);if(gfx.post)post.size(innerWidth,innerHeight,pr);")
s=s.replace("let pr=1.5,ft=16,ftN=0;","""let post,mirror;const gfx={post:true,mirror:true},lastC=V(),foc=V();
function drawFrame(dt){const cp=cam.position,H=innerHeight*pr;parts.u.uLt.value.copy(SKYU.uKey.value).multiplyScalar(.75).add(SKYU.uAmb.value);parts.flush();mot.uC.value.copy(cp);mot.uN.value=night;mot.uP.value=H/820;const land=at(cp.x,cp.z);mot.uG.value=clamp((land-1.6)*.8)*clamp((60-land)/10)*(1-smooth(6,16,cp.y-land));
  R.toneMappingExposure=sky.ex*.6;scene.fog.density=gfx.post?0:.003;sea.u.uFog.value=gfx.post?0:.0026;
  const mo=gfx.mirror&&cp.y>.05&&cp.y<45&&Math.hypot(cp.x,cp.z)>105;sea.u.uMO.value=mo?1:0;if(mo){sea.mesh.visible=false;mirror.render(R,scene,cam,[sea.bed,sky.dome,grass.mesh,mot.mesh,ghost],innerWidth*pr,innerHeight*pr);sea.mesh.visible=true;sea.u.uMir.value=mirror.t.texture;sea.u.uMM.value.copy(mirror.m)}
  if(!gfx.post){R.setRenderTarget(null);R.render(scene,cam);return}
  const cut=lastC.distanceTo(cp)>4;lastC.copy(cp);const f=driving?truck.g.position:player.vis;foc.copy(f);foc.y+=.9;const sp=driving?clamp(Math.abs(truck.fwd)/14):0;post.u.ex.value=sky.ex;
  post.render(scene,cam,{cut,blur:(state==='create'||cine?0:lerp(.35,1.15,sp))*clamp((1/60)/Math.max(dt,.004),.3,1.3),focus:foc,fr:driving?3.6:1.9,fog:.0021})}
let pr=1.5,ft=16,ftN=0;""")
s=s.replace("Math.min(d,1.5);R.setPixelRatio(pr);","Math.min(d,1.4);gfx.post=gfx.mirror=S.q!=='low';R.setPixelRatio(pr);")
s=s.replace("Math.min(devicePixelRatio||1,1.75)","Math.min(devicePixelRatio||1,1.6)").replace("if(ft>21&&pr>.8){","if(ft>21&&pr<=1&&gfx.mirror){gfx.mirror=false}else if(ft>21&&pr>.8){")
# lo que flota sigue las olas
s=s.replace("r.position.y+=.025;","r.position.y+=.025+(player.swim?W.waveH(pp.x,pp.z,T):0);").replace("if(t.y<.1){const u=clamp((.15-t.y)*2.2);","const wl=t.y<.8?W.waveH(t.x,t.z,T):0;if(t.y<.1+wl){const u=clamp((.15+wl-t.y)*2.2);").replace("sw?-.42:y","sw?-.42+W.waveH(q.x,q.z,T):y").replace("+.3,.28);if(cam","+.3,at(cam.position.x,cam.position.z)<0?.28+W.waveH(cam.position.x,cam.position.z,T):.28);if(cam")
# 6. mas particulas; 7. luces que brillan de verdad
s=s.replace("Math.random()<dt*34)puff(CAMP.x,CAMP.y+.3,CAMP.z,{c:['#ffe08a','#ffab3c','#ff6a22','#ff8a2a'],w:.42,sp:.35,up:1.7,l:.62,s:.15});if(Math.random()<dt*5)puff(CAMP.x,CAMP.y+1.3,CAMP.z,{c:['#8d8a86','#6f6c69'],w:.2,sp:.3,up:1.1,l:2.4,s:.07,gr:1.3})",
"near(cam.position,CAMP.x,CAMP.z)<120){for(let i=0;i<3;i++)if(Math.random()<dt*26)puff(CAMP.x,CAMP.y+.22,CAMP.z,{c:['#ffb040','#ff7a1c','#ff4a0c','#ff8a2a'],w:.4,sp:.3,up:1.5,l:.6,s:.13,e:2.2-1.1*(1-night)*.3});if(Math.random()<dt*9)puff(CAMP.x,CAMP.y+.5,CAMP.z,{c:['#ff8a2a','#ffc04a'],w:.35,sp:1.1,up:2.4,l:1.9,s:.012,e:5});if(Math.random()<dt*8)puff(CAMP.x,CAMP.y+1.2,CAMP.z,{c:['#77746f','#5a5754'],w:.2,sp:.25,up:1.15,l:3.6,s:.13,gr:3})}")
s=s.replace("Math.random()<dt*22){const q=truck.local(Math.random()<.5?.8:-.8,.15,-1.7);puff(q.x,q.y,q.z,{c:['#c9ad7c','#a98c60'],sp:1,up:.6,l:1.1,s:.13,gr:1.6})}","Math.random()<dt*70){const q=truck.local(Math.random()<.5?.8:-.8,.15,-1.7);puff(q.x,q.y,q.z,{c:['#b39a70','#94794f'],sp:1.2,up:.7,l:1.7,s:.16,gr:3.2})}\n  if(driving&&truck.p1.y<.55&&Math.abs(truck.fwd)>2)for(let i=0;i<3;i++){const q=truck.local(i%2?.95:-.95,.1,1.4);puff(q.x,.1,q.z,{c:['#dff2f5','#bfe0e6'],sp:3,up:2.4,g:9,l:.7,s:.09});puff(q.x,.15,q.z,{c:['#dff2f5'],sp:1.4,up:1,g:3,l:.6,s:.12,gr:1.8})}")
s=s.replace("l:.4,s:.05})}","l:.55,s:.05,gr:1.6})}").replace("Math.random()<dt*8)puff(pp.x,-.02,pp.z,{c:['#eafcff'],sp:1.2,up:.8,g:4,l:.5,s:.07})","Math.random()<dt*30)puff(pp.x,.02+W.waveH(pp.x,pp.z,T),pp.z,{c:['#eafcff'],w:.7,sp:1.4,up:1,g:6,l:.5,s:.045})")
s=s.replace("map:glow(),transparent","map:glow(),color:new THREE.Color(2.4,2.1,1.8),transparent")
open('src/main.js','w').write(s)
sub('src/truck.js',[("emissiveIntensity=I?1.6:.25","emissiveIntensity=I?7:.2;mat('red').emissiveIntensity=I?2.6:.3")])
s=open('src/fx.js').read()
s=s.replace("SI=17","SI=7").replace("c.up.set(up.x,-up.y,up.z).negate();","").replace("m.frustumCulled=false;m.renderOrder=6;scene.add(m);return u}","m.frustumCulled=false;m.renderOrder=6;scene.add(m);return{...u,mesh:m}}")
s=s.replace("this.CW=2048;this.CH=512;","this.CW=3072;this.CH=640;").replace("this.N=16;","this.N=32;").replace("const int S=44","const int S=36")
s=s.replace("for(let q=0;q<3;q++)this.strip(true)}","this.k=1;this.strip(true);SKYU.uCA.value=SKYU.uCB.value=this.c[0].texture;this.k=0;this.first=true}")
open('src/fx.js','w').write(s)
