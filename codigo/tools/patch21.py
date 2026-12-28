import re
exec(open('tools/patch20.py').read().split("P('src/world.js'")[0])
P('src/obra.js',[("  saca(o){const n=this.L.indexOf(o);if(n<0)return;","  saca(o){const n=this.L.indexOf(o);if(n<0)return;this.fuera?.(o);")])
P('src/audio.js',[("const F={step:","const F={bum:()=>{hit(700,.25,.9,.4,'lowpass');hit(120,1.6,1,.5,'lowpass',.02);hit(60,2.2,.9,.5,'lowpass',.05)},step:")])
s=open('src/vecino.js').read()
# --- base: caminos, objetivos, pelea
a=s.index("  // sale y entra de su campamento"); b=s.index("  get cerca(){")
s=s[:a]+"  // sale y entra de su fuerte por las puertas\n  porton(to){return this.casa0&&this.id!=='silas'?this.G.guerra.guia(this,this.p,to):to}\n"+s[b:]
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
R("  quiere(){","""  // que viene a buscar: casi siempre una pieza del barco
  mira(){const g=this.G.guerra;this.kq=null;if(g&&(Math.random()<.85||!this.baulJ())){const q=g.elige(this);if(q){this.kq=q.k;return q.o||{ps:1,x:q.x,y:q.y,z:q.z}}}return this.baulJ()}
  get ve(){const S=this.G.S,t=S.time,dor=t>(this.duerme||21.5)||t<5.8,k=S.clima?.k,q=dor?1.2:(k==='niebla'?5:k==='lluvia'?7:k==='tormenta'?5:11)*(S.luz&&(t>19||t<6)?1.7:1);return!this.s.muerto&&this.st==='rutina'&&this.cerca<q}
  async pillado(){const G=this.G,s=this.s;s.conf=clamp(s.conf-22,0,100);G.sfx('no');const S=G.S,o=['Puedo explicarlo','Irte'];if(S.inv.oro>=8)o.push('Darle 8 de oro para que lo olvide');const r=await charla(this.n,di(['¡Eh! ¡Las manos donde las vea!','¿Se te perdió algo ahí adentro? Porque es mío.','Yo creí en ti. Un rato. Esta mañana.']),o);if(r===2){S.inv.oro-=8;s.conf=clamp(s.conf+18,0,100);G.drawInv();await charla(this.n,'Yo no vi nada. Pero la próxima son dieciséis.',['Gracias'])}else this.ira=1}
  saquea(){const G=this.G,S=G.S,s=this.s;s.hd=S.day;let t;if(s.robo)t='Recuperas lo tuyo: '+this.devuelve(1);else{if(!s.muerto){s.rob=(s.rob||0)+1;s.falta=1}const T=s.tier||0,a=[['wood',10],['iron',3+T*2],['oro',2+T],['cru',1],['azu',T>1?2:0],['obs',T>2?2:0]].map(([k,n])=>[k,n&&G.give(k,n)]).filter(x=>x[1]);t='Te llevas '+(a.map(([k,n])=>n+' de '+G.NAMES[k].toLowerCase()).join(', ')||'nada: no te cabe más')}G.drawInv();G.sfx('pick');G.xp(12);G.toast(t);G.guerra.suena(6)}
  // golpes: caen heridos, no muertos. Lo que sigue lo decides tu
  recibe(n,o){const G=this.G,s=this.s,p=this.p;if(s.muerto||this.st==='caido')return;s.hp=(s.hp??100)-n;G.sfx('golpe');G.puff(p.x,p.y+1.2,p.z,{c:['#ffffff','#e8d8b8'],sp:2.5,up:1.5,g:6,l:.4,s:.07});if(o){const d=near(p,o.x,o.z)||1;p.x+=(p.x-o.x)/d*.45;p.z+=(p.z-o.z)/d*.45}if(this.bot)this.larga();if(s.hp<=0){this.cae();return}if(['ir','entrar','huir'].includes(this.st)){if(Math.random()<.3&&s.hp>45){this.st='pelea';this.enc={x:p.x,z:p.z};this.tm=0}else{this.st='huir';this.R=null}}else if(this.st==='rutina'){this.st='pelea';this.tm=0;this.enc=null}}
  larga(){const G=this.G,k=this.bot;this.bot=null;G.S.due[k]='yo';G.S.loc[k]={t:'suelo',x:this.p.x,y:this.suelo(this.p.x,this.p.z),z:this.p.z};G.guerra.sinc();G.toast(this.n+' suelta '+PIEZAS[k][0]+'. Recógela.');G.save()}
  cae(){const G=this.G,s=this.s,S=G.S;const casa=this.st==='pelea'&&!this.enc;s.hp=0;this.st='caido';this.tm=0;this.sp=0;this.R=null;this.S1=this.out=0;this.obj=null;s.mal=S.day+2;s.conf=clamp(s.conf-(casa?14:4),0,100);if(casa)for(const v of G.vec())if(v!==this&&!v.s.muerto)v.s.conf=clamp(v.s.conf-4,0,100);G.sfx('crash');G.xp(35);G.toast(this.n+' no puede levantarse. Decide qué hacer.');G.save()}
  async decide(){const G=this.G,S=G.S,s=this.s,g=G.guerra,mias=g.de(this.id),cura=S.venda>0?'Curarle (1 venda)':S.inv.coco>=2?'Curarle (2 cocos)':null,o=[],f=[],add=(t,x)=>{o.push(t);f.push(x)};
    if(cura)add(cura,async()=>{if(S.venda>0)S.venda--;else S.inv.coco-=2;s.hp=60;s.mal=S.day+1;s.conf=clamp(s.conf+30,0,100);G.xp(40);this.st='rutina';G.drawInv();await charla(this.n,s.robo?'Me pegas y me curas. Toma, lo tuyo: '+this.devuelve(1)+'. Me voy a sentar un rato a no entender nada.':'Podías dejarme ahí. No lo hiciste. Eso no me lo voy a olvidar.',['Descansa'])});
    if(mias.length&&!s.comb)add('Que te diga dónde guarda las piezas',async()=>{s.comb=1;s.conf=clamp(s.conf-10,0,100);S.int[this.id]={n:1,d:S.day,t:s.tier};for(const q of g.F.L)if(q.d===this.id){q.vi=1;q.oc=0}g.F.dib();g.pinta();await charla(this.n,g.texto(this)+'\\n\\nLa combinación es dos, uno, cero. Como la hora. Ahora vete.',['Eso quería saber'])});
    if(!s.quit)add('Quitarle lo que lleva encima',async()=>{s.quit=S.day;const a=G.give('oro',3+(s.tier||0)*2),b=G.give('iron',4);s.conf=clamp(s.conf-10,0,100);G.drawInv();await charla(this.n,'Llévate '+a+' de oro y '+b+' de hierro. Y la cuenta de esto la llevo yo.',['Irte'])});
    add('Terminar con su vida',async()=>{const r=await G.card('¿Matar a '+this.n+'?','No va a volver. Los demás lo van a saber y nadie va a confiar en ti igual que antes. Lo que guarda queda sin dueño.',['No','Sí, hacerlo']);if(r===1){await G.negro(async()=>{this.pq='pelea';this.muere()})}});
    add('Dejarle ahí',null);const z=await charla(this.n,di(['Ya está. Ya está. Ganaste. ¿Y ahora qué?','No siento las costillas. ¿Vas a quedarte mirando?','Hazlo o vete. Pero no te quedes ahí.']),o);await f[z]?.()}
  quiere(){""")
R("this.G.turno(this)&&s.met&&s.conf<72&&!s.preso&&S.day>=s.prox&&s.cree!=='nada'&&(s.cree==='playa'||!!this.baulJ())","this.G.turno(this)&&s.conf<72&&!s.ali&&!s.preso&&!(s.mal>=S.day)&&S.day>=s.prox&&s.cree!=='nada'&&(s.cree==='playa'||!!this.baulJ()||!!this.G.guerra?.blancos().length)")
R("this.obj=s.cree==='playa'?null:this.baulJ();this.st='ir'","this.obj=s.cree==='playa'?null:this.mira();this.st='ir'")
R("else{if(!G.obra.L.includes(b)){this.st='huir'}else{const D","else if(b.ps){if(near(p,b.x,b.z)>1.7){to=b;sp=3.2}else{this.st='entrar';this.R=[];this.k=0}}\n      else{if(!G.obra.L.includes(b)){this.st='huir'}else{const D")
R("n=R[this.k];if(!G.obra.L.includes(b)){this.st='huir'}","n=R[this.k];if(!b.ps&&!G.obra.L.includes(b)){this.st='huir'}")
a=s.index("this.rb=0;const m={};let q=14;"); b=s.index("if(d<14)s.visto=1;G.save()}}}",a)
s=s[:a]+"this.rb=0;this.agarra(b);G.sfx('pick');this.st='huir';this.R=null;this.hu=0;"+s[b:]
R("if(d<4.5&&this.st==='entrar'&&!this.R?.asusta){s.visto=1;this.st='huir';this.hu=0;G.toast('«¡No es lo que parece!»');G.sfx('step')}","if(d<4.5&&this.st==='entrar'){s.visto=1;this.hu=0;if((s.tier||0)>0&&VIDAS_(this)>.4&&!this.bz){this.bz=1;this.st='pelea';this.enc={x:p.x,z:p.z};this.tm=0;G.toast(this.n+': «Mejor para los dos si te das vuelta»')}else{this.st='huir';G.toast('«¡No es lo que parece!»')}G.sfx('step')}")
R("this.st='rutina';this.S1=this.out=0;this.R=null;this.obj=null;G.marca=null}","this.st='rutina';this.S1=this.out=0;this.R=null;this.obj=null;this.bot=null;this.bz=0;G.marca=null}")
R("    else if(this.st==='pozo'){look=pl;","""    else if(this.st==='pelea'){const c=this.enc||this.casa0||this.casa,D=near(p,c.x,c.z);look=pl;if(this.pt!==1){this.pt=1;this.pg=0}if(D>40||d>30||this.tm>70||G.conduce()&&d>9||!G.jugando()&&G.S.hp<=0){this.st=this.enc?'huir':'rutina';this.pt=0;this.enc=null}
      else if(d>1.75){to=pl;sp=(s.hp??100)<35?3.2:4.5;this.pg=Math.max(0,this.pg-dt)}else{mode='chop';this.pg+=dt;if(this.pg>1.15){this.pg=0;if(d<2.1&&Math.abs(p.y-pl.y)<1.6)G.pegado(this,8+(s.tier||0)*2)}}}
    else if(this.st==='caido'){mode='idle';if(this.tm>95&&d>4||this.tm>240){this.st='rutina';s.hp=Math.max(s.hp,35);this.tm=0}}
    else if(this.st==='pozo'){look=pl;""")
R("r.rotation.set(0,this.h,0);const lejos","{const ac=this.st==='caido'?1:this.acost&&this.st==='rutina'?.55:0;r.rotation.order='YXZ';r.rotation.set(ac?-1.5:0,this.h,0);if(ac)r.position.y+=ac===1?.18:ac}if(this.bot){const m=G.guerra.pm[this.bot];m.visible=true;m.scale.setScalar(.6);m.position.set(p.x,p.y+1.75,p.z)}const lejos")
R("if(this.gp>.62){this.gp=0;","if(this.gp>.62){this.gp=0;if(w.hp>150&&(this.s.tier||0)>=2&&!this.bb){this.bb=1;this.G.toast('¡'+this.n+' pone un explosivo en tu pared!');this.G.guerra.bomba(w.x,w.y,w.z)}")
R("this.G.obra.golpe(w,9)","this.G.obra.golpe(w,9+(this.s.tier||0)*3)")
R("if(o.t==='latas'&&near(p,o.x,o.z)<1.8","if(o.t==='cepo'&&!o.off&&near(p,o.x,o.z)<.8&&!this.s.sabe.includes(o.id)&&['entrar','ir','huir'].includes(this.st)){o.off=1;G.obra.dib();G.sfx('crash');G.toast('¡Alguien pisó tu cepo!');G.marca=V(o.x,o.y+2,o.z);this.recibe(45,o);return}\n      if(o.t==='mina'&&near(p,o.x,o.z)<.8&&!this.s.sabe.includes(o.id)&&['entrar','ir','huir'].includes(this.st)){G.obra.quita(o);G.toast('¡Explota tu mina!');G.guerra.explota(o.x,o.y+.2,o.z,60);return}\n      if(o.t==='latas'&&near(p,o.x,o.z)<1.8")
R("  atrapa(o,ya,nu){","""  agarra(b){const G=this.G,s=this.s,S=G.S;s.veces++;s.prox=S.day+2;S.paz=S.day+(S.time>12?2:1)-(S.barco.length>4?1:0);if(this.kq&&S.due[this.kq]==='yo'){const k=this.kq;G.guerra.pierde(k,this);this.bot=k;if(this.cerca<60||b.ps)G.toast('¡Se llevan '+PIEZAS[k][0]+'! Alcánzale antes de que llegue a su casa.');G.marca=this.p;return k}if(!b.c)return;const m={};let q=14;for(const k of['oro','obs','iron','azu','stone','wood','coco']){const v=Math.min(b.c[k]||0,k==='oro'?5:q);if(v>0){m[k]=v;b.c[k]-=v;q-=v}}s.robo=m}
  atrapa(o,ya,nu){""")
# noche
a=s.index("  noche(){const G=this.G"); b=s.index("  devuelve(k=1){")
s=s[:a]+"""  noche(){const G=this.G,s=this.s,S=G.S,g=G.guerra;if(this.st==='ir'||this.st==='entrar')this.st='rutina';if(this.st!=='rutina'||!this.quiere())return'';s.caza++;this.pn=S.day;const pz=()=>{s.prox=S.day+2;S.paz=S.day+(S.time>12?2:1)-(S.barco.length>4?1:0)},b=this.obj=s.cree==='playa'?null:this.mira();if(!b){s.cree=null;s.mentira=1;s.conf-=8;pz();return'Hay pisadas en la playa del naufragio. Alguien buscó algo que no estaba.'}
    const c=this.casa,a=Math.atan2(c.x-b.x,c.z-b.z),de=V(b.x+Math.sin(a)*17,0,b.z+Math.cos(a)*17),R=b.ps?[]:G.obra.ruta(de,b,s.sabe);if(!R)return'';for(const n of R)for(const o of[...G.obra.L]){const T=o.t;if(s.sabe.includes(o.id)||o.off||T==='red'&&!o.on)continue;const d=near(n,o.x,o.z);if((T==='pozo'||T==='red')&&d<(T==='pozo'?1.9:1.5)){this.atrapa(o,true,true);this.dia=S.day+(S.time>7?1:0);this.tm=0;return s.her?'De madrugada se oyó un grito que no paró enseguida. Hay alguien malherido en tu pozo. Si nadie le ayuda hoy, no va a pasar de mañana.':T==='pozo'?'De madrugada se oyó un grito, un golpe y una palabrota. Algo cayó en tu pozo.':'De madrugada se oyeron forcejeos. Tu red atrapó algo.'}
        if(T==='cepo'&&d<1.4){o.off=1;G.obra.dib();s.mal=S.day+2;s.sabe.push(o.id);pz();return'Tu cepo se cerró de noche. Hay sangre en la arena y '+this.huella+', cojeando.'}if(T==='mina'&&d<1.4){G.obra.quita(o);s.mal=S.day+3;s.hp=20;pz();return'Una explosión te despertó. Donde estaba tu mina hay un hueco, y '+this.huella+'.'}if(T==='ballesta'&&d<4&&Math.random()<.6){s.mal=S.day+1;pz();return'Tu ballesta disparó de noche. Quien haya sido, se fue con un virote de recuerdo.'}}
    if(S.dog&&Math.random()<(S.perro==='casa'?.8:.4)){s.prox=S.day+1;return S.dog+(S.perro==='casa'?' montó guardia y corrió a alguien hasta el camino. Tiene un pedazo de tela en la boca.':' ladró toda la noche. Alguien rondó la casa y se fue con las manos vacías.')}
    if(b.l>0&&(s.tier||0)<2)return'Alguien estuvo mirando tu piso de arriba. No llegó.';
    // cuanto aguanta tu casa contra cuanto trae
    const F=130+(s.tier||0)*90+((s.tier||0)>=2&&VIDAS_(this)>.3?220:0),wl=[];let hp=0;for(let i=1;i<R.length;i++){const w=G.obra.entre(R[i-1],R[i]);if(w){hp+=w.hp;wl.push(w)}}if(b.t==='caja')hp+=300;if(b.t==='escondite'&&Math.random()<.85)return'Alguien revolvió la casa y se fue sin encontrar lo que buscaba.';
    if(hp>F){pz();if(wl[0]){wl[0].hp=Math.max(12,wl[0].hp-F*.6)}return'Hay marcas de golpes en tus paredes. Alguien lo intentó media noche y se rindió.'}
    for(const w of wl)G.obra.quita(w,true);s.visto=0;const k=this.agarra(b);this.bot=null;G.marca=null;return(k?'¡Te robaron '+PIEZAS[k][0]+'!':'Falta algo en el baúl')+(wl.length?' Hay '+(wl.length>1?'piezas rotas':'una pieza rota')+' en la casa.':b.ps?' Estaba a la intemperie.':' No hubo ni que romper nada.')+' En la arena hay '+this.huella+'.'}
"""+s[b:]
R("G.duelo(this)}","G.duelo(this,this.pq);G.guerra?.sinc()}")
R("import {CEL,CAT} from './obra.js';","import {CEL,CAT} from './obra.js';\nimport {PIEZAS} from './cosas.js';\nimport {VIDAS} from './vidas.js';")
R("export class Ladron{","const VIDAS_=v=>VIDAS[v.id].mano;\nexport class Ladron{")
# silas
R("if(this.vis){// de visita","this.acost=0;if(this.vis){// de visita")
open('src/vecino.js','w').write(s)
