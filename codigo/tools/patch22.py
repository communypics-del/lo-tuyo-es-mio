exec(open('tools/patch20.py').read().split("P('src/world.js'")[0])
# ---------- sonido
P('src/audio.js',[
("let C,out,","// ambiente, pasos, animales y golpes van siempre; avisos (a) y musica (m) se eligen en Pausa, Sonido\nexport const son={m:0,a:0};export const modo=o=>Object.assign(son,o);\nlet C,out,"),
("eng.e2=e2;\n  cri=C.createOscillator();const cg=C.createGain(),l=C.createOscillator(),lg=C.createGain();cri.frequency.value=4300;cg.gain.value=0;l.frequency.value=17;l.type='square';lg.gain.value=0;l.connect(lg).connect(cg.gain);cri.connect(cg).connect(out);cri.start();l.start();cri.lg=lg}","eng.e2=e2}"),
("fire,cri,wind","fire,wind"),(";set(cri.lg.gain,night*.007*(noise(t*.7,5)>.42?1:0));",";"),
("mt-=dt;if(mt<0){","if(son.m)mt-=dt;if(mt<0){"),
("export const sfx=n=>{if(C&&C.state==='running'&&!muted)F[n]?.()};","const AV={pick:1,level:1,ui:1,no:1};\nexport const sfx=n=>{if(!C||C.state!=='running'||muted)return;if(AV[n]&&!son.a){if(n==='pick')hit(700,.06,.10);return}F[n]?.()};"),
("roca:()=>{hit(2600,.06,.5,3);tone('square',1500,900,.08,.08)}","roca:()=>{hit(1900,.05,.4,2);hit(420,.12,.35,1.2)}"),
("latas:()=>{for(let i=0;i<7;i++)tone('square',900+Math.random()*1500,700,.07,.05,i*.07)}","latas:()=>{for(let i=0;i<7;i++)hit(1500+Math.random()*1400,.05,.3,5,'bandpass',i*.07)}"),
("rev:()=>tone('square',1050,1050,.18,.025),","")])
# ---------- fauna
P('src/fauna.js',[
("const POOL=[","const POOL=['jefe',"),
("export class Bicho{\n  constructor(k){const d","ESP.jefe={...ESP.jabali,n:'Colmillo Viejo',hp:26,carne:6,v:7};\nexport class Bicho{\n  constructor(k){if(k==='jefe')this.jefe=1;const d"),
("this.act=0;r.visible=false}","this.act=0;if(this.jefe){r.scale.setScalar(1.75);this.k='jabali'}r.visible=false}"),
("const G=this.G;if(b.st==='muerto'||!b.act)return;b.hp-=n;","const G=this.G;if(b.st==='muerto'||!b.act)return;b.hp-=n;if(b.jefe&&n)G.toast(b.d.n+': '+Math.max(0,Math.ceil(b.hp/b.d.hp*100))+'% de vida');"),
("const n=G.give('carne',b.d.carne);G.drawInv();G.xp(12);G.toast(n?'+'+n+' de carne':'No te cabe más carne')","const n=G.give('cru',b.d.carne);G.drawInv();G.xp(b.jefe?150:12);G.toast(n?'+'+n+' de carne cruda. Ásala en un fuego.':'No te cabe más carne');if(b.jefe){G.S.hallo.push('colmillo');G.S.jefe=0;G.sfx('level');G.toast('Cayó Colmillo Viejo. Te guardas el colmillo.')}"),
("const b=this.L.find(q=>!q.act&&(q.des||0)<this.t);","const jf=S.jefe&&(S.time>20||S.time<5.2),b=this.L.find(q=>!q.act&&(q.des||0)<this.t&&(!q.jefe||jf));"),
("if(!b.manso&&D>85||","if(!b.manso&&D>85||b.jefe&&!jefeOk(S)||"),
("export class Fauna{","const jefeOk=S=>S.jefe&&(S.time>19.8||S.time<5.4);\nexport class Fauna{"),
("m='carga';if(this.segura(p.x,p.z)||b.tm>1.5&&G.perroCerca(b.p.x,b.p.z,4.5))","m='carga';if(this.segura(p.x,p.z)||!b.jefe&&b.tm>1.5&&G.perroCerca(b.p.x,b.p.z,4.5))"),
("b.cd=3;G.golpeado(14,b.h,'El jabalí te embiste');","b.cd=b.jefe?2:3;G.golpeado(b.jefe?34:18,b.h,b.jefe?'¡Colmillo Viejo te lleva por delante!':'El jabalí te embiste');"),
("b.k==='jabali'&&D<8.5&&","b.k==='jabali'&&D<(b.jefe?20:8.5)&&"),
("&&!G.lento()&&b.cd<0&&","&&(b.jefe||!G.lento())&&b.cd<0&&"),
("  get mansos()","  // los que atacan o huyen heridos cerca de alguien\n  hostil(q,r){return this.L.find(b=>b.act&&!b.manso&&b.st!=='muerto'&&(b.st==='carga'||b.hp<b.d.hp)&&near(b.p,q.x,q.z)<r)}\n  get mansos()"),
("const r=o.t==='piso'?9:o.t==='antorcha'?11:0","const r=o.t==='piso'?9:o.t==='antorcha'||o.t==='fogon'?11:0")])
s=open('src/fauna.js').read();s=s.replace("(near(W.CAMP,x,z)<48||","(near(W.CAMP,x,z)<48||b.jefe&&W.zona(x,z)==='playa'||");open('src/fauna.js','w').write(s)
# ---------- barco
P('src/barco.js',[
("{wood:20}],['el casco',{wood:30,iron:6}],['la cubierta y la cabina',{wood:30,iron:12}]","{wood:60}],['el casco',{wood:90,iron:18}],['la cubierta y la cabina',{wood:80,iron:26}]"),
("  lista(){const S=this.G.S,q=this.G.chataCerca(this.b,17);return S.barco.filter(k=>!S.puesto.includes(k)&&(!S.carga.includes(k)||q))}","  lista(){const S=this.G.S,q=this.G.chataCerca(this.b,17),p=this.G.player.p;return S.barco.filter(k=>{const l=S.loc[k];return l&&(l.t==='mano'||l.t==='brazos'||l.t==='chata'&&q||l.t==='suelo'&&Math.hypot(l.x-p.x,l.z-p.z)<6)})}"),
("S.puesto.push(k);S.carga=S.carga.filter(q=>q!==k);this.pinta();","S.loc[k]={t:'barco'};this.G.guerra.sinc();"),
("si.rotation.y=2.6;c.add(si);","si.rotation.y=2.6;c.add(si);")])
# ---------- vidas
P('src/vidas.js',[
("Diez de madera y cuatro cocos, que de la cáscara sale la cuerda.',k:{wood:10,coco:4}","Cuarenta de madera y seis cocos, que de la cáscara sale la cuerda.',k:{wood:40,coco:6}"),
("le faltan soportes. Diez de hierro.","le faltan soportes. Veintiséis de hierro."),("k:{iron:10}","k:{iron:26}"),
("Tráeme cuatro de carne: hay jabalíes en el bosque y son muy groseros.',k:{carne:4}","Tráeme seis de carne cruda: hay jabalíes en el bosque y son muy groseros.',k:{cru:6}"),
("necesito que hayas pisado al menos ocho.","necesito que hayas pisado las diez."),("zonas:8","zonas:10"),
("Hay una marca entre los cactus.","Entre los cactus. No me acuerdo dónde. Tu perro quizá sí."),
("export const HALLAZGO={","""// la segunda parte de cada encargo: aqui se arriesga la vida
export const PRUEBA={
 bestia:{t:()=>'Eso fue para saber si vienes en serio. Ahora lo difícil.\\n\\nDe noche anda un jabalí enorme: Colmillo Viejo. Nadie duerme desde que apareció. Sale en la pradera y en la selva cuando oscurece. Tráeme el colmillo.\\n\\nNo vayas con un palo.',c:'Caza a Colmillo Viejo, de noche',ok:S=>S.hallo.includes('colmillo')},
 obs:{t:()=>'Eso fue para saber si vienes en serio. Ahora lo difícil.\\n\\nNecesito doce de obsidiana. Está en la ladera del volcán, pegada al fuego, y no se rompe con un pico cualquiera.',c:'Trae doce de obsidiana del volcán',k:{obs:12},ok:S=>S.inv.obs>=12},
 guardia:{t:()=>'Eso fue para saber si vienes en serio. Ahora lo difícil.\\n\\nEsta noche van a venir por mí. Lo sé porque yo haría lo mismo. Quédate aquí, desde las nueve, y que no pase nadie. Trae algo con qué pegar.',c:'Haz guardia en su casa, de noche'},
 botin:{t:(o,n)=>`Eso fue para saber si vienes en serio. Ahora lo difícil.\\n\\nQuiero ${n}. ${o} ${o==='Nadie'?'la perdió':'se me adelantó'}. Tráemela y te llevas la mía. Cómo la consigas no es asunto mío.`,c:'Consigue la pieza que pide'}};
export const HALLAZGO={""")])
# ---------- interfaz
P('src/ui.js',[
("export function charla(name,text,opts){return new Promise(ok=>{const c=$('#talk');","// libre: ademas de los botones se puede escribir. Devuelve el numero del boton o el texto\nexport function charla(name,text,opts,libre){return new Promise(ok=>{const c=$('#talk'),f=$('#tin'),q=$('#tq');f.hidden=!libre;q.value='';q.blur();c.classList.remove('esc');if(libre){q.placeholder='Dile algo a '+name.replace('Don ','')+'…';f.onsubmit=e=>{e.preventDefault();const t=q.value.trim();if(!t){q.focus();return}q.blur();c.classList.remove('esc');c.hidden=true;ok(t)};q.onfocus=()=>c.classList.add('esc');q.onblur=()=>setTimeout(()=>document.activeElement!==q&&c.classList.remove('esc'),250)}"),
("export function cofre(B,I,names,icons,cap,change){","export function cofre(B,I,names,icons,cap,change,pz,tit){"),
("const draw=()=>t.replaceChildren(...K.map(k=>{","c.querySelector('h2').textContent=tit||'Baúl';const filaP=()=>pz?pz.lista().map(q=>{const r=el('div','fila pieza'),b=el('button','',q.dentro?'Sacar':'Guardar');b.disabled=!!q.no;b.onclick=()=>{q.f();sfx('wood');draw()};const i=el('img');i.src=icons.pieza;i.alt='';r.append(i,el('span','',q.n),el('em','',q.no||(q.dentro?'Guardada aquí':'La llevas')),b);return r}):[];\n  const draw=()=>t.replaceChildren(...filaP(),...(B?K:[]).filter(k=>I[k]>0||B[k]>0||['wood','stone','iron'].includes(k)).map(k=>{"),
("c.querySelector('#ball').onclick","c.querySelector('#ball').hidden=!B;c.querySelector('#ball').onclick"),
("if(!n)return;I[k]-=n;","if(!n)return;I[k]=(I[k]||0)-n;")])
P('web/index.html',[
('<div class="ops"></div></div></section>','<form id="tin" hidden><input id="tq" type="text" maxlength="140" autocomplete="off" autocapitalize="sentences" enterkeyhint="send" aria-label="Escribe lo que quieres decir"><button type="submit">Decir</button></form><div class="ops"></div></div></section>\n<section id="mapa" hidden><canvas id="mg"></canvas><div class="mb"><span id="mtx"></span><button id="mgo" hidden>Seguir</button><button id="mdel" hidden>Borrar</button><span id="mcol" hidden></span></div><div class="mz"><button id="mmas" aria-label="Acercar">+</button><button id="mmen" aria-label="Alejar">−</button><button id="myo">Yo</button></div><button id="mx">Cerrar</button></section>'),
('<div id="vida" role="img" aria-label="Vida"><u></u></div>','<div id="vida" role="img" aria-label="Vida"><u></u></div><button id="bcura" hidden aria-label="Curarte"><img alt=""><b></b></button>\n  <div id="ruido" hidden><small></small><i><u></u></i></div>'),
('<div id="inv"></div>','<button id="bcua" aria-label="Cuaderno"><svg viewBox="0 0 16 16"><path d="M3 1h10v14H3zM5 4v1h6V4zM5 7v1h6V7zM5 10v1h4v-1z" fill-rule="evenodd"/></svg><i hidden></i></button>\n  <button id="bluz" hidden aria-label="Antorcha"><svg viewBox="0 0 16 16"><path d="M8 0c3 3 3 5 2 7H6C5 5 7 4 8 0zM6 8h4l-1 8H7z"/></svg></button>\n  <div id="inv"></div>'),
('Diez náufragos. Una isla. Nadie quiere obedecer.','Diez náufragos, diez piezas de un barco y una isla para esconderlas.')])
c=open('web/style.css').read();c+='''
/* rediseno: curarse, ruido, cuaderno, antorcha, mapa grande y escribir */
#bcura{position:absolute;left:calc(214px + env(safe-area-inset-left));top:calc(48px + env(safe-area-inset-top));width:46px;height:46px;background:#2a231bdd;border:3px solid var(--line);padding:0}#bcura img{width:100%;height:100%;image-rendering:pixelated;display:block}#bcura b{position:absolute;right:2px;bottom:-5px;font-size:21px;text-shadow:0 2px 0 #000,1px 0 0 #000,-1px 0 0 #000}#bcura.urge{border-color:#ff6a4c;animation:ur 1s infinite}@keyframes ur{50%{background:#8a2c1c}}
#ruido{position:absolute;left:50%;top:calc(14px + env(safe-area-inset-top));transform:translateX(-50%);width:min(240px,34vw);background:#2a231bd0;border:2px solid var(--line);padding:4px 10px 7px;text-align:center}#ruido small{display:block;font-size:14px;line-height:1.3}#ruido i{display:block;height:10px;background:#0007;margin-top:3px}#ruido u{display:block;height:100%;width:0;background:#7fae4a}#ruido.alto u{background:#e0432f}#ruido.ojo u{background:#6fb7e8}
#bcua{position:absolute;right:calc(30px + clamp(96px,15vw,150px) + env(safe-area-inset-right));top:calc(70px + env(safe-area-inset-top));width:48px;height:48px;background:#2a231bcc;border:3px solid var(--line)}#bcua svg{width:24px;fill:var(--ink);display:block;margin:auto}#bcua i{position:absolute;right:-6px;top:-6px;width:16px;height:16px;background:#e0432f;border:2px solid var(--ink)}
#bluz{position:absolute;left:calc(196px + env(safe-area-inset-left));bottom:calc(196px + env(safe-area-inset-bottom));width:56px;height:56px;background:#2a231bcc;border:3px solid var(--line)}#bluz svg{width:28px;fill:var(--ink);display:block;margin:auto}#bluz.on{background:#b8651c}#hud.drive #bluz,#hud.build #bluz{display:none}
#map,#obj{pointer-events:auto;cursor:pointer}
#mapa{background:#17303a;touch-action:none;z-index:3}#mg{position:absolute;inset:0;width:100%;height:100%;touch-action:none}#mapa button{min-height:48px;min-width:48px;background:var(--wood);border:3px solid var(--line);padding:2px 14px}#mx{position:absolute;right:calc(16px + env(safe-area-inset-right));top:calc(14px + env(safe-area-inset-top));background:#7a2f1f!important}.mz{position:absolute;right:calc(16px + env(safe-area-inset-right));bottom:calc(20px + env(safe-area-inset-bottom));display:grid;gap:8px}.mz button{font-size:28px;width:58px;height:58px;padding:0!important}.mz #myo{font-size:21px}.mb{position:absolute;left:calc(16px + env(safe-area-inset-left));bottom:calc(20px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:8px;align-items:center;max-width:calc(100% - 120px);background:#2a231be0;border:3px solid var(--line);padding:8px 12px}#mcol{display:flex;gap:5px}#mcol button{min-width:36px;min-height:36px;padding:0}
#tin{display:flex;gap:8px;margin:0 0 10px}#tq{flex:1;font:inherit;font-size:18px;min-height:48px;padding:6px 12px;background:#fff8e6;border:3px solid #6b4d30;color:#33261a;user-select:text;-webkit-user-select:text}#tin button{min-height:48px;padding:4px 20px;background:var(--sea);border:3px solid #33261a;font-size:23px}#talk.esc .ops{display:none}#talk.esc{align-items:flex-start;padding-top:calc(12px + env(safe-area-inset-top))}#talk.esc>div{max-height:44vh}#talk.esc #tin{margin-bottom:0}
.fila.pieza{grid-template-columns:44px 1fr auto 104px;background:#c9973a33}
@media(max-height:560px){#bcura{left:calc(192px + env(safe-area-inset-left));top:calc(26px + env(safe-area-inset-top));width:40px;height:40px}#bcua{right:calc(126px + env(safe-area-inset-right));top:calc(64px + env(safe-area-inset-top));width:44px;height:44px}#bluz{bottom:calc(132px + env(safe-area-inset-bottom));left:calc(148px + env(safe-area-inset-left));width:44px;height:44px}#bluz svg{width:22px}#ruido{top:6px;width:190px;padding:2px 8px 5px}#ruido small{font-size:12.5px}#tq,#tin button{min-height:42px;font-size:17px}#tin{margin-bottom:7px}#talk.esc>div{max-height:60vh}}
@media(max-width:700px) and (orientation:portrait){#bluz{bottom:calc(160px + env(safe-area-inset-bottom));left:calc(170px + env(safe-area-inset-left))}#ruido{top:calc(150px + env(safe-area-inset-top))}}
@media(max-width:1000px) and (orientation:landscape),(max-height:560px){#hud.build #bcua,#hud.build #bcura,#hud.build #ruido{display:none}}
@media(max-width:1000px) and (orientation:portrait){#hud.build #ruido{display:none}}
'''
open('web/style.css','w').write(c)
