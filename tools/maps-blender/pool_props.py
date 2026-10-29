"""Accessoires de la piscine videe : une fonction par objet (voir pool.py pour la scene).
Chaque objet physique est construit dans son repere local (origine au sol, z haut) puis place par G(x, y, z) du plan.
Nommage du jeu : phys_ (corps rigide), break_ (se degonfle / casse), move_ (scripte), static_ ; proprietes mass, collider.
"""
import bpy, math, zlib
from mathutils import Vector
from pool_lib import *

PI = math.pi
CL_M = 8.0 / 256.0      # retrait de 8 px : le grillage ne melange plus la case voisine de la feuille
def steps(a, b, h):
    n = max(1, int(math.ceil((b - a) / h - 1e-6))); k = (b - a) / n
    return [a + k * i for i in range(n)] + [b]
OL = 0.035   # epaisseur de contour des accessoires
def V(x, y, z): return Vector((x, y, z))

# ================================================================== objets physiques et scripts (au plan R-H)
def float_cart(name, loc, yaw, variant):
    """K1 / K2 : chariots a flotteurs 2,0 x 1,0 x 1,4 m, 45 kg, roulettes."""
    A = Acc(); rng = random.Random(zlib.crc32(name.encode()) & 0xffff)
    A.box((2.0, 1.0, 0.06), (0, 0, 0.22), 'steel')
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.cyl(0.09, 0.09, 0.07, (sx * 0.86, sy * 0.40, 0.095), 'rubber', rot=(PI / 2, 0, 0), seg=10)
            A.tube((sx * 0.92, sy * 0.46, 0.25), (sx * 0.92, sy * 0.46, 1.4), 0.026, 'steel', seg=6)
    for z in (0.6, 1.4):
        for sy in (-1, 1): A.tube((-0.92, sy * 0.46, z), (0.92, sy * 0.46, z), 0.02, 'steel', seg=6)
        for sx in (-1, 1): A.tube((sx * 0.92, -0.46, z), (sx * 0.92, 0.46, z), 0.02, 'steel', seg=6)
    A.box((1.84, 0.02, 0.5), (0, -0.46, 0.45), 'blue')        # flanc peint, ecaille
    A.tube((-0.98, -0.3, 1.05), (-1.25, -0.3, 1.45), 0.022, 'steel', seg=6); A.tube((-0.98, 0.3, 1.05), (-1.25, 0.3, 1.45), 0.022, 'steel', seg=6)
    A.tube((-1.25, -0.3, 1.45), (-1.25, 0.3, 1.45), 0.022, 'steel', seg=6)   # poignee de poussee
    if variant == 'floats':          # vrac de flotteurs rouges et blancs + rouleau de ligne
        for i in range(15):
            c = 'red' if i % 2 else 'white'
            A.cyl(0.075, 0.075, 0.14, (rng.uniform(-0.8, 0.8), rng.uniform(-0.35, 0.35), 0.34 + rng.uniform(0, 0.55)), c,
                  rot=(rng.uniform(0, PI), rng.uniform(0, PI), rng.uniform(0, PI)), seg=6)
        A.torus(0.34, 0.07, (0.5, 0, 0.35), lambda a: 'yellow' if int(a // 45) % 2 else 'white', seg=10, rseg=5)
    else:                            # planches de battements en pile + nouilles
        cols = ['yellow', 'teal', 'galv', 'blue', 'white', 'blue']
        for i in range(9):
            A.box((0.46, 0.32, 0.045), (-0.35 + rng.uniform(-.06, .06), rng.uniform(-.08, .08), 0.30 + i * 0.05), cols[i % 6], rot=(0, 0, rng.uniform(-.2, .2)))
        for i, c in enumerate(['blue', 'yellow', 'teal', 'white', 'blue']):
            A.tube((0.1 + i * 0.1, -0.3 + i * 0.12, 0.28), (0.15 + i * 0.1, -0.35 + i * 0.14, 1.55), 0.035, c, seg=6)
    return A.build(name, loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=45, collider='box', bevel=0, outline=OL)

def gully(loc, yaw):
    """G : mouette gonflable GULLY, 3,5 x 2,5 x 1,8 m, se degonfle (break_). Regarde vers -x (le joueur)."""
    A = Acc()
    A.sphere((1.2, 0.58, 0.5), (0.2, 0, 0.98), 'vinyl:flat', rot=(0, -0.22, 0), seg=18, rings=12)      # corps allonge, penche en avant
    A.sphere((0.85, 0.5, 0.2), (0.3, 0, 1.3), 'vinyl_grey', rot=(0, -0.22, 0), seg=14, rings=8)    # manteau gris
    A.sphere((0.6, 0.3, 0.12), (1.5, 0, 1.2), 'vinyl_grey', rot=(0, 0.35, 0), seg=10, rings=6)      # queue en eventail relevee
    for s in (-1, 1):
        A.sphere((0.45, 0.62, 0.07), (0.3, s * 0.88, 1.2), 'vinyl_grey', rot=(s * 0.3, 0.0, 0.0), seg=14, rings=8)  # ailes ouvertes
        A.sphere((0.3, 0.2, 0.06), (0.38, s * 1.42, 1.04), 'rubber', rot=(s * 0.3, 0.0, 0.0), seg=8, rings=5)         # bouts d'ailes noirs
        A.tube((0.1, s * 0.22, 0.6), (-0.02, s * 0.22, 0.04), 0.045, 'yellow', seg=6)                                # pattes fines
        A.box((0.34, 0.26, 0.035), (-0.12, s * 0.22, 0.02), 'yellow')                                              # palmes
    A.tube((-0.75, 0, 1.12), (-1.05, 0, 1.52), 0.2, 'vinyl:flat', seg=10, r2=0.17)                         # cou long, deux segments
    A.tube((-1.05, 0, 1.52), (-1.22, 0, 1.78), 0.17, 'vinyl:flat', seg=10, r2=0.15)
    A.sphere((0.3, 0.27, 0.27), (-1.32, 0, 1.86), 'vinyl:flat', seg=14, rings=9)                           # petite tete
    A.cone(0.12, 0.74, (-1.88, 0, 1.78), 'yellow', rot=(0, -PI / 2 + 0.12, 0), seg=8, r2=0.05)       # bec long
    A.cone(0.06, 0.18, (-2.2, 0, 1.68), 'yellow', rot=(0, PI + 0.2, 0), seg=6, r2=0.0)               # crochet du bec
    A.box((0.05, 0.12, 0.05), (-2.0, 0, 1.7), 'blue')                                                  # tache sur le bec
    for s in (-1, 1):
        A.sphere(0.085, (-1.52, s * 0.19, 1.92), 'white', seg=8, rings=6); A.sphere(0.045, (-1.6, s * 0.2, 1.92), 'rubber', seg=6, rings=4)
        A.box((0.2, 0.04, 0.04), (-1.52, s * 0.2, 2.03), 'rubber', rot=(s * 0.5, 0, 0))               # sourcils
    A.cyl(0.055, 0.055, 0.1, (0.45, 0.0, 1.5), 'blue', seg=8)                                         # valve de gonflage
    A.polytube([V(0.45, 0, 1.55), V(0.8, 0.35, 1.25), V(1.35, 0.8, 0.55), V(1.9, 1.1, 0.12)], 0.012, 'rubber', sides=4)
    A.box((0.36, 0.2, 0.05), (1.9, 1.1, 0.025), 'blue'); A.tube((1.9, 1.1, 0.05), (1.9, 1.1, 0.4), 0.06, 'galv', seg=6); A.box((0.3, 0.06, 0.05), (1.9, 1.1, 0.45), 'blue')
    o = A.build('GULLY', loc=loc, yaw=yaw, coll='Break', kind='break', mass=20, collider='convex', bevel=0, outline=0.03)
    D = Acc(); D.decal('gull_tag', (-0.65, 0.0, 0.9), 0.62, 0.22, (-1, 0, 0), double=False)
    D.build('GULLY_tag', coll='Decals', parent=o)
    return o

def lifeguard_chair(loc, yaw):
    """L : chaise de maitre-nageur, siege a 2,0 m, renversable. Gary l'a laissee en plan."""
    A = Acc()
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.tube((sx * 0.55, sy * 0.5, 0.0), (sx * 0.38, sy * 0.3, 2.0), 0.04, 'red', seg=8)
    for z in (0.5, 1.15):
        A.tube((-0.5 + 0.0, -0.45, z), (0.5, -0.45, z), 0.025, 'white', seg=6); A.tube((-0.5, 0.45, z), (0.5, 0.45, z), 0.025, 'white', seg=6)
        A.tube((-0.5, -0.45, z), (0.5, 0.45, z), 0.02, 'white', seg=6)
    A.box((0.95, 0.62, 0.07), (0, 0, 2.0), 'wood'); A.box((0.95, 0.06, 0.55), (0, 0.3, 2.35), 'wood')
    for sx in (-1, 1): A.tube((sx * 0.46, -0.28, 2.04), (sx * 0.46, 0.3, 2.04), 0.025, 'steel', seg=6); A.tube((sx * 0.46, -0.28, 2.04), (sx * 0.46, -0.28, 2.4), 0.025, 'steel', seg=6)
    A.box((0.9, 0.3, 0.05), (0, -0.5, 1.5), 'wood')                                         # marchepied
    for sx in (-1, 1): A.tube((sx * 0.4, 0.3, 2.4), (sx * 0.4, 0.3, 3.35), 0.03, 'steel', seg=6)
    A.box((1.7, 1.4, 0.07), (0, 0.05, 3.4), 'fabric_red', rot=(-0.08, 0, 0))                   # parasol raide
    # affaires de Gary : thermos, radio, gilet jaune
    A.cyl(0.07, 0.07, 0.28, (0.28, -0.1, 2.18), 'navy', seg=10); A.cyl(0.075, 0.075, 0.05, (0.28, -0.1, 2.33), 'red', seg=10)
    A.box((0.24, 0.1, 0.15), (-0.25, -0.1, 2.115), 'yellow'); A.tube((-0.18, -0.1, 2.19), (-0.12, -0.1, 2.5), 0.008, 'steel', seg=4)
    A.box((0.46, 0.04, 0.42), (-0.46, 0.2, 2.2), 'yellow', rot=(0, 0.1, 0))              # gilet qui pend
    o = A.build('lifeguard_chair_L', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=60, collider='box', bevel=0, outline=OL)
    D = Acc(); D.decal('sign_back5', (0.0, 0.34, 2.32), 0.46, 0.34, (0, 1, 0))
    D.build('lifeguard_tag', coll='Decals', parent=o)
    return o

def diving_board(loc, yaw):
    """S : plongeoir sur la plage est, planche vers x = 11,5 (move_)."""
    A = Acc()
    A.box((1.0, 1.0, 0.62), (0, 0, 0.31), 'concrete_b')
    A.box((0.5, 0.56, 0.1), (-0.15, 0, 0.67), 'steel')
    for sy in (-1, 1): A.tube((-0.15, sy * 0.25, 0.7), (-0.15, sy * 0.25, 1.0), 0.025, 'steel', seg=6)
    A.box((3.1, 0.52, 0.07), (-1.3, 0, 0.78), 'white', rot=(0, -0.025, 0))
    A.box((0.9, 0.5, 0.012), (-2.7, 0, 0.805), 'rubber', rot=(0, -0.025, 0))
    A.box((0.5, 0.46, 0.012), (0.0, 0, 0.77), 'rubber')
    for i in range(3): A.box((0.04, 0.5, 0.012), (-0.6 - i * 0.5, 0, 0.812 - i * 0.012), 'yellow')
    return A.build('diving_board_S', loc=loc, yaw=yaw, coll='Move', kind='move', mass=120, collider='box', bevel=0.012, outline=OL, bseg=1)

def robot(loc, yaw):
    """R : robot nettoyeur de bassin 0,8 x 0,8 x 0,4 m, gyrophare cyan, patrouille x 4 a 11."""
    A = Acc()
    A.box((0.78, 0.78, 0.26), (0, 0, 0.25), 'yellow')
    A.sphere((0.3, 0.3, 0.14), (-0.05, 0, 0.42), 'white', seg=12, rings=6)
    for s in (-1, 1):
        A.box((0.92, 0.14, 0.2), (0, s * 0.44, 0.12), 'rubber'); A.cyl(0.1, 0.1, 0.16, (0.46, s * 0.44, 0.1), 'rubber', rot=(PI / 2, 0, 0), seg=10)
    A.cyl(0.07, 0.07, 0.78, (0.44, 0, 0.12), 'rubber', rot=(PI / 2, 0, 0), seg=10)
    A.box((0.06, 0.82, 0.06), (0.4, 0, 0.3), 'red')
    A.cyl(0.075, 0.075, 0.1, (-0.1, 0, 0.55), 'glow_cyan', seg=10)
    A.box((0.4, 0.05, 0.12), (-0.42, 0, 0.3), 'steel')
    o = A.build('robot_R', loc=loc, yaw=yaw, coll='Move', kind='move', mass=25, collider='box', bevel=0.012, outline=OL, bseg=1)
    return o

def cone(name, loc):
    A = Acc()
    A.box((0.4, 0.4, 0.04), (0, 0, 0.02), 'rubber'); A.cone(0.15, 0.52, (0, 0, 0.3), 'orange', seg=12, r2=0.025)
    A.cyl(0.101, 0.082, 0.09, (0, 0, 0.3), 'white', seg=12, caps=False)
    return A.build(name, loc=loc, yaw=RNG.uniform(0, 3), coll='Phys', kind='phys', mass=1.2, collider='cylinder', bevel=0.008, outline=0.02, bseg=1)

def barrel(name, loc, kind='phys'):
    A = Acc()
    A.cyl(0.3, 0.3, 0.88, (0, 0, 0.44), 'navy', seg=14)
    for z in (0.2, 0.66): A.cyl(0.31, 0.31, 0.04, (0, 0, z), 'steel', seg=14)
    A.cyl(0.3, 0.3, 0.04, (0, 0, 0.9), 'white', seg=14); A.cyl(0.05, 0.05, 0.05, (0.12, 0.08, 0.94), 'red', seg=8)
    return A.build(name, loc=loc, yaw=RNG.uniform(0, 6), coll='Phys', kind='phys', mass=30, collider='cylinder', bevel=0.01, outline=OL, bseg=1)

def mop_bucket(loc, yaw):
    A = Acc()
    A.cyl(0.26, 0.2, 0.36, (0, 0, 0.4), 'yellow', seg=12); A.box((0.34, 0.22, 0.1), (0, 0.24, 0.55), 'steel')
    for sx in (-1, 1): A.cyl(0.05, 0.05, 0.03, (sx * 0.14, -0.14, 0.05), 'rubber', rot=(0, PI / 2, 0), seg=8); A.cyl(0.05, 0.05, 0.03, (sx * 0.14, 0.14, 0.05), 'rubber', rot=(0, PI / 2, 0), seg=8)
    A.tube((0.05, -0.05, 0.5), (0.5, -0.1, 1.45), 0.022, 'wood', seg=6)
    for i in range(6): A.tube((0.5, -0.1, 1.45), (0.5 + 0.08 * math.cos(i), -0.1 + 0.08 * math.sin(i), 1.15), 0.012, 'white', seg=4)
    return A.build('mop_bucket', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=6, collider='box', bevel=0.01, outline=OL, bseg=1)

def trash_bin(name, loc, tilt=False):
    A = Acc(); A.cyl(0.3, 0.26, 0.85, (0, 0, 0.43), 'teal', seg=14); A.cyl(0.33, 0.33, 0.07, (0, 0, 0.88), 'rubber', seg=14)
    A.sphere((0.16, 0.14, 0.2), (0.12, 0.02, 1.02), 'rubber', seg=8, rings=6)
    return A.build(name, loc=loc, yaw=RNG.uniform(0, 6), coll='Phys', kind='phys', mass=9, collider='cylinder', bevel=0.012, outline=OL, bseg=1)

def lawn_chair(name, loc, yaw):
    A = Acc()
    A.box((0.5, 0.46, 0.05), (0, 0, 0.42), 'white'); A.box((0.5, 0.05, 0.5), (0, 0.22, 0.68), 'white', rot=(0.16, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): A.tube((sx * 0.22, sy * 0.2, 0.0), (sx * 0.22, sy * 0.2, 0.42), 0.022, 'white', seg=6)
        A.tube((sx * 0.25, -0.18, 0.6), (sx * 0.25, 0.18, 0.6), 0.02, 'white', seg=6)
    return A.build(name, loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=3, collider='box', bevel=0.008, outline=OL, bseg=1)

def cooler(loc, yaw):
    A = Acc(); A.box((0.62, 0.4, 0.38), (0, 0, 0.19), 'red'); A.box((0.64, 0.42, 0.07), (0, 0, 0.42), 'white')
    A.box((0.2, 0.05, 0.04), (0, -0.22, 0.4), 'steel')
    return A.build('cooler', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=6, collider='box', bevel=0.012, outline=OL, bseg=1)

def easel_board(loc, yaw):
    A = Acc()
    for s in (-1, 1): A.tube((s * 0.5, 0.0, 0.0), (s * 0.3, -0.2, 1.7), 0.03, 'wood', seg=6)
    A.tube((0, 0.35, 0.0), (0, 0.05, 1.5), 0.03, 'wood', seg=6)
    A.box((1.36, 0.05, 0.9), (0, -0.25, 1.1), 'steel')
    o = A.build('easel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=8, collider='box', bevel=0.008, outline=OL, bseg=1)
    D = Acc(); D.decal('board_soldout', (0, -0.285, 1.1), 1.3, 0.85, (0, -1, 0)); D.build('easel_board', coll='Decals', parent=o)
    return o

def wetfloor_sign(loc, yaw):
    A = Acc(); A.box((0.46, 0.012, 0.8), (0, -0.2, 0.4), 'yellow', rot=(0.3, 0, 0)); A.box((0.46, 0.012, 0.8), (0, 0.2, 0.4), 'yellow', rot=(-0.3, 0, 0))
    A.cyl(0.015, 0.015, 0.4, (0, 0, 0.8), 'yellow', rot=(0, PI / 2, 0), seg=6)
    o = A.build('wetfloor_sign', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=2, collider='box', bevel=0.008, outline=0.02, bseg=1)
    D = Acc(); D.decal('sign_wetfloor', (0, -0.208 - 0.02, 0.42), 0.4, 0.74, (0, -0.95, 0.3), up=(0, 0.3, 0.95)); D.build('wetfloor_decal', coll='Decals', parent=o)
    return o

def pa_stack(loc, yaw):
    """Sono bricolee de Nigel : deux caissons de bois scotches, un haut-parleur de voiture, un lecteur de cassettes."""
    A = Acc()
    for i, sx in enumerate((-0.4, 0.4)):
        A.box((0.6, 0.45, 0.9), (sx, 0, 0.45), 'wood'); A.cyl(0.19, 0.19, 0.06, (sx, -0.23, 0.6), 'rubber', rot=(PI / 2, 0, 0), seg=14)
        A.cyl(0.07, 0.07, 0.06, (sx, -0.23, 0.22), 'rubber', rot=(PI / 2, 0, 0), seg=10)
        A.box((0.62, 0.47, 0.06), (sx, 0, 0.45), 'yellow')    # le scotch
    A.cyl(0.16, 0.16, 0.12, (0.4, -0.05, 1.0), 'steel', rot=(PI / 2, 0, 0), seg=12)      # haut-parleur de voiture sur le dessus
    A.box((0.5, 0.2, 0.28), (-0.4, 0, 1.04), 'rubber'); A.cyl(0.08, 0.08, 0.04, (-0.5, -0.11, 1.04), 'steel', rot=(PI / 2, 0, 0), seg=10); A.cyl(0.08, 0.08, 0.04, (-0.3, -0.11, 1.04), 'steel', rot=(PI / 2, 0, 0), seg=10)
    A.tube((-0.4, 0, 1.18), (-0.15, 0.1, 1.28), 0.012, 'steel', seg=4)
    return A.build('pa_nigel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=22, collider='box', bevel=0.012, outline=OL, bseg=1)

def folding_table(loc, yaw):
    A = Acc(); A.box((1.8, 0.75, 0.05), (0, 0, 0.74), 'white')
    for sx in (-1, 1):
        A.tube((sx * 0.8, -0.3, 0.0), (sx * 0.8, 0.3, 0.72), 0.022, 'steel', seg=6); A.tube((sx * 0.8, 0.3, 0.0), (sx * 0.8, -0.3, 0.72), 0.022, 'steel', seg=6)
    A.box((0.34, 0.24, 0.16), (-0.5, 0, 0.84), 'red'); A.cyl(0.07, 0.07, 0.1, (0.1, 0.1, 0.82), 'red', rot=(0, PI / 2, 0), seg=10)   # caisse, rouleau de tickets
    A.tube((0.45, 0.0, 0.76), (0.45, 0.0, 1.05), 0.012, 'steel', seg=4); A.sphere(0.04, (0.45, 0, 1.08), 'rubber', seg=6, rings=4)  # micro sur pied
    return A.build('nigel_table', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=12, collider='box', bevel=0.01, outline=OL, bseg=1)

def cable_ramp(loc, yaw):
    A = Acc(); A.box((0.9, 0.34, 0.045), (0, 0, 0.022), 'yellow'); A.box((0.92, 0.04, 0.05), (0, -0.19, 0.025), 'rubber', rot=(0.35, 0, 0)); A.box((0.92, 0.04, 0.05), (0, 0.19, 0.025), 'rubber', rot=(-0.35, 0, 0))
    return A.build('cable_ramp', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=3, collider='box', bevel=0.006, outline=0.01, bseg=1)

def lane_reel(loc, yaw):
    A = Acc()
    for s in (-1, 1): A.box((0.08, 0.05, 1.1), (0, s * 0.62, 0.55), 'steel'); A.cyl(0.07, 0.07, 0.04, (0, s * 0.62, 0.1), 'rubber', rot=(PI / 2, 0, 0), seg=8)
    A.box((0.1, 1.3, 0.06), (0, 0, 0.1), 'steel')
    A.cyl(0.55, 0.55, 0.08, (0, 0.5, 0.66), 'steel', rot=(PI / 2, 0, 0), seg=18); A.cyl(0.55, 0.55, 0.08, (0, -0.5, 0.66), 'steel', rot=(PI / 2, 0, 0), seg=18)
    A.cyl(0.3, 0.3, 0.92, (0, 0, 0.66), 'white', rot=(PI / 2, 0, 0), seg=14)
    for i in range(16):      # flotteurs enroules : un anneau alterne rouge et blanc
        a = 2 * PI * i / 16
        A.cyl(0.075, 0.075, 0.9, (0.43 * math.cos(a), 0, 0.66 + 0.43 * math.sin(a)), 'red' if i % 2 else 'white', rot=(PI / 2, 0, 0), seg=8) if False else None
    for i in range(12):
        a = 2 * PI * i / 12
        A.cyl(0.08, 0.08, 0.2, (0.38 * math.cos(a), -0.35 + 0.7 * ((i * 5) % 3) / 2, 0.66 + 0.38 * math.sin(a)), 'red' if i % 2 else 'white', rot=(PI / 2, 0, 0), seg=8)
    return A.build('lane_reel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=35, collider='box', bevel=0, outline=OL)

def pool_ladder(loc, yaw):
    """Echelle de bassin en inox, accrochee au mur (statique, depasse un peu dans le bassin)."""
    A = Acc()
    for sx in (-1, 1):
        x = sx * 0.26
        A.polytube([V(x, 0.14, -1.0), V(x, 0.14, 0.82), V(x, 0.06, 0.98), V(x, -0.14, 0.98), V(x, -0.3, 0.82), V(x, -0.3, 0.0)], 0.024, 'steel', sides=6)
        A.box((0.12, 0.12, 0.02), (x, -0.3, 0.01), 'steel')
    for z in (-0.15, -0.5, -0.85): A.box((0.5, 0.14, 0.03), (0, 0.14, z), 'steel')
    return A.build('pool_ladder', loc=loc, yaw=yaw, coll='Static', kind='static', bevel=0.006, outline=0.02, bseg=1)

def lifebuoy(name, loc, rot):
    A = Acc(); A.torus(0.27, 0.075, (0, 0, 0), lambda a: 'red' if int(a // 45) % 2 else 'white', seg=16, rseg=7)
    A.torus(0.27, 0.0, (0, 0, 0), lambda a: 'white', seg=1, rseg=1) if False else None
    return A.build(name, loc=loc, rot=rot, coll='Phys', kind='phys', mass=2, collider='cylinder', outline=0.02)

def floodlight(name, loc, yaw):
    """Projecteur de chantier : tripode jaune, caisson, panneau chaud (le panneau regarde +x local)."""
    A = Acc()
    for k in range(3):
        a = 2 * PI * k / 3 + 0.5
        A.tube((0.0, 0.0, 2.5), (1.0 * math.cos(a), 1.0 * math.sin(a), 0.0), 0.03, 'yellow', seg=6)
        A.cyl(0.06, 0.06, 0.03, (1.0 * math.cos(a), 1.0 * math.sin(a), 0.015), 'rubber', seg=8)
    A.tube((0, 0, 2.4), (0, 0, 3.6), 0.045, 'yellow', seg=8)
    A.box((0.18, 0.95, 0.62), (0.06, 0, 3.75), 'steel'); A.box((0.04, 0.82, 0.5), (0.17, 0, 3.75), 'glow_warm')
    A.box((0.22, 0.98, 0.05), (0.11, 0, 4.08), 'yellow')
    A.polytube([V(-0.1, 0, 3.4), V(-0.4, 0.1, 1.6), V(-0.6, 0.3, 0.02), V(-1.5, 0.8, 0.015)], 0.016, 'rubber', sides=5)
    return A.build(name, loc=loc, yaw=yaw, coll='Static', kind='static', bevel=0, outline=OL)

def figure(A, loc, yaw, body, head='skin', hat=None, arms_up=True, s=1.0, mask=False, sit=False):
    """Petit personnage trapu a grosse tete, ajoute a l'accumulateur A (coordonnees locales de A)."""
    x, y, z = loc; ca, sa = math.cos(yaw), math.sin(yaw)
    def R(px, py, pz): return V(x + px * ca - py * sa, y + px * sa + py * ca, z + pz)
    rot = (0, 0, yaw)
    if not sit:
        for sy in (-1, 1): A.box((0.16 * s, 0.17 * s, 0.38 * s), R(0, sy * 0.11 * s, 0.19 * s), body, rot=rot)
    A.box((0.28 * s, 0.4 * s, 0.4 * s), R(0, 0, 0.55 * s if not sit else 0.3 * s), body, rot=rot)
    for sy in (-1, 1):
        if arms_up:
            A.tube(R(0, sy * 0.22 * s, 0.7 * s), R(0.08 * s, sy * 0.3 * s, 1.0 * s), 0.05 * s, body, seg=5)
            A.box((0.1 * s, 0.1 * s, 0.1 * s), R(0.09 * s, sy * 0.31 * s, 1.05 * s), head, rot=rot)
        else:
            A.tube(R(0, sy * 0.22 * s, 0.7 * s), R(0.05 * s, sy * 0.28 * s, 0.4 * s), 0.05 * s, body, seg=5)
    zh = (0.95 if not sit else 0.72) * s
    A.sphere((0.2 * s, 0.21 * s, 0.21 * s), R(0, 0, zh), head, seg=8, rings=5)
    for sy in (-1, 1): A.box((0.04 * s, 0.05 * s, 0.06 * s), R(0.19 * s, sy * 0.08 * s, zh + 0.03 * s), 'rubber', rot=rot)
    if mask: A.box((0.03 * s, 0.34 * s, 0.3 * s), R(0.21 * s, 0, zh), 'white', rot=rot)
    if hat: A.cone(0.2 * s, 0.2 * s, R(0, 0, zh + 0.22 * s), hat, seg=8, r2=0.02)

def nigel(loc, yaw):
    """Nigel, promoteur, annonceur, imprimeur : veston marine, moustache, megaphone."""
    A = Acc()
    for sy in (-1, 1): A.box((0.2, 0.22, 0.5), (0, sy * 0.14, 0.25), 'rubber')
    A.box((0.4, 0.55, 0.62), (0, 0, 0.8), 'navy'); A.box((0.05, 0.08, 0.5), (0.2, 0, 0.82), 'red')
    A.tube((0, -0.3, 1.0), (0.2, -0.4, 1.35), 0.07, 'navy', seg=6); A.tube((0, 0.3, 1.0), (0.12, 0.35, 0.72), 0.07, 'navy', seg=6)
    A.cone(0.16, 0.42, (0.4, -0.45, 1.5), 'white', rot=(0, PI / 2 - 0.3, -0.3), seg=10, r2=0.05)      # megaphone
    A.sphere((0.3, 0.32, 0.32), (0, 0, 1.52), 'skin', seg=12, rings=8)
    A.box((0.07, 0.34, 0.07), (0.3, 0, 1.46), 'rubber')                                                  # la moustache
    for sy in (-1, 1): A.sphere(0.04, (0.28, sy * 0.1, 1.58), 'white', seg=6, rings=4); A.sphere(0.02, (0.31, sy * 0.1, 1.58), 'rubber', seg=4, rings=3)
    for i in range(5): A.cone(0.07, 0.2, (0.02 * i - 0.04, (i - 2) * 0.1, 1.86), 'rubber', seg=5, r2=0.0)    # cheveux en pointes
    return A.build('nigel', loc=loc, yaw=yaw, coll='Static', kind='static', bevel=0.02, outline=OL, bseg=1)

# ================================================================== decor fixe, fusionne par zone
def bulbs(A, p0, p1, sag, n):
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t); pts.append(q)
    A.polytube(pts, 0.01, 'rubber', sides=4)
    for i in range(n):
        t = (i + 0.5) / n; q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t) + 0.07
        A.sphere(0.07, q, 'glow_warm', seg=5, rings=3)

def bunting(A, p0, p1, sag, n, cols=('yellow', 'teal', 'white', 'blue', 'vinyl_grey')):
    p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t); pts.append(p)
    A.polytube(pts, 0.008, 'white', sides=4)
    d = (p1 - p0); d.z = 0; d.normalize()
    for i in range(n):
        t = (i + 0.5) / n; p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
        A.poly([p - d * 0.14, p + d * 0.14, p + V(0, 0, -0.34)], cols[i % len(cols)], double=True)

def build_stands():
    """Gradins hors jeu au nord : 4 etages de beton, planches, 14 vrais fans (x1,5), cartons, pancartes dessinees."""
    A = Acc(); F = Acc(); C = Acc(); D = Acc(); rng = random.Random(14)
    X0, X1 = -11.0, 11.0; L = X1 - X0; cx = (X0 + X1) / 2
    tiers = 4
    for i in range(tiers):
        y = -12.0 - 0.95 * i; h = 0.5 * (i + 1)
        A.box((L, 0.95, h), (cx, y, h / 2), 'concrete_b')
        A.box((L, 0.4, 0.06), (cx, y + 0.12, h + 0.03), 'wood')
    for x in (X0 - 0.2, X1 + 0.2): A.box((0.3, 4.0, 2.6), (x, -13.7, 1.3), 'concrete_a')
    ytop = -12.0 - 0.95 * 3
    for sx in range(-3, 4): A.tube((cx + sx * 3.4, ytop - 0.5, 2.0), (cx + sx * 3.4, ytop - 0.5, 2.9), 0.03, 'steel', seg=6)
    A.tube((X0, ytop - 0.5, 2.9), (X1, ytop - 0.5, 2.9), 0.03, 'steel', seg=6)
    S = 1.5
    seats = [(i, j) for i in range(tiers) for j in range(11)]; rng.shuffle(seats)
    cols = ['yellow', 'teal', 'white', 'blue', 'fabric', 'fabric_teal', 'white', 'yellow']
    xs = lambda j: -8.5 + j * 1.7
    for k in range(14):
        i, j = seats[k]; x = xs(j) + rng.uniform(-0.2, 0.2); y = -12.0 - 0.95 * i + 0.12; z = 0.5 * (i + 1) + 0.06
        figure(F, V(x, y, z), PI / 2 + rng.uniform(-0.2, 0.2), cols[k % 8], hat='yellow' if k % 5 == 0 else None, arms_up=(k % 3 != 0), mask=(k % 4 == 1), sit=True, s=S)
    faces = ['fan_a', 'fan_b', 'fan_c']
    for k in range(12):
        i, j = seats[14 + k]; x = xs(j) + rng.uniform(-0.2, 0.2); y = -12.0 - 0.95 * i + 0.14; z = 0.5 * (i + 1) + 0.06
        C.box((0.9, 0.04, 1.4), (x, y, z + 0.7), 'cardboard', rot=(0, 0, rng.uniform(-0.1, 0.1)))
        D.decal(faces[k % 3], (x, y + 0.025, z + 0.72), 0.84, 1.3, (0, 1, 0))
    for nm, x, i in (('fansign_a', -3.4, 2), ('fansign_b', 5.1, 1)):
        y = -12.0 - 0.95 * i + 0.1; z = 0.5 * (i + 1) + 0.06
        C.tube((x, y, z + 0.2), (x, y, z + 2.1), 0.025, 'wood', seg=5)
        D.decal(nm, (x, y + 0.02, z + 2.05), 0.9, 0.58, (0, 1, 0))
    A.build('stands', coll='Static', kind='static')
    F.build('fans_real', coll='Static', kind='static', bevel=0, outline=0.03)
    C.build('fans_cardboard', coll='Static', kind='static', bevel=0, outline=0.03)
    D.build('fans_decals', coll='Decals', kind='static')

def build_fence():
    """Grillage de 2 m (alpha-clip) en y = -11 et +11, et x = +-17,5 ; poteaux et lisses ; portail cadenasse au sud."""
    A = Acc(); S = Acc(); D = Acc()
    H = 2.0
    def panel(x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(round(L)))
        for i in range(n):
            a = i / n; b = (i + 1) / n
            xa, ya = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a; xb, yb = x0 + (x1 - x0) * b, y0 + (y1 - y0) * b
            for k in range(2):
                za, zb = k * 1.0, (k + 1) * 1.0
                pts = [V(xa, ya, za + 0.05), V(xb, yb, za + 0.05), V(xb, yb, zb + 0.05), V(xa, ya, zb + 0.05)]
                A.quad_uv(pts, 'chainlink', [(CL_M, 1 - CL_M), (1 - CL_M, 1 - CL_M), (1 - CL_M, CL_M), (CL_M, CL_M)]); A.quad_uv(pts, 'chainlink', [(CL_M, 1 - CL_M), (1 - CL_M, 1 - CL_M), (1 - CL_M, CL_M), (CL_M, CL_M)], flip=True)
        for z in (0.06, H + 0.04): A.tube((x0, y0, z), (x1, y1, z), 0.025, 'steel', seg=6)
        m = max(1, int(L // 3))
        for i in range(m + 1):
            t = i / m; S.tube((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, H + 0.12), 0.04, 'steel', seg=6)
    panel(-17.5, -11, 17.5, -11)
    panel(-17.5, 11, 6.0, 11); panel(12.0, 11, 17.5, 11)
    panel(17.5, -11, 17.5, 11); panel(-17.5, -11, -17.5, -3.6); panel(-17.5, 3.6, -17.5, 11)
    # portail au sud (x 6 a 12) : deux vantaux fermes par une chaine et un cadenas jaune
    for (xa, xb) in ((6.0, 9.0), (9.0, 12.0)):
        for z in (0.06, 1.0, 2.04): S.tube((xa, 11, z), (xb, 11, z), 0.03, 'steel', seg=6)
        for x in (xa, xb): S.tube((x, 11, 0.06), (x, 11, 2.04), 0.03, 'steel', seg=6)
        S.tube((xa, 11, 0.06), (xb, 11, 2.04), 0.02, 'steel', seg=5)
        n = 3
        for i in range(n):
            pts = [V(xa + (xb - xa) * i / n, 11, 0.06), V(xa + (xb - xa) * (i + 1) / n, 11, 0.06), V(xa + (xb - xa) * (i + 1) / n, 11, 2.04), V(xa + (xb - xa) * i / n, 11, 2.04)]
    for i in range(6):
        pts = [V(6.0 + i * 1.0, 11, 0.1), V(7.0 + i * 1.0, 11, 0.1), V(7.0 + i * 1.0, 11, 1.1), V(6.0 + i * 1.0, 11, 1.1)]
        A.quad_uv(pts, 'chainlink', [(CL_M, 1 - CL_M), (1 - CL_M, 1 - CL_M), (1 - CL_M, CL_M), (CL_M, CL_M)]); A.quad_uv(pts, 'chainlink', [(CL_M, 1 - CL_M), (1 - CL_M, 1 - CL_M), (1 - CL_M, CL_M), (CL_M, CL_M)], flip=True)
        pts = [V(6.0 + i * 1.0, 11, 1.1), V(7.0 + i * 1.0, 11, 1.1), V(7.0 + i * 1.0, 11, 2.0), V(6.0 + i * 1.0, 11, 2.0)]
        A.quad_uv(pts, 'chainlink', [(CL_M, 1 - CL_M), (1 - CL_M, 1 - CL_M), (1 - CL_M, CL_M), (CL_M, CL_M)]); A.quad_uv(pts, 'chainlink', [(CL_M, 1 - CL_M), (1 - CL_M, 1 - CL_M), (1 - CL_M, CL_M), (CL_M, CL_M)], flip=True)
    S.torus(0.09, 0.016, (9.0, 10.96, 1.1), lambda a: 'steel', rot=(PI / 2, 0, 0), seg=10, rseg=5)
    S.box((0.11, 0.05, 0.13), (9.0, 10.96, 0.98), 'yellow')
    # panneaux (decalques) : POOL CLOSED..., sticker de Nigel par-dessus, NO RUNNING (AWAY), DEEP END 4 FT, affiches
    D.decal('sign_closed', (-3.5, -10.93, 1.2), 2.4, 0.9, (0, 1, 0))
    D.decal('sticker_tuesday', (-3.0, -10.915, 0.68), 1.4, 0.385, (0, 1, 0), up=(0.08, 0, 1))
    D.decal('sign_norunning', (13.5, 10.93, 1.3), 0.9, 1.22, (0, -1, 0), double=False)
    D.decal('sign_deepend', (17.43, 0.0, 1.35), 1.4, 0.51, (-1, 0, 0))
    D.decal('poster_kid', (-9.0, 10.93, 1.15), 0.75, 1.03, (0, -1, 0))
    D.decal('poster_nigel', (3.4, -10.92, 1.15), 0.95, 1.37, (0, 1, 0), up=(0.04, 0, 1))
    # serviettes qui sechent sur la lisse du fond sud
    for x, c in ((-5.5, 'fabric'), (-4.9, 'fabric_red'), (-12.5, 'fabric_red')):
        S.box((0.5, 0.025, 0.8), (x, 10.9, 1.62), c, rot=(0, 0, 0.0))
    A.build('fence', coll='Static', kind='static', smooth=False)
    S.build('fence_posts', coll='Static', kind='static', bevel=0, outline=0.02)
    D.build('fence_signs', coll='Decals', kind='static')

def build_snack():
    """Snack ferme (x -22,5 a -18), toit a 2,8 m ou Nigel annonce, echelle, auvent, enseigne, sono, chargeur de cable."""
    A = Acc(); B = Acc(); D = Acc()
    x0, x1, hw = -22.5, -18.0, 3.6
    A.box((x1 - x0, 2 * hw, 2.6), ((x0 + x1) / 2, 0, 1.3), 'plaster_a')
    A.box((x1 - x0 + 0.2, 2 * hw + 0.2, 0.2), ((x0 + x1) / 2, 0, 2.7), 'concrete_b')
    for (cx, cy, sx, sy) in ((x1 - 0.1, 0, 0.2, 2 * hw + 0.2), (x0 + 0.1, 0, 0.2, 2 * hw + 0.2), ((x0 + x1) / 2, hw, x1 - x0, 0.2), ((x0 + x1) / 2, -hw, x1 - x0, 0.2)):
        A.box((sx, sy, 0.3), (cx, cy, 2.95), 'plaster_b')
    # volet roulant ferme (cadre + lamelles), porte
    B.box((0.12, 3.0, 1.2), (x1 + 0.04, 0.0, 1.65), 'teal')
    for i in range(8): B.box((0.14, 3.02, 0.03), (x1 + 0.05, 0.0, 1.1 + i * 0.15), 'steel')
    B.box((0.1, 0.9, 2.0), (x1 + 0.03, -2.6, 1.0), 'teal'); B.box((0.12, 0.08, 0.08), (x1 + 0.1, -2.3, 1.0), 'steel')
    B.box((1.15, 3.6, 0.05), (x1 + 0.55, 0.0, 2.2), 'fabric', rot=(0, 0.3, 0))        # auvent raye
    for sy in (-1.7, 1.7): B.tube((x1 + 1.1, sy, 2.05), (x1 + 1.1, sy, 0.0), 0.03, 'steel', seg=6)
    B.box((0.6, 3.2, 0.06), (x1 + 0.35, 0.0, 1.1), 'wood')                            # comptoir
    # enseigne glace : mat + boule rose + cornet
    B.tube((x1 + 0.9, 3.0, 0.0), (x1 + 0.9, 3.0, 2.0), 0.035, 'steel', seg=6); B.sphere(0.22, (x1 + 0.9, 3.0, 2.28), 'red', seg=10, rings=7); B.cone(0.18, 0.34, (x1 + 0.9, 3.0, 1.95), 'cardboard', rot=(PI, 0, 0), seg=8, r2=0.01)
    # echelle de bois contre le mur (pour monter sur le toit), bidons, caisses
    for sy in (-1, 1): B.tube((x1 + 0.7, 2.0 + sy * 0.25 + 0.0, 0.0), (x1 + 0.1, 2.0 + sy * 0.25, 3.0), 0.03, 'wood', seg=6)
    for i in range(8): B.tube((x1 + 0.6 - i * 0.07, 1.75, 0.3 + i * 0.34), (x1 + 0.6 - i * 0.07, 2.25, 0.3 + i * 0.34), 0.018, 'wood', seg=5)
    B.box((0.5, 0.5, 0.45), (x1 + 0.5, -1.2, 0.225), 'cardboard'); B.box((0.5, 0.45, 0.4), (x1 + 0.5, -1.0, 0.65), 'cardboard', rot=(0, 0, 0.3))
    # prise murale
    B.box((0.06, 0.18, 0.14), (x1 + 0.03, -3.3, 0.55), 'white')
    # toit : climatiseur, antenne de fortune, caisses de scene de Nigel
    B.box((0.9, 0.9, 0.6), (-21.0, -2.2, 3.15), 'steel'); B.cyl(0.3, 0.3, 0.04, (-21.0, -2.2, 3.47), 'rubber', seg=10)
    B.tube((-21.4, 2.6, 2.8), (-21.4, 2.6, 5.0), 0.025, 'steel', seg=5); B.tube((-21.4, 2.6, 4.9), (-21.4, 2.0, 4.7), 0.015, 'steel', seg=4); B.tube((-21.4, 2.6, 4.9), (-21.4, 3.2, 4.7), 0.015, 'steel', seg=4)
    B.box((0.8, 0.6, 0.5), (-19.3, -1.5, 3.05), 'wood')
    D.decal('sign_snack', (x1 + 0.12, 0.0, 2.45), 2.0, 0.8, (1, 0, 0), up=(0, 0, 1))
    D.decal('poster_nigel', (x1 + 0.07, -2.6, 1.9), 0.55, 0.78, (1, 0, 0), double=False)
    A.build('snack', coll='Static', kind='static')
    B.build('snack_dressing', coll='Static', kind='static', bevel=0, outline=OL)
    D.build('snack_decals', coll='Decals', kind='static')
    # sur le toit : Nigel, la sono bricolee, bouee a un crochet
    nigel(G(-19.3, 2.8, 1.6), PI)
    pa_stack(G(-19.0, 2.8, -0.9), PI + 0.15)

def build_dressing():
    """Tous les autres accessoires, aux positions du plan R-H, et les histoires visuelles."""
    # --- accessoires physiques et scriptes du plan
    float_cart('K1_cart', G(-6, -0.6, 3.5), 0.15, 'floats')
    float_cart('K2_cart', G(-6, -0.6, -3.5), -0.25, 'boards')
    gully(G(5, -1.2, 0), 0.0)
    lifeguard_chair(G(0, 0, 9.5), PI / 2 * 0 + PI)
    diving_board(G(14.6, 0, -4), 0.0)
    robot(G(7.5, -1.2, -4.5), 0.4)
    # cones, bidons, seau a roulettes de Gary
    for i, (x, z) in enumerate(((-3, 10.2), (10.2, -9.3))): cone(f'cone{i}', G(x, 0, z))
    barrel('chlorine', G(13.9, 0, 8.6)); barrel('chlorine2', G(14.6, 0, 8.2))
    mop_bucket(G(1.6, 0, 9.6), 0.8)
    # table de Nigel, tableau de vente, glaciere et chaises
    folding_table(G(-13.2, 0, 9.4), 0.15)
    easel_board(G(-9.4, 0, 9.7), 0.1)
    cooler(G(-14.4, 0, 8.9), 0.4)
    for i, (x, z, y) in enumerate(((-7, -9.4, 2.9), (-5.8, -9.7, 3.3), (-4.6, -9.5, 3.0))): lawn_chair(f'chair{i}', G(x, 0, z), y)
    trash_bin('bin1', G(-14.8, 0, -8.8)); trash_bin('bin2', G(-13.9, 0, -9.3))
    wetfloor_sign(G(-3.4, 0, -8.6), 0.4)
    lane_reel(G(15.2, 0, 5.6), 1.0)
    shower(G(16.2, 0, -1.0), 0.0); bench(G(-10, 0, -10.3), PI); bench(G(-1.5, 0, -10.3), PI); tarp_pile(G(16.2, 0, 9.5), 0.3)
    for i, (x, z, a) in enumerate(((-9, 7.5, 0.0), (9, 7.5, 0.0), (0, -7.5, PI))):
        pass
    pool_ladder(G(-9, -0.03, 7.5), 0.0)             # nord : le bassin est du cote +y Blender
    pool_ladder(G(9.2, -0.03, -7.5), PI)
    lifebuoy('buoy_post', G(14.2, 1.1, 9.3), (PI / 2, 0, 0.3));
    floodlight('flood_A_mast', G(-15.8, 0, 9.8), math.atan2(9.8, 15.8) + 0.0 + PI)
    floodlight('flood_B_mast', G(15.8, 0, -9.8), math.atan2(-9.8, -15.8) + PI + PI)
    # cable ramp + rallonge
    cable_ramp(G(-15.2, 0, 3.2), PI / 2)
    A = Acc()
    pts = [V(-18.0, -3.3, 0.55), V(-17.9, -3.4, 0.02), V(-16.5, -3.0, 0.02), V(-16.0, -1.0, 0.02), V(-16.6, 1.2, 0.02), V(-15.2, 3.2, 0.02), V(-14.6, 5.0, 0.02), V(-13.5, 7.0, 0.02), V(-13.2, 8.9, 0.02), V(-13.2, 9.4, 0.78)]
    # la rallonge orange part de la prise du snack, traverse la plage jusqu'a la table de Nigel
    A.polytube(pts, 0.014, 'yellow', sides=6)
    pts2 = [V(-14.6, 5.0, 0.02), V(-15.4, 6.5, 0.02), V(-15.6, 8.5, 0.02), V(-15.8, 9.7, 0.05)]      # branche vers le projecteur A
    A.polytube(pts2, 0.014, 'yellow', sides=6)
    A.box((0.34, 0.1, 0.06), (-13.6, 7.3, 0.04), 'white')                                                # multiprise
    A.build('extension_cord', coll='Static', kind='static', outline=0.008)
    # ligne de flotteurs posee le long de la margelle sud
    A = Acc()
    pts = [V(16.0, 8.8, 0.04), V(13.5, 8.4, 0.04), V(11, 8.45, 0.04), V(8, 8.15, 0.04), V(5, 8.3, 0.04), V(2.5, 8.25, 0.04)]
    A.polytube(pts, 0.012, 'white', sides=4)
    for i in range(20):
        t = i / 19; p = pts[0].lerp(pts[-1], t); A.cyl(0.07, 0.07, 0.13, (p.x, p.y + 0.0, 0.07), 'red' if i % 2 else 'white', rot=(0, PI / 2, 0), seg=8)
    A.build('lane_line_floats', coll='Static', kind='static', outline=0.008)
    # tuyaux : collecteur le long du mur est, vannes de Gary, enroulement de tuyau, bouches de jets
    A = Acc()
    A.tube((13.25, -7.0, 0.13), (13.25, 7.0, 0.13), 0.07, 'teal', seg=10)
    for y in (-6.0, -2.0, 2.0, 6.0):
        A.tube((13.25, y, 0.13), (12.9, y, 0.13), 0.045, 'teal', seg=8); A.cyl(0.075, 0.075, 0.05, (13.1, y, 0.13), 'steel', rot=(0, PI / 2, 0), seg=10)
        A.box((0.12, 0.12, 0.16), (13.25, y, 0.07), 'steel')
    A.tube((13.25, 7.0, 0.13), (13.25, 7.0, 0.5), 0.05, 'teal', seg=8); A.torus(0.16, 0.022, (13.25, 7.0, 0.62), lambda a: 'red', rot=(0, 0, 0), seg=14, rseg=5)
    A.tube((13.25 - 0.16, 7.0, 0.62), (13.25 + 0.16, 7.0, 0.62), 0.012, 'red', seg=4); A.tube((13.25, 7.0 - 0.16, 0.62), (13.25, 7.0 + 0.16, 0.62), 0.012, 'red', seg=4)
    A.box((0.22, 0.012, 0.16), (13.25, 7.0 + 0.16, 0.58), 'cardboard')                                    # etiquette de Gary
    for k in range(3): A.torus(0.34, 0.04, (14.4, 8.5 + 0.0, 0.05 + k * 0.08), lambda a: 'teal', seg=14, rseg=5)
    A.build('pipes_valve', coll='Static', kind='static', bevel=0, outline=OL)
    A = Acc()
    for z in (-6, -2, 2, 6):
        zz = -z
        A.cyl(0.12, 0.12, 0.04, (12.46, zz, -0.6), 'steel', rot=(0, PI / 2, 0), seg=14); A.cyl(0.075, 0.075, 0.16, (12.4, zz, -0.6), 'steel', rot=(0, PI / 2, 0), seg=12)
        A.cyl(0.04, 0.04, 0.02, (12.31, zz, -0.6), 'rubber', rot=(0, PI / 2, 0), seg=8)
    # bondes (grilles) et projecteurs encastres du bassin
    for (x, y, z) in ((7.2, -4.8, -1.2), (-8.0, -5.5, -0.6)):
        A.cyl(0.3, 0.3, 0.03, (x, y, z + 0.015), 'steel', seg=16)
        for k in range(-2, 3): A.box((0.5, 0.045, 0.03), (x, y + k * 0.1, z + 0.035), 'rubber')
    for (x, y, z, ax) in ((-9, -7.47, -0.4, 'N'), (-3, -7.47, -0.75, 'N'), (3, -7.47, -0.95, 'N'), (9, -7.47, -0.8, 'N'), (-9, 7.47, -0.4, 'S'), (-3, 7.47, -0.75, 'S'), (3, 7.47, -0.95, 'S'), (9, 7.47, -0.8, 'S'), (-12.47, -3.5, -0.35, 'W'), (-12.47, 3.5, -0.35, 'W'), (12.47, -3.5, -0.8, 'E'), (12.47, 3.5, -0.8, 'E')):
        rot = (PI / 2, 0, 0) if ax in ('N', 'S') else (0, PI / 2, 0)
        A.cyl(0.14, 0.14, 0.03, (x, y, z), 'steel', rot=rot, seg=10)
        o = 0.012 * (1 if ax in ('N', 'W') else -1)
        pos = (x, y + o if ax in ('N', 'S') else y, z) if ax in ('N', 'S') else (x + o, y, z)
        A.cyl(0.1, 0.1, 0.03, pos, 'glow_cyan', rot=rot, seg=10)
    A.build('pool_fittings', coll='Static', kind='static', bevel=0, outline=0.02)

def building(A, cx, cy, w, d, h, ang, rng, kind, lit=0.4, front_door=False):
    """Immeuble texture : modules de facade de 4 m (mur, fenetre a cadre, bande de balcon), rez-de-chaussee a rideau et porte,
    toit (tuiles ou bitume), gouttiere, cheminee, antenne ; quelques fenetres allumees (emissif)."""
    fac = ['fac_brick', 'fac_plaster', 'fac_block', 'fac_stucco'][kind % 4]
    nz = max(1, int(round(h / 4))); h = nz * 4.0
    ca, sa = math.cos(ang), math.sin(ang)
    def T(lx, ly, lz): return V(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, lz)
    # faces : (normale locale, longueur, origine locale du bord gauche vu de l'exterieur, direction droite locale)
    faces = [((0, -1), w, (-w / 2, -d / 2), (1, 0)), ((1, 0), d, (w / 2, -d / 2), (0, 1)), ((0, 1), w, (w / 2, d / 2), (-1, 0)), ((-1, 0), d, (-w / 2, d / 2), (0, -1))]
    for fi, (n, L, o, r) in enumerate(faces):
        nm = int(math.ceil(L / 4.0 - 1e-6))
        for fl in range(nz):
            for m in range(nm):
                u0 = m * 4.0; u1 = min(L, u0 + 4.0); uf = (u1 - u0) / 4.0
                cell = 'shutter' if (fl == 0 and fi == 0 and m == 0 and front_door) else fac
                p0 = T(o[0] + r[0] * u0, o[1] + r[1] * u0, fl * 4.0); p1 = T(o[0] + r[0] * u1, o[1] + r[1] * u1, fl * 4.0)
                A.quad_uv([p0, p1, V(p1.x, p1.y, fl * 4.0 + 4.0), V(p0.x, p0.y, fl * 4.0 + 4.0)], cell, [(0, 1), (uf, 1), (uf, 0), (0, 0)])
                if uf >= 0.99 and cell != 'shutter' and rng.random() < lit:
                    c = T(o[0] + r[0] * (u0 + 2.0), o[1] + r[1] * (u0 + 2.0), fl * 4.0 + 2.2); nl = T(n[0] * 0.03, n[1] * 0.03, 0) - T(0, 0, 0)
                    t1 = V(r[0] * ca - r[1] * sa, r[0] * sa + r[1] * ca, 0)
                    cc = c + nl
                    A.poly([cc - t1 * 0.62 - V(0, 0, 0.7), cc + t1 * 0.62 - V(0, 0, 0.7), cc + t1 * 0.62 + V(0, 0, 0.7), cc - t1 * 0.62 + V(0, 0, 0.7)], 'glow_win', double=False)
    # toit, parapet (beton), gouttiere, cheminee, antenne
    roof = 'roof_tiles' if kind % 2 else 'roof_tar'
    A.tilequad([T(-w / 2, -d / 2, h), T(w / 2, -d / 2, h), T(w / 2, d / 2, h), T(-w / 2, d / 2, h)], roof, 1.0, 1.0, 0, False)
    for (lx, ly, sx, sy) in ((0, -d / 2, w, 0.25), (0, d / 2, w, 0.25), (-w / 2, 0, 0.25, d), (w / 2, 0, 0.25, d)):
        p = T(lx, ly, h + 0.3); A.box((sx, sy, 0.6), p, 'concrete_b', rot=(0, 0, ang))
    A.box((w + 0.1, 0.18, 0.14), T(0, -d / 2 - 0.12, h - 0.2), 'galv', rot=(0, 0, ang))          # gouttiere
    A.tube(T(w / 2 + 0.05, -d / 2 - 0.1, h - 0.2), T(w / 2 + 0.05, -d / 2 - 0.1, 0.1), 0.06, 'galv', seg=5)  # descente
    if rng.random() < 0.7: A.box((0.9, 0.9, 1.8), T(rng.uniform(-w / 3, w / 3), rng.uniform(-d / 4, d / 4), h + 0.9), 'roof_tiles', rot=(0, 0, ang))
    if rng.random() < 0.6:
        p = T(rng.uniform(-w / 3, w / 3), 0, h + 0.6)
        A.tube(p, p + V(0, 0, 3.4), 0.05, 'pole', seg=4); A.tube(p + V(-0.6, 0, 3.0), p + V(0.6, 0, 3.0), 0.03, 'pole', seg=4); A.tube(p + V(-0.4, 0, 2.5), p + V(0.4, 0, 2.5), 0.03, 'pole', seg=4)

def car(A, loc, yaw, body):
    x, y, z = loc; ca, sa = math.cos(yaw), math.sin(yaw)
    def T(lx, ly, lz): return V(x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + lz)
    r = (0, 0, yaw)
    A.box((4.3, 1.8, 0.7), T(0, 0, 0.62), body, rot=r); A.box((2.3, 1.64, 0.62), T(-0.2, 0, 1.28), 'rubber', rot=r); A.box((2.2, 1.7, 0.08), T(-0.2, 0, 1.62), body, rot=r)
    for sx in (-1.3, 1.3):
        for sy in (-0.9, 0.9): A.cyl(0.33, 0.33, 0.24, T(sx, sy, 0.33), 'rubber', rot=(PI / 2, 0, yaw), seg=8)
    for sy in (-0.6, 0.6): A.box((0.05, 0.3, 0.16), T(2.17, sy, 0.7), 'glow_white', rot=r)

def van(A, loc, yaw):
    """La camionnette de Nigel : fourgon blanc a bande bleue, drap de la tournee sur le flanc."""
    x, y, z = loc; ca, sa = math.cos(yaw), math.sin(yaw)
    def T(lx, ly, lz): return V(x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + lz)
    r = (0, 0, yaw)
    A.box((5.0, 2.0, 1.9), T(0, 0, 1.3), 'white', rot=r); A.box((1.5, 1.96, 1.3), T(3.2, 0, 1.0), 'white', rot=r); A.box((0.1, 1.9, 0.6), T(3.95, 0, 1.4), 'rubber', rot=r)
    A.box((5.02, 2.02, 0.3), T(0, 0, 1.0), 'blue', rot=r)
    for sx in (-1.6, 3.0):
        for sy in (-1.0, 1.0): A.cyl(0.38, 0.38, 0.26, T(sx, sy, 0.38), 'rubber', rot=(PI / 2, 0, yaw), seg=8)
    for sy in (-0.7, 0.7): A.box((0.05, 0.3, 0.18), T(3.98, sy, 0.6), 'glow_white', rot=r)
    return T

def build_backdrop():
    """Hors jeu, tout texture : sols (trottoir, route, parking, gravier, herbe, chemin de terre), haies, immeubles a facades, voitures,
    camionnette de Nigel, chateau d'eau, grue, lampadaires en metal peint ecaille. Le ciel est un dome peint (voir pool.py)."""
    T = Acc(); A = Acc(); rng = random.Random(7)
    def rect(x0, x1, y0, y1, surf, step=3.0, z=-0.02):
        xs = steps(x0, x1, step); ys = steps(y0, y1, step)
        for xa, xb in zip(xs[:-1], xs[1:]):
            for ya, yb in zip(ys[:-1], ys[1:]):
                sf = surf if isinstance(surf, str) else rng.choice(surf)
                T.tilequad([V(xa, ya, z), V(xb, ya, z), V(xb, yb, z), V(xa, yb, z)], sf, 1.0, 1.0, rng.randint(0, 3), rng.random() < .5)
    rect(-70, 70, 11, 13.5, ['cobble', 'concrete_a', 'cobble'], 2.0)
    rect(-70, 70, 13.5, 22, ['asphalt', 'asphalt_b', 'asphalt', 'asphalt_b'], 3.0)
    rect(-70, 70, 22, 60, ['grass', 'grass_b', 'grass_b'], 6.0)
    rect(-70, 70, -70, -11, ['grass', 'grass_b', 'grass_b'], 6.0)
    rect(17.5, 70, -11, 11, ['asphalt_b', 'asphalt'], 3.0)                        # parking de l'est
    rect(-70, -22.5, -11, 11, ['grass_b', 'grass'], 6.0)
    for (x0, x1, y0, y1) in ((-170, -70, -170, 170), (70, 170, -170, 170), (-70, 70, -170, -70), (-70, 70, 60, 170)): rect(x0, x1, y0, y1, ['grass', 'grass_b'], 20.0)
    rect(-22.5, -17.5, -11, -3.6, 'concrete_dark', 3.0); rect(-22.5, -17.5, 3.6, 11, 'concrete_dark', 3.0)
    # chemin de terre qui serpente dans l'herbe, du coin nord-ouest vers l'horizon
    pts = [(-19, -12), (-26, -17), (-32, -25), (-44, -31), (-58, -34), (-80, -45)]
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        dx, dy = xb - xa, yb - ya; L = math.hypot(dx, dy); nx, ny = -dy / L * 1.2, dx / L * 1.2
        T.tilequad([V(xa - nx, ya - ny, 0.0), V(xb - nx, yb - ny, 0.0), V(xb + nx, yb + ny, 0.0), V(xa + nx, ya + ny, 0.0)], 'dirt', 1.0, 1.0, 0, False)
    T.build('ground_outer', coll='Terrain', kind='static', smooth=False)
    # bordure, ligne mediane pointillee, passage pieton, places de parking
    A.box((140, 0.25, 0.14), (0, 13.5, 0.0), 'concrete_a')
    for x in range(-68, 70, 6): A.box((2.6, 0.16, 0.012), (x, 17.5, 0.004), 'white')
    for k in range(7): A.box((0.5, 5.0, 0.012), (-30 + k * 0.9, 17.5, 0.004), 'white')
    for k in range(8): A.box((0.12, 5.0, 0.012), (20 + k * 3.0, 6.0, 0.004), 'white'); A.box((0.12, 5.0, 0.012), (20 + k * 3.0, -6.0, 0.004), 'white')
    for (x, y, rx, ry) in ((-14, 15.2, 3.2, 1.2), (6, 19.6, 4.0, 1.4), (24, 15.0, 3.0, 1.1), (-34, 19.0, 3.4, 1.2)):
        n = 18; A.poly([V(x + rx * math.cos(2 * PI * i / n) * (1 + 0.08 * math.sin(5 * i)), y + ry * math.sin(2 * PI * i / n), 0.004) for i in range(n)], 'puddle')
    # haies sur le bord de la route, derriere le trottoir et le long du parking
    for x in range(-66, 70, 3):
        if abs(x) < 8: continue
        A.box((3.0, 1.1, 1.3), (x, 22.6, 0.65), 'hedge')
    for y in range(-34, 36, 3): A.box((1.1, 3.0, 1.2), (-31, y, 0.6), 'hedge')
    # voitures et camionnette de Nigel au parking de l'est
    car(A, V(25.0, 3.4, 0.0), 1.57, 'blue'); car(A, V(31.0, -3.5, 0.0), -1.57, 'white'); car(A, V(37.0, 3.2, 0.0), 1.57, 'teal'); car(A, V(-8.0, 19.4, 0.0), 0.0, 'white')
    van(A, V(28.0, -9.5, 0.0), 0.2)
    # immeubles : rangee mitoyenne de l'autre cote de la route, deux rangees au nord, puis une couronne basse a l'est
    kind = 0
    for i, x in enumerate(range(-48, 52, 9)):
        building(A, x, 31.0, 8.0, 9.0, [8, 12, 8, 12, 12][i % 5], 0.0, rng, i, lit=0.5, front_door=True); kind += 1
    for i, x in enumerate(range(-50, 54, 11)):
        building(A, x, -34.0, 9.0, 8.0, [8, 12, 16, 8][i % 4], PI, rng, i + 1, lit=0.45)
    for i, x in enumerate(range(-46, 56, 16)):
        building(A, x, -52.0, 12.0, 10.0, [16, 20, 12][i % 3], PI, rng, i + 2, lit=0.4)
    for i in range(26):
        ang = 2 * PI * i / 26 + rng.uniform(-0.04, 0.04); r = rng.uniform(100, 132)
        x, y = r * math.cos(ang), r * math.sin(ang)
        if abs(y) < 62 and abs(x) < 60: continue
        east = math.cos(ang) > 0.55
        h = rng.choice([4, 8]) if east else rng.choice([8, 12, 16, 20])
        building(A, x, y, rng.uniform(9, 14), rng.uniform(8, 11), h, ang - PI / 2, rng, i, lit=0.4)
    # chateau d'eau (nord-ouest) et grue de chantier (nord-est)
    wx, wy = -62.0, -78.0
    for sx in (-3, 3):
        for sy in (-3, 3): A.tube((wx + sx, wy + sy, 0), (wx + sx * 0.7, wy + sy * 0.7, 22), 0.4, 'pole', seg=6)
    A.cyl(6.2, 6.2, 8.0, (wx, wy, 26), 'tank', seg=14); A.cone(6.4, 3.5, (wx, wy, 31.7), 'tank', seg=14, r2=0.3); A.cyl(6.4, 6.4, 0.5, (wx, wy, 22), 'pole', seg=14)
    for k in range(4): A.tube((wx + 4 * math.cos(k * PI / 2), wy + 4 * math.sin(k * PI / 2), 22.2), (wx + 6.2 * math.cos(k * PI / 2), wy + 6.2 * math.sin(k * PI / 2), 26), 0.1, 'pole', seg=4)
    cx, cy = 58.0, -82.0
    A.tube((cx, cy, 0), (cx, cy, 44), 0.8, 'yellow', seg=6)
    A.tube((cx - 22, cy, 44), (cx + 14, cy, 44), 0.5, 'yellow', seg=6); A.tube((cx, cy, 44), (cx, cy, 50), 0.4, 'yellow', seg=6)
    A.tube((cx, cy, 50), (cx - 22, cy, 44.2), 0.12, 'pole', seg=4); A.tube((cx, cy, 50), (cx + 14, cy, 44.2), 0.12, 'pole', seg=4)
    for k in range(8): A.tube((cx - 0.6, cy, 4 + k * 5), (cx + 0.6, cy, 7 + k * 5), 0.1, 'pole', seg=4)
    A.box((3, 3, 3), (cx + 13, cy, 42), 'galv'); A.tube((cx - 18, cy, 44), (cx - 18, cy, 36), 0.08, 'pole', seg=4); A.box((2.4, 2.4, 1.6), (cx - 18, cy, 35.2), 'cardboard')
    A.sphere(0.5, (cx, cy, 50.5), 'glow_red', seg=6, rings=4)
    # lampadaires de la rue (metal peint ecaille), tetes chaudes
    for x in (-40, -22, -4, 14, 32, 50):
        A.tube((x, 14.6, 0), (x, 14.6, 7.0), 0.1, 'pole', seg=6); A.tube((x, 14.6, 7.0), (x + 0.0, 13.1, 7.5), 0.07, 'pole', seg=5)
        A.box((0.8, 0.45, 0.16), (x, 12.9, 7.5), 'pole'); A.box((0.7, 0.36, 0.05), (x, 12.9, 7.4), 'glow_warm')
    for x in (-50, -30, 30, 50):
        A.tube((x, -26, 0), (x, -26, 7.0), 0.1, 'pole', seg=6); A.box((0.8, 0.45, 0.16), (x, -26.6, 7.2), 'pole'); A.box((0.7, 0.36, 0.05), (x, -26.6, 7.1), 'glow_warm')
    A.build('skyline', coll='Static', kind='static', smooth=False)

def build_leaves_and_decals():
    """Feuilles mortes, fissures et taches : decalques minces poses sur le sol (0 appel de dessin en plus dans le jeu)."""
    D = Acc(); rng = random.Random(21)
    def flat(name, x, y, z, w, h, rot):
        up = (math.cos(rot), math.sin(rot), 0); D.decal(name, (x, y, z), w, h, (0, 0, 1), up=up, off=0.0)
    for i in range(34):                 # feuilles : surtout dans les coins, devant les buses et au pied des marches
        k = rng.random()
        if k < 0.4: x, y = rng.choice((-12, 12)) + rng.uniform(-0.6, 0.6) * -1 if False else rng.choice((-1, 1)) * rng.uniform(10.3, 12.2), rng.choice((-1, 1)) * rng.uniform(6.2, 7.3)
        elif k < 0.7: x, y = rng.uniform(-12, 12), rng.choice((-1, 1)) * rng.uniform(6.6, 7.4)
        else: x, y = rng.uniform(-12, 12), rng.uniform(-7, 7)
        flat(rng.choice(('leaf_a', 'leaf_b', 'leaf_c')), x, y, floor_h(x) + 0.006, 0.22, 0.22, rng.uniform(0, 6.28))
    for i in range(6):
        x, y = rng.uniform(-12, 12), rng.uniform(-6.5, 6.5)
        flat(rng.choice(('stain_a', 'stain_b')), x, y, floor_h(x) + 0.005, rng.uniform(0.9, 1.7), rng.uniform(0.7, 1.4), rng.uniform(0, 6.28))
    for i in range(7):
        x, y = rng.uniform(-16.5, 16.5), rng.choice((-1, 1)) * rng.uniform(8.0, 10.6)
        flat(rng.choice(('crack_a', 'crack_b')), x, y, 0.004, 1.2, 1.2, rng.uniform(0, 6.28))
    for x, y in ((-5.5, -7.8), (11, 7.9), (-12.4, 5.5), (6.5, -7.9)):       # feuilles sur la margelle et la plage
        flat('leaf_a', x, y, 0.06, 0.2, 0.2, rng.uniform(0, 6.28))
    # profondeurs peintes sur la margelle : 2 FT cote petit bain, 4 FT cote grand bain (se lisent depuis le bassin)
    D.build('floor_decals', coll='Decals', kind='static')

BZ = 7.5
def floor_h(x):
    if x < -12.5 or x > 12.5: return 0.0
    if x <= -5: return -0.6
    if x < 3: return -0.6 - 0.6 * (x + 5) / 8
    return -1.2

def build_bunting():
    A = Acc()
    bunting(A, V(-18.0, -3.5, 3.0), V(-14.0, -11.0, 2.1), 0.7, 16)
    bunting(A, V(-11.0, -11.9, 2.4), V(11.0, -11.9, 2.4), 0.9, 40)
    bunting(A, V(-3.4, -8.9, 3.1), V(2.0, -11.0, 2.2), 0.4, 12)
    A.build('bunting', coll='Static', kind='static', outline=0.0)
    B = Acc()
    bulbs(B, V(-11.0, -11.8, 2.9), V(11.0, -11.8, 2.9), 0.7, 22)
    bulbs(B, V(-22.4, -3.6, 3.2), V(-22.4, 3.6, 3.2), 0.3, 8)
    bulbs(B, V(-17.0, -10.7, 2.35), V(17.0, -10.7, 2.35), 0.9, 34)
    bulbs(B, V(-17.0, 10.7, 2.35), V(5.0, 10.7, 2.35), 0.6, 14)
    B.build('bulb_string', coll='Static', kind='static', outline=0.0)


def shower(loc, yaw):
    """Douche de plage obligatoire (fermee) : mat inox, pomme, bouton, plaque de sol."""
    A = Acc(); A.box((0.7, 0.7, 0.03), (0, 0, 0.015), 'concrete_b')
    A.tube((0, 0, 0.03), (0, 0, 2.3), 0.04, 'steel', seg=8); A.tube((0, 0, 2.3), (0.3, 0, 2.3), 0.03, 'steel', seg=6)
    A.cyl(0.13, 0.05, 0.1, (0.3, 0, 2.24), 'steel', seg=10); A.cyl(0.05, 0.05, 0.05, (0.04, -0.05, 1.3), 'red', rot=(PI / 2, 0, 0), seg=8)
    A.box((0.3, 0.02, 0.2), (0, -0.08, 1.7), 'cardboard')                    # carton « HS » colle par Gary
    return A.build('beach_shower', loc=loc, yaw=yaw, coll='Static', kind='static', bevel=0, outline=OL)

def bench(loc, yaw):
    A = Acc(); A.box((1.8, 0.4, 0.06), (0, 0, 0.45), 'wood'); A.box((1.8, 0.06, 0.4), (0, 0.18, 0.7), 'wood')
    for sx in (-1, 1): A.box((0.06, 0.4, 0.45), (sx * 0.8, 0, 0.225), 'steel')
    return A.build('bench', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=25, collider='box', bevel=0, outline=OL)

def tarp_pile(loc, yaw):
    """Chaises de piscine empilees sous une bache rayee (le mobilier de l'ete, range pour l'hiver)."""
    A = Acc(); rng = random.Random(3)
    A.box((1.3, 0.9, 0.7), (0, 0, 0.35), 'fabric', rot=(0, 0, 0.1)); A.box((1.0, 0.7, 0.5), (0.1, 0, 0.9), 'fabric_red', rot=(0, 0, -0.2))
    A.sphere((0.4, 0.3, 0.2), (-0.3, 0.1, 1.2), 'fabric', seg=8, rings=5)
    for sx in (-0.5, 0.5): A.tube((sx, -0.5, 0.05), (sx, 0.5, 0.05), 0.012, 'white', seg=4)
    A.tube((-0.7, -0.45, 0.6), (0.7, -0.45, 0.2), 0.012, 'white', seg=4)
    return A.build('tarp_pile', loc=loc, yaw=yaw, coll='Static', kind='static', bevel=0.02, outline=OL, bseg=1)

def build_puddle_and_waterline():
    """« Videe » lisible : flaque miroir de 2,5 m sur la bonde (rugosite 0,05) et trace de l'ancien niveau d'eau (8 cm, #4F6B5A, 15 %)."""
    P = Acc()
    cx, cy, z0 = 7.2, -4.8, -1.2 + 0.006
    n = 28; pts = [V(cx + 1.3 * math.cos(2 * PI * i / n) * (1 + 0.1 * math.sin(3 * i)), cy + 0.95 * math.sin(2 * PI * i / n) * (1 + 0.1 * math.cos(2 * i)), z0) for i in range(n)]
    f = P.poly(pts, 'puddle');
    P.build('puddle_bonde', coll='Terrain', kind='static', smooth=True)
    W = Acc(); z1, z2 = -0.42, -0.50; e = 0.006
    xs_ = [-12.5 + i for i in range(26)]
    for xa, xb in zip(xs_[:-1], xs_[1:]):
        W.quad_uv([V(xb, -7.5 + e, z1 - 0.0), V(xa, -7.5 + e, z1), V(xa, -7.5 + e, z2), V(xb, -7.5 + e, z2)][::-1], 'waterline', [(1, 0), (0, 0), (0, 1), (1, 1)][::-1])
        W.quad_uv([V(xa, 7.5 - e, z1), V(xb, 7.5 - e, z1), V(xb, 7.5 - e, z2), V(xa, 7.5 - e, z2)][::-1], 'waterline', [(0, 0), (1, 0), (1, 1), (0, 1)][::-1])
    ys_ = [-7.5 + i for i in range(16)]
    for ya, yb in zip(ys_[:-1], ys_[1:]):
        W.quad_uv([V(-12.5 + e, ya, z1), V(-12.5 + e, yb, z1), V(-12.5 + e, yb, z2), V(-12.5 + e, ya, z2)][::-1], 'waterline', [(0, 0), (1, 0), (1, 1), (0, 1)][::-1])
        W.quad_uv([V(12.5 - e, yb, z1), V(12.5 - e, ya, z1), V(12.5 - e, ya, z2), V(12.5 - e, yb, z2)][::-1], 'waterline', [(0, 0), (1, 0), (1, 1), (0, 1)][::-1])
    W.build('waterline', coll='Decals', kind='static')

def build_tower():
    """Plongeoir de 5 m cote grand bain, avec le drap de Nigel (3 m x 1 m) tendu sur le garde-corps ouest : lisible a 128 px de large."""
    A = Acc(); x0, y0 = 15.4, -5.6
    A.box((2.4, 2.0, 0.35), (x0, y0, 0.175), 'concrete_b')
    for sx in (-0.6, 0.6):
        for sy in (-1.2, 1.2): A.tube((x0 + sx, y0 + sy, 0.3), (x0 + sx, y0 + sy, 5.0), 0.07, 'galv', seg=6)
    for z in (1.6, 3.0, 4.3):
        for sx in (-0.6, 0.6): A.tube((x0 + sx, y0 - 1.2, z), (x0 + sx, y0 + 1.2, z), 0.035, 'galv', seg=5)
        for sy in (-1.2, 1.2): A.tube((x0 - 0.6, y0 + sy, z), (x0 + 0.6, y0 + sy, z), 0.035, 'galv', seg=5)
    A.tube((x0 + 0.6, y0 - 1.2, 0.3), (x0 + 0.6, y0 + 1.2, 3.0), 0.03, 'galv', seg=5); A.tube((x0 + 0.6, y0 + 1.2, 3.0), (x0 + 0.6, y0 - 1.2, 5.0), 0.03, 'galv', seg=5)
    A.box((1.8, 3.2, 0.14), (x0 - 0.1, y0, 5.07), 'blue'); A.box((1.5, 2.9, 0.02), (x0 - 0.1, y0, 5.15), 'rubber')
    for sy in (-1.55, 1.55):
        A.tube((x0 - 0.95, y0 + sy, 5.14), (x0 - 0.95, y0 + sy, 6.35), 0.035, 'galv', seg=5); A.tube((x0 + 0.75, y0 + sy, 5.14), (x0 + 0.75, y0 + sy, 6.0), 0.03, 'galv', seg=5)
    A.tube((x0 - 0.95, y0 - 1.55, 6.35), (x0 - 0.95, y0 + 1.55, 6.35), 0.035, 'galv', seg=5)
    A.tube((x0 + 0.75, y0 - 1.55, 6.0), (x0 + 0.75, y0 + 1.55, 6.0), 0.03, 'galv', seg=5)
    for i in range(7): A.tube((x0 + 0.7, y0 - 1.0, 0.35 + i * 0.7), (x0 + 0.7, y0 - 0.3, 0.35 + i * 0.7), 0.02, 'galv', seg=4)
    A.build('tower5m', coll='Static', kind='static', bevel=0, outline=OL)
    B = Acc(); B.decal('banner_nigel', (x0 - 0.97, y0, 5.8), 3.0, 1.0, (-1, 0, 0), up=(0, 0, 1), off=0.0, double=True)
    B.build('banner_nigel', coll='Decals', kind='static')

def build_all():
    build_stands(); build_fence(); build_snack(); build_dressing(); build_backdrop(); build_leaves_and_decals(); build_bunting(); build_puddle_and_waterline(); build_tower()
