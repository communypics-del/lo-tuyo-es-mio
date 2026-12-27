// carpeta de salida de las pruebas: /tmp/isla (crearla antes)
// arranque comun de las pruebas: abre dist/ en un navegador sin ventana, con una partida ya empezada
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
exports.T=process.env.T||'/tmp/isla/';
exports.abrir=async(S={},o={})=>{const D=process.env.DIST||path.join(__dirname,'../dist');const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0],f=path.join(D,u==='/'?'index.html':u);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(f)]||'application/octet-stream'});r.end(fs.readFileSync(f))}).listen(0);
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const c=await b.newContext({viewport:{width:o.w||900,height:o.h||620},deviceScaleFactor:1,serviceWorkers:'block',hasTouch:!!o.touch});const p=await c.newPage();p.errs=[];p.on('pageerror',e=>p.errs.push(String(e.stack||e).slice(0,500)));p.on('console',m=>{if(m.type()==='error')p.errs.push(m.text().slice(0,300))});
  await p.addInitScript(s=>{window.__hold=true;if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('lotuyoesmio-1',s)}},JSON.stringify({v:1,look:{done:1,name:'Prueba'},q:'low',intro:1,reparto:1,...S}));
  await p.goto('http://localhost:'+srv.address().port);await p.waitForFunction(()=>window.__g||/No se pudo/.test(document.querySelector('#lmsg')?.textContent||''),null,{timeout:100000});if(!await p.evaluate(()=>!!window.__g))throw Error(await p.textContent('#lmsg')+p.errs);
  await p.evaluate(()=>{document.querySelector('#tgo').click()});await p.waitForTimeout(1800);
  // avanza n segundos de juego sin dibujar
  p.pasa=(s,fn)=>p.evaluate(([s,fn])=>{const f=fn?eval('('+fn+')'):null;const n=Math.round(s*30);for(let i=0;i<n;i++){if(f&&f(i/30)===true)return i/30;__g.frame(1/30,false)}return s},[s,fn?String(fn):null]);
  p.foto=async(n,cam)=>{await p.evaluate(c=>{if(c)__g.setCam(...c);for(let i=0;i<4;i++)__g.frame(1/60,i>2)},cam);await p.screenshot({path:exports.T+n+'.png'})};
  p.fin=async()=>{console.log('errores',p.errs.length,p.errs.slice(0,4).join('\n'));await b.close();srv.close();process.exit(p.errs.length?1:0)};return p};
