// piloto automatico: maneja solo; sirve para probar el tramo y para la vista del menu
import {pose,LARGO,PASO,rk,n} from './camino.js';const clamp=(v,a,b)=>v<a?a:v>b?b:v;
export function maneja(c,sentido=1,garra=.62,tope=60){const s=c.s,v=Math.max(0,c.v),la=5+v*.42,p=pose(clamp(s+la*sentido,0,LARGO)),dx=p.x-c.pos.x,dz=p.z-c.pos.z,x=dx*c.rt.x+dz*c.rt.z,z=dx*c.fw.x+dz*c.fw.z,a=Math.atan2(x,Math.max(.1,z)),L=Math.hypot(x,z),dir=Math.atan(2*2.5*Math.sin(a)/Math.max(2,L))*1.25;
  let vm=tope;for(let d=0;d<130;d+=4){const i=clamp(Math.round((s+d*sentido)/PASO),0,n-1),k=Math.max(Math.abs(rk[i]),1e-4),vc=Math.sqrt(garra*9.81/k);vm=Math.min(vm,Math.sqrt(vc*vc+2*garra*.72*9.81*Math.max(0,d-2)))}
  const e=vm-v;c.ctl.dir=clamp(dir/c.tope(),-1,1);c.ctl.gas=e>0?clamp(e*.35,0,1)*(1-.4*Math.abs(c.ctl.dir)):0;c.ctl.freno=e<-1?clamp(-e*.16,0,1):0;c.ctl.mano=0}
