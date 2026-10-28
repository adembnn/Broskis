#!/bin/sh
# Chaîne finale de la variante D : captures (réf, B, D avec héros vermillon) + mesures, perf D, autres maps (avant x2 / après x2), npm run verifier. Usage : sh tools/arenes/nuit-chaine-d.sh
cd "$(dirname "$0")/../.." || exit 1
N=reports/arenes-v1/nuit
for spec in "ref ref-v" "B B-v" "D D"; do
  set -- $spec; v=$1; d=$2; t=nuit$v; [ "$v" = ref ] && t=nuitRef
  ( node tools/arenes/nuit-captures.mjs --nuit "$v" --vermillon --mesure --passif --tailles 832x384,1600x900 --out "$N/$d" > "$N/$d.log" 2>&1
    python -I tools/arenes/nuit_mesures.py "$N/$d" "$t" --sortie "$N/$d/mesures-$v.json" > "$N/$d/synthese-$v.txt" 2>&1 ) &
done
wait
python -I tools/arenes/nuit_planche_d.py $N > $N/planche-d.log 2>&1
node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-D --url "http://localhost:5201/?fond=c4&nuit=D" > $N/perf-D.txt 2>&1
node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-ref2 --url "http://localhost:5201/?fond=c4" > $N/perf-ref2.txt 2>&1
git -C /c/Users/Adem/Broskis worktree add --detach /c/Users/Adem/Broskis-wt/ar-nuit-base 3bd7364 > /dev/null 2>&1
cmd //c "mklink /J C:\Users\Adem\Broskis-wt\ar-nuit-base\node_modules C:\Users\Adem\Broskis\node_modules" > /dev/null 2>&1
BASE=/c/Users/Adem/Broskis-wt/ar-nuit-base; ME=/c/Users/Adem/Broskis-wt/ar-nuit
for k in avant1 avant2; do ( cd $BASE && node tools/arenes/autres-maps.mjs --out $ME/$N/autres-maps-d/$k --port 5203 > /dev/null 2>&1 ); done
for k in apres1 apres2; do node tools/arenes/autres-maps.mjs --out $N/autres-maps-d/$k --port 5201 > /dev/null 2>&1; done
npm run verifier > $N/verifier-d.log 2>&1
echo "exit verifier=$?" >> $N/verifier-d.log
echo chaine-d-finie
