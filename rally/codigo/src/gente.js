// Personas: cuerpo con esqueleto, ropa pintada en un lienzo, cascos y poses. Los modelos salen de gente/genera.py (base MakeHuman, CC0)
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion(),B={},TX={},cl=(x,a,b)=>Math.min(b,Math.max(a,x));
export function traeGente(s){return B[s]||(B[s]=fetch('gente/'+s+'.bin').then(r=>{if(!r.ok)throw new Error('gente');return r.arrayBuffer()}).then(ab=>{const n=new DataView(ab).getUint32(0,true),J=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,4,n))),o=4+n,G={};
  for(const p of J.pz){const g=new THREE.BufferGeometry(),v=p.v,at=(T,k,of,q)=>{const a=new T(ab,o+of,v*k);if(!q)return a;return Float32Array.from(a,x=>x*q)},P4=at(Int16Array,4,p.p),N4=at(Int8Array,4,p.nn),P=new Float32Array(v*3),N=new Float32Array(v*3),C=new Float32Array(v*3);for(let i=0;i<v;i++){for(let k=0;k<3;k++){P[i*3+k]=P4[i*4+k]/16000;N[i*3+k]=N4[i*4+k]/127;C[i*3+k]=N4[i*4+3]/127}}
    g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setAttribute('uv',new THREE.BufferAttribute(at(Uint16Array,2,p.u,2/65535),2));g.setAttribute('skinIndex',new THREE.BufferAttribute(at(Uint8Array,4,p.i).slice(),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(at(Uint8Array,4,p.w).slice(),4,true));g.setIndex(new THREE.BufferAttribute(new Uint16Array(ab,o+p.x,p.t).slice(),1));g.boundingSphere=new THREE.Sphere(V(0,0,0),1.6);G[p.n]={g,m:p.m}}
  return{J,G}}).catch(e=>{delete B[s];throw e}))}
export function foto(n,flip=true){if(TX[n])return TX[n];const t=TX[n]=new THREE.Texture();t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.flipY=flip;const i=new Image();i.onload=()=>{t.image=i;t.needsUpdate=true};i.src='gente/'+n+'.webp';return t}
// ---------- pintura del buzo. Lienzo 1024: torso al medio en u=.28, brazos en .70 y .90, piernas en .20 y .56
export const TRAJES={liso:'Liso',clasico:'Clásico a rayas',doble:'Doble banda',panel:'Paneles',moderno:'Moderno',rombos:'Damero'};
export const ROPA0={sexo:'h',piel:0,pelo:0,cPelo:'#ffffff',barba:0,traje:'clasico',c1:'#e9e2cf',c2:'#1f4fa3',c3:'#c4221c',cinto:'#e9e2cf',cascoT:'jet',cascoD:'liso',k1:'#f1f1ee',k2:'#1f4fa3',k3:'#c4221c',visera:1,pico:'#0d0e10',forro:'#8f1111',guantes:'#eceae2',botas:'#141518',pasa:'#ece9e1',nombre:'',parches:1};
function lienzo(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const F_='"Barlow Condensed",Arial';
export function pintaBuzo(k,r,J){const S=k.canvas.width,m=.52*S,[CT,CI,,AL]=J.med,ty=z=>((CT+.03-z)*.52+.01)*S,tx=e=>(.28+e*.52)*S,cintura=ty(CI);k.setTransform(1,0,0,1,0,0);k.fillStyle=r.c1;k.fillRect(0,0,S,S);
  const R=(c,x,y,w,h)=>{k.fillStyle=c;k.fillRect(x,y,w,h)},bra=[.70*S,.90*S],pie=[.20*S,.56*S],yb=.05*S,yp=.47*S,LB=.60*m,LP=.90*m,baja=y=>y<cintura;
  const tira=(xs,y0,y1,l)=>{for(const x of xs)for(const[a,b,c]of l)R(c,x+a*m,y0,(b-a)*m,y1-y0)};
  // el costado del torso esta en e = +-AL/2
  const lado=[-AL/2,AL/2];
  if(r.traje==='clasico'){const l=[[-.034,-.012,r.c2],[-.012,.012,r.c1],[.012,.034,r.c3]];tira(bra,yb-.05*S,yb+LB,l);tira(pie,yp-.05*S,yp+LP,l);tira(lado.map(tx),0,ty(CI-.12),l);for(const e of[-.115,.115])tira([tx(e)],0,cintura,[[-.016,-.004,r.c2],[.004,.016,r.c3]])}
  if(r.traje==='doble'){const l=[[-.050,-.008,r.c2],[.008,.024,r.c3]];tira(bra,yb-.05*S,yb+LB,l);tira(pie,yp-.05*S,yp+LP,l);tira(lado.map(tx),0,ty(CI-.12),l);R(r.c2,0,ty(CT-.215),.58*S,.050*m);R(r.c3,0,ty(CT-.275),.58*S,.014*m)}
  if(r.traje==='panel'){R(r.c2,0,0,.58*S,ty(CT-.135));tira(bra,yb-.05*S,yb+.17*m,[[-.3,.3,r.c2]]);tira(bra,yb+.17*m,yb+.19*m,[[-.3,.3,r.c3]]);R(r.c3,0,ty(CT-.135),.58*S,.018*m);tira(lado.map(tx),0,ty(CI-.12),[[-.062,.062,r.c2]]);tira(pie,yp-.05*S,yp+LP,[[-.062,.062,r.c2],[-.074,-.062,r.c3],[.062,.074,r.c3]])}
  if(r.traje==='moderno'){const q=(c,p)=>{k.fillStyle=c;k.beginPath();p.forEach(([e,z],i)=>k[i?'lineTo':'moveTo'](tx(e),ty(z)));k.fill()};for(const s of[-1,1]){q(r.c2,[[s*.02,CT+.03],[s*.26,CT+.03],[s*.30,CI-.02],[s*.17,CI-.02],[s*.20,CT-.20]]);q(r.c3,[[s*.02,CT+.03],[s*.20,CT-.20],[s*.17,CI-.02],[s*.155,CI-.02],[s*.183,CT-.20],[s*-.004,CT+.03]]);q(r.c2,[[s*(AL-.02),CT+.03],[s*.26,CT+.03],[s*.30,CI-.02],[s*(AL-.10),CI-.02],[s*(AL-.16),CT-.2]])}tira(bra,yb-.05*S,yb+LB,[[-.055,.055,r.c2],[.055,.068,r.c3]]);tira(bra,yb+.34*m,yb+LB,[[-.3,.3,r.c2]]);tira(pie,yp-.05*S,yp+LP,[[-.07,.05,r.c2],[.05,.062,r.c3]]);tira(pie,yp+.52*m,yp+LP,[[-.3,.3,r.c2]]);tira(pie,yp+.505*m,yp+.52*m,[[-.3,.3,r.c3]])}
  if(r.traje==='rombos'){const c=.030*m;const da=(x0,y0,n,h)=>{for(let j=0;j<h;j++)for(let i=0;i<n;i++)if((i+j)&1)R(r.c2,x0+i*c,y0+j*c,c,c)};for(const x of bra)da(x-c*1.5,yb-.05*S,3,LB/c+4|0);for(const x of pie)da(x-c*1.5,yp-.05*S,3,LP/c+4|0);R(r.c3,0,ty(CT-.24),.58*S,.022*m);da(0,ty(CT-.24)-c*2,1.1*m/c|0,2)}
  // costuras, cierre, hombreras y bolsillos
  k.lineWidth=S*.0014;const lin=(p,c='rgba(0,0,0,.38)',d)=>{k.setLineDash(d||[]);k.strokeStyle=c;k.beginPath();p.forEach(([x,y],i)=>k[i?'lineTo':'moveTo'](x,y));k.stroke();k.setLineDash([])},cos=p=>{lin(p);const q=p.map(([x,y])=>[x+S*.0035,y+S*.0025]);lin(q,'rgba(255,255,255,.22)');lin(p.map(([x,y])=>[x-S*.004,y]),'rgba(0,0,0,.22)',[S*.004,S*.0025])};
  R('rgba(0,0,0,.13)',tx(-.016),0,.032*m,ty(CI-.16));cos([[tx(.016),0],[tx(.016),ty(CI-.16)]]);cos([[tx(-.016),0],[tx(-.016),ty(CI-.16)]]);lin([[tx(0),0],[tx(0),ty(CI-.16)]],'rgba(40,40,44,.9)',[S*.0022,S*.0018]);
  for(const e of lado)cos([[tx(e),ty(CT-.2)],[tx(e),ty(CI-.1)]]);for(const s of[-1,1]){k.strokeStyle='rgba(0,0,0,.35)';k.strokeRect(tx(s*.105)-.050*m,ty(CI-.085),.10*m,.010*m)}
  for(const x of bra){cos([[x-.12*m,yb+.015*m],[x+.12*m,yb+.015*m]]);for(let i=0;i<4;i++)lin([[x-.12*m,yb+(.26+i*.012)*m],[x+.12*m,yb+(.26+i*.012)*m]],'rgba(0,0,0,.14)')}
  for(const x of pie){for(let i=0;i<5;i++)lin([[x-.2*m,yp+(.385+i*.014)*m],[x+.2*m,yp+(.385+i*.014)*m]],'rgba(0,0,0,.13)')}
  for(let i=0;i<4;i++)lin([[0,ty(CI+.035+i*.013)],[tx(-.14),ty(CI+.035+i*.013)]],'rgba(0,0,0,.14)'),lin([[tx(.14),ty(CI+.035+i*.013)],[.58*S,ty(CI+.035+i*.013)]],'rgba(0,0,0,.14)');
  // parches de marcas inventadas y nombre en la espalda
  const luma=c=>{const n=parseInt(c.slice(1),16);return(n>>16)*.3+(n>>8&255)*.59+(n&255)*.11},pa=(e,z,w,h,f,t,c)=>{R(f,tx(e)-w*m/2,ty(z)-h*m/2,w*m,h*m);k.fillStyle=c;k.font=`italic 800 ${h*m*.78}px ${F_}`;k.textAlign='center';k.textBaseline='middle';k.fillText(t,tx(e),ty(z)+h*m*.05,w*m*.92)};
  if(r.parches){pa(-.085,CT-.150,.085,.026,'#f4c016','PAMPA','#111');pa(.085,CT-.150,.085,.026,'#c4221c','CÓNDOR','#fff');pa(.085,CT-.186,.075,.020,'#f1f1ee','SIERRAS','#1d3f8f');pa(-.085,CT-.186,.075,.020,'#111318','EL TANO','#fff');for(const x of bra){k.save();k.translate(x,yb+.095*m);R('#f1f1ee',-.034*m,-.013*m,.068*m,.026*m);k.fillStyle='#1d3f8f';k.font=`800 ${.022*m}px ${F_}`;k.textAlign='center';k.textBaseline='middle';k.fillText('RALLY',0,.001*m);k.restore()}}
  if(r.nombre)for(const s of[-1,1]){k.fillStyle=luma(r.traje==='panel'?r.c2:r.c1)>120?'#14161a':'#f4f3ee';k.font=`800 ${.052*m}px ${F_}`;k.textAlign='center';k.textBaseline='middle';k.fillText(r.nombre.toUpperCase(),tx(s*AL),ty(CT-.17),.30*m)}
  // trama de la tela
}
export const CASCOS={liso:'Liso',franja:'Franja al medio',rayo:'Rayos',bandas:'Bandas',damero:'Damero',sol:'Sol'};
export function pintaCasco(k,r){const W=k.canvas.width,H=k.canvas.height;k.setTransform(1,0,0,1,0,0);k.fillStyle=r.k1;k.fillRect(0,0,W,H);const x=u=>u*W,y=v=>v*H,P=(c,p)=>{k.fillStyle=c;k.beginPath();p.forEach(([a,b],i)=>k[i?'lineTo':'moveTo'](x(a),y(b)));k.fill()},D=r.cascoD;
  // u=.5 es la frente, 0/1 la nuca, .25/.75 los costados; v=0 arriba
  if(D==='franja')for(const[u,w]of[[.5,.05],[0,.05],[1,.05]]){P(r.k2,[[u-w*1.5,0],[u+w*1.5,0],[u+w*.55,.5],[u+w*.5,1],[u-w*.5,1],[u-w*.55,.5]]);P(r.k3,[[u-w*.5,0],[u+w*.5,0],[u+w*.18,.5],[u+w*.16,1],[u-w*.16,1],[u-w*.18,.5]])}
  if(D==='rayo')for(const s of[0,1]){const f=u=>s?1-u:u;P(r.k2,[[f(.46),.10],[f(.30),.34],[f(.36),.36],[f(.02),.72],[f(0),.86],[f(.22),.62],[f(.17),.60],[f(.44),.24]]);P(r.k3,[[f(.40),.62],[f(.22),.70],[f(.26),.73],[f(.02),.92],[f(.0),.99],[f(.24),.86],[f(.20),.83],[f(.40),.70]])}
  if(D==='bandas'){P(r.k2,[[0,.52],[1,.52],[1,.64],[0,.64]]);P(r.k3,[[0,.66],[1,.66],[1,.70],[0,.70]]);P(r.k2,[[0,0],[1,0],[1,.13],[0,.13]]);P(r.k3,[[0,.15],[1,.15],[1,.17],[0,.17]])}
  if(D==='damero')for(let j=0;j<4;j++)for(let i=0;i<36;i++)if((i+j)&1){k.fillStyle=r.k2;k.fillRect(x(i/36),y(.40+j*.055),x(1/36)+1,y(.055)+1)}
  if(D==='sol'){for(let i=0;i<18;i++)P(i&1?r.k2:r.k3,[[i/18,0],[(i+1)/18,0],[(i+.5)/18,.42]]);P(r.k2,[[0,.80],[1,.80],[1,1],[0,1]])}
  if(r.parches){k.textAlign='center';k.textBaseline='middle';for(const u of[.22,.78]){k.fillStyle='#14161a';k.font=`italic 800 ${H*.075}px ${F_}`;k.fillText('SIERRAS',x(u),y(.745))}}
  if(r.nombre){k.fillStyle='#14161a';k.font=`700 ${H*.05}px ${F_}`;k.textAlign='center';for(const u of[.19,.81])k.fillText(r.nombre,x(u),y(.655),W*.12)}}
// ---------- persona
const m4=new THREE.Matrix4(),base=(d,k,q)=>{const x=k.clone().addScaledVector(d,-k.dot(d)).normalize(),y=d.clone().normalize(),z=x.clone().cross(y);return q.setFromRotationMatrix(m4.makeBasis(x,y,z))};
export class Persona{
  constructor(D,o={}){this.D=D;this.o=o;const J=D.J;this.g=new THREE.Group();this.n={};const bs=J.h.map(([n,p,x,y,z],i)=>{const b=new THREE.Bone();b.name=n;this.n[n]=i;const a=p<0?[0,0,0]:J.h[p].slice(2);b.position.set(x-a[0],y-a[1],z-a[2]);return b});J.h.forEach((h,i)=>h[1]<0?this.g.add(bs[i]):bs[h[1]].add(bs[i]));this.b=bs;this.g.updateMatrixWorld(true);this.sk=new THREE.Skeleton(bs,J.h.map(h=>new THREE.Matrix4().makeTranslation(-h[2],-h[3],-h[4])));
    this.r0=J.h.map(h=>V(h[2],h[3],h[4]));this.W=bs.map(()=>Q());this.P=this.r0.map(v=>v.clone());this.L=bs.map(()=>Q());this.fij=bs.map(()=>null);this.ra=V();this.mano={};for(const l of'LR'){const R=n=>this.r0[this.n[n+l]],w=R('man'),d=R('d31').clone().sub(w).normalize(),k=R('d21').clone().sub(R('d51'));k.addScaledVector(d,-k.dot(d)).normalize();const n=R('d12').clone().sub(w);n.addScaledVector(d,-n.dot(d)).addScaledVector(k,-n.dot(k)).normalize();const q=base(d,k,Q()).invert();this.mano[l]={d,k,n,q,e:d.clone().cross(n).normalize(),lar:R('d31').distanceTo(w)}}
    this.m={};this.M={};for(const n in D.G){const{g,m}=D.G[n];const s=new THREE.SkinnedMesh(g,this.mat(m,n));s.bind(this.sk,new THREE.Matrix4());s.castShadow=!this.o.post2&&!/visor/.test(m);s.receiveShadow=true;s.frustumCulled=false;this.g.add(s);this.m[n]=s}}
  mat(m,n){const id=/^pelo/.test(m)?m:m;if(this.M[id])return this.M[id];const M=(c,r,k={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,vertexColors:true,...k}),s=this.D.J===undefined?'h':this.o.sexo||'h';let x;
    if(m==='buzo'){this.cb=lienzo(1024,1024);this.tb=new THREE.CanvasTexture(this.cb);this.tb.flipY=false;this.tb.colorSpace=THREE.SRGBColorSpace;this.tb.anisotropy=8;x=M('#fff',.86,{map:this.tb,side:THREE.DoubleSide})}
    else if(m==='casco'){this.cc=lienzo(1024,512);this.tc=new THREE.CanvasTexture(this.cc);this.tc.flipY=false;this.tc.wrapS=THREE.RepeatWrapping;this.tc.colorSpace=THREE.SRGBColorSpace;this.tc.anisotropy=8;x=new THREE.MeshPhysicalMaterial({map:this.tc,roughness:.32,clearcoat:1,clearcoatRoughness:.04})}
    else if(m==='piel')x=M('#fff',.62,{map:foto('piel_'+s+'0')});else if(m==='ojos')x=M('#fff',.12,{map:foto('ojos')});else if(m==='cejas')x=M('#fff',.9,{map:foto('cejas_'+s),transparent:true,depthWrite:false});
    else if(/^pelo/.test(m))x=M('#fff',.7,{map:foto('pelo_'+PELOS[s][+m[4]]),alphaTest:.45,side:THREE.DoubleSide});
    else if(m==='visor')x=new THREE.MeshPhysicalMaterial({color:'#4a3a2c',roughness:.04,transparent:true,opacity:.24,depthWrite:false,side:THREE.DoubleSide,clearcoat:1});else if(m==='visor2')x=new THREE.MeshPhysicalMaterial({color:'#0a0b0e',roughness:.05,metalness:.6,clearcoat:1,clearcoatRoughness:.02});
    else x=M({goma:'#101113',metal:'#b9bcc0',forro:'#8f1111',pico:'#0d0e10',tela:'#ece9e1',bota:'#141518',zapa:'#2a2b2f',guante:'#eceae2',guante2:'#eceae2',cinto:'#e9e2cf'}[m]||'#888',{metal:.3,goma:.75,pico:.5,guante:.8,zapa:.7}[m]||.88,{metalness:m==='metal'?1:0,side:/tela|forro|guante2|bota|cinto/.test(m)?THREE.DoubleSide:THREE.FrontSide});
    if(this.o.luz&&x.emissive&&m!=='casco'){x.emissive.set('#fff');x.emissiveMap=x.map;if(!x.map)x.emissive.copy(x.color);x.emissiveIntensity=this.o.luz}
    if(this.o.post&&!x.transparent)x.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>\ngl_FragColor.a=0.;')};
    return this.M[id]=x}
  tinte(m,c){const x=this.M[m];if(!x)return;x.color.set(c);if(this.o.luz&&x.emissive&&!x.map)x.emissive.copy(x.color)}
  viste(r){r=this.r={...ROPA0,...r};const m=this.m,s=this.o.sexo||'h',k=JSON.stringify(r);if(k===this.ult)return;this.ult=k;pintaBuzo(this.cb.getContext('2d'),r,this.D.J);this.tb.needsUpdate=true;pintaCasco(this.cc.getContext('2d'),r);this.tc.needsUpdate=true;
    for(const[a,c]of[['cinto',r.cinto],['tela',r.pasa],['guante',r.guantes],['guante2',r.guantes],['bota',r.botas],['zapa',r.botas],['pico',r.pico],['forro',r.forro]])this.tinte(a,c);
    if(this.M.piel){this.M.piel.map=foto('piel_'+s+r.piel);if(this.M.piel.emissiveMap)this.M.piel.emissiveMap=this.M.piel.map}
    const co=r.cascoT!=='no',je=r.cascoT==='jet';for(const n in m){let v=true;if(/^jet/.test(n)||n==='correa')v=je&&(n!=='jet_p'||r.visera)&&(n!=='jet_v'||r.visera);if(/^inte/.test(n))v=r.cascoT==='inte';if(/^pelo/.test(n))v=!co&&+n[4]===r.pelo&&r.pelo>=0;if(n==='pasa')v=co;if(/^mano/.test(n))v=!r.guantes||r.guantes==='no';if(/^(guante|punio)/.test(n))v=!!r.guantes&&r.guantes!=='no';m[n].visible=v}this.vis={};for(const n in m)this.vis[n]=m[n].visible}
  cabeza(v){for(const n in this.m)if(/^(jet|inte|correa|cabeza|pasa|ojos|cejas|pelo)/.test(n))this.m[n].visible=v&&this.vis[n]}
  // ---------- pose: giros en el espacio de la persona (mira a +z, izquierda = +x)
  limpia(){this.fij.fill(null);for(const q of this.L)q.identity();this.ra.set(0,0,0)}
  loc(n,x=0,y=0,z=0){this.L[this.n[n]].setFromEuler(EU.set(x,y,z,'YXZ'))}
  calc(){const h=this.D.J.h;for(let i=0;i<h.length;i++){const p=h[i][1],w=this.W[i];if(p<0){this.P[i].copy(this.r0[i]).add(this.ra);w.identity()}else{this.P[i].copy(this.r0[i]).sub(this.r0[p]).applyQuaternion(this.W[p]).add(this.P[p]);w.copy(this.W[p])}if(this.fij[i])w.copy(this.fij[i]);else w.multiply(this.L[i])}}
  aplica(){this.calc();const h=this.D.J.h;for(let i=0;i<h.length;i++){const p=h[i][1],b=this.b[i];if(p<0){b.position.copy(this.P[i]);b.quaternion.copy(this.W[i])}else b.quaternion.copy(this.W[p]).invert().multiply(this.W[i])}}
  // dos huesos: hombro-codo-muñeca o cadera-rodilla-tobillo
  dos(a,b,c,des,pista,q3,n0){const i=this.n[a],j=this.n[b],k=this.n[c],A=this.P[i],l1=this.r0[i].distanceTo(this.r0[j]),l2=this.r0[j].distanceTo(this.r0[k]),d=des.clone().sub(A),D=cl(d.length(),Math.abs(l1-l2)+.02,l1+l2-.004);d.normalize();const co=(l1*l1+D*D-l2*l2)/(2*l1*D),h=pista.clone().addScaledVector(d,-pista.dot(d)).normalize(),E=A.clone().addScaledVector(d,l1*co).addScaledVector(h,l1*Math.sqrt(Math.max(0,1-co*co))),T=A.clone().addScaledVector(d,D),u=E.clone().sub(A).normalize(),v=T.clone().sub(E).normalize(),n=h.clone().cross(d).normalize();
    // eje de la bisagra: en reposo n0
    const r1=this.r0[j].clone().sub(this.r0[i]).normalize(),r2=this.r0[k].clone().sub(this.r0[j]).normalize(),q=base(r1,n0,Q()).invert();this.fij[i]=base(u,n,Q()).multiply(q);const qq=base(r2,n0,Q()).invert();this.fij[j]=base(v,n,Q()).multiply(qq);if(q3)this.fij[k]=q3;return{v,j}}
  brazo(l,des,qm,pista){const n0=V();const R=n=>this.r0[this.n[n+l]],u=R('ant').clone().sub(R('bra')),f=R('gir').clone().sub(R('ant'));n0.copy(f).cross(u).normalize();const e=this.dos('bra'+l,'ant'+l,'man'+l,des,pista,qm,n0),g=this.n['gir'+l],r=this.r0[this.n['man'+l]].clone().sub(this.r0[g]).normalize(),q=this.fij[e.j].clone();{const t=q.clone().slerp(qm,.55),x=r.clone().applyQuaternion(t);this.fij[g]=Q().setFromUnitVectors(x,e.v).multiply(t)}}
  // orientacion de la mano: d = hacia donde apuntan los dedos, k = hacia el indice
  qmano(l,d,k){return base(d,k,Q()).multiply(this.mano[l].q)}
  dedos(l,c,p=.5,ab=0){const e=this.mano[l].e,q=Q();for(let f=2;f<6;f++)for(let i=1;i<4;i++){const a=(Array.isArray(c)?c[f-2]:c)*[.95,1.15,.8][i-1];this.L[this.n[`d${f}${i}${l}`]].setFromAxisAngle(e,a)}const R=n=>this.r0[this.n[n+l]],t=R('d13').clone().sub(R('d11')).normalize(),x=t.clone().cross(this.mano[l].n).normalize();for(let i=1;i<4;i++)this.L[this.n[`d1${i}${l}`]].setFromAxisAngle(x,p*[.35,.6,.7][i-1])}
  fuera(){this.tb?.dispose();this.tc?.dispose();for(const k in this.M)this.M[k].dispose();this.sk.dispose();this.g.removeFromParent()}
}
const EU=new THREE.Euler();export const PELOS={h:['short01','short02','short03','short04','afro01'],m:['ponytail01','bob01','long01','short04','braid01']};
// ---------- adentro del auto
export class Tripu{
  constructor(per,o){this.p=per;this.o=o;this.t=0;this.k={x:0,z:0,y:0,mi:0,ma:0,pg:0};per.g.rotation.y=Math.PI;per.g.scale.setScalar(1/o.esc);this.ojo=V(...o.ojo);this.vol=o.vol;this.qv=o.qv;const e=per.D.J.ojo;this.e0=V(0,e[1],e[2])}
  // punto del auto -> espacio de la persona
  den(v){return v.clone().sub(this.p.g.position).applyQuaternion(QY).multiplyScalar(this.o.esc)}
  pasa(dt,c,copi){const p=this.p,k=this.k,u=1-Math.exp(-dt*7),g=c.g||V();this.t+=dt;k.x+=(cl((g.x||0)*.011,-.16,.16)-k.x)*u;k.z+=(cl((g.z||0)*.008,-.10,.10)-k.z)*u;k.y+=(cl((g.y||0)*.0016,-.02,.02)-k.y)*u;const vo=c.volv||0;k.mi+=(cl(vo*.20,-.42,.42)-k.mi)*u*.6;p.limpia();
    const re=-.20,s=copi?-1:1;p.loc('cad',re-.12,0,0);p.loc('es1',.10,0,-k.x*.3);p.loc('es2',.12-k.z*.4,0,-k.x*.4);p.loc('es3',.10-k.z*.3,0,-k.x*.3);const baja=copi?(.30+.12*Math.sin(this.t*.55))*(Math.sin(this.t*.37)>-.55?1:.1):0;k.pg+=(baja-k.pg)*u*.35;
    p.loc('cue',.02+k.pg*.4-k.z*.5,k.mi*.35*(copi?.4:1),-k.x*.7);p.loc('cab',.06+k.pg*.75-k.z*.6,k.mi*.65*(copi?.4:1),-k.x*.9+k.mi*.10);
    if(!this.fi){p.calc();const i=p.n.cab,q=this.e0.clone().sub(p.r0[i]).applyQuaternion(p.W[i]).add(p.P[i]);this.fi=1;p.g.position.copy(this.ojo).sub(q.applyQuaternion(QY).multiplyScalar(1/this.o.esc))}
    p.ra.y=k.y;p.calc();
    // piernas
    for(const l of'LR'){const x=l==='L'?1:-1,h=p.P[p.n['mus'+l]],pi=l==='R'?(c.ctl?.gas||0)*.03:(c.ctl?.freno||0)*.03,des=V(h.x+x*.035,h.y-.17,h.z+(copi?.72:.70)+pi);p.dos('mus'+l,'pan'+l,'pie'+l,des,V(x*.12,1,.2),Q().setFromEuler(EU.set(-.75+pi*3,x*.10,0,'YXZ')),V(1,0,0))}
    p.calc();
    if(!copi)this.maneja(dt,c,vo);else this.notas(dt,c);p.aplica()}
  maneja(dt,c,vo){const p=this.p,o=this.o,R=o.dig?.172:.178,cV=this.den(this.vol),E=o.esc,qW=QY.clone().multiply(this.qv),fr=x=>Math.sign(x)*(Math.abs(x)<1.75?Math.abs(x):1.75+(Math.abs(x)-1.75)*.25),th=-fr(vo);this.k.ma+=((c.ctl?.mano>.3?1:0)-this.k.ma)*(1-Math.exp(-dt*14));
    for(const l of'LR'){const i=l==='L',a0=i?Math.PI-.16:.16,a=a0+th;
      // en el plano del volante: x derecha, y arriba, z hacia el piloto
      const ro=V(Math.cos(a),Math.sin(a),0).applyQuaternion(qW),ta=V(-Math.sin(a),Math.cos(a),0).multiplyScalar(i?-1:1).applyQuaternion(qW),ej=V(0,0,1).applyQuaternion(qW);
      const G=cV.clone().addScaledVector(ro,R*E),d=ej.clone().multiplyScalar(-.90).addScaledVector(ro,-.22).addScaledVector(ta,.26).normalize();let qm=p.qmano(l,d,ta.clone()),cu=1.15;const pn=p.mano[l].n.clone().applyQuaternion(qm);let W=G.clone().addScaledVector(pn,-.033).addScaledVector(d,-p.mano[l].lar*.66).addScaledVector(ta,-.012);
      if(!i&&this.k.ma>.01&&o.fmano){const F=this.den(o.fmano),q2=p.qmano(l,V(.55,-.15,.82).normalize(),V(-.3,.95,.1)),W2=F.clone().add(V(-.035,-.02,-.075));W.lerp(W2,this.k.ma);qm=qm.slerp(q2,this.k.ma)}
      p.dedos(l,[cu*.94,cu,cu*1.03,cu*1.05],1.0);p.brazo(l,W,qm,V((i?1:-1)*.75,-.85,-.15))}}
  notas(dt,c){const p=this.p,o=this.o,b=p.P[p.n.cad],t=this.t,vu=Math.max(0,Math.sin(t*.9)-.93)*12;const C=V(b.x,b.y+.235+p.ra.y,b.z+.36),inc=-.62;if(this.li){this.li.position.copy(C);this.li.rotation.set(inc,0,0)}
    for(const l of'LR'){const i=l==='L',x=i?1:-1,W=C.clone().add(V(x*(.150-(i?0:vu*.09)),-.012+(i?0:vu*.05),-.060)),d=V(-x*.55,.32,.80).normalize(),kk=V(x*.30,.80,.10);p.dedos(l,[.55,.7,.8,.85],.9);p.brazo(l,W,p.qmano(l,d,kk),V(x*.9,-.7,-.3))}}
  libro(){const g=new THREE.Group(),c=lienzo(512,360),k=c.getContext('2d');k.fillStyle='#f3f1e6';k.fillRect(0,0,512,360);k.strokeStyle='#9db4cf';for(let i=0;i<11;i++){k.beginPath();k.moveTo(0,30+i*30);k.lineTo(512,30+i*30);k.stroke()}k.fillStyle='#1b2a55';k.font='italic 700 34px '+F_;const L=['D3 larga  80','I5 → D4 cierra','60  I2 no cortes','D6 salto  120','I horquilla !','D4 + I3  40'];L.forEach((s,i)=>{k.fillText(s,18,54+i*56);k.fillText(L[(i+3)%6],274,54+i*56)});k.fillStyle='rgba(0,0,0,.25)';k.fillRect(253,0,6,360);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.MeshStandardMaterial({map:t,roughness:.9,emissive:'#fff',emissiveMap:t,emissiveIntensity:.12}),h=new THREE.Mesh(new THREE.BoxGeometry(.29,.012,.20),[m,m,m,new THREE.MeshStandardMaterial({color:'#20242c'}),m,m]);h.rotation.y=Math.PI;if(this.p.o.post)m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>\ngl_FragColor.a=0.;')};g.add(h);this.p.g.add(g);this.li=g}
}
const QY=new THREE.Quaternion().setFromAxisAngle(V(0,1,0),Math.PI);
