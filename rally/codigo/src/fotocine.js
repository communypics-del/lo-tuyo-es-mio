// Foto de cine en plena carrera: el mundo se congela, se gira alrededor del auto y la foto se arma promediando muchas tomas,
// cada una con el lente, el sol y el tiempo apenas corridos. Asi salen el fondo borroso, las sombras blandas y las ruedas girando.
import * as THREE from 'three';
const cl=(v,a,b)=>v<a?a:v>b?b:v,V=()=>new THREE.Vector3();
export function creaFoto(X){const f={on:0,a:2.6,b:.10,d:7.4,fov:34,lente:.5,vel:.6,x:.10},p=V(),q=V(),der=V(),arr=V(),O=V();
  // la camara: angulo y altura alrededor del auto, sin meterse bajo tierra
  f.camara=()=>{const c=X.c,cam=X.cam;O.copy(c.pos);O.y+=.18;const h=Math.atan2(c.fw.x,-c.fw.z);const a=f.a-h;p.set(O.x+Math.sin(a)*Math.cos(f.b)*f.d,O.y+Math.sin(f.b)*f.d,O.z+Math.cos(a)*Math.cos(f.b)*f.d);p.y=Math.max(p.y,X.H(p.x,p.z)+.28);cam.position.copy(p);cam.up.set(0,1,0);cam.fov=f.fov;cam.lookAt(O);const w=innerWidth,H=innerHeight;cam.setViewOffset(w,H,-w*f.x,-H*.03,w,H);cam.updateProjectionMatrix();cam.updateMatrixWorld()};
  f.gira=(x,y)=>{f.a-=x;f.b=cl(f.b+y,-.06,1.25)};f.zoom=k=>{f.d=cl(f.d*k,2.6,26)};
  let mat,tex,acu,esc,cm;const arma=(w,h)=>{tex?.dispose();acu?.dispose();tex=new THREE.FramebufferTexture(w,h);acu=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,depthBuffer:false});if(mat)return;const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',FS='varying vec2 u;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(texture2D(t,u).rgb,k);}';mat=new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:FS,uniforms:{t:{value:null},k:{value:1}},depthTest:false,depthWrite:false,transparent:true,toneMapped:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor});cm=new THREE.OrthographicCamera(-1,1,1,-1,0,1);esc=new THREE.Scene();const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),mat);m.frustumCulled=false;esc.add(m)};
  const copia=(R,t,k,a)=>{mat.uniforms.t.value=t;mat.uniforms.k.value=k;const ac=R.autoClear;R.autoClear=false;R.setRenderTarget(a);R.render(esc,cm);R.setRenderTarget(null);R.autoClear=ac};
  // N tomas; devuelve un lienzo con la foto
  f.saca=async(w,h,N,avance)=>{const{R,c,cam,A,sol}=X,cv=document.createElement('canvas');cv.width=w;cv.height=h;X.mide(w,h);arma(w,h);
    const P0=c.pos.clone(),R0=c.r.map(r=>[r.c.clone(),r.giro]),S0=sol.position.clone(),v=Math.hypot(c.vel.x,c.vel.z);f.camara();const C0=cam.position.clone(),L=O.clone();der.setFromMatrixColumn(cam.matrixWorld,0);arr.setFromMatrixColumn(cam.matrixWorld,1);const ab=.034*f.lente,ob=cl(.030*f.vel,0,.05);let t0=performance.now();
    try{for(let i=0;i<N;i++){const e=N>1?(i+.5)/N-.5:0,r=N>1?Math.sqrt((i*.61803)%1):0,g=i*2.39996,s=e*ob,jx=N>1?(i*.7549)%1-.5:0,jy=N>1?(i*.5698)%1-.5:0;
      c.pos.copy(P0).addScaledVector(c.vel,s);c.r.forEach((x,k)=>{x.c.copy(R0[k][0]).addScaledVector(c.vel,s);x.giro=R0[k][1]+s*v/.32});A.pone(c);A.g.updateMatrixWorld(true);
      cam.position.copy(C0).addScaledVector(der,Math.cos(g)*r*ab).addScaledVector(arr,Math.sin(g)*r*ab);cam.lookAt(L);cam.position.addScaledVector(c.vel,s);cam.setViewOffset(w,h,-w*f.x+jx,-h*.03+jy,w,h);cam.updateProjectionMatrix();cam.updateMatrixWorld();
      sol.position.copy(S0).addScaledVector(der,Math.cos(g*1.7)*r*.9).addScaledVector(arr,Math.sin(g*1.7)*r*.9);
      X.dibuja();R.setRenderTarget(null);R.copyFramebufferToTexture(tex);copia(R,tex,1/(i+1),acu);if(i%3===2||i===N-1){copia(R,acu.texture,1,null);avance?.((i+1)/N);await new Promise(z=>setTimeout(z,0))}}
      copia(R,acu.texture,1,null);cv.getContext('2d').drawImage(R.domElement,0,0,w,h)}
    finally{c.pos.copy(P0);c.r.forEach((x,k)=>{x.c.copy(R0[k][0]);x.giro=R0[k][1]});sol.position.copy(S0);A.pone(c);tex.dispose();acu.dispose();tex=acu=null;X.mide()}return cv};
  return f}
