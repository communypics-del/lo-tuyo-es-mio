"""Animales CC0 (Quaternius) -> src/data/fauna/*.ani   uso: python3 -I tools/fauna.py <carpeta glb>
Mirando a -z, parados en y=0, en metros. Suavizados una vez, con el color en cada punto."""
import bpy,sys,os,json,struct
import numpy as np
SRC=sys.argv[-1];O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/data/fauna/');os.makedirs(O,exist_ok=True)
# largo real del cuerpo en metros
A={'dairy-cow':('vaca',1.42),'farm-bull':('toro',1.5),'white-horse':('caballo',1.62),'deer-doe':('cierva',1.25),'red-fox':('zorro',.52),'woolly-sheep':('oveja',.88),'gray-wolf':('lobo',.80)}
for f,(n,alto) in A.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{SRC}/low-poly-{f}.glb')
    P=[];C=[];F=[];o0=0
    dg=bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        me=o.data;M=np.array(o.matrix_world);cols=[]
        for m in me.materials:
            b=m and m.node_tree and next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None);cols.append(tuple(b.inputs['Base Color'].default_value)[:3] if b else (.5,.5,.5))
        if n=='cierva':cols=[{'Main':(.30,.15,.06),'Main_Light':(.62,.50,.36),'Main_Dark':(.13,.07,.035),'Hooves':(.03,.02,.02),'Eye_Black':(.01,)*3}.get(m.name.split('.')[0],(.05,)*3) for m in me.materials]
        if n=='oveja':cols=[(.62,.56,.45) if 'White' in m.name else (.05,.04,.035) for m in me.materials]
        for p in me.polygons:
            c=cols[p.material_index] if cols else (.5,)*3
            for k in range(1,len(p.vertices)-1):F.append(([p.vertices[0]+o0,p.vertices[k]+o0,p.vertices[k+1]+o0],c))
        v=np.array([x.co[:] for x in me.vertices]);P.append((M[:3,:3]@v.T).T+M[:3,3]);o0+=len(v)
        print(n,o.name,len(v),len(me.polygons),[(m.name,tuple(round(x,2) for x in c)) for m,c in zip(me.materials,cols)])
    P=np.concatenate(P);print(n,'caja',P.min(0).round(2),P.max(0).round(2))
    # soldar
    q=np.round(P/ (np.ptp(P,0).max()*1e-4)).astype(int);u,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();P=P[ix]
    me=bpy.data.meshes.new(n);me.from_pydata(P.tolist(),[],[[int(inv[i]) for i in t] for t,_ in F if len({inv[i] for i in t})==3]);cc=[c for t,c in F if len({inv[i] for i in t})==3]
    at=me.color_attributes.new('c','FLOAT_COLOR','CORNER')
    for p,c in zip(me.polygons,cc):
        for l in p.loop_indices:at.data[l].color=(*c,1)
    o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
    for sub in(1,0):
        o.modifiers.clear();o.data.shade_smooth()
        if sub:s=o.modifiers.new('s','SUBSURF');s.levels=1;s.render_levels=1
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles()
        V=np.array([x.co[:] for x in m.vertices]);N=np.array([x.normal[:] for x in m.vertices]);col=np.zeros((len(V),3));cnt=np.zeros(len(V));ca=m.color_attributes['c'].data
        for l in m.loops:col[l.vertex_index]+=ca[l.index].color[:3];cnt[l.vertex_index]+=1
        col/=np.maximum(cnt,1)[:,None];I=np.array([t.vertices[:] for t in m.loop_triangles])
        V=V[:,[0,2,1]]*[1,1,-1];N=N[:,[0,2,1]]*[1,1,-1];V[:,1]-=V[:,1].min();k=alto/V[:,1].max();V*=k;V[:,[0,2]]-=(V[:,[0,2]].min(0)+V[:,[0,2]].max(0))/2
        esc=np.abs(V).max();h=json.dumps({'v':len(V),'i':int(I.size),'e':float(esc)}).encode();h+=b' '*(-len(h)%4)
        open(O+n+('' if sub else '_l')+'.ani','wb').write(struct.pack('<I',len(h))+h+np.round(V/esc*32767).astype('<i2').tobytes()+(np.round(N*127).astype('i1')).tobytes()+(np.clip(col,0,1)**.5*255).astype('u1').tobytes()+(b'\0'*(-(len(V)*12)%2))+I.astype('<u2').tobytes())
        print(n,len(V),len(I),os.path.getsize(O+n+('' if sub else '_l')+'.ani')//1024,'KB',V.min(0).round(2),V.max(0).round(2))
