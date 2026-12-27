s=open('src/motion.js').read()
def r(a,b):
    global s
    assert a in s,a[:90]; s=s.replace(a,b,1)
r("this.jt=[];","this.jt=[];const L8=this.long=ch.p.top===8;")
r("q.setLimits(0,2.35)","q.setLimits(0,L8?.55:2.35)")
r("for(const k in this.pq)","if(L8){this.pq.thL=[-.10,0,.02];this.pq.thR=[-.02,0,-.02];this.pq.knL=[.12,0,0];this.pq.knR=[.2,0,0]}for(const k in this.pq)")
r("*(an>1.5?2.2:1)).clampLength(0,o.I*14)","*(an>1.5?2.2:1)*(this.long&&n[0]==='t'?2.6:1)).clampLength(0,o.I*(this.long&&n[0]==='t'?30:14))")
open('src/motion.js','w').write(s)
h=open('src/head.js').read();i=h.index("for(let i=0;i<17;i++){const a=1.12");j=h.index("\n",i)
h=h[:i]+"""const n0=G.length;for(let i=0;i<13;i++){const a=1.10+(i+.5)/13*(PI*2-2.20),w=i%2?1:-1,Z=Math.cos(a)<0?.010:0,q=(t,y,o)=>{const e=at(t,Math.max(.045,y),o);e.y=y;e.z-=y<.05?Z:0;return e},y=-.055-(i%3)*.014;lock(q(a,hat?.150:.175,.004),q(a+w*.10,.115,.050),q(a-w*.05,.045,.020),.034,.019,{k:.6,tip:.55});lock(q(a-w*.05,.062,.020),q(a+w*.16,.005,.046),q(a-w*.14,y,.030),.032,.017,{k:.45,tip:.08})}cur.push(...G.splice(n0))}"""+h[j:]
open('src/head.js','w').write(h)
