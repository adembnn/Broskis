"""Gymnase v3 : le ring (16 m, tablier a +1,13 m) : structure, poteaux, cordes. Lot C (ring).

Reprise complete du lot C (defauts D10 a D13 de l'audit) :
  * aucun calque pose a quelques millimetres d'une surface : le dessus du tablier est UN seul maillage plan decoupe par triangulation contrainte
    (toile rayee, bordure, etoile, cercle) ; seuls les decalques de texte et les traces d'usure restent poses, a 12 mm exactement (convention du depot) ;
  * tablier = jupe d'un seul tenant a coins arrondis (sans coupe par le coin), boudin de bord balaye en boucle, plinthe jaune, plis de toile, banniere centree sur chaque face ;
  * coussins de poteau = un seul volume arrondi ; ballons = sphere 16 x 10 a reflet et croissant (UV par sommet, frontieres lisses) ;
  * cordes = tubes de 10 pans balayes d'un seul trait (aucun joint), contour d'encre, manchons dores aux poteaux, bagues marine.
Les tons sont lus dans les cases de props.png (3 tons) ; l'UV est calcule par SOMMET a partir de la normale : la frontiere entre deux tons passe a l'interieur des faces, donc courbe et lisse.
"""
from gym3_common import *
from gym3_props_base import *
from mathutils.geometry import delaunay_2d_cdt

# ================================================================== cotes du ring
HALF = 8.0                  # demi-cote de la jupe (16 m de cote)
POST = 7.7                  # axe des poteaux et des cordes
RAIL = 7.97                 # axe du boudin de bord
PAD = 0.28                  # demi-largeur du coussin de poteau
ROPE_R = 0.055              # rayon des cordes
ROPE_SAG = (0.31, 0.29, 0.27)  # fleche de chaque corde au milieu d'un cote : le rang du bas passe sous le cadre de la camera de jeu (g1)
ROPE_Z = (0.42, 0.78, 1.12) # hauteur des trois cordes au-dessus du tablier
UP = (0.0, 0.0, 1.0)

def wobble(a, k=1.0):
    return k * (0.06 * math.sin(3 * a + 1.3) + 0.04 * math.sin(7 * a + 0.4) + 0.03 * math.sin(11 * a))

# ================================================================== outils : UV par sommet, primitives arrondies, balayages
def _tone_v(d, hi, lo, vmax):
    """Position verticale dans la case a 3 tons : 0,25 = frontiere clair/base, 0,75 = frontiere base/ombre ; lineaire entre les deux."""
    return min(vmax, max(0.04, 0.25 + (hi - d) / (hi - lo) * 0.5))

def new_acc():
    """Accumulateur avec la couche `flat` creee d'avance (ajouter une couche apres coup invalide les faces deja creees)."""
    A = Acc(); A.bm.faces.layers.int.new('flat'); return A

def mark_flat(A, faces):
    lay = A.bm.faces.layers.int.get('flat')
    for f in faces: f[lay] = 1

def tone_uv(A, faces, surf, L=UP, flat=(), hi=0.5, lo=-0.5, vmax=0.96):
    """UV par sommet : le ton de chaque coin vient de la normale lissee du sommet (faces `flat` : normale de la face), donc le trait entre deux tons est une courbe lisse a l'interieur des faces."""
    key, rect = pool_lib.resolve(surf); si = A._slot(key); W = IMGSIZE.get(key, 1024)
    A.bm.normal_update(); L = Vector(L).normalized(); fs = set(faces); flat = set(flat)
    if surf == 'rubber': vmax = min(vmax, 0.66)
    for f in faces:
        f.material_index = si
        for l in f.loops:
            if rect is None: l[A.uvl].uv = (0.5, 0.5); continue
            if f in flat: n = f.normal.copy()
            else:
                n = Vector((0, 0, 0))
                for g in l.vert.link_faces:
                    if g in fs and g not in flat: n += g.normal
                n = n.normalized() if n.length > 1e-9 else f.normal.copy()
            x, y, w, h = rect
            l[A.uvl].uv = ((x + 0.5 * w) / W, 1 - (y + _tone_v(n.dot(L), hi, lo, vmax) * h) / W)

def rbox(A, size, loc, surf, r=0.04, seg=2, yaw=0.0, L=UP):
    """Boite a aretes arrondies (biseau a `seg` segments), faces planes en ombrage plat, aretes lissees."""
    res = bmesh.ops.create_cube(A.bm, size=1.0)
    bmesh.ops.transform(A.bm, matrix=Matrix.Diagonal((size[0], size[1], size[2], 1.0)), verts=res['verts'])
    edges = list({e for v in res['verts'] for e in v.link_edges})
    b = bmesh.ops.bevel(A.bm, geom=edges, offset=r, offset_type='OFFSET', segments=seg, profile=0.5, affect='EDGES')
    A.bm.normal_update()
    faces = list(A._faces(b['verts']))
    flat = [f for f in faces if max(abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)) > 0.9999]
    bmesh.ops.transform(A.bm, matrix=Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z'), verts=b['verts'])
    mark_flat(A, flat); tone_uv(A, faces, surf, L, flat); return faces

def cyl(A, r1, r2, h, loc, surf, seg=16, caps=True, rot=None, L=UP):
    res = bmesh.ops.create_cone(A.bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.transform(A.bm, matrix=Matrix.Translation(loc) @ (rot if rot is not None else Matrix.Identity(4)), verts=res['verts'])
    faces = list(A._faces(res['verts'])); A.bm.normal_update()
    flat = [f for f in faces if len(f.verts) == seg and seg != 4]
    mark_flat(A, flat); tone_uv(A, faces, surf, L, flat); return faces

def tube(A, a, b, r, surf, seg=10, caps=True, r2=None, L=UP):
    a, b = Vector(a), Vector(b); d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return cyl(A, r, r if r2 is None else r2, d.length, (a + b) / 2, surf, seg=seg, caps=caps, rot=q.to_matrix().to_4x4(), L=L)

def polytube(A, pts, r, surf, seg=8, L=UP):
    out = []
    for p, q in zip(pts[:-1], pts[1:]): out += tube(A, p, q, r, surf, seg=seg, caps=False, L=L)
    return out

def ball(A, c, radii, surf, seg=16, rings=10, L=UP, hi=0.5, lo=-0.5):
    rx, ry, rz = radii if isinstance(radii, (tuple, list)) else (radii,) * 3
    res = bmesh.ops.create_uvsphere(A.bm, u_segments=seg, v_segments=rings, radius=1.0)
    bmesh.ops.transform(A.bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((rx, ry, rz, 1.0)), verts=res['verts'])
    faces = list(A._faces(res['verts'])); tone_uv(A, faces, surf, L, (), hi, lo); return faces

def _orient(faces, refs):
    """Retourne les faces dont la normale regarde vers le point interieur de reference (refs[k] pour faces[k])."""
    for f, ref in zip(faces, refs):
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - ref) < 0: f.normal_flip()

def sweep(A, sections, refs, surf, closed_u, closed_v, flat_fn=None, L=UP):
    """Balaye des sections (liste de listes de points) : une face par couple (i, j). `refs[i]` = point interieur de la section i.
    flat_fn(i, j) -> True pour une face plane (ombrage plat)."""
    bm = A.bm; Vs = [[bm.verts.new(p) for p in sec] for sec in sections]; ni = len(Vs); nj = len(Vs[0])
    faces = []; fref = []; flat = []
    for i in range(ni if closed_u else ni - 1):
        i2 = (i + 1) % ni
        for j in range(nj if closed_v else nj - 1):
            j2 = (j + 1) % nj
            f = bm.faces.new((Vs[i][j], Vs[i][j2], Vs[i2][j2], Vs[i2][j])); faces.append(f); fref.append(refs[i])
            if flat_fn and flat_fn(i, j): flat.append(f)
    _orient(faces, fref); mark_flat(A, flat); tone_uv(A, faces, surf, L, flat); return faces

def loop_path(half, rc, n=5):
    """Boucle carree a coins arrondis, sens trigonometrique : liste de (point, tangente)."""
    out = []
    for cx, cy, a0 in ((half - rc, -(half - rc), -90), (half - rc, half - rc, 0), (-(half - rc), half - rc, 90), (-(half - rc), -(half - rc), 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            out.append((Vector((cx + rc * math.cos(a), cy + rc * math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))))
    return out

def rrect_profile(a0, a1, b0, b1, rr, k=3):
    """Profil rectangulaire a coins arrondis dans le plan (a = vers l'exterieur, b = vers le haut) : liste de ((a, b), (na, nb))."""
    out = []
    for ca, cb, p0 in ((a1 - rr, b1 - rr, 0), (a0 + rr, b1 - rr, 90), (a0 + rr, b0 + rr, 180), (a1 - rr, b0 + rr, 270)):
        for i in range(k + 1):
            p = math.radians(p0 + 90.0 * i / k); out.append(((ca + rr * math.cos(p), cb + rr * math.sin(p)), (math.cos(p), math.sin(p))))
    return out

def rail_loop(A, half, rc, prof, zc, surf, n=5):
    """Balaye un profil le long de la boucle carree (boudin, plinthe) : faces rectilignes en ombrage plat."""
    path = loop_path(half, rc, n); secs = []; refs = []
    for (p, t) in path:
        nrm = Vector((t.y, -t.x, 0.0)); secs.append([p + nrm * a + Vector((0, 0, zc + b)) for ((a, b), _) in prof])
        refs.append(p + Vector((0, 0, zc + sum(b for ((a, b), _) in prof) / len(prof))) - nrm * sum(a for ((a, b), _) in prof) / len(prof))
    def flat(i, j):
        i2 = (i + 1) % len(path); j2 = (j + 1) % len(prof)
        return (path[i][1] - path[i2][1]).length < 1e-6 and (Vector(prof[j][1]) - Vector(prof[j2][1])).length < 1e-6
    return sweep(A, secs, refs, surf, True, True, flat)

def apron_wall(A, half, rc, z0, z1, surf, n=5):
    """Jupe : mur d'un seul tenant, coins arrondis, face vers l'exterieur seulement."""
    path = loop_path(half, rc, n)
    secs = [[V(p.x, p.y, z0), V(p.x, p.y, z1)] for (p, t) in path]; refs = [V(0, 0, (z0 + z1) / 2) for _ in path]
    def flat(i, j): return (path[i][1] - path[(i + 1) % len(path)][1]).length < 1e-6
    return sweep(A, secs, refs, surf, True, False, flat)

# ================================================================== dessus du tablier : un seul maillage plan (triangulation contrainte)
def deck_top(A):
    """Toile rayee (une bande par periode de 2 m en y : la case entiere = 2 m, les raies se raccordent), bordure marine, etoile, cercle : regions exactes, aucun recouvrement."""
    H, IN = 7.9, 7.45
    verts = []; polys = []; tags = []
    def add(pts, tag):
        i0 = len(verts); verts.extend(pts); polys.append(list(range(i0, i0 + len(pts)))); tags.append(tag)
    add([(-H, -H), (H, -H), (H, H), (-H, H)], 'border')
    ys = [-IN, -6, -4, -2, 0, 2, 4, 6, IN]
    for k in range(8): add([(-IN, ys[k]), (IN, ys[k]), (IN, ys[k + 1]), (-IN, ys[k + 1])], k)
    pts = []
    for i in range(10):
        r = 4.7 if i % 2 == 0 else 2.0; a = math.pi / 2 + i * math.pi / 5; pts.append((r * math.cos(a), r * math.sin(a)))
    star = []
    for i in range(10):
        p0 = pts[i]; p1 = pts[(i + 1) % 10]; star.append(p0)
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(dx, dy)
        j = 0.09 * math.sin(i * 2.7 + 0.5)
        star.append((m[0] - dy / ln * j, m[1] + dx / ln * j))
    add(star, 'star')
    NC = 72; ri = []; ro = []
    for i in range(NC):
        a = 2 * math.pi * i / NC; r0 = 5.2 + wobble(a) * 1.3
        ri.append((r0 * math.cos(a), r0 * math.sin(a))); r1 = r0 + 0.28 + 0.05 * math.sin(5 * a); ro.append((r1 * math.cos(a), r1 * math.sin(a)))
    add(ro, 'ro'); add(ri, 'ri')
    vc, ed, fc, ov, oe, of = delaunay_2d_cdt([tuple(v) for v in verts], [], polys, 4, 1e-5)
    bv = [A.bm.verts.new((x, y, RING_Y)) for (x, y) in vc]
    key, rect = pool_lib.resolve('canvas'); si_c = A._slot(key); Wc = IMGSIZE.get(key, 1024)
    faces = []; kinds = []
    for f, o in zip(fc, of):
        tg = [tags[i] for i in o]
        if 'star' in tg or ('ro' in tg and 'ri' not in tg): kind = 'navy'
        elif any(isinstance(t, int) for t in tg): kind = next(t for t in tg if isinstance(t, int))
        else: kind = 'navy'
        idx = list(f)
        area = sum(vc[idx[i]][0] * vc[idx[(i + 1) % len(idx)]][1] - vc[idx[(i + 1) % len(idx)]][0] * vc[idx[i]][1] for i in range(len(idx)))
        if area < 0: idx.reverse()
        bf = A.bm.faces.new([bv[i] for i in idx]); faces.append(bf); kinds.append(kind)
    mark_flat(A, faces); A.bm.normal_update()
    navy = [f for f, k in zip(faces, kinds) if k == 'navy']; tone_uv(A, navy, 'navy', UP, navy)
    x0, y0, w0, h0 = rect
    for f, k in zip(faces, kinds):
        if k == 'navy': continue
        f.material_index = si_c; ya = -8.0 + 2.0 * k
        for l in f.loops:
            v = 0.25 + 0.5 * (1.0 - (l.vert.co.y - ya) / 2.0)
            l[A.uvl].uv = ((x0 + 0.5 * w0) / Wc, 1 - (y0 + v * h0) / Wc)
    return faces

# ================================================================== le ring
def build_ring():
    A = new_acc()
    deck_top(A)
    for (x, y, sz, a) in ((-3.2, -2.5, 1.9, 0.4), (3.6, 3.0, 1.7, 2.0), (1.0, -5.9, 1.6, 1.0), (-5.6, 4.4, 1.8, 3.1)):      # traces d'usure : calques a 12 mm
        A.decal('scuff_%s' % 'abcd'[int(abs(x * 3 + y)) % 4], (x, y, RING_Y), sz, sz, (0, 0, 1), up=(math.cos(a), math.sin(a), 0), off=0.012)
    # boudin de bord : un seul balayage rond, coins arrondis, par-dessus la jupe
    rail_loop(A, RAIL, 0.45, rrect_profile(-0.2, 0.2, -0.12, 0.09, 0.1, 3), RING_Y, 'rubber', n=4)
    # jupe : un mur d'un seul tenant, plinthe jaune, plis de toile, banniere centree sur chaque face
    apron_wall(A, HALF, 0.3, 0.0, RING_Y - 0.1, 'navy', n=4)
    rail_loop(A, HALF, 0.3, rrect_profile(-0.03, 0.05, 0.0, 0.11, 0.035, 1), 0.0, 'yellow', n=4)
    for side in range(4):
        ang = side * math.pi / 2; c, s = math.cos(ang), math.sin(ang)
        def Rr(u, v, z=0.0): return V(u * c - v * s, u * s + v * c, z)
        for u in (-5.6, -3.0, 3.0, 5.6):                    # plis : colonnes demi-enterrees, hors de la banniere
            tube(A, Rr(HALF, u, 0.12), Rr(HALF, u, RING_Y - 0.12), 0.055, 'rubber', seg=8, caps=False)
        A.decal('sign_skirt', Rr(HALF, 0, 0.55), 4.2, 0.92, (c, s, 0), up=(0, 0, 1), off=0.012)
    px, py, ang = -9.8, -8.7, 0.25                                       # une palette volee au garage voisin : 3 chevrons, 4 planches
    for yy in (-0.4, 0.0, 0.4):
        c_, s_ = math.cos(ang), math.sin(ang); rbox(A, (1.12, 0.1, 0.09), (px - yy * s_, py + yy * c_, 0.045), 'wood', r=0.012, seg=1, yaw=ang)
    for xx in (-0.5, -0.17, 0.17, 0.5):
        c_, s_ = math.cos(ang), math.sin(ang); rbox(A, (0.2, 1.0, 0.03), (px + xx * c_, py + xx * s_, 0.1), 'wood', r=0.01, seg=1, yaw=ang)
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # marches d'acier aux quatre coins : 2 marches de 0,56 m, a cote du boudin
        yc = sy * 4.6; xa = sx * 8.65; xb = sx * 9.35
        rbox(A, (0.7, 1.4, RING_Y - 0.045), (xa, yc, (RING_Y - 0.045) / 2), 'steel', r=0.05, seg=1)
        rbox(A, (0.78, 1.48, 0.09), (xa, yc, RING_Y), 'rubber', r=0.03, seg=1)
        rbox(A, (0.7, 1.4, 0.56 - 0.045), (xb, yc, (0.56 - 0.045) / 2), 'steel', r=0.05, seg=1)
        rbox(A, (0.78, 1.48, 0.09), (xb, yc, 0.56), 'rubber', r=0.03, seg=1)
        for yy in (-0.7, 0.7):
            xr = sx * 9.5
            tube(A, (xr, yc + yy, 0.6), (xr, yc + yy, 1.25), 0.045, 'steel', seg=8)
            tube(A, (xr, yc + yy, 1.25), (sx * 8.45, yc + yy, 1.8), 0.045, 'steel', seg=8)
    ring = A.build('ring_structure', coll='Ring', kind='static', mass=0, collider='box', outline=0.035)
    finish(ring)

    P = new_acc()
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # poteaux r = 0,18 (collision), coussin d'un seul volume, lampe de coin
        px, py = sx * POST, sy * POST
        cyl(P, 0.18, 0.18, 1.45, (px, py, RING_Y + 0.775), 'steel', seg=16)
        cyl(P, 0.40, 0.33, 0.2, (px, py, RING_Y + 0.1), 'navy', seg=16)
        rbox(P, (2 * PAD, 2 * PAD, 1.1), (px, py, RING_Y + 0.75), 'navy', r=0.14, seg=3)
        cyl(P, 0.26, 0.24, 0.12, (px, py, RING_Y + 1.54), 'yellow', seg=16)
        ball(P, (px, py, RING_Y + 1.64), (0.14, 0.14, 0.09), 'glow_white', 8, 4)
    # accessoires trapus aux coins (au-dela de 8 m du centre) : tabouret et seau du soigneur, glaciere et bouteilles
    rbox(P, (0.6, 0.6, 0.12), (6.5, 6.4, RING_Y + 0.5), 'wood', r=0.035)
    tube(P, (6.5, 6.4, RING_Y), (6.5, 6.4, RING_Y + 0.46), 0.09, 'wood', seg=8, r2=0.12)                 # tabouret : un pied central
    cyl(P, 0.27, 0.22, 0.46, (7.05, 5.6, RING_Y + 0.23), 'yellow', seg=14)
    ball(P, (7.05, 5.6, RING_Y + 0.5), (0.18, 0.14, 0.1), 'cream', 12, 6)
    tw = (4.4 + POST) / (2 * POST); zr = RING_Y + ROPE_Z[1] - ROPE_SAG[1] * 4 * tw * (1 - tw)           # serviette sur la corde du milieu, a la hauteur reelle de la corde : deux pans qui pendent
    for sd in (-1, 1): rbox(P, (0.04, 0.5, 0.4), (7.7 + sd * 0.085, 4.4, zr - 0.2), 'yellow', r=0.015, seg=1)
    tube(P, (7.7, 4.1, zr), (7.7, 4.7, zr), 0.095, 'yellow', seg=8)
    rbox(P, (0.95, 0.6, 0.55), (-6.2, -6.4, RING_Y + 0.28), 'navy', r=0.04); rbox(P, (0.99, 0.64, 0.1), (-6.2, -6.4, RING_Y + 0.6), 'cream', r=0.03)
    for dx in (-0.25, 0.0, 0.25): cyl(P, 0.09, 0.09, 0.4, (-5.5 + dx * 0.4, -5.7 + dx, RING_Y + 0.2), 'cream', seg=8)
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # ballons de fete noues au pied de la lampe : petits, serres, en grappe
        T = V(sx * POST, sy * POST, RING_Y + 1.7); o = Vector((sx, sy, 0)) / math.sqrt(2); t = Vector((-sy, sx, 0)) / math.sqrt(2)
        for (cn, ao, at, az, rr) in (('yellow', 0.10, -0.19, 0.42, 0.16), ('green', 0.16, 0.18, 0.50, 0.15), ('cream', 0.02, 0.0, 0.64, 0.14)):
            c = T + o * ao + t * at + V(0, 0, az); rz = rr * 1.16
            ball(P, c, (rr, rr, rz), cn, 16, 10, L=(-0.45, -0.4, 0.8), hi=0.72, lo=-0.12)
            tube(P, c - V(0, 0, rz), c - V(0, 0, rz + 0.07), 0.035, cn, seg=5, r2=0.012, caps=False)      # noeud
            kn = c - V(0, 0, rz + 0.07)
            tube(P, kn, T, 0.012, 'cream', seg=5, caps=False)
    posts = P.build('ring_posts', coll='Ring', kind='static', mass=0, collider='cylinder', outline=0.035)
    finish(posts)

    R = new_acc()
    for ri, hz in enumerate(ROPE_Z):                                       # cordes : un tube de 10 pans d'un seul trait par cote, du poteau au poteau
        z = RING_Y + hz
        for (a, b) in (((-POST, POST), (POST, POST)), ((POST, POST), (POST, -POST)), ((POST, -POST), (-POST, -POST)), ((-POST, -POST), (-POST, POST))):
            pa = V(a[0], a[1], 0); pb = V(b[0], b[1], 0); d = (pb - pa).normalized(); N = 6; L = (pb - pa).length; t0 = (PAD - 0.06) / L
            def pt(t): return pa.lerp(pb, t) + V(0, 0, z - ROPE_SAG[ri] * 4 * t * (1 - t))
            def tang(t): return (pt(min(1, t + 0.002)) - pt(max(0, t - 0.002))).normalized()
            pts = [pt(t0 + (1 - 2 * t0) * i / N) for i in range(N + 1)]; secs = []; refs = []
            for i, p in enumerate(pts):
                tg = (pts[min(i + 1, N)] - pts[max(i - 1, 0)]).normalized(); sd = Vector((0, 0, 1)).cross(tg).normalized(); up = tg.cross(sd).normalized()
                secs.append([p + (sd * math.cos(2 * math.pi * j / 10) + up * math.sin(2 * math.pi * j / 10)) * ROPE_R for j in range(10)]); refs.append(p)
            sweep(R, secs, refs, 'steel', False, True)
            for end in (0, 1):                                             # manchon dore a chaque bout, juste hors du coussin
                t = (PAD + 0.01) / L; t = t if end == 0 else 1 - t; p = pt(t); d = tang(t)
                a_, b_ = (p - d * 0.1, p + d * 0.1) if end == 0 else (p + d * 0.1, p - d * 0.1)      # manchon conique ferme : large cote coussin (enfonce dans le coussin), bout plat net sur la corde
                tube(R, a_, b_, ROPE_R + 0.03, 'yellow', seg=10, r2=ROPE_R + 0.012)
            tb = t0 + (1 - 2 * t0) / N; p = pt(tb); d = tang(tb)                 # bague de toile marine sur un sommet du balayage (a 2,7 m du poteau, en moulinet) : le milieu, ou passe la camera de jeu, reste net ; cylindre ferme dont les fonds plats traversent la corde (donc soudee a elle)
            tube(R, p - d * 0.08, p + d * 0.08, ROPE_R + 0.022, 'navy', seg=10)
    ropes = R.build('ring_ropes', coll='Ring', kind='static', mass=0, collider='elastic', outline=0.02)
    finish(ropes)
    return ring, posts, ropes

def finish(ob):
    """Ombrage : faces marquees `flat` en plat, le reste lisse (les modificateurs sont deja cuits par bake_ink)."""
    me = ob.data; at = me.attributes.get('flat')
    for p in me.polygons: p.use_smooth = not (at is not None and at.data[p.index].value)
