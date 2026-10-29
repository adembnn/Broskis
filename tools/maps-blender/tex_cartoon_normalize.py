"""Normalisation « tout est cartoon » des feuilles de textures de la scene (python systeme : numpy, scipy ; lancee entre l'ecriture des feuilles par Blender et les rendus).
  python tex_cartoon_normalize.py          -> reecrit EN PLACE les feuilles de tex-densite/_B1x (terrain, props, decals, city, sky, dd, hsA-C) et tex-densite/density.png
Chaque case est ramenee a 5 couleurs plates au plus : lissage median (le grain disparait), k-means (couleurs), traits et miettes de moins de 5 px absorbes par leur voisin,
au plus 3 tons par teinte (base, eclat, ombre ; si la case n'en a qu'un, un eclat en haut et une ombre en bas sont peints), contour d'encre de 4 px entre formes de teintes ou de valeurs tres differentes.
Le ciel est traite d'un seul bloc (bandes de couleur et nuages a contour). Les cases deja propres ne changent presque pas.
"""
import os, sys, json
import numpy as np
from PIL import Image
import scipy.ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tex_cartoon_audit as AU

HERE = os.path.dirname(os.path.abspath(__file__)); XDIR = os.path.join(HERE, 'tex-densite', '_B1x'); DENS = os.path.join(HERE, 'tex-densite')
INK = np.array([27, 23, 53], np.float64) / 255

def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def L_of(c): l = lin(np.asarray(c, np.float64)); return (l[..., 0] * 0.2126 + l[..., 1] * 0.7152 + l[..., 2] * 0.0722) ** (1 / 2.2)
def hsv1(c):
    c = np.asarray(c, np.float64); mx, mn = c.max(), c.min(); d = mx - mn; s = d / mx if mx > 0 else 0
    if d == 0: return 0.0, s, mx
    r, g, b = c
    h = (((g - b) / d) % 6 if mx == r else ((b - r) / d + 2 if mx == g else (r - g) / d + 4)) * 60
    return h, s, mx
def hd(a, b): d = abs(a - b) % 360; return min(d, 360 - d)

def kmeans(px, k, iters=8, seed=1):
    rng = np.random.default_rng(seed); sub = px if len(px) <= 30000 else px[rng.choice(len(px), 30000, replace=False)]
    q = (sub * 15).round().astype(np.int32); keys, cnt = np.unique(q, axis=0, return_counts=True); order = np.argsort(-cnt); cent = []
    for i in order:
        c = keys[i] / 15.0
        if all(np.linalg.norm(c - cc) > 0.16 for cc in cent): cent.append(c)
        if len(cent) == k: break
    cent = np.array(cent)
    for _ in range(iters):
        lab = ((sub[:, None, :] - cent[None]) ** 2).sum(-1).argmin(1)
        for j in range(len(cent)):
            m = lab == j
            if m.any(): cent[j] = sub[m].mean(0)
    return cent

def merge_tones(cent, wt, maxtones=3):
    """Au plus `maxtones` tons par teinte : on fusionne les deux plus proches en valeur."""
    cent = [c.copy() for c in cent]; wt = list(wt); mapping = list(range(len(cent)))
    def fam(c):
        h, s, v = hsv1(c); return ('n', 0) if s < 0.25 else ('c', h)
    changed = True
    while changed:
        changed = False; groups = []
        for i, c in enumerate(cent):
            if c is None: continue
            f = fam(c)
            for g in groups:
                f0 = fam(cent[g[0]])
                if f0[0] == f[0] and (f[0] == 'n' or hd(f0[1], f[1]) < 35): g.append(i); break
            else: groups.append([i])
        for g in groups:
            if len(g) > maxtones:
                g2 = sorted(g, key=lambda i: L_of(cent[i])); best = min(range(len(g2) - 1), key=lambda t: L_of(cent[g2[t + 1]]) - L_of(cent[g2[t]])); a, b = g2[best], g2[best + 1]
                w = wt[a] + wt[b]; cent[a] = (cent[a] * wt[a] + cent[b] * wt[b]) / w; wt[a] = w; cent[b] = None; wt[b] = 0
                mapping = [a if m == b else m for m in mapping]; changed = True; break
    keep = [i for i in range(len(cent)) if cent[i] is not None]; idx = {i: n for n, i in enumerate(keep)}
    return np.array([cent[i] for i in keep]), [idx[m] for m in mapping]

def cleanup(lab, valid, n, minarea=400, ope=5):
    """Retire traits fins (< 5 px) et miettes (< 400 px2), rend chaque pixel retire a son plus proche voisin garde."""
    keep = np.zeros(lab.shape, bool); st = np.ones((ope, ope), bool)
    for j in range(n):
        m = lab == j; mo = nd.binary_opening(m, structure=st)
        comp, nc = nd.label(mo)
        if nc:
            sizes = nd.sum(mo, comp, index=np.arange(1, nc + 1)); good = np.isin(comp, np.where(sizes >= minarea)[0] + 1); keep |= good
    keep &= valid
    if keep.sum() < 50: return lab
    idx = nd.distance_transform_edt(~keep, return_distances=False, return_indices=True); out = lab[idx[0], idx[1]]
    out[~valid] = -1; return out

def normalize(rgba, kmax=5, ink=True, minarea=400, tone_bands=True, ope=5, smooth=True):
    a = rgba[..., 3] > 0.5; out = rgba.copy(); out[..., 3] = a.astype(np.float32)
    if a.mean() < 0.02: return out
    rgb = rgba[..., :3].astype(np.float64); sm = nd.median_filter(rgb, size=(5, 5, 1)); px = sm[a]
    cent = kmeans(px, kmax); lab_px = ((px[:, None, :] - cent[None]) ** 2).sum(-1).argmin(1); wt = np.bincount(lab_px, minlength=len(cent)) / len(px)
    cent, mp = merge_tones(cent, wt); lab_px = np.array(mp)[lab_px]
    lab = -np.ones(a.shape, np.int32); lab[a] = lab_px; n = len(cent)
    lab = cleanup(lab, a, n, minarea, ope)
    wts = np.array([(lab == j).sum() for j in range(n)], float); wts /= max(1, wts.sum())
    # un seul ton pour la teinte principale : on peint un eclat en haut et une ombre en bas (3 tons)
    if tone_bands:
        order = np.argsort(-wts); main = order[0]; hm = hsv1(cent[main]); same = [j for j in range(n) if wts[j] > 0.02 and ((hm[1] < 0.25 and hsv1(cent[j])[1] < 0.25) or (hm[1] >= 0.25 and hsv1(cent[j])[1] >= 0.25 and hd(hm[0], hsv1(cent[j])[0]) < 35)) and L_of(cent[j]) >= 0.18]
        if len(same) < 2:
            ys, xs = np.nonzero(lab == main); y0, y1 = ys.min(), ys.max(); hh = max(1, y1 - y0)
            hi = np.clip(cent[main] + (1 - cent[main]) * 0.5, 0, 1); sh = np.clip(cent[main] * 0.62, 0, 1)
            cent = np.vstack([cent, hi, sh]); top = (lab == main) & (np.arange(a.shape[0])[:, None] < y0 + 0.30 * hh); bot = (lab == main) & (np.arange(a.shape[0])[:, None] > y0 + 0.76 * hh)
            lab[top] = n; lab[bot] = n + 1; n += 2
    res = np.zeros(a.shape + (3,), np.float64); res[a] = cent[lab[a]]
    inkmask = None
    if ink:
        H = [hsv1(c) for c in cent]; Ls = L_of(cent); pair = np.zeros((n, n), bool)
        for i in range(n):
            for j in range(n):
                hi_, hj_ = H[i], H[j]; same_h = (hi_[1] < 0.25 and hj_[1] < 0.25) or (hi_[1] >= 0.25 and hj_[1] >= 0.25 and hd(hi_[0], hj_[0]) < 35)
                pair[i, j] = (not same_h) or abs(Ls[i] - Ls[j]) > 0.35      # frontieres retenues : teintes differentes ou valeurs tres differentes
        keep = np.zeros(a.shape, bool)
        l0, l1 = lab[:, :-1], lab[:, 1:]; ok = (l0 >= 0) & (l1 >= 0) & (l0 != l1); ok[ok] = pair[l0[ok], l1[ok]]; keep[:, :-1] |= ok
        l0, l1 = lab[:-1, :], lab[1:, :]; ok = (l0 >= 0) & (l1 >= 0) & (l0 != l1); ok[ok] = pair[l0[ok], l1[ok]]; keep[:-1, :] |= ok
        keep = nd.binary_dilation(keep, iterations=2) & a
        res[keep] = INK; inkmask = keep
    out[..., :3] = np.clip(res, 0, 1)
    if smooth: out = smooth_edges(out, lab, inkmask, cent, rgba[..., 3], a)
    return out

def smooth_edges(out, lab, inkmask, cent, alpha0, a, up=4, sigma=5.0):
    """Bords lisses (suréchantillonnage) : chaque ton (et l'encre) devient un masque flou a 4x la resolution, le ton dominant gagne en chaque point (escaliers lisses, coins arrondis),
    puis reduction 4x par moyenne : les bords sont anti-aliasses, l'encre garde son epaisseur. Les formes de la case ne changent pas."""
    h, w = a.shape; n = len(cent); ink_id = n
    stack = np.zeros((n + 1, h, w), np.float32)
    for j in range(n): stack[j] = (lab == j)
    if inkmask is not None: stack[ink_id] = inkmask; stack[:n] *= (~inkmask)[None]
    Z = nd.zoom(stack, (1, up, up), order=1); Z = nd.gaussian_filter(Z, (0, sigma, sigma)); Z[ink_id] += 0.12
    L4 = Z.argmax(0); palette = np.vstack([cent, INK[None, :]])
    c4 = palette[L4]
    a4 = nd.gaussian_filter(nd.zoom(alpha0.astype(np.float32), up, order=1), sigma * 0.6) > 0.5
    af = a4.astype(np.float32); c4 = c4 * af[..., None]
    H, W = h * up, w * up
    sa = af.reshape(h, up, w, up).mean((1, 3)); sc = c4.reshape(h, up, w, up, 3).mean((1, 3))
    rgb = np.where(sa[..., None] > 0.01, sc / np.maximum(sa[..., None], 1e-6), 0)
    res = out.copy(); res[..., :3] = np.clip(rgb, 0, 1); res[..., 3] = sa
    return res

def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float64) / 255
def save(p, arr): Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(p)

STATS = {'cases': 0, 'normalisees': 0, 'ratees': []}
def fixcell(cell, name, scale=1.0):
    """Ne touche que les cases qui echouent a l'audit ; essaie k = 5 puis 4 puis 3 couleurs, d'abord a bords lisses (suréchantillonne), puis (seulement si l'audit refuse) a bords nets ; garde la meilleure."""
    STATS['cases'] += 1; r0 = AU.audit_cell(cell.astype(np.float32), scale)
    if r0['verdict'] != 'FAIL': return cell
    STATS.setdefault('noms', []).append((name, r0['fails']))
    best = (len(r0['fails']), cell)
    for kmax, ma, ope in ((5, 400, 5), (4, 400, 9), (4, 800, 11), (3, 1500, 13), (3, 2500, 17), (2, 3000, 21)):
        for sm in (True, False):
            n = normalize(cell, kmax=kmax, minarea=ma, ope=ope, smooth=sm); r = AU.audit_cell(n.astype(np.float32), scale)
            if len(r['fails']) < best[0]: best = (len(r['fails']), n)
            if r['verdict'] != 'FAIL':
                STATS['normalisees'] += 1; STATS.setdefault('nets', []).append(name) if not sm else None; return n
    STATS['ratees'].append((name, AU.audit_cell(best[1].astype(np.float32), scale)['fails'])); STATS['normalisees'] += 1; return best[1]

def do_sheet(path, rects, **kw):
    arr = load(path); nm = os.path.basename(path)
    for (x, y, w, h) in rects: arr[y:y + h, x:x + w] = fixcell(arr[y:y + h, x:x + w], '%s@%d,%d' % (nm, x, y))
    save(path, arr)

def grid(n, cw=256, ch=256): return [(i * cw, j * ch, cw, ch) for j in range(n // ch) for i in range(n // cw)]

def main():
    lay = json.load(open(os.path.join(XDIR, 'layout.json')))
    for sh in ('terrain', 'props', 'city'):
        rects = []; seen = set()
        for k, r in lay[sh].items():
            if tuple(r) in seen: continue
            seen.add(tuple(r)); rects.append(tuple(r))
        do_sheet(os.path.join(XDIR, sh + '.png'), rects)
    import pool_signs_b2 as SG
    dec = load(os.path.join(XDIR, 'decals.png')); SG.paint_decals(dec, lay['decals']); save(os.path.join(XDIR, 'decals.png'), dec)       # affiches et panneaux redessines nets (cases qui passent l'audit : la normalisation n'y touche pas)
    do_sheet(os.path.join(XDIR, 'decals.png'), [tuple(r) for r in lay['decals'].values()])
    do_sheet(os.path.join(XDIR, 'dd.png'), [tuple(r) for r in json.load(open(os.path.join(XDIR, 'dd.json'))).values()])
    hsr = [tuple(r) for r in json.load(open(os.path.join(XDIR, 'hs.json'))).values()]
    for v in 'ABC': do_sheet(os.path.join(XDIR, 'hs%s.png' % v), hsr)
    do_sheet(os.path.join(DENS, 'density.png'), [tuple(r) for r in json.load(open(os.path.join(DENS, 'layout.json'))).values()])
    import tex_cartoon_lot1 as L1; L1.cells()                 # lot 1 : cases floues redessinees nettes (distributeur, panneaux, buvette, dalles)
    import tex_cartoon_gouttieres as GU; GU.appliquer()       # lot 1 : gouttieres de 4 px entre cases (plus de bavure d'une case voisine)
    sky = load(os.path.join(XDIR, 'sky.png')); sk = np.asarray(Image.fromarray((sky * 255).astype(np.uint8), 'RGBA').resize((1024, 512), Image.LANCZOS), np.float32) / 255
    if AU.audit_cell(sk, 1.0)['verdict'] == 'FAIL':
        small = sky[::2, ::2]; ns = normalize(small, kmax=5, minarea=1600); big = np.repeat(np.repeat(ns, 2, axis=0), 2, axis=1); big[..., 3] = 1; save(os.path.join(XDIR, 'sky.png'), big)
    L1.sky()
    print('normalise', STATS['normalisees'], 'cases sur', STATS['cases'], '(bords nets, faute de mieux :', len(STATS.get('nets', [])), ') ratees :', STATS['ratees']); [print('   ', n) for n in STATS.get('noms', []) if n[0].startswith(('terrain', 'city', 'props'))]

if __name__ == '__main__': main()
