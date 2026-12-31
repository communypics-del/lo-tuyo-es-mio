// Cuanto falta para poder jugar sin Internet. Cuenta lo que ya guardo sw.js en su cache contra el total que el mismo anota.
const S=navigator.serviceWorker;let txt='',listo=false,reloj=0,pedido=false,mal=0;
async function mira(){const r=await S.getRegistration();if(!window.caches)return;
  let n=0,t=0;for(const k of await caches.keys())if(k.startsWith('rally-')){const c=await caches.open(k),q=await c.match('_total');if(q){t=+await q.text();n=(await c.keys()).length-1}}
  if(r?.active&&!r.installing){listo=true;txt='\u2713 Listo para jugar sin internet';return}
  if(r?.installing||r?.waiting){mal=0;const p=t?Math.min(99,Math.floor(100*n/t)):0;txt=(r.active?'Bajando la versi\u00f3n nueva\u2026 ':'Guardando para jugar sin internet\u2026 ')+p+'%';return}
  // se corto a medio guardar: prueba de nuevo y retoma donde quedo
  if(++mal>2)txt=navigator.onLine?'Todav\u00eda no se guard\u00f3 para jugar sin internet':'Falta guardar: conectate a internet';
  if(navigator.onLine&&mal%6===3)S.register('sw.js').catch(()=>{})}
const pone=()=>{const e=document.getElementById('snr');if(e&&e.textContent!==txt){e.textContent=txt;e.className=listo?'ok':''}};
// se llama cada vez que se pinta el menu; deja de mirar cuando esta listo o se sale del menu
export function sinRed(tele){if(!S||tele||!isSecureContext)return;pone();clearTimeout(reloj);if(listo&&!S.controller)listo=false;
  const v=async()=>{if(!document.getElementById('snr'))return;try{await mira()}catch{}pone();if(!listo)reloj=setTimeout(v,1000)};v()}
// que el aparato no borre lo guardado cuando le falta lugar. Firefox pregunta con un cartel: ahi no se pide
export function cuida(){if(pedido||/Firefox/.test(navigator.userAgent))return;pedido=true;navigator.storage?.persisted?.().then(p=>p||navigator.storage.persist()).catch(()=>{})}
