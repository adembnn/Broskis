#!/bin/sh
# Rejoue tout le lot densite : stats sans economies (eco=0) puis rendus (AVANT sans economies, D1-D3 avec) puis mesures puis planche.
# Usage (depuis ce dossier) : sh pool_density_run.sh
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
"$B" -b --factory-startup --python pool_density.py -- tex > /dev/null 2>&1
for t in AVANT D1 D2 D3; do "$B" -b --factory-startup --python pool_density.py -- stats $t eco=0 > /dev/null 2>&1; done
"$B" -b --factory-startup --python pool_density.py -- render AVANT eco=0 2>&1 | grep -E "Error|Traceback"
"$B" -b --factory-startup --python pool_density.py -- stats AVANT eco=1 > /dev/null 2>&1
for t in D1 D2 D3; do "$B" -b --factory-startup --python pool_density.py -- render $t 2>&1 | grep -E "Error|Traceback"; done
python pool_density_mesures.py > /dev/null
python ../planches/monter-densite.py
echo FINI
