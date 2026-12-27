def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:110]); s=s.replace(a,b,1)
    open(p,'w').write(s)
sub('src/character.js',[
("(p.hips>.5?.064:.05)","(p.hips>.5?.086:.05)"),("-.018*wz),","-.018*wz),") if False else ("k*wf(ease,.34)+ease","k*wf(ease,.46)+ease"),
("k*wf(ease,.20)+ease","k*wf(ease,.26)+ease"),
("sr=.047+.014*w+.009*mu,","fh=Math.max(0,p.hips-.5),sr=.047+.014*w+.009*mu+.010*fh,"),
("[-.13,sr*1.03,sr*1.14,0,-.01]","[-.13,sr*(1.06+.14*fh),sr*(1.16+.22*fh),0,-.010-.010*fh]"),
("[-.33*lg,t1*.80,t1*.86],[-thigh-.02,t1*.68,t1*.76]]","[-.33*lg,lerp(t1*.80,.056,ta),lerp(t1*.86,.062,ta)],[-thigh+.01,lerp(t1*.68,.050,ta),lerp(t1*.76,.054,ta)],[-thigh-.02,lerp(t1*.66,.047,ta),lerp(t1*.74,.050,ta)]]"),
("wide=b===4||cargo,","wide=b===4||cargo,ta=clamp((p.hips-.5)*2)*.8,"),
("wide?.55*i/4:0)*(1+(kk-1)*Math.min(1,.35+i*.3))+.003,","wide?Math.min(1,.62*i/4+ta*.3):0)*(1+(kk-1)*Math.min(1,.35+i*.3))+.003,"),
("wide?.55*i/4:0)*(1+","wide?Math.min(1,.62*i/4+ta*.3):0)*(1+"),
("X=y=>hip*(L?lerp(1.12,1.22,clamp(-y/.74)):1.13)","X=y=>hip*(L?lerp(1.15,1.24,clamp(-y/.74)):1.15)"),
("part(A,[[-.004,sr*.70,sr*.80],[.012,sr*.68,sr*.78]]","part(A,[[-.002,sr*.635,sr*.735],[.012,sr*.64,sr*.74]]"),
("if(p.hat===1){part(H,[[.158,.0955,.112,0,-.004],[.20,.0965,.113,0,-.005],[.245,.080,.094,0,-.007],[.274,.046,.055,0,-.008]","if(p.hat===1){part(H,[[.156,.0985,.115,0,-.004],[.20,.1000,.117,0,-.005],[.245,.086,.100,0,-.007],[.278,.052,.061,0,-.008]"),
("[[0,.074,.082],[.010,.071,.078]]","[[0,.076,.098],[.010,.073,.094]]"),("b.position.set(0,.160,.098);b.rotation.x=.16","b.position.set(0,.166,.108);b.rotation.x=.12"),
])
sub('src/head.js',[
("o=hat&&y>.15?.003:","o=hat&&y>.142?.002:"),
("if(hat)y0=.178;lock(at(t0,y0,hat?.004:.012),at(lerp(t0,t1,.5),lerp(y0,y1,.42),o+.012)","if(hat)y0=.166;lock(at(t0,y0,hat?.001:.012),at(lerp(t0,t1,.5),lerp(y0,y1,.42),hat?.010:o+.012)"),
("lock(at(a,.175,o*.5)","lock(at(a,hat?.150:.175,hat?.002:o*.5)"),
])
s=open('src/motion.js').read()
i=s.index("const w=smooth(-x0*1.1");j=s.index("g.a.needsUpdate=true}}",i)
s=s[:i]+"""const w=smooth(-x0,x0,x),r=lerp(K.rt,K.rk,clamp(-y/.42))*1.13+.014,e=smooth(.04,-.07,y),L=x>=0?v1:v2,ox=Math.abs(L.x)+r,X=Math.abs(x),W=D.hip*1.15,nx=X*lerp(1,Math.max(1,ox/W),e),d=nx-Math.abs(L.x),h=d<=0?r:Math.sqrt(Math.max(0,r*r-d*d)),zl=lerp(v2.z,v1.z,w),F=zl+h,G=zl-h;
        A[i]=Math.sign(x)*Math.min(nx,.6);A[i+2]=clamp(z>=0?Math.max(z,lerp(z,F,e)):Math.min(z,lerp(z,G,e)),-.62,.62)}"""+s[j:]
s=s.replace(".11+br*.012,7,.42","sp0+br*.012,7,.42").replace("-.11-br*.012,7,.42","-sp0-br*.012,7,.42").replace("const o=this.side||1,w=this.wl","const sp0=.11+Math.max(0,D.hip-.15)*2.2,o=this.side||1,w=this.wl")
open('src/motion.js','w').write(s)
