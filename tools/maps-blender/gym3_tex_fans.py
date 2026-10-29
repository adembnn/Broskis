"""Gymnase v3, lot B : feuille `fans.png` des fans en carton (1024 x 1024, opaque, aucun canal alpha) et description de leur silhouette.
Principe : le contour du carton est de la GEOMETRIE (le moteur l'anticrenelle : plus d'escalier de pixels), l'image ne porte que l'impression a l'interieur.
Chaque pose est une liste de formes definies par des distances signees (cercles, capsules, polygones...), en metres, dans un repere (u droite, v haut, v = 0 = bord bas du carton).
La MEME liste sert a deux choses :  (1) peindre la case de la pose (bord anticrenele par la distance : aucune frange de teintes parasites),  (2) extraire la silhouette en geometrie (gym3_props_fans.py).
Les deux sont donc identiques par construction : le bord de la geometrie tombe sur le trait d'encre de l'impression.
Sortie : tools/maps-blender/gym3-tex/fans.png et fans.json (cases, cadre, description des poses, signature du code). Jamais layout.json (feuille des autres lots).
Lancer :  python tools/maps-blender/gym3_tex_fans.py      (python systeme : numpy + Pillow)   ou depuis Blender via gym3_props_fans.ensure_sheet()
Palette : B2 du gymnase (encre #1B1735, aplats, 2 a 3 tons) ; peaux, cheveux et vetements varies ; AUCUN rouge-orange (reserve au heros), ni rose ni violet comme familles.
"""
import os, sys, json, math, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, 'gym3-tex')
SHEET = 1024
CELLW, CELLH = 256, 246                    # 4 colonnes x 4 lignes = 16 poses ; bande de nuancier de 40 px en bas
FU0, FUW = -0.80, 1.60                     # cadre de toutes les poses : u dans [-0.80, 0.80], v dans [0, FVH]
K = CELLW / FUW                            # pixels par metre dans la case (160)
FVH = CELLH / K                            # hauteur du cadre (1,54 m)
OW = 0.022                                 # epaisseur du trait d'encre (m)
STRIP_Y = CELLH * 4                        # 984
SWATCH_W, SWATCH_H = 64, SHEET - STRIP_Y   # 64 x 40

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

INK = '#1B1735'
# peaux (6), cheveux, vetements : aplats francs
SKIN = {'peach': '#F8D5B8', 'tan': '#E6B58A', 'brown': '#C48A5C', 'deep': '#8A5738', 'pale': '#FCE3D2', 'olive': '#D8A878'}
HAIR = {'brown': '#6B4A32', 'blond': '#F3CB62', 'gray': '#C2C4CC', 'chestnut': '#8A5A34', 'dark': '#3A2B24'}
SHIRT = {'teal': '#4CC4D2', 'green': '#6CCB5F', 'mustard': '#F2B01E', 'cream': '#FBF1D0', 'navy': '#2D4FB0', 'sky': '#8EC4F4', 'lime': '#B9E06A', 'white': '#FFFFFF'}
WHITE = '#FFFFFF'; KRAFT = '#D6AD68'; WOOD = '#B98B4E'
SWATCHES = [('fx_kraft', KRAFT, '#EBC98A', '#B58B4A'), ('fx_ink', INK, '#2C2652', '#0F0C24'), ('fx_wood', WOOD, '#D2A66A', '#946A36'), ('fx_cream', '#FBF1D0', '#FFFAEA', '#EEDDA8')]

# ================================================================ formes : distances signees (m), negatives a l'interieur
def ell(cx, cy, rx, ry, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    def f(X, Y):
        x = X - cx; y = Y - cy; xr = c * x + s * y; yr = -s * x + c * y
        return (np.hypot(xr / rx, yr / ry) - 1.0) * min(rx, ry)
    return f

def seg(a, b, r):
    ax, ay = a; bx, by = b; ex, ey = bx - ax, by - ay; e2 = ex * ex + ey * ey
    def f(X, Y):
        wx = X - ax; wy = Y - ay; t = np.clip((wx * ex + wy * ey) / e2, 0, 1)
        return np.hypot(wx - ex * t, wy - ey * t) - r
    return f

def rbox(cx, cy, hx, hy, r=0.0, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    def f(X, Y):
        x = X - cx; y = Y - cy; xr = np.abs(c * x + s * y) - (hx - r); yr = np.abs(-s * x + c * y) - (hy - r)
        return np.hypot(np.maximum(xr, 0), np.maximum(yr, 0)) + np.minimum(np.maximum(xr, yr), 0) - r
    return f

def poly(pts, grow=0.0):
    P = [(float(a), float(b)) for a, b in pts]; n = len(P)
    def f(X, Y):
        d = np.full(X.shape, 1e9); ins = np.zeros(X.shape, bool)
        for i in range(n):
            (ax, ay), (bx, by) = P[i], P[(i + 1) % n]; ex, ey = bx - ax, by - ay; e2 = ex * ex + ey * ey
            wx = X - ax; wy = Y - ay; t = np.clip((wx * ex + wy * ey) / e2, 0, 1)
            d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
            cond = ((ay <= Y) & (Y < by)) | ((by <= Y) & (Y < ay))
            xi = ax + (Y - ay) * ex / (ey if ey != 0 else 1e-12)
            ins ^= cond & (X < xi)
        return np.where(ins, -d, d) - grow
    return f

def minus(a, b):                                       # a sans b
    return lambda X, Y: np.maximum(a(X, Y), -b(X, Y))

def ring(f, t):                                        # anneau de demi-epaisseur t autour du contour de f
    return lambda X, Y: np.abs(f(X, Y)) - t

def union(*fs):
    def f(X, Y):
        r = fs[0](X, Y)
        for g in fs[1:]: r = np.minimum(r, g(X, Y))
        return r
    return f

class Shape:
    __slots__ = ('f', 'col', 'ink', 'ow')
    def __init__(s, f, col, ink=True, ow=OW): s.f, s.col, s.ink, s.ow = f, col, ink, ow

# ================================================================ une pose = une liste de formes (ordre de dessin : fond d'abord)
def cone(h, d, length, w0, w1):
    """Polygone d'un cornet : pointe etroite (largeur w0) en h, evasee (w1) a `length` dans la direction d."""
    n = math.hypot(*d); dx, dy = d[0] / n, d[1] / n; px, py = -dy, dx
    e = (h[0] + dx * length, h[1] + dy * length)
    return [(h[0] + px * w0, h[1] + py * w0), (e[0] + px * w1, e[1] + py * w1), (e[0] - px * w1, e[1] - py * w1), (h[0] - px * w0, h[1] - py * w0)]

ARM_H = {'up': (0.60, 0.94), 'wave': (0.60, 0.74), 'out': (0.60, 0.52), 'fist': (0.56, 0.90), 'down': (0.52, 0.10), 'cross': (0.10, 0.20)}

def hair_cap():
    """Calotte de cheveux : ellipse de la tete moins l'ellipse du visage, coupee a plat sous v = 0,86 (pas de pointe fine : epaisseur >= 11 px partout)."""
    a = minus(ell(0, 0.83, 0.325, 0.335), ell(0, 0.74, 0.285, 0.27))
    return lambda X, Y: np.maximum(a(X, Y), 0.86 - Y)

def make_pose(P):
    """P : dict de la pose (voir POSES). Retourne la liste de Shape."""
    L = []; sk = SKIN[P['skin']]; sh = SHIRT[P['shirt']]; hr = HAIR.get(P.get('hair', 'brown'))
    def add(f, col, ink=True, ow=OW): L.append(Shape(f, col, ink, ow))
    style = P.get('style', 'short')
    # --- fond : cheveux derriere la tete
    if style == 'afro': add(ell(0, 0.93, 0.40, 0.40), hr)
    if style == 'curly':
        for (a, b, r) in ((-0.33, 0.76, 0.12), (0.33, 0.76, 0.12), (-0.25, 1.0, 0.14), (0.25, 1.0, 0.14), (0, 1.1, 0.16), (-0.36, 0.89, 0.10), (0.36, 0.89, 0.10)): add(ell(a, b, r, r), hr)
    if style == 'bob': add(rbox(0, 0.76, 0.37, 0.28, 0.12), hr)
    if style == 'pigtails':
        for sg in (-1, 1): add(ell(sg * 0.41, 0.74, 0.12, 0.17, sg * 0.3), hr)
    if style == 'bun': add(ell(0, 1.21, 0.11, 0.10), hr)
    # --- bras (derriere le torse)
    for side, arm in zip((-1, 1), P['arms']):
        if arm in ('cross', 'hold'): continue
        S = (side * 0.34, 0.36); H = ARM_H[arm]; H = (side * H[0], H[1])
        acc = P.get('acc', {}).get(side)
        d = (H[0] - S[0], H[1] - S[1]); dn = math.hypot(*d); d = (d[0] / dn, d[1] / dn)
        if acc == 'pole' or acc == 'flag':
            add(seg((H[0] - d[0] * 0.10, H[1] - d[1] * 0.10), (H[0] + d[0] * 0.34, H[1] + d[1] * 0.34), 0.024), WOOD, ow=0.016)
            tip = (H[0] + d[0] * 0.34, H[1] + d[1] * 0.34)
            add(poly([(tip[0], tip[1] - 0.02), (tip[0] - side * 0.24, tip[1] - 0.06), (tip[0], tip[1] - 0.22)]), P.get('flagcol', SHIRT['green']), ow=0.018)
        if acc == 'mega':
            h0 = (H[0] + d[0] * 0.02, H[1] + d[1] * 0.02)
            add(poly(cone(h0, (0.0, 1.0), 0.28, 0.045, 0.11)), SHIRT['cream'] if P['shirt'] != 'cream' else SHIRT['mustard'], ow=0.018)
            add(poly(cone((h0[0], h0[1] + 0.20), (0.0, 1.0), 0.08, 0.092, 0.11)), SHIRT['navy'], ow=0.014)        # pavillon : bande de couleur au bord evase
        if acc == 'finger':
            c0 = (H[0] + d[0] * 0.08, H[1] + d[1] * 0.08)
            add(seg((c0[0], c0[1] + 0.05), (c0[0] - side * 0.02, c0[1] + 0.32), 0.045), SHIRT['teal'] if P['shirt'] != 'teal' else SHIRT['mustard'], ow=0.018)
            add(ell(c0[0], c0[1], 0.115, 0.11), SHIRT['teal'] if P['shirt'] != 'teal' else SHIRT['mustard'], ow=0.018)
        if acc == 'pom':
            c0 = (H[0] + d[0] * 0.07, H[1] + d[1] * 0.07)
            for (a, b, r) in ((0, 0, 0.09), (0.07, 0.04, 0.06), (-0.07, 0.04, 0.06), (0.04, 0.11, 0.06), (-0.04, 0.11, 0.06)): add(ell(c0[0] + a, c0[1] + b, r, r), P.get('pomcol', SHIRT['mustard']), ow=0.016)
        add(seg(S, H, 0.09), sh)
        add(ell(H[0], H[1], 0.10, 0.10), sk)
    # --- torse
    add(ell(0, 0.10, 0.40, 0.46), sh)
    if P.get('number'): add(ell(0, 0.25, 0.14, 0.14), P['number'], ow=0.014)
    if P.get('stripe'): add(lambda X, Y: np.maximum(rbox(0, 0.30, 0.45, 0.092, 0.0)(X, Y), ell(0, 0.10, 0.40, 0.46)(X, Y) + 0.0), P['stripe'], ink=False)
    # pancarte tenue devant le torse (avant les mains)
    if P.get('board'):
        bd = rbox(0, 0.26, 0.32, 0.28, 0.03); add(bd, SHIRT['cream'], ow=0.016); add(lambda X, Y: np.maximum(bd(X, Y), 0.32 - Y), P['board'], ink=False)

    # bras croises et pancarte tenue devant le torse
    for side, arm in zip((-1, 1), P['arms']):
        if arm in ('cross', 'hold'):
            S, H = ((side * 0.30, 0.38), (-side * 0.11, 0.20)) if arm == 'cross' else ((side * 0.46, 0.09), (side * 0.32, 0.36))
            add(seg(S, H, 0.09), sh); add(ell(H[0], H[1], 0.10, 0.10), sk)
    # --- tete
    if style in ('curly', 'afro', 'pigtails', 'bob', 'bun', 'bald', 'short', 'spiky', 'cap', 'beanie', 'band', 'crown', 'bucket'): pass
    for sg in (-1, 1): add(ell(sg * 0.315, 0.80, 0.07, 0.08), sk, ow=0.016)
    head = ell(0, 0.82, 0.30, 0.31)
    add(head, sk)
    # cheveux sur la tete
    if style in ('short', 'pigtails', 'bun'): add(hair_cap(), hr, ow=0.014)
    if style in ('afro', 'bob'): add(hair_cap(), hr, ink=False)                  # cheveux deja dessines derriere : pas de trait d'encre entre la frange et le reste
    if style == 'spiky':
        pts = [(-0.31, 0.90), (-0.30, 1.04), (-0.20, 1.02), (-0.20, 1.20), (-0.08, 1.07), (0.0, 1.24), (0.08, 1.07), (0.20, 1.20), (0.20, 1.02), (0.30, 1.04), (0.31, 0.90), (0.16, 0.99), (-0.16, 0.99)]
        add(poly(pts), hr, ow=0.018)
    if style in ('cap', 'capback'):
        cc = P.get('capcol', SHIRT['navy'])
        add(minus(ell(0, 0.84, 0.335, 0.34), ell(0, 0.75, 0.30, 0.27)), cc, ink=True, ow=0.014)
        b = P.get('brim', 1)
        add(ell(b * 0.08, 0.935, 0.36, 0.06, 0.0), cc, ow=0.018)
    if style == 'beanie':
        cc = P.get('capcol', SHIRT['green'])
        add(minus(ell(0, 0.84, 0.335, 0.36), ell(0, 0.72, 0.31, 0.27)), cc, ow=0.016)
        add(rbox(0, 0.945, 0.32, 0.045, 0.02), SHIRT['cream'], ow=0.016)
        add(ell(0, 1.23, 0.095, 0.095), SHIRT['mustard'], ow=0.016)
    if style == 'band':
        add(hair_cap(), hr, ow=0.014)
        add(rbox(0, 0.945, 0.31, 0.05, 0.02), P.get('bandcol', SHIRT['cream']), ow=0.014)
    if style == 'crown':
        add(hair_cap(), hr, ow=0.014)
        add(poly([(-0.20, 1.05), (-0.22, 1.28), (-0.10, 1.16), (0.0, 1.30), (0.10, 1.16), (0.22, 1.28), (0.20, 1.05)]), SHIRT['mustard'], ow=0.016)
    if style == 'bucket':
        cc = P.get('capcol', SHIRT['sky'])
        add(minus(ell(0, 0.86, 0.33, 0.30), ell(0, 0.74, 0.30, 0.26)), cc, ow=0.014)
        add(ell(0, 0.93, 0.40, 0.07), cc, ow=0.018)
    # visage
    eyes = P.get('eyes', 'wide')
    if eyes == 'shades':
        for sg in (-1, 1): add(rbox(sg * 0.125, 0.87, 0.10, 0.065, 0.04), INK, ink=False)
        add(seg((-0.05, 0.88), (0.05, 0.88), 0.012), INK, ink=False)
    else:
        for sg in (-1, 1):
            add(ell(sg * 0.115, 0.865, 0.085, 0.10), WHITE, ow=0.013)
            add(ell(sg * 0.115 + P.get('look', 0.0) * 0.02, 0.86, 0.032, 0.042), INK, ink=False)
        if eyes == 'glasses':
            for sg in (-1, 1): add(ring(ell(sg * 0.115, 0.865, 0.115, 0.125), 0.011), INK, ink=False)
            add(seg((-0.01, 0.88), (0.01, 0.88), 0.011), INK, ink=False)
    bw = 0.02
    for sg in (-1, 1):
        a = (sg * 0.05, 0.985 + P.get('brow', 0.0)); b = (sg * 0.18, 0.99 + P.get('brow', 0.0) * 0.4)
        if style not in ('spiky',) and P.get('brows', True): add(seg(a, b, bw), INK, ink=False)
    if P.get('mustache'): add(union(ell(-0.075, 0.735, 0.095, 0.045, 0.25), ell(0.075, 0.735, 0.095, 0.045, -0.25)), P['mustache'], ink=False)
    m = P.get('mouth', 'O')
    if m == 'O': add(ell(0, 0.645, 0.07, 0.09), INK, ink=False)
    elif m == 'grin':
        g = minus(ell(0, 0.665, 0.14, 0.11), rbox(0, 0.80, 0.30, 0.12))
        add(g, WHITE, ow=0.014); add(seg((-0.12, 0.665), (0.12, 0.665), 0.0), INK, ink=False)
    elif m == 'shout':
        add(ell(0, 0.65, 0.10, 0.105), INK, ink=False); add(minus(ell(0, 0.685, 0.085, 0.07), rbox(0, 0.60, 0.3, 0.07)), WHITE, ink=False)
    else:                                                   # sourire : moitie basse d'un anneau
        add(minus(ring(ell(0, 0.72, 0.13, 0.09), 0.014), rbox(0, 0.79, 0.3, 0.07)), INK, ink=False)
    if P.get('paint'):
        for sg in (-1, 1):
            for k in range(2): add(seg((sg * (0.19 + k * 0.06), 0.68), (sg * (0.22 + k * 0.06), 0.77), 0.022), P['paint'], ink=False)
    return L

# ================================================================ les poses
def _arms(a, b): return (a, b)
POSES = [
    dict(skin='peach', shirt='teal', hair='brown', style='short', arms=('up', 'up'), mouth='O', brow=0.04),
    dict(skin='tan', shirt='mustard', hair='brown', style='cap', capcol=SHIRT['navy'], brim=1, arms=('wave', 'up'), acc={1: 'mega'}, mouth='shout', look=1.0),
    dict(skin='deep', shirt='green', hair='dark', style='afro', arms=('up', 'up'), acc={-1: 'pom', 1: 'pom'}, pomcol=SHIRT['mustard'], mouth='grin', number=SHIRT['cream']),
    dict(skin='pale', shirt='cream', hair='blond', style='pigtails', arms=('out', 'up'), acc={1: 'finger'}, mouth='O', brow=0.05, number=SHIRT['sky']),
    dict(skin='brown', shirt='navy', hair='dark', style='short', arms=('cross', 'cross'), eyes='shades', mouth='smile'),
    dict(skin='olive', shirt='sky', hair='chestnut', style='beanie', capcol=SHIRT['green'], arms=('hold', 'hold'), board=SHIRT['teal'], mouth='grin'),
    dict(skin='peach', shirt='lime', hair='gray', style='short', arms=('fist', 'wave'), eyes='glasses', mouth='shout', mustache=HAIR['gray']),
    dict(skin='tan', shirt='teal', hair='brown', style='bald', arms=('up', 'up'), mouth='O', mustache=HAIR['brown'], brow=0.05),
    dict(skin='deep', shirt='mustard', hair='dark', style='band', bandcol=SHIRT['cream'], arms=('up', 'up'), acc={-1: 'flag', 1: 'flag'}, flagcol=SHIRT['green'], mouth='grin'),
    dict(skin='pale', shirt='navy', hair='chestnut', style='bob', arms=('wave', 'wave'), mouth='O', look=-1.0),
    dict(skin='brown', shirt='teal', hair='dark', style='cap', capcol=SHIRT['mustard'], brim=-1, arms=('up', 'wave'), acc={-1: 'mega'}, mouth='shout'),
    dict(skin='peach', shirt='green', hair='blond', style='spiky', arms=('up', 'fist'), acc={-1: 'finger'}, paint=SHIRT['navy'], mouth='grin'),
    dict(skin='olive', shirt='cream', hair='dark', style='curly', arms=('wave', 'wave'), mouth='smile', number=SHIRT['teal']),
    dict(skin='tan', shirt='sky', hair='brown', style='crown', arms=('wave', 'up'), acc={1: 'flag'}, flagcol=SHIRT['navy'], mouth='O'),
    dict(skin='deep', shirt='lime', hair='dark', style='bucket', capcol=SHIRT['sky'], arms=('wave', 'wave'), eyes='glasses', mouth='grin'),
    dict(skin='peach', shirt='navy', hair='gray', style='bun', arms=('hold', 'hold'), board=SHIRT['mustard'], mouth='smile'),
]

# ================================================================ rendu des cases
def cell_origin(i): return (i % 4) * CELLW, (i // 4) * CELLH

def grid(w=CELLW, h=CELLH):
    j = np.arange(w); i = np.arange(h)
    U = FU0 + (j + 0.5) / K; V = FVH - (i + 0.5) / K
    return np.meshgrid(U, V)

def cov(d_m): return np.clip(0.5 - d_m * K, 0.0, 1.0)      # couverture anticrenelee d'un pixel : distance signee en metres -> 0..1

def paint_pose(P):
    X, Y = grid(); img = np.zeros((CELLH, CELLW, 3)); img[:] = hexc(INK)
    for s in make_pose(P):
        d = s.f(X, Y)
        if s.ink:
            a = cov(np.maximum(d - s.ow, -Y))[..., None]; img = img * (1 - a) + hexc(INK) * a      # trait d'encre : dilatation de la forme, coupee au bord bas
            a = cov(np.maximum(d, OW - Y))[..., None]                                                 # aplat : au-dessus de la bande d'encre du bord bas
        else:
            a = cov(np.maximum(d, -Y))[..., None]
        img = img * (1 - a) + hexc(s.col) * a
    return img

def silhouette_field(P, X, Y, grow=0.0):
    """Champ dont le zero est le contour du carton : union des formes a contour, dilatee de leur trait d'encre, coupee en bas (v >= 0)."""
    U = None
    for s in make_pose(P):
        if not s.ink: continue
        d = s.f(X, Y) - s.ow
        U = d if U is None else np.minimum(U, d)
    return np.maximum(U - grow, -Y)          # la dilatation `grow` ne touche pas le bord bas (v = 0 : le pied reste exactement sur le banc)

def _march(F, x0, y0, h):
    """Contours F = 0 (interieur : F < 0). Retourne la liste des boucles (listes de points (u, v)). Les bords de la grille doivent etre a l'exterieur."""
    ins = F < 0; ny, nx = F.shape
    mixed = ~((ins[:-1, :-1] == ins[:-1, 1:]) & (ins[:-1, 1:] == ins[1:, 1:]) & (ins[1:, 1:] == ins[1:, :-1]))
    js, is_ = np.nonzero(mixed); pts = {}; adj = {}
    def P(k):
        if k not in pts:
            t, i, j = k
            if t == 'h': a = F[j, i]; b = F[j, i + 1]; q = a / (a - b); pts[k] = (x0 + (i + q) * h, y0 + j * h)
            else: a = F[j, i]; b = F[j + 1, i]; q = a / (a - b); pts[k] = (x0 + i * h, y0 + (j + q) * h)
        return pts[k]
    def link(a, b): adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    for j, i in zip(js, is_):
        bo, ri, to, le = ('h', i, j), ('v', i + 1, j), ('h', i, j + 1), ('v', i, j)
        c = [ins[j, i], ins[j, i + 1], ins[j + 1, i + 1], ins[j + 1, i]]           # 00, 10, 11, 01
        e = []
        if c[0] != c[1]: e.append(bo)
        if c[1] != c[2]: e.append(ri)
        if c[3] != c[2]: e.append(to)
        if c[0] != c[3]: e.append(le)
        if len(e) == 2: link(e[0], e[1])
        elif len(e) == 4:
            center_in = (F[j, i] + F[j, i + 1] + F[j + 1, i + 1] + F[j + 1, i]) < 0
            if c[0] and c[2]: pairs = [(bo, ri), (to, le)] if center_in else [(bo, le), (ri, to)]
            else: pairs = [(bo, le), (ri, to)] if center_in else [(bo, ri), (to, le)]
            for a, b in pairs: link(a, b)
    seen = set(); loops = []
    for k0 in adj:
        if k0 in seen: continue
        loop = [k0]; seen.add(k0); prev = None; cur = k0
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in seen]
            if not nxt: break
            prev, cur = cur, nxt[0]; seen.add(cur); loop.append(cur)
        loops.append([P(k) for k in loop])
    return loops

def _area(p): return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))

def _rdp(pts, eps):
    """Douglas-Peucker sur une boucle fermee : garde les coins, supprime ce qui reste a moins de eps du segment."""
    n = len(pts)
    if n < 4: return pts
    d0 = [math.hypot(p[0] - pts[0][0], p[1] - pts[0][1]) for p in pts]; k = max(range(n), key=lambda i: d0[i])
    def run(a, b):
        keep = [False] * (b - a + 1); keep[0] = keep[-1] = True; stack = [(a, b)]
        while stack:
            i, j = stack.pop()
            if j <= i + 1: continue
            (ax, ay), (bx, by) = pts[i % n], pts[j % n]; ex, ey = bx - ax, by - ay; l = math.hypot(ex, ey) or 1e-12
            best, bi = -1, i
            for m in range(i + 1, j):
                px, py = pts[m % n]; d = abs((px - ax) * ey - (py - ay) * ex) / l
                if d > best: best, bi = d, m
            if best > eps: keep[bi - a] = True; stack.append((i, bi)); stack.append((bi, j))
        return [pts[(a + t) % n] for t in range(b - a + 1) if keep[t]]
    return run(0, k)[:-1] + run(k, n)[:-1]

_SIL = {}
def silhouette(pose_i, h=0.004, eps=0.0060, min_hole=2e-3):
    """Contours du carton de la pose : (exterieur CCW, [trous CW]) en (u, v) metres, simplifies a eps (6 mm par defaut ; le script de placement baisse la precision avec la distance). Les trous (boucles interieures de plus de 20 cm2 : jour entre un bras et la tete ; les fentes plus petites sont comblees, elles se lisent comme de l'encre) sont decoupes pour de vrai dans la plaque.
    Verifie que tout tient dans le cadre de l'impression (sinon les UV debordent sur la case voisine)."""
    if (pose_i, eps) in _SIL: return _SIL[(pose_i, eps)]
    P = POSES[pose_i]; pad = 0.06
    xs = np.arange(FU0 - pad, FU0 + FUW + pad, h); ys = np.arange(-0.05, FVH + pad, h)
    X, Y = np.meshgrid(xs, ys); F = silhouette_field(P, X, Y, grow=eps / 2)                 # contour dilate de eps/2 : les cordes de la simplification oscillent de +-eps/2 autour du trait d'encre au lieu de rentrer de eps dedans
    loops = sorted(_march(F, xs[0], ys[0], h), key=lambda p: -abs(_area(p)))
    def clean(lp, ccw):
        lp = _rdp(lp if (_area(lp) > 0) == ccw else lp[::-1], eps)
        return [(u, 0.0 if abs(v) < 5e-4 else v) for u, v in lp]
    outer = clean(loops[0], True); holes = [clean(p, False) for p in loops[1:] if abs(_area(p)) > min_hole]
    holes = [p for p in holes if len(p) >= 4]
    for u, v in outer:                                         # le contour doit rester dans le cadre
        if u < FU0 + 0.004 or u > FU0 + FUW - 0.004 or v > FVH - 0.004: raise RuntimeError(f'pose {pose_i} : silhouette hors cadre en ({u:.3f}, {v:.3f})')
    _SIL[(pose_i, eps)] = (outer, holes); return _SIL[(pose_i, eps)]

def swatch_cell(hi, base, lo):
    a = np.zeros((SWATCH_H, SWATCH_W, 3)); n = SWATCH_H
    a[:] = hexc(base); a[:int(n * 0.32)] = hexc(hi); a[int(n * 0.72):] = hexc(lo); return a

def build_sheet():
    sheet = np.zeros((SHEET, SHEET, 3)); sheet[:] = hexc(INK); cells = {}
    for i, P in enumerate(POSES):
        x, y = cell_origin(i); sheet[y:y + CELLH, x:x + CELLW] = paint_pose(P); cells['pose_%02d' % i] = [x, y, CELLW, CELLH]
    for j, (nm, base, hi, lo) in enumerate(SWATCHES):
        x = j * SWATCH_W; sheet[STRIP_Y:SHEET, x:x + SWATCH_W] = swatch_cell(hi, base, lo); cells[nm] = [x, STRIP_Y, SWATCH_W, SWATCH_H]
    return sheet, cells

def signature():
    src = open(os.path.abspath(__file__), 'rb').read().replace(b'\r\n', b'\n')
    return hashlib.sha1(src).hexdigest()[:16]

def describe(i, P):
    return {'id': i, 'skin': P['skin'], 'shirt': P['shirt'], 'hair': P.get('hair'), 'style': P.get('style', 'short'), 'arms': list(P['arms']), 'accessoires': sorted(set(P.get('acc', {}).values()) | ({'pancarte'} if P.get('board') else set())),
            'yeux': P.get('eyes', 'wide'), 'bouche': P.get('mouth', 'O'), 'moustache': bool(P.get('mustache')), 'peinture': bool(P.get('paint'))}

def write_png(path, arr):
    arr = np.clip(arr, 0, 1)
    try:
        import bpy
        h, w = arr.shape[:2]; rgba = np.dstack([arr, np.ones((h, w))]).astype(np.float32)
        img = bpy.data.images.new('tmp_fans', w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
        img.pixels.foreach_set(rgba[::-1].ravel()); img.filepath_raw = path; img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)
    except ImportError:
        from PIL import Image
        Image.fromarray((arr * 255 + 0.5).astype(np.uint8), 'RGB').save(path)

def write_sheet():
    os.makedirs(OUTDIR, exist_ok=True)
    sheet, cells = build_sheet()
    write_png(os.path.join(OUTDIR, 'fans.png'), sheet)
    meta = {'sig': signature(), 'size': SHEET, 'cells': cells, 'cell': [CELLW, CELLH], 'frame': {'u0': FU0, 'uw': FUW, 'vh': FVH, 'k': K}, 'ow': OW,
            'poses': [describe(i, P) for i, P in enumerate(POSES)]}
    with open(os.path.join(OUTDIR, 'fans.json'), 'w') as f: json.dump(meta, f, indent=1)
    return meta

def ensure():
    """Relit fans.json ; ecrit la feuille seulement si le code de ce fichier a change depuis (signature)."""
    p = os.path.join(OUTDIR, 'fans.json')
    if os.path.exists(p) and os.path.exists(os.path.join(OUTDIR, 'fans.png')):
        meta = json.load(open(p))
        if meta.get('sig') == signature(): return meta
    return write_sheet()

if __name__ == '__main__':
    m = write_sheet(); print('gym3_tex_fans: ok', len(m['poses']), 'poses', m['sig'])
