// Puntos por manejar lindo: derrapes largos, enlazados, saltos y pasadas finitas. No tocan el tiempo: son para divertirse.
const nf=x=>Math.round(x).toLocaleString('es-AR');
export const ESTR=[600,1700,3400,5800,9000];// puntos por km para cada estrella
export function creaEstilo(el,{son,man,vibra}){const E={tot:0,rac:0,mul:1,mej:0,lar:0,der:0,vue:0,fin:0},cerca=new Map();let vivo=0,td=0,lado=0,sal=0,esc=0,fi=0,ra=0,vis='',tp=0,ulv='';
  el.innerHTML='<b></b><i></i><small></small><u></u>';const[nb,mu,tx,ba]=el.children;
  const dice=(t,k='')=>{tx.textContent=t;tx.className='';void tx.offsetWidth;tx.className='on '+k;tp=1.5},toque=ms=>{if(vibra())try{navigator.vibrate?.(ms)}catch{}};
  const sube=t=>{if(E.mul<8){E.mul++;son()?.nota?.(E.mul,.5)}dice(t);el.classList.remove('pu');void el.offsetWidth;el.classList.add('pu');toque(12);man()?.vibra(.25,.5,70)};
  const cobra=()=>{if(E.rac<40){E.rac=0;E.mul=1;esc=0;return}const g=E.rac*E.mul;E.tot+=g;E.mej=Math.max(E.mej,g);const n=g>12000?4:g>6000?3:g>2500?2:g>900?1:0;dice(['Bien ahí','¡Qué lindo!','¡Qué manera de doblar!','¡Una locura!','¡Sos de otro planeta!'][n]+' +'+nf(g),'co');son()?.premio?.(n);if(n)toque([18,30,18]);E.rac=0;E.mul=1;esc=0};
  const corta=()=>{if(E.rac>=150){dice('Se cortó: +'+nf(E.rac),'ma');E.tot+=E.rac}E.rac=0;E.mul=1;esc=0;vivo=0;td=0;lado=0};
  return Object.assign(E,{empieza(){Object.assign(E,{tot:0,rac:0,mul:1,mej:0,lar:0,der:0,vue:0,fin:0});cerca.clear();vivo=td=lado=sal=esc=tp=0;tx.className='';this.dibuja()},corta,cobra,
    estrellas(km){const p=E.tot/Math.max(.3,km);return ESTR.filter(x=>p>=x).length},
    golpe(v){if(v>7)corta();else if(v>3.5&&!(ra>0)){ra=1;if(E.rac>=150)dice('Raspón: media racha','ma');E.rac*=.5;esc=Math.floor(E.rac/350);E.mul=Math.max(1,E.mul>>1)}},
    pasa(dt,c){fi-=dt;ra-=dt;const v=Math.abs(c.v),sp=c.vel.length(),b=c.beta,ab=Math.abs(b),tierra=!c.volar;
      if(c.volc>.3){corta()}
      // derrape: velocidad por angulo; cuanto mas largo, mas rinde
      if(tierra&&ab>.17&&v>6.5&&!c.fuera&&c.up.y>.7){const s=Math.sign(b);if(td>.35&&lado&&s!==lado)sube('¡Al otro lado!');if(s!==lado){lado=s}td+=dt;E.der+=dt;E.lar=Math.max(E.lar,td);E.rac+=sp*Math.min(ab,.95)*dt*17*(1+Math.min(1,td*.25));vivo=1.15;if(td>2.2&&td-dt<=2.2)sube('¡Derrape largo!');if(td>5&&td-dt<=5)sube('¡Eterno!')}else if(ab<.10)td=0;
      // saltos
      if(c.volar){if(c.aire>.28)sal=c.aire}else if(sal){if(c.up.y>.75&&v>8){E.vue=Math.max(E.vue,sal);E.rac+=sal*420;vivo=1.3;sube(sal>.9?'¡Volaste! '+sal.toFixed(1).replace('.',',')+' s':'¡Salto!')}sal=0}
      // pasar cerquita de piedras, postes y arboles sin tocarlos
      if(v>13&&c.rocas&&!c.volar)for(const o of c.rocas(c.pos.x,c.pos.z)){if(o.roto||o.bl||cerca.has(o)||o.r<.10)continue;const dx=o.x-c.pos.x,dz=o.z-c.pos.z,f=dx*c.fw.x+dz*c.fw.z,l=Math.abs(dx*c.rt.x+dz*c.rt.z);if(f<.4&&f>-2.2&&l<o.r+c.e.ancho+.75){cerca.set(o,1);if(l>o.r+c.e.ancho-.05&&Math.abs(o.y-c.pos.y)<2.5){if(fi<=0){fi=2.2;E.fin++;E.rac+=110;vivo=Math.max(vivo,1.2);if(E.mul<4||td>0)sube('¡Finito!');else dice('¡Finito!')}}}}
      if(cerca.size>60)cerca.clear();
      if(E.rac>0){vivo-=dt;if(c.fuera&&v>3)vivo-=dt*2;if(vivo<=0)cobra();else{const n=Math.floor(E.rac/350);if(n>esc){esc=n;son()?.nota?.(Math.min(14,n+E.mul),.22)}}}
      if(tp>0){tp-=dt;if(tp<=0)tx.className=''}this.dibuja(vivo)},
    dibuja(t=0){const on=E.rac>=40,s=on?nf(E.rac):E.tot>=40?nf(E.tot):'',q=s+'|'+E.mul+on;if(q!==ulv){ulv=q;nb.textContent=s;mu.textContent=on&&E.mul>1?'×'+E.mul:'';el.dataset.on=on?1:0;el.dataset.n=E.mul>5?3:E.mul>2?2:1}ba.style.transform=`scaleX(${on?Math.max(0,Math.min(1,t/1.15)):0})`}})}
