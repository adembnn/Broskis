"""Piscine #13, passe « D3 retravaille » (decisions d'Adem : D3 ; arbres et maisons a travailler ; fond de piscine sans etoiles ni pois).
Nouveau fichier, lu par pool_density.py (option new=1, defaut). Rien de pool.py, pool_props.py, pool_lib.py ni tex_cartoon_test.py n'est modifie :
les feuilles de textures sont copiees dans tex-densite/_B1x/ (ignore par git) puis repeintes la-bas.
Contenu : (1) carrelage du bassin sans motif (carreaux de 0,5 m en damier d'aqua, joints blancs, lignes de nage bleues a tirets, fissures, reperes de profondeur,
ligne de flottaison) ; (2) facades a grosses briques a 2 tons (feuille city) ; (3) arbres de caractere (platane, palmier, sapin, arbuste fleuri) ;
(4) huit modeles de maisons en instances, trois couleurs de facade (feuilles hsA, hsB, hsC a la meme mise en page).
"""
import bpy, bmesh, math, os, json, random, shutil
import numpy as np
from mathutils import Vector
import pool_lib
from pool_lib import Acc, G, MATS

PI = math.pi
T = None
HERE = os.path.dirname(os.path.abspath(__file__)); XDIR = os.path.join(HERE, 'tex-densite', '_B1x')
DD = {}; HS = {}          # nom -> [x, y, w, h]
CELL = 256

def init(T_):
    global T, Cv, cov, hexc, sd_rbox, sstep, INK, star, disc, sd_disc, tones
    T = T_; Cv, cov, hexc, sd_rbox, sstep, INK, star, disc, sd_disc, tones = (T[k] for k in ('Cv', 'cov', 'hexc', 'sd_rbox', 'sstep', 'INK', 'star', 'disc', 'sd_disc', 'tones'))

def V(x, y, z): return Vector((x, y, z))
def mixc(a, b, t): a = hexc(a) if isinstance(a, str) else a; b = hexc(b) if isinstance(b, str) else b; return a * (1 - t) + b * t
def lite(c, t=0.28): return mixc(c, '#FFFFFF', t)
def dark(c, t=0.22): return mixc(c, '#101030', t)

# ================================================================== (1) BASSIN : carrelage uni, lignes, reperes
FLOOR_A, FLOOR_B, JOINT = '#7EDCEE', '#6BCFE6', '#FFFFFF'
WALL_A, WALL_B = '#1FB5C9', '#19A6BC'

def tile_cell(kind, a, b, rng, joint=JOINT, n=CELL):
    """Un metre de carrelage = 2 x 2 carreaux de 0,5 m : damier doux de deux nuances, joints blancs de 4 cm. Aucun motif, aucun biseau."""
    c = Cv(n); c.fill(hexc(joint)); j = 5
    for i in range(2):
        for k in range(2):
            col = hexc(a if (i + k) % 2 == 0 else b); x0, y0 = k * 128, i * 128
            m = cov(sd_rbox(c.xx, c.yy, x0 + j, y0 + j, x0 + 128 - j, y0 + 128 - j, 14))
            c.paint(m, col)                                   # deux tons seulement (damier d'aqua) + joints blancs : rien d'autre
    if kind == 'c':        # carreau fissure : une fissure peinte d'aqua sombre (la seule marque du sol)
        pts = [(40, 30), (74, 88), (60, 134), (112, 176), (100, 228)]
        for p, q in zip(pts[:-1], pts[1:]): c.seg(p, q, 5, dark(a, 0.38))
        c.seg((74, 88), (118, 76), 4, dark(a, 0.38)); c.seg((112, 176), (156, 190), 4, dark(a, 0.38))
    return c.img

def lane_strip(floor, n=CELL):
    """Ligne de nage : bande de 0,25 m (62 px tout en haut de la case), bleu franc, tirets blancs tous les 25 cm, bords un peu plus sombres."""
    c = Cv(n); c.fill(hexc(floor)); y0, y1 = 3.6, 65.8; cy = (y0 + y1) / 2; ay = np.abs(c.yy - cy)
    blue = hexc('#1E5FD6'); c.paint(cov(ay - 31.1), dark(blue, 0.45)); inside = cov(ay - 27.0); c.paint(inside, blue)
    c.paint(inside * cov(c.yy - (cy - 8)), lite(blue, 0.22)); c.paint(inside * cov((cy + 12) - c.yy), dark(blue, 0.12))
    for k in range(4): c.rbox(14 + 64 * k, cy - 7, 50 + 64 * k, cy + 7, 6, hexc('#FFFFFF'))
    out_ = (c.yy > 66.5)[..., None]; img = np.where(out_, hexc(floor)[None, None, :], c.img); return img.astype(np.float32)

# ---- texte des reperes (sept segments, a la main : aucune police)
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def digit_boxes(ch, x, y, w, h, t):
    s = SEG[ch]; hh = h / 2; B = []
    if 'a' in s: B.append((x, y, x + w, y + t))
    if 'g' in s: B.append((x, y + hh - t / 2, x + w, y + hh + t / 2))
    if 'd' in s: B.append((x, y + h - t, x + w, y + h))
    if 'f' in s: B.append((x, y, x + t, y + hh + t / 2))
    if 'b' in s: B.append((x + w - t, y, x + w, y + hh + t / 2))
    if 'e' in s: B.append((x, y + hh - t / 2, x + t, y + h))
    if 'c' in s: B.append((x + w - t, y + hh - t / 2, x + w, y + h))
    return B

def decal_cell(draw):
    """draw(c, a) peint la couleur dans c et la couverture dans le masque a (Cv-like) ; retourne un RGBA."""
    c = Cv(CELL); a = np.zeros((CELL, CELL), np.float32); draw(c, a); return np.dstack([c.img, a]).astype(np.float32)

def put_box(c, a, x0, y0, x1, y1, r, col, pad=0.0):
    m = cov(sd_rbox(c.xx, c.yy, x0 - pad, y0 - pad, x1 + pad, y1 + pad, r + pad)); c.paint(m, col); a[:] = np.maximum(a, m)

def depth_cell(txt):
    def draw(c, a):
        ink = hexc('#14308F'); white = hexc('#FFFFFF'); x = 22; digs = [(ch, 74 if ch != '.' else 18) for ch in txt]
        for ch, w in digs:
            if ch == '.':
                put_box(c, a, x + 2, 150, x + 18, 166, 3, ink, 5); x += 28; continue
            for b in digit_boxes(ch, x, 40, w, 126, 26): put_box(c, a, *b, 3, ink, 6)
            x += w + 20
        x = 22
        for ch, w in digs:
            if ch == '.': put_box(c, a, x + 2, 150, x + 18, 166, 3, white); x += 28; continue
            for b in digit_boxes(ch, x, 40, w, 126, 26): put_box(c, a, *b, 3, white)
            x += w + 20
        for (x0, y0, x1, y1) in ((60, 196, 78, 236), (96, 196, 114, 236), (132, 196, 150, 236)): put_box(c, a, x0, y0, x1, y1, 2, ink, 5)
        for (x0, y0, x1, y1) in ((60, 196, 78, 236), (96, 196, 114, 236), (132, 196, 150, 236)): put_box(c, a, x0, y0, x1, y1, 2, white)
        put_box(c, a, 60, 196, 150, 210, 2, white); put_box(c, a, 60, 196, 150, 210, 2, white)
    return decal_cell(draw)

def arrow_cell():
    def draw(c, a):
        ink = hexc('#14308F'); white = hexc('#FFFFFF')
        for pad, col in ((7, ink), (0, white)):
            put_box(c, a, 106 - 0, 120, 150, 232, 3, col, pad)
            pts = [(128, 20), (214, 130), (42, 130)]; pe = [(p[0] + (0 if i == 0 else (pad if i == 1 else -pad)), p[1] + (-pad * 1.4 if i == 0 else pad)) for i, p in enumerate(pts)]
            m = np.zeros((CELL, CELL), np.float32)
            C2 = Cv(CELL); C2.poly(pe, np.array([1, 1, 1], np.float32)); m = C2.img[..., 0]; c.paint(m, col); a[:] = np.maximum(a, m)
    return decal_cell(draw)

def crack_cell(seed):
    def draw(c, a):
        r = random.Random(seed); col = dark('#6BCFE6', 0.5); x, y = 30, 40; pts = [(x, y)]
        for i in range(6): x += r.uniform(14, 40); y += r.uniform(14, 40); pts.append((x, y))
        for p, q in zip(pts[:-1], pts[1:]):
            m = Cv(CELL); m.seg(p, q, 5, np.array([1, 1, 1], np.float32)); mm = m.img[..., 0]; c.paint(mm, col); a[:] = np.maximum(a, mm)
        for k in (2, 4):
            p = pts[k]; q = (p[0] + r.uniform(30, 60), p[1] - r.uniform(10, 40)); m = Cv(CELL); m.seg(p, q, 4, np.array([1, 1, 1], np.float32)); mm = m.img[..., 0]; c.paint(mm, col); a[:] = np.maximum(a, mm)
    return decal_cell(draw)

def wline_cell():
    def draw(c, a):
        blue = hexc('#1E5FD6'); put_box(c, a, -6, 28, CELL + 6, 228, 0, dark(blue, 0.45)); put_box(c, a, -6, 54, CELL + 6, 202, 0, blue)
        put_box(c, a, -6, 54, CELL + 6, 100, 0, lite(blue, 0.2))
        for k in range(4): put_box(c, a, 18 + 64 * k, 112, 50 + 64 * k, 144, 6, hexc('#FFFFFF'))
    return decal_cell(draw)

def shadow_cell():
    def draw(c, a):
        d = np.hypot((c.xx - 128) / 120.0, (c.yy - 128) / 100.0) - 1.0; m = cov(d * 100, 3.0) * 0.42; c.paint(np.ones((CELL, CELL), np.float32), hexc('#0D2B30')); a[:] = m
    return decal_cell(draw)


# ================================================================== sols et grillage du decor : grosses plaques, aplats, touffes (Adem : « TOUT doit etre cartoon »)
def asphalt_cell(base='#3A4B66', alt='#33435E', marking=True):
    """Bitume en grandes plaques unies (2 x 2 de 0,5 m), joints d'encre, un tiret de marquage blanc."""
    c = Cv(CELL); c.fill(INK)
    for i in range(2):
        for k in range(2):
            col = base if (i + k) % 2 == 0 else alt; x0, y0 = k * 128, i * 128
            c.rbox(x0 + 6, y0 + 6, x0 + 122, y0 + 122, 12, hexc(col)); c.rbox(x0 + 6, y0 + 6, x0 + 122, y0 + 38, 12, lite(col, 0.14)); c.rbox(x0 + 6, y0 + 96, x0 + 122, y0 + 122, 12, dark(col, 0.2))
    if marking: c.rbox(34, 52, 100, 74, 8, INK); c.rbox(38, 56, 96, 70, 5, hexc('#FFFFFF'))
    return c.img

def grass_cell(base, light, darkc, seed=4):
    """Herbe : gros aplats (deux grandes taches) et 5 touffes dessinees a trois brins, contour d'encre."""
    c = Cv(CELL); r = random.Random(seed); b = hexc(base); c.fill(b)
    for (x, y, rr, col) in ((60, 70, 70, light), (190, 190, 78, darkc), (200, 50, 46, light), (40, 210, 40, darkc)): c.paint(cov(np.hypot(c.xx - x, c.yy - y) - rr), hexc(col))
    for k in range(5):
        x, y = r.uniform(30, 226), r.uniform(50, 226)
        for dx, h_ in ((-14, 30), (0, 42), (14, 30)):
            c.poly([(x + dx - 11, y + 3), (x + dx, y - h_ - 4), (x + dx + 11, y + 3)], INK); c.poly([(x + dx - 7, y), (x + dx, y - h_), (x + dx + 7, y)], hexc(darkc if k % 2 else light))
    return c.img

def concrete_cell(base, joint, kind):
    """Beton : une grande plaque cernee d'un joint epais, une seule salissure franche (tache en deux tons), une fissure peinte."""
    c = Cv(CELL); c.fill(hexc(joint)); b = hexc(base); c.rbox(7, 7, 249, 249, 20, b); c.rbox(7, 7, 249, 52, 20, lite(base, 0.2)); c.rbox(7, 205, 249, 249, 20, dark(base, 0.12))
    cx, cy = {'a': (92, 118), 'b': (160, 100), 'c': (110, 150)}[kind]
    for (dx, dy, rr) in ((0, 0, 44), (34, 14, 28), (-24, 26, 24)): c.paint(cov(np.hypot(c.xx - cx - dx, c.yy - cy - dy) - rr), dark(base, 0.22))
    if kind != 'b': c.seg((190, 60), (214, 100), 5, INK); c.seg((214, 100), (200, 140), 5, INK)
    return c.img

def coping_cell(kind):
    """Margelle B2 : 4 bandes de 64 px (moutarde, orange, moutarde, orange ; ou moutarde, creme, orange, creme), liseres d'encre de 5 px, eclat en haut et ombre en bas."""
    c = Cv(CELL); cols = ('#F2B01E', '#E2561E', '#F2B01E', '#E2561E') if kind == 'a' else ('#F2B01E', '#FBF1D0', '#E2561E', '#FBF1D0')
    for k, col in enumerate(cols): c.rbox(k * 64, -4, k * 64 + 64, CELL + 4, 0, hexc(col)); c.rbox(k * 64, -4, k * 64 + 64, 52, 0, lite(col, 0.30)); c.rbox(k * 64, 200, k * 64 + 64, CELL + 4, 0, dark(col, 0.28))
    for k in range(4): c.rbox(k * 64 - 2, -4, k * 64 + 3, CELL + 4, 0, INK)
    return c.img

def cobble_cell(n=CELL):
    P = dict(wall='#B5603A', wall2='#9A4E30'); c = Cv(n); bricks(c, P, nc=2, nr=4, ink_w=6); return c.img

def chainlink_thick():
    """Grillage en gros losanges (2 par metre), fil de 14 px a coeur jaune et bord d'encre, RGBA (alpha = fil)."""
    yy, xx = np.mgrid[0:CELL, 0:CELL].astype(np.float32) + 0.5; Pp = CELL / 2
    a = ((xx + yy) / Pp) % 1.0; b = ((xx - yy) / Pp) % 1.0; d = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)) * Pp / 1.414
    alpha = cov(d - 16, 1.2); core = cov(d - 11, 1.0); yl = hexc('#FFD166'); col = yl[None, None, :] * (1 - core[..., None]) + INK * core[..., None]
    amber = hexc('#F2A516'); low = (yy > 128)[..., None]; yl2 = np.where(low, amber[None, None, :], yl[None, None, :]); col = INK * (1 - core[..., None]) + yl2 * core[..., None]       # coeur jaune en haut, ambre en bas : deux tons
    return np.dstack([col, alpha]).astype(np.float32)


def fan_face(w, h, seed):
    """Carton de fan : fond creme, tete ronde a encre epaisse, cheveux, yeux, bouche, maillot de couleur."""
    c = Cv(h, w); r = random.Random(seed); c.fill(hexc('#F6E8BC')); c.rbox(0, 0, w, 14, 0, hexc('#E9D7A0')); skin = ['#F2C9A0', '#D9A171', '#F5D6B5'][seed % 3]; hair = ['#3A2A22', '#C97B2E', '#1B1735'][seed % 3]; shirt = ['#2F6FD0', '#FFC93C', '#2FB5B0'][seed % 3]
    c.rbox(10, h - 70, w - 10, h + 6, 14, INK); c.rbox(16, h - 64, w - 16, h + 6, 10, hexc(shirt)); c.rbox(16, h - 64, w - 16, h - 44, 10, lite(shirt, 0.3))
    cx, cy = w / 2, h * 0.40; R = w * 0.36
    c.paint(cov(np.hypot(c.xx - cx, c.yy - cy) - R - 6), INK); c.paint(cov(np.hypot(c.xx - cx, c.yy - cy) - R), hexc(skin)); c.paint(cov(np.hypot(c.xx - cx, c.yy - cy) - R) * cov(c.yy - (cy + R * 0.3)), dark(skin, 0.14))
    c.paint(cov(np.hypot(c.xx - cx, c.yy - (cy - R * 0.55)) - R * 0.95) * cov((cy - R * 0.1) - c.yy), hexc(hair)); c.paint(cov(np.abs(c.yy - (cy - R * 0.1)) - 3), INK) if False else None
    for sx in (-1, 1):
        c.paint(cov(np.hypot(c.xx - (cx + sx * R * 0.38), c.yy - cy) - 11), INK); c.paint(cov(np.hypot(c.xx - (cx + sx * R * 0.38), c.yy - cy) - 8), hexc('#FFFFFF')); c.paint(cov(np.hypot(c.xx - (cx + sx * R * 0.38), c.yy - cy - 1) - 4), INK)
    c.paint(cov(np.hypot((c.xx - cx) / 1.4, c.yy - (cy + R * 0.55)) - 12), INK); c.paint(cov(np.hypot((c.xx - cx) / 1.4, c.yy - (cy + R * 0.55)) - 8), hexc('#8C2B2B'))
    return c.img

def stain_cell(w, h, seed):
    c = Cv(h, w); a = np.zeros((h, w), np.float32); r = random.Random(seed); col = hexc('#5FB6C9')
    for k in range(4):
        m = cov(np.hypot(c.xx - w * (0.3 + 0.4 * r.random()), c.yy - h * (0.3 + 0.4 * r.random())) - min(w, h) * (0.18 + 0.1 * r.random())); a = np.maximum(a, m)
    c.fill(col); inner = nd_erode(a, 9); c.paint(inner, hexc('#3E94AC')); c.paint(np.clip(a - nd_erode(a, 3), 0, 1), INK)
    return np.dstack([c.img, a]).astype(np.float32)

def nd_erode(a, it):
    import numpy as _np
    out = a.copy()
    for _ in range(it): out = _np.minimum(out, _np.minimum(_np.minimum(_np.roll(out, 1, 0), _np.roll(out, -1, 0)), _np.minimum(_np.roll(out, 1, 1), _np.roll(out, -1, 1))))
    return out

# ================================================================== (3) arbres : cellules de feuillage a 3 tons (u = tour du feuillage, v = hauteur)
def leaf_cell(base, per=3, extra=None):
    """Feuillage (B2) : 3 tons nets (eclat, base, ombre) separes par deux frontieres ondulees a encre pleine de 5 px, 3 gros paquets (arcs d'encre pleins), au plus 6 couleurs."""
    c = Cv(CELL); b = hexc(base); hi = lite(b, 0.40); sh = dark(b, 0.40); c.fill(b)
    yy1 = 92 + 16 * np.sin(c.xx / CELL * 2 * PI * per + 0.6); c.paint(cov(c.yy - yy1 + 3.0), INK); c.paint(cov(c.yy - yy1), hi)
    yy2 = 170 + 14 * np.sin(c.xx / CELL * 2 * PI * per + 2.4); c.paint(cov(yy2 - c.yy + 3.0), INK); c.paint(cov(yy2 - c.yy), sh)
    if extra == 'flowers':
        r = random.Random(3)
        for k in range(10): disc(c, 'B', r.uniform(24, 232), r.uniform(30, 226), r.uniform(10, 13), '#FFFFFF' if k % 3 else '#FFD24A', ink_w=3.0)
    return c.img

def bark_cell(base='#9A6532'):
    """Ecorce : 4 grandes bandes verticales (ton clair a droite de chaque trait d'encre de 6 px, ton moyen a gauche), noeuds ronds."""
    c = Cv(CELL); b = hexc(base); c.fill(b)
    for k in range(4):
        x = k * 64 + 3; c.rbox(x - 3, -4, x + 3, CELL + 4, 0, INK); c.rbox(x + 3, -4, x + 35, CELL + 4, 0, lite(b, 0.32))
    r = random.Random(8)
    for k in range(3): disc(c, 'B', r.uniform(40, 220), r.uniform(30, 226), 11, dark(b, 0.4), ink_w=3.0)
    return c.img

def palm_cell(base='#B7824A'):
    """Palmier : 4 anneaux (trait d'encre de 8 px, bande claire de 28 px, bande de base de 28 px)."""
    c = Cv(CELL); b = hexc(base); c.fill(b)
    for k in range(4):
        y = k * 64; c.rbox(-4, y - 4, CELL + 4, y + 4, 0, INK); c.rbox(-4, y + 4, CELL + 4, y + 34, 0, lite(b, 0.32))
    return c.img

def paint_trees_sheet():
    """Feuille 'dd' (RGBA) : reperes et decalques du bassin + feuillages et ecorces des arbres."""
    sheet = np.zeros((1024, 1024, 4), np.float32); sheet[..., :3] = 0.5
    cells = [('dd_depth_12', depth_cell('1.2')), ('dd_depth_06', depth_cell('0.6')), ('dd_arrow', arrow_cell()), ('dd_crack_a', crack_cell(1)), ('dd_crack_b', crack_cell(2)),
             ('dd_wline', wline_cell()), ('dd_shadow', shadow_cell()), ('dd_leaf_g', None), ('dd_leaf_l', None), ('dd_leaf_d', None), ('dd_leaf_f', None), ('dd_bark', None), ('dd_palm', None)]
    cells[7] = ('dd_leaf_g', leaf_cell('#4DAE4F', 3)); cells[8] = ('dd_leaf_l', leaf_cell('#96C93D', 4)); cells[9] = ('dd_leaf_d', leaf_cell('#2D8A5B', 4, 'zig'))
    cells[10] = ('dd_leaf_f', leaf_cell('#6CC25A', 3)); cells[11] = ('dd_bark', bark_cell()); cells[12] = ('dd_palm', palm_cell())
    for i, (nm, im) in enumerate(cells):
        x, y = (i % 4) * CELL, (i // 4) * CELL
        if im.shape[2] == 3: im = np.dstack([im, np.ones((CELL, CELL), np.float32)])
        sheet[y:y + CELL, x:x + CELL] = im; DD[nm] = [x, y, CELL, CELL]
    T['save_png'](os.path.join(XDIR, 'dd.png'), sheet); json.dump(DD, open(os.path.join(XDIR, 'dd.json'), 'w'), indent=1)

# ================================================================== (2) facades a grosses briques, trois couleurs ; maisons
HOUSE_PAL = {'A': dict(wall='#C06A4B', wall2='#AB5A3F', shut='#2FB5B0', roof='#2FA3B8', roof2='#238CA0', awn='#FFC93C', trim='#FBF1D0', cur='#FFD25E', glass='#25409A'),
             'B': dict(wall='#E8B64A', wall2='#D6A23A', shut='#2A5DB8', roof='#C65D3E', roof2='#AE4C30', awn='#2A8FD6', trim='#FFF6DC', cur='#FFFFFF', glass='#25409A'),
             'C': dict(wall='#6FB59B', wall2='#5EA187', shut='#FFC93C', roof='#2E4A9E', roof2='#243C84', awn='#FFC93C', trim='#F4F0D2', cur='#FFD25E', glass='#25409A')}

def bricks(c, P, nc=2, nr=4, ink_w=6):
    """Grosses briques a 2 tons, joints d'encre de 6 px : 2 par 4 sur un module de 4 m (briques de 2 m x 1 m). Aucun lisere : chaque zone est grande (audit C3)."""
    bw, bh = CELL / nc, CELL / nr; row = np.floor(c.yy / bh); X = c.xx + (row % 2) * (bw / 2); ci = np.floor(X / bw); u = X - ci * bw; v = c.yy - row * bh
    c.fill(INK); face = cov(sd_rbox(u, v, ink_w / 2, ink_w / 2, bw - ink_w / 2, bh - ink_w / 2, 8)); col = np.where(((row + ci) % 2 == 0)[..., None], hexc(P['wall'])[None, None, :], hexc(P['wall2'])[None, None, :])
    c.img = c.img * (1 - face[..., None]) + col * face[..., None]

def window(c, P, cx=128, top=44, w=84, h=112, shutters=True, flowers=False, rail=False):
    """Fenetre : volets de 28 px (encre + couleur), cadre creme, vitre bleue a croisillon d'encre, deux rideaux creme en triangle, appui creme de 14 px."""
    x0, x1 = cx - w // 2, cx + w // 2
    if shutters:
        for sx in (x0 - 38, x1 + 10): c.rbox(sx - 4, top - 4, sx + 32, top + h + 4, 6, INK); c.rbox(sx, top, sx + 28, top + h, 4, hexc(P['shut']))
    c.rbox(x0 - 11, top - 11, x1 + 11, top + h + 11, 10, INK); c.rbox(x0 - 6, top - 6, x1 + 6, top + h + 6, 7, hexc(P['trim']))
    c.rbox(x0 + 4, top + 4, x1 - 4, top + h - 4, 4, INK); c.rbox(x0 + 8, top + 8, x1 - 8, top + h - 8, 2, hexc(P['glass']))
    for sx, sgn in ((x0 + 8, 1), (x1 - 8, -1)): c.poly([(sx, top + 8), (sx + sgn * 28, top + 8), (sx, top + 52)], hexc(P['trim']))
    c.rbox(cx - 3, top + 8, cx + 3, top + h - 8, 0, INK); c.rbox(x0 + 8, top + h * 0.5 - 3, x1 - 8, top + h * 0.5 + 3, 0, INK)
    c.rbox(x0 - 12, top + h + 8, x1 + 12, top + h + 28, 6, INK); c.rbox(x0 - 8, top + h + 11, x1 + 8, top + h + 24, 3, hexc(P['trim']))
    if flowers:
        c.rbox(x0 - 14, top + h + 24, x1 + 14, top + h + 58, 5, INK); c.rbox(x0 - 10, top + h + 27, x1 + 10, top + h + 54, 3, hexc(P['shut']))
        for k in range(4): disc(c, 'B', x0 + 8 + k * (w - 16) / 3, top + h + 22, 11, '#FFFFFF', ink_w=3.0)

def cell_up(P, variant):
    c = Cv(CELL); bricks(c, P)
    if variant == 0: window(c, P, top=44, flowers=False)
    else: window(c, P, top=36, flowers=True)
    c.rbox(-4, 238, CELL + 4, CELL + 6, 0, INK)
    return c.img

def cell_win(P):
    """Fenetre seule (tourelles, lucarnes) : toute la case, sans volets, UV pleines."""
    c = Cv(CELL); c.fill(hexc(P['wall'])); window(c, P, cx=128, top=40, w=100, h=130, shutters=False); c.rbox(-4, 232, CELL + 4, CELL + 6, 0, INK); return c.img

def cell_ground(P, variant):
    c = Cv(CELL)
    if variant == 0:   # boutique : store raye jaune et creme, grande vitrine, porte, enseigne
        c.fill(hexc(P['wall']))
        c.rbox(26, 100, 140, 238, 8, INK); c.rbox(32, 106, 134, 232, 5, hexc(P['trim'])); c.rbox(40, 114, 126, 224, 3, hexc(P['glass'])); c.rbox(80, 114, 86, 224, 0, INK)
        c.rbox(152, 96, 230, 258, 8, INK); c.rbox(158, 102, 224, 258, 5, hexc(P['shut'])); c.rbox(168, 116, 214, 164, 4, INK); c.rbox(172, 120, 210, 160, 2, hexc(P['glass']))
        for k in range(4):
            x0 = 8 + k * 60; c.rbox(x0 - 3, 54, x0 + 63, 94, 0, INK); c.rbox(x0, 56, x0 + 60, 90, 0, hexc(P['awn']) if k % 2 == 0 else hexc(P['trim']))
        c.rbox(-4, 50, CELL + 4, 58, 0, INK)
        c.rbox(32, 6, 224, 44, 10, INK); c.rbox(38, 12, 218, 38, 6, hexc(P['awn'])); star(c, 'B', 128, 25, 14, P['shut'], ink_w=3.0)
    else:              # maison : porte centrale, deux fenetres, marches
        bricks(c, P)
        window(c, P, cx=64, top=70, w=60, h=92, shutters=False); window(c, P, cx=192, top=70, w=60, h=92, shutters=False)
        c.rbox(92, 80, 164, 258, 8, INK); c.rbox(98, 86, 158, 258, 5, hexc(P['shut'])); c.rbox(110, 100, 146, 140, 4, INK); c.rbox(114, 104, 142, 136, 2, hexc(P['glass']))
        c.rbox(78, 230, 178, 258, 0, INK); c.rbox(84, 236, 172, 258, 0, hexc(P['trim']))
    c.rbox(-4, 238, CELL + 4, CELL + 6, 0, INK)
    return c.img

def cell_roof(P):
    """Toit : 4 rangs de gros demi-cercles (tuiles) a 2 tons avec encre."""
    c = Cv(CELL); rows = 4; bh = CELL / rows; row = np.floor(c.yy / bh); v = c.yy - row * bh; X = c.xx + (row % 2) * 32; u = X % 64
    c.fill(hexc(P['roof2'])); d = np.hypot(u - 32, v - bh * 0.1) - 36; face = cov(d)
    col = np.where(((row + np.floor(X / 64)) % 2 == 0)[..., None], hexc(P['roof'])[None, None, :], lite(P['roof'], 0.22)[None, None, :])
    c.paint(cov(d - 4.5), INK); c.img = c.img * (1 - face[..., None]) + col * face[..., None]
    return c.img

def cell_blank(P):
    c = Cv(CELL); bricks(c, P); return c.img

def cell_rail(P):
    """Balcon : fond creme, lisse haute de 28 px, 4 gros barreaux de 28 px (encre + couleur)."""
    c = Cv(CELL); c.fill(hexc(P['trim'])); c.rbox(-4, -4, CELL + 4, 44, 0, INK); c.rbox(-4, 4, CELL + 4, 38, 0, hexc(P['shut']))
    for k in range(3): x = 28 + k * 82; c.rbox(x, 40, x + 36, 260, 0, INK); c.rbox(x + 5, 44, x + 31, 260, 0, hexc(P['shut']))
    return c.img

def cell_awning(P):
    c = Cv(CELL)
    for k in range(4):
        x0 = k * 64; col = hexc(P['awn']) if k % 2 == 0 else hexc('#FFFFFF'); c.rbox(x0 - 3, -4, x0 + 67, CELL + 4, 0, INK); c.rbox(x0, -4, x0 + 64, CELL + 4, 0, col)
    return c.img

def cell_sign(P):
    c = Cv(CELL); c.fill(INK); c.rbox(10, 40, 246, 216, 18, INK); c.rbox(16, 46, 240, 210, 14, hexc('#FFC93C')); c.paint(cov(c.yy - 80) * cov(sd_rbox(c.xx, c.yy, 16, 46, 240, 210, 14)), lite('#FFC93C', 0.4))
    disc(c, 'B', 128, 128, 44, P['roof'], ink_w=4.0); star(c, 'B', 128, 128, 26, '#FFFFFF', ink_w=3.0); return c.img

def cell_clock(P):
    c = Cv(CELL); c.fill(hexc(P['wall'])); c.rbox(-4, 238, CELL + 4, CELL + 6, 0, INK); disc(c, 'B', 128, 124, 100, P['trim'], ink_w=7.0); disc(c, 'B', 128, 124, 76, '#FFFFFF', ink_w=4.0)
    c.seg((128, 124), (128, 66), 12, INK); c.seg((128, 124), (170, 148), 12, INK); disc(c, 'B', 128, 124, 11, '#FFC93C', ink_w=3.0)
    for k in range(4):
        a = k * PI / 2; c.seg((128 + 58 * math.sin(a), 124 - 58 * math.cos(a)), (128 + 68 * math.sin(a), 124 - 68 * math.cos(a)), 7, INK)
    return c.img

def paint_houses_sheets():
    """Trois feuilles de meme mise en page (hsA, hsB, hsC) : seules les couleurs changent."""
    names = ['h_up', 'h_up2', 'h_ground', 'h_ground2', 'h_roof', 'h_blank', 'h_rail', 'h_awning', 'h_sign', 'h_clock', 'h_win']
    for v, P in HOUSE_PAL.items():
        sheet = np.zeros((1024, 1024, 4), np.float32); sheet[..., 3] = 1; sheet[..., :3] = 0.5
        cells = [cell_up(P, 0), cell_up(P, 1), cell_ground(P, 0), cell_ground(P, 1), cell_roof(P), cell_blank(P), cell_rail(P), cell_awning(P), cell_sign(P), cell_clock(P), cell_win(P)]
        for i, im in enumerate(cells):
            x, y = (i % 4) * CELL, (i // 4) * CELL; sheet[y:y + CELL, x:x + CELL, :3] = im; HS[names[i]] = [x, y, CELL, CELL]
        T['save_png'](os.path.join(XDIR, 'hs%s.png' % v), sheet)
    json.dump(HS, open(os.path.join(XDIR, 'hs.json'), 'w'), indent=1)

def paint_city_override(src_dir):
    """Les facades du decor (feuille city) passent aux grosses briques : fac_brick = A, fac_plaster = B, fac_block = C, fac_stucco = A (autre fenetre), shutter = boutique A, roofs = tuiles."""
    lay = json.load(open(os.path.join(src_dir, 'layout.json'))); city = T['read_png'](os.path.join(src_dir, 'city.png'))
    for key, (v, im) in {'fac_brick': ('A', cell_up(HOUSE_PAL['A'], 0)), 'fac_plaster': ('B', cell_up(HOUSE_PAL['B'], 1)), 'fac_block': ('C', cell_up(HOUSE_PAL['C'], 0)),
                         'fac_stucco': ('A', cell_up(HOUSE_PAL['A'], 1)), 'shutter': ('A', cell_ground(HOUSE_PAL['A'], 0)), 'roof_tiles': ('A', cell_roof(HOUSE_PAL['A']))}.items():
        x, y, w, h = lay['city'][key]; city[y:y + h, x:x + w, :3] = im; city[y:y + h, x:x + w, 3] = 1
    H = T['H']
    for key, im in (('asphalt_b', asphalt_cell('#34445E', '#2D3C56', marking=False)), ('grass_b', grass_cell('#4FB04C', '#78C957', '#2F8C45', 9)), ('cobble', cobble_cell())):
        x, y, w, h = lay['city'][key]; city[y:y + h, x:x + w, :3] = im; city[y:y + h, x:x + w, 3] = 1
    return city

def paint_pool_terrain(src_dir):
    lay = json.load(open(os.path.join(src_dir, 'layout.json'))); ter = T['read_png'](os.path.join(src_dir, 'terrain.png')); rng = random.Random(77)
    def put(key, im):
        x, y, w, h = lay['terrain'][key]; ter[y:y + h, x:x + w, :3] = im[..., :3]; ter[y:y + h, x:x + w, 3] = 1
    for k in ('a', 'b', 'c', 'd'): put('tile_' + k, tile_cell(k, FLOOR_A, FLOOR_B, rng))
    put('gravel', tile_cell('a', WALL_A, WALL_B, rng)); put('navy', lane_strip(FLOOR_A))
    put('coping_a', coping_cell('a')); put('coping_b', coping_cell('b'))
    H = T['H']; put('asphalt', asphalt_cell()); put('grass', grass_cell(H.get('green', '#52B848'), '#7ACB5A', H.get('greenD', '#2C8C3E'), 4))
    for k in ('a', 'b', 'c'): put('concrete_' + k, concrete_cell({'a': H.get('conc', '#DCC58E'), 'b': '#E48556', 'c': '#E6925F'}[k], H.get('concD', '#8E857A'), k))
    x, y, w, h = lay['terrain']['navy_t']; ter[y:y + h, x:x + w, :3] = lane_strip(FLOOR_A).transpose(1, 0, 2)[..., :3]
    import pool_bord; pool_bord.paint(ter, lay, T)        # lot 2 : margelle, dalles de plage (pool_bord.py)
    return ter

def build_override_dir(pal):
    """Copie tex-cartoon-test/<pal> dans tex-densite/_B1x puis repeint le sol du bassin et les facades ; ecrit aussi dd.png et les feuilles hs."""
    src = os.path.join(HERE, 'tex-cartoon-test', pal); os.makedirs(XDIR, exist_ok=True)
    for f in os.listdir(src): shutil.copyfile(os.path.join(src, f), os.path.join(XDIR, f))
    T['save_png'](os.path.join(XDIR, 'terrain.png'), paint_pool_terrain(src)); T['save_png'](os.path.join(XDIR, 'city.png'), paint_city_override(src))
    dec = T['read_png'](os.path.join(src, 'decals.png')); lay = json.load(open(os.path.join(src, 'layout.json')))
    for i, k in enumerate(('fan_a', 'fan_b', 'fan_c')): x, y, w, h = lay['decals'][k]; dec[y:y + h, x:x + w, :3] = fan_face(w, h, i)[..., :3]; dec[y:y + h, x:x + w, 3] = 1
    for i, k in enumerate(('stain_a', 'stain_b')): x, y, w, h = lay['decals'][k]; dec[y:y + h, x:x + w] = stain_cell(w, h, i)
    T['save_png'](os.path.join(XDIR, 'decals.png'), dec)
    lay = json.load(open(os.path.join(src, 'layout.json'))); pr = T['read_png'](os.path.join(src, 'props.png')); x, y, w, h = lay['props']['chainlink']; pr[y:y + h, x:x + w] = chainlink_thick(); T['save_png'](os.path.join(XDIR, 'props.png'), pr)
    paint_trees_sheet(); paint_houses_sheets()
    return XDIR

def load_layouts():
    DD.update(json.load(open(os.path.join(XDIR, 'dd.json')))); HS.update(json.load(open(os.path.join(XDIR, 'hs.json'))))

# ---------------------------------------------------------------- materiaux et surfaces des nouvelles feuilles
def install():
    import pool_bord; pool_bord.install(pool_lib)        # lot 2 : margelle, dalles de plage, flaque retiree (pool_bord.py)
    load_layouts(); pool_lib.IMGSIZE['dd'] = 1024; pool_lib.IMGSIZE['hs'] = 1024
    prev_res, prev_get = pool_lib.resolve, pool_lib.get_mat
    def res(surf):
        if surf in DD: return 'dd', DD[surf]
        if surf in HS: return 'hs', HS[surf]
        return prev_res(surf)
    def mat(key, path, alpha):
        m = bpy.data.materials.new('M_' + key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); tx = nt.nodes.new('ShaderNodeTexImage')
        tx.image = bpy.data.images.load(path); tx.interpolation = 'Linear'; bs.inputs['Roughness'].default_value = 0.88
        for n in ('Specular IOR Level', 'Specular'):
            if n in bs.inputs: bs.inputs[n].default_value = 0.12
        nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
        if alpha:
            nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
            try: m.surface_render_method = 'DITHERED'
            except Exception: pass
        nt.links.new(bs.outputs[0], out.inputs[0]); MATS[key] = m; return m
    def getm(key):
        if key in MATS and key in ('dd', 'hs'): return MATS[key]
        if key == 'dd': return mat('dd', os.path.join(XDIR, 'dd.png'), True)
        if key == 'hs': return mat('hs', os.path.join(XDIR, 'hsA.png'), False)
        return prev_get(key)
    pool_lib.resolve = res; pool_lib.get_mat = getm

def hs_variant_mat(v):
    key = 'hs' + v
    if key not in MATS:
        m0 = MATS['hs']; m = m0.copy(); m.name = 'M_hs' + v
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE': n.image = bpy.data.images.load(os.path.join(XDIR, 'hs%s.png' % v))
        MATS[key] = m
    return MATS[key]

# ================================================================== geometrie : UV a la main (feuillage, troncs)
def _m(t): return 0.032 + t * 0.936      # retrait de 8 px dans la case (pas de melange avec la case voisine de la feuille)

def _uv_set(A, f, rect, uv_of, slot):
    f.material_index = slot; x, y, w, h = rect
    for l in f.loops:
        u, v = uv_of(l.vert.co); l[A.uvl].uv = ((x + _m(u) * w) / 1024, 1 - (y + _m(v) * h) / 1024)

def blob(A, c, radii, cell, seg=8, rings=4, rot=(0, 0, 0)):
    """Paquet de feuillage : sphere deformee, UV = tour (u) et hauteur (v) pour que les 3 tons suivent la forme."""
    key, rect = pool_lib.resolve(cell); slot = A._slot(key)
    r = bmesh.ops.create_uvsphere(A.bm, u_segments=seg, v_segments=rings, radius=1.0)
    from mathutils import Matrix, Euler
    S = Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0)); M = Matrix.Translation(c) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ S
    bmesh.ops.transform(A.bm, matrix=M, verts=r['verts']); fs = A._faces(r['verts']); zc = c.z; rz = radii[2]
    cxy = (c.x, c.y)
    for f in fs:
        us = []; uvs = []
        for l in f.loops:
            co = l.vert.co; u = 0.5 + math.atan2(co.y - cxy[1], co.x - cxy[0]) / (2 * PI); v = 0.5 - (co.z - zc) / (2 * rz); us.append(u); uvs.append([min(0.999, u), min(1, max(0, v))])
        if max(us) - min(us) > 0.5:
            for q in uvs:
                if q[0] < 0.5: q[0] = 0.999
        f.material_index = slot; x, y, w, h = rect
        for l, (u, v) in zip(f.loops, uvs): l[A.uvl].uv = ((x + _m(u) * w) / 1024, 1 - (y + _m(v) * h) / 1024)
    return A

def cone_leaf(A, base, r, h, cell, seg=8, r2=0.0):
    """Etage de sapin : cone ouvert dessous, UV = tour et hauteur."""
    key, rect = pool_lib.resolve(cell); slot = A._slot(key)
    top = V(base.x, base.y, base.z + h); ring = [A.bm.verts.new(V(base.x + r * math.cos(2 * PI * i / seg), base.y + r * math.sin(2 * PI * i / seg), base.z)) for i in range(seg)]
    ring2 = [A.bm.verts.new(V(base.x + r2 * math.cos(2 * PI * i / seg), base.y + r2 * math.sin(2 * PI * i / seg), base.z + h)) for i in range(seg)]
    x, y, w, hh = rect
    for i in range(seg):
        j = (i + 1) % seg; f = A.bm.faces.new((ring[i], ring[j], ring2[j], ring2[i])); f.material_index = slot
        for l, (u, v) in zip(f.loops, ((i / seg, 1.0), ((i + 1) / seg, 1.0), ((i + 1) / seg, 0.0), (i / seg, 0.0))): l[A.uvl].uv = ((x + _m(min(u, 0.999)) * w) / 1024, 1 - (y + _m(v) * hh) / 1024)
    cap = A.bm.faces.new(list(reversed(ring))); cap.material_index = slot
    for l in cap.loops: l[A.uvl].uv = ((x + 0.5 * w) / 1024, 1 - (y + 0.93 * hh) / 1024)
    return A

def sweep(A, pts, radii, cell, sides=8, vrep=1.0, twist=0.0):
    """Tronc : tube le long d'une courbe (epais et tordu), UV = tour et longueur (grandes rayures d'ecorce ou anneaux de palmier)."""
    key, rect = pool_lib.resolve(cell); slot = A._slot(key); x, y, w, h = rect
    rings = []; n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.cross(V(0, 0, 1) if abs(t.z) < 0.95 else V(1, 0, 0)).normalized(); b = t.cross(a).normalized()
        row = [A.bm.verts.new(p + (a * math.cos(2 * PI * j / sides + twist * i) + b * math.sin(2 * PI * j / sides + twist * i)) * radii[i] * (1 + 0.12 * math.sin(3 * j + i))) for j in range(sides)]
        rings.append(row)
    for i in range(n - 1):
        for j in range(sides):
            k = (j + 1) % sides; f = A.bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j])); f.material_index = slot
            uu = (j / sides, (j + 1) / sides); vv = (i / (n - 1) * vrep, (i + 1) / (n - 1) * vrep)
            for l, (u, v) in zip(f.loops, ((uu[0], vv[0]), (uu[1], vv[0]), (uu[1], vv[1]), (uu[0], vv[1]))): l[A.uvl].uv = ((x + _m(min(u, 0.999)) * w) / 1024, 1 - (y + _m(min(v, 0.999)) * h) / 1024)
    return A

def ground_shadow(A, cx, cy, rx, ry):
    A.quad_uv([V(cx - rx, cy - ry, 0.02), V(cx + rx, cy - ry, 0.02), V(cx + rx, cy + ry, 0.02), V(cx - rx, cy + ry, 0.02)], 'dd_shadow', [(0, 1), (1, 1), (1, 0), (0, 0)])

# ================================================================== arbres (origine au pied, z haut)
def platane(swing=False):
    """Platane rond et trapu : tronc epais et tordu, 5 gros paquets de feuillage de tailles differentes, fruits ; avec balancoire et nichoir en variante."""
    A = Acc(); ground_shadow(A, 0.4, -0.2, 3.4, 2.7)
    sweep(A, [V(0, 0, 0), V(0.3, 0.12, 1.1), V(-0.2, 0.25, 2.2), V(0.12, 0.0, 3.3), V(0.0, -0.1, 4.2)], [0.72, 0.58, 0.5, 0.42, 0.36], 'dd_bark', sides=8, vrep=1.0, twist=0.25)
    sweep(A, [V(0.1, 0.0, 2.6), V(1.1, 0.15, 3.3), V(2.0, 0.25, 3.7)], [0.26, 0.2, 0.15], 'dd_bark', sides=6)
    for c, r, cell in (((0.0, 0.0, 5.4), (2.1, 1.9, 1.6), 'dd_leaf_g'), ((1.9, 0.4, 4.7), (1.5, 1.4, 1.1), 'dd_leaf_l'), ((-1.8, -0.4, 5.0), (1.6, 1.5, 1.2), 'dd_leaf_g'),
                       ((0.5, -1.2, 6.6), (1.2, 1.1, 1.0), 'dd_leaf_l'), ((-0.4, 1.1, 6.3), (1.1, 1.0, 0.9), 'dd_leaf_g')): blob(A, V(*c), r, cell, seg=8, rings=4)
    for p in ((1.5, -1.3, 5.2), (-1.9, -1.2, 4.6), (0.4, 1.9, 5.6), (-0.2, -1.8, 6.1), (2.6, 0.6, 4.0)): A.sphere(0.17, V(*p), 'd_yellow_dots', seg=5, rings=3)
    if swing:
        A.box((0.34, 0.34, 0.4), (0.62, -0.5, 1.7), 'd_wood'); A.poly([V(0.38, -0.7, 1.9), V(0.86, -0.7, 1.9), V(0.62, -0.5, 2.18)], 'd_yellow_stripe', double=True); A.box((0.1, 0.06, 0.12), (0.62, -0.7, 1.7), 'rubber')
        A.tube(V(1.7, 0.2, 3.5), V(1.7, 0.2, 0.95), 0.025, 'white', seg=4, caps=False); A.tube(V(2.3, 0.2, 3.6), V(2.3, 0.2, 0.95), 0.025, 'white', seg=4, caps=False)
        A.box((0.78, 0.26, 0.07), (2.0, 0.2, 0.9), 'd_yellow_stripe')
    return A

def palmier():
    """Palmier court et epais : tronc courbe a anneaux, 7 palmes en gros paquets 3 tons qui retombent, noix de coco."""
    A = Acc(); ground_shadow(A, 0.3, 0.0, 2.6, 2.0)
    sweep(A, [V(0, 0, 0), V(0.3, 0.1, 0.9), V(0.7, 0.0, 1.8), V(0.8, -0.15, 2.7), V(0.6, -0.2, 3.5)], [0.52, 0.42, 0.36, 0.32, 0.3], 'dd_palm', sides=8, vrep=1.0, twist=0.0)
    top = V(0.6, -0.2, 3.7)
    for k in range(7):
        a = 2 * PI * k / 7 + 0.3; d = V(math.cos(a), math.sin(a), 0)
        blob(A, top + d * 1.15 + V(0, 0, -0.18 - 0.05 * (k % 3)), (1.45, 0.36, 0.12), 'dd_leaf_l' if k % 2 else 'dd_leaf_g', seg=6, rings=3, rot=(0, 0.35 + 0.1 * (k % 3), a))
    for k in range(3): A.sphere(0.2, top + V(0.2 * math.cos(k * 2.1), 0.2 * math.sin(k * 2.1), -0.28), 'd_wood', seg=5, rings=3)
    return A

def sapin():
    """Sapin en etages : 4 etages de cones decales (3 tons, zigzags), tronc court, boules jaunes et blanches, etoile."""
    A = Acc(); ground_shadow(A, 0.2, 0.0, 2.6, 2.2)
    sweep(A, [V(0, 0, 0), V(0.05, 0, 0.8), V(0, 0, 1.6)], [0.36, 0.3, 0.26], 'dd_bark', sides=6)
    z = 1.1
    for i, (r, h) in enumerate(((2.2, 1.9), (1.75, 1.7), (1.3, 1.5), (0.85, 1.3))):
        cone_leaf(A, V(0.12 * (i % 2), 0.0, z), r, h, 'dd_leaf_d', seg=8, r2=0.12); z += h * 0.62
    for k, (x, y, zz) in enumerate(((1.7, 0.2, 1.3), (-1.3, 0.9, 1.5), (0.3, -1.35, 2.5), (-0.5, 0.8, 3.1), (0.5, 0.3, 4.1))): A.sphere(0.17, V(x, y, zz), 'd_yellow_dots' if k % 2 else 'd_cream_stars', seg=5, rings=3)
    A.sphere(0.2, V(0.1, 0, z + 0.55), 'd_yellow_stripe', seg=5, rings=3)
    return A

def arbuste():
    """Arbuste fleuri : 4 gros buissons bas de tailles differentes, fleurs blanches et jaunes (peintes + quelques boules)."""
    A = Acc(); ground_shadow(A, 0.2, 0.0, 2.3, 1.6)
    for c, r in (((0, 0, 0.7), (1.2, 1.05, 0.8)), ((1.1, 0.3, 0.55), (0.9, 0.85, 0.6)), ((-1.0, -0.2, 0.6), (0.95, 0.9, 0.65)), ((0.2, 0.9, 0.5), (0.75, 0.7, 0.5))): blob(A, V(*c), r, 'dd_leaf_f', seg=8, rings=4)
    for k, (x, y, z) in enumerate(((0.5, -0.8, 1.0), (-1.2, -0.6, 1.0), (1.7, 0.0, 0.9), (-0.2, 0.6, 1.4), (0.9, 1.0, 0.9), (-0.7, 0.8, 1.0))): A.sphere(0.13, V(x, y, z), 'd_cream_stars' if k % 2 else 'd_yellow_dots', seg=5, rings=3)
    return A

# ================================================================== maisons (origine au centre, facade vers -y local, arriere sans mur)
def wall_modules(A, ox, oy, rx, ry, L, nz, cells, z0=0.0, ground=None):
    """Mur de modules de 4 m : cells[floor] = nom de cellule ; ground = cellule du rez-de-chaussee."""
    nm = max(1, int(math.ceil(L / 4.0 - 1e-6)))
    for fl in range(nz):
        for m in range(nm):
            u0 = m * 4.0; u1 = min(L, u0 + 4.0); uf = (u1 - u0) / 4.0; cell = ground if (fl == 0 and ground) else cells[(fl + m) % len(cells)]
            p0 = V(ox + rx * u0, oy + ry * u0, z0 + fl * 4.0); p1 = V(ox + rx * u1, oy + ry * u1, z0 + fl * 4.0)
            A.quad_uv([p0, p1, V(p1.x, p1.y, z0 + fl * 4.0 + 4.0), V(p0.x, p0.y, z0 + fl * 4.0 + 4.0)], cell, [(0, 1), (uf, 1), (uf, 0), (0, 0)])

def box_body(A, w, d, nz, ground, up=('h_up', 'h_up2'), side=('h_up', 'h_up2'), front_only_ground=True):
    wall_modules(A, -w / 2, -d / 2, 1, 0, w, nz, up, ground=ground)                         # facade
    wall_modules(A, w / 2, -d / 2, 0, 1, d, nz, side, ground=None)                           # flanc droit
    wall_modules(A, -w / 2, d / 2, 0, -1, d, nz, side, ground=None)                          # flanc gauche (sens inverse)
    return nz * 4.0

def quad(A, p, cell, uvs=((0, 1), (1, 1), (1, 0), (0, 0))): A.quad_uv(list(p), cell, list(uvs))

def gable_roof(A, w, d, h, rh, overhang=0.5, axis='x', cell='h_roof'):
    """Toit a deux pentes (faitage le long de x, ou de y) + pignons triangulaires sur les murs."""
    o = overhang
    if axis == 'x':
        quad(A, (V(-w / 2 - o, -d / 2 - o, h), V(w / 2 + o, -d / 2 - o, h), V(w / 2 + o, 0, h + rh), V(-w / 2 - o, 0, h + rh)), cell)
        quad(A, (V(-w / 2 - o, d / 2 + o, h), V(-w / 2 - o, 0, h + rh), V(w / 2 + o, 0, h + rh), V(w / 2 + o, d / 2 + o, h)), cell)
        for sx in (-1, 1): A.poly([V(sx * w / 2, -d / 2, h), V(sx * w / 2, d / 2, h), V(sx * w / 2, 0, h + rh)][::sx], 'h_blank', double=True)
    else:
        quad(A, (V(-w / 2 - o, -d / 2 - o, h), V(0, -d / 2 - o, h + rh), V(0, d / 2 + o, h + rh), V(-w / 2 - o, d / 2 + o, h)), cell)
        quad(A, (V(w / 2 + o, -d / 2 - o, h), V(w / 2 + o, d / 2 + o, h), V(0, d / 2 + o, h + rh), V(0, -d / 2 - o, h + rh)), cell)
        A.quad_uv([V(-w / 2, -d / 2, h), V(w / 2, -d / 2, h), V(0, -d / 2, h + rh), V(0, -d / 2, h + rh)], 'h_up', [(0, 1), (1, 1), (0.5, 0.45), (0.5, 0.45)])

def hip_roof(A, w, d, h, rh, cell='h_roof', o=0.4, inset=0.28):
    x, y = w / 2 + o, d / 2 + o; ix, iy = x * inset, y * inset; z = h + rh
    quad(A, (V(-x, -y, h), V(x, -y, h), V(ix, -iy, z), V(-ix, -iy, z)), cell); quad(A, (V(x, -y, h), V(x, y, h), V(ix, iy, z), V(ix, -iy, z)), cell)
    quad(A, (V(x, y, h), V(-x, y, h), V(-ix, iy, z), V(ix, iy, z)), cell); quad(A, (V(-x, y, h), V(-x, -y, h), V(-ix, -iy, z), V(-ix, iy, z)), cell)
    quad(A, (V(-ix, -iy, z), V(ix, -iy, z), V(ix, iy, z), V(-ix, iy, z)), cell)

def flat_roof(A, w, d, h, parapet=0.6):
    quad(A, (V(-w / 2, -d / 2, h), V(w / 2, -d / 2, h), V(w / 2, d / 2, h), V(-w / 2, d / 2, h)), 'h_blank')
    A.box((w + 0.3, 0.3, parapet), (0, -d / 2 - 0.05, h + parapet / 2), 'h_blank'); A.box((0.3, d, parapet), (-w / 2 - 0.05, 0, h + parapet / 2), 'h_blank'); A.box((0.3, d, parapet), (w / 2 + 0.05, 0, h + parapet / 2), 'h_blank')

def balcony(A, cx, z, w=3.0, d=1.1, awning=True):
    A.box((w, d, 0.18), (cx, -d / 2 - 0.0, z), 'h_blank')
    A.box((w, 0.08, 0.95), (cx, -d - 0.04, z + 0.55), 'h_rail'); A.box((0.08, d, 0.95), (cx - w / 2, -d / 2, z + 0.55), 'h_rail'); A.box((0.08, d, 0.95), (cx + w / 2, -d / 2, z + 0.55), 'h_rail')
    if awning: quad(A, (V(cx - w / 2, -0.05, z + 2.5), V(cx + w / 2, -0.05, z + 2.5), V(cx + w / 2, -d - 0.3, z + 1.9), V(cx - w / 2, -d - 0.3, z + 1.9)), 'h_awning')

def chimney(A, x, y, z, s=0.9, hgt=1.8): A.box((s, s, hgt), (x, y, z + hgt / 2), 'h_blank'); A.box((s + 0.2, s + 0.2, 0.18), (x, y, z + hgt), 'h_blank')
def antenna(A, x, y, z):
    A.tube(V(x, y, z), V(x, y, z + 3.2), 0.05, 'steel', seg=4, caps=False); A.tube(V(x - 0.7, y, z + 2.8), V(x + 0.7, y, z + 2.8), 0.04, 'steel', seg=4, caps=False); A.tube(V(x - 0.5, y, z + 2.1), V(x + 0.5, y, z + 2.1), 0.04, 'steel', seg=4, caps=False)
def laundry(A, p0, p1):
    A.tube(p0, p1, 0.02, 'white', seg=4, caps=False); cols = ('d_yellow_stripe', 'd_sky_dots', 'd_cream_stars', 'd_teal_stripe', 'd_yellow_dots')
    for k in range(5):
        t = (k + 0.5) / 5; p = p0.lerp(p1, t); A.box((0.5, 0.04, 0.6), (p.x, p.y, p.z - 0.32), cols[k], rot=(0, 0, 0))
def water_tank(A, x, y, z):
    for sx in (-0.7, 0.7):
        for sy in (-0.7, 0.7): A.tube(V(x + sx, y + sy, z), V(x + sx, y + sy, z + 1.4), 0.07, 'wood', seg=4, caps=False)
    A.cyl(1.05, 1.05, 1.6, (x, y, z + 2.2), 'd_blue_stripe', seg=8); A.cone(1.15, 0.8, (x, y, z + 3.4), 'd_yellow_stripe', seg=8, r2=0.05)

def m1_pignon():
    A = Acc(); w, d, nz = 8.0, 9.0, 2; h = box_body(A, w, d, nz, 'h_ground2'); gable_roof(A, w, d, h, 2.8, axis='x'); chimney(A, 2.2, 1.0, h + 2.4, hgt=1.6); antenna(A, -2.0, 0.5, h + 2.3); return A
def tower_cyl(A, cx, cy, r, ztop, cell, seg=8):
    """Tour ronde : une quad par pan et par etage de 4 m, UV = un module de brique (plus de texture etiree sur 12 m, cause des taches sombres)."""
    nz = int(math.ceil(ztop / 4.0 - 1e-6))
    for i in range(seg):
        a0 = 2 * PI * (i + 0.5) / seg; a1 = 2 * PI * (i + 1.5) / seg; p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0)); p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        wl = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); uf = min(1.0, wl / 4.0)
        for fl in range(nz):
            z0 = fl * 4.0; z1 = min(ztop, z0 + 4.0); vf = (z1 - z0) / 4.0
            A.quad_uv([V(p0[0], p0[1], z0), V(p1[0], p1[1], z0), V(p1[0], p1[1], z1), V(p0[0], p0[1], z1)], cell, [(0, 1), (uf, 1), (uf, 1 - vf), (0, 1 - vf)])

def m2_tourelle():
    A = Acc(); w, d, nz = 8.0, 8.0, 3; h = box_body(A, w, d, nz, 'h_ground2'); flat_roof(A, w, d, h)
    tower_cyl(A, -w / 2 - 0.3, -d / 2 - 0.3, 1.9, h + 3.6, 'h_blank', seg=8); A.cone(2.3, 3.0, (-w / 2 - 0.3, -d / 2 - 0.3, h + 3.6 + 1.5), 'h_roof', seg=8, r2=0.1); A.sphere(0.25, V(-w / 2 - 0.3, -d / 2 - 0.3, h + 5.3), 'd_yellow_stripe', seg=5, rings=3)
    for k in range(3): quad(A, (V(-w / 2 - 0.3 - 0.9, -d / 2 - 2.06, 1.6 + k * 4.0), V(-w / 2 - 0.3 + 0.9, -d / 2 - 2.06, 1.6 + k * 4.0), V(-w / 2 - 0.3 + 0.9, -d / 2 - 2.06, 3.9 + k * 4.0), V(-w / 2 - 0.3 - 0.9, -d / 2 - 2.06, 3.9 + k * 4.0)), 'h_win', ((0, 1), (1, 1), (1, 0), (0, 0)))
    antenna(A, 2.0, 0.0, h + 0.6); return A
def m3_mansarde():
    A = Acc(); w, d, nz = 8.0, 8.0, 3; h = box_body(A, w, d, nz, 'h_ground'); hip_roof(A, w, d, h, 1.8, inset=0.78, o=0.3); hip_roof(A, w * 0.62, d * 0.62, h + 1.8, 1.6, inset=0.45, o=0.0)
    for sx in (-1.8, 1.8):
        A.box((1.5, 1.2, 1.4), (sx, -d / 2 * 0.62 - 0.4, h + 0.9), 'h_up'); quad(A, (V(sx - 0.95, -d / 2 * 0.62 - 1.0, h + 1.55), V(sx + 0.95, -d / 2 * 0.62 - 1.0, h + 1.55), V(sx + 0.95, -d / 2 * 0.62 + 0.3, h + 2.35), V(sx - 0.95, -d / 2 * 0.62 + 0.3, h + 2.35)), 'h_roof')
    chimney(A, 2.6, 1.5, h + 1.4, hgt=1.8); return A
def m4_chateau_eau():
    A = Acc(); w, d, nz = 8.0, 9.0, 2; h = box_body(A, w, d, nz, 'h_ground'); flat_roof(A, w, d, h); water_tank(A, -1.8, 1.0, h); antenna(A, 2.6, -1.5, h + 0.6)
    A.box((1.4, 1.1, 0.9), (2.6, 2.0, h + 0.45), 'steel'); return A
def m5_boutique():
    A = Acc(); w, d, nz = 12.0, 8.0, 1; h = box_body(A, w, d, nz, 'h_ground'); flat_roof(A, w, d, h, 0.9)
    quad(A, (V(-w / 2, -0.1 - d / 2, h - 0.2), V(w / 2, -0.1 - d / 2, h - 0.2), V(w / 2, -d / 2 - 1.5, h - 1.0), V(-w / 2, -d / 2 - 1.5, h - 1.0)), 'h_awning')
    for sx in (-3.0, 3.0): A.tube(V(sx, -d / 2, h + 0.9), V(sx, -d / 2, h + 3.0), 0.12, 'wood', seg=4, caps=False)
    A.box((8.0, 0.3, 2.4), (0, -d / 2, h + 3.2), 'h_sign'); return A
def m6_etroit():
    A = Acc(); w, d, nz = 6.0, 7.0, 4; h = box_body(A, w, d, nz, 'h_ground2', up=('h_up2', 'h_up'), side=('h_up',))
    quad(A, (V(-w / 2 - 0.4, -d / 2 - 0.4, h), V(w / 2 + 0.4, -d / 2 - 0.4, h), V(w / 2 + 0.4, d / 2 + 0.4, h + 2.2), V(-w / 2 - 0.4, d / 2 + 0.4, h + 2.2)), 'h_roof')
    A.poly([V(-w / 2, -d / 2, h), V(-w / 2, d / 2, h), V(-w / 2, d / 2, h + 2.2)], 'h_blank', double=True); A.poly([V(w / 2, -d / 2, h), V(w / 2, d / 2, h), V(w / 2, d / 2, h + 2.2)][::-1], 'h_blank', double=True)
    balcony(A, 0, 4.6, 3.2, 1.0, awning=False); balcony(A, 0, 8.6, 3.2, 1.0, awning=True); chimney(A, -1.6, 2.0, h + 1.8, hgt=1.2); return A
def m7_balcon():
    A = Acc(); w, d, nz = 8.0, 8.0, 2; h = box_body(A, w, d, nz, 'h_ground2'); gable_roof(A, w, d, h, 2.4, axis='y')
    balcony(A, 0, 4.0, 3.6, 1.2, awning=True); laundry(A, V(-3.9, -d / 2 - 0.6, 6.2), V(-1.2, -d / 2 - 0.6, 6.2)); chimney(A, 2.4, 1.0, h + 1.8, hgt=1.4); return A
def m8_clocher():
    A = Acc(); w, d, nz = 8.0, 8.0, 3; h = box_body(A, w, d, nz, 'h_ground'); flat_roof(A, w, d, h, 0.5)
    A.box((3.4, 3.4, 4.6), (0, -1.0, h + 2.3), 'h_blank'); 
    quad(A, (V(-2.0, -2.7, h + 4.6), V(2.0, -2.7, h + 4.6), V(0.0, -1.0, h + 7.4), V(0.0, -1.0, h + 7.4)), 'h_roof'); quad(A, (V(2.0, -2.7, h + 4.6), V(2.0, 0.7, h + 4.6), V(0.0, -1.0, h + 7.4), V(0.0, -1.0, h + 7.4)), 'h_roof')
    quad(A, (V(2.0, 0.7, h + 4.6), V(-2.0, 0.7, h + 4.6), V(0.0, -1.0, h + 7.4), V(0.0, -1.0, h + 7.4)), 'h_roof'); quad(A, (V(-2.0, 0.7, h + 4.6), V(-2.0, -2.7, h + 4.6), V(0.0, -1.0, h + 7.4), V(0.0, -1.0, h + 7.4)), 'h_roof')
    quad(A, (V(-1.4, -2.72, h + 1.4), V(1.4, -2.72, h + 1.4), V(1.4, -2.72, h + 4.2), V(-1.4, -2.72, h + 4.2)), 'h_clock'); A.sphere(0.25, V(0, -1.0, h + 7.6), 'd_yellow_stripe', seg=5, rings=3); return A

MODELS = [m1_pignon, m2_tourelle, m3_mansarde, m4_chateau_eau, m5_boutique, m6_etroit, m7_balcon, m8_clocher]
MODEL_W = [8, 8, 8, 8, 12, 6, 8, 8]
