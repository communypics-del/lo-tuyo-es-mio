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
# tokens usados desde que empezo el rally, contando cada respuesta una sola vez, y cuanto valen a precio de lista
import glob,os
M={}
for f in [sys.argv[1]]+glob.glob(os.path.splitext(sys.argv[1])[0]+'/**/*.jsonl',recursive=True):
    for l in open(f,errors='ignore'):
        if '"usage"' not in l:continue
        try:d=json.loads(l)
        except ValueError:continue
        m=d.get('message');u=m.get('usage') if isinstance(m,dict) else None
        if not u or not m.get('id') or not d.get('timestamp') or not ini:continue
        if D.datetime.fromisoformat(d['timestamp'].replace('Z','+00:00')).timestamp()<ini:continue
        if m['id'] not in M or u.get('output_tokens',0)>=M[m['id']][1].get('output_tokens',0):M[m['id']]=(m.get('model') or '',u)
tk=us=0
for mo,u in M.values():
    P=(.1,.5,.01) if 'haiku' in mo else (4,20,.2) # dolares por millon: entrada, salida, lectura de cache. Escribir cache: 1,25 (5 min) o 2 (1 h) veces la entrada
    g=lambda k:u.get(k) or 0
    w=g('cache_creation_input_tokens');w1=(u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0
    tk+=g('input_tokens')+g('output_tokens')+g('cache_read_input_tokens')+w
    us+=(g('input_tokens')*P[0]+g('output_tokens')*P[1]+g('cache_read_input_tokens')*P[2]+w1*P[0]*2+(w-w1)*P[0]*1.25)/1e6
print('tokens',tk,'dolares',round(us,1))
json.dump({'h':round(h),'t':round(tk/1e6),'u':round(us/5)*5},open('src/data/horas.json','w'))
