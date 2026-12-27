// El volcan: lava en el crater, columna de humo que crece, temblores y erupcion final
import * as THREE from 'three';
import {clamp,damp} from './util.js';
import * as W from './world.js';
const[,X,Z]=W.ZONAS.volcan;
const FR=`varying vec2 q;uniform float T,E;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}`;
export class Volcan{
  constructor(G){this.G=G;this.k=0;this.t=20;this.u={T:{value:0},E:{value:1}};
    const mt=(f,o={})=>new THREE.ShaderMaterial({uniforms:this.u,vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:FR+f,...o});
    const d=this.d=new THREE.Mesh(new THREE.CircleGeometry(12,28),mt('void main(){vec2 p=floor(q*90.)/90.*11.;float a=n(p+vec2(T*.12,T*.05))*.6+n(p*2.3-T*.09)*.4;vec3 c=a<.38?vec3(.07,.02,.02):a<.47?vec3(.75,.10,.01):a<.58?vec3(1.9,.45,.05):vec3(2.6,1.15,.2);gl_FragColor=vec4(c*E,1.);}'));d.rotation.x=-Math.PI/2;d.position.set(X,W.LAVA,Z);G.scene.add(d);
    // rios de lava, solo en la erupcion
    this.r=[.5,2.2,3.6,5.1].map((a0,i)=>{const p=[],u=[],ix=[],n=46;for(let k=0;k<=n;k++){const R=12+k/n*66,a=a0+Math.sin(k*.33+i)*.09,w=1.1+Math.sin(k*.8+i)*.3+k*.022,x=X+Math.cos(a)*R,z=Z+Math.sin(a)*R;for(const s of[-1,0,1]){const xx=x-Math.sin(a)*w*s,zz=z+Math.cos(a)*w*s;p.push(xx,Math.max(W.at(xx,zz),W.LAVA*(k<4?1:0))+(s?.08:.4),zz);u.push(s*.5+.5,k*.22)}if(k){const b=k*3;ix.push(b-3,b,b-2,b-2,b,b+1,b-2,b+1,b-1,b-1,b+1,b+2)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);const m=new THREE.Mesh(g,mt('void main(){vec2 p=vec2(floor(q.x*9.)/9.*2.,floor(q.y*40.)/40.*3.-T*.7);float a=n(p*1.6);float e=abs(q.x-.5)*2.;if(e>.72+a*.3)discard;vec3 c=a<.3?vec3(.25,.04,.02):a<.55?vec3(1.7,.38,.04):vec3(2.5,1.,.16);gl_FragColor=vec4(c,1.);}',{side:THREE.DoubleSide}));m.visible=false;G.scene.add(m);return m});
    const L=this.gl=new THREE.Mesh(new THREE.PlaneGeometry(90,90),G.halo());L.position.set(X,50,Z);G.scene.add(L)}
  nivel(){const S=this.G.S,n=S.barco.length;return S.flota?3:n>=8?2:n>=4?1:0}
  paso(dt){const G=this.G,S=G.S,c=G.cam.position,dentro=G.dentro();this.u.T.value=G.T;const v=this.nivel();if(v!==S.volc){const sube=v>S.volc;S.volc=v;if(sube&&G.jugando())G.toast(['','Un hilo de humo sale del volcán. Antes no estaba.','El volcán ruge. Los pájaros se fueron de ese lado.','Llueve ceniza. A esta isla le queda poco.'][v])}
    const er=this.k,D=Math.hypot(c.x-X,c.z-Z);this.d.visible=!dentro&&D<160;for(const m of this.r)m.visible=er>0&&!dentro;this.gl.visible=!dentro&&(G.noche()>.1||er>0);this.gl.material.opacity=(.1+S.volc*.1)*G.noche()+er*.75;this.gl.scale.setScalar(1+er*1.6);this.gl.lookAt(c);
    if(!dentro){const f=(S.volc?S.volc*2:.35)+er*22;if(Math.random()<dt*f)G.puff(X,50,Z,{c:er?['#4a3f3d','#2e2827','#6b4a3c']:S.volc>1?['#6d6664','#565150']:['#a5a09c','#8d8985'],w:er?14:9,sp:er?5:1.6,up:er?24:4.5,l:er?10:13,s:er?6:1.6,gr:er?3.4:2.6});
      if(er)for(let i=0;i<8;i++)G.puff(X,47,Z,{c:['#ffb040','#ff5a1c','#ffd98a'],w:8,sp:22,up:34+Math.random()*30,g:15,l:4.5,s:2.4,e:4});if(D<60&&Math.random()<dt*8)G.puff(X+(Math.random()-.5)*14,W.LAVA+.2,Z+(Math.random()-.5)*14,{c:['#ff8a2a','#ffc04a'],sp:1,up:3,l:2,s:.03,e:5})}
    const p=G.player.p;if(G.jugando()&&!dentro&&Math.hypot(p.x-X,p.z-Z)<13&&p.y<W.LAVA+.5){this.q=(this.q||0)-dt;if(this.q<=0){this.q=.8;G.quema()}}
    if(S.volc>1&&G.jugando()){this.t-=dt;if(this.t<0){this.t=70+Math.random()*90;G.tiembla(S.volc>2?.35:.2);G.sfx('temblor');if(!S.avt){S.avt=1;G.toast('La isla tiembla. Habrá que terminar ese barco.')}}}}
}
