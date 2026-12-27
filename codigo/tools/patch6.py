import re
def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('src/face.js',[
("*(a<.003?.75:1);",";"),
("l=.02+a*.62+b*.3-(1-v)*.06;","l=.44+(a-.5)*1.25+(b-.5)*.5-(1-v)*.06;"),
("pick(HR,.05+n*.45+n2*.22+(Y>.03?.06:-.06),x,y,.8)","pick(HR,.36+(n-.5)*1.15+(n2-.5)*.4+(Y>.03?.06:-.08),x,y,.7)"),
])
sub('src/pixel.js',[
("export const skinRamp=h=>mk(hex(h),[.27,.41,.56,.72,.87,1,1.22,1.48],.34,[255,232,186]);","export const skinRamp=h=>{const c=hex(h),d=clamp((130-c[1])/90);return mk(c.map(v=>v*(1+d*.22)),[.27,.41,.56,.72,.87,1,1.22+d*.05,1.48+d*.02].map((f,i)=>i<5?f+d*.05:f),.34-d*.1,[255,232-d*22,186-d*36])};"),
("const c=hex(h).map((v,i)=>v*.92+[12,8,6][i]);","const c=hex(h).map((v,i)=>v*.92+[14,10,8][i]),k=1+clamp((60-c[0])/40)*.9;"),
("[[1.45,22,14,8],[2.0,44,27,16]].map(([f,...a])=>c.map((v,i)=>Math.min(255,v*f+a[i])|0))","[[1.45,22,14,8],[2.0,44,29,18]].map(([f,...a])=>c.map((v,i)=>Math.min(255,v*f+a[i]*k)|0))"),
])
s=open('src/character.js').read()
a=s.index("B[0]=[.020,");b=s.index("add(S,tube([...B].reverse()");s=s[:a]+"B.splice(0,1,[.047,ar*.10,ar*.11],[.043,ar*.52,ar*.55],[.026,ar*.97,ar*1.0]);"+s[b:]
# tirantes: pintados sobre el torso
a=s.index("    if(p.top===2)add(J.spine,tube([[.452");b=s.index("\n",a);s=s[:a]+s[b+1:]
x="Math.max(0,.14-v)*7});";assert x in s
s=s.replace(x,"Math.max(0,.14-v)*7,after:p.top!==2?null:(g,w,h,R)=>{for(let y=0;y<h;y++)for(let x=0;x<w;x++){const u=(x+.5)/w,v=1-(y+.5)/h,f=Math.min(Math.abs(u-.5),Math.min(u,1-u)),st=Math.abs(f-.115)<.03,nk=f<.115?.765+f*f*4:.80-(f-.115)*.9,d=v-nk;if(d>0&&!(st&&v<.99)){g.fillStyle=`rgb(${pick(SR,.62+(noise(x*.2,y*.2)-.5)*.2-(d<.03?.2:0),x,y,.6)})`;g.fillRect(x,y,1,1)}else if(d>-.03&&!st||st&&Math.abs(f-.115)>.02&&d>0){g.fillStyle=`rgb(${R[3]})`;g.fillRect(x,y,1,1)}}}});")
# dedos redondeados
a="add(N,box(.017,.062-(i===3?.014:0)-(i===0?.006:0),.018,-s*.004,-.108,.031-i*.021),mSkin);";assert a in s
s=s.replace(a,"add(N,tube([[-.143+(i===3?.014:0)+(i===0?.006:0),.0055,.006,-s*.005,.031-i*.021],[-.134+(i===3?.014:0),.0085,.0095,-s*.005,.031-i*.021],[-.072,.0095,.0105,-s*.002,.030-i*.020]],{seg:7,sub:1,us:.3,vs:3}),mSkin);")
a="add(N,box(.018,.055,.02,-s*.012,-.055,.045),mSkin)";assert a in s
s=s.replace(a,"add(N,tube([[-.086,.006,.007,-s*.012,.047],[-.076,.0095,.0105,-s*.012,.047],[-.026,.0105,.012,-s*.010,.043]],{seg:7,sub:1,us:.3,vs:3}),mSkin)")
open('src/character.js','w').write(s)
