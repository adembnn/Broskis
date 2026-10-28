#!/bin/sh
# Fin de l'itération 2 de D : captures 1600 de la référence (héros vermillon), planches, perf réf/D en alternance. Usage : sh tools/arenes/nuit-fin-d3.sh
cd "$(dirname "$0")/../.." || exit 1
N=reports/arenes-v1/nuit
node tools/arenes/nuit-captures.mjs --nuit ref --vermillon --passif --tailles 1600x900 --out $N/ref-v > $N/ref-v-1600.log 2>&1
python -I tools/arenes/nuit_planche_d2.py $N > $N/planche-d2.log 2>&1
for k in 1 2 3; do
  node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-ref-$k --url "http://localhost:5201/?fond=c4" > $N/perf-ref-r$k.txt 2>&1
  node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-D-$k --url "http://localhost:5201/?fond=c4&nuit=D" > $N/perf-D-r$k.txt 2>&1
done
echo fin-d3-finie
