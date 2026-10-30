#!/bin/sh
# Essai rapide : 832x384, 4 caps, mesures, les variantes données en argument (en parallèle). Usage : sh tools/arenes/nuit-essai.sh A B C
cd "$(dirname "$0")/../.." || exit 1
for v in "$@"; do
  ( node tools/arenes/nuit-captures.mjs --nuit "$v" --mesure --passif --tailles 832x384 --out "reports/arenes-v1/nuit/essai/$v" > /dev/null 2>&1; python -I tools/arenes/nuit_mesures.py "reports/arenes-v1/nuit/essai/$v" "nuit$v" --sortie "reports/arenes-v1/nuit/essai/$v/mesures.json" > "reports/arenes-v1/nuit/essai/$v/synthese.txt" ) &
done
wait
