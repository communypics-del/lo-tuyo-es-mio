// el lobby adentro de mi garage: node tools/lobby.cjs [w h calidad]
const {abrir}=require('./lib.cjs');(async()=>{const[w,h,cal='baja']=process.argv.slice(2),t0=Date.now(),l=(...x)=>console.log(((Date.now()-t0)/1000).toFixed(1),...x);const p=await abrir({w:+(w||1180),h:+(h||820),cfg:{clima:'dia',calidad:cal,auto:'gavilan',autos:{torito:{base:'#c81d1a'},tatu:{base:'#1d6b45'},potrillo:{base:'#f4c016'},hornero:{base:'#123456'}}}});l('abre',await p.evaluate(()=>Object.keys(__g.cfg.autos).join()));
const F=async n=>{await p.evaluate(()=>{for(let i=0;i<20;i++)__g.mundo(1/60);__g.pinta1()});await p.screenshot({path:p.T+n+'.png'});l(n)};const E=()=>p.evaluate(()=>{const g=__g.GA,s=g.salon();return JSON.stringify({f:g.fondo,en:__g.UI.en,a:__g.cfg.auto,lug:g.lugar,obs:s.obs.map(o=>(o.id||o.d.t||'c')+(o.g.visible?'':'-')).join()})});
await p.evaluate(()=>{__g.garage()});await p.waitForTimeout(6000);l(await E());await F('lob1');
await p.click('.gc button:nth-child(4)');await p.waitForTimeout(3500);l(await E());await F('lob2');
await p.evaluate(()=>__g.UI.taller(0));await p.waitForTimeout(3000);await F('lob3');l(await E());
await p.evaluate(()=>__g.UI.casa.abre());await p.waitForTimeout(3500);l(await E());await F('lob4');
await p.evaluate(()=>__g.UI.casa.sale());await p.waitForTimeout(1500);l(await E());await p.fin()})().catch(e=>{console.log(String(e).slice(0,600));process.exit(1)});
