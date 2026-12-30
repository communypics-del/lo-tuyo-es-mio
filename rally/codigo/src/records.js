// Los tiempos de todos. Viajan por reles publicos y abiertos (protocolo Nostr): no hay cuenta ni servidor propio.
// Lo unico que sale del aparato es el apodo, el tramo, el tiempo, el auto, el clima y las ayudas que uso. Sin Internet quedan en cola y salen solos al volver.
import {schnorr} from '@noble/curves/secp256k1.js';import {sha256} from '@noble/hashes/sha2.js';import {bytesToHex as hex,hexToBytes as deHex,utf8ToBytes} from '@noble/hashes/utils.js';
const CL='sierrasrally-gente',JU='sierras-rally-v1',K=30078,RELES=()=>globalThis.__reles||['wss://relay.damus.io','wss://nos.lol','wss://relay.primal.net','wss://offchain.pub'];
export const esPro=x=>!!x&&x[0]==='p'&&x[1]==='n';const limX=x=>/^[vp][tmn][am][rc]$/.test(x||'')?x:'',TK=k=>k.endsWith(':p')?JU+'-pro':JU;
const D=(()=>{try{return JSON.parse(localStorage[CL]||'{}')}catch{return{}}})();D.yo||(D.yo=null);D.otros||(D.otros=[]);D.cola||(D.cola={});D.t||(D.t={});const guarda=()=>{try{localStorage[CL]=JSON.stringify(D)}catch{}};
export const limpio=s=>String(s??'').normalize('NFC').replace(/[^\p{L}\p{N} ._\-!]/gu,'').replace(/\s+/g,' ').trim().slice(0,14);
const nuevaClave=()=>{for(;;){const k=crypto.getRandomValues(new Uint8Array(32));try{schnorr.getPublicKey(k);return hex(k)}catch{}}};
const firma=(sk,ev)=>{const pk=hex(schnorr.getPublicKey(deHex(sk))),id=sha256(utf8ToBytes(JSON.stringify([0,pk,ev.created_at,ev.kind,ev.tags,ev.content])));return{...ev,pubkey:pk,id:hex(id),sig:hex(schnorr.sign(id,deHex(sk)))}};
// un tiempo que llega de afuera se revisa entero antes de mostrarlo
let minimo=()=>40;const ok=(tr,s,e)=>typeof e.t==='number'&&isFinite(e.t)&&e.t>=minimo(tr)&&e.t<3600;
function mete(ev){try{const d=ev.tags.find(t=>t[0]==='d')?.[1]?.split(':');if(!d||d[0]!==JU||!/^[a-z0-9]{2,20}$/.test(d[1])||!/^-?1$/.test(d[2])||!/^[0-9a-f]{64}$/.test(ev.pubkey))return null;const c=JSON.parse(ev.content),n=limpio(c.n);if(!n||!ok(d[1],d[2],c))return null;const x=limX(c.x);if(d[3]!==undefined&&(d[3]!=='p'||!esPro(x)))return null;const k=d[1]+':'+d[2]+(d[3]?':p':''),T=D.t[k]||(D.t[k]={}),v=T[ev.pubkey];if(!v||v.f<ev.created_at||v.t===c.t&&v.n!==n&&v.f<=ev.created_at)T[ev.pubkey]={n,t:Math.round(c.t*1000)/1000,a:String(c.a||'').replace(/[^a-z0-9]/g,'').slice(0,12),c:String(c.c||'').replace(/[^a-z]/g,'').slice(0,10),x,f:ev.created_at};return k+'|'+ev.pubkey}catch{return null}}
let yendo=null,otra=false,ult=0,av=()=>{};const estado={red:null,ultimo:D.ult||0};
export const gente={
  estado,al(f){av=f},minimos(f){minimo=f},get yo(){return D.yo},get otros(){return D.otros},get cola(){return Object.keys(D.cola).length},
  // cada apodo tiene su clave: dos personas en el mismo aparato no se pisan
  soy(n){n=limpio(n);if(!n)return false;const v=D.otros.find(o=>o.n.toLowerCase()===n.toLowerCase());if(v)D.yo=v;else{D.yo={n,sk:nuevaClave(),m:{}};D.otros.push(D.yo)}guarda();return true},
  renombra(n){n=limpio(n);if(!n||!D.yo)return false;D.yo.n=n;for(const k in D.yo.m)D.cola[D.yo.sk.slice(0,8)+'|'+k]={sk:D.yo.sk,k,...D.yo.m[k]};guarda();this.junta(true);return true},
  // pasar la cuenta a otro aparato: el codigo lleva el apodo y la clave, nada mas
  codigo(){if(!D.yo)return'';return'LILMO-'+btoa(unescape(encodeURIComponent(D.yo.n+'|')))+'-'+D.yo.sk},
  trae(s){try{const m=/LILMO-([A-Za-z0-9+/=]+)-([0-9a-f]{64})/.exec(String(s).replace(/\s+/g,''));if(!m)return false;const n=limpio(decodeURIComponent(escape(atob(m[1]))).split('|')[0]);if(!n)return false;const pk=hex(schnorr.getPublicKey(deHex(m[2])));let o=D.otros.find(o=>o.sk===m[2]);if(!o){o={n,sk:m[2],m:{},pk};D.otros.push(o)}D.yo=o;const suma=()=>{for(const k in D.t){const v=D.t[k][pk];if(v&&(!o.m[k]||v.t<o.m[k].t))o.m[k]={t:v.t,a:v.a,c:v.c,x:v.x||'',f:v.f}}guarda()};suma();this.junta(true).then(()=>{suma();av(1)});return true}catch{return false}},
  sinNombre(){D.no=1;guarda()},get pregunto(){return !D.yo&&!D.no},
  mio(k){return D.yo?.m[k]},
  // nuevo tiempo: queda anotado aca y en la cola; si hay red sale ya
  anota(tr,s,t,a,c,x=''){if(!D.yo)return null;const k=tr+':'+s+(esPro(x)?':p':''),v=D.yo.m[k];t=Math.round(t*1000)/1000;if(v&&v.t<=t)return this.puesto(k);D.yo.m[k]={t,a,c,x,f:Math.max(Date.now()/1000|0,(v?.f||0)+1)};D.cola[D.yo.sk.slice(0,8)+'|'+k]={sk:D.yo.sk,k,...D.yo.m[k]};guarda();this.junta(true);return this.puesto(k)},
  lista(k){const T={...(D.t[k]||{})};for(const o of D.otros){const m=o.m[k];if(!m)continue;o.pk||(o.pk=hex(schnorr.getPublicKey(deHex(o.sk))));const v=T[o.pk];if(!v||m.t<=v.t)T[o.pk]={n:o.n,...m};T[o.pk]={...T[o.pk],mio:o===D.yo,aca:1}}return Object.values(T).filter(e=>ok(k.split(':')[0],0,e)).sort((a,b)=>a.t-b.t||a.f-b.f)},
  puesto(k){const L=this.lista(k),i=L.findIndex(e=>e.mio);return i<0?null:{i:i+1,de:L.length,L}},
  // baja lo de los demas y sube lo que este en cola. Se llama en los menus, nunca corriendo
  junta(ya){if(navigator.onLine===false){estado.red=false;return Promise.resolve(false)}if(yendo){otra=otra||!!ya;return yendo}if(!ya&&Date.now()-ult<45000)return Promise.resolve(true);ult=Date.now();
    const evs=Object.entries(D.cola).map(([q,e])=>[q,e,firma(e.sk,{created_at:e.f,kind:K,tags:[['d',JU+':'+e.k],['t',TK(e.k)]],content:JSON.stringify({n:D.otros.find(o=>o.sk===e.sk)?.n||'?',t:e.t,a:e.a||'',c:e.c||'',x:e.x||''})})]);
    // lo mio que ya salio, por si a algun rele le falta
    const mios=[];for(const o of D.otros)for(const k in o.m)if(!D.cola[o.sk.slice(0,8)+'|'+k])mios.push([o,k]);let resp=0,nuevo=0;
    const uno=u=>new Promise(fin=>{let w,visto=new Set(),falta=new Set(evs.map(e=>e[2].id)),leido=false;const cierra=()=>{clearTimeout(t);try{w.close()}catch{}fin()},listo=()=>{if(leido&&!falta.size)cierra()},t=setTimeout(cierra,9000);try{w=new WebSocket(u)}catch{return cierra()}
      w.onerror=w.onclose=cierra;w.onopen=()=>{for(const e of evs)w.send(JSON.stringify(['EVENT',e[2]]));w.send(JSON.stringify(['REQ','r',{kinds:[K],'#t':[JU,JU+'-pro'],limit:1000}]))};
      w.onmessage=m=>{let a;try{a=JSON.parse(m.data)}catch{return}if(a[0]==='EVENT'&&a[2]){const k=mete(a[2]);if(k){visto.add(k);nuevo++}}else if(a[0]==='EOSE'){leido=true;resp++;for(const[o,k]of mios){o.pk||(o.pk=hex(schnorr.getPublicKey(deHex(o.sk))));if(!visto.has(k+'|'+o.pk)){const m=o.m[k],e=firma(o.sk,{created_at:m.f,kind:K,tags:[['d',JU+':'+k],['t',TK(k)]],content:JSON.stringify({n:o.n,t:m.t,a:m.a||'',c:m.c||'',x:m.x||''})});falta.add(e.id);w.send(JSON.stringify(['EVENT',e]))}}listo()}
        else if(a[0]==='OK'){falta.delete(a[1]);if(a[2]||/duplicate|replaced|newer/.test(a[3]||'')){const e=evs.find(e=>e[2].id===a[1]);if(e&&D.cola[e[0]]?.f===e[1].f){delete D.cola[e[0]];guarda()}}listo()}else if(a[0]==='CLOSED'){leido=true;listo()}}});
    yendo=Promise.all(RELES().map(uno)).then(()=>{yendo=null;estado.red=resp>0;if(resp){estado.ultimo=D.ult=Date.now()}for(const k in D.t){const L=Object.entries(D.t[k]);if(L.length>200)D.t[k]=Object.fromEntries(L.sort((a,b)=>a[1].t-b[1].t).slice(0,200))}guarda();av(nuevo);if(otra){otra=false;this.junta(true)}return resp>0});return yendo}};
addEventListener('online',()=>gente.junta(true));addEventListener('offline',()=>{estado.red=false;av(0)});
