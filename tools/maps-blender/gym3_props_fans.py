"""Accessoires : fans en carton sur les gradins et personnages immobiles (Nigel). Lot B (fans).
"""
from gym3_props_base import *

def build_fans(parent, rng_seed=14):
    """Fans en carton (14 plus grands aux places des anciens fans, 30 autres), 6 poses pastel a contour d'encre, pancarte BROSKY #1. Sur les 5 rangs des gradins."""
    C = Acc(); rng = random.Random(rng_seed)
    D = 0.9; H = 0.45
    def seat(i, x):
        zf = -10.6 - D * i; top = H * (i + 1); return x, -(zf - D + 0.28), top + 0.445
    slots = []
    for i in range(5):
        for j in range(-8, 9): slots.append((i, j * 1.45 + rng.uniform(-0.25, 0.25)))
    rng.shuffle(slots)
    real_pick = [(0, -6.4), (1, -4.2), (1, -1.1), (2, -8.0), (2, 2.4), (2, 5.6), (3, -2.3), (3, 0.9), (3, 7.7), (4, -5.1), (4, -0.2), (4, 3.3), (0, 4.6), (1, 8.4)]
    cuts = ['cut_a', 'cut_b', 'cut_c', 'cut_d', 'cut_e', 'cut_f']; used = []
    for k, (i, x) in enumerate(real_pick):       # les anciens 14 fans 3D en blocs sont remplaces par des cartons un peu plus grands (6 poses, pastel, contour d'encre)
        sx, sy, sz = seat(i, x); s_ = rng.uniform(1.12, 1.3)
        C.tube((sx, sy + 0.05, sz - 0.1), (sx, sy + 0.05, sz + 0.3), 0.012, 'wood', seg=4)
        C.decal(cuts[(k * 5 + 1) % 6], (sx, sy - 0.03, sz + 0.62 * s_), 0.95 * s_, 1.46 * s_, (0, -1, 0), up=(0, 0, 1), off=0.01)
    for (i, x) in slots:                  # fans en carton : silhouettes arrondies a contour d'encre (decalque a alpha, double face), bras leves, pancartes ; tailles variees
        if abs(x) > 13.5: continue
        if any(i == ui and abs(x - ux) < 1.3 for ui, ux in used + real_pick): continue
        used.append((i, x))
        if len(used) > 30: break
        sx, sy, sz = seat(i, x); z0 = sz; s_ = rng.uniform(0.95, 1.15)
        C.tube((sx, sy + 0.05, z0 - 0.1), (sx, sy + 0.05, z0 + 0.3), 0.012, 'wood', seg=4)
        C.decal(cuts[len(used) % 6], (sx, sy - 0.03, z0 + 0.62 * s_), 0.95 * s_, 1.46 * s_, (0, -1, 0), up=(0, 0, 1), off=0.01)
    # pancarte BROSKY #1
    sx, sy, sz = seat(2, -3.2)
    C.tube((sx, sy, sz + 0.1), (sx, sy, sz + 1.55), 0.02, 'wood', seg=5); C.decal('fansign_brosky', (sx, sy - 0.02, sz + 1.5), 0.62, 0.4, (0, -1, 0), up=(0, 0, 1))
    c = C.build('fans_cardboard', coll='Static', kind='static', outline=0.014, parent=parent)
    return c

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
