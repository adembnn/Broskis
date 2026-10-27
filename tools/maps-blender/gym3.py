"""Gymnase de Millbrook v3 (chapitre 1, ticket #13) : scene Blender deterministe refaite de zero + rendus fixes. Aucune integration au moteur.
Lancer :  blender -b --factory-startup --python gym3_tex.py          (textures, une fois)
          blender -b --factory-startup --python gym3.py -- [passe] [--fast] [--shots=a,b]
Repere du plan (R-I) : X est, y haut, z SUD (nord = z negatif), y = 0 sur le parquet ; Blender = (x, -z, y) (fonction G).
Convention du jeu : objets static_ / phys_ / break_ / move_ ; proprietes mass et collider.
Aucun effet reserve a Blender : materiaux = image (terrain / props / decals) ou couleur unie ; contour = coque inversee ; lumieres ordinaires.
Ne touche aucun fichier de src/ ni de public/.
"""
import bpy, bmesh, math, os, sys, json, random, importlib
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import pool_lib; importlib.reload(pool_lib)
pool_lib.configure(os.path.join(HERE, 'gym3-tex'), glows={'glow_flick': ('#A8D8B8', 1.4), 'glow_lens': ('#FFE2B0', 9.0)}, seed=27)
from pool_lib import *
import gym3_props; importlib.reload(gym3_props)
from gym3_props import *

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PASS = next((a for a in argv if a.isdigit()), '1')
FAST = '--fast' in argv
SHOTS = next((a.split('=')[1].split(',') for a in argv if a.startswith('--shots=')), None)
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase'); os.makedirs(OUT, exist_ok=True)

USED = set()
_orig_resolve = pool_lib.resolve
def _tracked(surf):
    USED.add(surf); return _orig_resolve(surf)
pool_lib.resolve = _tracked

# ------------------------------------------------------------------ salle (cotes du plan R-I)
HX, HZ, HH = 18.8, 16.0, 9.0          # demi-largeur, demi-profondeur, hauteur : salle de 37,6 x 32 m
RING_Y = 1.13                          # tablier du ring
STAGE_Y = 1.2

def steps(a, b, h):
    n = max(1, int(math.ceil((b - a) / h - 1e-6))); k = (b - a) / n
    return [a + k * i for i in range(n)] + [b]

def pick(table):
    r = RNG.random(); s = 0
    for k, w in table:
        s += w
        if r <= s: return k
    return table[-1][0]

def bxy(x, z): return Vector((x, -z, 0))      # point du plan jeu -> plan Blender (xy)

def tq(A, pts, surf, ul=1.0, vl=1.0, rots=(0, 2), flip=None):
    s = pick(surf) if isinstance(surf, list) else surf
    A.tilequad(pts, s, min(1.0, ul), min(1.0, vl), RNG.choice(rots), (RNG.random() < .5) if flip is None else flip)

def vq(A, pa, pb, z0, z1, surf, normal, ul=1.0, vl=1.0, rots=(0, 2)):
    """Quad vertical entre les points xy pa et pb, de z0 a z1, dont la face regarde `normal` (xy Blender)."""
    bl = V(pa.x, pa.y, z0); br = V(pb.x, pb.y, z0); tr = V(pb.x, pb.y, z1); tl = V(pa.x, pa.y, z1)
    n = (br - bl).cross(tr - br)
    if n.dot(Vector((normal[0], normal[1], 0))) < 0: bl, br, tr, tl = br, bl, tl, tr
    tq(A, [bl, br, tr, tl], surf, ul, vl, rots)

def vrun(A, a, b, z0, z1, surf, normal, step=1.0, vstep=1.0, rots=(0, 2)):
    L = (b - a).length; n = max(1, int(math.ceil(L / step - 1e-6)))
    zs = steps(z0, z1, vstep)
    for i in range(n):
        pa = a.lerp(b, i / n); pb = a.lerp(b, (i + 1) / n)
        for j in range(len(zs) - 1):
            vq(A, pa, pb, zs[j], zs[j + 1], surf, normal, (pb - pa).length / step, (zs[j + 1] - zs[j]) / vstep, rots)

def floor_line(D, pts, w, name='line_cream', z=0.007):
    """Trait au sol (decalque aligne sur le segment), pts = liste de (x, z) du plan jeu."""
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        p = V(x0, -z0, z); q = V(x1, -z1, z); d = (q - p)
        if d.length < 1e-4: continue
        d.normalize(); n = Vector((-d.y, d.x, 0)) * (w / 2)
        D.quad_uv([p - n, q - n, q + n, p + n], name, [(0, 1), (1, 1), (1, 0), (0, 0)])

FLOOR_W = [('parquet_a', .42), ('parquet_b', .30), ('parquet_c', .28)]

# ================================================================== sol : parquet, lignes de terrain, peinture, traces
def build_terrain():
    A = Acc(); rng = random.Random(41)
    xs = steps(-HX, HX, 1.0); zs = steps(-HZ, HZ, 1.0)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            x0, x1, z0, z1 = xs[i], xs[i + 1], zs[j], zs[j + 1]
            xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
            if abs(xm) < 8.0 and abs(zm) < 8.0: continue                    # sous le ring
            if abs(xm) < 16.0 and zm < -10.6: continue                       # sous les gradins
            if abs(xm) < 10.1 and zm > 13.0: continue                        # sous la scene
            tq(A, [V(x0, -z1, 0), V(x1, -z1, 0), V(x1, -z0, 0), V(x0, -z0, 0)], FLOOR_W, x1 - x0, z1 - z0, rots=(0, 2))
    # sol de la scene : planches noires
    sx = steps(-10.0, 10.0, 1.0); sz = steps(13.0, 15.2, 1.0)
    for i in range(len(sx) - 1):
        for j in range(len(sz) - 1):
            tq(A, [V(sx[i], -sz[j + 1], STAGE_Y), V(sx[i + 1], -sz[j + 1], STAGE_Y), V(sx[i + 1], -sz[j], STAGE_Y), V(sx[i], -sz[j], STAGE_Y)], 'rubber', 1, sz[j + 1] - sz[j], rots=(0, 2))
    ob = A.build('terrain', coll='Terrain', kind='static', mass=0, collider='box', smooth=False)
    ob['mass'] = 0.0
    # decalques au sol (fusionnes dans un 2e objet-feuille pour garder le terrain simple)
    D = Acc()
    for sgn in (-1, 1):                                                           # raquette peinte, lignes du terrain de basket (28 x 15 m, sous le ring au centre)
        xb = sgn * 15.0
        xa, xb = min(sgn * 9.2, sgn * 15.0), max(sgn * 9.2, sgn * 15.0)
        D.quad_uv([V(xa, -2.45, 0.006), V(xb, -2.45, 0.006), V(xb, 2.45, 0.006), V(xa, 2.45, 0.006)], 'paint_key', [(0, 1), (1, 1), (1, 0), (0, 0)])
        floor_line(D, [(xb, -7.6), (xb, 7.6)], 0.09)
        floor_line(D, [(sgn * 9.2, -2.45), (sgn * 15.0, -2.45)], 0.07); floor_line(D, [(sgn * 9.2, 2.45), (sgn * 15.0, 2.45)], 0.07)
        floor_line(D, [(sgn * 9.2, -2.45), (sgn * 9.2, 2.45)], 0.07)
        arc = [(sgn * (14.4 - 6.75 * math.cos(a)), 6.75 * math.sin(a)) for a in [math.radians(t) for t in range(-77, 78, 7)]]
        floor_line(D, [(xb, -6.6), (sgn * 13.0, -6.6)] + arc + [(sgn * 13.0, 6.6), (xb, 6.6)], 0.07, 'line_cream')
        fa = [(sgn * (9.2 + 1.8 * math.cos(math.radians(t))), 1.8 * math.sin(math.radians(t))) for t in range(-90, 91, 15)]
        floor_line(D, fa, 0.06)
    floor_line(D, [(-15.0, -7.6), (15.0, -7.6)], 0.09, 'line_gold'); floor_line(D, [(-15.0, 7.6), (15.0, 7.6)], 0.09, 'line_gold')
    for k in range(4):                                                            # bande jaune au sol, devant les gradins (zone des gradins mobiles)
        x0 = -16 + k * 8
        D.decal('hazard', (x0 + 4, 10.3, 0.012), 8.0, 0.5, (0, 0, 1), up=(0, 1, 0), off=0.0)
    for nm, x, z in (('tape_a', -2.0, 13.4), ('tape_b', 2.4, 13.9), ('tape_a', 6.0, 14.1), ('tape_b', -6.0, 13.6)):          # marques de repetition de la comedie musicale
        D.decal(nm, (x, -z, STAGE_Y + 0.004), 0.4, 0.4, (0, 0, 1), up=(0, 1, 0), off=0.0)
    for i in range(40):                                                           # traces de semelles et de balles
        x = rng.uniform(-17.5, 17.5); z = rng.uniform(-10.2, 12.8)
        if abs(x) < 8.2 and abs(z) < 8.2: continue
        if abs(x) < 16 and z < -10.6: continue
        a = rng.uniform(0, 6.28); D.decal(rng.choice(('scuff_a', 'scuff_b', 'scuff_c', 'scuff_d')), (x, -z, 0.008), rng.uniform(0.7, 1.4), rng.uniform(0.7, 1.4), (0, 0, 1), up=(math.cos(a), math.sin(a), 0), off=0.0)
    return D.build('floor_decals', coll='Decals', kind='static', mass=0, collider='none')

# ================================================================== murs en panneaux (< 7 m, s'estompent), colonnes, tapis, fenetres
SIDES = {   # nom : (debut, fin en plan jeu), normale vers l'interieur (xy Blender), nombre de panneaux
    'S': ((-HX, HZ), (HX, HZ), (0, 1), 6), 'N': ((-HX, -HZ), (HX, -HZ), (0, -1), 6),
    'E': ((HX, -HZ), (HX, HZ), (-1, 0), 5), 'W': ((-HX, -HZ), (-HX, HZ), (1, 0), 5)}

def wall_pos(side, t, z=0.0):
    (x0, z0), (x1, z1), n, k = SIDES[side]
    return V(x0 + (x1 - x0) * t, -(z0 + (z1 - z0) * t), z)

def build_wall_panels():
    objs = []
    for side, ((x0, z0), (x1, z1), nrm, k) in SIDES.items():
        for i in range(k):
            A = Acc(); a = wall_pos(side, i / k); b = wall_pos(side, (i + 1) / k)
            a2 = Vector((a.x, a.y, 0)); b2 = Vector((b.x, b.y, 0))
            vrun(A, a2, b2, 1.2, 4.5, 'brick', nrm, vstep=1.1)
            vrun(A, a2, b2, 4.5, 5.4, 'brick_green', nrm)
            vrun(A, a2, b2, 5.4, 7.4, 'block', nrm)
            vrun(A, a2, b2, 7.4, 8.6, 'block', nrm, vstep=1.2)
            vrun(A, a2, b2, 8.6, HH, 'block', nrm, vstep=0.4)
            L = (b2 - a2).length
            o = A.build(f'wallpanel_{side}{i}', coll='Walls', kind='static', mass=0, collider='box', smooth=False)
            o['panel_width'] = L; objs.append(o)
    return objs

def build_wall_dressing():
    """Colonnes entre panneaux, tapis muraux verts, plinthe, portes de secours, fenetres, panneaux de sortie : fusionne en deux objets."""
    A = Acc(); W = A; rng = random.Random(8)
    for side, ((x0, z0), (x1, z1), nrm, k) in SIDES.items():
        n = Vector((nrm[0], nrm[1], 0))
        for i in range(k + 1):
            p = wall_pos(side, i / k) + n * 0.22
            A.box((0.45, 0.45, HH), (p.x, p.y, HH / 2), 'cream', rot=(0, 0, 0)); A.box((0.5, 0.5, 0.25), (p.x, p.y, 0.125), 'steel'); A.box((0.5, 0.5, 0.25), (p.x, p.y, HH - 0.125), 'steel')
        # tapis muraux 1,2 x 1,25 m (pas derriere les gradins), rail vert fonce et plinthe
        a = wall_pos(side, 0.0); b = wall_pos(side, 1.0); L = (b - a).length; d = (b - a).normalized()
        nm = int(L // 1.2); w = L / nm
        for m in range(nm):
            t = (m + 0.5) / nm; p = a + d * (L * t) + n * 0.07
            if side == 'N': continue
            if side == 'S' and abs(p.x) < 10.2: continue
            if side == 'W' and abs(p.y - 8.4) < 1.3: continue
            if side == 'E' and abs(p.y + 7.2) < 1.3: continue
            yaw = math.atan2(d.y, d.x)
            A.box((w - 0.03, 0.12, 1.22), (p.x, p.y, 0.64), 'green', rot=(0, 0, yaw))
        # fenetres hautes (3 par panneau), cadres d'acier, verre bleu-nuit eclaire par la rue
        for pi in range(k):
            for wi in range(3):
                t = (pi + (wi + 0.5) / 3) / k; p = wall_pos(side, t) + n * 0.04
                yaw = math.atan2(d.y, d.x)
                W.box((1.7, 0.1, 1.2), (p.x, p.y, 8.0), 'steel', rot=(0, 0, yaw)); W.decal('window_night', (p.x + n.x * 0.06, p.y + n.y * 0.06, 8.0), 1.55, 1.05, (n.x, n.y, 0), up=(0, 0, 1), off=0.0)
                W.box((0.05, 0.14, 1.05), (p.x + n.x * 0.04, p.y + n.y * 0.04, 8.0), 'steel', rot=(0, 0, yaw)); W.box((1.55, 0.14, 0.05), (p.x + n.x * 0.04, p.y + n.y * 0.04, 8.0), 'steel', rot=(0, 0, yaw))
    # portes de secours doubles (mur ouest et mur est), barre antipanique, panneau EXIT
    for (sx, zc, nx) in ((-HX, -8.4, 1), (HX, 7.2, -1)):
        yaw = 0.0 if nx > 0 else math.pi
        for sy in (-1, 1):
            A.box((0.08, 0.95, 2.1), (sx + nx * 0.07, -(zc) + sy * 0.49, 1.15), 'steel'); A.box((0.09, 0.8, 1.9), (sx + nx * 0.09, -(zc) + sy * 0.49, 1.15), 'green')
            A.tube((sx + nx * 0.2, -(zc) + sy * 0.9, 1.05), (sx + nx * 0.2, -(zc) + sy * 0.12, 1.05), 0.022, 'steel', seg=6)
        A.box((0.06, 2.1, 0.12), (sx + nx * 0.07, -(zc), 2.25), 'steel')
        A.box((0.18, 0.5, 0.22), (sx + nx * 0.14, -(zc), 2.7), 'cream'); A.decal('exit', (sx + nx * 0.235, -(zc), 2.7), 0.46, 0.2, (nx, 0, 0), up=(0, 0, 1))
    return A, W

# ================================================================== le ring (16 m, tablier a +1,13 m) : structure, poteaux, cordes
def build_ring():
    A = Acc(); rng = random.Random(3)
    # tablier : toile par tuiles de 1 m
    for xa in range(-8, 8):
        for ya in range(-8, 8):
            A.tilequad([V(xa, ya, RING_Y), V(xa + 1, ya, RING_Y), V(xa + 1, ya + 1, RING_Y), V(xa, ya + 1, RING_Y)], 'canvas', 1, 1, rng.randint(0, 3), rng.random() < .5)
    # bordure marine de 0,45 m (matelas du bord) et etoile bleu marine dans son cercle : 3 valeurs sur le tablier (toile, marine, toile sale)
    for side in range(4):
        ang = side * math.pi / 2; c, s = math.cos(ang), math.sin(ang)
        def Rr(u, v): return V(u * c - v * s, u * s + v * c, RING_Y + 0.004)
        for ua in range(-8, 8):
            A.tilequad([Rr(ua, 7.55), Rr(ua + 1, 7.55), Rr(ua + 1, 8.0), Rr(ua, 8.0)], 'navy', 1, 0.45, 0, False)
    pts = []
    for i in range(10):
        r = 4.5 if i % 2 == 0 else 1.9; a = math.pi / 2 + i * math.pi / 5; pts.append((r * math.cos(a), r * math.sin(a)))
    for i in range(10):
        p0 = pts[i]; p1 = pts[(i + 1) % 10]
        A.poly([V(0, 0, RING_Y + 0.006), V(p0[0], p0[1], RING_Y + 0.006), V(p1[0], p1[1], RING_Y + 0.006)], 'navy')
    for i in range(48):
        a0 = 2 * math.pi * i / 48; a1 = 2 * math.pi * (i + 1) / 48
        A.poly([V(5.25 * math.cos(a0), 5.25 * math.sin(a0), RING_Y + 0.006), V(5.5 * math.cos(a0), 5.5 * math.sin(a0), RING_Y + 0.006),
                V(5.5 * math.cos(a1), 5.5 * math.sin(a1), RING_Y + 0.006), V(5.25 * math.cos(a1), 5.25 * math.sin(a1), RING_Y + 0.006)], 'navy')
    # rebord (matelas) et jupe de tissu, 4 faces avec le bandeau CRANKSHAFT
    for (cx, cy, sx, sy) in ((0, 8.05, 16.3, 0.2), (0, -8.05, 16.3, 0.2), (8.05, 0, 0.2, 16.3), (-8.05, 0, 0.2, 16.3)):
        A.box((sx, sy, 0.16), (cx, cy, RING_Y - 0.06), 'navy')
    sk = {'N': (V(-8, 8, 0), V(8, 8, 0), (0, 1)), 'S': (V(8, -8, 0), V(-8, -8, 0), (0, -1)), 'E': (V(8, 8, 0), V(8, -8, 0), (1, 0)), 'W': (V(-8, -8, 0), V(-8, 8, 0), (-1, 0))}
    for k, (p, q, nrm) in sk.items():
        vrun(A, Vector((p.x, p.y, 0)), Vector((q.x, q.y, 0)), 0.0, RING_Y - 0.08, 'cream', nrm, vstep=1.2)
        d = (q - p).normalized()
        for off in (-3.3, 3.3):
            c = (p + q) / 2 + d * off; c = V(c.x + nrm[0] * 0.004, c.y + nrm[1] * 0.004, 0.55)
            A.decal('sign_skirt', c, 4.4, 0.96, (nrm[0], nrm[1], 0), up=(0, 0, 1), off=0.01)
    # palettes sous le ring (volees au patron du garage voisin), empilees au coin sud-ouest
    for k, (px, py, ang) in enumerate(((-9.1, -7.2, 0.15), (-9.3, -7.0, -0.1), (-9.0, -7.1, 0.3))):
        z0 = 0.075 + k * 0.16
        A.box((1.2, 0.8, 0.03), (px, py, z0 + 0.065), 'wood', rot=(0, 0, ang)); A.box((1.2, 0.8, 0.03), (px, py, z0 - 0.065), 'wood', rot=(0, 0, ang))
        for dy in (-0.33, 0.0, 0.33): A.box((1.2, 0.09, 0.1), (px, py, z0), 'wood', rot=(0, 0, ang)) if dy == 0 else A.box((1.2, 0.09, 0.1), (px - dy * math.sin(ang), py + dy * math.cos(ang), z0), 'wood', rot=(0, 0, ang))
    # marches d'acier aux quatre coins : 2 marches de 0,56 m, 1 m de large
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        xc = sx * 8.0; yc = sy * 6.3
        A.box((0.5, 1.0, RING_Y), (xc + sx * 0.25, yc, RING_Y / 2), 'steel')
        A.box((0.5, 0.96, 0.03), (xc + sx * 0.25, yc, RING_Y + 0.0), 'rubber')
        A.box((0.5, 1.0, 0.56), (xc + sx * 0.75, yc, 0.28), 'steel'); A.box((0.5, 0.96, 0.03), (xc + sx * 0.75, yc, 0.56), 'rubber')
        for yy in (-0.5, 0.5): A.tube((xc + sx * 1.0, yc + yy, 0.56), (xc + sx * 1.0, yc + yy, 1.1), 0.018, 'steel', seg=5); A.tube((xc + sx * 1.0, yc + yy, 1.1), (xc + sx * 0.0, yc + yy, 1.7), 0.018, 'steel', seg=5)
    ring = A.build('ring_structure', coll='Ring', kind='static', mass=0, collider='box', outline=0.0)
    # poteaux : cylindres de rayon 0,18 (collision), coussins marine, lampe de coin
    P = Acc()
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        px, py = sx * 7.7, sy * 7.7
        P.cyl(0.18, 0.18, 1.5, (px, py, RING_Y + 0.75), 'steel', seg=14); P.cyl(0.22, 0.22, 0.14, (px, py, RING_Y + 0.07), 'navy', seg=14)
        for hz in (0.42, 0.78, 1.12):
            P.box((0.2, 0.46, 0.3), (px - sx * 0.13, py, RING_Y + hz), 'navy'); P.box((0.46, 0.2, 0.3), (px, py - sy * 0.13, RING_Y + hz), 'navy')
        P.cyl(0.21, 0.2, 0.08, (px, py, RING_Y + 1.52), 'yellow', seg=14); P.sphere((0.1, 0.1, 0.06), (px, py, RING_Y + 1.6), 'glow_white', seg=8, rings=4)
    posts = P.build('ring_posts', coll='Ring', kind='static', mass=0, collider='cylinder', outline=0.012)
    # cordes elastiques : 3 hauteurs, flèche douce
    R = Acc()
    for hz in (0.42, 0.78, 1.12):
        z = RING_Y + hz
        for (a, b) in (((-7.7, 7.7), (7.7, 7.7)), ((7.7, 7.7), (7.7, -7.7)), ((7.7, -7.7), (-7.7, -7.7)), ((-7.7, -7.7), (-7.7, 7.7))):
            pts = []
            for i in range(9):
                t = i / 8; pts.append(V(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z - 0.05 * 4 * t * (1 - t)))
            R.polytube(pts, 0.026, 'cream', sides=6)
            for k in range(1, 8):      # cordes enveloppees de bande de toile marine tous les 2 m
                p = pts[0].lerp(pts[-1], k / 8); p.z = z - 0.05 * 4 * (k / 8) * (1 - k / 8)
                d = (pts[-1] - pts[0]).normalized(); R.tube(p - d * 0.06, p + d * 0.06, 0.034, 'navy', seg=6)
    ropes = R.build('ring_ropes', coll='Ring', kind='static', mass=0, collider='elastic', outline=0.010)
    return ring, posts, ropes

# ================================================================== scene au sud (rideau = entree des adversaires)
def build_stage():
    A = Acc(); S = STAGE_Y
    # contremarche marine (face nord), bords, marches laterales
    vrun(A, V(-10.0, -13.0, 0), V(10.0, -13.0, 0), 0.0, S - 0.12, 'cream', (0, 1), vstep=1.2)
    A.box((20.0, 0.05, 0.14), (0, -12.99, S - 0.07), 'navy')
    for sx in (-1, 1):
        for k in range(3):
            A.box((0.4, 2.2, 0.4 * (k + 1)), (sx * (10.2 + 0.4 * (2 - k)) , -14.1, 0.2 * (k + 1)), 'wood')
        A.box((0.3, 2.2, 0.06), (sx * 10.0, -14.1, S - 0.03), 'cream')
    # tableau de coulisses noir, cadre d'avant-scene, bandeau, rideaux en deux pans (ouverture centrale 3 m)
    for xa in steps_(-10.0, 10.0, 1.0)[:-1]:
        for za in (S, S + 1.0, S + 2.0, S + 3.0, S + 4.0):
            tq(A, [V(xa, -15.85, za), V(xa + 1, -15.85, za), V(xa + 1, -15.85, za + 1), V(xa, -15.85, za + 1)][::-1], 'rubber', 1, 1)
    for sx in (-1, 1): A.box((0.5, 0.6, 5.2), (sx * 9.9, -14.7, S + 2.6), 'green')
    A.box((20.0, 0.4, 1.0), (0, -14.6, S + 4.9), 'green')
    A.decal('valance', (0, -14.4, S + 4.9), 6.6, 1.0, (0, 1, 0), up=(0, 0, 1))
    for sx in (-1, 1):
        for k in range(4):
            xa = sx * (1.5 + 2.0 * k); xb = sx * (1.5 + 2.0 * (k + 1))
            fl = (k % 2 == 1)
            uvs = [(1, 1), (0, 1), (0, 0), (1, 0)] if not fl else [(0, 1), (1, 1), (1, 0), (0, 0)]
            # vu du nord (+x Blender vers la gauche de l'observateur) : bl = x plus grand
            xl, xr = max(xa, xb), min(xa, xb)
            A.quad_uv([V(xl, -14.55, S), V(xr, -14.55, S), V(xr, -14.55, S + 4.2), V(xl, -14.55, S + 4.2)], 'curtain', uvs)
        A.tube((sx * 1.4, -14.5, S), (sx * 1.7, -14.5, S + 4.2), 0.03, 'yellow', seg=5)
    # lune en carton et decor peint (maison, reverbere), suspendus et poses
    A.cyl(0.9, 0.9, 0.04, (-6.0, -14.3, S + 3.0), 'cream', rot=(math.pi / 2, 0, 0), seg=20); A.cyl(0.92, 0.92, 0.03, (-6.0, -14.33, S + 3.0), 'cardboard', rot=(math.pi / 2, 0, 0), seg=20)
    for dx in (-0.5, 0.5): A.tube((-6.0 + dx, -14.3, S + 3.8), (-6.0 + dx * 0.4, -14.3, S + 4.4), 0.006, 'cream', seg=3)
    for (dx, dz, r) in ((0.3, 0.2, 0.18), (-0.25, -0.3, 0.12), (0.1, -0.1, 0.09)): A.cyl(r, r, 0.045, (-6.0 + dx, -14.3 + 0.0, S + 3.0 + dz), 'yellow', rot=(math.pi / 2, 0, 0), seg=10)
    A.box((2.4, 0.06, 3.0), (6.8, -14.0, S + 1.5), 'cream'); A.box((0.5, 0.07, 0.6), (6.2, -13.96, S + 1.9), 'navy'); A.box((0.5, 0.07, 0.6), (7.4, -13.96, S + 1.9), 'navy')
    A.box((0.8, 0.07, 1.4), (6.8, -13.96, S + 0.7), 'green'); A.box((2.5, 0.08, 0.12), (6.8, -13.95, S + 3.0), 'green'); A.tube((7.9, -13.6, S), (7.9, -14.0, S + 2.8), 0.04, 'wood', seg=5)
    A.cyl(0.04, 0.04, 3.2, (-8.6, -14.0, S + 1.6), 'steel', seg=6); A.sphere(0.15, (-8.6, -14.0, S + 3.3), 'glow_warm', seg=8, rings=5)
    return A.build('stage', coll='Stage', kind='static', mass=0, collider='box', smooth=False)

def steps_(a, b, h): return steps(a, b, h)

# ================================================================== toiture : fermes, pannes, plafond, conduits, neons, rampe de Nigel
TRUSS_X = [-16.5, -11.0, -5.5, 0.0, 5.5, 11.0, 16.5]

def build_roof():
    A = Acc(); L = A
    yt, yb = 8.85, 7.5
    for x in TRUSS_X:
        nodes = steps(-HZ + 0.4, HZ - 0.4, 2.0)
        for i in range(len(nodes) - 1):
            za, zb = nodes[i], nodes[i + 1]
            A.tube(V(x, -za, yt), V(x, -zb, yt), 0.05, 'steel', seg=6); A.tube(V(x, -za, yb), V(x, -zb, yb), 0.05, 'steel', seg=6)
            if i % 2 == 0: A.tube(V(x, -za, yt), V(x, -zb, yb), 0.03, 'steel', seg=5)
            else: A.tube(V(x, -za, yb), V(x, -zb, yt), 0.03, 'steel', seg=5)
        for zz in nodes[::2]: A.tube(V(x, -zz, yb), V(x, -zz, yt), 0.025, 'steel', seg=5)
    for z in (-14.0, -7.0, 0.0, 7.0, 14.0): A.tube(V(-HX + 0.3, -z, yt + 0.1), V(HX - 0.3, -z, yt + 0.1), 0.045, 'steel', seg=6)
    for zc in (12.8,): A.cyl(0.42, 0.42, 36.0, (0, -zc, 7.1), 'steel', rot=(0, math.pi / 2, 0), seg=14)       # conduit de ventilation (au-dessus de la scene)
    A.cyl(0.07, 0.07, 36.0, (0, 5.0, 8.1), 'yellow', rot=(0, math.pi / 2, 0), seg=8)
    # 12 neons de plafond (1 clignote : verdatre, plus pale) suspendus a deux chaines
    for r, z in enumerate((-9.0, 0.0, 9.0)):
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            fl = (r == 1 and c == 2)
            A.box((1.5, 0.28, 0.1), (x, -z, 7.05), 'steel'); L.box((1.42, 0.22, 0.03), (x, -z, 6.98), 'glow_flick' if fl else 'glow_white')
            for dx in (-0.6, 0.6): A.tube((x + dx, -z, 7.1), (x + dx, -z, 7.5), 0.006, 'steel', seg=3)
    # cordes a grimper nouees au plafond (decor, sans collision)
    for (x, z) in ((-14.5, 4.0), (14.5, -3.5)):
        A.polytube([V(x, -z, 8.4), V(x + 0.05, -z + 0.04, 6.0), V(x, -z + 0.02, 3.0), V(x - 0.04, -z, 1.1)], 0.028, 'cardboard', sides=6)
        A.sphere(0.08, V(x - 0.04, -z, 1.0), 'cardboard', seg=6, rings=4)
    ob = A.build('roof', coll='Roof', kind='static', mass=0, collider='none', outline=0.0)
    lo = None
    # plafond : panneaux de 2 m, vus d'en dessous
    C = Acc()
    xs = steps(-HX, HX, 2.0); zs = steps(-HZ, HZ, 2.0)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            C.tilequad([V(xs[i], -zs[j], HH), V(xs[i + 1], -zs[j], HH), V(xs[i + 1], -zs[j + 1], HH), V(xs[i], -zs[j + 1], HH)], 'steel', 0.5, 0.5, RNG.randint(0, 3), False)
    cl = C.build('ceiling', coll='Roof', kind='static', mass=0, collider='none', smooth=False)
    return ob, lo, cl

def build_rig():
    """Rampe d'eclairage de Nigel au-dessus du ring (a 6 m, au-dessus de la camera) : fermes carrees, 8 projecteurs, cables au plafond, fanions."""
    A = Acc(); yt, yb = 6.25, 5.85; R = 9.3
    pts = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for (a, b) in zip(pts, pts[1:] + pts[:1]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 1.55)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            pa = V(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, 0); pb = V(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, 0)
            A.tube(V(pa.x, pa.y, yt), V(pb.x, pb.y, yt), 0.045, 'steel', seg=6); A.tube(V(pa.x, pa.y, yb), V(pb.x, pb.y, yb), 0.045, 'steel', seg=6)
            A.tube(V(pa.x, pa.y, yb if i % 2 else yt), V(pb.x, pb.y, yt if i % 2 else yb), 0.025, 'steel', seg=5)
    for (px, py) in pts:
        A.tube(V(px, py, yt), V(px * 0.9, py * 0.9, 8.9), 0.012, 'steel', seg=4); A.tube(V(px, py, yt), V(px * 1.05, py * 1.0, 8.9), 0.012, 'steel', seg=4)
        A.tube(V(px, py, yb), V(px, py, yt), 0.05, 'steel', seg=6)
    cans = []
    for (px, py) in ((-4.0, -R), (4.0, -R), (R, -4.0), (R, 4.0), (4.0, R), (-4.0, R), (-R, 4.0), (-R, -4.0)):
        p = V(px, py, yb - 0.1); tgt = V(px * 0.15, py * 0.15, RING_Y); d = (tgt - p).normalized()
        A.tube(p - d * 0.2, p + d * 0.28, 0.14, 'steel', seg=8); A.tube(p - d * 0.2, p - d * 0.35, 0.09, 'steel', seg=6)
        A.sphere(0.12, p + d * 0.3, 'glow_lens', seg=8, rings=5)
        A.tube(V(p.x, p.y, yb), p, 0.02, 'steel', seg=4)
        cans.append(p)
    # fanions de papier tendus du rig aux murs (la tournee a un budget fanions)
    bunting(A, V(-R, -R, yt - 0.1), V(-HX + 0.4, -7.0, 5.6), 0.5, 12); bunting(A, V(R, -R, yt - 0.1), V(HX - 0.4, -7.5, 5.8), 0.5, 12)
    bunting(A, V(R, R, yt - 0.1), V(R, -R, yt - 0.1), 0.5, 22)
    string_lights(A, V(-R, -R, yb - 0.1), V(R, -R, yb - 0.1), 0.6, 18)
    A.build('ring_rig', coll='Rig', kind='static', mass=0, collider='none', outline=0.0)
    return cans

# ================================================================== decor de murs : tableau, banderoles, fresque, sono, cordons
def build_set_dressing():
    A = Acc(); rng = random.Random(15)
    # tableau d'affichage a ampoules (mur nord, en haut) : HOME 0, GUEST 0, une ampoule grillee
    A.box((4.4, 0.25, 1.9), (0, -(-HZ + 0.2), 6.1), 'steel'); A.box((4.6, 0.12, 0.1), (0, -(-HZ + 0.28), 7.1), 'steel')
    A.decal('scoreboard', (0, -(-HZ + 0.34), 6.1), 4.2, 1.7, (0, -1, 0), up=(0, 0, 1))
    for sx in (-2.0, 2.0): A.tube((sx, -(-HZ + 0.2), 7.0), (sx * 1.05, -(-HZ + 0.4), 8.8), 0.02, 'steel', seg=4)
    # banderoles de titres le long des murs (sans legende sauf STATE CHAMPS 1994) ; fresque du rat musque au mur est
    kinds = ['banner_champs', 'banner_b', 'banner_c', 'banner_d', 'banner_e']
    for i, z in enumerate((-12.0, -7.5, -3.0, 3.0, 7.5, 12.0)):
        A.decal(kinds[(i + 2) % 5], (-HX + 0.07, -z, 6.4), 1.1, 2.0, (1, 0, 0), up=(0, 0, 1))
    for i, z in enumerate((-13.0, -9.5, 9.5, 13.0)):
        A.decal(kinds[i % 5], (HX - 0.07, -z, 6.4), 1.1, 2.0, (-1, 0, 0), up=(0, 0, 1))
    A.decal('muskrat', (HX - 0.07, 0.0, 3.2), 5.4, 4.05, (-1, 0, 0), up=(0, 0, 1))
    for i, x in enumerate((-16.0, -13.5, 13.5, 16.0)):
        A.decal(kinds[(i + 1) % 5], (x, -(HZ - 0.07), 6.3), 1.1, 2.0, (0, 1, 0), up=(0, 0, 1))
    for i, x in enumerate((-13.0, -9.5, 9.5, 13.0)):
        A.decal(kinds[(i + 3) % 5], (x, -(-HZ + 0.07), 6.1), 1.1, 2.0, (0, -1, 0), up=(0, 0, 1))
    # taches de moisissure sous les fenetres
    for (x, z, side) in ((-8.0, -HZ + 0.07, 'N'), (6.0, HZ - 0.07, 'S')):
        A.decal('stain_wall', (x, -z, 6.9), 1.2, 1.8, (0, -1, 0) if side == 'N' else (0, 1, 0), up=(0, 0, 1))
    # manivelles des paniers (boitiers sur les murs est et ouest) et cables
    for sx, nx in ((-HX, 1), (HX, -1)):
        A.box((0.2, 0.3, 0.35), (sx + nx * 0.12, 0, 1.4), 'steel'); A.tube((sx + nx * 0.22, 0, 1.4), (sx + nx * 0.36, 0.14, 1.28), 0.012, 'yellow', seg=4)
        A.cyl(0.06, 0.06, 0.02, (sx + nx * 0.24, 0, 1.48), 'cream', rot=(0, math.pi / 2, 0), seg=8)
        A.polytube([V(sx + nx * 0.18, 0.0, 1.55), V(sx + nx * 0.2, 0.0, 7.0), V(sx + nx * 1.2, 0.0, 8.2), V(sx + nx * 2.5, 0, 8.6)], 0.009, 'rubber', sides=4)
    # affiches de Nigel dessinees a la main, scotchees pres des portes ; projecteur de poursuite de Nigel sur son pied (cote sud-est)
    A.decal('poster_nigel', (-HX + 0.07, 6.6, 1.95), 1.0, 1.45, (1, 0, 0), up=(0, 0, 1)); A.decal('poster_nigel', (HX - 0.07, -9.0, 1.9), 1.0, 1.45, (-1, 0, 0), up=(0.0, 0.03, 1))
    fx, fy = 16.4, -13.2
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        A.tube((fx, fy, 1.7), (fx + 0.8 * math.cos(a), fy + 0.8 * math.sin(a), 0.0), 0.025, 'steel', seg=5); A.cyl(0.05, 0.05, 0.03, (fx + 0.8 * math.cos(a), fy + 0.8 * math.sin(a), 0.015), 'rubber', seg=6)
    A.tube((fx, fy, 1.6), (fx, fy, 2.05), 0.035, 'steel', seg=6)
    d = (V(0.0, 0.0, 1.9) - V(fx, fy, 2.2)).normalized()
    A.tube(V(fx, fy, 2.2) - d * 0.45, V(fx, fy, 2.2) + d * 0.35, 0.17, 'steel', seg=10); A.sphere(0.16, V(fx, fy, 2.2) + d * 0.36, 'glow_lens', seg=8, rings=5)
    A.tube(V(fx, fy, 2.2) - d * 0.45, V(fx, fy, 2.2) - d * 0.65, 0.11, 'steel', seg=8)
    A.tube(V(fx - 0.05, fy, 2.05), V(fx - 0.2, fy + 0.2, 2.45), 0.012, 'yellow', seg=4)
    # horloge de l'ecole arretee a 7 h 10, panneau d'affichage de liege, gaine electrique et boitiers le long des murs ouest et est
    for sx, nx, zc in ((-HX, 1, 8.8), (HX, -1, -9.0)):
        A.cyl(0.4, 0.4, 0.06, (sx + nx * 0.06, -zc, 4.1), 'cream', rot=(0, math.pi / 2, 0), seg=20); A.cyl(0.43, 0.43, 0.04, (sx + nx * 0.05, -zc, 4.1), 'navy', rot=(0, math.pi / 2, 0), seg=20)
        A.box((0.02, 0.025, 0.3), (sx + nx * 0.1, -zc - 0.1, 4.2), 'rubber', rot=(0.5, 0, 0)); A.box((0.02, 0.02, 0.22), (sx + nx * 0.1, -zc + 0.05, 4.18), 'rubber', rot=(-1.2, 0, 0))
        for k in range(12):
            a = k * math.pi / 6; A.box((0.015, 0.02, 0.05), (sx + nx * 0.09, -zc + 0.33 * math.sin(a), 4.1 + 0.33 * math.cos(a)), 'rubber', rot=(a, 0, 0))
    for sx, nx, zc in ((-HX, 1, -5.0), (HX, -1, 11.5)):
        A.box((0.06, 2.0, 1.2), (sx + nx * 0.05, -zc, 2.5), 'wood'); A.box((0.05, 1.86, 1.06), (sx + nx * 0.07, -zc, 2.5), 'cardboard')
        for k in range(7):
            yy = -zc - 0.75 + (k % 4) * 0.5 + rng.uniform(-0.05, 0.05); zz = 2.2 + (k // 4) * 0.5 + rng.uniform(-0.05, 0.1)
            A.box((0.012, 0.3, 0.36), (sx + nx * 0.11, yy, zz), ('cream', 'yellow', 'cream', 'navy', 'cream', 'green', 'yellow')[k], rot=(rng.uniform(-0.12, 0.12), 0, 0))
    for sx, nx in ((-HX, 1), (HX, -1)):
        A.tube((sx + nx * 0.14, -13.0, 3.3), (sx + nx * 0.14, 13.0, 3.3), 0.03, 'steel', seg=6)
        for zz in (-10.0, -3.0, 4.0, 11.0):
            A.box((0.14, 0.2, 0.16), (sx + nx * 0.12, zz, 3.3), 'steel'); A.tube((sx + nx * 0.14, zz, 3.3), (sx + nx * 0.14, zz, 1.3), 0.02, 'steel', seg=5)
    for sx, nx in ((-HX, 1), (HX, -1)):
        A.box((0.08, 0.14, 0.2), (sx + nx * 0.06, 6.0 if nx > 0 else -3.0, 1.55), 'yellow'); A.cyl(0.035, 0.035, 0.02, (sx + nx * 0.11, 6.0 if nx > 0 else -3.0, 1.58), 'rubber', rot=(0, math.pi / 2, 0), seg=8)
    # fontaine a eau (mur ouest) et radiateur de fortune
    A.box((0.5, 0.6, 0.18), (-HX + 0.32, -9.8 + 14.2, 0.95), 'steel'); A.box((0.34, 0.5, 0.74), (-HX + 0.3, 4.4, 0.45), 'cream')
    A.tube((-HX + 0.25, 4.4, 1.1), (-HX + 0.5, 4.4, 1.15), 0.012, 'steel', seg=4); A.cyl(0.1, 0.1, 0.03, (-HX + 0.36, 4.4, 1.05), 'steel', seg=8)
    # rallonge jaune (de la prise murale du mur ouest a la sono, a la cabine et au projecteur) avec rampes de cable
    ext = [V(-HX + 0.2, 7.0, 0.5), V(-HX + 0.3, 7.0, 0.02), V(-16.5, 8.0, 0.02), V(-14.0, 9.3, 0.02), V(-11.8, 10.2, 0.02), V(-9.0, 11.8, 0.02), V(-8.3, 13.5, 0.02), V(-8.2, 13.7, STAGE_Y + 0.05)]
    A.polytube(ext, 0.013, 'yellow', sides=5)
    A.box((0.36, 0.09, 0.06), (-14.0, 9.3, 0.04), 'cream'); A.box((0.9, 0.34, 0.04), (-12.6, 9.7, 0.02), 'yellow'); A.box((0.9, 0.34, 0.04), (-9.4, 11.4, 0.02), 'yellow', rot=(0, 0, 0.5))
    # cordon a poteaux de la zone des juges (ruban jaune)
    for (x, z) in ((-2.4, 10.8), (2.4, 10.8), (-2.4, 8.2), (2.4, 8.2)):
        A.cyl(0.14, 0.14, 0.03, (x, -z, 0.015), 'steel', seg=10); A.tube((x, -z, 0.03), (x, -z, 0.95), 0.017, 'steel', seg=5)
    A.polytube([V(-2.4, -10.8, 0.9), V(2.4, -10.8, 0.88)], 0.012, 'yellow', sides=4)
    # Nigel (static), debout derriere sa cabine
    nigel(A, V(13.8, 9.8, 0.0), yaw_to((13.8, -9.8), (0, 0)))
    A.build('set_dressing', coll='Static', kind='static', mass=0, collider='none', outline=OL)

# ================================================================== lumieres
def build_lights(cans):
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#3A4658'); bg.inputs[1].default_value = 0.8
    for r, z in enumerate((-9.0, 0.0, 9.0)):
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            fl = (r == 1 and c == 2)
            light(f'neon_{r}{c}', 'AREA', G(x, 6.9, z), 430 if not fl else 150, (0.97, 0.99, 1.0), size=2.6, target=G(x, 0, z), shadow=False)
    for i, p in enumerate(cans):
        light(f'par_{i}', 'SPOT', p, 1250, (1.0, 0.86, 0.68), target=V(p.x * 0.15, p.y * 0.15, RING_Y), size=0.25, spot=48, blend=0.6)
    light('fill_south', 'AREA', G(0, 8.0, -4), 900, (0.9, 0.95, 1.0), size=18, target=G(0, 1, 12), shadow=False)
    light('fill_north', 'AREA', G(0, 8.0, 7), 800, (0.9, 0.95, 1.0), size=18, target=G(0, 1, -12), shadow=False)
    light('fill_east', 'AREA', G(14, 7.0, 0), 700, (0.95, 0.97, 1.0), size=14, target=G(-6, 1, 0), shadow=False)
    light('fill_west', 'AREA', G(-14, 7.0, 0), 700, (0.95, 0.97, 1.0), size=14, target=G(6, 1, 0), shadow=False)
    light('stage_wash', 'SPOT', G(0, 6.0, 8.0), 3000, (1.0, 0.8, 0.62), target=G(0, 1.2, 14.0), size=0.6, spot=70, blend=0.8)
    light('stands_wash', 'SPOT', G(0, 6.4, -4.0), 3000, (1.0, 0.9, 0.78), target=G(0, 1.0, -12.5), size=0.6, spot=75, blend=0.8)

# ================================================================== placement des objets physiques (cotes du plan R-I)
def build_props():
    objs = []
    # 6 chaises a ramasser (phys_), eparpillees autour du ring
    for i, (x, z, face) in enumerate(((-9.9, -6.8, (0, 0)), (10.2, -6.1, (0, 0)), (-10.6, 6.9, (0, 0)), (10.4, 6.2, (0, 0)), (3.6, -9.4, (0, 4)), (-4.4, 11.9, (0, 0)))):
        objs.append(chair_single(f'chair{i}', G(x, 0, z), yaw_to((x, z), face) + [0.3, -0.4, 0.9, 2.5, -0.7, 0.2][i]))
    # 3 rangees de 4 chaises liees (break_ 'fracas') : places VIP de Nigel a l'est, une rangee a l'ouest
    objs.append(chair_row('chairrow0', G(11.2, 0, -1.8), yaw_to((11.2, -1.8), (0, -1.8)) + math.pi / 2 * 0 + 0.0, 4))
    objs.append(chair_row('chairrow1', G(12.3, 0, -1.8), yaw_to((12.3, -1.8), (0, -1.8)), 4))
    objs.append(chair_row('chairrow2', G(-11.4, 0, 2.6), yaw_to((-11.4, 2.6), (0, 2.6)), 4))
    objs.append(judges_table(G(0, 0, 9.4), math.pi / 2))
    objs.append(trophy(G(0.9, 0.78, 9.35), 0.3))
    objs.append(ball_cart(G(12.4, 0, 8.6), yaw_to((12.4, 8.6), (0, 0)) + 0.2))
    objs.append(chair_cart(G(-12.8, 0, -7.4), 0.5))
    objs.append(soda_machine(G(-17.9, 0, 3.6), 0.0))
    objs.append(crates(G(14.4, 0, 11.0), 2.6))
    objs.append(janitor_ladder(G(-17.0, 0, -2.4), 0.4))
    objs.append(wetfloor(G(-12.5, 0, 6.6), 0.6))
    objs.append(polisher(G(-15.2, 0, -5.2), 2.4))
    objs.append(hoop('hoop_W', G(-16.3, 6.6, 0), 0.0))
    objs.append(hoop('hoop_E', G(16.3, 6.6, 0), math.pi))
    objs.append(pa_stack(G(-8.2, STAGE_Y, 14.1), math.pi / 2 - 0.15))
    objs.append(merch_stall(G(-14.6, 0, 9.8), 0.0))
    objs.append(nigel_booth(G(12.6, 0, -9.0), yaw_to((12.6, -9.0), (0, 0))))
    objs.append(seesaw(G(-14.0, 0, 1.2), math.pi / 2))
    objs.append(springboard(G(14.2, 0, 3.8), math.pi))
    objs.append(control_post(G(-17.0, 0, -11.0), 0.0))
    return objs

# ================================================================== scene complete
def build_scene():
    clear(); bpy.context.scene.unit_settings.system = 'METRIC'
    build_terrain(); build_wall_panels()
    A, W = build_wall_dressing(); A.build('wall_dressing', coll='Static', kind='static', mass=0, collider='box', outline=0.0)
    build_ring(); build_stage(); build_roof()
    cans = build_rig(); build_set_dressing()
    b = build_bleachers('bleachers'); build_fans(b)
    build_props(); build_lights(cans)

# ------------------------------------------------------------------ rendus
def set_hidden(names_prefix, hide):
    for o in bpy.data.objects:
        if any(o.name.startswith(p) or p in o.name for p in names_prefix): o.hide_render = hide

HERO = (0.0, RING_Y, -4.0)
CAMLINES = []

def check_view(nm, P, O, cp):
    """La camera du jeu reste dans la salle, et rien d'autre que les combattants n'est touche par les rayons camera -> tete et torse des deux combattants."""
    inside = abs(cp.x) < HX - 0.2 and abs(cp.z) < HZ - 0.2 and cp.y < 7.2
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    res = []
    for who, T in (('heros', P), ('adversaire', O)):
        for hn, hh in (('torse', 1.0), ('tete', 1.5)):
            o = G(*cp); tgt = G(T[0], T[1] + hh, T[2]); d = tgt - o; dist = d.length; d.normalize()
            hit, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, o, d, distance=dist - 0.02)
            res.append(f'{who}/{hn} : ' + ('degage' if (not hit or ob.name in ('hero', 'bot_charger', 'bot_heavy', 'bot_shooter')) else f'masque par {ob.name} a {loc.z:.2f} m de haut'))
    CAMLINES.append(f'camera {nm} : ({cp.x:.1f}, {cp.y:.1f}, {cp.z:.1f}) {"dans la salle" if inside else "HORS DE LA SALLE"} ; ' + ' ; '.join(res))


def main():
    build_scene()
    hero = fighter('hero', 'fighter_red', 0.0)
    charger = fighter('bot_charger', 'fighter_orange', 0.0, 1.15)
    heavy = fighter('bot_heavy', 'fighter_orange', 0.0, 1.35)
    shooter = fighter('bot_shooter', 'fighter_orange', 0.0, 0.95)
    tris, per = stats()
    shots = [   # nom, joueur, adversaire (x, y, z) du plan ; le y suit le sol (ring a 1,13)
        ('combat1_ring', (0.0, RING_Y, -4.0), (-1.2, RING_Y, 4.4)),
        ('combat2_est', (11.4, 0.0, 0.6), (8.6, 0.0, -1.6)),
        ('combat3_couloir', (-10.6, 0.0, -9.2), (-4.2, 0.0, -9.6)),
        ('combat4_scene', (7.4, 0.0, 11.6), (1.0, STAGE_Y, 13.6)),
    ]
    camlog = []
    for nm, P, O in shots:
        if SHOTS and nm not in SHOTS and 'all' not in SHOTS: continue
        heavy.hide_render = shooter.hide_render = True
        place(hero, P, (O[0], O[2])); place(charger, O, (P[0], P[2]))
        cp, aim = game_cam_pos(P, O); camlog.append((nm, cp)); check_view(nm, P, O, cp)
        for (W_, H_, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
            if FAST and suf == '': continue
            c = game_cam('cam_' + nm + suf, P, O, W_, H_)
            render(c, os.path.join(OUT, f'{nm}{suf}.png'), W_, H_)
    if not SHOTS or 'affiche' in SHOTS or 'all' in SHOTS:
        heavy.hide_render = shooter.hide_render = False
        place(hero, HERO, (0, 10)); place(charger, (-5, 0, 10.5), (0, -4)); place(heavy, (5, 0, 10.5), (0, -4)); place(shooter, (0, STAGE_Y, 13.5), (0, -4))
        set_hidden(['ceiling'], True)
        wide = make_cam('cam_wide', G(17.6, 6.5, -14.4), G(-2.0, 0.8, 4.5), 1600, 900, 64)
        render(wide, os.path.join(OUT, 'affiche.png'), 1600, 900)
        if not FAST:
            set_hidden(['roof', 'ring_rig', 'wallpanel_', 'ceiling', 'bunting'], True)
            top = make_cam('cam_top', G(0, 60, 0), G(0, 0, 0), 1600, 900, 40, ortho=44); top.rotation_euler = (0, 0, 0); top.data.clip_start = 20
            render(top, os.path.join(OUT, 'dessus.png'), 1600, 900)
            set_hidden(['roof', 'ring_rig', 'wallpanel_', 'ceiling'], False)
            for h in (hero, charger, heavy, shooter): h.hide_render = True
            close = [('gros_plan_juges', G(-4.6, 1.5, 8.9), G(0.4, 0.85, 9.5), 42),
                     ('gros_plan_gradins', G(-5.0, 2.4, -7.2), G(-2.0, 1.9, -12.0), 40),
                     ('gros_plan_coin_gary', G(-11.0, 1.9, -0.6), G(-17.0, 0.9, 0.4), 58),
                     ('gros_plan_ring', G(11.5, 1.6, 4.0), G(8.2, 0.9, 6.3), 46)]
            for nm, loc, look, fov in close:
                render(make_cam('cam_' + nm, loc, look, 1600, 900, fov), os.path.join(OUT, f'{nm}.png'), 1600, 900)
    json.dump({'cams': {n: [round(c.x, 2), round(c.y, 2), round(c.z, 2)] for n, c in camlog}}, open(os.path.join(OUT, 'cameras.json'), 'w'))
    write_measures(tris, per)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'gym3.blend'))

def write_measures(tris, per):
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name != 'Fighters']
    kinds = {k: len([o for o in objs if o.name.startswith(k + '_')]) for k in ('static', 'phys', 'break', 'move')}
    used = sorted({m.name for o in objs for m in o.data.materials if m})
    lay = json.load(open(os.path.join(HERE, 'gym3-tex', 'layout.json')))
    fam = sorted(s for s in USED if s in lay['terrain'] or s in lay['props'])
    dec = sorted(s for s in USED if s in lay['decals'])
    lines = ['MESURES gymnase v3 passe ' + PASS,
             f'triangles (apres modificateurs, contours inclus, sans les mannequins) : {tris}  (budget : 80 000)',
             f'objets de scene : {len(objs)} (budget 62) ; par type : {kinds}',
             f'materiaux utilises ({len(used)}) : ' + ', '.join(used),
             f'familles de surfaces utilisees ({len(fam)}, budget 16) : ' + ', '.join(fam),
             f'decalques utilises ({len(dec)}) : ' + ', '.join(dec),
             f'supports de texte lisibles ({len(lay["text"])}, budget 8) : ' + ', '.join(lay['text']),
             'textures PNG : ' + ', '.join(f"{n} {bpy.data.images[n].size[0]}x{bpy.data.images[n].size[1]}" for n in sorted(bpy.data.images.keys()) if n.endswith('.png'))]
    # appels de dessin (modele jeu) : statiques fusionnes par materiau + panneaux de mur (1 appel chacun, ils s'estompent) + 1 appel par materiau pour chaque famille d'objets mobiles
    dyn = [o for o in objs if o.name.split('_')[0] in ('phys', 'break', 'move')]
    fam_dyn = {}
    for o in dyn:
        key = o.name.rstrip('0123456789').rstrip('_').replace('_W', '').replace('_E', '')
        fam_dyn.setdefault(key, o)
    stat = [o for o in objs if o.name.startswith('static_') and not o.name.startswith('static_wallpanel')]
    panels = [o for o in objs if o.name.startswith('static_wallpanel')]
    smat = {m.name for o in stat for m in o.data.materials if m}
    dyn_calls = sum(len([m for m in o.data.materials if m]) for o in fam_dyn.values())
    merged = len(smat) + dyn_calls
    lines.append(f'appels de dessin, modele jeu : statiques fusionnes par materiau ({len(smat)}) + familles mobiles ({len(fam_dyn)} familles, instances identiques regroupees, {dyn_calls} appels) + panneaux de mur '
                 f'fusionnes en un maillage (le fondu se pilote par un attribut de sommet) = {merged}  (budget 60) ; si les {len(panels)} panneaux restent des maillages separes : {merged + len(panels) - 0}')
    pw = max(o.get('panel_width', 0) for o in panels)
    nofx = []
    for o in objs:
        for m in o.data.materials:
            if not m or m.name == 'M_ink': continue
            nodes = m.node_tree.nodes
            if any(n.bl_idname == 'ShaderNodeTexImage' for n in nodes) or any(n.bl_idname == 'ShaderNodeEmission' for n in nodes): continue
            nofx.append(f'{o.name}:{m.name}')
    emis = sorted({m.name for o in objs for m in o.data.materials if m and any(n.bl_idname == 'ShaderNodeEmission' for n in m.node_tree.nodes) and m.name != 'M_ink'})
    lines.append('AUDIT materiaux sans image (hors emissifs et contour) : ' + (', '.join(sorted(set(nofx))) if nofx else 'vide') + ' ; emissifs (lampes seulement) : ' + ', '.join(emis))
    lines.append('memoire GPU des textures (3 feuilles 1024, KTX2 8 bits par pixel avec mips, estimation) : %.1f Mo (budget 8 Mo) ; non compressees RGBA : %.1f Mo' % (3 * 1024 * 1024 * 1.333 / 1048576, 3 * 1024 * 1024 * 4 * 1.333 / 1048576))
    lines.append(f'plus large panneau de mur : {pw:.2f} m (limite 7)')
    bad = []
    for o in dyn:
        c = o.matrix_world.translation; gx, gz = c.x, -c.y
        hs = max(o.dimensions) / 2
        if (abs(gx) >= 18 or abs(gz) >= 15 or hs > 1.5) and not o.name.startswith('move_bleachers'): bad.append(f'{o.name} ({gx:.1f}, {gz:.1f}, demi-taille {hs:.2f})')
    lines.append('objets mobiles hors |x|<18, |z|<15 ou de demi-taille > 1,5 m (hors gradins, exempts) : ' + (', '.join(bad) if bad else 'aucun'))
    lines += CAMLINES
    import math as _m
    starts = {'Charger': (-5, 10.5), 'Heavy': (5, 10.5), 'Shooter': (0, 13.5)}
    lines.append('apparitions du plan : joueur (0, 1,13, -4) ; ' + ' ; '.join(f'{k} a {_m.hypot(x - 0, z + 4):.1f} m du joueur' for k, (x, z) in starts.items()) + ' (minimum demande : 12 m)')
    lines.append('objets physiques nommes : ' + ', '.join(sorted(o.name for o in dyn)))
    lines.append('plus gros objets (triangles) :'); lines += [f'  {k} {v}' for k, v in sorted(per.items(), key=lambda kv: -kv[1])[:14]]
    open(os.path.join(OUT, 'mesures.txt'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

main()
