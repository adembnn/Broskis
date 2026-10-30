"""Contraste heros / bots / etoile du ring (python systeme : numpy + Pillow), memes definitions que gym3_mesures.py et tex_cartoon_mesures.py (WCAG, simulations protan / deutan / tritan / gris).
  blender -b --factory-startup --python tools/maps-blender/gym3_persos_rendu.py -- mesures --out=<dossier>      (alignes.png, vide.png, solo_<perso>.png)
  python tools/maps-blender/gym3_persos_mesures.py <dossier>                                                    -> <dossier>/mesures-contraste.txt et .json
Pour chaque personnage : masque = difference entre son rendu solo (seul, au centre eclaire de l'etoile : meme eclairage pour tous) et le rendu a vide (sans personnage) ; corps = masque erode de 9 px ; contour = pixels sombres (Y < 0,03) de la bande exterieure du masque (l'encre) ;
etoile = anneau de 14 a 60 px autour du masque, limite aux pixels du rendu a vide dont la teinte est celle de l'etoile bleue (teinte 205-250, saturation > 45 %, valeur > 55 % : sans le trait d'encre de l'etoile).
Mesures : contraste de luminance corps / etoile et contour / etoile dans les 5 vues, contraste corps / corps pour chaque paire (les 5 vues), ecart de couleur simule en deuteranopie (distance RVB x 100).
Seuil demande par le lot A : >= 3:1 en vision normale et en deuteranopie. Les seuils ne sont pas modifies ici : un echec est a lire comme tel.
"""
import os, sys, json, itertools
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tex_cartoon_mesures as M

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'reports', 'arenes-v1', 'assets-3d', 'lot-a', 'apres', 'mesures')
KEYS = [k for k in ('hero', 'charger', 'heavy', 'shooter', 'lobber') if os.path.exists(os.path.join(D, f'solo_{k}.png'))]


def mask_of(solo, vide):
    d = np.abs(solo - vide).max(axis=2) > 0.02
    m = Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    return np.asarray(m) > 0


def erode(a, n): return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(n))) > 0


def med_y(sim, m): return float(np.median(M.Y(sim[m])))


def main():
    vide = M.load(os.path.join(D, 'vide.png')); h_, s_, v_ = M.hsv(vide)
    star = (h_ >= 205) & (h_ <= 250) & (s_ > 0.45) & (v_ > 0.55)      # remplissage de l'etoile : on exclut son trait d'encre marine (teinte voisine, tres sombre)
    masks = {k: mask_of(M.load(os.path.join(D, f'solo_{k}.png')), vide) for k in KEYS}
    sims = {v: M.simulate(vide, v) for v in M.VIEWS}
    solo = {k: M.load(os.path.join(D, f'solo_{k}.png')) for k in KEYS}; ssim = {k: {v: M.simulate(solo[k], v) for v in M.VIEWS} for k in KEYS}
    res = {}; L = ['CONTRASTE heros / bots / etoile du ring (gym3_persos_mesures.py) ; seuil du lot A : >= 3:1 en normal et en deuteranopie', '']
    for k in KEYS:
        m = masks[k]; body = erode(m, 9)
        if body.sum() < 50: body = m
        band = m & ~erode(m, 9)
        band &= (M.Y(solo[k]) < 0.03)           # l'encre seule (pixels sombres de la bande exterieure), pas le bord du corps
        if band.sum() < 50: band = m & ~erode(m, 9)
        ring = M.ring(m, 14, 60) & star 
        r = {'px_masque': int(m.sum()), 'px_etoile_anneau': int(ring.sum()), 'corps_rgb': (np.median(solo[k][body], axis=0) * 255).astype(int).tolist()}
        for v in M.VIEWS:
            yb = med_y(ssim[k][v], body); ye = med_y(sims[v], ring) if ring.sum() > 30 else float('nan'); yi = med_y(ssim[k][v], band)
            r[f'corps_etoile_{v}'] = M.wcag(yb, ye); r[f'contour_etoile_{v}'] = M.wcag(yi, ye)
        res[k] = r
        L.append(f'{k:8s} corps {r["corps_rgb"]} ({r["px_masque"]} px, anneau d\'etoile {r["px_etoile_anneau"]} px) | corps/etoile : ' + ' '.join(f'{v} {r["corps_etoile_" + v]:.2f}' for v in M.VIEWS)
                 + ' | contour/etoile : ' + ' '.join(f'{v} {r["contour_etoile_" + v]:.2f}' for v in M.VIEWS))
    L += ['', 'PAIRES corps / corps (contraste de luminance ; entre parentheses : ecart de couleur en deuteranopie, distance RVB x 100)']
    pairs = {}
    for a, b in itertools.combinations(KEYS, 2):
        ba = erode(masks[a], 9); bb = erode(masks[b], 9); row = {}
        for v in M.VIEWS: row[v] = M.wcag(med_y(ssim[a][v], ba), med_y(ssim[b][v], bb))
        ca = np.median(ssim[a]['deutan'][ba], axis=0); cb = np.median(ssim[b]['deutan'][bb], axis=0); row['dist_deutan'] = float(np.linalg.norm(ca - cb) * 100)
        pairs[f'{a}/{b}'] = row
        L.append(f'{a:8s}/ {b:8s} ' + ' '.join(f'{v} {row[v]:.2f}' for v in M.VIEWS) + f' ({row["dist_deutan"]:.0f})')
    ok = [k for k in KEYS if all(res[k][f'contour_etoile_{v}'] >= 3 for v in ('normal', 'deutan'))]
    okb = [k for k in KEYS if all(res[k][f'corps_etoile_{v}'] >= 3 for v in ('normal', 'deutan'))]
    L += ['', f'contour / etoile >= 3:1 en normal et deuteranopie : {ok} sur {KEYS}', f'corps / etoile >= 3:1 en normal et deuteranopie : {okb} sur {KEYS}']
    open(os.path.join(D, 'mesures-contraste.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n'); json.dump({'persos': res, 'paires': pairs}, open(os.path.join(D, 'mesures-contraste.json'), 'w'), indent=1)
    print('\n'.join(L))


main()
