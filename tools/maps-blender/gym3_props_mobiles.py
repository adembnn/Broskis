"""Accessoires : objets mobiles (echelle de Gary, cireuse, paniers de basket, bascule, tremplin). Lot I.
"""
from gym3_props_base import *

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
