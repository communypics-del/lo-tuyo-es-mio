// En linea: quien esta conectado, salas con campeonato en vivo y el campeonato abierto de la semana.
import {TRAMOS} from './tramos.js';import {limpio} from './records.js';import {CAMPS,PUNTOS} from './campeonato.js';
const LO='srl-gente-1',SA='srl-sala-1-',SE='srl-semana-1-',CO='srl-copa-1-',CL='sierrasrally-linea',ABC='ABCDEFGHJKLMNPQRSTUVWXYZ',CLI=['dia','tarde','dorada','lluvia','tormenta','noche'];
const D=(()=>{try{return JSON.parse(localStorage[CL]||'{}')}catch{return{}}})(),guarda=()=>{try{localStorage[CL]=JSON.stringify(D)}catch{}};
const reles=()=>globalThis.__reles||['wss://relay.damus.io','wss://nos.lol','wss://relay.primal.net','wss://offchain.pub'];
const id_=s=>String(s||'').replace(/[^a-z0-9]/g,'').slice(0,12),esT=id=>TRAMOS.some(t=>t.id===id),num=(v,a,b)=>typeof v==='number'&&isFinite(v)&&v>=a&&v<=b,tiempos=(r,n)=>Array.isArray(r)?r.slice(0,n).map(t=>t===0||num(t,25,3600)?t:null):[];
const fechas_=F=>Array.isArray(F)&&F.length>0&&F.length<=8&&F.every(f=>Array.isArray(f)&&esT(f[0])&&CLI.includes(f[1]))?F.map(f=>[f[0],f[1]]):null;
export const codigo=s=>String(s||'').toUpperCase().replace(/[^A-Z]/g,'').slice(0,5);
// puntos por fecha: 25, 18, 15... Quien no llego no suma
export function tablaDe(J,n){const T=J.map(j=>({...j,p:0,g:0}));for(let k=0;k<n;k++){const L=T.filter(j=>j.r[k]>0).sort((a,b)=>a.r[k]-b.r[k]);L.forEach((j,i)=>{j.p+=PUNTOS[i]||2;if(!i)j.g++})}const su=j=>j.r.reduce((a,t)=>a+(t||0),0);return T.sort((a,b)=>b.p-a.p||b.g-a.g||su(a)-su(b))}
// la semana arranca el lunes a la medianoche universal; todos los aparatos sacan el mismo calendario
export const semana=(d=Date.now())=>Math.floor((d/864e5+3)/7);
export function calendario(w){let h=Math.imul(w^0x5bd1e995,0x27d4eb2d)>>>0;const az=()=>{h=Math.imul(h^h>>>15,0x2c1b3c6d)>>>0;h^=h>>>12;return(h>>>0)/4294967296};const A=[...TRAMOS.filter(t=>t.ar).map(t=>t.id),'jesusmaria'],B=TRAMOS.filter(t=>!t.ar).map(t=>t.id),saca=L=>L.splice(az()*L.length|0,1)[0];return[saca(A),saca(B),saca(A),saca(B)].map(t=>[t==='jesusmaria'?A[0]:t,CLI[az()*CLI.length|0]])}
export function creaLinea(RE,yoEs){
  let w=null,red=0,gG=null,gN=null,gS=null,gO={},pk='',av=()=>{},tic=0,ping=0,pend=0,cam=0;const G=new Map(),SL=new Map(),Q=new Map(),sem={w:semana(),J:new Map()},CJ=new Map();D.copas||(D.copas={});
  const di=(t,c,g)=>w&&w.postMessage({k:'di',t,c,g}),toca=()=>{if(!pend)pend=setTimeout(()=>{pend=0;av()},180)},n_=()=>RE.yo?.n||'?';
  const s=()=>D.sala,yoHost=()=>!!s()&&s().h===pk;
  const guardaS=()=>{guarda();toca()};
  const mia=()=>{const S=s();if(!S)return;di(SA+S.c,{y:'m',n:n_(),a:yoEs().a,i:S.i,l:yoEs().t===S.F?.[S.k]?.[0]?S.k:-1,r:S.r,v:yoEs().e==='corre'?1:0})};
  const jefe=()=>{const S=s();if(!yoHost())return;const ms=S.est==='larga'?S.t0-Date.now():0;if(S.est==='larga'&&ms<=0){S.est='corre';guarda()}di(SA+S.c,{y:'h',n:n_(),m:S.m,F:S.F,k:S.k,e:S.est,ms:Math.max(0,ms|0),i:S.i,J:Object.fromEntries(Object.entries(S.J).slice(0,16).map(([p,j])=>[p.slice(0,16),[j.n,j.r]]))});if(S.ab)di(LO,{y:'s',c:S.c,n:n_(),k:S.k,f:S.F.length,e:S.est,j:lista().length,m:S.m})};
  const yo=()=>di(LO,{y:'p',n:n_(),e:yoEs().e,t:yoEs().t,a:yoEs().a});
  const oyeSala=()=>{const S=s();if(S&&w)w.postMessage({k:'oye',i:'sala',f:{kinds:[20178],'#t':[SA+S.c],limit:0}})};
  const oyeSem=()=>{sem.w=semana();sem.J.clear();w?.postMessage({k:'oye',i:'sem',f:{kinds:[30078],'#t':[SE+sem.w],limit:500}})};
  const subeSem=()=>{const M=D.sem?.[pk];if(M&&M.w===semana()&&M.r.some(Boolean))di(SE+M.w,{y:'t',n:n_(),a:M.a,r:M.r},SE+M.w)};
  // copas: campeonatos por invitacion que cada uno corre cuando puede. La definicion y los tiempos quedan guardados en los reles
  const oyeCo=()=>{const k=Object.keys(D.copas);if(!w)return;if(k.length)w.postMessage({k:'oye',i:'copa',f:{kinds:[30078],'#t':k.map(c=>CO+c),limit:500}});else w.postMessage({k:'calla',i:'copa'})};
  const subeCo=c=>{const C=D.copas[c];if(!C||C.pk&&C.pk!==pk)return;if(C.mia&&C.F)di(CO+c,{y:'d',c,n:n_(),m:C.m,F:C.F},CO+c+':d');if(C.F)di(CO+c,{y:'t',c,n:n_(),a:C.a||yoEs().a,r:C.r},CO+c)};
  const azar=(a,b)=>{const q=crypto.getRandomValues(new Uint8Array(17));let c=ABC[a+q[0]%(b-a)];for(let i=1;i<5;i++)c+=ABC[q[i]%24];return[c,q]};
  function llega(e){const c=e.c,p=e.pk,a=Date.now();if(e.s==='gar')return gG?.(e);if(e.s==='notas')return p!==pk&&gN?.(e);
    if(e.s==='lobby'){if(Math.abs(a/1000-e.f)>180)return;const n=limpio(c.n);if(!n)return;if(c.y==='p'){if(c.e==='chau')G.delete(p);else if(G.size<300)G.set(p,{n,e:c.e==='corre'?'corre':c.e==='sala'?'sala':'menu',t:esT(c.t)?c.t:'',v:a});toca()}
      else if(c.y==='s'){const k=codigo(c.c);if(k.length!==5)return;if(c.e==='chau')SL.delete(k);else if(SL.size<60)SL.set(k,{c:k,n,h:p,k:num(c.k,0,8)?c.k|0:0,f:num(c.f,1,8)?c.f|0:1,e:id_(c.e),j:num(c.j,1,99)?c.j|0:1,m:String(c.m||'').replace(/[^\p{L}\p{N} .-]/gu,'').slice(0,40),v:a});toca()}return}
    if(e.s==='sem'){if(c.y!=='t')return;const n=limpio(c.n),o=sem.J.get(p);if(n&&sem.J.size<400&&(!o||o.f<=e.f)){sem.J.set(p,{n,r:tiempos(c.r,4),a:id_(c.a),f:e.f,mio:p===pk});toca()}return}
    if(e.s==='copa'){const k=codigo(c.c),C=D.copas[k];if(!C)return;if(c.y==='x'){CJ.get(k)?.delete(p);return toca()}const n=limpio(c.n);if(!n)return;if(c.y==='d'){const F=fechas_(c.F);if(!F||C.mia||C.df&&C.df<=e.f)return;C.F=F;C.m=String(c.m||'').replace(/[^\p{L}\p{N} .-]/gu,'').slice(0,40);C.hn=n;C.df=e.f;C.r=C.r.slice(0,F.length);while(C.r.length<F.length)C.r.push(null);guarda();subeCo(k)}else if(c.y==='t'){let J=CJ.get(k);if(!J)CJ.set(k,J=new Map());const o=J.get(p);if(J.size<100&&(!o||o.f<=e.f)){J.set(p,{n,r:tiempos(c.r,8),a:id_(c.a),f:e.f});if(p===pk)tiempos(c.r,8).forEach((t,i)=>{if(t&&i<C.r.length&&(!C.r[i]||t<C.r[i]))C.r[i]=t});}}return toca()}
    if(e.s!=='sala')return;const S=s();if(!S)return;
    if(c.y==='h'){if(S.h&&S.h!==p||!S.h&&S.espera_&&S.espera_!==p)return;const F=fechas_(c.F);if(!F){S.vieja=1;return guardaS()}const nueva=!S.h;S.h=p;S.hv=a;S.hn=limpio(c.n)||'?';S.m=String(c.m||'').replace(/[^\p{L}\p{N} .-]/gu,'').slice(0,40);if(S.i!==c.i){S.i=String(c.i||'').slice(0,12);S.r=[];S.J={}}S.F=F;const k=num(c.k,0,F.length-1)?c.k|0:0;if(k!==S.k)S.lar=0;S.k=k;const x=id_(c.e);if(x==='chau'){S.fin='chau';return guardaS()}S.est=x;if(x==='larga'&&num(c.ms,1,60000)){const t=a+c.ms-150;S.t0=S.lar&&S.t0?Math.min(S.t0,t):t;S.lar=1}
      for(const[q,v]of Object.entries(c.J&&typeof c.J==='object'?c.J:{}).slice(0,16)){if(pk.startsWith(q)||!/^[0-9a-f]{16}$/.test(q)||!Array.isArray(v))continue;const full=Object.keys(S.J).find(z=>z.startsWith(q))||q,n=limpio(v[0]);if(n&&!S.J[full])S.J[full]={n,r:tiempos(v[1],8),a:'',l:-1,v:0}}
      if(nueva)mia();guardaS()}
    else if(c.y==='m'){const n=limpio(c.n);if(!n||!S.J[p]&&Object.keys(S.J).length>=16)return;const co=p.slice(0,16);if(co!==p&&S.J[co]){delete S.J[co]}S.J[p]={n,a:id_(c.a),l:num(c.l,-1,8)?c.l|0:-1,r:c.i===S.i?tiempos(c.r,8):[],v:a,c:c.v?1:0};guardaS()}
    else if(c.y==='x'){delete S.J[p];Q.delete(p);if(p===S.h)S.fin='chau';guardaS()}
    else if(c.y==='q'&&Array.isArray(c.p)&&c.p.length===6&&c.p.every(v=>num(v,-1e6,1e6))&&c.k===S.k){const o=Q.get(p)||{L:[]};o.n=S.J[p]?.n||'';o.s=num(c.s,0,2e4)?c.s:0;o.L.push([performance.now(),...c.p]);if(o.L.length>8)o.L.shift();if(Q.size<16||Q.has(p))Q.set(p,o)}}
  const lista=()=>{const S=s();if(!S)return[];return[{pk,n:n_(),a:yoEs().a,l:yoEs().t===S.F?.[S.k]?.[0]?S.k:-1,r:S.r||[],yo:1,v:Date.now()},...Object.entries(S.J).filter(([p])=>p!==pk).map(([p,j])=>({pk:p,...j}))].map(j=>({...j,h:j.pk===S.h,va:Date.now()-j.v<16000}))};
  const paso=()=>{const a=Date.now();if(!w)return;if(a-ping>15000){ping=a;yo();for(const[k,g]of G)if(a-g.v>50000){G.delete(k);toca()}for(const[k,g]of SL)if(a-g.v>16000){SL.delete(k);toca()}if(semana()!==sem.w)oyeSem()}if(s()&&++cam%3===0){mia();jefe();toca()}};
  const L={get on(){return!!w},get red(){return red},get pk(){return pk},get sala(){return s()},get host(){return yoHost()},get gente(){return[...G.entries()].filter(([p])=>p!==pk).map(([,g])=>g).sort((a,b)=>a.n.localeCompare(b.n))},get salas(){return[...SL.values()].filter(x=>x.h!==pk&&Date.now()-x.v<16000)},get otros(){return Q},lista,al(f){av=f},
    entra(){if(w||!RE.yo||navigator.onLine===false)return!!w;try{w=new Worker('red.js')}catch{return false}w.onmessage=({data:d})=>{if(d.k==='red'){const sube=d.n>red;red=d.n;L.alRed?.(sube);if(sube){ping=0;mia();subeSem();for(const c in D.copas)subeCo(c)}toca()}else if(d.k==='yo'){pk=D.ultPk=d.pk;const S=s();if(S&&S.yo&&S.yo!==pk){delete D.sala;guarda()}toca()}else if(d.k==='sub')gS?.(d);else if(d.k==='ev')llega(d)};w.onerror=()=>{red=0;toca()};w.postMessage({k:'abre',sk:RE.yo.sk,reles:reles()});w.postMessage({k:'oye',i:'lobby',f:{kinds:[20178],'#t':[LO],limit:0}});oyeSem();oyeSala();oyeCo();for(const i in gO)w.postMessage({k:'oye',i,f:gO[i]});D.on=1;guarda();tic=setInterval(paso,1000);return true},
    sale(){if(!w)return;di(LO,{y:'p',n:n_(),e:'chau'});const v=w;w=null;red=0;clearInterval(tic);G.clear();SL.clear();Q.clear();setTimeout(()=>{v.postMessage({k:'cierra'});setTimeout(()=>v.terminate(),300)},400);delete D.on;guarda()},
    crea(m,F,ab){const[c,b]=azar(0,12);D.sala={c,ab:ab?1:0,yo:pk,h:pk,hv:Date.now(),hn:n_(),m,F,k:0,est:'espera',r:[],J:{},i:[...b.slice(5,11)].map(v=>v.toString(36)).join('').slice(0,12)};guarda();oyeSala();jefe()},
    esCopa:c=>ABC.indexOf(codigo(c)[0])>=12,
    creaCopa(m,F){const[c]=azar(12,24);D.copas[c]={mia:1,pk,m,F,hn:n_(),r:F.map(()=>null),df:Date.now()/1000|0,v:Date.now()};guarda();oyeCo();subeCo(c);return c},
    entraCopa(c){c=codigo(c);if(!D.copas[c]){D.copas[c]={r:[],v:Date.now()};guarda();oyeCo()}return c},
    dejaCopa(c){if(w&&D.copas[c])w.postMessage({k:'di',t:CO+c,c:{y:'x',c},g:CO+c});delete D.copas[c];CJ.delete(c);guarda();oyeCo();toca()},
    get copas(){return Object.entries(D.copas).map(([c,C])=>({c,...C})).sort((a,b)=>b.v-a.v)},
    copa(c){const C=D.copas[c];if(!C)return null;const J=[...(CJ.get(c)||new Map()).entries()].filter(([p])=>p!==pk).map(([,j])=>j);J.push({n:n_(),r:C.r,mio:1});return{c,...C,L:tablaDe(J,C.F?.length||0)}},
    tiempoCopa(c,k,t,a){const C=D.copas[c];if(!C||C.r[k]&&C.r[k]<=t)return false;C.r[k]=Math.round(t*1000)/1000;C.a=a;guarda();subeCo(c);toca();return true},
    unirse(c,h){D.sala={c:codigo(c),yo:pk,espera_:h||'',r:[],J:{},k:0,des:Date.now()};guarda();oyeSala();mia()},
    deja(){const S=s();if(!S)return;if(yoHost()){di(SA+S.c,{y:'h',n:n_(),F:S.F,k:S.k,e:'chau',ms:0,i:S.i});di(LO,{y:'s',c:S.c,n:n_(),e:'chau'})}else di(SA+S.c,{y:'x'});w?.postMessage({k:'calla',i:'sala'});delete D.sala;Q.clear();guardaS()},
    larga(){const S=s();if(!yoHost())return;S.est='larga';S.t0=Date.now()+12000;S.lar=1;guarda();jefe()},
    sigue(){const S=s();if(!yoHost()||S.k>=S.F.length-1)return;S.k++;S.est='espera';S.lar=0;Q.clear();guardaS();jefe()},
    otra(F){const S=s();if(!yoHost())return;S.F=F||S.F;S.k=0;S.r=[];S.est='espera';S.lar=0;S.i=Math.random().toString(36).slice(2,12);for(const p in S.J)S.J[p].r=[];Q.clear();guardaS();jefe()},
    tiempo(k,t){const S=s();if(!S||S.r[k])return;S.r[k]=Math.round(t*1000)/1000;for(let i=0;i<k;i++)S.r[i]??=0;Q.clear();guardaS();mia();jefe()},
    pos(k,v,s_){if(w&&s())di(SA+s().c,{y:'q',k,p:v,s:Math.round(s_)})},
    // garages: escuchar uno, escuchar las notas de quien visita el mio, y subir paquetes
    oyeG(t,f){gG=f;const o=gO.gar={kinds:[30078],'#t':[t],limit:500};w?.postMessage({k:'oye',i:'gar',f:o})},callaG(){gG=null;delete gO.gar;w?.postMessage({k:'calla',i:'gar'})},oyeN(t,f){gN=f;const o=gO.notas={kinds:[30078],'#t':[t],limit:60};w?.postMessage({k:'oye',i:'notas',f:o})},callaN(){gN=null;delete gO.notas;w?.postMessage({k:'calla',i:'notas'})},subeG(t,P,f){gS=f;w?.postMessage({k:'sube',t,L:P})},
    get sem(){const F=calendario(sem.w),J=[...sem.J.values()],M=D.sem?.[pk];const mio=M&&M.w===sem.w?M.r:[];const i=J.findIndex(j=>j.mio);if(mio.length){const y={n:n_(),r:mio,mio:1};if(i<0)J.push(y);else J[i]=y}return{w:sem.w,F,mio,L:tablaDe(J,4),falta:(sem.w+1)*7*864e5-3*864e5-Date.now()}},
    tiempoSem(k,t,a,W_){D.sem||(D.sem={});const q=pk||D.ultPk;if(!q||W_!==semana())return false;let M=D.sem[q];if(!M||M.w!==semana())M=D.sem[q]={w:semana(),r:[null,null,null,null],a};if(M.r[k]&&M.r[k]<=t)return false;M.r[k]=Math.round(t*1000)/1000;M.a=a;guarda();subeSem();toca();return true},
    camps:CAMPS};
  addEventListener('online',()=>w?.postMessage({k:'despierta'}));document.addEventListener('visibilitychange',()=>{if(!document.hidden){w?.postMessage({k:'despierta'});ping=0}});
  L.quiere=()=>!!D.on;return L}
