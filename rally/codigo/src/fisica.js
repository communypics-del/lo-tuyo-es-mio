// Fisica del auto, 240 pasos por segundo: cuerpo rigido, cuatro suspensiones, neumaticos sobre grava, turbo, diferenciales y golpes.
// Parte de la estructura (suspension por rayo, curva combinada, anclaje en reposo) viene de drive-game, (c) 2026 bwchoi, licencia MIT (ver LICENCIAS.txt).
import {Vector3,Quaternion,Matrix4} from 'three';import {pisa,H,pose,T as TRA} from './camino.js';
const G=9.81,clamp=(v,a,b)=>v<a?a:v>b?b:v,mix=(a,b,t)=>a+(b-a)*t,V=()=>new Vector3();export const DT=1/240;const UNO=[1,1,1,1];
export const AUTO={nombre:'Zonda 82',masa:1360,inercia:[1720,1850,560],comH:.5,ejeD:-1.13,ejeT:1.36,trocha:.76,radio:.325,largo:[-1.98,1.93],ancho:.87,
  k:[50000,45000],rebote:[4300,4000],bache:[2700,2500],barra:[9000,13000],resto:.30,tope:.2,anclaY:.045,
  rpm:[800,1500,2200,2800,3400,4000,4800,5500,6200,6800,7200],nm:[130,190,290,395,435,440,425,395,350,300,120],ralenti:950,corte:7050,
  marchas:[3.05,2.12,1.6,1.27,1.04,.86],final:4.35,atras:3,reparto:.4,freno:4700,sesgo:.57,cola:.955,cda:.78,cla:.35};
const par=(e,r)=>{const R=e.rpm,N=e.nm;if(r<=R[0])return N[0];for(let i=1;i<R.length;i++)if(r<=R[i])return mix(N[i-1],N[i],(r-R[i-1])/(R[i]-R[i-1]));return 0};
let PUNTOS=[[-.8,-.3,-1.95],[.8,-.3,-1.95],[-.8,-.3,1.88],[.8,-.3,1.88],[-.50,.73,-.05],[.50,.73,-.05],[-.52,.64,.75],[.52,.64,.75],[-.86,.12,-1.8],[.86,.12,-1.8],[-.86,.2,1.8],[.86,.2,1.8],[0,-.33,-.4],[0,-.33,.8]].map(p=>new Vector3(...p));
const P0=PUNTOS;const AFUERA=PUNTOS.map((p,i)=>i<4?new Vector3(0,-.75,Math.sign(p.z)*.66):i<8?new Vector3(0,1,0):i<12?new Vector3(Math.sign(p.x),0,0):new Vector3(0,-1,0)),TOPE_C=PUNTOS.map((p,i)=>i<4?.12:i<8?.32:i<12?.18:.05);
export class Coche{
  constructor(e=AUTO){this.e=e;this.pos=V();this.vel=V();this.q=new Quaternion();this.w=V();this.iq=new Quaternion();this.F=V();this.T=V();this.up=V();this.fw=V();this.rt=V();
    this.r=[0,1,2,3].map(i=>({i,del:i<2,x:(i&1?1:-1)*e.trocha,z:i<2?e.ejeD:e.ejeT,om:0,giro:0,comp:.07,rate:0,carga:0,toca:false,sa:0,sr:0,desl:0,p:{},c:V(),dir:0,pin:0}));
    this.ctl={dir:0,gas:0,freno:0,mano:0};this.ayuda={trac:.6,estab:.6,abs:true};this.auto=true;this.a=[V(),V(),V(),V(),V(),V()];this.sano();this.rompe=1;this.con=new Map();this.golpes=[];this.rocas=null;this.uv=99;this.ug=0;this._n=V();this._v=V();this._l=V();this.agarre=1;this.vivo=1;this.cero()}
  cero(){this.marcha=1;this.rpm=this.e.ralenti;this.tc=0;this.cd=0;this.hold=0;this.nb=0;this.pat=0;this.turbo=0;this.corta=0;this.volc=0;this.aire=0;this.caida=0;this.g=V();this.golpe=0;this.s=0;this.lat=0;this.panza=0;this.descarga=0;this.der=0;this.derT=0;this.fv=0;this.vh=null}
  ponEn(x,z,tx,tz){const y=H(x,z),m=new Matrix4().lookAt(V(),new Vector3(tx,(H(x+tx*2,z+tz*2)-H(x-tx*2,z-tz*2))/4,tz),new Vector3(0,1,0));this.q.setFromRotationMatrix(m);this.vel.set(0,0,0);this.w.set(0,0,0);this.pos.set(x,y+this.e.comH+.03,z);this.cero();for(const r of this.r){r.om=0;r.comp=.07;r.sa=0}this.ult=[x,z,tx,tz]}
  pone(s,sentido=1){this.ult=null;const p=pose(s),m=new Matrix4().lookAt(V(),new Vector3(p.tx*sentido,(pose(s+3).y-pose(s-3).y)/6*sentido,p.tz*sentido),new Vector3(0,1,0));this.q.setFromRotationMatrix(m);this.vel.set(0,0,0);this.w.set(0,0,0);this.pos.set(p.x,Math.max(p.y,H(p.x,p.z))+this.e.comH+.03,p.z);this.cero();for(const r of this.r){r.om=0;r.comp=.07;r.sa=0}this.s=s}
  equipa(e){this.e=e;if(e.dim){const{L,W,H:h}=e.dim,c=e.comH,f=-L[1]-.03,t=-L[0],w=W-.07,x=W*.60;PUNTOS=[[-w,.2-c,f],[w,.2-c,f],[-w,.2-c,t],[w,.2-c,t],[-x,h-.01-c,-.05+e.ejeD+1.13],[x,h-.01-c,-.05+e.ejeD+1.13],[-x,h-.09-c,.75+e.ejeD+1.13],[x,h-.09-c,.75+e.ejeD+1.13],[-W,.12,f+.15],[W,.12,f+.15],[-W,.2,t-.08],[W,.2,t-.08],[0,.17-c,-.4],[0,.17-c,.8]].map(p=>new Vector3(...p))}else PUNTOS=P0;for(const r of this.r){r.x=(r.i&1?1:-1)*e.trocha;r.z=r.del?e.ejeD:e.ejeT;r.rad=e.radio}}
  topeM(){const c=this.dano.caja,n=this.e.marchas.length;return c>.95?Math.min(n,3):c>.75?n-2:c>.5?n-1:n}
  sube(){if(this.marcha<0)this.marcha=1;else if(this.marcha<this.topeM()&&this.tc<=0){this.marcha++;this.tc=.13+this.dano.caja*.5;this.hold=2.5}}
  baja(){if(this.marcha>1&&this.tc<=0){const o=(this.r[0].om+this.r[1].om+this.r[2].om+this.r[3].om)/4;if(o*this.e.marchas[this.marcha-2]*this.e.final*9.55<this.e.corte+350){this.marcha--;this.tc=.12;this.hold=2.5}}else if(this.marcha===1&&Math.abs(this.v)<2)this.marcha=-1}
  tope(){const v=Math.abs(this.v);return clamp(.58/(1+Math.pow(v/21,1.5)),.15,.58)}
  suma(p,d,m){const a=this.a[5].copy(p).sub(this.pos);this.F.addScaledVector(d,m);this.T.addScaledVector(a.cross(d),m)}
  velEn(p,o){return o.copy(this.w).cross(this.a[4].copy(p).sub(this.pos)).add(this.vel)}
  empuje(p,n,j){this.vel.addScaledVector(n,j/this.e.masa);const a=this.a[5].copy(p).sub(this.pos).cross(n).multiplyScalar(j).applyQuaternion(this.iq);const I=this.e.inercia;a.set(a.x/I[0],a.y/I[1],a.z/I[2]).applyQuaternion(this.q);this.w.add(a)}
  masaEn(p,n){const a=this.a[5].copy(p).sub(this.pos).cross(n).applyQuaternion(this.iq),I=this.e.inercia;return 1/(1/this.e.masa+a.x*a.x/I[0]+a.y*a.y/I[1]+a.z*a.z/I[2])}
  // ---------- danos. motor, radiador, direccion, caja y, por rueda, suspension, cubierta y torcedura. izq/der: cuanto se perdio de giro hacia cada lado
  sano(){this.dano={motor:0,rad:0,dir:0,susp:0,caja:0,lado:0,izq:0,der:0,temp:88,luces:1,muerto:''};this.cr=PUNTOS.map(()=>0);for(const r of this.r){r.sus=0;r.tor=0;r.aire=1;r.pinch=0;r.perd=false;r.freno=1;r.rad=this.e.radio}this.tos=0;this.con?.clear()}
  // golpe: l y u (hacia afuera) en ejes del auto; v velocidad del choque; k que tan fuerte fue de 0 a 1
  registra(l,u,v,ex){this.golpe=Math.max(this.golpe,clamp(v/9,0,1));const D=this.dano,q=this.rompe,Eo=clamp(Math.pow(Math.max(0,v-2.6)/13,1.55),0,1.3),E=Eo*q;if(E>0){const fr=clamp((-l.z-1)/.7,0,1),tr=clamp((l.z-1)/.7,0,1),de=u.z<-.5?1:0;
      D.rad=Math.min(1,D.rad+E*fr*de*(1-Math.min(1,Math.abs(l.x)/1.1))*1.9);D.motor=Math.min(1,D.motor+E*(fr*de*.55+tr*(u.z>.4?.75:.2)));D.caja=Math.min(1,D.caja+E*(tr*.5+(u.y<-.6?.5:.1)));
      for(const r of this.r){const dx=l.x-r.x,dz=l.z-r.z,d=Math.hypot(dx,dz*.85,(l.y+.15)*.5),k=E*clamp(1.35-d/.95,0,1)*1.75;if(k>.015)this.rueda(r,k,Math.sign(u.z||1))}
      this.junta_()}
    if(this.golpes.length<30)this.golpes.push({l:l.clone(),v,u:u.clone(),E:Eo,...ex})}
  rueda(r,k,s){const D=this.dano;r.sus=Math.min(1,r.sus+k*.8);r.tor=clamp(r.tor+(r.x>0?1:-1)*(s<0?1:-.7)*k*.16,-.3,.3);if(k>.16)r.freno=Math.max(0,r.freno-k*.9);if(k>.13)r.pinch=Math.max(r.pinch,k*.9);if(r.del){const a=r.x>0?'der':'izq';D[a]=Math.min(1,D[a]+k*1.25);D[a==='der'?'izq':'der']=Math.min(1,D[a==='der'?'izq':'der']+k*.22)}if(r.sus>=1&&k>.3&&!r.perd){r.perd=true;r.pinch=1;this.golpes.push({perd:r.i,l:new Vector3(r.x,-.2,r.z),u:new Vector3(Math.sign(r.x),0,0),v:0,E:0})}}
  // arreglo de apuro al costado del camino: endereza lo que se puede, no hace milagros
  // rueda de auxilio puesta a las corridas: rueda sana, pero la suspension queda sentida
  cambia(r){const D=this.dano;r.perd=false;r.aire=1;r.pinch=0;r.sus=Math.min(r.sus,.35);r.tor*=.25;r.freno=Math.max(r.freno,.8);r.om=0;if(r.del){const a=r.x>0?'der':'izq';D[a]=Math.min(D[a],.28)}this.junta_()}
  remienda(){const D=this.dano;D.izq=Math.min(D.izq,.55);D.der=Math.min(D.der,.55);D.temp=Math.min(D.temp,100);D.caja=Math.min(D.caja,.45);D.motor=Math.min(D.motor,.4);D.rad=Math.min(D.rad,.5);for(const r of this.r){r.tor*=.5;if(!r.perd){r.sus=Math.min(r.sus,.6);if(r.aire<.5){r.aire=.75;r.pinch=0}}}this.junta_()}
  junta_(){const D=this.dano,R=this.r;D.susp=Math.max(...R.map(r=>r.sus));D.dir=Math.max(D.izq,D.der);D.lado=clamp((R[1].tor+R[0].tor)*4,-1,1)}
  desgasta(dt){const D=this.dano,R=this.r,q=this.rompe;if(!q)return;for(const r of R){if(r.pinch>0&&r.aire>0)r.aire=Math.max(0,r.aire-dt*r.pinch*r.pinch*.9);r.rad=r.perd?mix(.13,this.e.radio,r.gato||0):r.gato?Math.max(r.rad,this.e.radio-.055*(1-r.aire)*(1-r.gato)):this.e.radio-.055*(1-r.aire)}
    const c=this.ctl,ob=88+D.rad*(26+75*c.gas)*(1-.35*clamp(Math.abs(this.v)/30,0,1));D.temp+=(ob-D.temp)*dt*(ob>D.temp?.045+.05*D.rad:.09);if(D.temp>118)D.motor=Math.min(1,D.motor+dt*(D.temp-118)*.0011);
    this.tos-=dt;if(this.tos<-.12&&D.motor>.3&&Math.random()<dt*(D.motor-.2)*5)this.tos=.05+Math.random()*.16*D.motor;
    if(!D.muerto){if(D.motor>=1)D.muerto='motor';else if(R.filter(r=>r.perd).length>1)D.muerto='ruedas';else if(D.izq>.97&&D.der>.97)D.muerto='direccion'}}
  paso(dt){const e=this.e,F=this.F.set(0,-e.masa*G,0),T=this.T.set(0,0,0),A=this.a,c=this.ctl,D=this.dano;this.iq.copy(this.q).invert();const up=this.up.set(0,1,0).applyQuaternion(this.q),fw=this.fw.set(0,0,-1).applyQuaternion(this.q),rt=this.rt.set(1,0,0).applyQuaternion(this.q),R=this.r;
    const v=this.v=this.vel.dot(fw),vl=this.vel.dot(rt);this.beta=Math.abs(v)>4?Math.atan2(vl,Math.abs(v)):0;
    // direccion: el tope baja con la velocidad y la ayuda contravolantea hacia donde va el auto
    const vivo=this.vivo&&this.marcha>0;let dir=c.dir*Math.min(.62,this.tope()*(e.direc||1)*(vivo?1.12:1));const b=this.beta,mu=.05;if(vivo&&v>5&&this.der>.02){const k=this.der;dir=dir*(1-.62*k)+clamp(b*.92,-.58,.58)*k+(1-k)*(Math.abs(b)>mu?(b-Math.sign(b)*mu)*.6:0)}else if(v>5&&Math.abs(b)>mu)dir+=clamp((b-Math.sign(b)*mu)*(.35+.55*this.ayuda.estab),-.42,.42);dir=clamp(dir,-.62*(1-.9*D.izq*D.izq*(D.izq>.25?1:.5)),.62*(1-.9*D.der*D.der*(D.der>.25?1:.5)));this.desgasta(dt);
    // motor, embrague y turbo
    const rel=(this.marcha<0?e.atras:e.marchas[this.marcha-1])*e.final,sg=this.marcha<0?-1:1,om=e.reparto*(R[0].om+R[1].om)/2+(1-e.reparto)*(R[2].om+R[3].om)/2,rr=Math.abs(om)*rel*9.549,ru=Math.abs(v)/e.radio*rel*9.549;
    this.tc-=dt;this.ug-=dt;this.cd-=dt;this.hold-=dt;const lanza=Math.abs(this.marcha)===1&&c.gas>.1&&rr<e.ralenti+c.gas*3300,pat=lanza?e.ralenti+c.gas*3300:rr;this.rpm+=(clamp(pat,e.ralenti,e.corte+150)-this.rpm)*Math.min(1,dt*(this.tc>0?14:45));
    // freno de mano: un toque cruza el auto; si se mantiene, corta la fuerza y tambien frena (menos que el pedal)
    this.tmano=c.mano>.3?(this.tmano||0)+dt:0;const rampa=clamp((this.tmano-.15)/.35,0,1);
    const pisado=c.freno>.55||c.mano>.3,suelto=this.tc>0||lanza||pisado&&rr<1800||c.mano>.3;
    // si patina con el motor al tope tambien sube: la marcha larga le devuelve el agarre (antes quedaba clavado en primera)
    this.nb-=dt;this.pat=c.gas>.5&&rr>e.corte-450&&this.tc<=0?this.pat+dt:0;const sg_=this.marcha>0&&this.marcha<this.topeM()?e.marchas[this.marcha]/e.marchas[this.marcha-1]:0,larga=this.pat>.3&&ru*sg_>e.ralenti+1100;
    if(this.auto&&this.marcha>0&&this.tc<=0&&this.cd<=0&&this.hold<=0&&!lanza){if((ru>e.corte-450&&rr>e.corte-500||larga)&&this.marcha<this.topeM()){if(ru<=e.corte-450)this.nb=1.8;this.marcha++;this.pat=0;this.tc=.12+D.caja*.5;this.cd=.5}else if(this.marcha>1&&(this.nb<=0||c.freno>.2||ru<e.ralenti+700)){const m=Math.max(ru,rr*.8)*e.marchas[this.marcha-2]/e.marchas[this.marcha-1],lim=c.freno>.2?e.corte-900:c.gas>.7?e.corte-1750:e.corte-2750;if(m<lim){this.marcha--;this.tc=.1;this.cd=.3}}}
    let gas=this.tc>0?0:c.gas;gas*=1-this.corta;if(this.rpm>=e.corte)gas=0;const met=gas*clamp((this.rpm-1500)/2000,.05,1),antes=this.turbo;this.turbo+=(met-this.turbo)*dt*(met>this.turbo?3.4:5);if(c.gas<.15&&antes>.6&&this.descarga<=0)this.descarga=.45;this.descarga-=dt;
    let par0=par(e,this.rpm)*(D.muerto==='motor'||this.tos>0?0:gas)*(.5+.5*this.turbo*(1-.6*D.motor))*(1-.5*D.motor);let tm=par0*rel*.88*sg;const fm=suelto&&!lanza?0:(1-gas)*(18+.0095*this.rpm)*rel*.88;tm-=Math.sign(om)*Math.min(1,Math.abs(om)/3)*fm;if(c.mano>.3)tm=sg*par0*rel*.88*.45*(1-.9*rampa);
    // control de traccion del modo simulador: no manda a las ruedas mas fuerza que la que el piso aguanta, y menos si dobla o va de costado
    if(!vivo&&this.ayuda.trac>0&&tm*sg>0&&!(c.mano>.3)){let l=0,m=0;for(const r of R)if(r.toca&&(r.del?e.reparto>.02:e.reparto<.98)){l+=r.carga*(r.mu||.6)*r.rad;m++}if(m){const k=l*(.78+.30*(1-this.ayuda.trac))*(1-.30*Math.abs(c.dir))*(1-.55*clamp((Math.abs(b)-.12)*3,0,1))+60;if(Math.abs(tm)>k)tm=sg*k}}
    const quieto=c.gas<.03&&c.freno<.03&&c.mano<.1&&this.vel.lengthSq()<.5&&this.marcha>0;
    const dc=c.mano>.3?0:clamp(((R[0].om+R[1].om)-(R[2].om+R[3].om))*70*(e.centro??1),-900,900),dd=clamp((R[0].om-R[1].om)*110,-420,420),dt2=clamp((R[2].om-R[3].om)*160,-900,900),k0=quieto?0:1,rf=c.mano>.3?1:e.reparto;
    const td=[tm*rf/2-(dd+dc/2)*k0,tm*rf/2+(dd-dc/2)*k0,tm*(1-rf)/2-(dt2-dc/2)*k0,tm*(1-rf)/2+(dt2+dc/2)*k0],Im=suelto?0:.16*rel*rel/4;
    let hunde=0,cont=0,pat2=0,clava=0,past=0;const go=e.goma||UNO;
    for(let i=0;i<4;i++){const r=R[i],q=r.p;r.dir=(r.del?dir*(r.x*dir>0?1.04:.96):0)+r.tor;const rad=r.rad,resto=e.resto-.10*r.sus*(r.sus>.3?1:.4);if(r.perd)td[i]=0;const o=A[0].set(r.x,e.anclaY,r.z).applyQuaternion(this.q).add(this.pos);let gx=o.x,gz=o.z,L=0;const uy=Math.max(.35,up.y);
      for(let k=0;k<2;k++){pisa(gx,gz,q);L=(o.y-q.y)/uy;if(k<1){gx=o.x-up.x*L;gz=o.z-up.z*L}}
      const comp=resto+rad-L,ant=r.comp;r.toca=comp>-.01&&up.y>.42&&L>-.25;let fren=c.freno*e.freno*(r.del?e.sesgo:1-e.sesgo)/2+(r.del?0:c.mano*2600)+(quieto?800:0);fren*=r.freno;const Iw=1.15+Im;
      if(!r.toca){r.comp=Math.max(-.05,ant-dt*2.2);r.rate=0;r.carga=0;r.sr=0;r.desl=0;r.sa*=.98;r.om+=td[i]*dt/Iw;const k=fren*dt/Iw;r.om=Math.abs(r.om)<=k?0:r.om-Math.sign(r.om)*k;r.om=clamp(r.om,-260,260);r.c.copy(o).addScaledVector(up,-(resto-r.comp));if(comp>.3)hunde++;continue}
      cont++;r.comp=Math.min(comp,e.tope+.07);const vr=r.rate=clamp((r.comp-ant)/dt,-4.5,4.5),ej=r.del?0:1,ds=1-.4*r.sus,da=1-.82*r.sus;let N=e.k[ej]*Math.max(0,r.comp)*ds+vr*(vr>0?e.bache[ej]:e.rebote[ej])*da;if(r.comp>e.tope*.8)N+=(r.comp-e.tope*.8)*e.k[ej]*5;N+=e.barra[ej]*(r.comp-R[i^1].comp);N=clamp(N,0,26000);{const o_=this.velEn(r.c,this._v),n_=o_.x*q.nx+o_.y*q.ny+o_.z*q.nz,cu=up.x*q.nx+up.y*q.ny+up.z*q.nz;N*=clamp((2.1-n_)/1.3,0,1)*clamp(cu*1.8-.4,0,1);clava+=Math.max(0,-n_-1.6)*q.pasto;past+=q.pasto/4}r.carga=N;
      r.c.copy(o).addScaledVector(up,-(resto-r.comp));const n=A[1].set(q.nx,q.ny,q.nz),p=A[2].copy(o).addScaledVector(up,-L);this.suma(p,n,N);if(N<2){r.om+=td[i]*dt/Iw;continue}
      const cs=Math.cos(r.dir),sn=Math.sin(r.dir),f=A[3].copy(fw).multiplyScalar(cs).addScaledVector(rt,sn);f.addScaledVector(n,-f.dot(n)).normalize();const vc=this.velEn(p,this._v||(this._v=V())),lx=vc.dot(f),l=(this._l||(this._l=V())).crossVectors(f,n).normalize(),ly=vc.dot(l),av=Math.abs(lx);
      // neumatico: en grava suelta el pico llega con mas deriva, y al deslizar amontona piedras que frenan
      const su=q.suelta,pa=q.pasto,asf=q.asf||0,nie=(q.nie||0)*(TRA.nieve>1?.62:1),kp=mix(.1-.015*asf,.2,su)+.05*pa,ap=mix(.125-.018*asf,.215,su)+.05*pa,C=mix(1.42,1.2,Math.max(su,pa)),B=Math.tan(Math.PI/(2*C)),m0=(r.del?1.02:e.cola)*(this.agarre<1?1-(1-this.agarre)*(2-go[3]):1)*mix(mix(go[0],go[1],su),go[2],pa)*mix(mix(.86+.15*asf,.66,su),.54,pa)*(1-nie*(.56-.30*(go[4]||0)))*(1-1.6e-5*(N-3400))*(r.perd?.45:.68+.32*r.aire)*(1-.15*r.sus)*(vivo?1.20+.14*nie:1);
      const bo=(r.del?e.reparto>.95:e.reparto<.05)?1+(vivo?(r.del?.22:.34)*(1-this.der)*clamp(1.6-av/28,0,1):(r.del?.24:.46)*clamp(1.7-av/34,.5,1)):1;r.mu=m0*bo;const sr=(r.om*rad-lx)/Math.max(av,2.2),sa=Math.atan2(ly,Math.max(av,1));r.sa+=(sa-r.sa)*Math.min(1,(av+2)*dt/.32);r.sr=sr;
      const sx=sr/kp,sy=r.sa/ap,ro=Math.max(1e-4,Math.hypot(sx,sy)),t=Math.sin(C*Math.atan(B*ro));let fx=m0*N*t*sx/ro*(sx>0?bo:1),fy=-m0*N*t*sy/ro;
      const dx=r.om*rad-lx,vd=Math.hypot(dx,ly),am=(.17*su+.12*pa)*N*Math.min(1,vd/5);if(vd>.05){const bl=Math.min(1,av/4);fx+=am*dx/vd*.6;fy-=am*ly/vd*bl}
      let fr=-Math.sign(lx)*Math.min(1,av/.6)*(.017+.03*su+.075*pa+.055*(1-r.aire)+(r.perd?.32:0))*N;const vt=Math.hypot(lx,ly);if(vt<1.3){const k=vt/1.3;fy=fy*k-ly*N*.9*(1-k);if(quieto||c.gas<.03&&c.freno<.03){fx=fx*k-lx*N*.35*(1-k);r.om+=(lx/rad-r.om)*Math.min(1,dt*30)}}
      const alto=A[0].copy(p).addScaledVector(up,.13);this.suma(p,f,fx+fr);this.suma(alto,l,fy);r.desl=vd;
      if(this.ayuda.abs&&c.freno>.1&&av>4&&sr<-kp*1.5&&c.mano<.3)fren*=.35;
      const w0=r.om,wl=lx/rad;r.om+=(td[i]-fx*rad)*dt/Iw;if((w0-wl)*(r.om-wl)<0&&Math.abs(td[i])<150)r.om=wl;const k=fren*dt/Iw;r.om=Math.abs(r.om)<=k?0:r.om-Math.sign(r.om)*k;
      if(c.gas>.1&&sr>kp*1.6)pat2=Math.max(pat2,(sr-kp*1.6)*1.5)}
    const at=this.ayuda.trac;let cor=pat2*at*(vivo&&(e.reparto<.05||e.reparto>.95)?1.5:1);if(vivo)cor*=1-.8*this.der;else if(at>0&&v>8&&Math.abs(b)>.42)cor=Math.max(cor,(Math.abs(b)-.42)*1.6*at);this.corta+=(clamp(cor,0,.75)-this.corta)*Math.min(1,dt*16);
    // de costado con el freno de mano la goma junta tierra y arrastra: frena casi como el pedal
    if(c.mano>.3&&cont>1){const vx=this.vel.x,vz=this.vel.z,s=Math.hypot(vx,vz);if(s>.5){const q=e.masa*(vivo?1.7:2.7)*rampa*clamp((Math.abs(Math.sin(b))-.12)*2.6,0,1)*Math.min(1,s/4)/s;this.F.x-=vx*q;this.F.z-=vz*q}}
    if(vivo)this.maneja(dt,c,v,b,cont,up,fw,rt,e,past);else if(this.ayuda.estab>0&&cont>2&&v>2.5&&this.marcha>0){const wy=this.w.dot(up),bb=Math.atan2(vl,Math.max(2,Math.abs(v))),d=c.dir,wr=-Math.sign(d)*Math.min(v*Math.tan(Math.abs(d)*.42)/2.6,8.5/Math.max(v,5)),k=clamp((Math.max(Math.abs(bb)-.10,(Math.abs(wy-wr)-.35)*.5))*4,0,1)*this.ayuda.estab*(c.mano>.3?0:1);this.T.addScaledVector(up,clamp((wr-bb*3-wy)*5,-9,9)*e.inercia[1]*k);this.T.addScaledVector(up,-wy*Math.max(0,Math.abs(wy)-.9)*2300*this.ayuda.estab)}
    // fuera del camino la loma es tierra blanda: si se mete de punta se clava y pierde velocidad en vez de saltar
    if(clava>0){const k=Math.exp(-dt*Math.min(9,clava*.85));this.vel.multiplyScalar(k);this.w.multiplyScalar(k)}
    if(past>.2&&this.vel.y>2.6)this.vel.multiplyScalar(Math.exp(-dt*past*Math.min(6,(this.vel.y-2.6)*3)));
    this.volar=cont===0;if(cont===0)this.aire+=dt;else{if(this.aire>.22)this.caida=clamp(this.aire*.9+Math.abs(this.vel.y)*.05,0,1);this.aire=0}this.caida=Math.max(0,this.caida-dt*2.4);
    const v2=this.vel.lengthSq();if(v2>.2){const s=Math.sqrt(v2);F.addScaledVector(this.vel,-.6*e.cda*s);const bj=.6*e.cla*v2;this.suma(A[0].copy(this.pos).addScaledVector(fw,-.2),A[1].copy(up).negate(),bj)}
    // la carroceria contra el suelo
    this.panza=Math.max(0,this.panza-dt*5);this.golpe=Math.max(0,this.golpe-dt*3);for(let k=0;k<PUNTOS.length;k++){const P=PUNTOS[k],u=AFUERA[k],p=A[0].copy(P).addScaledVector(u,-this.cr[k]).applyQuaternion(this.q).add(this.pos),y=H(p.x,p.z),h=y-p.y;if(h<=0)continue;const o=this._o||(this._o={});pisa(p.x,p.z,o);const n=A[1].set(o.nx,o.ny,o.nz),vc=this.velEn(p,A[2]),vn=vc.dot(n);
      if(vn<-2.4&&this.ug<=0||vn<-this.uv*1.4){const v=-vn*.85,ln=n.clone().applyQuaternion(this.iq).negate(),d=Math.max(0,ln.dot(u)),a=this.cr[k],b=Math.min(TOPE_C[k],a+clamp((v-1.9)*.040,0,.20)*d);this.ug=.12;this.uv=v;this.cr[k]=b;this.registra(P.clone(),ln,v*(.55+.45*d),{r:1.15,ant:a,pen:b,c:P.clone().addScaledVector(u,1.15),n:u.clone(),suelo:1})}
      // choque sin rebote: el suelo saca la velocidad de entrada y empuja afuera despacio, nunca devuelve energia
      const hp=h*n.y,M=this.masaEn(p,n),sal=Math.min(.9,Math.max(0,hp-.015)*7),j=Math.max(0,sal-vn)*M*(vn<-.5?.8:.45);if(j<=0)continue;const f=A[3].copy(vc).addScaledVector(n,-vn),L=f.length();this.empuje(p,n,j);if(L>.05){f.divideScalar(-L);this.empuje(p,f,Math.min(j*(.36+.22*(o.i<0?1:o.pasto)*clamp((-vn-1)/3,0,1))*(this.rompe?1:.75),L*this.masaEn(p,f)*.5))}this.panza=Math.max(this.panza,clamp(j/dt/20000*Math.min(1,L/3),0,1))}if(this.ug<-.5)this.uv=99;
    // vuelcos: la chapa apoyada frena el giro y no convierte la velocidad en salto. Con solo la chapa, ademas, el auto tiende a caer parado
    const toco=this.panza>0;this.roce=toco?.25:Math.max(0,(this.roce||0)-dt);if(this.roce>0){if(this.vel.y>1.6)this.vel.y-=(this.vel.y-1.6)*Math.min(1,dt*26);const wy=this.w.dot(up),z=A[0].copy(up).multiplyScalar(wy),k=Math.exp(-dt*(this.rompe?1.1:2.6));this.w.sub(z).multiplyScalar(k).add(z)}
    {const lim=this.rompe?6.5:3.2,wy=this.w.dot(up),z=A[0].copy(up).multiplyScalar(wy);this.w.sub(z);const m=this.w.length();if(m>lim)this.w.multiplyScalar(lim/m);this.w.add(z)}
    {const o=this._o||(this._o={});pisa(this.pos.x,this.pos.z,o);const ny=Math.max(.8,o.ny),x=o.nx,z=o.nz,ca=up.x*x+up.y*ny+up.z*z,cerca=this.pos.y-o.y<2.2,u0=this.rompe?.05:.80;if(cerca&&ca<u0&&(this.rompe?this.vel.lengthSq()<9&&ca>-.9:1)){const e_=A[0].copy(up).cross(A[1].set(x,ny,z));let m=e_.length();if(m<.05)e_.copy(fw),m=1;const f=(this.rompe?0:e.masa*13)*Math.min(1,(u0-ca)*2.2);T.addScaledVector(e_,f/m)}}
    // integra
    const g=A[0].copy(F).divideScalar(e.masa);this.g.lerp(A[1].copy(g).applyQuaternion(this.iq),Math.min(1,dt*14));this.vel.addScaledVector(g,dt);const t=T.applyQuaternion(this.iq),w=A[1].copy(this.w).applyQuaternion(this.iq),I=e.inercia;w.set(w.x+(t.x-w.y*w.z*(I[2]-I[1]))/I[0]*dt,w.y+(t.y-w.z*w.x*(I[0]-I[2]))/I[1]*dt,w.z+(t.z-w.x*w.y*(I[1]-I[0]))/I[2]*dt).multiplyScalar(1-.08*dt);const wm=w.length();if(wm>16)w.multiplyScalar(16/wm);this.w.copy(w.applyQuaternion(this.q));
    if(quieto&&cont>2){this.vel.x=0;this.vel.z=0;this.w.multiplyScalar(.98)}
    if(this.rocas)this.choca(dt);
    this.pos.addScaledVector(this.vel,dt);const q=this.q,o=this.w,dq=this._q||(this._q=new Quaternion());dq.set(o.x*dt/2,o.y*dt/2,o.z*dt/2,0).multiply(q);q.set(q.x+dq.x,q.y+dq.y,q.z+dq.z,q.w+dq.w).normalize();for(const r of R)r.giro=(r.giro+r.om*dt)%6.2831853;
    this.volc=up.y<.35?this.volc+dt:0;const pi=R[0].p,pd=R[3].p;if(pi.i>=0&&pd.i>=0){this.s=(pi.s+pd.s)/2;this.lat=(pi.d+pd.d)/2;this.fuera=Math.abs(this.lat)>pi.w+2.5}else this.fuera=true;
    if(!isFinite(this.pos.x+this.vel.x+this.q.w+this.w.x)){this.ult?this.ponEn(...this.ult):this.pone(this.s||10)}}
  // manejo vivo: el volante pide un angulo de derrape y el auto lo busca y lo sostiene, sin trompos. Con el volante derecho se endereza solo
  maneja(dt,c,v,b,cont,up,fw,rt,e,past){const I=e.inercia,sp=Math.hypot(this.vel.x,this.vel.z),h=sp>2?Math.atan2(-this.vel.x,-this.vel.z):null;
    // cuanto gira la trayectoria: sirve para acompanar la curva mientras va de costado
    if(h!==null&&this.vh!=null){const d=Math.atan2(Math.sin(h-this.vh),Math.cos(h-this.vh))/dt;this.fv+=(clamp(d,-2.2,2.2)-this.fv)*Math.min(1,dt*14)}else this.fv*=.98;this.vh=h;
    if(cont<2){ // en el aire se acomoda para caer derecho
      if(cont===0&&up.y>.3){const k=e.masa*2.6*Math.min(1,this.aire*4);const ex=-up.z,ez=up.x,m=k*2.2;this.T.x+=ex*m;this.T.z+=ez*m;const wy=this.w.dot(up);this.T.x-=(this.w.x-up.x*wy)*e.masa*1.6;this.T.z-=(this.w.z-up.z*wy)*e.masa*1.6;this.T.addScaledVector(up,-wy*I[1]*1.5)}
      this.der=Math.max(0,this.der-dt*.6);return}
    if(up.y<.55||v<4){this.der=Math.max(0,this.der-dt*4);return}
    const p2=this.r[2].p,su=(p2.suelta||0)+(p2.pasto||0)+(p2.nie||0),d=c.dir,ad=Math.abs(d),ab=Math.abs(b);this.afo=ad>.85&&c.gas>.5&&v>9&&su>.25?(this.afo||0)+dt:0;const entra=this.afo>.38||c.mano>.3&&ad>.12&&v>6||ab>.27&&c.gas>.25&&ad>.2||c.freno>.45&&ad>.55&&v>12;
    if(entra)this.derT=.55;else this.derT-=dt*(ad<.15?2.2:c.gas>.2?.0:1);const q=this.derT>0&&(ab>.07||entra||ad>.35)?1:0;this.der+=(q-this.der)*Math.min(1,dt*(q?9:5));const k=this.der,wy=this.w.dot(up);
    // agarrado: giro que pide el volante, con el limite que da el piso
    const gi=Math.sign(d)*Math.min(Math.abs(v*Math.tan(ad*.42)/2.6),(13.5-4*past)/Math.max(v,6)*Math.min(1,ad*1.25)),bA=-Math.sign(d)*ad*ad*(c.freno>.2?.28:.18),wA=-gi*.62+this.fv*.38+(bA-b)*3.6;
    // mano amiga: si en un ratito se va del camino, lo arrima para adentro. Con el auto bien puesto no se siente
    let wh=0;const am=this.ayuda.guia||0;if(am>0&&!this.libre&&sp>8&&this.r[0].p.i>=0){const p0=pose(this.s),u=(this.vel.x*p0.tx+this.vel.z*p0.tz)/sp;if(Math.abs(u)>.5&&Math.abs(this.lat)<p0.w+2.2){const t=.8,p=pose(this.s+u*sp*t),o=(this.pos.x+this.vel.x*t-p.x)*-p.tz+(this.pos.z+this.vel.z*t-p.z)*p.tx,ex=Math.abs(o)-Math.max(.5,p.w-1.2);if(ex>0){const a=Math.min(7.5,ex*3.2)*am*(cont/4),q=-Math.sign(o),fx=-p.tz*q*a,fz=p.tx*q*a;this.F.x+=fx*e.masa;this.F.z+=fz*e.masa;wh=(fx*this.vel.z-fz*this.vel.x)/sp/sp*.62;if(am>.9&&ex>1.5){const g=Math.min(2.5,ex*.5)*e.masa/sp;this.F.x-=this.vel.x*g;this.F.z-=this.vel.z*g}}}}
    // de costado: angulo pedido por el volante
    const fr=c.mano>.3?1.12:1,bt=clamp(-Math.sign(d)*Math.pow(ad,.85)*(.80-.0042*Math.max(0,v-14))*fr,-.92,.92),wB=this.fv*.9+clamp((bt-b)*4.6,-2.7,2.7);
    const wt=(wA+wh)*(1-k)+wB*k,f=Math.min(1,sp/9);this.T.addScaledVector(up,clamp((wt-wy)*(5+8*k),-15,15)*I[1]*f);
    // de costado no se muere la velocidad, y la trayectoria acompana hacia donde dobla
    if(k>.05&&sp>3){const vx=this.vel.x/sp,vz=this.vel.z/sp,sb=Math.min(1,Math.abs(Math.sin(b))*1.25),F=this.F,m=e.masa;const em=c.gas*(1-clamp(((this.tmano||0)-.15)/.35,0,1))*sb*k*(sp<20?5.2+Math.max(0,13-sp)*.75:sp<30?3.6:1.8)*(1-(sp<13?.25:.55)*ad)*(1-.6*past);F.x+=vx*em*m;F.z+=vz*em*m;const la=d*k*Math.min(1,ab*3)*3.8;F.x+=-vz*la*m;F.z+=vx*la*m}
    if(k<.95&&sp>7){const vx=this.vel.x/sp,vz=this.vel.z/sp,la=d*ad*(1-k)*3.4*(1-.6*past)*e.masa;this.F.x-=vz*la;this.F.z+=vx*la}}
  // piedras, postes y troncos: la chapa cede y absorbe el golpe, por eso el auto queda abrazado a lo que choca
  choca(dt){const e=this.e,A=this.a,C=this.con;for(const[o,k]of C)if(++k.lib>90){this.cierra(k);C.delete(o)}
    for(const o of this.rocas(this.pos.x,this.pos.z)){if(o.roto||o.v?.on)continue;const dx=o.x-this.pos.x,dz=o.z-this.pos.z,al=o.r+2.3;if(dx*dx+dz*dz>al*al||(o.p||o.mu)&&Math.abs(o.y-this.pos.y)>(o.mu?Math.max(1.3,o.r*.9):1.9))continue;const l=A[0].set(dx,o.p||o.mu||o.du&&o.y+o.r>this.pos.y-.42&&o.y-this.pos.y<1?0:o.y-this.pos.y,dz).applyQuaternion(this.iq),c=A[1].set(clamp(l.x,-e.ancho,e.ancho),clamp(l.y,-.3,.45),clamp(l.z,e.largo[0],e.largo[1])),d=A[2].copy(c).sub(l),L=d.length();let k=C.get(o),pen,nl;if(L>=o.r)continue;
      if(L>.03){nl=d.divideScalar(L);pen=o.r-L}else if(k){nl=d.copy(k.nl);const S=Math.min(nl.x?e.ancho/Math.abs(nl.x):9,nl.z?Math.abs(nl.z>0?e.largo[0]:e.largo[1])/Math.abs(nl.z):9);pen=o.r+Math.max(0,S+l.dot(nl))}else{nl=d.set(-l.x,0,0).normalize();pen=o.r+e.ancho-Math.abs(l.x)}
      const n=this._n.copy(nl).applyQuaternion(this.q);if(n.y>.75||nl.y>.8)continue;const p=A[3].copy(l).addScaledVector(nl,o.r-Math.min(pen,.5)*.5).applyQuaternion(this.q).add(this.pos),vc=this.velEn(p,this._v),vn=vc.dot(n);
      // piedra que se puede mover: le pasa su parte del golpe segun el peso y sale volando
      if(o.du&&this.lanza&&vn<-(.8+o.r*5)){const M=this.masaEn(p,n),J=1.2*-vn*M*o.m/(M+o.m),w=J/o.m,g=Math.random()-.5;this.empuje(p,n,J);const gx=n.x,gz=n.z;this.lanza(o,-gx*w-gz*g*w*.35,.5+Math.min(3.2,w*.14)*(1.1-o.r),-gz*w+gx*g*w*.35,Math.min(16,2+w/o.r*.35));const f=-vn*(.15+.75*o.m/(o.m+260));if(f>1.2)this.registra(p.clone(),nl.clone().negate(),f,{piedra:1});C.delete(o);continue}
      if(!k){if(vn>-.05&&pen<.02)continue;C.set(o,k={hund:0,dib:0,v:0,lib:0,nl:nl.clone(),l:l.clone(),r:o.r,ta:0,fr:o.fr})}k.lib=0;k.nl.copy(nl);
      const M=this.masaEn(p,n),ab=Math.abs(nl.z)>.6?1:.62,tope=Math.abs(nl.z)>.6?.8:.42;let j=0;if(pen>k.hund){if(vn<0){k.v=Math.max(k.v,-vn);const x=pen/.5,F=(185e3+125e3*Math.min(1,o.r*1.6))*ab*(1+2.2*x*x)*(o.fr||1);j=Math.min(F*dt,-vn*M);if(pen>tope)j=-vn*M*1.02}k.hund=Math.min(pen,tope);k.l.copy(l)}else if(vn<0)j=-vn*M*1.05*clamp((pen-k.hund+.03)/.03,0,1);
      const so=pen-k.hund;if(so>0)this.pos.addScaledVector(n,so*.4);
      if(j>0){this.empuje(p,n,j);const f=this._l.copy(vc).addScaledVector(n,-vn),fl=f.length();if(fl>.1){f.divideScalar(-fl);this.empuje(p,f,Math.min(j*.42,fl*this.masaEn(p,f)*.5))}}
      if(o.fr&&k.hund>.10){o.roto=1;this.hunde(k,o);this.cierra(k);C.delete(o);this.golpes.push({poste:o,v:4,E:0,l:k.l.clone(),u:k.nl.clone()});continue}k.ta+=dt;if(k.hund-k.dib>.035||k.v>0&&vn>-.4&&k.hund-k.dib>.004)this.hunde(k,o);if(k.v>0&&vn>-.4)this.cierra(k)}}
  hunde(k,o){if(this.golpes.length<30)this.golpes.push({solo:1,poste2:!!o?.p,l:k.l.clone().addScaledVector(k.nl,k.r-k.hund),u:k.nl.clone().negate(),n:k.nl.clone().negate(),c:k.l.clone(),r:k.r,ant:k.dib,pen:k.hund,v:0,E:0});k.dib=k.hund}
  cierra(k){if(k.v>1.2){const p=k.l.clone().addScaledVector(k.nl,k.r-k.hund);this.registra(p,k.nl.clone().negate(),k.v*(k.fr?.5:1),{piedra:1})}k.v=0}
}
