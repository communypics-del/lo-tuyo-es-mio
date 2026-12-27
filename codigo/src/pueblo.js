// Los otros nueve: quienes son, que dicen, y como se mueven por el campamento y despues por su zona
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {Character,DEFAULT} from './character.js';
import {clamp,damp,angDamp} from './util.js';
import {charla} from './ui.js';
import {make} from './assets.js';
import {VIDAS,HALLAZGO,DICE} from './vidas.js';
import {Ladron,SIL0} from './vecino.js';
import {PIEZAS} from './cosas.js';
import * as W from './world.js';
const D=o=>({...DEFAULT,pack:0,...o}),di=a=>a[Math.random()*a.length|0],near=(a,x,z)=>Math.hypot(a.x-x,a.z-z);
const mujer={shoulders:.35,chest:.7,waist:.75,hips:.75,legs:.6,head:.35,jaw:.32,chin:.45,eyeSize:.68,lips:.6,brow:.4,beard:0};
// res: lo que consigue si le pides ayuda; zona: angulo y radio de su rincon despues de la pelea
export const GENTE=[
{id:'bruna',n:'Bruna',res:['stone',8],zona:[2.45,.80,'la costa oeste'],look:D({...mujer,pron:1,height:.72,muscle:.75,shoulders:.6,chest:.55,skin:4,hair:8,hairC:0,eye:0,top:2,topC:8,bottom:5,bottomC:3,shoes:0,shoesC:7,hat:3,hatC:1,scar:1,mood:0}),
 hola:'Bruna. Pesco. Pescaba. Perdí la red, el bote y la paciencia, en ese orden.\n\nSi vas a quedarte ahí de pie, sostén algo.',
 yo:'Veinte años en el mar y me hunde un barco de turismo. El ancla era buena. El capitán, no tanto. No se lo digas a Fausto. O díselo.',
 a:['El mar no te odia. No le importas. Es distinto y es peor.','Si el viento gira al norte, guarda la leña. Si no gira, guárdala igual.','Silas me pidió prestado un cuchillo. Le presté una cuchara. Vamos viendo.'],
 b:['¿Ves mi costa? Es mía hasta donde llega la sombra de esa piedra. A mediodía soy pobre.','No extraño a nadie. Pregunté por todos, pero porque estaba aburrida.','Me llevé el ancla. Pesa ciento veinte kilos. No me arrepiento, pero mi espalda sí.'],
 si:'Cuando se partió el barco conté cabezas en el agua. Conté diez. Llevo días contando de nuevo cada noche. No se lo cuentes a nadie.'},
{id:'olga',n:'Olga',res:['iron',2],zona:[-.95,.62,'el llano del noreste'],look:D({...mujer,pron:1,height:.45,weight:.6,muscle:.6,chest:.6,waist:.45,wrinkles:.75,skin:1,hair:12,hairC:7,eye:5,glasses:1,top:4,topC:3,bottom:5,bottomC:7,shoes:0,shoesC:8,mood:0,brow:.6}),
 hola:'Olga, jefa de máquinas. La mitad del motor quedó en el agua y la otra mitad la tengo pensada.\n\nLa camioneta de la playa arranca. No todavía, pero arranca.',
 yo:'Avisé tres veces que la caldera estaba mal. Por escrito. El informe lo tengo yo. El problema lo tuvimos todos.',
 a:['Todo se arregla con alambre, menos la gente. A la gente le falta el tornillo de fábrica.','Si algo hace ruido, está vivo. Preocúpate cuando se calle.','¿Encontraste la batería, la correa y el bidón? Están cerca del barco. Las cosas caen donde caen.'],
 b:['Tengo el motor aquí. Entero. No te lo presto ni para mirarlo.','Se vive mejor sola. El motor no opina.','¿Sabes qué hace falta para salir de esta isla? Diez piezas y diez personas que se hablen. Tenemos las piezas.'],
 si:'El informe dice que fue culpa de la caldera. Lo que no dice es que esa noche la que estaba de guardia era yo.'},
{id:'teo',n:'Teo',res:['wood',10],zona:[.72,.60,'la pradera del este'],look:D({pron:2,height:.62,weight:.3,muscle:.35,skin:2,hair:11,hairC:2,eye:1,glasses:2,top:3,topC:6,innerC:4,bottom:0,bottomC:8,shoes:1,shoesC:7,mood:4,beard:1,browTilt:.7}),
 hola:'Teo. Son las… bueno, se me mojó el reloj. Es alrededor de ahora.\n\n¿Tú tienes un plan? Yo hice una lista de planes. Está mojada también.',
 yo:'Relojero. Cuarta generación. Mi bisabuelo decía que el tiempo pone todo en su lugar. Nunca aclaró que el lugar podía ser este.',
 a:['Hice turnos para cuidar el fuego. Nadie los respeta. Yo los hago todos. Está saliendo bien, en ese sentido.','He contado los cocos. No voy a decir nada. Pero he contado los cocos.','Si nos organizamos, en once días tenemos muelle. Si no, en once días tenemos la misma charla.'],
 b:['Vienes tarde. No importa. Bueno, importa, pero no importa.','La hélice la limpio todos los días a las siete. Creo que son las siete.','Aquí todo está ordenado. Por fin. Es horrible.'],
 si:'El reloj se paró a las dos y diez. No es que se mojó. Lo paré yo. Quería que quedara anotado en algún lado.'},
{id:'maura',n:'Maura',res:['coco',3],zona:[3.86,.84,'la selva del noroeste'],look:D({...mujer,pron:1,height:.58,weight:.42,skin:6,hair:13,hairC:0,eye:0,top:7,topC:4,over:2,overC:6,bottom:6,shoes:4,shoesC:7,jewel:1,mood:0,lips:.7}),
 hola:'Maura. Fui jueza. Aquí no hay ley, así que por ahora hay sentido común, y ya van dos faltas.\n\nTú pareces razonable. Lo voy a anotar en lápiz.',
 yo:'Iba de vacaciones, por primera vez en doce años. Me llevé un solo expediente. Uno. Y resulta que tres de los nombres están en esta playa.',
 a:['Propongo que las cosas sean de todos. Silas propuso que las de los demás sean de todos.','Todo grupo necesita tres reglas. Con cuatro empiezan las excepciones.','Alguien durmió con las cocoteras a la espalda. No acuso. Observo.'],
 b:['Esta es mi zona. Hay un cartel. El cartel tiene incisos.','La bomba de agua es prueba material. No sale de aquí.','Dictaminé que tenía razón. Fue unánime. Estaba sola.'],
 si:'El expediente es de Vera, de Silas y mío. El mío lo escribí yo. Condené a alguien que no era. Por eso doce años sin vacaciones.'},
{id:'ciro',n:'Ciro',res:['coco',4],zona:[1.85,.62,'el claro del oeste'],look:D({pron:2,height:.4,weight:.85,muscle:.45,hips:.6,skin:3,hair:3,hairC:1,eye:0,beard:2,top:0,topC:2,print:4,bottom:3,bottomC:4,shoes:3,shoesC:7,hat:1,hatC:6,mood:1,freckles:.3}),
 hola:'¡Ciro! Cocinero, y amigo de todos hasta que se demuestre lo contrario. ¿Ya hablaste con Vera? ¿Qué te dijo? ¿Nada? ¡Justamente!',
 yo:'Catorce años en cocinas de barco. Se aprende una cosa: la gente le miente al capitán, al médico y al marido. Al cocinero, no. El cocinero sabe lo que comes a las tres de la mañana.',
 a:['Con coco hago once platos. Todos saben a coco.','Olga habla dormida. Dice números. Yo no escucho, eh. Anoto.','Entre tú y yo: Fausto no pregunta por la radio. ¿No te parece raro que no pregunte por la radio?'],
 b:['¿Hambre? Tengo de todo. Coco. Tengo coco.','Me dijeron que hablaste con alguien antes de venir aquí. No me ofende. ¿Con quién?','El silencio de este lugar es precioso. No lo soporto. Quédate.'],
 si:'La libreta de chismes está casi vacía. Escribo las cosas buenas que veo de la gente, para no olvidarlas. No se lo digas a nadie, tengo una reputación.'},
{id:'vera',n:'Vera',res:['oro',1],zona:[-1.78,.86,'el acantilado del norte'],look:D({...mujer,pron:1,height:.68,weight:.38,skin:0,hair:10,hairC:6,eye:2,top:9,topC:8,innerC:8,bottom:0,bottomC:8,shoes:4,shoesC:8,jewel:3,mood:0,brow:.55,browTilt:.3,lips:.7}),
 hola:'Vera. Con eso alcanza.\n\nBonito nombre el tuyo, ¿es el verdadero? No contestes. Es una pregunta para que te quedes pensando.',
 yo:'¿A qué me dedico? Viajo. ¿Por qué? Depende de quién venga detrás. Tengo un pasaporte precioso. Tengo varios.',
 a:['Ciro cree que oculto algo. Ciro oculta que no sabe qué.','Dormí de espaldas al mar. Es más fácil verlos venir desde la tierra.','No me mires así. Yo también conté los cocos.'],
 b:['Nadie llega a esta costa por casualidad. Así que dime.','La brújula no apunta al norte. Apunta a lo que uno quiere. Es mentira, pero mira cómo la miraste.','Tardaste más de lo que pensaba. Y menos de lo que quería.'],
 si:'Vera es el nombre del cuarto pasaporte. El primero se lo tragó el mar y casi me puse a llorar. Me llamaba Rosario. No lo uses. O sí, pero bajito.'},
{id:'nico',n:'Nico',res:['wood',8],zona:[2.13,.34,'el pie de la montaña'],look:D({pron:2,height:.6,weight:.4,muscle:.5,skin:5,hair:7,hairC:0,eye:1,top:5,topC:0,bottom:1,bottomC:7,shoes:1,shoesC:1,pack:1,packC:2,mood:1,eyeSize:.7}),
 hola:'¡Nico! Cartógrafo. Bueno, me faltaban dos materias. Esta isla no está en ningún mapa, ¿te das cuenta? ¡En ninguno! Es lo mejor que me pasó en la vida. Perdón. Sé que es un mal momento.',
 yo:'Veintiséis años y lo más lejos que había ido era la casa de mi tía. Le dije que volvía el domingo. No aclaré cuál.',
 a:['Si subes a la montaña, cuéntame todo. Yo subiría, pero la altura y yo estamos distanciados.','Le puse nombre a todas las playas. A esta le puse Playa. Me faltaba práctica.','Hay caminos viejos. ¿Quién hace caminos en una isla vacía?'],
 b:['Estoy al pie de la montaña porque arriba da vértigo y abajo están ustedes.','Mira, este es el mapa nuevo. Tiene fronteras. Las odio, pero me quedaron derechas.','La mina está en el mapa. Lo que hay detrás de las tablas, no. Dejé un signo de pregunta grande.'],
 si:'Las cartas de navegación las tengo yo. Las tenía ya en el barco. Estábamos dos grados fuera de rumbo. Me di cuenta y me dio vergüenza corregir al capitán.'},
{id:'fausto',n:'Don Fausto',res:['stone',6],zona:[.33,.86,'la punta este'],look:D({pron:2,height:.55,weight:.62,muscle:.4,skin:1,hair:1,hairC:8,eye:4,beard:4,wrinkles:1,top:1,topC:8,innerC:6,bottom:0,bottomC:6,shoes:0,shoesC:8,hat:1,hatC:3,mood:4,brow:.8,nose:.7}),
 hola:'Fausto. Capitán. Era capitán. Uno es capitán mientras tiene barco, y mira.\n\nSi necesitas que alguien mande, no me lo pidas a mí.',
 yo:'Cuarenta y un años sin perder ni una taza. Y una noche, todo. El diario de a bordo se salvó. Es lo único que hubiera preferido perder.',
 a:['¿La radio? Se mojó. No la toques. Se mojó, te digo.','Los barcos avisan. Uno es el que no quiere oír.','Buen fuego. Cuando yo mandaba, los fuegos no me salían así.'],
 b:['Desde esta punta se ve el barco. No me mudo.','La radio funciona. Ya está, lo dije. Funciona desde el primer día.','No vengas a perdonarme. Trae café, si acaso. Ah, no hay. Bueno. Siéntate igual.'],
 si:'Llamé por radio la segunda noche. Contestaron. Preguntaron quién hablaba y corté. Si nos rescatan, alguien va a tener que explicar lo que pasó. Y ese soy yo.'}];
// Silas durante el pueblo
export const SILAS_P={id:'silas',n:'Silas',res:['wood',6],zona:[.1,.9,'la costa este'],
 hola:'Silas. Mucho gusto. Todo lo que ves en la arena es mío, menos lo que no.\n\n¿Qué traes en los bolsillos? Pregunto por preguntar.',
 yo:'Comerciante. Compro cosas que nadie vende y vendo cosas que nadie compró. El resto es papeleo.',
 a:['Llevo tres días hablando con un cangrejo y empieza a tener razón él.','Yo guardaría la leña bajo llave. No por mí. Por gente como yo.','Este pueblito está quedando lindo. ¿A nombre de quién lo ponemos?'],b:['…'],si:'Todos soltaron algo cuando se partió el barco. Yo solté una mano. Otro día te cuento de quién.'};
const nuevo=()=>({...SIL0(),conf:30,ay:0,rob:0,tier:0,da:0,fav:0,vis:0,pag:0});
export class Vecino extends Ladron{
  constructor(G,q,i,ajeno){super();this.G=G;this.q=q;this.i=i;this.id=q.id;this.n=q.n;const S=G.S;this.s=S.gente[q.id]=Object.assign(nuevo(),S.gente[q.id]);Object.assign(this,{pieza:VIDAS[q.id].pieza,v:VIDAS[q.id],st:'rutina',tm:0,R:null,huella:'huellas que van hacia '+(q.zona?.[2]||'el este')});if(ajeno){this.ch=ajeno.ch;this.p=ajeno.p;this.px=ajeno.px;this.body=ajeno.body;this.aj=1}else{this.ch=new Character(q.look);this.px=G.pixel(this.ch);G.scene.add(this.ch.root);this.ch.root.visible=false;this.p=new THREE.Vector3();this.body=G.world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(0,400+i*3,0));G.world.createCollider(RAPIER.ColliderDesc.capsule(.52,.26),this.body)}
    this.px.lento=i+1;this.h=i*2.1;this.sp=0;this.tm=Math.random()*6;this.ac=0;this.w=null;this.m='idle'}
  pon(x,z){this.p.set(x,this.G.obra.altoSuelo(x,z,W.at(x,z)+1),z);this.w=null}
  // puntos donde anda segun la etapa y la hora
  paso(dt){const G=this.G,S=G.S,p=this.p,r=this.ch.root,c=G.cam.position,D=near(p,c.x,c.z);if(this.s.muerto){r.visible=false;return}if(S.reparto&&!this.fijo){this.al=Math.max(0,(this.al||0)-dt);super.paso(dt);return}let to=null,sp=0,mode='idle',look=null;this.tm+=dt;
    const f=this.fijo;if(f){p.set(f.x,f.y,f.z);this.h=f.h;this.sp=this.anda||0;mode=f.m||'idle'}
    else{const pl=G.player.p,d=near(p,pl.x,pl.z),noche=S.time>19.6||S.time<6.4;
      if(this.hab){look=pl}
      else if(G.fase()==='pueblo'&&noche&&S.fire){const a=this.i*.698+.35,x=W.CAMP.x+Math.sin(a)*2.9,z=W.CAMP.z+Math.cos(a)*2.9;if(near(p,x,z)>.5){to={x,z};sp=1.5}else{look=W.CAMP;mode=this.i%3?'crouch':'idle'}}
      else if(d<3.2&&G.quieto()){look=pl;if(d<1){to={x:p.x+(p.x-pl.x)*3,z:p.z+(p.z-pl.z)*3};sp=1}}
      else{if(!this.w||this.tm>this.w.t){this.tm=0;this.w=G.punto(this)}if(near(p,this.w.x,this.w.z)>.7&&this.tm<22){to=this.w;sp=this.w.v||1.3}else{mode=this.w.m||'idle';look=this.w.l;if(!this.lleg){this.lleg=1;this.tm=0}}}
      if(to){this.lleg=0;let a=Math.atan2(to.x-p.x,to.z-p.z);const ev=(x,z,R)=>{const q=near(p,x,z);if(q<R){const b=Math.atan2(p.x-x,p.z-z);let e=b-a;e=Math.atan2(Math.sin(e),Math.cos(e));a+=(e>0?1:-1)*Math.min(Math.abs(e),1.5)*clamp((R-q)/R*2.2)}};
        for(const o of G.obst)if(near(p,o[0],o[1])<o[2]&&near(to,o[0],o[1])>.2)ev(o[0],o[1],o[2]);for(const q of W.trees)if(q.alive&&Math.abs(q.x-p.x)<1.6&&Math.abs(q.z-p.z)<1.6)ev(q.x,q.z,1.6);for(const q of W.rocks)if(!q.off&&Math.abs(q.x-p.x)<q.s+1.2&&Math.abs(q.z-p.z)<q.s+1.2)ev(q.x,q.z,q.s+1.2);const t=G.truck.p1;if(near(p,t.x,t.z)<3.2)ev(t.x,t.z,3.2);
        this.h=angDamp(this.h,a,7,dt);this.sp=damp(this.sp,sp,6,dt)}else{this.sp=damp(this.sp,0,12,dt);if(look&&mode!=='swim')this.h=angDamp(this.h,Math.atan2(look.x-p.x,look.z-p.z),6,dt)}
      if(this.sp>.05){const x=p.x+Math.sin(this.h)*this.sp*dt,z=p.z+Math.cos(this.h)*this.sp*dt;if(W.at(x,z)>.25){p.x=x;p.z=z}else this.w=null}p.y=damp(p.y,G.obra.altoSuelo(p.x,p.z,p.y),14,dt)}
    this.body.setNextKinematicTranslation({x:p.x,y:p.y+.85+(f&&f.lib?60:0),z:p.z});r.position.set(p.x,p.y+.025,p.z);if(f?.q)r.quaternion.copy(f.q);else r.rotation.set(f?.rx||0,this.h,0,'YXZ');r.visible=D<140&&!G.dentro()&&!(f&&f.no);if(!r.visible)return;
    // de lejos se anima cada pocos cuadros
    this.ac+=dt;this.nf=(this.nf||0)+1;const cada=D>45?4:D>18?2:1;if((this.nf+this.i)%cada)return;this.ch.update(Math.min(this.ac,.1),{mode:this.sp>.25?'walk':mode,speed:this.sp,k:((this.tm+this.i*.21)/.62)%1,look:0,vy:0,mood:f?.mood??(this.hab?(this.s.conf>50?1:undefined):undefined)});this.ac=0}
  async habla(){if(this.G.S.reparto)return this.hablaZ();const G=this.G,S=G.S,s=this.s,q=this.q,N=q.n,pueblo=true,c=(t,o)=>charla(N,t,o),mas=d=>s.conf=clamp(s.conf+d,0,100);this.hab=1;let h;
    try{if(!s.met){s.met=1;s.ult=S.day;G.xp(12);const r=await c(q.hola,['Mucho gusto','¿Y qué hacías en el barco?','Ahora no puedo hablar']);if(r===1){mas(5);await c(q.yo,['Entiendo'])}else if(r===2)mas(-2);else mas(3);return}
      h=pueblo?di(q.a):di(q.b);if(s.ult!==S.day){s.ult=S.day;mas(3)}
      for(let v=0;v<10;v++){const o=[],f=[],add=(t,x)=>{o.push(t);f.push(x)};add('Charlar',async()=>{await c(di(pueblo?q.a:q.b),['Ya veo'])});if(!s.yo)add('Preguntarle por su vida',async()=>{s.yo=1;mas(4);await c(q.yo,['Gracias por contarme'])});
        if(s.ay!==S.day)add('Pedirle una mano',async()=>{if(s.conf<25){await c('Hoy no. Y mañana lo veo.',['Está bien']);return}s.ay=S.day;const n=G.give(q.res[0],q.res[1]);G.drawInv();G.sfx('pick');await c(n?'Toma: '+n+' de '+G.NAMES[q.res[0]].toLowerCase()+'. Lo junté esta mañana.':'Te daría algo, pero no te entra nada más encima.',['Gracias, '+N])});
        const g=[['coco',1,4],['iron',3,7],['oro',2,8]].filter(x=>S.inv[x[0]]>=x[1]);if(g.length)add('Regalar algo',async()=>{const r=await c('¿Es para mí?',[...g.map(x=>x[1]+' de '+G.NAMES[x[0]].toLowerCase()),'Mejor otro día']),x=g[r];if(!x)return;S.inv[x[0]]-=x[1];G.drawInv();mas(x[2]);G.sfx('pick');await c(di(['No hacía falta. Pero no te lo devuelvo.','Vas a lograr que me caigas bien.','Gracias. En serio. Me lo guardo antes de que lo vea Silas.']),['De nada'])});
        if(s.conf>=50&&!s.si)add('Hablar en serio',async()=>{s.si=1;mas(8);G.xp(25);await c(q.si,['Queda entre nosotros'])});add('Irse',null);const z=await c(h,o);if(!f[z])break;await f[z]();h=di(['¿Algo más?','Dime.','Aquí estoy.'])}
    }finally{this.hab=0;G.save()}}
  // ---------- en su zona ----------
  rutina(dt,t,d,pl){const h=this.casa,p=this.p;if(this.al>0){if(d<1.7){this.al=0;this.G.empujon(this)}return{to:pl,sp:4.4}}if(t>21.5||t<6.5){const x=h.x-2,z=h.z-1.2;return near(p,x,z)>.7?{to:{x,z},sp:1.4}:{mode:'crouch',look:h}}
    if(!this.w||this.tm>(this.w.t||12)){this.tm=0;this.w=this.G.punto(this)}return near(p,this.w.x,this.w.z)>.8&&this.tm<14?{to:this.w,sp:1.3}:{mode:this.w.m||'idle',look:this.w.l||h}}
  // campamento: crece con los dias y cuando le roban
  armar(){const G=this.G,b=this.casa,g=this.rancho=new THREE.Group(),p=(n,x,z,ry=0,s=1)=>{const o=make(n);o.position.set(b.x+x,W.at(b.x+x,b.z+z),b.z+z);o.rotation.y=ry;o.scale.setScalar(s);g.add(o);return o};p('campfire',0,0);p('tent',-3.2,-2.6,.7);p('log',1.9,-.3,1.4);p('chest',2.6,-2.8,-.5);p(this.i%2?'barrel':'crate',3.7,-2.1,this.i*2,.8);this.baul=new THREE.Vector3(b.x+2.6,0,b.z-2.8);
    this.pz=p('z_'+this.pieza,-1.6,3.1,this.i);this.pzp=this.pz.position;this.cruz=p('tumba',.2,2.2,.3);this.muros=[];for(let i=0;i<9;i++){if(i===2)continue;const a=i/9*6.283+.35,R=5.6,x=Math.cos(a)*R,z=Math.sin(a)*R;const m=[0,1,2].map(k=>{const o=p('p_empalizada'+k,x,z,-a+Math.PI/2);o.position.y=Math.min(W.at(b.x+x,b.z+z),W.at(b.x+x+Math.sin(a),b.z+z-Math.cos(a)),W.at(b.x+x-Math.sin(a),b.z+z+Math.cos(a)))+.1;return o});this.muros.push([m,b.x+x,b.z+z,-a+Math.PI/2])}
    {const a=2/9*6.283+.35,x=b.x+2.3+Math.cos(a)*.6,z=b.z-1.1;this.tr={x,z,t:this.v.trampa};this.trm=p(this.v.trampa==='red'?'p_red':'p_latas',x-b.x,z-b.z,.8)}G.scene.add(g);this.pinta()}
  pinta(){const S=this.G.S,s=this.s;this.rancho.visible=!!S.reparto;this.pz.visible=!s.llevo;this.cruz.visible=!!s.muerto;this.trm.visible=!s.muerto&&this.trok!==S.day;const t=s.tier;for(const m of this.muros){m[0].forEach((o,k)=>o.visible=t===k+1);if(S.reparto&&t&&!m[4]){m[4]=this.G.world.createCollider(RAPIER.ColliderDesc.cuboid(1.25,1.3,.16).setTranslation(m[1],W.at(m[1],m[2])+1,m[2]).setRotation({x:0,y:Math.sin(m[3]/2),z:0,w:Math.cos(m[3]/2)}))}}}
  // pisas su trampa
  vigila(){const G=this.G,S=G.S,s=this.s,pl=G.player.p;if(!S.reparto||s.muerto||s.conf>=60||this.trok===S.day||near(pl,this.tr.x,this.tr.z)>1||this.st!=='rutina')return;this.trok=S.day;this.pinta();if(this.tr.t==='latas'){G.sfx('latas');G.toast('¡Latas! '+this.n+' te oyó.')}else{G.sfx('crash');G.toast('¡Una red! '+this.n+' también sabe poner trampas.');G.enreda()}if(this.cerca<40&&this.st==='rutina')this.al=14}
  get ve(){const S=this.G.S,dor=S.time>21.5||S.time<6.5;return!this.s.muerto&&this.st==='rutina'&&this.cerca<(dor?2.4:this.G.lluvia()?6.5:11)}
  async pillado(){const G=this.G,s=this.s;s.conf=clamp(s.conf-22,0,100);G.sfx('no');await charla(this.n,di(['¡Eh! ¡Las manos donde las vea!','¿Se te perdió algo ahí adentro? Porque es mío.','Yo creí en ti. Un rato. Esta mañana.']),['Puedo explicarlo','Irte']);this.al=6}
  async hurta(){const G=this.G,S=G.S,s=this.s;if(!s.muerto&&s.hd===S.day){G.toast('Ya no queda nada en este baúl');return}if(this.ve)return this.pillado();s.hd=S.day;G.xp(15);let t='';if(s.robo){t='Recuperas lo tuyo: '+this.devuelve(1)}else{s.rob++;s.falta=1;const a=[['wood',8],['coco',2],['iron',2+s.tier*2],['oro',1+s.tier]].map(([k,n])=>[k,G.give(k,n)]).filter(x=>x[1]);t='Te llevas '+a.map(([k,n])=>n+' de '+G.NAMES[k].toLowerCase()).join(', ')+'. Nadie te vio.'}G.drawInv();G.sfx('pick');G.toast(t)}
  puedeLlevar(){return!PIEZAS[this.pieza][1]||this.G.chataCerca(this.pzp,15)}
  async lleva(){const G=this.G,s=this.s;if(!this.puedeLlevar()){G.toast('Pesa demasiado. Acerca la chata.');G.sfx('no');return}if(!s.da&&!s.muerto){if(this.ve)return this.pillado();s.conf=clamp(s.conf-24,0,100);s.rob+=2;s.falta=1;G.toast('Te la llevas sin que te vean. '+this.n+' se va a dar cuenta.')}s.llevo=1;this.pinta();G.pieza(this.pieza)}
  async hablaZ(){const G=this.G,S=G.S,s=this.s,q=this.q,v=this.v,N=q.n,c=(t,o)=>charla(N,t,o),amor=d=>{s.conf=clamp(s.conf+d,0,100)};const antes=this.st;this.st='charla';this.st0=antes;this.al=0;let h;
    try{if(antes==='pozo'||antes==='red'||s.her){await this.atrapado(c,amor);return}
      if(!s.met){s.met=1;await c(q.hola,['Mucho gusto'])}
      const lut=G.vec().find(o=>o.s.muerto&&!s['l_'+o.id]);
      if(lut){s['l_'+lut.id]=1;h=di(DICE.luto(lut.n))}else if(s.mentira){s.mentira=0;h=di(DICE.mentira)}else if(s.falta){s.falta=0;const z=await c(di(DICE.robado(S.look.name||'náufrago')),['Fui yo. Perdón','No fui yo','Seguro que fue otro…']);if(z===0){amor(9);await c('…No esperaba que lo dijeras. Me enoja más y me enoja menos. Déjame pensarlo.',['Lo siento'])}else if(z===1){if(Math.random()<.5){amor(-8);await c('Encontré huellas. Con tu paso. Y ahora además mientes.',['…'])}else await c('Te creo. Hoy. Mañana no sé.',['Bien'])}else await this.culpa(c);h=di(q.b)}
      else if(s.robo)h=di(s.visto?DICE.visto:DICE.culpa);else h=di(s.conf>=62?DICE.amigo.concat(s.flirt>=3?v.amor?v.tras:[]:[]):s.conf<18?DICE.enojo:q.b);if(s.ult!==S.day){s.ult=S.day;amor(2)}
      for(let k=0;k<14;k++){const o=[],f=[],add=(t,x)=>{o.push(t);f.push(x)};
        if(!s.llevo&&!s.da)add('Hablar de '+PIEZAS[this.pieza][0],async()=>{await this.trato(c,amor)});
        if(s.fav===1)add('Lo que me pediste…',async()=>{await this.trato(c,amor)});
        if(s.robo||s.veces)add('Acusar de robo',async()=>{if(!s.robo){await c('Eso ya lo hablamos. Está pagado.',['Está bien']);return}const seg=s.visto||s.conf>58||Math.random()<.45;if(seg){const t=this.devuelve(1);amor(-1);await c('…Toma: '+t+'. Tenía miedo de que no alcanzara. No es excusa. Es lo que hay.',['Que no se repita'])}else{amor(-5);await c('¿Yo? Pregúntale a Silas. Siempre es Silas.',['No te creo','Puede ser'])}});
        add('Charlar',async()=>{await c(di(q.b.concat(q.a)),['Ya veo'])});if(!s.yo)add('Preguntarle por su vida',async()=>{s.yo=1;amor(4);await c(q.yo,['Gracias por contarme'])});
        add('¿Cómo están los demás?',async()=>{const L=G.vec().filter(o=>o.id!==this.id&&!o.s.muerto),o=di(L);if(!o){await c('No queda nadie por quien preguntar.',['…']);return}const x=o.s.robo?'anda con un saco nuevo y muy contento. O contenta. Yo miraría ahí si te falta algo.':o.s.conf>60?'habla bien de ti. Me pareció sospechoso.':o.s.conf<22?'no te puede ni ver. Cuida la puerta.':!o.s.llevo?'duerme abrazando '+(PIEZAS[o.pieza][0])+'. No es una forma de hablar.':'preguntó por ti. Le dije que no sabía nada, y era verdad.';await c(o.n+' '+x,['Gracias por el dato'])});
        const g=[['coco',1,4],['carne',1,6],['iron',3,7],['oro',2,8]].filter(x=>(S.inv[x[0]]||0)>=x[1]);if(g.length)add('Regalar algo',async()=>{const r=await c('¿Es para mí?',[...g.map(x=>x[1]+' de '+G.NAMES[x[0]].toLowerCase()),'Mejor otro día']),x=g[r];if(!x)return;S.inv[x[0]]-=x[1];G.drawInv();amor(s.rg===S.day?1:x[2]);s.rg=S.day;G.sfx('pick');await c(di(['No hacía falta. Pero no te lo devuelvo.','Vas a lograr que me caigas bien.','Gracias. En serio. Me lo guardo antes de que lo vea alguien.']),['De nada'])});
        if(s.ay!==S.day&&s.conf>=30)add('Pedir una mano',async()=>{s.ay=S.day;const n=G.give(q.res[0],q.res[1]);G.drawInv();G.sfx('pick');await c(n?'Toma: '+n+' de '+G.NAMES[q.res[0]].toLowerCase()+'. Y no te acostumbres.':'No te entra nada más encima.',['Gracias'])});
        if(G.obra.L.some(x=>x.t==='baul')&&!s.robo&&s.conf<72)add('Contarle dónde guardas tus cosas',async()=>{const z=await c('¿Ah, sí? No es que me interese. ¿Dónde?',['No guardo nada','En la playa del naufragio, enterradas','En casa, bien cerradas']);if(z<2){s.cree=['nada','playa'][z];s.prox=z?S.day:S.day+3;await c('Entendido. Digo: qué interesante.',['Buenas noches'])}else{s.cree=null;amor(4);await c('Haces bien.',['Hasta luego'])}});
        if(!s.ch)add('Hablar mal de alguien',async()=>{s.ch=S.day;await this.culpa(c)});if(s.ch&&s.ch!==S.day)s.ch=0;
        if(s.conf>=50)add('Hablar en serio',async()=>{await this.serio(c,amor)});add('Irse',null);const z=await c(h,o);if(!f[z])break;await f[z]();h=di(['¿Algo más?','Dime.','Aquí estoy.'])}
    }finally{if(this.st==='charla')this.st=antes==='charla'?'rutina':antes;G.save()}}
  // sembrar dudas: la proxima vez va a robarle a otro
  async culpa(c){const L=this.G.vec().filter(o=>o.id!==this.id&&!o.s.muerto).sort(()=>Math.random()-.5).slice(0,3),z=await c('¿Quién, según tú?',[...L.map(o=>o.n),'Nadie']);if(!L[z])return;this.s.sosp=L[z].id;L[z].s.conf=clamp(L[z].s.conf-2,0,100);await c(L[z].n+'. Lo sabía. Voy a pasar una noche de estas a revisar.',['Yo no dije nada'])}
  // la pieza del barco: favor, oro o confianza
  async trato(c,amor){const G=this.G,S=G.S,s=this.s,F=this.v.favor,nm=PIEZAS[this.pieza][0];const listo=()=>F.k?Object.entries(F.k).every(([k,n])=>G.tiene(k)>=n):F.b?S.hallo.includes(F.b):S.zonas.length>=F.zonas;
    if(s.fav&&listo()){if(F.k)for(const k in F.k)G.gasta(k,F.k[k]);s.fav=2;s.da=1;amor(30);G.xp(60);G.sfx('level');G.drawInv();await c(F.r,['Gracias, '+this.n]);G.toast('Puedes llevarte '+nm+(PIEZAS[this.pieza][1]?'. Hace falta la chata.':''));return}
    const o=[],f=[];o.push(s.fav?'Estoy en eso':'¿Qué quieres a cambio?');f.push(async()=>{s.fav=1;await c(F.t+(F.zonas?'\n\nLlevas '+S.zonas.length+'.':''),['Lo consigo'])});if(S.inv.oro>=15){o.push('Comprarla por 15 de oro');f.push(async()=>{if(s.conf<25){await c('Tu oro me gusta más que tú. Pero no.',['Lo intenté']);return}S.inv.oro-=15;s.da=1;amor(4);G.drawInv();G.sfx('pick');await c('Hecho. Es la primera vez que vendo algo que no sirve para nada en esta isla por algo que tampoco.',['Trato hecho'])})}if(s.conf>=85){o.push('Pedírsela por amistad');f.push(async()=>{s.da=1;G.xp(40);await c('No tenías que pedirla. Estaba esperando que lo hicieras.',['Gracias'])})}o.push('Nada, nada');f.push(null);
    const z=await c(s.fav?'¿Y? ¿Conseguiste lo que te pedí?':'¿'+nm[0].toUpperCase()+nm.slice(1)+'? Es lo único que tengo para que alguien venga a hablarme. No va gratis.',o);await f[z]?.()}
  async serio(c,amor){const G=this.G,S=G.S,s=this.s,v=this.v;if(!s.si){s.si=1;s.fdia=S.day;amor(8);G.xp(25);await c(this.q.si,['Queda entre nosotros']);return}if(s.fdia===S.day){await c('Hoy ya dijimos bastante. Vuelve mañana. Vuelve, digo.',['Hasta mañana']);return}s.fdia=S.day;const f=s.flirt;
    if(f===9||f>=3){await c(f===9?'Me alegra tenerte cerca. Así, como estamos.':di(v.tras),['A mí también']);return}
    if(f===0&&s.conf>=58){const z=await c(v.amor[0],['Yo también pienso en ti','Valoro mucho tu amistad']);if(z){s.flirt=9;amor(5);await c('Amistad. Está bien. Es más de lo que tenía en el barco.',['Está muy bien'])}else{s.flirt=1;amor(8);await c('Ah. …Ah. Bueno. Voy a fingir que tengo algo que hacer.',['Hasta mañana'])}return}
    if(f===1&&s.conf>=68){const z=await c(v.amor[1],['Quedarme un rato más','Ir despacio']);if(!z){s.flirt=2;amor(8)}await c(z?'Despacio, entonces. Hay isla de sobra.':'Quédate. No hace falta decir nada.',['Claro']);return}
    if(f===2&&s.conf>=76){const ex=G.vec().find(o=>o.id!==this.id&&o.s.flirt===3&&!o.s.muerto);const z=await c('Se hizo tarde. Podrías volver a tu casa. O podrías no volver.',['No volver','Volver a casa']);if(z){await c('Entonces te acompaño hasta el camino.',['Buenas noches']);return}s.flirt=3;amor(12);await G.noche2('La fogata se apaga sola',v.noche);if(ex){ex.s.flirt=9;ex.s.conf=clamp(ex.s.conf-35,0,100);G.toast(ex.n+' se enteró. En esta isla todo se sabe.')}return}
    await c('Me cuesta hablar de estas cosas. Pero me gusta que preguntes.',['Otro día seguimos'])}
}
