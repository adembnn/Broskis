"""Gymnase v3 : le ring (16 m, tablier a +1,13 m) : structure, poteaux, cordes. Lot C (ring).
"""
from gym3_common import *
from gym3_props_base import *

# ================================================================== le ring (16 m, tablier a +1,13 m) : structure, poteaux, cordes
def wobble(a, k=1.0):
    return k * (0.06 * math.sin(3 * a + 1.3) + 0.04 * math.sin(7 * a + 0.4) + 0.03 * math.sin(11 * a))

def build_ring():
    A = Acc(); rng = random.Random(3)
    for xa in range(-8, 8, 2):                                              # toile unie #E6DFCC, tuiles de 2 m (motif de la case etale sur 2 m)
        for ya in range(-8, 8, 2):
            A.tilequad([V(xa, ya, RING_Y), V(xa + 2, ya, RING_Y), V(xa + 2, ya + 2, RING_Y), V(xa, ya + 2, RING_Y)], 'canvas', 0.5, 0.5, 0, False)
    for side in range(4):                                                    # bordure marine
        ang = side * math.pi / 2; c, s = math.cos(ang), math.sin(ang)
        def Rr(u, v): return V(u * c - v * s, u * s + v * c, RING_Y + 0.004)
        for ua in range(-8, 8):
            A.tilequad([Rr(ua, 7.45), Rr(ua + 1, 7.45), Rr(ua + 1, 8.0), Rr(ua, 8.0)], 'navy', 1, 0.55, 0, False)
    # etoile peinte a la main : bord irregulier (chaque arete a un point milieu decale), cercle d'epaisseur variable
    pts = []
    for i in range(10):
        r = 4.7 if i % 2 == 0 else 2.0; a = math.pi / 2 + i * math.pi / 5; pts.append((r * math.cos(a), r * math.sin(a)))
    poly = []
    for i in range(10):
        p0 = pts[i]; p1 = pts[(i + 1) % 10]; poly.append(p0)
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(dx, dy)
        j = 0.09 * math.sin(i * 2.7 + 0.5)
        poly.append((m[0] - dy / ln * j, m[1] + dx / ln * j))
    for i in range(len(poly)):
        p0 = poly[i]; p1 = poly[(i + 1) % len(poly)]
        A.poly([V(0, 0, RING_Y + 0.006), V(p0[0], p0[1], RING_Y + 0.006), V(p1[0], p1[1], RING_Y + 0.006)], 'navy')
    for i in range(48):
        a0 = 2 * math.pi * i / 48; a1 = 2 * math.pi * (i + 1) / 48
        ri0 = 5.2 + wobble(a0) * 1.3; ro0 = ri0 + 0.28 + 0.05 * math.sin(5 * a0); ri1 = 5.2 + wobble(a1) * 1.3; ro1 = ri1 + 0.28 + 0.05 * math.sin(5 * a1)
        A.poly([V(ri0 * math.cos(a0), ri0 * math.sin(a0), RING_Y + 0.006), V(ro0 * math.cos(a0), ro0 * math.sin(a0), RING_Y + 0.006),
                V(ro1 * math.cos(a1), ro1 * math.sin(a1), RING_Y + 0.006), V(ri1 * math.cos(a1), ri1 * math.sin(a1), RING_Y + 0.006)], 'navy')
    for (x, y, sz, a) in ((-3.2, -2.5, 1.9, 0.4), (3.6, 3.0, 1.7, 2.0), (1.0, -5.9, 1.6, 1.0), (-5.6, 4.4, 1.8, 3.1)):      # traces d'usure peintes
        A.decal('scuff_%s' % 'abcd'[int(abs(x * 3 + y)) % 4], (x, y, RING_Y + 0.009), sz, sz, (0, 0, 1), up=(math.cos(a), math.sin(a), 0), off=0.0)
    for (cx, cy, sx, sy) in ((0, 8.1, 16.4, 0.36), (0, -8.1, 16.4, 0.36), (8.1, 0, 0.36, 16.4), (-8.1, 0, 0.36, 16.4)):      # rebord rembourre
        A.box((sx, sy, 0.24), (cx, cy, RING_Y - 0.06), 'navy')
    sk = {'N': (V(-8, 8, 0), V(8, 8, 0), (0, 1)), 'S': (V(8, -8, 0), V(-8, -8, 0), (0, -1)), 'E': (V(8, 8, 0), V(8, -8, 0), (1, 0)), 'W': (V(-8, -8, 0), V(-8, 8, 0), (-1, 0))}
    for k, (p, q, nrm) in sk.items():
        vrun(A, Vector((p.x, p.y, 0)), Vector((q.x, q.y, 0)), 0.0, RING_Y - 0.1, 'navy', nrm, vstep=1.2)
        d = (q - p).normalized()
        for off in (-3.3, 3.3):
            c = (p + q) / 2 + d * off; c = V(c.x + nrm[0] * 0.004, c.y + nrm[1] * 0.004, 0.52)
            A.decal('sign_skirt', c, 4.4, 0.96, (nrm[0], nrm[1], 0), up=(0, 0, 1), off=0.01)
    for k, (px, py, ang) in enumerate(((-9.3, -7.4, 0.15), (-9.5, -7.2, -0.1), (-9.2, -7.3, 0.3))):      # palettes volees au garage voisin, sous le ring
        z0 = 0.12 + k * 0.22
        A.box((1.4, 1.0, 0.2), (px, py, z0), 'wood', rot=(0, 0, ang))
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # marches d'acier aux quatre coins : 2 marches de 0,56 m
        xc = sx * 8.0; yc = sy * 6.2
        A.box((0.7, 1.4, RING_Y), (xc + sx * 0.35, yc, RING_Y / 2), 'steel'); A.box((0.7, 1.3, 0.1), (xc + sx * 0.35, yc, RING_Y), 'rubber')
        A.box((0.7, 1.4, 0.56), (xc + sx * 1.05, yc, 0.28), 'steel'); A.box((0.7, 1.3, 0.1), (xc + sx * 1.05, yc, 0.56), 'rubber')
        for yy in (-0.7, 0.7): A.tube((xc + sx * 1.4, yc + yy, 0.56), (xc + sx * 1.4, yc + yy, 1.2), 0.05, 'steel', seg=6); A.tube((xc + sx * 1.4, yc + yy, 1.2), (xc + sx * 0.1, yc + yy, 1.8), 0.05, 'steel', seg=6)
    ring = A.build('ring_structure', coll='Ring', kind='static', mass=0, collider='box', outline=0.035, bevel=0.05)
    P = Acc()
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # poteaux r = 0,18 (collision), gros coussins, lampe de coin
        px, py = sx * 7.7, sy * 7.7
        P.cyl(0.18, 0.18, 1.5, (px, py, RING_Y + 0.75), 'steel', seg=14); P.cyl(0.28, 0.28, 0.2, (px, py, RING_Y + 0.1), 'navy', seg=14)
        for hz in (0.42, 0.78, 1.12):
            P.box((0.26, 0.6, 0.34), (px - sx * 0.16, py, RING_Y + hz), 'navy'); P.box((0.6, 0.26, 0.34), (px, py - sy * 0.16, RING_Y + hz), 'navy')
        P.cyl(0.26, 0.24, 0.12, (px, py, RING_Y + 1.54), 'yellow', seg=14); P.sphere((0.14, 0.14, 0.09), (px, py, RING_Y + 1.64), 'glow_white', seg=8, rings=4)
    # accessoires trapus aux coins (au-dela de 8 m du centre) : tabouret et seau du soigneur, glaciere et bouteilles
    P.box((0.6, 0.6, 0.55), (6.5, 6.4, RING_Y + 0.28), 'wood'); P.cyl(0.27, 0.22, 0.46, (7.05, 5.6, RING_Y + 0.23), 'yellow', seg=10)
    P.sphere((0.18, 0.14, 0.1), (7.05, 5.6, RING_Y + 0.5), 'cream', seg=7, rings=5); P.box((0.62, 0.06, 0.5), (7.7, 4.4, RING_Y + 0.85), 'cream', rot=(0, 0, 0.1))
    P.box((0.95, 0.6, 0.55), (-6.2, -6.4, RING_Y + 0.28), 'navy'); P.box((0.99, 0.64, 0.1), (-6.2, -6.4, RING_Y + 0.6), 'cream')
    for k, dx in enumerate((-0.25, 0.0, 0.25)): P.cyl(0.09, 0.09, 0.4, (-5.5 + dx * 0.4, -5.7 + dx, RING_Y + 0.2), 'cream', seg=8)
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # ballons de fete noues aux poteaux
        for k, cn in enumerate(('yellow', 'green', 'cream')):
            bx, by = sx * 7.7 + (k - 1) * 0.35 * sx, sy * 7.7 + (k - 1) * 0.3; bz = RING_Y + 2.2 + 0.4 * (k % 2)
            P.sphere(0.3, (bx, by, bz), cn, seg=14, rings=9); P.tube((bx, by, bz - 0.28), (sx * 7.7, sy * 7.7, RING_Y + 1.6), 0.012, 'cream', seg=3)
    posts = P.build('ring_posts', coll='Ring', kind='static', mass=0, collider='cylinder', outline=0.035)
    R = Acc()
    for hz in (0.42, 0.78, 1.12):                                          # cordes epaisses enveloppees de bande de toile marine
        z = RING_Y + hz
        for (a, b) in (((-7.7, 7.7), (7.7, 7.7)), ((7.7, 7.7), (7.7, -7.7)), ((7.7, -7.7), (-7.7, -7.7)), ((-7.7, -7.7), (-7.7, 7.7))):
            pts = [V(a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4, z - 0.05 * 4 * (i / 4) * (1 - i / 4)) for i in range(5)]
            R.polytube(pts, 0.066, 'steel', sides=5)
            d = (pts[-1] - pts[0]).normalized()
            for k in range(1, 4):
                p = pts[0].lerp(pts[-1], k / 4); p.z = z - 0.05 * 4 * (k / 4) * (1 - k / 4); R.tube(p - d * 0.16, p + d * 0.16, 0.095, 'navy', seg=5)
    ropes = R.build('ring_ropes', coll='Ring', kind='static', mass=0, collider='elastic', outline=0.02)
    return ring, posts, ropes
