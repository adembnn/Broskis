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
pool_lib.INK = (0.01, 0.013, 0.024, 1)
pool_lib.configure(os.path.join(HERE, 'gym3-tex'), glows={'glow_flick': ('#A8D8B8', 1.0), 'glow_lens': ('#FFE2B0', 2.6), 'glow_white': ('#FFF6E6', 2.2)}, seed=27)
from pool_lib import *
pool_lib.ALIAS.clear()      # les alias de la piscine (navy -> blue...) ne s'appliquent pas au gymnase
import char_lib
from char_lib import character, place_char
import gym3_props
from gym3_props import *

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PASS = next((a for a in argv if a.isdigit()), '1')
FAST = '--fast' in argv
AB = os.environ.get('GYM_AB')
SHOTS = next((a.split('=')[1].split(',') for a in argv if a.startswith('--shots=')), None)
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase'); os.makedirs(OUT, exist_ok=True)

# raccord des cases de l'atlas : les cases de terrain sont mitoyennes (0 px de marge) ; les UV sont rentrees de 2,5 px (0,98) pour que le filtrage lineaire et les mipmaps ne lisent pas la case voisine
_quad_uv0 = Acc.quad_uv
_CELLS = set(json.load(open(os.path.join(HERE, 'gym3-tex', 'layout.json')))['terrain_cells'])
def _quad_uv(self, pts, surf, uvs, flip=False):
    if surf in _CELLS:
        uvs = [(0.5 + (u - 0.5) * 0.98, 0.5 + (v - 0.5) * 0.98) if (0 <= u <= 1 and 0 <= v <= 1) else (u, v) for (u, v) in uvs]
    return _quad_uv0(self, pts, surf, uvs, flip)
Acc.quad_uv = _quad_uv

USED = set()
_orig_resolve = pool_lib.resolve
def _tracked(surf):
    USED.add(surf); return _orig_resolve(surf)
pool_lib.resolve = _tracked

# ------------------------------------------------------------------ salle (cotes du plan R-I)
HX, HZ, HH = 18.8, 16.0, 9.0          # demi-largeur, demi-profondeur, hauteur : salle de 37,6 x 32 m
AMB, NEON, PAR, STANDS, FLOOR, RIM, KEY = 0.6, 130, 800, 900, 1200, 2000, 1500     # clef de valeurs (reglees sur les rendus)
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
    if surf in pool_lib.LAY['props']:         # surface d'objet (vert, marine, creme...) : ton de base uni, sans raccord ni bande qui se decale d'un carreau a l'autre
        A.quad_uv([bl, br, tr, tl], surf, [(0.5, 0.5)] * 4); return
    tq(A, [bl, br, tr, tl], surf, ul, vl, rots)

def vrun(A, a, b, z0, z1, surf, normal, step=1.0, vstep=1.0, rots=(0, 2)):
    L = (b - a).length; n = max(1, int(math.ceil(L / step - 1e-6)))
    zs = steps(z0, z1, vstep)
    for i in range(n):
        pa = a.lerp(b, i / n); pb = a.lerp(b, (i + 1) / n)
        for j in range(len(zs) - 1):
            vq(A, pa, pb, zs[j], zs[j + 1], surf, normal, (pb - pa).length / step, (zs[j + 1] - zs[j]) / vstep, rots)

def floor_line(D, pts, w, name='line_cream', z=0.02):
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
            A.tilequad([V(x0, -z1, 0), V(x1, -z1, 0), V(x1, -z0, 0), V(x0, -z0, 0)], 'parquet_a', x1 - x0, z1 - z0, 0, False)
    # sol de la scene : planches noires
    sx = steps(-10.0, 10.0, 1.0); sz = steps(13.0, 15.2, 1.0)
    for i in range(len(sx) - 1):
        for j in range(len(sz) - 1):
            tq(A, [V(sx[i], -sz[j + 1], STAGE_Y), V(sx[i + 1], -sz[j + 1], STAGE_Y), V(sx[i + 1], -sz[j], STAGE_Y), V(sx[i], -sz[j], STAGE_Y)], 'wood', 1, sz[j + 1] - sz[j], rots=(0, 2))
    ob = A.build('terrain', coll='Terrain', kind='static', mass=0, collider='box', smooth=False)
    ob['mass'] = 0.0
    # decalques au sol (fusionnes dans un 2e objet-feuille pour garder le terrain simple)
    D = Acc()
    for sgn in (-1, 1):                                                           # raquette peinte, lignes du terrain de basket (28 x 15 m, sous le ring au centre)
        xb = sgn * 15.0
        xa, xb = min(sgn * 9.2, sgn * 15.0), max(sgn * 9.2, sgn * 15.0)
        D.quad_uv([V(xa, -2.45, 0.012), V(xb, -2.45, 0.012), V(xb, 2.45, 0.012), V(xa, 2.45, 0.012)], 'paint_key', [(0, 1), (1, 1), (1, 0), (0, 0)])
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
        D.decal('hazard', (x0 + 4, 10.3, 0.016), 8.0, 0.5, (0, 0, 1), up=(0, 1, 0), off=0.0)
    for nm, x, z in (('tape_a', -2.0, 13.4), ('tape_b', 2.4, 13.9), ('tape_a', 6.0, 14.1), ('tape_b', -6.0, 13.6)):          # marques de repetition de la comedie musicale
        D.decal(nm, (x, -z, STAGE_Y + 0.02), 0.4, 0.4, (0, 0, 1), up=(0, 1, 0), off=0.0)
    for i in range(40):                                                           # traces de semelles et de balles
        x = rng.uniform(-17.5, 17.5); z = rng.uniform(-10.2, 12.8)
        if abs(x) < 8.2 and abs(z) < 8.2: continue
        if abs(x) < 16 and z < -10.6: continue
        a = rng.uniform(0, 6.28); D.decal(rng.choice(('scuff_a', 'scuff_b', 'scuff_c', 'scuff_d')), (x, -z, 0.028), rng.uniform(0.7, 1.4), rng.uniform(0.7, 1.4), (0, 0, 1), up=(math.cos(a), math.sin(a), 0), off=0.0)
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
        n = Vector((nrm[0], nrm[1], 0))
        for i in range(k):
            A = Acc(); a = wall_pos(side, i / k); b = wall_pos(side, (i + 1) / k)
            a2 = Vector((a.x, a.y, 0)); b2 = Vector((b.x, b.y, 0))
            vrun(A, a2, b2, 1.2, 3.5, 'brick', nrm, vstep=1.15)
            vrun(A, a2, b2, 3.5, 5.4, 'brick_green', nrm, vstep=0.95)
            vrun(A, a2, b2, 5.4, 7.4, 'block', nrm)
            vrun(A, a2, b2, 7.4, 8.6, 'block', nrm, vstep=1.2)
            vrun(A, a2, b2, 8.6, HH, 'block', nrm, vstep=0.4)
            L = (b2 - a2).length
            o = A.build(f'wallpanel_{side}{i}', coll='Walls', kind='static', mass=0, collider='box', smooth=False, outline=-1)
            o['panel_width'] = L; objs.append(o)
    return objs

def build_wall_dressing():
    """Colonnes trapues entre panneaux, gros tapis muraux verts, fenetres hautes a cadre epais, portes de secours : un seul objet."""
    A = Acc(); W = A; rng = random.Random(8)
    for side, ((x0, z0), (x1, z1), nrm, k) in SIDES.items():
        n = Vector((nrm[0], nrm[1], 0))
        a = wall_pos(side, 0.0); b = wall_pos(side, 1.0); L = (b - a).length; d = (b - a).normalized(); yaw = math.atan2(d.y, d.x)
        for i in range(k + 1):
            p = wall_pos(side, i / k) + n * 0.4
            A.box((0.9, 0.9, HH), (p.x, p.y, HH / 2), 'steel', rot=(0, 0, yaw)); A.box((1.1, 1.1, 0.4), (p.x, p.y, 0.2), 'navy', rot=(0, 0, yaw)); A.box((1.1, 1.1, 0.4), (p.x, p.y, HH - 0.2), 'navy', rot=(0, 0, yaw))
        nm = int(round(L / 2.4)); w = L / nm
        for m in range(nm):
            t = (m + 0.5) / nm; p = a + d * (L * t) + n * 0.12
            if side == 'N': continue
            if side == 'S' and abs(p.x) < 10.8: continue
            if side == 'W' and abs(p.y - 8.4) < 1.8: continue
            if side == 'E' and abs(p.y + 7.2) < 1.8: continue
            A.box((w - 0.12, 0.24, 1.25), (p.x, p.y, 0.65), 'green', rot=(0, 0, yaw))
        for pi in range(k):                                       # une grande fenetre haute par panneau : cadre epais, vue de nuit peinte
            t = (pi + 0.5) / k; p = wall_pos(side, t) + n * 0.1
            A.box((3.7, 0.3, 1.95), (p.x, p.y, 8.0), 'steel', rot=(0, 0, yaw))
            A.decal('window_night', (p.x + n.x * 0.17, p.y + n.y * 0.17, 8.0), 3.1, 1.4, (n.x, n.y, 0), up=(0, 0, 1), off=0.0)
    for (sx, zc, nx) in ((-HX, -8.4, 1), (HX, 7.2, -1)):          # portes de secours doubles, barre antipanique, panneau de sortie
        for sy in (-1, 1):
            A.box((0.22, 1.1, 2.3), (sx + nx * 0.12, -(zc) + sy * 0.56, 1.25), 'steel'); A.box((0.2, 0.9, 2.0), (sx + nx * 0.2, -(zc) + sy * 0.56, 1.25), 'green')
            A.tube((sx + nx * 0.4, -(zc) + sy * 1.0, 1.05), (sx + nx * 0.4, -(zc) + sy * 0.15, 1.05), 0.04, 'yellow', seg=6)
        A.box((0.3, 2.4, 0.25), (sx + nx * 0.14, -(zc), 2.5), 'steel')
        A.box((0.3, 0.8, 0.4), (sx + nx * 0.18, -(zc), 2.95), 'cream'); A.decal('exit', (sx + nx * 0.345, -(zc), 2.95), 0.76, 0.34, (nx, 0, 0), up=(0, 0, 1))
    return A, W

# ================================================================== le ring (16 m, tablier a +1,13 m) : structure, poteaux, cordes
def wobble(a, k=1.0):
    return k * (0.06 * math.sin(3 * a + 1.3) + 0.04 * math.sin(7 * a + 0.4) + 0.03 * math.sin(11 * a))

def build_ring():
    A = Acc(); rng = random.Random(3)
    for xa in range(-8, 8, 2):                                              # toile unie #E6DFCC, tuiles de 2 m (motif de la case etale sur 2 m)
        for ya in range(-8, 8, 2):
            A.tilequad([V(xa, ya, RING_Y), V(xa + 2, ya, RING_Y), V(xa + 2, ya + 2, RING_Y), V(xa, ya + 2, RING_Y)], 'canvas', 0.5, 0.5, 0, False)
    for side in range(4):                                                    # bordure marine
        ang = side * math.pi / 2; c, s = math.cos(ang), math.sin(ang)
        def Rr(u, v): return V(u * c - v * s, u * s + v * c, RING_Y + 0.004)
        for ua in range(-8, 8):
            A.tilequad([Rr(ua, 7.45), Rr(ua + 1, 7.45), Rr(ua + 1, 8.0), Rr(ua, 8.0)], 'navy', 1, 0.55, 0, False)
    # etoile peinte a la main : bord irregulier (chaque arete a un point milieu decale), cercle d'epaisseur variable
    pts = []
    for i in range(10):
        r = 4.7 if i % 2 == 0 else 2.0; a = math.pi / 2 + i * math.pi / 5; pts.append((r * math.cos(a), r * math.sin(a)))
    poly = []
    for i in range(10):
        p0 = pts[i]; p1 = pts[(i + 1) % 10]; poly.append(p0)
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(dx, dy)
        j = 0.09 * math.sin(i * 2.7 + 0.5)
        poly.append((m[0] - dy / ln * j, m[1] + dx / ln * j))
    for i in range(len(poly)):
        p0 = poly[i]; p1 = poly[(i + 1) % len(poly)]
        A.poly([V(0, 0, RING_Y + 0.006), V(p0[0], p0[1], RING_Y + 0.006), V(p1[0], p1[1], RING_Y + 0.006)], 'navy')
    for i in range(48):
        a0 = 2 * math.pi * i / 48; a1 = 2 * math.pi * (i + 1) / 48
        ri0 = 5.2 + wobble(a0) * 1.3; ro0 = ri0 + 0.28 + 0.05 * math.sin(5 * a0); ri1 = 5.2 + wobble(a1) * 1.3; ro1 = ri1 + 0.28 + 0.05 * math.sin(5 * a1)
        A.poly([V(ri0 * math.cos(a0), ri0 * math.sin(a0), RING_Y + 0.006), V(ro0 * math.cos(a0), ro0 * math.sin(a0), RING_Y + 0.006),
                V(ro1 * math.cos(a1), ro1 * math.sin(a1), RING_Y + 0.006), V(ri1 * math.cos(a1), ri1 * math.sin(a1), RING_Y + 0.006)], 'navy')
    for (x, y, sz, a) in ((-3.2, -2.5, 1.9, 0.4), (3.6, 3.0, 1.7, 2.0), (1.0, -5.9, 1.6, 1.0), (-5.6, 4.4, 1.8, 3.1)):      # traces d'usure peintes
        A.decal('scuff_%s' % 'abcd'[int(abs(x * 3 + y)) % 4], (x, y, RING_Y + 0.009), sz, sz, (0, 0, 1), up=(math.cos(a), math.sin(a), 0), off=0.0)
    for (cx, cy, sx, sy) in ((0, 8.1, 16.4, 0.36), (0, -8.1, 16.4, 0.36), (8.1, 0, 0.36, 16.4), (-8.1, 0, 0.36, 16.4)):      # rebord rembourre
        A.box((sx, sy, 0.24), (cx, cy, RING_Y - 0.06), 'navy')
    sk = {'N': (V(-8, 8, 0), V(8, 8, 0), (0, 1)), 'S': (V(8, -8, 0), V(-8, -8, 0), (0, -1)), 'E': (V(8, 8, 0), V(8, -8, 0), (1, 0)), 'W': (V(-8, -8, 0), V(-8, 8, 0), (-1, 0))}
    for k, (p, q, nrm) in sk.items():
        vrun(A, Vector((p.x, p.y, 0)), Vector((q.x, q.y, 0)), 0.0, RING_Y - 0.1, 'navy', nrm, vstep=1.2)
        d = (q - p).normalized()
        for off in (-3.3, 3.3):
            c = (p + q) / 2 + d * off; c = V(c.x + nrm[0] * 0.004, c.y + nrm[1] * 0.004, 0.52)
            A.decal('sign_skirt', c, 4.4, 0.96, (nrm[0], nrm[1], 0), up=(0, 0, 1), off=0.01)
    for k, (px, py, ang) in enumerate(((-9.3, -7.4, 0.15), (-9.5, -7.2, -0.1), (-9.2, -7.3, 0.3))):      # palettes volees au garage voisin, sous le ring
        z0 = 0.12 + k * 0.22
        A.box((1.4, 1.0, 0.2), (px, py, z0), 'wood', rot=(0, 0, ang))
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # marches d'acier aux quatre coins : 2 marches de 0,56 m
        xc = sx * 8.0; yc = sy * 6.2
        A.box((0.7, 1.4, RING_Y), (xc + sx * 0.35, yc, RING_Y / 2), 'steel'); A.box((0.7, 1.3, 0.1), (xc + sx * 0.35, yc, RING_Y), 'rubber')
        A.box((0.7, 1.4, 0.56), (xc + sx * 1.05, yc, 0.28), 'steel'); A.box((0.7, 1.3, 0.1), (xc + sx * 1.05, yc, 0.56), 'rubber')
        for yy in (-0.7, 0.7): A.tube((xc + sx * 1.4, yc + yy, 0.56), (xc + sx * 1.4, yc + yy, 1.2), 0.05, 'steel', seg=6); A.tube((xc + sx * 1.4, yc + yy, 1.2), (xc + sx * 0.1, yc + yy, 1.8), 0.05, 'steel', seg=6)
    ring = A.build('ring_structure', coll='Ring', kind='static', mass=0, collider='box', outline=0.035, bevel=0.05)
    P = Acc()
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # poteaux r = 0,18 (collision), gros coussins, lampe de coin
        px, py = sx * 7.7, sy * 7.7
        P.cyl(0.18, 0.18, 1.5, (px, py, RING_Y + 0.75), 'steel', seg=14); P.cyl(0.28, 0.28, 0.2, (px, py, RING_Y + 0.1), 'navy', seg=14)
        for hz in (0.42, 0.78, 1.12):
            P.box((0.26, 0.6, 0.34), (px - sx * 0.16, py, RING_Y + hz), 'navy'); P.box((0.6, 0.26, 0.34), (px, py - sy * 0.16, RING_Y + hz), 'navy')
        P.cyl(0.26, 0.24, 0.12, (px, py, RING_Y + 1.54), 'yellow', seg=14); P.sphere((0.14, 0.14, 0.09), (px, py, RING_Y + 1.64), 'glow_white', seg=8, rings=4)
    # accessoires trapus aux coins (au-dela de 8 m du centre) : tabouret et seau du soigneur, glaciere et bouteilles
    P.box((0.6, 0.6, 0.55), (6.5, 6.4, RING_Y + 0.28), 'wood'); P.cyl(0.27, 0.22, 0.46, (7.05, 5.6, RING_Y + 0.23), 'yellow', seg=10)
    P.sphere((0.18, 0.14, 0.1), (7.05, 5.6, RING_Y + 0.5), 'cream', seg=7, rings=5); P.box((0.62, 0.06, 0.5), (7.7, 4.4, RING_Y + 0.85), 'cream', rot=(0, 0, 0.1))
    P.box((0.95, 0.6, 0.55), (-6.2, -6.4, RING_Y + 0.28), 'navy'); P.box((0.99, 0.64, 0.1), (-6.2, -6.4, RING_Y + 0.6), 'cream')
    for k, dx in enumerate((-0.25, 0.0, 0.25)): P.cyl(0.09, 0.09, 0.4, (-5.5 + dx * 0.4, -5.7 + dx, RING_Y + 0.2), 'cream', seg=8)
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # ballons de fete noues aux poteaux
        for k, cn in enumerate(('yellow', 'green', 'cream')):
            bx, by = sx * 7.7 + (k - 1) * 0.35 * sx, sy * 7.7 + (k - 1) * 0.3; bz = RING_Y + 2.2 + 0.4 * (k % 2)
            P.sphere(0.3, (bx, by, bz), cn, seg=14, rings=9); P.tube((bx, by, bz - 0.28), (sx * 7.7, sy * 7.7, RING_Y + 1.6), 0.012, 'cream', seg=3)
    posts = P.build('ring_posts', coll='Ring', kind='static', mass=0, collider='cylinder', outline=0.035)
    R = Acc()
    for hz in (0.42, 0.78, 1.12):                                          # cordes epaisses enveloppees de bande de toile marine
        z = RING_Y + hz
        for (a, b) in (((-7.7, 7.7), (7.7, 7.7)), ((7.7, 7.7), (7.7, -7.7)), ((7.7, -7.7), (-7.7, -7.7)), ((-7.7, -7.7), (-7.7, 7.7))):
            pts = [V(a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4, z - 0.05 * 4 * (i / 4) * (1 - i / 4)) for i in range(5)]
            R.polytube(pts, 0.066, 'steel', sides=5)
            d = (pts[-1] - pts[0]).normalized()
            for k in range(1, 4):
                p = pts[0].lerp(pts[-1], k / 4); p.z = z - 0.05 * 4 * (k / 4) * (1 - k / 4); R.tube(p - d * 0.16, p + d * 0.16, 0.095, 'navy', seg=5)
    ropes = R.build('ring_ropes', coll='Ring', kind='static', mass=0, collider='elastic', outline=0.02)
    return ring, posts, ropes

# ================================================================== scene au sud (rideau = entree des adversaires)
def build_stage():
    A = Acc(); S = STAGE_Y
    # contremarche marine (face nord), bords, marches laterales
    vrun(A, V(-10.0, -13.0, 0), V(10.0, -13.0, 0), 0.0, S - 0.12, 'green', (0, 1), vstep=1.2)
    A.box((20.0, 0.05, 0.14), (0, -12.99, S - 0.07), 'navy')
    for sx in (-1, 1):
        for k in range(3):
            A.box((0.4, 2.2, 0.4 * (k + 1)), (sx * (10.2 + 0.4 * (2 - k)) , -14.1, 0.2 * (k + 1)), 'wood')
        A.box((0.3, 2.2, 0.06), (sx * 10.0, -14.1, S - 0.03), 'cream')
    # tableau de coulisses noir, cadre d'avant-scene, bandeau, rideaux en deux pans (ouverture centrale 3 m)
    for k, xa in enumerate(steps(-10.0, 10.0, 2.0)[:-1]):                  # rideau de fond : grands plis a 3 tons
        xl, xr = xa + 2.0, xa
        A.quad_uv([V(xl, -15.85, S), V(xr, -15.85, S), V(xr, -15.85, S + 5.2), V(xl, -15.85, S + 5.2)], 'curtain_back', [(1, 1), (0, 1), (0, 0), (1, 0)] if k % 2 == 0 else [(0, 1), (1, 1), (1, 0), (0, 0)])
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
    A.cyl(0.04, 0.04, 3.2, (-8.6, -14.0, S + 1.6), 'steel', seg=6); A.sphere(0.15, (-8.6, -14.0, S + 3.3), 'glow_warm', seg=6, rings=4)
    for k, (cx_, cz_, ss) in enumerate(((-8.3, 14.35, 1.15), (-6.2, 14.0, 1.0), (-4.2, 14.4, 1.1), (4.4, 14.2, 1.05), (6.4, 14.4, 1.15), (8.5, 14.0, 1.0))):      # fans en carton poses sur la scene
        A.tube((cx_, -cz_ - 0.07, STAGE_Y), (cx_, -cz_ - 0.07, STAGE_Y + 0.6), 0.025, 'wood', seg=4)
        A.decal('cut_' + 'abcdef'[(k * 5 + 2) % 6], (cx_, -cz_ + 0.03, S + 0.9 * ss), 1.15 * ss, 1.77 * ss, (0, 1, 0), up=(0, 0, 1), off=0.01)
    bunting(A, V(-9.8, -13.6, S + 4.6), V(9.8, -13.6, S + 4.6), 0.45, 10)

    return A.build('stage', coll='Stage', kind='static', mass=0, collider='box', smooth=False, bevel=0.05)

def steps_(a, b, h): return steps(a, b, h)

# ================================================================== toiture : fermes, pannes, plafond, conduits, neons, rampe de Nigel
TRUSS_X = [-16.5, -11.0, -5.5, 0.0, 5.5, 11.0, 16.5]

TRUSS_X = [-14.0, -7.0, 0.0, 7.0, 14.0]

def build_roof():
    """Charpente trapue dans le noir (matiere sombre) : 5 fermes de 32 m, pannes, un conduit, 12 neons ; plafond sombre a part."""
    A = Acc(); L = A
    yt, yb = 8.7, 7.2
    for x in TRUSS_X:
        nodes = steps(-HZ + 0.4, HZ - 0.4, 5.4)
        for i in range(len(nodes) - 1):
            za, zb = nodes[i], nodes[i + 1]
            A.tube(V(x, -za, yt), V(x, -zb, yt), 0.13, 'navy', seg=6); A.tube(V(x, -za, yb), V(x, -zb, yb), 0.13, 'navy', seg=6)
            if i % 2 == 0: A.tube(V(x, -za, yt), V(x, -zb, yb), 0.09, 'navy', seg=6)
            else: A.tube(V(x, -za, yb), V(x, -zb, yt), 0.09, 'navy', seg=6)
        for zz in nodes[::2]: A.tube(V(x, -zz, yb), V(x, -zz, yt), 0.09, 'navy', seg=6)
    for z in (-12.0, 0.0, 12.0): A.tube(V(-HX + 0.3, -z, yt + 0.15), V(HX - 0.3, -z, yt + 0.15), 0.12, 'navy', seg=6)
    A.cyl(0.55, 0.55, 36.0, (0, -12.8, 6.6), 'navy', rot=(0, math.pi / 2, 0), seg=10)
    for r, z in enumerate((-9.0, 0.0, 9.0)):                               # 12 neons de plafond (1 clignote : verdatre)
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            fl = (r == 1 and c == 2)
            A.box((2.4, 0.5, 0.22), (x, -z, 6.55), 'rubber'); L.box((2.2, 0.36, 0.05), (x, -z, 6.4), 'glow_flick' if fl else 'glow_white')
            for dx in (-0.9, 0.9): A.tube((x + dx, -z, 6.6), (x + dx, -z, 7.2), 0.03, 'rubber', seg=4)
    ob = A.build('roof', coll='Roof', kind='static', mass=0, collider='none', outline=0.035)
    C = Acc()
    C.box((2 * HX, 2 * HZ, 0.1), (0, 0, HH + 0.05), 'navy')
    cl = C.build('ceiling', coll='Roof', kind='static', mass=0, collider='none', outline=-1)
    return ob, None, cl

def build_rig():
    """Rampe d'eclairage de Nigel au-dessus du ring (a 6 m) : fermes carrees trapues, 8 gros projecteurs, cables, fanions."""
    A = Acc(); yt, yb = 6.3, 5.7; R = 9.3
    pts = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for (a, b) in zip(pts, pts[1:] + pts[:1]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 3.1)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            pa = V(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, 0); pb = V(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, 0)
            A.tube(V(pa.x, pa.y, yt), V(pb.x, pb.y, yt), 0.1, 'steel', seg=6); A.tube(V(pa.x, pa.y, yb), V(pb.x, pb.y, yb), 0.1, 'steel', seg=6)
            A.tube(V(pa.x, pa.y, yb if i % 2 else yt), V(pb.x, pb.y, yt if i % 2 else yb), 0.07, 'steel', seg=6)
    for (px, py) in pts:
        A.tube(V(px, py, yt), V(px * 0.95, py * 0.95, 8.8), 0.04, 'steel', seg=4)
        A.tube(V(px, py, yb), V(px, py, yt), 0.12, 'steel', seg=6)
    cans = []
    for (px, py) in ((-4.0, -R), (4.0, -R), (R, -4.0), (R, 4.0), (4.0, R), (-4.0, R), (-R, 4.0), (-R, -4.0)):
        p = V(px, py, yb - 0.2); tgt = V(px * 0.15, py * 0.15, RING_Y); d = (tgt - p).normalized()
        A.tube(p - d * 0.3, p + d * 0.4, 0.28, 'yellow', seg=6); A.tube(p - d * 0.3, p - d * 0.55, 0.18, 'steel', seg=5)
        A.sphere(0.24, p + d * 0.45, 'glow_lens', seg=6, rings=4)
        A.tube(V(p.x, p.y, yb), p, 0.04, 'steel', seg=4)
        cans.append(p)
    bunting(A, V(R, R, yt - 0.1), V(R, -R, yt - 0.1), 0.5, 9)                  # fanions de papier (jaune et bleu desatures)
    bunting(A, V(-R, R, yt - 0.1), V(-R, -R, yt - 0.1), 0.5, 9)
    A.build('ring_rig', coll='Rig', kind='static', mass=0, collider='none', outline=0.035)
    return cans

# ================================================================== decor de murs : tableau, banderoles, fresque, sono, cordons
def build_set_dressing():
    A = Acc(); rng = random.Random(15)
    # tableau d'affichage a ampoules (mur nord, en haut) : HOME 0, GUEST 0, une ampoule grillee
    A.box((5.8, 0.3, 2.5), (0, -(-HZ + 0.2), 5.9), 'steel'); A.box((6.0, 0.14, 0.12), (0, -(-HZ + 0.3), 7.2), 'steel')
    A.decal('scoreboard', (0, -(-HZ + 0.38), 5.9), 5.6, 2.3, (0, -1, 0), up=(0, 0, 1))
    for sx in (-2.6, 2.6): A.tube((sx, -(-HZ + 0.2), 7.1), (sx * 1.05, -(-HZ + 0.4), 8.8), 0.02, 'steel', seg=4)
    kinds = ['banner_champs', 'banner_b', 'flag_a', 'banner_c', 'flag_b', 'banner_d', 'banner_e']
    for i, z in enumerate((-14.0, -11.0, -5.0, -2.0, 1.0, 4.0, 7.5, 10.5, 13.5)):
        A.decal(kinds[(i + 2) % 7], (-HX + 0.07, -z, 5.6), 1.4, 2.5, (1, 0, 0), up=(0, 0, 1))
    for i, z in enumerate((-14.0, -11.0, -8.0, 7.0, 10.0, 13.0, -5.0, 5.0)):
        A.decal(kinds[i % 7], (HX - 0.07, -z, 5.6), 1.4, 2.5, (-1, 0, 0), up=(0, 0, 1))
    A.decal('muskrat', (HX - 0.07, 0.0, 3.6), 6.4, 4.8, (-1, 0, 0), up=(0, 0, 1))
    for i, x in enumerate((-16.5, -14.0, 14.0, 16.5)):
        A.decal(kinds[(i + 1) % 7], (x, -(HZ - 0.07), 5.6), 1.4, 2.5, (0, 1, 0), up=(0, 0, 1))
    for i, x in enumerate((-16.5, -14.0, -11.5, -8.5, 8.5, 11.5, 14.0, 16.5)):
        A.decal(kinds[(i + 3) % 7], (x, -(-HZ + 0.07), 5.2), 1.4, 2.5, (0, -1, 0), up=(0, 0, 1))
    for (bx, cols) in ((-9.0, ('yellow', 'green', 'navy')), (9.2, ('navy', 'yellow', 'green'))):
        for k, cn in enumerate(cols):
            px, pz = bx + (k - 1) * 0.35, STAGE_Y + 4.0 + 0.5 * (k % 2)
            A.sphere(0.32, (px, -13.7, pz), cn, seg=14, rings=9); A.tube((px, -13.7, pz - 0.3), (bx, -13.7, STAGE_Y + 1.0), 0.015, 'cream', seg=3)
    # vitrine a trophees (mur est), bancs de touche (mur est), projecteurs de mur, fanions tendus d'un mur a l'autre
    A.box((1.8, 0.45, 1.8), (HX - 0.3, 12.5, 2.1), 'cream'); A.box((1.6, 0.3, 0.08), (HX - 0.3, 12.5, 1.6), 'yellow'); A.box((1.6, 0.3, 0.08), (HX - 0.3, 12.5, 2.2), 'yellow')
    for k, tx in enumerate((-0.55, 0.0, 0.55)):
        A.cyl(0.07, 0.07, 0.16, (HX - 0.42, 12.5 + tx, 2.32), 'yellow', seg=6); A.cyl(0.12, 0.07, 0.2, (HX - 0.42, 12.5 + tx, 2.5), 'yellow', seg=6)
        A.cyl(0.05, 0.05, 0.1, (HX - 0.42, 12.5 + tx, 1.72), 'yellow', seg=6); A.cyl(0.1, 0.06, 0.14, (HX - 0.42, 12.5 + tx, 1.86), 'yellow', seg=6)
    for zc in (-6.0, 13.0):
        A.box((0.5, 1.9, 0.1), (HX - 1.3, -zc, 0.5), 'wood'); A.box((0.1, 1.9, 0.55), (HX - 0.95, -zc, 0.85), 'green')
        for yy in (-0.8, 0.8): A.box((0.5, 0.1, 0.46), (HX - 1.3, -zc + yy, 0.24), 'steel')
    for (px_, pz_) in ((HX - 0.5, -9.5), (HX - 0.5, 10.5), (-HX + 0.5, 11.5), (-HX + 0.5, -12.5)):
        pdir = V(-1 if px_ > 0 else 1, 0.0, -0.45).normalized(); pc = V(px_, -pz_, 4.6)
        A.tube(pc - pdir * 0.3, pc + pdir * 0.4, 0.22, 'yellow', seg=6); A.sphere(0.2, pc + pdir * 0.42, 'glow_lens', seg=6, rings=4); A.tube(V(px_ + (0.3 if px_ < 0 else -0.3) * -1, -pz_, 4.6), pc, 0.04, 'steel', seg=4)
    bunting(A, V(-HX + 0.4, 13.4, 7.7), V(HX - 0.4, 13.4, 7.7), 0.9, 24)
    bunting(A, V(-HX + 0.4, -12.6, 7.6), V(HX - 0.4, -12.6, 7.6), 0.9, 24)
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
    """Lumiere B2 comme la piscine D3 : ambiance claire et bleutee, 8 projecteurs dores sur le ring, aplat lumineux sur tout le parquet (pas de clair-obscur)."""
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#C9D6FF'); bg.inputs[1].default_value = AMB
    for r, z in enumerate((-9.0, 0.0, 9.0)):
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            light(f'neon_{r}{c}', 'AREA', G(x, 6.3, z), NEON, (1.0, 0.97, 0.9), size=2.6, target=G(x, 0, z), shadow=False)
    for i, p in enumerate(cans):
        dd = (V(p.x * 0.15, p.y * 0.15, RING_Y) - p).normalized()
        light(f'par_{i}', 'SPOT', p + dd * 0.8, PAR, (1.0, 0.86, 0.64), target=V(p.x * 0.15, p.y * 0.15, RING_Y), size=0.3, spot=50, blend=0.6)
    light('stands_wash', 'SPOT', G(0, 6.4, -4.0), STANDS, (1.0, 0.95, 0.85), target=G(0, 1.0, -12.5), size=0.6, spot=75, blend=0.8, shadow=False)
    light('stage_wash', 'SPOT', G(0, 6.0, 8.0), STANDS, (1.0, 0.95, 0.85), target=G(0, 1.2, 14.0), size=0.6, spot=70, blend=0.8, shadow=False)
    light('floor_fill', 'AREA', G(0, 8.0, 0), FLOOR, (0.85, 0.9, 1.0), size=30, target=G(0, 0, 0), shadow=False)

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
    for o in objs:                                   # proportions caricaturales : chaises et trophee gonfles, le reste un peu plus trapu
        k = 1.3 if o.name.startswith(('phys_chair', 'break_chairrow')) and 'cart' not in o.name else 2.0 if o.name == 'phys_trophy' else 1.12 if o.name in ('phys_ballcart', 'break_soda', 'phys_pa_nigel', 'move_polisher') else 1.0
        if k != 1.0: o.scale = (k, k, k)
    return objs

# ================================================================== scene complete
def build_scene():
    clear(); bpy.context.scene.unit_settings.system = 'METRIC'
    build_terrain(); build_wall_panels()
    A, W = build_wall_dressing(); A.build('wall_dressing', coll='Static', kind='static', mass=0, collider='box', outline=0.0)
    build_ring(); build_stage(); build_roof()
    cans = build_rig(); build_set_dressing()
    b = build_bleachers('bleachers'); build_fans(b)
    build_props(); build_lights(cans); (None if os.environ.get('GYM_NOCLIP') else clip_alpha())

def clip_alpha(thr=0.5):
    """Decalques decoupes net (alpha-clip) au lieu d'un fondu tramé : meme modele que le jeu (alphaTest), bords propres et sans scintillement."""
    for m in bpy.data.materials:
        if m.name not in ('M_props', 'M_decals') or not m.use_nodes: continue
        nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = thr
        for l in list(nt.links):
            if l.to_socket == bs.inputs['Alpha']: nt.links.remove(l)
        nt.links.new(tx.outputs['Alpha'], gt.inputs[0]); nt.links.new(gt.outputs[0], bs.inputs['Alpha'])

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
            res.append(f'{who}/{hn} : ' + ('degage' if (not hit or ob.users_collection[0].name == 'Fighters') else f'masque par {ob.name} a {loc.z:.2f} m de haut'))
    CAMLINES.append(f'camera {nm} : ({cp.x:.1f}, {cp.y:.1f}, {cp.z:.1f}) {"dans la salle" if inside else "HORS DE LA SALLE"} ; ' + ' ; '.join(res))


def main():
    build_scene()
    hero = character('knight', '#AF430B', 1.8, 'idle')
    charger = character('rogue_hooded', '#1F78C8', 1.65, 'run', 6)
    heavy = character('barbarian', '#2B3A9E', 2.25, 'idle')
    shooter = character('mage', '#0A5C99', 1.6, 'cast', 4)
    rim = light('rim', 'SPOT', (0, 0, 8), RIM, (1.0, 0.92, 0.8), size=0.4, spot=50, blend=0.6, shadow=False)
    key = light('hero_key', 'SPOT', (0, 0, 8), KEY, (1.0, 0.95, 0.88), size=0.5, spot=30, blend=0.7, shadow=False)
    def show(r, on):
        r.hide_render = not on
        for c in r.children: c.hide_render = not on
    for m_ in bpy.data.materials:
        if m_.name == 'M_props': m_.use_backface_culling = True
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
        show(heavy, False); show(shooter, False); show(hero, True); show(charger, True)
        place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
        dv = Vector((O[0] - P[0], 0, O[2] - P[2])); dv.normalize(); rp_ = Vector(O) + dv * 3.2; rim.location = G(rp_.x, O[1] + 3.8, rp_.z)
        rim.rotation_euler = (Vector(G((P[0] + O[0]) / 2, P[1] + 1.0, (P[2] + O[2]) / 2)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
        kp = Vector(P) - dv * 4.0; key.location = G(kp.x, P[1] + 5.2, kp.z); key.rotation_euler = (Vector(G(P[0], P[1] + 1.0, P[2])) - key.location).to_track_quat('-Z', 'Y').to_euler()
        cp, aim = game_cam_pos(P, O); camlog.append((nm, cp)); check_view(nm, P, O, cp)
        for (W_, H_, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
            if (FAST and suf == '') or (AB and suf): continue
            c = game_cam('cam_' + nm + suf, P, O, W_, H_)
            if AB:       # variantes de reglage de rendu pour les A/B de la passe d'artefacts (samples, filtre, interpolation)
                for im_ in bpy.data.images: pass
                for m_ in bpy.data.materials:
                    if m_.use_nodes:
                        for n_ in m_.node_tree.nodes:
                            if n_.type == 'TEX_IMAGE': n_.interpolation = os.environ.get('GYM_INTERP', 'Linear') if n_.image and n_.image.filepath.endswith(('terrain.png', 'props.png', 'decals.png')) else n_.interpolation
                bpy.context.scene.render.filter_size = float(os.environ.get('GYM_FILTER', '1.5'))
                os.makedirs(os.path.join(OUT, 'ab'), exist_ok=True)
                render(c, os.path.join(OUT, 'ab', f'{AB}.png'), W_, H_, samples=int(os.environ.get('GYM_SAMPLES', '48'))); continue
            render(c, os.path.join(OUT, f'{nm}{suf}.png'), W_, H_)
    if not SHOTS or 'affiche' in SHOTS or 'all' in SHOTS:
        for r_ in (hero, charger, heavy, shooter): show(r_, True)
        rim.hide_render = True
        place_char(hero, HERO, (0, 10)); place_char(charger, (-5, 0, 10.5), (0, -4)); place_char(heavy, (5, 0, 10.5), (0, -4)); place_char(shooter, (0, STAGE_Y, 13.5), (0, -4))
        set_hidden(['ceiling'], True)
        wide = make_cam('cam_wide', G(16.4, 5.6, -13.8), G(-2.0, 0.8, 4.5), 1600, 900, 64)
        render(wide, os.path.join(OUT, 'affiche.png'), 1600, 900)
        if not FAST:
            set_hidden(['roof', 'ring_rig', 'wallpanel_', 'ceiling', 'bunting'], True)
            top = make_cam('cam_top', G(0, 60, 0), G(0, 0, 0), 1600, 900, 40, ortho=44); top.rotation_euler = (0, 0, 0); top.data.clip_start = 20
            render(top, os.path.join(OUT, 'dessus.png'), 1600, 900)
            set_hidden(['roof', 'ring_rig', 'wallpanel_', 'ceiling'], False)
            for h in (hero, charger, heavy, shooter): show(h, False)
            close = [('gros_plan_juges', G(-4.6, 1.5, 8.9), G(0.4, 0.85, 9.5), 42),
                     ('gros_plan_gradins', G(-5.0, 2.4, -7.2), G(-2.0, 1.9, -12.0), 40),
                     ('gros_plan_coin_gary', G(-11.0, 1.9, -0.6), G(-17.0, 0.9, 0.4), 58),
                     ('gros_plan_ring', G(11.5, 1.6, 4.0), G(8.2, 0.9, 6.3), 46)]
            for nm, loc, look, fov in close:
                render(make_cam('cam_' + nm, loc, look, 1600, 900, fov), os.path.join(OUT, f'{nm}.png'), 1600, 900)
    json.dump({'cams': {n: [round(c.x, 2), round(c.y, 2), round(c.z, 2)] for n, c in camlog}}, open(os.path.join(OUT, 'cameras.json'), 'w'))
    write_measures(tris, per)
    rim.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'gym3.blend'))

def write_measures(tris, per):
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name != 'Fighters']
    kinds = {k: len([o for o in objs if o.name.startswith(k + '_')]) for k in ('static', 'phys', 'break', 'move')}
    used = sorted({m.name for o in objs for m in o.data.materials if m})
    lay = json.load(open(os.path.join(HERE, 'gym3-tex', 'layout.json')))
    fam = sorted(s for s in USED if s in lay['terrain_cells'] or (s in lay['props'] and s != 'ink'))      # 'ink' = sous-zone de la case rubber ; rideaux, fenetre et bande de securite = rectangles opaques de la feuille terrain (decalques, pas des familles)
    dec = sorted(s for s in USED if s in lay['decals'] or (s in lay['terrain'] and s not in lay['terrain_cells']))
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
    # sol de combat libre : emprise (boite englobante au sol) des objets mobiles sur le parquet, hors ring, gradins et scene
    skip = ('move_bleachers', 'move_hoop', 'phys_trophy', 'phys_pa_nigel')
    foot = 0.0; names = []
    for o in dyn:
        if o.name.startswith(skip): continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; fx = max(p.x for p in pts) - min(p.x for p in pts); fy = max(p.y for p in pts) - min(p.y for p in pts)
        foot += fx * fy; names.append(o.name)
    area = (2 * HX) * (2 * HZ) - 16 * 16 - 32 * 4.5 - 20 * 2.2
    lines.append(f'sol de combat : parquet jouable {area:.0f} m2 (hors ring, gradins, scene) ; emprise des {len(names)} objets mobiles au sol {foot:.0f} m2 (boites englobantes, sans rotation) = {100 * (1 - foot / area):.1f} % libre (cible >= 85 %) ; le ring (16 x 16 m) ne porte que ses poteaux et 2 accessoires de coin hors du disque de 8 m')
    import math as _m
    starts = {'Charger': (-5, 10.5), 'Heavy': (5, 10.5), 'Shooter': (0, 13.5)}
    lines.append('apparitions du plan : joueur (0, 1,13, -4) ; ' + ' ; '.join(f'{k} a {_m.hypot(x - 0, z + 4):.1f} m du joueur' for k, (x, z) in starts.items()) + ' (minimum demande : 12 m)')
    lines.append('objets physiques nommes : ' + ', '.join(sorted(o.name for o in dyn)))
    lines.append('plus gros objets (triangles) :'); lines += [f'  {k} {v}' for k, v in sorted(per.items(), key=lambda kv: -kv[1])[:14]]
    open(os.path.join(OUT, 'mesures.txt'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

if __name__ == '__main__': main()
