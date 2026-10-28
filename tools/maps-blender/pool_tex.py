"""Textures de la piscine videe (chapitre 2, #13), fabriquees par script : aucune image telechargee.
Lancer : blender -b --factory-startup --python pool_tex.py
Sort dans tools/maps-blender/pool-tex/ :
  terrain.png (1024, 16 cases de 256 px = 1 m a 256 px/m : carrelage, beton, margelle, crepi)
  props.png   (1024, 16 cases de 256 px : bois, acier, peintures ecaillees, caoutchouc, tissu, vinyle, carton, grillage)
  decals.png  (1024, panneaux, affiches, autocollants, feuilles, fissures, taches, avec alpha)
  layout.json (position de chaque case / decalque, lu par pool.py)
Numpy pour tout, le module blf de Blender pour les lettres. Aucune forme reservee a Blender : ce sont de simples PNG.
"""
import bpy, os, json, math, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'pool-tex')
os.makedirs(OUT, exist_ok=True)

_INTER = os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Inter.woff2')   # police fournie avec Blender
F_IMPACT = _INTER + '#bold'      # enseignes : lettres epaissies (dilatation de 2 px)
F_MARKER = _INTER + '#marker'    # feutre : lettres epaissies de 1 px + rotation et ligne de base par lettre
F_STENCIL = F_PLAIN = F_HAND2 = F_IMPACT

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# ---------------------------------------------------------------- bruit
def _sm(t): return t * t * (3 - 2 * t)

def vnoise(n, cx, cy, rng):
    """Bruit de valeur periodique (se raccorde sur lui-meme), (n,n) dans 0..1."""
    g = rng.random((cy, cx))
    ys = (np.arange(n) + 0.5) / n * cy; xs = (np.arange(n) + 0.5) / n * cx
    y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
    fy = _sm(ys - y0)[:, None]; fx = _sm(xs - x0)[None, :]
    y0 %= cy; x0 %= cx; y1 = (y0 + 1) % cy; x1 = (x0 + 1) % cx
    a = g[y0[:, None], x0[None, :]]; b = g[y0[:, None], x1[None, :]]
    c = g[y1[:, None], x0[None, :]]; d = g[y1[:, None], x1[None, :]]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def fbm(n, base, octv, rng, gain=0.5, aniso=(1, 1)):
    out = np.zeros((n, n)); amp = 1.0; tot = 0.0; f = base
    for _ in range(octv):
        out += amp * vnoise(n, max(1, int(f * aniso[0])), max(1, int(f * aniso[1])), rng); tot += amp; amp *= gain; f *= 2
    return out / tot

def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]

def mult(img, f): return img * f[..., None]

def speckle(n, rng, amt, dens=0.08):
    return (rng.random((n, n)) < dens) * rng.random((n, n)) * amt

def rwalk(n, rng, start, steps, w=1.9, bias=(0.0, 1.0), jitter=0.35, branch=0.04):
    """Fissure : marche aleatoire dessinee dans un masque (n,n), avec branches."""
    m = np.zeros((n, n)); yy, xx = np.mgrid[0:n, 0:n]
    pts = [(start, np.array(bias, float), steps)]
    while pts:
        p, d, s = pts.pop()
        p = np.array(p, float)
        for _ in range(s):
            d = d + rng.normal(0, jitter, 2) * 0.35; d /= (np.linalg.norm(d) + 1e-6)
            q = p + d * 1.2
            x0, y0 = int(p[0]), int(p[1])
            if 2 <= x0 < n - 2 and 2 <= y0 < n - 2:
                ys = slice(max(0, y0 - 4), y0 + 5); xs = slice(max(0, x0 - 4), x0 + 5)
                sub = (xx[ys, xs] - p[0]) ** 2 + (yy[ys, xs] - p[1]) ** 2
                m[ys, xs] = np.maximum(m[ys, xs], np.clip(1.1 - np.sqrt(sub) / w, 0, 1))
            else: break
            if rng.random() < branch: pts.append((q.copy(), d + rng.normal(0, 0.8, 2), max(5, s // 3)))
            p = q
    return m

# ---------------------------------------------------------------- cases de terrain (256 px = 1 m)
def tile_cell(n, rng, kind):
    """Carrelage de bassin : 2x2 carreaux de 50 cm (128 px), joints de 4 px a peine plus fonces (rien ne grésille au loin)."""
    t = n // 2
    base = hexc('#A9D0CD') if kind != 'navy' else hexc('#8FAEE0')
    gbase = hexc('#98BEBB') if kind != 'navy' else hexc('#7C9BD0')
    yy, xx = np.mgrid[0:n, 0:n]
    ty, tx = yy // t, xx // t
    jit = rng.normal(0, 0.045, (2, 2)); hue = rng.normal(0, 0.02, (2, 2, 3))
    col = base[None, None, :] * (1 + jit[ty, tx][..., None]) + hue[ty, tx]
    u = (xx % t) / t; v = (yy % t) / t
    glaze = 1 + 0.03 * (0.5 - u) * (0.5 - v) * 4 - 0.012 * (1 - np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * 6).clip(0, 1)
    col = col * glaze[..., None]
    dx = np.minimum(xx % t, t - (xx % t)); dy = np.minimum(yy % t, t - (yy % t))
    joint = 1 - smooth(np.minimum(dx, dy), 1.2, 3.0)
    dirt = fbm(n, 6, 4, rng)
    gcol = gbase[None, None, :] * (0.88 + 0.2 * dirt[..., None])
    col = col * (1 - joint[..., None]) + gcol * joint[..., None]
    col *= (0.90 + 0.2 * fbm(n, 3, 3, rng) + 0.05 * fbm(n, 30, 2, rng))[..., None]
    col -= speckle(n, rng, 0.07, 0.04)[..., None]
    if kind in ('b', 'd'):
        stain = smooth(fbm(n, 4, 5, rng), 0.5, 0.7)
        col = mix(col, col * 0.72 + hexc('#8DA690') * 0.28, stain * 0.9)
    if kind == 'd':
        alg = smooth(fbm(n, 5, 4, rng), 0.64, 0.8)
        col = mix(col, hexc('#7E9C6C') * 0.9, alg * 0.5)
    if kind == 'c':
        for _ in range(2):
            cr = rwalk(n, rng, (rng.integers(40, 210), rng.integers(6, 30)), 90, w=1.7, bias=(rng.normal(0, 0.4), 1))
            col = mix(col, hexc('#7C9A9A'), cr * 0.5)
        cx, cy = rng.integers(0, 2, 2); ch = np.zeros((n, n)); ch[cy * t + 14:cy * t + 46, cx * t + 12:cx * t + 44] = 1
        ch = ch * smooth(fbm(n, 12, 3, rng), 0.45, 0.6)
        col = mix(col, hexc('#8C9A93'), ch * 0.8)
    col += speckle(n, rng, 0.03, 0.05)[..., None] * (-1)
    return col

def asphalt_cell(n, rng):
    c = hexc('#3E4047')
    col = c[None, None, :] * (0.85 + 0.25 * fbm(n, 3, 5, rng))[..., None]
    col += (speckle(n, rng, 0.22, 0.10) + speckle(n, rng, 0.12, 0.2))[..., None] * np.array([1, 1, 1.05])
    col -= speckle(n, rng, 0.1, 0.06)[..., None]
    for _ in range(2):
        cr = rwalk(n, rng, (rng.integers(20, 230), rng.integers(4, 30)), 80, w=1.2, bias=(rng.normal(0, 0.6), 1))
        col = mix(col, hexc('#17181C'), cr * 0.85)
    oil = smooth(fbm(n, 3, 4, rng), 0.62, 0.74)
    col = mix(col, hexc('#2C3140'), oil * 0.5)
    return col

def gravel_cell(n, rng):
    g = fbm(n, 40, 2, rng); g2 = fbm(n, 90, 1, rng)
    hue = fbm(n, 6, 3, rng)
    a = hexc('#8C8478'); b = hexc('#6E6A66'); c = hexc('#A39A88')
    col = mix(mix(np.ones((n, n, 3)) * a, np.ones((n, n, 3)) * b, hue), np.ones((n, n, 3)) * c, smooth(g2, 0.55, 0.8) * 0.5)
    shade = 0.62 + 0.7 * g
    col = col * shade[..., None]
    gap = smooth(fbm(n, 55, 1, rng), 0.0, 0.32)
    col = col * (0.55 + 0.45 * (1 - gap))[..., None]
    return col

def grass_cell(n, rng):
    c = hexc('#456B43')
    col = c[None, None, :] * (0.55 + 0.75 * fbm(n, 4, 4, rng))[..., None]
    bl = fbm(n, 28, 3, rng, aniso=(1, 5))
    col = col * (0.65 + 0.65 * bl)[..., None]
    col += speckle(n, rng, 0.12, 0.08)[..., None] * np.array([0.5, 1, 0.3])
    dry = smooth(fbm(n, 5, 4, rng), 0.62, 0.8)
    col = mix(col, hexc('#8C8654') * 0.7, dry * 0.5)
    return col

def concrete_cell(n, rng, kind):
    base = {'a': '#BDB5A5', 'b': '#B2AA9A', 'c': '#B8B0A0', 'd': '#B5AD9F', 'dark': '#6E6A66'}[kind]
    c = hexc(base)
    lum = 0.74 + 0.34 * fbm(n, 3, 5, rng) + 0.12 * fbm(n, 24, 3, rng)
    col = c[None, None, :] * lum[..., None]
    warm = fbm(n, 5, 3, rng)
    col = col * (1 + 0.04 * (warm - 0.5)[..., None] * np.array([1, 0.2, -1]))
    col -= speckle(n, rng, 0.16, 0.10)[..., None]
    col += speckle(n, rng, 0.08, 0.05)[..., None]
    stain = smooth(fbm(n, 4, 5, rng), 0.56, 0.78)
    col = mix(col, col * 0.7, stain * 0.6)
    # ponçage : stries tres douces
    col *= (0.985 + 0.03 * fbm(n, 2, 2, rng, aniso=(8, 1)))[..., None]
    if kind == 'c':
        for _ in range(2):
            cr = rwalk(n, rng, (rng.integers(20, 230), 4), 70, w=1.0, bias=(rng.normal(0, 0.5), 1))
            col = mix(col, hexc('#4F4A44'), cr * 0.8)
    if kind == 'd':
        oil = smooth(fbm(n, 3, 4, rng), 0.58, 0.72)
        col = mix(col, hexc('#4C4A52'), oil * 0.55)
    return col

def coping_cell(n, rng, kind):
    c = hexc('#E4DED2' if kind == 'a' else '#DAD3C5')
    col = c[None, None, :] * (0.93 + 0.1 * fbm(n, 4, 4, rng))[..., None]
    col -= speckle(n, rng, 0.07, 0.08)[..., None]
    yy, xx = np.mgrid[0:n, 0:n]
    # joint de dalle a droite (8 px), arrete avant
    jx = np.minimum(xx, n - xx); jn = 1 - smooth(jx, 1.5, 3.5)
    col = mix(col, col * 0.62, jn * 0.9)
    # bord arrondi : bande claire en haut, ombre en bas (v pres de 0.3 -> nez de margelle)
    v = yy / n
    col *= (1 + 0.07 * (1 - smooth(v, 0.0, 0.08)) - 0.12 * smooth(v, 0.24, 0.3))[..., None]
    stain = smooth(fbm(n, 5, 4, rng), 0.6, 0.78)
    col = mix(col, col * np.array([0.8, 0.82, 0.78]), stain * 0.6)
    if kind == 'b':
        cr = rwalk(n, rng, (rng.integers(80, 180), 6), 40, w=0.9)
        col = mix(col, hexc('#6A645A'), cr * 0.7)
    return col

def plaster_cell(n, rng, kind):
    c = hexc('#A9CDBB' if kind == 'a' else '#A3C6B6')
    lum = 0.9 + 0.12 * fbm(n, 4, 4, rng) + 0.06 * fbm(n, 40, 2, rng)
    col = c[None, None, :] * lum[..., None]
    col -= speckle(n, rng, 0.06, 0.05)[..., None]
    stain = smooth(fbm(n, 3, 5, rng), 0.55, 0.75)
    col = mix(col, col * np.array([0.78, 0.8, 0.74]), stain * 0.6)
    if kind == 'b':
        peel = smooth(fbm(n, 6, 5, rng), 0.66, 0.74)
        col = mix(col, hexc('#C9BFA6'), peel * 0.9)
        rim = smooth(fbm(n, 6, 5, rng), 0.64, 0.66) * (1 - peel)
        col = mix(col, col * 0.7, rim * 0.5)
    return col

TERRAIN = ['tile_a', 'tile_b', 'tile_c', 'tile_d', 'gravel', 'navy', 'asphalt', 'concrete_a',
           'concrete_b', 'concrete_c', 'grass', 'concrete_dark', 'coping_a', 'coping_b', 'plaster_a', 'plaster_b']

def make_terrain(n, rng):
    out = {}
    for k in TERRAIN:
        if k.startswith('tile_'): out[k] = tile_cell(n, rng, k[-1])
        elif k == 'navy': out[k] = tile_cell(n, rng, 'navy')
        elif k == 'asphalt': out[k] = asphalt_cell(n, rng)
        elif k == 'gravel': out[k] = gravel_cell(n, rng)
        elif k == 'grass': out[k] = grass_cell(n, rng)
        elif k.startswith('concrete_'): out[k] = concrete_cell(n, rng, k.split('_')[1])
        elif k.startswith('coping_'): out[k] = coping_cell(n, rng, k[-1])
        else: out[k] = plaster_cell(n, rng, k[-1])
    return out

# ---------------------------------------------------------------- cases d'accessoires
def paint_cell(n, rng, hexcol, primer='#6B625A', chip=0.7, streak=True, rust=True):
    c = hexc(hexcol)
    lum = 0.93 + 0.1 * fbm(n, 4, 4, rng)
    col = c[None, None, :] * lum[..., None]
    if streak:
        s = fbm(n, 2, 4, rng, aniso=(1, 6))
        col *= (0.94 + 0.12 * s)[..., None]
    m = 0.6 * fbm(n, 5, 5, rng) + 0.4 * fbm(n, 28, 3, rng)
    chips = smooth(m, chip, chip + 0.04)
    pcol = hexc(primer)[None, None, :] * (0.8 + 0.4 * fbm(n, 10, 3, rng))[..., None]
    if rust:
        rm = smooth(fbm(n, 9, 4, rng), 0.55, 0.75)
        pcol = mix(pcol, hexc('#9A5530'), rm * 0.8)
    edge = smooth(m, chip - 0.035, chip) * (1 - chips)
    col = mix(col, col * 0.78, edge * 0.8)
    col = mix(col, pcol, chips)
    col -= speckle(n, rng, 0.08, 0.04)[..., None]
    return col

def wood_cell(n, rng, dark=False):
    base = hexc('#9C7248' if not dark else '#5E442C')
    pl = n // 4
    yy, xx = np.mgrid[0:n, 0:n]
    idx = yy // pl
    jit = rng.normal(0, 0.06, 4); off = rng.random(4)
    g = np.zeros((n, n))
    for i in range(4):
        gi = fbm(n, 2, 4, rng, aniso=(1, 14)); g = np.where(idx == i, gi, g)
    col = base[None, None, :] * (1 + jit[idx])[..., None] * (0.82 + 0.4 * g)[..., None]
    wear = smooth(fbm(n, 4, 4, rng), 0.55, 0.75)
    col = mix(col, col * 0.55 + hexc('#8C8A84') * 0.45, wear * 0.45)
    gap = 1 - smooth(np.minimum(yy % pl, pl - (yy % pl)), 1.0, 2.6)
    col = mix(col, col * 0.3, gap * 0.9)
    # clous
    for i in range(4):
        for xn in (22, 234):
            yc = i * pl + pl // 2
            r = (xx - xn) ** 2 + (yy - yc) ** 2
            col = mix(col, np.ones(3) * 0.28, np.clip(1.3 - r / 5.0, 0, 1) * 0.8)
    return col

def steel_cell(n, rng, light=False):
    c = hexc('#9AA4AF' if not light else '#BAC2CA')
    b = fbm(n, 2, 5, rng, aniso=(1, 40))
    col = c[None, None, :] * (0.82 + 0.3 * b)[..., None]
    rm = smooth(fbm(n, 12, 4, rng), 0.6, 0.78)
    col = mix(col, hexc('#8F5B3A') * 0.9, rm * (0.55 if not light else 0.12))
    col += speckle(n, rng, 0.1, 0.02)[..., None]
    if light: col *= (0.92 + 0.16 * fbm(n, 24, 2, rng))[..., None]
    return np.clip(col, 0, 1)

def rubber_cell(n, rng):
    c = hexc('#33343A')
    col = c[None, None, :] * (0.8 + 0.4 * fbm(n, 8, 4, rng))[..., None]
    col += speckle(n, rng, 0.12, 0.05)[..., None]
    ridges = 0.04 * np.sin(np.arange(n)[None, :] / n * 2 * math.pi * 24)
    return col + ridges[..., None]

def fabric_cell(n, rng, stripes=('#3C6FA6', '#EAE5D6'), count=8):
    yy, xx = np.mgrid[0:n, 0:n]
    k = (xx * count * 2 // n) % 2
    a = hexc(stripes[0]); b = hexc(stripes[1])
    col = np.where(k[..., None] == 0, a, b).astype(float)
    weave = 0.04 * (((xx // 2) + (yy // 2)) % 2) + 0.03 * fbm(n, 64, 1, rng)
    col = col * (0.94 + weave)[..., None] * (0.92 + 0.12 * fbm(n, 3, 4, rng))[..., None]
    stain = smooth(fbm(n, 4, 5, rng), 0.6, 0.78)
    col = mix(col, col * 0.7, stain * 0.6)
    edge = 1 - smooth(np.minimum(xx % (n // count), (n // count) - xx % (n // count)), 0, 2)
    col = col * (1 - 0.07 * edge[..., None])
    return col

def vinyl_cell(n, rng, grey=False):
    c = hexc('#F1EFE6' if not grey else '#B8C0C8')
    col = c[None, None, :] * (0.95 + 0.07 * fbm(n, 3, 3, rng))[..., None]
    yy, xx = np.mgrid[0:n, 0:n]
    seam = 1 - smooth(np.abs(xx - n // 2), 0.5, 2.2)
    col = col * (1 - 0.15 * seam[..., None])
    stitch = ((yy // 6) % 2) * (1 - smooth(np.abs(xx - n // 2 - 4), 0.5, 1.5))
    col = col * (1 - 0.10 * stitch[..., None])
    scuff = smooth(fbm(n, 14, 3, rng), 0.7, 0.82)
    col = mix(col, col * 0.78, scuff * 0.5)
    return col

def cardboard_cell(n, rng):
    c = hexc('#C7A074')
    yy, xx = np.mgrid[0:n, 0:n]
    flute = 0.07 * np.sin(yy / n * 2 * math.pi * 32)
    col = c[None, None, :] * (0.88 + 0.14 * fbm(n, 5, 4, rng) + flute)[..., None]
    col -= speckle(n, rng, 0.08, 0.05)[..., None]
    stain = smooth(fbm(n, 4, 4, rng), 0.6, 0.78)
    col = mix(col, col * 0.78, stain * 0.5)
    return col

def chainlink_cell(n, rng):
    """RGBA : fil galvanise en losanges, alpha = fil (a decouper en alpha-clip)."""
    yy, xx = np.mgrid[0:n, 0:n]
    P = n / 6.0  # 6 losanges par case : maille de ~17 cm
    a = (xx / P + yy / P) % 1.0; b = (xx / P - yy / P) % 1.0
    wa = np.minimum(a, 1 - a) * P; wb = np.minimum(b, 1 - b) * P
    w = np.minimum(wa, wb)
    alpha = 1 - smooth(w, 1.1, 2.2)
    shade = 0.62 + 0.25 * np.sin((xx + yy) / P * math.pi * 2) * 0.5 + 0.14 * fbm(n, 6, 3, rng)
    col = np.ones((n, n, 3)) * hexc('#A9B3BD')[None, None, :] * shade[..., None]
    rust = smooth(fbm(n, 5, 4, rng), 0.58, 0.75)
    col = mix(col, hexc('#8A6A4C') * 0.9, rust * 0.55)
    col *= (0.85 + 0.3 * fbm(n, 24, 2, rng))[..., None]
    return np.dstack([col, alpha])


def brick_wall(n, rng, base='#8C6350', mortar='#A9A196'):
    yy, xx = np.mgrid[0:n, 0:n]; bh, bw = 12, 28
    row = yy // bh; off = (row % 2) * (bw // 2); col_i = ((xx + off) // bw)
    jit = rng.normal(0, 0.05, (n // bh + 2, n // bw + 3))
    c = hexc(base)[None, None, :] * (1 + jit[row, col_i][..., None]) * (0.9 + 0.2 * fbm(n, 24, 2, rng))[..., None]
    mj = ((yy % bh) < 2) | (((xx + off) % bw) < 2)
    c = np.where(mj[..., None], hexc(mortar)[None, None, :] * (0.8 + 0.3 * fbm(n, 8, 2, rng))[..., None], c)
    return c

def plaster_wall(n, rng, base='#A9B4BC'):
    c = hexc(base)[None, None, :] * (0.88 + 0.16 * fbm(n, 4, 4, rng) + 0.05 * fbm(n, 48, 1, rng))[..., None]
    st = smooth(fbm(n, 3, 5, rng), 0.58, 0.8); c = mix(c, c * 0.72, st * 0.6)
    c -= speckle(n, rng, 0.07, 0.04)[..., None]
    return c

def block_wall(n, rng, base='#9A9A94'):
    yy, xx = np.mgrid[0:n, 0:n]; bh, bw = 32, 64
    row = yy // bh; off = (row % 2) * (bw // 2); ci = ((xx + off) // bw)
    jit = rng.normal(0, 0.045, (n // bh + 2, n // bw + 3))
    c = hexc(base)[None, None, :] * (1 + jit[row, ci][..., None]) * (0.9 + 0.18 * fbm(n, 10, 3, rng))[..., None]
    mj = ((yy % bh) < 3) | (((xx + off) % bw) < 3)
    c = np.where(mj[..., None], c * 0.62, c)
    return c

def stucco_wall(n, rng, base='#C9BEA2'):
    c = hexc(base)[None, None, :] * (0.86 + 0.18 * fbm(n, 6, 4, rng) + 0.08 * fbm(n, 80, 1, rng))[..., None]
    st = smooth(fbm(n, 4, 5, rng), 0.55, 0.78); c = mix(c, c * np.array([0.7, 0.68, 0.62]), st * 0.7)
    return c

def facade_cell(n, rng, kind):
    """Un module de facade de 4 x 4 m (256 px) : mur, fenetre a cadre et appui, linteau, bande de balcon, traces de pluie."""
    wall = {'brick': lambda: brick_wall(n, rng), 'plaster': lambda: plaster_wall(n, rng), 'block': lambda: block_wall(n, rng), 'stucco': lambda: stucco_wall(n, rng)}[kind]()
    c = Canvas(n, n); c.texture(np.dstack([wall, np.ones((n, n))]))
    frame = hexc({'brick': '#D8D0BC', 'plaster': '#E4E0D4', 'block': '#C8C8C0', 'stucco': '#7A5E48'}[kind])
    # linteau, appui, cadre, vitre
    c.rect(70, 48, 186, 58, hexc('#5A5650') if kind != 'stucco' else hexc('#6A5240'))
    c.rect(66, 172, 190, 184, frame * 0.95); c.rect(66, 184, 190, 190, frame * 0.5, alpha=0.5)
    c.rect(78, 58, 178, 172, frame)
    c.rect(86, 66, 170, 164, hexc('#1D2736'))
    gl = (np.linspace(0, 1, n)[None, :] * 0 + np.linspace(0.8, 1.15, n)[:, None])
    c.over(smooth(fbm(n, 5, 3, rng), 0.5, 0.7) * ((c.xx > 86) & (c.xx < 170) & (c.yy > 66) & (c.yy < 164)), hexc('#46587A'), 0.5)
    c.rect(126, 66, 130, 164, frame); c.rect(86, 112, 170, 116, frame)
    c.seg((92, 150), (110, 78), 5, hexc('#9AB0D0'), alpha=0.25)                      # reflet
    if kind == 'stucco':                                                              # volets
        for sx0, sx1 in ((54, 76), (180, 202)): c.rect(sx0, 58, sx1, 172, hexc('#4C7A6A'))
    # bande de balcon / dalle en bas du module
    c.rect(0, 232, n, n, hexc('#B7B3A8')); c.rect(0, 228, n, 233, hexc('#6D6A62'), alpha=0.6)
    for bx in range(8, n, 22): c.rect(bx, 214, bx + 4, 232, hexc('#3E4A52'))          # barreaux
    c.rect(0, 212, n, 217, hexc('#3E4A52'))
    # coulures de pluie sous l'appui
    rain = fbm(n, 2, 3, rng, aniso=(14, 1))
    c.over(smooth(rain, 0.55, 0.75) * ((c.yy > 184) & (c.yy < 228)), hexc('#3A3630'), 0.25)
    out = c.a[..., :3]; return out

def shutter_cell(n, rng):
    """Rez-de-chaussee : rideau metallique ferme, porte, boite aux lettres."""
    wall = brick_wall(n, rng, '#7E6A5C') * 1.0
    c = Canvas(n, n); c.texture(np.dstack([wall, np.ones((n, n))]))
    c.rect(14, 60, 140, 256, hexc('#4C6E86'))
    for y in range(66, 256, 9): c.rect(14, y, 140, y + 2, hexc('#38546A'))
    c.rect(150, 70, 232, 256, hexc('#5A4A3A')); c.rect(158, 80, 224, 150, hexc('#46382C')); c.disk(216, 170, 5, 5, hexc('#D0C080'))
    c.rect(140, 40, 240, 62, hexc('#3A3630'))
    m = smooth(fbm(n, 6, 4, rng), 0.62, 0.8); c.over(m, hexc('#2A2824'), 0.3)
    return c.a[..., :3]

def roof_tiles(n, rng):
    yy, xx = np.mgrid[0:n, 0:n]; bh, bw = 16, 22
    row = yy // bh; off = (row % 2) * (bw // 2); ci = ((xx + off) // bw)
    jit = rng.normal(0, 0.07, (n // bh + 2, n // bw + 3))
    c = hexc('#84604E')[None, None, :] * (1 + jit[row, ci][..., None]) * (0.85 + 0.25 * fbm(n, 6, 3, rng))[..., None]
    sh = ((yy % bh) / bh) ** 2
    c = c * (1 - 0.35 * sh[..., None])
    moss = smooth(fbm(n, 5, 4, rng), 0.62, 0.8); c = mix(c, hexc('#5A6A48'), moss * 0.5)
    return c

def roof_tar(n, rng):
    c = hexc('#4C4C50')[None, None, :] * (0.8 + 0.3 * fbm(n, 5, 4, rng))[..., None]
    c += speckle(n, rng, 0.2, 0.12)[..., None]
    yy, xx = np.mgrid[0:n, 0:n]
    seam = ((xx % 64) < 2); c = np.where(seam[..., None], c * 0.5, c)
    patch = smooth(fbm(n, 3, 3, rng), 0.62, 0.7); c = mix(c, hexc('#2E2E32'), patch * 0.6)
    pud = smooth(fbm(n, 4, 4, rng), 0.7, 0.8); c = mix(c, hexc('#56606E'), pud * 0.5)
    return c

def grass_b_cell(n, rng):
    c = hexc('#3F6640')[None, None, :] * (0.5 + 0.85 * fbm(n, 5, 4, rng))[..., None]
    canv = Canvas(n, n); canv.texture(np.dstack([c, np.ones((n, n))]))
    for _ in range(420):
        x = rng.integers(0, n); y = rng.integers(0, n); l = rng.integers(8, 22); a = rng.normal(0, 0.35)
        g = hexc(['#5E8E4C', '#7DA85A', '#2E5434', '#6E9A52'][rng.integers(0, 4)])
        canv.seg((x, y), (x + l * math.sin(a), y - l * math.cos(a)), 2, g, alpha=0.8)
    for _ in range(26):
        x = rng.integers(0, n); y = rng.integers(0, n)
        canv.disk(x, y, 3, 3, hexc(['#E8E2D0', '#E8C23A', '#C8A0D0'][rng.integers(0, 3)]))
    clov = smooth(fbm(n, 7, 3, rng), 0.62, 0.78); canv.over(clov, hexc('#2D5A3A'), 0.5)
    return canv.a[..., :3]

def dirt_cell(n, rng):
    c = hexc('#7C6C58')[None, None, :] * (0.78 + 0.35 * fbm(n, 4, 5, rng))[..., None]
    c += (speckle(n, rng, 0.2, 0.08))[..., None] * np.array([1, 0.9, 0.8])
    yy, xx = np.mgrid[0:n, 0:n]
    for ry in (n * 0.3, n * 0.7):
        rut = 1 - smooth(np.abs(yy - ry), 6, 20); c = c * (1 - 0.3 * rut[..., None])
    peb = smooth(fbm(n, 60, 1, rng), 0.7, 0.85); c = mix(c, hexc('#A89C88'), peb * 0.6)
    dry = smooth(fbm(n, 6, 3, rng), 0.62, 0.8); c = mix(c, hexc('#5C6A3C'), dry * 0.4)
    return c

def asphalt_b_cell(n, rng):
    c = asphalt_cell(n, rng)
    yy, xx = np.mgrid[0:n, 0:n]
    patch = np.zeros((n, n)); patch[40:150, 30:190] = 1; c = np.where(patch[..., None] > 0, c * 0.72, c)
    c[(yy > 150) & (yy < 154)] *= 0.5
    for x in (90, 91): c[:, x] *= 0.6
    tyre = 1 - smooth(np.abs(((yy + 128) % 256) - 128), 8, 22); c = c * (1 - 0.18 * tyre[..., None])
    return c

def gravel_b_cell(n, rng):
    c = gravel_cell(n, rng); yy, xx = np.mgrid[0:n, 0:n]
    for xr in (n * 0.25, n * 0.75):
        tr = 1 - smooth(np.abs(xx - xr), 10, 30); c = c * (1 - 0.25 * tr[..., None])
    return c

def puddle_cell(n, rng):
    c = hexc('#33444C')[None, None, :] * (0.75 + 0.5 * fbm(n, 4, 4, rng))[..., None]
    yy, xx = np.mgrid[0:n, 0:n]
    for _ in range(5):
        cx, cy = rng.integers(0, n, 2); r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        c = c * (1 + 0.12 * np.sin(r / 5.0) * np.exp(-r / 60.0))[..., None]
    c += speckle(n, rng, 0.08, 0.01)[..., None]
    return c

def pole_cell(n, rng):
    return paint_cell(n, rng, '#4F6258', chip=0.72, primer='#6B625A')

def hedge_cell(n, rng):
    c = hexc('#2F5A3A')[None, None, :] * (0.55 + 0.7 * fbm(n, 14, 4, rng))[..., None]
    canv = Canvas(n, n); canv.texture(np.dstack([c, np.ones((n, n))]))
    for _ in range(260):
        x = rng.integers(0, n); y = rng.integers(0, n)
        canv.disk(x, y, rng.integers(5, 11), rng.integers(3, 7), hexc(['#4C8A4A', '#3A7040', '#6AA254', '#244A30'][rng.integers(0, 4)]), alpha=0.85, rot=rng.integers(0, 180))
    gap = smooth(fbm(n, 9, 3, rng), 0.7, 0.85); canv.over(gap, hexc('#122018'), 0.8)
    return canv.a[..., :3]

def tank_cell(n, rng):
    c = hexc('#7B8283')[None, None, :] * (0.85 + 0.25 * fbm(n, 4, 4, rng))[..., None]
    canv = Canvas(n, n); canv.texture(np.dstack([c, np.ones((n, n))]))
    for y in range(0, n, 64): canv.rect(0, y, n, y + 3, hexc('#4A5052'))
    for x in range(0, n, 85): canv.rect(x, 0, x + 3, n, hexc('#4A5052'))
    for y in range(8, n, 64):
        for x in range(10, n, 21): canv.disk(x, y, 2, 2, hexc('#3C4244'))
    rust = smooth(fbm(n, 3, 3, rng, aniso=(1, 6)), 0.58, 0.78); canv.over(rust, hexc('#8A5A3A'), 0.7)
    return canv.a[..., :3]

def cobble_cell(n, rng):
    yy, xx = np.mgrid[0:n, 0:n]; s = 64
    row = yy // s; off = (row % 2) * (s // 2); ci = (xx + off) // s
    jit = rng.normal(0, 0.06, (n // s + 2, n // s + 3))
    c = hexc('#9C968A')[None, None, :] * (1 + jit[row, ci][..., None]) * (0.88 + 0.2 * fbm(n, 12, 3, rng))[..., None]
    mj = ((yy % s) < 3) | (((xx + off) % s) < 3); c = np.where(mj[..., None], c * 0.55, c)
    return c

CITY = ['fac_brick', 'fac_plaster', 'fac_block', 'fac_stucco', 'roof_tiles', 'roof_tar', 'shutter', 'grass_b', 'dirt', 'asphalt_b', 'gravel_b', 'puddle', 'pole', 'hedge', 'tank', 'cobble']

def make_city(n, rng):
    return {'fac_brick': facade_cell(n, rng, 'brick'), 'fac_plaster': facade_cell(n, rng, 'plaster'), 'fac_block': facade_cell(n, rng, 'block'), 'fac_stucco': facade_cell(n, rng, 'stucco'),
            'roof_tiles': roof_tiles(n, rng), 'roof_tar': roof_tar(n, rng), 'shutter': shutter_cell(n, rng), 'grass_b': grass_b_cell(n, rng), 'dirt': dirt_cell(n, rng),
            'asphalt_b': asphalt_b_cell(n, rng), 'gravel_b': gravel_b_cell(n, rng), 'puddle': puddle_cell(n, rng), 'pole': pole_cell(n, rng), 'hedge': hedge_cell(n, rng),
            'tank': tank_cell(n, rng), 'cobble': cobble_cell(n, rng)}

def make_sky(rng, W=1024, H=512):
    """Dome du ciel (equirectangulaire, u = azimut, v = elevation) : degrade de nuit, nuages peints en deux tons, etoiles, halo de lune."""
    yy, xx = np.mgrid[0:H, 0:W]
    el = (1 - yy / (H - 1)) * 180 - 90                         # -90 .. +90 degres
    stops = [(-90, '#2A2F52'), (0, '#7A6290'), (4, '#5A5E9C'), (18, '#2E4078'), (45, '#182A5C'), (90, '#0C1535')]
    img = np.zeros((H, W, 3))
    for k in range(len(stops) - 1):
        a, ca = stops[k]; b, cb = stops[k + 1]; m = (el >= a) & (el <= b); tt = np.clip((el - a) / (b - a), 0, 1)[..., None]
        img = np.where(m[..., None], hexc(ca)[None, None, :] * (1 - tt) + hexc(cb)[None, None, :] * tt, img)
    # nuages : bandes basses, bords eclaires par la lune (a l'est), ventre sombre
    f = fbm(max(W, H), 6, 5, rng)[:H, :W] if False else None
    big = np.zeros((H, W))
    g = vnoise(1024, 8, 3, rng)[:H, :W] * 0.5 + vnoise(1024, 16, 6, rng)[:H, :W] * 0.3 + vnoise(1024, 40, 14, rng)[:H, :W] * 0.2
    band = np.exp(-((el - 16) / 12.0) ** 2) + 0.6 * np.exp(-((el - 34) / 9.0) ** 2)
    dens = g * band
    cloud = smooth(dens, 0.42, 0.5)
    top = smooth(np.roll(dens, 3, 0), 0.42, 0.5)
    light = np.clip(cloud - np.roll(cloud, -5, 0), 0, 1)
    img = mix(img, hexc('#5468A6') * 1.0, cloud * 0.95)
    img = mix(img, hexc('#9AAAD6'), np.clip(cloud - smooth(np.roll(dens, -4, 0), 0.42, 0.5), 0, 1) * 0.9)
    img = mix(img, hexc('#1E2A58'), np.clip(cloud - smooth(np.roll(dens, 4, 0), 0.42, 0.5), 0, 1) * 0.6)
    img *= (0.97 + 0.05 * fbm(max(W, H), 40, 2, rng)[:H, :W])[..., None]                  # coups de brosse
    # etoiles
    for _ in range(420):
        x = int(rng.integers(0, W)); y = int(rng.integers(0, int(H * 0.46))); s = rng.random()
        r = 1 if s < 0.8 else 2
        img[max(0, y - r + 1):y + r, max(0, x - r + 1):x + r] = np.maximum(img[max(0, y - r + 1):y + r, max(0, x - r + 1):x + r], (0.75 + 0.25 * rng.random()))
    # halo de lune a l'est (azimut ~ +5 degres, elevation 6 degres) : u = 0.5 + az/360
    mu = (0.5 + 4.8 / 360) * W; mv = (1 - (5.7 + 90) / 180) * (H - 1)
    d = np.sqrt(((xx - mu) / 1.0) ** 2 + ((yy - mv) / 1.0) ** 2); img = img + hexc('#F3E2AE')[None, None, :] * (0.28 * np.exp(-d / 26.0))[..., None]
    return np.clip(img, 0, 1)

def d_moon(rng, n=200):
    c = Canvas(n, n); cx = n / 2
    c.disk(cx, cx, cx - 3, cx - 3, hexc('#F3E2AE'))
    for (dx, dy, r) in ((-40, -30, 26), (30, -10, 34), (-10, 44, 20), (50, 40, 16), (-55, 20, 14), (10, -56, 12)):
        c.disk(cx + dx, cx + dy, r, r * 0.9, hexc('#CDBA86'), alpha=0.9); c.disk(cx + dx + 3, cx + dy + 3, r * 0.8, r * 0.7, hexc('#DCCB98'), alpha=0.7)
    c.over(smooth(fbm(n, 6, 4, rng), 0.5, 0.75) * c.a[..., 3], hexc('#D9C894'), 0.5)
    rr = np.sqrt((c.xx - cx) ** 2 + (c.yy - cx) ** 2); c.over(smooth(rr, cx * 0.7, cx - 3) * c.a[..., 3], hexc('#B8A468'), 0.45)
    return c.a


PROPS = ['wood', 'steel', 'yellow', 'white', 'blue', 'teal', 'orange', 'rubber',
         'fabric', 'fabric_teal', 'vinyl', 'vinyl_grey', 'cardboard', 'chainlink', 'skin', 'galv']

def make_props(n, rng):
    return {
        'wood': wood_cell(n, rng), 'skin': paint_cell(n, rng, '#EDC29A', chip=0.97, rust=False), 'steel': steel_cell(n, rng),
        'galv': steel_cell(n, rng, True),
        'yellow': paint_cell(n, rng, '#E9BC2A', chip=0.74),
        'white': paint_cell(n, rng, '#E8E4D8', chip=0.76, primer='#7A746C'),
        'blue': paint_cell(n, rng, '#3B5B8C', chip=0.76),
        'teal': paint_cell(n, rng, '#3E8E8A', chip=0.75),
        'orange': paint_cell(n, rng, '#EC7A2C', chip=0.84, rust=False, primer='#B85A22'),
        'rubber': rubber_cell(n, rng),
        'fabric': fabric_cell(n, rng), 'fabric_teal': fabric_cell(n, rng, ('#3E8E8A', '#EFE8D4'), 6),
        'vinyl': vinyl_cell(n, rng), 'vinyl_grey': vinyl_cell(n, rng, True),
        'cardboard': cardboard_cell(n, rng), 'chainlink': chainlink_cell(n, rng),
    }

# ---------------------------------------------------------------- lettres (blf) et dessin pour les decalques
_tmp = tempfile.mkdtemp()
_fonts = {}

def _font_obj(path):
    if path not in _fonts:
        _fonts[path] = bpy.data.fonts.load(path.split('#')[0])
    return _fonts[path]

def _text_scene():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'FLAT'; sh.color_type = 'SINGLE'; sh.single_color = (1, 1, 1); sc.display.render_aa = '8'
    sh.show_cavity = False; sh.show_object_outline = False
    sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    return sc

def _render_letters(letters, W, H):
    """letters = [(char, fontpath, size, x, y_baseline, rot_deg)] en px ; rend en ortho 1 unite = 1 px, retourne la couverture (H,W)."""
    sc = _text_scene()
    for o in [o for o in bpy.data.objects if o.name.startswith('TXT_')]: bpy.data.objects.remove(o, do_unlink=True)
    for cu in [c for c in bpy.data.curves if c.name.startswith('TXT_')]: bpy.data.curves.remove(cu)
    for ch, fp, size, x, y, rot in letters:
        cu = bpy.data.curves.new('TXT_c', 'FONT'); cu.body = ch; cu.size = size; cu.font = _font_obj(fp)
        ob = bpy.data.objects.new('TXT_o', cu); sc.collection.objects.link(ob)
        ob.location = (x, H - y, 0); ob.rotation_euler = (0, 0, math.radians(-rot))
    cd = bpy.data.cameras.get('TXT_cam') or bpy.data.cameras.new('TXT_cam')
    cd.type = 'ORTHO'; cd.ortho_scale = W; cd.sensor_fit = 'HORIZONTAL'
    cam = bpy.data.objects.get('TXT_cam_o') or bpy.data.objects.new('TXT_cam_o', cd)
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.location = (W / 2, H / 2, 20); cam.rotation_euler = (0, 0, 0); sc.camera = cam
    sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
    p = os.path.join(_tmp, 't.png'); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(p)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
    bpy.data.images.remove(img)
    return a[..., 3]

def _bold(cov, k):
    out = cov
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dx * dx + dy * dy <= k * k + 1: out = np.maximum(out, np.roll(np.roll(cov, dy, 0), dx, 1))
    return out

def _crop(cov):
    ys, xs = np.where(cov > 0.02)
    if len(ys) == 0: return np.zeros((4, 4))
    return cov[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

_cw = {}
def char_w(ch, fp, size):
    key = (ch, fp, size)
    if key not in _cw:
        if ch == ' ': _cw[key] = size * 0.32
        else:
            cu = bpy.data.curves.new('TXT_m', 'FONT'); cu.body = ch; cu.size = size; cu.font = _font_obj(fp)
            ob = bpy.data.objects.new('TXT_mo', cu); bpy.context.scene.collection.objects.link(ob)
            bpy.context.view_layer.update(); _cw[key] = ob.dimensions.x + size * 0.07
            bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)
    return _cw[key]

def text_cov(text, fontpath, px):
    """Couverture (h,w) des lettres, 0..1 : rendu Workbench d'un objet texte (blf ne dessine pas en arriere-plan)."""
    letters = []; x = px * 0.3
    for ch in text:
        letters.append((ch, fontpath, px, x, px * 1.3, 0)); x += char_w(ch, fontpath, px)
    W = int(x + px * 0.6); H = int(px * 1.9)
    cv = _render_letters([l for l in letters if l[0] != ' '], W, H)
    return _crop(_bold(cv, 2 if fontpath == F_IMPACT else 1))

def text_cov_jitter(text, fontpath, px, rng, rot_sd=3.0, y_sd=0.05):
    """Meme chose, mais chaque lettre a sa rotation et sa ligne de base : lettrage au feutre."""
    letters = []; x = px * 0.3
    for ch in text:
        if ch != ' ': letters.append((ch, fontpath, px, x, px * 1.3 + rng.normal(0, px * y_sd), rng.normal(0, rot_sd)))
        x += char_w(ch, fontpath, px)
    W = int(x + px * 0.6); H = int(px * 1.9)
    return _crop(_bold(_render_letters(letters, W, H), 1))

def rot_cov(cov, deg):
    if abs(deg) < 0.01: return cov
    h, w = cov.shape; a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    nw = int(abs(w * ca) + abs(h * sa)) + 2; nh = int(abs(w * sa) + abs(h * ca)) + 2
    yy, xx = np.mgrid[0:nh, 0:nw]; xc = xx - nw / 2; yc = yy - nh / 2
    sx = xc * ca + yc * sa + w / 2; sy = -xc * sa + yc * ca + h / 2
    ix = np.clip(sx.astype(int), 0, w - 1); iy = np.clip(sy.astype(int), 0, h - 1)
    ok = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
    return cov[iy, ix] * ok

class Canvas:
    def __init__(self, w, h, bg=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4)); self.a[...] = bg
        self.yy, self.xx = np.mgrid[0:h, 0:w]
    def over(self, cov, color, alpha=1.0):
        cov = np.clip(cov, 0, 1) * alpha
        c = np.array(color[:3], float)
        dst_a = self.a[..., 3]
        out_a = cov + dst_a * (1 - cov)
        safe = np.maximum(out_a, 1e-6)
        for i in range(3):
            self.a[..., i] = (c[i] * cov + self.a[..., i] * dst_a * (1 - cov)) / safe
        self.a[..., 3] = out_a
    def rect(self, x0, y0, x1, y1, color, r=0, alpha=1.0, soft=1.0):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
        qx = np.abs(self.xx - cx) - (hw - r); qy = np.abs(self.yy - cy) - (hh - r)
        sd = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
        self.over(np.clip(0.5 - sd / soft, 0, 1), color, alpha)
    def disk(self, cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        dx = self.xx - cx; dy = self.yy - cy
        ux = dx * ca + dy * sa; uy = -dx * sa + dy * ca
        d = np.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
        self.over(np.clip((1 - d) * min(rx, ry) + 0.5, 0, 1), color, alpha)
    def seg(self, p0, p1, w, color, alpha=1.0):
        p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0
        L2 = max(d @ d, 1e-6)
        t = np.clip(((self.xx - p0[0]) * d[0] + (self.yy - p0[1]) * d[1]) / L2, 0, 1)
        px = p0[0] + t * d[0]; py = p0[1] + t * d[1]
        dist = np.sqrt((self.xx - px) ** 2 + (self.yy - py) ** 2)
        self.over(np.clip(w / 2 + 0.5 - dist, 0, 1), color, alpha)
    def poly(self, pts, color, alpha=1.0):
        pts = np.array(pts, float); n = len(pts)
        inside = np.zeros((self.h, self.w), bool); mind = np.full((self.h, self.w), 1e9)
        for i in range(n):
            a = pts[i]; b = pts[(i + 1) % n]
            cond = ((a[1] > self.yy) != (b[1] > self.yy))
            xint = (b[0] - a[0]) * (self.yy - a[1]) / (b[1] - a[1] + 1e-9) + a[0]
            inside ^= cond & (self.xx < xint)
            d = b - a; L2 = max(d @ d, 1e-9)
            t = np.clip(((self.xx - a[0]) * d[0] + (self.yy - a[1]) * d[1]) / L2, 0, 1)
            dist = np.sqrt((self.xx - (a[0] + t * d[0])) ** 2 + (self.yy - (a[1] + t * d[1])) ** 2)
            mind = np.minimum(mind, dist)
        sd = np.where(inside, -mind, mind)
        self.over(np.clip(0.5 - sd, 0, 1), color, alpha)
    def line_poly(self, pts, w, color, alpha=1.0, wob=0, rng=None):
        for i in range(len(pts) - 1):
            a = np.array(pts[i], float); b = np.array(pts[i + 1], float)
            if wob and rng is not None: a = a + rng.normal(0, wob, 2); b = b + rng.normal(0, wob, 2)
            self.seg(a, b, w, color, alpha)
    def text(self, txt, fontpath, px, x, y, color, rot=0.0, anchor='l', alpha=1.0, spacing=0, jitter=None):
        """x,y = coin haut gauche de la boite (anchor 'l'), centre ('c') ou droite ('r'). Retourne (w,h)."""
        if jitter is not None:
            cv = rot_cov(text_cov_jitter(txt, fontpath, px, jitter), rot)
            h, w = cv.shape
            xx = x - (w / 2 if anchor == 'c' else w if anchor == 'r' else 0)
            self._paste(cv, int(xx), int(y), color, alpha); return w, h
        cv = rot_cov(text_cov(txt, fontpath, px), rot)
        h, w = cv.shape
        xx = x - (w / 2 if anchor == 'c' else w if anchor == 'r' else 0)
        self._paste(cv, int(xx), int(y), color, alpha)
        return w, h
    def _paste(self, cv, x, y, color, alpha=1.0):
        h, w = cv.shape
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0: return
        full = np.zeros((self.h, self.w)); full[y0:y1, x0:x1] = cv[y0 - y:y1 - y, x0 - x:x1 - x]
        self.over(full, color, alpha)
    def texture(self, tex, x0=0, y0=0, x1=None, y1=None, alpha=1.0, mask=None):
        x1 = self.w if x1 is None else x1; y1 = self.h if y1 is None else y1
        th, tw = tex.shape[:2]
        sx = ((self.xx - x0) % tw).astype(int); sy = ((self.yy - y0) % th).astype(int)
        m = ((self.xx >= x0) & (self.xx < x1) & (self.yy >= y0) & (self.yy < y1)).astype(float)
        if mask is not None: m = m * mask
        col = tex[sy, sx, :3]
        a = m * alpha
        out_a = a + self.a[..., 3] * (1 - a); safe = np.maximum(out_a, 1e-6)
        for i in range(3):
            self.a[..., i] = (col[..., i] * a + self.a[..., i] * self.a[..., 3] * (1 - a)) / safe
        self.a[..., 3] = out_a

def paper_bg(c, rng, hexcol, grime=0.5, edge_dark=True):
    base = hexc(hexcol)
    n = max(c.w, c.h)
    g = fbm(n, 4, 5, rng)[:c.h, :c.w]
    tex = np.ones((c.h, c.w, 3)) * base * (0.92 + 0.12 * g)[..., None]
    c.texture(np.dstack([tex, np.ones((c.h, c.w))]))

# ---------------------------------------------------------------- decalques
INK = hexc('#241A14'); PAPER = hexc('#F2E6C8'); RED = hexc('#C23B2A'); NAVY = hexc('#1F3A66'); WHITE = hexc('#F4F1E8')
YEL = hexc('#F0C030'); BLUE = hexc('#2B5BA0'); GREEN = hexc('#2F7A56')

def finish_sign(c, rng, wear=0.6):
    """Usure d'un panneau : petites ecailles, taches, bord sombre."""
    m = fbm(max(c.w, c.h), 8, 5, rng)[:c.h, :c.w]
    c.over(smooth(m, 0.66, 0.72) * c.a[..., 3], hexc('#7A7468'), 0.35 * wear)
    st = fbm(max(c.w, c.h), 3, 4, rng)[:c.h, :c.w]
    c.over(smooth(st, 0.62, 0.85) * c.a[..., 3], hexc('#4A4036'), 0.14 * wear)
    # ecailles de peinture : points clairs
    sp = (rng.random((c.h, c.w)) < 0.0015) * c.a[..., 3]
    c.over(sp, hexc('#CFC8B8'), 0.6)

def d_sign_closed(rng, w=600, h=225):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#1F3A5F'), r=14)
    c.rect(8, 8, w - 8, h - 8, hexc('#F1EBDD'), r=10)
    c.rect(14, 14, w - 14, h - 14, hexc('#2E5A88'), r=8)
    c.text('POOL CLOSED', F_IMPACT, 56, w / 2, 22, hexc('#F7EFE0'), anchor='c')
    c.text('FOR THE SEASON', F_IMPACT, 42, w / 2, 138, hexc('#F7EFE0'), anchor='c')
    c.rect(44, 118, w - 44, 122, hexc('#F7EFE0'), r=2)
    for sx in (24, w - 24): c.disk(sx, h - 26, 6, 6, hexc('#7A7468'))
    finish_sign(c, rng); return c.a

def d_sticker_tuesday(rng, w=400, h=110):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#FFFFFF'), r=10)  # marge vinyle blanche
    c.rect(7, 7, w - 7, h - 7, YEL, r=6)
    c.text('...EXCEPT TUESDAY', F_MARKER, 44, w / 2, 30, INK, anchor='c', jitter=rng)
    # etoile du sticker de Nigel
    cx, cy = 34, h // 2
    pts = []
    for i in range(10):
        r = 22 if i % 2 == 0 else 9; a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.poly(pts, hexc('#2B5BA0'))
    c.line_poly([(w - 60, h - 20), (w - 14, h - 20)], 3, INK, wob=0.8, rng=rng)
    finish_sign(c, rng, 0.25); return c.a

def run_pictogram(c, cx, cy, s, color):
    c.disk(cx + 4 * s, cy - 24 * s, 7 * s, 7 * s, color)
    c.seg((cx + 3 * s, cy - 15 * s), (cx - 2 * s, cy + 4 * s), 8 * s, color)
    c.seg((cx - 2 * s, cy + 4 * s), (cx + 10 * s, cy + 20 * s), 6 * s, color)
    c.seg((cx - 2 * s, cy + 4 * s), (cx - 14 * s, cy + 18 * s), 6 * s, color)
    c.seg((cx + 3 * s, cy - 12 * s), (cx + 16 * s, cy - 4 * s), 5 * s, color)
    c.seg((cx + 3 * s, cy - 12 * s), (cx - 12 * s, cy - 6 * s), 5 * s, color)

def d_sign_norunning(rng, w=280, h=380):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#1E3F73'), r=16)
    c.rect(10, 10, w - 10, h - 10, hexc('#F4F1E8'), r=10)
    c.rect(18, 18, w - 18, h - 18, hexc('#2A5CA3'), r=8)
    c.disk(w / 2, 130, 82, 82, hexc('#F4F1E8')); c.disk(w / 2, 130, 70, 70, hexc('#F4F1E8'))
    run_pictogram(c, w / 2, 134, 1.7, INK)
    # barre rouge de l'interdiction
    ring = np.clip(np.abs(np.sqrt((c.xx - w / 2) ** 2 + (c.yy - 130) ** 2) - 76) < 6, 0, 1).astype(float)
    c.over(ring, hexc('#C23B2A'))
    c.seg((w / 2 - 54, 130 - 54), (w / 2 + 54, 130 + 54), 11, hexc('#C23B2A'))
    c.text('NO RUNNING', F_IMPACT, 46, w / 2, 240, hexc('#F4F1E8'), anchor='c')
    # correction au feutre : (AWAY)
    c.text('(AWAY)', F_MARKER, 52, w / 2 + 6, 296, hexc('#101010'), rot=-4, anchor='c', jitter=rng)
    c.line_poly([(w / 2 - 74, 346), (w / 2 + 76, 340)], 3, hexc('#101010'), wob=0.6, rng=rng)
    finish_sign(c, rng); return c.a

def d_sign_deepend(rng, w=384, h=140):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#173154'), r=12)
    c.rect(7, 7, w - 7, h - 7, hexc('#F4F1E8'), r=8)
    c.rect(13, 13, w - 13, h - 13, hexc('#2E62A8'), r=6)
    c.text('DEEP END', F_IMPACT, 40, w / 2, 20, hexc('#F4F1E8'), anchor='c')
    c.text('4 FT', F_IMPACT, 34, w / 2, 76, hexc('#F7D44C'), anchor='c')
    finish_sign(c, rng); return c.a

def d_poster_nigel(rng, w=320, h=460):
    """Affiche dessinee a la main par Nigel : lui, au micro, moustache enorme."""
    c = Canvas(w, h)
    paper_bg(c, rng, '#F0DFB0')
    # cadre feutre irregulier
    c.line_poly([(10, 10), (w - 12, 8), (w - 8, h - 12), (12, h - 8), (10, 10)], 5, INK, wob=1.5, rng=rng)
    c.text('TUESDAY', F_MARKER, 62, w / 2, 20, hexc('#2B5BA0'), anchor='c', jitter=rng)
    c.text('NIGHT', F_MARKER, 40, w / 2, 76, INK, anchor='c', jitter=rng)
    # Nigel : tete ronde, cheveux en pic, moustache, micro
    cx, cy = w / 2, 232
    c.disk(cx, cy + 62, 74, 62, hexc('#6E3AA8'))                 # veston violet vif
    c.poly([(cx - 20, cy + 36), (cx, cy + 90), (cx + 20, cy + 36)], hexc('#F4F1E8'))   # chemise
    c.poly([(cx - 4, cy + 44), (cx + 4, cy + 44), (cx + 8, cy + 96), (cx, cy + 108), (cx - 8, cy + 96)], hexc('#2B5BA0'))  # cravate
    c.disk(cx, cy, 52, 56, hexc('#F1C9A0'))                         # tete
    c.poly([(cx - 46, cy - 30), (cx - 30, cy - 78), (cx - 12, cy - 44), (cx, cy - 86), (cx + 14, cy - 44),
            (cx + 32, cy - 78), (cx + 46, cy - 30), (cx + 20, cy - 52), (cx - 20, cy - 52)], hexc('#3A2418'))  # cheveux
    c.disk(cx - 18, cy - 6, 8, 11, hexc('#FFFFFF')); c.disk(cx + 18, cy - 6, 8, 11, hexc('#FFFFFF'))
    c.disk(cx - 16, cy - 4, 4, 5, INK); c.disk(cx + 20, cy - 4, 4, 5, INK)
    c.line_poly([(cx - 30, cy - 24), (cx - 8, cy - 28)], 5, INK, wob=0.5, rng=rng)
    c.line_poly([(cx + 8, cy - 28), (cx + 30, cy - 22)], 5, INK, wob=0.5, rng=rng)
    c.disk(cx, cy + 6, 6, 9, hexc('#E5A883'))                        # nez
    c.poly([(cx - 52, cy + 16), (cx - 26, cy + 8), (cx, cy + 20), (cx + 26, cy + 8), (cx + 54, cy + 16),
            (cx + 36, cy + 36), (cx, cy + 26), (cx - 36, cy + 36)], hexc('#3A2418'))                    # moustache
    c.disk(cx, cy + 40, 15, 9, hexc('#7A2A20'))                       # bouche ouverte
    # micro a fil
    c.seg((cx + 52, cy + 66), (cx + 96, cy + 18), 7, hexc('#5A5A60'))
    c.disk(cx + 100, cy + 12, 13, 13, hexc('#9AA0A8'))
    c.line_poly([(cx + 52, cy + 66), (cx + 70, cy + 100), (cx + 110, cy + 112)], 3, INK, wob=0.8, rng=rng)
    # texte bas
    c.text('BOOKED TO LOSE', F_MARKER, 34, w / 2, 340, INK, anchor='c', jitter=rng)
    c.text('14 SEATS', F_MARKER, 30, w / 2, 372, hexc('#8A6A10'), anchor='c', rot=-3, jitter=rng)
    c.text('BYO FAN', F_MARKER, 22, w / 2, 408, INK, anchor='c', jitter=rng)
    # scotch aux coins
    for (tx, ty, ang) in ((18, 12, -35), (w - 18, 12, 35), (18, h - 12, 35), (w - 18, h - 12, -35)):
        c.rect(tx - 20, ty - 7, tx + 20, ty + 7, hexc('#EAD69A'), alpha=0.7)
    finish_sign(c, rng, 0.35); return c.a

def d_poster_kid(rng, w=240, h=330):
    c = Canvas(w, h)
    paper_bg(c, rng, '#EAD9A8')
    c.line_poly([(8, 8), (w - 10, 6), (w - 6, h - 10), (10, h - 6), (8, 8)], 4, INK, wob=1.3, rng=rng)
    for sx in (40, 120, 200): c.poly([(sx, 22), (sx + 12, 50), (sx - 12, 50)], hexc('#2B5BA0'))
    cx, cy = w / 2, 160
    c.disk(cx, cy + 62, 52, 56, hexc('#E0452B'))                     # sweat rouge
    c.disk(cx, cy, 50, 52, hexc('#F1C9A0'))
    c.disk(cx, cy - 8, 52, 38, hexc('#F4F1E8'))                       # masque en papier
    c.poly([(cx - 40, cy - 20), (cx + 40, cy - 20), (cx + 34, cy + 22), (cx, cy + 34), (cx - 34, cy + 22)], hexc('#F4F1E8'))
    c.disk(cx - 16, cy - 2, 9, 7, INK); c.disk(cx + 16, cy - 2, 9, 7, INK)
    c.disk(cx, 270, 38, 38, hexc('#D9A25E')); c.disk(cx, 270, 30, 30, hexc('#E9C58A'))
    for dx_, dy_ in ((-12, -8), (10, -12), (4, 10), (-14, 12)): c.disk(cx + dx_, 270 + dy_, 5, 5, hexc('#3B5B8C'))
    finish_sign(c, rng, 0.4); return c.a

def d_board_soldout(rng, w=360, h=234):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#6B5F52'), r=8)                          # cadre
    c.rect(9, 9, w - 9, h - 9, hexc('#EEF0EA'), r=4)                  # tableau blanc
    sm = fbm(max(w, h), 4, 4, rng)[:h, :w]
    c.over(smooth(sm, 0.5, 0.8), hexc('#C9CFCB'), 0.35)               # traces d'efface
    c.text('TONIGHT', F_MARKER, 36, w / 2, 20, hexc('#1F4E9E'), anchor='c', jitter=rng)
    c.text('SOLD OUT', F_MARKER, 64, w / 2, 62, hexc('#2B5BA0'), anchor='c', jitter=rng)
    c.text('14 / 14', F_MARKER, 46, w / 2, 140, hexc('#1F4E9E'), anchor='c', jitter=rng)
    c.line_poly([(w / 2 - 80, 128), (w / 2 + 84, 124)], 4, hexc('#2B5BA0'), wob=0.8, rng=rng)
    c.rect(w - 54, h - 30, w - 14, h - 20, hexc('#2F7A56'))           # feutre au bord
    finish_sign(c, rng, 0.2); return c.a

def d_sign_snack(rng, w=480, h=190):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#2D5F73'), r=14)
    c.rect(9, 9, w - 9, h - 9, hexc('#F1E8D2'), r=8)
    for gx, col1, col2 in ((110, '#F2A0B8', '#F7E6A0'), (250, '#9CD0C8', '#F2A0B8'), (390, '#F7E6A0', '#9CD0C8')):
        gy = 72
        c.poly([(gx - 30, gy), (gx + 30, gy), (gx, gy + 86)], hexc('#D9A25E'))
        c.disk(gx, gy - 8, 36, 30, hexc(col1)); c.disk(gx - 10, gy - 38, 22, 19, hexc(col2))
        c.line_poly([(gx - 30, gy), (gx + 30, gy)], 3, INK)
    finish_sign(c, rng); return c.a

def d_sign_back5(rng, w=150, h=110):
    c = Canvas(w, h)
    paper_bg(c, rng, '#D7B98A')
    c.line_poly([(6, 6), (w - 6, 8), (w - 8, h - 6), (6, h - 8), (6, 6)], 3, INK, wob=0.8, rng=rng)
    c.disk(w / 2, h / 2, 38, 38, hexc('#F4F1E8')); c.disk(w / 2, h / 2, 30, 30, hexc('#FFFFFF'))
    c.seg((w / 2, h / 2), (w / 2, h / 2 - 24), 4, INK); c.seg((w / 2, h / 2), (w / 2 + 16, h / 2 + 4), 4, hexc('#2B5BA0'))
    finish_sign(c, rng, 0.2); return c.a

def d_sign_wetfloor(rng, w=150, h=300):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#C9971A'), r=10)
    c.rect(6, 6, w - 6, h - 6, hexc('#F2C329'), r=7)
    c.disk(w / 2, 108, 40, 14, hexc('#2B5BA0'))
    c.seg((w / 2 - 38, 80), (w / 2 + 38, 138), 8, hexc('#2B5BA0'))
    run_pictogram(c, w / 2, 218, 1.1, INK)
    finish_sign(c, rng, 0.5); return c.a

def d_num(rng, txt, w=160, h=80):
    c = Canvas(w, h)
    c.text(txt, F_STENCIL, 64, w / 2, 8, hexc('#1F3A66'), anchor='c')
    m = fbm(max(w, h), 6, 4, rng)[:h, :w]
    c.over(smooth(m, 0.6, 0.72) * c.a[..., 3], hexc('#E4DED2'), 0.8)   # peinture usee jusqu'a la pierre
    return c.a

def d_fanface(rng, kind, w=150, h=230):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#C7A074'), r=6)
    c.rect(5, 5, w - 5, h - 5, hexc('#F3E8D2'), r=4)     # marge vinyle blanche du carton imprime
    skin = hexc(['#F1C9A0', '#D9A67E', '#F4D5B5'][kind])
    cx = w / 2
    c.disk(cx, 82, 52, 56, skin)
    if kind == 0:
        c.disk(cx - 18, 76, 8, 10, WHITE); c.disk(cx + 18, 76, 8, 10, WHITE)
        c.disk(cx - 16, 78, 4, 5, INK); c.disk(cx + 20, 78, 4, 5, INK)
        c.disk(cx, 110, 14, 10, hexc('#7A2A20'))
        c.disk(cx, 40, 54, 26, hexc('#3A2418'))
    elif kind == 1:
        c.disk(cx - 18, 76, 8, 8, INK); c.disk(cx + 18, 76, 8, 8, INK)
        c.line_poly([(cx - 20, 108), (cx, 118), (cx + 20, 108)], 4, INK)
        c.poly([(cx - 52, 56), (cx, 20), (cx + 52, 56), (cx + 30, 46), (cx - 30, 46)], hexc('#E0B030'))  # casquette
    else:
        c.disk(cx - 18, 78, 9, 9, INK); c.disk(cx + 18, 78, 9, 9, INK)
        c.disk(cx, 112, 18, 12, hexc('#7A2A20')); c.disk(cx, 108, 18, 8, skin)
        c.poly([(cx - 52, 70), (cx - 50, 38), (cx, 28), (cx + 50, 38), (cx + 52, 70), (cx + 40, 50), (cx - 40, 50)], hexc('#6B3F22'))
    shirt = [hexc('#2B5BA0'), hexc('#2F7A56'), hexc('#D9B33A')][kind]
    c.poly([(8, 230), (12, 150), (cx - 24, 138), (cx + 24, 138), (w - 12, 150), (w - 8, 230)], shirt)
    finish_sign(c, rng, 0.3); return c.a

def d_fansign(rng, txt, w=170, h=110, tilt=0):
    c = Canvas(w, h)
    paper_bg(c, rng, '#D8BE90')
    c.line_poly([(5, 5), (w - 5, 7), (w - 6, h - 5), (5, h - 7), (5, 5)], 3, INK, wob=0.8, rng=rng)
    if txt[0] == 'star':
        pts = []
        for i in range(10):
            r = 40 if i % 2 == 0 else 17; a_ = -math.pi / 2 + i * math.pi / 5
            pts.append((w / 2 + r * math.cos(a_), h / 2 + r * math.sin(a_)))
        c.poly(pts, hexc('#2B5BA0'))
    else:
        c.disk(w / 2 - 16, h / 2 - 8, 20, 20, hexc('#E0B030')); c.disk(w / 2 + 16, h / 2 - 8, 20, 20, hexc('#E0B030'))
        c.poly([(w / 2 - 34, h / 2 - 2), (w / 2 + 34, h / 2 - 2), (w / 2, h / 2 + 36)], hexc('#E0B030'))
    finish_sign(c, rng, 0.2); return c.a

def d_banner_nigel(rng, w=600, h=200):
    """Drap peint par Nigel, tendu sur le plongeoir de 5 m : lettres de feutre sur toile ecrue, lisible a 128 px de large."""
    c = Canvas(w, h)
    paper_bg(c, rng, '#E6DEC4')
    c.rect(0, 0, w, 14, hexc('#2B5BA0')); c.rect(0, h - 14, w, h, hexc('#2B5BA0'))
    c.text('TUESDAY', F_MARKER, 70, w / 2, 24, hexc('#1F3A66'), anchor='c', jitter=rng)
    c.text('NIGHT', F_MARKER, 50, w / 2 + 10, 104, hexc('#2B5BA0'), anchor='c', jitter=rng)
    for sx in (44, w - 44):
        pts = []
        for i in range(10):
            r = 30 if i % 2 == 0 else 13; a_ = -math.pi / 2 + i * math.pi / 5
            pts.append((sx + r * math.cos(a_), h / 2 + r * math.sin(a_)))
        c.poly(pts, hexc('#E0B030'))
    for sx in (20, w - 20): c.disk(sx, 30, 7, 7, hexc('#6E6860')); c.disk(sx, h - 30, 7, 7, hexc('#6E6860'))
    finish_sign(c, rng, 0.3); return c.a

def d_waterline(rng, w=256, h=22):
    """Trace de l'ancien niveau d'eau : bande de 8 cm (#4F6B5A) a 15 % d'opacite, bords irreguliers."""
    c = Canvas(w, h)
    yy = c.yy; wob = (vnoise(max(w, h), 8, 2, rng)[:h, :w] - 0.5) * 5
    edge = np.clip(1 - np.abs(yy - h / 2 + wob) / (h / 2.2), 0, 1)
    c.over(smooth(edge, 0.0, 0.5) * (0.8 + 0.2 * vnoise(max(w, h), 16, 3, rng)[:h, :w]), hexc('#4F6B5A'), 0.15)
    return c.a

def d_gulltag(rng, w=200, h=70):
    c = Canvas(w, h)
    c.rect(0, 0, w, h, hexc('#FFFFFF'), r=10)
    c.rect(5, 5, w - 5, h - 5, hexc('#2E62A8'), r=6)
    c.text('GULLY', F_IMPACT, 32, w / 2, 14, hexc('#FFFFFF'), anchor='c')
    return c.a

def d_leaf(rng, hexcol, n=64):
    c = Canvas(n, n)
    pts = [(n * 0.12, n * 0.5), (n * 0.35, n * 0.18), (n * 0.66, n * 0.22), (n * 0.9, n * 0.5), (n * 0.62, n * 0.8), (n * 0.3, n * 0.78)]
    c.poly(pts, hexc(hexcol))
    c.seg((n * 0.1, n * 0.5), (n * 0.88, n * 0.5), 2, hexc('#5A3A1E'))
    c.over(smooth(fbm(n, 4, 3, rng), 0.5, 0.7) * c.a[..., 3], hexc('#4C2C16'), 0.5)
    return c.a

def d_crack(rng, n=128):
    c = Canvas(n, n)
    cr = rwalk(n, rng, (rng.integers(20, 100), 6), 60, w=1.4, bias=(rng.normal(0, 0.5), 1), branch=0.08)
    c.over(cr, hexc('#3C4E52'))
    return c.a

def d_stain(rng, hexcol, n=128):
    c = Canvas(n, n)
    f = fbm(n, 3, 4, rng)
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / (n / 2)
    m = smooth(f - r * 0.75, 0.0, 0.18)
    c.over(m, hexc(hexcol), 0.55)
    return c.a

DECALS = [  # nom, fonction(rng) ; 8 supports de texte au plus : closed, sticker, norunning, deepend, poster_nigel, board_soldout, banner_nigel, gull_tag
    ('sign_closed', d_sign_closed), ('sticker_tuesday', d_sticker_tuesday), ('sign_norunning', d_sign_norunning),
    ('sign_deepend', d_sign_deepend), ('poster_nigel', d_poster_nigel), ('poster_kid', d_poster_kid),
    ('board_soldout', d_board_soldout), ('sign_snack', d_sign_snack), ('sign_back5', d_sign_back5),
    ('sign_wetfloor', d_sign_wetfloor), ('banner_nigel', d_banner_nigel), ('waterline', d_waterline),
    ('fan_a', lambda r: d_fanface(r, 0)), ('fan_b', lambda r: d_fanface(r, 1)), ('fan_c', lambda r: d_fanface(r, 2)),
    ('fansign_a', lambda r: d_fansign(r, ('star',))), ('fansign_b', lambda r: d_fansign(r, ('heart',))),
    ('gull_tag', d_gulltag), ('moon', d_moon),
    ('leaf_a', lambda r: d_leaf(r, '#C77A2E')), ('leaf_b', lambda r: d_leaf(r, '#A8641F')), ('leaf_c', lambda r: d_leaf(r, '#8E5A22')),
    ('crack_a', d_crack), ('crack_b', d_crack), ('stain_a', lambda r: d_stain(r, '#6F8C6E')), ('stain_b', lambda r: d_stain(r, '#59686C')),
]

def resize(a, f):
    """Reduit (f<1) par interpolation bilineaire sur canaux pre-multiplies."""
    h, w = a.shape[:2]; nw, nh = max(2, int(w * f)), max(2, int(h * f))
    pm = a.copy(); pm[..., :3] *= pm[..., 3:4]
    # filtre boite approche : deux passes de moyenne glissante avant l'echantillonnage
    k = max(1, int(round(1 / f)))
    if k > 1:
        for ax in (0, 1):
            pm = (pm + np.roll(pm, 1, ax)) / 2
    ys = np.linspace(0, h - 1, nh); xs = np.linspace(0, w - 1, nw)
    y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int); y1 = np.minimum(y0 + 1, h - 1); x1 = np.minimum(x0 + 1, w - 1)
    fy = (ys - y0)[:, None, None]; fx = (xs - x0)[None, :, None]
    o = (pm[y0][:, x0] * (1 - fx) + pm[y0][:, x1] * fx) * (1 - fy) + (pm[y1][:, x0] * (1 - fx) + pm[y1][:, x1] * fx) * fy
    al = np.maximum(o[..., 3:4], 1e-6); o[..., :3] = o[..., :3] / al
    return o

SCALE = {'sign_closed': 0.8, 'poster_nigel': 0.8, 'sign_norunning': 0.72, 'sign_snack': 0.7, 'board_soldout': 0.75, 'banner_nigel': 0.8,
         'poster_kid': 0.7, 'fan_a': 0.75, 'fan_b': 0.75, 'fan_c': 0.75, 'crack_a': 0.7, 'crack_b': 0.7, 'stain_a': 0.7, 'stain_b': 0.7, 'sign_wetfloor': 0.8}

def pack(items, W, H, pad=3):
    """Rangement guillotine (meilleur ajustement du plus petit cote), grands elements d'abord."""
    free = [(0, 0, W, H)]; pos = {}
    for name, w, h in sorted(items, key=lambda it: -(it[1] * it[2])):
        best = None
        for i, (fx, fy, fw, fh) in enumerate(free):
            if w + pad <= fw and h + pad <= fh:
                sc = min(fw - w, fh - h)
                if best is None or sc < best[0]: best = (sc, i)
        if best is None: raise RuntimeError('decals.png trop petit pour ' + name)
        fx, fy, fw, fh = free.pop(best[1]); pos[name] = (fx, fy, w, h)
        rw, rh = w + pad, h + pad
        if fw - rw > 0: free.append((fx + rw, fy, fw - rw, rh if (fw - rw) * fh < fw * (fh - rh) else fh))
        if fh - rh > 0: free.append((fx, fy + rh, fw if (fw - rw) * fh < fw * (fh - rh) else rw, fh - rh))
    return pos

# ---------------------------------------------------------------- ecriture
def save_png(path, arr):
    h, w = arr.shape[:2]
    if arr.shape[2] == 3: arr = np.dstack([arr, np.ones((h, w))])
    arr = np.clip(arr, 0, 1).astype(np.float32)
    img = bpy.data.images.new('tmp_' + os.path.basename(path), w, h, alpha=True)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(arr[::-1].ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)

def build_sheet(cells, names, size=1024, cell=256):
    sheet = np.zeros((size, size, 4)); sheet[..., 3] = 1
    per = size // cell
    for i, k in enumerate(names):
        a = cells[k]; a = a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2])])
        y, x = (i // per) * cell, (i % per) * cell
        sheet[y:y + cell, x:x + cell] = a
    return sheet

def main():
    rng = np.random.default_rng(1013)
    layout = {'terrain': {}, 'props': {}, 'decals': {}}
    cell = 256
    terr = make_terrain(cell, rng)
    save_png(os.path.join(OUT, 'terrain.png'), build_sheet(terr, TERRAIN))
    for i, k in enumerate(TERRAIN): layout['terrain'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    props = make_props(cell, rng)
    save_png(os.path.join(OUT, 'props.png'), build_sheet(props, PROPS))
    for i, k in enumerate(PROPS): layout['props'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    city = make_city(cell, rng)
    save_png(os.path.join(OUT, 'city.png'), build_sheet(city, CITY))
    layout['city'] = {}
    for i, k in enumerate(CITY): layout['city'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    sky = make_sky(rng)
    save_png(os.path.join(OUT, 'sky.png'), sky); layout['sky'] = {'sky': [0, 0, 1024, 512]}
    # decalques
    arrs = {}
    for name, fn in DECALS:
        arrs[name] = fn(rng)
        if name in SCALE: arrs[name] = resize(arrs[name], SCALE[name])
    pos = pack([(k, a.shape[1], a.shape[0]) for k, a in arrs.items()], 1024, 1024)
    sheet = np.zeros((1024, 1024, 4))
    for k, (x, y, w, h) in pos.items():
        sheet[y:y + h, x:x + w] = arrs[k]; layout['decals'][k] = [x, y, w, h]
    save_png(os.path.join(OUT, 'decals.png'), sheet)
    with open(os.path.join(OUT, 'layout.json'), 'w') as f: json.dump(layout, f, indent=1)
    print('pool_tex: ok', {k: len(v) for k, v in layout.items()})

main()
