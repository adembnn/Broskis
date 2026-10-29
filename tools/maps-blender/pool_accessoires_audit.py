"""Audit cartoon de la feuille `acc` du lot 3 (python systeme : numpy, scipy, Pillow). Meme fonction et memes seuils que tex_cartoon_audit.py (importee, non modifiee) :
chaque patch de tex-acc/layout.json est une case (rectangle), audite a l'echelle 1.0 ; les patchs `solid` (16 px de large) sont audites sur leur rectangle reel.
Usage : python pool_accessoires_audit.py      -> imprime PASS/FAIL par patch et un total ; code de sortie 1 s'il y a un FAIL.
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tex_cartoon_audit as A

lay = json.load(open(os.path.join(HERE, 'tex-acc', 'layout.json')))
arr = A.load(os.path.join(HERE, 'tex-acc', 'acc.png'))
fails = 0; rows = []
for name, (x, y, w, h) in sorted(lay['cells'].items()):
    cell = arr[y:y + h, x:x + w]
    r = A.audit_cell(cell, 1.0)
    if r['verdict'] == 'FAIL': fails += 1
    rows.append((name, r))
for name, r in rows:
    print('%-5s %-52s %s' % (r['verdict'], name, ('couleurs %s grain %s motif %s encre %s%%/%spx tons %s ' % (r.get('colors95'), r.get('grain'), r.get('motif'), r.get('ink_share'), r.get('ink_w'), r.get('tones'))) + '; '.join(r['fails'])))
print('TOTAL acc : %d cases, %d PASS, %d FAIL' % (len(rows), sum(r['verdict'] == 'PASS' for _, r in rows), fails))
sys.exit(1 if fails else 0)
