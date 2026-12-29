# corre varios casos a la vez (4 como mucho): par.sh prueba caso caso ...
cd "$(dirname "$0")/.."; export NODE_PATH=$(npm root -g) T=${T:-/tmp/juegos/}; t=$1; shift
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "timeout 110 node tools/$t.cjs {} </dev/null >$T/o_{} 2>&1 || echo 'salida mala: {}' >>$T/o_{}"
for i in "$@"; do echo "== $i"; tail -n ${N:-14} $T/o_$i | cut -c1-900; done
