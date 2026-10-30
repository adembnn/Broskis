"""Gymnase v3 : murs. Lot E (D17, D18).
  - 22 panneaux de mur : vraies dalles de 0,45 m d'epaisseur (face avant dans le plan du mur, le volume part vers l'exterieur : rien ne depasse dans la salle, les decalques a 0,07 m restent devant),
    briques a gros module (feuille murs.png, gym3_tex_murs.py), rainures en creux aux changements de bande, arete verticale biseautee, contour d'encre sur le relief ;
    3 variantes d'architecture (nombre de fenetres, rainure marine basse ou haute, decalage des briques) distribuees en rythme regulier, jamais au hasard.
  - plinthes : tapis muraux continus (modules de 1,9 m contigus, biseau avant) a la place des blocs isoles espaces.
  - piliers : base, tapis, bande creme, fut, chapiteau (section a pans coupes) ; 4 piliers d'angle (l'ancien code en posait deux qui se chevauchaient).
  - fenetres : cadre creux a biseau, vitre en retrait, appui ; portes de secours : montants, linteau, vantaux en retrait, barres antipanique, seuil ; panneau de sortie decolle du mur, boitier a dos et epaisseur.
Repere local d'un mur (classe Fr) : x le long du mur, y vers la salle a partir du plan du mur (y < 0 = dans l'epaisseur), z hauteur.
"""
from gym3_common import *
from gym3_props_base import *
import gym3_props_base

# ================================================================== 4e image : feuille de briques murs.png (gym3_tex_murs.py)
_MLAY = json.load(open(os.path.join(HERE, 'gym3-tex', 'murs-layout.json')))
MURS_CELLS = _MLAY['cells']
TILE = _MLAY['tile_m']                                  # 2,4 m : un carreau de texture
pool_lib.IMGSIZE['murs'] = _MLAY['size']
if not getattr(pool_lib.resolve, '_murs', False):
    _resolve_prev = pool_lib.resolve
    def _resolve_murs(surf):
        if surf in MURS_CELLS:
            USED.add(surf); return 'murs', MURS_CELLS[surf]
        return _resolve_prev(surf)
    _resolve_murs._murs = True; pool_lib.resolve = _resolve_murs
    _get_mat_prev = pool_lib.get_mat
    def _get_mat_murs(key):
        return pool_lib.img_mat('murs') if key == 'murs' else _get_mat_prev(key)
    pool_lib.get_mat = _get_mat_murs

# ================================================================== reperes et petit constructeur de maillage soude
SIDES = {   # nom : (debut, fin en plan jeu), normale vers l'interieur (xy Blender), nombre de panneaux
    'S': ((-HX, HZ), (HX, HZ), (0, 1), 6), 'N': ((-HX, -HZ), (HX, -HZ), (0, -1), 6),
    'E': ((HX, -HZ), (HX, HZ), (-1, 0), 5), 'W': ((-HX, -HZ), (-HX, HZ), (1, 0), 5)}

THICK = 0.45         # epaisseur des panneaux (m)
CH = 0.08            # biseau de l'arete verticale des panneaux
GD = 0.07            # profondeur des rainures

def wall_pos(side, t, z=0.0):
    (x0, z0), (x1, z1), n, k = SIDES[side]
    return V(x0 + (x1 - x0) * t, -(z0 + (z1 - z0) * t), z)

class Fr:
    """Repere d'un mur : origine a (point du plan du mur, z = 0), d tangent, n normale vers la salle."""
    def __init__(s, a, d, n):
        s.a = Vector((a.x, a.y, 0)); s.d = Vector((d.x, d.y, 0)).normalized(); s.n = Vector((n[0], n[1], 0)).normalized()
    def P(s, x, y, z): return Vector((s.a.x + s.d.x * x + s.n.x * y, s.a.y + s.d.y * x + s.n.y * y, z))
    def N(s, nx, ny, nz): return Vector((s.d.x * nx + s.n.x * ny, s.d.y * nx + s.n.y * ny, nz))
    def x_of(s, co): return (co - s.a).dot(s.d)

class _M:
    """Faces a sommets soudes (contour d'encre continu) et aretes vives ; l'orientation vient de la normale attendue, pas de l'ordre des points."""
    def __init__(s, A): s.A = A; s.bm = A.bm; s.cache = {}
    def v(s, p):
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4)); w = s.cache.get(k)
        if w is None: w = s.cache[k] = s.bm.verts.new(Vector(p))
        return w
    def face(s, pts, out, surf, uvf=None):
        vs = []
        for p in pts:
            w = s.v(p)
            if not vs or vs[-1] is not w: vs.append(w)
        if len(vs) > 1 and vs[0] is vs[-1]: vs.pop()
        if len(vs) < 3 or len(set(vs)) < len(vs): return None
        try: f = s.bm.faces.new(vs)
        except ValueError: return None
        f.normal_update()
        if f.normal.dot(out) < 0: f.normal_flip()
        for e in f.edges: e.smooth = False
        key, rect = pool_lib.resolve(surf); si = s.A._slot(key); W = IMGSIZE.get(key, 1024); x, y, w, h = rect; f.material_index = si
        if uvf is None:                                     # peinture unie : meme logique que _uv_flat (eclat sur les faces vers le haut, ombre vers le bas)
            fy = 0.12 if out.z > 0.5 else 0.9 if out.z < -0.5 else 0.5
            for l in f.loops: l[s.A.uvl].uv = ((x + 0.5 * w) / W, 1 - (y + fy * h) / W)
        else:
            for l in f.loops:
                u, v_ = uvf(l.vert.co); l[s.A.uvl].uv = ((x + u * w) / W, 1 - (y + v_ * h) / W)
        return f

def _clean(A):
    """Retire les sommets sans face (restes de faces degenerees refusees) : la coque d'encre doit etre exactement la 2e moitie des sommets, ce que lit gym3_checks.py."""
    bmesh.ops.delete(A.bm, geom=[v for v in A.bm.verts if not v.link_faces], context='VERTS')

def slab_c(m, fr, x0, x1, y0, y1, z0, z1, c, surf, back=False, bottom=True, top=True):
    """Dalle a arete avant biseautee (4 aretes de la face avant) : face avant, 4 biseaux, cotes ; dos et dessous en option (caches : contre le mur et le sol)."""
    I = [(x0 + c, z0 + c), (x1 - c, z0 + c), (x1 - c, z1 - c), (x0 + c, z1 - c)]; O = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    outs = [(0, -1), (1, 0), (0, 1), (-1, 0)]; yo = y1 - c; r = 0.70710678
    m.face([fr.P(x, y1, z) for x, z in I], fr.N(0, 1, 0), surf)
    for i in range(4):
        j = (i + 1) % 4; ox, oz = outs[i]
        m.face([fr.P(I[i][0], y1, I[i][1]), fr.P(I[j][0], y1, I[j][1]), fr.P(O[j][0], yo, O[j][1]), fr.P(O[i][0], yo, O[i][1])], fr.N(ox * r, r, oz * r), surf)
        if (i == 0 and not bottom) or (i == 2 and not top): continue
        m.face([fr.P(O[i][0], yo, O[i][1]), fr.P(O[j][0], yo, O[j][1]), fr.P(O[j][0], y0, O[j][1]), fr.P(O[i][0], y0, O[i][1])], fr.N(ox, 0, oz), surf)
    if back: m.face([fr.P(x, y0, z) for x, z in O], fr.N(0, -1, 0), surf)

def prism(m, fr, poly, z0, z1, surf, cap0=False, cap1=True, hidden=()):
    """Prisme droit sur un polygone (x, y) du repere local, tourne dans le sens trigonometrique ; `hidden` : indices des aretes dont le flanc n'est pas construit (contre le mur)."""
    n = len(poly)
    for i in range(n):
        if i in hidden: continue
        (xa, ya), (xb, yb) = poly[i], poly[(i + 1) % n]; dx, dy = xb - xa, yb - ya; ln = math.hypot(dx, dy)
        m.face([fr.P(xa, ya, z0), fr.P(xb, yb, z0), fr.P(xb, yb, z1), fr.P(xa, ya, z1)], fr.N(dy / ln, -dx / ln, 0), surf)
    if cap1: m.face([fr.P(x, y, z1) for x, y in poly], fr.N(0, 0, 1), surf)
    if cap0: m.face([fr.P(x, y, z0) for x, y in poly], fr.N(0, 0, -1), surf)

def poly_wall(cx, w, depth_front, c, back=-0.05):
    """Section d'un pilier adosse au mur : dos plat (cache), deux coins avant biseautes. cx = centre le long du mur ; le plan avant est a y = depth_front."""
    h = w / 2
    return [(cx - h, back), (cx + h, back), (cx + h, depth_front - c), (cx + h - c, depth_front), (cx - h + c, depth_front), (cx - h, depth_front - c)]

def poly_oct(cx, cy, w, c):
    h = w / 2
    return [(cx - h + c, cy - h), (cx + h - c, cy - h), (cx + h, cy - h + c), (cx + h, cy + h - c), (cx + h - c, cy + h), (cx - h + c, cy + h), (cx - h, cy + h - c), (cx - h, cy - h + c)]

def _breaks(lo, hi, period, shift=0.0):
    out = [lo]; k = math.floor((lo + shift) / period) + 1
    while True:
        t = k * period - shift
        if t >= hi - 1e-6: break
        if t > lo + 1e-6: out.append(t)
        k += 1
    out.append(hi); return out

# ================================================================== panneaux de mur
PANEL_VAR = {'S': [0, 1, 2, 0, 1, 2], 'N': [1, 2, 0, 1, 2, 0], 'E': [2, 0, 1, 2, 0], 'W': [0, 1, 2, 0, 1]}     # rythme regulier : deux panneaux voisins different toujours
VARIANTS = {   # nom, rainures (basse, milieu, haute), decalage des briques (m), fenetres (position relative, largeur)
    0: dict(name='classique', grooves=('cream', 'cream', 'cream'), shift=0.0, windows=((0.5, 3.7),)),
    1: dict(name='double', grooves=('navy', 'cream', 'cream'), shift=0.6, windows=((0.32, 1.8), (0.68, 1.8))),
    2: dict(name='triple', grooves=('cream', 'cream', 'navy'), shift=0.3, windows=((0.24, 1.2), (0.5, 1.2), (0.76, 1.2)))}
BANDS = lambda g: [(0.0, 1.2, 'flat', 'cream'), (1.2, 2.3, 'brick', 'wall_yellow'), (2.3, 2.5, 'groove', g[0]), (2.5, 4.7, 'brick', 'wall_green'),
                   (4.7, 4.9, 'groove', g[1]), (4.9, 7.1, 'brick', 'wall_blue'), (7.1, 7.3, 'groove', g[2]), (7.3, HH, 'brick', 'wall_blue')]
# les rainures sont centrees sur 2,4 / 4,8 / 7,2 m, les frontieres de carreau de texture (2,4 m) et des rangs de briques (0,6 m) : chaque bande de briques tient dans UN carreau, aucune coupe horizontale de plus

def _drop_faces(bm, faces):
    """Supprime des faces et les aretes qu'elles laissent seules, mais GARDE tous les sommets : la coque reste la 2e moitie des sommets (c'est ce que gym3_checks.py lit pour la reconnaitre) ; les sommets sans face ne sont pas exportes."""
    for f in faces: bm.faces.remove(f)
    for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)

def _prune_hull(ob, n_orig):
    """Ne garde du contour d'encre que celui des parois horizontales des rainures (l'arete qui se lit de face) : les coques des faces paralleles au mur, des biseaux (caches derriere les piliers), du dessus, des tranches et du dos ne se voient jamais."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bm.faces.ensure_lookup_table()
    dele = [f for f in bm.faces if f.index >= n_orig and not (abs(f.normal.z) > 0.99 and 0.01 < f.calc_center_median().z < HH - 0.01)]
    _drop_faces(bm, dele)
    bm.to_mesh(me); bm.free()

def build_wall_panels():
    objs = []
    for side, ((x0, z0), (x1, z1), nrm, k) in SIDES.items():
        a_all = wall_pos(side, 0.0); b_all = wall_pos(side, 1.0); d = (b_all - a_all).normalized(); Lall = (b_all - a_all).length; L = Lall / k
        for i in range(k):
            var = VARIANTS[PANEL_VAR[side][i]]; shift = var['shift']; fr = Fr(wall_pos(side, i / k), d, nrm)
            A = Acc(); m = _M(A); c = CH; bands = BANDS(var['grooves'])
            zs_all = sorted({b[0] for b in bands} | {b[1] for b in bands} | set(_breaks(0.0, HH, TILE)))
            xl, xr = c, L - c
            for (za, zb, kind, surf) in bands:
                if kind == 'flat':
                    m.face([fr.P(xl, 0, za), fr.P(xr, 0, za), fr.P(xr, 0, zb), fr.P(xl, 0, zb)], fr.N(0, 1, 0), surf)
                elif kind == 'brick':
                    xs = _breaks(xl, xr, TILE, shift); zs = _breaks(za, zb, TILE)
                    for xa, xb in zip(xs, xs[1:]):
                        for zc, zd in zip(zs, zs[1:]):
                            iu = math.floor(((xa + xb) / 2 + shift) / TILE); iv = math.floor((zc + zd) / 2 / TILE)
                            uvf = lambda co, iu=iu, iv=iv: ((fr.x_of(co) + shift) / TILE - iu, 1 - (co.z / TILE - iv))
                            m.face([fr.P(xa, 0, zc), fr.P(xb, 0, zc), fr.P(xb, 0, zd), fr.P(xa, 0, zd)], fr.N(0, 1, 0), surf, uvf)
                else:                                           # rainure en creux : fond, deux parois horizontales, deux bouts
                    m.face([fr.P(xl, -GD, za), fr.P(xr, -GD, za), fr.P(xr, -GD, zb), fr.P(xl, -GD, zb)], fr.N(0, 1, 0), surf)
                    m.face([fr.P(xl, -GD, za), fr.P(xr, -GD, za), fr.P(xr, 0, za), fr.P(xl, 0, za)], fr.N(0, 0, 1), 'cream')
                    m.face([fr.P(xl, -GD, zb), fr.P(xr, -GD, zb), fr.P(xr, 0, zb), fr.P(xl, 0, zb)], fr.N(0, 0, -1), 'navy')
                    m.face([fr.P(xl, -GD, za), fr.P(xl, 0, za), fr.P(xl, 0, zb), fr.P(xl, -GD, zb)], fr.N(1, 0, 0), 'cream')
                    m.face([fr.P(xr, -GD, za), fr.P(xr, 0, za), fr.P(xr, 0, zb), fr.P(xr, -GD, zb)], fr.N(-1, 0, 0), 'cream')
            r = 0.70710678
            for za, zb in zip(zs_all, zs_all[1:]):             # arete verticale biseautee, decoupee comme la face avant (pas de joint en T devant)
                m.face([fr.P(0, -c, za), fr.P(c, 0, za), fr.P(c, 0, zb), fr.P(0, -c, zb)], fr.N(-r, r, 0), 'cream')
                m.face([fr.P(L, -c, za), fr.P(L - c, 0, za), fr.P(L - c, 0, zb), fr.P(L, -c, zb)], fr.N(r, r, 0), 'cream')
            for x_, nx_ in ((0, -1), (L, 1)):                  # tranches et dos : une face chacun (cachees derriere les piliers et dans le mur)
                m.face([fr.P(x_, -THICK, 0), fr.P(x_, -c, 0), fr.P(x_, -c, HH), fr.P(x_, -THICK, HH)], fr.N(nx_, 0, 0), 'cream')
            m.face([fr.P(0, -THICK, 0), fr.P(L, -THICK, 0), fr.P(L, -THICK, HH), fr.P(0, -THICK, HH)], fr.N(0, -1, 0), 'cream')
            m.face([fr.P(0, -THICK, HH), fr.P(L, -THICK, HH), fr.P(L, -c, HH), fr.P(L - c, 0, HH), fr.P(c, 0, HH), fr.P(0, -c, HH)], fr.N(0, 0, 1), 'cream')
            _clean(A)
            o = A.build(f'wallpanel_{side}{i}', coll='Walls', kind='static', mass=0, collider='box', smooth=False, outline=-1)
            # contour d'encre du relief : meme coque inversee que les accessoires, rangee dans le materiau props (bande d'encre de la case rubber)
            n_orig = len(o.data.polygons)
            o.data.materials.append(ink_mat()); s = o.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = OL; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(o.data.materials) - 1
            bake_ink(o); _prune_hull(o, n_orig)
            o['panel_width'] = L; o['variant'] = var['name']; objs.append(o)
    return objs

# ================================================================== decor des murs : plinthes, piliers, fenetres, portes
DOORS = (('W', -HX, -8.4, 1), ('E', HX, 7.2, -1))     # (cote, x du mur, z jeu du centre, normale en x) : memes emplacements qu'avant
STAGE_X = 10.8                                         # sur le mur sud, la scene occupe |x| < 10,8 : pas de tapis devant

def _door_s(side):
    for sd, sx, zc, nx in DOORS:
        if sd == side:
            a = wall_pos(side, 0.0); b = wall_pos(side, 1.0); d = (b - a).normalized()
            return (V(sx, -zc, 0) - a).dot(d)
    return None

def window(A, m, fr, cx, w, bar=0.26):
    """Cadre creux (face avant, 4 pans exterieurs, 4 pans interieurs), vitre peinte en retrait de 0,14 m, appui saillant."""
    zc, h, dep = 8.0, 1.95, 0.20; zl, zh = zc - h / 2, zc + h / 2
    ox0, ox1 = cx - w / 2, cx + w / 2; ix0, ix1, iz0, iz1 = ox0 + bar, ox1 - bar, zl + bar, zh - bar; yg = 0.06
    Oc = [(ox0, zl), (ox1, zl), (ox1, zh), (ox0, zh)]; Ic = [(ix0, iz0), (ix1, iz0), (ix1, iz1), (ix0, iz1)]
    outs = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for i in range(4):
        j = (i + 1) % 4; ox, oz = outs[i]
        m.face([fr.P(Oc[i][0], dep, Oc[i][1]), fr.P(Oc[j][0], dep, Oc[j][1]), fr.P(Ic[j][0], dep, Ic[j][1]), fr.P(Ic[i][0], dep, Ic[i][1])], fr.N(0, 1, 0), 'steel')
        m.face([fr.P(Oc[i][0], 0.0, Oc[i][1]), fr.P(Oc[j][0], 0.0, Oc[j][1]), fr.P(Oc[j][0], dep, Oc[j][1]), fr.P(Oc[i][0], dep, Oc[i][1])], fr.N(ox, 0, oz), 'steel')
        m.face([fr.P(Ic[i][0], dep, Ic[i][1]), fr.P(Ic[j][0], dep, Ic[j][1]), fr.P(Ic[j][0], yg, Ic[j][1]), fr.P(Ic[i][0], yg, Ic[i][1])], fr.N(-ox, 0, -oz), 'steel')
    A.decal('window_night', fr.P(cx, yg, zc), ix1 - ix0, iz1 - iz0, (fr.n.x, fr.n.y, 0), up=(0, 0, 1), off=0.0)
    slab_c(m, fr, ox0 - 0.12, ox1 + 0.12, 0.0, 0.30, zl - 0.17, zl + 0.03, 0.0, 'cream', bottom=True)

def pillar(m, fr, cx, cy_front, w=0.9):
    """Pilier adosse : base marine, tapis vert, bande creme, fut acier, chapiteau marine."""
    P = lambda ww, c: poly_wall(cx, ww, cy_front + ww / 2, c, back=0.0)       # pilier centre a cy_front : l'avant avance de ww / 2
    prism(m, fr, P(1.12, 0.12), 0.0, 0.30, 'navy', hidden=(0,))
    prism(m, fr, P(0.98, 0.10), 0.30, 2.05, 'green', cap1=False, hidden=(0,))
    prism(m, fr, P(1.02, 0.10), 2.05, 2.25, 'cream', hidden=(0,))
    prism(m, fr, P(w, 0.10), 2.25, 8.60, 'steel', cap1=False, hidden=(0,))
    prism(m, fr, P(1.12, 0.12), 8.60, HH, 'navy', cap0=True, cap1=False, hidden=(0,))

def corner_pillar(m, fr, cx, cy):
    O = lambda ww, c: poly_oct(cx, cy, ww, c)
    prism(m, fr, O(1.12, 0.12), 0.0, 0.30, 'navy')
    prism(m, fr, O(0.98, 0.10), 0.30, 2.05, 'green')
    prism(m, fr, O(1.02, 0.10), 2.05, 2.25, 'cream')
    prism(m, fr, O(0.9, 0.10), 2.25, 8.60, 'steel', cap1=False)
    prism(m, fr, O(1.12, 0.12), 8.60, HH, 'navy', cap0=True, cap1=False)

def door(A, m, fr):
    """Porte de secours double centree sur fr.a : montants et linteau saillants, vantaux en retrait (dos et epaisseur), panneaux verts, barres antipanique, seuil, panneau de sortie decolle du mur."""
    for sx in (-1, 1):
        slab_c(m, fr, sx * 1.08 if sx > 0 else -1.30, 1.30 if sx > 0 else -1.08, -0.04, 0.26, 0.0, 2.40, 0.03, 'steel', bottom=False, top=False)
        lx0, lx1 = (0.05, 0.98) if sx > 0 else (-0.98, -0.05)
        slab_c(m, fr, lx0, lx1, 0.06, 0.14, 0.05, 2.40, 0.025, 'steel', back=True, bottom=True)
        for (za, zb) in ((0.22, 0.93), (1.20, 2.20)):
            slab_c(m, fr, lx0 + 0.11, lx1 - 0.11, 0.14, 0.20, za, zb, 0.025, 'green', bottom=True)
        xa, xb = (0.18, 0.98) if sx > 0 else (-0.98, -0.18)
        for xb_ in (xa, xb): slab_c(m, fr, xb_ - 0.04, xb_ + 0.04, 0.14, 0.25, 1.01, 1.13, 0.015, 'steel', bottom=True)
        A.tube(fr.P(xa, 0.255, 1.07), fr.P(xb, 0.255, 1.07), 0.04, 'yellow', seg=6)
    slab_c(m, fr, -1.34, 1.34, -0.04, 0.30, 2.40, 2.70, 0.04, 'steel', bottom=True)
    slab_c(m, fr, -1.46, 1.46, -0.04, 0.36, 0.0, 0.06, 0.02, 'navy', bottom=False)
    for sx in (-0.30, 0.30): A.tube(fr.P(sx, 0.0, 3.03), fr.P(sx, 0.16, 3.03), 0.022, 'steel', seg=6)
    slab_c(m, fr, -0.43, 0.43, 0.14, 0.38, 2.80, 3.26, 0.03, 'cream', back=True, bottom=True)
    A.decal('exit', fr.P(0, 0.38, 3.03), 0.76, 0.34, (fr.n.x, fr.n.y, 0), up=(0, 0, 1))

class _DressAcc(Acc):
    """Accumulateur du decor des murs : apres la cuisson du contour, retire les coques qui ne se voient jamais (faces horizontales : dessus et dessous vus de face ; faces paralleles au mur et tournees vers la salle)."""
    def build(self, name, *a, **kw):
        n_orig = len(self.bm.faces)
        ob = Acc.build(self, name, *a, **kw)
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update(); bm.faces.ensure_lookup_table(); dele = []
        for f in bm.faces:
            if f.index < n_orig: continue
            nf = -f.normal; p = f.calc_center_median()
            nw = Vector((-math.copysign(1, p.x), 0, 0)) if HX - abs(p.x) < HZ - abs(p.y) else Vector((0, -math.copysign(1, p.y), 0))
            if abs(nf.z) > 0.99 or nf.dot(nw) > 0.99: dele.append(f)
        _drop_faces(bm, dele)
        bm.to_mesh(ob.data); bm.free()
        return ob

def build_wall_dressing():
    """Un seul objet : tapis continus, piliers, fenetres des 22 panneaux, portes de secours."""
    A = _DressAcc(); W = A; m = _M(A)
    for side, ((x0, z0), (x1, z1), nrm, k) in SIDES.items():
        a_all = wall_pos(side, 0.0); b_all = wall_pos(side, 1.0); d = (b_all - a_all).normalized(); Lall = (b_all - a_all).length; L = Lall / k
        frw = Fr(a_all, d, nrm)
        for j in range(1, k): pillar(m, frw, j * L, 0.4)                                  # piliers entre panneaux : centre a 0,4 m du mur, comme avant
        # fenetres : une par emplacement de la variante du panneau
        for i in range(k):
            var = VARIANTS[PANEL_VAR[side][i]]; fp = Fr(wall_pos(side, i / k), d, nrm)
            for (fx, w) in var['windows']: window(A, m, fp, fx * L, w)
        # tapis continus entre piliers, moins les portes et, au nord et devant la scene, les zones occupees
        if side == 'N': continue
        cuts = [(-1, 0.85)] + [(j * L - 0.5, j * L + 0.5) for j in range(1, k)] + [(Lall - 0.85, Lall + 1)]
        ds = _door_s(side)
        if ds is not None: cuts.append((ds - 1.70, ds + 1.70))
        if side == 'S': cuts.append((HX - STAGE_X, HX + STAGE_X))                              # |x| < 10,8 : s = x + HX
        cuts.sort(); free = []; cur = 0.0
        for (c0, c1) in cuts:
            if c0 > cur + 0.3: free.append((cur, c0))
            cur = max(cur, c1)
        if Lall > cur + 0.3: free.append((cur, Lall))
        for (s0, s1) in free:
            n_ = max(1, int(round((s1 - s0) / 1.9))); w_ = (s1 - s0) / n_
            for q in range(n_): slab_c(m, frw, s0 + q * w_, s0 + (q + 1) * w_, 0.0, 0.24, 0.0, 1.25, 0.04, 'green', bottom=False)
    for sx in (-1, 1):                                                                         # 4 piliers d'angle
        for sy in (-1, 1): corner_pillar(m, Fr(V(0, 0, 0), V(1, 0, 0), (0, 1)), sx * (HX - 0.4), sy * (HZ - 0.4))
    for sd, sx, zc, nx in DOORS:
        a_all = wall_pos(sd, 0.0); b_all = wall_pos(sd, 1.0); d = (b_all - a_all).normalized()
        door(A, m, Fr(V(sx, -zc, 0), d, (nx, 0)))
    _clean(A)
    return A, W
