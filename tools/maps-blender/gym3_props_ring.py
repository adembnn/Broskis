"""Accessoires : gradins telescopiques (mobile) au nord du ring. Les fans sont dans gym3_props_fans.py. Lot B (bloc gradins).
"""
from gym3_props_base import *

# ================================================================== gradins (mobile), fans
def build_bleachers(name='bleachers'):
    """Gradins telescopiques au nord : 5 rangs de 0,45 m, de z = -10,6 a -15,1, garde-corps. Un seul corps move_ (les cartons sont les enfants de ce corps).
    Chaque rang : caisson d'acier, contremarche verte + bande marine posees sans recouvrement (aucune face coplanaire a moins de 12 mm), dessus fait de 3 vraies planches de bois
    (boites separees par un joint de 2 cm : les lignes sombres sont des joints reguliers et alignes sur toute la longueur, plus de tuiles de 1 m aux joints decales),
    banc posé sur des pieds qui s'enfoncent dans les planches (contact reel). Retourne l'objet."""
    A = Acc(); X0, X1 = -16.0, 16.0; L = X1 - X0; cx = 0.0
    rows = 5; D = 0.9; H = 0.45; G = 0.02; PT = 0.05                     # profondeur, hauteur d'un rang, joint entre planches, epaisseur des planches
    PW = (D - 4 * G) / 3                                                 # largeur d'une planche : 3 planches, 4 joints (bord compris)
    for i in range(rows):
        zf = -10.6 - D * i; top = H * (i + 1)
        yf = -zf                                                         # bord avant du rang (repere Blender : y = -z du jeu)
        base_top = top - PT + 0.005                                      # le caisson finit 5 mm sous le dessus des planches : les planches entrent de 5 mm (contact)
        A.box((L, D, base_top), (cx, yf + D / 2, base_top / 2), 'steel')
        A.box((L + 0.06, 0.04, H - 0.14), (cx, yf - 0.01, top - 0.14 - (H - 0.14) / 2), 'green')            # contremarche : sous la bande marine, sans la recouvrir
        A.box((L + 0.06, 0.05, 0.14), (cx, yf - 0.015, top - 0.07), 'navy')                                # bande marine du haut
        for k in range(3):                                                # dessus : 3 planches pleines sur toute la longueur
            yc = yf + G + PW / 2 + k * (PW + G)
            A.box((L - 0.04, PW, PT), (cx, yc, top - PT / 2), 'wood')
        # banc : planche posee sur le dessus, a l'arriere ; pieds de 2 cm dans les planches
        A.box((L - 0.2, 0.34, 0.1), (cx, yf + D - 0.28, top + 0.4), 'wood')
        for xx in range(-15, 16, 5):
            A.box((0.05, 0.05, 0.42), (xx, yf + D - 0.28, top + 0.19), 'steel')
    # garde-corps : montants et lisses en BOITES de 7 cm (les tubes a 6 pans et leur coque d'encre donnaient des pointes noires aux jonctions)
    for sx in (X0, X1):
        A.box((0.14, rows * D + 0.15, 0.06), (sx, -(-10.6 - D * rows / 2), 1.72), 'steel')      # 14 cm : ses faces ne tombent plus a 0,2 mm des facettes des montants
        for i in range(rows):
            zf = -10.6 - D * i; A.box((0.07, 0.07, 1.0), (sx, -(zf - 0.1), H * (i + 1) + 0.49), 'steel')
    A.box((L, 0.07, 0.07), (0.0, 15.05, 2.25 + 0.95), 'steel')
    for xx in range(-16, 17, 4): A.box((0.07, 0.07, 0.96), (xx, 15.05, 2.25 + 0.47), 'steel')
    ob = A.build(name, loc=(0, 0, 0), coll='Move', kind='move', mass=9000, collider='box', outline=0.0)
    return ob
