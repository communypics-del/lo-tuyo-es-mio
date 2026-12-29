# genera todos los autos: bash tools/autos.sh [ids]
cd "$(dirname "$0")/../blender";L=${*:-$(ls ../src/data/autos | sed 's/.auto//')};echo $L | tr ' ' '\n' | xargs -P4 -I{} sh -c 'python3 coche.py {} 2>&1 | tail -1'
