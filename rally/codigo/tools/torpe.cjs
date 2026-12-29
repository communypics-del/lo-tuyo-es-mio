// jugador torpe: ve tarde (.2 s), dobla de mas y casi no frena. Compara manejo viejo y nuevo: node tools/torpe.cjs tramo auto vivo|simu
const {abrir}=require('./lib.cjs');(async()=>{const[,,t,au,m]=process.argv,p=await abrir({w:320,h:200,cfg:{clima:'dia',cam:2,calidad:'baja',danos:'chapa',tramo:t,auto:au,manejo:m}});
const r=await p.evaluate(async()=>{const g=__g,c=g.c;g.larga(1);g.W.cnt=.01;for(let i=0;i<4;i++)g.mundo(1/60);const M=g.man,Q=[];let t0=performance.now(),i=0,fu=0,vol=0,cho=0,nv=0,ant=0,der=0,sm=0,s1=0,tq=0;
 M.pasa=()=>{const v={...U};Q.push(v);const q=Q.length>12?Q.shift():Q[0];M.dir+=(q.d-M.dir)*.3;M.gas=q.g;M.freno=q.f;M.mano=q.m;M.mx=M.my=0};let U={d:0,g:1,f:0,m:0};const G=[];
 for(;i<60*75&&performance.now()-t0<50000;i++){// el piloto calcula, el torpe exagera
  g.W.piloto=0;const cc={ctl:{}};const P=g.maneja;const o={s:c.s,v:c.v,pos:c.pos,rt:c.rt,fw:c.fw,tope:()=>c.tope(),ctl:{}};P(o,1,.95);U={d:Math.max(-1,Math.min(1,Math.round(o.ctl.dir*1.7*3)/3)),g:o.ctl.freno>.35?0:1,f:o.ctl.freno>.35?1:0,m:0};
  g.mundo(1/60);if(g.E.est!=='corre'&&i>60)break;if(c.fuera)fu++;if(c.volc>.6)vol++;if(Math.abs(c.beta)>.17&&c.v>6)der++;if(c.golpe>.5&&!ant)cho++;ant=c.golpe>.5;tq=Math.abs(c.v)<1?tq+1:0;if(tq>120||c.volc>2.5){g.vuelve();nv++;tq=0}}
 return{seg:i/60|0,metros:g.W.avz|0,fueraSeg:+(fu/60).toFixed(1),vueltas:nv,choques:cho,volcado:+(vol/60).toFixed(1),derrape:+(der/60).toFixed(1),est:Math.round(g.ES?.tot||0)}});console.log(t,au,m,JSON.stringify(r));await p.fin()})();
