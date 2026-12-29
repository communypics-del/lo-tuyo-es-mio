const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');const T='/tmp/juegos/';
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,'../dist',q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webmanifest':'application/manifest+json'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
const u='http://localhost:'+srv.address().port;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1180,height:820}});p.on('console',m=>['error','warning'].includes(m.type())&&console.log('LOG',m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,600)));
await p.addInitScript(()=>{window.__hold=true});console.time('carga');await p.goto(u);await p.waitForFunction(()=>window.__g||document.querySelector('#lmsg')?.textContent.startsWith('No se'),null,{timeout:60000});console.timeEnd('carga');
if(!await p.evaluate(()=>!!window.__g)){console.log(await p.textContent('#lmsg'));process.exit(1)}
const sim=(s,draw=true)=>p.evaluate(([s,d])=>{for(let i=0;i<s*60;i++)__g.frame(1/60,false);if(d)__g.frame(1/60,true)},[s,draw]);
await sim(1);console.log(await p.evaluate(()=>JSON.stringify({calls:__g.R.info.render.calls,tris:__g.R.info.render.triangles})));await p.screenshot({path:T+'s1.png'});
await p.click('#tgo');await p.waitForTimeout(1800);await sim(1.5);await p.waitForTimeout(800);await p.screenshot({path:T+'s2.png'});
await p.click('#tabs button:nth-child(2)');await sim(1.2);await p.screenshot({path:T+'s3.png'});
await p.click('#crand');await p.click('#tabs button:nth-child(4)');await sim(1.2);await p.screenshot({path:T+'s4.png'});
await p.click('#cok');for(let i=0;i<9;i++){await sim(.3);await p.waitForTimeout(400);await p.evaluate(()=>{if(!document.querySelector('#cap').hidden)document.querySelector('#skip').click()})}await p.waitForFunction(()=>{__g.frame(1/30,false);return __g.state==='play'},null,{timeout:30000});await p.waitForTimeout(300);await sim(1.5);
await p.evaluate(()=>{__g.setCam(Math.PI*.95,.2)});await sim(.5);await p.waitForTimeout(700);await sim(.1);await p.screenshot({path:T+'s5.png'});
console.log(await p.evaluate(()=>JSON.stringify({p:__g.player.p,g:__g.player.ground,h:__g.W.at(__g.player.p.x,__g.player.p.z),tr:__g.truck.p1,up:__g.truck.up(),st:__g.state,camp:__g.W.CAMP,sp:__g.W.spots,trees:__g.W.trees.length,items:__g.items.length})));
await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
