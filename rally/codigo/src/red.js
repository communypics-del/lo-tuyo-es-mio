// Trabajador aparte: abre los reles publicos, firma y revisa los mensajes, asi la carrera no pega tirones.
// Solo salen apodo, auto, tramo, tiempos y posicion. Los mensajes en vivo son efimeros: los reles no los guardan.
import {schnorr} from '@noble/curves/secp256k1.js';import {sha256} from '@noble/hashes/sha2.js';import {bytesToHex as hex,hexToBytes as deHex,utf8ToBytes} from '@noble/hashes/utils.js';
let sk=null,pk='',R=[],vivo=false,subs={},cola={};const S=[],vis=new Set(),orden=[];
const cu=ev=>sha256(utf8ToBytes(JSON.stringify([0,ev.pubkey,ev.created_at,ev.kind,ev.tags,ev.content])));
const firma=ev=>{ev.pubkey=pk;const i=cu(ev);return{...ev,id:hex(i),sig:hex(schnorr.sign(i,sk))}};
const ve=id=>{if(vis.has(id))return true;vis.add(id);orden.push(id);if(orden.length>4000)for(const x of orden.splice(0,1500))vis.delete(x);return false};
const cuenta=()=>postMessage({k:'red',n:S.filter(s=>s.w&&s.w.readyState===1).length});
// el garage compartido son paquetes grandes: a cada rele van de a uno, esperando que conteste
function sigue(s){if(s.va||s.w?.readyState!==1||!s.q?.length)return;const v=s.va=s.q[0];s.w.send(v.m);v.t=setTimeout(()=>listo(s,v.id,null),7000)}
function listo(s,id,ok){const v=s.va;if(!v||v.id!==id)return;clearTimeout(v.t);if(!ok&&++v.n<3){setTimeout(()=>{if(s.va===v){s.va=null;sigue(s)}},ok===null?300:5000);return}s.va=null;if(s.q[0]===v)s.q.shift();postMessage({k:'sub',g:v.g,ok:!!ok,u:s.u});setTimeout(()=>sigue(s),250)}
function conecta(s){if(!vivo)return;let w;try{w=s.w=new WebSocket(s.u)}catch{return}
  w.onopen=()=>{s.e=1500;for(const i in subs)w.send(JSON.stringify(['REQ',i,subs[i]]));for(const g in cola)w.send(cola[g]);cuenta();s.va=null;sigue(s)};
  w.onmessage=m=>{if(typeof m.data!=='string'||m.data.length>45000)return;let a;try{a=JSON.parse(m.data)}catch{return}if(a[0]==='OK'&&typeof a[1]==='string')return listo(s,a[1],a[2]);const gr=a[1]==='gar';if(a[0]!=='EVENT'||!subs[a[1]]||!gr&&m.data.length>9000)return;const e=a[2];
    if(!e||typeof e.id!=='string'||typeof e.content!=='string'||e.content.length>(gr?40000:6000)||!/^[0-9a-f]{64}$/.test(e.pubkey)||!Array.isArray(e.tags)||!gr&&ve(e.id)||e.pubkey===pk&&e.kind!==30078)return;
    let c;try{c=JSON.parse(e.content)}catch{return}if(!c||typeof c!=='object')return;
    // las posiciones son muchas y no deciden nada; todo lo demas se comprueba con la firma
    if(c.y!=='q')try{const i=cu(e);if(hex(i)!==e.id||!schnorr.verify(deHex(e.sig),i,deHex(e.pubkey)))return}catch{return}
    postMessage({k:'ev',s:a[1],pk:e.pubkey,f:e.created_at,c})};
  w.onclose=w.onerror=()=>{if(s.w!==w)return;s.w=null;cuenta();if(vivo){clearTimeout(s.t);s.t=setTimeout(()=>conecta(s),s.e=Math.min(30000,(s.e||1500)*1.7))}}}
onmessage=({data:d})=>{
  if(d.k==='abre'){sk=deHex(d.sk);pk=hex(schnorr.getPublicKey(sk));postMessage({k:'yo',pk});if(!vivo){vivo=true;for(const u of d.reles){const s={u};S.push(s);conecta(s)}}}
  else if(d.k==='oye'){subs[d.i]=d.f;for(const s of S)if(s.w?.readyState===1)s.w.send(JSON.stringify(['REQ',d.i,d.f]))}
  else if(d.k==='calla'){delete subs[d.i];for(const s of S)if(s.w?.readyState===1)s.w.send(JSON.stringify(['CLOSE',d.i]))}
  else if(d.k==='di'&&sk){const m=JSON.stringify(['EVENT',firma({created_at:Date.now()/1000|0,kind:d.g?30078:20178,tags:d.g?[['d',d.g],['t',d.t]]:[['t',d.t]],content:JSON.stringify(d.c)})]);if(d.g)cola[d.g]=m;for(const s of S)if(s.w?.readyState===1)s.w.send(m)}
  else if(d.k==='sube'&&sk){for(const p of d.L){const e=firma({created_at:Date.now()/1000|0,kind:30078,tags:[['d',p.g],['t',d.t]],content:JSON.stringify(p.c)}),m=JSON.stringify(['EVENT',e]);for(const s of S){s.q||(s.q=[]);s.q=s.q.filter(x=>x.g!==p.g||x===s.va);s.q.push({g:p.g,id:e.id,m,n:0});sigue(s)}}}
  else if(d.k==='despierta'){for(const s of S)if(!s.w){clearTimeout(s.t);s.e=1500;conecta(s)}}
  else if(d.k==='cierra'){vivo=false;for(const s of S.splice(0)){clearTimeout(s.t);const w=s.w;s.w=null;try{w?.close()}catch{}}subs={};cola={};cuenta()}};
