"""Accessoires : fans en carton sur les gradins et personnages immobiles (Nigel). Lot B (fans).
Les fans sont des cartons EPAIS : la silhouette est de la geometrie (plaque de 4,5 cm extrudee d'un contour extrait par marching squares du champ de distance de la pose, meme source que l'impression),
l'impression (visage, vetement, bras) est une feuille opaque `fans.png` sans alpha (gym3_tex_fans.py). Plus de decalque alpha-clip : aucun bord en escalier, aucun fond transparent.
Les cartons se tiennent debout sur le banc : pied pose sur le dessus du banc (rien d'enterre), jambe de force en carton derriere, dos et chants en carton uni.
"""
from gym3_props_base import *
import gym3_tex_fans as TF
import bmesh
import numpy as np

# ================================================================== la feuille fans.png devient une famille de materiaux (une seule image, un seul appel de dessin pour tous les cartons)
META = TF.ensure()
FANS_LAY = {k: v for k, v in META['cells'].items() if k.startswith('fx_')}
pool_lib.IMGSIZE['fans'] = META['size']
if not getattr(pool_lib, '_fans_patched', False):
    _res0 = pool_lib.resolve; _gm0 = pool_lib.get_mat
    def _res(surf):
        if surf in FANS_LAY: gym3_common.USED.add(surf); return 'fans', FANS_LAY[surf]
        return _res0(surf)
    def _gm(key): return img_mat('fans') if key == 'fans' else _gm0(key)
    pool_lib.resolve = _res; pool_lib.get_mat = _gm; pool_lib._fans_patched = True

# ================================================================== silhouette : contour du champ de distance (voir gym3_tex_fans.silhouette)
def silhouette(pose_i, eps=0.006): return TF.silhouette(pose_i, eps=eps)

# ================================================================== geometrie : prismes extrudes
def _sw_uv(key, nz):
    x, y, w, h = FANS_LAY[key]; fy = 0.12 if nz > 0.5 else (0.9 if nz < -0.5 else 0.5)
    return ((x + 0.5 * w) / META['size'], 1 - (y + fy * h) / META['size'])

def _face(A, vs, uvs, si):
    f = A.bm.faces.new(vs); f.material_index = si
    for l, uv in zip(f.loops, uvs): l[A.uvl].uv = uv
    return f

def prism(A, loops, off, uvs_front=None, surf='fx_kraft'):
    """Prisme : loops = [exterieur, trous...] (listes de points 3D ; exterieur CCW vu de l'avant, trous CW), face avant dont la normale regarde le spectateur, extrudee de `off` vers l'arriere.
    uvs_front : UV de l'impression par boucle (sinon aplat de la case surf). Chants et dos : aplat surf (kraft). Avant et dos sont remplis (triangulation avec trous)."""
    si = A._slot('fans'); bm = A.bm
    nrm_f = Vector((0, 0, 0))
    for (p, q) in zip(loops[0], loops[0][1:] + loops[0][:1]):          # normale de Newell du contour exterieur
        p, q = Vector(p), Vector(q); nrm_f += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    nrm_f.normalize()
    vfs = [[bm.verts.new(Vector(p)) for p in lp] for lp in loops]; vbs = [[bm.verts.new(Vector(p) + Vector(off)) for p in lp] for lp in loops]
    for vf, vb in zip(vfs, vbs):                                       # chants
        n = len(vf)
        for i in range(n):
            j = (i + 1) % n; a, b, c, d = vf[i], vb[i], vb[j], vf[j]
            nz = (Vector(b.co) - Vector(a.co)).cross(Vector(d.co) - Vector(a.co)).normalized().z
            _face(A, [a, b, c, d], [_sw_uv(surf, nz)] * 4, si)
    def fill(vl, uvmap, normal, band):
        edges = []
        for vv in vl:
            for i in range(len(vv)): edges.append(bm.edges.get((vv[i], vv[(i + 1) % len(vv)])) or bm.edges.new((vv[i], vv[(i + 1) % len(vv)])))
        geom = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges, normal=normal)['geom']
        for f in [g for g in geom if isinstance(g, bmesh.types.BMFace)]:
            if f.normal.dot(normal) < 0: f.normal_flip()
            f.material_index = si
            for l in f.loops: l[A.uvl].uv = uvmap[l.vert] if uvmap else _sw_uv(surf, band)
    fmap = {v: uv for vf, uvs in zip(vfs, uvs_front or [None] * len(vfs)) if uvs for v, uv in zip(vf, uvs)}
    fill(vfs, fmap or None, nrm_f, nrm_f.z); fill(vbs, None, -nrm_f, -nrm_f.z)

POSE_STATS = {}

def add_fan(A, pose_i, x, y, z, s, flip, yaw, T=0.045, eps=0.006):
    """Un carton : plaque epaisse de la pose, pied (v = 0) pose en (x, y, z), echelle s, miroir flip, lacet yaw (le carton regarde -y quand yaw = 0), jambe de force derriere.
    Retourne (nombre de sommets de la silhouette, nombre de trous)."""
    outer, holes = silhouette(pose_i, eps); P = META['cells']['pose_%02d' % pose_i]; k = META['frame']['k']; W = META['size']
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    R = Vector((cy_, sy_, 0)); N = Vector((sy_, -cy_, 0)); O = Vector((x, y, z))
    fl = -1.0 if flip else 1.0
    L3 = []; LU = []
    for lp in [outer] + holes:
        pts3 = []; uvs = []
        for (u, v) in lp:
            pts3.append(O + R * (fl * u * s) + Vector((0, 0, v * s)) + N * (T / 2))
            px = P[0] + (u - TF.FU0) * k; py = P[1] + (TF.FVH - v) * k; uvs.append((px / W, 1 - py / W))
        if flip: pts3 = pts3[::-1]; uvs = uvs[::-1]               # miroir : le sens de parcours s'inverse pour garder la face avant tournee vers le spectateur
        L3.append(pts3); LU.append(uvs)
    prism(A, L3, -N * T, uvs_front=LU)
    # jambe de force : triangle de carton derriere (plaque de 3 cm), pied sur le banc (z), sommet accroche au dos a 0,52 s de haut
    back = O - N * (T / 2); foot = back - N * 0.13
    a, b, c = Vector((back.x, back.y, z + 0.52 * s)) + N * 0.006, Vector((foot.x, foot.y, z)), Vector((back.x, back.y, z))      # le haut du dos s'enfonce de 6 mm dans la plaque (contact reel) ; le pied reste a l'arriere de la plaque
    nrm = (b - a).cross(c - b).normalized()
    prism(A, [[a + nrm * 0.015, b + nrm * 0.015, c + nrm * 0.015]], -nrm * 0.03, surf='fx_kraft')
    return len(outer), len(holes)

# ================================================================== le public
def build_fans(parent, rng_seed=14):
    """40 fans en carton (16 poses x 2 sens), poses sur les 5 rangs de gradins, + pancarte BROSKY #1 tenue au-dessus d'un fan.
    Chaque carton : plaque de 4,5 cm, impression opaque, pied sur le banc (aucune partie enterree), jambe de force. Disposition : au moins 2 m entre deux cartons d'un meme rang, 3 profondeurs
    differentes (0, 6, 12 cm) pour que deux cartons qui se chevauchent vu du ring ne se touchent jamais."""
    A = Acc(); rng = random.Random(rng_seed)
    D = 0.9; H = 0.45; npose = len(TF.POSES)
    def bench(i):                                       # centre du banc du rang i : y (repere Blender) et dessus (z)
        yf = 10.6 + D * i; return yf + D - 0.28, H * (i + 1) + 0.45
    counts = [8, 8, 8, 8, 8]; deck = []
    EPS = (0.006, 0.007, 0.009, 0.011, 0.011)             # precision du contour par rang : plus on est loin du ring, moins il y a de sommets (le budget de triangles de la salle est de 80 000)
    # pancarte : un fan bras leves au rang 2, x = -3.2
    slots = [(2, -3.2, 0)]
    for i, n in enumerate(counts):
        xs = []
        tries = 0
        while len(xs) < n - (1 if i == 2 else 0) and tries < 4000:
            tries += 1; x = rng.uniform(-13.6, 13.6)
            if all(abs(x - u) >= 2.0 for u in xs) and (i != 2 or abs(x + 3.2) >= 2.0): xs.append(x)
        slots += [(i, x, None) for x in sorted(xs)]
    nverts = []
    for k, (i, x, forced) in enumerate(slots):
        if not deck: deck = list(range(npose)); rng.shuffle(deck)
        pose_i = 0 if forced == 0 else deck.pop()
        s = rng.uniform(1.0, 1.26) if k < 14 else rng.uniform(0.92, 1.12)
        yb, zt = bench(i); dy = (0.0, 0.06, 0.12)[k % 3]
        yaw = rng.uniform(-0.08, 0.08); flip = bool(rng.random() < 0.5)
        nverts.append((pose_i, add_fan(A, pose_i, x, yb - 0.10 + dy, zt, s, flip, yaw, eps=EPS[i])))
        if forced == 0:                                  # pancarte BROSKY #1 au-dessus de ce fan, sur un manche colle au dos du carton (contact reel)
            top = zt + 1.42 * s; yc_ = yb - 0.10 + dy; ys_ = yc_ + 0.045 / 2 + 0.012            # axe du manche : 1,2 cm derriere le dos (rayon du manche 2,5 cm : il mord dans la plaque)
            A.tube((x, ys_, zt + 0.5 * s), (x, ys_, top + 0.26), 0.011, 'fx_wood', seg=5)
            A.box((0.70, 0.035, 0.46), (x, ys_, top + 0.40), 'fx_kraft')
            A.decal('fansign_brosky', (x, ys_ - 0.0175, top + 0.40), 0.62, 0.40, (0, -1, 0), up=(0, 0, 1), off=0.012)
    POSE_STATS['poses'] = sorted({p for p, _ in nverts}); POSE_STATS['fans'] = len(nverts); POSE_STATS['verts'] = [n[0] for _, n in nverts]; POSE_STATS['trous'] = sum(n[1] for _, n in nverts)
    c = A.build('fans_cardboard', coll='Static', kind='static', outline=-1, smooth=False, parent=parent)
    c['poses'] = len(POSE_STATS['poses']); c['fans'] = len(nverts)
    return c

def build_stage_fans(items, name='stage_fans', parent=None):
    """Cartons epais ailleurs que sur les gradins (a appeler depuis la scene a la place des decalques `cut_*` de gym3_salle.py, lot D).
    items : liste de (pose, x, y, z, echelle, miroir, lacet) en repere Blender (y = -z du jeu, z = hauteur du plan d'appui du pied). Un objet static_ a part (pas de coque d'encre : elle est dans l'impression)."""
    A = Acc()
    for (pose_i, x, y, z, s, flip, yaw) in items: add_fan(A, pose_i, x, y, z, s, flip, yaw)
    return A.build(name, coll='Static', kind='static', outline=-1, smooth=False, parent=parent)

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
