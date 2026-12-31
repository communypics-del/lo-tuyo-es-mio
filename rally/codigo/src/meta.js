// La llegada, de cine: al cortar la meta el tiempo se estira, la camara sale a mirar el auto desde afuera y cae papel picado. Se puede saltar.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),cl=(v,a,b)=>v<a?a:v>b?b:v,mz=(a,b,t)=>a+(b-a)*t,su=t=>{t=cl(t,0,1);return t*t*(3-2*t)},R=Math.random;
const T1=2.9,T2=5.7,FIN=9.6,COL=['#f2c230','#e0522a','#2f8fd0','#f4efe3','#3fa45b','#d23b6a'].map(c=>new THREE.Color(c));
// o: c, cam, M, H, son, man, q, S; pinta(texto,fase), listo()
export function creaMeta(o){let on=0,t=0,toma=-1,k=.2,la=1,real=0,pa=null,arc=null,ri=0,sigue=null;const pos=V(),mi=V(),p=V(),d=V(),D=new THREE.Object3D(),N=[90,140,220,320,380][o.q]??220,L=[];
  const papel=()=>{if(pa)return;pa=new THREE.InstancedMesh(new THREE.PlaneGeometry(.055,.085),new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.6}),N);pa.frustumCulled=false;for(let i=0;i<N;i++){L.push({p:V(0,-99,0),v:V(),a:V(),g:V()});pa.setColorAt(i,COL[i%COL.length])}};
  // sale disparado de los dos postes del arco
  const tira=(a,tx,tz,w)=>{papel();o.S.add(pa);L.forEach((h,i)=>{const l=i%2?1:-1;h.p.set(a.x-tz*w*l,a.y+3.4+R()*1.4,a.z+tx*w*l);h.v.set(tz*l*(1+R()*4.5)+tx*(R()*5-.5),2+R()*4.5,-tx*l*(1+R()*4.5)+tz*(R()*5-.5));h.a.set(R()*6,R()*6,R()*6);h.g.set((R()-.5)*14,(R()-.5)*9,(R()-.5)*14)})};
  // que no haya una piedra, un arbol o una loma entre la camara y el auto
  const tapa=(x,y,z,a)=>{let m=0;for(const q of o.M.rocas(x,z)){const e=Math.hypot(q.x-x,q.z-z)-q.r;if(e<.9)m+=4}for(let i=1;i<9;i++){const u=i/9,X=mz(x,a.x,u),Z=mz(z,a.z,u),Y=mz(y,a.y+.5,u);if(o.H(X,Z)>Y-.05)m+=2;for(const q of o.M.rocas(X,Z))if(Math.hypot(q.x-X,q.z-Z)<q.r+.15&&Math.hypot(q.x-a.x,q.z-a.z)>2.4)m+=.7}return m};
  const alto=(v,m)=>{const y=o.H(v.x,v.z)+m;if(v.y<y)v.y=y;return v};
  const C={get on(){return on},get toma(){return toma},get k(){return k},get t(){return t},
    empieza(arco){const{c}=o;on=1;t=0;toma=-1;arc=arco;k=.2;const v=Math.hypot(c.vel.x,c.vel.z)||1,fx=v>2?c.vel.x/v:c.fw.x,fz=v>2?c.vel.z/v:c.fw.z;d.set(fx,0,fz);ri=v;tira(arco,arco.tx,arco.tz,arco.w);
      // toma uno: camara al piso, un poco mas adelante, de costado
      let me=null;const ad=cl(v*.62,9,17);for(const l of[1,-1])for(const s of[2.6,3.6,5])for(const e of[0,3]){const x=c.pos.x+fx*(ad+e)-fz*s*l,z=c.pos.z+fz*(ad+e)+fx*s*l,y=o.H(x,z)+.42,m=tapa(x,y,z,c.pos)+s*.12+e*.05+Math.max(0,y-c.pos.y-.7)*2;if(!me||m<me.m)me={m,x,y,z,l}}pos.set(me.x,me.y,me.z);la=me.l;mi.copy(c.pos);o.son.cine?.();o.pinta(0)},get sigue(){return sigue},set sigue(f){sigue=f},
    // devuelve cuanto se estira el tiempo
    paso(dt){if(!on)return 1;real=dt;t+=dt;k=t<.12?mz(1,.16,t/.12):t<T1?.16:t<T2?.24:mz(.24,1,su((t-T2)/2.4));if(ri<9)k=Math.min(1,k*2);o.son.lento=k;if(t>=FIN)C.fuera();return on?k:1},
    pasa(dt){if(!pa?.parent)return;for(let i=0;i<N;i++){const h=L[i];h.v.y-=4.2*dt;const f=Math.exp(-dt*1.7);h.v.x*=f;h.v.z*=f;if(h.v.y<-1.15)h.v.y=-1.15;h.p.addScaledVector(h.v,dt);h.p.x+=Math.sin(h.a.x*.7+i)*dt*.6;const y=i%5?-1e9:o.H(h.p.x,h.p.z)+.02;if(h.p.y<y){h.p.y=y;h.g.multiplyScalar(.8)}h.a.addScaledVector(h.g,dt);D.position.copy(h.p);D.rotation.set(h.a.x,h.a.y,h.a.z);D.updateMatrix();pa.setMatrixAt(i,D.matrix)}pa.instanceMatrix.needsUpdate=true},
    camara(){const{c,cam}=o,dt=real,n=t<T1?0:t<T2?1:2,re=n!==toma;if(re){toma=n;o.pinta(n+1)}const an=innerHeight>innerWidth;let f=50,ro=0;p.copy(c.pos);
      if(n===0){const u=t/T1;p.y+=.25;mi.lerp(p,re?1:1-Math.exp(-dt*9));cam.position.copy(pos).addScaledVector(d,-u*.7);cam.position.y+=u*.12;f=mz(34,25,su(u));ro=la*.035}
      else if(n===1){const u=su((t-T1)/(T2-T1)),b=Math.atan2(-d.x,-d.z)+la*mz(2.35,.95,u),r=mz(4.3,5,u);cam.position.set(c.pos.x+Math.sin(b)*r,c.pos.y+mz(.15,.75,u),c.pos.z+Math.cos(b)*r);alto(cam.position,.34);p.y+=.12;mi.lerp(p,re?1:1-Math.exp(-dt*12));f=mz(46,40,u);ro=-la*mz(.06,0,u)}
      else{const u=su((t-T2)/(FIN-T2)),b=Math.atan2(-d.x,-d.z)+la*mz(.75,-.25,u),r=mz(6,12.5,u);cam.position.set(c.pos.x+Math.sin(b)*r,c.pos.y+mz(.7,6.2,u),c.pos.z+Math.cos(b)*r);alto(cam.position,.6);p.y+=mz(.2,1.1,u);mi.lerp(p,re?1:1-Math.exp(-dt*8));f=mz(44,52,u)}
      if(cam.view?.enabled)cam.clearViewOffset();cam.lookAt(mi);if(ro)cam.rotateZ(ro);if(an)f+=16;if(cam.fov!==f){cam.fov=f;cam.updateProjectionMatrix()}},
    fuera(){if(!on)return;on=0;k=1;o.son.lento=1;o.pinta(-1);const f=sigue;sigue=null;f?.()},
    limpia(){if(on){on=0;k=1;o.son.lento=1;o.pinta(-1)}pa?.removeFromParent()}};
  return C}
