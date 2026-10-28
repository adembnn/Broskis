#!/bin/sh
# Chaîne finale de la passe de nuit : captures et mesures (4 variantes), perf (téléphone simulé), autres maps (avant/après), npm run verifier. Usage : sh tools/arenes/nuit-chaine.sh
cd "$(dirname "$0")/../.." || exit 1
N=reports/arenes-v1/nuit
sh tools/arenes/nuit-final.sh > $N/chaine-captures.log 2>&1
sh tools/arenes/nuit-perf.sh > $N/chaine-perf.log 2>&1
BASE=/c/Users/Adem/Broskis-wt/ar-nuit-base
( cd $BASE && node tools/arenes/autres-maps.mjs --out /c/Users/Adem/Broskis-wt/ar-nuit/$N/autres-maps/avant1 --port 5203 > /dev/null 2>&1 )
( cd $BASE && node tools/arenes/autres-maps.mjs --out /c/Users/Adem/Broskis-wt/ar-nuit/$N/autres-maps/avant2 --port 5203 > /dev/null 2>&1 )
node tools/arenes/autres-maps.mjs --out $N/autres-maps/apres --port 5201 > /dev/null 2>&1
npm run verifier > $N/verifier.log 2>&1
echo "exit verifier=$?" >> $N/verifier.log
echo chaine-finie
