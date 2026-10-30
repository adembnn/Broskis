"""Compare l'etirement de la peau du Local Kid a celui du Knight, CLIP PAR CLIP (remplace le seuil fixe x1,6, qui flaggait aussi le Knight).
Usage : python tools/heros/compare-etirement.py reports/heros/etirement-localkid.json reports/heros/etirement-knight.json [--out table.txt]
Pour chaque clip : arete la plus etiree (max), p99 des etirements, arete la plus ecrasee (min) ; le Local Kid « passe » le clip s'il n'est pas pire que le Knight
(max et p99 au plus 10 % au-dessus, ecrasement min au plus 10 % en dessous : la mesure bouge de quelques % d'un maillage a l'autre). Les deux fichiers viennent de assets-src/heros/local-kid/check_localkid.py."""
import sys, json
a = json.load(open(sys.argv[1])); k = json.load(open(sys.argv[2]))
rows = []; ok = 0
for n in sorted(a):
    if n not in k: continue
    A, K = a[n], k[n]
    p = A['max'] <= K['max'] * 1.10 and A['p99'] <= K['p99'] * 1.10 and A['min'] >= K['min'] * 0.90
    ok += p
    rows.append(f"{n:26s} max {A['max']:5.2f} / {K['max']:5.2f}   p99 {A['p99']:5.2f} / {K['p99']:5.2f}   min {A['min']:5.2f} / {K['min']:5.2f}   {'ok' if p else 'PIRE'}")
hdr = f"Etirement des aretes, Local Kid / Knight, clip par clip ({len(rows)} clips ; ok = pas pire que le Knight a 10 % pres)"
out = [hdr, f"{'clip':26s} {'max LK/Knight':>18s}   {'p99 LK/Knight':>18s}   {'min LK/Knight':>18s}"] + rows + [f"\nclips au moins aussi bons que le Knight : {ok} / {len(rows)}"]
print('\n'.join(out))
if '--out' in sys.argv: open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf8').write('\n'.join(out) + '\n')
