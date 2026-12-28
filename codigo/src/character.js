export {SKIN,HAIR,CLOTH,EYES,LISTS,DEFAULT,OUTFITS,womanBody,randomLook,CUERPO,cuerpoDe} from './listas.js';
export {Persona as Character} from './persona.js';
import * as THREE from 'three';
import RAW from './data/perro.bin';
import {clamp,lerp,damp} from './util.js';
import {unpack,normals,toon,skinned,Junta} from './gente.js';
const DH=unpack(RAW),DA=DH.A,PAR={neck:'body',head:'neck',jaw:'head',earL:'head',earR:'head',tail:'body',fl:'body',fr:'body',bl:'body',br:'body',fl2:'fl',fr2:'fr',bl2:'bl',br2:'br'};
export class Dog{
  constructor(){const r=this.root=new THREE.Group(),J=this.J={},at=k=>new THREE.Vector3(...DH.jp[DH.bones.indexOf(k)]);this.t=0;
    for(const k of DH.bones){const g=J[k]=new THREE.Group(),q=PAR[k];g.position.copy(at(k));if(q){g.position.sub(at(q));J[q].add(g)}else r.add(g)}
    J.earL.rotation.set(-.2,0,-.35);J.earR.rotation.set(-.2,0,.35);J.tail.rotation.x=-1.2;
    const sk=new THREE.Skeleton(DH.bones.map(k=>J[k]),DH.bones.map(k=>new THREE.Matrix4().setPosition(at(k).negate()))),m=Object.assign(toon({sh:[.74,.62,.64],hi:.08}),{pal:['#d09a58','#7a4b2a','#f3e4c6','#4a2f1f','#241a1c','#e8808c','#20130f','#ffffff','#c23f2e','#e0b450'].map(h=>new THREE.Vector3(...[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255)))}),piece=k=>{const P=Float32Array.from(DA[k+'p'],v=>v/30000),t=DA[k+'t'],c=DA[k+'c'],g=new Junta();g.add(P,normals(P,t),t,DA[k+'si'],DA[k+'sw'],v=>[c[v*3],c[v*3+1],c[v*3+2]]);return skinned(g.geo(),m,sk,r)};
    piece('a');const both=L=>({set visible(v){for(const q of L)q.visible=v},get visible(){return L[0].visible}});this.tong=both(piece('l'));this.col=both(piece('c'));this.tag={};this.col.visible=false;r.scale.setScalar(1.12)}
  update(dt,st){const J=this.J,t=this.t+=dt,D=(o,x,k=16,z=0,y=0)=>{o.rotation.x=damp(o.rotation.x,x,k,dt);o.rotation.z=damp(o.rotation.z,z,k,dt);o.rotation.y=damp(o.rotation.y,y,k,dt)};const m=st.mode,s=st.speed||0,hap=st.happy||0;let by=.46,bx=0;
    if(s>.15){const run=clamp((s-2.5)/3),f=this.ph=(this.ph||0)+dt*lerp(7,13,run)*clamp(s/2+.3,.5,1.3),A=lerp(.45,.85,run),o=run>.5?.9:Math.PI;[['fl',0],['fr',o],['bl',Math.PI+(run>.5?0:0)],['br',Math.PI+o]].forEach(([k,q])=>{const a=Math.sin(f+q);D(J[k],a*A,30);D(J[k+'2'],Math.max(0,Math.cos(f+q))*(k[0]==='b'?.9:-.9),30)});by+=Math.abs(Math.sin(f))*.025*(1+run*2);bx=Math.sin(f)*.07*run}
    else if(m==='sit'){by-=.055;bx=-.5;D(J.fl,.48);D(J.fr,.48);D(J.fl2,.0);D(J.fr2,.0);D(J.bl,-1.05);D(J.br,-1.05);D(J.bl2,1.5);D(J.br2,1.5)}
    else if(m==='lie'){by-=.27;D(J.fl,-1.35);D(J.fr,-1.35);D(J.fl2,-.2);D(J.fr2,-.2);D(J.bl,-1.2);D(J.br,-1.2);D(J.bl2,1.6);D(J.br2,1.6)}
    else if(m==='dig'){bx=.32;by-=.05;const q=Math.sin(t*14);D(J.fl,-.5+q*.6,40);D(J.fr,-.5-q*.6,40);D(J.fl2,.3,20);D(J.fr2,.3,20);D(J.bl,-.25);D(J.br,-.25);D(J.bl2,.1);D(J.br2,.1)}
    else if(m==='afraid'){by-=.08;bx=.08;for(const k of['fl','fr','bl','br']){D(J[k],.3);D(J[k+'2'],k[0]==='b'?.7:-.6)}}
    else for(const k of['fl','fr','bl','br']){D(J[k],k[0]==='b'?-.12:0);D(J[k+'2'],k[0]==='b'?.18:0)}
    J.body.position.y=damp(J.body.position.y,by,14,dt);J.body.rotation.x=damp(J.body.rotation.x,bx,12,dt);
    D(J.neck,m==='dig'?.7:m==='eat'?1.35:m==='lie'?.35:m==='afraid'?.5:s>2?.35:.05+Math.sin(t*1.3)*.04,8,0,(st.look||0)*.6);D(J.head,m==='sit'?.32:m==='eat'?.4+Math.sin(t*12)*.12:m==='afraid'?-.2:0,8,m==='sit'?Math.sin(t*.6)*.16:0,(st.look||0)*.4);
    J.tail.rotation.x=damp(J.tail.rotation.x,m==='afraid'?-2.7:hap>.4?-.55:-1.5,6,dt);J.tail.rotation.z=m==='afraid'?0:Math.sin(t*(6+hap*9))*(.12+hap*.55);J.jaw.rotation.x=damp(J.jaw.rotation.x,(hap>.5||s>3)&&m!=='dig'?.3+Math.sin(t*9)*.07:0,8,dt);this.tong.visible=J.jaw.rotation.x>.15;const er=m==='afraid'?-1.2:0;J.earL.rotation.x=damp(J.earL.rotation.x,-.2+er,8,dt);J.earR.rotation.x=damp(J.earR.rotation.x,-.2+er+(Math.sin(t*2.1)>.97?.5:0),8,dt)}
}
