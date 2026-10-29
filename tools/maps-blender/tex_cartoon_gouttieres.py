"""Gouttieres entre cases des feuilles de textures (lot 1, lignes L1 et T4 de l'audit de la piscine).
Une « gouttiere » = la bande de bord d'une case dont chaque ligne (ou colonne) est une copie exacte de la ligne voisine vers l'interieur : tant que l'echantillonnage
(filtre lineaire, mipmaps) deborde de moins que cette bande, il ne ramasse que la couleur de la case elle-meme, jamais celle de la case voisine (= plus de traits clairs parasites).
Python systeme (numpy, Pillow). Usage :
  python tex_cartoon_gouttieres.py mesure [dossier_feuilles] [sortie.txt]   -> largeur de gouttiere par case et par cote (min sur les 4 cotes), contraste avec la case voisine
  python tex_cartoon_gouttieres.py appliquer                                 -> ecrit les gouttieres EN PLACE dans tex-densite/_B1x et density.png
Regle d'ecriture : cote par cote, si la gouttiere naturelle est deja >= GUT (4 px) on ne touche a rien (les joints blancs des carreaux du bassin restent) ;
sinon la bande de GUT px est remplacee par une copie de la ligne situee a GUT px du bord. Cases a transparence (decalques, grillage) : non touchees.
"""
import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); XDIR = os.path.join(HERE, 'tex-densite', '_B1x'); DENS = os.path.join(HERE, 'tex-densite')
GUT = 4; TOL = 2 / 255; MAXW = 32

def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
def save(p, a): Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(p)

def sheets(d=XDIR, dens=DENS):
    """(nom, chemin, rectangles dedoublonnes) des feuilles opaques. Les maisons (hsA-C) servent le decor lointain retire par le lot 4 : exclues."""
    out = []; lay = json.load(open(os.path.join(d, 'layout.json')))
    for sh in ('terrain', 'props', 'city'):
        seen = []; 
        for r in lay[sh].values():
            if list(r) not in seen: seen.append(list(r))
        out.append((sh, os.path.join(d, sh + '.png'), seen))
    out.append(('dd', os.path.join(d, 'dd.png'), [list(r) for r in json.load(open(os.path.join(d, 'dd.json'))).values()]))
    out.append(('density', os.path.join(dens, 'density.png'), [list(r) for r in json.load(open(os.path.join(dens, 'layout.json'))).values()]))
    return out

def band_width(c, side):
    """Largeur (px) de la bande de bord `side` (0 haut, 1 bas, 2 gauche, 3 droite) dont toutes les lignes copient la ligne w : le plus grand w <= MAXW tel que lignes 0..w-1 == ligne w."""
    a = c[..., :3]
    a = {0: a, 1: a[::-1], 2: a.transpose(1, 0, 2), 3: a[:, ::-1].transpose(1, 0, 2)}[side]
    w = 0
    while w < MAXW and w + 1 < a.shape[0] // 2 and np.abs(a[w] - a[w + 1]).max() <= TOL: w += 1
    return w            # nombre de lignes de bord identiques a leur voisine interieure (0 = la ligne de bord differe deja de la suivante)

def gutter(c):
    """Gouttiere = 1 + nombre de transitions nulles depuis le bord = largeur de la bande uniforme (px) ; mini sur 4 cotes."""
    return min(band_width(c, s) + 1 for s in range(4))

def seam(arr, x, y, w, h):
    """Ecart moyen (0..1) entre la bande de bord de la case et la bande de bord de la case voisine de l'autre cote du trait (4 cotes) : ce qui deborderait en cas de bavure."""
    H, W = arr.shape[:2]; d = []
    if x > 0: d.append(np.abs(arr[y:y + h, x] - arr[y:y + h, x - 1])[..., :3].mean())
    if x + w < W: d.append(np.abs(arr[y:y + h, x + w - 1] - arr[y:y + h, x + w])[..., :3].mean())
    if y > 0: d.append(np.abs(arr[y, x:x + w] - arr[y - 1, x:x + w])[..., :3].mean())
    if y + h < H: d.append(np.abs(arr[y + h - 1, x:x + w] - arr[y + h, x:x + w])[..., :3].mean())
    return float(np.mean(d)) if d else 0.0

def mesure(d=XDIR, dens=DENS, out=None):
    L = []; allg = []; allseam = []
    for nm, p, rects in sheets(d, dens):
        arr = load(p)
        for (x, y, w, h) in rects:
            c = arr[y:y + h, x:x + w]
            if c[..., 3].min() < 0.99: continue
            sides = [band_width(c, s) + 1 for s in range(4)]; g = min(sides); sm = seam(arr, x, y, w, h); allg.append(g); allseam.append(sm)
            L.append('%-8s %4d,%-4d gouttiere min %2d px (haut %2d bas %2d gauche %2d droite %2d)  ecart avec la case voisine %.3f' % (nm, x, y, g, *sides, sm))
    L.append('RESUME : %d cases ; gouttiere min %d px, mediane %d px, cases sous %d px : %d ; ecart moyen de bord avec la voisine %.3f' % (len(allg), min(allg), int(np.median(allg)), GUT, sum(1 for g in allg if g < GUT), np.mean(allseam)))
    txt = '\n'.join(L)
    if out: open(out, 'w', encoding='utf8').write(txt + '\n')
    return txt, allg

def appliquer(d=XDIR, dens=DENS):
    n = 0; changed = []
    for nm, p, rects in sheets(d, dens):
        arr = load(p)
        for (x, y, w, h) in rects:
            c = arr[y:y + h, x:x + w].copy()
            if c[..., 3].min() < 0.99: continue
            o = c.copy(); G = GUT
            for s in range(4):
                if band_width(o, s) + 1 >= G: continue
                v = {0: o, 1: o[::-1], 2: o.transpose(1, 0, 2), 3: o[:, ::-1].transpose(1, 0, 2)}[s]      # vues (pas de copie) : on ecrit dans la vue
                v[:G] = v[G][None]
            if not np.array_equal(o, c): arr[y:y + h, x:x + w] = o; n += 1; changed.append('%s@%d,%d' % (nm, x, y))
        save(p, arr)
    print('gouttieres ecrites :', n, 'cases modifiees', changed)
    return changed

if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'mesure'
    if m == 'mesure':
        d = sys.argv[2] if len(sys.argv) > 2 else XDIR; out = sys.argv[3] if len(sys.argv) > 3 else None
        print(mesure(d, DENS, out)[0])
    else: appliquer()
