def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert s.count(a)>=1,(p,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('src/world.js',[
# terreno por baldosas: solo se dibujan las que estan a la vista
("const mesh=new THREE.Mesh(geo,m);mesh.receiveShadow=true;scene.add(mesh);","""const ix=geo.index.array,TL=50;for(let b=0;b<N;b+=TL)for(let a=0;a<N;a+=TL){const I=new Uint32Array(TL*TL*6);let o=0,lo=1e9,hi=-1e9;for(let j=b;j<b+TL;j++){const q=(j*N+a)*6;I.set(ix.subarray(q,q+TL*6),o);o+=TL*6}for(let j=b;j<=b+TL;j++)for(let i=a;i<=a+TL;i++){const h=H[j*W+i];lo=Math.min(lo,h);hi=Math.max(hi,h)}
    if(hi<-14.5)continue;const g=new THREE.BufferGeometry();for(const k in geo.attributes)g.setAttribute(k,geo.attributes[k]);g.setIndex(new THREE.BufferAttribute(I,1));const r=TL*STEP/2;g.boundingSphere=new THREE.Sphere(new THREE.Vector3(a*STEP-HALF+r,(lo+hi)/2,b*STEP-HALF+r),Math.hypot(r,r,(hi-lo)/2)+1);const t=new THREE.Mesh(g,m);t.receiveShadow=true;scene.add(t)}"""),
# vegetacion por parcelas
("const im={};for(const k in L){im[k]=instanced(k,L[k]);im[k].forEach(m=>scene.add(m))}","""const cell=m=>Math.floor((m.elements[12]+330)/110)+','+Math.floor((m.elements[14]+330)/110);
  const plots=(k,list)=>{const C={},ref=[];list.forEach(m=>{const c=C[cell(m)]??=[];ref.push([c,c.length]);c.push(m)});const M=new Map();for(const c of Object.values(C)){const q=instanced(k,c);q.forEach(m=>scene.add(m));M.set(c,q)}return ref.map(([c,i])=>[M.get(c),i])};
  const im={},small=[];for(const k in L)im[k]=plots(k,L[k]);"""),
("im[t.k].forEach(m=>{m.setMatrixAt(t.i,zero);m.instanceMatrix.needsUpdate=true})","const[ms,i]=im[t.k][t.i];ms.forEach(m=>{m.setMatrixAt(i,zero);m.instanceMatrix.needsUpdate=true})"),
("for(const k in rk)instanced(k,rk[k]).forEach(m=>scene.add(m));","for(const k in rk)plots(k,rk[k]);"),
("instanced('bush',bs).forEach(m=>scene.add(m));\n  return{hide,free}}","for(const[q]of plots('bush',bs))q.forEach(m=>small.includes(m)||small.push(m));\n  return{hide,free,small}}"),
# causticas bajo el agua
("s.uniforms[k+'n']={value:nrm[n]}}","s.uniforms[k+'n']={value:nrm[n]}}s.uniforms.uTime=SKYU.uTime;"),
("tGn,tSn,tDn,tRn,tNn;","tGn,tSn,tDn,tRn,tNn;uniform float uTime;"),
("gN*=1.-wet*.7;\n","""gN*=1.-wet*.7;
      if(vW.y<.05&&dist<55.){vec2 p=mod(floor(vW.xz*18.)/18.*1.5,6.2832)-250.,i=p;float cs=1.;for(int k=0;k<3;k++){float t=uTime*.75*(1.-3.5/float(k+1));i=p+vec2(cos(t-i.x)+sin(t+i.y),sin(t-i.y)+cos(t+i.x));cs+=1./length(vec2(p.x/(sin(i.x+t)/.005),p.y/(cos(i.y+t)/.005)));}cs=pow(abs(1.17-pow(cs/3.,1.4)),8.);c*=1.+min(cs,1.6)*1.1*smoothstep(.05,-.5,vW.y)*smoothstep(-7.,-1.,vW.y)*(1.-smoothstep(25.,55.,dist));}
"""),
# hierba: sombra en la raiz y luz en la punta, gratis
("s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','float faceDirection=1.;","s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\\ndiffuseColor.rgb*=mix(vec3(.5,.56,.5),vec3(1.16,1.12,.92),smoothstep(0.,.85,vMapUv.y));').replace('#include <normal_fragment_begin>','float faceDirection=1.;"),
])
sub('src/fx.js',[
("    this.fin=shader(this.u,","""    // luz entre las hojas y sombra de contacto: una sola pasada a media resolucion
    this.ax=rt(4,4);const nz=new Uint8Array(32*32);for(let i=0;i<nz.length;i++)nz[i]=Math.random()*255;const nt=new THREE.DataTexture(nz,32,32,THREE.RedFormat);nt.wrapS=nt.wrapT=THREE.RepeatWrapping;nt.minFilter=nt.magFilter=THREE.LinearFilter;nt.unpackAlignment=1;nt.needsUpdate=true;
    Object.assign(this.u,{axt:{value:this.ax.texture},nt:{value:nt},ss:{value:V()},px:{value:new THREE.Vector2()},ao:{value:1},pj:{value:1}});
    this.aux=shader(this.u,`varying vec2 vUv;uniform sampler2D t,dp;uniform mat4 iv;uniform vec3 cp,ss;uniform float pj;uniform vec2 px;
     vec3 wp(vec2 u){vec4 p=iv*vec4(vec3(u,texture2D(dp,u).r)*2.-1.,1.);return p.xyz/p.w;}
     void main(){float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));vec3 w=wp(vUv);float L=distance(w,cp),o=0.;
      if(L<70.){vec3 n=normalize(cross(dFdx(w),dFdy(w)));if(dot(n,cp-w)<0.)n=-n;float r=min(.75/L*pj,.12);for(int i=0;i<7;i++){float a=(float(i)+j)*2.399,q=(float(i)+.5+j*.5)/7.5;vec3 v=wp(vUv+vec2(cos(a)*px.x/px.y,sin(a))*r*q)-w;float d=dot(v,v);o+=max(0.,dot(v,n)-.012*(1.+L*.12))/(d+.03)*step(d,2.2);}o=min(1.,o*.17)*(1.-smoothstep(40.,70.,L));}
      float g=0.;if(ss.z>.001){vec2 s=(ss.xy-vUv)*.85/11.,u=vUv+s*j;for(int i=0;i<11;i++){if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)g+=step(.99999,texture2D(dp,u).r)*min(dot(texture2D(t,u).rgb,vec3(.33)),2.5);u+=s;}vec2 e=(vUv-ss.xy)*vec2(px.y/px.x,1.);g*=ss.z/11.*exp(-dot(e,e)*2.6);}
      gl_FragColor=vec4(1.-o,g,0.,1.);}`);
    this.fin=shader(this.u,"""),
("uniform sampler2D t,dp,bl;uniform mat4 iv,pv;","uniform sampler2D t,dp,bl,axt,nt;uniform vec2 px;uniform float ao;uniform mat4 iv,pv;"),
("vec3 c=texture2D(t,vUv).rgb;vec3 d=w-cp;","""vec3 c=texture2D(t,vUv).rgb;
      {vec3 a=texture2D(t,vUv+vec2(px.x,0.)).rgb,b=texture2D(t,vUv-vec2(px.x,0.)).rgb,e=texture2D(t,vUv+vec2(0.,px.y)).rgb,g=texture2D(t,vUv-vec2(0.,px.y)).rgb;c=clamp(c+(c*4.-a-b-e-g)*.11,min(c,min(min(a,b),min(e,g))),max(c,max(max(a,b),max(e,g))));}
      vec3 d=w-cp;"""),
("      if(z<.99999){float H=22.","""      vec2 ax=vec2(1.,0.);if(ao>.5){vec2 q=px*1.5;ax=(texture2D(axt,vUv+q).rg+texture2D(axt,vUv-q).rg+texture2D(axt,vUv+vec2(q.x,-q.y)).rg+texture2D(axt,vUv+vec2(-q.x,q.y)).rg)*.25;}
      if(z<.99999){c*=mix(ax.x,1.,smoothstep(.8,2.5,max(c.r,c.g)));
       vec2 q=(w.xz+uSunD.xz/max(uSunD.y,.2)*(60.-w.y)*.6+uTime*vec2(5.,2.2))/1400.;float cs=texture2D(nt,q).r*.6+texture2D(nt,q.yx*2.3+.37).r*.4;c*=1.-.36*smoothstep(.47,.66,cs)*(1.-uNight)*smoothstep(.1,.3,uSunD.y);}
      if(z<.99999){float H=22."""),
("c+=texture2D(bl,vUv).rgb*bs;","c+=texture2D(bl,vUv).rgb*bs+uKey*ax.y*.42;"),
("this.t.depthTexture=new","this.ax.setSize(Math.max(2,w>>1),Math.max(2,h>>1));this.u.px.value.set(1/w,1/h);this.t.depthTexture=new"),
("u.fog.value=o.fog;pass(R,this.fin,null);","""u.fog.value=o.fog;u.ao.value=o.aux?1:0;
    if(o.aux){const s=V().copy(cam.position).addScaledVector(SKYU.uTrue.value,1000),k=V(0,0,-1).applyQuaternion(cam.quaternion).dot(SKYU.uTrue.value);s.project(cam);u.ss.value.set(s.x*.5+.5,s.y*.5+.5,smooth(.25,.7,k)*(1-SKYU.uNight.value)*smooth(-.02,.06,SKYU.uTrue.value.y));u.pj.value=cam.projectionMatrix.elements[5]*.5;pass(R,this.aux,this.ax)}
    pass(R,this.fin,null);"""),
])
sub('src/main.js',[
("grass.mesh,mot.mesh,ghost]","grass.mesh,mot.mesh,ghost,...nature.small]"),
("fog:.0015}","fog:.0015,aux:gfx.aux}"),("const gfx={post:true,mirror:true}","const gfx={post:true,mirror:true,aux:true}"),
("Math.min(d,1.4);","Math.min(d,1.3);gfx.aux=true;"),
("if(ft>21&&pr<=1&&gfx.mirror){gfx.mirror=false}","if(ft>21&&pr<=1&&gfx.aux)gfx.aux=false;else if(ft>21&&pr<=1&&gfx.mirror){gfx.mirror=false}"),
])
