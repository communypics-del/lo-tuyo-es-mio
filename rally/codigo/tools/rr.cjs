// récords: relé de mentira y dos personas. node tools/rr.cjs
const {abrir}=require('./lib.cjs'),{WebSocketServer}=require('ws');const S='/tmp/juegos/';
const rele=(o={})=>{const E=new Map(),w=new WebSocketServer({port:0});w.ev=E;w.on('connection',c=>c.on('message',m=>{const a=JSON.parse(m);if(o.mudo)return;if(a[0]==='EVENT'){const e=a[1],d=e.tags.find(t=>t[0]==='d')[1],k=e.pubkey+d,v=E.get(k);import('@noble/curves/secp256k1.js').then(({schnorr})=>{const h=s=>Uint8Array.from(Buffer.from(s,'hex')),id=require('crypto').createHash('sha256').update(JSON.stringify([0,e.pubkey,e.created_at,e.kind,e.tags,e.content])).digest('hex');const bien=id===e.id&&schnorr.verify(h(e.sig),h(e.id),h(e.pubkey));if(!bien)return c.send(JSON.stringify(['OK',e.id,false,'invalid: firma']));if(v&&v.created_at>=e.created_at)return c.send(JSON.stringify(['OK',e.id,v.id===e.id,v.id===e.id?'duplicate:':'replaced: tengo uno más nuevo']));E.set(k,e);c.send(JSON.stringify(['OK',e.id,true,'']))})}else if(a[0]==='REQ'){for(const e of E.values())c.send(JSON.stringify(['EVENT',a[1],e]));c.send(JSON.stringify(['EOSE',a[1]]))}}));w.u='ws://localhost:'+w.address().port;return w};
const dice=(n,b)=>{console.log(b?'bien':'MAL ',n);if(!b)process.exitCode=1};
(async()=>{const r1=rele(),r2=rele(),r3=rele({mudo:1}),reles=[r1.u,r2.u,r3.u,'ws://localhost:1'],[a,b]=await Promise.all([1,2].map(()=>abrir({cfg:{clima:'dia',auto:'chamame',rec:{'chamame:1':{t:260.5,p:[]}}},gente:1,reles})));
const txt=p=>p.evaluate(()=>document.querySelector('#mc').innerText),toca=(p,t)=>p.evaluate(t=>[...document.querySelectorAll('.op')].find(b=>b.textContent.startsWith(t)).click(),t),jun=p=>p.evaluate(()=>__g.RE.junta(true));
dice('pide el nombre',/Cómo te llamás/.test(await txt(a)));await a.screenshot({path:S+'rr0.png'});
await a.fill('.tx','<b>Tano  Pérez</b> loco');await toca(a,'Guardar');dice('limpia el nombre: '+await a.evaluate(()=>__g.RE.yo.n),await a.evaluate(()=>!/[<>]/.test(__g.RE.yo.n)&&__g.RE.yo.n.length<=14));
await jun(a);dice('el récord viejo llegó a los dos relés',r1.ev.size===1&&r2.ev.size===1);dice('cola vacía',await a.evaluate(()=>__g.RE.cola)===0);
// B sin Internet
await b.x.setOffline(true);await b.fill('.tx','Nico');await toca(b,'Guardar');await b.evaluate(()=>__g.RE.anota('cordoba',1,250.123,'sky34','dia'));dice('B sin red queda en cola',await b.evaluate(()=>__g.RE.cola)===1);
await b.evaluate(()=>__g.records());await b.waitForTimeout(200);console.log((await txt(b)).replace(/\n+/g,' | ').slice(0,260));
await b.x.setOffline(false);await b.waitForFunction(()=>__g.RE.cola===0,null,{timeout:12000}).catch(()=>{});dice('al volver la red sale solo',await b.evaluate(()=>__g.RE.cola)===0&&r1.ev.size===2);await b.waitForTimeout(9500);
dice('B ve a los dos',(await b.evaluate(()=>__g.RE.lista('cordoba:1').map(e=>e.n))).length===2);await jun(a);const la=await a.evaluate(()=>__g.RE.lista('cordoba:1'));dice('A ve a B primero',la.length===2&&la[0].n==='Nico'&&la[1].mio);
// A corre y llega: el puesto sale en la pantalla final
await a.evaluate(()=>{__g.larga(1);__g.W.cnt=.01;for(let i=0;i<4;i++)__g.mundo(1/60);const c=__g.c;c.pone(__g.LARGO-300,1);c.vel.copy(c.fw).multiplyScalar(15);__g.W.avz=__g.LARGO-190-170-105;__g.W.t=240;for(let i=0;i<500;i++){__g.W.piloto=.6;__g.mundo(1/60)}});await a.waitForFunction(()=>__g.E.est==='fin',null,{timeout:9000}).catch(()=>{});const f=await txt(a);console.log(f.replace(/\n+/g,' | '));dice('dice el puesto',/récord del tramo/i.test(f));await a.screenshot({path:S+'rr1.png'});await jun(a);await jun(a);
// basura de afuera
const mal=[{t:1},{t:'x'},{t:1e9},{n:'<img src=x onerror=alert(1)>',t:200}].map((c,i)=>({pubkey:String(i).repeat(64),created_at:9e9,kind:30078,tags:[['d','sierras-rally-v1:cordoba:1'],['t','sierras-rally-v1']],content:JSON.stringify({n:'x',...c}),id:'0'.repeat(64)}));mal.push({pubkey:'9'.repeat(64),created_at:1,kind:30078,tags:[],content:'{'});mal.forEach((e,i)=>r1.ev.set('m'+i,e));
await jun(b);await b.evaluate(()=>__g.records());await b.waitForTimeout(300);const lb=await b.evaluate(()=>__g.RE.lista('cordoba:1').map(e=>e.n+' '+e.t));console.log(lb);dice('descarta basura',lb.length===3);await b.screenshot({path:S+'rr2.png'});
// el relé 2 pierde todo: se repone solo
r2.ev.clear();await jun(a);await a.waitForTimeout(300);dice('repone lo que falta en un relé',r2.ev.size>=1);
// dos personas en el mismo aparato
await b.evaluate(()=>{__g.RE.soy('Caro');__g.RE.anota('cordoba',1,255,'puma','noche')});await jun(b);await jun(a);dice('dos personas en un aparato',await a.evaluate(()=>__g.RE.lista('cordoba:1').length)===4);
console.log('errores',a.errs.concat(b.errs).filter(e=>!/ERR_CONNECTION_REFUSED|ERR_INTERNET|WebSocket/.test(e)));process.exit()})();
