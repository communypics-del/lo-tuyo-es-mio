def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('src/cel.js',[("clamp(inverse(B)*c,0.,.96)","clamp(inverse(B)*c,0.,.80)")])
sub('src/head.js',[
("I.push(A,A+m+1,A+1,A+1,A+m+1,A+m+2)","I.push(A,A+1,A+m+1,A+1,A+m+2,A+m+1)"),
("mw=Math.round(lerp(1.5,3.4,p.lips))","mw=Math.round(lerp(2.1,3.4,p.lips))"),
("mix(lineC,lip,.25)","mix(mul(sk,[.46,.26,.26]),lip,.3)"),
("mix(ec,[255,255,255],.28)","mix(ec,ec[0]+ec[1]+ec[2]<170?[150,92,62]:[255,255,255],.30)"),
("bang(s*.5,s*1.02,.03,.022,.020);bang(s*.6,s*1.2,-.055,.026,.024)","bang(s*.7,s*1.16,.045,.020,.018);bang(s*.8,s*1.34,-.055,.025,.022)"),
("bang(s*.5,s*1.02,.055,.022,.018);bang(s*.6,s*1.22,.022,.026,.021)","bang(s*.7,s*1.14,.070,.020,.016);bang(s*.8,s*1.32,.020,.025,.020)"),
("const tex_","const tex_") if False else ("if(n>9)","if(n>9)") if False else ("k:.7,tip:.0","k:.7,tip:.12"),
])
sub('src/character.js',[
("Y=Math.round((v-.60)/TX*.56)","Y=y-Math.round(H*.63)"),("const prints=(u,v,x,y,W)=>","const prints=(u,v,x,y,W,H)=>"),("prints(u,v,x,y,Wt(k+.1))","prints(u,v,x,y,Math.round(x+.5<1?2:(x+.5)/u),Math.round((y+.5)/v))"),
("Y<-8||Y>6","Y<-11||Y>6"),("&&Y>-6?1:0","&&Y>-8?1:0"),
])
