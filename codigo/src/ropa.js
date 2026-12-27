// Ropa modelada en Blender: cada vertice esta atado al cuerpo, asi que sigue cualquier contextura
import * as THREE from 'three';
import RAW from './data/ropa.bin';
import RAW2 from './data/cosas.bin';
import {unpack,normals,A,N,REF,H} from './gente.js';
import {clamp,lerp,smooth,noise} from './util.js';
export const R=unpack(RAW),R2=unpack(RAW2);const J0={};H.joints.forEach((k,i)=>J0[k]=[A.F[(N+i)*3],A.F[(N+i)*3+1],A.F[(N+i)*3+2]].map(v=>v/(H.q*10)));
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],S0=J0.shL,E0=J0.elL,W0=J0.haL,d1=sub(E0,S0),d2=sub(W0,E0),l1=dot(d1,d1),l2=dot(d2,d2);
// 0 hombro, 1 codo, 2 muneca
export const armU=(x,y,z)=>{const p=[Math.abs(x),y,z],t=dot(sub(p,S0),d1)/l1;return t<1?t:1+Math.max(0,dot(sub(p,E0),d2)/l2)};
const cache={};
export function pieza(name){if(cache[name])return cache[name];const B=R.g[name]?R:R2,h=B.g[name];if(!h)return null;const a=k=>B.A[name+'.'+k],zone=new Uint8Array(a('i').length/3);let o=0;for(const[z,c]of h.z){zone.fill(z,o/3,(o+c)/3);o+=c}
  const n=h.n,g={n,hide:h.h,t:a('t'),w:a('u'),o:a('o'),tri:a('i'),zone,si:a('si'),sw:a('sw'),s:a('s'),arm:new Float32Array(n),u:new Float32Array(n)};g.r=vestir(g,REF);for(let i=0;i<n;i++){for(let k=0;k<4;k++){const j=g.si[i*4+k];if(j>3&&j<10)g.arm[i]+=g.sw[i*4+k]/255}g.u[i]=armU(g.r[i*3],g.r[i*3+1],g.r[i*3+2])}return cache[name]=g}
export function vestir(g,P,q=1){q/=30000;const V=new Float32Array(g.n*3);for(let i=0;i<g.n;i++){const a=g.w[i*2]/65535,b=g.w[i*2+1]/65535,c=1-a-b,t=i*3;for(let k=0;k<3;k++)V[t+k]=P[g.t[t]*3+k]*a+P[g.t[t+1]*3+k]*b+P[g.t[t+2]*3+k]*c+g.o[t+k]*q}return V}
// zonas del cuerpo que quedan tapadas
const bArm=new Float32Array(N),bU=new Float32Array(N);for(let i=0;i<N;i++){for(let k=0;k<4;k++){const j=A.si[i*4+k];if(j>3&&j<10)bArm[i]+=A.sw[i*4+k]/255}bU[i]=armU(REF[i*3],REF[i*3+1],REF[i*3+2])}
export const bodyRef={r:REF,arm:bArm,u:bU};
export function tapa(L){const f=[];for(const s of(L||'').split('+')){const T=(lo,u)=>(x,y,z,a,q)=>a>.45?q<u:y<.50&&(y<.41||Math.hypot(x,z+.012-Math.max(0,y-.44)*.5)>(z>.02?.115:.100))&&y>lo;({bajo:()=>f.push((x,y,z,a,q)=>a>.45?q>.30&&q<1.72:y>.0&&y<.38),torso:()=>f.push(T(.0,.45)),hombro:()=>f.push((x,y,z,a,q)=>a>.45&&q<.90),codo:()=>f.push((x,y,z,a,q)=>a>.45&&q<1.42),brazo:()=>f.push((x,y,z,a,q)=>a>.45&&q<1.80),tank:()=>f.push((x,y,z,a)=>a<.1&&y>.0&&y<.33&&Math.abs(x)<.125),pierna:()=>f.push((x,y)=>y<.05&&y>-.765),muslo:()=>f.push((x,y,z,a)=>a<.3&&y<.05&&y>-.17),rodilla:()=>f.push((x,y)=>y<.05&&y>-.505),falda:()=>f.push((x,y,z,a)=>a<.3&&y<.06&&y>-.10),
  bota:()=>f.push((x,y)=>y<-.69),botin:()=>f.push((x,y)=>y<-.757),pie:()=>f.push((x,y)=>y<-.813),abrigo:()=>f.push((x,y,z,a)=>a<.45&&y>-.1&&(z<-.005||Math.abs(x)>.088)&&Math.hypot(x,z+.012)>.1),corta:()=>f.push((x,y,z,a)=>a<.45&&y>.17&&(z<-.005||Math.abs(x)>.108)&&Math.hypot(x,z+.012)>.1)})[s]?.()}return f.length?(x,y,z,a,q)=>f.some(g=>g(x,y,z,a,q)):null}
export const recorta=(g,tri,fn,zone)=>{if(!fn)return{tri,zone};const n=g.r.length/3,h=new Uint8Array(n);for(let i=0;i<n;i++)h[i]=fn(g.r[i*3],g.r[i*3+1],g.r[i*3+2],g.arm[i],g.u[i])?1:0;const T=[],Z=[];for(let i=0;i<tri.length;i+=3)if(!(h[tri[i]]&&h[tri[i+1]]&&h[tri[i+2]])){T.push(tri[i],tri[i+1],tri[i+2]);if(zone)Z.push(zone[i/3])}return{tri:T,zone:zone&&Z}};
// falda: nace del contorno real de la cintura y cae con pliegues
export function falda(P,jh,{hem,flare=1,folds=11,amp=.012,top=.112}){const C=72,Y=[top,.095,.075,.045,.02,-.01,-.045],L=[],SW=[];for(const y of Y){let ws=0,wn=0;const r=new Float32Array(C);for(let i=0;i<N;i++){const dy=P[i*3+1]-jh.y-y;if((y>.06?dy<-.004||dy>.024:Math.abs(dy)>.022)||bArm[i]>.2)continue;for(let k=0;k<4;k++)if(A.si[i*4+k]===1)ws+=A.sw[i*4+k]/255;wn++;const x=P[i*3],z=P[i*3+2]-jh.z;for(let c=0;c<C;c++){const a=c/C*6.28319;r[c]=Math.max(r[c],x*Math.sin(a)+z*Math.cos(a))}}L.push(r);SW.push(ws/Math.max(1,wn))}
  // el contorno solo se ensancha hasta la cadera
  for(let k=1;k<L.length;k++)for(let c=0;c<C;c++)L[k][c]=Math.max(L[k][c],L[k-1][c]);const rows=[...Y];let y=-.075;const st=Math.max(.022,(-.075-hem)/22);while(y>hem+st*.4){rows.push(y);y-=st}rows.push(hem,hem-.003,hem+.012);const V=[],I=[],U=[],K=[],S=[],B=L[L.length-1];const sup=(r,c)=>{const a=c/C*6.28319,h=r[c],d=(r[(c+1)%C]-r[(c+C-1)%C])/(2*6.28319/C);return[h*Math.sin(a)+d*Math.cos(a),h*Math.cos(a)-d*Math.sin(a)]};
  rows.forEach((yy,j)=>{const last=j===rows.length-1,k=Math.min(j,Y.length-1),t=clamp((.02-yy)/(.02-hem));for(let c=0;c<C;c++){const a=c/C*6.28319,[x,z]=sup(L[k]||B,c),f=1+flare*Math.pow(t,1.15),w=amp*smooth(.05,1,t)*(Math.sin(a*folds+Math.sin(a*3)*.9)+.45*Math.sin(a*folds*1.9+2)),o=.006+.006*smooth(.10,.03,yy)+w+(last?-.004:0),l=Math.hypot(x,z);V.push(x*f+x/l*o,yy+Math.sin(a*folds)*.004*t,z*f+z/l*o);U.push(c/C*14,yy*14);S.push(j<SW.length?SW[j]:0);K.push(lerp(1,.80+.20*smooth(-.75,.15,Math.sin(a*folds+Math.sin(a*3)*.9)+.45*Math.sin(a*folds*1.9+2)),smooth(.05,.45,t)))}});
  for(let j=0;j<rows.length-1;j++)for(let c=0;c<C;c++){const a=j*C+c,b=j*C+(c+1)%C;I.push(a,a+C,b+C,a,b+C,b)}return{S,V:new Float32Array(V),I,U,K,n:V.length/3}}
