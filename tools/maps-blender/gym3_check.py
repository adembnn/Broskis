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

lines = ['', 'CONTRASTE ET SATURATION (gym3_check.py, sur les rendus 832x384 finaux)',
         'teinte du heros #E0452B = %.0f deg ; teinte de l etoile bleu marine #2A4878 = %.0f deg (ecart %.0f deg)' % (
             colorsys.rgb_to_hsv(0xE0 / 255, 0x45 / 255, 0x2B / 255)[0] * 360, colorsys.rgb_to_hsv(0x2A / 255, 0x48 / 255, 0x78 / 255)[0] * 360,
             abs(colorsys.rgb_to_hsv(0x2A / 255, 0x48 / 255, 0x78 / 255)[0] * 360 - colorsys.rgb_to_hsv(0xE0 / 255, 0x45 / 255, 0x2B / 255)[0] * 360))]
for f in sorted(os.listdir(OUT)):
    if not f.startswith('combat') or not f.endswith('_832x384.png'): continue
    a = np.asarray(Image.open(os.path.join(OUT, f)).convert('RGB')).astype(float) / 255
    h, w = a.shape[:2]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    L = lum(a)
    Image.fromarray((np.clip(L, 0, 1) * 255).astype('uint8')).save(os.path.join(OUT, f.replace('.png', '_gris.png')))
    hero = (r > 0.55) & (g < 0.42) & (b < 0.35) & (r - g > 0.3)
    bot = (r > 0.72) & (g > 0.45) & (g < 0.80) & (b < 0.38) & (r - b > 0.4) & ~hero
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
