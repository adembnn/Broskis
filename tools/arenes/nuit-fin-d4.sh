#!/bin/sh
# Itération 3 de D : recapture D (héros repeint, mesures) puis perf réf / D en alternance (3 fois) avec la charge CPU du PC avant chaque passage. Usage : sh tools/arenes/nuit-fin-d4.sh
cd "$(dirname "$0")/../.." || exit 1
N=reports/arenes-v1/nuit
cpu() { powershell -NoProfile -Command "\$r=@(); 1..4 | % { \$r += [int](Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average; Start-Sleep -Seconds 2 }; 'CPU % ' + (\$r -join ' ')"; }
node tools/arenes/nuit-captures.mjs --nuit D --vermillon --mesure --passif --tailles 832x384,1600x900 --out $N/D > $N/D.log 2>&1
python -I tools/arenes/nuit_torse.py $N/D nuitD $N/D/mesures-D.json > $N/D/torse-D.txt 2>&1
python -I tools/arenes/nuit_mesures.py $N/D nuitD --sortie $N/D/mesures-D.json > $N/D/synthese-D.txt 2>&1
: > $N/perf-alterne.log
for k in 1 2 3; do
  for v in ref D; do
    q="?fond=c4"; [ "$v" = D ] && q="?fond=c4&nuit=D"
    echo "== $v essai $k : $(cpu)" >> $N/perf-alterne.log
    node tools/perf/telephone.mjs --map pool --secs 40 --label nuit-$v-$k --url "http://localhost:5201/$q" > $N/perf-$v-i$k.txt 2>&1
    grep -E "i/s moyen|1 % bas|pire image|appels dessin|triangles p95|VERDICT" $N/perf-$v-i$k.txt | sed 's/│//g;s/  */ /g' >> $N/perf-alterne.log
  done
done
echo fin-d4-finie
