"""Accessoires : mobilier de plateau (table des juges, trophee, chariot de ballons, distributeur, caisses, panneau, boitier de gradins, sono, stand de merch, cabine de Nigel). Lot H.
"""
from gym3_props_base import *
from gym3_props_chaises import chair_geom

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

def wetfloor(loc, yaw):
    """Panneau jaune 'attention sol glissant' pose a l'endroit ou il n'y a pas d'eau."""
    A = Acc()
    for sy in (-1, 1):
        A.box((0.02, 0.32, 0.62), (sy * 0.0 + (0.12 * sy), 0, 0.31), 'yellow', rot=(0, -0.26 * sy, 0))
    A.box((0.34, 0.012, 0.012), (0, 0, 0.62), 'yellow')
    A.cyl(0.015, 0.015, 0.32, (0, 0, 0.64), 'steel', rot=(PI / 2, 0, 0), seg=5)
    o = A.build('wetfloor', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=1.5, collider='box', outline=0.01, bseg=1)
    return o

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
