// Escenas: el naufragio en la balsa y la pelea que rompe el pueblo
import * as THREE from 'three';
import {make} from './assets.js';
import {clamp,lerp,smooth,$} from './util.js';
import * as W from './world.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),UP=V(0,1,0);
let salta=false,suelta=null;
const espera=ms=>salta?Promise.resolve():new Promise(r=>{const t=setTimeout(r,ms);suelta=()=>{clearTimeout(t);r()}});
const cap=(n,t)=>{$('#cap b').textContent=n||'';$('#cap span').textContent=t||''};
const dice=async(n,t,ms)=>{if(salta)return;cap(n,t);await espera(ms||1100+t.length*52);cap()};
const abre=()=>{salta=false;$('#hud').hidden=true;$('#cap').hidden=false;cap();$('#skip').hidden=false;$('#skip').onclick=()=>{$('#skip').hidden=true;salta=true;suelta?.()}};
const cierra=()=>{$('#cap').hidden=true;cap();$('#cap i').style.opacity=0};
const rayo=G=>{if(salta)return;const i=$('#cap i');i.style.transition='none';i.style.opacity=.75;setTimeout(()=>{i.style.transition='opacity .5s';i.style.opacity=0},70);setTimeout(()=>G.sfx('trueno'),350)};
// donde va cada uno en la balsa: x, z, rumbo, postura
const SITIO={fausto:[0,2.35,0,'idle'],bruna:[-1.45,1.7,.2,'idle'],olga:[1.4,1.2,-.5,'crouch'],teo:[-1.45,.35,.9,'crouch'],maura:[1.45,.05,-.3,'idle'],ciro:[-.55,1.0,.1,'crouch'],vera:[1.4,-1.35,2.6,'crouch'],nico:[.6,1.95,-.1,'idle'],silas:[-1.4,-1.15,1.2,'crouch'],yo:[.1,-1.7,0,'idle']};
export const orilla=(x,h=.5)=>{let z=W.CAMP.z;while(W.at(x,z)>h&&z<480)z+=.4;return z};
export const RX=11;let rota;
// los restos quedan en la playa toda la partida
export function restos(scene){const z=orilla(RX,.35);rota=make('p_balsar');rota.position.set(RX,W.at(RX,z)-.02,z);rota.rotation.set(.05,.35,.03);scene.add(rota);return[RX,z,3.6]}
export async function naufragio(G){const{gen,player,scene,cam}=G,b=make('p_balsa'),P=V(-6,0,428),Q=new THREE.Quaternion(),q2=new THREE.Quaternion(),e=new THREE.Euler();scene.add(b);abre();G.titulo(18.4);W.MAR.u.value=2.1;let vel=2.2,plano=0,t0=0,llueve=1;rota.visible=false;
  const todos=[...gen,{q:{id:'yo'},set fijo(v){player.fijo=v}}];
  const mueve=dt=>{P.z-=vel*dt;P.x+=vel*.12*dt;const h=(x,z)=>W.waveH(P.x+x,P.z+z,G.T),y=(h(0,0)*2+h(0,2)+h(0,-2))/4;P.y=lerp(P.y,y+.05,clamp(dt*7));const rx=Math.atan2(h(0,2.4)-h(0,-2.4),4.8),rz=Math.atan2(h(2,0)-h(-2,0),4);e.set(-rx*.9,Math.PI,rz*.9);q2.setFromEuler(e);Q.slerp(q2,clamp(dt*4));b.position.copy(P);b.quaternion.copy(Q);
    for(const v of todos){const s=SITIO[v.q.id],o=V(s[0],.33,s[1]).applyQuaternion(Q).add(P);v.fijo={x:o.x,y:o.y,z:o.z,h:s[2]+Math.PI,m:s[3],q:Q.clone().multiply(q2.setFromAxisAngle(UP,s[2])),lib:1,mood:v.q.id==='nico'?1:3}}
    const fa=V(.5,2.1,.9).applyQuaternion(Q).add(P);G.farol(fa,17+Math.sin(G.T*11)*2);G.puff(fa.x,fa.y,fa.z,{c:['#ffb040','#ffd08a'],w:.05,sp:.05,l:.12,s:.07,e:3});
    if(llueve){const c=cam.position;for(let i=0;i<9;i++)G.puff(c.x+(Math.random()-.5)*26,c.y+7+Math.random()*4,c.z+(Math.random()-.5)*26,{c:['#b9cede','#93aabb'],sp:.4,up:-13,g:12,l:.8,s:.035});for(let i=0;i<3;i++)G.puff(P.x+(Math.random()-.5)*4,P.y+.2,P.z-3,{c:['#eafcff','#cfe6ee'],w:2,sp:3,up:3,g:9,l:.6,s:.07})}};
  G.guion=mueve;mueve(.02);
  const L=V(),C=V(),K=[()=>[V(P.x+15,P.y+5.5,P.z+13),V(P.x-1,1.6,P.z-6)],()=>[V(P.x+3.1,P.y+2.9,P.z-6.4),V(P.x,P.y+1.2,P.z)],()=>[V(P.x-5.6,P.y+2.3,P.z+.2),V(P.x+.2,P.y+1.25,P.z-.3)],()=>[V(P.x+.7,P.y+3.5,P.z+7.6),V(P.x,P.y+1.6,P.z-10)]];
  const toma=n=>{plano=n;t0=1};G.cine(()=>{const[a,c]=K[plano]();if(t0){C.copy(a);L.copy(c);t0=0}C.lerp(a,.06);L.lerp(c,.1);cam.position.copy(C);const w=W.waveH(C.x,C.z,G.T)+.6;if(cam.position.y<w)cam.position.y=w;cam.lookAt(L);cam.fov=50;cam.updateProjectionMatrix()});t0=1;
  await G.fade(false);G.sfx('ola');await dice('','Anoche el barco se partió en dos. Diez personas alcanzaron a subir a una balsa.',5200);rayo(G);
  toma(1);await dice('Don Fausto','¡Tierra! ¡Agárrense, tierra adelante!');await dice('Nico','¡No está en ningún mapa! ¡Esto es increíble!');
  toma(2);G.sfx('ola');await dice('Maura','Que conste que yo voté por esperar en el barco.');await dice('Olga','El barco está en el fondo, Maura.');rayo(G);await dice('Silas','¿Alguien perdió una billetera? …No, por nada. Por nada.');
  toma(3);vel=7;W.MAR.u.value=2.6;G.sfx('ola');await dice('Bruna','¡Ola! ¡OLA! ¡No se suelten!',2600);rayo(G);G.tiembla(.5);G.sfx('golpe');await G.fade(true);
  // la playa
  llueve=0;cap();G.guion=null;scene.remove(b);rota.visible=true;G.farol(null);W.MAR.u.value=1;G.titulo(null);const z0=orilla(RX,.35),A={};
  [...gen.map(v=>v.q.id),'yo'].forEach((id,i)=>{const x=RX-7.5+(i%5)*2.7+(i>4?1.2:0)+(id==='yo'?0:0),z=z0-2.2-(i>4?2.7:0)-(i%2)*.7;A[id]={x,z,h:i*1.9,up:0}});
  const pinta=dt=>{for(const v of todos){const a=A[v.q.id];if(a.li){continue}if(a.go){a.up=Math.min(1,a.up+dt*1.1)}const k=smooth(.05,.75,a.up),y=W.at(a.x,a.z);v.fijo={x:a.x,y:y+(1-k)*.16,z:a.z,h:a.h,rx:-(1-k)*1.5,m:a.up>0&&a.up<1?'getup':'idle',lib:1,mood:4}}};
  G.guion=pinta;pinta(.01);const yo=A.yo,hab=(id,d=2.3)=>{const a=A[id],an=a.h+.45;return[V(a.x+Math.sin(an)*d,W.at(a.x,a.z)+1.65,a.z+Math.cos(an)*d),V(a.x,W.at(a.x,a.z)+1.22,a.z)]};
  let T=()=>[V(RX+9,W.at(RX,z0)+4.6,z0+7),V(RX-2.5,W.at(RX,z0)+.5,z0-4)];const cam0=()=>{const[a,c]=T();if(t0){C.copy(a);L.copy(c);t0=0}C.lerp(a,.05);L.lerp(c,.06);cam.position.copy(C);cam.lookAt(L);cam.fov=46;cam.updateProjectionMatrix()};t0=1;G.cine(cam0);const a1=id=>{T=()=>hab(id);t0=1};
  await espera(700);await G.fade(false);await espera(1200);A.bruna.go=1;await espera(700);A.fausto.go=A.ciro.go=1;await espera(500);A.olga.go=A.nico.go=A.maura.go=1;await espera(400);A.teo.go=A.vera.go=A.silas.go=1;await espera(900);
  a1('bruna');await dice('Bruna','Siete, ocho, nueve… y diez. Estamos todos.');a1('ciro');await dice('Ciro','¿Todos vivos? ¿O todos, nomás?');a1('vera');await dice('Vera','Nadie sabe que estamos aquí. ¿Verdad?');
  yo.go=1;a1('yo');await dice('Bruna',`Tú, ${G.S.look.name||'el del fondo'}. Arriba. Pronto es de noche y hace falta fuego.`);
  // cada quien pasa a moverse solo
  await G.fade(true);G.guion=null;for(const v of gen){v.fijo=null;v.pon(A[v.q.id].x,A[v.q.id].z)}player.fijo=null;player.tp(yo.x,W.at(yo.x,yo.z)+.1,yo.z);player.face=Math.PI;G.cine(null);cam.fov=58;cierra()}
// la fiesta del farol termina mal
export async function pelea(G){const{gen,player,cam}=G,c=W.CAMP,A={},y=c.y;abre();const orden=['teo','silas','bruna','ciro','vera','fausto','maura','olga','nico'];const todos=[...gen];
  orden.forEach((id,i)=>{const a=(i+1)/10*6.283+.2;A[id]={x:c.x+Math.sin(a)*3.1,z:c.z+Math.cos(a)*3.1,h:a+Math.PI,m:'idle'}});const ay=.2;player.fijo={x:c.x+Math.sin(ay)*3.1,z:c.z+Math.cos(ay)*3.1,h:ay+Math.PI,m:'idle'};player.fijo.y=W.at(player.fijo.x,player.fijo.z);let fuga=0;
  G.guion=dt=>{if(fuga){fuga+=dt}for(const v of todos){const a=A[v.q.id];if(fuga){const s=a.s??=1.9+Math.random()*.7,k=clamp((fuga-1)*2);const o=Math.atan2(v.casa.x-a.x,v.casa.z-a.z);a.h+=Math.atan2(Math.sin(o-a.h),Math.cos(o-a.h))*clamp(dt*4);a.x+=Math.sin(a.h)*s*k*dt;a.z+=Math.cos(a.h)*s*k*dt;v.anda=k*s}v.fijo={x:a.x,y:W.at(a.x,a.z),z:a.z,h:a.h,m:'idle',mood:a.mood,lib:1}}};G.guion(.01);
  const C=V(),L=V();let t0=1,T=()=>{const a=G.T*.09;return[V(c.x+Math.sin(a)*7.6,y+3.4,c.z+Math.cos(a)*7.6),V(c.x,y+1,c.z)]};G.cine(()=>{const[a,b]=T();if(t0){C.copy(a);L.copy(b);t0=0}C.lerp(a,.06);L.lerp(b,.08);cam.position.copy(C);cam.lookAt(L);cam.fov=46;cam.updateProjectionMatrix()});
  const a1=id=>{const a=A[id],n=a.h+.4;a.mood=2;T=()=>[V(a.x+Math.sin(n)*2.2,W.at(a.x,a.z)+1.62,a.z+Math.cos(n)*2.2),V(a.x,W.at(a.x,a.z)+1.24,a.z)];t0=1};
  await G.fade(false);await dice('','El farol del muelle quedó encendido. Hay fuego, coco asado y, por una noche, diez personas contentas.',5200);
  a1('teo');await dice('Teo','Perdón que interrumpa. Conté los cocos. Faltan once.');a1('silas');await dice('Silas','¿Y por qué me miras a mí? …Está bien, dos fueron míos.');a1('bruna');await dice('Bruna','A mí me falta el ancla, que pesa más que él. Las marcas en la arena van hasta donde duermes, Olga.');a1('olga');await dice('Olga','¿A mí? Pregúntale a Vera qué hace de noche con el motor.');a1('vera');await dice('Vera','Cuidarlo de Ciro. Ciro anota todo en una libreta.');a1('ciro');await dice('Ciro','¡Anoto porque nadie dice la verdad! ¿Capitán, por qué no cuenta lo de la radio?');a1('fausto');await dice('Don Fausto','…La radio se mojó.');a1('maura');await dice('Maura','Entonces votemos. ¿Quién tiene la culpa?');
  T=()=>[V(c.x+5,y+4.6,c.z+6.4),V(c.x,y+1,c.z)];t0=1;G.shake(.1);const s0=salta;salta=false;const r=await G.charla('Todos te miran a ti','Nueve dedos apuntan a nueve personas distintas. Alguien tiene que decir algo.',['Pedir calma','Darle la razón a Teo','No decir nada']);salta=s0;
  for(const v of gen)v.s.conf=clamp(v.s.conf+[4,v.q.id==='teo'?14:-4,-1][r],0,100);
  await dice(['Nico','Silas','Bruna'][r],['Calma, sí… Es lo que dijo el capitán antes de la piedra.','Claro. Tú y el reloj. Qué sorpresa.','Eso. Callarse también es votar.'][r]);
  a1('bruna');await dice('Bruna','Se terminó. Me llevo mi pieza y me voy a mi costa. Que cada quien se cuide de los demás.');fuga=1;for(const v of gen)A[v.q.id].mood=2;T=()=>[V(c.x+2,y+7+Math.min(fuga,9)*1.1,c.z+13),V(c.x,y+1,c.z-7)];t0=1;await dice('','Uno por uno, cada cual tomó un pedazo del barco y se fue por su lado.',6500);
  await G.fade(true);G.guion=null;for(const v of todos){v.fijo=null;v.anda=0}player.fijo=null;player.tp(c.x+1.6,W.at(c.x+1.6,c.z+4)+.1,c.z+4);player.face=Math.PI;cap();
  await G.luces9();cierra();G.cine(null);cam.fov=58}
// ---------- final: el barco sale y la isla se enciende ----------
export const FINALES={diez:['Lo nuestro','Diez llegaron y diez se fueron. Nadie supo explicarle al guardacostas de quién era cada cosa.'],casi:['Casi todos','Hubo sitio de sobra. Eso fue lo más difícil de mirar.'],pareja:['Dos en un barco para diez','Se llevaron el barco entero. Las otras ocho sillas hicieron ruido todo el viaje.'],solo:['Lo tuyo es mío','Te llevaste todas las piezas, todo el barco y todo el silencio.'],rey:['El precio del fuerte','Tu casa aguantó hasta el final. No había nadie afuera intentando entrar.'],quedas:['Alguien tenía que quedarse','El volcán gruñó tres días y después se durmió. La isla, por fin, no era de nadie.']};
const CUBIERTA=[[0,3.0],[-1.1,2.2],[1.1,1.5],[-1.0,1.2],[.95,-.4],[-1.0,-.5],[.35,2.1],[-.2,.5],[.5,.7],[-.45,1.8]];
export async function zarpa(G,tipo,van){const{cam,player,gen,barco}=G,g=barco.g,V0=g.position.clone(),P=V0.clone(),me=tipo!=='quedas';barco.sale=1;abre();G.titulo(18.15);
  const L=[...van.map(v=>v.vec)];if(me)L.push({q:{id:'yo'},set fijo(v){player.fijo=v}});let vel=0,vira=0;const q=new THREE.Quaternion(),e=new THREE.Euler(),q2=new THREE.Quaternion();
  const D=W.spots.dock;if(!me)player.fijo={x:D.x,y:1.05,z:D.z+15.5,h:0,m:'idle',mood:1};for(const v of gen)if(!van.some(o=>o.vec===v))v.fijo=!me&&v.q.id===G.par?{x:D.x+1,y:1.05,z:D.z+15.4,h:-.2,m:'idle',mood:1,lib:1}:{x:0,y:-40,z:0,h:0,no:1,lib:1};
  const anda=dt=>{vel=Math.min(vel+dt*.25,vira?3.2:0);P.z+=vel*dt;P.x+=vel*dt*.22;const t=G.T,h=(x,z)=>W.waveH(P.x+x,P.z+z,t);P.y=lerp(P.y,(h(0,0)*2+h(0,3)+h(0,-3))/4+.42,clamp(dt*5));e.set(-Math.atan2(h(0,3)-h(0,-3),6)*.7,Math.min(.22,vel*.07),Math.atan2(h(1.6,0)-h(-1.6,0),3.2)*.5);q.setFromEuler(e);g.position.copy(P);g.quaternion.copy(q);
    L.forEach((v,i)=>{const s=CUBIERTA[i],o=V(s[0],.475,s[1]).applyQuaternion(q).add(P);v.fijo={x:o.x,y:o.y,z:o.z,h:0,m:'idle',q:q.clone().multiply(q2.setFromAxisAngle(UP,vira>1?Math.PI+(i%3-1)*.4:(i%4-1.5)*.5)),lib:1,mood:vira>1?3:1}});
    if(vel>.4)for(let i=0;i<3;i++)G.puff(P.x+(Math.random()-.5)*2.4,P.y-.3,P.z-4.8,{c:['#eafcff','#cfe6ee'],w:1,sp:2,up:1.2,g:6,l:.8,s:.08});if(vel>.2&&Math.random()<dt*10)G.puff(P.x+.4,P.y+3.4,P.z-2.7,{c:['#5a5754','#77746f'],w:.1,sp:.3,up:1.4,l:3,s:.16,gr:2})};G.guion=anda;anda(.02);
  const C=V(),A=V();let t0=1,T=()=>[V(P.x-9.5,4.6,P.z+9),V(P.x,1.4,P.z-1)];G.cine(()=>{const[a,b]=T();if(t0){C.copy(a);A.copy(b);t0=0}C.lerp(a,.05);A.lerp(b,.07);cam.position.copy(C);const w=W.waveH(C.x,C.z,G.T)+.7;if(cam.position.y<w)cam.position.y=w;cam.lookAt(A);cam.fov=50;cam.updateProjectionMatrix()});
  await G.fade(false);const di=van.find(v=>v.id==='fausto'),ni=van.find(v=>v.id==='nico'),br=van.find(v=>v.id==='bruna'),si=van.find(v=>v.id==='silas'),n=G.S.look.name||'Náufrago';
  await dice('',me?van.length>=9?'Diez personas suben por el mismo muelle. Nadie empuja.':van.length>1?`Suben ${van.length+1}. Los demás miran desde la orilla, o no miran.`:van.length?`Suben dos. ${van[0].n} deja la mano en la baranda hasta que subes.`:'Sueltas la amarra. No hay nadie para tirártela.':'Les das el timón. Nadie entiende por qué, y nadie pregunta dos veces.',5200);
  vira=1;G.sfx('horn');if(di)await dice('Don Fausto','Rumbo sur. Dos grados a la derecha de donde yo diría.');else if(br)await dice('Bruna','La marea está a favor. Por una vez.');else if(me&&!van.length)await dice(n,'Listo. Es todo mío.');
  if(si)await dice('Silas','¿Alguien contó las cucharas antes de salir? Pregunto por curiosidad.');if(ni)await dice('Nico','¡La dibujé entera! ¡Existe! ¡Tía, llego tarde pero llego!');
  await espera(1200);vira=2;G.erupcion(1);G.sfx('trueno');G.tiembla(.45);T=()=>[V(P.x-3.8,P.y+3.4,P.z+8.6),V(P.x+16,8,P.z-60)];t0=1;await dice('',me?'Detrás, la isla se abre en dos. El volcán devuelve todo lo que le guardaron.':'El volcán se enciende a tu espalda. No te das vuelta enseguida.',5600);G.sfx('temblor');G.tiembla(.3);
  if(van.length>2)await dice(van[1].n,'¿Y las casas? ¿Y los pozos? …Bueno. Tampoco eran tan lindas.');
  if(me)T=()=>[V(P.x+7,9,P.z+40),V(P.x+13,9,P.z-60)];else T=()=>[V(D.x+2.1,2.75,D.z+11.2),V(D.x+3,1.9,D.z+34)];t0=1;await dice('',FINALES[tipo][1],7000);await G.fade(true);cap();
  G.guion=null;G.erupcion(0);for(const v of gen)v.fijo=null;player.fijo=null;barco.sale=0;g.position.copy(V0);G.titulo(null);G.cine(null);cam.fov=58;cierra()}
