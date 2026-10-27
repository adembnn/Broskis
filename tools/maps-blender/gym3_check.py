"""Mesures sur les rendus du gymnase (python systeme + Pillow + numpy) : contraste des combattants contre leur voisinage (niveaux de gris
et rapport de contraste WCAG), saturation du decor contre celle des combattants, part de l'image occupee ; ecrit les versions en niveaux
de gris et ajoute les resultats a reports/arenes-v1/gymnase/mesures.txt.
Lancer : python tools/maps-blender/gym3_check.py
"""
import os, sys, colorsys
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reports', 'arenes-v1', 'gymnase')

def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]            # luminance de rendu (sRGB)
def lumlin(a):
    l = lin(a); return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]
def sat(a):
    mx = a.max(axis=2); mn = a.min(axis=2); return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
def dilate(m, k):
    out = m.copy()
    for _ in range(k):
        o = out.copy(); o[1:] |= out[:-1]; o[:-1] |= out[1:]; o[:, 1:] |= out[:, :-1]; o[:, :-1] |= out[:, 1:]; out = o
    return out

FLAT_STD = 0.012
lines = ['', 'CONTRASTE ET SATURATION (gym3_check.py, sur les rendus 832x384 finaux)',
         'teinte du heros #E0452B = %.0f deg ; teinte de l etoile bleu marine #2A4878 = %.0f deg (ecart %.0f deg)' % (
             colorsys.rgb_to_hsv(0xE0 / 255, 0x45 / 255, 0x2B / 255)[0] * 360, colorsys.rgb_to_hsv(0x2A / 255, 0x48 / 255, 0x78 / 255)[0] * 360,
             abs(colorsys.rgb_to_hsv(0x2A / 255, 0x48 / 255, 0x78 / 255)[0] * 360 - colorsys.rgb_to_hsv(0xE0 / 255, 0x45 / 255, 0x2B / 255)[0] * 360))]
import json
lay = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gym3-tex', 'layout.json')))
dec = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gym3-tex', 'decals.png')).convert('RGBA')).astype(float) / 255
nominal = {'fan_a': '#2B5BA0', 'fan_b': '#2F6E5A', 'fan_c': '#8E8A80'}
for k in ('fan_a', 'fan_b', 'fan_c'):
    x, y, w, h = lay['decals'][k]; sub = dec[y:y + h, x:x + w, :3]; col = sub[int(h * 0.88), int(w * 0.5)]
    hsv_s = colorsys.rgb_to_hsv(*col)[1]; nom = colorsys.rgb_to_hsv(*[int(nominal[k][i:i + 2], 16) / 255 for i in (1, 3, 5)])[1]
    lines.append(f'fans en carton, decalque {k} : saturation du maillot {hsv_s:.2f} contre {nom:.2f} d origine (desaturation {100 * (1 - hsv_s / nom):.0f} %)')
for f in sorted(os.listdir(OUT)):
    if not f.startswith('combat') or not f.endswith('_832x384.png'): continue
    a = np.asarray(Image.open(os.path.join(OUT, f)).convert('RGB')).astype(float) / 255
    h, w = a.shape[:2]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    L = lum(a)
    Image.fromarray((np.clip(L, 0, 1) * 255).astype('uint8')).save(os.path.join(OUT, f.replace('.png', '_gris.png')))
    # aplats : ecart-type de luminance par bloc de 8 px ; plus grande zone connexe de blocs plats, en % de l'ecran
    bs = 8; hb, wb = h // bs, w // bs
    blk = L[:hb * bs, :wb * bs].reshape(hb, bs, wb, bs).swapaxes(1, 2).reshape(hb, wb, -1)
    flat = blk.std(axis=2) < FLAT_STD
    seen = np.zeros_like(flat); best = 0; bbox = None
    for i0 in range(hb):
        for j0 in range(wb):
            if flat[i0, j0] and not seen[i0, j0]:
                st = [(i0, j0)]; seen[i0, j0] = True; cnt = 0; ii = []; jj = []
                while st:
                    i, j = st.pop(); cnt += 1; ii.append(i); jj.append(j)
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        a2, b2 = i + di, j + dj
                        if 0 <= a2 < hb and 0 <= b2 < wb and flat[a2, b2] and not seen[a2, b2]: seen[a2, b2] = True; st.append((a2, b2))
                if cnt > best: best = cnt; bbox = (min(jj) * bs, min(ii) * bs, max(jj) * bs, max(ii) * bs)
    pct = 100 * best * bs * bs / (w * h)
    lines.append(f'AUDIT APLATS {f} : plus grande zone plate (ecart-type local < {FLAT_STD}) {pct:.1f} % de l ecran {"(OK, limite 3 %)" if pct <= 3 else "(TROP GRANDE, limite 3 %) boite " + str(bbox)}')
    # grille commune piscine / gymnase : valeurs, saturation, familles chaude et froide, tiers haut
    mx_ = a.max(axis=2); mn_ = a.min(axis=2); Sat = np.where(mx_ > 0, (mx_ - mn_) / np.maximum(mx_, 1e-6), 0)
    hue = np.zeros((h, w)); d_ = np.maximum(mx_ - mn_, 1e-6)
    hue = np.where(mx_ == r, ((g - b) / d_) % 6, np.where(mx_ == g, (b - r) / d_ + 2, (r - g) / d_ + 4)) * 60
    colored = Sat > 0.15
    cool = colored & (hue >= 150) & (hue <= 270); warm = colored & ((hue <= 70) | (hue >= 330))
    heroM = (Sat > 0.42) & (r > 0.28) & ((hue <= 14) | (hue >= 350)) & (r - g > 0.18)
    redor = (Sat > 0.5) & (mx_ > 0.3) & ((hue <= 40) | (hue >= 345)) & ~dilate(heroM, 6)
    gridl = (f'GRILLE {f} : luminance moyenne {L.mean():.2f} (cible 0,40-0,55) ; 95e centile {np.percentile(L, 95):.2f} (cible <= 0,75) ; saturation moyenne {Sat.mean():.2f} (cible 0,22-0,35) ; '
             f'froid {100 * cool.sum() / max(colored.sum(), 1):.0f} % des pixels colores (cible >= 70) ; chaud {100 * warm.sum() / (w * h):.1f} % de l ecran (cible <= 10) ; rouge/orange hors heros {100 * redor.sum() / (w * h):.2f} % ; '
             f'ecart-type de luminance du tiers haut {L[:h // 3].std():.3f} (cible <= 0,08)')
    lines.append(gridl)
    hero = (Sat > 0.42) & (r > 0.28) & ((hue <= 14) | (hue >= 350)) & (r - g > 0.18)
    bot = (Sat > 0.55) & (r > 0.4) & (hue >= 38) & (hue <= 58) & ~hero
    res = []
    for name, m in (('heros', hero), ('bot', bot)):
        n = int(m.sum())
        if n < 40: res.append(f'{name} non detecte ({n} px)'); continue
        ring = dilate(m, 12) & ~dilate(m, 3) & ~hero & ~bot if name == 'heros' else dilate(m, 12) & ~dilate(m, 3) & ~hero & ~bot
        lm = L[m].mean(); lr = np.median(L[ring])
        cm = lumlin(a)[m].mean(); cr = np.median(lumlin(a)[ring])
        ratio = (max(cm, cr) + 0.05) / (min(cm, cr) + 0.05)
        res.append(f'{name} {n} px ({100 * n / (w * h):.1f} %), luminance {lm:.2f} contre voisinage {lr:.2f} (ecart {abs(lm - lr):.2f}), rapport de contraste {ratio:.2f}:1')
    S = sat(a); top = slice(0, int(h * 0.38)); bottom = slice(int(h * 0.55), h)
    sh = S[hero].mean() if hero.sum() > 40 else float('nan')
    res.append(f'saturation heros {sh:.2f}, sol (tiers bas) {S[bottom].mean():.2f}, decor lointain (haut) {S[top].mean():.2f}')
    lines.append(f + ' : ' + ' ; '.join(res))
with open(os.path.join(OUT, 'mesures.txt'), 'a', encoding='utf8') as fh: fh.write('\n'.join(lines) + '\n')
print('\n'.join(lines))
