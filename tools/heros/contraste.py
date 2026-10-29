"""Contraste heros / sol mesure sur des captures du VRAI moteur, dans les 4 modes de vision (fiche #36).
Usage : python tools/heros/contraste.py reports/heros/moteur/mesures-localkid-archipel.json [--out sortie.txt]
Entree : le json ecrit par `engine-shot.mjs --mode measure` (une capture + la boite ecran du heros par ligne).
Methode (celle de reports/arenes-v1/style/mesures-textures.txt) : couleur du sweat = mediane des pixels vermillon dans la boite du heros
(hors encre, hors etoile creme) ; couleur du sol = mediane d'un anneau autour du heros, hors ombre portee ; contraste WCAG
(L1 + 0,05) / (L2 + 0,05) apres simulation du daltonisme (Machado 2009, severite 1,0) : normal, protanopie, deuteranopie, tritanopie.
Python systeme (numpy, Pillow)."""
import sys, json, colorsys
import numpy as np
from PIL import Image

MACHADO = {
    'protan': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    'deutan': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    'tritan': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}
MODES = ('normal', 'protan', 'deutan', 'tritan')
def to_lin(c): c = np.asarray(c, np.float64); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def to_srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
def lum(c): return float(to_lin(c) @ np.array([0.2126, 0.7152, 0.0722]))
def contrast(a, b): la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi + 0.05) / (lo + 0.05)
def simulate(c, mode): return np.asarray(c, np.float64) if mode == 'normal' else to_srgb(to_lin(c) @ MACHADO[mode].T)
def hexs(c): return '#%02X%02X%02X' % tuple(np.clip(np.round(np.asarray(c) * 255), 0, 255).astype(int))

def measure(entry):
    im = np.asarray(Image.open(entry['file']).convert('RGB'), np.float64) / 255
    b = entry['box']; sx = im.shape[1] / b['w']; sy = im.shape[0] / b['h']
    x0, x1, y0, y1 = int(b['x0'] * sx), int(b['x1'] * sx), int(b['y0'] * sy), int(b['y1'] * sy)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, im.shape[1]), min(y1, im.shape[0])
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    hero = im[y0:y1, x0:x1].reshape(-1, 3)
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in hero])
    sel = (hsv[:, 0] * 360 < 38) | (hsv[:, 0] * 360 > 350)
    sel &= (hsv[:, 1] > 0.55) & (hsv[:, 2] > 0.35) & (hero[:, 0] < 0.78)      # R < 200/255 : exclut la carte orange de l'arme tenue
    if sel.sum() < 30:
        return None
    hood = np.median(hero[sel], axis=0)
    h = y1 - y0; w = x1 - x0; m = int(0.30 * h)
    X0, X1, Y0, Y1 = max(x0 - m, 0), min(x1 + m, im.shape[1]), max(y0 - m, 0), min(y1 + m, im.shape[0])
    ring = np.ones((Y1 - Y0, X1 - X0), bool)
    g = int(0.06 * h)
    ring[max(y0 - g - Y0, 0):y1 + g - Y0, max(x0 - g - X0, 0):x1 + g - X0] = False
    px = im[Y0:Y1, X0:X1][ring]
    med = np.median(px, axis=0)
    ok = np.array([lum(p) for p in px]) > 0.85 * lum(med)         # hors ombre portee
    floor = np.median(px[ok], axis=0) if ok.sum() > 30 else med
    row = {m: contrast(simulate(hood, m), simulate(floor, m)) for m in MODES}
    dark = np.array([lum(p) for p in hero]) < 0.012                    # pixels d'encre (le contour) dans la boite du heros
    ink = np.median(hero[dark], axis=0) if dark.sum() > 20 else np.array([0.17, 0.11, 0.08])
    rowi = {m: contrast(simulate(ink, m), simulate(floor, m)) for m in MODES}
    return dict(file=entry['file'], hood=hexs(hood), floor=hexs(floor), contrast=row, ink=hexs(ink), contrast_ink=rowi, hero_px=(x1 - x0, y1 - y0), n_hood=int(sel.sum()))

if __name__ == '__main__':
    data = json.load(open(sys.argv[1]))
    out = []
    for e in data:
        r = measure(e)
        if r is None:
            out.append(f"{e['file'].split('/')[-1]}: heros masque par le decor ou hors cadre (aucune mesure)"); continue
        c = r['contrast']
        out.append(f"{r['file'].split('/')[-1]}  sweat {r['hood']}  sol {r['floor']}  heros {r['hero_px'][0]}x{r['hero_px'][1]} px  contraste normal {c['normal']:.2f}:1 | protan {c['protan']:.2f}:1 | deutan {c['deutan']:.2f}:1 | tritan {c['tritan']:.2f}:1  || contour {r['ink']} : normal {r['contrast_ink']['normal']:.1f} | protan {r['contrast_ink']['protan']:.1f} | deutan {r['contrast_ink']['deutan']:.1f} | tritan {r['contrast_ink']['tritan']:.1f}")
    txt = '\n'.join(out)
    print(txt)
    if '--out' in sys.argv:
        open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf8').write(txt + '\n')
