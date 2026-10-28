#!/bin/sh
# Itération 2 de la variante D : recapture D (héros vermillon, mesures), planches réf | D avant | D après, perf, npm run verifier. Usage : sh tools/arenes/nuit-fin-d2.sh
cd "$(dirname "$0")/../.." || exit 1
N=reports/arenes-v1/nuit
node tools/arenes/nuit-captures.mjs --nuit D --vermillon --mesure --passif --tailles 832x384,1600x900 --out $N/D > $N/D.log 2>&1
python -I tools/arenes/nuit_torse.py $N/D nuitD $N/D/mesures-D.json > $N/D/torse-D.txt 2>&1
python -I tools/arenes/nuit_mesures.py $N/D nuitD --sortie $N/D/mesures-D.json > $N/D/synthese-D.txt 2>&1
python -I tools/arenes/nuit_planche_d2.py $N > $N/planche-d2.log 2>&1
node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-D5 --url "http://localhost:5201/?fond=c4&nuit=D" > $N/perf-D.txt 2>&1
node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-D6 --url "http://localhost:5201/?fond=c4&nuit=D" > $N/perf-D-bis.txt 2>&1
npm run verifier > $N/verifier-d.log 2>&1
echo "exit verifier=$?" >> $N/verifier-d.log
echo fin-d2-finie
