#!/bin/bash
cd .; node build.mjs >/dev/null
for l in "${@}"; do echo $l; done | xargs -P3 -I{} timeout 100 node tools/ab.cjs {}
cd /tmp/juegos; python3 hoja.py gg.jpg 3 640 $(for l in $@; do echo ab_${l}0; done)
