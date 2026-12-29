// Portada. Cada juego tiene su propio guardado en su carpeta.
const V='portada-2635ce55da',F=['./','index.html','manifest.webmanifest','rally.jpg','isla.jpg','icon-180.png','icon-192.png','icon-512.png'],B=new URL('./',location).pathname;
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil((async()=>{let viejo=false;for(const k of await caches.keys()){if(k.startsWith('portada-')&&k!==V)await caches.delete(k);
  // antes la isla vivia aca: saca solo sus paginas de esta carpeta
  if(k.startsWith('isla-')){const c=await caches.open(k);for(const r of await c.keys()){const p=new URL(r.url).pathname;if(p.startsWith(B)&&!p.startsWith(B+'isla/')){viejo=true;await c.delete(r)}}}}
  await self.clients.claim();if(viejo)for(const w of await self.clients.matchAll({type:'window'})){const p=new URL(w.url).pathname;if(p===B||p===B+'index.html')w.navigate(w.url).catch(()=>{})}})()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||/^(rally|isla)\//.test(u.pathname.slice(B.length)))return;e.respondWith(caches.open(V).then(c=>c.match(e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)))});
