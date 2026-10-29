"""Accessoires : chaises pliantes (geometrie commune, chaise seule, rangee liee) et chariot a chaises. Lot G.
"""
from gym3_props_base import *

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
