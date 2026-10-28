"""Fond 360 de la piscine (#13) : mesures sur les captures du VRAI moteur (tools/arenes/fond-jeu.mjs --mesure), un candidat à la fois.
Usage : python -I tools/arenes/fond_mesures.py <dossier de captures> <tag> [--texture public/assets/sky/piscine/fond-c4.webp] [--sortie mesures-c4.json]
Pour chaque cap (0, 90, 180, 270) à 832x384, avec trois images du MÊME cadre (caméra immobile) :
  fond-<tag>_832x384_cap<c>_sans-hud.png  (N : le jeu sans interface)   *_nofond.png (panorama caché)   *_nohero.png (héros caché)
  masque du fond   = pixels qui changent quand on cache le panorama (donc visibles, non cachés par le décor 3D)
  masque du héros  = pixels qui changent quand on cache le héros
  sol              = moitié basse de l'image, hors héros et hors fond
Mesures (sRGB 8 bits -> linéaire ; luminance relative WCAG ; contraste = (L clair + 0,05) / (L sombre + 0,05)) :
  part de l'écran occupée par le fond ; saturation HSV moyenne (et pondérée par la valeur) et valeur moyenne du fond et du sol ;
  contraste héros / fond (moyenne du héros contre moyenne du fond, et contre le dixième le plus clair du fond), en vision normale, protanopie, deutéranopie, tritanopie
  (matrices de Machado, Oliveira et Fernandes 2009, sévérité 1,0, appliquées en RGB linéaire) ;
  part de ciel visible = part des pixels du fond proches (écart < 24 sur 255, par canal) de la couleur dominante du tiers supérieur du fond à l'écran. ESTIMATION, pas une mesure de la texture."""
import sys, os, json, argparse
import numpy as np
import cv2
from PIL import Image

MACHADO = {
    'normal': np.eye(3),
    'protan': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    'deutan': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    'tritan': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}

def lin(c8):
    c = c8.astype(np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def lum(rgb_lin):  # luminance relative (Rec. 709) ; rgb_lin (..., 3)
    return rgb_lin @ np.array([0.2126, 0.7152, 0.0722])

def hsv_sv(img):
    f = img.astype(np.float64) / 255.0; mx = f.max(-1); mn = f.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0.0)
    return s, mx

def ratio(a, b):
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)

def mesure_cap(base, tag, cap):
    n = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{cap}_sans-hud.png').convert('RGB'))
    nf = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{cap}_nofond.png').convert('RGB'))
    nh = np.asarray(Image.open(f'{base}/fond-{tag}_832x384_cap{cap}_nohero.png').convert('RGB'))
    H, W = n.shape[:2]
    ouvre = lambda m: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)   # enlève le bruit d'arête entre deux images (anticrénelage)
    mf = ouvre(np.abs(n.astype(int) - nf.astype(int)).max(-1) > 24) & ((nf[..., 0].astype(int) - nf[..., 1]) > 90) & ((nf[..., 2].astype(int) - nf[..., 1]) > 90)    # _nofond : panorama caché, fond de scène magenta -> les pixels magenta sont du panorama
    mh = ouvre(np.abs(n.astype(int) - nh.astype(int)).max(-1) > 70)   # seuil plus haut : l'ombre portée du héros sur le sol n'est pas le héros
    hb = f'{base}/fond-{tag}_832x384_cap{cap}_herobox.json'      # boîte écran du héros (pixels) : hors de ce rectangle, un écart n'est pas le héros (accessoires qui bougent)
    if os.path.exists(hb):
        box = json.load(open(hb))
        if box:
            r = np.zeros_like(mh); x0, y0, x1, y1 = [int(v) for v in box]; r[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True; mh &= r
    mf &= ~mh
    rows = np.arange(H)[:, None] * np.ones((1, W), int)
    sol = (rows >= H // 2) & ~mh & ~mf
    out = dict(cap=cap, pixels_fond=int(mf.sum()), part_ecran_fond_pct=round(100 * mf.mean(), 2), pixels_heros=int(mh.sum()), pixels_sol=int(sol.sum()))
    if mf.sum() < 50: out['erreur'] = 'fond presque invisible dans ce cadre'; return out
    s, v = hsv_sv(n)
    out['fond'] = dict(sat_hsv_moy=round(float(s[mf].mean()), 3), sat_hsv_ponderee_valeur=round(float((s * v)[mf].sum() / v[mf].sum()), 3), valeur_moy=round(float(v[mf].mean()), 3))
    out['sol'] = dict(sat_hsv_moy=round(float(s[sol].mean()), 3), sat_hsv_ponderee_valeur=round(float((s * v)[sol].sum() / v[sol].sum()), 3), valeur_moy=round(float(v[sol].mean()), 3))
    # contraste héros / fond
    fond_px = lin(n[mf]); hero_px = lin(n[mh]) if mh.sum() >= 30 else None
    cv = {}
    if hero_px is not None:
        for nom, M in MACHADO.items():
            fl = np.clip(fond_px @ M.T, 0, 1); hl = np.clip(hero_px @ M.T, 0, 1)
            Lf = lum(fl); Lh = lum(hl)
            Lh_m = float(lum(hl.mean(0))); Lf_m = float(lum(fl.mean(0)))
            clairs = Lf >= np.percentile(Lf, 90); Lf_90 = float(Lf[clairs].mean())
            Lf_med = float(np.median(Lf))
            part3 = float(100 * np.mean([ratio(Lh_m, float(l)) >= 3.0 for l in Lf[::7]]))     # part des pixels du fond (1 sur 7) qui ont >= 3:1 contre le héros
            cv[nom] = dict(heros_L=round(Lh_m, 4), fond_L_mediane=round(Lf_med, 4), contraste_heros_fond_mediane=round(ratio(Lh_m, Lf_med), 2),
                           fond_L_moy=round(Lf_m, 4), contraste_heros_fond_moy=round(ratio(Lh_m, Lf_m), 2),
                           fond_L_p90=round(Lf_90, 4), contraste_heros_fond_clair=round(ratio(Lh_m, Lf_90), 2), part_fond_pixels_au_moins_3a1_pct=round(part3, 1))
    out['contraste'] = cv if cv else 'héros absent du cadre'
    # ciel : couleur dominante du tiers supérieur du fond visible (quantifiée sur 5 bits)
    ys, xs = np.nonzero(mf); seuil = np.percentile(ys, 33.3); haut = (ys <= seuil)
    q = (n[ys[haut], xs[haut]] >> 3).astype(int); key = q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2]
    vals, cnt = np.unique(key, return_counts=True); dom = vals[np.argmax(cnt)]
    ref = np.array([(dom // 1024) << 3, ((dom // 32) % 32) << 3, (dom % 32) << 3]) + 4
    ecart = np.abs(n[mf].astype(int) - ref).max(-1)
    out['ciel_visible'] = dict(couleur_dominante_ecran=[int(x) for x in ref], part_du_fond_pct=round(float(100 * (ecart < 24).mean()), 1), methode='estimation par couleur dominante du tiers supérieur du fond')
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dossier'); ap.add_argument('tag'); ap.add_argument('--sortie', default=None); ap.add_argument('--texture', default=None)
    a = ap.parse_args()
    caps = []
    for c in (0, 90, 180, 270):
        try: caps.append(mesure_cap(a.dossier, a.tag, c))
        except FileNotFoundError as e: caps.append(dict(cap=c, erreur=str(e)))
    res = dict(tag=a.tag, caps=caps)
    ok = [c for c in caps if 'fond' in c]
    if ok:
        res['synthese'] = dict(
            part_ecran_fond_pct_moy=round(float(np.mean([c['part_ecran_fond_pct'] for c in ok])), 2),
            sat_fond_moy=round(float(np.mean([c['fond']['sat_hsv_moy'] for c in ok])), 3), sat_sol_moy=round(float(np.mean([c['sol']['sat_hsv_moy'] for c in ok])), 3),
            val_fond_moy=round(float(np.mean([c['fond']['valeur_moy'] for c in ok])), 3), val_sol_moy=round(float(np.mean([c['sol']['valeur_moy'] for c in ok])), 3),
            ciel_visible_pct_moy=round(float(np.mean([c['ciel_visible']['part_du_fond_pct'] for c in ok])), 1))
        for nom in MACHADO:
            ct = [c['contraste'][nom] for c in ok if isinstance(c['contraste'], dict)]
            if ct:
                res['synthese']['contraste_%s' % nom] = dict(mediane_min=min(x['contraste_heros_fond_mediane'] for x in ct), moyenne_min=min(x['contraste_heros_fond_moy'] for x in ct),
                                                              clair_p90_min=min(x['contraste_heros_fond_clair'] for x in ct), part_pixels_3a1_min_pct=min(x['part_fond_pixels_au_moins_3a1_pct'] for x in ct))
    if a.texture and os.path.exists(a.texture):
        t = np.asarray(Image.open(a.texture).convert('RGB')); res['texture'] = dict(W=int(t.shape[1]), H=int(t.shape[0]), sat_hsv_moy=round(float(hsv_sv(t)[0].mean()), 3), valeur_moy=round(float(hsv_sv(t)[1].mean()), 3))
    txt = json.dumps(res, indent=1, ensure_ascii=False)
    if a.sortie: open(a.sortie, 'w', encoding='utf8').write(txt)
    print(txt)

if __name__ == '__main__': main()
