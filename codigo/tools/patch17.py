def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:110]); s=s.replace(a,b,1)
    open(p,'w').write(s)
sub('src/character.js',[
("sy=d>0?.066:.046,e=Math.exp(-(d*d)/(2*sy*sy)),a=Math.exp(-((x-cx)**2)/(2*sx*sx)),b=Math.exp(-((x+cx)**2)/(2*sx*sx));h=e*Math.min(1,Math.max(Math.max(a,b),(a+b)*(soft?.95:.80)))*clamp((z+.02)/.05)",
 "sy=d>0?.128:.080,dm=c=>{const r=((x-c)/(sx*1.75))**2+(d/sy)**2;return r<1?Math.pow(1-r,.85):0},a=dm(cx),b=dm(-cx);h=Math.min(1,Math.max(Math.max(a,b),(a+b)*(soft?.92:.78)))*clamp((z+.02)/.05)"),
("const bv=.082*","const bv=.070*"),
("const hc2=dress?top:bot,SF=","const tw=y=>lerp(hip*1.04,lerp(Math.max(wai,hip*.9),che,.25)*wf(0,.72),Math.pow(clamp((y-.03)/.12),1.25)),hc2=dress?top:bot,SF="),
("[.05,hip*(1-.20*wz),hipD*1.05,0,fat*.02],[.082,lerp(hip,wai,.3)*(1.05-.22*wz)","[.05,tw(.05)*.99,hipD*1.05,0,fat*.02],[.082,tw(.082)*.98"),
("[[.050,hip*1.03,hipD*1.09,0,fat*.022],[.084,lerp(hip,wai,.25)*1.08","[[.050,tw(.05)*1.03,hipD*1.09,0,fat*.022],[.084,tw(.084)*1.035"),
("y===.075?[y,hip*1.02,hipD*1.09]:","y===.075?[y,tw(y)*1.015,hipD*1.07]:y===.02?[y,hip*1.10,hipD*1.14]:"),
])
sub('src/motion.js',[("hy-=.012+a*.010-br*.0015","hy-=.0025+a*.0065-br*.001")])
