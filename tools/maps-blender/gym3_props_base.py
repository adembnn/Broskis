"""Accessoires du gymnase de Millbrook : primitives communes (depliage plat, contour d'encre cuit, decalques, tubes epaissis), reperes et decor suspendu (fanions, guirlandes).
Nommage du jeu : phys_ (corps rigide), break_ (fracas : se brise), move_ (scripte), static_ ; proprietes mass et collider.
Importe gym3_common d'abord : la configuration de pool_lib (gym3-tex/) doit etre faite avant le premier `from pool_lib import *`.
"""
import gym3_common
import bpy, math, random
from mathutils import Vector
from pool_lib import *
import pool_lib
from gym3_common import V

PI = math.pi
OL = 0.035     # contour des accessoires (m) : grille commune piscine / gymnase
FINE = 0.02    # contour des elements fins (cordes, filets, guirlandes)

# ---- depliage propre des primitives : AUCUN decalage aleatoire par face (c'etait la mosaique des ballons et des coussins).
# Chaque face lit un ton fixe de la case selon son orientation : faces vers le haut = eclat (haut de la case), cotes = ton de base, faces vers le bas = ombre. Resultat : un aplat par face, des paliers de ton nets, aucun raccord.
def _uv_flat(self, faces, surf, density=1.0):
    key, rect = pool_lib.resolve(surf); si = self._slot(key); self.bm.normal_update(); W = IMGSIZE.get(key, 1024)
    for f in faces:
        f.material_index = si
        if rect is None:
            for l in f.loops: l[self.uvl].uv = (0.5, 0.5)
            continue
        x, y, w, h = rect; nz = f.normal.z
        fy = 0.12 if nz > 0.5 else (0.62 if surf == 'rubber' else 0.9) if nz < -0.5 else 0.5
        if surf == 'wood': fy = 0.5 if abs(nz) < 0.5 else 0.14
        for l in f.loops: l[self.uvl].uv = ((x + 0.5 * w) / W, 1 - (y + fy * h) / W)
Acc._uv_box = _uv_flat

_decal0 = Acc.decal
def _decal(self, name, center, width, height, face, up=(0, 0, 1), off=0.004, double=False):
    return _decal0(self, name, center, width, height, face, up=up, off=(max(off, 0.012) if off > 0 else 0.0), double=double)
Acc.decal = _decal

# ---- style trapu (grille commune) : les tubes fins sont epaissis, tout volume recoit un biseau et un contour d'encre (0,035 m ; 0,02 m si fin)
_tube0 = Acc.tube
def _tube(self, a, b, r, surf, seg=6, caps=True, r2=None, density=1.0):
    k = 2.3 if r < 0.03 else 1.5 if r < 0.07 else 1.0
    return _tube0(self, a, b, r * k, surf, seg=seg, caps=caps, r2=None if r2 is None else r2 * k, density=density)
Acc.tube = _tube
_build0 = Acc.build
NOINK = ('terrain', 'floor_decals', 'ceiling')

def bake_ink(ob):
    """Applique les modificateurs (biseau, contour), puis range la coque d'encre dans le materiau props : UV sur la bande d'encre de la case 'rubber'.
    Resultat : un seul materiau par objet (props), donc un appel de dessin au lieu de deux ; le jeu lit la coque avec le culling des faces arriere."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data; ob.modifiers.clear(); ob.data = me
    mats = [m for m in old.materials]; ink_idx = next((i for i, m in enumerate(mats) if m and m.name == 'M_ink'), None)
    if ink_idx is None: return
    pi = next((i for i, m in enumerate(mats) if m and m.name == 'M_props'), None)
    if pi is None: me.materials.append(get_mat('props')); pi = len(me.materials) - 1
    x, y, w, h = pool_lib.LAY['props']['rubber']; W = IMGSIZE.get('props', 1024); u = (x + 0.5 * w) / W; v = 1 - (y + 0.9 * h) / W
    uvl = me.uv_layers.active
    for poly in me.polygons:
        if poly.material_index == ink_idx:
            poly.material_index = pi
            for li in poly.loop_indices: uvl.data[li].uv = (u, v)
    me.materials.pop(index=ink_idx)
    bpy.data.meshes.remove(old)

def _build(self, name, loc=(0, 0, 0), yaw=0.0, rot=None, coll='Static', kind=None, mass=None, collider=None, bevel=0.0, outline=0.0, smooth=True, parent=None, bseg=2):
    if name in NOINK or coll in ('Fighters', 'Decals'):
        return _build0(self, name, loc, yaw, rot, coll, kind, mass, collider, 0.0, 0.0, smooth, parent, bseg)
    fine = 0 < outline <= 0.02; ol = 0.0 if outline < 0 else (FINE if fine else 0.035)
    ob = _build0(self, name, loc, yaw, rot, coll, kind, mass, collider, 0.0 if (fine or bevel < 0 or ol == 0) else (bevel or 0.0), ol, smooth, parent, 1)
    if ol: bake_ink(ob)
    return ob
Acc.build = _build

def rotz(x, y, yaw): return x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)

def yaw_to(frm, to):
    """Cap Blender (lacet) pour qu'un objet dont l'avant est +x regarde vers `to`, depuis `frm` (x, z) du plan jeu."""
    return math.atan2(-(to[1] - frm[1]), to[0] - frm[0])

def steps_(a, b, h):
    n = max(1, int(math.ceil((b - a) / h - 1e-6))); k = (b - a) / n
    return [a + k * i for i in range(n)] + [b]

# ================================================================== decor : guirlandes, fanions
def bunting(A, p0, p1, sag, n, cols=('yellow', 'green', 'navy', 'cream')):
    """Fanions en papier sur une ficelle (tournee fauchee)."""
    p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t); pts.append(p)
    A.polytube(pts, 0.007, 'cream', sides=4)
    d = (p1 - p0); d.z = 0; d.normalize()
    for i in range(n):
        t = (i + 0.5) / n; p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
        A.poly([p - d * 0.22, p + d * 0.22, p + V(0, 0, -0.5)], cols[i % len(cols)], double=True)

def string_lights(A, p0, p1, sag, n):
    p0, p1 = Vector(p0), Vector(p1); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t); pts.append(q)
    A.polytube(pts, 0.008, 'rubber', sides=4)
    for i in range(n):
        t = (i + 0.5) / n; q = p0.lerp(p1, t); q.z -= sag * 4 * t * (1 - t) + 0.07
        A.sphere(0.11, q, 'glow_warm', seg=6, rings=4)
