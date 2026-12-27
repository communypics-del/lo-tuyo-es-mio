p='src/character.js';s=open(p).read()
def r(a,b,n=None):
    global s
    assert a in s,a[:100]; s=s.replace(a,b) if n is None else s.replace(a,b,n)
r("import {clamp,lerp,damp,rng} from './util.js';","import {clamp,lerp,damp,rng,noise} from './util.js';\nimport {fabric,image,texture,skinRamp,pick,outline} from './pixel.js';\nimport {face,ear} from './face.js';")
# tubos suaves
a=s.index("export function tube(");b=s.index("const box=")
s=s[:a]+"""const cat=(a,b,c,d,t)=>.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t);
export function tube(R,{seg=12,us=1,vs=1,t0=-Math.PI,t1=Math.PI,cap=3,e=1,vfit=false,sub}={}){
  sub??=R.length>2&&e===1?3:1;const full=t1-t0>6.28;if(sub>1){seg=Math.max(seg,full?18:seg);const Q=[];for(let i=0;i<R.length-1;i++)for(let k=0;k<sub;k++){const t=k/sub,g=j=>R[clamp(j,0,R.length-1)];Q.push([0,1,2,3,4].map(c=>c===0?lerp(R[i][0],R[i+1][0],t):cat(g(i-1)[c]||0,g(i)[c]||0,g(i+1)[c]||0,g(i+2)[c]||0,t)))}Q.push(R[R.length-1]);R=Q}
  const p=[],uv=[],ix=[],y0=R[0][0],y1=R[R.length-1][0],pw=v=>Math.sign(v)*Math.abs(v)**e;
  const ring=(r,flat)=>{for(let j=0;j<=seg;j++){const u=j/seg,t=lerp(t0,t1,u);p.push(pw(Math.sin(t))*r[1]+(r[3]||0),r[0],pw(Math.cos(t))*r[2]+(r[4]||0));uv.push(u*us,flat??(vfit?(r[0]-y0)/(y1-y0):r[0]*vs))}};R.forEach(r=>ring(r));
  const W=seg+1;for(let i=0;i<R.length-1;i++)for(let j=0;j<seg;j++){const a=i*W+j,up=R[i+1][0]>=R[i][0];up?ix.push(a,a+1,a+W+1,a,a+W+1,a+W):ix.push(a,a+W+1,a+1,a,a+W,a+W+1)}
  const up=y1>=y0,C=(i,top)=>{const r=R[i],a0=p.length/3;ring(r,top?.985:.015);const c=p.length/3;p.push(r[3]||0,r[0],r[4]||0);uv.push(.5*us,top?.985:.015);for(let j=0;j<seg;j++){const a=a0+j;(top===up)?ix.push(a,a+1,c):ix.push(a+1,a,c)}};if(cap&1)C(0,false);if(cap&2)C(R.length-1,true);
  let g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);if(e!==1){g=g.toNonIndexed();g.computeVertexNormals();return g}g.computeVertexNormals();
  if(full){const n=g.attributes.normal;for(let i=0;i<R.length;i++){const a=i*W,b=a+seg,v=new THREE.Vector3(n.getX(a)+n.getX(b),n.getY(a)+n.getY(b),n.getZ(a)+n.getZ(b)).normalize();n.setXYZ(a,v.x,v.y,v.z);n.setXYZ(b,v.x,v.y,v.z)}}return g}
"""+s[b:]
r("if(o.isMesh){o.geometry.dispose()","if(o.isMesh&&!o.material.shared){o.geometry.dispose()")
# materiales de piel y tela
a=s.index("    const mSkin=L(");b=s.index("    this.mats={mSkin}")
s=s[:a]+"""    const SR=skinRamp(skin),D2={...DS,roughness:.9};
    const mSkin=L(texture(image(48,48,(x,y)=>pick(SR,.62+(noise(x*.17,y*.12)-.5)*.2+(noise(x*.9,y*.9)-.5)*.13,x,y,.8),(g,w,h)=>patchy(g,w,h))));
    const mNeck=L(texture(image(96,28,(x,y,u,v)=>pick(SR,.60-.36*Math.max(0,v-.45)-(Math.abs(u-.5)>.27?.12:0)+.09*Math.exp(-(((Math.abs(u-.5)-.11-v*.05)/.022)**2))-.12*Math.exp(-(((u-.5)/.03)**2+((v-.12)/.12)**2))+(noise(x*.8,y*.8)-.5)*.1,x,y,.9))));
    const T=(kind,c,pat,w,h,o)=>L(fabric(w,h,c,pat,kind,o),D2);
    const shirt=p.top===0||p.top===2||p.top===4,button=(g,w,h,R)=>{g.fillStyle=`rgb(${R[7]})`;for(let i=0;i<6;i++)g.fillRect(w/2|0,h*(.1+i*.15)|0,1,1)};
    const mTop=T('none',top,p.pattern,48,48),mTorso=T('torso',shirt?top:inn,shirt?p.pattern:0,168,84,{a:1.55,f:(u,v)=>(v>.925&&v<.95?-.26:v>=.95?.06:0)-(Math.abs(Math.abs(u-.5)-.25)<.035?.12:0)-.1*Math.max(0,.14-v)*7});
    const mCoat=T('coat',top,p.pattern,168,84,{a:1.55,hem:.035,top:0,f:(u,v)=>{const e=Math.min(u,1-u);let l=e<.012?-.3:e<.026?.16:e<.034?-.2:0;if(p.top===1){const x=(e-.075)/.075,y=(v-.12)/.2;if(x>0&&x<1&&y>0&&y<1&&(x<.09||x>.91||y<.08||y>.90||Math.abs(y-.74)<.045))l-=.26;if(Math.abs(v-.70)<.012&&e>.03&&e<.22)l-=.2}return l-(Math.abs(e-.24)<.03?.12:0)}});
    const mSleeve=T('sleeve',top,p.pattern,64,64,{a:1,hem:.05,top:0}),mCuff=T('sleeve',top,p.pattern,64,56,{a:1,hem:.09,top:0,seed:9}),mIn=T('none',inn,0,48,48),mBot=T('none',bot,0,48,48),mLeg=T('leg',bot,0,72,84,{a:1,f:u=>Math.abs(u-.25)<.012||Math.abs(u-.75)<.012?-.18:0}),mShin=T('shin',bot,0,64,76,{a:1,hem:.05,top:0});
    const mShoe=T('none',sho,0,40,40),mSole=T('none','#2b2420',0,8,8),mPack=T('none',CLOTH[p.packC],0,48,48,{f:(u,v,x,y)=>(x%16===0?-.2:0)}),mHat=T('none',CLOTH[p.hatC],p.hat===3?2:0,48,48),mDark=T('none','#2e2825',0,16,16);
    const F=face({...p,eyeHex:hex(EYES[p.eye])},skin,hc,HAIR[p.streakC]);const mHair=L(F.hairTex,{...DS,roughness:.62});
"""+s[b:]
# torso
r("add(J.spine,tube(tr(1.03),{us:3,vs:4}),tors);","add(J.spine,tube(tr(1.03),{vfit:true,seg:24}),mTorso);");r("const layered=p.top===1||p.top===3,tors=layered?mIn:mTop;","const layered=p.top===1||p.top===3;")
r("add(J.spine,tube(R,{us:3,vs:4,t0:g,t1:Math.PI*2-g,cap:0,seg:14}),mTop);add(J.spine,tube([[.485,.088,.082,0,-.012],[.55,.082,.075,0,-.018]],{t0:.55,t1:Math.PI*2-.55,cap:0}),mTop)}",
"add(J.spine,tube(R,{vfit:true,t0:g,t1:Math.PI*2-g,cap:0,seg:24}),mCoat);const o=p.top===1?.5:.62;add(J.spine,tube([[.478,.118,.106,0,-.006],[.515,.103,.094,0,-.010],[.553,.078,.074,0,-.014],[.556,.070,.066,0,-.014],[.50,.074,.07,0,-.012]],{us:2,vs:6,t0:o,t1:Math.PI*2-o,cap:0,seg:18}),mTop)}")
r("{seg:10,us:1,vs:3}),mSkin);\n    J.head","{seg:16,vfit:true}),mNeck);\n    J.head");r("[[-.03,.056+.012*mu+.01*w,.056],[.09,","[[-.03,.060+.012*mu+.01*w,.058],[.02,.053+.012*mu+.01*w,.053],[.09,")
r("this.head(p,add,grp,{mSkin,mHair,mHat,mDark,L,skin,hc,patchy})","this.head(p,add,grp,{F,mSkin,mHair,mHat,mDark,L})")
# mangas sin agujeros
r("add(S,tube(A,{seg:9,us:1,vs:3}),mSkin);\n","add(S,tube(sleeve?[[-.03,ar*.9,ar*.95],...A.slice(2)]:A,{seg:9,us:1,vs:3}),mSkin);\n")
r("if(sleeve===1)B[3]=[-.17,ar*1.28,ar*1.3];add(S,tube(B,{seg:9,us:2,vs:4}),mTop)}","if(sleeve===1)B[3]=[-.17,ar*1.28,ar*1.3];B.unshift([.052,ar*.3,ar*.34]);add(S,tube([...B].reverse(),{vfit:true}),mSleeve)}")
r("{seg:9,us:2,vs:4}),mTop);\n      const N","{vfit:true}),mCuff);\n      const N");r("add(F,tube(C.slice(0,p.top===3?2:4).map(","add(F,tube(C.slice(0,p.top===3?2:4).reverse().map(")
s=s.replace("const F=J['el'+k]=","const F=J['el'+k]=")
# piernas
r("add(T,tube(G.map(r=>[r[0],r[1]*1.08+.004,r[2]*1.06+.004]),{seg:10,us:2,vs:4}),mBot);add(T,box(.022,.13,.1,s*(tr1*1.02),-.2,0),mBot)}","add(T,tube(G.map(r=>[r[0],r[1]*1.08+.004,r[2]*1.06+.004]).reverse(),{vfit:true}),mLeg);add(T,box(.02,.11,.085,s*(tr1*1.02),-.2,0),mBot)}")
r("add(T,tube(G.slice(0,4).map(r=>[r[0],r[1]*1.13+.006,r[2]*1.12+.006]),{seg:10,us:2,vs:4}),mBot)","add(T,tube(G.slice(0,4).map(r=>[r[0],r[1]*1.13+.006,r[2]*1.12+.006]).reverse(),{vfit:true}),mLeg)")
r("r[2]*1.12+.007,0,r[4]||0]),{seg:9,us:2,vs:4}),mBot);","r[2]*1.12+.007,0,r[4]||0]).reverse(),{vfit:true}),mShin);")
r("    this.root.scale.setScalar(sc);this.sc=sc}","    outline(this.root);this.root.scale.setScalar(sc);this.sc=sc}")
# cabeza
a=s.index("  head(p,add,grp,");b=s.index("    // sombreros y gafas")
old=s[a:b]
s=s[:a]+"""  head(p,add,grp,{F,mSkin,mHair,mHat,mDark,L}){const H=this.J.head;this.paint=F.paint;const cn=lerp(-.004,.014,p.chin);
    add(H,F.geo,L(F.tex,{roughness:.74}));if(F.hair)add(H,F.hair,mHair);const eg=ear(F.SR),em=L(eg[1],{roughness:.74});
    for(const s of[1,-1]){const e=lerp(.82,1.4,p.ears),q=add(H,eg[0],em);q.scale.set(.0105,.0325*e,.0205*e);q.position.set(s*(.0845+.003*e),.121,-.006);q.rotation.set(.14,s*.38*e,s*-.12)}
    const h=p.hair,R0=rng(12),big=p.hat===1||p.hat===2;
    if(h===2&&!big)for(let i=0;i<26;i++){const a=i*2.4,r=i/26,y=.268-r*.075,c=Math.sin(.25+r*1.35),q=add(H,new THREE.ConeGeometry(.017,.05,5),mHair);q.position.set(Math.sin(a)*.09*c,y+.008,Math.cos(a)*.106*c-.004);q.rotation.set(Math.cos(a)*(.5+r)+(R0()-.5),0,-Math.sin(a)*(.5+r)+(R0()-.5))}
    if(h===4){add(H,tube([[-.17,.075,.022,0,-.108],[-.05,.102,.035,0,-.095],[.06,.103,.050,0,-.062],[.16,.095,.062,0,-.045]],{us:2,vs:4}),mHair);for(const s of[1,-1])add(H,tube([[-.1,.016,.03,s*.092,-.032],[.03,.018,.046,s*.097,-.018],[.165,.013,.05,s*.091,-.004]],{seg:8,us:1,vs:4}),mHair)}
    if(h===5){this.J.tail=grp(H,0,.19,-.108);add(this.J.tail,tube([[-.24,.008,.008,0,-.05],[-.15,.03,.026,0,-.056],[-.04,.034,.032,0,-.045],[.015,.018,.018,0,-.01]],{seg:8,us:1,vs:4}),mHair);add(H,box(.04,.04,.03,0,.19,-.108),mDark)}
    if(h===8)for(const s of[1,-1])for(let i=0;i<7;i++){const q=add(H,new THREE.IcosahedronGeometry(.021-i*.0012,1),mHair);q.position.set(s*(.092+i*.001),.075-i*.036,-.022+i*.008)}
"""+s[b:]
# sitio para la nueva frente
r("q.position.set(s*.034,.124,.102);","q.position.set(s*.034,.131,.107);");r("s*.082,.127,.045","s*.085,.131,.05");r("0,.127,.108","0,.134,.113");r(".034,.124,.099",".034,.131,.104");r("[[.13,.0855,.102],[.14,.0862,.103]]","[[.136,.0885,.105],[.146,.0892,.106]]")
r("[[.178,.092,.112,0,-.004],[.225,.088,.107,0,-.006]","[[.176,.098,.117,0,-.004],[.225,.094,.112,0,-.006]");r("[[.168,.09,.107,0,-.004],[.21,.088,.106,0,-.005]]","[[.166,.095,.112,0,-.004],[.19,.0955,.1125,0,-.004],[.216,.090,.107,0,-.005]]")
# el perro tambien lleva contorno
i=s.index("export class Dog");open(p,'w').write(s);print(s[i:i+3800])
