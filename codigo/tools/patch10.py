def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('src/cel.js',[("0.,.80)","0.,.93)"),("gl_FragColor=vec4(untone(q),1.);","gl_FragColor=vec4(untone(q),uA);"),("uniform float uHi,uEx,uG;","uniform float uHi,uEx,uG,uA;"),("uEx:{value:1},","uEx:{value:1},uA:{value:0},"),("setLight=(sun,night,col,ex)=>{","setLight=(sun,night,col,ex,post)=>{LV.uA.value=post?0:1;")])
sub('src/main.js',[("sky.sun.color,sky.ex);","sky.sun.color,sky.ex,gfx.post);")])
# el alfa 0 marca a los personajes: no producen resplandor
sub('src/fx.js',[("vec3 s(vec2 o){return texture2D(t,vUv+o*px).rgb;}';\n    this.pre=","vec3 s(vec2 o){return texture2D(t,vUv+o*px).rgb;}',TA='vec3 s(vec2 o){vec4 c=texture2D(t,vUv+o*px);return c.rgb*clamp(c.a,0.,1.);}';\n    this.pre=")])
s=open('src/fx.js').read();i=s.index("this.pre=shader(");s=s[:i]+s[i:].replace("${TAP}","${TA}",1);open('src/fx.js','w').write(s)
sub('src/head.js',[("bang(s*.10,s*.62,.168,.022,.015);bang(s*.16,s*.95,.135,.026,.017);","if(!hat){bang(s*.10,s*.62,.168,.022,.015);bang(s*.16,s*.95,.135,.026,.017)}"),("bang(s*.3,s*1.18,.085,.026,.018)","bang(s*(hat?1:.3),s*1.22,.070,.024,.018)")])
