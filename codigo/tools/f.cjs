const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');const T='/tmp/juegos/';
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,'../dist',q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webmanifest':'application/manifest+json'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
const u='http://localhost:'+srv.address().port;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:480,height:560}});p.on('console',m=>['error','warning'].includes(m.type())&&console.log('LOG',m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,600)));
await p.addInitScript(()=>{window.__hold=true});console.time('carga');await p.goto(u);await p.waitForFunction(()=>window.__g||document.querySelector('#lmsg')?.textContent.startsWith('No se'),null,{timeout:60000});console.timeEnd('carga');
if(!await p.evaluate(()=>!!window.__g)){console.log(await p.textContent('#lmsg'));process.exit(1)}
const sim=(s,draw=true)=>p.evaluate(([s,d])=>{for(let i=0;i<s*60;i++)__g.frame(1/60,false);if(d)__g.frame(1/60,true)},[s,draw]);

const shot=n=>p.screenshot({path:T+n+'.png'});const G=(f,a)=>p.evaluate(f,a);
const base={v:1,look:{done:1,name:'Prueba'},xp:200,inv:{wood:0,stone:0,coco:0},axe:true,taken:[],cut:[],fire:true,trust:3,dog:'Capitán',parts:[0,1,2],truck:true,bed:0,dock:0,diary:false,end:false,time:9,pos:null,tpos:null,q:'high',mute:true,day:2};
const load=async o=>{await p.evaluate(s=>{__g.state='title';localStorage.setItem('lotuyoesmio-1',s)},JSON.stringify({...base,...o}));await p.reload();await p.waitForFunction(()=>window.__g);await p.click('#tgo');await p.waitForTimeout(900);await sim(.3,false);await p.evaluate(()=>{window.walk=(x,z,r,max=20,slow)=>{const g=__g;let t=0;while(t<max){const P=g.player.p,d=Math.hypot(x-P.x,z-P.z);if(d<r)break;const h=Math.atan2(x-P.x,z-P.z);g.setCam(h+Math.PI,.2);g.inp.x=0;g.inp.y=slow?-.5:-1;g.frame(1/60,false);t+=1/60}g.inp.y=0;for(let i=0;i<8;i++)g.frame(1/60,false);return t.toFixed(1)};
 window.doit=()=>{const l=__g.do();let n=0;for(let i=0;i<20;i++)__g.frame(1/60,false);while(__g.busy&&n++<400)__g.frame(1/60,false);return l};
 window.go=(x,z)=>{const y=__g.W.at(x,z);__g.player.tp(x,y+.2,z);for(let i=0;i<20;i++)__g.frame(1/60,false)}});
};
await load({time:15.2});await G(()=>{document.querySelector('#hud').hidden=true});
const D={};const LK={
m1:{height:.5,weight:0.4,muscle:.5,shoulders:.35,chest:0.8,waist:0.95,hips:0.85,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.5,brow:.45,pack:0,skin:1,hair:10,hairC:12,eye:8,top:6,topC:8,bottom:6,bottomC:8,shoes:2,hat:1,hatC:6},
m2:{height:.5,weight:0.6,muscle:.5,shoulders:.35,chest:1,waist:1,hips:1,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.6,brow:.45,pack:0,skin:4,hair:13,hairC:0,eye:7,top:9,topC:2,innerC:6,bottom:5,bottomC:4,shoes:3,shoesC:9,jewel:1},
m3:{height:.5,weight:0.72,muscle:.5,shoulders:.35,chest:0.95,waist:0.95,hips:1,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.8,brow:.45,pack:0,skin:6,hair:7,hairC:0,eye:0,top:7,topC:3,over:1,overC:1,shoes:4,shoesC:8},
m4:{height:.5,weight:0.42,muscle:.5,shoulders:.35,chest:0.8,waist:0.95,hips:0.85,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.6,brow:.45,pack:0,skin:1,hair:12,hairC:4,eye:0,top:8,topC:2,shoes:3,shoesC:6,jewel:3},
m5:{height:.5,weight:0.5,muscle:.5,shoulders:.35,chest:0.95,waist:0.8,hips:0.85,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.6,brow:.45,pack:0,skin:2,hair:10,hairC:0,eye:5,top:10,topC:6,print:1,bottom:0,bottomC:8,shoes:1,shoesC:8,jewel:1},
m6:{height:.5,weight:0.5,muscle:.5,shoulders:.35,chest:0.95,waist:0.9,hips:0.85,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.4,brow:.45,pack:0,skin:1,hair:11,hairC:2,eye:3,glasses:2,top:2,topC:6,over:2,overC:9,bottom:0,bottomC:3,shoes:1,shoesC:7},
m7:{height:.5,weight:0.45,muscle:.5,shoulders:.35,chest:0.85,waist:0.9,hips:0.9,legs:.6,head:.35,jaw:.3,eyeSize:.7,lips:0.5,brow:.45,pack:0,skin:2,hair:5,hairC:2,eye:1,top:6,topC:1,over:3,overC:8,bottom:1,bottomC:8,shoes:1,shoesC:1,hat:4,hatC:1},
melena:{skin:2,hair:10,hairC:0,top:0,topC:6,print:1,bottom:0,bottomC:8,shoes:1,shoesC:8,jaw:.3,eyeSize:.75,eye:5,lips:.6,chest:.65,hips:.65,shoulders:.35,brow:.35,pack:0},
gafas:{skin:1,hair:11,hairC:2,top:3,topC:9,innerC:6,bottom:0,bottomC:3,shoes:1,shoesC:7,jaw:.3,glasses:2,eyeSize:.7,eye:3,lips:.35,chest:.65,hips:.6,shoulders:.35,brow:.3,pack:0},
coleta:{skin:2,hair:5,hairC:2,top:5,topC:8,bottom:1,bottomC:1,shoes:1,shoesC:1,hat:4,hatC:1,jaw:.35,eyeSize:.7,eye:1,lips:.5,chest:.5,hips:.65,shoulders:.4,brow:.6,browTilt:.3,pack:0},
barba:{skin:1,hair:2,hairC:1,beard:4,top:1,topC:7,innerC:8,bottom:0,bottomC:4,shoes:0,shoesC:8,jaw:.7,eyeSize:.4,eye:7,brow:.8,shoulders:.7,weight:.55,pack:1,packC:4},
ancho:{skin:3,hair:1,hairC:0,top:0,topC:7,print:2,bottom:4,bottomC:8,shoes:1,shoesC:7,jaw:.5,eyeSize:.5,eye:7,brow:.4,pack:0},
afro:{skin:7,hair:7,hairC:0,jaw:.4,lips:.9,noseW:.8,eye:0,top:2,topC:2,bottom:2,bottomC:5,shoes:2,chest:.5,hips:.6,pack:0},
viejo:{skin:1,hair:9,hairC:8,beard:4,wrinkles:.9,top:4,topC:4,pattern:2,bottom:3,bottomC:7,shoes:0,glasses:1,weight:.8,pack:0},
moh:{skin:5,hair:6,hairC:10,beard:1,top:1,topC:8,innerC:1,scar:1,browTilt:.3,brow:.8,bottomC:3},
tren:{skin:8,hair:8,hairC:0,lips:.9,top:0,topC:11,pattern:1,jaw:.3,eyeSize:.7,bottom:1,bottomC:3,pack:0},
paja:{skin:3,hair:4,hairC:4,hat:2,top:3,topC:10,bottom:1,bottomC:6,shoes:2,jaw:.3,lips:.6,freckles:.6,pack:0},rizo:{skin:4,hair:3,hairC:1,beard:2,top:0,topC:3,print:3,hat:0,bottom:4,bottomC:7,pack:0},base:{}};
for(const a of process.argv.slice(2)){const[n,v]=a.split(':');await G(([l,v])=>{const g=__g,c=g.player.ch;c.build({...g.S.look,tat:'',...l});g.player.face=.2;for(let i=0;i<3;i++)g.frame(1/60,false);g.setCine(()=>{const p=g.player.p,h=(c.hipY+.72)*c.sc,b={F:[.35,3.5,-.62,1],B:[2.7,3.5,-.62,1],P:[1.57,3.5,-.62,1],f:[.18,.95,-.08],q:[.85,.95,-.08],s:[1.6,.62,0],b:[.6,1.9,-.62],h:[.9,1.0,-.95],k:[3.3,.7,0]}[v],A=.2+b[0];g.cam.fov=40;g.cam.position.set(p.x+Math.sin(A)*b[1],p.y+h+b[2]*.75+.03,p.z+Math.cos(A)*b[1]);g.cam.lookAt(p.x,p.y+h+b[2]-.01,p.z);g.cam.updateProjectionMatrix()});c.blink=9;for(let i=0;i<2;i++)g.frame(1/60,true)},[LK[n],v||'f']);await shot('f_'+n+'_'+(v||'f'))}
await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
