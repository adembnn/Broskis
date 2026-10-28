"""Tableau des critères a à f des 8 fonds (OUI / NON / NON MESURÉ, avec chiffres) : lit <dossier>/<cN>/mesures-<cN>.json (e et f, mesurés sur captures du moteur)
et <dossier>/criteres-manuels.json (a à d, jugés sur captures ouvertes à 100 % : {"c4": {"nom": "...", "reglage": "...", "a": "...", "b": "...", "c": "...", "d": "..."}}).
Usage : python -I tools/arenes/fond_tableau.py reports/arenes-v1/fond360/jeu > reports/arenes-v1/fond360/jeu/tableau-criteres.md"""
import sys, os, json
d = sys.argv[1]
man = json.load(open(os.path.join(d, 'criteres-manuels.json'), encoding='utf8'))
fr = lambda x, n=2: ('%.*f' % (n, x)).replace('.', ',')
print('# Critères des 8 fonds dans le moteur (832×384, tactile émulé, héros Knight, adversaire immobile, 4 caps)\n')
print('a. raccord · b. horizon sous la clôture · c. pas d\'étirement · d. net : jugés sur captures ouvertes à 100 % et sur le tour de 360° (`<cN>/tour-360.png`).')
print('e. fond plus calme et plus sombre que le sol : saturation HSV moyenne du fond ≤ celle du sol ET valeur du fond < valeur du sol (4 caps).')
print('f. contraste héros/fond ≥ 3:1 : rapport de luminance WCAG, moyenne du héros contre médiane du fond, pire des 4 caps, vision normale / protanopie / deutéranopie / tritanopie.\n')
print('| fond | réglage URL | a | b | c | d | e (saturation fond / sol · valeur fond / sol) | f (normal · protan · deutan · tritan) | part de l\'écran |')
print('|---|---|---|---|---|---|---|---|---|')
for tag in sorted(man):
    m = man[tag]; p = os.path.join(d, tag, f'mesures-{tag}.json')
    if not os.path.exists(p):
        print(f"| {tag} {m.get('nom','')} | {m.get('reglage','')} | {m.get('a','NON MESURÉ')} | {m.get('b','NON MESURÉ')} | {m.get('c','NON MESURÉ')} | {m.get('d','NON MESURÉ')} | NON MESURÉ | NON MESURÉ | |"); continue
    r = json.load(open(p)); s = r['synthese']; caps = [c for c in r['caps'] if 'fond' in c]
    sat_ok = all(c['fond']['sat_hsv_moy'] <= c['sol']['sat_hsv_moy'] for c in caps); val_ok = all(c['fond']['valeur_moy'] < c['sol']['valeur_moy'] for c in caps)
    e = ('OUI' if sat_ok and val_ok else 'NON') + f" : {fr(s['sat_fond_moy'],3)} / {fr(s['sat_sol_moy'],3)} · {fr(s['val_fond_moy'])} / {fr(s['val_sol_moy'])}" + ('' if sat_ok else ' (au moins un cap : saturation du fond > sol)')
    ct = {k: s['contraste_' + k]['mediane_min'] for k in ('normal', 'protan', 'deutan', 'tritan')}
    f = ('OUI' if all(v >= 3 for v in ct.values()) else 'NON') + ' : ' + ' · '.join(fr(ct[k]) for k in ('normal', 'protan', 'deutan', 'tritan'))
    print(f"| {tag} {m.get('nom','')} | {m.get('reglage','')} | {m.get('a','')} | {m.get('b','')} | {m.get('c','')} | {m.get('d','')} | {e} | {f} | {fr(s['part_ecran_fond_pct_moy'],1)} % |")
