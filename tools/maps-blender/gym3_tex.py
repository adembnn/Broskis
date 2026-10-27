"""Textures du gymnase de Millbrook (chapitre 1, #13), fabriquees par script : aucune image telechargee, aucune police du systeme.
Lancer : blender -b --factory-startup --python gym3_tex.py
Sort dans tools/maps-blender/gym3-tex/ :
  terrain.png (1024, 16 cases de 256 px = 1 m : parquet, briques peintes, parpaing, toile du ring)
  props.png   (1024, 16 cases de 256 px : acier, emails, vert ecole, marine, bois, caoutchouc, carton, jaune, peau)
  decals.png  (1024, bannieres, affiches, panneaux, tableau, marques au sol, avec alpha)
  layout.json (position de chaque case / decalque, lu par gym3.py ; liste des supports de texte)
Total : 7 + 9 = 16 familles de surfaces (hors decalques). Lettres : police de traits dessinee dans tex_lib.py.
"""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from tex_lib import *

OUT = os.path.join(HERE, 'gym3-tex'); os.makedirs(OUT, exist_ok=True)
INK = hexc('#241A14'); CREAM = hexc('#F1E8D0'); WHITE = hexc('#F4F1E8'); RED = hexc('#B8453A'); NAVY = hexc('#1F3A66')
GREEN = hexc('#2F6E5A'); YEL = hexc('#E3B92E'); BLUE = hexc('#2B5BA0')

# ================================================================ terrain (cases de 256 px = 1 m)
def parquet_cell(n, rng, v):
    """Parquet d'erable verni : 16 lames de 6 cm, joints decales, grain, usure de passage, rayures."""
    base = hexc({'a': '#E8D3A2', 'b': '#E0C998', 'c': '#E3CE9E'}[v])
    S = 16; sh = n // S
    yy, xx = np.mgrid[0:n, 0:n]
    row = yy // sh
    # lames : longueurs aleatoires qui bouclent exactement sur n
    board = np.zeros((n, n), int); bid = 0
    for r in range(S):
        x = int(rng.integers(0, 90)); cuts = [x]
        while True:
            x += int(rng.integers(70, 140))
            if x >= cuts[0] + n - 50: break
            cuts.append(x)
        cuts = [c % n for c in cuts]; cuts.sort()
        for i, c in enumerate(cuts):
            c2 = cuts[(i + 1) % len(cuts)]
            m = (row == r) & (((xx >= c) & (xx < c2)) if c2 > c else ((xx >= c) | (xx < c2)))
            board[m] = bid; bid += 1
    jit = rng.normal(0, 0.035, bid + 1); hue = rng.normal(0, 0.012, (bid + 1, 3))
    col = base[None, None, :] * (1 + jit[board])[..., None] + hue[board]
    grain = fbm(n, 2, 4, rng, aniso=(1, 16)); grain2 = fbm(n, 6, 3, rng, aniso=(1, 28))
    col = col * (0.9 + 0.12 * grain + 0.06 * grain2)[..., None]
    # joints entre lames (fins, sombres) et biseau clair en dessous
    ry = yy % sh
    gap = 1 - smooth(np.minimum(ry, sh - ry).astype(float), 0.4, 1.4)
    col = col * (1 - 0.35 * gap[..., None])
    hi = (ry == 1).astype(float) * 0.05
    col = col + hi[..., None]
    # bouts de lames
    edge = np.zeros((n, n))
    for r in range(S):
        m = row == r
        b = board[:, :]
        d = (b != np.roll(b, 1, 1)) & m
        edge = np.maximum(edge, d.astype(float))
    edge = np.maximum(edge, np.roll(edge, 1, 1) * 0.6)
    col = col * (1 - 0.30 * edge[..., None])
    # vernis : grands reflets doux et usure de passage plus grise
    col *= (0.97 + 0.07 * fbm(n, 2, 3, rng))[..., None]
    wear = smooth(fbm(n, 3, 4, rng), 0.55, 0.78)
    col = mix(col, col * 0.88 + hexc('#CDBF9F') * 0.12, wear * 0.35)
    # rayures et traces de semelles
    for _ in range(9 if v != 'c' else 16):
        sx = int(rng.integers(0, n)); sy = int(rng.integers(0, n))
        cr = rwalk(n, rng, (sx, sy), int(rng.integers(8, 36)), w=0.7, bias=(rng.normal(0.5, 0.8), rng.normal(0, 0.4)), jitter=0.2, branch=0.0)
        col = mix(col, col * 0.62, cr * 0.5)
    if v == 'c':
        st = smooth(fbm(n, 3, 4, rng), 0.62, 0.74); col = mix(col, col * np.array([0.78, 0.76, 0.72]), st * 0.5)
    col -= speckle(n, rng, 0.05, 0.03)[..., None]
    return np.clip(col, 0, 1)

def brick_cell(n, rng, paint, flake='#8E5C48', kind='cream'):
    """Briques peintes : 12 rangs, 4 briques par metre, joints creux, ecailles, traces de ballons, coulures."""
    R = 12; yy, xx = np.mgrid[0:n, 0:n]
    row = (yy * R) // n; ry = yy - (row * n) // R; rh = n // R
    off = (row % 2) * (n // 8)
    bx = (xx + off) % (n // 4); bidx = ((xx + off) // (n // 4)) % 4
    gy = np.minimum(ry, rh - ry).astype(float); gx = np.minimum(bx, n // 4 - bx).astype(float)
    d = np.minimum(gy, gx)
    mortar = 1 - smooth(d, 1.2, 3.0)
    tone = rng.normal(0, 0.018, (R, 4))[row, bidx]
    col = hexc(paint)[None, None, :] * (1 + tone)[..., None]
    col = col * (0.94 + 0.1 * fbm(n, 4, 4, rng))[..., None]
    # relief : haut de brique clair, bas ombre
    ph = np.clip(ry / rh, 0, 1)
    col = col * (1 + 0.07 * (1 - smooth(ph, 0.0, 0.25)) - 0.1 * smooth(ph, 0.75, 1.0))[..., None]
    mcol = hexc(paint) * (0.72 if kind == 'cream' else 0.6)
    col = col * (1 - mortar[..., None]) + mcol[None, None, :] * (0.85 + 0.2 * fbm(n, 8, 3, rng))[..., None] * mortar[..., None]
    # ecailles : la peinture saute et laisse voir la brique (ou l'ancienne couche)
    m = 0.6 * fbm(n, 5, 5, rng) + 0.4 * fbm(n, 22, 3, rng)
    chips = smooth(m, 0.78, 0.81)
    under = hexc(flake)[None, None, :] * (0.8 + 0.4 * fbm(n, 12, 3, rng))[..., None]
    col = mix(col, col * 0.85, smooth(m, 0.75, 0.78) * (1 - chips) * 0.6)
    col = mix(col, under, chips * 0.9)
    # coulures verticales et poussiere
    drip = smooth(fbm(n, 5, 4, rng, aniso=(1, 7)), 0.55, 0.8)
    col = mix(col, col * 0.78, drip * 0.45)
    if kind == 'green':   # impacts de ballons : taches rondes claires
        for _ in range(9):
            cx, cy = rng.integers(0, n, 2); r = rng.uniform(10, 22)
            dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
            col = mix(col, hexc('#B9C7BD'), np.clip(1 - dd, 0, 1) * 0.16 * (1 - smooth(dd, 0.9, 1.0)))
    col -= speckle(n, rng, 0.06, 0.04)[..., None]
    return np.clip(col, 0, 1)

def block_cell(n, rng):
    """Parpaing peint gris-vert : blocs de 50 x 20 cm, joints epais, microfissures."""
    R = 5; yy, xx = np.mgrid[0:n, 0:n]
    row = (yy * R) // n; ry = yy - (row * n) // R; rh = n // R
    off = (row % 2) * (n // 4)
    bx = (xx + off) % (n // 2)
    d = np.minimum(np.minimum(ry, rh - ry), np.minimum(bx, n // 2 - bx)).astype(float)
    mortar = 1 - smooth(d, 1.5, 3.8)
    tone = rng.normal(0, 0.02, (R, 2))[row, ((xx + off) // (n // 2)) % 2]
    col = hexc('#B3BDB2')[None, None, :] * (1 + tone)[..., None] * (0.92 + 0.12 * fbm(n, 3, 4, rng))[..., None]
    col = col * (1 - 0.1 * np.clip(ry / rh, 0, 1) ** 4)[..., None]
    col = col * (1 - mortar[..., None]) + hexc('#8E978C')[None, None, :] * mortar[..., None]
    col -= speckle(n, rng, 0.09, 0.08)[..., None]
    cr = rwalk(n, rng, (int(rng.integers(20, 230)), 10), 50, w=0.8, bias=(rng.normal(0, 0.5), 1), branch=0.03)
    col = mix(col, hexc('#5B635A'), cr * 0.6)
    dirt = smooth(fbm(n, 4, 5, rng, aniso=(1, 3)), 0.6, 0.8)
    col = mix(col, col * 0.78, dirt * 0.5)
    return np.clip(col, 0, 1)

def canvas_cell(n, rng):
    """Toile du ring : coton tendu gris clair, trame fine, salissures, traces de pas, couture de feutre."""
    yy, xx = np.mgrid[0:n, 0:n]
    base = hexc('#C4CACD')
    weave = 0.025 * (((xx // 2) + (yy // 2)) % 2) + 0.02 * fbm(n, 64, 1, rng)
    col = base[None, None, :] * (0.95 + 0.08 * fbm(n, 3, 4, rng) + weave)[..., None]
    st = smooth(fbm(n, 4, 5, rng), 0.58, 0.8)
    col = mix(col, col * np.array([0.88, 0.89, 0.92]), st * 0.35)
    for _ in range(10):
        cr = rwalk(n, rng, (int(rng.integers(0, n)), int(rng.integers(0, n))), int(rng.integers(10, 30)), w=1.5, bias=(rng.normal(0, 1), rng.normal(0, 1)), jitter=0.5, branch=0.0)
        col = mix(col, hexc('#8E93A0'), cr * 0.22)
    # bandes de toile cousues (25 cm) en alternance sombre/claire, joints de tuile, grosses salissures
    band = ((xx * 4) // n) % 2
    col = col * (1 - 0.07 * band[..., None])
    edge = np.minimum(np.minimum(xx, n - xx), np.minimum(yy, n - yy)).astype(float)
    col = col * (1 - 0.18 * (1 - smooth(edge, 0.5, 3.0)))[..., None]
    seam = (np.abs(yy - n // 2) < 1.5).astype(float)
    col = col * (1 - 0.15 * seam[..., None])
    big = smooth(fbm(n, 2, 4, rng), 0.45, 0.65)
    col = mix(col, col * np.array([0.8, 0.82, 0.86]), big * 0.55)
    col -= speckle(n, rng, 0.05, 0.05)[..., None]
    return np.clip(col, 0, 1)

TERRAIN = ['parquet_a', 'parquet_b', 'parquet_c', 'brick', 'brick_green', 'block', 'canvas']

def make_terrain(n, rng):
    return {'parquet_a': parquet_cell(n, rng, 'a'), 'parquet_b': parquet_cell(n, rng, 'b'), 'parquet_c': parquet_cell(n, rng, 'c'),
            'brick': brick_cell(n, rng, '#D3CDB7', '#857062', 'cream'), 'brick_green': brick_cell(n, rng, '#3B7360', '#CFC9B1', 'green'),
            'block': block_cell(n, rng), 'canvas': canvas_cell(n, rng)}

# ================================================================ accessoires
def steel_cell(n, rng):
    c = hexc('#A0A8B0'); b = fbm(n, 2, 5, rng, aniso=(1, 40))
    col = c[None, None, :] * (0.82 + 0.3 * b)[..., None]
    rm = smooth(fbm(n, 12, 4, rng), 0.62, 0.8); col = mix(col, hexc('#8F5B3A') * 0.9, rm * 0.4)
    col += speckle(n, rng, 0.1, 0.02)[..., None]
    return np.clip(col, 0, 1)

def rubber_cell(n, rng):
    c = hexc('#33343A'); col = c[None, None, :] * (0.8 + 0.4 * fbm(n, 8, 4, rng))[..., None]
    col += speckle(n, rng, 0.12, 0.05)[..., None]
    return col + (0.04 * np.sin(np.arange(n)[None, :] / n * 2 * math.pi * 24))[..., None]

def wood_cell(n, rng):
    """Planches de gradins : 4 planches, grain, usure grise, clous."""
    base = hexc('#BCA27A'); pl = n // 4
    yy, xx = np.mgrid[0:n, 0:n]; idx = yy // pl
    jit = rng.normal(0, 0.06, 4); g = np.zeros((n, n))
    for i in range(4): g = np.where(idx == i, fbm(n, 2, 4, rng, aniso=(1, 14)), g)
    col = base[None, None, :] * (1 + jit[idx])[..., None] * (0.82 + 0.4 * g)[..., None]
    wear = smooth(fbm(n, 4, 4, rng), 0.55, 0.75)
    col = mix(col, col * 0.55 + hexc('#8C8A84') * 0.45, wear * 0.5)
    gap = 1 - smooth(np.minimum(yy % pl, pl - (yy % pl)), 1.0, 2.6); col = mix(col, col * 0.3, gap * 0.9)
    for i in range(4):
        for xn in (22, 234):
            r = (xx - xn) ** 2 + (yy - (i * pl + pl // 2)) ** 2
            col = mix(col, np.ones(3) * 0.28, np.clip(1.3 - r / 5.0, 0, 1) * 0.8)
    return col

def cardboard_cell(n, rng):
    c = hexc('#BCA583'); yy, xx = np.mgrid[0:n, 0:n]
    col = c[None, None, :] * (0.88 + 0.14 * fbm(n, 5, 4, rng) + 0.07 * np.sin(yy / n * 2 * math.pi * 32))[..., None]
    col -= speckle(n, rng, 0.08, 0.05)[..., None]
    return mix(col, col * 0.78, smooth(fbm(n, 4, 4, rng), 0.6, 0.78) * 0.5)

PROPS = ['steel', 'cream', 'green', 'navy', 'wood', 'rubber', 'cardboard', 'yellow', 'skin']

def make_props(n, rng):
    return {'steel': steel_cell(n, rng), 'cream': paint_cell(n, rng, '#E4DECE', chip=0.8, primer='#7A746C', rust=False),
            'green': paint_cell(n, rng, '#2F6E5A', chip=0.86, primer='#52665C', rust=False),
            'navy': paint_cell(n, rng, '#2A4878', chip=0.84, primer='#4A5568'), 'wood': wood_cell(n, rng),
            'rubber': rubber_cell(n, rng), 'cardboard': cardboard_cell(n, rng),
            'yellow': paint_cell(n, rng, '#DDB62C', chip=0.76), 'skin': paint_cell(n, rng, '#EDC29A', chip=0.97, rust=False)}

# ================================================================ decalques
TEXTS = []      # supports de texte lisibles (compte controle par gym3_check.py : 8 au plus)

def finish(c, rng, wear=0.5):
    """Usure d'un support : ecailles, taches, bord sombre."""
    n = max(c.w, c.h)
    m = fbm(n, 8, 5, rng)[:c.h, :c.w]; c.over(smooth(m, 0.66, 0.72) * c.a[..., 3], hexc('#7A7468'), 0.35 * wear)
    st = fbm(n, 3, 4, rng)[:c.h, :c.w]; c.over(smooth(st, 0.62, 0.85) * c.a[..., 3], hexc('#4A4036'), 0.14 * wear)
    sp = (rng.random((c.h, c.w)) < 0.0015) * c.a[..., 3]; c.over(sp, hexc('#CFC8B8'), 0.6)

def cloth(c, rng, sag=0.12):
    """Plis verticaux doux d'une toile suspendue."""
    xs = np.arange(c.w)[None, :]; ys = np.arange(c.h)[:, None]
    fold = 0.5 + 0.5 * np.sin(xs / c.w * math.pi * 6 + 0.9 * np.sin(ys / c.h * 3))
    c.over(np.ones((c.h, c.w)) * c.a[..., 3] * 0.0, (0, 0, 0), 0)
    shade = 1 - sag * fold
    c.a[..., :3] *= shade[..., None]

def d_skirt(rng, w=512, h=112):
    TEXTS.append('skirt')
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#1E3560'), r=4)
    c.rect(5, 5, w - 5, h - 5, hexc('#2A4878'), r=3)
    c.line_poly([(10, 10), (w - 10, 10), (w - 10, h - 10), (10, h - 10), (10, 10)], 2.5, CREAM, alpha=0.85)
    c.text('CRANKSHAFT WRESTLING', 33, w / 2, 20, CREAM, weight=0.9, anchor='c', track=0.45)
    s = 'SINCE 19'
    sx = 0; wlen = text_width('SINCE 1937', 24, 0.5); x0 = w / 2 - wlen / 2
    w1, _ = c.text('SINCE 19', 24, x0, 74, hexc('#E3B92E'), weight=0.9, anchor='l', track=0.5)
    # le 8 de 1987 est recouvert d'un rectangle de peinture, puis repeint en 3 (a la main)
    px = x0 + w1 + 1
    c.rect(px - 2, 70, px + 17, 100, hexc('#2A4878'), r=1)
    c.text('3', 24, px + 8, 75, hexc('#E3B92E'), weight=1.0, anchor='c', jitter=rng, track=0.4)
    c.text('7', 24, px + 22, 74, hexc('#E3B92E'), weight=0.9, anchor='l', track=0.5)
    cloth(c, rng, 0.10); finish(c, rng, 0.4)
    return c.a

def d_scoreboard(rng, w=320, h=130):
    TEXTS.append('scoreboard')
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#1D2326'), r=6); c.rect(6, 6, w - 6, h - 6, hexc('#2A3236'), r=4)
    # ampoules eteintes en fond (grille), chiffres allumes en ambre pale
    for gy in range(34, 110, 8):
        for gx in range(18, w - 12, 8): c.disk(gx, gy, 2, 2, hexc('#3C4549'))
    amber = hexc('#F4D36B')
    c.text('HOME', 16, w * 0.25, 12, hexc('#E8E2CF'), weight=0.9, anchor='c', track=0.5)
    c.text('GUEST', 16, w * 0.75, 12, hexc('#E8E2CF'), weight=0.9, anchor='c', track=0.5)
    c.text('0', 56, w * 0.19, 40, amber, weight=1.3, anchor='c'); c.text('0', 56, w * 0.31, 40, amber, weight=1.3, anchor='c')
    c.text('0', 56, w * 0.69, 40, amber, weight=1.3, anchor='c'); c.text('0', 56, w * 0.81, 40, hexc('#6E6A52'), weight=1.3, anchor='c')   # une ampoule grillee
    c.disk(w * 0.5, 66, 3, 3, amber); c.disk(w * 0.5, 82, 3, 3, amber)
    finish(c, rng, 0.5); return c.a

def nigel_face(c, cx, cy, rng, s=1.0):
    c.disk(cx, cy + 62 * s, 74 * s, 62 * s, hexc('#6E3AA8'))
    c.poly([(cx - 20 * s, cy + 36 * s), (cx, cy + 90 * s), (cx + 20 * s, cy + 36 * s)], hexc('#F4F1E8'))
    c.poly([(cx - 4 * s, cy + 44 * s), (cx + 4 * s, cy + 44 * s), (cx + 8 * s, cy + 96 * s), (cx, cy + 108 * s), (cx - 8 * s, cy + 96 * s)], hexc('#C23B2A'))
    c.disk(cx, cy, 52 * s, 56 * s, hexc('#F1C9A0'))
    c.poly([(cx - 46 * s, cy - 30 * s), (cx - 30 * s, cy - 78 * s), (cx - 12 * s, cy - 44 * s), (cx, cy - 86 * s), (cx + 14 * s, cy - 44 * s),
            (cx + 32 * s, cy - 78 * s), (cx + 46 * s, cy - 30 * s), (cx + 20 * s, cy - 52 * s), (cx - 20 * s, cy - 52 * s)], hexc('#3A2418'))
    c.disk(cx - 18 * s, cy - 6 * s, 8 * s, 11 * s, hexc('#FFFFFF')); c.disk(cx + 18 * s, cy - 6 * s, 8 * s, 11 * s, hexc('#FFFFFF'))
    c.disk(cx - 16 * s, cy - 4 * s, 4 * s, 5 * s, INK); c.disk(cx + 20 * s, cy - 4 * s, 4 * s, 5 * s, INK)
    c.line_poly([(cx - 30 * s, cy - 24 * s), (cx - 8 * s, cy - 28 * s)], 5 * s, INK, wob=0.5, rng=rng)
    c.line_poly([(cx + 8 * s, cy - 28 * s), (cx + 30 * s, cy - 22 * s)], 5 * s, INK, wob=0.5, rng=rng)
    c.disk(cx, cy + 6 * s, 6 * s, 9 * s, hexc('#E5A883'))
    c.poly([(cx - 52 * s, cy + 16 * s), (cx - 26 * s, cy + 8 * s), (cx, cy + 20 * s), (cx + 26 * s, cy + 8 * s), (cx + 54 * s, cy + 16 * s),
            (cx + 36 * s, cy + 36 * s), (cx, cy + 26 * s), (cx - 36 * s, cy + 36 * s)], hexc('#3A2418'))
    c.disk(cx, cy + 40 * s, 15 * s, 9 * s, hexc('#7A2A20'))

def d_poster(rng, w=220, h=320):
    TEXTS.append('poster_nigel')
    c = Canvas(w, h); paper_bg(c, rng, '#F0DFB0')
    c.line_poly([(8, 8), (w - 10, 6), (w - 7, h - 10), (10, h - 6), (8, 8)], 4, INK, wob=1.2, rng=rng)
    c.text('TUESDAY', 36, w / 2, 14, hexc('#C23B2A'), weight=0.75, anchor='c', jitter=rng)
    c.text('NIGHT', 24, w / 2, 56, INK, weight=0.65, anchor='c', jitter=rng)
    nigel_face(c, w / 2, 168, rng, 0.78)
    c.seg((w / 2 + 40, 218), (w / 2 + 76, 180), 5, hexc('#5A5A60')); c.disk(w / 2 + 80, 176, 10, 10, hexc('#9AA0A8'))
    c.text('MILLBROOK GYM', 18, w / 2, 266, INK, weight=0.7, anchor='c', jitter=rng)
    c.text('BYO CHAIR', 13, w / 2, 292, hexc('#C23B2A'), weight=0.6, anchor='c', rot=-2, jitter=rng)
    for (tx, ty) in ((16, 12), (w - 16, 12), (16, h - 12), (w - 16, h - 12)): c.rect(tx - 16, ty - 6, tx + 16, ty + 6, hexc('#EAD69A'), alpha=0.7)
    finish(c, rng, 0.35); return c.a

def d_soldout(rng, w=270, h=180):
    TEXTS.append('soldout')
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#6B5F52'), r=6); c.rect(7, 7, w - 7, h - 7, hexc('#EEF0EA'), r=3)
    sm = fbm(max(w, h), 4, 4, rng)[:h, :w]; c.over(smooth(sm, 0.5, 0.8), hexc('#C9CFCB'), 0.35)
    c.text('TONIGHT', 22, w / 2, 16, hexc('#1F4E9E'), weight=0.7, anchor='c', jitter=rng)
    c.text('SOLD OUT', 40, w / 2, 48, hexc('#C23B2A'), weight=0.9, anchor='c', jitter=rng)
    c.text('14/14', 30, w / 2, 108, hexc('#1F4E9E'), weight=0.8, anchor='c', jitter=rng)
    c.line_poly([(w / 2 - 60, 98), (w / 2 + 64, 94)], 3, hexc('#C23B2A'), wob=0.7, rng=rng)
    finish(c, rng, 0.2); return c.a

def emblem(c, kind, cx, cy, s, col):
    if kind == 'knight':
        c.poly([(cx - 14 * s, cy + 22 * s), (cx - 10 * s, cy), (cx - 18 * s, cy - 6 * s), (cx - 4 * s, cy - 24 * s), (cx + 8 * s, cy - 22 * s),
                (cx + 16 * s, cy - 6 * s), (cx + 8 * s, cy + 6 * s), (cx + 12 * s, cy + 22 * s)], col)
    elif kind == 'ball':
        c.disk(cx, cy, 20 * s, 20 * s, col); c.line_poly([(cx - 20 * s, cy), (cx + 20 * s, cy)], 2, INK, alpha=0.7); c.line_poly([(cx, cy - 20 * s), (cx, cy + 20 * s)], 2, INK, alpha=0.7)
    elif kind == 'star':
        pts = []
        for i in range(10):
            r = (22 if i % 2 == 0 else 9) * s; a = -math.pi / 2 + i * math.pi / 5; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        c.poly(pts, col)
    elif kind == 'cup':
        c.poly([(cx - 16 * s, cy - 18 * s), (cx + 16 * s, cy - 18 * s), (cx + 10 * s, cy + 6 * s), (cx - 10 * s, cy + 6 * s)], col)
        c.rect(cx - 4 * s, cy + 6 * s, cx + 4 * s, cy + 18 * s, col); c.rect(cx - 14 * s, cy + 18 * s, cx + 14 * s, cy + 24 * s, col)
    else:
        c.poly([(cx - 20 * s, cy + 14 * s), (cx, cy - 16 * s), (cx + 20 * s, cy + 14 * s), (cx + 10 * s, cy + 14 * s), (cx, cy), (cx - 10 * s, cy + 14 * s)], col)

def scribble(c, rng, x0, x1, y, h, col, w=2.2):
    """Faux texte : des petits traits a hauteur de lettre, illisibles (le support reste sans mot)."""
    x = x0
    while x < x1:
        ww = rng.uniform(4, 10)
        c.line_poly([(x, y + rng.uniform(0, h)), (x + ww * 0.5, y + rng.uniform(0, h)), (x + ww, y + rng.uniform(0, h))], w, col, wob=0.3, rng=rng)
        x += ww + rng.uniform(3, 6)

def d_banner(rng, kind, w=110, h=200):
    bg = {'champs': '#2F6E5A', 'b': '#E8E0C8', 'c': '#DDB62C', 'd': '#2F6E5A', 'e': '#2A4878'}[kind]
    fg = {'champs': '#E3B92E', 'b': '#2A4878', 'c': '#2A4878', 'd': '#F1E8D0', 'e': '#E3B92E'}[kind]
    c = Canvas(w, h); c.rect(0, 0, w, h, hexc(bg), r=2)
    c.poly([(0, h - 22), (w / 2, h), (w, h - 22), (w, h), (0, h)], hexc('#FFFFFF'), alpha=0.0)
    c.rect(5, 5, w - 5, h - 5, hexc(fg), alpha=0.0)
    c.line_poly([(6, 6), (w - 6, 6), (w - 6, h - 6), (6, h - 6), (6, 6)], 2, hexc(fg), alpha=0.8)
    if kind == 'champs':
        TEXTS.append('banner_champs')
        c.text('STATE', 16, w / 2, 14, hexc(fg), weight=0.9, anchor='c', track=0.5)
        c.text('CHAMPS', 16, w / 2, 36, hexc(fg), weight=0.9, anchor='c', track=0.5)
        emblem(c, 'cup', w / 2, 98, 1.25, hexc(fg))
        c.text('1994', 22, w / 2, 144, hexc(fg), weight=1.0, anchor='c', track=0.5)
    else:
        em = {'b': 'knight', 'c': 'star', 'd': 'ball', 'e': 'cup'}[kind]
        emblem(c, em, w / 2, 62, 1.5, hexc(fg))
        scribble(c, rng, 16, w - 16, 112, 12, hexc(fg)); scribble(c, rng, 24, w - 24, 134, 10, hexc(fg))
    # franges
    for x in range(8, w - 6, 6): c.line_poly([(x, h - 4), (x + rng.normal(0, 0.6), h + 0)], 2, hexc('#C9A64A'), alpha=0.0)
    cloth(c, rng, 0.14); finish(c, rng, 0.5); return c.a

def d_muskrat(rng, w=280, h=210):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#2F6E5A'), r=5); c.rect(6, 6, w - 6, h - 6, hexc('#E8E0C8'), r=3)
    cx, cy = w / 2, h / 2 + 8
    br = hexc('#6F5441'); br2 = hexc('#8A6B52'); cr = hexc('#F1E8D0')
    c.disk(cx, cy, 86, 86, hexc('#2F6E5A'))
    c.seg((cx + 38, cy + 56), (cx + 96, cy + 40), 10, br)         # queue
    c.disk(cx, cy + 34, 44, 40, br)                                  # corps
    c.seg((cx - 30, cy + 8), (cx - 62, cy - 26), 18, br); c.seg((cx + 30, cy + 8), (cx + 62, cy - 26), 18, br)      # bras leves
    c.disk(cx - 66, cy - 32, 13, 13, br2); c.disk(cx + 66, cy - 32, 13, 13, br2)                                   # poings
    c.disk(cx, cy - 22, 36, 33, br)                                  # tete
    c.disk(cx - 24, cy - 48, 11, 11, br); c.disk(cx + 24, cy - 48, 11, 11, br)                                    # oreilles
    c.disk(cx, cy - 8, 20, 15, br2)                                  # museau
    c.disk(cx, cy - 15, 6, 4, INK)
    c.rect(cx - 7, cy - 4, cx - 1, cy + 8, cr, r=1); c.rect(cx + 1, cy - 4, cx + 7, cy + 8, cr, r=1)               # dents
    c.disk(cx - 14, cy - 26, 5, 6, WHITE); c.disk(cx + 14, cy - 26, 5, 6, WHITE); c.disk(cx - 13, cy - 25, 2.4, 2.8, INK); c.disk(cx + 15, cy - 25, 2.4, 2.8, INK)
    c.line_poly([(cx - 22, cy - 34), (cx - 6, cy - 31)], 4, INK); c.line_poly([(cx + 6, cy - 31), (cx + 22, cy - 34)], 4, INK)
    for sgn in (-1, 1):
        for k in range(3): c.line_poly([(cx + sgn * 14, cy - 8 + k * 4), (cx + sgn * 34, cy - 12 + k * 7)], 1.4, INK, alpha=0.6)
    finish(c, rng, 0.9); return c.a

def d_fanface(rng, kind, w=150, h=230):
    c = Canvas(w, h); c.rect(0, 0, w, h, hexc('#BCA583'), r=6); c.rect(5, 5, w - 5, h - 5, hexc('#F3E8D2'), r=4)
    skin = hexc(['#EDC8A0', '#D9A67E', '#F2D3B3'][kind]); cx = w / 2
    c.disk(cx, 82, 52, 56, skin)
    if kind == 0:
        c.disk(cx - 18, 76, 8, 10, WHITE); c.disk(cx + 18, 76, 8, 10, WHITE); c.disk(cx - 16, 78, 4, 5, INK); c.disk(cx + 20, 78, 4, 5, INK)
        c.disk(cx, 110, 14, 10, hexc('#7A2A20')); c.disk(cx, 40, 54, 26, hexc('#3A2418'))
    elif kind == 1:
        c.disk(cx - 18, 76, 8, 8, INK); c.disk(cx + 18, 76, 8, 8, INK); c.line_poly([(cx - 20, 108), (cx, 118), (cx + 20, 108)], 4, INK)
        c.poly([(cx - 52, 56), (cx, 20), (cx + 52, 56), (cx + 30, 46), (cx - 30, 46)], hexc('#2F6E5A'))
    else:
        c.disk(cx - 18, 78, 9, 9, INK); c.disk(cx + 18, 78, 9, 9, INK); c.disk(cx, 112, 18, 12, hexc('#7A2A20')); c.disk(cx, 108, 18, 8, skin)
        c.poly([(cx - 52, 70), (cx - 50, 38), (cx, 28), (cx + 50, 38), (cx + 52, 70), (cx + 40, 50), (cx - 40, 50)], hexc('#6B3F22'))
    shirt = [hexc('#2B5BA0'), hexc('#2F6E5A'), hexc('#8E8A80')][kind]
    c.poly([(8, 230), (12, 150), (cx - 24, 138), (cx + 24, 138), (w - 12, 150), (w - 8, 230)], shirt)
    c.over(np.ones((h, w)) * 0.0, (0, 0, 0), 0)
    # desature le carton (les fans sont du decor, pas des combattants)
    g = c.a[..., :3].mean(axis=2, keepdims=True); c.a[..., :3] = c.a[..., :3] * 0.4 + g * 0.6
    finish(c, rng, 0.3); return c.a

def d_fansign(rng, w=170, h=110):
    TEXTS.append('fansign_brosky')
    c = Canvas(w, h); paper_bg(c, rng, '#D8BE90')
    c.line_poly([(5, 5), (w - 5, 7), (w - 6, h - 5), (5, h - 7), (5, 5)], 3, INK, wob=0.8, rng=rng)
    c.text('BROSKY', 28, w / 2, 14, hexc('#B63326'), weight=0.8, anchor='c', jitter=rng)
    c.text('#1', 34, w / 2, 56, INK, weight=0.9, anchor='c', jitter=rng)
    finish(c, rng, 0.2); return c.a

def d_curtain(rng, w=128, h=384):
    c = Canvas(w, h)
    base = hexc('#2A5A56')
    xs = np.arange(w)[None, :]; ys = np.arange(h)[:, None]
    fold = 0.5 + 0.5 * np.sin(xs / w * math.pi * 8 + 0.4 * np.sin(ys / h * 5))
    fold2 = 0.5 + 0.5 * np.sin(xs / w * math.pi * 3 + 1.0)
    shade = 0.55 + 0.45 * fold ** 1.3
    dust = smooth(fbm(max(w, h), 3, 4, rng)[:h, :w], 0.55, 0.8)
    col = base[None, None, :] * (shade * (0.9 + 0.2 * fold2))[..., None]
    col = mix(col, col * 0.75, dust * 0.5)
    c.a[..., :3] = col; c.a[..., 3] = 1
    c.rect(0, h - 12, w, h, hexc('#C9A64A'), alpha=0.9)      # frange doree
    for x in range(2, w, 5): c.line_poly([(x, h - 12), (x, h - 2)], 1.2, hexc('#8E7230'), alpha=0.6)
    return c.a

def d_valance(rng, w=400, h=64):
    TEXTS.append('valance')
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#1F5043'), r=3); c.rect(4, 4, w - 4, h - 4, hexc('#2F6E5A'), r=2)
    c.text('OLIVER!', 36, w * 0.31, 13, hexc('#F1E8D0'), weight=0.95, anchor='c', jitter=rng, track=0.55)
    c.text('TOMORROW 7PM', 16, w * 0.72, 26, hexc('#E3B92E'), weight=0.7, anchor='c', jitter=rng)
    c.line_poly([(w * 0.55, 50), (w * 0.9, 49)], 2, hexc('#E3B92E'), wob=0.6, rng=rng)
    finish(c, rng, 0.4); return c.a

def d_hazard(rng, w=512, h=32):
    c = Canvas(w, h); c.rect(0, 0, w, h, hexc('#DDB62C'), r=0)
    yy, xx = np.mgrid[0:h, 0:w]; st = ((xx + yy) // 16) % 2
    c.over(st.astype(float), hexc('#2A2A2E'), 0.88)
    wear = smooth(fbm(max(w, h), 8, 5, rng)[:h, :w], 0.5, 0.7); c.a[..., :3] = c.a[..., :3] * (1 - 0.35 * wear[..., None]) + hexc('#B8B09A') * 0.35 * wear[..., None]
    c.a[..., 3] = 0.92 * (1 - 0.5 * smooth(fbm(max(w, h), 12, 4, rng)[:h, :w], 0.62, 0.78)); return c.a

def d_scuff(rng, n=96):
    c = Canvas(n, n)
    for _ in range(int(rng.integers(2, 5))):
        x0 = rng.uniform(10, n - 40); y0 = rng.uniform(10, n - 10); a = rng.uniform(-0.6, 0.6)
        pts = [(x0 + t * 10, y0 + 12 * math.sin(a + t * 0.35) * t * 0.35 - t * 2 * a) for t in range(0, 8)]
        c.line_poly(pts, rng.uniform(1.4, 2.6), hexc('#2A2624'), alpha=0.28)
    return c.a

def d_tape(rng, n=64):
    c = Canvas(n, n); col = hexc(['#7FB6D6', '#E8E0C8'][int(rng.integers(0, 2))])
    c.seg((10, 10), (n - 10, n - 10), 6, col, alpha=0.85); c.seg((n - 10, 10), (10, n - 10), 6, col, alpha=0.85)
    return c.a

def d_paint_key(rng, n=128):
    c = Canvas(n, n); c.rect(0, 0, n, n, hexc('#8FC4A2'), r=0)
    wear = smooth(fbm(n, 4, 5, rng), 0.55, 0.78); sp = smooth(fbm(n, 24, 3, rng), 0.7, 0.8)
    c.a[..., 3] = np.clip(0.60 - 0.22 * wear - 0.12 * sp, 0.25, 1); return c.a

def d_line(rng, w=256, h=16, col='#F1E8D0'):
    c = Canvas(w, h); c.rect(0, 0, w, h, hexc(col), r=0)
    wear = smooth(fbm(max(w, h), 10, 5, rng)[:h, :w], 0.5, 0.75)
    c.a[..., 3] = np.clip(0.95 - 0.5 * wear, 0.25, 1); c.a[:, :1, 3] *= 0.6; return c.a

def d_exit(rng, w=96, h=64):
    c = Canvas(w, h); c.rect(0, 0, w, h, hexc('#1F7A4A'), r=4); c.rect(3, 3, w - 3, h - 3, hexc('#2FA864'), r=3)
    cx, cy = 52, 32
    c.disk(cx + 2, cy - 18, 5, 5, WHITE); c.seg((cx + 1, cy - 10), (cx - 3, cy + 4), 6, WHITE); c.seg((cx - 3, cy + 4), (cx + 6, cy + 18), 5, WHITE)
    c.seg((cx - 3, cy + 4), (cx - 14, cy + 14), 5, WHITE); c.seg((cx + 1, cy - 8), (cx + 12, cy - 4), 4, WHITE); c.seg((cx + 1, cy - 8), (cx - 10, cy - 2), 4, WHITE)
    c.rect(8, 28, 28, 36, WHITE); c.poly([(26, 20), (40, 32), (26, 44)], WHITE)
    return c.a

def d_stain(rng, w=128, h=192):
    c = Canvas(w, h)
    f = fbm(max(w, h), 3, 4, rng, aniso=(1, 5))[:h, :w]
    yy, xx = np.mgrid[0:h, 0:w]
    m = smooth(f - np.abs(xx - w / 2) / (w / 2) * 0.7 - yy / h * 0.2, 0.1, 0.35)
    c.over(m, hexc('#5E5A4C'), 0.5); return c.a

def d_soda_note(rng, w=170, h=96):
    TEXTS.append('soda_note')
    c = Canvas(w, h); paper_bg(c, rng, '#F2EAD0')
    c.line_poly([(4, 4), (w - 4, 5), (w - 5, h - 4), (4, h - 5), (4, 4)], 2, INK, wob=0.6, rng=rng, alpha=0.5)
    c.text('OUT OF ORDER', 20, w / 2, 14, hexc('#C23B2A'), weight=0.85, anchor='c', jitter=rng)
    c.text('EXCEPT GRAPE', 14, w / 2, 48, INK, weight=0.7, anchor='c', jitter=rng)
    c.rect(w / 2 - 28, 0, w / 2 + 28, 9, hexc('#EAD69A'), alpha=0.75)
    finish(c, rng, 0.25); return c.a

def d_soda_front(rng, w=140, h=260):
    c = Canvas(w, h); c.rect(0, 0, w, h, hexc('#E4DECE'), r=4)
    c.rect(8, 12, w - 8, 150, hexc('#2A4878'), r=3)
    cols = ['#B8D8E8', '#8AC48A', '#E8E0C8', '#7A52A8', '#B8D8E8', '#8AC48A']
    for r in range(3):
        for k in range(6):
            x = 14 + k * 19; y = 20 + r * 42; c.rect(x, y, x + 15, y + 34, hexc(cols[(k + r) % 6]), r=3)
            c.rect(x + 2, y + 12, x + 13, y + 20, WHITE, alpha=0.7)
    c.rect(18, 166, w - 18, 214, hexc('#8E9298'), r=3); c.rect(22, 170, w - 22, 210, hexc('#25292E'), r=2)     # trappe
    c.disk(w - 30, 236, 9, 9, hexc('#DDB62C')); c.rect(20, 226, 60, 244, hexc('#25292E'), r=2)
    finish(c, rng, 0.6); return c.a

def d_window(rng, w=124, h=96):
    """Vue de nuit par les fenetres hautes : ciel de crepuscule, immeubles lointains aux fenetres allumees, arbres, croisillons."""
    c = Canvas(w, h)
    yy = np.arange(h)[:, None] / h
    sky = np.ones((h, w, 3)) * (hexc('#3A5C8E') * (1 - yy[..., None]) + hexc('#8FA9C9') * yy[..., None])
    sky *= (0.92 + 0.16 * fbm(max(w, h), 3, 4, rng)[:h, :w])[..., None]
    c.a[..., :3] = sky; c.a[..., 3] = 1
    for i in range(5):
        x0 = i * 26 - 6 + rng.uniform(-3, 3); bw = rng.uniform(20, 30); bh = rng.uniform(30, 54)
        c.rect(x0, h - bh, x0 + bw, h, hexc('#26364E'))
        for wx in range(int(x0 + 4), int(x0 + bw - 4), 7):
            for wy in range(int(h - bh + 5), h - 4, 9):
                if rng.random() < 0.5: c.rect(wx, wy, wx + 3, wy + 5, hexc('#F2D58A'))
    for i in range(4):
        cx = rng.uniform(5, w - 5); c.disk(cx, h - 8, 11, 14, hexc('#1E3A3A'))
    c.rect(0, 0, w, 3, hexc('#2B3340')); c.rect(0, h - 3, w, h, hexc('#2B3340')); c.rect(0, 0, 3, h, hexc('#2B3340')); c.rect(w - 3, 0, w, h, hexc('#2B3340'))
    c.rect(w / 2 - 1.5, 0, w / 2 + 1.5, h, hexc('#2B3340')); c.rect(0, h / 2 - 1.5, w, h / 2 + 1.5, hexc('#2B3340'))
    return c.a

def d_cards(rng, n=128):
    c = Canvas(n, n); c.rect(0, 0, n, n, hexc('#8E7A5A'), r=0)
    pal = ['#2F6E5A', '#2A4878', '#E3B92E', '#E8E0C8', '#7A52A8', '#8AA8C0']
    for r in range(4):
        for k in range(5):
            x = 6 + k * 24; y = 6 + r * 30
            c.rect(x, y, x + 20, y + 26, hexc(pal[int(rng.integers(0, 6))]), r=2); c.disk(x + 10, y + 11, 6, 6, hexc('#EDC29A')); c.rect(x + 3, y + 19, x + 17, y + 23, WHITE, alpha=0.7)
    return c.a

def d_crate_sign(rng, n=128):
    c = Canvas(n, n); c.rect(8, 8, n - 8, n - 8, hexc('#E8E0C8'), r=3, alpha=0.95)
    c.disk(64, 52, 22, 20, hexc('#C9CFCB')); c.line_poly([(44, 44), (60, 54), (52, 66), (70, 74)], 3, INK)    # assiette fendue
    c.poly([(64, 100), (52, 88), (58, 88), (58, 76), (70, 76), (70, 88), (76, 88)], INK)     # fleche : ce cote en haut
    finish(c, rng, 0.5); return c.a

DECALS = [('sign_skirt', d_skirt), ('scoreboard', d_scoreboard), ('poster_nigel', d_poster), ('board_soldout', d_soldout),
          ('banner_champs', lambda r: d_banner(r, 'champs')), ('banner_b', lambda r: d_banner(r, 'b')), ('banner_c', lambda r: d_banner(r, 'c')),
          ('banner_d', lambda r: d_banner(r, 'd')), ('banner_e', lambda r: d_banner(r, 'e')), ('muskrat', d_muskrat),
          ('fan_a', lambda r: d_fanface(r, 0)), ('fan_b', lambda r: d_fanface(r, 1)), ('fan_c', lambda r: d_fanface(r, 2)),
          ('fansign_brosky', d_fansign), ('curtain', d_curtain), ('valance', d_valance), ('hazard', d_hazard),
          ('scuff_a', d_scuff), ('scuff_b', d_scuff), ('scuff_c', d_scuff), ('scuff_d', d_scuff), ('tape_a', d_tape), ('tape_b', d_tape),
          ('paint_key', d_paint_key), ('line_cream', d_line), ('line_gold', lambda r: d_line(r, col='#D9B44A')), ('exit', d_exit),
          ('stain_wall', d_stain), ('soda_note', d_soda_note), ('soda_front', d_soda_front), ('cards', d_cards), ('window_night', d_window), ('crate_sign', d_crate_sign)]

SCALE = {'fan_a': 0.7, 'fan_b': 0.7, 'fan_c': 0.7, 'muskrat': 0.85, 'stain_wall': 0.6, 'poster_nigel': 0.85, 'sign_skirt': 0.85, 'board_soldout': 0.85,
         'soda_front': 0.8, 'valance': 0.85, 'scoreboard': 0.9, 'curtain': 0.9}

def main():
    rng = np.random.default_rng(1027)
    layout = {'terrain': {}, 'props': {}, 'decals': {}, 'text': []}
    cell = 256
    terr = make_terrain(cell, rng); save_png(os.path.join(OUT, 'terrain.png'), build_sheet(terr, TERRAIN))
    for i, k in enumerate(TERRAIN): layout['terrain'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    props = make_props(cell, rng); save_png(os.path.join(OUT, 'props.png'), build_sheet(props, PROPS))
    for i, k in enumerate(PROPS): layout['props'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    arrs = {}
    for name, fn in DECALS:
        arrs[name] = fn(rng)
        if name in SCALE: arrs[name] = resize(arrs[name], SCALE[name])
    print('areas', sum(a.shape[0]*a.shape[1] for a in arrs.values())/1048576)
    pos = pack([(k, a.shape[1], a.shape[0]) for k, a in arrs.items()], 1024, 1024, pad=2)
    sheet = np.zeros((1024, 1024, 4))
    for k, (x, y, w, h) in pos.items():
        sheet[y:y + h, x:x + w] = arrs[k]; layout['decals'][k] = [x, y, w, h]
    save_png(os.path.join(OUT, 'decals.png'), sheet)
    layout['text'] = list(TEXTS)
    with open(os.path.join(OUT, 'layout.json'), 'w') as f: json.dump(layout, f, indent=1)
    used = sum(w * h for (_, _, w, h) in pos.values())
    print('gym3_tex: ok', {k: len(v) for k, v in layout.items()}, f'decals fill {used / 1048576:.0%}', 'texts', TEXTS)

main()
