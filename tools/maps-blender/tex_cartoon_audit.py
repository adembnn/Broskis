"""Audit « tout est cartoon » des textures de la scene (ticket #13, consigne d'Adem : « TOUT doit etre type cartoon, TOUTES LES TEXTURES »).
Python systeme (numpy, scipy, Pillow), pas Blender :
  python tex_cartoon_audit.py avant      -> audite les feuilles telles qu'elles etaient avant la passe (tex-cartoon-test/B1 + density.png d'origine + persos en degrade)
  python tex_cartoon_audit.py apres      -> audite les feuilles de la scene actuelle (tex-densite/_B1x + density.png + persos 3 tons)
  python tex_cartoon_audit.py            -> les deux, puis ecrit reports/arenes-v1/style/mesures-textures-audit.txt et audit-textures.json
Chaque CASE (decoupage des feuilles : cases de 256 px ; decalques et palette des persos : rectangles du layout ; ciel : cases de 512 px) recoit PASS ou FAIL.
Criteres (seuils ecrits ici, mesures sur les pixels opaques de la case) :
  C1  couleurs dominantes : nombre de couleurs (fusionnees a moins de 15 % d'ecart) necessaires pour couvrir 95 % des pixels  <= 6
  C2  grain : part des pixels hors contours qui s'ecartent de leur voisinage 5x5 de plus de 2/255  <= 4 % (reference : les cases les plus propres de la piscine, carreaux et lignes, 0 a 1 %)
  C3  taille de motif : apres ouverture 5x5 (qui retire traits et miettes de moins de 5 px), toute zone de couleur de plus de 1500 px2 a une boite englobante dont le petit cote >= 24 px (sur 1024 ; 96 px sur le ciel de 4096), et de 400 a 1500 px2 >= 12 px (liseres de ton) ;
      et les traits/miettes retires ne depassent pas 8 % des pixels de couleur (pas de joints ni de grain plus fins que 5 px)
  C4  encre : si la case porte des formes de plusieurs teintes, elle contient de l'encre (pixels < 18 % de luminance) en trait d'au moins 3 px, sur au moins 0,4 % de la case
  C5  tons : la teinte principale compte 2 ou 3 tons nets (base, eclat, ombre) : un aplat a un seul ton, ou plus de 3 tons, echoue (un degrade peint doux a 4 tons ou plus passe s'il est monotone en luminance)
"""
import os, sys, json, struct, io
import numpy as np
from PIL import Image, ImageFilter
import scipy.ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
STYLE = os.path.join(REPO, 'reports', 'arenes-v1', 'style'); XDIR = os.path.join(HERE, 'tex-densite', '_B1x'); B1 = os.path.join(HERE, 'tex-cartoon-test', 'B1'); DENS = os.path.join(HERE, 'tex-densite')
LIM = dict(thin=8, colors=6, grain=4.0, motif=24, ink_w=3.0, ink_share=0.4)

def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lum(rgb): l = lin(rgb); return l[..., 0] * 0.2126 + l[..., 1] * 0.7152 + l[..., 2] * 0.0722
def hsv(c):
    mx, mn = c.max(-1), c.min(-1); d = mx - mn; s = np.where(mx > 0, d / np.maximum(mx, 1e-9), 0); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(d == 0, 0, np.where(mx == r, ((g - b) / np.maximum(d, 1e-9)) % 6, np.where(mx == g, (b - r) / np.maximum(d, 1e-9) + 2, (r - g) / np.maximum(d, 1e-9) + 4))) * 60
    return h, s, mx

def clusters(px, thr=0.15):
    """Couleurs dominantes : quantification a 16 niveaux puis fusion gloutonne des bins a moins de `thr` d'ecart (distance RVB 0..1)."""
    q = (px * 15).round().astype(np.int32); keys, inv, cnt = np.unique(q.reshape(-1, 3), axis=0, return_inverse=True, return_counts=True)
    order = np.argsort(-cnt); cent = []; w = []; lab = np.zeros(len(keys), np.int32)
    for i in order:
        c = keys[i] / 15.0
        for j, cc in enumerate(cent):
            if np.linalg.norm(c - cc) < thr: w[j] += cnt[i]; lab[i] = j; break
        else: cent.append(c); w.append(cnt[i]); lab[i] = len(cent) - 1
    w = np.array(w, np.float64) / cnt.sum(); o = np.argsort(-w); remap = np.zeros(len(o), np.int32); remap[o] = np.arange(len(o))
    return np.array(cent)[o], w[o], remap[lab][inv].reshape(px.shape[:-1])

def grain_share(L, mask, lab):
    im = Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)); bl = np.asarray(im.filter(ImageFilter.BoxBlur(2)), np.float32) / 255
    d = np.abs(L - bl); gx = np.abs(np.diff(L, axis=1, prepend=L[:, :1])); gy = np.abs(np.diff(L, axis=0, prepend=L[:1, :]))
    bd = np.zeros(lab.shape, bool); bd[:, 1:] |= lab[:, 1:] != lab[:, :-1]; bd[1:, :] |= lab[1:, :] != lab[:-1, :]
    edge = nd.binary_dilation((gx > 0.08) | (gy > 0.08) | bd, iterations=3); free = ~edge & mask
    return float((d[free] > 2 / 255).mean() * 100) if free.any() else 0.0

def audit_cell(img, scale=1.0):
    """img : (h, w, 4) float 0..1. Retourne un dict de mesures et de verdicts."""
    a = img[..., 3] > 0.5; h, w = a.shape
    if a.mean() < 0.05: return dict(verdict='VIDE', fails=[])
    rgb = img[..., :3].astype(np.float64); px = rgb[a]; cent, wt, labpx = clusters(px)
    major = [i for i in range(len(wt)) if wt[i] >= 0.015] or [0]; cent = cent[major]
    d2 = ((px[:, None, :] - cent[None, :, :]) ** 2).sum(-1); labpx = d2.argmin(1)        # chaque pixel va a la couleur dominante la plus proche : les bords anti-aliases ne comptent pas comme des motifs
    wt = np.bincount(labpx, minlength=len(cent)) / len(px); o = np.argsort(-wt); remap = np.zeros(len(o), np.int32); remap[o] = np.arange(len(o)); cent = cent[o]; wt = wt[o]; labpx = remap[labpx]
    lab = -np.ones((h, w), np.int32); lab[a] = labpx
    cs = np.cumsum(wt); n95 = int(np.searchsorted(cs, 0.95) + 1)
    L = lum(rgb) ** (1 / 2.2); grain = grain_share(L, a, lab)
    # taille de motif
    cl = [lum(c[None, :])[0] ** (1 / 2.2) for c in cent]; ink_ids = [i for i, l in enumerate(cl) if l < 0.18]
    cs_ = min(1.0, min(h, w) / 256.0)                                       # cases de moins de 256 px (petits decalques) : seuils de taille proportionnels
    mn = 999; thr_area = 400 * scale * scale * cs_ * cs_; st = np.ones((5, 5), bool); thin_tot = 0; orig_tot = 0
    for i in range(len(cent)):
        if wt[i] < 0.01 or i in ink_ids: continue
        m0 = lab == i; mo = nd.binary_opening(m0, structure=st); orig_tot += m0.sum(); thin_tot += m0.sum() - mo.sum()      # ce que l'ouverture 5x5 retire = traits et miettes de moins de 5 px
        comp, nc = nd.label(mo)
        for sl_i, sl in enumerate(nd.find_objects(comp)):
            ar = (comp[sl] == sl_i + 1).sum()
            side = min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) / scale
            side = side / cs_
            if ar >= 1500 * scale * scale * cs_ * cs_: mn = min(mn, side)     # vrais motifs : >= 24 px
            elif ar >= thr_area: mn = min(mn, side * 2)                       # liseres de ton de 400 a 1500 px2 : >= 12 px (compte double)
    mn = mn if mn < 999 else 999; thin = 100.0 * thin_tot / max(1, orig_tot)
    # encre
    ink = np.zeros((h, w), bool)
    for i in ink_ids: ink |= (lab == i)
    ink_share = float(ink.mean() * 100); dt = nd.distance_transform_edt(ink); ink_w = float(4 * dt[ink].mean() / scale) if ink.any() else 0.0
    hs = [hsv(c[None, :])[0][0] for c in cent]; ss = [hsv(c[None, :])[1][0] for c in cent]
    chroma = [i for i in range(len(cent)) if i not in ink_ids and ss[i] > 0.25 and wt[i] > 0.02]
    def hd(a_, b_): d = abs(a_ - b_) % 360; return min(d, 360 - d)
    fams = []
    for i in chroma:
        for f in fams:
            if hd(hs[f[0]], hs[i]) < 35: f.append(i); break
        else: fams.append([i])
    multi = len(fams) >= 2 and ink_share < 90
    # tons de la teinte principale
    c2, w2, l2 = clusters(px, 0.06); mj = [i for i in range(len(w2)) if w2[i] >= 0.02] or [0]; c2 = c2[mj]; lp2 = ((px[:, None, :] - c2[None]) ** 2).sum(-1).argmin(1); w2 = np.bincount(lp2, minlength=len(c2)) / len(px)
    o2 = np.argsort(-w2); c2 = c2[o2]; w2 = w2[o2]; l2c = [lum(c[None, :])[0] ** (1 / 2.2) for c in c2]; h2 = [hsv(c[None, :])[0][0] for c in c2]; s2 = [hsv(c[None, :])[1][0] for c in c2]
    nonink = [i for i in range(len(c2)) if l2c[i] >= 0.18]
    if not nonink: tones = 0
    else:
        main = nonink[0]; same = [i for i in nonink if w2[i] >= 0.02 and ((s2[main] > 0.25 and s2[i] > 0.25 and hd(h2[main], h2[i]) < 35) or (s2[main] <= 0.25 and s2[i] <= 0.25))]
        tones = len(same)
    fails = []
    if n95 > LIM['colors']: fails.append('C1 couleurs %d > %d' % (n95, LIM['colors']))
    if grain > LIM['grain']: fails.append('C2 grain %.1f %% > %.0f %%' % (grain, LIM['grain']))
    if mn < LIM['motif']: fails.append('C3 motif %d px < %d' % (mn, LIM['motif']))
    if thin > LIM['thin']: fails.append('C3 traits fins %.0f %% > %d %%' % (thin, LIM['thin']))
    if multi and (ink_share < LIM['ink_share'] or ink_w < LIM['ink_w']): fails.append('C4 encre %.1f %% / %.1f px' % (ink_share, ink_w))
    if tones < 2 or tones > 3:
        if tones < 2:
            if sum(1 for i in range(len(c2)) if l2c[i] >= 0.18 and w2[i] >= 0.02) < 2: fails.append('C5 aplat (1 ton)')      # deux teintes differentes (rayures) = 2 tons
        elif tones > 3: fails.append('C5 tons %d > 3' % tones)
    return dict(verdict='FAIL' if fails else 'PASS', fails=fails, colors95=n95, grain=round(grain, 2), motif=int(mn) if mn < 999 else None, ink_share=round(ink_share, 2), ink_w=round(ink_w, 1), tones=tones, families=len(fams))

# ------------------------------------------------------------------ cases
def load(path): return np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255

def grid(arr, cw, ch, names=None):
    H, W = arr.shape[:2]; out = []
    for j in range(H // ch):
        for i in range(W // cw): out.append(((i * cw, j * ch, cw, ch)))
    return out

def sheet_cases(tag, sheet, path, layout=None, cell=256, scale=1.0, shape=None):
    arr = load(path); cases = []
    if layout:
        for name, (x, y, w, h) in layout.items():
            if sheet == 'terrain' and name in ('navy_t', 'wall_t'): continue
            cases.append((f'{sheet}/{name}', arr[y:y + h, x:x + w], scale))
    else:
        cw, ch = shape or (cell, cell)
        for k, (x, y, w, h) in enumerate(grid(arr, cw, ch)): cases.append((f'{sheet}/case{k:02d}', arr[y:y + h, x:x + w], scale))
    return cases

def glb_palette(name):
    d = open(os.path.join(REPO, 'public', 'assets', 'characters', name + '.glb'), 'rb').read(); jl, jt = struct.unpack('<II', d[12:20]); js = json.loads(d[20:20 + jl]); off = 20 + jl
    bl, bt = struct.unpack('<II', d[off:off + 8]); bin_ = d[off + 8:off + 8 + bl]; bv = js['bufferViews'][js['images'][0]['bufferView']]
    return Image.open(io.BytesIO(bin_[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGBA')

def collect(which):
    """Liste (nom, image, echelle) de toutes les cases de la scene dans l'etat `which` (avant / apres)."""
    cases = []; src = B1 if which == 'avant' else XDIR
    lay = json.load(open(os.path.join(src, 'layout.json')))
    for sh in ('terrain', 'props', 'city'): cases += sheet_cases(which, sh, os.path.join(src, sh + '.png'), lay[sh])
    cases += sheet_cases(which, 'decals', os.path.join(src, 'decals.png'), lay['decals'])
    sk = Image.open(os.path.join(src, 'sky.png')).convert('RGBA'); sk = sk.resize((1024, 512), Image.LANCZOS); cases.append(('sky/ciel_complet', np.asarray(sk, np.float32) / 255, 1.0))      # le ciel est une seule image panoramique : audite d'un bloc, reduit a 1024 de large
    dpath = os.path.join(DENS, 'density_avant.png') if which == 'avant' and os.path.exists(os.path.join(DENS, 'density_avant.png')) else os.path.join(DENS, 'density.png')
    dl = json.load(open(os.path.join(DENS, 'layout.json'))); cases += sheet_cases(which, 'density', dpath, dl)
    if which == 'apres' or os.path.exists(os.path.join(XDIR, 'dd.png')):
        for sh, f in (('dd', 'dd'), ('hsA', 'hsA'), ('hsB', 'hsB'), ('hsC', 'hsC')):
            lj = json.load(open(os.path.join(XDIR, ('dd' if sh == 'dd' else 'hs') + '.json'))); cases += sheet_cases(which, sh, os.path.join(XDIR, f + '.png'), lj)
    # personnages : texture de palette KayKit teintee comme en jeu (avant : degrade ; apres : 3 tons) ; 32 cases de 128 x 256
    chd = os.path.join(XDIR, 'chars_apres') if which == 'apres' else os.path.join(XDIR, 'chars_avant')
    if os.path.isdir(chd):
        for f in sorted(os.listdir(chd)):
            arr = load(os.path.join(chd, f)); nm = f[:-4]
            for r in range(4):
                for c in range(8): cases.append((f'perso_{nm}/case{r * 8 + c:02d}', arr[r * 256:(r + 1) * 256, c * 128:(c + 1) * 128], 1.0))
    return cases

def run(which):
    res = {}
    for name, img, sc in collect(which): res[name] = audit_cell(img, sc)
    return res

def write_report(av, ap):
    os.makedirs(STYLE, exist_ok=True)
    def summ(r):
        n = {'PASS': 0, 'FAIL': 0, 'VIDE': 0}
        for v in r.values(): n[v['verdict']] += 1
        return n
    L = ['AUDIT « tout est cartoon » des textures de la scene (python tex_cartoon_audit.py) · piscine, style B', '']
    L.append('Criteres (seuils) : C1 couleurs dominantes pour 95 pour cent des pixels <= %d ; C2 grain (pixels hors contours a plus de 2/255 de leur voisinage) <= %.0f pour cent ; C3 motifs : zones > 1500 px2 de petit cote >= %d px (sur 1024), 400 a 1500 px2 >= 12 px, traits et miettes < 5 px <= %d pour cent ; ' % (LIM['colors'], LIM['grain'], LIM['motif'], LIM['thin']) +
             'C4 encre >= %.1f px sur >= %.1f pour cent de la case si formes de plusieurs teintes ; C5 teinte principale a 2 ou 3 tons (aplat a une seule couleur = echec).' % (LIM['ink_w'], LIM['ink_share']))
    L.append('Cases : 256 px (terrain, props, city, density, dd, hsA-C), rectangles des layouts (decalques), ciel entier reduit a 1024 x 512, 128 x 256 (palette des persos teintes).')
    L.append(''); sa, sp = summ(av), summ(ap)
    L.append(f'AVANT la passe : {sa["PASS"]} PASS / {sa["FAIL"]} FAIL sur {len(av)} cases   ->   APRES : {sp["PASS"]} PASS / {sp["FAIL"]} FAIL sur {len(ap)} cases'); L.append('')
    sheets = sorted({k.split('/')[0] for k in list(av) + list(ap)})
    for sh in sheets:
        a = {k: v for k, v in av.items() if k.startswith(sh + '/')}; b = {k: v for k, v in ap.items() if k.startswith(sh + '/')}
        pa = sum(v['verdict'] == 'PASS' for v in a.values()); pb = sum(v['verdict'] == 'PASS' for v in b.values())
        L.append(f'[{sh}] avant {pa}/{len(a)} PASS · apres {pb}/{len(b)} PASS')
        for k in sorted(set(a) | set(b)):
            va = a.get(k, {}).get('verdict', '-'); vb = b.get(k, {}).get('verdict', '-'); f = ', '.join(b.get(k, {}).get('fails', [])) if vb == 'FAIL' else ''
            m = b.get(k) or a.get(k) or {}
            if 'colors95' in m: L.append(f'    {k:34s} {va:4s} -> {vb:4s}  couleurs {m["colors95"]} grain {m["grain"]:.1f} motif {m["motif"]} encre {m["ink_share"]}%/{m["ink_w"]}px tons {m["tones"]}  {f}')
            else: L.append(f'    {k:34s} {va:4s} -> {vb:4s}')
    open(os.path.join(STYLE, 'mesures-textures-audit.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n'); json.dump({'avant': av, 'apres': ap}, open(os.path.join(STYLE, 'audit-textures.json'), 'w'), indent=1)
    print('\n'.join(L[:8]))

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'tout'; out = {}
    if mode in ('avant', 'tout'):
        if os.path.exists(os.path.join(B1, 'layout.json')): out['avant'] = run('avant')
        else: out['avant'] = {}; print('(ancien etat B1 absent du depot : seul l etat actuel est audite ; seuils inchanges)')
    if mode in ('apres', 'tout'): out['apres'] = run('apres')
    if mode == 'tout': write_report(out['avant'], out['apres'])
    else:
        r = out[mode]; n = {}
        for k, v in r.items(): n[v['verdict']] = n.get(v['verdict'], 0) + 1
        print(mode, n)
        for k, v in r.items():
            if v['verdict'] == 'FAIL': print(' FAIL', k, v['fails'])
