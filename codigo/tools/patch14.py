def sub(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:110]); s=s.replace(a,b,1)
    open(p,'w').write(s)
sub('src/character.js',[("wf(ease,.46)","wf(ease,.60)"),("wf(ease,.26)","wf(ease,.34)"),
("[.05,hip*1.0,hipD*1.05,0,fat*.02],[.082,lerp(hip,wai,.3)*1.05","[.05,hip*(1-.10*wz),hipD*1.05,0,fat*.02],[.082,lerp(hip,wai,.3)*(1.05-.22*wz)")])
sub('src/motion.js',[("const x0=J.thL.position.x;","const x0=J.thL.position.x,Y=this.sy=damp(this.sy??1,clamp(-Math.min(Q.L[2].y,Q.R[2].y)/(D.thigh+D.shin)*1.04,.38,1),14,this.dt||.016);"),
("const x=B[i],y=B[i+1],","const x=B[i],y=B[i+1]<0?B[i+1]*Y:B[i+1],"),("A[i]=Math.sign(x)*","A[i+1]=y;A[i]=Math.sign(x)*"),
("lerp(z,F,e)):Math.min(z,lerp(z,G,e)),-.62,.62)","lerp(z,F,e)):Math.min(z,lerp(z,G,e)),Math.min(z,0)-.30,Math.max(z,0)+.30)")])
s=open('tools/b.cjs').read();i=s.index("await load({});")
s=s[:i]+r'''await load({look:{name:'Prueba'},xp:0});await p.waitForTimeout(300);
const vis=await G(()=>!document.querySelector('#create').hidden);console.log('editor',vis);
const F=()=>G(()=>{for(let i=0;i<3;i++)__g.frame(1/60,false);const J=__g.player.ch;let n=0;J.root.traverse(o=>{if(o.isMesh){const a=o.geometry.attributes.position.array;for(const v of a)if(!isFinite(v))n++}});return n});
let bad=0;await p.click('#opts >> text=Ella');bad+=await F();await G(()=>{for(let i=0;i<90;i++)__g.frame(1/60,false);__g.frame(1/60,true)});await shot('u1');
await p.click('#tabs >> text=Ropa');let k=0;for(const n of['Playa','Aventurera','Campera y vestido','Gala','Remera grande','Cárdigan','Deportiva']){await p.click('#opts button:text-is("'+n+'")');bad+=await F();if(k++===2){await G(()=>{for(let i=0;i<90;i++)__g.frame(1/60,false);__g.frame(1/60,true)});await shot('u2')}}
const seen=new Set();for(let i=0;i<24;i++){await p.click('#crand');bad+=await F();seen.add(await G(()=>__g.player.ch.p.top+'/'+__g.player.ch.p.over+'/'+__g.player.ch.p.beard))}console.log('nan',bad,[...seen].join(' '));
await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
'''
open('tools/u.cjs','w').write(s)
