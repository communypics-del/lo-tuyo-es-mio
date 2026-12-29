# pruebas que manejan su propio navegador, de a cuatro
cd "$(dirname "$0")/.."; export NODE_PATH=$(npm root -g); T=/tmp/juegos
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "timeout 115 node tools/{}.cjs </dev/null >$T/v_{} 2>&1; echo \"{} salida \$? errores \$(grep -c ^ERR $T/v_{})\""
