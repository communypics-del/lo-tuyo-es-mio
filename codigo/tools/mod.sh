# rehace los modelos: bash tools/mod.sh [cuerpo] [ropa] [cosas]
cd ./blender; . /tmp/juegos/venv/bin/activate
for a in "$@"; do case $a in cuerpo) python cuerpo.py 2>&1 | grep -iE "error|line"; python exporta.py 2>&1 | grep -E "KB|rror";; ropa) python -c "import prendas,ropa;ropa.guardar()" 2>&1 | grep -E "KB|rror|line";; perro) python perro.py 2>&1 | grep -E "KB|rror|line";; cosas) python cosas.py 2>&1 | grep -E "KB|rror|line";; esac; done
