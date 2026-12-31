// Los puentes del camino viejo a El Condor: cuatro pilares de piedra, cables de acero que hacen de baranda, vigas y piso de durmientes. Debajo, el arroyo.
import * as THREE from 'three';import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';import {PUENTES,Hs,azar,pose,busca,cerca} from './camino.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export function creaPuentes({S,Ro,Rn,q,mete,ponAgua}){const z=azar(1915),C=new THREE.Color();
  // mamposteria: piedras desparejas con junta clara
  const cv=document.createElement('canvas');cv.width=cv.height=512;{const g=cv.getContext('2d');g.fillStyle='#8d857a';g.fillRect(0,0,512,512);for(let f=0,y=0;f<8;f++){const h=64;let x=-z()*60;while(x<512){const w=52+z()*74,v=112+z()*62,t=z()*16-6;for(const o of[0,512,-512]){g.fillStyle=`rgb(${v+t|0},${v-2|0},${v-t-10|0})`;g.beginPath();g.roundRect(x+o+3,y+3,w-6,h-6,10+z()*4);g.fill();g.fillStyle='rgba(255,246,228,.13)';g.beginPath();g.roundRect(x+o+6,y+5,w-14,h*.3,8);g.fill();g.fillStyle='rgba(20,16,10,.20)';g.beginPath();g.roundRect(x+o+5,y+h*.72,w-10,h*.2,6);g.fill()}x+=w}y+=h}g.globalCompositeOperation='overlay';g.globalAlpha=.55;g.drawImage(Ro.image,0,0,512,512);g.globalAlpha=1;g.globalCompositeOperation='source-over'}
  const tp=new THREE.CanvasTexture(cv);tp.wrapS=tp.wrapT=THREE.RepeatWrapping;tp.colorSpace=THREE.SRGBColorSpace;tp.anisotropy=8;
  const mP=new THREE.MeshStandardMaterial({map:tp,normalMap:Rn,roughness:.95,color:0xe6ddd0}),mM=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.88}),mF=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.55,metalness:.45});
  const col=(g,c)=>{g=g.index?g.toNonIndexed():g;C.set(c);const m=g.attributes.position.count,a=new Float32Array(m*3);for(let i=0;i<m;i++)a.set([C.r,C.g,C.b],i*3);g.setAttribute('color',new THREE.BufferAttribute(a,3));g.deleteAttribute('uv');return g};
  // caja de piedra con la textura en metros, un poco mas ancha abajo
  const piedra=(w,h,d,x,y,zz,af=0)=>{const g=new THREE.BoxGeometry(w,h,d).toNonIndexed(),p=g.attributes.position,no=g.attributes.normal,u=g.attributes.uv;for(let i=0;i<p.count;i++){const k=1+af*(.5-p.getY(i)/h);p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k)}g.translate(x,y,zz);for(let i=0;i<p.count;i++){const ax=Math.abs(no.getX(i)),ay=Math.abs(no.getY(i));u.setXY(i,(ax>.5?p.getZ(i):p.getX(i))/1.9,(ay>.5?p.getZ(i):p.getY(i))/1.9)}return g};
  const malla=(L,m,G)=>{if(!L.length)return;const o=new THREE.Mesh(mergeGeometries(L),m);o.castShadow=o.receiveShadow=true;G.add(o)};
  const barra=(a,b,r,c,s=5)=>{const d=b.clone().sub(a),g=new THREE.CylinderGeometry(r,r,d.length(),s,1,true);g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0,1,0),d.clone().normalize()));g.translate((a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2);return col(g,c)};
  const cable=(P,r,c)=>col(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),Math.max(6,P.length*2),r,6),c);
  for(const b of PUENTES){const G=new THREE.Group(),h=b.L/2,w=b.w,PI=[],MA=[],FE=[],g0=Math.atan2(b.ux,b.uz),at=s=>{const p=pose(b.s+s);return{p,y:p.y-b.y}};
    // coordenadas del puente: z a lo largo, x al costado
    G.position.set(b.x,b.y,b.z);G.rotation.y=g0;const mundo=(x,zz)=>[b.x+Math.cos(g0)*x+Math.sin(g0)*zz,b.z-Math.sin(g0)*x+Math.cos(g0)*zz],sg=Math.sign(pose(b.b).x-pose(b.a).x)*Math.sign(b.ux)||Math.sign(pose(b.b).z-pose(b.a).z)*Math.sign(b.uz)||1,Y=zz=>at(zz*sg).y,suelo=(x,zz)=>{const[a,c]=mundo(x,zz);return Hs(a,c)-b.y};
    // nada de esto puede quedar sobre el camino, que enseguida dobla
    const fuera=(x,zz,r)=>{const[a,c]=mundo(x,zz);busca(a,c);return cerca.i<0||Math.abs(cerca.d)>cerca.w+r+.3};
    const ala=(l,e)=>{let m=4.2;const x=l*(w+(b.k?1.0:.5));while(m>.6&&!fuera(x,e*(h+m),.3))m-=.4;return m>.8?m:0};
    // estribos de piedra
    for(const e of[-1,1]){const y=Y(e*h),f=Math.min(suelo(-w,e*(h-1.4)),suelo(w,e*(h-1.4)),y-1.6)-.8;PI.push(piedra(2*w+(b.k?2.6:1.3),y-.30-f,1.7,0,(y-.30+f)/2,e*(h-.1),.04));for(const l of[-1,1]){const la=ala(l,e);if(!la)continue;const x0=l*(w+(b.k?1.0:.5)),z0=e*(h-.1+la/2),fo=Math.min(suelo(x0+l*.5,z0),y-.8)-.6;PI.push(piedra(.6,y+.72-fo,la,x0,(y+.72+fo)/2,z0))}}
    if(b.k){
      // piso de durmientes, uno por uno, y dos huellas de tablon
      for(let s=-h-.1;s<h+.1;s+=.262){const t=z(),c=C.setHSL(.075+z()*.02,.20+z()*.12,.13+t*.10).getHex(),g=new THREE.BoxGeometry(2*w+.75+z()*.16,.13,.243);g.rotateY((z()-.5)*.012);g.translate((z()-.5)*.08,Y(s)-.075+(z()-.5)*.012,s);MA.push(col(g,c))}
      for(const x of[-.78,.78])for(let s=-h;s<h-.1;){const l=Math.min(3.4+z()*.8,h-s),g=new THREE.BoxGeometry(.62,.035,l-.02);g.rotateX(-Math.atan2(Y(s+l)-Y(s),l));g.translate(x,(Y(s)+Y(s+l))/2+.004,s+l/2);MA.push(col(g,C.setHSL(.08,.20,.19+z()*.05).getHex()));s+=l}
      // vigas de acero de abajo
      const N=Math.max(4,Math.round(b.L/3));for(let i=0;i<N;i++){const a=-h+i*b.L/N,c=a+b.L/N;for(const x of[-w*.8,-w*.28,w*.28,w*.8]){const ya=Y(a)-.15,yc=Y(c)-.15;for(const[hh,an]of[[.05,.24],[.40,.05],[.44,.24]]){const g=new THREE.BoxGeometry(an,hh===.40?.42:.05,b.L/N+.02);g.rotateX(-Math.atan2(yc-ya,b.L/N));g.translate(x,(ya+yc)/2-(hh===.05?.02:hh===.40?.23:.46),(a+c)/2);FE.push(col(g,'#4a3a30'))}}const g=new THREE.BoxGeometry(2*w+.9,.16,.12);g.translate(0,Y(a)-.40,a+.02);FE.push(col(g,'#43352c'))}
      // pilares
      const X=w+.98,AL=Math.max(3.7,Math.min(5.6,b.L*.095+2.6)),zt=h+.35;for(const e of[-1,1])for(const l of[-1,1]){const y=Y(e*h),f=Math.min(suelo(l*(X+.6),e*zt),suelo(l*X,e*(zt-.7)),y)-1.2,x=l*X;PI.push(piedra(1.16,AL+y-f,1.16,x,(AL+y+f)/2,e*zt,.10),piedra(1.46,.24,1.46,x,y+AL+.12,e*zt),piedra(1.02,.34,1.02,x,y+AL+.40,e*zt,.25),piedra(1.5,1.0+y-f,1.5,x,(1.0+y+f)/2,e*zt,.05));const[a,c]=mundo(x,e*zt);mete({x:a,y:b.y+y+.5,z:c,r:.80,p:1})}
      for(const l of[-1,1]){const x=l*(w+.50),top=e=>V(l*X,Y(e*h)+AL+.30,e*zt),lo=Y(0)+1.12,cu=t=>{const a=top(-1),c=top(1),r=a.clone().lerp(c,t),m=4*(t-.5)*(t-.5),yy=(a.y+c.y)/2;r.y=lo+(yy-lo)*m+(c.y-a.y)*(t-.5)*m;r.x=l*(X+(x*l-X)*(1-m)*1);return r},P=[];for(let k=0;k<=24;k++)P.push(cu(k/24));FE.push(cable(P,.052,'#6a625a'),cable(P.map(p=>p.clone().add(V(0,-.13,0))),.034,'#6a625a'));
        // amarras hasta el bloque de atras
        for(const e of[-1,1]){let zz=e*(zt+Math.max(5,AL*1.5)),xa=X+.3;while(!fuera(l*xa,zz,.6)&&xa<X+4.5)xa+=.3;while(!fuera(l*xa,zz,.6)&&Math.abs(zz)>zt+2.2)zz-=e*.4;const y=suelo(l*xa,zz),a=V(l*xa,y+.35,zz);FE.push(barra(top(e),a,.05,'#6a625a',6));PI.push(piedra(1.0,1.5,1.3,a.x,y-.25,zz,.12));const[mx,mz]=mundo(a.x,a.z);mete({x:mx,y:b.y+y+.5,z:mz,r:.6,p:1})}
        // pendolones y baranda
        const M=Math.round(b.L/1.45);for(let k=0;k<=M;k++){const t=(k+.5)/(M+1),p=cu(t),y=Y(p.z);FE.push(barra(V(x,y-.35,p.z),p,.016,'#5b534b',5));FE.push(barra(V(x,y-.35,p.z),V(x,y+1.02,p.z),.030,'#5b4a3e',5))}
        for(const hh of[.42,.74,1.02])for(let k=0;k<N;k++){const a=-h+k*b.L/N,c=a+b.L/N;FE.push(barra(V(x,Y(a)+hh,a),V(x,Y(c)+hh,c),hh>1?.038:.022,'#6b5a4c',6))}
      }
      // mojon de piedra con el anio, a la entrada
      {const e=-sg,zz=e*(h+4.6);let x=w+2.7;while(!fuera(x,zz,.8)&&x<w+9)x+=.4;const y=suelo(x,zz),c2=document.createElement('canvas');c2.width=c2.height=256;const k=c2.getContext('2d');k.drawImage(cv,0,0,256,256);k.fillStyle='#d9d2c2';k.fillRect(18,40,220,176);k.fillStyle='#2b2620';k.textAlign='center';k.font='800 62px "Barlow Condensed",Arial';k.fillText('PUENTE '+b.k,128,112);k.font='800 74px "Barlow Condensed",Arial';k.fillText('1915',128,190);const t=new THREE.CanvasTexture(c2);t.colorSpace=THREE.SRGBColorSpace;const pl=new THREE.Mesh(new THREE.PlaneGeometry(.92,.92),new THREE.MeshStandardMaterial({map:t,roughness:.9}));pl.position.set(x,y+.95,zz+e*.36);pl.rotation.y=e>0?0:Math.PI;G.add(pl);PI.push(piedra(1.15,2.2,.66,x,y+.5,zz,.08));const[a,c]=mundo(x,zz);mete({x:a,y:b.y+y+.5,z:c,r:.6,p:1})}
    }else{
      // puente comun: losa con pretil bajo de piedra
      const g=piedra(2*w+1.3,.55,b.L+1,0,-.285,0);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,p.getY(i)+Y(p.getZ(i)));g.computeVertexNormals();PI.push(g);
      // la calzada: tierra apisonada sobre la losa, con las dos huellas gastadas
      for(const[x,an,c]of[[0,2*w+.45,'#75634c'],[-.8,.7,'#8c7a62'],[.8,.7,'#8c7a62']]){const t=new THREE.BoxGeometry(an,.05,b.L+1,1,1,8),q=t.attributes.position;for(let i=0;i<q.count;i++)q.setY(i,q.getY(i)+Y(q.getZ(i))-(an>1?.022:.017));t.computeVertexNormals();MA.push(col(t,c))}
      for(const l of[-1,1])for(let s=-h-.6;s<h+.5;s+=1.6)PI.push(piedra(.42,.72,1.58,l*(w+.55),Y(s+.8)+.30,s+.8))}
    // lo que frena al auto: las barandas
    for(const l of[-1,1])for(let s=-h-.4;s<=h+.4;s+=.42){const[a,c]=mundo(l*(w+.62),s);mete({x:a,y:b.y+Y(s)+.5,z:c,r:.27,p:1})}
    for(const l of[-1,1])for(const e of[-1,1])for(let s=h+.8;s<=h-.1+ala(l,e);s+=.5){const x=l*(w+(b.k?1.0:.5)),[a,c]=mundo(x,e*s);mete({x:a,y:b.y+Y(e*h)+.5,z:c,r:.32,p:1})}
    malla(PI,mP,G);malla(MA,mM,G);malla(FE,mF,G);G.updateMatrixWorld(true);S.add(G);b.G=G;
    // el agua: una cinta que sigue el fondo
    {const p=[],hd=[],I=[],K=b.cau,A=b.bw+1.1;K.forEach((c,i)=>{const a=K[Math.max(0,i-1)],e=K[Math.min(K.length-1,i+1)],L=Math.hypot(e[0]-a[0],e[1]-a[1])||1,nx=-(e[1]-a[1])/L,nz=(e[0]-a[0])/L,y=c[2]+(b.k?.42:.26);for(const[u,d]of[[-1,.02],[0,.9],[1,.02]]){p.push(c[0]+nx*u*A,y,c[1]+nz*u*A);hd.push(d)}if(i){const o=i*3;for(const v of[0,1])I.push(o-3+v,o-2+v,o+v,o-2+v,o+1+v,o+v)}});ponAgua(p,hd,I)}
  }}
