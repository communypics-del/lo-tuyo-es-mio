s=open('src/head.js').read();a="t/PI/2+.5,(y-.02)/.25]},40,14";assert a in s;s=s.replace(a,"(t/PI/2+.5)*4,(y-.02)/.25]},40,14");open('src/head.js','w').write(s)
s=open('src/character.js').read()
def r(a,b):
    global s
    assert a in s,a[:90];s=s.replace(a,b)
i=s.index("import {fabric");j=s.index("export const SKIN");s=s[:i]+"import {cel,tex,fuse,hex,mul,mix,crease,blot} from './cel.js';\nimport {face,shape,hairParts,hairTex} from './head.js';\n"+s[j:]
r("import {tex} from './assets.js';\n","")
r("'Trenzas','Calvo']","'Trenzas','Calvo','Melena con flequillo','Largo con flequillo']");r("'Camisa abierta','Manga larga']","'Camisa abierta','Manga larga','Sudadera']")
r("'Falda','Pescador']","'Falda','Pescador','Ancho']");r("'Paja','Pañuelo']","'Paja','Pañuelo','Vincha']");r("scar:['Sin","print:['Sin estampa','Calavera','Costillas','Ancla','Sol'],scar:['Sin")
r("pattern:0,bottom:0","pattern:0,print:0,bottom:0");r("eyeSize:.5","eyeSize:.55");r("for(const k of['beard','hat','glasses','scar'])","for(const k of['beard','hat','glasses','scar','print'])")
i=s.index("const hex=h=>");j=s.index("const cat=(a,b,c,d,t)");s=s[:i]+s[j:]
i=s.index("  build(p){");j=s.index("  // st: {mode, speed, dt}")
s=s[:i]+r'''  build(p){this.dispose();this.p=p=Object.assign({},DEFAULT,p);const J=this.J={},DS={side:THREE.DoubleSide},TX=.0125,PI=Math.PI;const skin=hex(SKIN[p.skin]),top=hex(CLOTH[p.topC]),inn=hex(CLOTH[p.innerC]),bot=hex(CLOTH[p.bottomC]),sho=hex(CLOTH[p.shoesC]),pk=hex(CLOTH[p.packC]),ht=hex(CLOTH[p.hatC]),hc=HAIR[p.hairC];
    const SK={sh:[.86,.66,.58],hi:.32},CL={sh:[.70,.62,.72],hi:.17,...DS},DK=[44,37,40],WH=[232,228,232];
    const add=(par,geo,m)=>{const q=new THREE.Mesh(geo,m);par.add(q);return q},grp=(par,x,y,z)=>{const g=new THREE.Group();g.position.set(x,y,z);par.add(g);return g};
    // pieza de tela o piel: la textura se ajusta al tamano real para que todos los pixeles midan lo mismo
    const part=(par,R,f,o={},m=CL)=>{let up=R[R.length-1][0]>=R[0][0]?R:[...R].reverse(),c=0,h=up[up.length-1][0]-up[0][0];for(const q of up)c=Math.max(c,(q[1]+q[2])*PI);c*=((o.t1??PI)-(o.t0??-PI))/PI/2;return add(par,tube(up,{seg:16,vfit:true,...o}),cel(tex(c/TX,h/TX,f),m))};
    const flat=(c,k=.22,s=3)=>(u,v,x,y)=>[...c,blot(x,y,s,k)],plain=(c,m=CL,l=0)=>cel(tex(4,4,()=>[...c,l]),m);
    const pat=(c,x,y)=>{if(p.pattern===1&&y%7<3)return mix(c,[244,236,220],.82);if(p.pattern===2){const a=x%8<4,b=y%8<4;return a&&b?mul(c,.58):a||b?mul(c,.8):c}if(p.pattern===3&&noise((x>>3)*3.1+7,(y>>3)*2.7)>.66)return x%8===0||y%8===0?mul(c,.5):mix(c,noise(x>>3,(y>>3)+9)>.5?[214,186,126]:[120,90,64],.75);return c};
    const F=(L,a,k=1)=>(u,v,x,y,c,s=2)=>[...c,crease(L,u,v,a)*k+blot(x,y,s,.10,.13)];
    const w=p.weight-.45,mu=p.muscle-.5,fat=Math.max(0,w),sc=lerp(.9,1.1,p.height),lg=lerp(.92,1.08,p.legs);
    const thigh=.43*lg,shin=.40*lg,foot=.075,hy=thigh+shin+foot;this.hipY=hy;
    const hip=.146+.05*(p.hips-.5)+.055*w,hipD=.108+.07*w,wai=.122+.13*w+.018*mu,waiD=.092+.17*fat+.03*w,che=.148+.045*mu+.045*(p.shoulders-.5)+.06*w,cheD=.102+.035*mu+.07*w,sh=.150+.05*(p.shoulders-.5)+.03*mu+.025*w,bust=.05*p.chest;
    J.hips=grp(this.root,0,hy,0);J.spine=grp(J.hips,0,.06,0);const T=p.top,open=T===1||T===3,shirt=!open&&T!==2,hood=T===5;
    // torso: k ancho, lo borde inferior
    const tr=(k,lo,ease=0)=>[[lo,Math.max(hip*1.04,lerp(hip,che,.4))*k+ease*.6,Math.max(hipD*1.06,waiD)*k+ease*.6,0,fat*.03],[.09,lerp(Math.max(wai,hip*.9),che,.25+ease*8)*k+ease,lerp(waiD,cheD,.4)*k+ease,0,fat*.045],[.20,lerp(wai,che,.45+ease*7)*k+ease,lerp(waiD,cheD,.6)*k+ease,0,fat*.045+bust*.12],[.30,che*k+ease*.8,(cheD+bust*.42)*k+ease*.6,0,.006+bust*.62],[.37,che*1.03*k+ease*.4,(cheD+bust*.2)*k+ease*.3,0,.004+bust*.42],[.43,sh*1.06*k,cheD*.86*k,0,0],[.472,sh*.82*k,cheD*.66*k,0,-.006],[.496,.092*k,.078*k,0,-.008],[.506,.068*k,.063*k,0,-.006]];
    const TF=[[.36,.74,.44,.60,.40,.022],[.64,.74,.56,.60,.40,.022],[.30,.44,.44,.34,.42,.026],[.70,.40,.55,.30,.42,.026],[.34,.20,.46,.12,.36,.022],[.68,.22,.60,.10,.36,.022],[.10,.6,.2,.42,.4,.024],[.9,.6,.8,.42,.4,.024],[.05,.3,.16,.2,.36,.024],[.95,.26,.84,.16,.36,.024]];
    const prints=(u,v,x,y,W)=>{if(!p.print||!shirt)return 0;const X=x-(W>>1),Y=Math.round((v-.60)/TX*.56);const a=Math.abs(X+.5);if(p.print===1){const M=['..#####..','.#######.','#########','#..###..#','#..###..#','###.#.###','.#######.','..#.#.#..','..#####..'],q=M[4-Y]?.[X+4];return q==='#'?1:q==='.'&&Y<3&&a<3.5?2:0}
      if(p.print===2){if(Y<-8||Y>6)return 0;if(a<1)return 1;const yy=Y+Math.round(a*a*.045);return a<8-Math.max(0,-Y)*.35&&((yy+20)%3===0)&&Y>-6?1:0}
      if(p.print===3){const M=['...###...','...#.#...','...###...','....#....','.#######.','....#....','....#....','#...#...#','##..#..##','.#######.','...###...'];return M[5-Y]?.[X+4]==='#'?1:0}
      const d=Math.hypot(X+.5,Y);return d<3.4?1:d>4.4&&d<7.2&&Math.abs(((Math.atan2(Y,X+.5)/PI*4)%1+1)%1-.5)>.28?1:0};
    const pc=(c)=>c[0]+c[1]+c[2]>390?[48,44,62]:[236,226,206];
    const tf=F(TF,1.4),Wt=k=>Math.round((che*k+cheD*k)*PI/TX);
    // piel del torso (siempre debajo del cuello)
    if(T===2){part(J.spine,tr(1,-.03),(u,v,x,y)=>{const f=Math.min(Math.abs(u-.5),Math.min(u,1-u)),front=Math.abs(u-.5)<.25,st=Math.abs(f-.105)<.032,nk=front?.735+f*f*3.2:.79,cl=v<nk&&!(f>.17&&v>.70-(f-.17)*1.4)||st&&v<.965&&v>=nk;if(cl){const e=v>nk-.03&&!st||f>.17&&v>.66;return tf(u,v,x,y,mul(pat(top,x,y),e?.8:1))}return[...skin,Math.abs(v-.90)<.014&&f>.03&&f<.15&&front?-.3:0]},{seg:20},{...CL,sh:SK.sh,hi:.2})}
    else{const k=open?1.0:1.05,lo=hood?-.045:-.075,ez=open?0:hood?.018:.012;part(J.spine,tr(k,open?-.03:lo,ez),(u,v,x,y)=>{const c=open?inn:top;let q=pat(c,x,y);if(open)q=c;const n=prints(u,v,x,y,Wt(k+.1));if(n)q=n===1?pc(c):mul(c,.55);if(v>.955)q=mul(c,.72);const o=tf(u,v,x,y,q);if(!open&&v<(hood?.075:.03)){o[3]=hood?(x%2?-.35:-.1):-.3}
        if(hood){const a=Math.abs(u-.5);if(a<.115&&v>.09&&v<.36&&(v>.335||a>.10+(.36-v)*.05-.02&&v<.34&&a>.1))o[3]=-.55;if(Math.abs(a-.028)<.006&&v>.70&&v<.90)return[236,230,226,.1]}return o},{seg:20})}
    if(open){const k=T===1?1.12:1.08,g=T===1?.30:.46;const R=tr(k,T===1?-.06:-.085,.012).slice(0,8);part(J.spine,R,(u,v,x,y)=>{const e=Math.min(u,1-u);let q=pat(top,x,y);const o=tf(u,v,x,y,q);if(e<.020)o[3]=T===1?.35:.2;else if(e<.034)o[3]=-.5;if(v<.035)o[3]=-.35;if(T===1){const X=(e-.07)/.09,Y=(v-.10)/.22;if(X>0&&X<1&&Y>0&&Y<1&&(X<.12||X>.88||Y>.86||Y<.12))o[3]=-.6;const y2=(v-.60)/.13;if(X>0&&X<1&&y2>0&&y2<1&&(y2>.8||X<.12||X>.88||y2<.14))o[3]=-.6}return o},{t0:g,t1:PI*2-g,cap:0,seg:22});
      const a=T===1?.42:.52,cl=(u,v)=>[...top,v>.86?.25:Math.min(u,1-u)<.03?-.4:0];part(J.spine,[[.472,.120,.104,0,-.006],[.500,.106,.094,0,-.010],[.535,.082,.078,0,-.012]],cl,{t0:a,t1:PI*2-a,cap:0,seg:16})}
    if(hood){const R=grp(J.spine,0,.498,-.012),g=new THREE.TorusGeometry(.086,.030,8,18);g.rotateX(PI/2);g.scale(1.06,.95,1.0);const q=add(R,g,cel(tex(40,8,(u,v,x,y)=>[...top,blot(x,y,8,.25)]),CL));q.rotation.x=.20;const b=add(R,new THREE.SphereGeometry(1,12,9),cel(tex(20,12,(u,v,x,y)=>[...top,blot(x,y,5,.25)]),CL));b.scale.set(.098,.072,.052);b.position.set(0,-.030,-.092)}
    J.neck=grp(J.spine,0,.51,-.01);const nk=.046+.011*mu+.012*w;part(J.neck,[[-.035,nk+.022,nk+.016],[-.012,nk+.006,nk+.004],[.03,nk,nk],[.10,nk*.98,nk,0,.008]],(u,v)=>[...skin,v>.45&&Math.abs(u-.5)<.34?-.42:v>.3?-.12:0],{seg:14},SK);
    J.head=grp(J.neck,0,.066,.010);this.head(p,add,grp,{skin,hc,ht,DK,SK,CL,part,plain});J.head.scale.setScalar(lerp(1.05,1.24,p.head));
    // cadera y cinturon
    const pw=[1,1,.0,1,1.0][p.bottom],SF=[[.3,.55,.44,.35,.36,.05],[.7,.55,.56,.35,.36,.05]];part(J.hips,[[-.105,hip*.72,hipD*.86],[-.06,hip*.96,hipD*1.05],[-.01,hip*1.05,hipD*1.10],[.05,hip*1.0,hipD*1.05,0,fat*.02],[.082,lerp(hip,wai,.3)*1.05,lerp(hipD,waiD,.4)*1.05,0,fat*.03]],(u,v,x,y)=>[...bot,Math.abs(u-.5)<.014&&v>.35?-.5:crease(SF,u,v,1.6)],{seg:18});
    if(!shirt){part(J.hips,[[.050,hip*1.03,hipD*1.09,0,fat*.022],[.084,lerp(hip,wai,.25)*1.08,lerp(hipD,waiD,.4)*1.09,0,fat*.03]],()=>[...DK,0],{cap:0,seg:18,sub:1});add(J.hips,new THREE.BoxGeometry(.042,.036,.014).translate(0,.066,hipD*1.09+fat*.025),plain([206,166,82],CL,.1))}
    const ar=.037+.015*mu+.018*w,SV=[[.15,.62,.45,.50,.42,.05],[.5,.40,.85,.28,.42,.05],[.1,.26,.4,.16,.36,.05],[.6,.75,.9,.64,.36,.05]],sf=F(SV,1);
    const long=T===1||T===4||T===5,half=T===3,bag=T===5?1.55:T===1?1.45:T===4?1.26:1.5;
    for(const s of[1,-1]){const k=s>0?'L':'R';const S=J['sh'+k]=grp(J.spine,s*(sh+ar*.30),.436,-.004);S.rotation.z=s*.07;
      part(S,T===2?[[.040,ar*.2,ar*.22],[.030,ar*.85,ar*.9],[.0,ar*1.16,ar*1.2],[-.09,ar*1.06+.008*mu,ar*1.1+.01*mu],[-.19,ar*.86,ar*.9],[-.285,ar*.80,ar*.84]]:[[-.05,ar*.9,ar*.9],[-.12,ar*.98+.006*mu,ar*1.0+.008*mu],[-.2,ar*.86,ar*.9],[-.285,ar*.80,ar*.84]],(u,v,x,y)=>[...skin,0],{seg:12},SK);
      if(T!==2){const e=long?-.292:half?-.250:-.185,B=[[.047,ar*.25,ar*.28],[.040,ar*.85,ar*.9],[.016,ar*1.30+.004,ar*1.38+.004],[-.05,ar*lerp(1.3,bag,.5)+.004,ar*lerp(1.3,bag,.5)+.006],[e*.72,ar*bag+.003,ar*bag+.005],[e,ar*(long?bag*.98:bag*1.08)+.003,ar*(long?bag*.98:bag*1.08)+.005]];part(S,B,(u,v,x,y)=>{const o=sf(u,v,x,y,pat(top,x,y));if(!long&&v<.07)o[3]=half?.25:-.3;if(half&&v>=.07&&v<.13)o[3]=-.5;return o},{seg:14})}
      const E=J['el'+k]=grp(S,0,-.27,0);part(E,[[.02,ar*.78,ar*.82],[-.06,ar*.88,ar*.9],[-.16,ar*.68,ar*.72],[-.238,ar*.56,ar*.66]],()=>[...skin,0],{seg:12},SK);
      if(long){const c=T===1?1.12:.98,B=[[.035,ar*bag*.86,ar*bag*.88],[-.02,ar*bag+.003,ar*bag+.005],[-.12,ar*bag*.98,ar*bag],[-.185,ar*bag*(T===4?.86:1.0),ar*bag*(T===4?.88:1.0)],[-.205,ar*c,ar*(c+.06)],[-.238,ar*c*.96,ar*c]];part(E,B,(u,v,x,y)=>{const o=sf(u,1-v,x,y,pat(top,x,y));if(v<.13)o[3]=T===1?(v>.1?-.5:.1):x%2?-.4:-.1;return o},{seg:14})}
      if(p.tat&&p.tatPos===(s>0?0:1)&&!long){const o=s>0?PI/2:-PI/2;add(E,tube([[-.21,ar*.63+.003,ar*.70+.003],[-.14,ar*.76+.003,ar*.79+.003],[-.06,ar*.90+.003,ar*.92+.003],[-.02,ar*.86+.003,ar*.88+.003]],{seg:8,t0:o-1.3,t1:o+1.3,cap:0,vfit:true}),this.tatMat())}
      const N=J['ha'+k]=grp(E,0,-.235,0),hm=cel(tex(12,10,(u,v,x,y)=>[...skin,v<.42&&x%3===2?-.4:0]),SK);const pm=tube([[-.142,.008,.020,-s*.010,0],[-.132,.0135,.034,-s*.009,0],[-.085,.0175,.041,-s*.004,.001],[-.035,.0185,.037,0,.001],[.008,.017,.026]],{seg:10,vfit:true,us:4});add(N,pm,hm);const th=add(N,tube([[-.070,.007,.008],[-.055,.012,.013],[-.01,.013,.014],[.008,.008,.009]],{seg:8,vfit:true,sub:1}),hm);th.position.set(-s*.012,-.022,.036);th.rotation.set(-.5,0,-s*.12);
      // piernas
      const t1=.070+.022*w+.011*mu+.012*(p.hips-.5),b=p.bottom,wide=b===4,kk=b===4?1.32:1.14,O=J['th'+k]=grp(J.hips,s*hip*.50,-.02,0),LF=[[.35,.95,.48,.80,.36,.045],[.65,.92,.55,.76,.36,.045],[.3,.52,.5,.44,.3,.04],[.55,.24,.8,.32,.34,.04],[.2,.12,.5,.04,.38,.045]],lf=F(LF,1);
      const G=[[.045,t1*.90,t1*1.05],[-.03,t1*1.08,t1*1.16],[-.18,t1*1.0,t1*1.04],[-.33*lg,t1*.80,t1*.86],[-thigh-.02,t1*.68,t1*.76]];const pants=b===0||b===3||wide;
      const seam=(u)=>Math.abs(u-(s>0?.75:.25))<.012?-.3:0;
      if(pants)part(O,G.map((r,i)=>[r[0],lerp(r[1],t1,wide?.55*i/4:0)*(1+(kk-1)*Math.min(1,.35+i*.3))+.003,lerp(r[2],t1*1.05,wide?.55*i/4:0)*(1+(kk-1)*Math.min(1,.35+i*.3))+.003]),(u,v,x,y)=>{const o=lf(u,v,x,y,bot);o[3]+=seam(u);return o},{seg:16});
      else{part(O,G,()=>[...skin,0],{seg:14},SK);if(b===1)part(O,[...G.slice(0,3).map(r=>[r[0],r[1]*1.10+.004,r[2]*1.10+.004]),[-.25*lg,t1*1.16,t1*1.2]],(u,v,x,y)=>{const o=lf(u,v,x,y,bot);if(v<.07)o[3]=-.35;o[3]+=seam(u);return o},{seg:16})}
      const K=J['kn'+k]=grp(O,0,-thigh,0),sr=.047+.014*w+.009*mu,Z=[[.03,sr*.98,sr*1.04],[-.04,sr*1.0,sr*1.06],[-.13,sr*1.03,sr*1.14,0,-.01],[-.27*lg,sr*.74,sr*.80,0,-.004],[-shin,sr*.62,sr*.72]];
      if(b!==0&&!wide||b===3)part(K,Z,(u,v)=>[...skin,0],{seg:14},SK);
      if(pants){const q=wide?t1*1.22:sr*1.22,e=b===3?-.17:wide?-shin-.035:-shin-.012;const B=b===3?[[.04,sr*1.2,sr*1.26],[-.04,sr*1.24,sr*1.3],[e+.03,sr*1.24,sr*1.34,0,-.006],[e,sr*1.22,sr*1.32,0,-.006]]:wide?[[.05,q*.97,q],[-.05,q*1.03,q*1.06],[-.2,q*1.06,q*1.10],[-shin+.04,q*1.10,q*1.16,0,.004],[-shin-.01,q*1.02,q*1.10,0,.008],[e,q*.88,q*1.0,0,.010]]:[[.04,sr*1.2,sr*1.26],[-.05,sr*1.26,sr*1.32],[-.16,sr*1.26,sr*1.34,0,-.006],[-.29*lg,sr*1.14,sr*1.2,0,-.002],[e,sr*1.12,sr*1.2,0,.002]];part(K,B,(u,v,x,y)=>{const o=lf(u,1-v,x,y,bot);if(v<.06)o[3]=-.35;if(wide&&v<.30&&y%4===0&&Math.abs(u-.5)<.34)o[3]=-.45;o[3]+=seam(u);return o},{seg:16})}
      if(p.tat&&p.tatPos===2&&s>0&&!pants)add(K,tube([[-.23,sr*.86+.003,sr*.94+.003,0,-.006],[-.13,sr*1.05+.003,sr*1.16+.003,0,-.01],[-.04,sr*1.02+.003,sr*1.08+.003]],{seg:8,t0:.2,t1:2.9,cap:0,vfit:true}),this.tatMat());
      const A=J['fo'+k]=grp(K,0,-shin,0),bare=p.shoes===2,sn=p.shoes===1;const fr=bare?[[-.064,.022,.026],[-.04,.032,.036],[.03,.036,.032],[.11,.043,.022,0,.010],[.155,.036,.017,0,.014],[.17,.018,.010,0,.016]]:[[-.076,.024,.026,0,.004],[-.060,.041,.042,0,.002],[.0,.044,.046,0,0],[.08,.050,.037,0,.008],[.150,.050,.030,0,.012],[.182,.036,.024,0,.014],[.190,.014,.012,0,.014]];
      const ft=tube(fr,{seg:12,vfit:true});ft.rotateX(PI/2);ft.translate(0,-.030,0);add(A,ft,bare?cel(tex(16,16,(u,v,x)=>[...skin,v>.85&&x%2?-.3:0]),SK):cel(tex(24,20,(u,v,x,y)=>{if(sn){if(v>.80)return[...WH,0];const a=Math.abs(u-0)<.1||u>.9;if(a&&v>.42&&v<.80)return y%2?[...WH,.1]:[...mul(sho,.7),0]}return[...sho,blot(x,y,4,.25)-(v>.74&&v<.79&&!sn?.4:0)]}),CL));
      if(!bare){const so=new THREE.CapsuleGeometry(.048,.155,3,10);so.rotateX(PI/2);so.scale(1.02,.36,1);so.translate(0,-.064,.057);add(A,so,plain(sn?WH:DK))}
      if(p.shoes===0)part(A,[[-.02,sr*.80+.012,sr*.92+.014],[.06,sr*.86+.012,sr*.94+.012],[.135,sr*.98+.016,sr*1.04+.017,0,-.003],[.165,sr*1.04+.018,sr*1.1+.019,0,-.004]].map(q=>wide?[q[0]*.6,...q.slice(1)]:q),(u,v,x,y)=>[...sho,v>.86?-.4:Math.abs(u-.5)<.07&&y%2?.4:blot(x,y,6,.25)],{seg:14});
      if(sn)part(A,[[-.01,sr*.74+.006,sr*.84+.006],[.05,sr*.72+.008,sr*.80+.008],[.10,sr*.78+.010,sr*.86+.010]],(u,v,x)=>[...WH,x%2?-.18:0],{seg:12})}
    if(p.bottom===2)part(J.hips,[[-.30*lg,hip*1.46,hipD*1.80],[-.17,hip*1.30,hipD*1.52],[-.04,hip*1.13,hipD*1.24],[.07,hip*1.03,hipD*1.10]],(u,v,x,y)=>[...bot,v<.05?-.35:Math.sin(u*PI*22)*(1-v)>.35?-.38:blot(x,y,3,.1)],{cap:0,seg:22});
    if(p.pack){const B=grp(J.spine,0,.25,-(cheD+.095+fat*.03+(open||hood?.015:0))),m=cel(tex(48,28,(u,v,x,y)=>[...pk,(Math.abs(v-.70)<.03?-.5:0)+blot(x,y,3,.2)]),CL);add(B,tube([[-.175,.110,.060],[-.13,.135,.082],[.08,.132,.082],[.16,.112,.068],[.195,.06,.04]],{seg:14,vfit:true,e:.62}),m);add(B,new THREE.BoxGeometry(.18,.12,.05).translate(0,-.085,-.085),m);for(const s of[1,-1])add(B,new THREE.BoxGeometry(.018,.18,.012).translate(s*.055,.05,-.086),plain(DK));const r=tube([[-.15,.042,.042],[.15,.042,.042]],{seg:12,vfit:true});r.rotateZ(PI/2);r.translate(0,.232,0);add(B,r,cel(tex(20,24,(u,v,x,y)=>[...mix(top,[90,80,70],.35),y%6===0?-.4:0]),CL));
      const zz=cheD*1.08+(open||hood?.018:.008)+(open?cheD*.07:0);for(const s of[1,-1])part(J.spine,[[.12,.016,.007,s*che*.70,zz*.93+bust*.3],[.30,.018,.007,s*che*.64,zz+bust*1.02],[.41,.018,.008,s*sh*.66,zz*.84+bust*.45],[.480,.018,.012,s*sh*.60,.022],[.487,.018,.012,s*sh*.58,-.03],[.45,.018,.008,s*sh*.58,-cheD*.98-.012]],(u,v)=>[...DK,0],{seg:8,cap:0})}
    fuse(this.root);this.root.scale.setScalar(sc);this.sc=sc}
  tatMat(){const p=this.p,c=hex(p.tatC);const m=cel(tex(16,16,(u,v,x,y)=>p.tat[(15-y)*16+x]==='1'?[...c,0]:[0,0,0,null]),{side:THREE.DoubleSide,sh:[.8,.7,.7],hi:0});m.cut=true;m.polygonOffset=true;m.polygonOffsetFactor=-2;return m}
  head(p,add,grp,{skin,hc,ht,DK,SK,CL,part,plain}){const H=this.J.head,F=face({...p,eyeHex:EYES[p.eye]},SKIN[p.skin],hc),S=F.S;this.paint=F.paint;add(H,F.geo,cel(F.T,SK));
    const e=lerp(.8,1.35,p.ears),em=cel(tex(6,8,(u,v,x,y)=>[...skin,x>0&&x<5&&y>1&&y<6?-.38:0]),SK);for(const s of[1,-1]){const g=new THREE.SphereGeometry(1,10,8),P=g.attributes.position,U=g.attributes.uv;for(let i=0;i<P.count;i++)U.setXY(i,clamp(P.getZ(i)*.49+.5,.01,.99),clamp(P.getY(i)*.49+.5,.01,.99));const q=add(H,g,em);q.scale.set(.0105,.027*e,.0185*e);q.position.set(s*(.0845+.002*e),.108,-.006);q.rotation.set(.12,s*.38,-s*.10)}
    const hm=cel(hairTex(hc,HAIR[p.streakC],p.streak),{sh:[.62,.52,.64],hi:.12,side:THREE.DoubleSide}),h=hairParts(p,S);for(const g of h.G)add(H,g,hm);
    if(h.tail){this.J.tail=grp(H,0,.205,-.100);for(const g of h.tail)add(this.J.tail,g,hm);const t=new THREE.TorusGeometry(.017,.009,6,10);add(this.J.tail,t,plain([176,44,44]))}
    const band=(y0,y1,o,f,m)=>{const g=[],n=28,P=[],U=[],I=[];for(let j=0;j<4;j++)for(let i=0;i<=n;i++){const t=(i/n*2-1)*Math.PI,y=lerp(y0,y1,j/3),q=S(t,y,0);P.push(q[0]*(1+o/.083),y,(q[2]+.004)*(1+o/.095)-.004);U.push(i/n,j/3)}for(let j=0;j<3;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i;I.push(a,a+1,a+n+2,a,a+n+2,a+n+1)}const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));G.setIndex(I);G.computeVertexNormals();return add(H,G,cel(tex(52,Math.max(3,(y1-y0)/.0095),f),{...CL,...m}))};
    if(p.hat===1){part(H,[[.158,.0955,.112,0,-.004],[.20,.0965,.113,0,-.005],[.245,.080,.094,0,-.007],[.274,.046,.055,0,-.008],[.284,.006,.006,0,-.008]],(u,v,x,y)=>[...ht,v<.1?-.4:Math.abs(((u*6)%1)-.5)>.46?-.4:0],{cap:0,seg:20});const b=add(H,tube([[0,.074,.082],[.010,.071,.078]],{seg:18,vfit:true}),plain(ht));b.position.set(0,.160,.098);b.rotation.x=.16}
    if(p.hat===2){const st=(u,v,x,y)=>[...((x+y)%3?[222,186,112]:[196,154,84]),v<.03?-.4:0];part(H,[[.168,.098,.114,0,-.004],[.235,.090,.104,0,-.004],[.272,.074,.086,0,-.004],[.282,.03,.034,0,-.004]],st,{cap:2,seg:20});add(H,tube([[.150,.215,.230],[.163,.16,.176],[.176,.098,.113]],{seg:24,vfit:true}),cel(tex(80,12,st),CL));part(H,[[.172,.1005,.1165,0,-.004],[.198,.0985,.114,0,-.004]],()=>[...ht,0],{cap:0,seg:20,sub:1})}
    if(p.hat===3){band(.150,.186,.021,(u,v,x,y)=>[...((x+y)%4===0?mix(ht,[250,244,230],.8):ht),y===0?-.3:0]);const k=add(H,new THREE.BoxGeometry(.034,.075,.012).translate(.022,.128,-.122),plain(ht));k.rotation.z=.25}
    if(p.hat===4){band(.160,.182,p.hair===0||p.hair===9?.006:.020,(u,v,x,y)=>[...ht,y===0?-.35:0]);for(const s of[1,-1]){const k=add(H,new THREE.BoxGeometry(.016,.085,.007).translate(s*.012,.125,-.124),plain(ht));k.rotation.z=s*.28}}
    if(p.glasses===3)void 0}
'''+s[j:]
# dispose y materiales
r("o.material.map?.dispose();","o.material.map?.dispose();")
# perro
i=s.index("    const fur=(a,b,s)=>");j=s.index("    const B=J.body=grp(r,0,.46,0)")
s=s[:i]+"""    const fur=(a,b,s)=>tex(26,26,(u,v,x,y)=>{const q=noise(x*.17+s*9,y*.17+s*4);return[...(q>.60?hex(b):hex(a)),blot(x,y,s,.16,.25)]}),L=(c,o)=>cel(c,{sh:[.72,.58,.60],hi:.2,...o}),F=L(fur('#c98d4e','#6b4226',2)),W=L(fur('#efe0c2','#efe0c2',3)),D=L(fur('#4a3020','#4a3020',4)),C=this.collar=L(fur('#c23f2e','#c23f2e',5)),K1=(c,l=0)=>L(tex(2,2,()=>[...hex(c),l]));
    const add=(p,g,m)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;p.add(q);return q},grp=(p,x,y,z)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
"""+s[j:]
import re
s=re.sub(r"L\(canvas\(2,2,g=>speck\(g,2,2,'(#\w+)',\.\d\)\)\)",r"K1('\1')",s)
s=re.sub(r"L\(canvas\(3,3,g=>\{.*?\}\)\)\)",r"K1('#1a110b')" ,s) if 0 else s
i=s.index("L(canvas(3,3,");j=s.index("const e=J['ear'",i);s=s[:i]+"K1('#1a110b'));"+s[j:]
r("outline(r);","r.traverse(o=>{if(o.isMesh)o.frustumCulled=true});fuse(r,false);")
open('src/character.js','w').write(s)
m=open('src/main.js').read()
a="R.toneMappingExposure=sky.ex*.6;";assert a in m;m=m.replace(a,a+"setLight(sky.dir||SKYU.uSunD.value,night,sky.sun.color,sky.ex);")
i=m.index("import");m=m[:i]+"import {setLight} from './cel.js';\n"+m[i:]
open('src/main.js','w').write(m)
u=open('src/ui.js').read();a="['l','pattern','Dibujo de la tela'],";assert a in u;u=u.replace(a,a+"['l','print','Estampa'],");open('src/ui.js','w').write(u)
f=open('tools/f.cjs').read();i=f.index("const D={jaw");j=f.index("for(const a of process.argv")
f=f[:i]+"""const D={};const LK={
melena:{skin:2,hair:10,hairC:0,top:0,topC:6,print:1,bottom:0,bottomC:8,shoes:1,shoesC:8,jaw:.3,eyeSize:.75,eye:5,lips:.6,chest:.65,hips:.65,shoulders:.35,brow:.35,pack:0},
gafas:{skin:1,hair:11,hairC:2,top:3,topC:9,innerC:6,bottom:0,bottomC:3,shoes:1,shoesC:7,jaw:.3,glasses:2,eyeSize:.7,eye:3,lips:.35,chest:.65,hips:.6,shoulders:.35,brow:.3,pack:0},
coleta:{skin:2,hair:5,hairC:2,top:5,topC:8,bottom:1,bottomC:1,shoes:1,shoesC:1,hat:4,hatC:1,jaw:.35,eyeSize:.7,eye:1,lips:.5,chest:.5,hips:.65,shoulders:.4,brow:.6,browTilt:.3,pack:0},
barba:{skin:1,hair:2,hairC:1,beard:4,top:1,topC:7,innerC:8,bottom:0,bottomC:4,shoes:0,shoesC:8,jaw:.7,eyeSize:.4,eye:7,brow:.8,shoulders:.7,weight:.55,pack:1,packC:4},
ancho:{skin:3,hair:1,hairC:0,top:0,topC:7,print:2,bottom:4,bottomC:8,shoes:1,shoesC:7,jaw:.5,eyeSize:.5,eye:7,brow:.4,pack:0},
afro:{skin:7,hair:7,hairC:0,jaw:.4,lips:.9,noseW:.8,eye:0,top:2,topC:2,bottom:2,bottomC:5,shoes:2,chest:.5,hips:.6,pack:0},
viejo:{skin:1,hair:9,hairC:8,beard:4,wrinkles:.9,top:4,topC:4,pattern:2,bottom:3,bottomC:7,shoes:0,glasses:1,weight:.8,pack:0},
moh:{skin:5,hair:6,hairC:10,beard:1,top:1,topC:8,innerC:1,scar:1,browTilt:.3,brow:.8,bottomC:3},
tren:{skin:8,hair:8,hairC:0,lips:.9,top:0,topC:11,pattern:1,jaw:.3,eyeSize:.7,bottom:1,bottomC:3,pack:0},
paja:{skin:3,hair:4,hairC:4,hat:2,top:3,topC:10,bottom:1,bottomC:6,shoes:2,jaw:.3,lips:.6,freckles:.6,pack:0},rizo:{skin:4,hair:3,hairC:1,beard:2,top:0,topC:3,print:3,hat:0,bottom:4,bottomC:7,pack:0},base:{}};
"""+f[j:]
f=f.replace("b={f:","b={F:[.35,3.5,-.62,1],B:[2.7,3.5,-.62,1],P:[1.57,3.5,-.62,1],f:")
open('tools/f.cjs','w').write(f)
