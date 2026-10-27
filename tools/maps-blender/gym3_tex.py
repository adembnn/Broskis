"""Textures du gymnase de Millbrook (chapitre 1, #13), style cartoon « B2 » (palette de la piscine D3) : aplats, 2 a 3 tons nets, encre epaisse, AUCUN bruit ni grain ni saleté realiste.
Lancer : blender -b --factory-startup --python gym3_tex.py      puis (python systeme) python gym3_audit.py
Sort dans tools/maps-blender/gym3-tex/ :
  terrain.png (1024, 7 cases de 256 px = 1 m : 3 parquets, 3 murs peints, toile du ring)
  props.png   (1024, 9 cases de 256 px : acier, creme, vert, marine, bois, caoutchouc, carton, jaune, peau ; chaque case = un ton de base + un eclat en haut + une ombre en bas)
  decals.png  (1024, bannieres, affiches, panneaux, tableau, signes, confettis, avec alpha)
  layout.json (position de chaque case / decalque, lu par gym3.py ; liste des supports de texte)
16 familles de surfaces (7 + 9) hors decalques. Palette B2 : encre #1B1735, creme, sable, moutarde, jaune, bleu, bleu clair, marine, turquoise, vert, corail en petits accents.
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
def newc(w, h, col=None):
    c = Canvas(w, h)
    if col is not None: c.a[..., :3] = col; c.a[..., 3] = 1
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

# ================================================================ terrain (cases de 256 px = 1 m)
def parquet_cell(n, v):
    """Parquet cartoon : 2 rangs de grandes lattes (0,5 m), 2 tons de sable, joints d'un ton plus fonce (jamais de l'encre : le sol de combat reste calme)."""
    c = newc(n, n, C('#F8E3A8'))
    A, B, J = C('#F8E3A8'), C('#F0CE80'), C('#D9A94E')
    rows = 2; rh = n // rows
    offs = {'a': (60, 90), 'b': (96, 40), 'c': (190, 70)}[v]
    for r in range(rows):
        y0 = r * rh
        cuts = sorted([offs[r], (offs[r] + n // 2) % n])
        segs = [(cuts[0], cuts[1]), (cuts[1], cuts[0] + n)]
        for k, (xa, xb) in enumerate(segs):
            col = A if (k + r + (v == 'c')) % 2 == 0 else B
            for sh in (0, -n): c.rect(xa + sh, y0, xb + sh, y0 + rh, col, r=0)
        for xc in cuts: c.rect(xc - 3, y0, xc + 3, y0 + rh, J, r=0)
        c.rect(0, y0, n, y0 + 6, J, r=0)
    return c.a[..., :3]

def brick_cell(n, base1, base2, mortar):
    """Briques peintes en gros : 3 rangs au metre, 2 briques par metre, contour d'encre de 4 px, joints d'un ton clair."""
    c = newc(n, n, mortar); rows = 3; rh = n // rows; bw = n // 2
    for r in range(rows):
        off = (r % 2) * (bw // 2)
        for k in range(-1, 3):
            x0 = k * bw + off; col = base1 if (k + r) % 2 == 0 else base2
            orect(c, x0 + 5, r * rh + 5, x0 + bw - 5, (r + 1) * rh - 5, col, r=8, ink=4)
    return c.a[..., :3]

def canvas_cell(n):
    """Toile du ring : laizes de 12,5 cm en deux tons de creme (un seul sens, pas de quadrillage)."""
    c = newc(n, n, C('#FFEFC0')); S = n // 8
    for k in range(0, 8, 2): c.rect(0, k * S, n, (k + 1) * S, C('#FFE08A'), r=0)
    return c.a[..., :3]

TERRAIN = ['parquet_a', 'parquet_b', 'parquet_c', 'brick', 'brick_green', 'block', 'canvas']

def make_terrain(n):
    return {'parquet_a': parquet_cell(n, 'a'), 'parquet_b': parquet_cell(n, 'b'), 'parquet_c': parquet_cell(n, 'c'),
            'brick': brick_cell(n, C('#F4C45C'), C('#F0B040'), CREAM), 'brick_green': brick_cell(n, C('#52B848'), C('#46A63F'), CREAM),
            'block': brick_cell(n, C('#5AA8EA'), C('#74B8F0'), CREAM), 'canvas': canvas_cell(n)}

# ================================================================ accessoires : un ton de base, un eclat en haut, une ombre en bas
def prop_flat(n, base, hi, lo):
    c = newc(n, n); bands(c, 0, 0, n, n, C(base), C(hi), C(lo)); return c.a[..., :3]

def wood_cell(n):
    """Planches de gradins : 3 grandes planches moutarde (2 tons), joints d'encre de 5 px."""
    c = newc(n, n, C('#F2B01E')); ph = n // 3 + 1
    for k in range(3):
        c.rect(0, k * ph, n, min(n, (k + 1) * ph), C('#F7C75A') if k % 2 == 0 else C('#F2B01E'), r=0)
        c.rect(0, k * ph - 3, n, k * ph + 3, INK, r=0)
    return c.a[..., :3]

def rubber_cell(n):
    """Caoutchouc et encre : bleu, eclat clair en haut, et en bas une BANDE D'ENCRE de 22 % : les contours des objets lisent cette bande (meme materiau, un seul appel de dessin)."""
    c = newc(n, n); c.rect(0, 0, n, n, C('#394B9C'), r=0); c.rect(0, 0, n, n * 0.27, C('#5E75CC'), r=0); c.rect(0, n * 0.78, n, n, INK, r=0)
    return c.a[..., :3]

PROPS = ['steel', 'cream', 'green', 'navy', 'wood', 'rubber', 'cardboard', 'yellow', 'skin']

def make_props(n):
    return {'steel': prop_flat(n, '#BFE6E3', '#E6F7F5', '#8FC9C8'), 'cream': prop_flat(n, '#FBF1D0', '#FFFAEA', '#EEDDA8'),
            'green': prop_flat(n, '#52B848', '#7BD16A', '#3A9440'), 'navy': prop_flat(n, '#243E8F', '#3A5CC0', '#1A2C6E'),
            'wood': wood_cell(n), 'rubber': rubber_cell(n),
            'cardboard': prop_flat(n, '#F3E0A8', '#FFF0C4', '#E6C77E'), 'yellow': prop_flat(n, '#FFC93C', '#FFE08A', '#E8A81E'),
            'skin': prop_flat(n, '#F8CFA4', '#FFE3C4', '#E6AE7C')}

# ================================================================ decalques (alpha, contour d'encre >= 4 px)
def d_skirt(w=512, h=112):
    TEXTS.append('skirt')
    c = newc(w, h, CREAM)                                       # bord de papier creme tout autour, scotche aux coins
    orect(c, 8, 8, w - 8, h - 8, NAVY, r=4, ink=4)
    printed(c, 'CRANKSHAFT WRESTLING', 33, w / 2, 19, CREAM, INK, weight=1.0, rot=-1.5)
    x0 = w / 2 - text_width('SINCE 1937', 24, 0.5) / 2
    c.text('SINCE 19', 24, x0 + 3, 69, INK, weight=1.2, anchor='l', track=0.5); w1, _ = c.text('SINCE 19', 24, x0, 66, YEL, weight=1.2, anchor='l', track=0.5)
    px = x0 + w1 + 1
    c.rect(px - 2, 62, px + 17, 92, NAVY, r=1); c.text('3', 24, px + 8, 67, YEL, weight=1.3, anchor='c', track=0.4); c.text('7', 24, px + 22, 66, YEL, weight=1.2, anchor='l', track=0.5)
    for (tx, ty) in ((12, 8), (w - 12, 8), (12, h - 8), (w - 12, h - 8)): tape(c, tx, ty)
    return c.a

def d_scoreboard(w=320, h=130):
    TEXTS.append('scoreboard')
    c = newc(w, h); orect(c, 0, 0, w, h, C('#2B3A9E'), r=8, ink=5)
    c.text('HOME', 20, w * 0.25, 19, CREAM, weight=1.4, anchor='c', track=1.0); c.text('GUEST', 20, w * 0.75, 19, CREAM, weight=1.4, anchor='c', track=1.0)
    for x in (0.19, 0.31, 0.69): c.text('0', 56, w * x, 48, YEL, weight=1.6, anchor='c')
    c.text('0', 56, w * 0.81, 48, C('#6F7DC8'), weight=1.6, anchor='c')       # une ampoule grillee
    c.disk(w * 0.5, 72, 7, 7, YEL); c.disk(w * 0.5, 94, 7, 7, YEL)
    return c.a

def nigel_face(c, cx, cy, s=1.0):
    odisk(c, cx, cy + 62 * s, 70 * s, 58 * s, BLUE)                       # veston
    opoly(c, [(cx - 20 * s, cy + 36 * s), (cx, cy + 88 * s), (cx + 20 * s, cy + 36 * s)], WHITE, ink=3)
    opoly(c, [(cx - 7 * s, cy + 46 * s), (cx + 7 * s, cy + 46 * s), (cx + 9 * s, cy + 96 * s), (cx, cy + 108 * s), (cx - 9 * s, cy + 96 * s)], YEL, ink=3)
    odisk(c, cx, cy, 50 * s, 54 * s, C('#F8CFA4'))
    opoly(c, [(cx - 46 * s, cy - 30 * s), (cx - 30 * s, cy - 78 * s), (cx - 12 * s, cy - 44 * s), (cx, cy - 86 * s), (cx + 14 * s, cy - 44 * s), (cx + 32 * s, cy - 78 * s), (cx + 46 * s, cy - 30 * s), (cx + 20 * s, cy - 52 * s), (cx - 20 * s, cy - 52 * s)], INK, ink=3)
    odisk(c, cx - 18 * s, cy - 6 * s, 9 * s, 12 * s, WHITE, ink=3); odisk(c, cx + 18 * s, cy - 6 * s, 9 * s, 12 * s, WHITE, ink=3)
    c.disk(cx - 16 * s, cy - 4 * s, 4 * s, 5 * s, INK); c.disk(cx + 20 * s, cy - 4 * s, 4 * s, 5 * s, INK)
    c.poly([(cx - 52 * s, cy + 16 * s), (cx - 26 * s, cy + 6 * s), (cx, cy + 18 * s), (cx + 26 * s, cy + 6 * s), (cx + 54 * s, cy + 16 * s), (cx + 36 * s, cy + 38 * s), (cx, cy + 28 * s), (cx - 36 * s, cy + 38 * s)], INK)
    c.disk(cx, cy + 42 * s, 15 * s, 9 * s, C('#8A3A2E'))

def d_poster(w=220, h=320):
    TEXTS.append('poster_nigel')
    c = newc(w, h); orect(c, 0, 0, w, h, C('#FFF0C4'), r=4, ink=5)
    c.text('TUESDAY', 36, w / 2, 14, BLUE, weight=0.85, anchor='c', rot=-2.5, track=0.6); c.text('NIGHT', 24, w / 2, 56, INK, weight=1.2, anchor='c', rot=2.0, track=0.8)
    nigel_face(c, w / 2, 168, 0.78)
    c.seg((w / 2 + 40, 218), (w / 2 + 76, 180), 6, INK); odisk(c, w / 2 + 80, 176, 10, 10, C('#BFE6E3'), ink=3)
    c.text('MILLBROOK GYM', 18, w / 2, 262, INK, weight=1.5, anchor='c', track=0.8); c.text('BYO CHAIR', 17, w / 2, 290, CORAL, weight=1.6, anchor='c', rot=-2, track=0.8)
    for (tx, ty) in ((16, 12), (w - 16, 12), (16, h - 12), (w - 16, h - 12)): tape(c, tx, ty)
    return c.a

def d_soldout(w=270, h=180):
    TEXTS.append('soldout')
    c = newc(w, h); orect(c, 0, 0, w, h, WHITE, r=6, ink=5)
    c.text('TONIGHT', 22, w / 2, 16, BLUE, weight=1.2, anchor='c', track=0.8); c.text('SOLD OUT', 40, w / 2, 48, CORAL, weight=0.85, anchor='c', track=0.7); c.text('14/14', 30, w / 2, 108, BLUE, weight=1.0, anchor='c', track=0.8)
    c.seg((w / 2 - 70, 98), (w / 2 + 74, 96), 4, CORAL)
    return c.a

def emblem(c, kind, cx, cy, s, col):
    """Emblemes de bannieres : gros aplats a contour d'encre (aucun detail de moins de 12 px)."""
    if kind == 'knight':                     # couronne
        opoly(c, [(cx - 30 * s, cy + 20 * s), (cx - 30 * s, cy - 18 * s), (cx - 14 * s, cy - 2 * s), (cx, cy - 22 * s), (cx + 14 * s, cy - 2 * s), (cx + 30 * s, cy - 18 * s), (cx + 30 * s, cy + 20 * s)], col, ink=3)
    elif kind == 'ball':
        odisk(c, cx, cy, 26 * s, 26 * s, col, ink=3); c.seg((cx - 26 * s, cy), (cx + 26 * s, cy), 5, INK); c.seg((cx, cy - 26 * s), (cx, cy + 26 * s), 5, INK)
    elif kind == 'star': ostar(c, cx, cy, 34 * s, col, ink=3)
    else:                                    # coupe
        opoly(c, [(cx - 24 * s, cy - 24 * s), (cx + 24 * s, cy - 24 * s), (cx + 16 * s, cy + 8 * s), (cx - 16 * s, cy + 8 * s)], col, ink=3)
        c.rect(cx - 8 * s, cy + 8 * s, cx + 8 * s, cy + 24 * s, col, r=0); orect(c, cx - 22 * s, cy + 22 * s, cx + 22 * s, cy + 36 * s, col, r=2, ink=3)

def d_banner(kind, w=110, h=200):
    bg = {'champs': '#52B848', 'b': '#FBF1D0', 'c': '#FFC93C', 'd': '#5AA8EA', 'e': '#1E64D8'}[kind]
    fg = {'champs': '#FFC93C', 'b': '#1E64D8', 'c': '#1E64D8', 'd': '#FBF1D0', 'e': '#FFC93C'}[kind]
    c = newc(w, h); orect(c, 0, 0, w, h, C(bg), r=3, ink=5)
    if kind == 'champs':
        TEXTS.append('banner_champs')
        c.text('STATE', 17, w / 2, 14, C(fg), weight=1.55, anchor='c', track=0.8); c.text('CHAMPS', 17, w / 2, 36, C(fg), weight=1.55, anchor='c', track=0.7)
        emblem(c, 'cup', w / 2, 92, 1.3, C(fg)); c.text('1994', 22, w / 2, 148, C(fg), weight=1.45, anchor='c')
    else:
        emblem(c, {'b': 'knight', 'c': 'star', 'd': 'ball', 'e': 'cup'}[kind], w / 2, 80, 1.5, C(fg))
        c.rect(18, 140, w - 18, 152, C(fg), r=0); c.rect(18, 164, w - 18, 176, C(fg), r=0)
    return c.a

def d_muskrat(w=280, h=210):
    c = newc(w, h); orect(c, 0, 0, w, h, CREAM, r=5, ink=5)
    cx, cy = w / 2, h / 2 + 8; br = C('#8A5A3A'); br2 = C('#B07A4E')
    odisk(c, cx, cy, 86, 86, TEAL)
    c.seg((cx + 38, cy + 56), (cx + 96, cy + 40), 14, INK); c.seg((cx + 38, cy + 56), (cx + 96, cy + 40), 8, br)
    odisk(c, cx, cy + 34, 44, 40, br)
    for sg in (-1, 1):
        c.seg((cx + sg * 30, cy + 8), (cx + sg * 62, cy - 26), 26, INK); c.seg((cx + sg * 30, cy + 8), (cx + sg * 62, cy - 26), 18, br)
        odisk(c, cx + sg * 66, cy - 32, 13, 13, br2); odisk(c, cx + sg * 24, cy - 50, 12, 12, br)
    odisk(c, cx, cy - 22, 36, 33, br); odisk(c, cx, cy - 8, 20, 15, br2); c.disk(cx, cy - 15, 6, 4, INK)
    c.rect(cx - 8, cy - 4, cx - 1, cy + 9, WHITE, r=1); c.rect(cx + 1, cy - 4, cx + 8, cy + 9, WHITE, r=1)
    for sg in (-1, 1): odisk(c, cx + sg * 14, cy - 26, 6, 7, WHITE, ink=2); c.disk(cx + sg * 14 + sg, cy - 25, 2.6, 3, INK)
    c.line_poly([(cx - 24, cy - 36), (cx - 6, cy - 32)], 5, INK); c.line_poly([(cx + 6, cy - 32), (cx + 24, cy - 36)], 5, INK)
    return c.a

def d_fanface(kind, w=150, h=230):
    """Fan en carton : couleurs pastel, desaturees de plus de 40 % par rapport aux combattants (heros S 94 %)."""
    c = newc(w, h); orect(c, 0, 0, w, h, C('#F3E6C6'), r=6, ink=5); cx = w / 2
    shirt = [C('#9DB4DE'), C('#A5CFA0'), C('#E2CD98')][kind]; skin = [C('#F3D8C0'), C('#E8C4A6'), C('#F6E0CC')][kind]
    opoly(c, [(14, 226), (16, 152), (cx - 24, 140), (cx + 24, 140), (w - 16, 152), (w - 14, 226)], shirt, ink=4)
    odisk(c, cx, 84, 50, 54, skin)
    if kind == 0:
        for sg in (-1, 1): odisk(c, cx + sg * 18, 78, 9, 11, WHITE, ink=3); c.disk(cx + sg * 18 + 2, 80, 4, 5, INK)
        c.disk(cx, 112, 14, 10, INK); opoly(c, [(cx - 52, 62), (cx - 40, 30), (cx, 22), (cx + 40, 30), (cx + 52, 62), (cx + 30, 48), (cx - 30, 48)], C('#8A7468'), ink=4)
    elif kind == 1:
        for sg in (-1, 1): c.disk(cx + sg * 18, 78, 8, 8, INK)
        c.line_poly([(cx - 22, 108), (cx, 120), (cx + 22, 108)], 5, INK); opoly(c, [(cx - 54, 58), (cx, 22), (cx + 54, 58), (cx + 30, 46), (cx - 30, 46)], C('#7FB8A0'), ink=4)
    else:
        for sg in (-1, 1): c.disk(cx + sg * 18, 78, 9, 9, INK)
        c.disk(cx, 112, 18, 12, INK); c.disk(cx, 107, 18, 8, skin); opoly(c, [(cx - 52, 72), (cx - 50, 40), (cx, 28), (cx + 50, 40), (cx + 52, 72), (cx + 40, 52), (cx - 40, 52)], C('#B09A7E'), ink=4)
    return c.a

def d_fansign(w=170, h=110):
    TEXTS.append('fansign_brosky')
    c = newc(w, h); orect(c, 0, 0, w, h, C('#FFF0C4'), r=4, ink=5)
    c.text('BROSKY', 28, w / 2, 14, BLUE, weight=1.0, anchor='c', rot=-2, track=0.7); c.text('#1', 34, w / 2, 56, INK, weight=0.95, anchor='c', rot=2)
    return c.a

def d_curtain(w=128, h=384):
    """Rideau turquoise : 4 plis de 32 px en 2 tons (une seule teinte), frange doree separee par un trait d'encre."""
    c = newc(w, h, C('#1FB5C9')); bw = 32
    for k in range(w // bw): c.rect(k * bw, 0, (k + 1) * bw, h, C('#1FB5C9') if k % 2 == 0 else C('#0E7C95'), r=0)
    c.rect(0, h - 32, w, h, YEL, r=0); c.rect(0, h - 40, w, h - 32, INK, r=0)
    return c.a

def d_valance(w=400, h=64):
    TEXTS.append('valance')
    c = newc(w, h); orect(c, 0, 0, w, h, GREEN, r=4, ink=5)
    printed(c, 'OLIVER!', 30, w * 0.25, 14, CREAM, INK, weight=1.0, rot=2.0, track=0.7)
    c.text('TOMORROW 7PM', 18, w * 0.745, 20, YEL, weight=1.75, anchor='c', track=0.6)
    c.seg((w * 0.56, 48), (w * 0.9, 47), 4, YEL)
    return c.a

def d_hazard(w=512, h=32):
    """Bande de securite : blocs jaune / encre / moutarde / encre de 24 px (hachures droites, pas de diagonale crenelee)."""
    c = newc(w, h, YEL)
    for k in range(w // 24 + 1):
        x = k * 24
        if k % 4 == 1 or k % 4 == 3: c.rect(x, 0, x + 24, h, INK, r=0)
        elif k % 4 == 2: c.rect(x, 0, x + 24, h, MUST, r=0)
    return c.a

def d_confetti(kind, n=96):
    """Autocollants du sol (a la place des traces de semelles) : etoile, pastille, losange, vague ; contour d'encre, teintes douces, 2 tons."""
    c = newc(n, n)
    if kind == 0: ostar(c, n / 2, n / 2, 42, C('#FFD166')); c.disk(n / 2, n / 2, 11, 11, C('#FFF0C4'))
    elif kind == 1: odisk(c, n / 2, n / 2, 36, 36, C('#8FE0E8')); odisk(c, n / 2, n / 2, 16, 16, WHITE, ink=4)
    elif kind == 2: opoly(c, [(n / 2, 6), (n - 8, n / 2), (n / 2, n - 6), (8, n / 2)], C('#BEE9A6')); opoly(c, [(n / 2, 30), (n - 32, n / 2), (n / 2, n - 30), (32, n / 2)], C('#E8F6DC'), ink=3)
    else:
        pts = [(10, 62), (30, 28), (48, 64), (66, 28), (86, 62)]
        orect(c, 8, 28, n - 8, n - 28, C('#5AA8EA'), r=14, ink=5); c.rect(22, 40, n - 22, 56, WHITE, r=0)
    return c.a

def d_tape(i, n=64):
    """Marque de repetition : une croix de scotch (bras droits de 14 px) avec un carre blanc au centre."""
    c = newc(n, n); col = BLUEL if i == 0 else CREAM
    c.rect(4, 20, n - 4, n - 20, INK, r=0); c.rect(20, 4, n - 20, n - 4, INK, r=0)
    c.rect(10, 25, n - 10, n - 25, col, r=0); c.rect(25, 10, n - 25, n - 10, col, r=0); c.rect(24, 24, n - 24, n - 24, WHITE, r=0)
    return c.a

def d_paint_key(n=128):
    """Raquette peinte : turquoise clair en larges bandes de 2 tons."""
    c = newc(n, n, C('#8FE0E8'))
    for k in range(0, 4, 2): c.rect(0, k * 32, n, k * 32 + 32, C('#5FC9D8'), r=0)
    return c.a

def d_line(w=256, h=24, core='#FFFFFF', edge='#FFE9A8'):
    c = newc(w, h, C(edge)); c.rect(0, 6, w, h - 6, C(core), r=0); return c.a

def d_exit(w=96, h=64):
    c = newc(w, h); orect(c, 0, 0, w, h, GREEN, r=5, ink=4)
    cx, cy = 56, 32; odisk(c, cx + 2, cy - 17, 6, 6, WHITE, ink=2)
    c.seg((cx + 1, cy - 8), (cx - 3, cy + 5), 8, WHITE); c.seg((cx - 3, cy + 5), (cx + 7, cy + 18), 6, WHITE); c.seg((cx - 3, cy + 5), (cx - 14, cy + 15), 6, WHITE)
    c.seg((cx + 1, cy - 6), (cx + 13, cy - 2), 5, WHITE); c.seg((cx + 1, cy - 6), (cx - 11, cy), 5, WHITE)
    c.rect(10, 28, 28, 36, WHITE, r=0); c.poly([(26, 20), (40, 32), (26, 44)], WHITE)
    return c.a

def d_soda_note(w=170, h=96):
    TEXTS.append('soda_note')
    c = newc(w, h); orect(c, 0, 0, w, h, WHITE, r=3, ink=4)
    c.text('OUT OF ORDER', 18, w / 2, 14, CORAL, weight=1.5, anchor='c', rot=-1.5, track=0.75); c.text('EXCEPT GRAPE', 16, w / 2, 52, INK, weight=1.9, anchor='c', rot=1.5, track=0.6)
    tape(c, w / 2, 4)
    return c.a

def d_soda_front(w=140, h=260):
    c = newc(w, h); orect(c, 0, 0, w, h, CREAM, r=6, ink=5); orect(c, 10, 14, w - 10, 150, C('#2B3A9E'), r=4, ink=4)
    cols = [C('#8FE0E8'), C('#BEE9A6'), C('#FFD166')]
    for r in range(2):
        for k in range(3):
            x = 20 + k * 36; y = 24 + r * 60; orect(c, x, y, x + 30, y + 50, cols[(k + r) % 3], r=3, ink=3)
    orect(c, 18, 166, w - 18, 216, C('#BFE6E3'), r=4, ink=4); c.rect(28, 176, w - 28, 206, INK, r=2)
    odisk(c, w - 34, 240, 12, 12, YEL, ink=3)
    return c.a

def d_cards(n=128):
    c = newc(n, n, C('#F2B01E')); pal = [GREEN, BLUEL, YELL]
    for r in range(2):
        for k in range(3):
            x = 6 + k * 40; y = 10 + r * 56; orect(c, x, y, x + 36, y + 48, pal[(r * 3 + k) % 3], r=3, ink=4); odisk(c, x + 18, y + 22, 9, 9, C('#F8CFA4'), ink=3)
    return c.a

def d_crate_sign(n=128):
    c = newc(n, n); orect(c, 8, 8, n - 8, n - 8, CREAM, r=6, ink=5)
    odisk(c, 64, 50, 24, 22, C('#BFE6E3')); c.line_poly([(44, 42), (60, 54), (52, 68), (70, 76)], 6, INK)
    opoly(c, [(64, 104), (50, 88), (58, 88), (58, 76), (70, 76), (70, 88), (78, 88)], INK, ink=2)
    return c.a

def d_window(w=248, h=192):
    """Vue de nuit : ciel bleu clair, 3 immeubles bleus a grosses fenetres jaunes, 4 vitres cernees d'encre epaisse."""
    c = newc(w, h, C('#5AA8EA'))
    for (x0, bw, bh) in ((12, 96, 104), (140, 48, 80), (196, 42, 128)):
        c.rect(x0, h - bh, x0 + bw, h, C('#1E64D8'), r=0)
        for wx in range(x0 + 12, x0 + bw - 24, 36):
            for wy in range(int(h - bh + 16), h - 40, 44): c.rect(wx, wy, wx + 24, wy + 26, YEL, r=0)
    c.rect(w / 2 - 8, 0, w / 2 + 8, h, INK, r=0); c.rect(0, h / 2 - 8, w, h / 2 + 8, INK, r=0)
    c.rect(0, 0, w, 12, INK, r=0); c.rect(0, h - 12, w, h, INK, r=0); c.rect(0, 0, 12, h, INK, r=0); c.rect(w - 12, 0, w, h, INK, r=0)
    return c.a

DECALS = [('sign_skirt', d_skirt), ('scoreboard', d_scoreboard), ('poster_nigel', d_poster), ('board_soldout', d_soldout),
          ('banner_champs', lambda: d_banner('champs')), ('banner_b', lambda: d_banner('b')), ('banner_c', lambda: d_banner('c')),
          ('banner_d', lambda: d_banner('d')), ('banner_e', lambda: d_banner('e')), ('muskrat', d_muskrat),
          ('fan_a', lambda: d_fanface(0)), ('fan_b', lambda: d_fanface(1)), ('fan_c', lambda: d_fanface(2)),
          ('fansign_brosky', d_fansign), ('curtain', d_curtain), ('valance', d_valance), ('hazard', d_hazard),
          ('scuff_a', lambda: d_confetti(0)), ('scuff_b', lambda: d_confetti(1)), ('scuff_c', lambda: d_confetti(2)), ('scuff_d', lambda: d_confetti(3)),
          ('tape_a', lambda: d_tape(0)), ('tape_b', lambda: d_tape(1)), ('paint_key', d_paint_key), ('line_cream', d_line), ('line_gold', lambda: d_line(core='#FFC93C', edge='#F2B01E')),
          ('exit', d_exit), ('soda_note', d_soda_note), ('soda_front', d_soda_front), ('cards', d_cards), ('crate_sign', d_crate_sign), ('window_night', d_window)]

SCALE = {}

def main():
    layout = {'terrain': {}, 'props': {}, 'decals': {}, 'city': {}, 'text': []}
    cell = 256
    terr = make_terrain(cell); save_png(os.path.join(OUT, 'terrain.png'), build_sheet(terr, TERRAIN))
    for i, k in enumerate(TERRAIN): layout['terrain'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    props = make_props(cell); save_png(os.path.join(OUT, 'props.png'), build_sheet(props, PROPS))
    for i, k in enumerate(PROPS): layout['props'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    rx, ry_ = layout['props']['rubber'][:2]; layout['props']['ink'] = [rx + 8, ry_ + int(cell * 0.84), cell - 16, int(cell * 0.12)]      # sous-zone d'encre de la case 'rubber' (meme image, pas une famille de plus)
    arrs = {}
    for name, fn in DECALS:
        arrs[name] = fn()
        if name in SCALE: arrs[name] = resize(arrs[name], SCALE[name])
    pos = pack([(k, a.shape[1], a.shape[0]) for k, a in arrs.items()], 1024, 1024, pad=3)
    sheet = np.zeros((1024, 1024, 4))
    for k, (x, y, w, h) in pos.items():
        sheet[y:y + h, x:x + w] = arrs[k]; layout['decals'][k] = [x, y, w, h]
    save_png(os.path.join(OUT, 'decals.png'), sheet)
    layout['text'] = list(TEXTS)
    with open(os.path.join(OUT, 'layout.json'), 'w') as f: json.dump(layout, f, indent=1)
    print('gym3_tex: ok', {k: len(v) for k, v in layout.items()}, 'texts', TEXTS)

main()
