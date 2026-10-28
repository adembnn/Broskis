"""Post-production d'une image 360 generee (ChatGPT ou autre) pour le moteur de BROSKIS. Aucun reseau, aucune cle, aucun appel a un modele : numpy + OpenCV + Pillow.

Lit `captures/fond360-brut/` (hors git ; png, webp, jpg, aspect quelconque) ou les fichiers passes en argument, et pour chaque image :
  1. ferme le raccord gauche/droite : mesure l'ecart entre le bord gauche et le bord droit ; s'il est trop grand, egalise la lumiere des deux bords (rampe douce),
     puis recouvre les deux bords sur 10 % de la largeur par une coupe de cout minimal (la ligne de raccord suit le chemin ou les deux bords se ressemblent le plus) et un fondu de 6 px.
     Si l'image ne boucle pas du tout, `miroir` : l'image est suivie de son reflet (bouclage garanti, largeur x2). C'est l'equivalent du decalage de 50 % + fondu : le controle visuel
     `<nom>_raccord.png` montre la couture avant et apres, decalee au centre.
  2. cale l'horizon : recadre sans deformation pour que l'horizon tombe a la fraction voulue (`--horizon`, defaut 0.62 : garde le ciel, coupe le bas de l'image que l'arene cache de toute facon) ; l'horizon de l'image source est donne (`--horizon-in`) ou estime (`--auto-horizon`).
  3. lisse les bords : agrandit 4x (bicubique), mediane 5x5 sur la grande image (efface les escaliers et le bruit de contour sans toucher aux aplats), puis reduit par moyenne de surface (INTER_AREA). Aucun affutage.
  4. etalonne vers la palette B2 : teintes roses/magenta -> chaudes (brique/sable), violettes -> bleu nuit ; saturation moyenne ramenee a la cible (defaut 0.47, plage 0.40-0.55).
  5. exporte WebP (qualite 88) et ecrit les mesures (`<nom>.json`) + un tableau (`RAPPORT-post.md`) : ecart de raccord avant/apres, saturation, histogramme de teintes (12 classes de 30 deg), part rose/violet, taille, couleurs de bouchon `haut` et `bas`,
     valeurs de tokens `panorama` pour src/art/tokens.js.
Usage :
  python fond360_post.py [images...] [--entree captures/fond360-brut] [--sortie captures/fond360-final] [--horizon 0.62] [--horizon-in 0.5 | --auto-horizon]
                         [--repetitions 3] [--largeur 2048] [--saturation 0.47] [--bouclage auto|coupe|miroir|aucun] [--nom-moteur piscine]"""
import os, sys, json, math, glob, argparse
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
def _racine_principale():
    """Racine du depot principal (les worktrees partagent le dossier captures/, comme fond360_generer.mjs)."""
    try:
        import subprocess
        out = subprocess.run(['git', 'rev-parse', '--git-common-dir'], cwd=HERE, capture_output=True, text=True, timeout=10).stdout.strip()
        ab = os.path.abspath(os.path.join(HERE, out))
        if os.path.basename(ab) == '.git': return os.path.dirname(ab)
    except Exception: pass
    return REPO
MAIN = _racine_principale()
SEAM_OK = 1.5          # raccord accepte quand l'ecart des bords <= 1.5 x l'ecart typique entre deux colonnes voisines
SAT_RANGE = (0.40, 0.55)
TOL_RECOUVREMENT = 20    # ecart moyen (0-255) entre les deux bords recouverts au-dela duquel on refuse la coupe (fantomes) et on prend le miroir
PINK_MAX = 1.0         # % maximum de pixels roses/violets saturés dans l'image finale

# ------------------------------------------------------------------ mesures
def seam_ratio(img, k=4):
    """Ecart entre la derniere et la premiere bande de k colonnes (moyennes, 0-255, tous canaux), divise par l'ecart entre bandes voisines a l'interieur de chaque bord (variation normale du contenu
    a cet endroit, meme distance). ~1 = couture invisible. Les bandes moyennent le bruit de compression (WebP/JPEG) des colonnes de bord."""
    f = img.astype(np.float32); m = lambda a, b: f[:, a:b].mean(1)
    first, second, last, prev = m(0, k), m(k, 2 * k), m(-k, None), m(-2 * k, -k)
    seam = np.abs(last - first).mean(); typ = 0.5 * (np.abs(second - first).mean() + np.abs(last - prev).mean())
    return float(seam / max(typ, 1.5)), float(seam)

def hsv_of(img):
    h = cv2.cvtColor(img.astype(np.float32) / 255.0, cv2.COLOR_RGB2HSV)      # image float32 : teinte en degres 0..360
    return h[..., 0], h[..., 1], h[..., 2]

def hue_stats(img):
    hue, s, v = hsv_of(img)
    col = (v > 0.12)
    sat_mean = float((s * v).sum() / max(v.sum(), 1e-9))        # saturation moyenne ponderee par la luminosite (un ciel bleu nuit tres sombre pese peu, comme a l'oeil)
    w = (s * v)[col]; hh = hue[col]
    hist = np.bincount((hh // 30).astype(int) % 12, weights=w, minlength=12); hist = hist / max(hist.sum(), 1e-9)
    pink = ((hue >= 255) & (hue < 350) & (s > 0.25) & (v > 0.2))
    return dict(saturation_moyenne=round(sat_mean, 3), histogramme_teintes_12=[round(float(x), 3) for x in hist], part_rose_violet_pct=round(float(100 * pink.mean()), 2))

def hexc(v): return '#%02X%02X%02X' % tuple(int(round(x)) for x in v)

# ------------------------------------------------------------------ raccord
def equalize_edges(img, cap=40.0):
    """Egalise la lumiere des deux bords (rampe douce sur toute la largeur, variable par ligne, lissee) : img -= d(y) * (x/W - 0.5), d = bord droit - bord gauche."""
    h, w = img.shape[:2]; k = max(3, w // 33)
    d = img[:, -k:].astype(np.float32).mean(1) - img[:, :k].astype(np.float32).mean(1)     # (h, 3)
    d = cv2.GaussianBlur(d.reshape(h, 1, 3), (0, 0), sigmaX=0.1, sigmaY=max(2, h / 12)).reshape(h, 3)
    d = np.clip(d, -cap, cap)
    ramp = (np.arange(w, dtype=np.float32) / w - 0.5)[None, :, None]
    return np.clip(img.astype(np.float32) - d[:, None, :] * ramp, 0, 255).astype(np.uint8)

def mincut_close(img, frac=0.10, feather=6):
    h, w = img.shape[:2]; bw = max(16, int(w * frac)); wp = w - bw
    O1 = img[:, wp:].astype(np.float32); O2 = img[:, :bw].astype(np.float32)
    cost = cv2.GaussianBlur(((O1 - O2) ** 2).sum(-1), (0, 0), 2.0)
    acc = cost.copy(); back = np.zeros((h, bw), np.int8)
    for y in range(1, h):
        prev = acc[y - 1]; l = np.concatenate([[np.inf], prev[:-1]]); r = np.concatenate([prev[1:], [np.inf]])
        stack = np.stack([l, prev, r]); idx = np.argmin(stack, 0); acc[y] += stack[idx, np.arange(bw)]; back[y] = idx - 1
    path = np.zeros(h, int); path[-1] = int(np.argmin(acc[-1]))
    for y in range(h - 1, 0, -1): path[y - 1] = path[y] + back[y, path[y]]
    path = np.clip(path, 4 * feather, bw - 4 * feather)      # bords du recouvrement toujours purs (pas de melange sur la colonne de raccord)
    xs = np.arange(bw)[None, :]
    mask = (xs < path[:, None]).astype(np.float32)                     # 1 = O1 (fin de l'image), 0 = O2 (debut)
    mn = cv2.GaussianBlur(mask, (0, 0), sigmaX=feather / 2.0, sigmaY=0.1); mn[:, 0] = 1.0; mn[:, -1] = 0.0
    pw = cv2.GaussianBlur(np.clip(path, 0.3 * bw, 0.7 * bw).astype(np.float32).reshape(h, 1), (0, 0), sigmaX=0.1, sigmaY=max(2, h / 25)).reshape(h)     # trace lissee, tenue entre 30 et 70 % du recouvrement
    mw = cv2.GaussianBlur((xs < pw[:, None]).astype(np.float32), (0, 0), sigmaX=bw / 10.0, sigmaY=0.1)      # basses frequences : fondu large autour de la trace (pas sur tout le recouvrement : pas de fantome lointain)
    mw = (mw - mw[:, -1:]) / np.maximum(mw[:, :1] - mw[:, -1:], 1e-3); mw = np.clip(mw, 0, 1)                # bords exactement purs
    sg = max(3.0, bw / 12.0)
    L1 = cv2.GaussianBlur(O1, (0, 0), sg); L2 = cv2.GaussianBlur(O2, (0, 0), sg)
    merged = L1 * mw[..., None] + L2 * (1 - mw[..., None]) + (O1 - L1) * mn[..., None] + (O2 - L2) * (1 - mn[..., None])      # detail : coupe nette ; lumiere : fondu large
    merged[:, 0] = O1[:, 0]; merged[:, -1] = O2[:, -1]
    out = img[:, :wp].astype(np.float32).copy(); out[:, :bw] = merged
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), path

def crossfade_close(img, frac=0.015):
    """Fondu étroit sans coupe : les `bw` dernières colonnes (A) et les `bw` premières (B) sont remplacées par un fondu A -> B (lissé) placé au raccord ; largeur finale = W - bw.
    Rien n'est déformé hors de ces `bw` colonnes (la coupe minimale de mincut_close tordait les arbres quand les deux bords ne se ressemblent pas)."""
    h, w = img.shape[:2]; bw = max(8, int(w * frac))
    A = img[:, w - bw:].astype(np.float32); B = img[:, :bw].astype(np.float32)
    t = np.linspace(0, 1, bw, dtype=np.float32); t = (t * t * (3 - 2 * t))[None, :, None]
    blend = A * (1 - t) + B * t
    out = np.concatenate([img[:, bw:w - bw].astype(np.float32), blend], 1)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)

def close_loop(img, mode, frac=0.10):
    r0, e0 = seam_ratio(img); info = dict(raccord_avant=round(r0, 2), ecart_bord_avant=round(e0, 1), methode='aucune')
    if mode == 'fondu':
        eq = equalize_edges(img); out = crossfade_close(eq, frac); r1, _ = seam_ratio(out)
        info.update(methode='egalisation + fondu étroit (%d colonnes)' % max(8, int(img.shape[1] * frac)), raccord_apres=round(r1, 2)); return out, info
    if mode == 'aucun' or (mode == 'auto' and r0 <= SEAM_OK): info.update(raccord_apres=round(r0, 2)); return img, info
    if mode in ('auto', 'coupe'):
        eq = equalize_edges(img); bw = max(16, int(img.shape[1] * frac))
        rec = float(np.abs(cv2.blur(eq[:, -bw:].astype(np.float32), (5, 5)) - cv2.blur(eq[:, :bw].astype(np.float32), (5, 5))).mean())
        info['ecart_recouvrement'] = round(rec, 1)
        if mode == 'auto' and rec > TOL_RECOUVREMENT:
            out = np.concatenate([img, img[:, ::-1]], 1); r2, _ = seam_ratio(out)
            info.update(methode='miroir (les deux bords ne se ressemblent pas : ecart %.0f > %d ; image suivie de son reflet, largeur x2)' % (rec, TOL_RECOUVREMENT), raccord_apres=round(r2, 2)); return out, info
        out, path = mincut_close(eq, frac=frac)
        r1, _ = seam_ratio(out); info.update(methode='egalisation + coupe minimale', raccord_apres=round(r1, 2))
        if mode == 'coupe' or r1 <= SEAM_OK: return out, info
        info['coupe_refusee'] = 'raccord apres coupe = %.2f (> %.1f)' % (r1, SEAM_OK)
    out = np.concatenate([img, img[:, ::-1]], 1); r2, _ = seam_ratio(out)
    info.update(methode='miroir (image suivie de son reflet, largeur x2)', raccord_apres=round(r2, 2)); return out, info

def seam_check_image(before, after, path):
    def center(im):
        h, w = im.shape[:2]; rolled = np.roll(im, w // 2, axis=1); c = w // 2; half = max(80, int(0.12 * w))
        return rolled[:, c - half:c + half]
    a, b = center(before), center(after); hh = min(a.shape[0], b.shape[0]); sc = 700 / max(a.shape[1], 1)
    a = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA); b = cv2.resize(b, None, fx=700 / b.shape[1], fy=sc, interpolation=cv2.INTER_AREA)
    pad = np.full((a.shape[0], 12, 3), 255, np.uint8); hmin = min(a.shape[0], b.shape[0])
    Image.fromarray(np.concatenate([a[:hmin], pad[:hmin], b[:hmin]], 1)).save(path)

# ------------------------------------------------------------------ horizon
def estimate_horizon(img):
    """Estimation : ligne (dans 25-75 % de la hauteur) ou la couleur moyenne de la ligne change le plus vite (bord ciel/sol ou ciel/skyline). A confirmer a l'oeil."""
    g = cv2.resize(img, (256, img.shape[0] * 256 // img.shape[1] or 1), interpolation=cv2.INTER_AREA).astype(np.float32)
    prof = np.median(g, axis=1); prof = cv2.GaussianBlur(prof.reshape(-1, 1, 3), (0, 0), 1.2).reshape(-1, 3)
    d = np.abs(np.diff(prof, axis=0)).sum(1); n = len(d); lo, hi = int(0.25 * n), int(0.75 * n)
    return float((lo + int(np.argmax(d[lo:hi])) + 0.5) / n)

def crop_horizon(img, hz_in, hz_out):
    h = img.shape[0]; s = hz_in * h
    hout = int(math.floor(min(s / hz_out, (h - s) / (1 - hz_out)))); y0 = int(round(s - hz_out * hout))
    return img[max(0, y0):max(0, y0) + hout], hout / h

# ------------------------------------------------------------------ lissage + etalonnage
def smooth(img, tw, th, k=5):
    big = cv2.resize(img, (tw * 4, th * 4), interpolation=cv2.INTER_CUBIC)
    big = cv2.medianBlur(big, k)
    return cv2.resize(big, (tw, th), interpolation=cv2.INTER_AREA)

def grade(img, sat_target):
    f = img.astype(np.float32) / 255.0; hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV); hue, s, v = hsv[..., 0].copy(), hsv[..., 1].copy(), hsv[..., 2]   # teinte 0..360
    hh = hue.copy()
    m1 = (hue >= 230) & (hue < 300); hh[m1] = np.interp(hue[m1], (230, 255, 300), (230, 238, 246))          # violet -> bleu nuit
    m2 = (hue >= 300) & (hue < 350); hh[m2] = np.interp(hue[m2], (300, 330, 350), (24, 14, 5))              # rose/magenta -> brique, sable
    col = v > 0.12
    def mean_s(k): return float((np.minimum(s * k, 1.0) * v).sum() / max(v.sum(), 1e-9))
    cur = mean_s(1.0)
    if SAT_RANGE[0] <= cur <= SAT_RANGE[1]: k = 1.0                       # deja dans la plage B2 : on ne touche pas a la saturation
    else:
        target = SAT_RANGE[1] - 0.02 if cur > SAT_RANGE[1] else SAT_RANGE[0] + 0.02       # on ramene dans la plage, pas plus loin (un ciel bleu nuit deja sature ne doit pas virer au gris)
        lo, hi = 0.3, 2.5
        for _ in range(24):
            mid = (lo + hi) / 2
            if mean_s(mid) < target: lo = mid
            else: hi = mid
        k = float(np.clip((lo + hi) / 2, 0.45, 1.9))
    s2 = np.minimum(s * k, 1.0); s2 = np.where(s2 > 0.9, 0.9 + (s2 - 0.9) * 0.5, s2)
    out = cv2.cvtColor(np.stack([hh, s2, v], -1).astype(np.float32), cv2.COLOR_HSV2RGB)
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), round(k, 3)

# ------------------------------------------------------------------ chaine complete
def load_rgb(p):
    im = Image.open(p)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (20, 30, 90, 255)); bg.alpha_composite(im); im = bg
    return np.asarray(im.convert('RGB'))

def process(path, a, outdir):
    name = os.path.splitext(os.path.basename(path))[0]; rep = {'fichier': os.path.basename(path)}
    img = load_rgb(path)
    if getattr(a, 'coupe_bas', 0):       # coupe tout ce qui est sous la ligne `coupe_bas` (px de l'image source) : reflet de lac de c4, sol sans interet ; l'horizon (`--horizon-in`, fraction de l'image SOURCE) reste calcule sur la source
        h0 = img.shape[0]; img = img[:int(a.coupe_bas)]; a.horizon_in_eff = a.horizon_in * h0 / img.shape[0]; a.horizon_eff = a.horizon_in_eff
    else: a.horizon_in_eff = a.horizon_in; a.horizon_eff = a.horizon
    rep['entree'] = dict(W=img.shape[1], H=img.shape[0], rapport=round(img.shape[1] / img.shape[0], 3), **hue_stats(img))
    # 1. raccord
    before = img.copy(); img, info = close_loop(img, a.bouclage, getattr(a, 'recouvrement', 0.10)); rep['raccord'] = info
    seam_check_image(before, img, os.path.join(outdir, name + '_raccord.png'))
    # 2. horizon
    hz_in = estimate_horizon(img) if a.auto_horizon else a.horizon_in_eff
    img, kept = crop_horizon(img, hz_in, a.horizon_eff); rep['horizon'] = dict(source=round(hz_in, 3), voulu=round(a.horizon_eff, 4), estime=bool(a.auto_horizon), hauteur_gardee=round(kept, 3))
    # 3. taille + lissage
    tw = int(a.largeur or min(img.shape[1], 4096)); th = int(round(img.shape[0] * tw / img.shape[1]))
    img = smooth(img, tw, th) if not getattr(a, 'sans_lissage', False) else cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
    # 4. etalonnage
    img, k = (img, 1.0) if getattr(a, 'sans_etalonnage', False) else grade(img, a.saturation); rep['etalonnage'] = dict(gain_saturation=k, cible=a.saturation)
    st = hue_stats(img); rep['sortie'] = dict(W=tw, H=th, **st)
    r_after, _ = seam_ratio(img); rep['raccord']['raccord_final'] = round(r_after, 2)
    # 5. export
    outp = os.path.join(outdir, name + '.webp'); Image.fromarray(img).save(outp, quality=88, method=6); size = os.path.getsize(outp)
    rep['sortie'].update(webp_Mo=round(size / 1e6, 3), gpu_rgba8_Mo=round(tw * th * 4 * 4 / 3 / 1e6, 1), gpu_compresse_8bpp_Mo=round(tw * th * 4 / 3 / 1e6, 1))
    haut = hexc(img[:6].reshape(-1, 3).mean(0)); bas = hexc(img[-6:].reshape(-1, 3).mean(0)); en = a.nom_moteur or name
    mir = rep['raccord']['methode'].startswith('miroir'); rep_tok = max(1, int(round(a.repetitions / 2.0))) if mir else a.repetitions
    if mir: rep['note_miroir'] = "l'image est suivie de son reflet (largeur x2) : pour garder l'echelle voulue (%d repetitions de l'image d'origine) il faudrait %.1f repetitions ; le token prend l'entier le plus proche (%d), les batiments paraissent un peu plus petits" % (a.repetitions, a.repetitions / 2.0, rep_tok)
    rep['tokens_panorama'] = "panorama: { image: '/assets/sky/%s.webp', rotation: 0, intensite: 1.1, chroma: 0.9, brume: 0.12, repetitions: %d, horizon: %.4f, haut: '%s', bas: '%s' }" % (en, rep_tok, a.horizon_eff, haut, bas)
    checks = {
        'raccord <= %.1f' % SEAM_OK: r_after <= SEAM_OK,
        'saturation moyenne %.2f-%.2f' % SAT_RANGE: SAT_RANGE[0] <= st['saturation_moyenne'] <= SAT_RANGE[1],
        'part rose/violet <= %.0f %%' % PINK_MAX: st['part_rose_violet_pct'] <= PINK_MAX,
        'WebP <= 2 Mo': size <= 2e6,
    }
    rep['verifications'] = {k_: ('OK' if v else 'ECHEC') for k_, v in checks.items()}; rep['tout_ok'] = all(checks.values())
    json.dump(rep, open(os.path.join(outdir, name + '.json'), 'w'), indent=1, ensure_ascii=False)
    return rep

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('images', nargs='*'); ap.add_argument('--entree', default=os.path.join(MAIN, 'captures', 'fond360-brut'))
    ap.add_argument('--sortie', default=os.path.join(MAIN, 'captures', 'fond360-final')); ap.add_argument('--horizon', type=float, default=0.62); ap.add_argument('--horizon-in', type=float, default=0.5)
    ap.add_argument('--auto-horizon', action='store_true'); ap.add_argument('--repetitions', type=int, default=3); ap.add_argument('--largeur', type=int, default=0)
    ap.add_argument('--saturation', type=float, default=0.47); ap.add_argument('--bouclage', default='auto', choices=['auto', 'coupe', 'miroir', 'aucun', 'fondu']); ap.add_argument('--nom-moteur', default=''); ap.add_argument('--coupe-bas', type=int, default=0); ap.add_argument('--recouvrement', type=float, default=0.10); ap.add_argument('--sans-lissage', action='store_true'); ap.add_argument('--sans-etalonnage', action='store_true')
    ap.add_argument('--rapport', default='RAPPORT-post.md')
    a = ap.parse_args(); os.makedirs(a.sortie, exist_ok=True)
    files = a.images or sorted(sum([glob.glob(os.path.join(a.entree, e)) for e in ('*.png', '*.webp', '*.jpg', '*.jpeg')], []))
    if not files: print('Aucune image dans', a.entree); return 1
    rows = []; reps = []
    for f in files:
        r = process(f, a, a.sortie); reps.append(r)
        print(r['fichier'], '-> raccord %s -> %s ; saturation %.2f -> %.2f ; rose/violet %.2f %% -> %.2f %% ; %s Mo ; %s' % (r['raccord']['raccord_avant'], r['raccord']['raccord_final'], r['entree']['saturation_moyenne'], r['sortie']['saturation_moyenne'],
              r['entree']['part_rose_violet_pct'], r['sortie']['part_rose_violet_pct'], r['sortie']['webp_Mo'], 'TOUT OK' if r['tout_ok'] else 'A VOIR : ' + ', '.join(k for k, v in r['verifications'].items() if v != 'OK')))
    L = ['# Post-production fond 360 : mesures', '', '| image | entrée | raccord avant → après | méthode | horizon (source → voulu) | saturation avant → après | rose/violet avant → après | WebP | vérifications |', '|---|---|---|---|---|---|---|---|---|']
    for r in reps:
        L.append('| %s | %dx%d | %s → %s | %s | %s → %s | %.2f → %.2f | %.2f %% → %.2f %% | %s Mo (%dx%d) | %s |' % (r['fichier'], r['entree']['W'], r['entree']['H'], r['raccord']['raccord_avant'], r['raccord']['raccord_final'], r['raccord']['methode'],
                 r['horizon']['source'], r['horizon']['voulu'], r['entree']['saturation_moyenne'], r['sortie']['saturation_moyenne'], r['entree']['part_rose_violet_pct'], r['sortie']['part_rose_violet_pct'], r['sortie']['webp_Mo'], r['sortie']['W'], r['sortie']['H'],
                 'toutes OK' if r['tout_ok'] else 'ECHEC : ' + ', '.join(k for k, v in r['verifications'].items() if v != 'OK')))
    L += ['', 'Raccord = écart des bords gauche/droite ÷ écart typique entre deux colonnes voisines (1 = invisible, seuil %.1f). Histogrammes et tokens dans les .json.' % SEAM_OK]
    open(os.path.join(a.sortie, a.rapport), 'w', encoding='utf8').write('\n'.join(L) + '\n'); return 0

if __name__ == '__main__': sys.exit(main())
