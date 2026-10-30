"""Mesures du test de textures cartoon (python systeme : numpy + Pillow, pas Blender).
  python tex_cartoon_mesures.py            -> ecrit reports/arenes-v1/style/mesures-textures.txt et planche de simulation de daltonisme
Mesures : (1) par surface (cases des feuilles de textures) : nb de couleurs dominantes, saturation moyenne, energie haute frequence ;
          (2) par rendu : saturation et valeur moyennes, part de pixels S > 60 %, V < 30 %, familles de teinte (cases de 30 deg a >= 8 % des pixels colores),
              contraste de luminance WCAG heros / sol en couleur, en niveaux de gris et sous protanopie, deuteranopie, tritanopie (matrices Vienot et Machado, RGB lineaire).
Le « sol » = anneau de 18 a 60 px autour du masque du heros (hors autres personnages : pixels de teinte bleue ou jaune de bot exclus par la mediane).
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(HERE, 'pool-tex'); TEXOUT = os.path.join(HERE, 'tex-cartoon-test')
REND = os.path.join(REPO, 'reports', 'arenes-v1', 'style', 'rendus-textures'); STYLE = os.path.join(REPO, 'reports', 'arenes-v1', 'style')

# ------------------------------------------------------------------ couleur
def lin(c): c = np.asarray(c, np.float64); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def enc(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def Y(rgb): l = lin(rgb); return l[..., 0] * 0.2126 + l[..., 1] * 0.7152 + l[..., 2] * 0.0722
def wcag(y1, y2): a, b = max(y1, y2), min(y1, y2); return (a + 0.05) / (b + 0.05)
def hsv(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn; s = np.where(mx > 0, d / np.maximum(mx, 1e-9), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(d == 0, 0, np.where(mx == r, ((g - b) / np.maximum(d, 1e-9)) % 6, np.where(mx == g, (b - r) / np.maximum(d, 1e-9) + 2, (r - g) / np.maximum(d, 1e-9) + 4))) * 60
    return h, s, mx
def lab(rgb):
    l = lin(rgb); M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]); xyz = l @ M.T / np.array([0.95047, 1, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def dE(a, b): return float(np.linalg.norm(lab(np.asarray(a)) - lab(np.asarray(b))))

# simulation du daltonisme (RGB lineaire)
M_LMS = np.array([[17.8824, 43.5161, 4.11935], [3.45565, 27.1554, 3.86714], [0.0299566, 0.184309, 1.46709]]); M_INV = np.linalg.inv(M_LMS)
VIENOT = {'protan': np.array([[0, 2.02344, -2.52581], [0, 1, 0], [0, 0, 1]]), 'deutan': np.array([[1, 0, 0], [0.494207, 0, 1.24827], [0, 0, 1]])}
MACHADO = {'protan': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
           'deutan': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
           'tritan': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]])}
def simulate(rgb, kind):
    """rgb sRGB 0..1 (..., 3). protan, deutan : Vienot 1999 ; tritan : Machado 2009 (severite 1). Retourne du sRGB."""
    l = lin(rgb)
    if kind == 'normal': return np.clip(rgb, 0, 1)
    if kind == 'gray': g = Y(rgb); return np.repeat(enc(g)[..., None], 3, -1)
    if kind in VIENOT: out = (l @ M_LMS.T) @ VIENOT[kind].T @ M_INV.T
    else: out = l @ MACHADO[kind].T
    return enc(np.clip(out, 0, 1))
VIEWS = ('normal', 'protan', 'deutan', 'tritan', 'gray')

# ------------------------------------------------------------------ textures
SURF = {'bassin : carreaux, lignes, margelle': [('terrain', k) for k in ('tile_a', 'tile_b', 'tile_c', 'tile_d', 'navy', 'coping_a', 'coping_b')],
        'facades : briques, fenetres, toits': [('city', k) for k in ('fac_brick', 'fac_plaster', 'fac_block', 'fac_stucco', 'roof_tiles', 'roof_tar')],
        'plage de beton et grillage': [('terrain', k) for k in ('concrete_a', 'concrete_b', 'concrete_c')] + [('props', 'chainlink')]}

def cells(set_dir, lay, sheet, key):
    a = np.asarray(Image.open(os.path.join(set_dir, sheet + '.png')).convert('RGBA'), np.float32) / 255
    x, y, w, h = lay[sheet][key]; c = a[y:y + h, x:x + w]
    if key == 'navy': c = c[4:66]                   # seulement la bande de la ligne de nage
    return c

def dominant(px, thr=40 / 441, share=0.03):
    q = (px * 31).round().astype(int); keys, cnt = np.unique(q.reshape(-1, 3), axis=0, return_counts=True); order = np.argsort(-cnt); cent = []; w = []
    for i in order:
        c = keys[i] / 31
        for j, cc in enumerate(cent):
            if np.linalg.norm(c - cc) < thr: w[j] += cnt[i]; break
        else: cent.append(c); w.append(cnt[i])
    w = np.array(w) / cnt.sum(); return int((w >= share).sum()), int((w >= 0.01).sum())

def hf(L):
    """energie haute frequence : |L - flou 5x5| (0..255). Retourne (mediane, % de pixels > 2/255 hors contours)."""
    im = Image.fromarray((L * 255).astype(np.uint8)); bl = np.asarray(im.filter(ImageFilter.BoxBlur(2)), np.float32) / 255
    d = np.abs(L - bl); gx = np.abs(np.diff(L, axis=1, prepend=L[:, :1])); gy = np.abs(np.diff(L, axis=0, prepend=L[:1]))
    edge = Image.fromarray((((gx > 0.08) | (gy > 0.08)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)); free = np.asarray(edge) == 0
    return float(np.median(d) * 255), float((d[free] > 2 / 255).mean() * 100) if free.any() else 0.0

def tex_measures(name, set_dir, lay):
    lines = [f'  [{name}]']
    for surf, keys in SURF.items():
        px = []; Ls = []
        for sh, k in keys:
            c = cells(set_dir, lay, sh, k); m = c[..., 3] > 0.5
            rgb = c[..., :3]; px.append(rgb[m]); Ls.append(Y(rgb) ** (1 / 2.2))
        P = np.concatenate(px); h_, s_, v_ = hsv(P); n3, n1 = dominant(P)
        hm = np.median([hf(np.asarray(l, np.float32))[0] for l in Ls]); hp = np.mean([hf(np.asarray(l, np.float32))[1] for l in Ls])
        lines.append(f'    {surf:38s} couleurs dominantes (>=3 %) {n3:2d} (>=1 % : {n1:2d}) | saturation moy {s_.mean() * 100:4.0f} % | HF mediane {hm:4.2f}/255 | pixels bruites hors contours {hp:4.1f} %')
    return lines

# ------------------------------------------------------------------ rendus
def load(path): return np.asarray(Image.open(path).convert('RGB'), np.float32) / 255

def ring(mask, r0, r1):
    """Anneau entre r0 et r1 px autour du masque (calcule a 1/4 de resolution : les filtres a grand noyau de Pillow sont tres lents)."""
    sm = Image.fromarray((mask * 255).astype(np.uint8)); w, h = sm.size; q = sm.resize((w // 4, h // 4), Image.NEAREST)
    a = np.asarray(q.filter(ImageFilter.MaxFilter(2 * (r0 // 4) + 1))) > 0; b = np.asarray(q.filter(ImageFilter.MaxFilter(2 * (r1 // 4) + 1))) > 0
    m = Image.fromarray(((b & ~a) * 255).astype(np.uint8)).resize((w, h), Image.NEAREST); return np.asarray(m) > 0

def render_measures(tag, d):
    p = os.path.join(d, 'combat1_1600.png'); mp = os.path.join(d, 'masque_heros.png')
    img = load(p); out = {}
    h_, s_, v_ = hsv(img)
    out['sat_moy'] = s_.mean() * 100; out['val_moy'] = v_.mean() * 100; out['s60'] = (s_ > 0.6).mean() * 100; out['v30'] = (v_ < 0.3).mean() * 100
    colored = s_ > 0.2; fam = np.histogram(h_[colored], bins=12, range=(0, 360))[0] / max(1, colored.sum()); out['familles'] = int((fam >= 0.08).sum()); out['fam_max'] = fam.max() * 100
    out['fam_detail'] = ', '.join(f'{int(i * 30)}-{int(i * 30 + 30)}:{f * 100:.0f}%' for i, f in enumerate(fam) if f >= 0.08)
    a = np.asarray(Image.open(mp).convert('RGBA'))[..., 3] > 128
    out['hero_px'] = int(a.sum())
    if a.sum() > 50:
        er = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 0        # interieur : sans le contour d'encre
        body = er & (img[..., 0] > img[..., 2] * 1.5) & (img[..., 0] > img[..., 1] * 1.3)                           # pull : teinte chaude
        if body.sum() < 30: body = er
        flo = ring(a, 18, 60) & ~np.isclose(img.sum(-1), 0)
        for v in VIEWS:
            s = simulate(img, v); yb = float(np.median(Y(s[body]))); yf = float(np.median(Y(s[flo])))
            ol = a & ~er; yo = float(np.median(Y(s[ol])))
            out[f'c_{v}'] = wcag(yb, yf); out[f'o_{v}'] = wcag(yo, yf); out[f'yb_{v}'] = yb; out[f'yf_{v}'] = yf
        out['body_rgb'] = np.median(img[body], axis=0); out['floor_rgb'] = np.median(img[flo], axis=0)
    return out

def main():
    L = ['MESURES du test de textures cartoon (python tex_cartoon_mesures.py)', '']
    L.append('1. TEXTURES (feuilles terrain / city / props, cases des surfaces retexturees)')
    lay0 = json.load(open(os.path.join(SRC, 'layout.json')))
    L += tex_measures('AVANT (actuel)', SRC, lay0)
    for S in ('A', 'B', 'C', 'B1', 'B2'):
        d = os.path.join(TEXOUT, S)
        if os.path.exists(os.path.join(d, 'terrain.png')): L += tex_measures(S, d, json.load(open(os.path.join(d, 'layout.json'))))
    L += ['', '2. RENDUS combat1 1600x900 (camera de jeu) : couleurs et contraste heros / sol (WCAG : (L1+0,05)/(L2+0,05), pull du heros hors contour)',
          '   cibles (Adem, passe 3) : saturation moy 45-55 %, S>60 % : 15-30 %, pas de rose ni de violet, >= 4 familles de teinte (hors rose et violet) ; contraste heros/sol >= 3:1 dans les 4 vues']
    for tag in sorted(os.listdir(REND)):
        d = os.path.join(REND, tag)
        if not os.path.isdir(d) or not os.path.exists(os.path.join(d, 'combat1_1600.png')): continue
        o = render_measures(tag, d)
        L.append(f'  [{tag}] sat moy {o["sat_moy"]:.0f} % | V moy {o["val_moy"]:.0f} % | S>60 % : {o["s60"]:.0f} % | V<30 % : {o["v30"]:.0f} % | familles de teinte {o["familles"]} ({o["fam_detail"]}) | plus grosse {o["fam_max"]:.0f} %')
        if 'c_normal' in o:
            L.append('      contraste pull heros / sol : ' + ' | '.join(f'{v} {o["c_" + v]:.2f}:1' for v in VIEWS) + '   (Y pull / sol normal : %.2f / %.2f)' % (o['yb_normal'], o['yf_normal']))
            L.append('      contraste contour d\'encre / sol : ' + ' | '.join(f'{v} {o["o_" + v]:.1f}:1' for v in VIEWS))
            L.append('      pull rgb %s ; sol rgb %s' % (np.round(o['body_rgb'] * 255).astype(int).tolist(), np.round(o['floor_rgb'] * 255).astype(int).tolist()))
    os.makedirs(STYLE, exist_ok=True); open(os.path.join(STYLE, 'mesures-textures.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__': main()
