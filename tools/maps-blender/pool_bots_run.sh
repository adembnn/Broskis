#!/bin/sh
# Rend les 3 options A / B / C des bots (voir pool_bots_abc.py), puis les mesures et la planche.
# Usage (depuis ce dossier) : sh pool_bots_run.sh
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
for o in A B C; do "$B" -b --factory-startup --python pool_bots_abc.py -- $o 2>&1 | grep -E "Traceback|Error|FINI"; done
python -I -W ignore pool_bots_mesures.py
python -I -W ignore pool_bots_planche.py
