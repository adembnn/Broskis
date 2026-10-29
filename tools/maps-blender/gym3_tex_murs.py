"""Textures des murs du gymnase (lot E) : feuille murs.png (1024 x 1024, 3 cases de briques) + murs-layout.json, dans tools/maps-blender/gym3-tex/.
Fichier a part : il ne touche ni terrain.png ni layout.json (lot F). Lu par gym3_murs.py. Les surfaces de peinture unie des murs (creme, marine, acier, vert) sont celles de props.png.

Briques 3 fois plus grandes que celles de terrain.png : une case = un carreau de 2,4 m x 2,4 m (448 px de carreau + 32 px de gouttiere de chaque cote, soit 512 px par case de la feuille),
4 rangs de 0,6 m, briques de 1,2 m, joint de 24 px (encre 7 + mortier 10 + encre 7 = 12,8 cm). Les gouttieres reprennent le motif de l'autre cote du carreau : le filtrage et les mipmaps lisent
la bonne voisine, le motif se raccorde sans decalage d'un carreau a l'autre (la geometrie decoupe les murs sur les frontieres de carreau, UV de 0 a 1 exactement).
Lancer :   blender -b --factory-startup --python tools/maps-blender/gym3_tex_murs.py              (ecrit murs.png et murs-layout.json)
           python tools/maps-blender/gym3_tex_murs.py audit                                         (audit cartoon des 3 cases, python systeme ; memes seuils que gym3_audit.py, ecrit audit-murs.txt)
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from gym3_tex_base import *

SLOT = 512            # case de la feuille
GUT = 32              # gouttiere de chaque cote
TILE = SLOT - 2 * GUT # carreau : 448 px = 2,4 m
ROW = TILE // 4       # un rang : 112 px = 0,6 m
BRK = TILE // 2       # une brique : 224 px = 1,2 m
JOINT = 24            # joint total (px) : moitie de chaque cote d'une brique
INKW = 7              # encre (px)
SURFS = [('wall_yellow', '#F4C45C', '#F0B040'), ('wall_green', '#52B848', '#46A63F'), ('wall_blue', '#5AA8EA', '#74B8F0')]   # palette B2 de terrain.png : seul le module change

def brick_slot(base1, base2):
    c = newc(SLOT, SLOT, CREAM)
    g = JOINT // 2
    for r in range(-1, 5):
        off = (r % 2) * (BRK // 2)
        for k in range(-2, 4):
            x0 = GUT + k * BRK + off; y0 = GUT + r * ROW
            orect(c, x0 + g, y0 + g, x0 + BRK - g, y0 + ROW - g, C(base1) if (k + r) % 2 == 0 else C(base2), r=14, ink=INKW)
    return c.a[..., :3]

def make_sheet():
    sheet = np.zeros((1024, 1024, 4)); sheet[..., :3] = CREAM; sheet[..., 3] = 1
    lay = {'sheet': 'murs.png', 'size': 1024, 'tile_m': 2.4, 'tile_px': TILE, 'cells': {}}
    for i, (name, b1, b2) in enumerate(SURFS):
        x, y = (i % 2) * SLOT, (i // 2) * SLOT
        sheet[y:y + SLOT, x:x + SLOT, :3] = brick_slot(b1, b2); sheet[y:y + SLOT, x:x + SLOT, 3] = 1
        lay['cells'][name] = [x + GUT, y + GUT, TILE, TILE]        # rectangle du carreau (u, v de 0 a 1 = exactement un carreau)
    return sheet, lay

def main():
    sheet, lay = make_sheet()
    d = os.path.join(HERE, 'gym3-tex')
    save_png(os.path.join(d, 'murs.png'), sheet)
    with open(os.path.join(d, 'murs-layout.json'), 'w') as f: json.dump(lay, f, indent=1)
    print('gym3_tex_murs: ok', lay['cells'])

def audit():
    """Audit « tout est cartoon » des 3 cases (python systeme). Le carreau fait 448 px : scale = 448/256 ramene les seuils (24 px, 3 px d'encre...) a l'echelle des cases de 256 px de gym3_audit.py."""
    from PIL import Image
    import tex_cartoon_audit as AU
    lay = json.load(open(os.path.join(HERE, 'gym3-tex', 'murs-layout.json')))
    arr = np.asarray(Image.open(os.path.join(HERE, 'gym3-tex', 'murs.png')).convert('RGBA'), np.float32) / 255
    n = {'PASS': 0, 'FAIL': 0}; L = []
    for name, (x, y, w, h) in lay['cells'].items():
        v = AU.audit_cell(arr[y:y + h, x:x + w], w / 256.0); n[v['verdict']] += 1
        L.append(f'murs/{name:12s} {v["verdict"]:5s} couleurs {v["colors95"]} grain {v["grain"]:.1f} motif {v["motif"]} (carreau de {w} px, echelle {w/256:.2f}) encre {v["ink_share"]}%/{v["ink_w"]}px tons {v["tones"]}  ' + ', '.join(v['fails']))
    head = f'AUDIT cartoon des textures de murs (gym3_tex_murs.py audit -> tex_cartoon_audit.audit_cell, seuils inchanges) : {n["PASS"]} PASS / {n["FAIL"]} FAIL sur {len(lay["cells"])} cases'
    out = os.path.join(HERE, 'gym3-tex', 'audit-murs.txt'); open(out, 'w', encoding='utf8').write(head + '\n' + '\n'.join(L) + '\n')
    print(head); print('\n'.join(L))

if __name__ == '__main__':
    if 'audit' in sys.argv[1:]: audit()
    else: main()
