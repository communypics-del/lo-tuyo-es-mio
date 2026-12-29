# voz/hace.sh MODELO.onnx NOTAS.json CARPETA_WHISPER
for p in 0 1 2;do OIDO=$3 TOMAS=6 PARTE=$p/3 python3 voz/hace.py $1 $2 >/tmp/voz_$p.txt 2>&1 & done;wait;JUNTA=3 python3 voz/hace.py $1 $2 2>/dev/null;grep -h '=>' /tmp/voz_?.txt|sort -n
