"""Piscine #13, lot 2 « margelle, plage, flaque » (audit audit/piscine-assets, lignes B1, B2, L1).
Tout le code du lot est ici ; pool_density_v2.py n'a que deux lignes d'accroche :
  install()            -> pool_bord.install(pool_lib)       : remplace, a la construction, la margelle, les dalles de plage et retire la flaque
  paint_pool_terrain() -> pool_bord.paint(ter, lay, T)      : repeint les cases coping_a / coping_b / concrete_a-b-c / concrete_dark de la feuille `terrain`
Aucun hasard : les UV sont calculees ici (pas de _uv_box, pas de RNG), la meme scene sort octet pour octet.

(1) MARGELLE (static_coping) : un anneau de dalles de 0,34 m de large (largeur fixe), de 0,997 m de long, qui alternent moutarde / orange ;
    4 pierres d'angle carrees de 0,34 m (orange) : l'anneau est parfaitement alterne (chaque rangee commence et finit par une dalle moutarde, les angles sont orange),
    aucune dalle ne se chevauche (l'ancienne margelle empilait des colonnes qui depassaient de 4 cm aux angles). Memes cotes qu'avant : face haute z = +0,05, bas z = -0,09,
    bord interieur 4 cm au-dessus de l'eau (|x| = 12,46 ; |z| = 7,46), bord exterieur a 0,30 m du mur. Faces : dessus, flanc bassin, flanc plage (pas de dessous, pas de tranches).
(2) PLAGE (static_terrain, faces a z = 0) : dalles de 1 m (0,875 m dans le sens de la profondeur des rangees nord et sud, comme avant) en damier creme / sable, UV deterministes
    (rotation par une fonction de l'indice de la dalle), joint epais DANS la case (plus de joint blanc en bordure de case, plus de bavure d'atlas) ;
    les 24 bandes de « joints de dilatation » (concrete_dark, z = +3 mm) qui traversaient les dalles sont supprimees : c'etaient les lignes claires de l'audit.
(3) FLAQUE (static_puddle_bonde) : retiree (« eau fantome » refusee par Adem). Rien ne la remplace. Les 4 flaques de la rue (objet ground_outer) ne sont pas de ce lot.
"""
import math
import bmesh
import numpy as np
from mathutils import Vector

import pool_lib

# cotes du bassin (identiques a pool.py)
BX, BZ = 12.5, 7.5
TOP, BOT = 0.05, -0.09          # dessus et dessous de la margelle
OVER = 0.04                     # la margelle depasse de 4 cm au-dessus du bassin
WIDE = 0.34                     # largeur fixe : de 4 cm en dedans du mur a 30 cm en dehors
NSL_X, NSL_Z = 25, 15           # nombre de dalles par rangee (x) et par colonne (z)

# ------------------------------------------------------------------ couleurs (palette B2 : moutarde / orange de la margelle ; creme / sable de la plage)
MUSTARD, ORANGE = '#F2B01E', '#E2561E'
SAND = dict(base='#F4E2B2', shade='#E6CB8C', joint='#C29A58')      # dalle creme : calme, pour que la margelle sature seule
SAND2 = dict(base='#EBCB8A', shade='#DDB56E', joint='#C29A58')     # dalle sable : meme famille de teinte, un cran plus chaud
SAND3 = dict(base='#E6C07C', shade='#D5A85E', joint='#C29A58')
STONE = dict(base='#C9BFA8', shade='#B3A88F', joint='#8E857A')      # trottoir exterieur (rect concrete_dark de pool_props) : gris chaud en 2 tons, plus de case unie

# ------------------------------------------------------------------ plan de la case (256 px) : sous-rectangles des dalles de margelle
CELL = 256
R_TOP = (16, 16, 240, 92)        # dessus d'une dalle : 224 x 76 px = 1 m x 0,34 m
R_CTOP = (16, 100, 92, 176)      # dessus d'une pierre d'angle : 76 x 76 px
R_SIDE = (16, 184, 240, 224)     # flanc d'une dalle : 224 x 40 px (hauteur 0,14 m etiree a 40 px pour que la teinte du flanc fasse plus de 24 px)
R_CSIDE = (100, 184, 176, 224)   # flanc d'une pierre d'angle : 76 x 40 px
FRAME = 5                        # liseré d'encre


def _mix(a, b, t):
    return a * (1 - t) + b * t


def paint(ter, lay, T):
    """Appelee par paint_pool_terrain apres ses propres put() : ecrase coping_a/b, concrete_a/b/c et concrete_dark (case unie qui echouait a l'audit C5 ; elle ne sert plus aux joints de dilatation, supprimes)."""
    Cv, hexc, cov, sd_rbox, INK = (T[k] for k in ('Cv', 'hexc', 'cov', 'sd_rbox', 'INK'))

    def put(key, im):
        x, y, w, h = lay['terrain'][key]
        ter[y:y + h, x:x + w, :3] = im[..., :3]
        ter[y:y + h, x:x + w, 3] = 1

    def rect(c, r, col):
        x0, y0, x1, y1 = r
        c.img[y0:y1, x0:x1] = col

    def slab_cell(base_hex):
        base = hexc(base_hex)
        lite = _mix(base, hexc('#FFFFFF'), 0.30)
        dark = _mix(base, hexc('#101030'), 0.28)
        c = Cv(CELL)
        c.fill(base)
        for r_, kind in ((R_TOP, 'top'), (R_CTOP, 'ctop'), (R_SIDE, 'side'), (R_CSIDE, 'cside')):
            x0, y0, x1, y1 = r_
            rect(c, r_, INK)
            inner = (x0 + FRAME, y0 + FRAME, x1 - FRAME, y1 - FRAME)
            rect(c, inner, base if kind in ('top', 'ctop') else dark)
            ix0, iy0, ix1, iy1 = inner
            if kind == 'top':            # bande claire du cote bassin : 24 px de haut
                rect(c, (ix0, iy1 - 24, ix1, iy1), lite)
            elif kind == 'ctop':         # carre clair 24 x 24 a l'angle du cote bassin
                rect(c, (ix1 - 24, iy1 - 24, ix1, iy1), lite)
        return c.img

    def plate_cell(P, stain_at):
        base, shade, joint = hexc(P['base']), hexc(P['shade']), hexc(P['joint'])
        c = Cv(CELL)
        c.fill(joint)                                         # joint epais dans la case : 8 px non echantillonnes + 12 px visibles de chaque cote
        plate = cov(sd_rbox(c.xx, c.yy, 20, 20, 236, 236, 24))
        c.paint(plate, base)
        c.paint(plate * cov(188 - c.yy), shade)                # bande d'ombre du bas, gardee dans la dalle arrondie
        cx, cy = stain_at
        ell = np.hypot((c.xx - cx) / 1.0, (c.yy - cy) / 0.62) - 46        # une seule salissure ovale, du meme ton que l'ombre
        c.paint(plate * cov(ell), shade)
        return c.img

    put('coping_a', slab_cell(MUSTARD))
    put('coping_b', slab_cell(ORANGE))
    put('concrete_a', plate_cell(SAND, (90, 104)))
    put('concrete_b', plate_cell(SAND2, (150, 116)))
    put('concrete_c', plate_cell(SAND3, (110, 96)))
    put('concrete_dark', plate_cell(STONE, (130, 120)))
    return ter


# ------------------------------------------------------------------ geometrie
def _steps(a, b, h):
    n = max(1, int(math.ceil((b - a) / h - 1e-6)))
    k = (b - a) / n
    return [a + k * i for i in range(n)] + [b]


def _uv_rect(r, inset=1):
    x0, y0, x1, y1 = r
    return (x0 + inset) / CELL, (y0 + inset) / CELL, (x1 - inset) / CELL, (y1 - inset) / CELL


def _face(acc, pts, normal, surf, uvs):
    """Quad pts (bl, br, tr, tl) avec UV explicites ; renverse l'ordre si la normale geometrique ne pointe pas vers `normal`."""
    n = (pts[1] - pts[0]).cross(pts[3] - pts[0])
    acc.quad_uv(pts, surf, uvs, flip=n.dot(normal) < 0)


def _slab(acc, a, b, do, surf):
    """Dalle droite : a -> b = bord cote bassin (a z = TOP), do = direction horizontale vers l'exterieur (unitaire). Dessus, flanc bassin, flanc plage."""
    c, d = b + do * WIDE, a + do * WIDE
    u0, v0, u1, v1 = _uv_rect(R_TOP)
    _face(acc, [Vector((a.x, a.y, TOP)), Vector((b.x, b.y, TOP)), Vector((c.x, c.y, TOP)), Vector((d.x, d.y, TOP))], Vector((0, 0, 1)), surf,
          [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])                         # v = 1 cote bassin, v = 0 cote plage
    s0, t0, s1, t1 = _uv_rect(R_SIDE)
    # flanc cote bassin (normale -do), vu depuis le bassin : gauche -> droite = a -> b
    _face(acc, [Vector((a.x, a.y, BOT)), Vector((b.x, b.y, BOT)), Vector((b.x, b.y, TOP)), Vector((a.x, a.y, TOP))], -Vector((do.x, do.y, 0)), surf,
          [(s0, t1), (s1, t1), (s1, t0), (s0, t0)])
    # flanc cote plage (normale +do)
    _face(acc, [Vector((d.x, d.y, BOT)), Vector((c.x, c.y, BOT)), Vector((c.x, c.y, TOP)), Vector((d.x, d.y, TOP))], Vector((do.x, do.y, 0)), surf,
          [(s0, t1), (s1, t1), (s1, t0), (s0, t0)])


def _corner(acc, sx, sy, surf):
    """Pierre d'angle carree : dessus et les deux flancs exterieurs (les autres sont contre les dalles voisines)."""
    pin = Vector((sx * (BX - OVER), sy * (BZ - OVER), 0))
    pout = Vector((sx * (BX - OVER + WIDE), sy * (BZ - OVER + WIDE), 0))
    q1 = Vector((pout.x, pin.y, 0))      # meme y que le coin bassin, x exterieur
    q2 = Vector((pin.x, pout.y, 0))
    u0, v0, u1, v1 = _uv_rect(R_CTOP)
    z = lambda p, h: Vector((p.x, p.y, h))
    # UV : coin bassin -> (1,1), coin exterieur -> (0,0)
    _face(acc, [z(pin, TOP), z(q1, TOP), z(pout, TOP), z(q2, TOP)], Vector((0, 0, 1)), surf, [(u1, v1), (u0, v1), (u0, v0), (u1, v0)])
    s0, t0, s1, t1 = _uv_rect(R_CSIDE)
    # flanc x exterieur : de q1 (y bassin) a pout (y exterieur)
    _face(acc, [z(q1, BOT), z(pout, BOT), z(pout, TOP), z(q1, TOP)], Vector((sx, 0, 0)), surf, [(s0, t1), (s1, t1), (s1, t0), (s0, t0)])
    # flanc y exterieur : de pout a q2
    _face(acc, [z(pout, BOT), z(q2, BOT), z(q2, TOP), z(pout, TOP)], Vector((0, sy, 0)), surf, [(s0, t1), (s1, t1), (s1, t0), (s0, t0)])


def build_coping(acc):
    bmesh.ops.delete(acc.bm, geom=list(acc.bm.verts), context='VERTS')       # l'ancienne margelle (82 boites qui se chevauchaient aux angles)
    xs = [-(BX - OVER) + 2 * (BX - OVER) * i / NSL_X for i in range(NSL_X + 1)]
    zs = [-(BZ - OVER) + 2 * (BZ - OVER) * i / NSL_Z for i in range(NSL_Z + 1)]
    for sy in (-1, 1):                                   # rangees nord et sud (le long de x)
        do = Vector((0, sy, 0))
        for k in range(NSL_X):
            a, b = Vector((xs[k], sy * (BZ - OVER), 0)), Vector((xs[k + 1], sy * (BZ - OVER), 0))
            _slab(acc, a, b, do, 'coping_a' if k % 2 == 0 else 'coping_b')
    for sx in (-1, 1):                                   # colonnes ouest et est (le long de z)
        do = Vector((sx, 0, 0))
        for k in range(NSL_Z):
            a, b = Vector((sx * (BX - OVER), zs[k], 0)), Vector((sx * (BX - OVER), zs[k + 1], 0))
            _slab(acc, a, b, do, 'coping_a' if k % 2 == 0 else 'coping_b')
    for sx in (-1, 1):
        for sy in (-1, 1):
            _corner(acc, sx, sy, 'coping_b')


def build_beach(acc):
    """Remplace les faces a z = 0 (dalles de plage) et a z = +3 mm (joints de dilatation) du terrain par des dalles en damier."""
    bm = acc.bm
    bad = [f for f in bm.faces if all(-1e-4 <= v.co.z <= 0.0035 for v in f.verts)]
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    u0, v0, u1, v1 = _uv_rect((0, 0, CELL, CELL), inset=8)           # 8 px non echantillonnes autour de chaque dalle (bavure de mip)
    base = [(0, 1), (1, 1), (1, 0), (0, 0)]

    def tile(xa, xb, ya, yb, i, j):
        surf = 'concrete_a' if (i + j) % 2 == 0 else 'concrete_b'
        k = (3 * i + 5 * j) % 4                                       # quart de tour deterministe
        flip = (i + 2 * j) % 3 == 0
        c = [(u - 0.5, v - 0.5) for u, v in base]
        for _ in range(k):
            c = [(-v, u) for u, v in c]
        if flip:
            c = [(-u, v) for u, v in c]
        uvs = [(u0 + (u + 0.5) * (u1 - u0), v0 + (v + 0.5) * (v1 - v0)) for u, v in c]
        acc.quad_uv([Vector((xa, ya, 0)), Vector((xb, ya, 0)), Vector((xb, yb, 0)), Vector((xa, yb, 0))], surf, uvs)

    xs_full = _steps(-17.5, 17.5, 1.0)
    for ya_list, jfun in ((_steps(-11, -BZ, 1.0), lambda idx, n: idx - n), (_steps(BZ, 11, 1.0), lambda idx, n: NSL_Z + idx)):
        n = len(ya_list) - 1
        for idx in range(n):
            for ix in range(len(xs_full) - 1):
                tile(xs_full[ix], xs_full[ix + 1], ya_list[idx], ya_list[idx + 1], ix, jfun(idx, n))
    zs = _steps(-BZ, BZ, 1.0)
    for x0, x1, off in ((-17.5, -BX, 0), (BX, 17.5, 30)):
        xs = _steps(x0, x1, 1.0)
        for ix in range(len(xs) - 1):
            for iz in range(len(zs) - 1):
                tile(xs[ix], xs[ix + 1], zs[iz], zs[iz + 1], off + ix, iz)


# ------------------------------------------------------------------ accroche
def install(lib=None):
    lib = lib or pool_lib
    if getattr(lib.Acc, '_bord_build0', None) is None:
        lib.Acc._bord_build0 = lib.Acc.build
    orig = lib.Acc._bord_build0

    def build(self, name, *a, **k):
        if name == 'puddle_bonde':                     # flaque retiree : ni objet ni triangle
            self.bm.free()
            return None
        if name == 'coping':
            build_coping(self)
            k['bevel'] = 0.0
        elif name == 'terrain':
            build_beach(self)
        return orig(self, name, *a, **k)

    lib.Acc.build = build
