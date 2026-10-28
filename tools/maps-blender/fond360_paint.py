"""Panoramas PEINTS A PLAT par script (aucune IA, aucun appel reseau) pour les options C, D et E du fond de la piscine.
Meme repere que le panorama cuit : colonne = azimut (4096 px = 360 deg), ligne = tan(elevation) x 651.9 px, horizon a la ligne HZ, oeil a 3 m.
Style : formes rondes, contour d'encre epais, 2-3 tons, palette B2 (aqua, sable, briques chaudes, jaune ; ni rose ni violet), nuit bleu profond, lune jaune.
Tout est dessine a 4x puis reduit par moyenne de surface (cv2.INTER_AREA, sur alpha premultiplie : pas de frange), SANS affutage.
Disposition : lue dans reports/arenes-v1/fond360/dump.json (positions, tailles, hauteurs des objets 3D du decor lointain de la scene) : chaque maison, tour, arbre,
grande roue, panneau devient un motif peint a la meme place ; chaque motif va dans la couche de sa distance (D : rayons 50, 120 et 300 m ; C : tout aplati dans une seule image).
Usage : python fond360_paint.py            (ecrit pano/C_peint.webp, D_ciel/skyline/proche.webp, D_layers.json, E_minimal.webp et met a jour caps.json)"""
import os, sys, json, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360'); PANO = os.path.join(OUT, 'pano')
W = 4096; S = 4; EYE = 3.0
PPR = W / (2 * math.pi)
UP_DEG, DOWN_DEG = 40.0, 15.0
H = int(round((math.tan(math.radians(UP_DEG)) + math.tan(math.radians(DOWN_DEG))) * PPR)); HZROW = math.tan(math.radians(UP_DEG)) * PPR; HZ = HZROW / H
PHI0 = math.radians(180.0)
INK = (20, 22, 58, 255)
INKK = 1.6        # epaisseur d'encre : 1.6 x les valeurs ci-dessous (encre epaisse, lisible a 832 px)
def hx(h, a=255): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
def mix(c, t, k): return tuple(int(round(c[i] * (1 - k) + t[i] * k)) for i in range(3)) + (c[3] if len(c) > 3 else 255,)
def lighter(c, k=0.28): return mix(c, (255, 255, 255, 255), k)
def darker(c, k=0.30): return mix(c, (10, 12, 40, 255), k)
PAL = dict(yellow=hx('#F2B632'), mint=hx('#4FBFA2'), brick=hx('#C4533A'), sand=hx('#F0D49A'), sky=hx('#5CB6E8'), teal=hx('#2FB5B0'), navy=hx('#1E2A78'), cream=hx('#F6E4B0'),
           roof=hx('#D9663D'), roof2=hx('#2F6FB0'), green=hx('#49B265'), greenL=hx('#A8D94B'), greenD=hx('#2E8050'), wood=hx('#B87A3E'), lit=hx('#FFD166'), moon=hx('#FFD84A'), white=hx('#FFFFFF'))
HAZE = hx('#2A56B0')

def X(phi, wrap=0): return ((PHI0 - phi) / (2 * math.pi)) * W + wrap * W
def Y(dist, z): return HZROW - ((z - EYE) / dist) * PPR

class Layer:
    """Calque RGBA dessine a 4x ; les formes qui debordent sur la couture sont redessinees de l'autre cote."""
    def __init__(self, y0, y1):
        self.y0, self.y1 = y0, y1; self.w = W * S; self.h = int(round((y1 - y0) * S))
        self.im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def P(self, x, y): return (x * S, (y - self.y0) * S)
    def each(self, xs, fn):
        """xs : abscisses (px, 1x) de la forme ; fn(dx) la dessine avec un decalage de dx px (1x)."""
        for k in (-1, 0, 1):
            if min(xs) + k * W < W + 80 and max(xs) + k * W > -80: fn(k * W)
    def ell(self, cx, cy, rx, ry, fill, ink=2.5):
        def f(dx):
            a = self.P(cx + dx - rx, cy - ry); b = self.P(cx + dx + rx, cy + ry); self.d.ellipse([a, b], fill=fill, outline=INK if ink else None, width=int(ink * INKK * S) if ink else 0)
        self.each([cx - rx, cx + rx], f)
    def poly(self, pts, fill, ink=2.5):
        def f(dx):
            q = [self.P(x + dx, y) for x, y in pts]; self.d.polygon(q, fill=fill)
            if ink: self.d.line(q + [q[0]], fill=INK, width=int(ink * INKK * S), joint='curve')
        self.each([p[0] for p in pts], f)
    def rr(self, x0, y0, x1, y1, r, fill, ink=2.5):
        def f(dx):
            a = self.P(x0 + dx, y0); b = self.P(x1 + dx, y1); self.d.rounded_rectangle([a, b], radius=max(0, r * S), fill=fill, outline=INK if ink else None, width=int(ink * INKK * S) if ink else 0)
        self.each([x0, x1], f)
    def line(self, pts, col, w):
        def f(dx): self.d.line([self.P(x + dx, y) for x, y in pts], fill=col, width=int(w * S), joint='curve')
        self.each([p[0] for p in pts], f)
    def small(self):
        """Reduction propre : moyenne de surface sur alpha premultiplie (aucun halo sombre), puis couleur etalee sous l'alpha nul."""
        a = np.asarray(self.im, np.float32) / 255.0; al = a[..., 3:4]; pm = np.concatenate([a[..., :3] * al, al], -1)
        r = cv2.resize(pm, (W, int(round(self.h / S))), interpolation=cv2.INTER_AREA)
        al2 = r[..., 3:4]; rgb = np.where(al2 > 1e-4, r[..., :3] / np.maximum(al2, 1e-4), np.array(INK[:3], np.float32) / 255)   # sous l'alpha nul : couleur d'encre (meme teinte que le contour, aucun halo au filtrage)
        return np.clip(np.concatenate([rgb, al2], -1), 0, 1)

def over(base, top):
    """base : (h,w,3) float 0-1 ; top : (h,w,4)."""
    return base * (1 - top[..., 3:4]) + top[..., :3] * top[..., 3:4]

# ------------------------------------------------------------------ lecture de la scene (decor lointain)
dump = json.load(open(os.path.join(OUT, 'dump.json')))['rows']
def info(r):
    cx = (r['lo'][0] + r['hi'][0]) / 2; cy = (r['lo'][1] + r['hi'][1]) / 2; sx = r['hi'][0] - r['lo'][0]; sy = r['hi'][1] - r['lo'][1]
    phi = math.atan2(cy, cx); d = math.hypot(cx, cy)
    wt = abs(sx * math.sin(phi)) + abs(sy * math.cos(phi))          # largeur apparente (tangentielle) de la boite
    return dict(name=r['name'], phi=phi, d=max(d, 8.0), wt=wt, zt=r['hi'][2], zb=max(r['lo'][2], 0.0) if r['lo'][2] > -1 else 0.0, sx=sx, sy=sy)
objs = [info(r) for r in dump]
by = lambda pfx: [o for o in objs if o['name'].startswith(pfx)]
HOUSES = by('static_house_'); TOWERS = [o for o in by('static_tower') if o['name'] != 'static_tower5m']; TREES = by('static_tree_')
BILL = by('static_billboard'); PYL = by('static_pylon'); WHEEL = by('static_ferris'); WTOWER = by('static_water_tower'); HILLS = by('static_hill')
GIANTS = [o for o in objs if o['name'] in ('phys_toy_duck.002', 'phys_toy_whale.001', 'static_beach_ball_giant')]
rng = random.Random(13)

# ------------------------------------------------------------------ motifs peints (une forme = un objet de la scene)
WALLS = ['yellow', 'mint', 'brick', 'sand', 'sky', 'yellow', 'mint', 'brick']
def windows(L, x0, x1, ytop, ybot, cols, rows, lit, seed, col_w=0.55, ink=1.6):
    r2 = random.Random(seed); cw = (x1 - x0) / cols; rh = (ybot - ytop) / rows
    for j in range(rows):
        for i in range(cols):
            wx0 = x0 + i * cw + cw * (1 - col_w) / 2; wx1 = wx0 + cw * col_w; wy0 = ytop + j * rh + rh * 0.18; wy1 = wy0 + rh * 0.58
            on = r2.random() < lit
            L.rr(wx0, wy0, wx1, wy1, min(cw, rh) * 0.18, PAL['lit'] if on else PAL['navy'], ink)

def house(L, o, tint, k):
    x = X(o['phi']); wpx = o['wt'] / o['d'] * PPR * 0.92; ztop = o['zt']; ybase = Y(o['d'], 0); ytop = Y(o['d'], ztop)
    wall = PAL[WALLS[k % len(WALLS)]]; wall = mix(wall, HAZE, tint); sh = darker(wall, 0.22); hi = lighter(wall, 0.18)
    roof_h = max(0.0, min(0.30 * (ybase - ytop), 0.18 * wpx * 2)); gable = (k % 3) != 1
    body_top = ytop + (roof_h if gable else 0)
    x0, x1 = x - wpx / 2, x + wpx / 2
    L.rr(x0, body_top, x1, ybase, 2.0, wall, 2.4)
    L.rr(x0 + 1.6, ybase - (ybase - body_top) * 0.14, x1 - 1.6, ybase - 1.6, 1.0, sh, 0)        # pied d'immeuble plus sombre
    L.rr(x0 + 1.6, body_top + 1.6, x1 - 1.6, body_top + (ybase - body_top) * 0.07, 1.0, hi, 0)  # liseret clair sous le toit
    nfl = max(1, int(round(ztop / 4.2))); ncol = max(2, int(round(o['wt'] / 4.0)))
    windows(L, x0 + wpx * 0.10, x1 - wpx * 0.10, body_top + (ybase - body_top) * 0.12, ybase - (ybase - body_top) * 0.22, ncol, nfl, 0.4, k * 7 + 3)
    L.rr(x + wpx * 0.12, ybase - (ybase - body_top) * 0.22, x + wpx * 0.12 + wpx * 0.14, ybase - 1.6, 2, PAL['wood'], 1.6)
    rc = mix(PAL['roof'] if k % 2 == 0 else PAL['roof2'], HAZE, tint)
    if gable:
        L.poly([(x0 - 2.5, body_top + 1.0), (x1 + 2.5, body_top + 1.0), (x, ytop)], rc, 2.4)
        L.poly([(x0 + wpx * 0.25, body_top - roof_h * 0.45), (x + 0.02 * wpx, body_top - roof_h * 0.45), (x + 0.02 * wpx, ytop + roof_h * 0.2)], darker(rc, 0.16), 0)
    else:
        L.rr(x0 - 2.5, ytop - 2.0, x1 + 2.5, ytop + (ybase - ytop) * 0.07, 1.5, rc, 2.4)
    if k % 4 == 0:  # cheminee
        L.rr(x0 + wpx * 0.7, ytop - 5, x0 + wpx * 0.7 + 5, body_top - 1, 1, mix(PAL['brick'], HAZE, tint), 1.8)

def tower(L, o, tint, k):
    x = X(o['phi']); wpx = o['wt'] / o['d'] * PPR * 0.9; ybase = Y(o['d'], 0); ytop = Y(o['d'], o['zt'])
    wall = mix(PAL['mint'] if k % 2 == 0 else PAL['sky'], HAZE, tint)
    L.rr(x - wpx / 2, ytop, x + wpx / 2, ybase, 3, wall, 2.4)
    L.rr(x - wpx / 2 + 2, ytop + 2, x - wpx * 0.12, ybase - 2, 2, lighter(wall, 0.18), 0)
    windows(L, x - wpx / 2 + 4, x + wpx / 2 - 4, ytop + 8, ybase - 6, 4, max(6, int(o['zt'] / 4.2)), 0.45, 99 + k, col_w=0.5, ink=1.2)
    L.rr(x - wpx * 0.35, ytop - 7, x + wpx * 0.35, ytop + 1, 2, mix(PAL['brick'], HAZE, tint), 2.0)

def tree(L, o, tint, k):
    x = X(o['phi']); d = o['d']; ybase = Y(d, 0); ytop = Y(d, o['zt']); wpx = o['wt'] / d * PPR; hpx = ybase - ytop
    kind = o['name'].split('_')[2] if o['name'].count('_') >= 2 else 'platane'
    g = mix(PAL['green'], HAZE, tint); gl = mix(PAL['greenL'], HAZE, tint); gd = mix(PAL['greenD'], HAZE, tint); trunk = mix(PAL['wood'], HAZE, tint)
    if kind == 'sapin':
        for i in range(3):
            yb = ybase - hpx * 0.14 - i * hpx * 0.24; yt = yb - hpx * 0.46; ww = wpx * (0.55 - 0.12 * i)
            L.poly([(x - ww, yb), (x + ww, yb), (x, yt)], g if i % 2 == 0 else gd, 2.4)
        L.rr(x - wpx * 0.06, ybase - hpx * 0.16, x + wpx * 0.06, ybase, 1, trunk, 2.0)
    elif kind == 'palmier':
        L.rr(x - wpx * 0.04, ytop + hpx * 0.28, x + wpx * 0.04, ybase, 1.5, trunk, 2.0)
        for a in (-70, -35, 0, 35, 70):
            r = math.radians(a); L.poly([(x, ytop + hpx * 0.30), (x + math.sin(r) * wpx * 0.5, ytop + hpx * 0.30 - math.cos(r) * hpx * 0.22 + hpx * 0.14), (x + math.sin(r) * wpx * 0.5, ytop + hpx * 0.30 - math.cos(r) * hpx * 0.22 + hpx * 0.26)], g if a % 70 == 0 else gl, 2.0)
    elif kind == 'arbuste':
        for dx, rr_, c in ((-0.28, 0.32, gd), (0.28, 0.32, gd), (0.0, 0.38, g)):
            L.ell(x + dx * wpx, ybase - hpx * 0.45, wpx * rr_, hpx * 0.45, c, 2.2)
        L.ell(x - wpx * 0.08, ybase - hpx * 0.6, wpx * 0.13, hpx * 0.14, gl, 0)
    else:
        L.rr(x - wpx * 0.07, ytop + hpx * 0.45, x + wpx * 0.07, ybase, 1.5, trunk, 2.2)
        cy = ytop + hpx * 0.30
        for dx, dy, rr_, c in ((-0.27, 0.10, 0.27, gd), (0.27, 0.10, 0.27, gd), (0.0, -0.02, 0.33, g)):
            L.ell(x + dx * wpx, cy + dy * hpx, wpx * rr_, hpx * rr_ * 1.05, c, 2.4)
        L.ell(x - wpx * 0.10, cy - hpx * 0.07, wpx * 0.16, hpx * 0.10, gl, 0)

def wheel(L, o, tint):
    x = X(o['phi']); d = o['d']; zc = 15.0; r_m = 13.5; cy = Y(d, zc); rpx = r_m / d * PPR
    col = mix(PAL['teal'], HAZE, tint); ring = mix(PAL['white'], HAZE, tint)
    L.poly([(x - rpx * 0.45, Y(d, 0)), (x, cy), (x + rpx * 0.45, Y(d, 0))], mix(PAL['navy'], HAZE, tint * 0.5), 2.2)
    L.ell(x, cy, rpx, rpx, (0, 0, 0, 0), 3.0)
    for i in range(8):
        a = math.pi * i / 8; L.line([(x - math.cos(a) * rpx, cy - math.sin(a) * rpx), (x + math.cos(a) * rpx, cy + math.sin(a) * rpx)], INK, 2.8)
        L.line([(x - math.cos(a) * rpx, cy - math.sin(a) * rpx), (x + math.cos(a) * rpx, cy + math.sin(a) * rpx)], ring, 1.0)
    for i in range(12):
        a = 2 * math.pi * i / 12; gx = x + math.cos(a) * rpx; gy = cy + math.sin(a) * rpx
        L.rr(gx - 4.2, gy - 3.0, gx + 4.2, gy + 4.0, 2, mix(PAL['yellow'] if i % 2 else PAL['brick'], HAZE, tint), 1.6)
    L.ell(x, cy, rpx * 0.12, rpx * 0.12, PAL['lit'], 2.0)

def wtower(L, o, tint):
    x = X(o['phi']); d = o['d']; yb = Y(d, 0); yt = Y(d, o['zt']); wpx = o['wt'] / d * PPR
    L.poly([(x - wpx * 0.30, yb), (x - wpx * 0.40, yt + (yb - yt) * 0.33), (x + wpx * 0.40, yt + (yb - yt) * 0.33), (x + wpx * 0.30, yb)], mix(PAL['navy'], HAZE, tint * 0.6), 2.2)
    L.rr(x - wpx * 0.5, yt + (yb - yt) * 0.05, x + wpx * 0.5, yt + (yb - yt) * 0.36, wpx * 0.12, mix(PAL['sky'], HAZE, tint), 2.6)
    L.poly([(x - wpx * 0.5, yt + (yb - yt) * 0.07), (x + wpx * 0.5, yt + (yb - yt) * 0.07), (x, yt - (yb - yt) * 0.08)], mix(PAL['roof'], HAZE, tint), 2.4)

def billboard(L, o, tint):
    x = X(o['phi']); d = o['d']; yb = Y(d, 0); yt = Y(d, o['zt']); wpx = max(o['wt'], 6.5) / d * PPR; hh = (yb - yt)
    L.rr(x - 1.6, yt + hh * 0.35, x + 1.6, yb, 0.5, mix(PAL['wood'], HAZE, tint), 1.8)
    L.rr(x - wpx / 2, yt, x + wpx / 2, yt + hh * 0.42, 3, mix(PAL['navy'], HAZE, tint * 0.5), 2.4)
    L.poly([(x + math.cos(a) * hh * 0.15 * (1 if i % 2 == 0 else 0.45) , yt + hh * 0.21 + math.sin(a) * hh * 0.15 * (1 if i % 2 == 0 else 0.45)) for i, a in ((i, -math.pi / 2 + i * math.pi / 5) for i in range(10))], PAL['lit'], 1.4)

def pylon(L, o, tint):
    x = X(o['phi']); d = o['d']; yb = Y(d, 0); yt = Y(d, o['zt']); hh = yb - yt
    L.rr(x - 1.5, yt, x + 1.5, yb, 0.5, mix(PAL['white'], HAZE, tint), 1.6)
    L.rr(x - hh * 0.09, yt, x + hh * 0.09, yt + hh * 0.34, 2.5, mix(PAL['cream'], HAZE, tint), 2.0)
    L.rr(x - hh * 0.065, yt + hh * 0.04, x + hh * 0.065, yt + hh * 0.30, 1.5, mix(PAL['navy'], HAZE, tint), 0)

def giant(L, o, tint):
    x = X(o['phi']); d = o['d']; yb = Y(d, 0); yt = Y(d, o['zt']); wpx = o['wt'] / d * PPR; hh = yb - yt
    if 'duck' in o['name']:
        c = mix(PAL['yellow'], HAZE, tint); L.ell(x, yb - hh * 0.30, wpx * 0.5, hh * 0.30, c, 2.6); L.ell(x + wpx * 0.22, yb - hh * 0.68, wpx * 0.22, hh * 0.28, c, 2.6)
        L.poly([(x + wpx * 0.40, yb - hh * 0.68), (x + wpx * 0.62, yb - hh * 0.62), (x + wpx * 0.40, yb - hh * 0.56)], mix(PAL['roof'], HAZE, tint), 2.0)
    elif 'whale' in o['name']:
        c = mix(PAL['sky'], HAZE, tint); L.ell(x, yb - hh * 0.4, wpx * 0.5, hh * 0.4, c, 2.6)
        for dx, dy in ((-0.2, 0.3), (0.1, 0.5), (0.25, 0.25)): L.ell(x + dx * wpx, yb - hh * dy, wpx * 0.09, hh * 0.09, PAL['white'], 0)
    else:
        L.ell(x, yb - hh * 0.5, wpx * 0.5, hh * 0.5, mix(PAL['yellow'], HAZE, tint), 2.6); L.ell(x, yb - hh * 0.5, wpx * 0.14, hh * 0.5, mix(PAL['white'], HAZE, tint), 0)

def hill(L, o, tint, col):
    x = X(o['phi']); d = o['d']; yb = Y(d, 0); yt = Y(d, o['zt']); wpx = o['wt'] / d * PPR
    L.ell(x, yb, wpx * 0.5, (yb - yt), col, 2.4)

def far_building(L, phi, d, w, h, tint, k):
    o = dict(name='fb', phi=phi, d=d, wt=w, zt=h, zb=0)
    (tower if k % 3 == 0 else house)(L, o, tint, k)

# ------------------------------------------------------------------ composition
def build_layers():
    near = Layer(HZROW - math.tan(math.radians(30)) * PPR, HZROW + math.tan(math.radians(8)) * PPR)
    mid = Layer(HZROW - math.tan(math.radians(35)) * PPR, HZROW + math.tan(math.radians(8)) * PPR)
    far = Layer(0, H)
    rr = random.Random(5)
    # ---- calque lointain (300 m) : collines, nuages, etoiles, lune (le ciel de base est un degrade numpy)
    for o in HILLS: hill(far, o, 0.5, mix(PAL['teal'], hx('#103C78'), 0.55))
    for i in range(150):      # sol lointain : gros ronds plus sombres, aplatis par la perspective (meme motif que le sol de la scene)
        phi = rr.uniform(-math.pi, math.pi); el = math.radians(rr.uniform(-9.5, -1.0)); d_ = 3.0 / math.tan(-el); cy = HZROW - math.tan(el) * PPR; cx = X(phi); rw = 7.0 / d_ * PPR
        far.ell(cx, cy, rw, rw * 0.22, hx('#2E9150', 120), 0)
    nuage = hx('#4AA6D4', 235)
    for i in range(16):
        phi = rr.uniform(-math.pi, math.pi); el = math.radians(rr.uniform(9, 24)); cx = X(phi); cy = HZROW - math.tan(el) * PPR; s = rr.uniform(22, 42)
        for dx, dy, q in ((-0.9, 0.2, 0.7), (0, -0.2, 1.0), (0.95, 0.15, 0.75)): far.ell(cx + dx * s, cy + dy * s * 0.6, s * q * 0.9, s * q * 0.62, nuage, 0)
    # lune : meme azimut que la lune de la scene, plus haute et plus grosse pour sortir de derriere les tours
    mphi = math.atan2(22, 262); mx = X(mphi); my = HZROW - math.tan(math.radians(15)) * PPR; mr = math.radians(4.4) * PPR
    far.ell(mx, my, mr * 1.5, mr * 1.5, hx('#FFD84A', 38), 0); far.ell(mx, my, mr * 1.2, mr * 1.2, hx('#FFD84A', 60), 0)
    far.ell(mx, my, mr, mr, PAL['moon'], 3.2)
    for dx, dy, q in ((-0.32, -0.22, 0.22), (0.30, 0.18, 0.26), (-0.10, 0.40, 0.14), (0.38, -0.30, 0.1)): far.ell(mx + dx * mr, my + dy * mr, q * mr, q * mr, hx('#F0B829'), 0)
    # ---- calque milieu (120 m)
    for k, o in enumerate(TOWERS): tower(mid, o, 0.30, k)
    for o in WTOWER: wtower(mid, o, 0.30)
    for o in WHEEL: wheel(mid, o, 0.30)
    midh = [o for o in HOUSES if o['d'] >= 62]
    for k, o in enumerate(midh): house(mid, o, 0.30, k + 2)
    for k in range(46):         # fond de ville : immeubles de remplissage tout autour (le decor 3D reel en a davantage)
        phi = rr.uniform(-math.pi, math.pi); d = rr.uniform(95, 190); h = rr.uniform(14, 46)
        far_building(mid, phi, d, rr.uniform(10, 17), h, 0.38, k)
    # ---- calque proche (50 m)
    nearh = [o for o in HOUSES if o['d'] < 62]
    kinds = ['platane', 'platane', 'sapin', 'arbuste', 'palmier', 'platane']
    for k in range(34):       # arbres de rue : silhouettes rondes a 40-55 m (les vrais arbres de la scene, a 13-27 m, ne sont pas peints : ils se decaleraient trop)
        phi = -math.pi + (k + rr.uniform(-0.3, 0.3)) * 2 * math.pi / 34; d = rr.uniform(40, 55); zt = rr.uniform(7, 11)
        tree(near, dict(name='static_tree_' + kinds[k % 6], phi=phi, d=d, wt=zt * 0.95, zt=zt), 0.0, k)
    for k, o in enumerate(sorted(nearh, key=lambda o: -o['d'])): house(near, o, 0.0, k)
    for o in BILL: billboard(near, o, 0.0)
    for o in PYL: pylon(near, o, 0.0)
    return near, mid, far

def sky_base(ground_profile=None):
    """Degrade de ciel (numpy, 1x) + sol : couleur plate par azimut tiree du sol cuit (pour raccorder le sol 3D), assombrie vers l'horizon."""
    top = np.array(hx('#0F1C66')[:3], np.float32) / 255; mid = np.array(hx('#1F4DAE')[:3], np.float32) / 255; hor = np.array(hx('#2F7CC8')[:3], np.float32) / 255
    img = np.zeros((H, W, 3), np.float32); rows = np.arange(H)
    el = np.degrees(np.arctan((HZROW - rows) / PPR))
    for r in range(H):
        e = el[r]
        if e >= 0:
            t = min(1.0, e / 40.0); c = hor * (1 - min(1, e / 12.0)) + mid * min(1, e / 12.0); c = c * (1 - t ** 1.3) + top * (t ** 1.3)
        else: c = None
        if c is not None: img[r, :, :] = c
    gr = np.array(hx('#47B565')[:3], np.float32) / 255
    gprof = ground_profile if ground_profile is not None else np.tile(gr, (W, 1))
    for r in range(H):
        if el[r] < 0:
            k = min(1.0, -el[r] / 6.0); img[r, :, :] = gprof * (0.82 + 0.18 * k)
    return img

def ground_from_bake():
    """Couleur moyenne du sol cuit entre -9 et -5 degres, par azimut, lissee sur 6 degres, puis saturee et eclaircie un peu (aplat plat)."""
    p = os.path.join(PANO, 'B_bake.webp')
    if not os.path.exists(p): return None
    b = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255
    Hb = b.shape[0]; r0 = int(round(HZROW + math.tan(math.radians(5)) * PPR)); r1 = int(round(HZROW + math.tan(math.radians(9)) * PPR))
    prof = np.median(b[r0:r1], 0)
    k = int(W / 360 * 30) | 1; ker = np.ones(k, np.float32) / k
    prof = np.stack([np.convolve(np.pad(prof[:, c], (k, k), mode='wrap'), ker, mode='same')[k:-k] for c in range(3)], 1)
    return np.clip(prof * 1.05, 0, 1)

def save_webp(arr, path, alpha=False, q=88):
    a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(a, 'RGBA' if alpha else 'RGB').save(path, quality=q, method=6, alpha_quality=100)
    return os.path.getsize(path)

def main():
    os.makedirs(PANO, exist_ok=True)
    near, mid, far = build_layers()
    nr, md, fr = near.small(), mid.small(), far.small()
    base = sky_base(ground_from_bake())
    fullcanvas = over(base, fr)
    def place(l, y0):
        a = np.zeros((H, W, 4), np.float32); a[int(round(y0)):int(round(y0)) + l.shape[0]] = l; return a
    mid_full = place(md, mid.y0); near_full = place(nr, near.y0)
    c_img = over(over(fullcanvas, mid_full), near_full)
    sizes = {}
    sizes['C'] = save_webp(c_img, os.path.join(PANO, 'C_peint.webp'))
    Image.fromarray((np.clip(c_img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(PANO, 'C_peint_preview.png'))
    # D : trois couches. Le ciel (300 m) garde le sol et les collines ; skyline (120 m) et proche (50 m) sont en RGBA.
    sizes['D_ciel'] = save_webp(fullcanvas, os.path.join(PANO, 'D_ciel.webp'))
    lay = {'D_ciel.webp': dict(horizon=HZ, H=H)}
    for nm, l, L_ in (('D_skyline', md, mid), ('D_proche', nr, near)):
        sizes[nm] = save_webp(l, os.path.join(PANO, nm + '.webp'), alpha=True)
        lay[nm + '.webp'] = dict(horizon=(HZROW - L_.y0) / (L_.y1 - L_.y0), H=l.shape[0], y0=L_.y0)
    json.dump(lay, open(os.path.join(PANO, 'D_layers.json'), 'w'), indent=1)
    # caps
    caps = json.load(open(os.path.join(PANO, 'caps.json'))) if os.path.exists(os.path.join(PANO, 'caps.json')) else {}
    hexc = lambda v: '#%02X%02X%02X' % tuple(int(x * 255) for x in v)
    caps.update({'horizon': HZ, 'phi0_deg': 180.0, 'C_top': hexc(c_img[:4].mean((0, 1))), 'C_bot': hexc(c_img[-4:].mean((0, 1))), 'D_top': hexc(c_img[:4].mean((0, 1))), 'D_bot': hexc(c_img[-4:].mean((0, 1)))})
    json.dump(caps, open(os.path.join(PANO, 'caps.json'), 'w'), indent=1)
    print({k: round(v / 1e6, 3) for k, v in sizes.items()}, 'H', H, 'HZ', round(HZ, 4))


def paint_E():
    """Option E : fond minimal. Ciel nuit en degrade, enorme lune, faisceaux de projecteurs de chantier, une ligne de collines basses, presque aucun objet."""
    rr = random.Random(21); L = Layer(0, H)
    for i in range(110):                                   # etoiles : petits autocollants jaunes et blancs
        phi = rr.uniform(-math.pi, math.pi); el = math.radians(rr.uniform(6, 39)); cx = X(phi); cy = HZROW - math.tan(el) * PPR; sz = rr.choice((5, 7, 9, 13)); col = PAL['lit'] if rr.random() < 0.4 else PAL['white']
        L.poly([(cx + math.cos(-math.pi / 2 + k * math.pi / 5) * sz * (1 if k % 2 == 0 else 0.42), cy + math.sin(-math.pi / 2 + k * math.pi / 5) * sz * (1 if k % 2 == 0 else 0.42)) for k in range(10)], col, 1.2 if sz > 8 else 0)
    # lune geante : meme azimut que la lune de la scene
    mphi = math.atan2(22, 262); mx = X(mphi); my = HZROW - math.tan(math.radians(17)) * PPR; mr = math.radians(13.5) * PPR
    for k, a in ((1.38, 28), (1.2, 46)): L.ell(mx, my, mr * k, mr * k, hx('#FFD84A', a), 0)
    L.ell(mx, my, mr, mr, PAL['moon'], 4.0)
    L.ell(mx + mr * 0.12, my + mr * 0.08, mr * 0.84, mr * 0.84, hx('#FFE58A'), 0)
    for dx, dy, q in ((-0.38, -0.30, 0.20), (0.34, 0.22, 0.25), (-0.12, 0.48, 0.13), (0.42, -0.34, 0.11), (-0.5, 0.2, 0.09)):
        L.ell(mx + dx * mr, my + dy * mr, q * mr, q * mr, hx('#F0B829'), 2.0)
    # collines basses (un seul ton, sans detail)
    for i in range(34):
        phi = -math.pi + i * 2 * math.pi / 34 + rr.uniform(-0.05, 0.05); cx = X(phi); h = rr.uniform(14, 34); w = rr.uniform(60, 120)
        L.ell(cx, HZROW + 6, w, h, hx('#0E3A86'), 0)
    # faisceaux : trapezes clairs qui montent de lampes posees au sol, et se croisent
    for az, lean, wid in ((-52, 14, 1.0), (-24, -9, 1.2), (32, 11, 0.9), (48, -13, 1.1), (96, 8, 1.0), (140, -10, 1.2), (-110, 12, 1.0), (-160, -8, 0.9)):
        cx = X(math.radians(az)); base = HZROW + 6; top = HZROW - math.tan(math.radians(46)) * PPR; dxs = lean * 36
        L.poly([(cx - 14 * wid, base), (cx + 14 * wid, base), (cx + dxs + 92 * wid, top), (cx + dxs - 92 * wid, top)], hx('#FFF1B0', 52), 0)
        L.poly([(cx - 6 * wid, base), (cx + 6 * wid, base), (cx + dxs + 38 * wid, top), (cx + dxs - 38 * wid, top)], hx('#FFF6D0', 60), 0)
        L.rr(cx - 3, base - 8, cx + 3, base + 4, 1, INK, 0); L.ell(cx, base - 10, 8, 6, PAL['lit'], 1.6)
    a = L.small(); base_img = sky_base(None)
    # sol : plat, sombre (aucun objet), degrade doux vers l'horizon
    rows = np.arange(H); el = np.degrees(np.arctan((HZROW - rows) / PPR)); gcol = np.array(hx('#0B5C7A')[:3], np.float32) / 255; gdark = np.array(hx('#083F5A')[:3], np.float32) / 255
    for r in range(H):
        if el[r] < 0: k = min(1, -el[r] / 12.0); base_img[r, :, :] = gcol * (1 - k) + gdark * k
    img = over(base_img, a)
    sz = save_webp(img, os.path.join(PANO, 'E_minimal.webp'))
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(PANO, 'E_minimal_preview.png'))
    caps = json.load(open(os.path.join(PANO, 'caps.json'))); hexc = lambda v: '#%02X%02X%02X' % tuple(int(x * 255) for x in v)
    caps.update({'E_top': hexc(img[:4].mean((0, 1))), 'E_bot': hexc(img[-4:].mean((0, 1)))}); json.dump(caps, open(os.path.join(PANO, 'caps.json'), 'w'), indent=1)
    print('E', round(sz / 1e6, 3), 'Mo')

if __name__ == '__main__':
    main(); paint_E()
