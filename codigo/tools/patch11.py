import re
def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:100]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('src/head.js',[
("const paint=(open=1)=>{","const paint=(open=1,mood=0)=>{"),
("tl=(p.browTilt-.5)*3.4;","tl=(p.browTilt-.5)*3.4+[0,.3,-3.2,0,3,-2.6,-2.4][mood],up=mood===3?2:mood===1?1:mood===2||mood===5?-1:0;"),
("put(X(i),by+j+Math.round(tl*(.5-f))","put(X(i),by+j+up+Math.round(tl*(.5-f))"),
("if(p.lips<=.3)for(let i=-1;i<1;i++)put(cx+i,MY-2,dk);","if(p.lips<=.3)for(let i=-1;i<1;i++)put(cx+i,MY-2,dk);\n    const li=mix(lineC,lip,.25),te=[246,240,232],bg=p.beard===4||p.beard===3?hr:sk,cl=()=>{for(let i=-mw-1;i<=mw;i++)for(let j=-2;j<2;j++)put(cx+i,MY+j,bg)};if(mood===1){cl();for(let i=-mw;i<mw;i++){put(cx+i,MY-1,li);if(i>-mw&&i<mw-1)put(cx+i,MY-2,lip)}put(cx-mw-1,MY,li);put(cx+mw,MY,li)}if(mood===2||mood===4){cl();for(let i=-mw+1;i<mw-1;i++)put(cx+i,MY,li);put(cx-mw,MY-1,li);put(cx+mw-1,MY-1,li)}if(mood===3){cl();for(let j=-2;j<2;j++)for(let i=-1;i<1;i++)put(cx+i,MY+j,j===-2?lip:[70,22,30]);put(cx-2,MY,li);put(cx+1,MY,li);put(cx-2,MY-1,li);put(cx+1,MY-1,li)}if(mood===5||mood===6){cl();for(let i=-mw;i<mw;i++){put(cx+i,MY+1,li);put(cx+i,MY,te);put(cx+i,MY-1,li)}put(cx-mw-1,MY,li);put(cx+mw,MY,li)}"),
("for(let i=0;i<ew;i++)put(X(i),EY-1,lineC);put(X(ew),EY,lineC)}","for(let i=0;i<ew;i++)put(X(i),mood===6?EY-1+(i<ew/2?i:ew-1-i)-1:EY-1,lineC);put(X(ew),EY,lineC)}"),
("let tail=null;","let tail=null;const sway=[];const hang=(L,x,y,z,o)=>{if(!L.length)return;for(const g of L)g.translate(-x,-y,-z);sway.push({G:L,at:[x,y,z],rest:[0,-1,0],...o})};if(cur.length)hang(cur,0,.150,-.035,h===10?{len:.14,k:16,max:.16,drag:3,zmax:.05}:{len:.25,k:7,max:.42,drag:2.2,zmax:.04});if(h===8)for(const s of[1,-1])hang(G.splice(G.length-(s>0?16:16)).filter(Boolean),s*.090,.098,-.02,{len:.20,k:3.2,max:.75,drag:1.6});"),
("  return{G,tail}}","  return{G,tail,sway}}"),
("curtain=(n,a0,a1,len,o=.014,w=.030)=>{for(","cur=[],curtain=(n,a0,a1,len,o=.014,w=.030)=>{const n0=G.length;for("),
("(Math.cos(a)<0?.012:0)),w,.013,{k:.7,tip:.12})}};","(Math.cos(a)<0?.012:0)),w,.013,{k:.7,tip:.12})}cur.push(...G.splice(n0))};"),
])
# trenzas: las 16 ultimas son de s=-1, las anteriores de s=1
s=open('src/head.js').read();s=s.replace("for(const s of[1,-1])hang(G.splice(G.length-(s>0?16:16)).filter(Boolean)","for(const s of[-1,1])hang(G.splice(G.length-16)");open('src/head.js','w').write(s)
s=open('src/character.js').read()
i=s.index("  // st: {mode, speed, dt}");j=s.index("export class Dog")
s=s[:i]+"  // st: {mode, speed, vy, floor, slope, wind, mood, look}\n  update(dt,st){this.mo.update(dt,st)}\n}\n"+s[j:]
def r(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b)
r("import {face,shape","import {Motion} from './motion.js';\nimport {face,shape")
r("this.v={sp:0};this.build(p)}","this.sway=[];this.mo=new Motion(this);this.build(p)}")
r("const J=this.J={},DS=","const J=this.J={};this.sway=[];const mo=this.mo;mo.s.clear();mo.fk=-1;mo.blend=0;const DS=")
r("    J.hips=grp(this.root,0,hy,0);","    this.D={hip,hipD,wai,che,cheD,thigh,shin,foot,hood:p.top===5};J.hips=grp(this.root,0,hy,0);")
r("{cap:0,seg:22});\n    if(p.pack)","{cap:0,seg:22});\n    if(p.pack)")
r("if(p.bottom===2)part(J.hips,","if(p.bottom===2)part(J.skirt=grp(J.hips,0,0,0),")
r("(open||hood?.015:0))),m=","(open||hood?.015:0)));this.sway.push({g:B,rest:new THREE.Vector3(0,-1,0),len:.3,k:42,max:.14,drag:2});const m=")
r("if(h.tail){this.J.tail","for(const q of h.sway){const g=grp(H,...q.at);for(const a of q.G)add(g,a,hm);this.sway.push({g,rest:new THREE.Vector3(...q.rest),len:q.len,k:q.k,max:q.max,drag:q.drag,zmax:q.zmax})}\n    if(h.tail){this.J.tail")
r("add(this.J.tail,t,plain([176,44,44]))}","add(this.J.tail,t,plain([176,44,44]));this.sway.push({g:this.J.tail,rest:new THREE.Vector3(0,-1,-.34).normalize(),len:.2,k:4,max:1.0,drag:1.5,zmax:-.02})}")
r("pattern:0,print:0","mood:0,pattern:0,print:0");r("export const LISTS={","export const LISTS={mood:['Sereno','Sonrisa','Enojo','Sorpresa','Tristeza'],")
open('src/character.js','w').write(s)
sub('src/ui.js',[("['l','scar'","['l','mood','Gesto'],['l','scar'")])
sub('src/main.js',[
("step(dt){this.o.copy(this.p);if(driving)return;","step(dt){this.o.copy(this.p);if(driving||this.rag){inp.jump=false;return}"),
("inp.jump=false;const d={x:","if(inp.jump&&!this.ground&&!deep&&this.at>.1&&this.v.y>-9&&!busy&&state==='play'){tumble(V(this.v.x*1.35,this.v.y*.5+1.6,this.v.z*1.35),4);return}inp.jump=false;const d={x:"),
("this.air=1;A.sfx('jump')","this.air=1;A.sfx('jump');if(!S.hj){S.hj=1;toast('Toca Saltar otra vez en el aire para tirarte')}"),
("if(g&&this.v.y<=0){if(this.v.y<-6)","if(g&&this.v.y<=0){if(this.v.y<-2)this.lv=this.v.y;if(this.v.y<-12.5&&state==='play'&&!deep){const v=this.v.clone();v.y*=.35;tumble(v,2.5);shake=.12;A.sfx('chop');return}if(this.v.y<-6)"),
("function findAction(){if(driving||busy||","function findAction(){if(driving||busy||player.rag||"),
("player.step(1/60);world.step()","player.step(1/60);player.rag?.step(1/60,at);world.step()"),
("  else{r.position.copy(pp);","  else if(player.rag){const g=player.rag;g.apply(dt);const q=g.pos();player.p.set(q.x,Math.max(q.y-.25,at(q.x,q.z)-1.2),q.z);player.o.copy(player.p);pp.copy(player.p);if(g.t>1.5&&g.still||g.t>5.5)getUp()}\n  else{r.position.copy(pp);"),
("ch.update(dt,{mode:m,speed:player.sp,k:busy?(busy.t/.62)%1:0});","ch.update(dt,{mode:m,speed:player.sp,k:busy?(busy.t/.62)%1:0,vy:player.lv,floor:footY,slope:footS,wind:1.2+Math.sin(T*.7)+Math.sin(T*1.9)*.6,look:m==='idle'?lookAt():0,mood:m==='idle'&&S.dog&&near(pp,dog.pos.x,dog.pos.z)<3?1:undefined,pose:state==='create'?(edView==='Cara'||edView==='Pelo'||edView==='Tatuaje'?0:edP):undefined});"),
("async function edit(){","async function edit(){if(player.rag)getUp();"),
("player.tp(q.x,Math.max(q.y,at(q.x,q.z)+.1),q.z);const f=","const lv=truck.body.linvel(),jp=Math.hypot(lv.x,lv.z);player.tp(q.x,Math.max(q.y,at(q.x,q.z)+.1),q.z);if(jp>4.5&&state==='play'){const r=player.ch.root;r.position.copy(player.p);r.position.y+=.35;tumble(V(lv.x*.9+(q.x-truck.g.position.x)*1.2,1.8,lv.z*.9+(q.z-truck.g.position.z)*1.2),5)}const f="),
])
s=open('src/main.js').read();i=s.index("const near=(a,x,z)")
s=s[:i]+"""// ---------- cuerpo fisico: apoyo de los pies y caidas
const fray=new RAPIER.Ray({x:0,y:0,z:0},{x:0,y:-1,z:0});
const footY=(x,z)=>{const y=player.vis.y;fray.origin={x,y:y+.55,z};const h=world.castRay(fray,1.2,true,RAPIER.QueryFilterFlags.EXCLUDE_SENSORS,undefined,player.col);return h?y+.55-h.timeOfImpact:y};
const footS=(x,z,s,c)=>Math.abs(at(x,z)-player.vis.y)<.2?(at(x+s*.2,z+c*.2)-at(x-s*.2,z-c*.2))/.4:0;
const lookAt=()=>{if(!dog.d.root.visible||near(player.p,dog.pos.x,dog.pos.z)>7)return 0;let a=Math.atan2(dog.pos.x-player.p.x,dog.pos.z-player.p.z)-player.face;a=Math.atan2(Math.sin(a),Math.cos(a));return Math.abs(a)<1.7?clamp(a,-.8,.8):0};
function tumble(v,spin=3){if(player.rag)return;const a=Math.random()*6.28,h=Math.hypot(v.x,v.z)||1;player.rag=new Ragdoll(player.ch,world,RAPIER,v,{x:v.z/h*spin*.8+Math.cos(a)*.6,y:Math.random()*2-1,z:-v.x/h*spin*.8+Math.sin(a)*.6});player.col.setEnabled(false);player.v.set(0,0,0);player.sp=0;busy=null;inp.jump=false}
function getUp(){const g=player.rag;if(!g)return;const q=g.pos(),f=g.face();fray.origin={x:q.x,y:q.y+.3,z:q.z};const h=world.castRay(fray,3,true,RAPIER.QueryFilterFlags.EXCLUDE_SENSORS,0x0001fffd,player.col),wet=at(q.x,q.z)<-1.05,y=wet?-1.1:h?q.y+.3-h.timeOfImpact:at(q.x,q.z);g.end();player.rag=null;player.col.setEnabled(true);player.tp(q.x,Math.max(y,at(q.x,q.z))+.03,q.z);player.face=f;player.ground=true;player.at=0;if(!wet)act('getup',.8,.1,()=>{})}
"""+s[i:]
s=s.replace("let edView='Cuerpo';","let edView='Cuerpo';let edP=1;",1)
i=s.index("import");s=s[:i]+"import {Ragdoll} from './motion.js';\n"+s[i:]
s=s.replace("get player(){","get player(){") 
open('src/main.js','w').write(s)
