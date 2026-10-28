"""Mesures des options de fond (A a F) a partir des rendus et des stats.json de fond360.py.
Ecrit reports/arenes-v1/fond360/mesures.json (lu par fond360_planche.py et recopie dans tableau-mesures.md).
Definitions :
 - contraste heros / fond : rapport de contraste WCAG (L1+0.05)/(L2+0.05) entre la luminance relative moyenne du heros (masque erode) et celle de l'anneau de fond
   qui l'entoure (largeur = 35 % de la hauteur du heros) ; on donne aussi l'ecart de luminance (echelle 0-1, luma sRGB).
 - pixels tres detailles autour du heros : fenetre = boite du heros elargie x3 en largeur, x2 en hauteur, sans le heros ; un pixel est tres detaille quand l'ecart-type de sa luma sur
   un voisinage de 9 px (a 832 px de large ; 17 px a 1600) depasse 0.08 (echelle 0-1). Meme calcul pour la bande de fond (35 % du haut de l'image).
 - parallaxe : ecart angulaire entre la direction ou un objet lointain apparait (panorama cuit au centre, ou peint) et sa vraie direction, vue de la camera de jeu."""
import os, sys, json, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360')

def lin(c): c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def Lrel(rgb): l = lin(rgb.astype(np.float32)); return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]
def luma(rgb): return (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255.0

def view_metrics(odir, view, W):
    img = np.asarray(Image.open(os.path.join(odir, '%s_%d.png' % (view, W))).convert('RGB'))
    m = np.asarray(Image.open(os.path.join(odir, 'masque_%s_%d.png' % (view, W))).convert('RGBA'))[..., 3] > 127
    if m.sum() < 50: return None
    ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); hh = y1 - y0 + 1; ww = x1 - x0 + 1
    er = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2 if W > 1000 else 1) > 0
    ring_w = max(4, int(0.35 * hh)); dil = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ring_w + 1, 2 * ring_w + 1))) > 0
    gap = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ring = dil & ~gap
    Lh = Lrel(img[er]).mean(); Lb = Lrel(img[ring]).mean(); hi, lo = max(Lh, Lb), min(Lh, Lb)
    ratio = (hi + 0.05) / (lo + 0.05)
    lm = luma(img.astype(np.float32)); dl = float(abs(lm[er].mean() - lm[ring].mean()))
    k = 9 if W < 1000 else 17
    mu = cv2.blur(lm, (k, k)); sd = np.sqrt(np.maximum(cv2.blur(lm * lm, (k, k)) - mu * mu, 0)); det = sd > 0.08
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2; wx0 = int(max(0, cx - 1.5 * ww)); wx1 = int(min(W, cx + 1.5 * ww)); wy0 = int(max(0, cy - 1.0 * hh)); wy1 = int(min(img.shape[0], cy + 1.0 * hh))
    win = np.zeros_like(m); win[wy0:wy1, wx0:wx1] = True; win &= ~gap
    top = np.zeros_like(m); top[:int(0.35 * img.shape[0])] = True
    return dict(hero_px=int(m.sum()), hero_h_px=int(hh), contraste_wcag=round(float(ratio), 2), ecart_luma=round(dl, 3), luma_heros=round(float(lm[er].mean()), 3), luma_fond=round(float(lm[ring].mean()), 3),
                detail_autour_pct=round(float(100 * det[win].mean()), 1), detail_bande_fond_pct=round(float(100 * det[top].mean()), 1))

def parallax():
    """Ecarts angulaires (degres) pour des cameras de jeu a 3 positions du heros, objets lointains de la scene (dump.json). Camera = point du heros reculé de 6.5 m (voir game_cam)."""
    rows = json.load(open(os.path.join(OUT, 'dump.json')))['rows']
    objs = []
    for r in rows:
        n = r['name']
        if n.startswith(('static_house_', 'static_tree_', 'static_tower', 'static_ferris', 'static_water_tower', 'static_billboard', 'static_pylon')) and n != 'static_tower5m':
            cx = (r['lo'][0] + r['hi'][0]) / 2; cy = (r['lo'][1] + r['hi'][1]) / 2
            g = 'arbres (13-27 m)' if n.startswith('static_tree_') else ('maisons proches (28-62 m)' if math.hypot(cx, cy) < 62 and n.startswith(('static_house_', 'static_billboard', 'static_pylon')) else 'ville lointaine (> 62 m)')
            objs.append((g, cx, cy, math.hypot(cx, cy)))
    cams = {'heros a l ouest (x=-8,5)': (-15.3, 2.4), 'heros au centre (x=0)': (-6.5, 0.0), 'heros a l est (x=+10)': (3.5, 0.0)}
    def bearing(p, q): return math.atan2(p[1] - q[1], p[0] - q[0])
    res = {}
    def adiff(a, b): return abs((a - b + math.pi) % (2 * math.pi) - math.pi)
    for cn, c in cams.items():
        res[cn] = {}
        for layer_R in ('centre', 'D'):
            per = {}
            for g, cx, cy, d in objs:
                phi = math.atan2(cy, cx); true = bearing((cx, cy), c)
                if layer_R == 'centre': app = bearing((300 * math.cos(phi), 300 * math.sin(phi)), c)      # panorama a 300 m
                else:
                    R = 50.0 if d < 62 else 120.0; app = bearing((R * math.cos(phi), R * math.sin(phi)), c)  # couches D : 50 m (proche) / 120 m (milieu)
                per.setdefault(g, []).append(math.degrees(adiff(true, app)))
            res[cn][layer_R] = {g: dict(moyen=round(float(np.mean(v)), 1), max=round(float(np.max(v)), 1)) for g, v in per.items()}
    return res

def main():
    out = {}
    for opt in 'ABCDEF':
        od = os.path.join(OUT, 'rendus', opt)
        if not os.path.exists(os.path.join(od, 'stats.json')): continue
        st = json.load(open(os.path.join(od, 'stats.json'))); mm = {}
        for W in (832, 1600):
            for v in ('jeu', 'rot90'):
                try: mm['%s_%d' % (v, W)] = view_metrics(od, v, W)
                except Exception as e: mm['%s_%d' % (v, W)] = str(e)
        st['vues'] = mm; out[opt] = st
    out['parallaxe'] = parallax()
    json.dump(out, open(os.path.join(OUT, 'mesures.json'), 'w'), indent=1); print('ok', list(out))

if __name__ == '__main__': main()
