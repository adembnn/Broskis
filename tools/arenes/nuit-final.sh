#!/bin/sh
# Captures finales : 4 variantes (ref, A, B, C) en parallèle, 832x384 et 1600x900, 4 caps, avec mesures. Usage : sh tools/arenes/nuit-final.sh
cd "$(dirname "$0")/../.." || exit 1
for v in ref A B C; do
  d=$v; [ "$v" = ref ] && d=ref
  ( node tools/arenes/nuit-captures.mjs --nuit "$v" --mesure --passif --tailles 832x384,1600x900 --out "reports/arenes-v1/nuit/$d" > "reports/arenes-v1/nuit/$d.log" 2>&1
    t=nuit$v; [ "$v" = ref ] && t=nuitRef
    python -I tools/arenes/nuit_mesures.py "reports/arenes-v1/nuit/$d" "$t" --sortie "reports/arenes-v1/nuit/$d/mesures-$v.json" > "reports/arenes-v1/nuit/$d/synthese-$v.txt" 2>&1 ) &
done
wait
echo fini
