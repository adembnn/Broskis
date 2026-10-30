"""Lot 5 (piscine, #13) : mesures sur les captures moteur de tools/arenes/lot5-captures.mjs.
Usage : python -I tools/arenes/lot5-mesures.py <dossier de captures> [<dossier>...]   (un dossier = avant, apres...)
Sortie : saturation HSV et luminance du carrelage (sol_zenith), teinte de l'armure du Knight, contraste WCAG
cape rouge / carrelage en 4 modes de vision (normal, protanopie, deuteranopie, tritanopie ; matrices de Machado 2009, severite 1)."""
import sys, os
import numpy as np
from PIL import Image

def lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def hsv(rgb):
    x = rgb / 255.0
    mx, mn = x.max(-1), x.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-9), 0)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.zeros_like(mx)
    m = d > 1e-9
    h = np.where(m & (mx == r), ((g - b) / np.maximum(d, 1e-9)) % 6, h)
    h = np.where(m & (mx == g), (b - r) / np.maximum(d, 1e-9) + 2, h)
    h = np.where(m & (mx == b), (r - g) / np.maximum(d, 1e-9) + 4, h)
    return (h * 60) % 360, s, mx

MODES = {
    'normal': np.eye(3),
    'protanopie': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    'deuteranopie': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    'tritanopie': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}
def luminance(rgb_mean, mode):
    l = lin(np.array(rgb_mean, dtype=float))
    l = np.clip(MODES[mode] @ l, 0, 1)
    return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2]
def contraste(a, b, mode):
    la, lb = luminance(a, mode), luminance(b, mode)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def sol(img):
    h, s, v = hsv(img.astype(float))
    m = (h > 160) & (h < 200) & (s > 0.2) & (v > 0.45)       # carreaux aqua : ni joints blancs, ni ligne de nage bleue
    return m, img[m].astype(float).mean(0), s[m].mean(), float(np.median(s[m]))

def main():
    for d in sys.argv[1:]:
        print(f'== {d}')
        for res in ('1600x900', '832x384'):
            p = os.path.join(d, res, 'sol_zenith.png')
            if not os.path.exists(p): continue
            img = np.array(Image.open(p).convert('RGB'))
            m, mean, s_mean, s_med = sol(img)
            lum = luminance(mean, 'normal')
            print(f'{res} sol aqua : RGB moyen {tuple(int(x) for x in mean)}  S(HSV) moyenne {s_mean:.2f}  mediane {s_med:.2f}  luminance {lum:.2f}  ({m.sum()} px)')
        p = os.path.join(d, '1600x900', 'perso_knight_dos.png')
        if os.path.exists(p):
            img = np.array(Image.open(p).convert('RGB')).astype(float)
            h, s, v = hsv(img)
            casque = img[250:420, 690:920]; hh, ss, vv = h[250:420, 690:920], s[250:420, 690:920], v[250:420, 690:920]
            k = (vv > 0.35)
            hr = np.deg2rad(hh[k]); hue = (np.rad2deg(np.arctan2(np.sin(hr).mean(), np.cos(hr).mean())) % 360)
            print(f'casque Knight (dos) : RGB moyen {tuple(int(x) for x in casque[k].mean(0))}  teinte {hue:.0f} deg  S {ss[k].mean():.2f}')
            cape = (((h < 15) | (h > 345)) & (s > 0.7) & (v > 0.6)); cape[:, :700] = False; cape[:, 960:] = False; cape[:540] = False
            floor = np.zeros_like(cape); sub = img[600:900, 0:600]
            hs, ss2, vs = hsv(sub); mf = (hs > 160) & (hs < 200) & (ss2 > 0.2) & (vs > 0.45); floor[600:900, 0:600] = mf
            cm, fm = img[cape].mean(0), img[floor].mean(0)
            print(f'cape rouge : RGB {tuple(int(x) for x in cm)} ({cape.sum()} px) ; sol de la scene : RGB {tuple(int(x) for x in fm)} ({floor.sum()} px)')
            for mode in MODES: print(f'  contraste cape/sol {mode:13s} {contraste(cm, fm, mode):.2f}:1')
            tok = (0xAF, 0x43, 0x0B)
            for mode in MODES: print(f'  contraste vermillon #AF430B / sol {mode:13s} {contraste(tok, fm, mode):.2f}:1')
main()
