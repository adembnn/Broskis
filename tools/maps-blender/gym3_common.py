"""Gymnase v3 : socle commun (configuration de la boite a outils, reglages de la ligne de commande, cotes de la salle, aides de geometrie).
Importe en premier par tous les modules gym3_* : il recharge pool_lib, la pointe vers gym3-tex/ et pose les rustines de l'accumulateur (raccord des cases, suivi des surfaces utilisees).
Aucun module gym3_* ne doit etre importe par celui-ci (pas de cycle).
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

def V(x, y, z): return Vector((x, y, z))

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
