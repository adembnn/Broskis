"""Résumé du contraste torse (héros repeint en vermillon) / sol et / fond, aux 4 caps, à partir des mesures-*.json de nuit_mesures.py. Usage : python -I tools/arenes/nuit_torse.py <dossier> <tag> <fichier mesures.json>"""
import sys, json, subprocess, os
d, tag, out = sys.argv[1:4]
subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nuit_mesures.py'), d, tag, '--sortie', out], capture_output=True)
s = json.load(open(out)); res = {}
for nom in ('normal', 'protan', 'deutan', 'tritan'):
    sol = [c['contraste_torse_sol'][nom]['contraste_mediane'] for c in s['caps'] if isinstance(c.get('contraste_torse_sol'), dict)]
    fond = [c['contraste_torse_fond'][nom]['contraste_mediane'] for c in s['caps'] if isinstance(c.get('contraste_torse_fond'), dict) and nom in c['contraste_torse_fond']]
    L = [c['contraste_torse_sol'][nom]['torse_L'] for c in s['caps'] if isinstance(c.get('contraste_torse_sol'), dict)]
    res[nom] = dict(sol_min=min(sol), sol_moy=round(sum(sol) / len(sol), 2), fond_min=min(fond) if fond else None, torse_L=round(sum(L) / len(L), 3))
print(tag, json.dumps(res))
