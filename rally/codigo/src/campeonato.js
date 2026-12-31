// Campeonato: seis fechas contra siete rivales inventados. Los tiempos salen siempre iguales para un mismo campeonato.
// c.f dice cual de los campeonatos es; los guardados de antes no lo tienen y son el corto
export const CAMPS={corto:['Clásico','Seis fechas, termina en Carlos Paz',[['cordoba','dia',203],['mexico','dia',205],['monaco','noche',192],['finlandia','tarde',157],['espana','lluvia',168],['tematico','tarde',112]]],
argentino:['Argentino','Seis fechas en Córdoba, final en Carlos Paz',[['clavero','dia',222],['capilla','tarde',207],['cumbre','lluvia',187],['cordoba','dia',203],['condor','noche',470],['tematico','dorada',112]]],
mundial:['Mundial','Ocho fechas por todo el planeta',[['suecia','dia',148],['mexico','dia',205],['portugal','tarde',206],['zelanda','dia',226],['finlandia','dorada',157],['gales','lluvia',189],['espana','dia',168],['monaco','noche',192]]]};
const VIEJO=CAMPS.corto[2].map(f=>f[0]==='mexico'?['mexico','dia',312]:f);
export const fechas=c=>c.f?(CAMPS[c.f]||CAMPS.corto)[2]:VIEJO;
export const NIVEL={tranqui:['Tranqui','Para arrancar',1.28],parejo:['Parejo','Hay que ir prolijo',1.10],bravo:['Bravo','No perdonan una',.97]};
export const RIVALES=[['Beto Luque',1],['Nati Ferreyra',1.008],['El Turco Abdala',1.022],['Marisol Quinteros',1.035],['Chiche Bazán',1.055],['La Gringa Visconti',1.08],['Pocho Arce',1.12]];
export const PUNTOS=[25,18,15,12,10,8,6,4];
const azar=s=>{let h=Math.imul(s^0x9e3779b9,0x85ebca6b);h^=h>>>13;h=Math.imul(h,0xc2b2ae35);h^=h>>>16;return(h>>>0)/4294967296};
// clasificacion de una fecha: [{n,t,yo}] ordenada; t=0 es abandono
// los campeonatos empezados antes de sacar Jesus Maria guardan esa fecha con la vara que tenia (c.jm)
const JM={corto:[5,'tarde',152],argentino:[4,'noche',152]};
export const arregla=c=>{if(!c||c.v44)return;c.v44=1;const j=JM[c.f||'corto'];if(j&&c.r.length>j[0])c.jm=1};
export function fecha(c,k){const j=c.jm&&JM[c.f||'corto'],[,cl,ref]=j&&j[0]===k?j:fechas(c)[k],b=ref*NIVEL[c.n][2]*(cl==='lluvia'?1.06:cl==='noche'?1.03:1),L=RIVALES.map(([n,f],i)=>{const a=azar(c.s*131+k*17+i*7),q=azar(c.s*57+k*91+i*13);return{n,t:q<.045?0:Math.round(b*(f+(a-.5)*.05)*1000)/1000}});L.push({n:'Vos',yo:1,t:c.r[k]||0});return L.sort((x,y)=>(x.t||1e9)-(y.t||1e9)||(x.yo?1:0)-(y.yo?1:0)).map((o,i)=>({...o,p:o.t?PUNTOS[i]:0}))}
export function tabla(c){const S=new Map([...RIVALES.map(r=>[r[0],{n:r[0],p:0,g:0}]),['Vos',{n:'Vos',p:0,g:0,yo:1}]]);for(let k=0;k<c.r.length;k++)fecha(c,k).forEach((o,i)=>{const s=S.get(o.n);s.p+=o.p;if(!i&&o.t)s.g++});return[...S.values()].sort((a,b)=>b.p-a.p||b.g-a.g||(b.yo||0)-(a.yo||0))}
