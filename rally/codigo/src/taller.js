// Taller: todo lo que se le puede cambiar a un auto, y como cambia eso el manejo.
export const COLORES=[['Blanco','#f1f1ee'],['Hueso','#e6dcc3'],['Gris claro','#b9bdc1'],['Gris plomo','#5d6369'],['Grafito','#2b2e33'],['Negro','#0e0f11'],
['Rojo','#c81d1a'],['Bordó','#6a1220'],['Naranja','#ee6a12'],['Amarillo','#f4c016'],['Lima','#b6d421'],['Verde inglés','#0f4a2c'],
['Verde','#1f9a4b'],['Turquesa','#18b0b4'],['Celeste','#58b4e0'],['Azul','#1c4fb8'],['Azul noche','#122a5c'],['Violeta','#5a2ea6'],
['Rosa','#ee6fa6'],['Marrón','#5e3a22'],['Arena','#c4a26b'],['Oro','#b58a34'],['Bronce','#8a5a2f'],['Oliva','#5b6135']];
export const nomColor=c=>(COLORES.find(x=>x[1]===c)||['Propio'])[0];
const SN=[[0,'No'],[1,'Sí']];
// pinta: hay que redibujar la pintura; arma: cambia piezas; mec: cambia el manejo; v: desde donde se mira
export const RUBROS=[
 {n:'Pintura',v:'lado',L:[
  {k:'base',t:'Color de la chapa',c:1},{k:'acabado',t:'Acabado',o:[['brillante','Brillante'],['metal','Metalizado'],['perlado','Perlado'],['mate','Mate'],['cromado','Cromado']]},
  {k:'franja',t:'Dibujo',o:[['ninguna','Liso'],['rayos','Franjas de rally'],['doble','Doble raya al medio'],['zocalo','Raya de abajo'],['bicolor','Dos tonos'],['flecha','Flecha'],['estela','Estela'],['geo','Triángulos'],['cuna','Cuña'],['corte','Corte diagonal'],['damero','Cuadritos'],['camu','Camuflado'],['llamas','Llamas'],['telarana','Telaraña'],['diagonal','Rayas cruzadas'],['bandera','Celeste y blanca']]},
  {k:'uno',t:'Color del dibujo 1',c:1},{k:'dos',t:'Color del dibujo 2',c:1},{k:'tres',t:'Color del dibujo 3',c:1},{k:'negroCapo',t:'Capó y techo de otro color',o:[[0,'No'],[1,'Capó'],[2,'Techo'],[3,'Los dos']],v:'capo'},{k:'cCapo',t:'Color de capó y techo',c:1,v:'capo'}]},
 {n:'Calcos y nombres',v:'lado',L:[
  {k:'calcos',t:'Tus calcomanías',cal:1},
  {k:'numOn',t:'Número en las puertas',o:SN},{k:'num',t:'Número',x:3},{k:'cNum',t:'Color del número',c:1},{k:'fNum',t:'Fondo del número',o:[['circulo','Círculo'],['cuadro','Cuadrado'],['nada','Sin fondo']]},
  {k:'piloto',t:'Nombre del piloto',x:16},{k:'copi',t:'Nombre del copiloto',x:16},{k:'puerta',t:'Texto en los costados',x:16},{k:'capoT',v:'capo',t:'Texto en el capó',x:16},{k:'paraT',v:'vidrio',t:'Texto del parabrisas',x:12},{k:'patente',v:'patente',t:'Patente',x:8},{k:'cTexto',t:'Color de las letras',c:1},
  {k:'marcas',t:'Calcos de auspiciantes',o:SN}]},
 {n:'Llantas y gomas',v:'rueda',L:[
  {k:'llanta',t:'Llanta',o:[['chapa','De chapa'],['doce','Doce agujeros'],['cinco','Cinco rayos'],['seis','Seis rayos'],['ocho','Ocho rayos'],['dobles','Rayos dobles'],['malla','De malla'],['turbina','Turbina']]},{k:'cLlanta',t:'Color de la llanta',c:1},{k:'aLlanta',t:'Acabado de la llanta',o:[['pintada','Pintada'],['metal','Metálica'],['cromo','Cromada']]},
  {k:'goma',t:'Gomas',o:[['calle','De calle'],['ripio','De ripio'],['barro','De barro'],['asfalto','De asfalto'],['nieve','De nieve']]},{k:'cPinza',t:'Color de las pinzas de freno',c:1},{k:'trocha',t:'Separadores de rueda',o:[[0,'No'],[1,'Finos'],[2,'Anchos'],[3,'Bien anchos']],v:'frente'},{k:'caida',t:'Inclinación de las ruedas',o:[[0,'Derechas'],[1,'Un poco'],[2,'Bastante'],[3,'Exagerada']],v:'frente'},{k:'presion',t:'Presión',o:[[-1,'Baja'],[0,'Normal'],[1,'Alta']]}]},
 {n:'Carrocería',v:'cola',L:[
  {k:'aleron',v:'cola',t:'Alerón trasero',o:SN},{k:'ensanche',v:'lado',t:'Ensanches remachados',o:SN,j:1},{k:'cAler',v:'cola',t:'Color de las puntas del alerón',c:1},{k:'labio',v:'frente',t:'Labio delantero',o:SN},{k:'toma',v:'techo',t:'Toma de aire del techo',o:SN},{k:'parrilla',v:'techo',t:'Parrilla con auxilio',o:SN},{k:'persiana',v:'cola',t:'Persiana de la luneta',o:SN},{k:'vortice',v:'techo',t:'Aletas del techo',o:SN},{k:'canards',v:'frente',t:'Aletas de la trompa',o:SN},{k:'barreros',v:'rueda',t:'Barreros',o:SN},{k:'cBarro',v:'rueda',t:'Color de barreros y ganchos',c:1},{k:'ganchos',v:'frente',t:'Ganchos de remolque',o:SN},{k:'antena',v:'techo',t:'Antena',o:SN},{k:'espejos',v:'espejo',t:'Espejos',o:SN}]},
 {n:'Luces y vidrios',v:'frente',L:[
  {k:'barral',v:'frente',t:'Faros largos de rally',o:SN},{k:'leds',v:'techo',t:'Barra de leds en el techo',o:SN},{k:'luz',t:'Color de la luz',o:[['calida','Cálida'],['blanca','Blanca'],['amarilla','Amarilla'],['azul','Azulada'],['violeta','Violeta'],['verde','Verde']]},{k:'neon',t:'Neón debajo del auto',o:[['no','No'],['#2f7bff','Azul'],['#19e0ff','Celeste'],['#22ff6a','Verde'],['#ff2f9a','Rosa'],['#a03bff','Violeta'],['#ff3b1e','Rojo'],['#ffb21e','Ámbar'],['#ffffff','Blanco']],v:'abajo'},{k:'vidrio',t:'Vidrios',o:[['claro','Transparentes'],['normal','Normales'],['oscuro','Oscuros'],['espejo','Espejados'],['azul','Azules'],['verde','Verdes'],['ambar','Ámbar'],['rojo','Rojos']],v:'vidrio'}]},
 {n:'Interior',v:'dentro',L:[
  {k:'guantes',t:'Color del volante',c:1},{k:'butaca',t:'Butacas',c:1},{k:'jaula',t:'Jaula antivuelco',o:SN},{k:'cJaula',t:'Color de la jaula',c:1}]},
 {n:'Motor y caja',v:'cola',L:[
  {k:'motor',v:'motor',t:'Motor',o:[[0,'De agencia'],[1,'Etapa 1'],[2,'De rally'],[3,'Bomba']]},{k:'escape',v:'cola',t:'Escape',o:[['original','Original'],['deportivo','Deportivo'],['libre','Libre']]},{k:'marchas',t:'Cantidad de marchas',o:[[4,'4'],[5,'5'],[6,'6']]},{k:'final',t:'Relación de caja',o:[[-2,'Muy larga'],[-1,'Larga'],[0,'Normal'],[1,'Corta'],[2,'Muy corta']]},{k:'traccion',t:'Tracción',o:[['tras','Trasera'],['del','Delantera'],['4x4','Doble']]},{k:'peso',t:'Peso',o:[[0,'Completo'],[1,'Aliviado'],[2,'Pelado al hueso']]}]},
 {n:'Suspensión y frenos',v:'rueda',L:[
  {k:'altura',t:'Altura',o:[[-2,'Muy baja'],[-1,'Baja'],[0,'Normal'],[1,'Alta'],[2,'Muy alta']]},{k:'dureza',t:'Dureza',o:[[-2,'Muy blanda'],[-1,'Blanda'],[0,'Normal'],[1,'Dura'],[2,'Muy dura']]},{k:'barraD',t:'Barra de adelante',o:[[-1,'Floja'],[0,'Normal'],[1,'Firme']]},{k:'barraT',t:'Barra de atrás',o:[[-1,'Floja'],[0,'Normal'],[1,'Firme']]},
  {k:'frenos',t:'Frenos',o:[[0,'De agencia'],[1,'Deportivos'],[2,'De rally']]},{k:'sesgo',t:'Reparto del freno',o:[[-2,'Mucho atrás'],[-1,'Más atrás'],[0,'Parejo'],[1,'Más adelante'],[2,'Mucho adelante']]},{k:'direc',t:'Dirección',o:[[-1,'Lenta'],[0,'Normal'],[1,'Rápida']]}]}];
export const COMUN={acabado:'brillante',negroCapo:0,numOn:1,num:'7',cNum:'#0e0f11',fNum:'circulo',piloto:'A. PILOTO',copi:'B. COPILOTO',puerta:'YERBA NORTE',capoT:'YERBA NORTE',patente:'SRR 082',cTexto:'#122a5c',marcas:1,llanta:'doce',cLlanta:'#b9bdc1',aLlanta:'metal',goma:'ripio',presion:0,
 aleron:1,cAler:'#122a5c',labio:1,toma:1,barreros:1,cBarro:'#17181a',ganchos:1,antena:1,espejos:1,barral:1,persiana:0,parrilla:0,vortice:0,canards:0,leds:0,luz:'calida',vidrio:'normal',buzo:'#122a5c',casco:'#f1f1ee',buzo2:'#122a5c',casco2:'#f1f1ee',guantes:'#2b2e33',butaca:'#0e0f11',jaula:1,cJaula:'#b9bdc1',
 motor:2,escape:'libre',marchas:6,final:0,traccion:'4x4',peso:1,altura:0,dureza:0,barraD:0,barraT:0,frenos:2,sesgo:0,direc:0,neon:'no',trocha:0,caida:0,cPinza:'#c81d1a',cCapo:'#101113'};
// como salio de la agencia: sin nada
export const PELADA={acabado:'brillante',franja:'ninguna',negroCapo:0,numOn:0,piloto:'',copi:'',puerta:'',capoT:'',paraT:'',marcas:0,llanta:'chapa',cLlanta:'#b9bdc1',aLlanta:'pintada',goma:'calle',presion:0,aleron:0,labio:0,toma:0,barreros:0,ganchos:0,antena:0,espejos:1,barral:0,persiana:0,parrilla:0,vortice:0,canards:0,leds:0,luz:'calida',vidrio:'claro',jaula:0,butaca:'#5d6369',buzo:'#2b2e33',buzo2:'#5d6369',
 motor:0,escape:'original',marchas:5,final:-1,peso:0,altura:0,dureza:-1,barraD:0,barraT:0,frenos:0,sesgo:0,direc:0,neon:'no',trocha:0,caida:0,cPinza:'#c81d1a',cCapo:'#101113'};
// ficha de manejo: parte del auto de carrera y le aplica lo elegido
const GOMA={calle:[.95,.80,.72,.86,-.1],ripio:[1,1,1,1,.25],barro:[.92,1.05,1.16,1.10,.4],asfalto:[1.15,.74,.60,.90,-.2],nieve:[.93,1.0,1.06,1.06,1]};
export function ficha(b,t){const e={...b,k:[...b.k],rebote:[...b.rebote],bache:[...b.bache],barra:[...b.barra],inercia:[...b.inercia]};
  const mo=[.52,.76,1,1.22][t.motor]??1,es={original:.97,deportivo:.99,libre:1}[t.escape]??1;e.nm=b.nm.map(v=>v*mo*es);e.corte=b.corte+[-500,-200,0,250][t.motor];
  const n=t.marchas,R=b.marchas,m=[];for(let i=0;i<n;i++)m.push(R[0]*Math.pow(R[R.length-1]/R[0],i/(n-1)));e.marchas=n===R.length?[...R]:m;e.final=b.final*(1+.085*t.final);
  const pe=[95,0,-90][t.peso]+(t.traccion==='4x4'?0:-55)+(t.jaula?0:-25)+(t.aleron?0:-6)+(t.barral?0:-7)+(t.parrilla?24:0)+(t.persiana?5:0)+(t.leds?3:0);e.masa=b.masa+pe;const km=e.masa/b.masa;e.inercia=b.inercia.map(v=>v*km);
  e.reparto=t.traccion==='tras'?0:t.traccion==='del'?1:b.repartoI??.4;e.centro=t.traccion==='4x4'?1:0;
  const du=1+.16*t.dureza,am=1+.13*t.dureza;for(let i=0;i<2;i++){e.k[i]*=du;e.rebote[i]*=am;e.bache[i]*=am;e.barra[i]*=1+.40*(i?t.barraT:t.barraD)}
  e.resto=b.resto+.022*t.altura;e.freno=b.freno*[.72,.88,1][t.frenos];e.sesgo=b.sesgo+.055*t.sesgo;e.direc=1+.22*t.direc;
  e.cla=b.cla*(t.aleron?1:.35)+(t.labio?0:-.03)+(t.canards?.03:0)+(t.vortice?.02:0);e.cda=b.cda*(t.aleron?1:.93)*(t.barral?1:.98)*(t.parrilla?1.06:1);
  const g=GOMA[t.goma]||GOMA.ripio,p=t.presion;e.goma=[g[0]*(1+.02*p),g[1]*(1-.025*p),g[2]*(1-.02*p),g[3],g[4]];e.pinta=1-.25*p;return e}
export const cv=e=>Math.round(Math.max(...e.rpm.map((r,i)=>e.nm[i]*r))/7023.5);
// numeros para mostrar, de 0 a 1
export function notas(e){const p=cv(e)/e.masa;return[['Potencia',cv(e)+' CV',p/.36],['Peso',Math.round(e.masa)+' kg',(e.masa-700)/900],['Agarre en tierra','',(e.goma[1]*(e.centro?1:.9)-.55)/.55],['Agarre en asfalto','',(e.goma[0]-.8)/.4],['Frenos','',(e.freno*e.goma[1]/e.masa)/3.7]]}
