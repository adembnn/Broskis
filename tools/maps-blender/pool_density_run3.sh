#!/bin/sh
# Passe « D3 retravaille » : textures (Blender + normalisation), rendus de l'ancien D3 (new=0) et du nouveau, stats avant/apres economies, audit.
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
sh pool_density_tex.sh > /dev/null 2>&1
"$B" -b --factory-startup --python pool_density.py -- render D3 new=0 2>&1 | grep -E "Error|Traceback"
"$B" -b --factory-startup --python pool_density.py -- render D3 2>&1 | grep -E "Error|Traceback"
"$B" -b --factory-startup --python pool_density.py -- stats D3 new=0 eco=0 > /dev/null 2>&1
"$B" -b --factory-startup --python pool_density.py -- stats D3 eco=0 > /dev/null 2>&1
python tex_cartoon_audit.py tout > /dev/null 2>&1
echo FINI
