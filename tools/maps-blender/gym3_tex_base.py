"""Textures du gymnase de Millbrook (chapitre 1, #13) : outils communs aux trois feuilles (rustine sans anti-crenelage, palette, canevas surechantillonne, formes a contour d'encre, lettrage imprime).
Style cartoon « B2 » (palette de la piscine D3) : aplats, 2 a 3 tons nets, encre epaisse, AUCUN bruit ni grain ni salete realiste. Palette B2 : encre #1B1735, creme, sable, moutarde, jaune, bleu, bleu clair, marine, turquoise, vert, corail en petits accents.
Le rouge-orange (heros vermillon #AF430B) n'existe que sur le heros : le decor n'y entre pas.
Lettres : police de traits dessinee dans tex_lib.py (aucune police du systeme), traits >= 5 px pour rester lisibles apres l'audit.
"""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from tex_lib import Canvas, hexc, text_width, pack, save_png, build_sheet, resize

OUT = os.path.join(HERE, 'gym3-tex'); os.makedirs(OUT, exist_ok=True)

# aucun anti-crenelage : chaque forme est un aplat a bord franc (les franges de pixels intermediaires seraient du bruit fin pour l'audit)
_blend0 = Canvas._blend
def _hard(self, ys, xs, cov, color, alpha=1.0):
    return _blend0(self, ys, xs, (np.clip(cov, 0, 1) > 0.5).astype(float), color, alpha)
Canvas._blend = _hard
INK = hexc('#1B1735'); CREAM = hexc('#FBF1D0'); WHITE = hexc('#FFFFFF'); SAND = hexc('#EDC36E'); MUST = hexc('#F2B01E'); YEL = hexc('#FFC93C'); YELL = hexc('#FFD166')
BLUE = hexc('#1E64D8'); BLUEL = hexc('#5AA8EA'); NAVY = hexc('#1B2A6B'); TEAL = hexc('#1FB5C9'); TEALL = hexc('#8FE0E8'); TEALD = hexc('#0E7C95')
GREEN = hexc('#52B848'); GREEND = hexc('#3A9440'); CORAL = hexc('#FF6F5B')
def C(h): return hexc(h)

# ================================================================ outils : formes a contour d'encre
PAD = 10     # marge entre les decalques de l'atlas (>= 8 px : pas de debordement a la reduction de mipmaps)
K = 4        # facteur de suréchantillonnage
PW = float(os.environ.get('GYM_PW', '3.0'))     # affutage des poids a la reduction

class SC:
    """Canevas suréchantillonné : memes appels que Canvas (coordonnees en pixels de sortie), dessin a K fois la resolution (bord franc), reduction par moyenne a la lecture de .a."""
    def __init__(s, w, h): s.w, s.h = w, h; s.c = Canvas(w * K, h * K)
    def fill(s, col): s.c.a[..., :3] = col; s.c.a[..., 3] = 1
    def rect(s, x0, y0, x1, y1, col, r=0, alpha=1.0, soft=1.0): s.c.rect(x0 * K, y0 * K, x1 * K, y1 * K, col, r=r * K, alpha=alpha)
    def disk(s, cx, cy, rx, ry, col, alpha=1.0, rot=0.0): s.c.disk(cx * K, cy * K, rx * K, ry * K, col, alpha, rot)
    def seg(s, p0, p1, w, col, alpha=1.0): s.c.seg((p0[0] * K, p0[1] * K), (p1[0] * K, p1[1] * K), w * K, col, alpha)
    def poly(s, pts, col, alpha=1.0): s.c.poly([(x * K, y * K) for x, y in pts], col, alpha)
    def line_poly(s, pts, w, col, alpha=1.0, wob=0, rng=None): s.c.line_poly([(x * K, y * K) for x, y in pts], w * K, col, alpha)
    def text(s, txt, h, x, y, col, **kw):
        W, H = s.c.text(txt, h * K, x * K, y * K, col, **kw); return W / K, H / K
    @property
    def a(s):
        """Reduction K x K : chaque pixel de sortie melange les couleurs PLATES presentes dans son bloc (aucune couleur intermediaire inventee), avec des poids affutes (puissance PW) :
        bord lisse sur 1 pixel environ, sans escalier, et sans frange de teintes parasites."""
        A = s.c.a; H, W = A.shape[:2]
        key = np.where(A[..., 3] > 0.5, (np.round(A[..., 0] * 255).astype(np.int64) << 16) | (np.round(A[..., 1] * 255).astype(np.int64) << 8) | np.round(A[..., 2] * 255).astype(np.int64), -1)
        uk, inv = np.unique(key.ravel(), return_inverse=True); inv = inv.reshape(H, W)
        fr = np.stack([(inv == i).reshape(s.h, K, s.w, K).mean((1, 3)) for i in range(len(uk))], axis=-1) ** PW
        fr = fr / np.maximum(fr.sum(-1, keepdims=True), 1e-9)
        cols = np.array([[0, 0, 0] if k < 0 else [(k >> 16) & 255, (k >> 8) & 255, k & 255] for k in uk], np.float64) / 255; op = np.array([0.0 if k < 0 else 1.0 for k in uk])
        al = (fr * op).sum(-1); rgb = (fr[..., :, None] * (cols * op[:, None])[None, None]).sum(-2) / np.maximum(al[..., None], 1e-9)
        return np.concatenate([rgb, al[..., None]], axis=2)

def newc(w, h, col=None):
    c = SC(w, h)
    if col is not None: c.fill(col)
    return c

def orect(c, x0, y0, x1, y1, col, r=6, ink=4):
    c.rect(x0, y0, x1, y1, INK, r=r); c.rect(x0 + ink, y0 + ink, x1 - ink, y1 - ink, col, r=max(0, r - 2))

def odisk(c, cx, cy, rx, ry, col, ink=4):
    c.disk(cx, cy, rx + ink, ry + ink, INK); c.disk(cx, cy, rx, ry, col)

def opoly(c, pts, col, ink=4):
    c.poly(pts, col)
    for i in range(len(pts)): c.seg(pts[i], pts[(i + 1) % len(pts)], ink, INK)

def star_pts(cx, cy, ro, ri, rot=-math.pi / 2):
    return [(cx + (ro if i % 2 == 0 else ri) * math.cos(rot + i * math.pi / 5), cy + (ro if i % 2 == 0 else ri) * math.sin(rot + i * math.pi / 5)) for i in range(10)]

def ostar(c, cx, cy, ro, col, ink=4):
    pts = star_pts(cx, cy, ro, ro * 0.45)
    for i in range(10):                                # etoile non convexe : triangles depuis le centre
        c.poly([(cx, cy), pts[i], pts[(i + 1) % 10]], col)
    for i in range(10): c.seg(pts[i], pts[(i + 1) % 10], ink, INK)

def bands(c, x0, y0, x1, y1, base, hi, lo, hi_h=0.27, lo_h=0.22):
    """Case d'objet : ton de base, eclat en haut, ombre en bas (3 tons nets, aucun bruit)."""
    h = y1 - y0
    c.rect(x0, y0, x1, y1, base, r=0); c.rect(x0, y0, x1, y0 + h * hi_h, hi, r=0); c.rect(x0, y1 - h * lo_h, x1, y1, lo, r=0)

def printed(c, txt, h, x, y, col, ink2, weight=1.1, anchor='c', rot=0.0, track=0.5):
    """Lettrage imprime a l'imprimerie de Nigel : 2e encre decalee de 3 px, legere inclinaison."""
    c.text(txt, h, x + 3, y + 3, ink2, weight=weight, anchor=anchor, rot=rot, track=track)
    return c.text(txt, h, x, y, col, weight=weight, anchor=anchor, rot=rot, track=track)

def tape(c, x, y):
    c.rect(x - 18, y - 6, x + 18, y + 6, C('#FFE9A8'), r=2)

TEXTS = []      # supports de texte lisibles (compte controle par gym3.py / gym3_audit.py : 8 au plus)
