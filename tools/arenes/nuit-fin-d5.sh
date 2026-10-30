#!/bin/sh
# Itération 4 de D : perf réf / D en alternance (3 fois, PC au repos, charge CPU relevée) PUIS captures D (Knight repeint, mesures) et D avec le vrai héros (worktree jetable sur le port 5204).
cd "$(dirname "$0")/../.." || exit 1
N=reports/arenes-v1/nuit
cpu() { powershell -NoProfile -Command "\$r=@(); 1..4 | % { \$r += [int](Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average; Start-Sleep -Seconds 2 }; 'CPU % ' + (\$r -join ' ')"; }
: > $N/perf-alterne4.log
for k in 1 2 3; do
  for v in ref D; do
    q="?fond=c4"; [ "$v" = D ] && q="?fond=c4&nuit=D"
    echo "== $v essai $k : $(cpu)" >> $N/perf-alterne4.log
    node tools/perf/telephone.mjs --map pool --secs 40 --label nuit4-$v-$k --url "http://localhost:5201/$q" > $N/perf4-$v-i$k.txt 2>&1
    grep -E "i/s moyen|1 % bas|pire image|appels dessin|triangles p95|liés|VERDICT|GPU" $N/perf4-$v-i$k.txt | sed 's/│//g;s/  */ /g' >> $N/perf-alterne4.log
  done
done
node tools/arenes/nuit-captures.mjs --nuit D --vermillon --mesure --passif --tailles 832x384,1600x900 --out $N/D > $N/D.log 2>&1
python -I tools/arenes/nuit_torse.py $N/D nuitD $N/D/mesures-D.json > $N/D/torse-D.txt 2>&1
python -I tools/arenes/nuit_mesures.py $N/D nuitD --sortie $N/D/mesures-D.json > $N/D/synthese-D.txt 2>&1
sh /c/Users/Adem/AppData/Local/Temp/sync-hero.sh
( cd /c/Users/Adem/Broskis-wt/ar-nuit-hero && node tools/arenes/nuit-captures.mjs --nuit D --passif --mesure --port 5204 --extra "&hero=localkid" --tailles 832x384,1600x900 --out $N/D-h > $N/D-h.log 2>&1
  python -I tools/arenes/nuit_mesures.py $N/D-h nuitD --sortie $N/D-h/mesures-D-h.json > /dev/null 2>&1
  python -I tools/arenes/nuit_torse.py $N/D-h nuitD $N/D-h/torse-D-h.json > $N/D-h/torse-D-h.txt 2>&1
  node tools/arenes/nuit-captures.mjs --nuit ref --passif --mesure --port 5204 --extra "&hero=localkid" --tailles 832x384,1600x900 --out $N/ref-h > $N/ref-h.log 2>&1 )
echo fin-d5-finie
