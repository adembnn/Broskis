"""Gymnase v3 : la salle (terrain et decalques au sol, scene, toiture, rampe d'eclairage, decor des murs). Lot D (scene, decor, ferme, plafond).
Les murs en panneaux et les plinthes sont dans gym3_murs.py, le ring dans gym3_ring.py. Reperes, constantes et aides de geometrie : gym3_common.py.
"""
from gym3_common import *
from gym3_props_base import *
from gym3_props_fans import nigel, build_stage_fans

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
    for _ in range(60): RNG.choice((0, 2)); RNG.random()                       # le plancher de la scene est dans build_stage ; on consomme les memes tirages pour que les rotations de carreaux des murs restent identiques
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


# ================================================================== aides de geometrie du lot D (anneaux partages, rubans, fanions epais, projecteurs, prismes)
# Regle de conception (mesuree par gym3_checks.py) : deux faces de meme orientation qui se chevauchent doivent etre a plus de 12 mm l'une de l'autre, coque d'encre comprise (decalage de 20 mm sur les boites) ;
# on decale donc de >= 14 mm les dessus et dessous de boites voisines, on fait depasser les plaques minces d'au moins 14 mm, et les elements fins sont poses a 5 cm des murs.
pool_lib.GLOWS.setdefault('glow_halo', ('#FFDDA6', 1.0))      # halo doux autour des lentilles et des neons : creme ambre, 1,0 (le coeur reste en glow_lens 2,6)
WO = 0.05                                                     # retrait des objets muraux (m)

def wpos(wall, u, z, off=0.0):
    """Point a `off` m du mur (W, E, N, S), a l'abscisse u le long du mur (y Blender pour W/E, x pour N/S), a la hauteur z."""
    if wall == 'W': return V(-HX + off, u, z)
    if wall == 'E': return V(HX - off, u, z)
    if wall == 'N': return V(u, HZ - off, z)
    return V(u, -HZ + off, z)

def wnorm(wall):
    return {'W': V(1, 0, 0), 'E': V(-1, 0, 0), 'N': V(0, -1, 0), 'S': V(0, 1, 0)}[wall]

def wbox(A, wall, u, z, L, H, D, surf, off=WO, rot=(0, 0, 0)):
    """Boite posee sur un mur : L le long du mur, H en hauteur, D en profondeur, dos a `off` du mur."""
    c = wpos(wall, u, z, off + D / 2); A.box((D, L, H) if wall in ('W', 'E') else (L, D, H), c, surf, rot=rot)

def wdecal(A, wall, name, u, z, w, h, off=0.058):
    A.decal(name, wpos(wall, u, z, off), w, h, tuple(wnorm(wall)), up=(0, 0, 1))

def smooth_path(pts, n=4):
    """Catmull-Rom : n points par segment (pour des cables sans coudes)."""
    pts = [Vector(p) for p in pts]; out = []
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1]); return out

def rope(A, pts, r, surf, sides=6, caps=True):
    """Tube continu le long d'une polyligne : anneaux a sommets partages (aucun joint ouvert, aucun coude brise), transport parallele du repere."""
    bm = A.bm; pts = [Vector(p) for p in pts]; n = len(pts)
    tans = []
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; t.normalize(); tans.append(t)
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    u = tans[0].cross(ref); u.normalize(); rings = []
    for p, t in zip(pts, tans):
        u = u - t * u.dot(t); u.normalize(); v = t.cross(u); v.normalize()
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * j / sides) + v * math.sin(2 * math.pi * j / sides)) * r) for j in range(sides)])
    faces = [bm.faces.new((rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j])) for i in range(n - 1) for j in range(sides)]
    if caps: faces += [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    bmesh.ops.recalc_face_normals(bm, faces=faces); A._uv_box(faces, surf); return faces

def ribbon(A, pts, h, th, surf, closed=False):
    """Ruban vertical (rubalise, cordon) : bande de hauteur h et d'epaisseur th le long d'une polyligne, anneaux partages ; ouvert (bouts fermes) ou ferme en boucle."""
    bm = A.bm; pts = [Vector(p) for p in pts]; n = len(pts); rings = []
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % n] - pts[(i - 1) % n]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]); t.z = 0; t.normalize(); nn = Vector((-t.y, t.x, 0)) * (th / 2); hz = Vector((0, 0, h / 2))
        rings.append([bm.verts.new(p + nn + hz), bm.verts.new(p + nn - hz), bm.verts.new(p - nn - hz), bm.verts.new(p - nn + hz)])
    if closed: rings.append(rings[0])
    faces = [bm.faces.new((rings[i][j], rings[i][(j + 1) % 4], rings[i + 1][(j + 1) % 4], rings[i + 1][j])) for i in range(len(rings) - 1) for j in range(4)]
    if not closed: faces += [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    bmesh.ops.recalc_face_normals(bm, faces=faces); A._uv_box(faces, surf); return faces

def pennant(A, p, d, w, hgt, th, surf):
    """Fanion triangulaire avec epaisseur (prisme), pendu sous le point p d'une ficelle de direction horizontale d."""
    bm = A.bm; d = Vector(d); d.z = 0; d.normalize(); nn = Vector((-d.y, d.x, 0)) * (th / 2)
    top = [p - d * (w / 2), p + d * (w / 2), p + Vector((0, 0, -hgt))]
    f = [bm.verts.new(q + nn) for q in top]; b = [bm.verts.new(q - nn) for q in top]
    faces = [bm.faces.new(f), bm.faces.new(b[::-1])] + [bm.faces.new((f[i], f[(i + 1) % 3], b[(i + 1) % 3], b[i])) for i in range(3)]
    bmesh.ops.recalc_face_normals(bm, faces=faces); A._uv_box(faces, surf)

def garland(A, p0, p1, sag, n, w=0.55, hgt=0.62, th=0.035, r=0.045, cols=('yellow', 'green', 'navy', 'cream'), steps_=None):
    """Guirlande de fanions epais : ficelle (tube de 9 cm de diametre, lisible a 832 x 384) en chainette et n fanions de w x hgt."""
    p0, p1 = Vector(p0), Vector(p1); m = steps_ or max(8, n // 2)
    def at(t):
        q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t); return q
    rope(A, [at(i / m) for i in range(m + 1)], r, 'cream', sides=5)
    d = p1 - p0; d.z = 0
    for i in range(n):
        t = (i + 0.5) / n; q = at(t)
        pennant(A, q + Vector((0, 0, 0.012)), d, w, hgt, th, cols[i % len(cols)])

def prism(A, prof, y0, y1, surf):
    """Prisme droit : profil polygonal (x, z) extrude de y0 a y1 (marches de scene)."""
    bm = A.bm; f0 = [bm.verts.new(V(x, y0, z)) for x, z in prof]; f1 = [bm.verts.new(V(x, y1, z)) for x, z in prof]; n = len(prof)
    faces = [bm.faces.new(f0), bm.faces.new(f1[::-1])] + [bm.faces.new((f0[i], f0[(i + 1) % n], f1[(i + 1) % n], f1[i])) for i in range(n)]
    bmesh.ops.recalc_face_normals(bm, faces=faces); A._uv_box(faces, surf)

def cbox(A, size, loc, surf, c=0.04, rot=(0, 0, 0)):
    """Boite a arretes chanfreinees de c (geometrie, pas de modificateur) : le biseau ne touche que les boites qui le demandent, pas les cordes ni les spheres."""
    n0 = len(A.bm.verts); A.box(size, loc, surf, rot=rot); A.bm.verts.ensure_lookup_table()
    new = [A.bm.verts[i] for i in range(n0, len(A.bm.verts))]; edges = list({e for v in new for e in v.link_edges})
    bmesh.ops.bevel(A.bm, geom=edges, offset=c, segments=1, affect='EDGES', clamp_overlap=True)

def ring_disc(A, c, d, r_in, r_out, surf, seg=12):
    """Anneau plat (halo) normal a d, centre c : une face par secteur, visible de face seulement."""
    bm = A.bm; d = Vector(d).normalized(); ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = ref.cross(d); u.normalize(); v = d.cross(u); v.normalize()
    ri = [bm.verts.new(c + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r_in) for j in range(seg)]
    ro = [bm.verts.new(c + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r_out) for j in range(seg)]
    faces = [bm.faces.new((ri[j], ro[j], ro[(j + 1) % seg], ri[(j + 1) % seg])) for j in range(seg)]
    bm.normal_update()
    for f in faces:
        if f.normal.dot(d) < 0: f.normal_flip()
    A._uv_box(faces, surf)

def spot(A, p, d, rc=0.28, body='yellow'):
    """Projecteur : corps octogonal, culot, lentille emissive (glow_lens) de 5 cm et halo en anneau (glow_halo) entre la face du corps et celle de la lentille.
    Plans de face (le long de l'axe, depuis le centre p) : corps 0,40 ; halo 0,425 ; lentille 0,45 (ecarts de 25 mm)."""
    p = Vector(p); d = Vector(d).normalized()
    A.tube(p - d * 0.3, p + d * 0.4, rc, body, seg=6)
    A.tube(p - d * 0.3, p - d * 0.6, rc * 0.64, 'steel', seg=5)
    A.tube(p + d * 0.4, p + d * 0.45, rc * 0.82, 'glow_lens', seg=8)
    ring_disc(A, p + d * 0.425, d, rc * 0.6, rc * 1.45, 'glow_halo', seg=10)

# ================================================================== scene au sud (rideau = entree des adversaires)
def curtain(A, x_a, x_b, y0, z0, z1, key, amp=0.14, panel_w=2.0, per_seg=8, period=1.0):
    """Rideau plisse : grille a sommets partages (lissee par build_stage), plis en cosinus de periode 1 m ; chaque panneau de 2 m lit la case en entier (4 rayures de 0,5 m),
    donc les rayures coincident avec les creux et les cretes (aucun cisaillement, aucun joint, pas de miroir). Normale vers +y (le public)."""
    bm = A.bm; k, rect = pool_lib.resolve(key); si = A._slot(k); W = pool_lib.IMGSIZE.get(k, 1024); x0r, y0r, wr, hr = rect
    npan = int(round((x_b - x_a) / panel_w)); N = npan * per_seg; dx = panel_w / per_seg
    cols = []
    for i in range(N + 1):
        x = x_a + i * dx; y = y0 + amp * math.cos(2 * math.pi * (x - x_a) / period)
        cols.append((bm.verts.new(V(x, y, z0)), bm.verts.new(V(x, y, z1)), x))
    def uv(u, v): return ((x0r + (0.004 + 0.992 * u) * wr) / W, 1 - (y0r + (0.004 + 0.992 * v) * hr) / W)
    for i in range(N):
        lo, hi = cols[i], cols[i + 1]; a = i % per_seg
        f = bm.faces.new((hi[0], lo[0], lo[1], hi[1])); f.material_index = si
        ulo = 1 - a / per_seg; uhi = 1 - (a + 1) / per_seg
        for l, (u, v) in zip(f.loops, ((uhi, 1), (ulo, 1), (ulo, 0), (uhi, 0))): l[A.uvl].uv = uv(u, v)

def build_stage():
    """Scene : plancher a planches regulieres (exactement 1 case de bois par carreau), contremarche epaisse a pilastres et rampe d'ampoules, marches en un seul prisme,
    rideaux plisses (grille a sommets partages, rayures de la case alignees sur les plis, aucun joint), fans en carton sur socle, guirlande de fanions epais sur deux mats."""
    A = Acc(); S = STAGE_Y
    # contremarche epaisse (contour a la silhouette), jupes laterales, nez de scene marine
    cbox(A, (20.0, 0.3, S - 0.14), (0, -13.15, (S - 0.14) / 2), 'green')
    cbox(A, (20.0, 0.26, 0.18), (0, -13.09, S - 0.05), 'navy', c=0.03)
    for sx in (-1, 1): A.box((0.2, 2.6, S - 0.265), (sx * 9.9, -14.6, 0.085 + (S - 0.265) / 2), 'green')
    for px in (-8.75, -6.25, -3.75, -1.25, 1.25, 3.75, 6.25, 8.75):                       # pilastres : relief de la facade
        A.box((0.36, 0.12, 0.955), (px, -13.0, 0.5225), 'navy')              # de 4,5 cm a 1,00 m : les chanfreins de ses coins ne tombent pas dans les plans de ceux de la contremarche
    for k in range(9):                                                                     # rampe d'ampoules sur le nez de scene (la moitie basse mord dans le nez)
        A.sphere(0.12, (-9.0 + 2.25 * k, -13.09, S + 0.1), 'glow_halo', seg=6, rings=4)
    # plancher : planches le long de la scene ; chaque carreau lit la case de bois en entier (3 planches), donc les joints sont reguliers tous les 0,32 m
    ys = [-15.9 + 2.9 * i / 3 for i in range(4)]
    for i in range(-10, 10):
        for j in range(3):
            A.quad_uv([V(i, ys[j], S), V(i + 1, ys[j], S), V(i + 1, ys[j + 1], S), V(i, ys[j + 1], S)], 'wood', [(0.12, 0.003), (0.88, 0.003), (0.88, 0.997), (0.12, 0.997)])
    # marches : un prisme par cote (3 marches de 0,4 m)
    prof = [(10.0, 0.045), (11.2, 0.045), (11.2, 0.4), (10.8, 0.4), (10.8, 0.8), (10.4, 0.8), (10.4, S), (10.0, S)]
    prism(A, prof, -15.2, -13.0, 'wood'); prism(A, [(-x, z) for x, z in prof], -15.2, -13.0, 'wood')
    # cadre d'avant-scene : colonnes (reculees pour ne pas etre dans le plan du manteau), manteau, rail du rideau de fond sur bras
    for sx in (-1, 1):
        cbox(A, (0.5, 0.5, 5.23), (sx * 9.9, -14.75, S + 2.585), 'green')
        A.tube((sx * 9.9, -14.9, S + 4.9), (sx * 9.9, -15.85, S + 5.25), 0.04, 'steel', seg=6)
    cbox(A, (20.0, 0.4, 1.0), (0, -14.6, S + 4.9), 'green')
    A.decal('valance', (0, -14.4, S + 4.9), 6.6, 1.0, (0, 1, 0), up=(0, 0, 1))
    rope(A, [V(-9.9, -15.85, S + 5.25), V(9.9, -15.85, S + 5.25)], 0.05, 'steel', sides=6)
    # rideaux plisses
    curtain(A, -10.0, 10.0, -15.85, S, S + 5.3, 'curtain_back')
    for sx in (-1, 1):
        curtain(A, 1.5 if sx > 0 else -9.5, 9.5 if sx > 0 else -1.5, -14.55, S, S + 4.6, 'curtain')
        rope(A, [V(sx * 1.45, -14.45, S + 4.7), V(sx * 1.45, -14.45, S - 0.04)], 0.035, 'yellow', sides=8)     # passepoil jaune le long du bord du rideau
    # lampadaire de coulisse et fans en carton sur socle
    A.cyl(0.25, 0.25, 0.08, (-7.4, -15.45, S + 0.01), 'steel', seg=10); A.cyl(0.06, 0.06, 3.2, (-7.4, -15.45, S + 1.65), 'steel', seg=8); A.sphere(0.2, (-7.4, -15.45, S + 3.3), 'glow_warm', seg=8, rings=6)
    fans = []                                                                                  # 6 cartons epais (lot B : build_stage_fans) debout sur le plancher, face au public ; plus de decalque, de socle ni de piquet
    for k, (cx_, cy_, ss, fl) in enumerate(((-6.2, -14.0, 1.15, False), (-4.4, -13.95, 1.0, True), (-2.9, -14.05, 1.1, False), (3.0, -14.0, 1.05, True), (5.0, -13.95, 1.15, False), (7.2, -14.05, 1.0, True))):
        fans.append(((k * 3 + 1) % 16, cx_, cy_, S, 1.2 * ss, fl, math.pi))
    for sx in (-1, 1): A.cyl(0.06, 0.06, 4.83, (sx * 9.8, -13.6, S + 2.385), 'steel', seg=8)
    garland(A, V(-9.8, -13.6, S + 4.3), V(9.8, -13.6, S + 4.3), 0.4, 14, steps_=8)       # sous le manteau (S + 4,4) : les fanions ne cachent pas l'affiche du manteau
    ob = A.build('stage', coll='Stage', kind='static', mass=0, collider='box', smooth=False)
    build_stage_fans(fans, name='stage_fans')
    terr = {i for i, m in enumerate(ob.data.materials) if m and m.name == 'M_terrain'}
    for p in ob.data.polygons:
        if p.material_index in terr: p.use_smooth = True                                  # plis lisses ; le reste de la scene reste a facettes
    return ob

# ================================================================== toiture : fermes, pannes, plafond a caissons, conduit, neons a halo
TRUSS_X = [-14.0, -7.0, 0.0, 7.0, 14.0]

def build_roof():
    """Charpente trapue : 5 fermes de 32 m (membrures continues claires, diagonales plus fines), 3 pannes, un conduit sur colliers, 12 neons a halo sur tiges jusqu'au plafond ;
    plafond a part : dalle marine, grandes poutres (7 m d'entraxe) et petites poutres croisees : caissons de 3,5 x 4 m."""
    A = Acc(); yt, yb = 8.7, 7.2
    for x in TRUSS_X:
        nodes = steps(-HZ + 0.4, HZ - 0.4, 5.4)
        rope(A, [V(x, -nodes[0], yt), V(x, -nodes[-1], yt)], 0.14, 'steel', sides=6); rope(A, [V(x, -nodes[0], yb), V(x, -nodes[-1], yb)], 0.14, 'steel', sides=6)      # membrures droites : deux points suffisent
        for i in range(len(nodes) - 1):
            za, zb = nodes[i], nodes[i + 1]
            if i % 2 == 0: A.tube(V(x, -za, yt), V(x, -zb, yb), 0.04, 'navy', seg=5)
            else: A.tube(V(x, -za, yb), V(x, -zb, yt), 0.04, 'navy', seg=5)
        for zz in nodes[::2]: A.tube(V(x, -zz, yb), V(x, -zz, yt), 0.06, 'navy', seg=7)
    for z in (-12.0, 0.0, 12.0): rope(A, [V(-HX + 0.3, -z, yt + 0.15), V(HX - 0.3, -z, yt + 0.15)], 0.12, 'steel', sides=8)
    A.cyl(0.55, 0.55, 36.0, (0, -12.8, 6.6), 'navy', rot=(0, math.pi / 2, 0), seg=10)
    for x in TRUSS_X: A.box((0.16, 1.5, 0.12), (x, -12.8, 7.17), 'steel')                # colliers du conduit
    for r, z in enumerate((-8.7, 0.0, 8.7)):                                              # 12 neons de plafond (1 clignote : verdatre)
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            fl = (r == 1 and c == 2)
            A.box((2.4, 0.5, 0.22), (x, -z, 6.55), 'rubber')
            A.box((2.7, 0.62, 0.04), (x, -z, 6.42), 'glow_halo')                           # halo : plaque plus large et plus sombre sous le boitier (plans espaces de 20 mm : coque comprise)
            A.box((2.2, 0.34, 0.04), (x, -z, 6.38), 'glow_flick' if fl else 'glow_white')   # tube : plus bas que le halo
            for dx in (-0.6, 0.6): A.tube((x + dx, -z, 6.6), (x + dx, -z, HH + 0.12), 0.02, 'rubber', seg=3)
    ob = A.build('roof', coll='Roof', kind='static', mass=0, collider='none', outline=0.035)
    C = Acc()
    C.box((2 * HX, 2 * HZ, 0.1), (0, 0, HH + 0.11), 'navy')
    for x in (-17.0, -10.5, -3.5, 3.5, 10.5, 17.0): C.box((0.4, 2 * HZ - 0.4, 0.3), (x, 0, HH - 0.07), 'steel')
    for z in (-12.2, -8.2, -4.2, 0.0, 4.2, 8.2, 12.2): C.box((2 * HX - 0.4, 0.3, 0.215), (0, z, HH - 0.0125), 'steel')
    cl = C.build('ceiling', coll='Roof', kind='static', mass=0, collider='none', outline=-1)
    return ob, None, cl

def build_rig():
    """Rampe d'eclairage de Nigel au-dessus du ring (a 6 m) : cadre carre de fermes (membrures continues), 4 tiges de suspension jusqu'au plafond, 8 projecteurs a halo, 2 guirlandes de fanions epais."""
    A = Acc(); yt, yb = 6.3, 5.7; R = 9.3
    pts = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for k, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
        dz = 0.03 if k in (0, 2) else 0.0                                                # les cotes selon x sont decales de 3 cm : leurs faces ne se confondent pas avec celles des cotes selon y aux coins
        rope(A, [V(a[0], a[1], yt + dz), V(b[0], b[1], yt + dz)], 0.1, 'steel', sides=6); rope(A, [V(a[0], a[1], yb + dz), V(b[0], b[1], yb + dz)], 0.1, 'steel', sides=6)
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 3.1)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            pa = V(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, 0); pb = V(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, 0)
            sd = V(b[0] - a[0], b[1] - a[1], 0).normalized(); off = V(-sd.y, sd.x, 0) * (0.02 * (i % 2))                  # une diagonale sur deux decalee de 2 cm : leurs faces exterieures ne se confondent pas aux noeuds
            A.tube(V(pa.x, pa.y, (yb if i % 2 else yt) + dz) + off, V(pb.x, pb.y, (yt if i % 2 else yb) + dz) + off, 0.04, 'steel', seg=5)
    for (px, py) in pts:
        A.tube(V(px, py, yb - 0.2), V(px, py, yt + 0.2), 0.12, 'steel', seg=8)
        rope(A, [V(px, py, yt), V(px, py, HH + 0.12)], 0.05, 'steel', sides=8)
    cans = []
    for (px, py) in ((-4.0, -R), (4.0, -R), (R, -4.0), (R, 4.0), (4.0, R), (-4.0, R), (-R, 4.0), (-R, -4.0)):
        p = V(px, py, yb - 0.2); tgt = V(px * 0.15, py * 0.15, RING_Y); d = (tgt - p).normalized()
        spot(A, p, d); A.tube(V(p.x, p.y, yb), p, 0.04, 'steel', seg=5)
        cans.append(p)
    garland(A, V(R, R, yt - 0.14), V(R, -R, yt - 0.14), 0.5, 8, steps_=6)
    garland(A, V(-R, R, yt - 0.14), V(-R, -R, yt - 0.14), 0.5, 8, steps_=6)
    A.build('ring_rig', coll='Rig', kind='static', mass=0, collider='none', outline=0.035)
    return cans

# ================================================================== decor de murs : tableau, banderoles, fresque, sono, cordon, guirlandes
def small_trophy(A, c):
    """Coupe de 33 cm posee en c (point du dessus de l'etagere) : socle, tige, coupe ; chaque piece mord de 5 mm dans la precedente."""
    c = Vector(c)
    A.cyl(0.1, 0.1, 0.05, c + V(0, 0, 0.02), 'yellow', seg=6); A.cyl(0.035, 0.035, 0.14, c + V(0, 0, 0.105), 'yellow', seg=5); A.cyl(0.14, 0.07, 0.16, c + V(0, 0, 0.25), 'yellow', seg=7)

def clock(A, wall, u, z=4.1, mins=2, hours=7.17):
    """Horloge arretee (7 h 10) : bague marine, cadran creme qui depasse de 2 cm, 2 aiguilles enfoncees dans le cadran (minutes 0,115 / 0,195 ; heures 0,095 / 0,17).
    Profondeurs depuis le mur (dos / face) : bague 0,05 / 0,11 ; cadran 0,07 / 0,13 ; aiguilles 0,095 / 0,17 : tous les plans de meme sens sont a 18 mm au moins les uns des autres, coque d'encre comprise."""
    s = 1 if wall == 'W' else -1
    A.cyl(0.46, 0.46, 0.06, wpos(wall, u, z, 0.08), 'navy', rot=(0, math.pi / 2, 0), seg=16)
    A.cyl(0.40, 0.40, 0.06, wpos(wall, u, z, 0.10), 'cream', rot=(0, math.pi / 2, 0), seg=16)
    for ang, L, w, d0, d1 in ((mins / 60 * 2 * math.pi, 0.3, 0.035, 0.115, 0.195), (hours / 12 * 2 * math.pi, 0.2, 0.05, 0.095, 0.17)):
        dy, dz = s * math.sin(ang), math.cos(ang); c = wpos(wall, u, z, (d0 + d1) / 2) + V(0, dy * L / 2, dz * L / 2)
        A.box((d1 - d0, w, L), c, 'rubber', rot=(math.atan2(-dy, dz), 0, 0))

def build_set_dressing():
    A = Acc(); rng = random.Random(15); S = STAGE_Y
    # tableau d'affichage (mur nord) : caisson, barre de tete, decalque a 12 mm de la face, deux fils jusqu'au plafond
    wbox(A, 'N', 0, 5.9, 5.5, 2.5, 0.3, 'steel'); wbox(A, 'N', 0, 7.22, 5.9, 0.16, 0.2, 'steel', off=0.1)
    wdecal(A, 'N', 'scoreboard', 0, 5.9, 5.3, 2.3, off=0.35)
    for sx in (-2.6, 2.6): rope(A, [V(sx, HZ - 0.2, 7.22), V(sx * 1.04, HZ - 0.2, 8.9)], 0.022, 'steel', sides=5)
    # banderoles de club, fresque : decalques poses a 7 cm des murs
    kinds = ['banner_champs', 'banner_b', 'flag_a', 'banner_c', 'flag_b', 'banner_d', 'banner_e']
    for i, z in enumerate((-14.0, -11.0, -5.0, -2.0, 1.0, 4.0, 7.5, 10.5, 13.5)): wdecal(A, 'W', kinds[(i + 2) % 7], -z, 5.6, 1.4, 2.5)
    for i, z in enumerate((-14.0, -11.0, -8.0, 7.0, 10.0, 13.0, -5.0, 5.0)): wdecal(A, 'E', kinds[i % 7], -z, 5.6, 1.4, 2.5)
    wdecal(A, 'E', 'muskrat', 0.0, 3.6, 6.4, 4.8)
    for i, x in enumerate((-16.5, -14.0, 14.0, 16.5)): wdecal(A, 'S', kinds[(i + 1) % 7], x, 5.6, 1.4, 2.5)
    for i, x in enumerate((-16.5, -14.0, -11.5, -8.5, 8.5, 11.5, 14.0, 16.5)): wdecal(A, 'N', kinds[(i + 3) % 7], x, 5.2, 1.4, 2.5)
    # ballons de la scene : lestes par un petit bloc sur le plancher, ficelles qui entrent dans le ballon et dans le bloc
    for (bx, cols) in ((-9.7, ('yellow', 'green', 'navy')), (9.2, ('navy', 'yellow', 'green'))):
        A.box((0.32, 0.32, 0.25), (bx, -14.0, S + 0.095), 'wood')
        for k, cn in enumerate(cols):
            px, pz = bx + (k - 1) * 0.35, S + 4.0 + 0.5 * (k % 2)
            A.sphere(0.32, (px, -14.0, pz), cn, seg=10, rings=7); rope(A, [V(px, -14.0, pz - 0.3), V(bx, -14.0, S + 0.2)], 0.02, 'cream', sides=4)
    # etagere a trophees (mur est) : fond, trois planches en retrait de 2 cm, six coupes
    wbox(A, 'E', 12.5, 2.1, 1.7, 1.8, 0.06, 'cream')
    for zz in (1.45, 2.1, 2.75): wbox(A, 'E', 12.5, zz, 1.76, 0.06, 0.38, 'cream', off=0.07)
    for zz in (1.48, 2.13):
        for tu in (-0.55, 0.0, 0.55): small_trophy(A, wpos('E', 12.5 + tu, zz, 0.3))
    # bancs de touche (mur est) : assise, pieds retraits, dossier decale de 3 cm
    for yy in (6.0, -13.0):
        A.box((0.5, 1.9, 0.1), (HX - 1.3, yy, 0.5), 'wood'); A.box((0.1, 1.86, 0.55), (HX - 1.07, yy, 0.82), 'green')
        for dy in (-0.8, 0.8): A.box((0.4, 0.1, 0.45), (HX - 1.3, yy + dy, 0.26), 'steel')
    # projecteurs de mur : plaque, bras, projecteur a halo (le culot reste a 35 cm du mur)
    for wall, u in (('E', -4.8), ('E', 11.2), ('W', 12.0), ('W', -12.8)):
        pc = wpos(wall, u, 4.6, 0.9); dd = wnorm(wall) * 0.9 + V(0, 0, -0.45)
        wbox(A, wall, u, 4.9, 0.3, 0.3, 0.06, 'steel'); A.tube(wpos(wall, u, 4.9, 0.1), pc, 0.04, 'steel', seg=6); spot(A, pc, dd, rc=0.22)
    # manivelles des paniers (caisson, bras, bouton) et cables jusqu'aux paniers
    for wall in ('W', 'E'):
        wbox(A, wall, 0, 1.7, 0.3, 0.35, 0.2, 'steel')
        rope(A, [wpos(wall, 0, 1.7, 0.2), wpos(wall, 0.14, 1.58, 0.36)], 0.025, 'yellow', sides=5)
        A.cyl(0.06, 0.06, 0.03, wpos(wall, 0, 1.78, 0.26), 'cream', rot=(0, math.pi / 2, 0), seg=8)
        rope(A, smooth_path([wpos(wall, 0, 1.85, 0.2), wpos(wall, 0, 7.0, 0.2), wpos(wall, 0, 8.2, 1.2), wpos(wall, 0, 8.6, 2.5)], 3), 0.02, 'rubber', sides=4)
    # affiches de Nigel
    wdecal(A, 'W', 'poster_nigel', 6.6, 1.95, 1.0, 1.45); wdecal(A, 'E', 'poster_nigel', -13.5, 1.9, 1.0, 1.45)
    # projecteur de poursuite de Nigel (cote sud-est) : trepied, colonne, lampe a halo
    fx, fy = 16.4, -13.2
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4; fx_, fy_ = fx + 0.8 * math.cos(a), fy + 0.8 * math.sin(a)
        rope(A, [V(fx, fy, 1.7), V(fx_, fy_, 0.03)], 0.05, 'steel', sides=5); A.cyl(0.1, 0.1, 0.04, (fx_, fy_, 0.03), 'rubber', seg=8)
    A.tube((fx, fy, 1.6), (fx, fy, 2.05), 0.035, 'steel', seg=6)
    spot(A, V(fx, fy, 2.2), V(0.0, 0.0, 1.9) - V(fx, fy, 2.2), rc=0.2, body='steel')
    # horloges arretees a 7 h 10, panneaux de liege a notes en relief, gaine electrique et boitiers, prises
    clock(A, 'W', -5.75); clock(A, 'E', 6.4)
    for wall, u in (('W', 5.0), ('E', -11.5)):
        wbox(A, wall, u, 2.5, 2.0, 1.2, 0.06, 'wood'); wbox(A, wall, u, 2.5, 1.86, 1.06, 0.04, 'cardboard', off=0.09)      # dos / face : cadre 0,05 / 0,11, liege 0,09 / 0,13, notes 0,075 / 0,15
        for k in range(7):
            yy = u - 0.75 + (k % 4) * 0.5 + rng.uniform(-0.05, 0.05); zz = 2.2 + (k // 4) * 0.5 + rng.uniform(-0.05, 0.1)
            wbox(A, wall, yy, zz, 0.3, 0.36, 0.075, ('cream', 'yellow', 'cream', 'navy', 'cream', 'green', 'yellow')[k], off=0.075, rot=(rng.uniform(-0.12, 0.12), 0, 0))
    for wall in ('W', 'E'):
        rope(A, [wpos(wall, -13.0, 3.3, 0.14), wpos(wall, 13.0, 3.3, 0.14)], 0.035, 'steel', sides=6)
        for u in (-10.0, -3.0, 4.0, 11.0):
            wbox(A, wall, u, 3.3, 0.16, 0.2, 0.14, 'steel'); rope(A, [wpos(wall, u, 3.3, 0.12), wpos(wall, u, 1.6, 0.12)], 0.02, 'steel', sides=5)
    for wall, u in (('W', 6.0), ('E', -4.4)):
        wbox(A, wall, u, 1.55, 0.14, 0.2, 0.08, 'yellow'); A.cyl(0.035, 0.035, 0.03, wpos(wall, u, 1.58, 0.135), 'rubber', rot=(0, math.pi / 2, 0), seg=8)
    # fontaine a eau (mur ouest) : pied, cuvette qui mord de 1 cm dans le pied, bec, bouton
    wbox(A, 'W', 4.4, 0.41, 0.5, 0.82, 0.34, 'cream'); wbox(A, 'W', 4.4, 0.9, 0.6, 0.18, 0.48, 'steel', off=0.07)
    rope(A, smooth_path([wpos('W', 4.4, 0.98, 0.25), wpos('W', 4.4, 1.12, 0.25), wpos('W', 4.4, 1.16, 0.4)], 3), 0.03, 'steel', sides=5)
    A.cyl(0.1, 0.1, 0.03, wpos('W', 4.4, 0.93, 0.56), 'steel', rot=(0, math.pi / 2, 0), seg=10)
    # rallonge jaune (prise murale ouest -> pied des marches de la scene), rampes de cable et multiprise
    ext = [wpos('W', -12.4, 0.5, 0.25), wpos('W', -12.4, 0.03, 0.3), V(-17.2, -13.0, 0.03), V(-15.0, -13.6, 0.03), V(-13.0, -14.3, 0.03), V(-11.4, -14.1, 0.03)]
    wbox(A, 'W', -12.4, 0.5, 0.14, 0.2, 0.1, 'yellow', off=0.2)
    rope(A, smooth_path(ext, 5), 0.028, 'yellow', sides=6)
    A.box((0.36, 0.09, 0.06), (-15.0, -13.6, 0.065), 'cream', rot=(0, 0, -0.35)); A.box((0.9, 0.34, 0.07), (-13.2, -14.0, 0.07), 'yellow', rot=(0, 0, -0.55))
    # cordon de la zone des juges : 4 poteaux a socle lourd, ruban jaune de 14 cm (lisible a 832 x 384) sur les quatre cotes
    posts = [(-2.4, -10.8), (2.4, -10.8), (2.4, -8.2), (-2.4, -8.2)]
    for (x, y) in posts:
        A.cyl(0.22, 0.22, 0.05, (x, y, 0.035), 'steel', seg=12); A.cyl(0.04, 0.04, 0.96, (x, y, 0.535), 'steel', seg=8); A.sphere(0.08, (x, y, 1.04), 'yellow', seg=8, rings=5)
    loop = []
    for (a, b) in zip(posts, posts[1:] + posts[:1]):
        pa = V(a[0], a[1], 0.86); pb = V(b[0], b[1], 0.86); loop += [pa, (pa + pb) / 2 + V(0, 0, -0.05)]
    ribbon(A, loop, 0.14, 0.02, 'yellow', closed=True)                          # un seul ruban ferme sur les quatre poteaux (anneaux partages : aucun bout ouvert)
    # guirlandes de fanions epais d'un mur a l'autre, accrochees a des pitons de mur
    for yy, zz in ((13.4, 6.6), (-11.4, 6.6)):
        wbox(A, 'W', yy, zz, 0.25, 0.25, 0.12, 'steel'); wbox(A, 'E', yy, zz, 0.25, 0.25, 0.12, 'steel')
        garland(A, wpos('W', yy, zz, 0.11), wpos('E', yy, zz, 0.11), 0.75, 18, steps_=10)
    # Nigel (static), debout derriere sa cabine
    A.build('set_dressing', coll='Static', kind='static', mass=0, collider='none', outline=OL)
    N = Acc(); nigel(N, V(13.8, 9.8, 0.0), yaw_to((13.8, -9.8), (0, 0)))              # objet a part : nigel() (gym3_props_fans.py, lot B) a ses propres pieces, comptees a part
    N.build('nigel', coll='Static', kind='static', mass=0, collider='none', outline=OL)
