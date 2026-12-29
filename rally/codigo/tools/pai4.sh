#!/bin/bash
# varias vistas a la vez y una hoja: tools/pai4.sh "tramo clima calidad s [bicho]" ...   (de a 4)
S=/tmp/juegos; cd .; L=(); i=0
for t in "$@"; do set -- $t; timeout 110 node tools/pai.cjs $t > $S/p4_$i.log 2>&1 & L+=("pai_$1_$2_$3_0.png"); i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
for((k=0;k<i;k++)); do grep -h '"c"\|errores [1-9]\|Error' $S/p4_$k.log | cut -c1-260; done
cd $S; python3 - "${L[@]}" <<'P'
import sys;from PIL import Image
L=sys.argv[1:];o=Image.new('RGB',(1600,450*((len(L)+1)//2)))
for i,n in enumerate(L):o.paste(Image.open(n).convert('RGB').resize((800,448)),(i%2*800,i//2*450))
o.save('h.jpg',quality=88)
P
