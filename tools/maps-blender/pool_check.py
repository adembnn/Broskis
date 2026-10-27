"""Mesures sur les rendus de la piscine (python systeme + Pillow + numpy) : contraste combattant/sol en niveaux de gris,
saturation du decor contre celle du combattant. Ajoute les resultats a reports/arenes-v1/piscine/mesures.txt.
Lancer : python tools/maps-blender/pool_check.py
"""
import os, sys
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reports', 'arenes-v1', 'piscine')

def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def sat(a):
    mx = a.max(axis=2); mn = a.min(axis=2)
    return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)

def dilate(m, k):
    out = m.copy()
    for _ in range(k):
        o = out.copy(); o[1:] |= out[:-1]; o[:-1] |= out[1:]; o[:, 1:] |= out[:, :-1]; o[:, :-1] |= out[:, 1:]; out = o
    return out

lines = ['', 'CONTRASTE ET SATURATION (pool_check.py, sur les rendus finaux)']
for f in sorted(os.listdir(OUT)):
    if not f.startswith('combat') or not f.endswith('_832x384.png'): continue
    a = np.asarray(Image.open(os.path.join(OUT, f)).convert('RGB')).astype(float) / 255
    h, w = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hero = (r > 0.55) & (g < 0.42) & (b < 0.35) & (r - g > 0.3)          # sweat rouge du heros
    n = int(hero.sum())
    if n < 80: lines.append(f'{f}: heros non detecte ({n} px)'); continue
    ring = dilate(hero, 14) & ~dilate(hero, 4)
    L = lum(a); lh = L[hero].mean(); lr = np.median(L[ring])
    S0 = sat(a); bot = np.zeros_like(hero); bot[int(h * 0.55):] = True
    fl = bot & ~dilate(hero, 6) & (S0 < 0.45)
    lf = np.median(L[fl])
    S = sat(a); sh = S[hero].mean()
    top = slice(0, int(h * 0.38)); bottom = slice(int(h * 0.55), h)
    lines.append(f'{f}: heros {n} px ({100 * n / (w * h):.1f} % de l image), luminance heros {lh:.2f} contre sol du tiers bas {lf:.2f} '
                 f'(ecart {100 * abs(lh - lf) / max(lf, 1e-6):.0f} %) ; contre l anneau voisin {lr:.2f} (pollue par l ombre du heros), saturation heros {sh:.2f}, saturation moyenne du sol (tiers bas) {S[bottom].mean():.2f}, '
                 f'du decor lointain (haut) {S[top].mean():.2f}')
    g = Image.fromarray((np.clip(L, 0, 1) * 255).astype('uint8')); g.save(os.path.join(OUT, f.replace('.png', '_gris.png')))
with open(os.path.join(OUT, 'mesures.txt'), 'a', encoding='utf8') as fh: fh.write('\n'.join(lines) + '\n')
print('\n'.join(lines))
