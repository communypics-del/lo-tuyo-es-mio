#!/bin/bash
# tools/dt.sh hoja.jpg cols ancho "vistas" id...
cd .; O=$1;C=$2;A=$3;V=$4;shift 4;I=("$@");n=${#I[@]};q=$(((n+3)/4)); for((g=0;g<n;g+=q));do timeout 115 node tools/detalle.cjs "$V" ${I[@]:g:q} 2>&1 | grep -v "errores 0" & done;wait
python3 tools/hoja2.py $O $C $A $(for i in ${I[@]};do for v in $(echo $V | tr -d '@=;' | tr ',' ' ');do echo dt_${i}_$v.jpg;done;done)
