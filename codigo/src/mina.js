// La mina de la montana: boca en la ladera y galerias por dentro (estan muy arriba, fuera de la vista)
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {make,mat,props} from './assets.js';
import {noise} from './util.js';
import * as W from './world.js';
const MAPA=[
'#############',
'#t.#####v..##',
'##.##v.L.#.##',
'##X##.###..v#',
'##..L.##..###',
'#v.##.v#.####',
'####..L.n.v##',
'###..##.#####',
'###v.#..L.v##',
'####.#.######',
'#####...#####',
'######L######',
'######e######'];
export const Y=320,K=4,AL=3.3,abierto=(i,j)=>MAPA[j]?.[i]&&MAPA[j][i]!=='#';
const X0=-6*K,Z0=-12*K,cx=i=>X0+i*K,cz=j=>Z0+j*K;
export class Mina{
  constructor(scene,world,S){this.S=S;this.world=world;this.scene=scene;this.g=new THREE.Group();this.g.visible=false;scene.add(this.g);this.vetas=[];this.luces=[];
    const P=[],U=[],C=[],I=[],N=2;const jit=(x,y,z,k)=>[(noise(x*.9+y*.7,z*.9)-.5)*k,(noise(x*.8+9,z*.8+y)-.5)*k,(noise(x*.9+30,z*.9+y*.8)-.5)*k];
    const cara=(o,a,b,k,fl)=>{const s=P.length/3;for(let v=0;v<=N;v++)for(let u=0;u<=N;u++){const x=o[0]+a[0]*u/N+b[0]*v/N,y=o[1]+a[1]*u/N+b[1]*v/N,z=o[2]+a[2]*u/N+b[2]*v/N,j=jit(x,y,z,y<.1?.0:k);P.push(x+j[0],y+(y<.1?(noise(x*.7,z*.7)-.5)*.16:j[1]),z+j[2]);const w=Math.abs(a[1]+b[1])<.01?[x,z]:[x+z,y];U.push(w[0]*.42,w[1]*.42);const t=fl?.62:.5+.35*noise(x*.6,z*.6+y);C.push(t*1.05,t*.98,t*.9)}for(let v=0;v<N;v++)for(let u=0;u<N;u++){const q=s+v*(N+1)+u;I.push(q,q+1,q+N+1,q+1,q+N+2,q+N+1)}};
    MAPA.forEach((f,j)=>[...f].forEach((c,i)=>{if(c==='#')return;const x=cx(i)-K/2,z=cz(j)-K/2;cara([x,0,z+K],[K,0,0],[0,0,-K],0,1);cara([x,AL,z],[K,0,0],[0,0,K],1.1);if(!abierto(i,j-1))cara([x,0,z],[K,0,0],[0,AL,0],1.1);if(!abierto(i,j+1))cara([x+K,0,z+K],[-K,0,0],[0,AL,0],1.1);if(!abierto(i-1,j))cara([x,0,z+K],[0,0,-K],[0,AL,0],1.1);if(!abierto(i+1,j))cara([x+K,0,z],[0,0,K],[0,AL,0],1.1)}));
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();const m=mat('rock').clone();m.side=THREE.DoubleSide;const M=new THREE.Mesh(g,m);M.position.y=Y;M.receiveShadow=true;this.g.add(M);
    world.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array(P.map((v,i)=>i%3===1?v+Y:v)),new Uint32Array(I)));
    const b=(m,w,h,d,x,y,z,ry=0,rz=0)=>{const q=new THREE.Mesh(this.caja(w,h,d),mat(m));q.position.set(x,Y+y,z);q.rotation.set(0,ry,rz);this.g.add(q);return q};let vn=0;
    MAPA.forEach((f,j)=>[...f].forEach((c,i)=>{const x=cx(i),z=cz(j);if(c==='#')return;
      if(!abierto(i-1,j)&&!abierto(i+1,j)&&c!=='X'){for(const s of[-1,1])b('darkwood',.22,3,.22,x+s*1.5,1.5,z);b('darkwood',3.5,.24,.26,x,2.95,z,0,.03)}
      if(c==='v'){const n=['0,-1','0,1','-1,0','1,0'].map(q=>q.split(',').map(Number)).find(([a,e])=>!abierto(i+a,j+e))||[0,0];const vx=x+n[0]*1.25,vz=z+n[1]*1.25,o=make('veta');o.position.set(vx,Y+.35,vz);o.rotation.y=vn*1.9;o.scale.setScalar(1.15);this.g.add(o);const col=world.createCollider(RAPIER.ColliderDesc.ball(1).setTranslation(vx,Y+.4,vz));this.vetas.push({id:vn++,x:vx,z:vz,m:o,col,hp:5})}
      if(c==='L'){b('darkwood',.1,.5,.1,x,3,z);const q=b('light',.24,.3,.24,x,2.65,z);b('black',.3,.06,.3,x,2.83,z);this.luces.push(new THREE.Vector3(x,Y+2.5,z))}
      if(c==='n'){this.nota=new THREE.Vector3(x,Y,z);const s=make('chest');s.scale.setScalar(.6);s.position.set(x+.9,Y,z-1);this.g.add(s);const h=make('crate');h.position.set(x,Y,z-1.1);h.scale.setScalar(.8);this.g.add(h);this.papel=b('canvas',.34,.02,.46,x,.83*.9,z-1.1,.4);this.papel.visible=!S.mina.n}
      if(c==='t'){this.tes=new THREE.Vector3(x,Y,z);const s=make('chest');s.position.set(x-.5,Y,z);s.rotation.y=1.5;this.g.add(s);this.brillo=b('light',.3,.1,.3,x-.5,.75,z)}
      if(c==='X'){this.tab=new THREE.Vector3(x,Y,z);this.tablas=[];for(let k=0;k<7;k++)this.tablas.push(b('driftwood',3.7,.3,.09,x,.25+k*.44,z+(k%2)*.09,0,(k%3-1)*.09));this.tcol=world.createCollider(RAPIER.ColliderDesc.cuboid(2,1.7,.15).setTranslation(x,Y+1.6,z));if(S.mina.x)this.romper()}
      if(c==='e'){this.ent=new THREE.Vector3(x,Y,z);const q=new THREE.Mesh(new THREE.PlaneGeometry(3.6,3.2),new THREE.MeshBasicMaterial({color:0xfff0d0}));q.position.set(x,Y+1.6,z+K/2-.35);q.rotation.y=Math.PI;this.g.add(q);world.createCollider(RAPIER.ColliderDesc.cuboid(2,1.7,.2).setTranslation(x,Y+1.6,z+K/2))}}));
    for(let k=0;k<9;k++){b('darkwood',1.5,.07,.2,0,.06,Z0+4*0-k*1.15+46.5,0)}for(const s of[-.5,.5])b('rust',.07,.09,10,s,.13,Z0+42);
    this.boca();this.pinta()}
  caja(w,h,d){const g=new THREE.BoxGeometry(w,h,d),u=g.attributes.uv,p=g.attributes.position,n=g.attributes.normal,c=new Float32Array(p.count*3).fill(1);for(let i=0;i<p.count;i++){const a=Math.abs(n.getX(i))>.5?[p.getZ(i),p.getY(i)]:Math.abs(n.getY(i))>.5?[p.getX(i),p.getZ(i)]:[p.getX(i),p.getY(i)];if(h>w)a.reverse();u.setXY(i,a[0]*.9,a[1]*.9)}g.setAttribute('color',new THREE.BufferAttribute(c,3));return g}
  // entrada en la ladera
  boca(){const p=W.spots.mina,a=W.spots.minaA,G=new THREE.Group();G.position.set(p.x,W.at(W.spots.minaP.x,W.spots.minaP.z)-.05,p.z);G.rotation.y=a;const b=(m,w,h,d,x,y,z,ry=0,rz=0)=>{const q=new THREE.Mesh(this.caja(w,h,d),mat(m));q.position.set(x,y,z);q.rotation.set(0,ry,rz);q.castShadow=q.receiveShadow=true;G.add(q);return q};
    for(let k=0;k<3;k++){const z=-k*1.5;for(const s of[-1,1])b('darkwood',.32,3.3,.32,s*1.75,1.6,z,0,s*.05);b('darkwood',4.3,.36,.38,0,3.25,z,0,k?0:-.02)}
    for(let i=0;i<6;i++)b('wood',.7,.1,3.6,-1.75+i*.7,3.5,-1.4);const hoyo=new THREE.Mesh(new THREE.PlaneGeometry(3.4,3.2),new THREE.MeshBasicMaterial({color:0x050505}));hoyo.position.set(0,1.6,-1.7);G.add(hoyo);
    const R=[[-3.1,1.0,-.8,1.7],[3.2,1.1,-.9,1.8],[-2.7,3.2,-2,1.6],[2.7,3.3,-2.1,1.7],[0,4.7,-2.6,2],[-4.6,.3,.3,1.1],[4.7,.2,.4,1.1],[-1.3,4.4,-1.7,1.1],[1.5,4.5,-1.8,1.1],[0,2.4,-4.2,2.4]];R.forEach(([x,y,z,s],i)=>{const q=make(['rock_a','rock_b','rock_c'][i%3]);q.position.set(x,y-.3*s,z);q.rotation.y=i*1.7;q.scale.setScalar(s);G.add(q)});
    for(let k=0;k<9;k++)b('darkwood',1.6,.08,.24,0,.06,.4+k*.8);for(const s of[-.5,.5])b('rust',.08,.1,7.4,s,.14,3.4);
    // vagoneta
    b('rust',1.15,.62,1.5,0,.72,5.6);b('darkwood',1.25,.1,1.6,0,.4,5.6);for(const s of[-.5,.5])for(const z of[5.1,6.1])b('black',.1,.34,.34,s,.24,z);for(let i=0;i<4;i++){const q=make('stone_item');q.position.set((i%2-.5)*.5,1,5.3+i*.2);G.add(q)}
    b('darkwood',.12,.5,.12,1.2,2.9,.3);b('light',.24,.3,.24,1.2,2.55,.3);const c=b('wood',1.5,.5,.07,0,3.85,.25,0,.06);this.scene.add(G);G.updateMatrixWorld(true);this.ext=G;const cu=(hx,hy,hz,x,y,z)=>{const v=G.localToWorld(new THREE.Vector3(x,y,z));this.world.createCollider(RAPIER.ColliderDesc.cuboid(hx,hy,hz).setTranslation(v.x,v.y,v.z).setRotation({x:0,y:Math.sin(a/2),z:0,w:Math.cos(a/2)}))};
    cu(1.3,2,1.6,-3,1.6,-1.2);cu(1.3,2,1.6,3,1.6,-1.2);cu(2,.3,1.8,0,3.6,-1.2);cu(2,2,.2,0,1.6,-1.9);cu(.6,.5,.8,0,.6,5.6);this.lamp=G.localToWorld(new THREE.Vector3(1.2,2.5,.5));this.puerta=G.localToWorld(new THREE.Vector3(0,0,.6));this.sale=G.localToWorld(new THREE.Vector3(0,.2,2.2))}
  pinta(){const d=this.S.day;for(const v of this.vetas){const t=this.S.mina.v[v.id];const ok=!(t!=null&&d-t<2);if(ok!==v.m.visible){v.m.visible=ok;v.col.setEnabled(ok);if(ok)v.hp=5}}if(this.brillo)this.brillo.visible=!this.S.mina.t}
  romper(){this.tablas.forEach(t=>t.visible=false);this.world.removeCollider(this.tcol,false)}
}
