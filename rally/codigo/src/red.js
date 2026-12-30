// Trabajador aparte: abre los reles publicos, firma y revisa los mensajes, asi la carrera no pega tirones.
// Solo salen apodo, auto, tramo, tiempos y posicion. Los mensajes en vivo son efimeros: los reles no los guardan.
import {schnorr} from '@noble/curves/secp256k1.js';import {sha256} from '@noble/hashes/sha2.js';import {bytesToHex as hex,hexToBytes as deHex,utf8ToBytes} from '@noble/hashes/utils.js';
let sk=null,pk='',R=[],vivo=false,subs={},cola={};const S=[],vis=new Set(),orden=[];
const cu=ev=>sha256(utf8ToBytes(JSON.stringify([0,ev.pubkey,ev.created_at,ev.kind,ev.tags,ev.content])));
const firma=ev=>{ev.pubkey=pk;const i=cu(ev);return{...ev,id:hex(i),sig:hex(schnorr.sign(i,sk))}};
const ve=id=>{if(vis.has(id))return true;vis.add(id);orden.push(id);if(orden.length>4000)for(const x of orden.splice(0,1500))vis.delete(x);return false};
const cuenta=()=>postMessage({k:'red',n:S.filter(s=>s.w&&s.w.readyState===1).length});
function conecta(s){if(!vivo)return;let w;try{w=s.w=new WebSocket(s.u)}catch{return}
  w.onopen=()=>{s.e=1500;for(const i in subs)w.send(JSON.stringify(['REQ',i,subs[i]]));for(const g in cola)w.send(cola[g]);cuenta()};
  w.onmessage=m=>{if(typeof m.data!=='string'||m.data.length>9000)return;let a;try{a=JSON.parse(m.data)}catch{return}if(a[0]!=='EVENT'||!subs[a[1]])return;const e=a[2];
    if(!e||typeof e.id!=='string'||typeof e.content!=='string'||e.content.length>6000||!/^[0-9a-f]{64}$/.test(e.pubkey)||!Array.isArray(e.tags)||ve(e.id)||e.pubkey===pk&&e.kind!==30078)return;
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
  else if(d.k==='despierta'){for(const s of S)if(!s.w){clearTimeout(s.t);s.e=1500;conecta(s)}}
  else if(d.k==='cierra'){vivo=false;for(const s of S.splice(0)){clearTimeout(s.t);const w=s.w;s.w=null;try{w?.close()}catch{}}subs={};cola={};cuenta()}};
