const V='rally-__VER__',F=['./','index.html','game.js','style.css','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png',...'__AUTOS__'.split(',').map(n=>'autos/'+n)];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==V&&n.startsWith('rally-')).map(n=>caches.delete(n)))).then(()=>self.clients.claim()).then(avisa)));
// hay version nueva: el juego contesta y se recarga cuando esta en el menu; las versiones viejas no contestan y se recargan aca
async function avisa(){for(const w of await self.clients.matchAll({type:'window'})){const c=new MessageChannel(),r=await new Promise(s=>{c.port1.onmessage=()=>s(1);w.postMessage('nueva',[c.port2]);setTimeout(()=>s(0),1500)});if(!r)w.navigate(w.url).catch(()=>{})}}
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request).catch(()=>caches.match('index.html'))))});
