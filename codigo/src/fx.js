// Atmosfera, nubes volumetricas, particulas en GPU, reflejos y posprocesado HDR
import * as THREE from 'three';
import {clamp,lerp,smooth} from './util.js';
// las luces que no llegan a un pixel no se calculan (faros, hoguera y farol lejanos o apagados)
{const k='lights_fragment_begin',c=THREE.ShaderChunk[k],r=c.replace(/^(\s*)(RE_Direct\( directLight,)/gm,'$1if ( directLight.visible ) $2');if(r===c)console.error('luces: no se pudo optimizar');THREE.ShaderChunk[k]=r}
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const FS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);quad.frustumCulled=false;qs.add(quad);
const pass=(R,m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(qs,qc)};
const shader=(u,f,o={})=>new THREE.ShaderMaterial({uniforms:u,vertexShader:FS,fragmentShader:f,depthTest:false,depthWrite:false,toneMapped:false,...o});
const rt=(w,h,o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,depthBuffer:false,generateMipmaps:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,...o});
// ---------- 3. dispersion atmosferica (Rayleigh + Mie + ozono) ----------
const BR=[5.8e-6,13.5e-6,33.1e-6],BM=7e-6,BO=[.65e-6,1.881e-6,.085e-6],Re=6371e3,Ra=6471e3,SI=9;
const MS=[.052,.062,.078];
const hit=(oy,dy,r)=>{const b=oy*dy,c=oy*oy-r*r;return-b+Math.sqrt(Math.max(0,b*b-c))};
const dens=h=>[Math.exp(-h/8000),Math.exp(-h/1200),Math.max(0,1-Math.abs(h-25000)/15000)];
function trans(h,mu){const r=Re+h,L=hit(r,mu,Ra),n=10,s=L/n,o=[0,0,0];if(mu<0&&r*r*(1-mu*mu)<Re*Re*.99985)return[0,0,0];for(let i=0;i<n;i++){const t=(i+.5)*s,q=Math.sqrt(r*r+t*t+2*r*t*mu)-Re,d=dens(Math.max(0,q));o[0]+=d[0]*s;o[1]+=d[1]*s;o[2]+=d[2]*s}return[0,1,2].map(k=>Math.exp(-(BR[k]*o[0]+BM*1.1*o[1]+BO[k]*o[2])))}
export function skyJS(d,s,out){const mu=clamp(d.dot(s),-1,1),y=Math.max(d.y,.004),r=Re+30,L=hit(r,y,Ra),n=14,pr=.0596831*(1+mu*mu),g=.76,pm=.1193662*(1-g*g)*(1+mu*mu)/((2+g*g)*Math.pow(1+g*g-2*g*mu,1.5)),o=[0,0,0],c=[0,0,0];const ms=smooth(-.16,.5,s.y);let t0=0;for(let i=0;i<n;i++){const t1=L*((i+1)/n)**2,t=(t0+t1)/2,ds=t1-t0;t0=t1;const px=d.x*t,py=r+y*t,pz=d.z*t,l=Math.hypot(px,py,pz),h=l-Re,D=dens(h);o[0]+=D[0]*ds;o[1]+=D[1]*ds;o[2]+=D[2]*ds;const T=trans(h,(px*s.x+py*s.y+pz*s.z)/l);for(let k=0;k<3;k++){const a=Math.exp(-(BR[k]*o[0]+BM*1.1*o[1]+BO[k]*o[2]))*T[k]*ds;c[k]+=a*(BR[k]*D[0]*pr+BM*D[1]*pm)+Math.exp(-(BR[k]*o[0]+BM*1.1*o[1]+BO[k]*o[2])*.8)*ds*(BR[k]*D[0]+BM*D[1])*MS[k]*ms}}return out.setRGB(c[0]*SI,c[1]*SI,c[2]*SI)}
const SCAT=`const vec3 BR=vec3(5.8e-6,13.5e-6,33.1e-6),BO=vec3(.65e-6,1.881e-6,.085e-6);const float BM=7e-6,Re=6371e3,Ra=6471e3;
float hs(float r,float mu,float R){float b=r*mu;return -b+sqrt(max(0.,b*b-(r*r-R*R)));}vec3 dn(float h){return vec3(exp(-h/8000.),exp(-h/1200.),max(0.,1.-abs(h-25000.)/15000.));}
vec3 ext(vec3 o){return exp(-(BR*o.x+BM*1.1*o.y+BO*o.z));}
vec3 tr(float h,float mu){float r=Re+h;if(mu<0.&&r*r*(1.-mu*mu)<Re*Re*.99985)return vec3(0.);float s=hs(r,mu,Ra)/7.;vec3 o=vec3(0.);for(int i=0;i<7;i++){float t=(float(i)+.5)*s;o+=dn(max(0.,sqrt(r*r+t*t+2.*r*t*mu)-Re))*s;}return ext(o);}
vec3 scat(vec3 d,vec3 s){d.y=max(d.y,.004);d=normalize(d);float mu=dot(d,s),r=Re+30.,L=hs(r,d.y,Ra),g=.76,pr=.0596831*(1.+mu*mu),pm=.1193662*(1.-g*g)*(1.+mu*mu)/((2.+g*g)*pow(1.+g*g-2.*g*mu,1.5)),t0=0.;vec3 o=vec3(0.),c=vec3(0.);for(int i=0;i<16;i++){float t1=L*pow(float(i+1)/16.,2.),t=(t0+t1)*.5,ds=t1-t0;t0=t1;vec3 p=vec3(0.,r,0.)+d*t;float l=length(p),h=l-Re;vec3 D=dn(h);o+=D*ds;c+=ext(o)*tr(h,dot(p,s)/l)*(BR*D.x*pr+BM*D.y*pm)*ds+ext(o*.8)*ds*(BR*D.x+BM*D.y)*vec3(.052,.062,.078)*smoothstep(-.16,.5,s.y);}return c*${SI}.;}`;
// funciones comunes: cualquier material puede preguntar de que color es el cielo en una direccion
export const SKYU={uLut:{value:null},uCA:{value:null},uCB:{value:null},uMix:{value:0},uSunD:{value:V(0,1,0)},uMoonD:{value:V(0,-1,0)},uKey:{value:new THREE.Color()},uAmb:{value:new THREE.Color()},uNight:{value:0},uTime:{value:0},uTrue:{value:V(0,1,0)}};
export const SKYG=`uniform sampler2D uLut,uCA,uCB;uniform float uMix,uNight,uTime;uniform vec3 uSunD,uMoonD,uKey,uAmb,uTrue;
vec2 dirUv(vec3 d){float e=asin(clamp(d.y,0.,1.))/1.5707963;return vec2(atan(d.z,d.x)/6.2831853+.5,sqrt(e));}
vec4 smp(sampler2D t,vec3 d){vec2 u=dirUv(d);return textureLod(t,u,0.);}
vec3 skyBase(vec3 d){d.y=max(d.y,.0);d=normalize(d);vec3 c=smp(uLut,d).rgb;return c+uNight*mix(vec3(.022,.034,.072),vec3(.006,.011,.030),sqrt(d.y));}
vec3 skyFull(vec3 d){d.y=abs(d.y);vec3 c=skyBase(d);vec4 k=mix(smp(uCA,d),smp(uCB,d),uMix);vec3 cl=uKey*k.r+uAmb*k.g;float hz=exp(-max(d.y,0.)*13.);cl=mix(cl,c,hz*.85);return c*(1.-k.a)+cl*k.a;}
`;
const NOISE3=()=>{const n=64,d=new Uint8Array(n*n*n*2);const H=(x,y,z)=>{let h=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(z,2147483647)|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296};
  const worley=c=>{const P=new Float32Array(c*c*c*3);for(let i=0,k=0;k<c;k++)for(let j=0;j<c;j++)for(let m=0;m<c;m++,i+=3){P[i]=m+H(m+c,j,k);P[i+1]=j+H(m,j+c*3,k);P[i+2]=k+H(m,j,k+c*7)}const o=new Float32Array(n*n*n),q=c/n;for(let z=0,i=0;z<n;z++)for(let y=0;y<n;y++)for(let x=0;x<n;x++,i++){const X=x*q,Y=y*q,Z=z*q,a=X|0,b=Y|0,e=Z|0;let m=9;for(let k=-1;k<2;k++)for(let j=-1;j<2;j++)for(let l=-1;l<2;l++){const A=a+l,B=b+j,E=e+k,wa=(A+c)%c,wb=(B+c)%c,we=(E+c)%c,t=((we*c+wb)*c+wa)*3,dx=P[t]+A-wa-X,dy=P[t+1]+B-wb-Y,dz=P[t+2]+E-we-Z,r=dx*dx+dy*dy+dz*dz;if(r<m)m=r}o[i]=1-Math.min(1,Math.sqrt(m))}return o};
  const val=c=>{const o=new Float32Array(n*n*n),q=c/n,s=t=>t*t*(3-2*t);for(let z=0,i=0;z<n;z++)for(let y=0;y<n;y++)for(let x=0;x<n;x++,i++){const X=x*q,Y=y*q,Z=z*q,a=X|0,b=Y|0,e=Z|0,f=s(X-a),g=s(Y-b),h=s(Z-e),G=(l,j,k)=>H((a+l)%c+91,(b+j)%c+17,(e+k)%c+53);o[i]=lerp(lerp(lerp(G(0,0,0),G(1,0,0),f),lerp(G(0,1,0),G(1,1,0),f),g),lerp(lerp(G(0,0,1),G(1,0,1),f),lerp(G(0,1,1),G(1,1,1),f),g),h)}return o};
  const a=worley(4),b=worley(8),c=worley(16),p=val(4),q=val(8);for(let i=0;i<n*n*n;i++){const pe=p[i]*.65+q[i]*.35,w=a[i]*.6+b[i]*.4;d[i*2]=clamp(pe*.55+w*.55-.05)*255;d[i*2+1]=clamp(b[i]*.6+c[i]*.4)*255}
  const t=new THREE.Data3DTexture(d,n,n,n);t.format=THREE.RGFormat;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=t.wrapR=THREE.RepeatWrapping;t.unpackAlignment=1;t.needsUpdate=true;return t};
export class Sky{
  constructor(R){this.R=R;const wrap={wrapS:THREE.RepeatWrapping};this.lut=rt(192,96,wrap);this.lm=shader({s:SKYU.uTrue},SCAT+'varying vec2 vUv;uniform vec3 s;void main(){float a=(vUv.x-.5)*6.2831853,e=vUv.y*vUv.y*1.5707963;gl_FragColor=vec4(scat(vec3(cos(a)*cos(e),sin(e),sin(a)*cos(e)),s),1.);}');
    // 5. nubes volumetricas: se recorren rayos por una capa 3D, repartido en 16 fotogramas
    this.CW=3072;this.CH=640;this.c=[0,1,2].map(()=>rt(this.CW,this.CH,wrap));this.N=64;this.W=this.c[0];this.i=0;this.k=0;this.cu={n3:{value:NOISE3()},L:{value:V(0,1,0)},t:{value:0},cov:{value:.55}};
    this.cm=shader(this.cu,`varying vec2 vUv;precision highp sampler3D;uniform sampler3D n3;uniform vec3 L;uniform float t,cov;const float Rp=900e3,B=1150.,T=1050.;
    float sph(float y,float R){float b=(Rp+2.)*y;return -b+sqrt(b*b+R*R-(Rp+2.)*(Rp+2.));}
    float den(vec3 p,bool det){float h=(length(p)-Rp-B)/T;if(h<0.||h>1.)return 0.;vec3 q=p+vec3(t*9.,0.,t*4.);q.y-=Rp;float w=texture(n3,vec3(q.xz/17000.,.37)).r,c=cov+(w-.5)*1.15;float b=texture(n3,q/vec3(5200.,3900.,5200.)).r;float g=smoothstep(0.,.14,h)*smoothstep(1.,.35,h);float d=b*g-(1.-c)*.86;if(d<=0.)return 0.;if(det){float e=texture(n3,q/820.).g*.65+texture(n3,q/310.).g*.35;d-=(1.-e)*.17*(1.-d);}return clamp(d*3.4,0.,1.);}
    float hg(float m,float g){return .0795775*(1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
    void main(){float a=(vUv.x-.5)*6.2831853,e=vUv.y*vUv.y*1.5707963;vec3 d=vec3(cos(a)*cos(e),sin(e),sin(a)*cos(e));if(d.y<.012){gl_FragColor=vec4(0.);return;}
     float t0=sph(d.y,Rp+B),t1=sph(d.y,Rp+B+T);t1=min(t1,t0+9000.);const int S=36;float ds=(t1-t0)/float(S);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float mu=dot(d,L);float ph=mix(hg(mu,.72),hg(mu,-.18),.45)*9.+.18;float Tr=1.,s=0.,am=0.;vec3 o=vec3(0.,Rp+2.,0.);
     for(int i=0;i<S;i++){vec3 p=o+d*(t0+(float(i)+j)*ds);float dd=den(p,true);if(dd>.002){float od=0.,st=55.;vec3 q=p;for(int k=0;k<5;k++){q+=L*st;od+=den(q,k<2)*st;st*=1.7;}float x=dd*.0115*ds;float Ts=exp(-x);float lt=(exp(-od*.0095)+.32*exp(-od*.0024))*(1.-.65*exp(-dd*7.));float h=(length(p)-Rp-B)/T;s+=Tr*(1.-Ts)*lt*ph;am+=Tr*(1.-Ts)*mix(.42,1.,h);Tr*=Ts;if(Tr<.02)break;}}
     float al=1.-Tr;gl_FragColor=al>.001?vec4(s/al,am/al,0.,al*smoothstep(.012,.05,d.y)):vec4(0.);}`);
    this.dome=new THREE.Mesh(new THREE.SphereGeometry(1500,48,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:SKYU,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:SKYG+`varying vec3 d;float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
     void main(){vec3 n=normalize(d);n.y=max(n.y,0.);vec3 c=skyBase(n);vec4 k=mix(smp(uCA,n),smp(uCB,n),uMix);
      if(uNight>.01){vec2 g=floor(n.xz/(n.y+.4)*230.);float r=hh(g);if(r>.9962)c+=vec3(.8,.9,1.)*uNight*(.35+1.3*hh(g+7.))*(.6+.4*sin(uTime*2.+r*900.))*smoothstep(0.,.2,n.y);float mo=dot(n,uMoonD);if(mo>.9993){vec2 q=floor((n.xy-uMoonD.xy)*300.);c=mix(c,vec3(1.5,1.55,1.4)*(.8+.25*hh(q)),uNight);}c+=vec3(.10,.14,.22)*pow(max(mo,0.),160.)*uNight;}
      float s=dot(n,uTrue);c+=smoothstep(.99985,.99996,s)*uKey*16.*(1.-uNight);
      vec3 cl=uKey*k.r+uAmb*k.g;cl=mix(cl,skyBase(n),exp(-n.y*13.)*.85);c=c*(1.-k.a)+cl*k.a;gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
     }`}));this.dome.renderOrder=-10;this.dome.frustumCulled=false;SKYU.uLut.value=this.lut.texture;SKYU.uCA.value=this.c[0].texture;SKYU.uCB.value=this.c[1].texture;
    // entorno para los materiales PBR
    this.pm=new THREE.PMREMGenerator(R);this.es=new THREE.Scene();const em=new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:SKYU,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:SKYG+'varying vec3 d;void main(){vec3 n=normalize(d);vec3 c=skyFull(vec3(n.x,max(n.y,0.),n.z));if(n.y<0.)c=mix(c,(uAmb*.45+uKey*.12)*vec3(.62,.55,.42),smoothstep(0.,-.25,n.y));gl_FragColor=vec4(min(c,vec3(6.)),1.);}'});this.es.add(new THREE.Mesh(new THREE.SphereGeometry(10,24,16),em));this.eh=-99}
  // A y B se funden en pantalla mientras se escribe W por tiras
  strip(){const w=this.CW/this.N,t=this.W;if(this.i===0){this.cu.L.value.copy(SKYU.uSunD.value);this.cu.t.value=SKYU.uTime.value+this.off}t.scissorTest=true;t.scissor.set(this.i*w,0,w,this.CH);pass(this.R,this.cm,t);this.i++;SKYU.uMix.value=this.i/this.N;if(this.i>=this.N)this.turn(this.B)}
  turn(a){this.i=0;this.A=a;this.B=this.W;if(!a)this.A=this.B;this.W=this.c.find(q=>q!==this.A&&q!==this.B);SKYU.uCA.value=this.A.texture;SKYU.uCB.value=this.B.texture;SKYU.uMix.value=0}
  off=0;
  update(h,scene,force){const R=this.R,p=R.getRenderTarget();if(force||(this.lq=(this.lq||0)+1)%6===0)pass(R,this.lm,this.lut);const ac=R.autoClear;R.autoClear=false;if(force){this.off=h*140;this.i=0;this.cu.L.value.copy(SKYU.uSunD.value);this.cu.t.value=SKYU.uTime.value+this.off;this.W.scissorTest=false;pass(R,this.cm,this.W);this.turn(null)}else this.strip();R.autoClear=ac;
    if(force||Math.abs(h-this.eh)>.2){this.eh=h;const o=this.env;this.env=this.pm.fromScene(this.es,0,.1,30);scene.environment=this.env.texture;o?.dispose()}R.setRenderTarget(p)}
}
export {trans};
// ---------- 6. particulas en la GPU ----------
export class Particles{
  constructor(scene,n=4096){this.n=n;this.i=0;const g=new THREE.InstancedBufferGeometry(),q=new THREE.PlaneGeometry(1,1);g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('uv',q.attributes.uv);const A=(k,s)=>{const a=new THREE.InstancedBufferAttribute(new Float32Array(n*s),s);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,a);return a};this.a={p:A('aP',4),v:A('aV',4),c:A('aC',4),k:A('aK',4)};this.a.p.array.fill(-1e4);g.instanceCount=n;
    this.u={uT:{value:0},uW:{value:V(.35,0,.2)},uLt:{value:new THREE.Color(1,1,1)}};
    // aP: posicion+nacimiento, aV: velocidad+vida, aC: color+brillo, aK: tamano, crecimiento, gravedad, suavidad
    const m=new THREE.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,vertexShader:`attribute vec4 aP,aV,aC,aK;uniform float uT;uniform vec3 uW;varying vec4 vC;varying vec2 vU;varying float vS,vE;void main(){float a=uT-aP.w,l=a/aV.w;vU=uv;vS=aK.w;vE=aC.w;if(l<0.||l>1.){gl_Position=vec4(2.,2.,2.,1.);return;}vec3 p=aP.xyz+aV.xyz*(1.-exp(-a*1.2))/1.2;p.y-=.5*aK.z*a*a;p+=uW*a*a*aK.w*.35;float sd=fract(aP.w*91.7+aP.x*7.3);p.xz+=vec2(sin(uT*3.+sd*40.),cos(uT*2.6+sd*31.))*.07*a*aK.w;float s=aK.x*(1.+aK.y*l)*smoothstep(0.,.08,l);float r=sd*6.28+a*aK.w*(sd-.5)*2.;vec4 mv=viewMatrix*vec4(p,1.);vec2 q=mat2(cos(r),sin(r),-sin(r),cos(r))*position.xy;mv.xy+=q*s;vC=vec4(aC.rgb,(1.-l)*(1.-l*.4));if(aK.w<.5)vC.a=1.-smoothstep(.75,1.,l);gl_Position=projectionMatrix*mv;}`,
     fragmentShader:`uniform vec3 uLt;varying vec4 vC;varying vec2 vU;varying float vS,vE;void main(){vec2 u=vU;if(vS>.5)u=(floor(u*9.)+.5)/9.;float d=length(u-.5)*2.;float a=vC.a*(vS>.5?smoothstep(1.,.15,d)*.62:1.);if(a<.01)discard;vec3 c=vC.rgb*(vE>0.?vec3(vE):uLt);gl_FragColor=vec4(c*a,vE>0.?a*.25:a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
     }`});this.m=new THREE.Mesh(g,m);this.m.frustumCulled=false;this.m.renderOrder=5;scene.add(this.m);this.d0=-1;this.col=new THREE.Color()}
  add(x,y,z,vx,vy,vz,life,c,glow,size,grow,grav,soft){const i=this.i;this.i=(i+1)%this.n;const a=this.a;a.p.setXYZW(i,x,y,z,this.u.uT.value);a.v.setXYZW(i,vx,vy,vz,life);this.col.set(c);a.c.setXYZW(i,this.col.r,this.col.g,this.col.b,glow);a.k.setXYZW(i,size,grow,grav,soft);if(this.d0<0)this.d0=i;this.dn=(this.dn||0)+1}
  flush(){if(this.d0<0)return;for(const k in this.a){const a=this.a[k],s=a.itemSize;a.clearUpdateRanges();if(this.d0+this.dn<=this.n)a.addUpdateRange(this.d0*s,this.dn*s);a.needsUpdate=true}this.d0=-1;this.dn=0}
}
// Bichos de luz de noche y polen de dia: todo el movimiento lo calcula la GPU
export function motes(scene,n=420){const g=new THREE.BufferGeometry(),p=new Float32Array(n*3);for(let i=0;i<p.length;i++)p[i]=Math.random();g.setAttribute('position',new THREE.BufferAttribute(p,3));const u={uT:{value:0},uN:{value:0},uG:{value:0},uC:{value:V()},uP:{value:1},uK:SKYU.uKey};const m=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`uniform float uT,uN,uP,uG;uniform vec3 uC;varying float a;void main(){vec3 s=position,q=s*vec3(44.,5.,44.)+vec3(sin(uT*.3+s.z*60.)*2.,sin(uT*.7+s.x*50.)*.7,cos(uT*.26+s.y*70.)*2.);vec3 b=vec3(uC.x-22.,0.,uC.z-22.);q.xz=mod(q.xz-b.xz,44.)+b.xz;q.y+=uC.y-.6;vec4 v=viewMatrix*vec4(q,1.);float bl=pow(max(0.,sin(uT*1.6+s.x*90.)),6.);a=mix(.11,bl,uN)*uG*smoothstep(22.,14.,-v.z)*smoothstep(.6,2.,-v.z);gl_PointSize=uP*mix(16.,38.,uN)/max(1.,-v.z);gl_Position=projectionMatrix*v;}`,fragmentShader:`varying float a;uniform float uN;uniform vec3 uK;void main(){float d=length(gl_PointCoord-.5)*2.;float k=smoothstep(1.,0.,d);gl_FragColor=vec4(mix(uK*.6,vec3(2.6,3.6,.7),uN)*k*a,1.);}`}));m.frustumCulled=false;m.renderOrder=6;scene.add(m);return{...u,mesh:m}}
// ---------- 7 y 8. HDR, resplandor, niebla aerea y desenfoque de movimiento ----------
export class Post{
  constructor(R){this.R=R;this.b=[];for(let i=0;i<6;i++)this.b.push([rt(4,4),rt(4,4)]);this.on=true;this.pv=new THREE.Matrix4();this.iv=new THREE.Matrix4();
    const TAP='vec3 s(vec2 o){return texture2D(t,vUv+o*px).rgb;}',TA='vec3 s(vec2 o){vec4 c=texture2D(t,vUv+o*px);return c.rgb*clamp(c.a,0.,1.);}';
    this.pre=shader({t:{value:null},px:{value:new THREE.Vector2()}},`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;${TA}vec3 k(vec3 c){float l=max(c.r,max(c.g,c.b));return c/(1.+l*.12);}void main(){vec3 c=(k(s(vec2(-1,-1)))+k(s(vec2(1,-1)))+k(s(vec2(-1,1)))+k(s(vec2(1,1))))*.25;float l=max(c.r,max(c.g,c.b));c*=smoothstep(.95,2.2,l);gl_FragColor=vec4(min(c,vec3(8.)),1.);}`);
    this.dn=shader({t:{value:null},px:{value:new THREE.Vector2()}},`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;${TAP}void main(){gl_FragColor=vec4(s(vec2(0))*.25+(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.125+(s(vec2(-2,0))+s(vec2(2,0))+s(vec2(0,-2))+s(vec2(0,2)))*.0625,1.);}`);
    this.up=shader({t:{value:null},b:{value:null},px:{value:new THREE.Vector2()}},`varying vec2 vUv;uniform sampler2D t,b;uniform vec2 px;${TAP}void main(){vec3 c=s(vec2(0))*4.+(s(vec2(-1,0))+s(vec2(1,0))+s(vec2(0,-1))+s(vec2(0,1)))*2.+s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1));gl_FragColor=vec4(texture2D(b,vUv).rgb+c/16.*.95,1.);}`);
    this.u={...SKYU,t:{value:null},dp:{value:null},bl:{value:null},iv:{value:this.iv},pv:{value:this.pv},cp:{value:V()},fog:{value:.0021},mb:{value:0},fo:{value:V()},fr:{value:2},ex:{value:1},fade:{value:1},bs:{value:.16}};
    // luz entre las hojas y sombra de contacto: una sola pasada a media resolucion
    this.ax=rt(4,4);const nz=new Uint8Array(32*32);for(let i=0;i<nz.length;i++)nz[i]=Math.random()*255;const nt=new THREE.DataTexture(nz,32,32,THREE.RedFormat);nt.wrapS=nt.wrapT=THREE.RepeatWrapping;nt.minFilter=nt.magFilter=THREE.LinearFilter;nt.unpackAlignment=1;nt.needsUpdate=true;
    Object.assign(this.u,{axt:{value:this.ax.texture},nt:{value:nt},ss:{value:V()},px:{value:new THREE.Vector2()},ao:{value:1},pj:{value:1},pm:{value:new THREE.Vector4()},nf:{value:new THREE.Vector2()}});
    this.aux=shader(this.u,`varying vec2 vUv;uniform sampler2D t,dp;uniform vec4 pm;uniform vec3 ss;uniform float pj;uniform vec2 px,nf;
     vec3 wp(vec2 u){u=(floor(u/px+.01)+.5)*px;float z=nf.x*nf.y/(nf.y-texture2D(dp,u).r*(nf.y-nf.x));return vec3((u*2.-1.+pm.zw)/pm.xy,-1.)*z;}
     void main(){float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));vec3 w=wp(vUv);float L=length(w),o=0.;
      if(L<70.){vec3 n=normalize(cross(dFdx(w),dFdy(w)));if(dot(n,w)>0.)n=-n;float r=min(.75/L*pj,.12);for(int i=0;i<7;i++){float a=(float(i)+j)*2.399,q=(float(i)+.5+j*.5)/7.5;vec3 v=wp(vUv+vec2(cos(a)*px.x/px.y,sin(a))*r*q)-w;float d=dot(v,v);o+=max(0.,dot(v,n)-.018-.006*L)/(d+.03)*step(d,2.2);}o=min(1.,o*.17)*(1.-smoothstep(40.,70.,L));}
      float g=0.;if(ss.z>.001){vec2 s=(ss.xy-vUv)*.85/11.,u=vUv+s*j;for(int i=0;i<11;i++){if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)g+=step(.99999,texture2D(dp,u).r)*min(dot(texture2D(t,u).rgb,vec3(.33)),2.5);u+=s;}vec2 e=(vUv-ss.xy)*vec2(px.y/px.x,1.);g*=ss.z/11.*exp(-dot(e,e)*2.6);}
      gl_FragColor=vec4(1.-o,g,0.,1.);}`);
    this.fin=shader(this.u,SKYG+`varying vec2 vUv;uniform sampler2D t,dp,bl,axt,nt;uniform vec2 px;uniform float ao;uniform mat4 iv,pv;uniform vec3 cp,fo;uniform float fog,mb,fr,ex,bs;
     vec3 wp(vec2 u,float z){vec4 p=iv*vec4(vec3(u,z)*2.-1.,1.);return p.xyz/p.w;}
     vec3 aces(vec3 v){v*=ex;const mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);v=A*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(B*v,0.,1.);}
     void main(){float z=texture2D(dp,vUv).r;vec3 w=wp(vUv,z);vec3 c=texture2D(t,vUv).rgb;
      {vec3 a=texture2D(t,vUv+vec2(px.x,0.)).rgb,b=texture2D(t,vUv-vec2(px.x,0.)).rgb,e=texture2D(t,vUv+vec2(0.,px.y)).rgb,g=texture2D(t,vUv-vec2(0.,px.y)).rgb;c=clamp(c+(c*4.-a-b-e-g)*.11,min(c,min(min(a,b),min(e,g))),max(c,max(max(a,b),max(e,g))));}
      vec3 d=w-cp;float L=length(d);d/=L;
      if(mb>.001){vec4 q=pv*vec4(w,1.);vec2 v=(vUv-(q.xy/q.w*.5+.5))*mb;float m=length(v);v*=min(1.,.045/max(m,1e-5));v*=smoothstep(fr*.75,fr*1.5,distance(w,fo));if(length(v)>.0006){float n=1.,j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5;for(int i=1;i<9;i++){vec2 u=vUv-v*(float(i)+j)/8.;float zz=texture2D(dp,u).r;float k=step(fr,distance(wp(u,zz),fo));c+=texture2D(t,u).rgb*k;n+=k;}c/=n;}}
      vec2 ax=vec2(1.,0.);if(ao>.5){vec2 q=px*1.5;ax=(texture2D(axt,vUv+q).rg+texture2D(axt,vUv-q).rg+texture2D(axt,vUv+vec2(q.x,-q.y)).rg+texture2D(axt,vUv+vec2(-q.x,q.y)).rg)*.25;}
      if(z<.99999){c*=mix(ax.x,1.,smoothstep(.8,2.5,max(c.r,c.g)));
       vec2 q=(w.xz+uSunD.xz/max(uSunD.y,.2)*(60.-w.y)*.6+uTime*vec2(5.,2.2))/1400.;float cs=texture2D(nt,q).r*.6+texture2D(nt,q.yx*2.3+.37).r*.4;c*=1.-.27*smoothstep(.47,.66,cs)*(1.-uNight)*smoothstep(.1,.3,uSunD.y);}
      if(z<.99999){float H=22.,a=fog*exp(-max(cp.y,0.)/H/3.),y=d.y/H/3.;float od=a*(abs(y*L)>.001?(1.-exp(-L*y))/y:L);od+=pow(L/1500.,3.);float T=exp(-od);vec3 sd=normalize(vec3(d.x,max(d.y,.015),d.z));vec3 in_=skyBase(sd);float mu=max(dot(d,uSunD),0.);in_+=uKey*(.035*pow(mu,5.)+.05*pow(mu,40.));c=c*exp(-od*vec3(.85,1.,1.25))+in_*(1.-T);}
      c+=texture2D(bl,vUv).rgb*bs+uKey*ax.y*.11;c=aces(c);c=pow(c,vec3(1./2.2));float g=dot(c,vec3(.3,.59,.11));c=mix(vec3(g),c,1.16);c=mix(c,c*c*(3.-2.*c),.22);vec2 e=vUv-.5;c*=1.-dot(e,e)*.34;c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;gl_FragColor=vec4(c,1.);}`)}
  size(w,h,pr){w=Math.max(2,w*pr|0);h=Math.max(2,h*pr|0);if(this.w===w&&this.h===h)return;this.w=w;this.h=h;this.t?.depthTexture?.dispose();this.t?.dispose();this.t=rt(w,h,{depthBuffer:true,samples:4});this.ax.setSize(Math.max(2,w>>1),Math.max(2,h>>1));this.u.px.value.set(1/w,1/h);this.t.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);this.b.forEach((p,i)=>{const a=Math.max(2,w>>i+1),b=Math.max(2,h>>i+1);p[0].setSize(a,b);p[1].setSize(a,b)})}
  render(scene,cam,o){const R=this.R,u=this.u;R.setRenderTarget(this.t);R.clear();R.render(scene,cam);const px=(m,t)=>m.uniforms.px.value.set(1/t.width,1/t.height);
    this.pre.uniforms.t.value=this.t.texture;px(this.pre,this.t);pass(R,this.pre,this.b[0][0]);for(let i=1;i<6;i++){this.dn.uniforms.t.value=this.b[i-1][0].texture;px(this.dn,this.b[i-1][0]);pass(R,this.dn,this.b[i][0])}
    let p=this.b[5][0];for(let i=4;i>=0;i--){this.up.uniforms.t.value=p.texture;this.up.uniforms.b.value=this.b[i][0].texture;px(this.up,p);pass(R,this.up,this.b[i][1]);p=this.b[i][1]}
    u.t.value=this.t.texture;u.dp.value=this.t.depthTexture;u.bl.value=p.texture;const vp=new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);this.iv.copy(vp).invert();if(!this.had||o.cut)this.pv.copy(vp);u.cp.value.copy(cam.position);u.mb.value=o.blur;u.fo.value.copy(o.focus);u.fr.value=o.fr;u.fog.value=o.fog;u.ao.value=o.aux?1:0;
    if(o.aux){const s=V().copy(cam.position).addScaledVector(SKYU.uTrue.value,1000),k=V(0,0,-1).applyQuaternion(cam.quaternion).dot(SKYU.uTrue.value);s.project(cam);u.ss.value.set(s.x*.5+.5,s.y*.5+.5,smooth(.25,.7,k)*(1-SKYU.uNight.value)*smooth(-.02,.06,SKYU.uTrue.value.y));const E=cam.projectionMatrix.elements;u.pj.value=E[5]*.5;u.pm.value.set(E[0],E[5],E[8],E[9]);u.nf.value.set(cam.near,cam.far);pass(R,this.aux,this.ax)}
    pass(R,this.fin,null);this.pv.copy(vp);this.had=true}
}
// ---------- 4. reflejo plano para el mar ----------
export class Mirror{
  constructor(){this.t=rt(4,4,{depthBuffer:true});this.c=new THREE.PerspectiveCamera();this.m=new THREE.Matrix4()}
  render(R,scene,cam,hide,w,h){this.t.setSize(Math.max(2,w*.5|0),Math.max(2,h*.5|0));const c=this.c,p=cam.position,f=V(0,0,-1).applyQuaternion(cam.quaternion),up=V(0,1,0).applyQuaternion(cam.quaternion);c.position.set(p.x,-p.y,p.z);c.up.set(up.x,-up.y,up.z);c.lookAt(p.x+f.x,-p.y-f.y,p.z+f.z);c.near=cam.near;c.far=cam.far;c.updateMatrixWorld();c.projectionMatrix.copy(cam.projectionMatrix);this.m.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    // recorte oblicuo a ras del agua
    const pl=new THREE.Plane(V(0,1,0),.06).applyMatrix4(c.matrixWorldInverse),k=new THREE.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),P=c.projectionMatrix,e=P.elements,q=new THREE.Vector4((Math.sign(k.x)+e[8])/e[0],(Math.sign(k.y)+e[9])/e[5],-1,(1+e[10])/e[14]);k.multiplyScalar(2/k.dot(q));e[2]=k.x;e[6]=k.y;e[10]=k.z+1;e[14]=k.w;c.projectionMatrixInverse.copy(P).invert();
    const vis=hide.map(o=>o.visible);hide.forEach(o=>o.visible=false);const au=R.shadowMap.autoUpdate,cc=new THREE.Color(),ca=R.getClearAlpha();R.getClearColor(cc);R.shadowMap.autoUpdate=false;R.setClearColor(0,0);R.setRenderTarget(this.t);R.clear();R.render(scene,c);R.setClearColor(cc,ca);R.shadowMap.autoUpdate=au;hide.forEach((o,i)=>o.visible=vis[i]);R.setRenderTarget(null)}
}
