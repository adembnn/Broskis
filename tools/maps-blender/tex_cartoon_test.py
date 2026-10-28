"""PASSE 3 (decision d'Adem : on garde la direction B, mais « c'est pas cense etre rose une piscine ») : le script ne construit plus que B1 et B2, deux palettes
SANS ROSE NI VIOLET, joyeuses et credibles pour une piscine municipale la nuit (aqua clair, joints blancs, lignes de nage bleu franc a tirets, margelle sable, beton gris chaud,
herbe verte, ciel bleu profond -> turquoise sombre, briques chaudes, fenetres jaunes). B1 = aqua classique ; B2 = memes bases, accents chauds (moutarde, corail) plus marques.
Les anciens A et C (et l'ancien B rose, rendu sous rendus-textures/B) restent dans le depot comme historique ; leurs branches de code ci-dessous ne sont plus lancees.

Historique, passe 1-2 : test de textures cartoon pour la piscine (ticket #13) : 3 directions sur le MEME morceau de scene, meme lumiere, memes cameras.
  A = « Fall Guys »    aplats satures, degrade peint doux, formes enormes et arrondies, lumiere/ombre peintes
  B = « Brawl Stars »  trait d'encre epais integre, 3 tons nets (base, ombre teintee, eclat), motifs autocollants
  C = « Overcooked »   peinture simple, joints epais dessines (briques x3, carreaux de 1 m), rayures et pois en gros
Version « coloree, accessible » (consigne d'Adem + rapport R-J) : 4 familles de teinte (creme/jaune, turquoise, rose, bleu nuit), sol creme tres clair, AUCUNE saleté (elle devient confettis,
etoiles, rayures, pois), le rouge-orange n'existe que sur le heros, la ligne de nage est aussi une forme (tirets).
Personnages : essai R-J (heros #CF4A0A, bots bleus, boss encre + or) ; l'ancien jeu (#E0452B, bots jaunes) est rendu en comparaison (« avant »).
Surfaces retexturees : (1) carrelage du bassin, lignes de nage, margelle ; (2) facades (brique, crepi, parpaing, stuc + fenetres + toits) ;
(3) beton de la plage et grillage. Tout le reste (asphalte, herbe, bois, acier, decalques de panneaux) reste celui de pool-tex.
Aucun fichier telecharge : tout est fabrique en numpy (aucun bruit fin ni grain : seulement des formes, des degrades et des taches larges).
Reproductible dans le jeu : chaque materiau = une image (feuilles terrain/props/city de 1024 px) ; aucun effet reserve a Blender.

Lancer (depuis ce dossier) :
  blender -b --factory-startup --python tex_cartoon_test.py -- tex          # ecrit les textures de A, B, C dans tex-cartoon-test/
  blender -b --factory-startup --python tex_cartoon_test.py -- render [AVANT A B C] [--fast]   # rend (defaut : les 4)
Sorties :  tex-cartoon-test/{A,B,C}/{terrain,props,city}.png + layout.json
           reports/arenes-v1/style/rendus-textures/{AVANT,A,B,C}/{combat1_1600,combat1_832x384,large_facade_bassin,masque_heros}.png
Ne modifie aucun script ni aucune sortie de la piscine ou du gymnase existants (pool.py est lu et execute en memoire, sans sa derniere ligne).
"""
import bpy, os, sys, json, math, shutil, time
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(HERE, 'pool-tex')
TEXOUT = os.path.join(HERE, 'tex-cartoon-test')
RENDOUT = os.path.join(REPO, 'reports', 'arenes-v1', 'style', 'rendus-textures')
CELL = 256
STYLES = ('B1', 'B2')

# ================================================================== outils de dessin (numpy pur, aucun bruit fin)
def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def cov(d, w=1.0):
    """Couverture anti-aliasee depuis une distance signee en pixels (negative = dedans)."""
    return np.clip(0.5 - d / w, 0, 1).astype(np.float32)

def sd_rbox(xx, yy, x0, y0, x1, y1, r):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = np.abs(xx - cx) - hx, np.abs(yy - cy) - hy
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def _vn(n, cx, cy, rng):
    g = rng.random((cy, cx))
    ys = (np.arange(n) + 0.5) / n * cy; xs = (np.arange(n) + 0.5) / n * cx
    y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
    fy = sstep(ys - y0, 0, 1)[:, None]; fx = sstep(xs - x0, 0, 1)[None, :]
    y0 %= cy; x0 %= cx; y1 = (y0 + 1) % cy; x1 = (x0 + 1) % cx
    a = g[y0[:, None], x0[None, :]]; b = g[y0[:, None], x1[None, :]]; c = g[y1[:, None], x0[None, :]]; d = g[y1[:, None], x1[None, :]]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def blobs(n, rng, base, cover, soft=0.012, octv=2, aniso=(1, 1)):
    """Grosses taches de bord net : bruit de valeur tres basse frequence (base <= 4, 2 octaves) puis seuil. `cover` = part du carre couverte."""
    f = np.zeros((n, n)); amp = 1.0; tot = 0.0; fr = base
    for _ in range(octv):
        f += amp * _vn(n, max(1, int(fr * aniso[0])), max(1, int(fr * aniso[1])), rng); tot += amp; amp *= 0.5; fr *= 2
    f /= tot; thr = np.quantile(f, 1 - cover)
    return sstep(f, thr - soft, thr + soft).astype(np.float32)

class Cv:
    def __init__(s, h, w=None):
        s.h = h; s.w = w or h
        s.yy, s.xx = [a.astype(np.float32) + 0.5 for a in np.mgrid[0:s.h, 0:s.w]]
        s.img = np.zeros((s.h, s.w, 3), np.float32)
    def fill(s, c): s.img[:] = c
    def paint(s, m, c, a=1.0):
        m = (m * a)[..., None]; s.img = s.img * (1 - m) + np.asarray(c, np.float32) * m
    def vgrad(s, c0, c1, y0=0, y1=None, mask=None):
        y1 = y1 if y1 is not None else s.h; t = np.clip((s.yy - y0) / max(1e-6, (y1 - y0)), 0, 1)
        g = c0[None, None, :] * (1 - t[..., None]) + c1[None, None, :] * t[..., None]
        m = np.ones((s.h, s.w), np.float32) if mask is None else mask
        s.img = s.img * (1 - m[..., None]) + g * m[..., None]
    def rbox(s, x0, y0, x1, y1, r, c, a=1.0, w=1.0): s.paint(cov(sd_rbox(s.xx, s.yy, x0, y0, x1, y1, r), w), c, a)
    def rring(s, x0, y0, x1, y1, r, t, c, a=1.0):
        d = sd_rbox(s.xx, s.yy, x0, y0, x1, y1, r); s.paint(cov(np.abs(d + t / 2) - t / 2), c, a)
    def seg(s, p0, p1, w, c, a=1.0):
        p0 = np.array(p0, np.float32); p1 = np.array(p1, np.float32); d = p1 - p0; L2 = float(d @ d)
        px, py = s.xx - p0[0], s.yy - p0[1]; t = np.clip((px * d[0] + py * d[1]) / L2, 0, 1)
        s.paint(cov(np.hypot(px - t * d[0], py - t * d[1]) - w / 2), c, a)
    def poly(s, pts, c, a=1.0):
        """Polygone CONVEXE (distance max aux aretes)."""
        pts = [np.array(p, np.float32) for p in pts]; area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        sg = 1 if area > 0 else -1; d = np.full((s.h, s.w), -1e9, np.float32)
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]; e = q - p; nrm = np.array([e[1], -e[0]]) / (np.hypot(*e) + 1e-9) * sg
            d = np.maximum(d, (s.xx - p[0]) * nrm[0] + (s.yy - p[1]) * nrm[1])
        s.paint(cov(d), c, a)

def lerp3(a, b, t):
    return a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None]

# ================================================================== teintes : deux palettes B1 / B2, sans rose ni violet (consigne d'Adem + rapport R-J : >= 4 familles de teinte)
# familles : aqua/cyan (bassin), bleu (lignes de nage, ciel), sable/jaune/ocre (margelle, accents), vert (herbe), orange-brique (facades, accents corail).
# Voies d'acteurs reservees (essai valide par Adem) : heros orange vermillon #CF4A0A, bots bleus, boss encre + or : le decor n'y entre pas
# (les briques sont plus brunes et moins saturees que le heros ; le corail n'apparait que sur de petits accents clairs).
PAL = {}
PAL['B1'] = dict(
    floor='#7EDCEE', floor2='#76D8EC', joint='#BDEEF8',                           # carrelage aqua clair, joints blancs
    teal='#1FB5C9', tealL='#8FE0E8', tealD='#0E7C95',                              # murs du bassin : cyan moyen
    cream='#FBF1D0', sand='#EDC36E', sandD='#E0AB52', mustard='#F2B01E', yellow='#FFC93C', yellowL='#FFD166', white='#FFFFFF',
    coral='#FF6F5B', blue='#1E64D8', blueL='#5AA8EA', navy='#1B2A6B', navyD='#14215E',
    conc='#DCC58E', conc2='#D2BA82', concD='#8E857A',                              # plage de beton : gris chaud clair
    green='#3DB04B', greenD='#2C8C3E',
    brick='#D05A27', ochre='#E8A02E', blockc='#F0D18A', terra='#DE7A38', rust='#A8472A', dirt='#C98A3F', cobble='#B5603A',
    frame='#FFF1CF', slab='#EBCB8B', glass0='#FFD25E', glass1='#FFB62E', glassHi='#FFF3B8',
    hatch='#F2B01E', fabric='#FF6F5B', fabric2='#F2B01E', door='#FFC93C', woodc='#F2B01E', cloud='#5FB4CF',
    sky=('#12206A', '#1A3585', '#1B4AA0', '#13709A', '#0E7A95'),
    copeA=('sand', 'cream'), copeB=('sandD', 'cream'),
    tconf={'a': ('blueL', 'white', 'yellowL'), 'b': ('white', 'blueL', 'yellowL'), 'c': ('yellowL', 'white', 'blueL'), 'd': ('blueL', 'white', 'yellowL')},
    cconf={'a': ('white', 'yellowL', 'tealL'), 'b': ('white', 'sand', 'yellowL'), 'c': ('white', 'yellowL', 'tealL')})
PAL['B2'] = dict(PAL['B1'])
PAL['B2'].update(
    floor='#74DAEC', conc='#E2C78C', conc2='#D8BB80', green='#52B848', greenD='#3A9440',
    brick='#D65F26', ochre='#F0A92E', blockc='#F4D68C', terra='#E47A30', door='#FF6F5B', hatch='#FF6F5B', fabric='#FF6F5B', fabric2='#F2B01E', woodc='#F2B01E',
    copeA=('sand', 'mustard'), copeB=('mustard', 'cream'),
    tconf={'a': ('mustard', 'white', 'blueL'), 'b': ('coral', 'white', 'mustard'), 'c': ('mustard', 'white', 'blueL'), 'd': ('blueL', 'coral', 'mustard')},
    cconf={'a': ('white', 'mustard', 'tealL'), 'b': ('white', 'coral', 'yellowL'), 'c': ('white', 'mustard', 'coral')})
H = {}; PROP_COL = {}
def use_palette(name):
    H.clear(); H.update(PAL[name]); PROP_COL.clear()
    PROP_COL.update({'wood': (H['woodc'], 'flat'), 'steel': ('#BFE6E3', 'flat'), 'yellow': (H['yellow'], 'flat'), 'white': ('#F7F3E6', 'flat'), 'blue': ('#2F6FD0', 'flat'),
                     'teal': (H['teal'], 'flat'), 'orange': (H['hatch'], 'flat'), 'rubber': (H['navy'], 'flat'), 'fabric': (H['fabric'], 'stripes'), 'fabric_teal': (H['teal'], 'stripes'),
                     'vinyl': (H['tealD'], 'flat'), 'vinyl_grey': ('#BFE6E3', 'flat'), 'cardboard': ('#F3E0A8', 'flat'), 'galv': ('#CFEAE7', 'flat')})
INK = hexc('#1B1735')           # encre de R-J (jamais du noir)
ZONES = {'near': (0.5, (0.78, 0.74, 0.76)), 'floor': (0.22, (0.80, 0.90, 0.97)), 'far': (0.22, (0.80, 0.76, 0.80))}
_Z = {'lift': 0.5, 'shade': np.array([0.68, 0.58, 0.92], np.float32)}
def zone(z): _Z['lift'] = ZONES[z][0]; _Z['shade'] = np.array(ZONES[z][1], np.float32)

def _c(x): return hexc(x) if isinstance(x, str) else np.asarray(x, np.float32)

def tones(x):
    """(eclat, base, ombre) ; l'eclat tire vers le blanc, l'ombre assombrit sans salir (reglages par zone : sol calme, decor lointain peu contraste)."""
    b = _c(x); return b + (1 - b) * _Z['lift'], b, np.clip(b * _Z['shade'], 0, 1)

# formes (distance signee en px)
def sd_disc(c, cx, cy, r): return np.hypot(c.xx - cx, c.yy - cy) - r
def sd_diamond(c, cx, cy, r): return (np.abs(c.xx - cx) + np.abs(c.yy - cy)) * 0.7071 - r
def sd_star(c, cx, cy, R, r, rot=-math.pi / 2):
    px, py = c.xx - cx, c.yy - cy; rho = np.hypot(px, py); th = np.arctan2(py, px) - rot; k = math.pi / 5
    a = np.abs(((th + k) % (2 * k)) - k); qx, qy = rho * np.cos(a), rho * np.sin(a)
    Vx, Wx, Wy = R, r * math.cos(k), r * math.sin(k); ex, ey = Wx - Vx, Wy; L = math.hypot(ex, ey); nx, ny = ey / L, -ex / L
    return (qx - Vx) * nx + qy * ny

def fillsd(c, S, d, col, y0, y1, ink_w=4.0, a=1.0):
    """Remplit une forme (distance signee d) dans le style de la direction : A degrade doux, B contour d'encre + 3 tons, C aplat."""
    hi, base, sh = tones(col)
    if S == 'A':
        m = cov(d, 1.8); t = np.clip((c.yy - y0) / max(1.0, y1 - y0), 0, 1)[..., None]
        g = (hi * 0.4 + base * 0.6) * (1 - t) + (base * 0.72 + sh * 0.28) * t
        c.img = c.img * (1 - m[..., None] * a) + g * (m[..., None] * a)
    elif S == 'B':
        c.paint(cov(d - ink_w), INK, a); m = cov(d); c.paint(m, base, a)
        c.paint(m * cov(c.yy - (y0 + 0.34 * (y1 - y0))), hi, a); c.paint(m * cov((y0 + 0.70 * (y1 - y0)) - c.yy), sh, a)
    else:
        c.paint(cov(d), base, a)

def disc(c, S, cx, cy, r, col, **k): fillsd(c, S, sd_disc(c, cx, cy, r), col, cy - r, cy + r, **k)
def star(c, S, cx, cy, R, col, **k): fillsd(c, S, sd_star(c, cx, cy, R, R * 0.46), col, cy - R, cy + R * 0.82, **k)
def diamond(c, S, cx, cy, r, col, **k): fillsd(c, S, sd_diamond(c, cx, cy, r), col, cy - r, cy + r, **k)
def pill(c, S, x0, y0, x1, y1, col, **k): fillsd(c, S, sd_rbox(c.xx, c.yy, x0, y0, x1, y1, min(x1 - x0, y1 - y0) / 2), col, y0, y1, **k)
def rect(c, S, x0, y0, x1, y1, col, r=2, **k): fillsd(c, S, sd_rbox(c.xx, c.yy, x0, y0, x1, y1, r), col, y0, y1, **k)

def diag_stripes(c, S, region, col, P=84, w=34, off=0.0):
    """Rayures en biais dans la zone `region` (masque 0..1)."""
    t = (c.xx + c.yy + off) % P; d = (np.abs(t - P / 2) - w / 2) * 0.7071; hi, base, sh = tones(col)
    if S == 'B':
        c.paint(cov(d - 3.5) * region, INK); c.paint(cov(d) * region, base)
    else:
        c.paint(cov(d, 2.4 if S == 'A' else 1.0) * region, base)

# ================================================================== cases du terrain (1 case = 256 px = 1 m)
TILE_HUE = {'a': 'floor', 'b': 'floor2', 'c': 'floor2', 'd': 'floor'}        # sol : aqua clair, ecart entre carreaux tres faible
CON_HUE = {'a': 'conc', 'b': 'conc2', 'c': 'conc'}                              # plage : gris chaud, plus sombre que le sol

def slab_cell(S, kind, rng, tab='tile', n=CELL):
    """Un carreau (ou une dalle) de 1 m dans sa case : le joint tombe sur le bord (3,6 px rognes par le mappage UV). Motif de confettis peints."""
    con = tab in ('concrete', 'walltile'); hue = H['teal'] if tab == 'walltile' else H[(CON_HUE if con else TILE_HUE)[kind]]; conf = [H[x] for x in (H['cconf'] if con else H['tconf'])[kind]]
    hi, base, sh = tones(hue); c = Cv(n); xx, yy = c.xx, c.yy
    j = {'A': 9, 'B': 7 if not con else 6, 'C': 9}[S] + (3.6 if S != 'A' else 0)
    if S == 'A':
        c.fill(sh * 0.9 + np.array([0.04, 0.0, 0.1], np.float32))
        d = sd_rbox(xx, yy, j, j, n - j, n - j, 58); m = 1 - sstep(d, -7, 9)
        pill_ = lerp3(hi * 0.35 + base * 0.65, base * 0.8 + sh * 0.2, sstep(np.clip(yy / n, 0, 1), 0.05, 0.95))
        c.img = c.img * (1 - m[..., None]) + pill_ * m[..., None]
        face = m
    elif S == 'B':
        joint = base * 0.66 if (con and tab != 'walltile') else _c(H['joint']); c.fill(joint); face = cov(sd_rbox(xx, yy, j, j, n - j, n - j, 22)); c.paint(face, base)
        bv = 16 if not con else 12
        inner = cov(sd_rbox(xx, yy, j + bv * 0.7, j + bv * 0.7, n - j - bv, n - j - bv, 12)); ring = face * (1 - inner); tl = cov(((xx + yy) - n) * 0.707)
        c.paint(ring * tl, hi); c.paint(ring * (1 - tl), sh)
    else:
        c.fill(_c('#D8C688') if tab == 'tile' else base * 0.72); face = cov(sd_rbox(xx, yy, j, j, n - j, n - j, 8)); c.paint(face, base)
    inner_m = cov(sd_rbox(xx, yy, 40, 40, n - 40, n - 40, 20))
    jit = lambda: rng.uniform(-12, 12)
    if kind == 'a':
        disc(c, S, 84 + jit(), 82 + jit(), 31, conf[0]); disc(c, S, 178 + jit(), 66 + jit(), 17, conf[1]); disc(c, S, 74 + jit(), 184 + jit(), 22, conf[2]); disc(c, S, 176 + jit(), 176 + jit(), 14, conf[1])
    elif kind == 'b':
        star(c, S, 128 + jit(), 126 + jit(), 56, conf[0]); disc(c, S, 56 + jit(), 66 + jit(), 14, conf[1]); disc(c, S, 200 + jit(), 196 + jit(), 16, conf[2])
    elif kind == 'c':
        diag_stripes(c, S, inner_m, conf[0], off=rng.uniform(0, 80)); disc(c, S, 128, 128, 26, conf[1])
    else:
        for (x, y, r, k) in ((72, 72, 20, 0), (184, 72, 20, 1), (72, 184, 20, 1), (184, 184, 20, 0)): disc(c, S, x + jit() * 0.5, y + jit() * 0.5, r, conf[k])
        star(c, S, 128, 128, 36, conf[2])
    return c.img

def strip_img(S, kind, rng, n=CELL):
    """Lignes de nage : bande de 0,25 m (62 px) tout en haut de la case ('h') ou, pour les barres en T, tout a gauche ('v' = transposee).
    L'information « ligne » n'est PAS que la couleur : tirets bleu nuit tous les 25 cm (pilules en A, losanges cernes en B, rectangles en C)."""
    c = Cv(n); y0, y1 = 3.6, 65.8; cy = (y0 + y1) / 2; hi, base, sh = tones(H['floor']); nav = H['navy']; bhi, bbase, bsh = tones(H['blue'])
    if S == 'A':
        c.fill(base); c.vgrad(hi * 0.5 + base * 0.5, base * 0.85 + sh * 0.15, y0, y1)
        c.paint(cov((31.1 - 4) - np.abs(c.yy - cy), 3.0), _c(nav), 0.85)
        for k in range(4): pill(c, 'A', 10 + 64 * k, cy - 9, 54 + 64 * k, cy + 9, nav)
    elif S == 'B':
        c.fill(base); ay = np.abs(c.yy - cy); c.paint(cov(ay - 27.5), INK); inside = cov(ay - 21.0)
        c.paint(inside, bbase); c.paint(inside * cov(c.yy - (cy - 7)), bhi); c.paint(inside * cov((cy + 10) - c.yy), bsh)
        for k in range(4): diamond(c, 'B', 32 + 64 * k, cy, 10.5, H['white'], ink_w=2.6)
    else:
        c.fill(base); c.paint(cov((31.1 - 5) - np.abs(c.yy - cy)), _c(nav))
        for k in range(4): rect(c, 'C', 12 + 64 * k, cy - 8, 52 + 64 * k, cy + 8, nav, r=2)
    out_ = (c.yy > 66.5)[..., None]; img = np.where(out_, base[None, None, :], c.img)
    return (img if kind == 'h' else img.transpose(1, 0, 2)).astype(np.float32)

def coping_cell(S, kind, rng, n=CELL):
    """Margelle : les UV des boites tirent une bande de v au hasard, donc rayures VERTICALES (bonbon) : 4 bandes de 25 cm, rose et blanc."""
    cols = H['copeA'] if kind == 'a' else H['copeB']; c = Cv(n); xx = c.xx
    band = np.floor(xx / 64).astype(int) % 2; u = xx % 64
    for b, hx in enumerate(cols):
        hi, base, sh = tones(H[hx]); m = (band == b).astype(np.float32)
        if S == 'A':
            g = lerp3(base * 0.8 + sh * 0.2, hi * 0.5 + base * 0.5, sstep(1 - np.abs(u / 64 - 0.5) * 2, 0, 0.9)); c.img = c.img * (1 - m[..., None]) + g * m[..., None]
        elif S == 'B':
            c.paint(m, base); c.paint(m * cov(52 - u), sh); c.paint(m * cov(u - 12), hi)
        else:
            c.paint(m, base)
    if S == 'B':
        for k in range(5): c.rbox(64 * k - 3, -4, 64 * k + 3, n + 4, 0, INK)
    if S == 'C':
        for k in range(5): c.rbox(64 * k - 2, -4, 64 * k + 2, n + 4, 0, _c(H['cream']) * 0.8)
    return c.img

def concrete_dark_cell(S, n=CELL):
    c = Cv(n); c.fill(_c(H['concD'])); return c.img

def plaster_cell(S, rng, n=CELL):
    """Local technique : turquoise + grosses etoiles et pois peints."""
    c = Cv(n); hi, base, sh = tones(H['teal'])
    if S == 'A': c.vgrad(hi * 0.4 + base * 0.6, base * 0.8 + sh * 0.2)
    elif S == 'B': c.fill(base); c.paint(cov(c.yy - 36), hi); c.paint(cov(206 - c.yy), sh)
    else: c.fill(base)
    star(c, S, 76, 112, 40, H['yellowL']); disc(c, S, 176, 76, 26, H['white']); disc(c, S, 168, 178, 18, H['coral'])
    return c.img

def ground_cell(S, hexcol, motif, rng, n=CELL):
    """Sols du decor lointain (herbe, route, gravier, paves) : couleur franche + motif peint, aucun grain."""
    c = Cv(n); hi, base, sh = tones(hexcol)
    if S == 'A': c.vgrad(hi * 0.3 + base * 0.7, base * 0.86 + sh * 0.14)
    else: c.fill(base)
    pale = lerp3(base, _c(H['yellowL']), np.full((1, 1), 0.38, np.float32))[0, 0]
    if motif == 'stripes':
        d = np.abs((c.yy % 128) - 64) - 32; c.paint(cov(d, 5.0 if S == 'A' else 1.0), hi * 0.5 + base * 0.5)
    elif motif == 'dots':
        for k in range(5): disc(c, S, rng.uniform(30, 226), rng.uniform(30, 226), rng.uniform(14, 24), pale, ink_w=3.0)
    elif motif == 'flowers':
        for k, hx in enumerate(('yellowL', 'coral', 'white', 'yellowL', 'coral', 'tealL')):
            x, y = rng.uniform(26, 230), rng.uniform(26, 230); disc(c, S, x, y, 15, H[hx], ink_w=3.0); disc(c, S, x, y, 5, H['yellowL'] if hx != 'yellowL' else H['coral'], ink_w=0.0)
    elif motif == 'stars':
        for k in range(3): star(c, S, 50 + 76 * k + rng.uniform(-8, 8), 70 + 70 * (k % 2) + rng.uniform(-10, 10), 30, pale, ink_w=3.0)
    elif motif == 'bricks':
        c.fill(_c(H['cream']))
        for r_ in range(4):
            off = 32 * (r_ % 2)
            for q in range(-1, 3):
                x0 = q * 128 + off + 5; col = (hexcol, H['rust'], H['ochre'], H['brick'])[(q + r_) % 4]
                rect(c, S if S != 'A' else 'C', x0, r_ * 64 + 5, x0 + 118, r_ * 64 + 59, col, r=14, ink_w=3.0)
    elif motif == 'blobs':
        for k, (x, y, r) in enumerate(((60, 70, 54), (170, 60, 46), (120, 160, 60), (200, 190, 40), (50, 200, 42))): disc(c, S, x, y, r, H['green'] if k % 2 else hexcol, ink_w=3.0)
    return c.img

# ================================================================== accessoires (feuille props) : aplats joyeux, aucun gris sale (PROP_COL : voir use_palette)
def prop_cell(S, key, n=CELL):
    hexcol, mode = PROP_COL[key]; c = Cv(n); hi, base, sh = tones(hexcol)
    if S == 'A': c.vgrad(hi * 0.4 + base * 0.6, base * 0.8 + sh * 0.2)
    elif S == 'B': c.fill(base); c.paint(cov(c.yy - 80), hi); c.paint(cov(190 - c.yy), sh)
    else: c.fill(base)
    if mode == 'stripes':
        d = np.abs((c.xx % 64) - 32) - 16; c.paint(cov(d, 2.0 if S == 'A' else 1.0), _c(H['cream']))
    return c.img

# ================================================================== grillage (RGBA, alpha = fil)
def chainlink_cell(S, n=CELL):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    cnt = {'A': 3, 'B': 3, 'C': 4}[S]; Pp = n / cnt
    a = ((xx + yy) / Pp) % 1.0; b = ((xx - yy) / Pp) % 1.0
    d = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)) * Pp / 1.414                     # distance au fil en px
    wire = {'A': 4.6, 'B': 3.4, 'C': 3.6}[S]; core = _c(H['yellowL'])
    if S == 'A':
        alpha = cov(d - wire, 3.0); col = lerp3(_c('#F2A93B'), core, np.clip(sstep(1 - d / wire, 0, 1) * 1.4, 0, 1))
    elif S == 'B':
        alpha = cov(d - (wire + 2.6), 1.2); m = cov(d - wire, 1.0); col = core[None, None, :] * (1 - m[..., None]) + INK * m[..., None]
    else:
        alpha = cov(d - (wire + 1.6), 1.2); m = cov(d - wire, 1.0); col = core[None, None, :] * (1 - m[..., None]) + _c(H['teal']) * m[..., None]
    return np.dstack([col, alpha]).astype(np.float32)

# ================================================================== facades (module de 4 x 4 m = 256 px) et toits
WALL_HUE = {'brick': 'brick', 'plaster': 'ochre', 'block': 'blockc', 'stucco': 'terra'}   # briques chaudes, ocre, creme, terre cuite

def brick_pat(S, K, rng, n=CELL):
    """Briques / parpaings. A : coussins x3 a degrade ; B : briques cernees d'encre, 3 tons ; C : briques x3, joints creme epais."""
    nc, nr = ({'A': (3, 6), 'B': (4, 8), 'C': (3, 7)} if K == 'brick' else {'A': (2, 4), 'B': (2, 5), 'C': (2, 4)})[S]
    bw, bh = n / nc, n / nr; hi, base, sh = tones(H[WALL_HUE[K]]); c = Cv(n); xx, yy = c.xx, c.yy
    row = np.floor(yy / bh); off = (row % 2) * (bw / 2); X = xx + off; ci = np.floor(X / bw); u = X - ci * bw; v = yy - row * bh
    pick = ((row * 7 + ci * 13 + row * ci) % 3).astype(int)
    if S == 'A':
        mor = hi * 0.9 + base * 0.1; c.fill(mor); m = 1 - sstep(sd_rbox(u, v, 0, 0, bw, bh, bh * 0.4), -bh * 0.06 - 4, 8.5)
        col = lerp3(hi * 0.45 + base * 0.55, base * 0.85 + sh * 0.15, sstep(np.clip(v / bh, 0, 1), 0.05, 0.95)) * np.array([1.0, 0.96, 1.04])[pick][..., None]
        c.img = mor[None, None, :] * (1 - m[..., None]) + np.clip(col, 0, 1) * m[..., None]
    elif S == 'B':
        c.fill(INK); face = cov(sd_rbox(u, v, 4.5, 4.5, bw - 4.5, bh - 4.5, 5)); c.paint(face, base)
        c.paint(face * cov(v - 13), hi); c.paint(face * cov((bh - 13) - v), sh)
    else:
        mor = hi; c.fill(mor); face = cov(sd_rbox(u, v, 5, 5, bw - 5, bh - 5, 3))
        col = np.where((pick == 1)[..., None], (hi * 0.45 + base * 0.55)[None, None, :], base[None, None, :]) * np.ones((n, n, 3), np.float32)
        c.img = mor[None, None, :] * (1 - face[..., None]) + col * face[..., None]
    return c.img

def flat_wall(S, K, rng, n=CELL):
    """Crepi (ocre) et stuc (terre cuite) : aplat + motif peint (etoiles ou pois, jamais de taches grises)."""
    hi, base, sh = tones(H[WALL_HUE[K]]); c = Cv(n)
    if S == 'A': c.vgrad(hi * 0.4 + base * 0.6, base * 0.82 + sh * 0.18)
    elif S == 'B': c.fill(base); c.paint(cov(c.yy - 40), hi); c.paint(cov(214 - c.yy), sh); c.rbox(-4, 196, n + 4, 204, 0, INK)
    else: c.fill(base)
    if K == 'plaster': star(c, S, 214, 44, 22, H['yellowL'], ink_w=3.0); star(c, S, 36, 206, 18, H['coral'], ink_w=3.0)
    else: disc(c, S, 40, 40, 16, H['coral'], ink_w=3.0); disc(c, S, 214, 190, 20, H['tealL'], ink_w=3.0)
    return c.img

def facade_cell(S, K, rng, n=CELL):
    P = dict(frame=H['frame'], g0=_c(H['glass0']), g1=_c(H['glass1']), slab=_c(H['slab']), rail=_c(H['teal']))
    wall = brick_pat(S, K, rng) if K in ('brick', 'block') else flat_wall(S, K, rng)
    c = Cv(n); c.img = wall.copy(); frame = _c(P['frame']); g0, g1 = P['g0'], P['g1']
    if S == 'A':
        c.rbox(64, 168, 192, 186, 8, frame * 0.86); c.rbox(64, 166, 192, 182, 8, frame); c.rbox(74, 54, 182, 176, 18, frame)
        c.rbox(86, 66, 170, 164, 12, g0); c.vgrad(g0, g1, 66, 164, mask=cov(sd_rbox(c.xx, c.yy, 86, 66, 170, 164, 12)))
        c.poly([(92, 164), (112, 164), (150, 66), (130, 66)], np.array([0.7, 0.8, 1.0]), 0.28)
        c.rbox(0, 228, n, n + 20, 0, P['slab']); c.rbox(0, 228, n, 238, 0, P['slab'] * 0.84)
        for bx in range(18, n, 54): c.rbox(bx, 206, bx + 14, 230, 6, P['rail'])
        c.rbox(-10, 198, n + 10, 210, 5, P['rail'])
    elif S == 'B':
        c.rbox(62, 168, 194, 190, 6, INK); c.rbox(67, 172, 189, 186, 3, frame); c.rbox(72, 52, 184, 178, 14, INK); c.rbox(77, 57, 179, 173, 10, frame)
        c.rbox(84, 64, 172, 166, 8, INK); c.rbox(90, 70, 166, 160, 5, g0)
        gh = _c(H['glassHi']); c.poly([(94, 160), (112, 160), (148, 70), (130, 70)], gh); c.poly([(118, 160), (126, 160), (156, 70), (150, 70)], gh)
        c.rbox(124, 66, 132, 164, 0, INK); c.rbox(88, 108, 168, 116, 0, INK)
        c.rbox(-4, 226, n + 4, n + 6, 0, INK); c.rbox(-4, 231, n + 4, n + 6, 0, P['slab'])
        for bx in range(20, n, 56): c.rbox(bx, 204, bx + 12, 228, 3, INK)
        c.rbox(-4, 198, n + 4, 208, 0, INK)
    else:
        c.rbox(64, 170, 192, 186, 3, frame * 0.88); c.rbox(64, 166, 192, 180, 3, frame); c.rbox(76, 56, 180, 174, 5, frame); c.rbox(86, 66, 170, 164, 2, g0)
        c.poly([(94, 164), (112, 164), (146, 66), (128, 66)], _c(H['glassHi']), 0.7)
        c.rbox(123, 66, 133, 164, 0, frame); c.rbox(86, 109, 170, 119, 0, frame)
        c.rbox(0, 230, n, n, 0, P['slab']); c.rbox(0, 224, n, 232, 0, P['slab'] * 0.8)
        for bx in range(14, n, 48): c.rbox(bx, 206, bx + 12, 226, 0, P['rail'])
        c.rbox(0, 200, n, 208, 0, P['rail'])
    return c.img

def roof_tiles_cell(S, rng, n=CELL):
    hi, base, sh = tones(H['rust']); c = Cv(n); yy, xx = c.yy, c.xx; rows = 5; bh = n / rows; row = np.floor(yy / bh); v = yy - row * bh
    if S == 'A':
        mor = sh * 0.9; c.fill(mor); u = (xx + (row % 2) * n / 6) % (n / 3)
        m = 1 - sstep(sd_rbox(u, v, 0, 0, n / 3, bh, bh * 0.45), -9, 4); c.img = mor[None, None, :] * (1 - m[..., None]) + lerp3(hi * 0.4 + base * 0.6, base * 0.85 + sh * 0.15, sstep(v / bh, 0, 1)) * m[..., None]
    elif S == 'B':
        c.fill(base); c.paint(cov(v - 10), hi); c.paint(cov((bh - 14) - v), sh); c.paint(cov(np.minimum(v, bh - v) - 3.5), INK)
    else:
        c.fill(base); c.paint(((row % 2) == 1).astype(np.float32), hi * 0.45 + base * 0.55); u = (xx + (row % 2) * n / 8) % (n / 4)
        ln = sh * 0.8; e1 = cov(np.minimum(v, bh - v) - 5); c.paint(e1, ln); c.paint(cov(np.minimum(u, n / 4 - u) - 4) * (1 - e1), ln, 0.9)
    return c.img

def roof_tar_cell(S, rng, n=CELL):
    hi, base, sh = tones(H['navyD']); c = Cv(n)
    if S == 'A': c.vgrad(hi * 0.4 + base * 0.6, base * 0.8 + sh * 0.2)
    else: c.fill(base)
    if S == 'B':
        for x in (0, 128): c.rbox(x - 4, -4, x + 4, n + 4, 0, INK)
        c.rbox(-4, 124, n + 4, 132, 0, INK); c.rbox(-4, -4, n + 4, 4, 0, INK)
    for (x, y, r) in ((64, 64, 22), (192, 64, 22), (64, 192, 22), (192, 192, 22)): disc(c, S, x, y, r, hi, ink_w=3.0)
    return c.img

def shutter_cell(S, rng, n=CELL):
    """Rez-de-chaussee : mur de briques, rideau cyan a rainures epaisses, porte jaune (B1) ou corail (B2)."""
    c = Cv(n); c.img = brick_pat(S, 'brick', rng).copy(); s0, s1 = tones(H['teal'])[1], tones(H['teal'])[2]; door = tones(H['door'])[1]
    if S == 'B': c.rbox(10, 56, 144, n + 8, 4, INK); c.rbox(15, 61, 139, n + 8, 2, s0)
    else: c.rbox(14, 60, 140, n + 6, 6 if S == 'A' else 2, s0)
    for y in range(78, n, 28): c.rbox(14, y, 140, y + 8, 0, INK if S == 'B' else s1)
    if S == 'B': c.rbox(146, 62, 236, n + 8, 4, INK); c.rbox(151, 67, 231, n + 8, 2, door)
    else: c.rbox(150, 70, 232, n + 6, 6 if S == 'A' else 2, door)
    c.rbox(160, 84, 222, 156, 4 if S == 'A' else 0, door * 0.78); c.rbox(212, 172, 224, 184, 6, _c(H['navyD']))
    c.rbox(140, 38, 240, 62, 0 if S != 'A' else 8, INK if S == 'B' else _c(H['coral']))
    return c.img

# ================================================================== ciel colore (commun a A, B, C)
def sky_img(W=4096, H_=2048):
    """Ciel de la nuit : bleu profond au zenith, degrade vers un turquoise sombre a l'horizon, etoiles a 5 branches, quelques nuages bleutes. Equirectangulaire (haut = zenith).
    4096 x 2048 : la camera de jeu ne voit que ~40 degres de ciel, une texture plus petite rend les etoiles floues."""
    img = np.zeros((H_, W, 3), np.float32); k = W / 2048
    sk = H['sky']; stops = [(90, sk[0]), (40, sk[1]), (12, sk[2]), (3, sk[3]), (-90, sk[4])]
    el = (0.5 - (np.arange(H_) + 0.5) / H_) * 180
    for i_ in range(H_):
        e = el[i_]
        for (e0, h0), (e1, h1) in zip(stops[:-1], stops[1:]):
            if e1 <= e <= e0: t = (e0 - e) / (e0 - e1); img[i_] = _c(h0) * (1 - t) + _c(h1) * t; break
    rng = np.random.default_rng(7)
    def local(cx, cy, R, fn, col, a=1.0):
        x0, x1, y0, y1 = int(max(0, cx - R - 3)), int(min(W, cx + R + 3)), int(max(0, cy - R - 3)), int(min(H_, cy + R + 3))
        if x1 <= x0 or y1 <= y0: return
        w = type('W', (), {})(); w.yy, w.xx = [q.astype(np.float32) + 0.5 for q in np.mgrid[y0:y1, x0:x1]]
        m = (cov(fn(w)) * a)[..., None]; img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + _c(col) * m
    for q in range(26):
        e = rng.uniform(4.5, 60) if q % 2 else rng.uniform(4.5, 16); y = (0.5 - e / 180) * H_; x = rng.uniform(0, W); R = rng.uniform(5, 11) * k * (1.0 + 0.4 * (e / 78))
        local(x, y, R, lambda w, x=x, y=y, R=R: sd_star(w, x, y, R, R * 0.46), '#FFFFFF' if q % 3 else H['yellowL'])
    for q in range(9):
        x = (q + rng.uniform(0, 1)) / 9 * W; y = (0.5 - rng.uniform(3.4, 9) / 180) * H_
        for (dx, dy, r) in ((0, 0, 26), (36, 6, 20), (-36, 8, 18), (12, -16, 20)):
            r = r * k; local(x + dx * k, y + dy * k, r, lambda w, cx=x + dx * k, cy=y + dy * k, r=r: np.hypot(w.xx - cx, w.yy - cy) - r, H['cloud'], 0.9)
    return img

# ================================================================== assemblage des feuilles
def read_png(path):
    im = bpy.data.images.load(path)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[::-1].copy()
    bpy.data.images.remove(im); return a

def save_png(path, arr):
    h, w = arr.shape[:2]
    if arr.shape[2] == 3: arr = np.dstack([arr, np.ones((h, w), np.float32)])
    arr = np.clip(arr, 0, 1).astype(np.float32)
    img = bpy.data.images.new('tmp_' + os.path.basename(path), w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(arr[::-1].ravel()); img.filepath_raw = path; img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)

def put(sheet, rect_, cell):
    x, y, w, h = rect_
    if cell.shape[2] == 3: cell = np.dstack([cell, np.ones(cell.shape[:2], np.float32)])
    sheet[y:y + h, x:x + w] = cell

def make_set(V, sky=None):
    use_palette(V); S = 'B'      # B1 et B2 : meme style (direction B), palettes differentes
    out = os.path.join(TEXOUT, V); os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng({'B1': 202, 'B2': 303}[V])
    lay = json.load(open(os.path.join(SRC, 'layout.json')))
    T, Pr, Ci = (read_png(os.path.join(SRC, f'{k}.png')) for k in ('terrain', 'props', 'city'))
    L = lay['terrain']
    zone('floor')
    for k in ('a', 'b', 'c', 'd'): put(T, L['tile_' + k], slab_cell(S, k, rng, 'tile'))
    zone('near')
    put(T, L['gravel'], slab_cell(S, 'a', rng, 'walltile'))            # carreaux des murs du bassin (turquoise, plus sombres que le sol)
    for k in ('a', 'b', 'c'): put(T, L['concrete_' + k], slab_cell(S, k, rng, 'concrete'))
    put(T, L['concrete_dark'], concrete_dark_cell(S)); put(T, L['navy'], strip_img(S, 'h', rng))
    lay['terrain']['navy_t'] = list(L['plaster_b']); put(T, L['plaster_b'], strip_img(S, 'v', rng))      # barres en T : bande verticale (cellule libre)
    lay['terrain']['wall_t'] = list(L['gravel'])
    put(T, L['coping_a'], coping_cell(S, 'a', rng)); put(T, L['coping_b'], coping_cell(S, 'b', rng)); put(T, L['plaster_a'], plaster_cell(S, rng))
    zone('far')
    put(T, L['asphalt'], ground_cell(S, H['navyD'], 'stars', rng)); put(T, L['grass'], ground_cell(S, H['green'], 'stripes', rng))
    for k, (hx, mo) in {'grass_b': (H['green'], 'flowers'), 'dirt': (H['dirt'], 'dots'), 'asphalt_b': (H['navy'], 'stars'), 'gravel_b': (H['navyD'], 'dots'),
                        'cobble': (H['cobble'], 'bricks'), 'pole': (H['teal'], 'stripes'), 'hedge': (H['greenD'], 'blobs'), 'tank': (H['teal'], 'stripes')}.items():
        put(Ci, lay['city'][k], ground_cell(S, hx, mo, rng))
    zone('near')
    c_ = Cv(CELL); c_.fill(_c(H['tealL'])); put(Ci, lay['city']['puddle'], c_.img)      # flaques de la rue : aplat turquoise clair (miroir conserve)
    zone('near')
    for k in PROP_COL: put(Pr, lay['props'][k], prop_cell(S, k))
    put(Pr, lay['props']['chainlink'], chainlink_cell(S))
    LC = lay['city']
    zone('far')
    for k, K in (('fac_brick', 'brick'), ('fac_plaster', 'plaster'), ('fac_block', 'block'), ('fac_stucco', 'stucco')): put(Ci, LC[k], facade_cell(S, K, rng))
    put(Ci, LC['roof_tiles'], roof_tiles_cell(S, rng)); put(Ci, LC['roof_tar'], roof_tar_cell(S, rng)); put(Ci, LC['shutter'], shutter_cell(S, rng))
    for k, a in (('terrain', T), ('props', Pr), ('city', Ci)): save_png(os.path.join(out, k + '.png'), a)
    save_png(os.path.join(out, 'sky.png'), sky if sky is not None else sky_img())
    D = read_png(os.path.join(SRC, 'decals.png')); x, y, w, h = lay['decals']['moon']; mo = D[y:y + h, x:x + w]       # panneaux et affiches : inchanges ; la lune devient jaune franc
    mo[..., :3] = np.clip(mo[..., :3] * np.array([1.0, 0.84, 0.38], np.float32), 0, 1); D[y:y + h, x:x + w] = mo; save_png(os.path.join(out, 'decals.png'), D)
    json.dump(lay, open(os.path.join(out, 'layout.json'), 'w'), indent=1)
    return out

# ================================================================== rendu : meme scene, meme lumiere, memes cameras
def load_pool():
    """Lit pool.py (sans son dernier appel main()) et l'execute en memoire : aucune modification de pool.py ni de ses sorties."""
    path = os.path.join(HERE, 'pool.py'); src = open(path, encoding='utf8').read().rsplit('\nmain()', 1)[0]
    ns = {'__file__': path, '__name__': 'pool_exec'}; exec(compile(src, 'pool.py', 'exec'), ns); return ns

LV = dict(sun=2.0, flood=3000, warm=1300, cool=750, expo=-0.1)
CHARS_NEW = dict(hero='#CF4A0A', charger='#1F78C8', shooter='#0A5C99', heavy='#2B3A9E', boss='#2A1F3D')      # essai R-J valide par Adem (pas une decision)
CHARS_OLD = dict(hero='#E0452B', charger='#F7B500', shooter='#F7B500', heavy='#F7B500', boss=None)            # « avant »

def char_mat_v2(ns, objs, tint):
    """Meme principe que pool.tinted_char_mat (palette KayKit en gris x teinte) mais la couleur en jeu reste PROCHE de la teinte demandee :
    pas de surexposition (x1,2 + 0,25 au lieu de x1,5 + 0,35) et reflet blanc coupe (sinon le pull perd sa saturation)."""
    MATS = ns['MATS']; src = None
    for o in objs:
        if o.type == 'MESH' and 'Head' in o.name and o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree:
            for n in o.data.materials[0].node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: src = n.image
    key = 'charv2_' + tint.lstrip('#') + '_' + (src.name if src else 'x')
    if key in MATS: return MATS[key]
    w, h = src.size; px = np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)
    lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722; tc = hexc(tint)
    out = np.clip(lum[..., None] * tc[None, None, :] * 1.15 + 0.3 * tc[None, None, :], 0, 1)
    img = bpy.data.images.new(key, w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(np.dstack([out, np.ones((h, w))]).astype(np.float32).ravel()); img.pack()
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img; tx.interpolation = 'Closest'; bs.inputs['Roughness'].default_value = 0.8
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bs.inputs: bs.inputs[n_].default_value = 0.0
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], o_.inputs[0]); MATS[key] = m; return m

def light_v2(ns):
    """Lumiere haute, chaude (soleil dore) contre froide (ciel bleu), au lieu du clair-obscur nocturne. Identique pour A, B et C."""
    srgb = ns['srgb']; w = bpy.context.scene.world; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#C9D6FF'); bg.inputs[1].default_value = 0.9
    O = bpy.data.objects
    def setl(n, e=None, col=None):
        if n in O:
            if e is not None: O[n].data.energy = e
            if col is not None: O[n].data.color = col
    setl('moon', LV['sun'], (1.0, 0.90, 0.78)); setl('flood_A', LV['flood']); setl('flood_B', LV['flood']); setl('flood_C', LV['flood'] * 0.4)
    setl('warm_fill', LV['warm']); setl('fill', LV['cool'], (0.62, 0.74, 1.0)); setl('rim_E', 3200, (0.55, 0.9, 1.0))
    for n_ in ('pool_W', 'pool_E', 'pool_N', 'pool_S'): setl(n_, 160)
    bpy.context.scene.view_settings.exposure = LV['expo']

def render_set(ns, S, fast=False, chars=None):
    chars = chars or ('old' if S == 'AVANT' else 'new')
    import pool_lib
    tex = SRC if S == 'AVANT' else os.path.join(TEXOUT, S)
    pool_lib.TEX = tex; pool_lib.LAY.clear(); pool_lib.LAY.update(json.load(open(os.path.join(tex, 'layout.json'))))
    pool_lib.ALIAS.pop('plaster_b', None)
    pool_lib.ALIAS.pop('gravel', None); pool_lib.ALIAS.pop('navy', None) if S != 'AVANT' else pool_lib.ALIAS.setdefault('navy', 'blue')       # les lignes de nage lisent la case 'navy' (bande), plus 'blue'
    if S != 'AVANT': pool_lib.ALIAS['plaster_b'] = 'plaster_a'
    if not hasattr(pool_lib, '_orig_tq_call'): pool_lib._orig_tq_call = pool_lib.Acc.tilequad
    def tq(self, pts, surf, u_len=1.0, v_len=1.0, rot90=0, flip=False, lat=None):
        if S != 'AVANT' and surf == 'navy' and u_len < v_len * 0.5: surf = 'navy_t'     # barres en T des lignes : bande verticale
        if S != 'AVANT' and surf.startswith('tile_') and len(pts) == 4:                  # quad vertical = mur du bassin : carreau turquoise
            nz = abs((pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized().z)
            if nz < 0.5: surf = 'wall_t'
        return pool_lib._orig_tq_call(self, pts, surf, u_len, v_len, rot90, flip, lat)
    pool_lib.Acc.tilequad = tq
    pool_lib.RNG.seed(13); ns['RNG'].seed(13)
    ns['clear'](); bpy.context.scene.unit_settings.system = 'METRIC'
    ns['build_terrain'](); ns['build_coping'](); ns['build_lights'](); ns['build_sky']()
    if S != 'AVANT': light_v2(ns)
    ns['pool_props'].build_all()
    if S != 'AVANT':     # decalques de saleté du sol (taches, fissures, feuilles) : remplaces par les motifs colores de la texture
        o = bpy.data.objects.get('static_floor_decals')
        if o: o.hide_render = True
    fy = ns['floor_y']; character = ns['character']; place_char = ns['place_char']; G = ns['G']
    C = CHARS_OLD if chars == 'old' else CHARS_NEW
    if '_orig_tcm' not in ns: ns['_orig_tcm'] = ns['tinted_char_mat']
    ns['tinted_char_mat'] = ns['_orig_tcm'] if (chars == 'old') else (lambda objs, tint: char_mat_v2(ns, objs, tint))
    hero = character('knight', C['hero'], 1.8, 'idle'); charger = character('rogue_hooded', C['charger'], 1.65, 'run', 6)
    shooter = character('mage', C['shooter'], 1.6, 'cast', 4); heavy = character('barbarian', C['heavy'], 2.25, 'idle')
    boss = character('barbarian', C['boss'], 3.3, 'idle') if chars == 'new' else None
    if boss: add_gold(boss)
    allc = [r for r in (hero, charger, shooter, heavy, boss) if r]
    def show(*roots):
        for r in allc: [setattr(c_, 'hide_render', r not in roots) for c_ in r.children]
    P = (-8.5, fy(-8.5), -2.6); O = (8.0, fy(8.0), 2.0)
    show(hero, charger); place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
    rim = bpy.data.objects['rim_E']
    rim.location = G(P[0] + 7.5, 3.6, P[2]); rim.rotation_euler = (Vector(G(P[0] - 1, 1.2, P[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    out = os.path.join(RENDOUT, S + ('_persos_avant' if (chars == 'old' and S != 'AVANT') else '')); os.makedirs(out, exist_ok=True); render = ns['render']
    shots = [('combat1_1600', 1600, 900)] + ([] if fast else [('combat1_832x384', 832, 384)])
    for nm, W, H_ in shots:
        render(ns['game_cam']('cam_' + nm, P, O, W, H_), os.path.join(out, nm + '.png'), W, H_)
    # masque du heros (alpha seul) : sert aux mesures de contraste
    sc = bpy.context.scene; keep = set(hero.children) | {hero}; saved = {o: o.hide_render for o in bpy.data.objects}
    for o in bpy.data.objects: o.hide_render = o not in keep
    ns['setup_render'](1600, 900, samples=4); sc.render.film_transparent = True; sc.camera = bpy.data.objects['cam_combat1_1600']; sc.render.filepath = os.path.join(out, 'masque_heros.png')
    bpy.ops.render.render(write_still=True); sc.render.film_transparent = False
    for o, v in saved.items(): o.hide_render = v
    if not fast:
        # la bande : heros, Charger, Shooter, Heavy et (essai) un boss ; memes cameras pour A, B, C
        show(*allc)
        place_char(hero, (-9, fy(-9), 0), (9, 0)); place_char(charger, (-2.0, fy(-2.0), -2.6), (-9, 0)); place_char(shooter, (3.5, fy(3.5), 4.0), (-9, 0))
        place_char(heavy, (4.5, fy(4.5), -4.2), (-9, 0))
        if boss: place_char(boss, (8.8, fy(8.8), -1.6), (-9, 0))
        for nm, W, H_ in (('bande_1600', 1600, 900), ('bande_832x384', 832, 384)):
            render(ns['make_cam']('cam_' + nm, G(-17.0, 4.6, -3.0), G(1.5, 0.2, 0.2), W, H_, 44), os.path.join(out, nm + '.png'), W, H_)
        if chars == 'new' or S == 'AVANT':
            show()
            wide = ns['make_cam']('cam_large', G(*WIDE['loc']), G(*WIDE['look']), 1600, 900, WIDE['fov'])
            render(wide, os.path.join(out, 'large_facade_bassin.png'), 1600, 900)

def add_gold(root):
    """Galons or du boss d'essai : deux bandes (taille, poitrine) autour du corps, a la mesure du maillage."""
    body = [c_ for c_ in root.children if 'Body' in c_.name]
    zs = [v.co.z for c_ in root.children for v in c_.data.vertices]; H0 = max(zs)
    m = bpy.data.materials.new('M_gold'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (1.0, 0.55, 0.0, 1); bs.inputs['Roughness'].default_value = 0.35
    for fz, hh in ((0.47, 0.05), (0.63, 0.04)):
        z0 = fz * H0; rad = max([max(abs(v.co.x), abs(v.co.y)) for c_ in body for v in c_.data.vertices if abs(v.co.z - z0) < 0.03 * H0] or [0.2 * H0])
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rad * 1.12, depth=hh * 1.3 * H0, location=(0, 0, z0)); b = bpy.context.active_object
        for c_ in list(b.users_collection): c_.objects.unlink(b)
        bpy.data.collections['Fighters'].objects.link(b) if 'Fighters' in bpy.data.collections else bpy.context.scene.collection.objects.link(b)
        b.data.materials.append(m); b.parent = root; b.location = (0, 0, z0)

# plan large : facades du fond (rangee de la rue, au sud) + bassin ; coordonnees du jeu (x est, y haut, z nord)
WIDE = dict(loc=(12.5, 3.0, -9.0), look=(-17.0, 4.5, 22.0), fov=48)

def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mode = argv[0] if argv else 'tex'; fast = '--fast' in argv
    for a in argv:
        for k in ('sun', 'flood', 'warm', 'cool', 'expo'):
            if a.startswith(k + '='): LV[k] = float(a.split('=')[1])
    if mode in ('tex', 'all'):
        for V in STYLES: use_palette(V); print('textures', V, make_set(V, sky_img()))
    if mode in ('render', 'all'):
        names = [a for a in argv[1:] if a in ('AVANT', 'A', 'B', 'C', 'B1', 'B2')] or ['B1', 'B2']
        chars = 'old' if 'persos=old' in argv else None
        ns = load_pool()
        for S in names:
            t = time.time(); render_set(ns, S, fast, chars); print('rendu', S, '%.0f s' % (time.time() - t))

main()
