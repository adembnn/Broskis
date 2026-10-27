"""Accessoires du gymnase de Millbrook (chapitre 1, #13) : une fonction par objet, repere local (origine au sol, +x = devant, z haut).
Nommage du jeu : phys_ (corps rigide), break_ (fracas : se brise), move_ (scripte), static_ ; proprietes mass et collider.
Les histoires visuelles (3 indices + 1 question) sont notees dans gym3.py.
"""
import bpy, math, random
from mathutils import Vector
from pool_lib import *
import pool_lib

PI = math.pi
OL = 0.035     # contour des accessoires (m) : grille commune piscine / gymnase
FINE = 0.02    # contour des elements fins (cordes, filets, guirlandes)
def V(x, y, z): return Vector((x, y, z))

# ---- style trapu (grille commune) : les tubes fins sont epaissis, tout volume recoit un biseau et un contour d'encre (0,035 m ; 0,02 m si fin)
_tube0 = Acc.tube
def _tube(self, a, b, r, surf, seg=6, caps=True, r2=None, density=1.0):
    k = 2.3 if r < 0.03 else 1.5 if r < 0.07 else 1.0
    return _tube0(self, a, b, r * k, surf, seg=seg, caps=caps, r2=None if r2 is None else r2 * k, density=density)
Acc.tube = _tube
_build0 = Acc.build
NOINK = ('terrain', 'floor_decals', 'ceiling')

def bake_ink(ob):
    """Applique les modificateurs (biseau, contour), puis range la coque d'encre dans le materiau props : UV sur la bande d'encre de la case 'rubber'.
    Resultat : un seul materiau par objet (props), donc un appel de dessin au lieu de deux ; le jeu lit la coque avec le culling des faces arriere."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data; ob.modifiers.clear(); ob.data = me
    mats = [m for m in old.materials]; ink_idx = next((i for i, m in enumerate(mats) if m and m.name == 'M_ink'), None)
    if ink_idx is None: return
    pi = next((i for i, m in enumerate(mats) if m and m.name == 'M_props'), None)
    if pi is None: me.materials.append(get_mat('props')); pi = len(me.materials) - 1
    x, y, w, h = pool_lib.LAY['props']['rubber']; W = IMGSIZE.get('props', 1024); u = (x + 0.5 * w) / W; v = 1 - (y + 0.9 * h) / W
    uvl = me.uv_layers.active
    for poly in me.polygons:
        if poly.material_index == ink_idx:
            poly.material_index = pi
            for li in poly.loop_indices: uvl.data[li].uv = (u, v)
    me.materials.pop(index=ink_idx)
    bpy.data.meshes.remove(old)

def _build(self, name, loc=(0, 0, 0), yaw=0.0, rot=None, coll='Static', kind=None, mass=None, collider=None, bevel=0.0, outline=0.0, smooth=True, parent=None, bseg=2):
    if name in NOINK or coll in ('Fighters', 'Decals'):
        return _build0(self, name, loc, yaw, rot, coll, kind, mass, collider, 0.0, 0.0, smooth, parent, bseg)
    fine = 0 < outline <= 0.02; ol = 0.0 if outline < 0 else (FINE if fine else 0.035)
    ob = _build0(self, name, loc, yaw, rot, coll, kind, mass, collider, 0.0 if (fine or bevel < 0 or ol == 0) else (bevel or 0.0), ol, smooth, parent, 1)
    if ol: bake_ink(ob)
    return ob
Acc.build = _build

def rotz(x, y, yaw): return x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)

def yaw_to(frm, to):
    """Cap Blender (lacet) pour qu'un objet dont l'avant est +x regarde vers `to`, depuis `frm` (x, z) du plan jeu."""
    return math.atan2(-(to[1] - frm[1]), to[0] - frm[0])

# ================================================================== chaises pliantes
def chair_geom(A, o=(0, 0, 0), yaw=0.0, back_lean=0.1):
    """Chaise pliante en acier gris, assise et dossier en caoutchouc noir. Avant = +x."""
    def R(x, y, z):
        px, py = rotz(x, y, yaw); return V(o[0] + px, o[1] + py, o[2] + z)
    for sy in (-1, 1):
        A.tube(R(0.19, sy * 0.19, 0.0), R(0.19, sy * 0.19, 0.46), 0.011, 'steel', seg=5)
        A.tube(R(-0.2, sy * 0.19, 0.0), R(-0.24, sy * 0.19, 0.88), 0.011, 'steel', seg=5)
        A.tube(R(0.19, sy * 0.19, 0.2), R(-0.2, sy * 0.19, 0.2), 0.008, 'steel', seg=4)
    A.tube(R(0.19, -0.19, 0.2), R(0.19, 0.19, 0.2), 0.008, 'steel', seg=4)
    A.box((0.43, 0.42, 0.03), R(0, 0, 0.465), 'rubber', rot=(0, 0, yaw))
    A.box((0.025, 0.4, 0.2), R(-0.23, 0, 0.74), 'rubber', rot=(0, -back_lean, yaw))

def chair_single(name, loc, yaw, kind='phys', mass=3.5):
    A = Acc(); chair_geom(A)
    return A.build(name, loc=loc, yaw=yaw, coll='Phys', kind=kind, mass=mass, collider='box', outline=OL, bseg=1)

def chair_row(name, loc, yaw, n=4):
    """Rangee de n chaises cote a cote, liees (un seul corps) : le 'fracas' du plan."""
    A = Acc()
    for i in range(n): chair_geom(A, (0, (i - (n - 1) / 2) * 0.54, 0), 0.0, 0.1)
    for i in range(n - 1): A.box((0.05, 0.1, 0.05), V(-0.1, (i - (n - 1) / 2 + 0.5) * 0.54, 0.3), 'yellow')    # le scotch qui lie la rangee
    return A.build(name, loc=loc, yaw=yaw, coll='Break', kind='break', mass=4.0 * n, collider='box', outline=OL, bseg=1)

# ================================================================== table des juges, cloche, trophee
def judges_table(loc, yaw):
    """Table des juges : 2,8 m, nappe verte, cloche de velo, cartes de notes, carafe, micro ; 3 chaises derriere (cote -x)."""
    A = Acc()
    A.box((0.78, 2.8, 0.05), (0, 0, 0.76), 'wood')
    A.box((0.74, 2.76, 0.62), (0.0, 0, 0.44), 'green')                      # nappe (jupe avant et cotes)
    A.box((0.02, 2.78, 0.18), (0.38, 0, 0.12), 'green', rot=(0, 0.05, 0))
    for sy in (-1, 1): A.box((0.04, 0.05, 0.14), (0.4, sy * 1.38, 0.72), 'green')
    A.decal('line_gold', (0.395, 0, 0.58), 2.7, 0.06, (1, 0, 0), up=(0, 0, 1))      # galon dore de la nappe
    # cloche de velo, cartes, carafe, micro
    A.cyl(0.055, 0.04, 0.045, (0.22, 0.95, 0.80), 'steel', seg=12); A.cyl(0.015, 0.015, 0.03, (0.22, 0.95, 0.83), 'rubber', seg=6)
    A.box((0.05, 0.02, 0.012), (0.27, 0.95, 0.80), 'steel')
    for i, y in enumerate((-0.9, 0.0, -0.45)):
        A.box((0.22, 0.28, 0.012), (0.18, y, 0.79 + 0.0), 'cream', rot=(0, 0, 0.12 * (i - 1)))
        A.box((0.2, 0.1, 0.014), (0.16, y, 0.8), 'navy', rot=(0, 0, 0.12 * (i - 1)))
    A.cyl(0.07, 0.065, 0.2, (0.05, -1.15, 0.89), 'cream', seg=10); A.cyl(0.075, 0.075, 0.02, (0.05, -1.15, 1.0), 'steel', seg=10)
    A.tube((0.1, 0.35, 0.79), (0.1, 0.35, 1.0), 0.008, 'steel', seg=4); A.sphere(0.03, (0.1, 0.35, 1.03), 'rubber', seg=6, rings=4)
    A.box((0.5, 0.05, 0.002), (0.2, -0.3, 0.786), 'yellow', rot=(0, 0, 0.5))                       # scotch par terre sur la table
    for sy in (-1, 0, 1):
        chair_geom(A, (-0.85, sy * 0.85, 0), 0.0, 0.1)
    return A.build('judges_table', loc=loc, yaw=yaw, coll='Break', kind='break', mass=90, collider='box', outline=OL)

def trophy(loc, yaw):
    """'BEST BEHAVED 2003' : coupe de plastique dore ecaillee sur socle de bois. Arme de salle."""
    A = Acc()
    A.box((0.22, 0.22, 0.1), (0, 0, 0.05), 'wood'); A.box((0.14, 0.14, 0.03), (0, 0, 0.115), 'navy')
    A.cyl(0.03, 0.03, 0.2, (0, 0, 0.23), 'yellow', seg=8)
    A.cyl(0.07, 0.12, 0.2, (0, 0, 0.43), 'yellow', seg=12)
    A.torus(0.08, 0.012, (0.11, 0, 0.44), lambda a: 'yellow', rot=(PI / 2, 0, 0), seg=8, rseg=4)
    A.torus(0.08, 0.012, (-0.11, 0, 0.44), lambda a: 'yellow', rot=(PI / 2, 0, 0), seg=8, rseg=4)
    A.sphere(0.04, (0, 0, 0.56), 'yellow', seg=8, rings=5)
    A.box((0.09, 0.006, 0.03), (0.0, -0.111, 0.07), 'cream')
    return A.build('trophy', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=1.2, collider='cylinder', outline=OL, bseg=1)

# ================================================================== chariots
def ball_cart(loc, yaw):
    """Chariot de ballons : cage de fil d'acier, 14 ballons de l'ecole (vieux, gris-creme, rayes de marine)."""
    A = Acc(); rng = random.Random(5)
    A.box((1.16, 0.6, 0.04), (0, 0, 0.24), 'steel')
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.cyl(0.07, 0.07, 0.05, (sx * 0.5, sy * 0.24, 0.07), 'rubber', rot=(PI / 2, 0, 0), seg=8)
            A.tube((sx * 0.56, sy * 0.28, 0.24), (sx * 0.56, sy * 0.28, 1.2), 0.014, 'steel', seg=5)
    for z in (0.6, 0.95, 1.2):
        for sy in (-1, 1): A.tube((-0.56, sy * 0.28, z), (0.56, sy * 0.28, z), 0.01, 'steel', seg=4)
        for sx in (-1, 1): A.tube((sx * 0.56, -0.28, z), (sx * 0.56, 0.28, z), 0.01, 'steel', seg=4)
    pos = [(-0.35, -0.12, 0.38), (-0.12, -0.14, 0.38), (0.13, -0.12, 0.38), (0.38, -0.1, 0.38), (-0.36, 0.14, 0.38), (-0.1, 0.12, 0.38), (0.15, 0.14, 0.38), (0.4, 0.12, 0.38),
           (-0.25, 0.0, 0.62), (0.0, -0.02, 0.62), (0.25, 0.0, 0.62), (-0.12, 0.04, 0.84), (0.14, -0.04, 0.84), (0.0, 0.0, 1.05)]
    for p in pos:
        A.sphere(0.115, (p[0] + rng.uniform(-.02, .02), p[1], p[2]), 'cream', seg=6, rings=4)
    A.torus(0.116, 0.006, (0.0, 0.0, 1.05), lambda a: 'navy', rot=(0, 0, 0), seg=8, rseg=3)
    A.tube((-0.56, -0.3, 1.0), (-0.9, -0.3, 1.3), 0.014, 'steel', seg=5); A.tube((-0.56, 0.3, 1.0), (-0.9, 0.3, 1.3), 0.014, 'steel', seg=5)
    A.tube((-0.9, -0.3, 1.3), (-0.9, 0.3, 1.3), 0.014, 'steel', seg=5)
    return A.build('ballcart', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=40, collider='box', outline=OL)

def chair_cart(loc, yaw):
    """Chariot a chaises empilees : une tour de 12 chaises pliees, qui tombe en domino."""
    A = Acc()
    A.box((1.1, 0.55, 0.05), (0, 0, 0.2), 'steel')
    for sx in (-1, 1):
        for sy in (-1, 1): A.cyl(0.06, 0.06, 0.05, (sx * 0.46, sy * 0.2, 0.06), 'rubber', rot=(PI / 2, 0, 0), seg=8)
    for sy in (-1, 1): A.box((1.1, 0.03, 0.12), (0, sy * 0.27, 0.28), 'yellow')
    for i in range(12):
        z = 0.26 + i * 0.1
        A.box((0.43, 0.42, 0.03), (0.0, 0.0, z), 'rubber', rot=(0, 0, 0.02 * ((i * 7) % 5 - 2)))
        A.box((0.43, 0.04, 0.2), (0.0, -0.2, z + 0.1), 'steel', rot=(0.0, 0, 0))
    for sy in (-1, 1): A.tube((-0.5, sy * 0.27, 0.24), (-0.55, sy * 0.27, 1.55), 0.016, 'steel', seg=5)
    A.tube((-0.55, -0.27, 1.55), (-0.55, 0.27, 1.55), 0.016, 'steel', seg=5)
    return A.build('chaircart', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=55, collider='box', outline=OL)

# ================================================================== distributeur, caisses, echelle, panneau, cireuse
def soda_machine(loc, yaw):
    """SODA-O-MATIC : papier colle OUT OF ORDER (EXCEPT GRAPE) ; canettes par terre. Avant = +x."""
    A = Acc()
    A.box((0.82, 0.9, 1.8), (0, 0, 0.9), 'cream')
    A.box((0.06, 0.78, 1.58), (0.43, 0, 0.92), 'navy')
    A.box((0.9, 0.96, 0.08), (0, 0, 1.84), 'steel')
    A.box((0.08, 0.84, 0.05), (0.42, 0, 0.06), 'rubber')
    A.decal('soda_front', (0.465, 0, 0.92), 0.74, 1.4, (1, 0, 0), up=(0, 0, 1))
    A.decal('soda_note', (0.47, 0.12, 1.12), 0.46, 0.26, (1, 0, 0), up=(0, 0.1, 1))
    A.box((0.02, 0.2, 0.08), (0.45, -0.25, 1.16), 'yellow')
    for k, (px, py) in enumerate(((0.62, 0.2), (0.7, -0.25), (0.66, 0.5))):
        A.cyl(0.032, 0.032, 0.12, (px, py, 0.032), 'navy' if k != 1 else 'green', rot=(PI / 2, 0, 0.7 * k), seg=8)
    return A.build('soda', loc=loc, yaw=yaw, coll='Break', kind='break', mass=130, collider='box', outline=OL, bevel=0.05)

def crates(loc, yaw):
    """Caisses de merch de Nigel : une pile de 3, celle du haut de travers. Pictogramme d'assiette fendue (fragile)."""
    A = Acc()
    def crate(c, size, rot):
        A.box(size, c, 'cardboard', rot=rot)
        for sy in (-1, 1): A.box((size[0] + 0.02, 0.03, size[2] + 0.02), (c[0], c[1] + sy * (size[1] / 2 - 0.015), c[2]), 'wood', rot=rot)
        A.box((0.03, size[1] + 0.02, size[2] + 0.02), (c[0] + size[0] / 2 - 0.015, c[1], c[2]), 'wood', rot=rot)
    crate(V(0, 0, 0.23), (0.8, 0.55, 0.46), (0, 0, 0.0))
    crate(V(0.1, 0.05, 0.69), (0.7, 0.5, 0.46), (0, 0, 0.12))
    crate(V(0.78, -0.2, 0.2), (0.55, 0.45, 0.4), (0, 0, -0.35))
    A.decal('crate_sign', (0.405, 0.0, 0.25), 0.3, 0.3, (1, 0, 0), up=(0, 0, 1))
    A.decal('crate_sign', (0.455, 0.12, 0.7), 0.28, 0.28, (math.cos(0.12), math.sin(0.12), 0), up=(0, 0, 1))
    return A.build('crates', loc=loc, yaw=yaw, coll='Break', kind='break', mass=60, collider='box', outline=OL, bevel=0.05)

def janitor_ladder(loc, yaw):
    """Echelle de Gary, ouverte : seau, thermos, radio de poche, serpilliere. Gary est hors cadre."""
    A = Acc()
    for sy in (-1, 1):
        A.tube((0, sy * 0.22, 2.0), (0.55, sy * 0.3, 0.0), 0.022, 'steel', seg=6)
        A.tube((0, sy * 0.22, 2.0), (-0.55, sy * 0.3, 0.0), 0.02, 'steel', seg=6)
    for i in range(1, 6):
        z = 2.0 - i * 0.33; x = 0.55 * (1 - z / 2.0)
        A.box((0.06, 0.54, 0.025), (x, 0, z), 'steel'); A.box((0.06, 0.52, 0.02), (-x, 0, z), 'steel')
    A.box((0.4, 0.46, 0.04), (0, 0, 2.02), 'yellow')
    A.cyl(0.14, 0.11, 0.26, (0.0, 0.1, 2.17), 'yellow', seg=10); A.tube((0.0, 0.1, 2.3), (0.0, -0.1, 2.3), 0.01, 'steel', seg=4)
    A.cyl(0.04, 0.04, 0.2, (0.02, -0.12, 2.14), 'navy', seg=8); A.cyl(0.042, 0.042, 0.04, (0.02, -0.12, 2.26), 'cream', seg=8)
    A.box((0.1, 0.05, 0.14), (0.14, -0.12, 2.11), 'cream'); A.tube((0.16, -0.12, 2.18), (0.2, -0.12, 2.42), 0.005, 'steel', seg=3)
    A.tube((0.1, 0.1, 2.3), (0.2, 0.2, 1.4), 0.016, 'wood', seg=5)
    for k in range(6): A.tube((0.2, 0.2, 1.4), (0.2 + 0.07 * math.cos(k), 0.2 + 0.07 * math.sin(k), 1.18), 0.011, 'cream', seg=3)
    return A.build('ladder_gary', loc=loc, yaw=yaw, coll='Move', kind='move', mass=9, collider='box', outline=OL)

def wetfloor(loc, yaw):
    """Panneau jaune 'attention sol glissant' pose a l'endroit ou il n'y a pas d'eau."""
    A = Acc()
    for sy in (-1, 1):
        A.box((0.02, 0.32, 0.62), (sy * 0.0 + (0.12 * sy), 0, 0.31), 'yellow', rot=(0, -0.26 * sy, 0))
    A.box((0.34, 0.012, 0.012), (0, 0, 0.62), 'yellow')
    A.cyl(0.015, 0.015, 0.32, (0, 0, 0.64), 'steel', rot=(PI / 2, 0, 0), seg=5)
    o = A.build('wetfloor', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=1.5, collider='box', outline=0.01, bseg=1)
    return o

def polisher(loc, yaw):
    """Cireuse a parquet, cable branche sur rien. Avant = +x."""
    A = Acc()
    A.cyl(0.3, 0.3, 0.1, (0, 0, 0.1), 'rubber', seg=14); A.cyl(0.27, 0.27, 0.04, (0, 0, 0.17), 'steel', seg=14)
    A.cyl(0.19, 0.2, 0.3, (0, 0, 0.35), 'cream', seg=12); A.cyl(0.14, 0.14, 0.08, (0, 0, 0.55), 'green', seg=10)
    A.tube((-0.1, 0, 0.5), (-0.62, 0, 1.15), 0.02, 'steel', seg=6)
    A.tube((-0.62, -0.2, 1.15), (-0.62, 0.2, 1.15), 0.02, 'steel', seg=6)
    A.box((0.06, 0.1, 0.05), (-0.62, 0.12, 1.19), 'yellow')
    A.polytube([V(-0.58, 0.18, 1.14), V(-0.7, 0.35, 0.5), V(-0.55, 0.6, 0.02), V(-0.2, 0.9, 0.02), V(0.3, 1.0, 0.02), V(0.6, 0.75, 0.02), V(0.7, 0.45, 0.02),
                V(0.5, 0.3, 0.02), V(0.3, 0.45, 0.02)], 0.012, 'rubber', sides=5)
    A.box((0.06, 0.04, 0.03), (0.3, 0.46, 0.03), 'cream')           # fiche sans prise
    return A.build('polisher', loc=loc, yaw=yaw, coll='Move', kind='move', mass=45, collider='cylinder', outline=OL)

# ================================================================== paniers de basket (relevés)
def hoop(name, loc, yaw, tilt=1.15):
    """Panier suspendu, releve : panneau 1,8 x 1,05, bras vers le mur, cercle et filet. Avant = +x (vers le terrain) ; tout l'ensemble est
    bascule de `tilt` autour de y : le panneau regarde vers le bas, le panier pend sous lui."""
    A = Acc()
    A.box((0.05, 1.8, 1.05), (0, 0, 0), 'cream')
    for sz in (-0.52, 0.52): A.box((0.06, 1.84, 0.05), (0, 0, sz), 'navy')
    for sy in (-0.9, 0.9): A.box((0.06, 0.05, 1.07), (0, sy, 0), 'navy')
    A.torus(0.23, 0.012, (0.3, 0, -0.33), lambda a: 'steel', rot=(0, 0, 0), seg=14, rseg=4)
    A.box((0.3, 0.04, 0.04), (0.14, 0, -0.33), 'steel')
    for k in range(12):
        a = 2 * PI * k / 12
        A.tube((0.3 + 0.23 * math.cos(a), 0.23 * math.sin(a), -0.33), (0.3 + 0.12 * math.cos(a), 0.12 * math.sin(a), -0.7), 0.004, 'cream', seg=3)
    for sy in (-1, 1): A.tube((-0.03, sy * 0.45, -0.1), (-1.3, sy * 0.45, 0.1), 0.03, 'steel', seg=6)
    A.box((0.2, 1.1, 0.25), (-1.35, 0, 0.1), 'steel')
    return A.build(name, loc=loc, rot=(0, tilt, yaw), coll='Move', kind='move', mass=180, collider='box', outline=0.012, bseg=1)

# ================================================================== gradins (mobile), fans
FAN_COLS = ['green', 'navy', 'cream', 'yellow', 'steel', 'wood', 'green', 'navy', 'cream', 'steel', 'yellow', 'wood', 'green', 'navy']

def fan_figure(A, x, y, z, yaw, body, hat=None, arms='up', s=1.0, mask=False, mood=0):
    """Vrai fan assis, trapu et caricatural : tete enorme, yeux ronds, bouche ouverte, bras en l'air ou croises. Origine = assise."""
    def R(px, py, pz):
        a, b = rotz(px * s, py * s, yaw); return V(x + a, y + b, z + pz * s)
    rot = (0, 0, yaw)
    for sy in (-1, 1):
        A.box((0.4 * s, 0.18 * s, 0.18 * s), R(0.2, sy * 0.12, 0.09), 'rubber', rot=rot)
        A.box((0.18 * s, 0.18 * s, 0.4 * s), R(0.4, sy * 0.12, -0.12), 'rubber', rot=rot)
    A.box((0.34 * s, 0.5 * s, 0.52 * s), R(-0.02, 0, 0.34), body, rot=rot)
    for sy in (-1, 1):
        if arms == 'up':
            A.tube(R(0.0, sy * 0.3, 0.5), R(0.12, sy * 0.38, 0.98), 0.075 * s, body, seg=5)
            A.sphere((0.1 * s, 0.1 * s, 0.1 * s), R(0.13, sy * 0.39, 1.05), 'skin', seg=5, rings=3)
        else:
            A.tube(R(0.0, sy * 0.3, 0.5), R(0.25, sy * 0.16, 0.32), 0.075 * s, body, seg=5)
    hz = 0.98
    A.sphere((0.3 * s, 0.33 * s, 0.34 * s), R(0.02, 0, hz), 'skin', seg=6, rings=4)
    for sy in (-1, 1):
        A.sphere(0.075 * s, R(0.27, sy * 0.12, hz + 0.05), 'cream', seg=5, rings=3); A.sphere(0.04 * s, R(0.33, sy * 0.12 + 0.01 * sy, hz + 0.05), 'ink', seg=5, rings=3)
        A.box((0.05 * s, 0.17 * s, 0.045 * s), R(0.28, sy * 0.13, hz + 0.16 + 0.025 * (mood == 0)), 'ink', rot=(sy * (0.35 if mood == 1 else -0.2 if mood == 0 else 0.0), 0, yaw))
    if mood == 0: A.sphere((0.06 * s, 0.14 * s, 0.1 * s), R(0.3, 0, hz - 0.14), 'ink', seg=7, rings=5)
    elif mood == 1: A.box((0.04 * s, 0.2 * s, 0.04 * s), R(0.3, 0, hz - 0.12), 'ink', rot=(0.2, 0, yaw))
    else: A.sphere((0.045 * s, 0.07 * s, 0.07 * s), R(0.3, 0, hz - 0.13), 'ink', seg=6, rings=4)
    A.box((0.05 * s, 0.07 * s, 0.07 * s), R(0.32, 0, hz - 0.03), 'skin', rot=rot)
    if mask: A.box((0.04 * s, 0.4 * s, 0.3 * s), R(0.31, 0, hz + 0.0), 'cream', rot=rot)
    if hat == 'cap': A.box((0.3 * s, 0.34 * s, 0.1 * s), R(0.04, 0, hz + 0.3), 'green', rot=rot); A.box((0.2 * s, 0.26 * s, 0.03 * s), R(0.22, 0, hz + 0.26), 'green', rot=rot)
    elif hat == 'cone': A.cone(0.22 * s, 0.34 * s, R(0.02, 0, hz + 0.44), 'yellow', seg=8, r2=0.03)
    elif hat == 'hair':
        for k in range(5): A.cone(0.08 * s, 0.2 * s, R(0.0, (k - 2) * 0.1, hz + 0.33), 'ink', seg=5, r2=0.0)

def build_bleachers(name='bleachers'):
    """Gradins telescopiques au nord : 5 rangs de 0,45 m, de z = -10,6 a -15,1, marches pleines en bois, garde-corps ; 14 vrais fans et des cartons.
    Un seul corps move_ (les fans et les cartons sont ses enfants). Retourne (objet, fonction de pose des fans)."""
    A = Acc(); X0, X1 = -16.0, 16.0; L = X1 - X0; cx = 0.0
    rows = 5; D = 0.9; H = 0.45
    for i in range(rows):
        zf = -10.6 - D * i; top = H * (i + 1)
        zc = zf - D / 2                                   # centre du rang (jeu)
        # plateau plein (acier peint + bande marine sur la contremarche), dessus de bois par tuiles
        A.box((L, D, top), (cx, -zc, top / 2), 'steel')
        A.box((L + 0.02, 0.04, H), (cx, -(zf + 0.01), top - H / 2), 'green')
        A.box((L + 0.02, 0.05, 0.12), (cx, -(zf + 0.015), top - 0.08), 'navy')
        for xa in steps_(X0, X1, 1.0)[:-1]:
            A.tilequad([V(xa, -(zf), top + 0.002), V(min(xa + 1.0, X1), -(zf), top + 0.002), V(min(xa + 1.0, X1), -(zf - D), top + 0.002), V(xa, -(zf - D), top + 0.002)],
                       'wood', min(1.0, X1 - xa), D, RNG.randint(0, 1) * 2, False)
        # banc : planche posee sur le plateau, a l'arriere
        A.box((L - 0.2, 0.34, 0.1), (cx, -(zf - D + 0.28), top + 0.4), 'wood')
        for xx in range(-15, 16, 3):
            A.box((0.05, 0.05, 0.4), (xx, -(zf - D + 0.28), top + 0.2), 'steel')
    for sx in (X0, X1):
        A.box((0.1, rows * D + 0.15, 0.06), (sx, -(-10.6 - D * rows / 2), 1.72), 'steel')
        for i in range(rows):
            zf = -10.6 - D * i; A.tube((sx, -(zf - 0.1), H * (i + 1)), (sx, -(zf - 0.1), H * (i + 1) + 1.0), 0.025, 'steel', seg=6)
    # garde-corps du dernier rang et du poste en hauteur
    A.tube((X0, -(-15.05), 2.25 + 0.95), (X1, -(-15.05), 2.25 + 0.95), 0.03, 'steel', seg=6)
    for xx in range(-16, 17, 4): A.tube((xx, -(-15.05), 2.25), (xx, -(-15.05), 2.25 + 0.95), 0.025, 'steel', seg=6)
    ob = A.build(name, loc=(0, 0, 0), coll='Move', kind='move', mass=9000, collider='box', outline=0.0)
    return ob

def steps_(a, b, h):
    n = max(1, int(math.ceil((b - a) / h - 1e-6))); k = (b - a) / n
    return [a + k * i for i in range(n)] + [b]

def build_fans(parent, rng_seed=14):
    """14 vrais fans et des fans en carton (decoupes avec marge vinyle blanche, desatures), pancarte BROSKY #1. Sur les 5 rangs des gradins."""
    F = Acc(); C = Acc(); rng = random.Random(rng_seed)
    D = 0.9; H = 0.45
    def seat(i, x):
        zf = -10.6 - D * i; top = H * (i + 1); return x, -(zf - D + 0.28), top + 0.445
    slots = []
    for i in range(5):
        for j in range(-8, 9): slots.append((i, j * 1.45 + rng.uniform(-0.25, 0.25)))
    rng.shuffle(slots)
    real_pick = [(0, -6.4), (1, -4.2), (1, -1.1), (2, -8.0), (2, 2.4), (2, 5.6), (3, -2.3), (3, 0.9), (3, 7.7), (4, -5.1), (4, -0.2), (4, 3.3), (0, 4.6), (1, 8.4)]
    for k, (i, x) in enumerate(real_pick):
        sx, sy, sz = seat(i, x)
        fan_figure(F, sx, sy, sz, -PI / 2 + rng.uniform(-0.25, 0.25), FAN_COLS[k % len(FAN_COLS)], hat=('cap' if k % 5 == 0 else 'cone' if k % 7 == 3 else 'hair' if k % 4 == 1 else None),
                   arms=('up' if k % 3 != 0 else 'fold'), s=1.1, mask=(k % 6 == 2), mood=k % 3)
    cuts = ['cut_a', 'cut_b', 'cut_c', 'cut_d', 'cut_e', 'cut_f']; used = []
    for (i, x) in slots:                  # fans en carton : silhouettes arrondies a contour d'encre (decalque a alpha, double face), bras leves, pancartes ; tailles variees
        if abs(x) > 13.5: continue
        if any(i == ui and abs(x - ux) < 1.3 for ui, ux in used + real_pick): continue
        used.append((i, x))
        if len(used) > 30: break
        sx, sy, sz = seat(i, x); z0 = sz; s_ = rng.uniform(0.95, 1.15)
        C.tube((sx, sy - 0.02, z0 - 0.1), (sx, sy - 0.02, z0 + 0.3), 0.012, 'wood', seg=4)
        C.decal(cuts[len(used) % 6], (sx, sy - 0.03, z0 + 0.62 * s_), 0.95 * s_, 1.46 * s_, (0, -1, 0), up=(0, 0, 1), off=0.01)
    # pancarte BROSKY #1
    sx, sy, sz = seat(2, -3.2)
    C.tube((sx, sy, sz + 0.1), (sx, sy, sz + 1.55), 0.02, 'wood', seg=5); C.decal('fansign_brosky', (sx, sy - 0.02, sz + 1.5), 0.62, 0.4, (0, -1, 0), up=(0, 0, 1))
    f = F.build('fans_real', coll='Static', kind='static', outline=0.014, parent=parent)
    c = C.build('fans_cardboard', coll='Static', kind='static', outline=0.014, parent=parent)
    return f, c

def control_post(loc, yaw):
    """Boitier de commande des gradins, sur un poteau : gyrophare jaune. Cassable par un tir charge (le plan : x -17, y 1,5, z -11)."""
    A = Acc()
    A.box((0.5, 0.5, 0.04), (0, 0, 0.02), 'steel'); A.tube((0, 0, 0.04), (0, 0, 1.3), 0.04, 'steel', seg=8)
    A.box((0.34, 0.26, 0.4), (0, 0, 1.5), 'steel'); A.box((0.02, 0.22, 0.16), (0.18, 0, 1.56), 'cream')
    A.cyl(0.03, 0.03, 0.02, (0.19, -0.05, 1.46), 'yellow', rot=(0, PI / 2, 0), seg=8); A.cyl(0.03, 0.03, 0.02, (0.19, 0.06, 1.44), 'rubber', rot=(0, PI / 2, 0), seg=8)
    A.tube((0, 0, 1.7), (0, 0, 1.9), 0.015, 'steel', seg=5)
    A.cyl(0.1, 0.09, 0.2, (0, 0, 2.0), 'yellow', seg=10); A.sphere((0.1, 0.1, 0.07), (0, 0, 2.12), 'glow_warm', seg=8, rings=4)
    A.polytube([V(0, 0, 1.3), V(-0.1, 0.1, 0.4), V(-0.3, 0.2, 0.02), V(-0.8, 0.3, 0.02)], 0.01, 'rubber', sides=4)
    return A.build('gradins_box', loc=loc, yaw=yaw, coll='Break', kind='break', mass=30, collider='box', outline=OL)

# ================================================================== sono, stand de merch, cabine de Nigel
def pa_stack(loc, yaw):
    """Sono bricolee de Nigel : deux caissons de bois scotches, un haut-parleur de voiture et un lecteur de cassettes. Avant = +x."""
    A = Acc()
    for sy in (-0.4, 0.4):
        A.box((0.45, 0.6, 0.9), (0, sy, 0.45), 'wood'); A.cyl(0.19, 0.19, 0.06, (0.24, sy, 0.6), 'rubber', rot=(0, PI / 2, 0), seg=14)
        A.cyl(0.07, 0.07, 0.06, (0.24, sy, 0.22), 'rubber', rot=(0, PI / 2, 0), seg=10); A.box((0.47, 0.62, 0.06), (0, sy, 0.45), 'yellow')
    A.cyl(0.16, 0.16, 0.12, (0.05, 0.4, 1.0), 'steel', rot=(0, PI / 2, 0), seg=12)
    A.box((0.2, 0.5, 0.28), (0, -0.4, 1.04), 'rubber'); A.cyl(0.08, 0.08, 0.04, (0.11, -0.5, 1.04), 'steel', rot=(0, PI / 2, 0), seg=10); A.cyl(0.08, 0.08, 0.04, (0.11, -0.3, 1.04), 'steel', rot=(0, PI / 2, 0), seg=10)
    A.tube((0, -0.4, 1.18), (0.1, -0.15, 1.3), 0.012, 'steel', seg=4)
    return A.build('pa_nigel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=26, collider='box', outline=OL)

def merch_stall(loc, yaw):
    """Etal de merch (coin ouest) : table a tretaux, cartes a collectionner, tee-shirts, bol de bonbons. Avant = +x (cote client)."""
    A = Acc()
    A.box((0.8, 2.0, 0.05), (0, 0, 0.76), 'cream')
    for sy in (-1, 1):
        A.tube((0.3, sy * 0.85, 0.0), (-0.3, sy * 0.85, 0.76), 0.02, 'steel', seg=5); A.tube((-0.3, sy * 0.85, 0.0), (0.3, sy * 0.85, 0.76), 0.02, 'steel', seg=5)
    A.box((0.02, 2.0, 0.55), (0.4, 0, 0.5), 'green')
    for k in range(5):
        A.box((0.2, 0.16, 0.012), (0.2, -0.75 + k * 0.2, 0.795), 'cream', rot=(0, 0, 0.06 * (k - 2)))
        A.box((0.18, 0.14, 0.014), (0.2, -0.75 + k * 0.2, 0.8), 'navy' if k % 2 else 'green', rot=(0, 0, 0.06 * (k - 2)))
    A.decal('cards', (0.1, 0.5, 0.8), 0.5, 0.5, (0, 0, 1), up=(1, 0, 0), off=0.0)
    A.cyl(0.14, 0.1, 0.1, (-0.1, -0.6, 0.85), 'cream', seg=10)
    for k in range(7): A.sphere(0.03, (-0.1 + 0.03 * math.cos(k), -0.6 + 0.04 * math.sin(k), 0.92), ['yellow', 'green', 'navy', 'cream'][k % 4], seg=5, rings=3)
    A.box((0.34, 0.3, 0.16), (-0.1, 0.05, 0.86), 'steel')                                              # caisse
    # tringle de tee-shirts derriere
    A.tube((-0.35, -0.95, 0.0), (-0.35, -0.95, 1.8), 0.02, 'steel', seg=5); A.tube((-0.35, 0.95, 0.0), (-0.35, 0.95, 1.8), 0.02, 'steel', seg=5)
    A.tube((-0.35, -0.95, 1.75), (-0.35, 0.95, 1.75), 0.015, 'steel', seg=5)
    for k, c in enumerate(['cream', 'green', 'navy', 'cream', 'green']):
        y = -0.7 + k * 0.35
        A.box((0.02, 0.3, 0.38), (-0.35, y, 1.5), c); A.box((0.02, 0.2, 0.12), (-0.35, y, 1.72), c)
        A.tube((-0.35, y - 0.15, 1.6), (-0.35, y - 0.28, 1.42), 0.04, c, seg=5); A.tube((-0.35, y + 0.15, 1.6), (-0.35, y + 0.28, 1.42), 0.04, c, seg=5)
    return A.build('merch', loc=loc, yaw=yaw, coll='Break', kind='break', mass=70, collider='box', outline=OL)

def nigel_booth(loc, yaw):
    """Cabine de Nigel en caisses : un bureau de caisses, rideau de douche, guirlande d'ampoules, micro a fil, un seul haut-parleur. Avant = +x."""
    A = Acc()
    for (x, y, z, sz) in ((0, -0.7, 0.25, (0.7, 0.6, 0.5)), (0, 0.0, 0.25, (0.7, 0.6, 0.5)), (0, 0.7, 0.25, (0.7, 0.6, 0.5)), (0.0, -0.35, 0.75, (0.7, 0.6, 0.5)), (0.0, 0.35, 0.75, (0.7, 0.6, 0.5))):
        A.box(sz, (x, y, z), 'cardboard'); A.box((sz[0] + 0.02, 0.03, sz[2] + 0.02), (x, y + sz[1] / 2 - 0.015, z), 'wood'); A.box((sz[0] + 0.02, 0.03, sz[2] + 0.02), (x, y - sz[1] / 2 + 0.015, z), 'wood')
    A.box((0.9, 2.3, 0.05), (0.0, 0, 1.02), 'wood')                                  # plan de travail
    for sy in (-1, 1): A.tube((-0.4, sy * 1.0, 1.0), (-0.4, sy * 1.0, 2.3), 0.025, 'steel', seg=6)
    A.tube((-0.4, -1.0, 2.3), (-0.4, 1.0, 2.3), 0.02, 'steel', seg=6)
    for k in range(8):
        y = -0.88 + k * 0.25
        A.box((0.015, 0.2, 1.1), (-0.4, y, 1.7), 'cream' if k % 2 else 'green'); A.sphere(0.02, (-0.4, y, 2.3), 'steel', seg=5, rings=3)   # rideau de douche
    A.polytube([V(0.3, -1.1, 2.3), V(0.3, -0.5, 2.15), V(0.3, 0.0, 2.3), V(0.3, 0.5, 2.15), V(0.3, 1.1, 2.3)], 0.008, 'rubber', sides=4)
    for k in range(6): A.sphere(0.05, V(0.3, -0.9 + k * 0.36, 2.15 - 0.1 * (k % 2) - 0.05), 'glow_warm', seg=6, rings=4)
    A.cyl(0.14, 0.14, 0.1, (0.5, 0.7, 1.12), 'steel', rot=(0, PI / 2, 0), seg=10)       # le haut-parleur de voiture
    A.decal('board_soldout', (0.36, -0.35, 0.74), 0.92, 0.62, (1, 0, 0), up=(0, 0, 1))                  # le tableau de vente scotche sur les caisses
    A.tube((0.2, -0.3, 1.05), (0.2, -0.3, 1.4), 0.01, 'steel', seg=4); A.sphere(0.035, (0.2, -0.3, 1.43), 'rubber', seg=6, rings=4)
    A.box((0.25, 0.4, 0.08), (0.1, 0.1, 1.09), 'rubber')
    return A.build('nigel_booth', loc=loc, yaw=yaw, coll='Break', kind='break', mass=120, collider='box', outline=OL)

def seesaw(loc, yaw):
    """Banc a bascule sur tapis roule : planche de gym posee sur un rouleau de tapis bleu marine. Avant = +x."""
    A = Acc()
    A.cyl(0.2, 0.2, 1.1, (0, 0, 0.2), 'navy', rot=(PI / 2, 0, 0), seg=14); A.cyl(0.205, 0.205, 0.04, (0, 0.5, 0.2), 'cream', rot=(PI / 2, 0, 0), seg=14); A.cyl(0.205, 0.205, 0.04, (0, -0.5, 0.2), 'cream', rot=(PI / 2, 0, 0), seg=14)
    A.box((0.28, 2.6, 0.04), (0, 0, 0.44), 'wood', rot=(0.07, 0, 0)); A.box((0.3, 2.62, 0.03), (0, 0, 0.405), 'steel', rot=(0.07, 0, 0))
    for sy in (-1, 1): A.box((0.3, 0.06, 0.1), (0, sy * 1.3, 0.38 + sy * 0.09), 'yellow')
    return A.build('seesaw', loc=loc, yaw=yaw, coll='Move', kind='move', mass=35, collider='box', outline=OL, bevel=0.04)

def springboard(loc, yaw):
    """Tremplin de gym (trampette) devant un caisson de saut. Avant = +x."""
    A = Acc()
    A.box((0.8, 1.0, 0.1), (0, 0, 0.1), 'wood', rot=(0, -0.0, 0))
    A.box((0.8, 1.0, 0.04), (0.0, 0, 0.27), 'navy', rot=(0, 0.25, 0)); A.box((0.74, 0.94, 0.035), (-0.0, 0, 0.30), 'rubber', rot=(0, 0.25, 0))
    for sy in (-1, 1):
        for k in range(3): A.tube((-0.3 + k * 0.1, sy * 0.42, 0.14), (-0.3 + k * 0.1, sy * 0.42, 0.28 - 0.0 * k), 0.012, 'steel', seg=4)
    A.box((0.9, 0.9, 0.18), (1.1, 0, 0.09), 'green'); A.box((0.88, 0.88, 0.18), (1.1, 0, 0.27), 'navy')
    A.box((0.86, 0.86, 0.18), (1.1, 0, 0.45), 'green'); A.box((0.9, 0.9, 0.06), (1.1, 0, 0.57), 'wood')
    return A.build('springboard', loc=loc, yaw=yaw, coll='Move', kind='move', mass=60, collider='box', outline=OL, bevel=0.05)

# ================================================================== personnages immobiles
def nigel(A, loc, yaw):
    """Nigel, promoteur, annonceur, imprimeur : veston violet vif, cravate, moustache, megaphone. Ajoute a l'accumulateur A."""
    x, y, z = loc
    def R(px, py, pz):
        a, b = rotz(px, py, yaw); return V(x + a, y + b, z + pz)
    rot = (0, 0, yaw)
    for sy in (-1, 1): A.box((0.2, 0.22, 0.5), R(0, sy * 0.14, 0.25), 'rubber', rot=rot)
    A.box((0.4, 0.55, 0.62), R(0, 0, 0.8), 'navy', rot=rot); A.box((0.05, 0.08, 0.5), R(0.2, 0, 0.82), 'cream', rot=rot)
    A.tube(R(0, -0.3, 1.0), R(0.2, -0.4, 1.35), 0.07, 'navy', seg=6); A.tube(R(0, 0.3, 1.0), R(0.12, 0.35, 0.72), 0.07, 'navy', seg=6)
    A.cone(0.16, 0.42, R(0.4, -0.45, 1.5), 'cream', rot=(0, PI / 2 - 0.3, yaw - 0.3), seg=10, r2=0.05)
    A.sphere((0.3, 0.32, 0.32), R(0, 0, 1.52), 'skin', seg=12, rings=8)
    A.box((0.07, 0.34, 0.07), R(0.3, 0, 1.46), 'ink', rot=rot)
    for sy in (-1, 1): A.sphere(0.04, R(0.28, sy * 0.1, 1.58), 'cream', seg=6, rings=4); A.sphere(0.02, R(0.31, sy * 0.1, 1.58), 'ink', seg=4, rings=3)
    for i in range(5): A.cone(0.07, 0.2, R(0.02 * i - 0.04, (i - 2) * 0.1, 1.86), 'ink', seg=5, r2=0.0)

# ================================================================== decor : guirlandes, fanions
def bunting(A, p0, p1, sag, n, cols=('yellow', 'green', 'navy', 'cream')):
    """Fanions en papier sur une ficelle (tournee fauchee)."""
    p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t); pts.append(p)
    A.polytube(pts, 0.007, 'cream', sides=4)
    d = (p1 - p0); d.z = 0; d.normalize()
    for i in range(n):
        t = (i + 0.5) / n; p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
        A.poly([p - d * 0.22, p + d * 0.22, p + V(0, 0, -0.5)], cols[i % len(cols)], double=True)

def string_lights(A, p0, p1, sag, n):
    p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t); pts.append(q)
    A.polytube(pts, 0.008, 'rubber', sides=4)
    for i in range(n):
        t = (i + 0.5) / n; q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t) + 0.07
        A.sphere(0.11, q, 'glow_warm', seg=6, rings=4)
