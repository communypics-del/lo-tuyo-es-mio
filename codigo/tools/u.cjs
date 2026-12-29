const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');const T='/tmp/juegos/';
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,'../dist',q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webmanifest':'application/manifest+json'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
const u='http://localhost:'+srv.address().port;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1180,height:820}});p.on('console',m=>['error','warning'].includes(m.type())&&console.log('LOG',m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,600)));
await p.addInitScript(()=>{window.__hold=true});console.time('carga');await p.goto(u);await p.waitForFunction(()=>window.__g||document.querySelector('#lmsg')?.textContent.startsWith('No se'),null,{timeout:60000});console.timeEnd('carga');
if(!await p.evaluate(()=>!!window.__g)){console.log(await p.textContent('#lmsg'));process.exit(1)}
const sim=(s,draw=true)=>p.evaluate(([s,d])=>{for(let i=0;i<s*60;i++)__g.frame(1/60,false);if(d)__g.frame(1/60,true)},[s,draw]);

const shot=n=>p.screenshot({path:T+n+'.png'});const G=(f,a)=>p.evaluate(f,a);
const base={v:1,intro:1,reparto:1,look:{done:1,name:'Prueba'},xp:200,inv:{wood:0,stone:0,coco:0},axe:true,taken:[],cut:[],fire:true,trust:3,dog:'Capitán',parts:[0,1,2],truck:true,bed:0,dock:0,diary:false,end:false,time:9,pos:null,tpos:null,q:'high',mute:true,day:2};
const load=async o=>{await p.evaluate(s=>{__g.state='title';localStorage.setItem('lotuyoesmio-1',s)},JSON.stringify({...base,...o}));await p.reload();await p.waitForFunction(()=>window.__g);await p.click('#tgo');await p.waitForTimeout(900);await sim(.3,false);await p.evaluate(()=>{window.walk=(x,z,r,max=20,slow)=>{const g=__g;let t=0;while(t<max){const P=g.player.p,d=Math.hypot(x-P.x,z-P.z);if(d<r)break;const h=Math.atan2(x-P.x,z-P.z);g.setCam(h+Math.PI,.2);g.inp.x=0;g.inp.y=slow?-.5:-1;g.frame(1/60,false);t+=1/60}g.inp.y=0;for(let i=0;i<8;i++)g.frame(1/60,false);return t.toFixed(1)};
 window.doit=()=>{const l=__g.do();let n=0;for(let i=0;i<20;i++)__g.frame(1/60,false);while(__g.busy&&n++<400)__g.frame(1/60,false);return l};
 window.go=(x,z)=>{const y=__g.W.at(x,z);__g.player.tp(x,y+.2,z);for(let i=0;i<20;i++)__g.frame(1/60,false)}});
};
await load({look:{name:'Prueba'},xp:0});await p.waitForTimeout(300);
const vis=await G(()=>!document.querySelector('#create').hidden);console.log('editor',vis);
const F=()=>G(()=>{for(let i=0;i<3;i++)__g.frame(1/60,false);const J=__g.player.ch;let n=0;J.root.traverse(o=>{if(o.isMesh){const a=o.geometry.attributes.position.array;for(const v of a)if(!isFinite(v))n++}});return n});
let bad=0;await p.click('#opts >> text=Ella');bad+=await F();await G(()=>{for(let i=0;i<90;i++)__g.frame(1/60,false);__g.frame(1/60,true)});await shot('u1');
await p.click('#tabs >> text=Ropa');let k=0;for(const n of['Playa','Aventurera','Campera y vestido','Gala','Remera grande','Cárdigan','Deportiva']){await p.click('#opts button:text-is("'+n+'")');bad+=await F();if(k++===2){await G(()=>{for(let i=0;i<90;i++)__g.frame(1/60,false);__g.frame(1/60,true)});await shot('u2')}}
const seen=new Set();for(let i=0;i<24;i++){await p.click('#crand');bad+=await F();seen.add(await G(()=>__g.player.ch.p.top+'/'+__g.player.ch.p.over+'/'+__g.player.ch.p.beard))}console.log('nan',bad,[...seen].join(' '));
await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
