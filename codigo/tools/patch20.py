import re
def P(f,L):
    s=open(f).read()
    for a,b in L:
        n=s.count(a)
        assert n==1,(f,n,a[:90])
        s=s.replace(a,b)
    open(f,'w').write(s)
P('src/world.js',[
("export const spots={};\n","""export const spots={};
// donde puede instalarse cada vecino: cambia en cada partida, siempre lejos del campamento y entre si
export const SITIOS=[[-285,60,'la costa oeste'],[-300,-70,'el noroeste'],[-150,-290,'el norte, detrás de la selva'],[10,-335,'el borde del acantilado'],[180,-240,'el noreste, detrás de las ruinas'],[300,-95,'la costa este'],[265,120,'el sur del desierto'],[170,225,'el sureste'],[-215,215,'el suroeste'],[45,-190,'el valle del norte'],[70,55,'el llano del centro']];
let SEM=1,EVITA=[];export const semilla=(n,ev=[])=>{SEM=n;EVITA=ev};
function casas(flat){const r=rng(SEM),T=SITIOS.map(q=>[r(),q]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]),L=spots.casas=[];const nr=(q,x,z,d)=>Math.hypot(q.x-x,q.z-z)<d;
  for(const paso of[1,.8,.55])for(const[ax,az,t]of T){if(L.length>=8||L.some(q=>q.t===t))continue;let b=null,m=1e9;const f=r()*6.28;for(let k=0;k<520;k++){const R=Math.sqrt(k)*2.6,a=k*2.4+f,x=Math.round((ax+Math.cos(a)*R)/2.5)*2.5+1.25,z=Math.round((az+Math.sin(a)*R)/2.5)*2.5+1.25,h=at(x,z);if(h<2.6||h>46||roadAt(x,z)<20*paso||nr(CAMP,x,z,150*paso)||nr(spots.solar,x,z,120*paso)||nr(spots.silas,x,z,105*paso)||nr(spots.mina,x,z,45)||enZona('volcan',x,z)>-.25||enZona('ruinas',x,z)>-.5||enZona('pantano',x,z)>0||L.some(q=>nr(q,x,z,105*paso))||EVITA.some(q=>nr(q,x,z,34)))continue;
      let lo=h,hi=h;for(let i=0;i<12;i++)for(const d of[6,12]){const y=at(x+Math.cos(i*.524)*d,z+Math.sin(i*.524)*d);lo=Math.min(lo,y);hi=Math.max(hi,y)}if(lo<1.6)continue;const n=(hi-lo)*3+R*.05+Math.max(0,roadAt(x,z)-60)*.03+r()*2;if(n<m){m=n;b={x,z,y:(lo+hi+h*2)/4,t}}}if(b){L.push(b);flat(b.x,b.z,13.5,22,b.y)}}}
"""),
("  paint(new THREE.CatmullRomCurve3([P[0],new THREE.Vector3(9,0,CAMP.z-14)","  casas(flat);\n  paint(new THREE.CatmullRomCurve3([P[0],new THREE.Vector3(9,0,CAMP.z-14)"),
("[spots.silas.x,spots.silas.z,15],[ZONAS.ruinas[1]","[spots.silas.x,spots.silas.z,15],...spots.casas.map(q=>[q.x,q.z,14]),[ZONAS.ruinas[1]"),
# noche mas clara
("K.setRGB(.52,.68,1).multiplyScalar(moon)","K.setRGB(.56,.70,1).multiplyScalar(moon*2.1)"),
("z.r+=.012*nq;z.g+=.020*nq;z.b+=.05*nq;hz.r+=.022*nq;hz.g+=.032*nq;hz.b+=.07*nq;","z.r+=.030*nq;z.g+=.046*nq;z.b+=.092*nq;hz.r+=.048*nq;hz.g+=.068*nq;hz.b+=.125*nq;"),
])
P('src/obra.js',[
("MAT=['Madera','Piedra','Hierro'],MK=['wood','stone','iron'],HP=[45,130,320]","MAT=['Madera','Piedra','Hierro','Obsidiana'],MK=['wood','stone','iron','obs'],HP=[45,130,320,700]"),
("fin('p_empalizada'+m,L)}\n  let L={};","""fin('p_empalizada'+m,L);
    L={};for(const s of[-1,1])caja(L,m?viga[m]:'bark',.24,2.5,.26,s*(C2-.12),1.05,0,{v:1});caja(L,m?viga[m]:'bark',CEL,.2,.24,0,2.3,0);fin('p_porton'+m,L);
    L={};lleno(L,m,0,2.2,.02,2.1);for(const y of[.4,1.7])caja(L,m===2?'rust':'darkwood',2.2,.14,.14,1.1,y,.08);caja(L,m===2?'rust':'darkwood',2.5,.13,.1,1.1,1.05,.09,{rz:.55});fin('p_hojap'+m,L)}
  // obsidiana: la forma de la piedra, negra y con brillo violeta
  for(const n of['p_piso','p_techo','p_pared','p_ventana','p_puerta','p_hoja','p_tejado','p_escalera','p_empalizada','p_porton','p_hojap'])props[n+3]=props[n+1].map(p=>{const g=p.geometry.clone(),c=g.attributes.color=g.attributes.color.clone(),t=p.material===mat('rock')?[.34,.28,.46]:[.5,.42,.6];for(let i=0;i<c.count;i++){const b=(i/36|0)%5===0?1.7:1;c.setXYZ(i,c.getX(i)*t[0]*b,c.getY(i)*t[1]*b,c.getZ(i)*t[2]*b)}return{geometry:g,material:p.material}});
  let L={};
  caja(L,'metal',.95,1.05,.8,0,.56,0,{k:.6,t:.62});for(const y of[.08,1.04])caja(L,'rust',1.02,.1,.87,0,y,0);caja(L,'chrome',.26,.26,.06,.14,.62,.42,{rz:.78});caja(L,'chrome',.06,.34,.06,-.26,.6,.43);fin('p_caja',L);L={};
  for(let i=0;i<5;i++)caja(L,'wood',1.9,.1,.32,0,.42,-.68+i*.34,{s:i*.3});for(const x of[-.75,.75]){caja(L,'darkwood',.18,.16,1.7,x,.3,0);for(const z of[-.6,.6])caja(L,'darkwood',.18,.3,.18,x,.13,z)}caja(L,'rope',1.95,.05,.07,0,.49,.5);fin('p_tarima',L);L={};
  for(let i=0;i<4;i++)caja(L,'driftwood',.95,.07,.24,0,.05,-.37+i*.25,{ry:(i%2-.5)*.06});for(let i=0;i<7;i++)caja(L,'thatch',.4,.03,.3,Math.cos(i*2.4)*.4,.1,Math.sin(i*2.4)*.4,{ry:i});fin('p_escondite',L);L={};
  for(let i=0;i<9;i++){const a=i/9*6.283;caja(L,'rock',.3,.3,.24,Math.cos(a)*.55,.13,Math.sin(a)*.55,{ry:-a})}caja(L,'black',.8,.1,.8,0,.06,0);caja(L,'light',.4,.12,.4,0,.13,0);for(const s of[-1,1])caja(L,'rust',.06,1.1,.06,s*.62,.55,0);caja(L,'rust',1.3,.05,.05,0,1.05,0);caja(L,'metal',.36,.26,.36,0,.76,0,{t:.6});fin('p_fogon',L);L={};
  for(const s of[-1,1]){caja(L,'rust',.7,.07,.08,0,.08,s*.3,{rx:s*.5});for(let i=0;i<6;i++)caja(L,'metal',.06,.2,.06,-.29+i*.116,.18,s*.32,{p:.1})}caja(L,'metal',.3,.05,.3,0,.05,0);caja(L,'rust',.05,.05,.8,.55,.04,0);fin('p_cepo',L);L={};
  caja(L,'darkwood',.12,.95,.12,0,.45,0,{v:1});for(const a of[0,2.1,4.2])caja(L,'darkwood',.08,.7,.08,Math.cos(a)*.22,.25,Math.sin(a)*.22,{rz:Math.cos(a)*.5,rx:-Math.sin(a)*.5});caja(L,'wood',.12,.12,.95,0,.98,.08);for(let i=-3;i<=3;i++)caja(L,'metal',.2,.05,.06,i*.17,1,.42-Math.abs(i)*.07,{ry:-i*.13});caja(L,'driftwood',.03,.03,.8,0,1.07,.15);fin('p_ballesta',L);L={};
  caja(L,'canvas',.42,.18,.42,0,.05,0,{c:[.5,.36,.2]});caja(L,'rope',.46,.05,.1,0,.12,0);caja(L,'red',.12,.06,.12,0,.17,0);for(let i=0;i<5;i++)caja(L,'thatch',.3,.03,.2,Math.cos(i*2.4)*.3,.08,Math.sin(i*2.4)*.3,{ry:i});fin('p_mina',L);L={};
  for(let i=0;i<5;i++)caja(L,'darkwood',1.3,.09,.24,0,.1,-.52+i*.26,{s:i*.3});for(const s of[-1,1])caja(L,'rust',.09,.05,1.3,s*.42,.16,0);caja(L,'chrome',.22,.05,.05,0,.19,.35);for(let i=0;i<8;i++){const a=i*.785;caja(L,'rock',.24,.16,.24,Math.cos(a)*.86,.06,Math.sin(a)*.86,{ry:a})}fin('p_tunel',L);L={};
  caja(L,'rust',1.25,.16,.12,0,1.05,.16);for(const s of[-1,1])caja(L,'metal',.12,.3,.2,s*.56,1.05,.1);fin('p_tranca',L);
  // piedra de volcan y azufre
  for(const[n,c,m2]of[['v_obs',[.26,.2,.36],'glass'],['v_azu',[1.7,1.5,.35],'canvas']]){L={};const r=rng(n.length*7+c[0]*10);for(let i=0;i<11;i++){const a=r()*6.28,q=r()*.55,h=.4+r()*.9;caja(L,n==='v_obs'?'rock':'canvas',.24+r()*.3,h,.24+r()*.3,Math.cos(a)*q,h*.4,Math.sin(a)*q,{ry:a,rz:(r()-.5)*.8,rx:(r()-.5)*.8,p:.35,c:c.map(v=>v*(.8+r()*.7)),k:1.4})}fin(n,L)}
  L={};"""),
# catalogo
("{g:0,n:4,c:1,t:'Escalera'},","{g:0,n:4,c:1,t:'Escalera'},\n  secreta:{g:0,n:6,e:1,t:'Puerta secreta',rec:1,d:'Por fuera parece una pared. Solo tú sabes que se abre.'},tranca:{g:0,cost:{iron:4,wood:2},l:1,t:'Tranca',d:'Refuerza una puerta: aguanta el triple y no se abre con ganzúa.'},"),
("antorcha:{g:1,cost:{wood:2},c:1,t:'Antorcha'},","antorcha:{g:1,cost:{wood:2},c:1,t:'Antorcha'},fogon:{g:1,cost:{stone:6,iron:2},c:1,t:'Fogón',d:'Para asar carne en tu casa. También ahuyenta animales.'},\n  tarima:{g:1,cost:{wood:8},c:1,t:'Tarima',d:'Aquí guardas hasta 3 piezas del barco, también las pesadas. A la vista de todos.'},caja:{g:1,cost:{iron:14,obs:3,oro:5},c:1,t:'Caja fuerte',rec:2,d:'Guarda 3 piezas y tus cosas. Solo se abre con explosivos.'},escondite:{g:1,cost:{wood:6},l:1,t:'Escondite',nec:'pala',d:'Un cajón enterrado para piezas livianas. Casi nadie lo encuentra.'},"),
("empalizada:{g:2,n:4,e:1,t:'Empalizada'},","empalizada:{g:2,n:4,e:1,t:'Muralla',d:'Rodea el terreno. No necesita piso.'},porton:{g:2,n:6,e:1,t:'Portón',d:'La puerta de la muralla. Pasa la chata.'},\n  cepo:{g:2,cost:{iron:5},l:1,t:'Cepo',rec:3,d:'Muerde la pierna de quien lo pisa.'},ballesta:{g:2,cost:{wood:6,iron:4,obs:1},l:1,t:'Ballesta automática',rec:4,d:'Dispara sola a quien pase por delante de noche.'},mina:{g:2,cost:{azu:3,iron:2,wood:2},l:1,t:'Mina de azufre',rec:5,d:'Explota. También rompe lo que tenga cerca, y puede matar.'},tunel:{g:2,cost:{wood:10,stone:4},l:1,t:'Boca de túnel',rec:6,nec:'pala',d:'Pon dos y quedan unidas por debajo de la tierra.'},"),
("venda:{g:3,cost:{coco:1,wood:1},h:1,t:'Venda',d:'Cura heridas al instante.'},","venda:{g:3,cost:{coco:1,wood:1},h:1,t:'Venda',d:'Cura heridas al instante.'},\n  tea:{g:3,cost:{wood:3,coco:1},h:1,t:'Antorcha de mano',d:'Ilumina mientras caminas. De noche también te delata.'},picoh:{g:3,cost:{iron:8,wood:3},h:1,t:'Pico de hierro',d:'El único que rompe obsidiana, y el doble de rápido con todo.',nec:'pico'},cizalla:{g:3,cost:{iron:7},h:1,t:'Cizalla',d:'Corta puertas de hierro, cepos y alambres sin hacer mucho ruido.'},ganzua:{g:3,cost:{iron:2},h:1,t:'2 ganzúas',d:'Abren puertas y baúles en silencio. A veces se rompen.'},bomba:{g:3,cost:{azu:4,wood:2,iron:1},h:1,t:'Explosivo',rec:5,d:'Rompe cualquier material. Lo oye media isla.'},prisma:{g:3,cost:{iron:4,oro:3},h:1,t:'Largavista',d:'Espías las casas desde el doble de lejos y en la mitad de tiempo.'},"),
("lanza:{g:4,","machete:{g:4,cost:{iron:6,wood:2},h:1,t:'Machete',d:'Rápido y corto. Bueno contra personas.'},lanza:{g:4,"),
("m===1?{stone:c.n+1,wood:1}:{iron:Math.ceil(c.n*.7),wood:1}","m===1?{stone:c.n+1,wood:1}:m===2?{iron:Math.ceil(c.n*.7),wood:1}:{obs:Math.ceil(c.n*.6),iron:1}"),
("modelo=(t,m)=>t==='baul'?'chest':","modelo=(t,m)=>t==='baul'?'chest':t==='secreta'?'p_pared'+m:"),
("const DIR=[[0,-1],[-1,0],[0,1],[1,0]];","export const DIR=[[0,-1],[-1,0],[0,1],[1,0]],GUARDA={baul:2,caja:3,escondite:2,tarima:3},esMuro=t=>t==='empalizada'||t==='porton';"),
("this.dib();W.sinPasto.f=(x,z)=>this.L.some(","this.dib();const ot=W.sinPasto.f;W.sinPasto.f=(x,z)=>ot?.(x,z)||this.L.some("),
("o.t==='piso'||o.t==='empalizada'||l<0)return true","o.t==='piso'||esMuro(o.t)||l<0)return true"),
("return q&&q.t!=='empalizada'});if(pared(i,j))","return q&&!esMuro(q.t)});if(pared(i,j))"),
("this.hayPiso(x,z)&&t!=='latas'&&t!=='red')no='Va fuera","this.hayPiso(x,z)&&!['latas','red','cepo','ballesta','mina','tranca'].includes(t))no='Va fuera"),
("      if(at(x,z)<.3&&!no)no='Eso es agua';","      if(t==='tranca'){const z=this.L.filter(q=>q.t==='puerta'&&!q.tranca).map(q=>[Math.hypot(q.x-p.x-fx*1.5,q.z-p.z-fz*1.5),q]).sort((a,b)=>a[0]-b[0])[0];if(z&&z[0]<3){o.en=z[1];o.x=z[1].x;o.z=z[1].z;o.y=z[1].y;o.a=z[1].a;no=''}else no='Acércate a una puerta sin tranca'}\n      const pz=this.hayPiso(x,z);if(pz&&t!=='tranca')o.y=this.altoSuelo(x,z,p.y);\n      if(at(x,z)<.3&&!no)no='Eso es agua';"),
("const s=t!=='empalizada'&&!(this.suelo(I,J,l)","const s=!esMuro(t)&&!(this.suelo(I,J,l)"),
("if(t==='empalizada'){o.l=0;","if(esMuro(t)){o.l=0;"),
("find(q=>q&&q.t!=='empalizada')||DIR","find(q=>q&&!esMuro(q.t))||DIR"),
("this.L.length>=420","this.L.length>=520"),
("if(q&&q.y<y+1.3&&q.y>h)h=q.y}return h}","if(q&&q.y<y+1.3&&q.y>h)h=q.y}if(this.ajena)for(const q of this.pz||[])if(q.tapa&&Math.abs(q.x-x)<2.4&&Math.abs(q.z-z)<2.4)h=Math.max(h,q.y0);if(this.otra)h=Math.max(h,this.otra.altoSuelo(x,z,y));return h}"),
("if(o.t==='baul')o.c??=","if(o.t==='baul'||o.t==='caja'||o.t==='escondite')o.c??="),
("porMat(o.t)?HP[o.m]*(o.t==='puerta'||o.t==='ventana'?.6:1):40}","(porMat(o.t)?HP[o.m]*(o.t==='puerta'||o.t==='ventana'?.6:1):o.t==='caja'?600:40)+(o.tranca?HP[o.m]*1.2:0)}\n  // varias piezas de una vez, con una sola pasada de terreno y dibujo\n  pone(L){const h=[];for(const o of L){if(this.k.has(this.clave({...o,id:-1})))continue;o.id=this.id++;o.hp=this.max(o);if(o.t==='pozo'){o.y0=o.y;o.y=o.y0-2.7;h.push([o.x,o.z])}if(o.t==='red')o.on=1;this.L.push(o);this.k.set(this.clave(o),o)}if(h.length)W.hundir(h,-2.7);for(const o of L)if(o.id)this.fis(o);this.dib()}\n  borra(f){const h=[];for(const o of this.L.filter(f)){this.k.delete(this.clave(o));this.L.splice(this.L.indexOf(o),1);for(const c of o._c||[])this.world.removeCollider(c,false);o._c=null;if(o._h){this.scene.remove(o._h);o._h=null}if(o.t==='pozo')h.push([o.x,o.z])}if(h.length)W.hundir(h,2.7)}"),
("case'tejado':c(C2,.06","case'porton':for(const s of[-1,1])c(.12,1.25,.13,s*(C2-.12),1.05,0);o._p=c(1.08,1.05,.08,0,1.05,0);o._p.setSensor(!!o.ab);if(!o._h){const g=make('p_hojap'+o.m),k=new THREE.Group();k.add(g);k.position.set(o.x-Math.cos(a)*1.1,o.y,o.z+Math.sin(a)*1.1);k.rotation.y=a+(o.ab?-1.65:0);this.scene.add(k);o._h=k}break;\n      case'secreta':o._p=c(C2,h,.1,0,h,0);o._p.setSensor(!!o.ab);if(!o._h){const g=make('p_pared'+o.m),k=new THREE.Group();g.position.x=C2;k.add(g);k.position.set(o.x-Math.cos(a)*C2,o.y,o.z+Math.sin(a)*C2);k.rotation.y=a+(o.ab?-1.65:0);this.scene.add(k);o._h=k}break;\n      case'caja':c(.5,.55,.42,0,.55,0);break;case'tarima':c(.95,.24,.85,0,.24,0);break;case'fogon':c(.6,.2,.6,0,.2,0);break;case'ballesta':c(.2,.5,.2,0,.5,0);break;case'tejado':c(C2,.06"),
("  abrir(o){o.ab=o.ab?0:1;","  abrir(o,v){if(v!=null&&!!o.ab===!!v)return;o.ab=o.ab?0:1;"),
("if(o.t==='red'&&!o.on)continue;","if(o.t==='red'&&!o.on||o.t==='cepo'&&o.off||o.oc||o.t==='secreta'||this.ve&&!this.ve(o))continue;if(o.tranca)add('p_tranca',o);"),
("dib(){const by={}","dib(){this.pz=this.L.filter(q=>q.t==='pozo');if(this.ve)for(const o of this.L)if(o._h)o._h.visible=this.ve(o);const by={}"),
("if(e&&!(e.t==='puerta'&&e.ab))q+=e.hp/7","if(e&&!e.ab)q+=e.hp/7"),
("return e&&!(e.t==='puerta'&&e.ab)?e:null","return e&&!e.ab?e:null"),
("o.t==='estacas'||o.t==='red'&&sabe.includes(o.id)","o.t==='estacas'||(o.t==='red'||o.t==='cepo'||o.t==='mina')&&sabe.includes(o.id)"),
])
