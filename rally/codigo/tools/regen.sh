#!/bin/bash
# regenera los autos (o los que se digan) y arma dist
cd ./blender;L="$@";[ -z "$L" ] && L=$(ls ../src/data/autos | sed 's/.auto//' | grep -v zonda)
echo $L | tr ' ' '\n' | timeout 110 xargs -P4 -I{} python3 coche.py {} 2>&1 | grep -iE "error|Trace" ; cd ..; node build.mjs | tail -1
