// Recorrer el garage a pie, por los ojos del piloto. Sirve para el propio, el de un amigo y el taller.
import * as THREE from 'three';
const cl=(v,a,b)=>v<a?a:v>b?b:v,V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),PI=Math.PI;
// X: man, son, $; cosas(): [{x,z,r,w,l,h,ped}] lo que choca; caja [x,z]; cam
export function creaAndar(X){let on=0,L=null,sal=null,x=0,z=0,ya=0,pi=0,vx=0,vz=0,py=0,fase=0,am=0,tj=[0,0],iz=null,de=null,x0=0,y0=0,fo=5,tf=0,alto=1.66;const e=new THREE.Euler(0,0,0,'YXZ'),el=X.$('#and'),pal=el.querySelector('i'),bo=pal.querySelector('u'),txt=el.querySelector('p');
  const R=.30,choca=(px,pz)=>{for(const o of L.cosas()){const c=Math.cos(o.r),s=Math.sin(o.r),dx=px-o.x,dz=pz-o.z,u=dx*c-dz*s,v=dx*s+dz*c,nu=cl(u,-o.w,o.w),nv=cl(v,-o.l,o.l);let a=u-nu,b=v-nv,d=Math.hypot(a,b);if(d>=R)continue;if(d<1e-5){const eu=o.w-Math.abs(u),ev=o.l-Math.abs(v);if(eu<ev){a=Math.sign(u)||1;b=0;d=-eu}else{a=0;b=Math.sign(v)||1;d=-ev}}else{a/=d;b/=d}const k=R-d;px+=(a*c+b*s)*k;pz+=(-a*s+b*c)*k}return[cl(px,-L.caja[0]+.38,L.caja[0]-.38),cl(pz,-L.caja[1]+.38,L.caja[1]-.38)]};
  const piso=()=>{for(const o of L.cosas())if(o.ped&&Math.hypot(x-o.x,z-o.z)<2.5)return .14;return 0};
  const A={get on(){return on},get pos(){return[x,z,ya,pi]},
    // o: {caja,cosas,sale,desde:[x,z,ya],alto}
    entra(o){L=o;sal=o.sale;[x,z,ya]=o.desde;pi=-.06;vx=vz=fase=am=0;tj=[0,0];iz=de=null;alto=o.alto||1.66;for(let i=0;i<30;i++)[x,z]=choca(x,z);py=piso();on=1;fo=5;tf=0;document.body.dataset.and='1';A.texto()},
    texto(){const m=X.man.modo;txt.innerHTML=m==='mando'?'<b>Stick izquierdo</b> caminar &nbsp; <b>derecho</b> mirar &nbsp; <b>○</b> salir':m==='teclado'?'<b>W A S D</b> o flechas para caminar, <b>mouse</b> para mirar, <b>Esc</b> para salir':'Dedo izquierdo para caminar, derecho para mirar';txt.classList.remove('va');void txt.offsetWidth;txt.classList.add('va')},
    sale(){if(!on)return;on=0;delete document.body.dataset.and;const f=sal;sal=null;f?.()},
    corta(){on=0;sal=null;delete document.body.dataset.and},
    boton(b){if(b==='sube'||b==='pausa')A.sale();else if(b==='modo')A.texto()},
    gira(a,b){ya-=a;pi=cl(pi-b,-1.25,1.2)},
    pasa(dt){const m=X.man,T=m.t;let f=0,l=0,rap=0;if(m.modo==='mando'){l=m.lx||0;f=-(m.ly||0);A.gira(m.mx*dt*2.5,m.my*dt*1.7);rap=m.gas>.3}else if(m.modo==='teclado'){f=(T.KeyW||T.ArrowUp?1:0)-(T.KeyS||T.ArrowDown?1:0);l=(T.KeyD?1:0)-(T.KeyA?1:0);A.gira(((T.ArrowRight?1:0)-(T.ArrowLeft?1:0))*dt*1.9,0);rap=T.ShiftLeft||T.ShiftRight}else{l=tj[0];f=-tj[1]}
      const n=Math.hypot(f,l);if(n>1){f/=n;l/=n}const v=rap?2.7:1.7,c=Math.cos(ya),s=Math.sin(ya),ox=(l*c-f*s)*v,oz=(-l*s-f*c)*v,k=1-Math.exp(-dt*(n>.05?7:11));vx+=(ox-vx)*k;vz+=(oz-vz)*k;if(n<.05&&Math.hypot(vx,vz)<.02)vx=vz=0;
      const ax=x,az=z;[x,z]=choca(x+vx*dt,z+vz*dt);const d=Math.hypot(x-ax,z-az),p0=fase;fase+=d/.74;am+=(cl(d/Math.max(dt,1e-3)/1.5,0,1)-am)*(1-Math.exp(-dt*8));if(am<.004)am=0;if(Math.floor(p0)!==Math.floor(fase)&&am>.15)X.son()?.suena?.('paso',.22,1.15+Math.random()*.14);const h=piso();py+=(h-py)*(1-Math.exp(-dt*11));if(Math.abs(h-py)<.0005)py=h;
      tf-=dt;if(tf<=0){tf=.12;const q=L.mide?.();if(q)fo=q}},
    camara(cam,tam){const[w,h]=tam||[innerWidth,innerHeight],f=fase*PI,sub=Math.abs(Math.sin(f))*.034*am,lad=Math.cos(f)*.016*am;cam.position.set(x+Math.cos(ya)*lad,py+alto+sub,z-Math.sin(ya)*lad);cam.rotation.copy(e.set(pi+Math.sin(f*2)*.003*am,ya,-lad*.25));cam.up.set(0,1,0);if(cam.view?.enabled)cam.clearViewOffset();cam.fov=h>w?76:62;cam.aspect=w/h;cam.updateProjectionMatrix();cam.updateMatrixWorld()},
    get foco(){return[fo,.007]}};
  // dedos: a la izquierda camina, a la derecha mira. Con mouse, arrastrar mira
  el.addEventListener('pointerdown',v=>{if(v.target.closest('button'))return;const mo=v.pointerType==='mouse';if(!mo)X.man.cambia('tactil');el.setPointerCapture?.(v.pointerId);if(!mo&&v.clientX<innerWidth*.45&&iz===null){iz=v.pointerId;x0=v.clientX;y0=v.clientY;pal.style.left=x0+'px';pal.style.top=y0+'px';pal.classList.add('on');bo.style.transform=''}else if(de===null){de=v.pointerId;el._x=v.clientX;el._y=v.clientY}});
  el.addEventListener('pointermove',v=>{if(v.pointerId===iz){let a=(v.clientX-x0)/56,b=(v.clientY-y0)/56;const n=Math.hypot(a,b);if(n>1){a/=n;b/=n}bo.style.transform=`translate(${a*40}px,${b*40}px)`;tj=n<.12?[0,0]:[a,b]}else if(v.pointerId===de){const k=v.pointerType==='mouse'?.0034:.0052;A.gira((v.clientX-el._x)*k,(v.clientY-el._y)*k);el._x=v.clientX;el._y=v.clientY}});
  for(const n of['pointerup','pointercancel'])el.addEventListener(n,v=>{if(v.pointerId===iz){iz=null;tj=[0,0];pal.classList.remove('on')}if(v.pointerId===de)de=null});el.querySelector('button').onclick=()=>A.sale();
  return A}
