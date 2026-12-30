"""horas de desarrollo: suma el tiempo activo del registro de trabajo (pausas de mas de 10 min no cuentan) desde que empezo el rally.
python3 tools/horas.py registro.jsonl -> src/data/horas.json"""
import sys,json,re,datetime as D
t=[];ini=None
for l in open(sys.argv[1],errors='ignore'):
    m=re.search(r'"timestamp":"([^"]+)"',l)
    if not m:continue
    x=D.datetime.fromisoformat(m[1].replace('Z','+00:00')).timestamp()
    if ini is None and '"type":"user"' in l and re.search('juego de rally',l):ini=x
    t.append(x)
t.sort();todo=sum(min(b-a,1e9) for a,b in zip(t,t[1:]) if b-a<600);r=[x for x in t if ini and x>=ini];h=sum(b-a for a,b in zip(r,r[1:]) if b-a<600)/3600
print('primer registro',D.datetime.utcfromtimestamp(t[0]),'inicio rally',ini and D.datetime.utcfromtimestamp(ini),'total h',round(todo/3600,1),'rally h',round(h,1),'ultimo',D.datetime.utcfromtimestamp(t[-1]))
json.dump({'h':round(h)},open('src/data/horas.json','w'))
