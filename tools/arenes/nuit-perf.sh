#!/bin/sh
# Perf des variantes sur téléphone simulé (Galaxy A55) : serveur de DÉVELOPPEMENT sur le port 5201 (le paramètre ?nuit n'existe qu'en développement). Usage : sh tools/arenes/nuit-perf.sh
cd "$(dirname "$0")/../.." || exit 1
for v in ref A B C; do
  q="?fond=c4"; [ "$v" != ref ] && q="?fond=c4&nuit=$v"
  node tools/perf/telephone.mjs --map pool --secs 40 --label "nuit-$v" --url "http://localhost:5201/$q" > "reports/arenes-v1/nuit/perf-$v.txt" 2>&1
done
echo fini-perf
