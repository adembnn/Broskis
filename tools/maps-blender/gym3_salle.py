"""Gymnase v3 : la salle (terrain et decalques au sol, scene, toiture, rampe d'eclairage, decor des murs). Lot D (scene, decor, ferme, plafond).
Les murs en panneaux et les plinthes sont dans gym3_murs.py, le ring dans gym3_ring.py. Reperes, constantes et aides de geometrie : gym3_common.py.
"""
from gym3_common import *
from gym3_props_base import *
from gym3_props_fans import nigel

# ================================================================== sol : parquet, lignes de terrain, peinture, traces
def build_terrain():
    A = Acc(); rng = random.Random(41)
    xs = steps(-HX, HX, 1.0); zs = steps(-HZ, HZ, 1.0)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            x0, x1, z0, z1 = xs[i], xs[i + 1], zs[j], zs[j + 1]
            xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
            if abs(xm) < 8.0 and abs(zm) < 8.0: continue                    # sous le ring
            if abs(xm) < 16.0 and zm < -10.6: continue                       # sous les gradins
            if abs(xm) < 10.1 and zm > 13.0: continue                        # sous la scene
            A.tilequad([V(x0, -z1, 0), V(x1, -z1, 0), V(x1, -z0, 0), V(x0, -z0, 0)], 'parquet_a', x1 - x0, z1 - z0, 0, False)
    # sol de la scene : planches noires
    sx = steps(-10.0, 10.0, 1.0); sz = steps(13.0, 15.2, 1.0)
    for i in range(len(sx) - 1):
        for j in range(len(sz) - 1):
            tq(A, [V(sx[i], -sz[j + 1], STAGE_Y), V(sx[i + 1], -sz[j + 1], STAGE_Y), V(sx[i + 1], -sz[j], STAGE_Y), V(sx[i], -sz[j], STAGE_Y)], 'wood', 1, sz[j + 1] - sz[j], rots=(0, 2))
    ob = A.build('terrain', coll='Terrain', kind='static', mass=0, collider='box', smooth=False)
    ob['mass'] = 0.0
    # decalques au sol (fusionnes dans un 2e objet-feuille pour garder le terrain simple)
    D = Acc()
    for sgn in (-1, 1):                                                           # raquette peinte, lignes du terrain de basket (28 x 15 m, sous le ring au centre)
        xb = sgn * 15.0
        xa, xb = min(sgn * 9.2, sgn * 15.0), max(sgn * 9.2, sgn * 15.0)
        D.quad_uv([V(xa, -2.45, 0.012), V(xb, -2.45, 0.012), V(xb, 2.45, 0.012), V(xa, 2.45, 0.012)], 'paint_key', [(0, 1), (1, 1), (1, 0), (0, 0)])
        floor_line(D, [(xb, -7.6), (xb, 7.6)], 0.09)
        floor_line(D, [(sgn * 9.2, -2.45), (sgn * 15.0, -2.45)], 0.07); floor_line(D, [(sgn * 9.2, 2.45), (sgn * 15.0, 2.45)], 0.07)
        floor_line(D, [(sgn * 9.2, -2.45), (sgn * 9.2, 2.45)], 0.07)
        arc = [(sgn * (14.4 - 6.75 * math.cos(a)), 6.75 * math.sin(a)) for a in [math.radians(t) for t in range(-77, 78, 7)]]
        floor_line(D, [(xb, -6.6), (sgn * 13.0, -6.6)] + arc + [(sgn * 13.0, 6.6), (xb, 6.6)], 0.07, 'line_cream')
        fa = [(sgn * (9.2 + 1.8 * math.cos(math.radians(t))), 1.8 * math.sin(math.radians(t))) for t in range(-90, 91, 15)]
        floor_line(D, fa, 0.06)
    floor_line(D, [(-15.0, -7.6), (15.0, -7.6)], 0.09, 'line_gold'); floor_line(D, [(-15.0, 7.6), (15.0, 7.6)], 0.09, 'line_gold')
    for k in range(4):                                                            # bande jaune au sol, devant les gradins (zone des gradins mobiles)
        x0 = -16 + k * 8
        D.decal('hazard', (x0 + 4, 10.3, 0.016), 8.0, 0.5, (0, 0, 1), up=(0, 1, 0), off=0.0)
    for nm, x, z in (('tape_a', -2.0, 13.4), ('tape_b', 2.4, 13.9), ('tape_a', 6.0, 14.1), ('tape_b', -6.0, 13.6)):          # marques de repetition de la comedie musicale
        D.decal(nm, (x, -z, STAGE_Y + 0.02), 0.4, 0.4, (0, 0, 1), up=(0, 1, 0), off=0.0)
    for i in range(40):                                                           # traces de semelles et de balles
        x = rng.uniform(-17.5, 17.5); z = rng.uniform(-10.2, 12.8)
        if abs(x) < 8.2 and abs(z) < 8.2: continue
        if abs(x) < 16 and z < -10.6: continue
        a = rng.uniform(0, 6.28); D.decal(rng.choice(('scuff_a', 'scuff_b', 'scuff_c', 'scuff_d')), (x, -z, 0.028), rng.uniform(0.7, 1.4), rng.uniform(0.7, 1.4), (0, 0, 1), up=(math.cos(a), math.sin(a), 0), off=0.0)
    return D.build('floor_decals', coll='Decals', kind='static', mass=0, collider='none')

# ================================================================== scene au sud (rideau = entree des adversaires)
def build_stage():
    A = Acc(); S = STAGE_Y
    # contremarche marine (face nord), bords, marches laterales
    vrun(A, V(-10.0, -13.0, 0), V(10.0, -13.0, 0), 0.0, S - 0.12, 'green', (0, 1), vstep=1.2)
    A.box((20.0, 0.05, 0.14), (0, -12.99, S - 0.07), 'navy')
    for sx in (-1, 1):
        for k in range(3):
            A.box((0.4, 2.2, 0.4 * (k + 1)), (sx * (10.2 + 0.4 * (2 - k)) , -14.1, 0.2 * (k + 1)), 'wood')
        A.box((0.3, 2.2, 0.06), (sx * 10.0, -14.1, S - 0.03), 'cream')
    # tableau de coulisses noir, cadre d'avant-scene, bandeau, rideaux en deux pans (ouverture centrale 3 m)
    for k, xa in enumerate(steps(-10.0, 10.0, 2.0)[:-1]):                  # rideau de fond : grands plis a 3 tons
        xl, xr = xa + 2.0, xa
        A.quad_uv([V(xl, -15.85, S), V(xr, -15.85, S), V(xr, -15.85, S + 5.2), V(xl, -15.85, S + 5.2)], 'curtain_back', [(1, 1), (0, 1), (0, 0), (1, 0)] if k % 2 == 0 else [(0, 1), (1, 1), (1, 0), (0, 0)])
    for sx in (-1, 1): A.box((0.5, 0.6, 5.2), (sx * 9.9, -14.7, S + 2.6), 'green')
    A.box((20.0, 0.4, 1.0), (0, -14.6, S + 4.9), 'green')
    A.decal('valance', (0, -14.4, S + 4.9), 6.6, 1.0, (0, 1, 0), up=(0, 0, 1))
    for sx in (-1, 1):
        for k in range(4):
            xa = sx * (1.5 + 2.0 * k); xb = sx * (1.5 + 2.0 * (k + 1))
            fl = (k % 2 == 1)
            uvs = [(1, 1), (0, 1), (0, 0), (1, 0)] if not fl else [(0, 1), (1, 1), (1, 0), (0, 0)]
            # vu du nord (+x Blender vers la gauche de l'observateur) : bl = x plus grand
            xl, xr = max(xa, xb), min(xa, xb)
            A.quad_uv([V(xl, -14.55, S), V(xr, -14.55, S), V(xr, -14.55, S + 4.2), V(xl, -14.55, S + 4.2)], 'curtain', uvs)
        A.tube((sx * 1.4, -14.5, S), (sx * 1.7, -14.5, S + 4.2), 0.03, 'yellow', seg=5)
    A.cyl(0.04, 0.04, 3.2, (-8.6, -14.0, S + 1.6), 'steel', seg=6); A.sphere(0.15, (-8.6, -14.0, S + 3.3), 'glow_warm', seg=6, rings=4)
    for k, (cx_, cz_, ss) in enumerate(((-8.3, 14.35, 1.15), (-6.2, 14.0, 1.0), (-4.2, 14.4, 1.1), (4.4, 14.2, 1.05), (6.4, 14.4, 1.15), (8.5, 14.0, 1.0))):      # fans en carton poses sur la scene
        A.tube((cx_, -cz_ - 0.07, STAGE_Y), (cx_, -cz_ - 0.07, STAGE_Y + 0.6), 0.025, 'wood', seg=4)
        A.decal('cut_' + 'abcdef'[(k * 5 + 2) % 6], (cx_, -cz_ + 0.03, S + 0.9 * ss), 1.15 * ss, 1.77 * ss, (0, 1, 0), up=(0, 0, 1), off=0.01)
    bunting(A, V(-9.8, -13.6, S + 4.6), V(9.8, -13.6, S + 4.6), 0.45, 10)

    return A.build('stage', coll='Stage', kind='static', mass=0, collider='box', smooth=False, bevel=0.05)

# ================================================================== toiture : fermes, pannes, plafond, conduits, neons, rampe de Nigel
TRUSS_X = [-14.0, -7.0, 0.0, 7.0, 14.0]

def build_roof():
    """Charpente trapue dans le noir (matiere sombre) : 5 fermes de 32 m, pannes, un conduit, 12 neons ; plafond sombre a part."""
    A = Acc(); L = A
    yt, yb = 8.7, 7.2
    for x in TRUSS_X:
        nodes = steps(-HZ + 0.4, HZ - 0.4, 5.4)
        for i in range(len(nodes) - 1):
            za, zb = nodes[i], nodes[i + 1]
            A.tube(V(x, -za, yt), V(x, -zb, yt), 0.13, 'navy', seg=6); A.tube(V(x, -za, yb), V(x, -zb, yb), 0.13, 'navy', seg=6)
            if i % 2 == 0: A.tube(V(x, -za, yt), V(x, -zb, yb), 0.09, 'navy', seg=6)
            else: A.tube(V(x, -za, yb), V(x, -zb, yt), 0.09, 'navy', seg=6)
        for zz in nodes[::2]: A.tube(V(x, -zz, yb), V(x, -zz, yt), 0.09, 'navy', seg=6)
    for z in (-12.0, 0.0, 12.0): A.tube(V(-HX + 0.3, -z, yt + 0.15), V(HX - 0.3, -z, yt + 0.15), 0.12, 'navy', seg=6)
    A.cyl(0.55, 0.55, 36.0, (0, -12.8, 6.6), 'navy', rot=(0, math.pi / 2, 0), seg=10)
    for r, z in enumerate((-9.0, 0.0, 9.0)):                               # 12 neons de plafond (1 clignote : verdatre)
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            fl = (r == 1 and c == 2)
            A.box((2.4, 0.5, 0.22), (x, -z, 6.55), 'rubber'); L.box((2.2, 0.36, 0.05), (x, -z, 6.4), 'glow_flick' if fl else 'glow_white')
            for dx in (-0.9, 0.9): A.tube((x + dx, -z, 6.6), (x + dx, -z, 7.2), 0.03, 'rubber', seg=4)
    ob = A.build('roof', coll='Roof', kind='static', mass=0, collider='none', outline=0.035)
    C = Acc()
    C.box((2 * HX, 2 * HZ, 0.1), (0, 0, HH + 0.05), 'navy')
    cl = C.build('ceiling', coll='Roof', kind='static', mass=0, collider='none', outline=-1)
    return ob, None, cl

def build_rig():
    """Rampe d'eclairage de Nigel au-dessus du ring (a 6 m) : fermes carrees trapues, 8 gros projecteurs, cables, fanions."""
    A = Acc(); yt, yb = 6.3, 5.7; R = 9.3
    pts = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for (a, b) in zip(pts, pts[1:] + pts[:1]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 3.1)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            pa = V(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, 0); pb = V(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, 0)
            A.tube(V(pa.x, pa.y, yt), V(pb.x, pb.y, yt), 0.1, 'steel', seg=6); A.tube(V(pa.x, pa.y, yb), V(pb.x, pb.y, yb), 0.1, 'steel', seg=6)
            A.tube(V(pa.x, pa.y, yb if i % 2 else yt), V(pb.x, pb.y, yt if i % 2 else yb), 0.07, 'steel', seg=6)
    for (px, py) in pts:
        A.tube(V(px, py, yt), V(px * 0.95, py * 0.95, 8.8), 0.04, 'steel', seg=4)
        A.tube(V(px, py, yb), V(px, py, yt), 0.12, 'steel', seg=6)
    cans = []
    for (px, py) in ((-4.0, -R), (4.0, -R), (R, -4.0), (R, 4.0), (4.0, R), (-4.0, R), (-R, 4.0), (-R, -4.0)):
        p = V(px, py, yb - 0.2); tgt = V(px * 0.15, py * 0.15, RING_Y); d = (tgt - p).normalized()
        A.tube(p - d * 0.3, p + d * 0.4, 0.28, 'yellow', seg=6); A.tube(p - d * 0.3, p - d * 0.55, 0.18, 'steel', seg=5)
        A.sphere(0.24, p + d * 0.45, 'glow_lens', seg=6, rings=4)
        A.tube(V(p.x, p.y, yb), p, 0.04, 'steel', seg=4)
        cans.append(p)
    bunting(A, V(R, R, yt - 0.1), V(R, -R, yt - 0.1), 0.5, 9)                  # fanions de papier (jaune et bleu desatures)
    bunting(A, V(-R, R, yt - 0.1), V(-R, -R, yt - 0.1), 0.5, 9)
    A.build('ring_rig', coll='Rig', kind='static', mass=0, collider='none', outline=0.035)
    return cans

# ================================================================== decor de murs : tableau, banderoles, fresque, sono, cordons
def build_set_dressing():
    A = Acc(); rng = random.Random(15)
    # tableau d'affichage a ampoules (mur nord, en haut) : HOME 0, GUEST 0, une ampoule grillee
    A.box((5.8, 0.3, 2.5), (0, -(-HZ + 0.2), 5.9), 'steel'); A.box((6.0, 0.14, 0.12), (0, -(-HZ + 0.3), 7.2), 'steel')
    A.decal('scoreboard', (0, -(-HZ + 0.38), 5.9), 5.6, 2.3, (0, -1, 0), up=(0, 0, 1))
    for sx in (-2.6, 2.6): A.tube((sx, -(-HZ + 0.2), 7.1), (sx * 1.05, -(-HZ + 0.4), 8.8), 0.02, 'steel', seg=4)
    kinds = ['banner_champs', 'banner_b', 'flag_a', 'banner_c', 'flag_b', 'banner_d', 'banner_e']
    for i, z in enumerate((-14.0, -11.0, -5.0, -2.0, 1.0, 4.0, 7.5, 10.5, 13.5)):
        A.decal(kinds[(i + 2) % 7], (-HX + 0.07, -z, 5.6), 1.4, 2.5, (1, 0, 0), up=(0, 0, 1))
    for i, z in enumerate((-14.0, -11.0, -8.0, 7.0, 10.0, 13.0, -5.0, 5.0)):
        A.decal(kinds[i % 7], (HX - 0.07, -z, 5.6), 1.4, 2.5, (-1, 0, 0), up=(0, 0, 1))
    A.decal('muskrat', (HX - 0.07, 0.0, 3.6), 6.4, 4.8, (-1, 0, 0), up=(0, 0, 1))
    for i, x in enumerate((-16.5, -14.0, 14.0, 16.5)):
        A.decal(kinds[(i + 1) % 7], (x, -(HZ - 0.07), 5.6), 1.4, 2.5, (0, 1, 0), up=(0, 0, 1))
    for i, x in enumerate((-16.5, -14.0, -11.5, -8.5, 8.5, 11.5, 14.0, 16.5)):
        A.decal(kinds[(i + 3) % 7], (x, -(-HZ + 0.07), 5.2), 1.4, 2.5, (0, -1, 0), up=(0, 0, 1))
    for (bx, cols) in ((-9.0, ('yellow', 'green', 'navy')), (9.2, ('navy', 'yellow', 'green'))):
        for k, cn in enumerate(cols):
            px, pz = bx + (k - 1) * 0.35, STAGE_Y + 4.0 + 0.5 * (k % 2)
            A.sphere(0.32, (px, -13.7, pz), cn, seg=14, rings=9); A.tube((px, -13.7, pz - 0.3), (bx, -13.7, STAGE_Y + 1.0), 0.015, 'cream', seg=3)
    # vitrine a trophees (mur est), bancs de touche (mur est), projecteurs de mur, fanions tendus d'un mur a l'autre
    A.box((1.8, 0.45, 1.8), (HX - 0.3, 12.5, 2.1), 'cream'); A.box((1.6, 0.3, 0.08), (HX - 0.3, 12.5, 1.6), 'yellow'); A.box((1.6, 0.3, 0.08), (HX - 0.3, 12.5, 2.2), 'yellow')
    for k, tx in enumerate((-0.55, 0.0, 0.55)):
        A.cyl(0.07, 0.07, 0.16, (HX - 0.42, 12.5 + tx, 2.32), 'yellow', seg=6); A.cyl(0.12, 0.07, 0.2, (HX - 0.42, 12.5 + tx, 2.5), 'yellow', seg=6)
        A.cyl(0.05, 0.05, 0.1, (HX - 0.42, 12.5 + tx, 1.72), 'yellow', seg=6); A.cyl(0.1, 0.06, 0.14, (HX - 0.42, 12.5 + tx, 1.86), 'yellow', seg=6)
    for zc in (-6.0, 13.0):
        A.box((0.5, 1.9, 0.1), (HX - 1.3, -zc, 0.5), 'wood'); A.box((0.1, 1.9, 0.55), (HX - 0.95, -zc, 0.85), 'green')
        for yy in (-0.8, 0.8): A.box((0.5, 0.1, 0.46), (HX - 1.3, -zc + yy, 0.24), 'steel')
    for (px_, pz_) in ((HX - 0.5, -9.5), (HX - 0.5, 10.5), (-HX + 0.5, 11.5), (-HX + 0.5, -12.5)):
        pdir = V(-1 if px_ > 0 else 1, 0.0, -0.45).normalized(); pc = V(px_, -pz_, 4.6)
        A.tube(pc - pdir * 0.3, pc + pdir * 0.4, 0.22, 'yellow', seg=6); A.sphere(0.2, pc + pdir * 0.42, 'glow_lens', seg=6, rings=4); A.tube(V(px_ + (0.3 if px_ < 0 else -0.3) * -1, -pz_, 4.6), pc, 0.04, 'steel', seg=4)
    bunting(A, V(-HX + 0.4, 13.4, 7.7), V(HX - 0.4, 13.4, 7.7), 0.9, 24)
    bunting(A, V(-HX + 0.4, -12.6, 7.6), V(HX - 0.4, -12.6, 7.6), 0.9, 24)
    # manivelles des paniers (boitiers sur les murs est et ouest) et cables
    for sx, nx in ((-HX, 1), (HX, -1)):
        A.box((0.2, 0.3, 0.35), (sx + nx * 0.12, 0, 1.4), 'steel'); A.tube((sx + nx * 0.22, 0, 1.4), (sx + nx * 0.36, 0.14, 1.28), 0.012, 'yellow', seg=4)
        A.cyl(0.06, 0.06, 0.02, (sx + nx * 0.24, 0, 1.48), 'cream', rot=(0, math.pi / 2, 0), seg=8)
        A.polytube([V(sx + nx * 0.18, 0.0, 1.55), V(sx + nx * 0.2, 0.0, 7.0), V(sx + nx * 1.2, 0.0, 8.2), V(sx + nx * 2.5, 0, 8.6)], 0.009, 'rubber', sides=4)
    # affiches de Nigel dessinees a la main, scotchees pres des portes ; projecteur de poursuite de Nigel sur son pied (cote sud-est)
    A.decal('poster_nigel', (-HX + 0.07, 6.6, 1.95), 1.0, 1.45, (1, 0, 0), up=(0, 0, 1)); A.decal('poster_nigel', (HX - 0.07, -9.0, 1.9), 1.0, 1.45, (-1, 0, 0), up=(0.0, 0.03, 1))
    fx, fy = 16.4, -13.2
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        A.tube((fx, fy, 1.7), (fx + 0.8 * math.cos(a), fy + 0.8 * math.sin(a), 0.0), 0.025, 'steel', seg=5); A.cyl(0.05, 0.05, 0.03, (fx + 0.8 * math.cos(a), fy + 0.8 * math.sin(a), 0.015), 'rubber', seg=6)
    A.tube((fx, fy, 1.6), (fx, fy, 2.05), 0.035, 'steel', seg=6)
    d = (V(0.0, 0.0, 1.9) - V(fx, fy, 2.2)).normalized()
    A.tube(V(fx, fy, 2.2) - d * 0.45, V(fx, fy, 2.2) + d * 0.35, 0.17, 'steel', seg=10); A.sphere(0.16, V(fx, fy, 2.2) + d * 0.36, 'glow_lens', seg=8, rings=5)
    A.tube(V(fx, fy, 2.2) - d * 0.45, V(fx, fy, 2.2) - d * 0.65, 0.11, 'steel', seg=8)
    A.tube(V(fx - 0.05, fy, 2.05), V(fx - 0.2, fy + 0.2, 2.45), 0.012, 'yellow', seg=4)
    # horloge de l'ecole arretee a 7 h 10, panneau d'affichage de liege, gaine electrique et boitiers le long des murs ouest et est
    for sx, nx, zc in ((-HX, 1, 8.8), (HX, -1, -9.0)):
        A.cyl(0.4, 0.4, 0.06, (sx + nx * 0.06, -zc, 4.1), 'cream', rot=(0, math.pi / 2, 0), seg=20); A.cyl(0.43, 0.43, 0.04, (sx + nx * 0.05, -zc, 4.1), 'navy', rot=(0, math.pi / 2, 0), seg=20)
        A.box((0.02, 0.025, 0.3), (sx + nx * 0.1, -zc - 0.1, 4.2), 'rubber', rot=(0.5, 0, 0)); A.box((0.02, 0.02, 0.22), (sx + nx * 0.1, -zc + 0.05, 4.18), 'rubber', rot=(-1.2, 0, 0))
    for sx, nx, zc in ((-HX, 1, -5.0), (HX, -1, 11.5)):
        A.box((0.06, 2.0, 1.2), (sx + nx * 0.05, -zc, 2.5), 'wood'); A.box((0.05, 1.86, 1.06), (sx + nx * 0.07, -zc, 2.5), 'cardboard')
        for k in range(7):
            yy = -zc - 0.75 + (k % 4) * 0.5 + rng.uniform(-0.05, 0.05); zz = 2.2 + (k // 4) * 0.5 + rng.uniform(-0.05, 0.1)
            A.box((0.012, 0.3, 0.36), (sx + nx * 0.11, yy, zz), ('cream', 'yellow', 'cream', 'navy', 'cream', 'green', 'yellow')[k], rot=(rng.uniform(-0.12, 0.12), 0, 0))
    for sx, nx in ((-HX, 1), (HX, -1)):
        A.tube((sx + nx * 0.14, -13.0, 3.3), (sx + nx * 0.14, 13.0, 3.3), 0.03, 'steel', seg=6)
        for zz in (-10.0, -3.0, 4.0, 11.0):
            A.box((0.14, 0.2, 0.16), (sx + nx * 0.12, zz, 3.3), 'steel'); A.tube((sx + nx * 0.14, zz, 3.3), (sx + nx * 0.14, zz, 1.3), 0.02, 'steel', seg=5)
    for sx, nx in ((-HX, 1), (HX, -1)):
        A.box((0.08, 0.14, 0.2), (sx + nx * 0.06, 6.0 if nx > 0 else -3.0, 1.55), 'yellow'); A.cyl(0.035, 0.035, 0.02, (sx + nx * 0.11, 6.0 if nx > 0 else -3.0, 1.58), 'rubber', rot=(0, math.pi / 2, 0), seg=8)
    # fontaine a eau (mur ouest) et radiateur de fortune
    A.box((0.5, 0.6, 0.18), (-HX + 0.32, -9.8 + 14.2, 0.95), 'steel'); A.box((0.34, 0.5, 0.74), (-HX + 0.3, 4.4, 0.45), 'cream')
    A.tube((-HX + 0.25, 4.4, 1.1), (-HX + 0.5, 4.4, 1.15), 0.012, 'steel', seg=4); A.cyl(0.1, 0.1, 0.03, (-HX + 0.36, 4.4, 1.05), 'steel', seg=8)
    # rallonge jaune (de la prise murale du mur ouest a la sono, a la cabine et au projecteur) avec rampes de cable
    ext = [V(-HX + 0.2, 7.0, 0.5), V(-HX + 0.3, 7.0, 0.02), V(-16.5, 8.0, 0.02), V(-14.0, 9.3, 0.02), V(-11.8, 10.2, 0.02), V(-9.0, 11.8, 0.02), V(-8.3, 13.5, 0.02), V(-8.2, 13.7, STAGE_Y + 0.05)]
    A.polytube(ext, 0.013, 'yellow', sides=5)
    A.box((0.36, 0.09, 0.06), (-14.0, 9.3, 0.04), 'cream'); A.box((0.9, 0.34, 0.04), (-12.6, 9.7, 0.02), 'yellow'); A.box((0.9, 0.34, 0.04), (-9.4, 11.4, 0.02), 'yellow', rot=(0, 0, 0.5))
    # cordon a poteaux de la zone des juges (ruban jaune)
    for (x, z) in ((-2.4, 10.8), (2.4, 10.8), (-2.4, 8.2), (2.4, 8.2)):
        A.cyl(0.14, 0.14, 0.03, (x, -z, 0.015), 'steel', seg=10); A.tube((x, -z, 0.03), (x, -z, 0.95), 0.017, 'steel', seg=5)
    A.polytube([V(-2.4, -10.8, 0.9), V(2.4, -10.8, 0.88)], 0.012, 'yellow', sides=4)
    # Nigel (static), debout derriere sa cabine
    nigel(A, V(13.8, 9.8, 0.0), yaw_to((13.8, -9.8), (0, 0)))
    A.build('set_dressing', coll='Static', kind='static', mass=0, collider='none', outline=OL)
