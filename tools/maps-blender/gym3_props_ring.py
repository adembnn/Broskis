"""Accessoires : gradins telescopiques (mobile) au nord du ring. Les fans sont dans gym3_props_fans.py. Lot B (bloc gradins).
"""
from gym3_props_base import *

# ================================================================== gradins (mobile), fans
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
                       'wood', min(1.0, X1 - xa), D, 0, False)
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
