// Cara pintada en vista de frente (nitida, sin pixeles) y ojos
import * as THREE from 'three';
import {clamp,lerp,rng} from './util.js';
import {hex,mul,mix} from './cel.js';
import {A,N,REF,TRI} from './gente.js';
const css=(c,a=1)=>`rgba(${c.map(v=>Math.round(clamp(v,0,255))).join(',')},${a})`;
// puntos de la cara de referencia
const mean=t=>{const s=[0,0,0];const S=new Set(t);for(const i of S)for(let k=0;k<3;k++)s[k]+=REF[i*3+k];return s.map(v=>v/S.size)};
export const EL=mean(TRI.eyeL),ER=mean(TRI.eyeR);
const lipV=[...new Set(TRI.body)].filter(i=>A.mask[i*2]>127&&REF[i*3+2]>.06);let mx=0,my0=9,my1=-9;for(const i of lipV){mx=Math.max(mx,Math.abs(REF[i*3]));my0=Math.min(my0,REF[i*3+1]);my1=Math.max(my1,REF[i*3+1])}
export const FACE={cx:0,cy:EL[1]-.02,half:.105,mx,my0,my1};
export const faceUV=i=>{const x=REF[i*3],y=REF[i*3+1],z=REF[i*3+2];if(z<EL[2]-.085)return[x>0?1:0,clamp((y-FACE.cy)/FACE.half*.5+.5)];return[clamp((x-FACE.cx)/FACE.half*.5+.5),clamp((y-FACE.cy)/FACE.half*.5+.5)]};
export function facePaint(p,skin,hc){const S=1024,c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),T=new THREE.CanvasTexture(c);T.anisotropy=8;T.colorSpace=THREE.NoColorSpace;const X=x=>(x/FACE.half*.5+.5)*S,Y=y=>(1-((y-FACE.cy)/FACE.half*.5+.5))*S,U=S/(2*FACE.half),sk=hex(skin),hr=hex(hc),ex=EL[0],ey=EL[1],dk=mix(mul(hr,.8),[34,20,22],.35);
  const line=(P,w,col)=>{g.strokeStyle=col;g.lineWidth=w*U;g.lineCap=g.lineJoin='round';g.beginPath();P.forEach(([x,y],i)=>i?g.lineTo(X(x),Y(y)):g.moveTo(X(x),Y(y)));g.stroke()};
  const blob=(x,y,rx,ry,col,a)=>{const G=g.createRadialGradient(0,0,0,0,0,1);G.addColorStop(0,css(col,a));G.addColorStop(.55,css(col,a*.6));G.addColorStop(1,css(col,0));g.save();g.translate(X(x),Y(y));g.scale(rx*U,ry*U);g.fillStyle=G;g.fillRect(-1,-1,2,2);g.restore()};
  g.fillStyle=css(sk);g.fillRect(0,0,S,S);const warm=mix(mul(sk,[1,.72,.66]),[222,92,84],.35);
  for(const s of[1,-1]){blob(s*(ex+.012),ey-.032,.022,.014,warm,lerp(.18,.42,p.fem));blob(s*ex,ey+.006,.026,.020,mul(sk,[.86,.66,.62]),.45*(.4+p.lips))}blob(0,ey-.034,.010,.008,warm,.35);
  if(p.freckles>.03){const R=rng(4);for(let i=0;i<p.freckles*70;i++){const x=(R()+R()+R()-1.5)*.045,y=ey-.024+(R()+R()-1)*.018;g.fillStyle=css(mul(sk,[.74,.58,.50]),.6);g.beginPath();g.arc(X(x),Y(y),(.0007+R()*.0006)*U,0,7);g.fill()}}
  if(p.vitiligo>.03){const R=rng(9);g.fillStyle=css([246,222,206],.95);for(let i=0;i<p.vitiligo*16;i++){const x=(R()-.5)*.14,y=ey+(R()-.6)*.13;g.beginPath();for(let k=0;k<9;k++){const a=k/9*6.283,r=(.006+R()*.009)*U;g.lineTo(X(x)+Math.cos(a)*r,Y(y)+Math.sin(a)*r)}g.fill()}}
  // cejas
  const bw=lerp(.0024,.0064,p.brow)*lerp(1.35,1,p.fem),t=(p.browTilt-.5)*.012;for(const s of[1,-1]){const L=[],n=14,y0=ey+.0245+bw*.3;for(let i=0;i<=n;i++){const u=i/n;L.push([s*lerp(ex-.0155,ex+.0215,u),y0+Math.sin(u*2.5)*.0055-u*u*.0035+t*(.5-u)])}g.fillStyle=css(dk);g.beginPath();for(let i=0;i<=n;i++){const u=i/n,w=bw*(u<.12?lerp(.6,1,u/.12):lerp(1,.12,(u-.12)/.88));g.lineTo(X(L[i][0]),Y(L[i][1]+w*.5))}for(let i=n;i>=0;i--){const u=i/n,w=bw*(u<.12?lerp(.6,1,u/.12):lerp(1,.12,(u-.12)/.88));g.lineTo(X(L[i][0]),Y(L[i][1]-w*.5))}g.fill()}
  if(p.scar===1)line([[ex+.006,ey+.036],[ex+.002,ey+.020]],.0016,css(mix(sk,[224,140,130],.7)));if(p.scar===2)line([[-ex-.012,ey-.030],[-ex+.006,ey-.046]],.0016,css(mix(sk,[206,104,96],.7)));if(p.scar===3)line([[-.010,ey-.012],[.011,ey-.017]],.0016,css(mix(sk,[206,104,96],.7)));
  if(p.beard===1){g.save();g.filter='blur(14px)';g.fillStyle=css(mix(dk,sk,.35),.42);g.beginPath();g.ellipse(X(0),Y(ey-.068),.062*U,.042*U,0,0,7);g.fill();g.restore();g.save();g.filter='blur(6px)';g.fillStyle=css(sk,.9);g.beginPath();g.ellipse(X(0),Y(ey-.062),.024*U,.007*U,0,0,7);g.fill();g.restore()}
  T.needsUpdate=true;return T}
export function eyePaint(col){const S=256,c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),e=hex(col),T=new THREE.CanvasTexture(c);T.colorSpace=THREE.NoColorSpace;g.fillStyle='rgb(248,244,240)';g.fillRect(0,0,S,S);const O=(x,y,r,f)=>{g.fillStyle=f;g.beginPath();g.arc(x*S,y*S,r*S,0,7);g.fill()};
  const G=g.createLinearGradient(0,.28*S,0,.72*S);G.addColorStop(0,css(mul(e,.45)));G.addColorStop(.5,css(e));G.addColorStop(1,css(mix(mul(e,1.35),[255,244,214],.28)));O(.5,.51,.245,css(mul(e,.30)));O(.5,.51,.220,G);O(.5,.50,.110,'rgb(18,12,16)');O(.575,.405,.052,'rgb(255,255,255)');O(.42,.60,.024,'rgba(255,255,255,.85)');T.needsUpdate=true;return T}

// telas y estampas
const lienzo=(w,h,f,rep)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const T=new THREE.CanvasTexture(c);T.colorSpace=THREE.NoColorSpace;T.anisotropy=8;if(rep)T.wrapS=T.wrapT=THREE.RepeatWrapping;return T};
export const tela=k=>lienzo(256,256,g=>{g.fillStyle='#fff';g.fillRect(0,0,256,256);if(k===1){g.fillStyle='rgba(20,16,30,.55)';for(let i=0;i<4;i++)g.fillRect(0,i*64,256,28)}if(k===2){g.fillStyle='rgba(24,14,24,.42)';for(let i=0;i<2;i++){g.fillRect(i*128,0,56,256);g.fillRect(0,i*128,256,56)}g.fillStyle='rgba(255,255,255,.5)';for(let i=0;i<2;i++){g.fillRect(i*128+88,0,5,256);g.fillRect(0,i*128+88,256,5)}}
  if(k===3){for(const[x,y,w,h,r,c]of[[30,40,74,64,.12,'#d8bd84'],[150,120,80,70,-.15,'#7d6248'],[70,180,60,52,.2,'#b98a6a']]){g.save();g.translate(x+w/2,y+h/2);g.rotate(r);g.fillStyle=c;g.fillRect(-w/2,-h/2,w,h);g.strokeStyle='#3a2a26';g.lineWidth=3;g.setLineDash([7,6]);g.strokeRect(-w/2+5,-h/2+5,w-10,h-10);g.restore()}}},true);
export const estampa=(k,c)=>lienzo(512,512,g=>{const ink=c[0]+c[1]+c[2]>390?'#322d3e':'#ece2ce';g.fillStyle=g.strokeStyle=ink;g.lineCap=g.lineJoin='round';const S=512,E=(x,y,rx,ry,r=0)=>{g.beginPath();g.ellipse(x,y,rx,ry,r,0,7);g.fill()};
  if(k===1){E(256,210,150,140);g.fillRect(176,300,160,110);E(190,392,22,26);E(256,400,22,26);E(322,392,22,26);g.globalCompositeOperation='destination-out';E(196,226,44,50,.25);E(316,226,44,50,-.25);g.beginPath();g.moveTo(256,270);g.lineTo(234,320);g.lineTo(278,320);g.fill();g.lineWidth=9;for(const x of[222,256,290]){g.beginPath();g.moveTo(x,352);g.lineTo(x,420);g.stroke()}}
  if(k===2){g.lineWidth=26;g.beginPath();g.moveTo(256,60);g.lineTo(256,430);g.stroke();for(let i=0;i<5;i++){const y=110+i*62,w=175-Math.abs(i-1.5)*18;for(const s of[1,-1]){g.lineWidth=22;g.beginPath();g.moveTo(256,y);g.bezierCurveTo(256+s*w*.6,y-34,256+s*w,y+4,256+s*w,y+52);g.stroke()}}}
  if(k===3){g.lineWidth=30;g.beginPath();g.arc(256,96,38,0,7);g.stroke();g.beginPath();g.moveTo(256,140);g.lineTo(256,440);g.moveTo(160,200);g.lineTo(352,200);g.stroke();g.beginPath();g.arc(256,286,155,.25,2.89);g.stroke();for(const s of[1,-1]){g.beginPath();g.moveTo(256+s*190,300);g.lineTo(256+s*105,322);g.lineTo(256+s*176,372);g.fill()}}
  if(k===4){E(256,256,88,88);for(let i=0;i<12;i++){g.save();g.translate(256,256);g.rotate(i*Math.PI/6);g.beginPath();g.moveTo(-20,-112);g.lineTo(20,-112);g.lineTo(0,i%2?-176:-206);g.fill();g.restore()}}});
export const tinta=(t,col)=>{const T=lienzo(256,256,g=>{g.fillStyle=col;for(let i=0;i<256;i++)if(t[i]==='1')g.fillRect(i%16*16,(i>>4)*16,16.5,16.5)});return T};
