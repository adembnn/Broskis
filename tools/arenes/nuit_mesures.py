"""Passe de NUIT de la piscine (#13) : mesures sur les captures du VRAI moteur (nuit-captures.mjs --mesure --passif), une variante à la fois.
Usage : python -I tools/arenes/nuit_mesures.py <dossier> <tag> [--sortie mesures.json]     (tag : nuitA, nuitB, nuitC, nuitRef)
Images lues, à 832x384 et aux 4 caps : fond-<tag>_832x384_cap<c>_sans-hud.png, *_nofond.png (panorama caché, fond magenta), *_nohero.png (héros caché).
Réutilise les masques et la vision des couleurs de fond_mesures.py (matrices de Machado 2009). Mesures :
  sol = carrelage du bassin (masque exact par image d'identifiants _ids.png : matériau M_terrain sous y = -0,05, donc sol, pente et parois, hors accessoires et héros ; sinon moitié basse de l'image). luminance 0-255 = Rec. 709 sur les valeurs sRGB de l'image.
  - sol : luminance moyenne, 2e et 5e centiles (le « plancher » du sol), part des pixels sous 90 ; contraste héros / sol (médiane du sol, et pire des deux extrêmes p10 / p90)
    en vision normale, protanopie, deutéranopie, tritanopie ; WCAG : (L clair + 0,05) / (L sombre + 0,05) en luminance relative linéaire.
  - fond (panorama visible) : contraste héros / fond (médiane), mêmes 4 visions.
  - image entière (sans interface) : saturation HSV moyenne, part des pixels écrasés (luminance < 20 sur 255).
Aucune note : des chiffres."""
import sys, os, json, argparse, importlib.util
import numpy as np
import cv2
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('fond_mesures', os.path.join(here, 'fond_mesures.py'))
fm = importlib.util.module_from_spec(spec); spec.loader.exec_module(fm)

def luma255(img):
    f = img.astype(np.float64)
    return 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]

def cap(base, tag, c):
    n = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{c}_sans-hud.png').convert('RGB'))
    nf = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{c}_nofond.png').convert('RGB'))
    nh = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{c}_nohero.png').convert('RGB'))
    H, W = n.shape[:2]
    ouvre = lambda m: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    mf = ouvre(np.abs(n.astype(int) - nf.astype(int)).max(-1) > 24) & ((nf[..., 0].astype(int) - nf[..., 1]) > 90) & ((nf[..., 2].astype(int) - nf[..., 1]) > 90)
    mh = ouvre(np.abs(n.astype(int) - nh.astype(int)).max(-1) > 70)
    mf &= ~mh
    rows = np.arange(H)[:, None] * np.ones((1, W), int)
    sol = (rows >= H // 2) & ~mh & ~mf
    mode_sol = 'moitié basse (repli)'
    try:   # masque exact du carrelage du bassin : image d'identifiants (vert = M_terrain sous y = -0,05)
        ids = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{c}_ids.png').convert('RGB')).astype(int)
        vert = ((ids[..., 1] - np.maximum(ids[..., 0], ids[..., 2])) > 60) & (ids[..., 1] > 120)
        vert = cv2.morphologyEx(vert.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
        sol = vert & ~mh; mode_sol = 'identifiants (carrelage du bassin : sol, pente, parois)'
    except FileNotFoundError: pass
    L = luma255(n)
    out = dict(cap=c, masque_sol=mode_sol, pixels_heros=int(mh.sum()), pixels_fond=int(mf.sum()), pixels_sol=int(sol.sum()))
    out['sol'] = dict(lum_moy=round(float(L[sol].mean()), 1), lum_p2=round(float(np.percentile(L[sol], 2)), 1), lum_p5=round(float(np.percentile(L[sol], 5)), 1),
                      lum_min=round(float(L[sol].min()), 1), part_sous_90_pct=round(float(100 * (L[sol] < 90).mean()), 1))
    hero_px = fm.lin(n[mh]) if mh.sum() >= 30 else None
    cs, cf = {}, {}
    if hero_px is not None:
        sol_px = fm.lin(n[sol]); fond_px = fm.lin(n[mf]) if mf.sum() >= 50 else None
        for nom, M in fm.MACHADO.items():
            hl = np.clip(hero_px @ M.T, 0, 1); Lh = float(fm.lum(hl.mean(0)))
            sl = np.clip(sol_px @ M.T, 0, 1); Ls = fm.lum(sl)
            med = float(np.median(Ls)); p10 = float(np.percentile(Ls, 10)); p90 = float(np.percentile(Ls, 90))
            cs[nom] = dict(heros_L=round(Lh, 4), sol_L_mediane=round(med, 4), contraste_mediane=round(fm.ratio(Lh, med), 2),
                           contraste_pire=round(min(fm.ratio(Lh, p10), fm.ratio(Lh, p90)), 2))
            if fond_px is not None:
                fl = np.clip(fond_px @ M.T, 0, 1); Lf = fm.lum(fl)
                cf[nom] = dict(fond_L_mediane=round(float(np.median(Lf)), 4), contraste_mediane=round(fm.ratio(Lh, float(np.median(Lf))), 2))
    # torse : pixels du héros de teinte rouge (le torse repeint en vermillon avec --vermillon) ; le casque gris est exclu
    mt = mh & (n[..., 0].astype(int) > 1.5 * n[..., 1]) & (n[..., 0].astype(int) > 2.0 * n[..., 2]) & (n[..., 0] > 90)   # R > 90 : exclut le dégradé sombre de l'arme rouge
    ct, ctf = {}, {}
    if mt.sum() >= 30:
        torse = fm.lin(n[mt]); solp = fm.lin(n[sol]); fondp = fm.lin(n[mf]) if mf.sum() >= 50 else None
        for nom, M in fm.MACHADO.items():
            Lt = float(fm.lum(np.clip(torse @ M.T, 0, 1).mean(0))); Ls = float(np.median(fm.lum(np.clip(solp @ M.T, 0, 1))))
            ct[nom] = dict(torse_L=round(Lt, 4), sol_L_mediane=round(Ls, 4), contraste_mediane=round(fm.ratio(Lt, Ls), 2))
            if fondp is not None: ctf[nom] = dict(contraste_mediane=round(fm.ratio(Lt, float(np.median(fm.lum(np.clip(fondp @ M.T, 0, 1))))), 2))
    out['pixels_torse'] = int(mt.sum()); out['contraste_torse_sol'] = ct or 'torse absent'; out['contraste_torse_fond'] = ctf or 'torse ou fond absent'
    out['contraste_heros_sol'] = cs or 'héros absent du cadre'
    out['contraste_heros_fond'] = cf or 'fond ou héros absent du cadre'
    s, v = fm.hsv_sv(n)
    out['image'] = dict(sat_hsv_moy=round(float(s.mean()), 3), sat_hsv_sol=round(float(s[sol].mean()), 3), part_ecrasee_lum_sous_20_pct=round(float(100 * (L < 20).mean()), 2),
                        lum_moy=round(float(L.mean()), 1))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dossier'); ap.add_argument('tag'); ap.add_argument('--sortie', default=None)
    a = ap.parse_args()
    caps = []
    for c in (0, 90, 180, 270):
        try: caps.append(cap(a.dossier, a.tag, c))
        except FileNotFoundError as e: caps.append(dict(cap=c, erreur=str(e)))
    ok = [c for c in caps if 'sol' in c]
    res = dict(tag=a.tag, caps=caps)
    if ok:
        syn = dict(sol_lum_moy=round(float(np.mean([c['sol']['lum_moy'] for c in ok])), 1), sol_lum_p5_min=min(c['sol']['lum_p5'] for c in ok),
                   sol_lum_p2_min=min(c['sol']['lum_p2'] for c in ok), sol_part_sous_90_pct_max=max(c['sol']['part_sous_90_pct'] for c in ok),
                   sat_image_moy=round(float(np.mean([c['image']['sat_hsv_moy'] for c in ok])), 3),
                   ecrasee_pct_moy=round(float(np.mean([c['image']['part_ecrasee_lum_sous_20_pct'] for c in ok])), 2), ecrasee_pct_max=max(c['image']['part_ecrasee_lum_sous_20_pct'] for c in ok))
        for nom in fm.MACHADO:
            cs = [c['contraste_heros_sol'][nom] for c in ok if isinstance(c['contraste_heros_sol'], dict)]
            if cs: syn[f'heros_sol_{nom}_mediane_min'] = min(x['contraste_mediane'] for x in cs); syn[f'heros_sol_{nom}_pire_min'] = min(x['contraste_pire'] for x in cs)
            cf = [c['contraste_heros_fond'][nom] for c in ok if isinstance(c['contraste_heros_fond'], dict) and nom in c['contraste_heros_fond']]
            if cf: syn[f'heros_fond_{nom}_mediane_min'] = min(x['contraste_mediane'] for x in cf)
        res['synthese'] = syn
    txt = json.dumps(res, indent=1, ensure_ascii=False)
    if a.sortie: open(a.sortie, 'w', encoding='utf8').write(txt)
    print(json.dumps(res.get('synthese', res), indent=1, ensure_ascii=False))

if __name__ == '__main__': main()
