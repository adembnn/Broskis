"""Gymnase v3 : murs en panneaux (< 7 m, s'estompent), colonnes, tapis muraux, fenetres hautes, portes de secours. Lot E (murs).
"""
from gym3_common import *
from gym3_props_base import *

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
