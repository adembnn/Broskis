#!/bin/sh
# Ecrit les feuilles brutes (Blender), les normalise (python), puis audite : sh pool_density_tex.sh
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
"$B" -b --factory-startup --python pool_density.py -- tex 2>&1 | grep -E "Error|Traceback"
python tex_cartoon_normalize.py 2>&1 | grep -v -i warn | grep -v "import scipy" | cut -c1-1500
