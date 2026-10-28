"""Résumé d'une ligne par réglage d'un balayage (dossiers b<chroma>_<intensite>) : python -I tools/arenes/fond_resume.py <dossier> <tag>"""
import sys, os, json, subprocess
d, tag = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
for b in sorted(os.listdir(d)):
    p = os.path.join(d, b)
    if not (os.path.isdir(p) and b.startswith('b')): continue
    out = subprocess.run([sys.executable, '-I', os.path.join(here, 'fond_mesures.py'), p, tag], capture_output=True, text=True).stdout
    try: r = json.loads(out)
    except Exception: print(b, 'ERREUR', out[:200]); continue
    s = r.get('synthese')
    if not s: print(b, 'fond invisible', [c.get('erreur') for c in r['caps']][:2]); continue
    ct = {n: s['contraste_' + n]['mediane_min'] for n in ('normal', 'protan', 'deutan', 'tritan') if 'contraste_' + n in s}
    print(b, 'part_fond %.1f%%' % s['part_ecran_fond_pct_moy'], 'sat fond/sol %.3f/%.3f' % (s['sat_fond_moy'], s['sat_sol_moy']), 'val fond/sol %.2f/%.2f' % (s['val_fond_moy'], s['val_sol_moy']), 'contraste mediane min', ct)
