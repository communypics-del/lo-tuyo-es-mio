// Lo que se le puede hacer a cada auto. Cada uno tiene sus modificaciones, las que de verdad se le hacen a ese tipo de coche.
// ale: opciones de aleron [valor, nombre]; si falta, el auto ya trae el suyo (o no lleva) y no se toca: queda en af
// p: piezas que se pueden poner y sacar. L labio, E ensanches, T toma del techo, B barreros, G ganchos, A antena, F faros largos, N neon,
//    S persiana de luneta, R parrilla con auxilio, V aletas del techo, C aletas de la trompa, D barra de leds
// tr: tracciones posibles. mo: como se llama cada etapa del motor
const K={L:'labio',E:'ensanche',T:'toma',B:'barreros',G:'ganchos',A:'antena',F:'barral',N:'neon',S:'persiana',R:'parrilla',V:'vortice',C:'canards',D:'leds'};
export const PROPIAS=['persiana','parrilla','vortice','canards','leds'];
const RA=['tras','4x4'],DE=['del','4x4'];
export const PROPIO={
 zonda:{ale:[[0,'Sin alerón'],[1,'De Grupo B']],p:'LTBGAF',tr:RA,mo:['De calle','Compresor','De Grupo B','Evolución 2']},
 puma:{ale:[[0,'Cola limpia'],[3,'Cola de pato']],p:'LETBGAS',tr:RA,mo:['De agencia','Carburadores','Turbo de rally','Grupo B']},
 chamame:{af:1,p:'LTBGAF',tr:RA,mo:['De agencia','Escape y chip','De rally','Forjado']},
 tero:{af:1,p:'LETBGAF',tr:DE,mo:['De agencia','Etapa 1','De rally','Turbo grande']},
 hornero:{af:1,p:'LTBGAD',tr:DE,mo:['El de todos los días','Etapa 1','De rally','Turbo grande']},
 bolita:{af:0,p:'ETBGAFR',tr:['tras'],mo:['De agencia','Escape y carburador','1000 de carrera','Bialbero']},
 vinchuca:{ale:[[1,'Cola de ballena'],[3,'Cola de pato']],p:'LEBGAFR',tr:RA,mo:['De agencia','Turbo más grande','De rally','Doble turbo']},
 vinchucak:{af:1,p:'LGC',tr:['tras'],mo:['De calle','Etapa 1','De resistencia','De clasificación']},
 torcaza:{af:1,p:'LEGN',tr:['tras'],mo:['Doble turbo de fábrica','Turbo simple','Lumbreras agrandadas','De arrancones']},
 torcaza2:{af:1,p:'LEGNC',tr:['tras'],mo:['Doble turbo de fábrica','Turbo simple','Lumbreras agrandadas','De arrancones']},
 yaguar:{ale:[[1,'De serie'],[2,'De pista']],p:'LTBGAFN',tr:RA,mo:['De agencia','Escape y chip','Turbo simple','Preparado a muerte']},
 zorro:{ale:[[1,'De serie'],[2,'De pista']],p:'LTBGAFNV',tr:RA,mo:['De agencia','Escape y chip','De rally','2.3 forjado']},
 sky34:{ale:[[1,'De serie'],[2,'De pista']],p:'LGNC',tr:RA,mo:['De agencia','Sin limitador','2.8 forjado','Turbo simple gigante']},
 calandria:{af:1,p:'LETBGAFC',tr:DE,mo:['De agencia','Etapa 1','De rally','Mundial']},
 huron:{af:0,p:'LEGC',tr:['del'],mo:['De agencia','Etapa 1','De turismo','De clasificación']},
 tijereta:{af:1,p:'LETBGAF',tr:DE,mo:['De agencia','Etapa 1','De rally','Mundial']},
 carancho:{af:1,p:'LETBGAV',tr:DE,mo:['De agencia','Etapa 1','De rally','Mundial']},
 benteveo:{ale:[[0,'Cola limpia'],[1,'De patas'],[2,'De pista']],p:'LGNC',tr:['tras'],mo:['De agencia','Escape y admisión','Con compresor','Con turbo']},
 centella:{af:1,p:'LGNS',tr:['tras'],mo:['De agencia','Escape libre','De pista','Doble turbo grande']},
 arana:{af:1,p:'LGN',tr:['tras'],mo:['De agencia','Escape libre','De pista','Con compresor']}};
const de=id=>PROPIO[id]||PROPIO.chamame,tiene=(id,k)=>{const l=Object.keys(K).find(x=>K[x]===k);return!l||de(id).p.includes(l)};
// deja el auto solo con lo que le corresponde (tambien arregla los guardados de antes)
export function propio(id,t,b){const P=de(id),r={...t};if(!P.ale)r.aleron=P.af;else if(!P.ale.some(x=>x[0]===r.aleron))r.aleron=P.ale.some(x=>x[0]===b.aleron)?b.aleron:P.ale[0][0];
  for(const l in K)if(!P.p.includes(l))r[K[l]]=K[l]==='neon'?'no':0;if(!P.tr.includes(r.traccion))r.traccion=P.tr.includes(b.traccion)?b.traccion:P.tr[0];return r}
// las opciones del taller para este auto; null = no va
export function opcion(id,o){const P=de(id);if(o.k==='aleron')return P.ale?{...o,o:P.ale}:null;if(o.k==='cAler')return P.ale||id==='vinchucak'?o:null;if(o.k==='cBarro')return/[BG]/.test(P.p)?o:null;
  if(o.k==='traccion')return P.tr.length>1?{...o,o:o.o.filter(x=>P.tr.includes(x[0]))}:null;if(o.k==='motor')return{...o,o:o.o.map(([k],i)=>[k,P.mo[i]])};return tiene(id,o.k)?o:null}
