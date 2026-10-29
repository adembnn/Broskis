"""Mesure du crenelage des bords des decalques du gymnase (lot F, python systeme : numpy, scipy, Pillow).
  python gym3_alias.py [dossier-de-feuilles]   -> lit decals.png + layout.json (par defaut gym3-tex/), ecrit reports/arenes-v1/gymnase/alias-decalques.txt, sort avec le code 1 au-dessus du seuil.

Pourquoi : le jeu decoupe les decalques par un test d'alpha a 0,5 sur une texture lue en bilineaire (et agrandie quand la camera est proche). Un bord dont l'alpha est binaire (0 ou 1) donne une marche
d'escalier d'un texel (bord « poilu » des cercles et des etoiles) ; un bord dont l'alpha est une vraie rampe (couverture exacte du pixel) donne un contour lisse. Deux mesures par decalque, les deux doivent passer :
  DUR   : parmi les pixels de contour (pixel dont le voisinage 3x3 melange alpha > 0,5 et alpha <= 0,5) qui ne sont PAS sur un bord droit horizontal ou vertical (la, un 0/1 net est exact),
          part de ceux dont l'alpha est tout ou rien (<= 0,02 ou >= 0,98). Bord binaire : 80 a 100 %. Bord a couverture exacte : moins de 10 %. SEUIL : DUR <= 25 %.
  ECART : l'alpha est agrandi 8 fois en bilineaire, seuille a 0,5 (masque M8), lisse par un flou gaussien de sigma 2 px de feuille ; l'ecart d'un pixel de contour de M8 au contour lisse vaut |S - 0,5| * sigma * sqrt(2 pi)
          (pente d'un echelon gaussien) ; ECART = mediane en pixels de feuille. Etalonnage sur formes synthetiques (disque de 20 a 46 px, etoile) : alpha binaire 0,10 a 0,17 px ; couverture exacte 0,04 a 0,08 px
          (le reste vient de la courbure et des pointes). SEUIL : ECART <= 0.09 px.
Seuils (DUR 25 %, ECART 0.09 px) fixes avant toute correction des textures. La premiere version de DUR comptait comme durs les pixels opaques voisins d'une rampe ; elle a ete corrigee (paires de voisins) avant les corrections, puis les deux mesures ont ete refaites sur l'etat de depart de assets/gym-lot0 : 15 decalques sur 30 au-dessus d'un seuil (decoupes en carton et autocollants du sol : DUR de 32 a 48 %).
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
    """Paires de pixels voisins (horizontales et verticales) dont la classe change (alpha > 0,5 d'un cote, <= 0,5 de l'autre) : le bord passe entre les deux. DURE si les deux alphas sont tout ou rien,
    DOUCE si l'un des deux est une rampe (l'information sous-pixel est dans l'alpha). Les paires dures qui forment une file droite de 6 ou plus, horizontale ou verticale, sont un bord aligne sur la grille : exclues."""
    c = alpha > 0.5; hard = (alpha <= 0.02) | (alpha >= 0.98)
    tot_h = tot_s = 0
    for ax in (0, 1):
        sl0 = [slice(None)] * 2; sl1 = [slice(None)] * 2; sl0[ax] = slice(0, -1); sl1[ax] = slice(1, None)
        sl0 = tuple(sl0); sl1 = tuple(sl1)
        cross = c[sl0] != c[sl1]; hp = cross & hard[sl0] & hard[sl1]; sp = cross & ~hp
        st = np.zeros((3, 3), bool)
        if ax == 0: st[1, :] = True                                                  # voisins verticaux qui changent de classe : bord horizontal, la file court en x
        else: st[:, 1] = True
        lab, n = nd.label(hp, structure=st)
        if n:
            size = np.bincount(lab.ravel()); straight = size[lab] >= 6; straight[lab == 0] = False
            hp = hp & ~straight
        tot_h += int(hp.sum()); tot_s += int(sp.sum())
    n = tot_h + tot_s
    if n < 8: return None, n
    return tot_h / n, n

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
