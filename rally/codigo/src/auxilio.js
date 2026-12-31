// La rueda de auxilio: con el auto parado y mientras se mantiene apretado, el piloto baja corriendo, saca la de repuesto, levanta el auto, la pone, la ajusta y vuelve a subir. El reloj sigue andando.
import * as THREE from 'three';import {Persona,traeGente} from './gente.js';import {posa} from './poses.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),cl=(v,a,b)=>v<a?a:v>b?b:v,su=t=>{t=cl(t,0,1);return t*t*(3-2*t)},mz=(a,b,t)=>a+(b-a)*t,an=a=>Math.atan2(Math.sin(a),Math.cos(a));
let yo=null; // el piloto de a pie, una sola vez
// o: A, c, cam, M, H, son, man, Q, ropa()
export function creaAuxilio(o){let on=0,fase='',t=0,s=0,L=0,cur=null,paso=0,rue=null,X=1,ty=.8,mira=0,hecho={},pide=0,reloj=0,gomaG=null,gato=null,qui=0,va=0;const p=V(),q=V(),l=V(),cp=V(),ct=V(),fin=V();
  const mun=(v,x,z)=>{v.set(x,0,z).applyQuaternion(o.c.q).add(o.c.pos);v.y=o.H(v.x,v.z);return v};
  // caminos alrededor del auto: siempre por afuera de la carroceria
  const vuelta=(a,b)=>{const e=ty+.62,Z=2.55,E=[[-e,-Z],[e,-Z],[e,Z],[-e,Z]],pos=P=>Math.abs(P[0])<.3?(P[1]>0?2.5:.5):P[0]<0?3+(Z-P[1])/(2*Z):1+(P[1]+Z)/(2*Z);let u=pos(a),v=pos(b),d=((v-u)%4+4)%4;const at=d>2,R=[a];if(at)d-=4;for(let k=1;k<=4;k++){const n=at?Math.ceil(u)-k:Math.floor(u)+k;if(at?n<=u+d:n>=u+d)break;const c=E[((n%4)+4)%4];R.push(c)}R.push(b);return R};
  const anda=(a,b,f)=>{const R=vuelta(a,b),P=R.map(r=>V(r[0],0,r[1]));cur=new THREE.CatmullRomCurve3(P,false,'catmullrom',.18);L=cur.getLength();s=0;fase=f;t=0};
  const lado=()=>[X*(ty+.62),rue.z];
  const C={o(A){o.A=A},get on(){return on},get rueda(){return rue},get fase(){return fase},get avance(){return on?va:0},get apurado(){return qui>.12},
    empieza(r){const{c,A}=o;rue=r;X=Math.sign(r.x)||1;ty=Math.max(.7,Math.abs(c.r[0].x)+.14);on=1;t=s=paso=qui=va=0;hecho={};fase='baja';mira=0;cp.copy(o.cam.position);ct.copy(c.pos);o.son.suena('cinto',.5);C.cuerpo()},
    async cuerpo(){const r=o.ropa(),sx=r.sexo||'h',id=++pide;try{const D=await traeGente(sx);if(!yo||yo.s!==sx){yo?.p.fuera();yo={s:sx,p:new Persona(D,{sexo:sx,post:o.Q>1})}}if(!on||id!==pide)return;yo.p.viste(r);yo.p.cabeza(true);o.M.S.add(yo.p.g);yo.p.g.visible=fase!=='baja'&&fase!=='sube'}catch(e){C.falla=String(e)}},
    fuera(){if(!on)return;on=0;fase='';pide++;gomaG?.removeFromParent();gomaG=null;gato?.removeFromParent();if(yo){yo.p.g.visible=false;yo.p.g.removeFromParent()}if(o.A.tr)o.A.tr.p.p.g.visible=true;if(o.A.D.abierto(1))o.A.D.abre(1,0);for(const r of o.c.r)r.gato=0},
    // ap: se esta manteniendo apretado. Devuelve 'lista' cuando ya esta sentado de nuevo
    pasa(dt,ap){if(!on)return'';const{c,A,son,man}=o,D=A.D;reloj+=dt;D.mueve(dt);qui=ap?0:qui+dt;if(!ap)dt=0;t+=dt;
      const corre=()=>{const v=5.2*(su(s/.8)*.65+.35)*(su((L-s)/.7)*.65+.35);s=Math.min(L,s+v*dt);const a=paso;paso+=v*dt/1.05;if(Math.floor(a)!==Math.floor(paso))son.suena('paso',c.r[0].p.asf>.5?.25:.6,1.1+Math.random()*.15);return s>=L-.04};
      if(fase==='baja'){va=.06*su(t/.8);if(!hecho.ab){hecho.ab=1;son.suena('abre',.8);if(D.puede(1))D.abre(1,1)}if(t>.45&&!hecho.sa){hecho.sa=1;if(A.tr)A.tr.p.p.g.visible=false;if(yo)yo.p.g.visible=true}if(t>.8)anda([-ty-.62,.35],[0,2.62],'busca')}
      else if(fase==='busca'){va=.06+.12*s/L;if(corre()){fase='saca';t=0;son.suena('abre',.5,.8)}}
      else if(fase==='saca'){va=.18+.08*t/.7;if(t>.35&&!gomaG){gomaG=D.repuesto(rue.i);o.M.S.add(gomaG)}if(t>.7)anda([0,2.62],lado(),'lleva')}
      else if(fase==='lleva'){va=.26+.12*s/L;if(corre()){fase='levanta';t=0;hecho.k=0}}
      else if(fase==='levanta'){va=.38+.15*t/1.3;rue.gato=su(t/1.3);if(!gato){gato=new THREE.Mesh(new THREE.BoxGeometry(.16,.22,.42),new THREE.MeshStandardMaterial({color:0xc22a1c,roughness:.5,metalness:.3}));gato.castShadow=true}if(!gato.parent)o.M.S.add(gato);const k=t/.32|0;if(k!==hecho.k){hecho.k=k;son.suena('cambio',.5,.8+k*.07);man.vibra(.25,.2,60)}if(t>1.3){fase='pone';t=0}}
      else if(fase==='pone'){va=.53+.12*t/.8;if(t>.8){D.repone(rue.i);gomaG?.removeFromParent();gomaG=null;c.cambia(rue);son.chapa?.(.35);man.vibra(.6,.4,140);fase='ajusta';t=0;hecho.k=-1}}
      else if(fase==='ajusta'){va=.65+.18*t/1.35;const k=t/.27|0;if(k!==hecho.k){hecho.k=k;son.soplo?.(1500,.20,.20,'bandpass');son.suena('cambio',.35,1.5);man.vibra(.35,.5,120)}if(t>1.35){gato?.removeFromParent();anda(lado(),[-ty-.62,.35],'vuelve')}}
      else if(fase==='vuelve'){va=.83+.10*s/L;if(corre()){fase='sube';t=0}}
      else if(fase==='sube'){va=.93+.07*t/.9;if(t>.35&&yo)yo.p.g.visible=false;if(t>.5&&!hecho.se){hecho.se=1;if(A.tr)A.tr.p.p.g.visible=true;D.abre(1,0)}if(t>.75&&!hecho.ci){hecho.ci=1;son.suena('cierraA',.9)}if(t>.9){C.fuera();return'lista'}}
      C.cuerpo_(dt);return''},
    cuerpo_(dt){const{c}=o,yc=Math.atan2(c.fw.x,c.fw.z);mun(fin,rue.x,rue.z);
      if(gato?.parent){gato.position.copy(mun(l,rue.x*.62,rue.z+(rue.z<0?.62:-.62)));gato.position.y+=.11;gato.rotation.y=yc}
      if(!yo||!yo.p.g.visible)return;const g=yo.p.g;let n='cuclillas',ex={},rot=0;
      if(cur&&/busca|lleva|vuelve/.test(fase)){const u=cl(s/L,0,1);cur.getPointAt(u,l);cur.getTangentAt(cl(u,.01,.99),q);q.applyQuaternion(c.q);rot=Math.atan2(q.x,q.z);mun(p,l.x,l.z);n='camina';ex={f:paso*Math.PI,am:qui>.1?.05:1.35}}
      else if(fase==='saca'){mun(p,0,2.62);n='natural';q.copy(c.pos).sub(p);rot=Math.atan2(q.x,q.z)}
      else if(fase==='baja'||fase==='sube'){mun(p,-ty-.62,.35);n='natural';q.copy(c.pos).sub(p);rot=Math.atan2(q.x,q.z)}
      else{const[a,b]=lado();mun(p,a,b);q.copy(fin).sub(p);rot=Math.atan2(q.x,q.z)}
      C.gi=C.gi===undefined||hecho.g===undefined?(hecho.g=1,rot):C.gi+an(rot-C.gi)*(1-Math.exp(-dt*14));g.rotation.set(0,C.gi,0);g.position.set(p.x,0,p.z);posa(yo.p,n,reloj,ex);g.position.x=p.x;g.position.z=p.z;g.position.y+=p.y;
      if(gomaG){const w=C.radio||.33,sx=Math.sin(C.gi),cz=Math.cos(C.gi);if(fase==='pone'||fase==='levanta'){const k=fase==='pone'?su(t/.7):0;l.set(rue.x,0,rue.z).applyQuaternion(c.q).add(c.pos);const y=rue.c?.y??p.y+w;gomaG.position.set(mz(p.x+sx*.40,l.x,k),mz(p.y+w,y,k),mz(p.z+cz*.40,l.z,k));gomaG.rotation.set(0,yc+Math.PI,0)}else{gomaG.position.set(p.x+sx*.36,p.y+.86,p.z+cz*.36);gomaG.rotation.set(0,C.gi+Math.PI/2,0)}}},
    // se mira desde afuera, del lado de la rueda rota
    camara(dt){const{c,cam,H}=o,k=mira===0&&dt===0?1:1-Math.exp(-dt*5);mira+=dt;const zc=rue.z>0?1.7:-1.5,x=X*(ty+3.7);l.set(x,0,zc+(rue.z>0?1.3:-1.3)).applyQuaternion(c.q).add(c.pos);l.y=Math.max(c.pos.y+.95,H(l.x,l.z)+1.15);const m=q.set(rue.x*.7,0,rue.z*.75).applyQuaternion(c.q).add(c.pos);if(yo?.p.g.visible)m.lerp(p,.35).setY(mz(c.pos.y,p.y+.6,.4));else m.y+=.1;cp.lerp(l,k);ct.lerp(m,k);const y=H(cp.x,cp.z)+.5;if(cp.y<y)cp.y=y;cam.position.copy(cp);cam.lookAt(ct);if(cam.view?.enabled)cam.clearViewOffset();const f=innerHeight>innerWidth?68:50;if(cam.fov!==f){cam.fov=f;cam.updateProjectionMatrix()}}};
  return C}
