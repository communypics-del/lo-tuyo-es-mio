// Entrada en calor: todo lo que puede llegar a verse se prepara antes y de a poco, para que nada se arme en el medio del juego.
// Primero los programas de la placa (en paralelo si el equipo puede), despues las texturas y al final las mallas, de a tandas.
import * as THREE from 'three';
const cede=()=>new Promise(r=>{let y=0;const f=()=>{if(!y){y=1;r()}};document.hidden||window.__para?setTimeout(f,0):requestAnimationFrame(()=>setTimeout(f,0));setTimeout(f,120)}),CAPA=31;
let mini=null;const lienzo=()=>mini||(mini=new THREE.WebGLRenderTarget(16,16,{type:THREE.HalfFloatType,samples:4,depthBuffer:true}));
const mats=o=>o.material?Array.isArray(o.material)?o.material:[o.material]:[];
// raiz: lo que se prepara. escena: donde va a vivir (de ahi salen las luces y la niebla). post: si se dibuja en un lienzo intermedio
export async function calienta(R,raiz,escena,cam,{post=true,av=()=>{},vivo=()=>true,tanda=60,megas=6}={}){
  const pone=()=>R.setRenderTarget(post?lienzo():null),D=raiz===escena,prev=R.getRenderTarget(),auto=R.info.autoReset;if(!raiz||!vivo())return;
  try{pone();let M;try{M=R.compile(raiz,cam,D?null:escena)}finally{R.setRenderTarget(prev)}
    // se espera a que la placa termine, sin trabar la pantalla
    {const t=performance.now(),L=new Set();for(const m of M){const p=R.properties.get(m).programs;if(p)for(const q of p.values())L.add(q)}const n=L.size||1;while(L.size&&performance.now()-t<25000){for(const q of L)if(q.isReady())L.delete(q);av(.5*(1-L.size/n));if(L.size)await cede();if(!vivo())return}}
    const X=new Set();for(const m of M)for(const k in m){const t=m[k];if(t?.isTexture&&!t.isRenderTargetTexture&&!t.isVideoTexture&&t.image&&t.version>0)X.add(t)}
    let mb=0,i=0;for(const t of X){const w=t.image.width||0,h=t.image.height||0;if(!w||!h)continue;R.initTexture(t);mb+=w*h*(t.image.depth||1)*4/1048576;av(.5+.2*++i/X.size);if(mb>megas){mb=0;await cede();if(!vivo())return}}
    // una pasada de a tandas en un lienzo de 16 puntos: sube las mallas y arma las sombras
    const O=[];raiz.traverse(o=>{if((o.isMesh||o.isPoints||o.isLine||o.isSprite)&&o.geometry&&mats(o).length)O.push(o)});
    const c=cam.clone();c.layers.set(CAPA);
    for(let k=0;k<O.length;k+=tanda){if(!vivo())return;const T=O.slice(k,k+tanda),V=[],F=[],LU=[];
      escena.traverse(o=>{if(o.isLight){let v=1;for(let p=o;p;p=p.parent)if(!p.visible)v=0;LU.push([o,o.visible,o.layers.mask]);o.visible=!!v;o.layers.enable(CAPA)}});
      for(const o of T){F.push([o,o.frustumCulled,o.layers.mask]);o.frustumCulled=false;o.layers.enable(CAPA);for(let p=o;p;p=p.parent)if(!p.visible){V.push(p);p.visible=true}}
      const sh=R.shadowMap.needsUpdate;try{R.info.autoReset=false;pone();R.render(escena,c)}finally{R.setRenderTarget(prev);R.info.autoReset=auto;R.shadowMap.needsUpdate=sh;for(const p of V)p.visible=false;for(const[o,v,m]of LU){o.visible=v;o.layers.mask=m}for(const[o,f,m]of F){o.frustumCulled=f;o.layers.mask=m}}
      av(.7+.3*Math.min(1,(k+tanda)/O.length));await cede()}
  }catch(e){console.warn('calor',e)}}
