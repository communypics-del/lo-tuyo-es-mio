def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('src/face.js',[("a=noise(((sw%96)+96)%96*.42,y*.05),b=noise(sw*1.1+30,y*.11)","a=noise(((sw%96)+96)%96*.85+5,y*.045),b=noise(sw*.31+30,y*.05)")])
sub('src/pixel.js',[("v*(1+d*.22)","v*(1+d*.5)"),("1.22+d*.05,1.48+d*.02]","1.22-d*.07,1.48-d*.16]"),("i<5?f+d*.05:f","i<5?f+d*.07:f")])
sub('src/character.js',[("add(T,box(.02,.11,.085,s*(tr1*1.02),-.2,0),mBot)","add(T,box(.02,.11,.085,s*(tr1*1.0),-.2,0),mBot).rotation.z=-s*.09")])
