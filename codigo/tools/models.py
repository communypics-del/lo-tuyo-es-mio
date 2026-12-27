# Modelos hechos en Blender por codigo -> models/props.glb
import bpy,bmesh,math,random,os,sys
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=HERE+'/../models/tex/'
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; MATS={}
def mat(n):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.85
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+n.split('_')[0]+'.png'); t.interpolation='Closest'; nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if 'leaf' in n: nt.links.new(t.outputs[1],b.inputs['Alpha'])
    if n in('light',): nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1
    MATS[n]=m; return m
class Mesh:
    def __init__(s,name): s.name=name; s.bm=bmesh.new(); s.uv=s.bm.loops.layers.uv.new('UVMap'); s.mats=[]; s.fixed=set()
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,tmp,m,M=None,bevel=0,smooth=False):
        if bevel: bmesh.ops.bevel(tmp,geom=[e for e in tmp.edges if e.is_manifold and e.calc_face_angle(0)>.5],offset=bevel,segments=1,affect='EDGES',profile=.5)
        if M: tmp.transform(M)
        tmp.normal_update(); mi=s.mi(m); vm={v:s.bm.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            try: g=s.bm.faces.new([vm[v] for v in f.verts])
            except ValueError: continue
            g.material_index=mi; g.smooth=smooth; n=f.normal; ax=max(range(3),key=lambda i:abs(n[i]))
            for l in g.loops:
                c=l.vert.co; l[s.uv].uv={0:(c.y,c.z),1:(c.x,c.z),2:(c.x,c.y)}[ax]; l[s.uv].uv*=.5
        tmp.free()
    def box(s,m,c,d,bevel=0,rot=None):
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1); M=Matrix.Translation(c)@(rot.to_4x4() if rot else Matrix())@Matrix.Diagonal((*d,1))
        t.transform(Matrix.Diagonal((*d,1))); s.add(t,m,Matrix.Translation(c)@(rot.to_4x4() if rot else Matrix()),bevel)
    def cyl(s,m,a,b,r,r2=None,n=8,caps=True,smooth=False):
        a,b=Vector(a),Vector(b); d=b-a; t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=caps,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length)
        s.add(t,m,Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),smooth=smooth)
    def prism(s,m,pts,x0,x1,bevel=0,taper=None):
        # pts (y,z) de perfil
        t=bmesh.new(); f=lambda x,p:(x*(taper(p) if taper else 1),p[0],p[1])
        A=[t.verts.new(f(x0,p)) for p in pts]; B=[t.verts.new(f(x1,p)) for p in pts]; n=len(pts)
        t.faces.new(A); t.faces.new(B[::-1])
        for i in range(n): t.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])[::-1])
        bmesh.ops.recalc_face_normals(t,faces=t.faces); s.add(t,m,None,bevel)
    def quad(s,m,p,uv=((0,0),(1,0),(1,1),(0,1))):
        vs=[s.bm.verts.new(q) for q in p]; f=s.bm.faces.new(vs); f.material_index=s.mi(m); f.smooth=True
        for l,u in zip(f.loops,uv): l[s.uv].uv=u
    def loft(s,m,rings,closed=True,cap=False,vs=.5,us=None):
        rows=[[s.bm.verts.new(p) for p in r] for r in rings]; n=len(rings[0]); mi=s.mi(m); fs=[]
        for i in range(len(rows)-1):
            for j in range(n if closed else n-1):
                k=(j+1)%n; f=s.bm.faces.new((rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j])); f.material_index=mi; fs.append(f)
                U=us or 1; uv=((j/n*U,i*vs),((j+1)/n*U,i*vs),((j+1)/n*U,(i+1)*vs),(j/n*U,(i+1)*vs))
                for l,u in zip(f.loops,uv): l[s.uv].uv=u
        if cap:
            for r in(rows[0],rows[-1]):
                f=s.bm.faces.new(r); f.material_index=mi; fs.append(f)
                for l in f.loops:l[s.uv].uv=(l.vert.co.x*.5,l.vert.co.y*.5)
        return fs
    def done(s,ao=1.0,floor=True,sub=0,parent=None,loc=None):
        if sub: 
            es=[e for e in s.bm.edges if e.calc_length()>sub]
            for _ in range(3):
                es=[e for e in s.bm.edges if e.calc_length()>sub]
                if not es: break
                bmesh.ops.subdivide_edges(s.bm,edges=es,cuts=1,use_grid_fill=True)
        s.bm.normal_update(); bmesh.ops.triangulate(s.bm,faces=s.bm.faces)
        me=bpy.data.meshes.new(s.name); 
        tree=BVHTree.FromBMesh(s.bm); col=s.bm.loops.layers.float_color.new('Color'); cache={}
        for f in s.bm.faces:
            leaf='leaf' in s.mats[f.material_index]
            for l in f.loops:
                key=(l.vert.index,f.index) if not f.smooth else (l.vert.index,-1)
                p=l.vert.co; n=f.normal if not f.smooth else l.vert.normal
                q=(round(p.x,3),round(p.y,3),round(p.z,3),round(n.x,1),round(n.y,1),round(n.z,1))
                if q not in cache:
                    if leaf: a=1
                    else:
                        o=p+n*.012+(f.calc_center_median()-p)*.04; hit=0; K=20
                        rr=random.Random(hash(q))
                        for _ in range(K):
                            d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized()+n*1.01; d.normalize()
                            h=tree.ray_cast(o,d,1.1)
                            if h[0] is not None: hit+=1-h[3]/1.1*.6
                        a=1-ao*.85*hit/K
                    cache[q]=max(.25,a)
                a=cache[q]; l[col]=(a,a,a,1)
        s.bm.to_mesh(me); s.bm.free(); o=bpy.data.objects.new(s.name,me); S.collection.objects.link(o)
        for m in s.mats: me.materials.append(mat(m))
        me.color_attributes.active_color_index=0
        if parent:o.parent=parent
        if loc:o.location=loc
        print(s.name,len(me.polygons)); return o
rotx=lambda a:Matrix.Rotation(a,3,'X'); roty=lambda a:Matrix.Rotation(a,3,'Y'); rotz=lambda a:Matrix.Rotation(a,3,'Z')

# ---------- CHATA 4x4 (frente = -Y, suelo z=0 con ruedas r=.44) ----------
def arc(cy,cz,r,a0,a1,n=7): return [(cy+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
FW,RW=-1.5,1.38; WZ=.46
def chata():
    b=Mesh('chata_body'); P='paint'; W=.88
    # costados con pasos de rueda
    side=[(-2.2,.62)]+arc(FW,WZ+.04,.56,170,10)[::1]+[(FW+.62,.5)]+[(RW-.62,.5)]+arc(RW,WZ+.04,.56,170,10)+[(2.3,.62),(2.3,1.12),(.52,1.12),(-.72,1.12),(-2.12,1.04),(-2.24,.98)]
    for s in(-1,1): b.prism(P,side,s*W,s*(W-.07),.012)
    # frente, capo, tablero
    b.prism(P,[(-2.2,1.0),(-2.12,1.06),(-.78,1.15),(-.62,1.16),(-.62,1.08),(-2.1,.96)],-W+.02,W-.02,.012)
    b.prism(P,[(-2.0,1.05),(-1.9,1.1),(-.85,1.19),(-.8,1.14)],-.5,.5,.015)
    for x in(-.28,.28): b.box('black',(x,-1.15,1.175),(.24,.22,.02))
    b.box('black',(0,-2.19,.83),(1.5,.06,.34))
    for i in range(9): b.box('chrome',(-.4+i*.1,-2.225,.84),(.035,.04,.27))
    b.box('chrome',(0,-2.22,1.0),(1.62,.06,.04)); b.box('chrome',(0,-2.22,.68),(1.62,.05,.04))
    for x in(-.64,.64):
        b.cyl('chrome',(x,-2.2,.85),(x,-2.25,.85),.135,n=12); b.cyl('light',(x,-2.22,.85),(x,-2.262,.85),.105,n=12); b.box('orange',(x*1.27,-2.17,.86),(.07,.08,.14))
    # parachoques, malacate, defensa
    b.box('black',(0,-2.38,.6),(1.84,.2,.2),.03); b.box('metal',(0,-2.42,.74),(.5,.16,.12),.02); b.cyl('rope',(-.16,-2.44,.76),(.16,-2.44,.76),.07,n=8)
    for x in(-.42,.42): b.cyl('black',(x,-2.42,.66),(x,-2.36,1.06),.032,n=6)
    b.cyl('black',(-.42,-2.36,1.06),(.42,-2.36,1.06),.032,n=6); b.cyl('black',(-.42,-2.4,.86),(.42,-2.4,.86),.024,n=6)
    for x in(-.7,.7): b.cyl('orange',(x,-2.47,.54),(x,-2.5,.54),.05,n=6)
    # cabina
    tp=lambda p:1-(max(0,p[1]-1.12))*.2
    fr=[(-.72,1.12),(-.2,1.76),(-.13,1.8),(.5,1.8),(.56,1.76),(.6,1.12)]
    b.prism(P,[(-.2,1.75),(-.13,1.81),(.5,1.81),(.57,1.75)],-.86,.86,.015,taper=tp)
    def pil(p,q,w=.075):
        for s in(-1,1): b.prism(P,[(p[0],p[1]),(p[0]+w,p[1]),(q[0]+w,q[1]),(q[0],q[1])],s*.86,s*.8,0,taper=tp)
    pil((-.74,1.12),(-.22,1.76)); pil((.5,1.12),(.48,1.76),.09); pil((-.06,1.12),(-.02,1.76),.03) if False else None
    b.prism(P,[(.53,1.12),(.59,1.12),(.57,1.24),(.52,1.24)],-.86,.86,0,taper=tp)
    gl=lambda y,z,x:Vector((x*tp((y,z)),y,z))
    def pane(a,bb,c,d): b.quad('glass',[a,bb,c,d],((0,0),(.8,0),(.8,.4),(0,.4)))
    pane(gl(-.7,1.15,-.8),gl(-.7,1.15,.8),gl(-.2,1.76,.8),gl(-.2,1.76,-.8))
    pane(gl(.57,1.24,.8),gl(.57,1.24,-.8),gl(.55,1.76,-.8),gl(.55,1.76,.8))
    for s in(-1,1):
        q=[gl(-.66,1.13,s*.835),gl(.5,1.13,s*.835),gl(.48,1.76,s*.835),gl(-.17,1.76,s*.835)]; pane(*(q if s>0 else q[::-1]))
        # puerta: lineas y manija
        for y in(-.68,.5): b.box('black',(s*.882,y,.84),(.006,.022,.54))
        b.box('black',(s*.882,-.09,.565),(.006,1.18,.02)); b.box('chrome',(s*.9,.36,1.0),(.03,.15,.035)); b.box(P,(s*.885,-.09,.78),(.012,1.05,.05),0)
        b.box('black',(s*1.0,-.62,1.24),(.2,.09,.16),.02); b.box('chrome',(s*1.0,-.572,1.24),(.15,.01,.11))
        # estribo y aletas
        b.box('black',(s*.95,-.06,.42),(.16,1.5,.05),.012)
        for cy in(FW,RW):
            o=arc(cy,WZ+.04,.64,176,4,8); i=arc(cy,WZ+.04,.555,176,4,8)
            for k in range(8): b.prism('black',[o[k],o[k+1],i[k+1],i[k]],s*.84,s*1.0,0)
        b.box('black',(s*.86,RW+.72,.44),(.26,.02,.34))
        b.box('red',(s*.8,2.31,.92),(.13,.03,.2)); b.box('orange',(s*.8,2.312,.8),(.13,.03,.06))
    # interior
    b.box('black',(0,-.05,.56),(1.66,1.3,.06)); b.box('black',(0,-.62,1.0),(1.62,.24,.24),.03)
    for x in(-.4,.4): b.box('canvas',(x,.1,.72),(.6,.52,.2),.04); b.box('canvas',(x,.4,1.08),(.6,.14,.66),.04)
    b.cyl('black',(.4,-.5,1.08),(.4,-.34,1.16),.025,n=6)
    for k in range(10):
        a0,a1=k*.6283,(k+1)*.6283; c=Vector((.4,-.33,1.17)); r=.17; up=Vector((0,.45,.9)); 
        b.cyl('black',c+Vector((math.cos(a0)*r,0,0))+up*math.sin(a0)*r,c+Vector((math.cos(a1)*r,0,0))+up*math.sin(a1)*r,.018,n=5)
    # caja
    b.box('black',(0,1.42,.74),(1.64,1.76,.05)); b.box(P,(0,.6,.93),(1.7,.06,.42),.01); 
    b.box(P,(0,2.27,.92),(1.5,.07,.42),.012); b.box('black',(0,2.31,1.02),(.24,.02,.07))
    for i in range(7): b.box('metal',(-.66+i*.22,1.42,.775),(.05,1.7,.02))
    for s in(-1,1):
        b.box('black',(s*.83,1.42,1.14),(.12,1.76,.04),.01); b.box('black',(s*.62,RW,.88),(.34,1.0,.24),.03)
    # barra y portaequipajes con luces
    for s in(-1,1): b.cyl('black',(s*.76,.74,1.12),(s*.68,.74,1.86),.035,n=6); b.cyl('black',(s*.72,.74,1.5),(s*.78,1.5,1.14),.03,n=6)
    b.cyl('black',(-.68,.74,1.86),(.68,.74,1.86),.035,n=6)
    for x in(-.66,.66): b.cyl('black',(x,-.12,1.9),(x,.56,1.9),.02,n=5)
    for y in(-.12,.1,.33,.56): b.cyl('black',(-.66,y,1.9),(.66,y,1.9),.018,n=5)
    for x in(-.45,-.15,.15,.45): b.cyl('black',(x,-.1,1.97),(x,-.18,1.97),.075,n=8); b.cyl('light',(x,-.16,1.97),(x,-.19,1.97),.06,n=8)
    # bajos
    b.box('metal',(0,0,.42),(.7,4.1,.12)); 
    for y in(FW,RW): b.cyl('metal',(-.75,y,WZ),(.75,y,WZ),.06,n=6); b.cyl('metal',(0,y-.0001,WZ-.14),(0,y,WZ+.14),.15,n=8)
    b.box('black',(0,2.4,.56),(1.7,.14,.16),.02); b.box('chrome',(0,2.47,.57),(.4,.01,.12)); b.cyl('metal',(-.55,1.7,.38),(-.55,2.5,.38),.035,n=6)
    b.done(ao=.9,sub=.5)
    w=Mesh('chata_wheel'); r=.46
    prof=[(-.15,.27),(-.16,.40),(-.13,r-.02),(.13,r-.02),(.16,.40),(.15,.27)]; n=20
    w.loft('rubber',[[(x,math.cos(k/n*6.2832)*q,math.sin(k/n*6.2832)*q) for k in range(n)] for x,q in prof],vs=.12,us=2)
    for k in range(20):
        a=k/20*6.2832
        for sx in(-1,1): w.box('rubber',(sx*.085,math.cos(a+sx*.08)*(r-.01),math.sin(a+sx*.08)*(r-.01)),(.13,.075,.045),0,Matrix.Rotation(a-math.pi/2,3,'X'))
    for sx in(-1,1):
        w.cyl('metal',(sx*.06,0,0),(sx*.12,0,0),.275,n=16); 
        for k in range(6): a=k/6*6.2832; w.box('chrome',(sx*.128,math.cos(a)*.16,math.sin(a)*.16),(.03,.2,.07),0,Matrix.Rotation(a,3,'X'))
        w.cyl('chrome',(sx*.1,0,0),(sx*.165,0,0),.075,n=8)
        w.loft('chrome',[[(sx*x,math.cos(k/16*6.2832)*q,math.sin(k/16*6.2832)*q) for k in range(16)] for x,q in[(.1,.235),(.15,.25),(.15,.28)]],vs=.1)
    w.done(ao=.8,floor=False)
chata()

# ---------- BARCO NAUFRAGADO ----------
def wreck():
    b=Mesh('wreck'); L=20; NS=26; NP=9
    def sec(t):
        w=4.2*min(1,(1-(1-min(1,t*1.7))**2.2)) ; sh=2.2*(1-t)**2.5; return w,sh
    rows=[]
    for i in range(NS+1):
        t=i/NS; w,sh=sec(t); y=-L/2+t*L; ring=[]
        for j in range(NP*2+1):
            u=j/NP-1; a=abs(u); s=1 if u>=0 else -1
            z=(1-math.cos(a*math.pi/2))**.75*5.2; x=w*math.sin(a*math.pi/2)**.55*(.72+.28*a); z+=sh*a; yy=y-(a**1.5)*1.9*(1-t)**3
            ring.append(Vector((s*x,yy,z)))
        rows.append(ring)
    def keep(i,j):
        t=(i+.5)/NS; jag=.80+.17*noise.noise(Vector((j*.9,3.1,0)))+.05*math.sin(j*2.7)
        if t>jag: return False
        hx,hj=i-13,j-4
        return hx*hx+hj*hj*1.6>5.2
    m1,m2,m3=b.mi('hull'),b.mi('rust'),b.mi('whitehull')
    for off,inner in((0,0),(-.1,1)):
        V=[[b.bm.verts.new(p+Vector((-math.copysign(.1,p.x) if abs(p.x)>.2 else 0,0,.1))*inner) for p in r] for r in rows]
        for i in range(NS):
            for j in range(NP*2):
                if not keep(i,j): continue
                f=[V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]]
                try:g=b.bm.faces.new(f if inner else f[::-1])
                except ValueError: continue
                aj=abs(j+.5-NP)/NP; g.material_index=m2 if inner or aj<.42 else (m3 if aj>.86 else m1); g.smooth=False
                for l in g.loops: c=l.vert.co; l[b.uv].uv=(c.y*.5,c.z*.5)
    for i in range(2,NS-1,2):
        for s in(0,1):
            for j in range(1,NP):
                jj=j+(NP if s else 0)
                if keep(i,min(jj,NP*2-1)) or (i>19 and random.random()<.75):
                    p,q=rows[i][jj]*.965+Vector((0,rows[i][jj].y*.035,.12)),rows[i][jj+1 if jj<NP*2 else jj]*.965+Vector((0,rows[i][min(jj+1,NP*2)].y*.035,.12)); b.cyl('rust',p,q,.09,n=4)
    # cubierta
    for i in range(3,19):
        t=i/NS;w,sh=sec(t); y=-L/2+t*L
        if i in(9,10,11,12): 
            for s in(-1,1): b.box('darkwood',(s*(w*.98-.55),y+.38,4.75+sh*.8),(1.0,.76,.1))
            continue
        if i>16 and random.random()<.4: continue
        b.box('darkwood',(0,y+.38,4.75+sh*.8),(w*1.94,.76,.1))
    # caseta, chimenea, mastil, baranda
    b.box('whitehull',(0,2.2,6.0),(4.2,3.0,2.4),.06); b.box('darkwood',(0,2.2,7.26),(4.8,3.6,.14)); 
    for x in(-1.4,-.5,.5,1.4): b.box('glass',(x,.68,6.4),(.66,.06,.7)); b.box('rust',(x,.69,6.02),(.8,.06,.06))
    for s in(-1,1): 
        for y in(1.4,2.8): b.cyl('rust',(s*2.08,y,6.3),(s*2.16,y,6.3),.3,n=10); b.cyl('glass',(s*2.1,y,6.3),(s*2.18,y,6.3),.22,n=10)
    b.cyl('hull',(0,3.0,7.2),(.25,3.3,9.6),.62,.56,n=12); b.cyl('orange',(.17,3.2,8.8),(.2,3.24,9.15),.6,.59,n=12)
    b.cyl('darkwood',(0,-3.6,4.8),(.7,-3.2,13.2),.2,.1,n=8); b.cyl('darkwood',(-2.6,-3.6,10.4),(3.6,-3.0,10.9),.09,n=6)
    for a,bb in(((.7,-3.2,13),(0,-10.2,7)),((.7,-3.2,13),(-3.4,-2,5.2)),((.7,-3.2,13),(3.4,-2,5.2))): b.cyl('rope',a,bb,.025,n=3)
    for i in range(2,16):
        w,sh=sec(i/NS)
        for s in(-1,1):
            if random.random()<.8: j=NP*2 if s>0 else 0; p=rows[i][j]; q=rows[i+1][j]; b.cyl('whitehull',p,p+Vector((0,0,.9)),.035,n=4); b.cyl('whitehull',p+Vector((0,0,.9)),q+Vector((0,0,.9)),.03,n=4)
    for s in(-1,1): b.cyl('rust',(s*1.5,-9.6,4.8),(s*1.7,-9.75,4.8),.3,n=8)
    b.done(ao=.9)
wreck()

# ---------- MUELLE por tramos, FOGATA, CARPA, OBJETOS ----------
def dock():
    b=Mesh('dock'); 
    for i in range(13): b.box('driftwood',(random.uniform(-.04,.04),-1.86+i*.31,.0),(2.5+random.uniform(-.12,.12),.28,.08),.008,rotz(random.uniform(-.012,.012)))
    for x in(-.95,.95): b.box('wood',(x,0,-.12),(.16,4.0,.16))
    for x in(-1.15,1.15):
        for y in(-1.9,): b.cyl('bark',(x,y,-4.6),(x+random.uniform(-.05,.05),y,.62),.13,.115,n=8); b.cyl('rope',(x,y,.18),(x,y,.3),.145,n=8)
    b.cyl('wood',(-1.1,-1.9,-.9),(1.1,-1.9,-.3),.05,n=5); b.done(ao=.9)
    b=Mesh('dock_end')
    for i in range(13): b.box('driftwood',(random.uniform(-.05,.05),-1.86+i*.31,.0),(6+random.uniform(-.15,.15),.28,.08),.008)
    for x in(-2.7,-.95,.95,2.7): b.box('wood',(x,0,-.12),(.16,4.0,.16))
    for x in(-2.8,2.8):
        for y in(-1.8,1.8): b.cyl('bark',(x,y,-4.8),(x,y,.7),.14,.12,n=8); b.cyl('rope',(x,y,.2),(x,y,.34),.155,n=8)
    b.cyl('wood',(2.2,1.7,0),(2.2,1.7,2.5),.07,n=6); b.cyl('wood',(2.2,1.75,2.4),(1.6,1.75,2.4),.045,n=5); b.box('metal',(1.65,1.75,2.28),(.2,.2,.04)); b.box('light',(1.65,1.75,2.12),(.15,.15,.24)); b.box('metal',(1.65,1.75,1.98),(.2,.2,.04))
    b.cyl('wood',(-2.4,1.2,.05),(-2.4,1.2,.42),.3,.32,n=10); b.box('wood',(-1.6,-1.2,.32),(1.4,.4,.07),.01); 
    for x in(-2.15,-1.05): b.box('wood',(x,-1.2,.16),(.08,.36,.28))
    b.done(ao=.9)
dock()
def camp():
    b=Mesh('campfire')
    for k in range(9): a=k/9*6.28; t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=1,radius=.2); 
    for k in range(9):
        a=k/9*6.28; t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=1,radius=.17+random.random()*.05); b.add(t,'rock',Matrix.Translation((math.cos(a)*.68,math.sin(a)*.68,.06))@Matrix.Diagonal((1.1,.9,.8,1))@Matrix.Rotation(random.random()*3,4,'Z'))
    for k in range(6): a=k/6*6.28+.3; b.cyl('bark' if k%2 else 'fire',(math.cos(a)*.5,math.sin(a)*.5,.04),(math.cos(a+3.3)*.1,math.sin(a+3.3)*.1,.52),.075,.06,n=7)
    b.box('fire',(0,0,.02),(.9,.9,.04)); b.done(ao=1)
    b=Mesh('tent'); # refugio con vela
    for y in(-1.5,1.5):
        for s in(-1,1): b.cyl('bark',(s*1.6,y,0),(-s*.12,y*.96,2.25),.055,.045,n=6)
    b.cyl('bark',(0,-1.8,2.12),(0,1.8,2.12),.06,n=6)
    for s in(-1,1):
        N=7;M=7; g=[[Vector((s*(.02+1.62*j/M),-1.65+3.3*i/N,2.16-2.05*j/M-.22*math.sin(math.pi*i/N)*math.sin(math.pi*j/M)+.05*math.sin(i*3+j))) for j in range(M+1)] for i in range(N+1)]
        for side in(0,1):
            for i in range(N):
                for j in range(M):
                    if (i,j) in((N-1,M-1),(2,M-1)) : continue
                    q=[g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]]; q=[p+Vector((-s*.02*side,0,-.02*side)) for p in q]; b.quad('canvas',q if (s>0)==(side==0) else q[::-1],[(p.y*.5,p.z*.5+p.x*.2) for p in (q if (s>0)==(side==0) else q[::-1])])
    b.box('canvas',(0,.1,.07),(1.5,2.6,.1),.03); b.box('canvas',(0,1.1,.17),(.7,.4,.12),.05); b.done(ao=.9)
    b=Mesh('log'); b.cyl('bark',(-.95,0,.21),(.95,.04,.21),.21,.19,n=9); 
    for x in(-.955,.955): b.cyl('canvas',(x-.006,.02,.21),(x+.006,.02,.21),.175,n=9)
    b.done()
    b=Mesh('wood_item'); b.cyl('bark',(-.55,0,.1),(.55,.05,.12),.095,.08,n=7); b.cyl('bark',(.1,0,.14),(.32,.2,.28),.04,.02,n=5); b.done()
    b=Mesh('stone_item'); t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=1,radius=.22); b.add(t,'rock',Matrix.Translation((0,0,.12))@Matrix.Diagonal((1.1,.9,.75,1))); b.done()
    b=Mesh('crate'); b.box('wood',(0,0,.45),(.82,.82,.82)); 
    for s in(-1,1):
        for z in(.09,.81):
            b.box('darkwood',(s*.42,0,z),(.05,.9,.13)); b.box('darkwood',(0,s*.42,z),(.9,.05,.13))
        for q in(-1,1): b.box('darkwood',(s*.42,q*.39,.45),(.05,.13,.62)); b.box('darkwood',(q*.39,s*.42,.45),(.13,.05,.62))
    b.done()
    b=Mesh('barrel'); n=12; pr=[(0,.27),(.15,.31),(.45,.345),(.75,.31),(.9,.27)]
    b.loft('wood',[[(math.cos(k/n*6.2832)*r,math.sin(k/n*6.2832)*r,z) for k in range(n)] for z,r in pr],cap=True,vs=.2)
    for z,r in((.13,.315),(.3,.34),(.6,.34),(.77,.315)): b.loft('rust',[[(math.cos(k/n*6.2832)*r,math.sin(k/n*6.2832)*r,z+d) for k in range(n)] for d in(-.03,.03)],vs=.1)
    b.done()
    b=Mesh('coconut'); t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=1,radius=.15); b.add(t,'bark',Matrix.Translation((0,0,.14))); b.done()
    b=Mesh('chest'); b.box('wood',(0,0,.25),(.9,.55,.46),.01)
    n=6; b.loft('wood',[[(x,math.cos(k/n*math.pi)*.28,.48+math.sin(k/n*math.pi)*.24) for k in range(n+1)] for x in(-.45,.45)],closed=False,vs=.45)
    for x in(-.45,.45): b.prism('wood',[(math.cos(k/n*math.pi)*.28,.48+math.sin(k/n*math.pi)*.24) for k in range(n+1)],x-.01,x+.01)
    for x in(-.33,0,.33): b.box('rust',(x,-.285,.25),(.07,.02,.48)); b.loft('rust',[[(q,math.cos(k/n*math.pi)*.29,.48+math.sin(k/n*math.pi)*.25) for k in range(n+1)] for q in(x-.035,x+.035)],closed=False,vs=.1)
    b.box('chrome',(0,-.3,.46),(.14,.03,.16)); b.done()
    b=Mesh('sign'); b.cyl('bark',(0,.05,0),(0,.05,1.7),.07,n=6); b.box('driftwood',(0,-.03,1.35),(1.5,.07,.5),.01,roty(.04)); b.done()
    b=Mesh('rowboat'); rows=[]
    for i in range(11):
        t=i/10; w=.72*math.sin(math.pi*min(1,.12+t*.82))**.6; zb=.05+.35*abs(t-.5)**2*2; h=.62+.3*(t-.5)**2*2; rows.append([Vector((math.sin(u)*w*(1 if abs(u)>.01 else 1),-1.9+3.8*t,zb+(1-math.cos(u))*h)) for u in[(-1.45+2.9*j/8) for j in range(9)]])
    b.loft('driftwood',rows,closed=False,vs=.2); b.loft('wood',[[p+Vector((-p.x*.06,0,.04)) for p in r][::-1] for r in rows],closed=False,vs=.2)
    for y in(-.8,.3,1.1): b.box('wood',(0,y,.42),(1.2,.26,.05))
    b.done()
camp()
# ---------- VEGETACION Y ROCAS ----------
def palm(name,h,lean,seed):
    random.seed(seed); b=Mesh(name); n=8; rings=[]; K=10; top=None
    for i in range(K+1):
        t=i/K; r=.2*(1-t*.45)+(.12*(1-t)**8); c=Vector((lean*t*t*h*.5,0,h*t)); rings.append([c+Vector((math.cos(k/n*6.2832)*r,math.sin(k/n*6.2832)*r,0)) for k in range(n)]); top=c
    for f in b.loft('palmbark',rings,vs=h/K*.5,us=.6): f.smooth=True
    for k in range(3): a=k*2.1; t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=1,radius=.14); b.add(t,'bark',Matrix.Translation(top+Vector((math.cos(a)*.2,math.sin(a)*.2,-.16))))
    F=11
    for k in range(F):
        a=k/F*6.2832+random.uniform(-.2,.2); up=random.uniform(.25,.95) if k%2 else random.uniform(-.1,.35); L=random.uniform(2.5,3.2); d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-d.y,d.x,0)); prev=None; p=top.copy()+Vector((0,0,.05)); ang=up; SG=6
        for i in range(SG+1):
            t=i/SG; w=.62; cen=p.copy(); l=cen+sd*w-Vector((0,0,.26)); r=cen-sd*w-Vector((0,0,.26))
            if prev:
                pc,pl,pr=prev; t0=(i-1)/SG
                b.quad('palmleaf',[pc,cen,l,pl],((t0,.5),(t,.5),(t,1),(t0,1))); b.quad('palmleaf',[pr,r,cen,pc],((t0,0),(t,0),(t,.5),(t0,.5)))
            prev=(cen,l,r); p+=(d*math.cos(ang)+Vector((0,0,math.sin(ang))))*L/SG; ang-=.34
    b.done(ao=.6)
palm('palm_a',5.6,.38,1); palm('palm_b',7.2,.2,2); palm('palm_c',4.2,.62,3)
def pine(name,h,seed):
    random.seed(seed); b=Mesh(name); b.cyl('bark',(0,0,-.3),(0,0,h*.95),.22,.04,n=7); T=7
    for i in range(T):
        t=i/(T-1); z=h*(.2+.72*t); R=(1-t)**.85*h*.27+.35; n=8; off=random.random()
        for k in range(n):
            a0=(k+off)/n*6.2832; a1=(k+1.15+off)/n*6.2832; am=(a0+a1)/2; dr=R*.42+random.uniform(-.1,.1); q=lambda a,r,zz:Vector((math.cos(a)*r,math.sin(a)*r,zz))
            tp=Vector((0,0,z+R*.48)); b.quad('pineleaf',[q(a0,R*1.12,z-dr*.6),q(a1,R*1.12,z-dr*.6),tp+q(a1,.03,0),tp+q(a0,.03,0)],((0,0),(1,0),(.6,1),(.4,1)))
    b.done(ao=.6)
pine('pine_a',7,1); pine('pine_b',9.5,2)
def tree(name,h,R,seed):
    random.seed(seed); b=Mesh(name); n=8; b.cyl('bark',(0,0,-.3),(.1,0,h*.6),.32,.2,n=8)
    tips=[]
    for k in range(5): a=k*1.26+random.random()*.5; e=Vector((math.cos(a)*R*.55,math.sin(a)*R*.55,h*random.uniform(.72,.95))); b.cyl('bark',(.1,0,h*.55),e,.13,.05,n=5); tips.append(e)
    tips.append(Vector((0,0,h)))
    for e in tips:
        for k in range(9):
            c=e+Vector((random.gauss(0,.32),random.gauss(0,.32),random.gauss(0,.2)))*R*.75; s=random.uniform(.8,1.15)*R*.42; r=Matrix.Rotation(random.random()*6.28,3,'Z')@Matrix.Rotation(random.uniform(.3,1.5),3,'X')
            b.quad('jungleleaf',[c+r@Vector(v)*s for v in((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0))])
    b.done(ao=.6)
tree('tree_a',5.5,3,1); tree('tree_b',7.5,3.8,2)
random.seed(9)
b=Mesh('bush')
for k in range(12): a=random.random()*6.28; c=Vector((math.cos(a)*.35*random.random(),math.sin(a)*.35*random.random(),.45+random.random()*.2)); r=Matrix.Rotation(random.random()*6.28,3,'Z')@Matrix.Rotation(random.uniform(.6,1.57),3,'X'); b.quad('bushleaf',[c+r@Vector(v)*.6 for v in((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0))])
b.done()
for i,nm in enumerate(('rock_a','rock_b','rock_c')):
    b=Mesh(nm); t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=3,radius=1)
    for v in t.verts:
        d=v.co.normalized(); c=max((d.dot(Vector((math.sin(k*2.4+i),math.cos(k*3.1+i*2),math.sin(k*1.7+i*3))).normalized()) for k in range(11))); v.co=d*(.72/max(.55,c)+.12*noise.noise(d*2.5+Vector((i*7,0,0)))); v.co.z*=(.7,.95,1.3)[i]; v.co.x*=(1.3,1,.85)[i]
    bmesh.ops.dissolve_limit(t,angle_limit=.16,verts=t.verts,edges=t.edges); b.add(t,'rock',Matrix.Translation((0,0,.35))); b.done(sub=.7)
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/../models/props.blend')
bpy.ops.export_scene.gltf(filepath=HERE+'/../models/props.glb',export_image_format='NONE',export_vertex_color='NAME',export_vertex_color_name='Color',export_animations=False)
