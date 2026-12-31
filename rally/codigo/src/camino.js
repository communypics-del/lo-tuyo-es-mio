// El camino y el suelo: una sola funcion de altura H(x,z) que usan por igual el dibujo y la fisica.
import {U,relieve} from './plano.js';
const J=globalThis.__TR.J,I16=globalThis.__TR.I;export const T=globalThis.__TR.T;
const N=J.n,NL=J.nl;
export const DEM={n:N,paso:J.paso,x0:J.x0,z0:J.z0,nl:NL,pl:J.pl,xl:J.xl,zl:J.zl,base:J.base,lejos:(i,j)=>I16[N*N+j*NL+i]/10};
const clamp=(v,a,b)=>v<a?a:v>b?b:v,mix=(a,b,t)=>a+(b-a)*t;export const ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const h2=(x,y)=>{let n=Math.imul(x,374761393)+Math.imul(y,668265263)|0;n=Math.imul(n^n>>>13,1274126177);return((n^n>>>16)>>>0)/4294967296};
export const ruido=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);return mix(mix(h2(i,j),h2(i+1,j),f),mix(h2(i,j+1),h2(i+1,j+1),f),g)*2-1};
export const azar=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// alturas reales, suavizadas con una B-spline
const bs=t=>{const u=1-t;return[u*u*u/6,(3*t*t*t-6*t*t+4)/6,(-3*t*t*t+3*t*t+3*t+1)/6,t*t*t/6]};
export function dem(x,z){const u=clamp((x-J.x0)/J.paso,1,N-3.001),v=clamp((z-J.z0)/J.paso,1,N-3.001),i=u|0,j=v|0,a=bs(u-i),b=bs(v-j);let h=0;for(let q=0;q<4;q++){const o=(j+q-1)*N+i-1;h+=b[q]*(a[0]*I16[o]+a[1]*I16[o+1]+a[2]*I16[o+2]+a[3]*I16[o+3])}return h/10}
// vegetacion real del satelite: cuanto arbol, arbusto y piedra (0 a 1) hay en un punto. null si el tramo no la trae
const VG=globalThis.__TR.V,vg=[0,0,0];export const veg=VG?(x,z)=>{const u=clamp((x-J.x0)/J.paso,0,N-1.001),v=clamp((z-J.z0)/J.paso,0,N-1.001),i=u|0,j=v|0,f=u-i,g=v-j;for(let c=0;c<3;c++){const o=c*N*N+j*N+i;vg[c]=((VG[o]*(1-f)+VG[o+1]*f)*(1-g)+(VG[o+N]*(1-f)+VG[o+N+1]*f)*g)/255}return vg}:null;
// ---- eje del camino: puntos cada 2 m
export const PASO=2;let P=J.cam.map(p=>[...p]);
for(let k=0;k<2;k++){const q=[P[0]];for(let i=0;i<P.length-1;i++){const a=P[i],b=P[i+1];q.push(a.map((v,c)=>v*.75+b[c]*.25),a.map((v,c)=>v*.25+b[c]*.75))}q.push(P.at(-1));P=q}
const remuestrea=(P,paso)=>{const o=[P[0]];let r=paso;for(let i=1;i<P.length;i++){let a=P[i-1];const b=P[i];let L=Math.hypot(b[0]-a[0],b[1]-a[1]);while(L>=r){const t=r/L;a=a.map((v,c)=>v+(b[c]-v)*t);o.push(a);L-=r;r=paso}r-=L}return o};
P=remuestrea(P,PASO);if(U)for(const[t,x,z]of U.pt)if(t===3)P=P.map(p=>{const dx=p[0]-x,dz=p[1]-z,d=Math.hypot(dx,dz)||1;if(d>22)return p;const e=Math.max(d,9.5+d*.12*(d<16?1:0)),k=e/d;return[x+dx*k,z+dz*k,...p.slice(2)]});for(let k=0;k<(U?16:9);k++)P=P.map((p,i)=>i&&i<P.length-1?p.map((v,c)=>v*.5+(P[i-1][c]+P[i+1][c])*.25):p);P=remuestrea(P,PASO);
// puentes de verdad: el camino los cruza derecho
const PUJ=(J.pu||[]).map(([x0,z0,x1,z1,k])=>{const l0=Math.hypot(x1-x0,z1-z0),L=Math.max(l0,k?18:9);return{k,L,x:(x0+x1)/2,z:(z0+z1)/2,ux:(x1-x0)/l0,uz:(z1-z0)/l0}});
if(PUJ.length){const med=b=>{let m=1e9,q=0;P.forEach((p,i)=>{const d=(p[0]-b.x)**2+(p[1]-b.z)**2;if(d<m){m=d;q=i}});return m<400?q:-1};
  for(const b of PUJ){const c=med(b),r=Math.ceil((b.L/2+16)/PASO);if(c<0)continue;for(let i=Math.max(1,c-r);i<Math.min(P.length-1,c+r);i++){const p=P[i],dx=p[0]-b.x,dz=p[1]-b.z,a=Math.abs(dx*b.ux+dz*b.uz),l=-dx*b.uz+dz*b.ux,k=1-ss(b.L/2+1,b.L/2+(b.k?15:9),a);P[i]=[p[0]+b.uz*l*k,p[1]-b.ux*l*k,...p.slice(2)]}}
  P=remuestrea(P.map((p,i)=>i&&i<P.length-1?p.map((v,c)=>v*.5+(P[i-1][c]+P[i+1][c])*.25):p),PASO);for(const b of PUJ)b.i=med(b)}
export const n=P.length,rx=new Float32Array(n),rz=new Float32Array(n),ry=new Float32Array(n),tx=new Float32Array(n),tz=new Float32Array(n),rk=new Float32Array(n),rw=new Float32Array(n);
for(let i=0;i<n;i++){rx[i]=P[i][0];rz[i]=P[i][1]}
for(let i=0;i<n;i++){const a=Math.max(0,i-1),b=Math.min(n-1,i+1),L=Math.hypot(rx[b]-rx[a],rz[b]-rz[a]);tx[i]=(rx[b]-rx[a])/L;tz[i]=(rz[b]-rz[a])/L}
{const k=new Float32Array(n);for(let i=2;i<n-2;i++){const a=Math.atan2(tz[i-2],tx[i-2]);let d=Math.atan2(tz[i+2],tx[i+2])-a;d=Math.atan2(Math.sin(d),Math.cos(d));k[i]=d/(4*PASO)}for(let i=0;i<n;i++){let s=0,w=0;for(let q=-3;q<=3;q++)if(k[i+q]!==undefined){s+=k[i+q]*(4-Math.abs(q));w+=4-Math.abs(q)}rk[i]=s/w}}   // + = derecha
for(let i=0;i<n;i++){const s=i*PASO;let k=0;for(let q=-8;q<=8;q++)k=Math.max(k,Math.abs(rk[clamp(i+q,0,n-1)]));rw[i]=T.anc[0]+T.anc[1]*ruido(s/60,3)+Math.min(T.anc[2],k*22);
  ry[i]=P[i][2]+T.ond[0]*ruido(s/75,7)+T.ond[1]*ruido(s/27,8.5)}
export const LARGO=(n-1)*PASO;export const RASANTES=[];
export const PUENTES=PUJ.filter(b=>b.i>20&&b.i<n-20);for(const b of PUENTES){b.s=b.i*PASO;b.a=b.s-b.L/2;b.b=b.s+b.L/2}
export const enPuente=(s,m=0)=>{for(const b of PUENTES)if(s>b.a-m&&s<b.b+m)return b;return null};
for(let i=60,u=-400;i<n-60;i++){let r=1;for(let q=-14;q<=22;q++)if(Math.abs(rk[i+q])>.011)r=0;if(r&&i*PASO-u>T.ras[0]&&!enPuente(i*PASO,55)){u=i*PASO;RASANTES.push(u);for(let q=-22;q<=22;q++){const d=q*PASO;ry[i+q]+=T.ras[1]*Math.exp(-(d<0?d*d/210:d*d/95))}}}
// saltos de verdad: rampa larga y caida corta
for(const[s,a]of T.saltos||[]){const i=Math.round(s/PASO);RASANTES.push(s);for(let q=-26;q<=26;q++){const d=q*PASO;if(ry[i+q]!==undefined)ry[i+q]+=a*Math.exp(-(d<0?d*d/260:d*d/130))}}RASANTES.sort((a,b)=>a-b);
if(U){for(let i=0;i<n-1;i++)U.marca(rx[i],rz[i],rx[i+1],rz[i+1],rw[i],-1);U.cierra();for(let i=0;i<n;i++)ry[i]=dem(rx[i],rz[i])+relieve(rx[i],rz[i])}
for(const b of PUENTES){const y=s=>{const u=s/PASO,k=u|0;return mix(ry[k],ry[k+1],u-k)},h=b.L/2,y0=y(b.a-3),y1=y(b.b+3);b.y=(y0+y1)/2;b.p=(y1-y0)/(b.L+6);b.D=b.k?clamp(b.L*.30,5.5,13.5):3.2;b.w=b.k?2.5:2.8;for(let i=Math.max(0,b.i-30);i<Math.min(n,b.i+31);i++){const d=i*PASO-b.s,k=1-ss(h+3,h+14,Math.abs(d));ry[i]=mix(ry[i],b.y+b.p*d+(b.k?.35:.08)*Math.max(0,1-(d/h)**2),k);rw[i]=mix(rw[i],b.w,1-ss(h+1,h+10,Math.abs(d)))}}
// la quebrada: desde cada puente el agua baja por lo mas hondo del terreno, y para el otro lado sube
for(const b of PUENTES){const C=b.cau=[],D=b.D,y0=b.y-D,l=[1,-1].map(e=>dem(b.x-b.uz*e*34,b.z+b.ux*e*34)),ab=l[0]<l[1]?1:-1;b.bw=b.k?Math.min(3.4,b.L*.09+.6):1;const NP=b.k?30:16;for(const e of[ab,-ab]){let x=b.x,z=b.z,g=Math.atan2(b.ux*e,-b.uz*e),bed=y0;const Q=[];for(let k=0;k<NP;k++){let me=1e9,mg=g;if(k>2)for(let a=-3;a<=3;a++){const q=g+a*.13,h=dem(x+Math.cos(q)*15,z+Math.sin(q)*15)+a*a*.12;if(h<me){me=h;mg=q}}g=mg;x+=Math.cos(g)*4;z+=Math.sin(g)*4;const t=(k+1)/NP,ob=dem(x,z)-D*(1-t*t*.85);bed+=e===ab?clamp(ob-bed,-1.5,-.08):clamp(ob-bed,.08,1.5);Q.push([x,z,bed,t])}if(e===ab)C.push(...Q.reverse(),[b.x,b.z,y0,0]);else C.push(...Q)}b.R=Math.max(...C.map(c=>Math.hypot(c[0]-b.x,c[1]-b.z)))+30;b.m=D/Math.max(1.5,b.L/2-b.bw-.4)}
// que tan lejos esta el cauce y a que alto corre
export const cau={q:99,y:0,t:0};export function cauce(b,x,z){const C=b.cau;let m=1e9,k=0;for(let i=0;i<C.length;i++){const d=(C[i][0]-x)**2+(C[i][1]-z)**2;if(d<m){m=d;k=i}}cau.q=Math.sqrt(m);for(const j of[k-1,k]){const p=C[j],q=C[j+1];if(!p||!q)continue;const dx=q[0]-p[0],dz=q[1]-p[1],f=clamp(((x-p[0])*dx+(z-p[1])*dz)/(dx*dx+dz*dz),0,1),d=Math.hypot(p[0]+dx*f-x,p[1]+dz*f-z);if(d<=cau.q){cau.q=d;cau.y=mix(p[2],q[2],f);cau.t=mix(p[3],q[3],f)}}return cau}
export const cercaCauce=(x,z,m)=>{for(const b of PUENTES){if(Math.abs(x-b.x)>b.R||Math.abs(z-b.z)>b.R)continue;if(cauce(b,x,z).q<b.bw+m)return b}return null};
const talla=(x,z,y,i,s,d,w)=>{for(const b of PUENTES){if(Math.abs(x-b.x)>b.R||Math.abs(z-b.z)>b.R)continue;const c=cauce(b,x,z);if(c.q>30)continue;const v=c.y+Math.max(0,c.q-b.bw)*mix(b.m,.95,ss(.05,.3,c.t))*(1+.22*ruido(x/6,z/6)*ss(b.bw,b.bw+3,c.q))+.22*ruido(x/1.9,z/1.9);if(v>=y)continue;const v2=Math.max(v,y-b.D*1.12*(1-ss(.55,1,c.t)));const pr=i<0||s>b.a-.2&&s<b.b+.2?0:1-ss(w+.7,w+6,Math.abs(d));y=mix(v2,y,pr)}return y};
// ---- indice rapido: que parte del camino hay cerca de cada punto
const C=4,RAD=26,gx0=Math.min(...rx)-40,gz0=Math.min(...rz)-40,GW=Math.ceil((Math.max(...rx)+40-gx0)/C),GH=Math.ceil((Math.max(...rz)+40-gz0)/C),gi=new Int16Array(GW*GH).fill(-1),gd=new Float32Array(GW*GH).fill(1e9),gy=new Float32Array(GW*GH),gwt=new Float32Array(GW*GH);
for(let i=0;i<n;i++){const a=(rx[i]-gx0)/C|0,b=(rz[i]-gz0)/C|0,r=Math.ceil(RAD/C);for(let v=-r;v<=r;v++)for(let u=-r;u<=r;u++){const X=a+u,Y=b+v;if(X<0||Y<0||X>=GW||Y>=GH)continue;const c=Y*GW+X,dx=gx0+X*C-rx[i],dz=gz0+Y*C-rz[i],d=dx*dx+dz*dz;if(d>RAD*RAD)continue;const w=1/((d+4)*(d+4));gy[c]+=w*ry[i];gwt[c]+=w;if(d<gd[c]){gd[c]=d;gi[c]=i}}}
for(let c=0;c<gy.length;c++)if(gwt[c])gy[c]/=gwt[c];
export const cerca={i:-1,s:0,d:0,y:0,w:3,gy:0};     // resultado de busca(): indice, avance, corrimiento lateral (+ derecha), alto, medio ancho
export function busca(x,z){const u=(x-gx0)/C,v=(z-gz0)/C,a=Math.round(u),b=Math.round(v);cerca.i=-1;if(a<1||b<1||a>=GW-1||b>=GH-1)return cerca;let i=gi[b*GW+a];if(i<0)return cerca;
  let m=1e9;for(let q=Math.max(0,i-4),e=Math.min(n-1,i+4);q<=e;q++){const dx=x-rx[q],dz=z-rz[q],d=dx*dx+dz*dz;if(d<m){m=d;i=q}}
  let t=(x-rx[i])*tx[i]+(z-rz[i])*tz[i],k=i,f=t/PASO;if(f<0&&i){k=i-1;f+=1}if(k>n-2){k=n-2;f=1}f=clamp(f,0,1);const g=f*f,cx=mix(rx[k],rx[k+1],f),cz=mix(rz[k],rz[k+1],f),ax=mix(tx[k],tx[k+1],f),az=mix(tz[k],tz[k+1],f);
  cerca.i=i;cerca.s=(k+f)*PASO;cerca.d=-(x-cx)*az+(z-cz)*ax;const L=Math.hypot(x-cx,z-cz);if(L>Math.abs(cerca.d)+.3)cerca.d=cerca.d<0?-L:L;
  const y0=ry[k-1]??ry[k],y1=ry[k],y2=ry[k+1],y3=ry[k+2]??y2;cerca.y=y1+.5*f*(y2-y0+f*(2*y0-5*y1+4*y2-y3+f*(3*(y1-y2)+y3-y0)));cerca.w=mix(rw[k],rw[k+1],f);cerca.k=mix(rk[k],rk[k+1],f);
  const i0=u|0,j0=v|0,fu=u-i0,fv=v-j0,o=j0*GW+i0;let s=0,w=0;for(const[c,q]of[[o,(1-fu)*(1-fv)],[o+1,fu*(1-fv)],[o+GW,(1-fu)*fv],[o+GW+1,fu*fv]])if(gwt[c]){s+=gy[c]*q;w+=q}cerca.gy=w>.01?s/w:cerca.y;return cerca}
const lomas=(x,z)=>1.5*ruido(x/31,z/31)+.55*ruido(x/11+9,z/11)+.16*ruido(x/3.7,z/3.7+5);
const perfil=(d,s,k)=>{const p=clamp(k*2.2,-.055,.055),h=Math.abs(d);return -d*-p*-1-.012*h*h*.35-(.045*(Math.exp(-((h-.78)**2)/.05))-.03*Math.exp(-d*d/.12))*T.huella};
// banco de pruebas: piso plano sin fin para medir autos (solo lo usan las pruebas)
export const PRU={p:''};
// el suelo, con las quebradas; y arriba, lo que se pisa: el piso del puente donde hay puente
export const sobre=(i,s,d,w)=>i>=0&&Math.abs(d)<w+.4?enPuente(s):null;
export function Hs(x,z){const y=H0(x,z);if(!PUENTES.length)return y;const i=cerca.i,s=cerca.s,d=cerca.d,w=cerca.w;return talla(x,z,y,i,s,d,w)}
export function H(x,z){const y=H0(x,z);if(!PUENTES.length||PRU.p)return y;const i=cerca.i,s=cerca.s,d=cerca.d,w=cerca.w;if(sobre(i,s,d,w))return cerca.y+.006*Math.sin(s*22);return talla(x,z,y,i,s,d,w)}
function H0(x,z){if(PRU.p)return -z*(PRU.k||0);const c=busca(x,z);if(U)return dem(x,z)+relieve(x,z)+.012*ruido(x/1.7,z/1.7);if(c.i<0)return dem(x,z)+lomas(x,z);const h=Math.abs(c.d),e=c.w;
  let y=c.y+perfil(clamp(c.d,-e,e),c.s,c.k)+(.016*ruido(x/.9,z/.9)+.022*ruido(x/2.6,z/2.6+3))*T.rug;if(h<=e)return y;
  y=mix(y,c.gy,ss(e+1,e+6,h));const base=dem(x,z)+lomas(x,z)*ss(e,e+9,h),sube=base-y,t=ss(e+.9,e+(sube>0?7.5:12),h);
  const q=(h-e)/1.1,cuneta=q<2?Math.sin(Math.min(1,q/2)*Math.PI)*(sube>0?-.24:.16):0;return mix(y,base,t)+cuneta+(T.banco?T.banco*Math.exp(-(((h-e-1.15)/.62)**2))*(.6+.5*ruido(x/5,z/5)):0)+.05*ruido(x/1.3,z/1.3)*ss(e,e+1,h)}
// lagos: se llena de agua la hondonada que ya tiene el terreno, desde un punto y hasta un nivel
export const CL=5,lagos=(T.lagos||[]).map(([x,z,y])=>{const v=new Map(),q=[[Math.round(x/CL),Math.round(z/CL)]],k=(i,j)=>i*20011+j;let mal=0;v.set(k(...q[0]),q[0]);while(q.length){const[i,j]=q.pop();for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){const e=k(a,b);if(v.has(e))continue;const h=H(a*CL,b*CL);if(h>=y)continue;if(v.size>9000||cerca.i>=0&&Math.abs(cerca.d)<cerca.w+3){mal=1;continue}v.set(e,[a,b]);q.push([a,b])}}return{y,v,k,mal}}).filter(l=>l.v.size>30&&!l.mal);
export const enAgua=(x,z)=>{for(const l of lagos)if(l.v.has(l.k(Math.round(x/CL),Math.round(z/CL))))return l;return null};
// cuanta nieve hay en un punto: mucha afuera, manchones sobre el asfalto (mas en lo alto y en la sombra)
export const nieveEn=(x,z,i,d,w,s)=>{if(!T.nieve)return 0;const h=i<0?99:Math.abs(d);if(T.nieve>1)return h<=w?.80+.15*ss(-.3,.3,ruido(x/7,z/7))-(T.pisada||0)*Math.exp(-((h-.85)**2)/.30)*(.8+.3*ruido(s/23,4)):1;const a=ruido(x/19,z/19)*.6+ruido(x/6.5,z/6.5+4)*.4,f=i<0?.5:.5+.5*ruido(s/170,2.2),pi=ss(.30,.52,a+f*.62-.32+.22*ss(w-1.5,w,h)),fu=.72+.28*ss(-.35,.1,a);return h<=w?pi*.95:mix(pi,fu,ss(w,w+.5,h))};
const uq={};const ASF=T.piso==='asfalto';
// lo que pisa una rueda: alto, normal, cuanta grava suelta hay y si es pasto
export function pisa(x,z,o){if(PRU.p){const a=PRU.p==='asfalto';return Object.assign(o,{y:-z*(PRU.k||0),nx:0,ny:1/Math.hypot(1,PRU.k||0),nz:(PRU.k||0)/Math.hypot(1,PRU.k||0),i:-1,d:0,s:0,w:4,pasto:PRU.p==='pasto'?1:0,suelta:a?.08:.35,asf:a?1:0,nie:PRU.p==='nieve'?.85:0})}const y=H(x,z),e=.22;const i=cerca.i,d=cerca.d,w=cerca.w,s=cerca.s;const a=H(x+e,z),b=H(x,z+e),nx=(y-a)/e,nz=(y-b)/e,L=1/Math.hypot(nx,1,nz);o.y=y;o.nx=nx*L;o.ny=L;o.nz=nz*L;o.i=i;o.d=d;o.s=s;o.w=w;const h=Math.abs(d);
  o.pasto=i<0?1:ss(w-.1,w+.7,h);o.suelta=clamp(.42-.42*Math.exp(-((h-.78)**2)/.16)+.55*ss(w-1.3,w,h)+.22*ruido(x/4,z/4),0,1);o.asf=0;o.nie=0;o.mad=0;if(PUENTES.length&&sobre(i,s,d,w)){o.pasto=0;o.suelta=.06;o.asf=.55;o.mad=1;o.nie=T.nieve?.4:0;return o}if(U){const q=U.en(x,z,uq),du=q.e<2.5?1:0;if(q.e<0&&!q.ti){o.asf=1;o.pasto=0;o.suelta=.10}else if(q.ti&&q.e<.3){o.pasto=0}else{o.asf=du*.85;o.pasto=du?0:q.t===1||q.t===2?.9:.45;o.suelta=du?.14:.4;if(q.r>.4)o.suelta=.7}return o}if(ASF){o.asf=1-ss(w-.05,w+.25,h);if(i<0)o.asf=0;o.suelta=o.suelta*(1-o.asf)+.12*ss(w-.7,w,h)*o.asf;o.nie=nieveEn(x,z,i,d,w,s);if(o.nie>0){o.suelta=mix(o.suelta,.75,o.nie*(1-o.asf*.5));o.pasto*=1-.45*o.nie}}return o}
export const pose=s=>{const u=clamp(s/PASO,0,n-1.001),k=u|0,f=u-k;return{x:mix(rx[k],rx[k+1],f),z:mix(rz[k],rz[k+1],f),y:mix(ry[k],ry[k+1],f),tx:mix(tx[k],tx[k+1],f),tz:mix(tz[k],tz[k+1],f),k:mix(rk[k],rk[k+1],f),w:mix(rw[k],rw[k+1],f)}};
