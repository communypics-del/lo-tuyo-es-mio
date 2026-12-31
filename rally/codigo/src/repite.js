// Mejores momentos: guarda siempre los ultimos segundos y, cuando pasa algo lindo, se queda con ese pedazo. Al llegar los muestra con camaras de television.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),cl=(v,a,b)=>v<a?a:v>b?b:v,su=t=>{t=cl(t,0,1);return t*t*(3-2*t)},HZ=30,LAR=HZ*13;
const coma=(x,n=1)=>x.toFixed(n).replace('.',',');
export const NOM={vuelco:'¡Patas para arriba!',salto:'El salto',derrape:'El derrape más largo',choque:'La piña',fino:'Por un pelito',punta:'A fondo'},
  PESO={vuelco:9,salto:6,derrape:7,choque:8,fino:3,punta:1};
// o: c, M, A, H, F, cam, son; muestra(clip|null, n, de), listo()
export function creaRepite(o){let K=null,B=null,BT=null,n=0,T=0,ac=0,corte=0,pen=[],mej={},gol=[],pie=[],td=0,ti=0,ai=0,pv=0,uf=0,vol=0,ult=null;
  let on=0,L=[],ci=-1,u=0,k=1,cm=null,ig=0,ip=0,tr=0,sigue=0,fin=null,real=0;const mi=V(),p=V(),q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),P={};
  // ---- grabar
  const claves=c=>{const f=(x,no=[])=>Object.keys(x).filter(k=>k[0]!=='_'&&!no.includes(k)&&/number|boolean/.test(typeof x[k])),v=x=>Object.keys(x).filter(k=>k[0]!=='_'&&x[k]?.isVector3);K={c:f(c,['vivo','rompe','libre','agarre','auto']),b:{},v:v(c),r:f(c.r[0],['i','x','z','del']),p:f(c.r[0].p),t:f(c.ctl)};for(const k of K.c)K.b[k]=typeof c[k]==='boolean';K.rb=K.r.map(k=>typeof c.r[0][k]==='boolean');K.n=4+K.c.length+K.v.length*3+K.t.length+1+4*(K.r.length+3+K.p.length)};
  const saca=(c,a)=>{let i=0;a[i++]=c.q.x;a[i++]=c.q.y;a[i++]=c.q.z;a[i++]=c.q.w;for(const k of K.v){a[i++]=c[k].x;a[i++]=c[k].y;a[i++]=c[k].z}for(const k of K.c)a[i++]=+c[k];for(const k of K.t)a[i++]=c.ctl[k];a[i++]=o.A.barro.value;for(const r of c.r){a[i++]=r.c.x;a[i++]=r.c.y;a[i++]=r.c.z;for(const k of K.r)a[i++]=+r[k];for(const k of K.p)a[i++]=r.p[k]};return a};
  // f entre dos cuadros: lo que se mueve va suave, lo demas salta
  const SUA=new Set(['rpm','v','volv','beta','der','turbo','om','dir','comp','sus','desl','y']);
  const mete=(c,a,b,f)=>{let i=0;q1.set(a[0],a[1],a[2],a[3]);q2.set(b[0],b[1],b[2],b[3]);c.q.copy(q1).slerp(q2,f);i=4;const m=()=>{const v=a[i]+(b[i]-a[i])*f;i++;return v};for(const k of K.v){const x=m(),y=m(),z=m();c[k].set(x,y,z)}for(const k of K.c){if(SUA.has(k))c[k]=m();else{c[k]=K.b[k]?!!a[i]:a[i];i++}}for(const k of K.t)c.ctl[k]=m();o.A.barro.value=m();
    for(const r of c.r){const x=m(),y=m(),z=m();r.c.set(x,y,z);K.r.forEach((k,j)=>{if(k==='giro'){r[k]=Math.abs(b[i]-a[i])>3?a[i++]:m()}else if(SUA.has(k))r[k]=m();else{r[k]=K.rb[j]?!!a[i]:a[i];i++}});for(const k of K.p){r.p[k]=SUA.has(k)?m():a[i++]}}};
  const guarda=(ti,pts,t0,t1,tm,dat)=>{const w=mej[ti];if(w&&w.pts>=pts)return;t0=Math.max(t0,corte,T-LAR/HZ+.2);const e=pen.find(x=>x.ti===ti);if(e){if(e.pts>=pts)return;pen.splice(pen.indexOf(e),1)}pen.push({ti,pts,t0,t1,tm,dat})};
  const cierra=e=>{const i0=Math.max(0,n-LAR),A=[],TT=[];for(let i=i0;i<n;i++){const t=BT[i%LAR];if(t>=e.t0-.001&&t<=e.t1+.001){A.push(B[i%LAR]);TT.push(t)}}if(A.length<HZ*1.2)return;const w=mej[e.ti];if(w&&w.pts>=e.pts)return;const d=new Float32Array(A.length*K.n);A.forEach((a,i)=>d.set(a,i*K.n));mej[e.ti]={...e,d,TT,n:A.length,t0:TT[0],t1:TT[TT.length-1]}};
  const corta=()=>{for(const e of pen)cierra(e);pen=[];corte=T+.05;td=0;ai=0;vol=0;pv=0};
  const G={get on(){return on},get k(){return k},get clips(){return L},get clip(){return L[ci]},get mej(){return mej},get u(){return u},get tiempo(){return T},corta,
    empieza(){G.fuera(true);n=T=ac=corte=td=ti=ai=uf=vol=pv=0;pen=[];mej={};gol=[];pie=[];ult=null},
    golpe(g,d){if(on)return;if(gol.length<700||!g.solo)gol.push([T,g]);if(!g.solo&&!g.poste&&g.perd===undefined&&!g.suelo&&g.v>4.2)guarda('choque',g.v,T-1.9,T+2.1,T,coma(d*3.6,0)+' km/h')},
    piedra(...a){if(!on&&pie.length<300)pie.push([T,a])},rueda(i){gol.push([T,{arregla:i}])},
    graba(dt,fi){const c=o.c;if(!K||K.de!==c){claves(c);K.de=c;B=Array.from({length:LAR},()=>new Float32Array(K.n));BT=new Float64Array(LAR);n=0}T+=dt;ac+=dt;if(ac>=1/HZ){ac=Math.min(ac-1/HZ,1/HZ);BT[n%LAR]=T;saca(c,B[n%LAR]);n++}
      const v=Math.abs(c.v),b=Math.abs(c.beta||0);
      if(!c.volar&&b>.17&&v>6.5&&!c.fuera&&c.up.y>.7){if(!td)ti=T;td=T}else if(td&&(b<.10||T-td>.5||c.fuera)){const l=td-ti;if(l>1)guarda('derrape',l,Math.max(ti-.9,td-6.2),td+.9,(ti+td)/2,coma(l)+' s de costado');td=0}
      if(c.volar){if(c.aire>.3)ai=c.aire}else if(ai){if(c.up.y>.6&&v>7)guarda('salto',ai,T-ai-1.3,T+1.5,T-ai*.5,coma(ai)+' s en el aire');ai=0}
      if(c.volc>.35){if(!vol){vol=1;guarda('vuelco',1,T-2.6,T+2,T-.3,'')}}else if(c.volc<=0)vol=0;
      if(fi>uf){uf=fi;guarda('fino',v,T-1.5,T+1.3,T-.05,'Pasaste a '+coma(v*3.6,0)+' km/h')}
      if(v>pv+1.5&&v>17){pv=v;guarda('punta',v,T-2.2,T+1.6,T,coma(v*3.6,0)+' km/h')}
      for(let i=pen.length-1;i>=0;i--)if(T>=pen[i].t1){const e=pen.splice(i,1)[0];cierra(e)}},
    // ---- mostrar
    elige(){for(const e of pen)cierra({...e,t1:T});pen=[];const C=Object.values(mej).sort((a,b)=>PESO[b.ti]-PESO[a.ti]),R=[];for(const e of C){if(R.length>=4||e.ti==='punta'&&R.length>1||e.ti==='fino'&&R.length>2)continue;if(R.some(r=>Math.min(r.t1,e.t1)-Math.max(r.t0,e.t0)>.6))continue;R.push(e)}return R.sort((a,b)=>a.t0-b.t0)},
    muestra(f){L=G.elige();if(!L.length)return false;fin=f;on=1;ci=-1;ig=ip=0;ult=saca(o.c,new Float32Array(K.n));o.A.nuevo();o.M.repone();o.F.limpia();tr=.28;sigue=0;k=1;u=0;o.muestra(L[0],0,L.length);for(const r of o.c.r)r.p={...r.p};return true},
    salta(){if(on)G.fuera()},
    fuera(mudo){if(!on)return;on=0;k=1;o.son.lento=1;if(!mudo){aplica(1e9,1);mete(o.c,ult,ult,0);o.F.limpia()}o.muestra(null);const f=fin;fin=null;if(!mudo)f?.()},
    paso(dt){real=dt;tr+=dt;if(ci<0||sigue){if(tr>=.3){sigue=0;ci++;if(ci>=L.length)return G.fuera();carga(L[ci])}else if(ci<0)return}
      const e=L[ci],d=e.tm-u;let x=1;if(e.ti==='salto'){const m=e.pts*.5;x=d<m+.12&&d>-m-.15?.34:1}else if(e.ti==='choque')x=d<.12&&d>-.75?.22:1;else if(e.ti==='fino')x=d<.22&&d>-.35?.30:1;else if(e.ti==='vuelco')x=d<.5&&d>-.9?.4:1;else if(e.ti==='derrape')x=d<.55&&d>-.55?.5:1;k+=(x-k)*(1-Math.exp(-dt*14));o.son.lento=k;const s=dt*k;u+=s;
      aplica(u);while(ip<pie.length&&pie[ip][0]<=u)o.M.sue?.lanza(...pie[ip++][1]);
      const D=e.TT,f=cl((u-e.t0)*HZ,0,e.n-1.001);let i=Math.floor(f);while(i<e.n-2&&D[i+1]<u)i++;while(i>0&&D[i]>u)i--;const N=K.n;mete(o.c,e.d.subarray(i*N,i*N+N),e.d.subarray(i*N+N,i*N+N*2),cl((u-D[i])/Math.max(.001,D[i+1]-D[i]),0,1));
      if(!sigue&&u>=e.t1-.28*k){sigue=1;tr=0;o.muestra(L[ci+1]||null,ci+1,L.length,1)}return s},
    camara(){const{c,cam}=o;if(ci<0||!cm)return false;const e=L[ci],an=innerHeight>innerWidth;if(cm.L.length>1&&cm.i===0&&u>cm.cor){cm.i=1;cm.ya=1}const w=cm.L[cm.i];p.copy(c.pos);let f;
      if(w.fija){cam.position.copy(w.p);const d=w.p.distanceTo(p);p.y+=.15;mi.lerp(p,cm.ya?1:1-Math.exp(-real*30));f=cl(2*Math.atan(w.z/Math.max(d,2))*57.3,15,56)}
      else{const h=Math.atan2(-c.vel.x,-c.vel.z);if(cm.ya||cm.h===undefined)cm.h=Math.hypot(c.vel.x,c.vel.z)>2?h:Math.atan2(-c.fw.x,-c.fw.z);else if(Math.hypot(c.vel.x,c.vel.z)>4){const d=Math.atan2(Math.sin(h-cm.h),Math.cos(h-cm.h));cm.h+=d*(1-Math.exp(-real*k*3))}const a=cm.h+w.a+(u-e.tm)*w.g;cam.position.set(c.pos.x+Math.sin(a)*w.r,c.pos.y+w.y,c.pos.z+Math.cos(a)*w.r);const y=o.H(cam.position.x,cam.position.z)+.4;if(cam.position.y<y)cam.position.y=y;p.y+=.12;mi.lerp(p,cm.ya?1:1-Math.exp(-real*30));f=46}
      cm.ya=0;if(cam.view?.enabled)cam.clearViewOffset();cam.lookAt(mi);if(an)f=Math.min(80,f*1.6);cam.fov=f;cam.updateProjectionMatrix();return true}};
  function aplica(t,todo){const c=o.c;while(ig<gol.length&&gol[ig][0]<=t){const g=gol[ig++][1];if(g.arregla!==undefined)o.A.D.repone(g.arregla);else if(g.poste)o.M.quiebra(g.poste);else{const r=o.A.choque(g,c);if(!todo&&on&&!g.solo&&g.v>4)o.son.chapa?.(Math.min(1,g.v/13));if(!todo&&r?.vidrio)o.son.vidrio?.(.7)}}if(todo)o.A.D.barre?.()}
  function carga(e){aplica(e.t0,1);while(ip<pie.length&&pie[ip][0]<e.t0)ip++;o.F.limpia();u=e.t0;k=1;const N=K.n;mete(o.c,e.d.subarray(0,N),e.d.subarray(0,N),0);cm=camaras(e);cm.ya=1;cm.i=0}
  const en=(e,t)=>{let i=0;while(i<e.n-1&&e.TT[i]<t)i++;const b=i*K.n+4+K.v.indexOf('pos')*3,a=i*K.n+4+K.v.indexOf('vel')*3;const vx=e.d[a],vz=e.d[a+2],l=Math.hypot(vx,vz)||1;return{x:e.d[b],y:e.d[b+1],z:e.d[b+2],fx:vx/l,fz:vz/l}};
  // lo que se mete entre la camara y el auto
  const tapa=(x,y,z,a)=>{let m=0;for(let i=1;i<10;i++){const f=i/10,X=x+(a.x-x)*f,Z=z+(a.z-z)*f,Y=y+(a.y+.45-y)*f;if(o.H(X,Z)>Y-.05)m+=1.6;for(const q of o.M.rocas(X,Z))if(Math.hypot(q.x-X,q.z-Z)<q.r+.18&&Math.hypot(q.x-a.x,q.z-a.z)>2.3)m+=.7}return m};
  function busca(e,tc,ad,la,al,z){const a=en(e,tc),M_=[e.t0+.3,(e.t0+tc)/2,tc,(tc+e.t1)/2,e.t1-.3].map(t=>en(e,t));let b=null;for(const l of[1,-1])for(const s of la)for(const d of ad){const x=a.x+a.fx*d-a.fz*s*l,zz=a.z+a.fz*d+a.fx*s*l,y=o.H(x,zz)+al;let m=0,ce=9;for(const q of M_){m+=tapa(x,y,zz,q)*(q===M_[2]?1.6:1);ce=Math.min(ce,Math.hypot(q.x-x,q.z-zz))}for(let t=e.t0;t<e.t1;t+=.1){const q=en(e,t);ce=Math.min(ce,Math.hypot(q.x-x,q.z-zz))}if(ce<2.6)m+=30;for(const q of o.M.rocas(x,zz))if(Math.hypot(q.x-x,q.z-zz)<q.r+.6)m+=6;if(Math.abs(y-a.y)>4)m+=4;m+=s*.05;if(!b||m<b.m)b={m,x,y,z:zz}}return b.m<6?{fija:1,p:V(b.x,b.y,b.z),z}:null}
  function camaras(e){const l=Math.random()<.5?1:-1,junto={a:l*2.2,g:-l*.12,r:5,y:.75},atras={a:l*.45,g:l*.10,r:5.6,y:1.1};let L;
    if(e.ti==='salto')L=[busca(e,e.tm+e.pts*.3,[5,8,11],[3.4,4.6,6],.6,2.6)||junto];
    else if(e.ti==='derrape'){const f=busca(e,e.tm,[4,8,-3,12],[5.5,7.5,10],1.7,2.9);L=e.t1-e.t0>4.2?[f||atras,junto]:[f||junto]}
    else if(e.ti==='choque'||e.ti==='vuelco')L=[busca(e,e.tm,[3,-3,7,-6],[5.5,7.5,10],1.6,3)||junto];
    else if(e.ti==='fino')L=[busca(e,e.tm,[6,10],[3.2,4.2,5.5],.65,2.6)||junto];
    else L=[busca(e,e.tm+.2,[8,16,3],[3.6,5,6.5],.75,2.7)||junto];
    return{L,i:0,cor:(e.t0+e.t1)/2+.2}}
  return G}
