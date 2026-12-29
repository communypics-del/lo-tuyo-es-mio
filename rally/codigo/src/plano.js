// Una ciudad de verdad: calles, edificios, plazas y rio vienen en el archivo del tramo (Overture / OpenStreetMap).
// Aca se arma el plano del suelo: que hay en cada punto (calle, vereda, pasto, rio, edificio).
const TR=globalThis.__TR,J=TR.J,CI=J.ciudad;
const cl=(v,a,b)=>v<a?a:v>b?b:v,ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
export const U=CI?(()=>{const I=TR.I,M=CI.m;let o=J.n*J.n+J.nl*J.nl;const pts=k=>{const p=new Float32Array(k*2);for(let i=0;i<k*2;i++)p[i]=I[o++]/10;return p};
  const calles=[],edif=[],pol=[],vias=[];for(let i=0;i<CI.nc;i++){const k=I[o++],hw=I[o++]/10,t=I[o++],n=I[o++];calles.push({hw,t:t&3,cl:t>>2,n:n?CI.nom[n-1]:'',p:pts(k)})}
  for(let i=0;i<CI.ne;i++)edif.push(pts(I[o++]));for(let i=0;i<CI.np;i++){const k=I[o++],t=I[o++],n=I[o++];pol.push({t,n:n?CI.nom[n-1]:'',p:pts(k)})}for(let i=0;i<CI.nv;i++)vias.push(pts(I[o++]));
  const S=M+1,N=S*S,SD=new Float32Array(N).fill(16),SI=new Uint16Array(N).fill(65535),G=new Uint8Array(N),RI=new Float32Array(N),TI=new Uint8Array(N),S1=2*M+1,BM=new Uint8Array(S1*S1);
  // distancia al borde de la calle mas cercana (negativa adentro)
  const marca=(x0,z0,x1,z1,hw,id)=>{const R=hw+14,a=Math.max(0,Math.floor((Math.min(x0,x1)-R+M)/2)),b=Math.min(S-1,Math.ceil((Math.max(x0,x1)+R+M)/2)),c=Math.max(0,Math.floor((Math.min(z0,z1)-R+M)/2)),d=Math.min(S-1,Math.ceil((Math.max(z0,z1)+R+M)/2)),dx=x1-x0,dz=z1-z0,L=dx*dx+dz*dz||1;for(let j=c;j<=d;j++){const z=j*2-M;for(let i=a;i<=b;i++){const x=i*2-M,t=cl(((x-x0)*dx+(z-z0)*dz)/L,0,1),e=Math.hypot(x-x0-dx*t,z-z0-dz*t)-hw,k=j*S+i;if(e<SD[k]){SD[k]=e;if(id>=0)SI[k]=id}}}};
  calles.forEach((c,i)=>{if(c.t===2)return;const p=c.p;for(let q=0;q<p.length-2;q+=2)marca(p[q],p[q+1],p[q+2],p[q+3],c.hw,i)});
  const rellena=(p,paso,S,f)=>{let a=1e9,b=-1e9;for(let i=1;i<p.length;i+=2){a=Math.min(a,p[i]);b=Math.max(b,p[i])}const X=[];for(let j=Math.max(0,Math.ceil((a+M)/paso)),e=Math.min(S-1,Math.floor((b+M)/paso));j<=e;j++){const z=j*paso-M+1e-4;X.length=0;for(let i=0,k=p.length-2;i<p.length;k=i,i+=2){const z0=p[k+1],z1=p[i+1];if(z0>z!==z1>z)X.push(p[k]+(z-z0)/(z1-z0)*(p[i]-p[k]))}X.sort((u,v)=>u-v);for(let q=0;q+1<X.length;q+=2)for(let i=Math.max(0,Math.ceil((X[q]+M)/paso)),h=Math.min(S-1,Math.floor((X[q+1]+M)/paso));i<=h;i++)f(j*S+i)}};
  for(const o of pol)rellena(o.p,2,S,k=>{if(o.t>=8)RI[k]=1;else if(!(o.t===3&&TI[k]))TI[k]=o.t});const edif_=[],TA=new Uint8Array(N);edif.forEach((p,i)=>{if(CI.esp.some(e=>e.i===i&&e.c==='stadium')){rellena(p,2,S,k=>{TA[k]=1;TI[k]=0});return}edif_.push([p,i])});for(const[p]of edif_){let x=0,z=0;for(let i=0;i<p.length;i+=2){x+=p[i];z+=p[i+1]}const i=Math.round((x*2/p.length+M)/2),j=Math.round((z*2/p.length+M)/2);if(TA[j*S+i])p.dentro=1;else rellena(p,1,S1,k=>{BM[k]=1})}
  // el rio baja de a poco desde la orilla
  for(let v=0;v<3;v++)for(const st of[1,S]){const r=3,b=new Float32Array(S);for(let l=0;l<S;l++){const o=st===1?l*S:l;let s=0;for(let i=0;i<S;i++)b[i]=RI[o+i*st];for(let i=-r;i<=r;i++)s+=b[cl(i,0,S-1)];for(let i=0;i<S;i++){RI[o+i*st]=s/(2*r+1);s+=b[cl(i+r+1,0,S-1)]-b[cl(i-r,0,S-1)]}}}
  const API={arena(x,z){const i=Math.round((x+M)/2),j=Math.round((z+M)/2);return i>=0&&j>=0&&i<S&&j<S&&TA[j*S+i]===1},M,S,calles,edif,pol,vias,nom:CI.nom,esp:CI.esp,pt:CI.pt,pu:CI.pu,lug:CI.lug,SD,SI,TI,RI,BM,marca,
    cierra(){for(let k=0;k<N;k++)RI[k]=ss(.38,.92,RI[k])*(SD[k]<1.0?0:1);const D=new Uint8Array(N*4);for(let k=0;k<N;k++){D[k*4]=cl(Math.round((SD[k]+8)*16),0,255);D[k*4+1]=TI[k]===1||TI[k]===2?255:0;D[k*4+2]=RI[k]*255;D[k*4+3]=SI[k]!==65535&&calles[SI[k]].t===1||TA[k]?255:0}API.D=D},
    // lee el plano en un punto
    en(x,z,o){const u=(x+M)/2,v=(z+M)/2;if(!(u>0&&v>0&&u<S-1.001&&v<S-1.001)){o.e=16;o.r=0;o.t=2;o.c=65535;o.ti=0;return o}const i=u|0,j=v|0,f=u-i,g=v-j,k=j*S+i,a=(1-f)*(1-g),b=f*(1-g),c=(1-f)*g,d=f*g;o.e=SD[k]*a+SD[k+1]*b+SD[k+S]*c+SD[k+S+1]*d;o.r=RI[k]*a+RI[k+1]*b+RI[k+S]*c+RI[k+S+1]*d;const q=(g>.5?j+1:j)*S+(f>.5?i+1:i);o.t=TI[q];o.c=SI[q];o.ti=o.c!==65535&&calles[o.c].t===1?1:0;return o},
    casa(x,z,r=0){for(const[a,b]of r?[[0,0],[r,0],[-r,0],[0,r],[0,-r]]:[[0,0]]){const i=Math.round(x+a+M),j=Math.round(z+b+M);if(i>=0&&j>=0&&i<S1&&j<S1&&BM[j*S1+i])return true}return false},
    // calle mas cercana: punto, direccion y nombre
    calle(x,z,R=400){let best=null,m=R;for(const c of calles){if(c.t===2)continue;const p=c.p;for(let q=0;q<p.length-2;q+=2){const dx=p[q+2]-p[q],dz=p[q+3]-p[q+1],L=dx*dx+dz*dz;if(L<1)continue;const t=cl(((x-p[q])*dx+(z-p[q+1])*dz)/L,.02,.98),X=p[q]+dx*t,Z=p[q+1]+dz*t,d=Math.hypot(x-X,z-Z);if(d<m){m=d;const l=Math.sqrt(L);best={x:X,z:Z,tx:dx/l,tz:dz/l,c,d}}}}return best}};return API})():null;
const o_={};
// alto del suelo de la ciudad sobre la base: calzada hundida, cordon, vereda y rio
export const relieve=(x,z)=>{const o=U.en(x,z,o_);return(o.ti?-.05*ss(.5,-.5,o.e):-.14*ss(.5,-.38,o.e)+(o.e<0?.045*ss(0,-4,o.e):0))-3.3*o.r};
