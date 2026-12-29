// maneja como una persona que derrapa y mide estilo, vuelcos y salidas: node tools/estilo.cjs tramo auto [foto]
const {abrir,T}=require('./lib.cjs');(async()=>{const[,,t,au,foto]=process.argv,p=await abrir({w:1180,h:820,cfg:{clima:'dia',cam:2,calidad:'baja',danos:'chapa',tramo:t,auto:au||'chamame'}});
const r=await p.evaluate(async([foto])=>{const g=__g,c=g.c;g.larga(1);g.W.cnt=.01;let t0=performance.now(),i=0,vol=0,fu=0,der=0,mb=0,nan=0,ga=0,sh=0;const tx=[],el=document.querySelector('#est small');let ul='';const q=g.man,pa=q.pasa.bind(q);
for(;i<60*150&&performance.now()-t0<55000;i++){g.W.piloto=1.0;
 // copia lo que haria el piloto pero con volante brusco y freno de mano en las curvas
 g.mundo(1/60);if(g.E.est!=='corre'&&i>60)break;if(!isFinite(c.pos.x+c.vel.x)){nan=1;break}if(c.volc>.5)vol++;if(c.fuera)fu++;if(Math.abs(c.beta)>.17&&Math.abs(c.v)>6)der++;mb=Math.max(mb,Math.abs(c.v)>6?Math.abs(c.beta):0);if(el.className&&el.textContent!==ul){ul=el.textContent;if(tx.length<14)tx.push(ul)}if(!el.className)ul='';
 if(foto&&!sh&&i>600&&Math.abs(c.beta)>.35&&+c.der>.8){sh=1;break}}
return{seg:i/60|0,avz:g.W.avz|0,est:g.E.est,vol:vol/60,fuera:+(fu/60).toFixed(1),derrape:+(der/60).toFixed(1),maxBeta:+(mb*57).toFixed(0),pen:g.W.pen,nan,tx}},[foto]);console.log(t,au,JSON.stringify(r));if(foto){await p.evaluate(()=>__g.pinta1());await p.screenshot({path:T+foto+'.png'})}await p.fin()})();
