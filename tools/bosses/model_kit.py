"""Kit de modélisation de personnages haute qualité pour les boss de BROSKIS (fiche #16, lot « modèle »).

Pourquoi : les premiers boss (Gary V1) étaient ~40 primitives rigides, un aplat de couleur par pièce. Ce kit produit
un corps UNIQUE à peau lisse (volumes arrondis fusionnés par SDF / remaillage voxel, plis creusés, détails posés à
la surface), skinné sur le squelette KayKit Rig_Medium du jeu (poids transférés depuis un perso KayKit), avec une
bibliothèque de détails durs et mous (coutures, rivets, boucles, sangles, mèches...). La texture peinte est cuite par
`texture_bake.py` ; l'ensemble est prouvé par `test_model.py`.

Flux type (voir test_model.py) :

    kit = Kit("brutus", voxel=0.012)                      # rig KayKit + mesh de référence des poids
    kit.region("skin", kind="skin", colors=(...), ...)    # matières peintes (id -> procédural)
    kit.vol.blob(...); kit.vol.limb(...); kit.cut.limb(...)   # volumes organiques (ajout / creusé)
    kit.build_body(target_tris=14000)                     # union lisse -> H (haute déf.) + L (basse déf.)
    kit.band(...); kit.rivets(...); kit.tufts(...)        # détails posés à la surface de H
    kit.assemble()                                        # L + détails -> un mesh
    kit.skin()                                            # poids : transfert KayKit, nettoyage, 4 influences max
    texture_bake.bake(kit, size=2048)                     # UV + atlas albédo + masque d'émission
    kit.split_groups(); kit.export(...)                   # <= 4 meshes, glb

Lancer Blender :  blender --background --python tools/bosses/test_model.py
Toutes les unités sont celles du rig KayKit (perso ~2,4 de haut, pieds à z = 0, face vers -Y).
"""
import bpy, bmesh, math, os, sys, random, json, subprocess
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib  # noqa: E402  (lib.py n'est pas modifié ; on réutilise _ensure_rig_glb, export, etc.)

REPO = lib.REPO
CACHE = lib.CACHE
PACKS = os.path.join(REPO, "public", "assets", "packs", "animations")
MAX_REGIONS = 12            # 3 attributs one-hot RGBA (regA/regB/regC)
MIRX = Matrix.Diagonal((-1, 1, 1, 1))
BASE_ACTIONS = set()


# ======================================================================================= chargement du rig
def _decompress(src, dst):
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(f'npx -y @gltf-transform/cli@4 copy "{src}" "{dst}"', shell=True, check=True)
    return dst


def load_rig_with_reference(with_packs=True):
    """Scène vide + squelette Rig_Medium + ses 13 clips + (option) tous les clips des packs (Melee_*, Throw...).
    Renvoie (armature, mesh_de_référence_des_poids). Le mesh de référence est la fusion du corps du Barbarian KayKit."""
    lib.reset()
    bpy.ops.import_scene.gltf(filepath=lib._ensure_rig_glb())
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    arm.name = "Rig"
    keep = ["Barbarian_Body", "Barbarian_ArmLeft", "Barbarian_ArmRight", "Barbarian_Head", "Barbarian_LegLeft", "Barbarian_LegRight"]
    refs = [bpy.data.objects[n] for n in keep]
    for o in list(bpy.context.scene.objects):
        if o.type != "ARMATURE" and o not in refs:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in refs:
        o.select_set(True)
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.parent = None
    bpy.context.view_layer.objects.active = refs[0]
    bpy.ops.object.join()
    ref = bpy.context.active_object
    ref.name = "_KayKitRef"
    ref.hide_render = True
    for a in bpy.data.actions:
        a.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = None
    global BASE_ACTIONS
    BASE_ACTIONS = {a.name for a in bpy.data.actions}
    if with_packs:
        for f in sorted(os.listdir(PACKS)):
            if not f.endswith(".glb"):
                continue
            tmp = _decompress(os.path.join(PACKS, f), os.path.join(CACHE, "packs", f))
            before = set(bpy.context.scene.objects)
            bpy.ops.import_scene.gltf(filepath=tmp)
            for o in set(bpy.context.scene.objects) - before:
                bpy.data.objects.remove(o, do_unlink=True)
        for a in bpy.data.actions:
            a.use_fake_user = True
    return arm, ref


# ======================================================================================= géométrie (bmesh)
def _catmull(P, R, per_seg):
    """Spline Catmull-Rom à travers les points P (rayons R interpolés). Renvoie deux listes."""
    if len(P) < 3 or per_seg <= 1:
        return list(P), list(R)
    out_p, out_r = [], []
    n = len(P)
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        for k in range(per_seg):
            t = k / per_seg
            t2, t3 = t * t, t * t * t
            p = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out_p.append(p)
            out_r.append(R[i] * (1 - t) + R[i + 1] * t)
    out_p.append(P[-1])
    out_r.append(R[-1])
    return out_p, out_r


class Geo:
    """Accumulateur de géométrie : un bmesh avec, par sommet, `region` (id de matière peinte) et `item` (id de pièce
    rigide ; -1 = corps souple). Sert pour les volumes organiques (union voxel) ET pour les détails posés."""

    def __init__(self):
        self.bm = bmesh.new()
        self.reg = self.bm.verts.layers.float.new("region")
        self.itm = self.bm.verts.layers.float.new("item")
        self.swa = self.bm.verts.layers.float.new("swatch")   # 1 = pièce sans îlot UV (rampe de couleur en bas de l'atlas)
        self.alo = self.bm.verts.layers.float.new("along")    # 0..1 le long d'une mèche (position dans la rampe)
        self.swatch_flag = False
        self.items = 0

    # -- utilitaires
    def new_item(self):
        self.items += 1
        return self.items - 1

    def _tag(self, verts, region, item=-1, along=None):
        for v in verts:
            v[self.reg] = float(region)
            v[self.itm] = float(item)
            v[self.swa] = 1.0 if self.swatch_flag else 0.0
            if along is not None:
                v[self.alo] = along

    def _since(self, n0):
        """Sommets créés depuis que le bmesh en comptait n0 (robuste aux sommets supprimés par un biseau)."""
        self.bm.verts.ensure_lookup_table()
        return [self.bm.verts[i] for i in range(n0, len(self.bm.verts))]

    def _orient(self, faces):
        bmesh.ops.recalc_face_normals(self.bm, faces=list(faces))

    def tri_count(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    # -- volumes
    def blob(self, c, r, region, rot=(0, 0, 0), sub=4, mirror=False, item=-1):
        """Ellipsoïde de centre c, rayons r=(rx,ry,rz) (ou un nombre), rotation Euler (radians)."""
        r = (r, r, r) if not hasattr(r, "__len__") else r
        M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((r[0], r[1], r[2], 1))
        for m in ([M, MIRX @ M @ MIRX] if mirror else [M]):
            g = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0, matrix=m)
            self._tag(g["verts"], region, item)
            if m.determinant() < 0:
                bmesh.ops.reverse_faces(self.bm, faces=list({f for v in g["verts"] for f in v.link_faces}))
        return self

    def spindle(self, a, b, r, region, bulge=1.0, mirror=False, sub=4, squash=1.0, item=-1):
        """Muscle / fuseau d'un point a à un point b (rayon max r au milieu), aplati d'un facteur `squash` selon X local."""
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((r * squash, r, L / 2 * bulge, 1))
        for m in ([M, MIRX @ M @ MIRX] if mirror else [M]):
            g = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0, matrix=m)
            self._tag(g["verts"], region, item)
            if m.determinant() < 0:
                bmesh.ops.reverse_faces(self.bm, faces=list({f for v in g["verts"] for f in v.link_faces}))
        return self

    def limb(self, pts, radii, region, sides=20, per_seg=6, mirror=False, caps=True, closed=False, item=-1, aspect=1.0):
        """Tube à rayon variable le long d'une spline (bras, jambe, queue, mèche...). Fermé aux deux bouts (volume)."""
        for flip in ([False, True] if mirror else [False]):
            P = [Vector((-p[0], p[1], p[2])) if flip else Vector(p) for p in pts]
            R = list(radii) if hasattr(radii, "__len__") else [radii] * len(P)
            sp, sr = _catmull(P, R, per_seg)
            self._sweep(sp, sr, region, sides, caps, closed, item, aspect, reverse=flip)
        return self

    def _sweep(self, sp, sr, region, sides, caps, closed, item, aspect=1.0, reverse=False):
        n = len(sp)
        tans = []
        for i in range(n):
            a = sp[(i - 1) % n] if closed else sp[max(i - 1, 0)]
            b = sp[(i + 1) % n] if closed else sp[min(i + 1, n - 1)]
            t = (b - a)
            tans.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
        ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
        nrm = (ref - tans[0] * ref.dot(tans[0])).normalized()
        rings = []
        for i in range(n):
            nrm = (nrm - tans[i] * nrm.dot(tans[i]))
            nrm = nrm.normalized() if nrm.length > 1e-9 else Vector((1, 0, 0))
            bn = tans[i].cross(nrm)
            ring = []
            for k in range(sides):
                th = 2 * math.pi * k / sides
                ring.append(self.bm.verts.new(sp[i] + (nrm * math.cos(th) * aspect + bn * math.sin(th)) * sr[i]))
            rings.append(ring)
        faces = []
        last = n if closed else n - 1
        for i in range(last):
            A, B = rings[i], rings[(i + 1) % n]
            for k in range(sides):
                faces.append(self.bm.faces.new((A[k], A[(k + 1) % sides], B[(k + 1) % sides], B[k])))
        allv = [v for r in rings for v in r]
        if caps and not closed:
            for ring, pt in ((rings[0], sp[0]), (rings[-1], sp[-1])):
                c = self.bm.verts.new(pt)
                allv.append(c)
                for k in range(sides):
                    faces.append(self.bm.faces.new((ring[(k + 1) % sides], ring[k], c)))
        self._tag(allv, region, item)
        for i, ring in enumerate(rings):
            for v in ring:
                v[self.alo] = i / max(n - 1, 1)
        self._orient(faces)
        return allv

    def box(self, c, size, region, rot=(0, 0, 0), bevel=0.01, item=-1, mirror=False):
        M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
        for m in ([M, MIRX @ M @ MIRX] if mirror else [M]):
            n0 = len(self.bm.verts)
            g = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m @ Matrix.Diagonal((size[0], size[1], size[2], 1)))
            if bevel > 0:
                edges = list({e for v in g["verts"] for e in v.link_edges})
                bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=2, profile=0.6, affect="EDGES")
            verts = self._since(n0)
            self._tag(verts, region, item)
            if m.determinant() < 0:
                bmesh.ops.reverse_faces(self.bm, faces=list({f for v in verts for f in v.link_faces}))
        return self

    def cylinder(self, c, axis, r, h, region, sides=16, bevel=0.0, item=-1, r2=None):
        """Cylindre / cône tronqué d'axe `axis` (vecteur), longueur h, centré en c."""
        axis = Vector(axis).normalized()
        q = Vector((0, 0, 1)).rotation_difference(axis)
        M = Matrix.Translation(c) @ q.to_matrix().to_4x4()
        n0 = len(self.bm.verts)
        g = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r, radius2=(r if r2 is None else r2),
                                  depth=h, matrix=M)
        if bevel > 0:
            edges = list({e for v in g["verts"] for e in v.link_edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=2, profile=0.6, affect="EDGES")
        self._tag(self._since(n0), region, item)
        return self

    def torus(self, c, axis, R, r, region, segs=24, sides=8, item=-1, squash=(1, 1)):
        axis = Vector(axis).normalized()
        q = Vector((0, 0, 1)).rotation_difference(axis)
        pts = [Vector(c) + q @ Vector((math.cos(2 * math.pi * i / segs) * R * squash[0], math.sin(2 * math.pi * i / segs) * R * squash[1], 0)) for i in range(segs)]
        self._sweep(pts, [r] * segs, region, sides, False, True, item)
        return self

    def to_object(self, name):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def _dedupe_attrs(me):
    return me


# ======================================================================================= surface (projection de détails)
class Surface:
    """BVH de la peau haute définition : projette des points guides sur la peau (détails collés à la surface)."""

    def __init__(self, obj):
        dg = bpy.context.evaluated_depsgraph_get()
        self.bvh = BVHTree.FromObject(obj, dg)

    def snap(self, p, off=0.0):
        loc, nrm, idx, dist = self.bvh.find_nearest(Vector(p))
        return loc + nrm * off, nrm

    def cast(self, origin, direction, off=0.0):
        """Tir de rayon (pour viser depuis l'extérieur : ex. la face avant du torse)."""
        loc, nrm, idx, dist = self.bvh.ray_cast(Vector(origin), Vector(direction).normalized())
        if loc is None:
            return None
        return loc + nrm * off, nrm


# ======================================================================================= le kit
class Kit:
    def __init__(self, name, voxel=0.012, seed=1):
        self.name = name
        self.voxel = voxel
        self.retopo = "quadriflow"      # ou "decimate"
        self.arm, self.ref = load_rig_with_reference()
        self.base_actions = set(BASE_ACTIONS)
        self.regions = {}               # nom -> dict(id, kind, ...)
        self.vol = Geo()                # volumes organiques additifs
        self.cut = Geo()                # volumes soustractifs (plis, creux)
        self.det = Geo()                # détails posés (pièces rigides)
        self.groups = {}                # nom de groupe de visibilité -> id (corps, tête phase 2, accessoires...)
        self.item_group = {}            # item -> id de groupe
        self.keep = []                  # zones à ne pas décimer (visage, mains) : (centre, rayon)
        self.rng = random.Random(seed)
        self.H = self.L = self.surf = self.mesh = None
        self._swatch_regions = set()
        self.reserved = []              # (nom d'os futur, os de repli, fonction de poids)

    # ---------------------------------------------------------------- matières peintes
    def region(self, name, kind="plain", colors=("#555555", "#888888", "#bbbbbb"), **params):
        """Déclare une matière peinte. kind : plain/skin/fur/fabric/leather/metal/foam/paint (voir texture_bake.py).
        colors = (ombre, base, lumière) : trois teintes (ombres froides, lumières chaudes : à toi de les décaler)."""
        if name in self.regions:
            return self.regions[name]["id"]
        if len(self.regions) >= MAX_REGIONS:
            raise ValueError(f"max {MAX_REGIONS} matières peintes")
        self.regions[name] = dict(id=len(self.regions), kind=kind, colors=list(colors), **params)
        return self.regions[name]["id"]

    def rid(self, name):
        return self.regions[name]["id"]

    def group(self, name):
        if name not in self.groups:
            self.groups[name] = len(self.groups)
        return self.groups[name]

    def keep_detail(self, c, r):
        self.keep.append((Vector(c), r))

    # ---------------------------------------------------------------- corps lisse
    def build_body(self, target_tris=14000, smooth_iter=8):
        """Union des volumes, creusage des plis, lissage -> H (haute définition, sert à cuire et à poser les détails)
        puis L = H décimé (le vrai mesh du jeu). Chaque sommet reçoit l'id de la matière du volume le plus proche."""
        import time
        t0 = time.time()
        src = self.vol.to_object("_vol_src")
        src.hide_render = True
        # kd-tree des sommets sources (id de matière) : sert à reprojeter les ids après remaillage
        kd = KDTree(len(src.data.vertices))
        ids = np.zeros(len(src.data.vertices))
        reg_attr = src.data.attributes["region"]
        for i, v in enumerate(src.data.vertices):
            kd.insert(v.co, i)
            ids[i] = reg_attr.data[i].value
        kd.balance()
        # 1) union par remaillage voxel
        H = self._voxelize(src, "_H")
        # 2) plis creusés (union des cutters puis différence booléenne)
        if self.cut.bm.verts:
            cut = self._voxelize(self.cut.to_object("_cut_src"), "_cut")
            mod = H.modifiers.new("cut", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.object = cut
            mod.solver = "MANIFOLD" if "MANIFOLD" in mod.bl_rna.properties["solver"].enum_items.keys() else "EXACT"
            self._apply(H, mod)
            bpy.data.objects.remove(cut, do_unlink=True)
            self._voxelize(H, None, in_place=True)          # nettoie les arêtes de la booléenne
        # 3) lissage des marches de voxels
        sm = H.modifiers.new("smooth", "SMOOTH")
        sm.factor = 0.6
        sm.iterations = smooth_iter
        self._apply(H, sm)
        for p in H.data.polygons:
            p.use_smooth = True
        # 4) ids de matière sur H
        n = len(H.data.vertices)
        co = np.empty(n * 3)
        H.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        hid = np.zeros(n)
        for i in range(n):
            hid[i] = ids[kd.find(Vector(co[i]))[1]]
        self._set_region_attrs(H, hid)
        self.H = H
        # 5) basse définition : décimation, plus fine sur les zones `keep` (visage, mains)
        L = H.copy()
        L.data = H.data.copy()
        L.name = "_L"
        L.hide_render = False
        bpy.context.scene.collection.objects.link(L)
        self._decimate(L, target_tris)
        self.L = L
        bpy.context.view_layer.update()
        self.surf = Surface(H)
        self._log(f"corps : H {len(H.data.polygons)} tris, L {self._tris(L)} tris ({time.time() - t0:.1f} s)")
        return H, L

    def _log(self, s):
        print(f"[kit:{self.name}] {s}", flush=True)

    @staticmethod
    def _tris(o):
        o.data.calc_loop_triangles()
        return len(o.data.loop_triangles)

    def _apply(self, obj, mod):
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)

    def _voxelize(self, obj, name, in_place=False, voxel=None):
        mod = obj.modifiers.new("remesh", "REMESH")
        mod.mode = "VOXEL"
        mod.voxel_size = voxel or self.voxel
        mod.adaptivity = 0.0
        self._apply(obj, mod)
        if name:
            obj.name = name
            obj.data.name = name
        return obj

    def _quadriflow(self, L, target_tris):
        """Retopologie automatique en quads réguliers (boucles propres autour des articulations) : meilleur pour déformer
        et pour l'ombrage que la décimation. Symétrie X. Renvoie True si réussi."""
        bpy.ops.object.select_all(action="DESELECT")
        L.select_set(True)
        bpy.context.view_layer.objects.active = L
        try:
            r = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=True, use_preserve_sharp=False, use_preserve_boundary=False,
                                                 preserve_attributes=False, smooth_normals=True, mode="FACES",
                                                 target_faces=int(target_tris / 2), seed=3)
        except RuntimeError as e:
            self._log(f"quadriflow a échoué : {e}")
            return False
        return "FINISHED" in r

    def _decimate(self, L, target):
        n0 = len(L.data.polygons)
        if self.retopo == "quadriflow":
            # pré-décime H à ~3x la cible (quadriflow est lent sur 100k+ faces), puis retopo en quads
            pre = L.modifiers.new("pre", "DECIMATE")
            pre.decimate_type = "COLLAPSE"
            pre.ratio = min(1.0, target * 3.0 / n0)
            self._apply(L, pre)
            if self._quadriflow(L, target):
                kd = KDTree(len(self.H.data.vertices))
                for i, v in enumerate(self.H.data.vertices):
                    kd.insert(v.co, i)
                kd.balance()
                hid = self._read_ids(self.H)
                lid = np.array([hid[kd.find(v.co)[1]] for v in L.data.vertices])
                self._set_region_attrs(L, lid)
                for p in L.data.polygons:
                    p.use_smooth = True
                return
        # groupe « keep » : les sommets proches des zones de détail sont protégés
        if self.keep:
            vg = L.vertex_groups.new(name="_keep")
            for v in L.data.vertices:
                w = 0.0
                for c, r in self.keep:
                    d = (v.co - c).length
                    if d < r:
                        w = max(w, 1.0 - (d / r) ** 2 * 0.5)
                if w > 0:
                    vg.add([v.index], w, "REPLACE")
        mod = L.modifiers.new("dec", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        # le ratio s'applique au nombre de faces ; les zones protégées gardent plus de densité, on vise un peu bas
        mod.ratio = min(1.0, target * (0.82 if self.keep else 1.0) / max(n0, 1))
        if self.keep:
            mod.vertex_group = "_keep"
            mod.vertex_group_factor = 6.0
            mod.invert_vertex_group = True
        self._apply(L, mod)
        # la protection des zones fines laisse plus de faces que visé : on resserre par passes jusqu'à la cible
        for _ in range(3):
            cur = self._tris(L)
            if cur <= target * 1.04:
                break
            m2 = L.modifiers.new("dec2", "DECIMATE")
            m2.decimate_type = "COLLAPSE"
            m2.ratio = target / cur
            if self.keep:
                m2.vertex_group = "_keep"
                m2.vertex_group_factor = 6.0
                m2.invert_vertex_group = True
            self._apply(L, m2)
        if self.keep:
            L.vertex_groups.clear()
        # re-projette les ids de matière : H -> L (plus proche sommet)
        kd = KDTree(len(self.H.data.vertices))
        for i, v in enumerate(self.H.data.vertices):
            kd.insert(v.co, i)
        kd.balance()
        hid = self._read_ids(self.H)
        lid = np.array([hid[kd.find(v.co)[1]] for v in L.data.vertices])
        self._set_region_attrs(L, lid)
        for p in L.data.polygons:
            p.use_smooth = True

    # ---------------------------------------------------------------- matières : attributs one-hot (regA/regB/regC)
    def _read_ids(self, obj):
        a = obj.data.attributes.get("region")
        out = np.zeros(len(obj.data.vertices))
        a.data.foreach_get("value", out)
        return out

    def _set_region_attrs(self, obj, ids):
        me = obj.data
        n = len(me.vertices)
        if "region" not in me.attributes:
            me.attributes.new("region", "FLOAT", "POINT")
        me.attributes["region"].data.foreach_set("value", np.asarray(ids, dtype=np.float32))
        for k, nm in enumerate(("regA", "regB", "regC")):
            if nm not in me.attributes:
                me.attributes.new(nm, "FLOAT_COLOR", "POINT")
            arr = np.zeros((n, 4), dtype=np.float32)
            for c in range(4):
                arr[:, c] = (np.round(ids) == (k * 4 + c)).astype(np.float32)
            me.attributes[nm].data.foreach_set("color", arr.ravel())

    # ---------------------------------------------------------------- détails : bibliothèque
    def _det_item(self, group):
        it = self.det.new_item()
        self.item_group[it] = self.group(group)
        return it

    class _Swatch:
        def __init__(self, kit):
            self.kit = kit

        def __enter__(self):
            self.kit.det.swatch_flag = True

        def __exit__(self, *a):
            self.kit.det.swatch_flag = False

    def swatch(self):
        """with kit.swatch(): ... les pièces créées n'ont pas d'îlot UV : leur couleur vient d'une rampe (mèches, rivets)."""
        return Kit._Swatch(self)

    def _proj(self, pts, off):
        out = []
        for p in pts:
            loc, nrm = self.surf.snap(p, off)
            out.append((loc, nrm))
        return out

    def band(self, pts, width, thick, region, group="body", off=-0.004, per_seg=4, spacing=0.06, rigid=True, closed=False,
             profile="round", n_items=1):
        """Ruban collé à la peau le long d'un chemin : galon, sangle, scotch, ceinture, couture large.
        Les points guides sont projetés sur H ; `off` négatif = légèrement enfoncé (pas de jour sous le ruban)."""
        P = [Vector(p) for p in pts]
        sp, _ = _catmull(P, [0] * len(P), per_seg) if not closed else _catmull(P + [P[0], P[1]], [0] * (len(P) + 2), per_seg)
        if closed:
            sp = sp[:-per_seg - 1]
        proj = self._proj(sp, 0.0)
        if spacing:
            proj = self._resample(proj, spacing)
        it = self._det_item(group)
        w, t = width / 2, thick
        prof = {"round": [(-w, 0), (-w * 0.85, t * 0.8), (0, t), (w * 0.85, t * 0.8), (w, 0)],
                "flat": [(-w, 0), (-w, t), (w, t), (w, 0)],
                "ridge": [(-w, 0), (-w * 0.6, t * 0.7), (0, t), (w * 0.6, t * 0.7), (w, 0)]}[profile]
        rings = []
        n = len(proj)
        for i, (loc, nrm) in enumerate(proj):
            a = proj[(i - 1) % n][0] if closed else proj[max(i - 1, 0)][0]
            b = proj[(i + 1) % n][0] if closed else proj[min(i + 1, n - 1)][0]
            tan = (b - a)
            tan = tan - nrm * tan.dot(nrm)
            if tan.length < 1e-9:
                continue
            tan.normalize()
            side = tan.cross(nrm).normalized()
            ring = [self.det.bm.verts.new(loc + side * px + nrm * (off + py)) for px, py in prof]
            rings.append(ring)
        m = len(prof)
        faces = []
        last = len(rings) if closed else len(rings) - 1
        for i in range(last):
            A, B = rings[i], rings[(i + 1) % len(rings)]
            for k in range(m):
                faces.append(self.det.bm.faces.new((A[k], A[(k + 1) % m], B[(k + 1) % m], B[k])))
        if not closed:
            for ring in (rings[0], rings[-1]):
                faces.append(self.det.bm.faces.new(ring))
        verts = [v for r in rings for v in r]
        self.det._tag(verts, self.rid(region), it)
        self.det._orient(faces)
        return it

    def det_tris(self):
        return self.det.tri_count()

    @staticmethod
    def _resample(proj, spacing):
        out = [proj[0]]
        acc = 0.0
        for i in range(1, len(proj)):
            acc += (proj[i][0] - proj[i - 1][0]).length
            if acc >= spacing:
                out.append(proj[i])
                acc = 0.0
        if out[-1] is not proj[-1]:
            out.append(proj[-1])
        return out

    def ridge(self, pts, r, region, group="body", **kw):
        """Couture / pli en relief : demi-tube posé sur la peau."""
        return self.band(pts, r * 2, r, region, group, off=-r * 0.35, profile="ridge", **kw)

    def stitches(self, pts, region, group="body", gap=0.055, size=(0.03, 0.008, 0.012), off=0.0, cross=True):
        """Points de couture : petites bâtonnets alternés le long d'un chemin (un item chacun pour rester rigides)."""
        P = [Vector(p) for p in pts]
        sp, _ = _catmull(P, [0] * len(P), 6)
        proj = self._resample(self._proj(sp, 0.0), gap)
        for i in range(1, len(proj) - 1):
            loc, nrm = proj[i]
            tan = proj[i + 1][0] - proj[i - 1][0]
            tan = (tan - nrm * tan.dot(nrm))
            if tan.length < 1e-9:
                continue
            tan.normalize()
            side = tan.cross(nrm).normalized()
            ang = (0.5 if cross else 0.0) * (1 if i % 2 else -1)
            xdir = (side * math.cos(ang) + tan * math.sin(ang)).normalized()
            m3 = Matrix((xdir, nrm.cross(xdir), nrm)).transposed()
            it = self._det_item(group)
            M = Matrix.Translation(loc + nrm * (off - 0.002)) @ m3.to_4x4()
            g = bmesh.ops.create_cube(self.det.bm, size=1.0, matrix=M @ Matrix.Diagonal((size[0], size[1], size[2], 1)))
            with self.swatch():
                self.det._tag(g["verts"], self.rid(region), it, along=0.6)
        return self

    def rivets(self, positions, r, region, group="body", off=0.0, dome=0.6, sides=6, aim=None):
        """Rivets / boutons / clous : dômes aplatis posés sur la peau (position projetée, orientés selon la normale)."""
        for p in positions:
            loc, nrm = self.surf.snap(p, 0.0)
            it = self._det_item(group)
            q = Vector((0, 0, 1)).rotation_difference(nrm)
            M = Matrix.Translation(loc + nrm * (off - r * 0.15)) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((r, r, r * dome, 1))
            g = bmesh.ops.create_uvsphere(self.det.bm, u_segments=sides, v_segments=max(3, sides // 2), radius=1.0, matrix=M)
            with self.swatch():
                self.det._tag(g["verts"], self.rid(region), it, along=0.62)
        return self

    def plate(self, c, size, region, group="body", rot=(0, 0, 0), bevel=0.012, snap=True, off=0.0):
        """Plaque rigide biseautée (boucle, badge, genouillère) ; orientée sur la normale locale si snap."""
        it = self._det_item(group)
        if snap:
            loc, nrm = self.surf.snap(c, 0.0)
            q = Vector((0, 0, 1)).rotation_difference(nrm)
            M = Matrix.Translation(loc + nrm * (off + size[2] / 2 - 0.005)) @ q.to_matrix().to_4x4() @ Euler(rot).to_matrix().to_4x4()
        else:
            M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
        n0 = len(self.det.bm.verts)
        g = bmesh.ops.create_cube(self.det.bm, size=1.0, matrix=M @ Matrix.Diagonal((size[0], size[1], size[2], 1)))
        edges = list({e for v in g["verts"] for e in v.link_edges})
        bmesh.ops.bevel(self.det.bm, geom=edges, offset=bevel, segments=2, profile=0.6, affect="EDGES")
        self.det._tag(self.det._since(n0), self.rid(region), it)
        return it

    def item_geo(self, region, group="body"):
        """Ouvre un item rigide pour y ajouter soi-même de la géométrie via self.det (blob/limb/box...) : renvoie l'id."""
        return self._det_item(group)

    def tufts(self, count, region, group="body", where=None, length=(0.08, 0.16), width=0.022, flow=(0, 0, -1), bend=0.5,
              strands=3, sides=3, rings=4, up=0.0, dir_bias=0.55):
        """Mèches de poils/fourrure : fines pointes courbes (prismes triangulaires effilés), semées sur la peau H.
        `where(p, n) -> bool` limite les zones. Chaque mèche est un item rigide (une touffe de `strands` brins)."""
        me = self.H.data
        me.calc_loop_triangles()
        tris = me.loop_triangles
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        areas, cands = [], []
        for t in tris:
            a, b, c = (Vector(co[i]) for i in t.vertices)
            n = (b - a).cross(c - a)
            ar = n.length / 2
            if ar < 1e-9:
                continue
            cen = (a + b + c) / 3
            nn = n.normalized()
            if where is None or where(cen, nn):
                areas.append(ar)
                cands.append((a, b, c, nn))
        if not cands:
            return self
        areas = np.array(areas)
        areas /= areas.sum()
        pick = np.random.default_rng(self.rng.randrange(1 << 30)).choice(len(cands), size=count, p=areas)
        flow = Vector(flow).normalized()
        for idx in pick:
            a, b, c, nn = cands[idx]
            u, v = self.rng.random(), self.rng.random()
            if u + v > 1:
                u, v = 1 - u, 1 - v
            p = a + (b - a) * u + (c - a) * v
            it = self._det_item(group)
            for s in range(strands):
                j = Vector((self.rng.uniform(-1, 1), self.rng.uniform(-1, 1), self.rng.uniform(-1, 1))) * width * 0.9
                base = p + j - nn * 0.01
                L = self.rng.uniform(*length)
                d0 = (nn * (1 - dir_bias) + flow * dir_bias + Vector((0, 0, up))).normalized()
                pts, rad = [], []
                cur, d = base, (nn * 0.85 + d0 * 0.15).normalized()
                for k in range(rings):
                    f = k / (rings - 1)
                    pts.append(cur.copy())
                    rad.append(width * 0.5 * (0.75 + 0.5 * math.sin(math.pi * min(f * 1.25, 1.0) * 0.8) - 0.55 * f ** 2) + 0.002)
                    d = (d + (d0 + flow * bend) * 0.38 * (1.0 if k else 0.0)).normalized()
                    cur = cur + d * (L / (rings - 1))
                with self.swatch():
                    self.det._sweep(pts, rad, self.rid(region), sides, False, False, it)
        return self

    # ---------------------------------------------------------------- assemblage L + détails
    def assemble(self):
        """Fusionne L (corps) et les détails dans UN mesh `<nom>_all` (attributs : region/regA-C, item, grp)."""
        det = self.det.to_object("_det") if self.det.bm.verts else None
        me_l = self.L.data
        nL = len(me_l.vertices)
        # corps : item = -1, groupe = 'body'
        body_g = self.group("body")
        self._swatch_regions = set()
        for nm in ("swatch", "along"):
            self.L.data.attributes.new(nm, "FLOAT", "POINT")
        self._set_item_grp(self.L, np.full(nL, -1.0), np.full(nL, body_g, dtype=np.float32))
        objs = [self.L]
        if det:
            n = len(det.data.vertices)
            itm = np.zeros(n)
            det.data.attributes["item"].data.foreach_get("value", itm)
            reg = np.zeros(n)
            det.data.attributes["region"].data.foreach_get("value", reg)
            grp = np.array([self.item_group[int(i)] for i in itm], dtype=np.float32)
            self._set_region_attrs(det, reg)
            self._set_item_grp(det, itm, grp, keep_item=True)
            swv = np.zeros(n)
            det.data.attributes["swatch"].data.foreach_get("value", swv)
            self._swatch_regions = set(reg[swv > 0.5].tolist())
            for p in det.data.polygons:
                p.use_smooth = True
            objs.append(det)
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        out = bpy.context.active_object
        out.name = f"{self.name}_all"
        out.data.name = out.name
        self.mesh = out
        self.det_copy = None
        self._log(f"assemblé : {self._tris(out)} tris ({nL} sommets corps)")
        return out

    def _set_item_grp(self, obj, itm, grp, keep_item=False):
        me = obj.data
        for nm, arr in (("item", itm), ("grp", grp)):
            if nm not in me.attributes:
                me.attributes.new(nm, "FLOAT", "POINT")
            me.attributes[nm].data.foreach_set("value", np.asarray(arr, dtype=np.float32))

    # ---------------------------------------------------------------- peau : poids
    def skin(self, max_influence=4, smooth_passes=2, rigid_items=True):
        """Poids transférés depuis le mesh KayKit (nearest face interpolée), lissés, normalisés à 4 influences max ;
        les pièces rigides (items : boucles, rivets, mèches) prennent la moyenne des poids de leur surface.
        Les os qui n'existent pas encore se réservent avec reserve_bone_group()."""
        obj = self.mesh
        arm = self.arm
        bones = [b.name for b in arm.data.bones if b.use_deform or True]
        deform = [b for b in bones if not (b.startswith(("IK", "control", "kneeIK", "heelIK", "elbowIK", "handIK")) or b == "root")]
        obj.vertex_groups.clear()
        for b in bones:
            obj.vertex_groups.new(name=b)
        # transfert
        mod = obj.modifiers.new("xfer", "DATA_TRANSFER")
        mod.object = self.ref
        mod.use_vert_data = True
        mod.data_types_verts = {"VGROUP_WEIGHTS"}
        mod.vert_mapping = "POLYINTERP_NEAREST"
        mod.layers_vgroup_select_src = "ALL"
        mod.layers_vgroup_select_dst = "NAME"
        self._apply(obj, mod)
        n = len(obj.data.vertices)
        W = np.zeros((n, len(bones)), dtype=np.float32)
        gi = {g.index: bones.index(g.name) for g in obj.vertex_groups if g.name in bones}
        for v in obj.data.vertices:
            for g in v.groups:
                W[v.index, gi[g.group]] = g.weight
        # les os de contrôle (IK) et `root` ne déforment rien : leur poids revient à l'os déformant parent
        fold = {"root": "hips"}
        for b in bones:
            if b not in deform and b not in fold:
                fold[b] = "hips"
        for src_b, dst_b in fold.items():
            W[:, bones.index(dst_b)] += W[:, bones.index(src_b)]
            W[:, bones.index(src_b)] = 0
        # lissage topologique des poids (supprime les marches dues au transfert), puis rigidité des items
        adj = self._adjacency(obj)
        for _ in range(smooth_passes):
            W2 = W.copy()
            for i, nb in enumerate(adj):
                if nb:
                    W2[i] = W[i] * 0.5 + W[nb].mean(axis=0) * 0.5
            W = W2
        if rigid_items:
            itm = np.zeros(n)
            obj.data.attributes["item"].data.foreach_get("value", itm)
            for it in np.unique(itm):
                if it < 0:
                    continue
                sel = np.where(itm == it)[0]
                W[sel] = W[sel].mean(axis=0)
        # 4 influences max + normalisation
        top = np.argsort(-W, axis=1)[:, max_influence:]
        np.put_along_axis(W, top, 0.0, axis=1)
        s = W.sum(axis=1, keepdims=True)
        s[s == 0] = 1.0
        W /= s
        obj.vertex_groups.clear()
        groups = {b: obj.vertex_groups.new(name=b) for b in bones}
        for i in range(n):
            for j in np.nonzero(W[i] > 1e-4)[0]:
                groups[bones[j]].add([i], float(W[i, j]), "REPLACE")
        self.weights = W
        self.bone_names = bones
        # armature
        obj.parent = arm
        obj.matrix_parent_inverse = Matrix.Identity(4)
        am = obj.modifiers.new("Armature", "ARMATURE")
        am.object = arm
        self._log(f"poids : {len(bones)} os, {max_influence} influences max")
        return W

    @staticmethod
    def _adjacency(obj):
        me = obj.data
        adj = [set() for _ in me.vertices]
        for e in me.edges:
            a, b = e.vertices
            adj[a].add(b)
            adj[b].add(a)
        return [list(s) for s in adj]

    def reserve_bone_group(self, name, fallback, vertex_weights):
        """Réserve un groupe de sommets pour un os qui n'existe pas encore (ex. `tail1`..`tail4`, `jaw`, `ear.l`).
        `vertex_weights(mesh_obj) -> {index: poids}` donne la part du sommet qui suivra le futur os ; le reste suit
        `fallback`. À l'export, `fold_reserved()` replie ces poids sur l'os de repli tant que l'os n'existe pas ;
        le fichier `<nom>_reserved.json` les conserve pour l'agent rig (qui ajoute l'os puis appelle apply_reserved)."""
        self.reserved.append((name, fallback, vertex_weights))

    def reserved_dump(self, path):
        data = {}
        for name, fb, fn in self.reserved:
            data[name] = dict(fallback=fb, weights={str(k): round(v, 4) for k, v in fn(self.mesh).items()})
        with open(path, "w") as f:
            json.dump(data, f)
        return data

    def apply_reserved(self, arm=None):
        """Si les os réservés existent dans l'armature : déplace la part de poids de l'os de repli vers le nouvel os."""
        arm = arm or self.arm
        have = {b.name for b in arm.data.bones}
        obj = self.mesh
        for name, fb, fn in self.reserved:
            if name not in have:
                continue
            vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            fbg = obj.vertex_groups[fb]
            for i, w in fn(obj).items():
                try:
                    old = fbg.weight(i)
                except RuntimeError:
                    continue
                move = old * w
                fbg.add([i], old - move, "REPLACE")
                vg.add([i], move, "ADD")

    def along_axis_weights(self, a, b, region_mask=None, ease=True):
        """Fabrique une fonction de poids pour reserve_bone_group : part croissante de a vers b (0 -> 1) le long de
        l'axe a-b, pour les sommets dans un cylindre autour (ex. queue). Utile avec reserve_bone_group('tail2', 'tail1', ...)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        L2 = d.dot(d)

        def fn(obj):
            out = {}
            for v in obj.data.vertices:
                t = (v.co - a).dot(d) / L2
                if region_mask and not region_mask(v.co):
                    continue
                if 0 <= t <= 1.2:
                    tt = min(t, 1.0)
                    out[v.index] = tt * tt * (3 - 2 * tt) if ease else tt
            return out
        return fn


    # ---------------------------------------------------------------- découpe en <= 4 meshes (groupes de visibilité)
    def split_groups(self, max_meshes=4):
        """Sépare `kit.mesh` par groupe de visibilité (body / head / gear...) : un mesh par groupe, un seul matériau
        (l'atlas). Nom : <Nom>_<groupe> : le jeu masque par préfixe (comme Gary_mascot). Renvoie la liste des meshes."""
        obj = self.mesh
        me = obj.data
        names = {v: k for k, v in self.groups.items()}
        grp = np.zeros(len(me.vertices))
        me.attributes["grp"].data.foreach_get("value", grp)
        used = sorted({int(g) for g in grp})
        if len(used) > max_meshes:
            raise ValueError(f"{len(used)} groupes > {max_meshes} meshes")
        outs = []
        for g in used:
            o = obj.copy()
            o.data = me.copy()
            bpy.context.scene.collection.objects.link(o)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            gl = bm.verts.layers.float["grp"]
            kill = [f for f in bm.faces if int(round(f.verts[0][gl])) != g]
            bmesh.ops.delete(bm, geom=kill, context="FACES")
            loose = [v for v in bm.verts if not v.link_faces]
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
            bm.to_mesh(o.data)
            bm.free()
            o.name = f"{self.name.capitalize()}_{names[g]}"
            o.data.name = o.name
            outs.append(o)
        bpy.data.objects.remove(obj, do_unlink=True)
        self.parts = outs
        self.mesh = None
        for o in outs:
            self._log(f"mesh {o.name}: {self._tris(o)} tris")
        return outs

    # ---------------------------------------------------------------- export
    def export(self, path, scale=1.0, keep_clips=None, hide_internal=True):
        """glb du jeu : supprime les objets de travail (H, référence KayKit), garde les clips KayKit d'origine (13) —
        les clips des packs sont chargés séparément par le jeu. `scale` : échelle de l'armature (boss ×2,2) appliquée
        à l'objet armature (voir README-model.md, section Échelle)."""
        for o in list(bpy.context.scene.objects):
            if o.name.startswith("_") or (o.type == "MESH" and o not in getattr(self, "parts", []) and o is not self.mesh):
                bpy.data.objects.remove(o, do_unlink=True)
        base = getattr(self, "base_actions", None)
        if base is not None:
            for a in list(bpy.data.actions):
                if a.name not in base and not (keep_clips and a.name in keep_clips):
                    bpy.data.actions.remove(a)
        for p in getattr(self, "parts", [self.mesh]):
            p.vertex_groups  # noqa
        self.arm.scale = (scale, scale, scale)
        bpy.context.view_layer.update()
        lib.export_glb(path, with_actions=True)
        return path


# ======================================================================================= test d'étirement de la peau
def pose_to(arm, action_name, frame):
    a = bpy.data.actions[action_name]
    arm.animation_data.action = a
    try:
        if a.slots:   # Blender 4.4+ : actions à slots ; les clips des packs portent le slot de leur armature d'origine
            arm.animation_data.action_slot = a.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()


def reset_pose(arm):
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def _deformed(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    P = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", P)
    ev.to_mesh_clear()
    return P.reshape(-1, 3)


def stretch_test(arm, objs, clips, frames=5, lo=0.55, hi=1.8, log=print):
    """Artefacts de peau sur une grille de poses extrêmes : pour chaque (clip, image) mesure
      - pincement (candy-wrapper) : sommets dont la longueur moyenne des arêtes tombe sous `lo` x repos,
      - étirement : au-dessus de `hi` x repos,
      - NOUVELLES intersections : paires de faces qui se traversent en pose mais pas au repos.
    Renvoie un dict par clip et la liste des (clip, image) les pires, pour les rendre."""
    res = {}
    reset_pose(arm)
    data = []
    for o in objs:
        P0 = _deformed(o)
        me = o.data
        E = np.array([e.vertices[:] for e in me.edges])
        polys = [tuple(p.vertices) for p in me.polygons]
        itm = np.zeros(len(me.vertices))
        if "item" in me.attributes:
            me.attributes["item"].data.foreach_get("value", itm)
        skin_face = np.array([itm[p[0]] < 0 for p in polys])            # corps souple seulement (pièces rigides exclues)
        cent0 = np.array([P0[list(p)].mean(axis=0) for p in polys])
        rest_len = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1)
        tree = BVHTree.FromPolygons([tuple(v) for v in P0], polys, epsilon=1e-5)
        rest_pairs = {(min(a, b), max(a, b)) for a, b in tree.overlap(tree) if a != b}
        data.append((o, E, rest_len, polys, rest_pairs, skin_face, cent0))
    for clip in clips:
        if clip not in bpy.data.actions:
            continue
        act = bpy.data.actions[clip]
        f0, f1 = act.frame_range
        worst = dict(pinch=0.0, stretch=0.0, inter=0, frame=None)
        for k in range(frames):
            f = int(round(f0 + (f1 - f0) * k / max(frames - 1, 1)))
            pose_to(arm, clip, f)
            pinch = stretch = inter = nv = 0
            for o, E, rest_len, polys, rest_pairs, skin_face, cent0 in data:
                P = _deformed(o)
                cur = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
                ratio = cur / np.maximum(rest_len, 1e-6)
                n = len(P)
                acc = np.zeros(n)
                cnt = np.zeros(n)
                np.add.at(acc, E[:, 0], ratio)
                np.add.at(acc, E[:, 1], ratio)
                np.add.at(cnt, E[:, 0], 1)
                np.add.at(cnt, E[:, 1], 1)
                vr = acc / np.maximum(cnt, 1)
                pinch += int((vr < lo).sum())
                stretch += int((vr > hi).sum())
                nv += n
                tree = BVHTree.FromPolygons([tuple(v) for v in P], polys, epsilon=1e-5)
                for a, b in tree.overlap(tree):
                    if a < b and skin_face[a] and skin_face[b] and (a, b) not in rest_pairs and np.linalg.norm(cent0[a] - cent0[b]) > 0.22:
                        inter += 1
            score = pinch + stretch + inter * 0.2
            if score >= worst.get("score", -1):
                worst.update(pinch=pinch / nv * 100, stretch=stretch / nv * 100, inter=inter, frame=f, score=score)
        res[clip] = worst
        log(f"[stretch] {clip:34s} pire image {worst['frame']:>3}: pincement {worst['pinch']:.3f} %  étirement {worst['stretch']:.3f} %  "
            f"nouvelles intersections (corps) {worst['inter']}")
    reset_pose(arm)
    return res
