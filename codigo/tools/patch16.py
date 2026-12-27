import re
s=open('src/character.js').read()
def r(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n) if n else s.replace(a,b)
r("    const flat=(c,k=.22","""    // volumen del pecho: se modela sobre cada capa del torso, asi la ropa sigue la misma forma
    const bv=.082*Math.max(0,p.chest-.38),chestUp=(q,soft=0)=>{if(bv<=0)return q;const g=q.geometry,P=g.attributes.position,n0=g.attributes.normal.clone(),cx=lerp(.060,.070,p.chest),sx=.047+.012*p.chest+soft*.3,H=[];for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i);let h=0;if(z>-.02){const d=y-.318,sy=d>0?.066:.046,e=Math.exp(-(d*d)/(2*sy*sy)),a=Math.exp(-((x-cx)**2)/(2*sx*sx)),b=Math.exp(-((x+cx)**2)/(2*sx*sx));h=e*Math.min(1,Math.max(Math.max(a,b),(a+b)*(soft?.95:.80)))*clamp((z+.02)/.05);P.setZ(i,z+bv*h);P.setX(i,x*(1+h*bv*1.1))}H.push(h)}g.computeVertexNormals();const n=g.attributes.normal;for(let i=0;i<P.count;i++)if(H[i]<.02)n.setXYZ(i,n0.getX(i),n0.getY(i),n0.getZ(i));return q};
    const flat=(c,k=.22""")
# envolver las capas del torso
def wrap(start,soft):
    global s
    i=s.index(start);j=i+start.index("part(");k=j+4;d=0
    while True:
        c=s[k]
        if c in"([{":d+=1
        elif c in")]}":
            d-=1
            if d==0:break
        k+=1
    s=s[:j]+"chestUp("+s[j:k+1]+","+soft+")"+s[k+1:]
wrap("if(bik)part(J.spine","0");wrap("else if(crop)part(J.spine","0");wrap("else if(tank){part(J.spine","0")
wrap("ez=open?0:hood?.018:big?.030:.012;part(J.spine","open?0:.02")
wrap(".slice(0,8);part(J.spine,R","0");wrap(":A.slice(0,8);part(J.spine,R","0")
s=s.replace("{seg:20}","{seg:30}").replace("t1:PI*2-g,cap:0,seg:22","t1:PI*2-g,cap:0,seg:30")
r("(p.hips>.5?.086:.05)","(p.hips>.5?.108:.05)");r(".020*Math.max(0,p.hips-.5)",".036*Math.max(0,p.hips-.5)");r("(p.hips>.5?.026:.012)","(p.hips>.5?.040:.012)")
r("rt:.075+.026*","rt:.075+.040*")
r("wf(ease,.60)","wf(ease,.72)");r("wf(ease,.34)","wf(ease,.42)");r("(1-.10*wz)","(1-.20*wz)")
r("cheD,thigh,shin","cheD:cheD+bv*.8,thigh,shin")
r("zz=cheD*1.08+","zz=cheD*1.08+bv*.75+")
r(".078+bust*.12",".078+bust*.12+bv*.10")
r("chest:q(.55,.85),waist:q(.65,.95),hips:q(.7,1)","chest:q(.68,1),waist:q(.78,1),hips:q(.75,1)")
open('src/character.js','w').write(s)
for fn in('tools/f.cjs','tools/n.cjs'):
    f=open(fn).read()
    for m,c,wa,h in(("m1",.8,.95,.85),("m2",1,1,1),("m3",.95,.95,1),("m4",.8,.95,.85),("m5",.95,.8,.85),("m6",.95,.9,.85),("m7",.85,.9,.9)):
        f=re.sub(r"(\n"+m+r":\{[^\n]*?chest:)[\d.]+,waist:[\d.]+,hips:[\d.]+",lambda q:q[1]+f"{c},waist:{wa},hips:{h}",f,1)
    open(fn,'w').write(f)
