"""Audit « tout est cartoon » des textures du gymnase (python systeme : numpy, scipy, Pillow ; memes criteres et memes seuils que tex_cartoon_audit.py, qu'il importe).
  python gym3_audit.py      -> audite chaque case de gym3-tex/terrain.png (256 px), props.png (256 px) et chaque decalque de decals.png (rectangle du layout),
                               ecrit reports/arenes-v1/gymnase/audit-textures.txt, affiche les echecs. Les seuils NE SONT PAS modifies : une case qui echoue est a repeindre.
"""
import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tex_cartoon_audit as AU
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase'); os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(HERE, 'gym3-tex')

def main():
    lay = json.load(open(os.path.join(TEX, 'layout.json'))); res = {}
    for sh in ('terrain', 'props', 'decals'):
        arr = np.asarray(Image.open(os.path.join(TEX, sh + '.png')).convert('RGBA'), np.float32) / 255
        for name, (x, y, w, h) in lay[sh].items():
            if name == 'ink': continue
            res[f'{sh}/{name}'] = AU.audit_cell(arr[y:y + h, x:x + w], 1.0)
    n = {'PASS': 0, 'FAIL': 0, 'VIDE': 0}
    for v in res.values(): n[v['verdict']] += 1
    L = ['AUDIT « tout est cartoon » du gymnase (gym3_audit.py -> tex_cartoon_audit.audit_cell, seuils inchanges : <= 6 couleurs dominantes, grain <= 4 %, motifs >= 24 px sur 1024, encre >= 3 px, 2-3 tons)',
         f'{n["PASS"]} PASS / {n["FAIL"]} FAIL sur {len(res)} cases', '']
    for k, v in res.items():
        if 'colors95' in v: L.append(f'{k:28s} {v["verdict"]:5s} couleurs {v["colors95"]} grain {v["grain"]:.1f} motif {v["motif"]} encre {v["ink_share"]}%/{v["ink_w"]}px tons {v["tones"]}  ' + ', '.join(v['fails']))
        else: L.append(f'{k:28s} {v["verdict"]}')
    open(os.path.join(OUT, 'audit-textures.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:2]))
    for k, v in res.items():
        if v['verdict'] == 'FAIL': print(' FAIL', k, v['fails'])

main()
