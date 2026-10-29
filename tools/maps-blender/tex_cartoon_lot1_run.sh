#!/bin/sh
# Lot 1 : feuilles B2 regenerees de zero (Blender), normalisees + gouttieres + cases redessinees + ciel reduit (python), puis audit et mesures. Usage (depuis ce dossier) : sh tex_cartoon_lot1_run.sh
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
R=../../reports/arenes-v1/assets-3d
"$B" -b --factory-startup --python pool_density.py -- tex pal=B2 2>&1 | grep -E "Error|Traceback"
python -W ignore tex_cartoon_normalize.py 2>&1 | grep -E "^normalise|lot 1|gouttieres|Error|Traceback"
python -W ignore tex_cartoon_audit.py apres 2>&1 | tail -8
python -W ignore tex_cartoon_gouttieres.py mesure tex-densite/_B1x $R/lot1-gouttieres-apres.txt | tail -1
echo FINI
