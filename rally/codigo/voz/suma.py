# junta grabaciones nuevas con las anteriores: suma.py viejo.bin viejo.json
import json,sys
D='src/data/';b=b'';J={}
for f,j in((sys.argv[1],sys.argv[2]),(D+'voz.bin',D+'voz.json')):
    q=json.load(open(j));B=open(f,'rb').read()
    for k,(o,n,s,t) in q.items():J[k]=[len(b),n,s,t];b+=B[o:o+n]
open(D+'voz.bin','wb').write(b);json.dump(J,open(D+'voz.json','w'),ensure_ascii=False,separators=(',',':'));print(len(J))
