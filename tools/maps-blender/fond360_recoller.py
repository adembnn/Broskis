"""Recolle la bande centrale d'une reponse de l'API OpenAI (`fond360_generer.mjs --shift-fix`) sur l'image d'origine.
Pourquoi : l'API repeint TOUTE l'image decalee de 50 % ; on ne garde de la reponse que la bande centrale (la zone que l'on voulait reparer) et tout le reste de l'original reste identique au pixel pres.
Etapes : (1) verifie que l'original et la reponse ont la meme taille (sinon erreur ; `--redimensionner` ramene la reponse a la taille de l'original, avec avertissement) ;
(2) decale l'original de 50 % (la couture passe au centre, comme l'image envoyee) ; (3) egalise la couleur de la reponse sur celle de l'original juste a l'exterieur de la bande (la reponse derive un peu en teinte et en lumiere) ;
(4) colle la bande de la reponse avec un fondu sur les bords internes de la bande ; (5) decale en retour ; (6) mesure l'ecart de raccord avant/apres (meme mesure que fond360_post.py : 1 = couture invisible).
Usage : python fond360_recoller.py ORIGINAL REPONSE [--bande 0.24] [--fondu 0.04] [--sortie fichier.png] [--redimensionner]
La bande par defaut (0.24) est celle de `fond360_generer.mjs --shift-band`. Aucun reseau."""
import os, sys, json, argparse
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fond360_post import seam_ratio


def geometrie_bande(w, bande):
    """(x0, largeur) de la bande centrale dans l'image decalee ; meme calcul que masqueBandeCentrale dans fond360_generer.mjs."""
    bw = max(16, int(round(w * bande / 2)) * 2)
    return (w - bw) // 2, bw


def recoller(orig, rep, bande=0.24, fondu=0.04, redimensionner=False):
    h, w = orig.shape[:2]
    info = {'taille': [w, h]}
    if rep.shape[:2] != orig.shape[:2]:
        if not redimensionner:
            raise ValueError("les deux images n'ont pas la meme taille : original %dx%d, reponse %dx%d (utiliser --redimensionner pour ramener la reponse a la taille de l'original)" % (w, h, rep.shape[1], rep.shape[0]))
        avant = rep.shape
        rep = cv2.resize(rep, (w, h), interpolation=cv2.INTER_AREA if rep.shape[1] > w else cv2.INTER_CUBIC)
        info['avertissement'] = 'reponse redimensionnee (%dx%d -> %dx%d)' % (avant[1], avant[0], w, h)
    s = w // 2
    S0 = np.roll(orig, -s, axis=1).astype(np.float32)          # colonne x = colonne (x + w/2) mod w : la couture est au centre
    x0, bw = geometrie_bande(w, bande)
    f = max(2, int(round(w * fondu)))
    Rr = rep.astype(np.float32)                                # la reponse de l'API est l'image DECALEE repeinte : elle est deja alignee sur S0, on ne la decale pas
    k = 2 * f
    a, b = max(0, x0 - k), min(w, x0 + bw + k)
    ext = np.concatenate([np.arange(a, x0), np.arange(x0 + bw, b)])
    d = (S0[:, ext] - Rr[:, ext]).mean(axis=1)                                                  # derive de couleur de la reponse juste hors de la bande, par ligne
    d = cv2.GaussianBlur(d.reshape(h, 1, 3), (0, 0), sigmaX=0.1, sigmaY=max(2, h / 12)).reshape(h, 3)
    Rc = np.clip(Rr + d[:, None, :], 0, 255)
    x = np.arange(w, dtype=np.float32)
    dist = np.minimum(x - x0, x0 + bw - 1 - x)                                                  # distance au bord interne de la bande
    alpha = np.clip(dist / f, 0, 1)
    alpha = alpha * alpha * (3 - 2 * alpha)
    alpha[(x < x0) | (x >= x0 + bw)] = 0                                                        # nul hors bande : l'original reste intact
    comp = S0 * (1 - alpha[None, :, None]) + Rc * alpha[None, :, None]
    out = np.roll(np.clip(comp + 0.5, 0, 255).astype(np.uint8), s, axis=1)
    r0, _ = seam_ratio(orig)
    r1, _ = seam_ratio(out)
    cols_orig = (np.arange(x0, x0 + bw) + s) % w                                                # colonnes de la bande dans l'image finale (non decalee)
    dans = np.zeros(w, bool)
    dans[cols_orig] = True
    info.update(bande_px=bw, fondu_px=f, raccord_avant=round(r0, 2), raccord_apres=round(r1, 2), colonnes_hors_bande=int((~dans).sum()),
                colonnes_hors_bande_identiques=bool((out[:, ~dans] == orig[:, ~dans]).all()))
    return out, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('original'); ap.add_argument('reponse'); ap.add_argument('--bande', type=float, default=0.24); ap.add_argument('--fondu', type=float, default=0.04)
    ap.add_argument('--sortie', default=''); ap.add_argument('--redimensionner', action='store_true')
    a = ap.parse_args()
    orig = np.asarray(Image.open(a.original).convert('RGB'))
    rep = np.asarray(Image.open(a.reponse).convert('RGB'))
    try:
        out, info = R_recoller(orig, rep, a)
    except ValueError as e:
        print('Erreur :', e)
        return 1
    sortie = a.sortie or os.path.splitext(a.original)[0] + '-recolle.png'
    Image.fromarray(out).save(sortie)
    info['sortie'] = sortie
    json.dump(info, open(os.path.splitext(sortie)[0] + '.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(info, indent=1, ensure_ascii=False))
    return 0


def R_recoller(orig, rep, a):
    return recoller(orig, rep, a.bande, a.fondu, a.redimensionner)


if __name__ == '__main__':
    sys.exit(main())
