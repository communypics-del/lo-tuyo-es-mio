// trae el tramo elegido y recien ahi arranca el juego
import {tramo,lee} from './tramos.js';
(async()=>{let id='cordoba';try{id=tramo(JSON.parse(localStorage['sierrasrally-1']||'{}').tramo).id}catch{}
  const trae=async i=>{const r=await fetch('tramos/'+i+'.tr');if(!r.ok)throw new Error('sin tramo');return lee(await r.arrayBuffer())};let d;const t=document.querySelector('#cm');if(id!=='cordoba')t.textContent='Viajando a '+tramo(id).n;
  try{d=await trae(id)}catch(e){if(id==='cordoba')throw e;id='cordoba';d=await trae(id)}globalThis.__TR={...d,T:tramo(id)};await import('./main.js')})().catch(e=>{console.error(e);document.querySelector('#cm').textContent='No se pudo abrir el juego. Cerralo y abrilo de nuevo.'});
