import pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow.fs as fs,os,json,sys,time,shapely
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
u=urlparse(os.environ.get('HTTPS_PROXY') or os.environ['https_proxy']);px={'scheme':'http','host':u.hostname,'port':u.port}
if u.username:px.update(username=u.username,password=u.password)
S=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=px)
B=(-64.135,-31.010,-64.055,-30.945);R0='overturemaps-us-west-2/release/2026-12-16.0/'
th,ty=sys.argv[1].split('/');D=R0+f'theme={th}/type={ty}/'
F=[f.path for f in S.get_file_info(fs.FileSelector(D)) if f.size>0];t0=time.time();print(ty,len(F),flush=True)
def meta(p):
    for t in range(3):
        try:
            f=pq.ParquetFile(S.open_input_file(p));m=f.metadata;ix={m.row_group(0).column(c).path_in_schema:c for c in range(m.num_columns)};o=[]
            for g in range(m.num_row_groups):
                r=m.row_group(g);q=lambda n:r.column(ix[n]).statistics;a=q('bbox.xmin').min,q('bbox.ymin').min,q('bbox.xmax').max,q('bbox.ymax').max
                if a[0]<B[2] and a[2]>B[0] and a[1]<B[3] and a[3]>B[1]:o.append((p,g))
            return o
        except Exception as e:er=e
    print('mal',p[-30:],er);return[]
with ThreadPoolExecutor(16) as E:L=sum(E.map(meta,F),[])
print(ty,'grupos',len(L),round(time.time()-t0),flush=True)
def lee(x):
    f=pq.ParquetFile(S.open_input_file(x[0]));t=f.read_row_group(x[1],columns=[c for c in f.schema_arrow.names if c not in('sources','version')]);q=lambda n:pc.struct_field(t['bbox'],n)
    return t.filter(pc.and_(pc.and_(pc.greater(q('xmax'),B[0]),pc.less(q('xmin'),B[2])),pc.and_(pc.greater(q('ymax'),B[1]),pc.less(q('ymin'),B[3])))).to_pylist()
O=[]
with ThreadPoolExecutor(4) as E:
    for l in E.map(lee,L):
        for r in l:r['g']=shapely.geometry.mapping(shapely.from_wkb(r.pop('geometry')));r.pop('bbox',0);O.append(r)
json.dump(O,open(ty+'.json','w'),default=str,ensure_ascii=False);print(ty,len(O),round(time.time()-t0),'s')
