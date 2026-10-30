"""Outil de mise au point : liste les zones d'une case qui font echouer le critere C3 (motif < 24 px).
  python tex_cartoon_debug.py hsA h_up        (feuille hsA de tex-densite/_B1x, case h_up)
  python tex_cartoon_debug.py dd dd_bark
Imprime, pour chaque zone trop etroite : couleur, surface, petit cote et rectangle (y0:y1, x0:x1)."""
import os, sys, json
import numpy as np
import scipy.ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tex_cartoon_audit as AU

def main(sheet, name):
    X = AU.XDIR; lay = json.load(open(os.path.join(X, 'dd.json' if sheet == 'dd' else 'hs.json') if sheet in ('dd', 'hsA', 'hsB', 'hsC') else os.path.join(X, 'layout.json')))
    rect = lay[name] if sheet in ('dd', 'hsA', 'hsB', 'hsC') else lay[sheet][name]; x, y, w, h = rect
    img = AU.load(os.path.join(X, sheet + '.png'))[y:y + h, x:x + w]; a = img[..., 3] > 0.5; px = img[..., :3][a]
    cent, wt, _ = AU.clusters(px); major = [i for i in range(len(wt)) if wt[i] >= 0.015]; cent = cent[major]
    lab = -np.ones(a.shape, int); lab[a] = ((px[:, None] - cent[None]) ** 2).sum(-1).argmin(1); st = np.ones((5, 5), bool)
    print(name, 'couleurs', [(tuple((c * 255).astype(int)), round(float((lab == i).mean()), 3)) for i, c in enumerate(cent)])
    for i in range(len(cent)):
        if AU.lum(cent[i][None])[0] ** (1 / 2.2) < 0.18: continue
        mo = nd.binary_opening(lab == i, structure=st); comp, nc = nd.label(mo)
        for j, sl in enumerate(nd.find_objects(comp)):
            ar = (comp[sl] == j + 1).sum(); side = min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)
            if (ar >= 1500 and side < 24) or (400 <= ar < 1500 and side * 2 < 24): print('  zone', tuple((cent[i] * 255).astype(int)), 'aire', ar, 'cote', side, 'y', sl[0].start, sl[0].stop, 'x', sl[1].start, sl[1].stop)

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
