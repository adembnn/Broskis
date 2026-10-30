"""Boite a outils de textures par script (numpy), partagee par les arenes (gymnase). Aucune police du systeme :
les lettres sont des traits dessines en courbes (police de traits ci-dessous), donc rien a licencier.
Les fonctions de bruit et la peinture ecaillee viennent de pool_tex.py (copiees ici car pool_tex.py execute main() a l'import).
Lancer depuis Blender (save_png utilise bpy) : blender -b --factory-startup --python gym3_tex.py
"""
import os, math, json
import numpy as np

# ---------------------------------------------------------------- couleurs et bruit
def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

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

def speckle(n, rng, amt, dens=0.08):
    return (rng.random((n, n)) < dens) * rng.random((n, n)) * amt

def rwalk(n, rng, start, steps, w=1.9, bias=(0.0, 1.0), jitter=0.35, branch=0.04):
    """Fissure ou rayure : marche aleatoire dessinee dans un masque (n,n), avec branches."""
    m = np.zeros((n, n)); yy, xx = np.mgrid[0:n, 0:n]
    pts = [(start, np.array(bias, float), steps)]
    while pts:
        p, d, s = pts.pop(); p = np.array(p, float)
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

def paint_cell(n, rng, hexcol, primer='#6B625A', chip=0.7, streak=True, rust=True):
    """Peinture ecaillee sur apprêt (celle de la piscine)."""
    c = hexc(hexcol)
    lum = 0.93 + 0.1 * fbm(n, 4, 4, rng)
    col = c[None, None, :] * lum[..., None]
    if streak:
        s = fbm(n, 2, 4, rng, aniso=(1, 6)); col *= (0.94 + 0.12 * s)[..., None]
    m = 0.6 * fbm(n, 5, 5, rng) + 0.4 * fbm(n, 28, 3, rng)
    chips = smooth(m, chip, chip + 0.04)
    pcol = hexc(primer)[None, None, :] * (0.8 + 0.4 * fbm(n, 10, 3, rng))[..., None]
    if rust:
        rm = smooth(fbm(n, 9, 4, rng), 0.55, 0.75); pcol = mix(pcol, hexc('#9A5530'), rm * 0.8)
    edge = smooth(m, chip - 0.035, chip) * (1 - chips)
    col = mix(col, col * 0.78, edge * 0.8)
    col = mix(col, pcol, chips)
    col -= speckle(n, rng, 0.08, 0.04)[..., None]
    return col

# ---------------------------------------------------------------- peinture a la main : paliers de ton (toon), coups de pinceau, grands ecaillements
def blur(a, k=2):
    """Flou de boite separable, avec raccord periodique (pour garder les cases de terrain raccordables)."""
    out = a.astype(float)
    for ax in (0, 1):
        acc = np.zeros_like(out)
        for d in range(-k, k + 1): acc += np.roll(out, d, ax)
        out = acc / (2 * k + 1)
    return out

def toon(col, levels=4, soft=0.12, keep=0.35):
    """Palier de luminance : quantifie le ton en `levels` marches adoucies (aspect peint, sans bruit fin), en gardant la teinte. keep = part du ton d'origine conservee."""
    lum = np.maximum(col.mean(axis=2), 1e-4)
    t = lum * levels; i = np.floor(t); f = t - i
    lq = (i + smooth(f, 0.5 - soft, 0.5 + soft)) / levels
    lq = np.clip(lq + 0.5 / levels * 0.0, 0.02, 1.2)
    new = lq * (1 - keep) + lum * keep
    return np.clip(col * (new / lum)[..., None], 0, 1)

def strokes(n, rng, base=3, aniso=(1, 9)):
    """Coups de pinceau : bruit etire, raccordable, entre 0 et 1."""
    return fbm(n, base, 3, rng, aniso=aniso)

def paint_flat(n, rng, hexcol, primer='#6B625A', chip=0.74, rust=False, levels=4, streak=0.10):
    """Peinture epaisse a la main : ton franc, grands coups de pinceau, gros ecaillements qui montrent l'apprêt, rien de fin."""
    c = hexc(hexcol)
    col = c[None, None, :] * (0.96 + 0.08 * fbm(n, 2, 2, rng))[..., None]
    col = col * (1 - streak + streak * 2 * strokes(n, rng, 2, (1, 7)))[..., None]
    m = fbm(n, 3, 3, rng)
    chips = smooth(m, chip, chip + 0.025)
    pcol = hexc(primer)[None, None, :] * (0.9 + 0.2 * fbm(n, 4, 2, rng))[..., None]
    if rust: pcol = mix(pcol, hexc('#9A5530'), smooth(fbm(n, 4, 3, rng), 0.55, 0.7) * 0.7)
    edge = smooth(m, chip - 0.03, chip) * (1 - chips)
    col = mix(col, col * 0.72, edge * 0.8)
    col = mix(col, pcol, chips)
    return toon(blur(col, 1), levels, 0.14, 0.4)

# ---------------------------------------------------------------- police de traits (lettres en courbes)
# grille : x 0..3 (largeur), y 0 (haut) .. 5 (bas). Chaque glyphe = liste de polylignes.
def _rot180(g, w): return [[(w - x, 5 - y) for x, y in s] for s in g]
_O = [(0.8, 0), (2.2, 0), (3, 0.8), (3, 4.2), (2.2, 5), (0.8, 5), (0, 4.2), (0, 0.8), (0.8, 0)]
_P = [(0, 5), (0, 0), (2.2, 0), (3, 0.8), (3, 2), (2.2, 2.8), (0, 2.8)]
_6 = [[(2.8, 0.4), (1.6, 0), (0.6, 0.5), (0, 1.8), (0, 4.2), (0.8, 5), (2.2, 5), (3, 4.2), (3, 3.2), (2.2, 2.5), (0.8, 2.5), (0, 3)]]
GLYPHS = {
    'A': ([[(0, 5), (1.5, 0), (3, 5)], [(0.6, 3.3), (2.4, 3.3)]], 3),
    'B': ([[(0, 5), (0, 0), (2, 0), (2.8, 0.7), (2.8, 1.8), (2, 2.5), (0, 2.5)], [(2, 2.5), (3, 3.2), (3, 4.3), (2.2, 5), (0, 5)]], 3),
    'C': ([[(3, 0.8), (2.2, 0), (0.8, 0), (0, 0.8), (0, 4.2), (0.8, 5), (2.2, 5), (3, 4.2)]], 3),
    'D': ([[(0, 0), (0, 5), (1.8, 5), (3, 4), (3, 1), (1.8, 0), (0, 0)]], 3),
    'E': ([[(3, 0), (0, 0), (0, 5), (3, 5)], [(0, 2.5), (2.2, 2.5)]], 3),
    'F': ([[(3, 0), (0, 0), (0, 5)], [(0, 2.5), (2.2, 2.5)]], 3),
    'G': ([[(3, 0.8), (2.2, 0), (0.8, 0), (0, 0.8), (0, 4.2), (0.8, 5), (2.2, 5), (3, 4.2), (3, 2.8), (1.6, 2.8)]], 3),
    'H': ([[(0, 0), (0, 5)], [(3, 0), (3, 5)], [(0, 2.5), (3, 2.5)]], 3),
    'I': ([[(0.4, 0), (2.4, 0)], [(1.4, 0), (1.4, 5)], [(0.4, 5), (2.4, 5)]], 2.8),
    'J': ([[(3, 0), (3, 4), (2.2, 5), (0.8, 5), (0, 4.2)]], 3),
    'K': ([[(0, 0), (0, 5)], [(3, 0), (0, 2.8)], [(0.9, 2.1), (3, 5)]], 3),
    'L': ([[(0, 0), (0, 5), (3, 5)]], 3),
    'M': ([[(0, 5), (0, 0), (1.7, 3), (3.4, 0), (3.4, 5)]], 3.4),
    'N': ([[(0, 5), (0, 0), (3, 5), (3, 0)]], 3),
    'O': ([_O], 3),
    'P': ([_P], 3),
    'Q': ([_O, [(1.8, 3.8), (3.2, 5.3)]], 3),
    'R': ([_P, [(1.4, 2.8), (3, 5)]], 3),
    'S': ([[(3, 0.9), (2.2, 0), (0.8, 0), (0, 0.9), (0, 1.8), (0.8, 2.5), (2.2, 2.5), (3, 3.2), (3, 4.1), (2.2, 5), (0.8, 5), (0, 4.1)]], 3),
    'T': ([[(0, 0), (3, 0)], [(1.5, 0), (1.5, 5)]], 3),
    'U': ([[(0, 0), (0, 4.2), (0.8, 5), (2.2, 5), (3, 4.2), (3, 0)]], 3),
    'V': ([[(0, 0), (1.5, 5), (3, 0)]], 3),
    'W': ([[(0, 0), (0.8, 5), (1.7, 1.8), (2.6, 5), (3.4, 0)]], 3.4),
    'X': ([[(0, 0), (3, 5)], [(3, 0), (0, 5)]], 3),
    'Y': ([[(0, 0), (1.5, 2.5), (3, 0)], [(1.5, 2.5), (1.5, 5)]], 3),
    'Z': ([[(0, 0), (3, 0), (0, 5), (3, 5)]], 3),
    '0': ([_O], 3),
    '1': ([[(0.4, 1), (1.5, 0), (1.5, 5)], [(0.4, 5), (2.6, 5)]], 3),
    '2': ([[(0, 0.9), (0.8, 0), (2.2, 0), (3, 0.9), (3, 1.9), (0, 5), (3, 5)]], 3),
    '3': ([[(0, 0.2), (0.8, 0), (2.2, 0), (3, 0.8), (3, 1.8), (2.2, 2.5), (1.2, 2.5)], [(2.2, 2.5), (3, 3.2), (3, 4.2), (2.2, 5), (0.8, 5), (0, 4.8)]], 3),
    '4': ([[(2.4, 5), (2.4, 0), (0, 3.4), (3, 3.4)]], 3),
    '5': ([[(3, 0), (0.2, 0), (0, 2.4), (1.8, 2.1), (2.8, 2.6), (3, 3.6), (3, 4.2), (2.2, 5), (0.8, 5), (0, 4.4)]], 3),
    '6': (_6, 3),
    '7': ([[(0, 0), (3, 0), (1.2, 5)]], 3),
    '8': ([[(0.8, 2.5), (0, 1.8), (0, 0.8), (0.8, 0), (2.2, 0), (3, 0.8), (3, 1.8), (2.2, 2.5), (0.8, 2.5), (0, 3.2), (0, 4.2), (0.8, 5), (2.2, 5), (3, 4.2), (3, 3.2), (2.2, 2.5)]], 3),
    '9': (_rot180(_6, 3), 3),
    '!': ([[(0.4, 0), (0.4, 3.3)], [(0.4, 4.6), (0.4, 5)]], 0.8),
    '.': ([[(0.4, 4.7), (0.4, 5)]], 0.8),
    ',': ([[(0.5, 4.6), (0.2, 5.6)]], 0.8),
    "'": ([[(0.4, 0), (0.4, 1.2)]], 0.8),
    '-': ([[(0, 2.5), (2.2, 2.5)]], 2.2),
    ':': ([[(0.4, 1.3), (0.4, 1.6)], [(0.4, 3.7), (0.4, 4.0)]], 0.8),
    '?': ([[(0, 0.9), (0.8, 0), (2.2, 0), (3, 0.9), (3, 1.8), (1.5, 2.9), (1.5, 3.6)], [(1.5, 4.6), (1.5, 5)]], 3),
    '#': ([[(1, 0), (0.6, 5)], [(2.3, 0), (1.9, 5)], [(0, 1.7), (3, 1.7)], [(0, 3.5), (3, 3.5)]], 3),
    '/': ([[(0, 5), (2, 0)]], 2),
    '(': ([[(1.6, 0), (0.6, 1.5), (0.6, 3.5), (1.6, 5)]], 1.8),
    ')': ([[(0.2, 0), (1.2, 1.5), (1.2, 3.5), (0.2, 5)]], 1.8),
    '+': ([[(0.2, 2.5), (2.4, 2.5)], [(1.3, 1.4), (1.3, 3.6)]], 2.6),
}

def text_width(txt, h, track=0.55):
    s = h / 5.0; w = 0.0
    for ch in txt:
        g = GLYPHS.get(ch.upper())
        w += (2.0 if g is None else g[1] + track) * s
    return w

# ---------------------------------------------------------------- canevas RGBA, operations bornees a leur boite (rapide)
class Canvas:
    def __init__(self, w, h, bg=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4)); self.a[...] = bg

    def _blend(self, ys, xs, cov, color, alpha=1.0):
        cov = np.clip(cov, 0, 1) * alpha
        c = np.array(color[:3], float)
        sub = self.a[ys, xs]; da = sub[..., 3]
        oa = cov + da * (1 - cov); safe = np.maximum(oa, 1e-6)
        for i in range(3): sub[..., i] = (c[i] * cov + sub[..., i] * da * (1 - cov)) / safe
        sub[..., 3] = oa; self.a[ys, xs] = sub

    def _sl(self, x0, y0, x1, y1):
        x0 = max(0, int(math.floor(x0))); y0 = max(0, int(math.floor(y0)))
        x1 = min(self.w, int(math.ceil(x1))); y1 = min(self.h, int(math.ceil(y1)))
        if x1 <= x0 or y1 <= y0: return None
        yy, xx = np.mgrid[y0:y1, x0:x1]
        return slice(y0, y1), slice(x0, x1), xx, yy

    def over(self, cov, color, alpha=1.0):
        self._blend(slice(0, self.h), slice(0, self.w), cov, color, alpha)

    def rect(self, x0, y0, x1, y1, color, r=0, alpha=1.0, soft=1.0):
        s = self._sl(x0 - 2, y0 - 2, x1 + 2, y1 + 2)
        if s is None: return
        ys, xs, xx, yy = s
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
        qx = np.abs(xx - cx) - (hw - r); qy = np.abs(yy - cy) - (hh - r)
        sd = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
        self._blend(ys, xs, np.clip(0.5 - sd / soft, 0, 1), color, alpha)

    def disk(self, cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
        m = max(rx, ry) + 2
        s = self._sl(cx - m, cy - m, cx + m, cy + m)
        if s is None: return
        ys, xs, xx, yy = s
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        dx = xx - cx; dy = yy - cy; ux = dx * ca + dy * sa; uy = -dx * sa + dy * ca
        d = np.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
        self._blend(ys, xs, np.clip((1 - d) * min(rx, ry) + 0.5, 0, 1), color, alpha)

    def seg(self, p0, p1, w, color, alpha=1.0):
        p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0
        m = w / 2 + 2
        s = self._sl(min(p0[0], p1[0]) - m, min(p0[1], p1[1]) - m, max(p0[0], p1[0]) + m, max(p0[1], p1[1]) + m)
        if s is None: return
        ys, xs, xx, yy = s
        L2 = max(d @ d, 1e-6)
        t = np.clip(((xx - p0[0]) * d[0] + (yy - p0[1]) * d[1]) / L2, 0, 1)
        dist = np.sqrt((xx - (p0[0] + t * d[0])) ** 2 + (yy - (p0[1] + t * d[1])) ** 2)
        self._blend(ys, xs, np.clip(w / 2 + 0.5 - dist, 0, 1), color, alpha)

    def poly(self, pts, color, alpha=1.0):
        pts = np.array(pts, float); n = len(pts)
        s = self._sl(pts[:, 0].min() - 2, pts[:, 1].min() - 2, pts[:, 0].max() + 2, pts[:, 1].max() + 2)
        if s is None: return
        ys, xs, xx, yy = s
        inside = np.zeros(xx.shape, bool); mind = np.full(xx.shape, 1e9)
        for i in range(n):
            a = pts[i]; b = pts[(i + 1) % n]
            cond = ((a[1] > yy) != (b[1] > yy))
            xint = (b[0] - a[0]) * (yy - a[1]) / (b[1] - a[1] + 1e-9) + a[0]
            inside ^= cond & (xx < xint)
            d = b - a; L2 = max(d @ d, 1e-9)
            t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / L2, 0, 1)
            dist = np.sqrt((xx - (a[0] + t * d[0])) ** 2 + (yy - (a[1] + t * d[1])) ** 2)
            mind = np.minimum(mind, dist)
        sd = np.where(inside, -mind, mind)
        self._blend(ys, xs, np.clip(0.5 - sd, 0, 1), color, alpha)

    def line_poly(self, pts, w, color, alpha=1.0, wob=0, rng=None):
        for i in range(len(pts) - 1):
            a = np.array(pts[i], float); b = np.array(pts[i + 1], float)
            if wob and rng is not None: a = a + rng.normal(0, wob, 2); b = b + rng.normal(0, wob, 2)
            self.seg(a, b, w, color, alpha)

    def text(self, txt, h, x, y, color, weight=0.7, rot=0.0, anchor='l', alpha=1.0, jitter=None, track=0.55, slant=0.0):
        """Lettres en traits. h = hauteur des capitales en px ; (x, y) = haut de la ligne ; weight en unites de grille (0.5 feutre fin,
        1.0 pochoir gras). jitter = rng : chaque lettre bouge un peu (feutre). Retourne (largeur, hauteur)."""
        s = h / 5.0; W = text_width(txt, h, track)
        x0 = x - (W / 2 if anchor == 'c' else W if anchor == 'r' else 0)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        cx_, cy_ = x, y + h / 2
        pen = x0
        for ch in txt:
            g = GLYPHS.get(ch.upper())
            if g is None: pen += 2.0 * s; continue
            strokes, gw = g
            jr = jitter.normal(0, 2.5) if jitter is not None else 0.0
            jy = jitter.normal(0, 0.18) * s if jitter is not None else 0.0
            ga, gb = math.cos(math.radians(jr)), math.sin(math.radians(jr))
            for st in strokes:
                pp = []
                for (gx, gy) in st:
                    if jitter is not None: gx += jitter.normal(0, 0.05); gy += jitter.normal(0, 0.05)
                    lx = (gx - gw / 2) * s; ly = (gy - 2.5) * s
                    lx += slant * -ly * 0.0 + slant * (2.5 - gy) * s * 0.35
                    rx = lx * ga - ly * gb; ry = lx * gb + ly * ga
                    px = pen + gw / 2 * s + rx; py = y + 2.5 * s + ry + jy
                    qx = cx_ + (px - cx_) * ca - (py - cy_) * sa; qy = cy_ + (px - cx_) * sa + (py - cy_) * ca
                    pp.append((qx, qy))
                self.line_poly(pp, weight * s, color, alpha)
            pen += (gw + track) * s
        return W, h

    def texture(self, tex, alpha_mask=None):
        """Peint une texture (h,w,3) plus grande ou egale au canevas, sur tout le canevas."""
        th, tw = tex.shape[:2]
        sub = tex[:self.h, :self.w, :3]
        a = np.ones((self.h, self.w)) if alpha_mask is None else alpha_mask
        self.over(np.ones((self.h, self.w)) * a, (0, 0, 0), 0.0)
        for i in range(3):
            self.a[..., i] = np.where(a > 0, sub[..., i], self.a[..., i])
        self.a[..., 3] = np.maximum(self.a[..., 3], a)

def paper_bg(c, rng, hexcol, grime=0.5):
    base = hexc(hexcol); n = max(c.w, c.h)
    g = fbm(n, 4, 5, rng)[:c.h, :c.w]
    tex = np.ones((c.h, c.w, 3)) * base * (0.92 + 0.12 * g)[..., None]
    c.texture(tex)

# ---------------------------------------------------------------- feuilles, ecriture
def resize(a, f):
    """Reduit (f<1) par interpolation bilineaire sur canaux pre-multiplies."""
    h, w = a.shape[:2]; nw, nh = max(2, int(w * f)), max(2, int(h * f))
    pm = a.copy(); pm[..., :3] *= pm[..., 3:4]
    k = max(1, int(round(1 / f)))
    if k > 1:
        for ax in (0, 1): pm = (pm + np.roll(pm, 1, ax)) / 2
    ys = np.linspace(0, h - 1, nh); xs = np.linspace(0, w - 1, nw)
    y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int); y1 = np.minimum(y0 + 1, h - 1); x1 = np.minimum(x0 + 1, w - 1)
    fy = (ys - y0)[:, None, None]; fx = (xs - x0)[None, :, None]
    o = (pm[y0][:, x0] * (1 - fx) + pm[y0][:, x1] * fx) * (1 - fy) + (pm[y1][:, x0] * (1 - fx) + pm[y1][:, x1] * fx) * fy
    al = np.maximum(o[..., 3:4], 1e-6); o[..., :3] = o[..., :3] / al
    return o

def pack(items, W, H, pad=3):
    """Rangement guillotine (meilleur ajustement du plus petit cote), grands elements d'abord."""
    free = [(0, 0, W, H)]; pos = {}
    for name, w, h in sorted(items, key=lambda it: (-max(it[1], it[2]), -(it[1] * it[2]))):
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

def save_png(path, arr):
    import bpy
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
