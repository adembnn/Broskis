#!/bin/sh
# Passe « B2 » : textures (Blender + signes + normalisation lisse), stats, rendus du D3 en palette B2, rendus piscine/, audit, mesures.
# Usage (depuis ce dossier) : sh pool_density_run4.sh        (le « avant » = commit ca19910 rendu a part, dans rendus-densite/D3_B1)
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
"$B" -b --factory-startup --python pool_density.py -- tex pal=B2 2>&1 | grep -E "Error|Traceback"
python -W ignore tex_cartoon_normalize.py 2>&1 | grep -E "^normalise"
"$B" -b --factory-startup --python pool_density.py -- stats D3 pal=B2 eco=0 > /dev/null 2>&1
"$B" -b --factory-startup --python pool_density.py -- render D3 pal=B2 2>&1 | grep -E "Error|Traceback"
"$B" -b --factory-startup --python pool_density.py -- piscine D3 pal=B2 2>&1 | grep -E "Error|Traceback"
python -W ignore piscine_gris.py
python -W ignore tex_cartoon_audit.py tout > /dev/null
python -W ignore pool_density_mesures.py D3_B1 D3 > /dev/null
echo FINI
