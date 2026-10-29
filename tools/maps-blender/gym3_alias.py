"""Mesure du crenelage des bords des decalques du gymnase (lot F, python systeme : numpy, scipy, Pillow).
  python gym3_alias.py [dossier-de-feuilles]   -> lit decals.png + layout.json (par defaut gym3-tex/), ecrit reports/arenes-v1/gymnase/alias-decalques.txt, sort avec le code 1 au-dessus du seuil.

Pourquoi : le jeu decoupe les decalques par un test d'alpha a 0,5 sur une texture lue en bilineaire (et agrandie quand la camera est proche). Un bord dont l'alpha est binaire (0 ou 1) donne une marche
d'escalier d'un texel (bord « poilu » des cercles et des etoiles) ; un bord dont l'alpha est une vraie rampe (couverture exacte du pixel) donne un contour lisse. Deux mesures par decalque, les deux doivent passer :
  DUR   : parmi les pixels de contour (pixel dont le voisinage 3x3 melange alpha > 0,5 et alpha <= 0,5) qui ne sont PAS sur un bord droit horizontal ou vertical (la, un 0/1 net est exact),
          part de ceux dont l'alpha est tout ou rien (<= 0,02 ou >= 0,98). Bord binaire : 80 a 100 %. Bord a couverture exacte : moins de 10 %. SEUIL : DUR <= 25 %.
  ECART : l'alpha est agrandi 8 fois en bilineaire, seuille a 0,5 (masque M8), lisse par un flou gaussien de sigma 2 px de feuille ; l'ecart d'un pixel de contour de M8 au contour lisse vaut |S - 0,5| * sigma * sqrt(2 pi)
          (pente d'un echelon gaussien) ; ECART = mediane en pixels de feuille. Etalonnage sur formes synthetiques (disque de 20 a 46 px, etoile) : alpha binaire 0,10 a 0,17 px ; couverture exacte 0,04 a 0,08 px
          (le reste vient de la courbure et des pointes). SEUIL : ECART <= 0.09 px.
Seuils fixes AVANT toute correction (mesure de depart sur gym3-tex/ de la branche assets/gym-lot0 : 9 decalques sur 30 depassaient 0,08 px, DUR de 70 a 100 % sur les formes rondes).
Limite assumee : seuls les bords de silhouette (alpha) sont mesures ; les bords entre deux couleurs plates a l'interieur d'un decalque (lettres, encre) se jugent aux gros plans a 100 %.
"""
import os, sys, json
import numpy as np
from PIL import Image
import scipy.ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase')
UP = 8; SIGMA = 2.0; LIMIT_ECART = 0.09; LIMIT_DUR = 0.25

def ecart(alpha):
    a = np.pad(alpha.astype(np.float32), 6)                                    # marge transparente : le bord de la case n'est pas un contour
    big = np.asarray(Image.fromarray(a, mode='F').resize((a.shape[1] * UP, a.shape[0] * UP), Image.BILINEAR))
    m = big > 0.5
    if m.sum() < 50: return None, None, 0
    s = nd.gaussian_filter(m.astype(np.float32), SIGMA * UP)
    bd = m & ~nd.binary_erosion(m)
    dev = np.abs(s[bd] - 0.5) * SIGMA * UP * np.sqrt(2 * np.pi) / UP
    return float(np.median(dev)), float(np.percentile(dev, 90)), int(bd.sum())

def dur(alpha):
    c = (alpha > 0.5).astype(np.int32); H, W = c.shape
    p = np.pad(c, 1, mode='constant'); al = np.pad(alpha, 1)
    nb = [p[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    d = sum((n != c).astype(np.int32) for n in nb)                             # cases voisines de l'autre classe
    edge = d > 0
    top = (nb[0] != c) & (nb[1] != c) & (nb[2] != c); bot = (nb[6] != c) & (nb[7] != c) & (nb[8] != c)
    lef = (nb[0] != c) & (nb[3] != c) & (nb[6] != c); rig = (nb[2] != c) & (nb[5] != c) & (nb[8] != c)
    straight = (d == 3) & (top | bot | lef | rig)
    stair = edge & ~straight
    n = int(stair.sum())
    if n < 8: return None, n
    hard = (al[1:-1, 1:-1] <= 0.02) | (al[1:-1, 1:-1] >= 0.98)
    return float((stair & hard).sum() / n), n

def main():
    tex = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'gym3-tex')
    lay = json.load(open(os.path.join(tex, 'layout.json')))
    arr = np.asarray(Image.open(os.path.join(tex, 'decals.png')).convert('RGBA'), np.float32) / 255
    rows = []; worst = 0.0
    for name, (x, y, w, h) in lay['decals'].items():
        med, p90, nb = ecart(arr[y:y + h, x:x + w, 3])
        if med is None: continue
        du, ns = dur(arr[y:y + h, x:x + w, 3])
        rows.append((name, med, p90, nb, du, ns)); worst = max(worst, med)
    over = [r for r in rows if r[1] > LIMIT_ECART or (r[4] is not None and r[4] > LIMIT_DUR)]
    L = [f'CRENELAGE des bords des decalques (gym3_alias.py : DUR <= {LIMIT_DUR * 100:.0f} %, ECART <= {LIMIT_ECART} px) : {len(rows)} decalques, pire ECART {worst:.3f} px, {len(over)} au-dessus d un seuil', '']
    for name, med, p90, nb, du, ns in sorted(rows, key=lambda r: -(r[4] if r[4] is not None else 0)):
        dtxt = 'DUR  -  ' if du is None else f'DUR {du * 100:3.0f} % ({ns} px)'
        bad = med > LIMIT_ECART or (du is not None and du > LIMIT_DUR)
        L.append(f'{name:16s} {dtxt:16s} ECART {med:.3f} px (p90 {p90:.3f})  ' + ('ECHEC' if bad else 'ok'))
    open(os.path.join(OUT, 'alias-decalques.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:1] + L[2:12]))
    sys.exit(1 if over else 0)

main()
