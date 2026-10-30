"""Accessoires et plans de fond des 3 niveaux de densite de la piscine (ticket #13, lot « densite du decor »).
Nouveau fichier : n'altere ni pool.py ni pool_props.py. Chaque objet est construit dans son repere local (origine au sol, z haut)
avec l'accumulateur Acc de pool_lib, puis pose avec G(x, y, z) du plan (x est, y haut, z nord ; Blender = (x, -z, y)).
Surfaces « d_* » : feuille de textures density.png (style B : encre epaisse, 3 tons, motifs peints) fabriquee par pool_density.py ;
les surfaces sans prefixe viennent des feuilles du style B (props, city, terrain).
Les repetitions sont des instances (meme maillage, ob.copy()) : voir dup().
"""
import bpy, math, random
from mathutils import Vector
import pool_lib
from pool_lib import *

PI = math.pi
def V(x, y, z): return Vector((x, y, z))
INK_Z1 = 0.05      # contour des objets de combat et de couronne (m, avant echelle)
INK_BIG = 0.07

LOG = []           # (nom, zone, niveau, triangles de la forme unique, est_instance)

def floor_y(x):
    if x <= -5: return -0.6
    if x < 3: return -0.6 - 0.6 * (x + 5) / 8
    return -1.2

def ground(x, z):
    """Hauteur du sol au point (x, z) du plan : fond du bassin dedans, 0 sur la plage."""
    return floor_y(x) if (abs(x) <= 12.4 and abs(z) <= 7.4) else 0.0

def mk(A, name, x, z, yaw=0.0, kind='static', mass=None, outline=INK_Z1, zone='Z1', level='D1', y=None, scale=1.0, coll=None, collider=None, bevel=0.0):
    g = ground(x, z) if y is None else y
    coll = coll or {'static': 'Static', 'phys': 'Phys', 'break': 'Break', 'move': 'Move'}[kind]
    ob = A.build(name, loc=G(x, g, z), yaw=yaw, coll=coll, kind=kind, mass=mass, collider=collider or ('box' if kind != 'static' else None), bevel=bevel, outline=outline, smooth=True)
    ob.scale = (scale, scale, scale); ob['ground'] = g; ob['zone'] = zone; ob['level'] = level; ob['scale'] = scale
    LOG.append([ob.name, zone, level, 0, False]); return ob

def dup(src, x, z, yaw=0.0, scale=1.0, y=None, zone=None, level=None):
    """Instance : meme maillage que src (ob.copy partage ob.data), autre place, autre echelle."""
    g = ground(x, z) if y is None else y
    ob = src.copy(); ob.data = src.data
    for c in list(ob.users_collection): c.objects.unlink(ob)
    for c in src.users_collection: c.objects.link(ob)
    ob.location = G(x, g, z); ob.rotation_euler = (0, 0, yaw); ob.scale = (scale,) * 3
    ob['ground'] = g; ob['zone'] = zone or src['zone']; ob['level'] = level or src['level']; ob['scale'] = scale
    for k in ('mass', 'collider'):
        if k in src: ob[k] = src[k]
    LOG.append([ob.name, ob['zone'], ob['level'], 0, True]); return ob

# ================================================================== couverts bas (1,0 a 1,2 m) et hauts (>= 1,8 m) du sol de combat
def ring_stack(level='D1'):
    """Trois bouees geantes empilees (1,15 m) : un couvert rond, lisible de loin, bleu a pois et jaune a rayures."""
    A = Acc()
    for i, (dx, dy, rot) in enumerate(((0, 0, 0), (0.07, -0.05, 0.4), (-0.05, 0.06, 0.9))):
        cols = ('d_sky_dots', 'd_yellow_stripe') if i != 1 else ('d_yellow_stripe', 'd_cream_stars')
        A.torus(0.62, 0.19, (dx, dy, 0.19 + i * 0.37), lambda a, c=cols: c[int(a // 60) % 2], rot=(0, 0, rot), seg=12, rseg=6)
    return A

def board_bin():
    """Bac de planches de natation (1,2 m) : caisse rayee et planches colorees qui depassent."""
    A = Acc(); A.box((1.3, 0.8, 0.75), (0, 0, 0.375), 'd_teal_stripe'); A.box((1.34, 0.84, 0.07), (0, 0, 0.76), 'd_cream_stars')
    for i, c in enumerate(('d_yellow_stripe', 'd_sky_dots', 'd_yellow_dots', 'd_cream_stars', 'd_sky_dots', 'd_yellow_stripe')):
        A.box((0.34, 0.05, 0.4), (-0.52 + i * 0.21, -0.15 + 0.2 * ((i * 5) % 3) / 2, 0.98), c, rot=(0.0, 0.0, 0.0))
    return A

def mat_stack():
    """Pile de tapis de gym (1,05 m) decales : rayures sable et teal."""
    A = Acc(); rng = random.Random(5)
    for i in range(4):
        A.box((1.7, 0.9, 0.24), (rng.uniform(-0.1, 0.1), rng.uniform(-0.06, 0.06), 0.13 + i * 0.26), ('d_teal_stripe', 'd_sand_stripe')[i % 2], rot=(0, 0, rng.uniform(-0.12, 0.12)))
    return A

def barrier():
    """Barriere de chantier en beton (1,05 m) a chevrons : un mur bas qui s'etale."""
    A = Acc(); A.box((2.0, 0.62, 0.42), (0, 0, 0.21), 'd_sand_stripe'); A.box((2.0, 0.4, 0.4), (0, 0, 0.62), 'd_sand_stripe'); A.box((1.9, 0.2, 0.2), (0, 0, 0.92), 'd_yellow_stripe')
    A.box((0.5, 0.64, 0.16), (-0.6, 0, 0.3), 'd_navy_stars'); A.box((0.5, 0.64, 0.16), (0.6, 0, 0.3), 'd_navy_stars')
    return A

def planter(h_bush=0.55, wide=1.4):
    """Bac a fleurs en bois et buisson rond (1,15 m)."""
    A = Acc(); A.box((wide, 0.62, 0.5), (0, 0, 0.25), 'd_wood'); A.box((wide + 0.08, 0.7, 0.07), (0, 0, 0.52), 'd_wood')
    for i, dx in enumerate((-wide * 0.2, wide * 0.2)):
        A.sphere((0.5, 0.42, h_bush * 0.85), (dx, 0.0, 0.52 + h_bush * 0.6), 'd_leaf:flat', seg=8, rings=5)
    return A

def crate_cube():
    """Caisse de bois (1,1 m) tamponnee d'une etoile."""
    A = Acc(); A.box((1.1, 1.1, 1.1), (0, 0, 0.55), 'd_wood'); A.box((1.14, 1.14, 0.1), (0, 0, 1.08), 'd_cream_stars'); A.box((1.14, 1.14, 0.1), (0, 0, 0.07), 'd_cream_stars')
    return A

def palm_pot():
    """Palmier en pot (2,3 m) : un couvert haut, rond et facile a contourner."""
    A = Acc(); A.cyl(0.38, 0.3, 0.6, (0, 0, 0.3), 'd_teal_stripe', seg=10)
    A.tube((0, 0, 0.55), (0.06, 0.04, 1.65), 0.09, 'd_wood', seg=6, r2=0.07)
    for k in range(7):
        a = 2 * PI * k / 7; dx, dy = math.cos(a), math.sin(a)
        A.sphere((0.9, 0.2, 0.08), (0.06 + dx * 0.55, 0.04 + dy * 0.55, 1.78 - 0.02 * k), 'd_leaf:flat', rot=(0, 0, a), seg=8, rings=4)
    A.sphere(0.1, (0.06, 0.04, 1.7), 'd_yellow_dots', seg=6, rings=4)
    return A

def sign_board():
    """Panneau d'affichage libre (2,2 m) : deux poteaux, plaque bleu nuit a etoiles et bandeau jaune."""
    A = Acc()
    for sx in (-0.72, 0.72): A.tube((sx, 0, 0), (sx, 0, 2.05), 0.05, 'd_wood', seg=6)
    A.box((1.7, 0.1, 1.05), (0, 0, 1.55), 'd_navy_stars'); A.box((1.78, 0.14, 0.14), (0, 0, 2.12), 'd_yellow_stripe'); A.box((1.78, 0.14, 0.14), (0, 0, 1.0), 'd_yellow_stripe')
    A.box((0.5, 0.08, 0.3), (0.5, -0.07, 0.62), 'd_wood')
    return A

# ================================================================== couronne (Z1) : plage autour du bassin
GORE = {'d_yellow_dots': 'yellow', 'd_cream_stars': 'white', 'd_sky_dots': 'blue', 'd_navy_stars': 'blue', 'd_teal_stripe': 'teal', 'd_yellow_stripe': 'yellow'}
def parasol(c1='d_yellow_dots', c2='d_cream_stars', open_=True, h=2.3, r=1.25):
    A = Acc(); A.tube((0, 0, 0), (0, 0, h), 0.03, 'steel', seg=6); A.cyl(0.2, 0.2, 0.06, (0, 0, 0.03), 'd_sand_stripe', seg=8)
    n = 8; rz = 0.5 if open_ else 0.15
    apex = A.bm.verts.new(V(0, 0, h + rz)); ring = [A.bm.verts.new(V(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), h)) for i in range(n)]      # sommets PARTAGES : coque d'encre soudee
    for i in range(n):
        A.poly_v([apex, ring[i], ring[(i + 1) % n]][::-1], GORE.get((c1, c2)[i % 2], (c1, c2)[i % 2]), double=False)      # fuseaux a plat (un motif par fuseau se tronquait)
    A.sphere(0.06, apex.co.copy(), 'd_yellow_stripe', seg=6, rings=4)
    return A

def towel(c='d_teal_stripe', rolled=False):
    A = Acc(); A.box((0.95, 0.52, 0.025), (0, 0, 0.013), c)
    if rolled: A.cyl(0.07, 0.07, 0.5, (0.3, 0, 0.09), c, rot=(PI / 2, 0, 0), seg=8)
    return A

def ring_pile():
    A = Acc(); A.torus(0.3, 0.09, (0, 0, 0.09), lambda a: ('d_sky_dots', 'd_cream_stars')[int(a // 60) % 2], seg=8, rseg=4)
    A.torus(0.3, 0.09, (0.12, 0.05, 0.27), lambda a: ('d_yellow_stripe', 'd_cream_stars')[int(a // 60) % 2], rot=(0, 0, 0.5), seg=8, rseg=4)
    return A

def board_rack():
    A = Acc()
    for sx in (-0.5, 0.5): A.tube((sx, -0.3, 0), (sx, 0.1, 1.0), 0.03, 'steel', seg=5); A.tube((sx, 0.35, 0), (sx, 0.1, 1.0), 0.03, 'steel', seg=5)
    A.tube((-0.5, 0.1, 1.0), (0.5, 0.1, 1.0), 0.03, 'steel', seg=5); A.box((1.1, 0.5, 0.04), (0, 0.0, 0.3), 'd_wood')
    for i, c in enumerate(('d_yellow_stripe', 'd_sky_dots', 'd_yellow_dots', 'd_cream_stars', 'd_sky_dots')):
        A.box((0.2, 0.04, 0.5), (-0.4 + i * 0.2, -0.08, 0.58), c, rot=(-0.15, 0, 0))
    return A

def vending():
    """Distributeur de boissons (1,8 m) : caisson turquoise, vitrine de canettes, bandeau jaune."""
    A = Acc(); A.box((0.9, 0.8, 1.8), (0, 0, 0.9), 'd_vend'); A.box((0.94, 0.84, 0.12), (0, 0, 1.86), 'd_yellow_stripe')
    A.box((0.5, 0.05, 0.3), (0.0, -0.4, 0.28), 'd_navy_stars'); A.box((0.62, 0.02, 0.9), (0.1, -0.41, 1.15), 'glow_win')
    return A

def bench2():
    A = Acc(); A.box((1.7, 0.45, 0.07), (0, 0, 0.45), 'd_wood'); A.box((1.7, 0.07, 0.42), (0, 0.2, 0.72), 'd_wood')
    for sx in (-0.75, 0.75): A.box((0.08, 0.5, 0.45), (sx, 0, 0.225), 'd_teal_stripe')
    return A

def bin2():
    A = Acc(); A.cyl(0.32, 0.27, 0.8, (0, 0, 0.4), 'd_teal_stripe', seg=10); A.cyl(0.35, 0.35, 0.07, (0, 0, 0.83), 'd_yellow_stripe', seg=10)
    return A

def noodles():
    """Fagot de frites de piscine dans un bac : tubes de couleur."""
    A = Acc(); A.cyl(0.3, 0.26, 0.5, (0, 0, 0.25), 'd_teal_stripe', seg=9)
    cols = ('d_sky_dots', 'd_yellow_stripe', 'd_leaf', 'd_cream_stars', 'd_yellow_dots', 'd_sky_dots', 'd_leaf', 'd_yellow_stripe')
    for i in range(8):
        a = 2 * PI * i / 8; A.tube((0.12 * math.cos(a), 0.12 * math.sin(a), 0.3), (0.12 * math.cos(a) + 0.12 * math.cos(a) * 0.9, 0.12 * math.sin(a) + 0.12 * math.sin(a) * 0.9, 1.5), 0.045, cols[i], seg=5)
    return A

def sign_post(face='d_sign_swim', w=0.7, h=0.7, post=1.9):
    A = Acc(); A.tube((0, 0, 0), (0, 0, post), 0.04, 'd_wood', seg=6); A.box((w, 0.07, h), (0, 0, post - h / 2 + 0.05), face)
    A.box((w + 0.08, 0.1, 0.07), (0, 0, post + 0.05), 'd_yellow_stripe')
    return A

def towel_line(p0, p1, n=4):
    """Corde a linge de serviettes entre deux poteaux (1,9 m) : deux mats et des serviettes qui pendent."""
    A = Acc(); p0, p1 = V(*p0), V(*p1)
    for p in (p0, p1): A.tube((p.x, p.y, 0), (p.x, p.y, 2.0), 0.035, 'd_wood', seg=5)
    A.tube(V(p0.x, p0.y, 1.95), V(p1.x, p1.y, 1.95), 0.012, 'white', seg=4)
    d = (p1 - p0); L = d.length; d.normalize(); cols = ('d_teal_stripe', 'd_yellow_stripe', 'd_sky_dots', 'd_sand_stripe', 'd_yellow_dots')
    for i in range(n):
        t = (i + 0.5) / n; c = p0.lerp(p1, t); A.box((0.5, 0.03, 0.8), V(c.x, c.y, 1.5), cols[i % 5], rot=(0, 0, math.atan2(d.y, d.x)))
    return A

# ---------- jouets gonfles (une forme, 3 echelles : 1 m sur la plage, ~5 m geant)
def toy_duck():
    A = Acc(); A.sphere((0.62, 0.45, 0.42), (0, 0, 0.5), 'd_yellow_dots:flat', seg=11, rings=7); A.sphere((0.3, 0.28, 0.3), (0.5, 0, 0.98), 'd_yellow_dots:flat', seg=10, rings=6)
    A.sphere((0.2, 0.2, 0.14), (-0.62, 0, 0.7), 'd_yellow_dots:flat', seg=8, rings=5); A.box((0.26, 0.3, 0.07), (0.84, 0, 0.92), 'd_yellow_stripe:flat')
    for s in (-1, 1): A.sphere(0.07, (0.72, s * 0.12, 1.08), 'd_cream_stars:flat', seg=6, rings=4); A.sphere(0.035, (0.77, s * 0.12, 1.08), 'd_navy_stars:flat', seg=5, rings=3)
    A.sphere((0.3, 0.07, 0.24), (-0.05, -0.43, 0.55), 'd_yellow_stripe:flat', rot=(0, 0, 0.0), seg=7, rings=4); A.sphere((0.3, 0.07, 0.24), (-0.05, 0.43, 0.55), 'd_yellow_stripe:flat', seg=7, rings=4)
    return A

def toy_turtle():
    A = Acc(); A.sphere((0.7, 0.55, 0.3), (0, 0, 0.35), 'd_leaf:flat', seg=11, rings=6); A.sphere((0.76, 0.6, 0.12), (0, 0, 0.2), 'd_yellow_stripe:flat', seg=11, rings=4)
    A.sphere((0.26, 0.22, 0.2), (0.78, 0, 0.4), 'd_yellow_dots:flat', seg=8, rings=5)
    for sx in (-0.4, 0.4):
        for sy in (-1, 1): A.sphere((0.22, 0.12, 0.08), (sx, sy * 0.55, 0.22), 'd_yellow_dots:flat', rot=(0, 0, sy * 0.5 * (1 if sx > 0 else -1)), seg=7, rings=4)
    for s in (-1, 1): A.sphere(0.05, (0.9, s * 0.1, 0.5), 'd_cream_stars:flat', seg=5, rings=3)
    A.sphere((0.1, 0.07, 0.07), (-0.72, 0, 0.3), 'd_yellow_dots:flat', seg=5, rings=3)
    return A

def toy_whale():
    A = Acc(); A.sphere((0.95, 0.5, 0.45), (0, 0, 0.55), 'd_sky_dots:flat', seg=12, rings=7); A.sphere((0.86, 0.46, 0.2), (0.05, 0, 0.32), 'd_cream_stars:flat', seg=12, rings=5)
    A.sphere((0.3, 0.5, 0.08), (-1.0, 0, 0.92), 'd_sky_dots:flat', rot=(0, -0.6, 0), seg=8, rings=4)
    for s in (-1, 1): A.sphere(0.07, (0.7, s * 0.34, 0.8), 'd_cream_stars:flat', seg=5, rings=3); A.sphere((0.28, 0.1, 0.07), (0.1, s * 0.5, 0.42), 'd_sky_dots:flat', seg=6, rings=4)
    A.cyl(0.02, 0.02, 0.28, (0.62, 0, 1.08), 'd_cream_stars:flat', seg=5); A.sphere(0.07, (0.62, 0, 1.24), 'd_cream_stars:flat', seg=5, rings=3)
    for (x, y, r) in ((-0.45, 0.02, 0.11), (-0.05, -0.17, 0.09), (0.3, 0.1, 0.1), (-0.15, 0.2, 0.07)):       # pois poses UNE fois sur le dos (disques plats), pas un motif tuile
        z = 0.55 + 0.45 * math.sqrt(max(0.0, 1 - (x / 0.95) ** 2 - (y / 0.5) ** 2)); A.sphere((r, r, 0.03), (x, y, z - 0.008), 'white', seg=8, rings=3)
    return A

def beach_ball():
    A = Acc(); A.sphere(0.5, (0, 0, 0.5), 'd_yellow_dots:flat', seg=10, rings=7)
    cols = ('yellow', 'blue', 'white', 'orange', 'teal')           # ballon de plage : fuseaux de couleur par longitude (plus de pois tronques)
    for f in list(A.bm.faces):
        c = f.calc_center_median(); sec = int(((math.atan2(c.y, c.x) / PI) + 1.0) * 2.5 + 1e-6) % 5; A._uv_box([f], cols[sec])
    A.sphere((0.12, 0.12, 0.08), (0, 0, 1.0), 'white', seg=6, rings=3)
    return A

# ================================================================== objets des plans de fond (Z2), sans contour (l'encre est dans la texture)
def tree(h=6.0, r=2.0):
    A = Acc(); A.tube((0, 0, 0), (0, 0, h * 0.6), r * 0.13, 'd_wood', seg=6, r2=r * 0.08)
    for (dx, dy, dz, k) in ((0, 0, 0.0, 1.0), (r * 0.55, 0.2 * r, -0.12 * h, 0.72), (-r * 0.5, -0.25 * r, -0.1 * h, 0.78)):
        A.sphere((r * k, r * k, r * 0.95 * k), (dx, dy, h * 0.78 + dz), 'd_leaf:flat', seg=9, rings=6)
    return A

def hedge_block(L=3.0, w=1.2, h=1.3):
    A = Acc(); A.box((L, w, h * 0.7), (0, 0, h * 0.35), 'd_leaf'); A.cyl(w / 2, w / 2, L, (0, 0, h * 0.7), 'd_leaf', rot=(0, PI / 2, 0), seg=8)
    return A

def house(w, d, h, face, roof='roof_tiles', rng=None, chimney=False):
    """Maison simple (volume + toit a 4 pentes) : une facade texturee par face, rien d'autre ; le detail est dans la texture."""
    A = Acc(); rng = rng or random.Random(3); nz = max(1, int(round(h / 4))); h = nz * 4.0
    for fi, (L, ox, oy, rx, ry) in enumerate(((w, -w / 2, -d / 2, 1, 0), (d, w / 2, -d / 2, 0, 1), (w, w / 2, d / 2, -1, 0), (d, -w / 2, d / 2, 0, -1))):
        nm = max(1, int(math.ceil(L / 4.0 - 1e-6)))
        for fl in range(nz):
            for m in range(nm):
                u0 = m * 4.0; u1 = min(L, u0 + 4.0); uf = (u1 - u0) / 4.0
                p0 = V(ox + rx * u0, oy + ry * u0, fl * 4.0); p1 = V(ox + rx * u1, oy + ry * u1, fl * 4.0)
                A.quad_uv([p0, p1, V(p1.x, p1.y, fl * 4.0 + 4), V(p0.x, p0.y, fl * 4.0 + 4)], face, [(0, 1), (uf, 1), (uf, 0), (0, 0)])
    rh = min(w, d) * 0.45
    ap0 = V(-w * 0.18, 0, h + rh); ap1 = V(w * 0.18, 0, h + rh)
    c = [V(-w / 2 - 0.4, -d / 2 - 0.4, h), V(w / 2 + 0.4, -d / 2 - 0.4, h), V(w / 2 + 0.4, d / 2 + 0.4, h), V(-w / 2 - 0.4, d / 2 + 0.4, h)]
    A.poly([c[0], c[1], ap1, ap0][::-1], roof, double=True); A.poly([c[1], c[2], ap1][::-1], roof, double=True)
    A.poly([c[2], c[3], ap0, ap1][::-1], roof, double=True); A.poly([c[3], c[0], ap0][::-1], roof, double=True)
    if chimney: A.box((0.8, 0.8, 1.6), (w * 0.2, d * 0.15, h + rh * 0.8), 'd_sand_stripe')
    return A

def billboard(w=8.0, h=3.2, post=7.0, face='d_navy_stars'):
    """Panneau lumineux sur deux mats : plaque a etoiles, cadre d'ampoules (emissives), marquee en haut."""
    A = Acc()
    for sx in (-w * 0.32, w * 0.32): A.tube((sx, 0, 0), (sx, 0, post), 0.18, 'd_teal_stripe', seg=6)
    A.box((w, 0.4, h), (0, 0, post + h / 2 - 0.4), face); A.box((w + 0.5, 0.5, 0.35), (0, 0, post + h - 0.2), 'd_yellow_stripe'); A.box((w + 0.5, 0.5, 0.35), (0, 0, post - 0.55), 'd_yellow_stripe')
    n = int(w / 0.8)
    for i in range(n + 1):
        x = -w / 2 + w * i / n; A.sphere(0.13, (x, -0.28, post + h - 0.15), 'glow_sun', seg=5, rings=3); A.sphere(0.13, (x, -0.28, post - 0.5), 'glow_sun', seg=5, rings=3)
    for z in (post + h * 0.15, post + h * 0.65): A.box((w * 0.5, 0.1, 0.4), (-w * 0.12, -0.25, z), 'glow_teal')
    A.poly([V(w * 0.3 + 1.0 * math.cos(-PI / 2 + k * PI / 5) * (1 if k % 2 == 0 else 0.45), -0.28, post + h * 0.4 + 1.0 * math.sin(-PI / 2 + k * PI / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)], 'glow_sun')
    return A

def pylon_sign(h=14.0):
    """Enseigne sur pylone (motel de bord de route) : fût turquoise, grande etoile lumineuse et fleche."""
    A = Acc(); A.tube((0, 0, 0), (0, 0, h), 0.35, 'd_teal_stripe', seg=6, r2=0.28)
    A.box((5.0, 0.7, 2.6), (0, 0, h + 1.2), 'd_navy_stars'); A.box((5.4, 0.8, 0.3), (0, 0, h + 2.6), 'd_yellow_stripe'); A.box((5.4, 0.8, 0.3), (0, 0, h - 0.1), 'd_yellow_stripe')
    ps = [V(1.0 * math.cos(-PI / 2 + k * PI / 5) * (1 if k % 2 == 0 else 0.45) - 1.2, -0.42, h + 1.2 + 1.0 * math.sin(-PI / 2 + k * PI / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    A.poly(ps, 'glow_sun'); A.box((2.0, 0.1, 0.4), (1.3, -0.42, h + 1.6), 'glow_teal'); A.box((2.0, 0.1, 0.4), (1.3, -0.42, h + 0.8), 'glow_teal')
    for i in range(9): A.sphere(0.14, (-2.5 + i * 0.625, -0.45, h + 2.75), 'glow_win', seg=5, rings=3)
    return A

def water_tower(R=7.0, h=11.0, leg=20.0):
    """Chateau d'eau plus grand que celui de pool_props (rayon 7, 31 m au sommet) : cuve rayee bleu et creme, etoile, toit conique."""
    A = Acc()
    for k in range(6):
        a = 2 * PI * k / 6; A.tube((5.0 * math.cos(a), 5.0 * math.sin(a), 0), (3.6 * math.cos(a), 3.6 * math.sin(a), leg), 0.5, 'd_teal_stripe', seg=5)
    for z in (6.0, 12.0, 17.0):
        for k in range(6):
            a0, a1 = 2 * PI * k / 6, 2 * PI * (k + 1) / 6; rr = 5.0 - (5.0 - 3.6) * z / leg
            A.tube((rr * math.cos(a0), rr * math.sin(a0), z), (rr * math.cos(a1), rr * math.sin(a1), z), 0.18, 'd_yellow_stripe', seg=4)
    A.cyl(R, R, h, (0, 0, leg + h / 2), 'd_blue_stripe', seg=14); A.cone(R * 1.04, 4.6, (0, 0, leg + h + 2.3), 'd_yellow_stripe', seg=14, r2=0.3)
    A.cyl(R * 1.03, R * 1.03, 0.7, (0, 0, leg + 0.35), 'd_sand_stripe', seg=14); A.cyl(R * 1.03, R * 1.03, 0.7, (0, 0, leg + h - 0.35), 'd_sand_stripe', seg=14)
    A.sphere(0.6, (0, 0, leg + h + 4.9), 'glow_win', seg=6, rings=4)
    return A

def hill(R=40.0, h=14.0):
    A = Acc(); A.sphere((R, R * 0.7, h), (0, 0, 0), 'd_leaf', seg=12, rings=6); return A

def tower_block(w=14.0, d=12.0, h=40.0, face='d_house_sky'):
    """Tour d'habitation pour le plan le plus lointain : un volume, un couronnement, rien d'autre."""
    A = house(w, d, h, face, roof='roof_tar'); return A

def ferris_wheel(R=13.0, hub=16.0, n=12):
    """Grande roue : jante a deux anneaux, rayons, 12 nacelles, ampoules emissives, pied en A ; la roue est dans le plan x = 0 local."""
    A = Acc(); rot = (0, PI / 2, 0)
    for dx in (-0.8, 0.8): A.torus(R, 0.28, (dx, 0, hub), lambda a: 'd_teal_stripe', rot=rot, seg=28, rseg=4)
    for dx in (-0.8, 0.8): A.torus(R * 0.55, 0.16, (dx, 0, hub), lambda a: 'd_yellow_stripe', rot=rot, seg=18, rseg=4)
    for k in range(16):
        a = 2 * PI * k / 16; A.tube((0.8, 0, hub), (0.8, R * math.cos(a), hub + R * math.sin(a)), 0.1, 'd_cream_stars', seg=4); A.tube((-0.8, 0, hub), (-0.8, R * math.cos(a), hub + R * math.sin(a)), 0.1, 'd_cream_stars', seg=4)
    cols = ('d_yellow_stripe', 'd_sky_dots', 'd_teal_stripe', 'd_cream_stars')
    for k in range(n):
        a = 2 * PI * (k + 0.5) / n; cy, cz = R * math.cos(a), hub + R * math.sin(a)
        A.box((2.0, 2.4, 1.5), (0, cy, cz - 1.2), cols[k % 4]); A.box((2.2, 2.6, 0.25), (0, cy, cz - 0.35), 'd_navy_stars')
        A.tube((0, cy, cz - 0.3), (0, cy, cz), 0.07, 'white', seg=4)
    for k in range(28):
        a = 2 * PI * k / 28
        if k % 5 != 3: A.sphere(0.34, (0.0, R * math.cos(a), hub + R * math.sin(a)), 'glow_sun' if k % 2 else 'glow_teal', seg=5, rings=3)
    for sy in (-1, 1):
        for dx in (-1.6, 1.6): A.tube((dx, sy * 8.0, 0), (dx * 0.4, 0, hub), 0.4, 'd_teal_stripe', seg=5)
    A.cyl(1.2, 1.2, 2.0, (0, 0, hub), 'd_navy_stars', rot=rot, seg=10)
    return A

def banner(w=1.6, h=4.5, face='d_navy_stars'):
    """Banniere verticale sur mat : tissu a etoiles, bande jaune, pointe en V."""
    A = Acc(); A.tube((0, 0, 0), (0, 0, h + 0.7), 0.05, 'd_wood', seg=5); A.box((w + 0.1, 0.1, 0.12), (0, 0, h + 0.7), 'd_yellow_stripe')
    A.box((w, 0.05, h * 0.82), (0, 0, h * 0.5 + 0.35), face + ':flat')
    A.poly([V(-w / 2, 0.0, h * 0.09 + 0.35), V(w / 2, 0.0, h * 0.09 + 0.35), V(0, 0.0, 0.0 + 0.0)], 'd_yellow_stripe', double=True)
    # deux etoiles posees UNE fois (fenetre de la case centree sur une etoile, dans la bande de base : pas de bande de ton) sur chaque face
    for k, (cx, cz, sz) in enumerate(((-0.12, h * 0.64 + 0.35, 0.95), (0.18, h * 0.32 + 0.35, 0.8))):
        for sgn in (-1, 1):
            y = sgn * 0.027; xs = (cx - sz / 2, cx + sz / 2) if sgn < 0 else (cx + sz / 2, cx - sz / 2)
            A.quad_uv([V(xs[0], y, cz - sz / 2), V(xs[1], y, cz - sz / 2), V(xs[1], y, cz + sz / 2), V(xs[0], y, cz + sz / 2)], 'd_navy_stars', [(0.58, 0.73), (0.87, 0.73), (0.87, 0.44), (0.58, 0.44)])
    return A

def garland(p0, p1, sag, n, cols=('d_yellow_stripe', 'd_sky_dots', 'd_cream_stars', 'd_teal_stripe', 'd_yellow_dots')):
    """Guirlande de fanions triangulaires + ampoules chaudes entre deux points (coordonnees Blender)."""
    A = Acc(); p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t); pts.append(q)
    A.polytube(pts, 0.012, 'white', sides=4)
    d = p1 - p0; d.z = 0; d.normalize()
    for i in range(n):
        t = (i + 0.5) / n; q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t)
        A.poly([q - d * 0.2, q + d * 0.2, q + V(0, 0, -0.5)], cols[i % len(cols)], double=True)
        if i % 3 == 0: A.sphere(0.09, q + V(0, 0, -0.6), 'glow_warm', seg=5, rings=3)
    return A

def fan(kind, rng):
    """Spectateur caricatural : tete enorme, yeux ecarquilles, bouche ouverte, sourcils, bras en l'air avec doigt de mousse, chapeau de fete, couronne ou fanion.
    Economie : yeux et mains en boites, pas de spheres sous 15 cm."""
    A = Acc(); skin = 'skin'; body = ('d_yellow_stripe', 'd_sky_dots', 'd_teal_stripe', 'd_cream_stars', 'd_yellow_dots')[kind % 5]
    A.box((0.34, 0.5, 0.5), (0, 0, 0.45), body)
    for s in (-1, 1):
        A.tube((0, s * 0.3, 0.6), (0.12, s * 0.45, 1.15), 0.07, body, seg=4, caps=False); A.box((0.13, 0.13, 0.13), (0.13, s * 0.46, 1.2), skin)
    if kind % 3 == 0: A.cone(0.12, 0.34, (0.14, 0.47, 1.45), 'd_yellow_stripe', seg=5, r2=0.03); A.box((0.1, 0.1, 0.25), (0.14, 0.47, 1.28), 'd_cream_stars')
    A.sphere((0.4, 0.43, 0.43), (0, 0, 1.05), skin, seg=8, rings=5)
    for s in (-1, 1):
        A.box((0.1, 0.17, 0.17), (0.34, s * 0.14, 1.1), 'white'); A.box((0.04, 0.08, 0.08), (0.4, s * 0.14, 1.1), 'rubber')
        A.box((0.05, 0.2, 0.05), (0.36, s * 0.14, 1.26), 'rubber', rot=(s * 0.4 * (1 if kind % 2 else -1), 0, 0))
    A.box((0.06, 0.2, 0.16), (0.39, 0, 0.88), 'rubber')
    if kind % 4 == 0: A.cone(0.2, 0.4, (0, 0, 1.45), 'd_yellow_dots', seg=6, r2=0.02)
    elif kind % 4 == 1: A.cyl(0.24, 0.26, 0.16, (0, 0, 1.43), 'd_yellow_stripe', seg=6)
    elif kind % 4 == 2: A.box((0.05, 0.4, 0.4), (0.32, 0, 1.45), 'd_navy_stars')
    return A

def free_seats():
    """Places des gradins que build_stands (pool_props) laisse vides : meme melange (graine 14), apres les 14 vrais fans et les 12 cartons."""
    seats = [(i, j) for i in range(4) for j in range(11)]; random.Random(14).shuffle(seats); return seats[26:]

def build_fans_extra(level, n=18):
    """Fans caricaturaux sur les places libres des gradins (nord) : 5 modeles, le reste en instances."""
    rng = random.Random(41); protos = {}; out = []
    for k, (i, j) in enumerate(free_seats()[:n]):
        x = -8.5 + j * 1.7 + rng.uniform(-0.15, 0.15); yb = -12.0 - 0.95 * i + 0.12; z = 0.5 * (i + 1) + 0.06; kind = k % 5
        # coordonnees du jeu : z jeu = -y Blender
        if kind not in protos:
            protos[kind] = mk(fan(kind, rng), 'fan_extra%d' % kind, x, -yb, yaw=PI / 2 + rng.uniform(-0.15, 0.15), outline=0.03, zone='Z2', level=level, y=z, scale=1.0); out.append(protos[kind])
        else: out.append(dup(protos[kind], x, -yb, yaw=PI / 2 + rng.uniform(-0.15, 0.15), y=z))
    return out
