#!/bin/bash
# hoja de comparacion: tres escenas a la vez. tools/cine.sh "nombre tramo clima calidad auto seg barro" ... (vistas en $V)
cd .; V=${V:-"-3.6,1.0,-7.2,0.9,.75,0,34;-1.5,2.2,6.5,0,1,-8,60"}; S=/tmp/juegos; rm -f $S/a_.jpg; F=
for a in "$@";do timeout 118 node tools/plano.cjs $a "$V" & F="$F plano_${a%% *}.jpg"; done; wait; cd $S; montage $F -tile 1x -geometry +2+2 a_.jpg
