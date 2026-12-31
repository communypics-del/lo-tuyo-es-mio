// Entrada en calor: todo lo que puede llegar a verse se prepara antes y de a poco, para que nada se arme en el medio del juego.
// Primero los programas de la placa (en paralelo si el equipo puede), despues las texturas y al final las mallas, de a tandas.
import * as THREE from 'three';
const cede=()=>new Promise(r=>{let y=0;const f=()=>{if(!y){y=1;r()}};document.hidden||window.__para?setTimeout(f,0):requestAnimationFrame(()=>setTimeout(f,0));setTimeout(f,120)}),CAPA=31;
// espera a que la placa haya hecho lo pedido: si no, queda en cola y traba despues
const termina=async(R,vivo)=>{const g=R.getContext(),f=g.fenceSync?.(g.SYNC_GPU_COMMANDS_COMPLETE,0);if(!f)return cede();g.flush();const t=performance.now();do await cede();while(vivo()&&performance.now()-t<8000&&g.clientWaitSync(f,0,0)===g.TIMEOUT_EXPIRED);g.deleteSync(f)};
let mini=null;const lienzo=()=>mini||(mini=new THREE.WebGLRenderTarget(16,16,{type:THREE.HalfFloatType,samples:4,depthBuffer:true}));
const VISTA=new WeakSet(),mats=o=>o.material?Array.isArray(o.material)?o.material:[o.material]:[];
// raiz: lo que se prepara. escena: donde va a vivir (de ahi salen las luces y la niebla). post: si se dibuja en un lienzo intermedio
export async function calienta(R,raiz,escena,cam,{post=true,av=()=>{},vivo=()=>true,tanda=60,megas=6,nuevas=0}={}){
  const pone=()=>R.setRenderTarget(post?lienzo():null),D=raiz===escena,prev=R.getRenderTarget(),auto=R.info.autoReset;if(!raiz||!vivo())return;const O=[];raiz.traverse(o=>{if((o.isMesh||o.isPoints||o.isLine||o.isSprite)&&o.geometry&&mats(o).length&&!(nuevas&&VISTA.has(o)))O.push(o)});for(const o of O)VISTA.add(o);if(!O.length)return;
  // si todavia no esta en la escena entra escondida: la pantalla sigue mostrando lo de antes
  let ajena=1;for(let p=raiz;p;p=p.parent)if(p===escena)ajena=0;const pa=raiz.parent,vi=raiz.visible;if(ajena){raiz.visible=false;escena.add(raiz)}
  try{pone();let M;const pd=raiz.parent;try{// las luces del auto no se cuentan dos veces
    if(!D)pd.remove(raiz);if(ajena)raiz.visible=false;M=nuevas?juntas(R,O,escena,cam):R.compile(raiz,cam,D?null:escena)}finally{if(!D)pd.add(raiz);R.setRenderTarget(prev)}
    // se espera a que la placa termine, sin trabar la pantalla
    {const t=performance.now(),L=new Set();for(const m of M){const p=R.properties.get(m).programs;if(p)for(const q of p.values())L.add(q)}const n=L.size||1,todos=[...L];while(L.size&&performance.now()-t<25000){for(const q of L)if(q.isReady())L.delete(q);av(.5*(1-L.size/n));if(L.size)await cede();if(!vivo())return}
      // el primer uso de cada programa tambien cuesta: de a uno y dando respiro
      let u=performance.now();for(const q of todos){q.getUniforms();q.getAttributes();if(performance.now()-u>8){await cede();if(!vivo())return;u=performance.now()}}}
    const X=new Set();for(const m of M)for(const k in m){const t=m[k];if(t?.isTexture&&!t.isRenderTargetTexture&&!t.isVideoTexture&&t.image&&t.version>0)X.add(t)}
    let mb=0,i=0;for(const t of X){const w=t.image.width||0,h=t.image.height||0;if(!w||!h)continue;R.initTexture(t);mb+=w*h*(t.image.depth||1)*4/1048576;av(.5+.2*++i/X.size);if(mb>megas){mb=0;await cede();if(!vivo())return}}
    // una pasada de a tandas en un lienzo de 16 puntos: sube las mallas y arma las sombras
    const c=cam.clone();c.layers.set(CAPA);
    for(let k=0;k<O.length;k+=tanda){if(!vivo())return;const T=O.slice(k,k+tanda),V=[],F=[],LU=[];
      escena.traverse(o=>{if(o.isLight){let v=1;for(let p=o;p;p=p.parent)if(!p.visible)v=0;LU.push([o,o.visible,o.layers.mask]);o.visible=!!v;o.layers.enable(CAPA)}});
      for(const o of T){{const g=o.geometry,q=Array.isArray(o.material)?null:g.drawRange;F.push([o,o.frustumCulled,o.layers.mask,o.isInstancedMesh?o.count:-1,q,q&&q.count]);/* un triangulo alcanza para que suba la malla entera */if(o.isInstancedMesh&&o.count>1)o.count=1;if(q&&q.count>3)q.count=3}o.frustumCulled=false;o.layers.enable(CAPA);for(let p=o;p;p=p.parent)if(!p.visible){V.push(p);p.visible=true}}
      const sh=R.shadowMap.needsUpdate;try{R.info.autoReset=false;pone();R.render(escena,c)}finally{R.setRenderTarget(prev);R.info.autoReset=auto;R.shadowMap.needsUpdate=sh;for(const p of V)p.visible=false;for(const[o,v,m]of LU){o.visible=v;o.layers.mask=m}for(const[o,f,m,n,q,k]of F.reverse()){o.frustumCulled=f;o.layers.mask=m;if(n>=0)o.count=n;if(q)q.count=k}}
      av(.7+.3*Math.min(1,(k+tanda)/O.length));await termina(R,vivo)}
  }catch(e){console.warn('calor',e)}finally{if(ajena){raiz.visible=vi;if(raiz.parent===escena){if(pa)pa.add(raiz);else escena.remove(raiz)}}}}
// solo lo que aparecio despues (autos que esperan la largada, gente, polvo)
function juntas(R,O,escena,cam){const g={traverse:f=>O.forEach(f),traverseVisible(){}};return R.compile(g,cam,escena)}
