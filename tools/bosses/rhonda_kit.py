"""Outils des concepts de Rink Rat Rhonda (fiche #16) : primitives en plus de lib.py (étoile, coque coupée, tube,
nuage), squelette KayKit Rig_Medium aux proportions retouchées (mêmes os), poses en espace armature.
Utilisé par concept_rhonda.py. Ne modifie pas lib.py.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
from lib import mat, sphere, box, cyl, cone, torus, join, text_mesh, hex_to_lin

RAW = os.path.join(HERE, "_cache", "rhonda")
os.makedirs(RAW, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = set(ARGS[ARGS.index("--only") + 1].split(",")) if "--only" in ARGS else {"turn", "lineup", "phone", "dev", "face"}
R = math.radians

HERO_H = 2.05          # hauteur du héros (gabarit KayKit, unités du jeu)

# ================================================================ outils
def import_rig(tag, keep_meshes=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=lib._ensure_rig_glb())
    new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == "ARMATURE"][0]
    for o in new:
        if o.type != "ARMATURE" and not (keep_meshes and o.name.startswith("Barbarian_") and o.name.split(".")[0].split("_", 1)[1] in
                                         ("ArmLeft", "ArmRight", "Body", "Head", "LegLeft", "LegRight")):
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = f"Rig_{tag}"
    arm.rotation_mode = "XYZ"          # l'import glTF met l'objet en quaternion : rotation_euler serait ignorée
    arm.animation_data_create()
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def star(name, loc, ro, ri, depth, material, normal=(0, -1, 0), n=5, spin=0.0):
    bm = bmesh.new()
    vs = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.pi / 2 + spin + i * math.pi / n
        vs.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z += depth
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    return lib._finish(o, material, smooth=False)


def disc(name, loc, r, depth, material, normal=(0, -1, 0), seg=16):
    o = cyl(name, (0, 0, 0), r, depth, material, seg=seg)
    o.location = loc
    o.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    return o


def on_ell(c, s, az, el, lift=0.0):
    """Point de la surface d'un ellipsoïde (az 0 = face -Y, + vers +X ; el 0 = équateur) et sa normale."""
    a, e = R(az), R(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    p = Vector((c[0] + s[0] * d.x, c[1] + s[1] * d.y, c[2] + s[2] * d.z))
    n = Vector((d.x / s[0], d.y / s[1], d.z / s[2])).normalized()
    return tuple(p + n * lift), tuple(n)


def cap(name, loc, scale, material, cut=-0.25, tilt=0.35, seg=30, rings=18):
    """Coque (casque) : ellipsoïde coupé par un plan incliné (plus haut devant)."""
    o = sphere(name, loc, scale, material, seg=seg, rings=rings)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n = Vector((0, math.sin(tilt), math.cos(tilt)))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut * scale[2]),
                           plane_no=n, clear_inner=True)
    bm.to_mesh(o.data)
    bm.free()
    sol = o.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.02
    return o


def tube(name, pts, r, material, seg=8):
    """Cylindres bout à bout le long d'une polyligne (lacets, sangles, couettes)."""
    objs = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = b - a
        c = cyl(f"{name}{i}", (0, 0, 0), r, d.length + r, material, seg=seg)
        c.location = (a + b) / 2
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        objs.append(c)
    bpy.context.view_layer.update()       # sinon join() lit des matrices périmées
    return join(name, objs, material) if len(objs) > 1 else objs[0]


def cloud(name, c, rx, ry, rz, material, n=9, r=0.13, seed=1):
    """Nuage de sphères (cheveux bouffants) : silhouette bosselée au lieu d'une boule lisse."""
    import random
    rnd = random.Random(seed)
    objs = [sphere(f"{name}c", c, (rx * 0.82, ry * 0.82, rz * 0.82), material)]
    for i in range(n):
        az = i * 2 * math.pi / n + rnd.uniform(-0.2, 0.2)
        el = rnd.uniform(-0.15, 0.85)
        p = (c[0] + rx * 0.72 * math.cos(az) * math.cos(el), c[1] + ry * 0.72 * math.sin(az) * math.cos(el),
             c[2] + rz * 0.72 * math.sin(el))
        k = r * rnd.uniform(0.85, 1.15)
        objs.append(sphere(f"{name}{i}", p, k, material))
    bpy.context.view_layer.update()
    return join(name, objs, material)


# Proportions de repos : MÊMES os, mêmes noms, mêmes clips (rotations), mais jambes plus longues et épaules plus larges.
# Les clips sont réexportés depuis Blender avec ce squelette : les translations de hanche restent justes (voir dossier).
ANKLE, HIPJ = 0.145, 0.519


def fmap(p, k):
    x, y, z = p
    if z <= ANKLE:
        z2 = z
    elif z <= HIPJ:
        z2 = ANKLE + (z - ANKLE) * k["leg"]
    else:
        z2 = ANKLE + (HIPJ - ANKLE) * k["leg"] + (z - HIPJ) * k["torso"]
    ax, sg = abs(x), (1 if x >= 0 else -1)
    if z > 0.85 and ax > 0.212:
        ax2 = 0.212 * k["sh"] + (ax - 0.212) * k["arm"]
    elif z > 0.85:
        ax2 = ax * k["sh"]
    else:
        ax2 = ax * k["hipw"]
    return Vector((sg * ax2, y, z2))


class Boss:
    def __init__(self, tag, k):
        self.tag, self.k = tag, k
        self.arm = import_rig(tag)
        self.parts = []
        self.native = {b.name: b.head_local.copy() for b in self.arm.data.bones}
        bpy.ops.object.select_all(action="DESELECT")
        self.arm.select_set(True)
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        eb = self.arm.data.edit_bones
        snap = {b.name: (b.head.copy(), b.tail.copy()) for b in eb}
        for b in eb:
            b.use_connect = False
        for b in eb:
            h, t = snap[b.name]
            b.head, b.tail = fmap(h, k), fmap(t, k)
        bpy.ops.object.mode_set(mode="OBJECT")
        self.lift, self.s = 0.0, 1.0

    def add(self, o, bone, grp="body", stretch=False, anchor=None):
        """Pose la pièce (coordonnées du squelette d'origine) sur le squelette retouché, puis l'attache à 100 % à `bone`.
        stretch : les sommets suivent les proportions (membres) ; sinon la pièce reste rigide et suit la tête de l'os
        (ou son propre centre si anchor='center', ou un point donné)."""
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        vs = o.data.vertices
        if stretch:
            for v in vs:
                v.co = fmap(v.co, self.k)
        else:
            if anchor == "center":
                a = sum((v.co for v in vs), Vector()) / max(1, len(vs))
            elif anchor is None:
                a = self.native[bone]
            else:
                a = Vector(anchor)
            d = fmap(a, self.k) - a
            for v in vs:
                v.co += d
        o.data.update()
        lib.bind(o, self.arm, bone, f"{self.tag}_{o.name}")
        o["boss"] = self.tag
        o["grp"] = grp
        self.parts.append(o)
        return o

    def visible_parts(self, hide=("p2", "gum_l")):
        return [o for o in self.parts if o.get("grp") not in hide]

    def zrange(self, hide=("p2", "gum_l")):
        dg = bpy.context.evaluated_depsgraph_get()
        zs = []
        for o in self.visible_parts(hide):
            ev = o.evaluated_get(dg)
            zs += [(o.matrix_world @ v.co).z for v in ev.to_mesh().vertices]
        return min(zs), max(zs)

    def autoscale(self, times_hero):
        """Échelle pour que le boss (phase 1, au repos) fasse `times_hero` fois la hauteur du héros, roues au sol."""
        pose_reset(self.arm)
        self.arm.location = (0, 0, 0)
        self.arm.scale = (1, 1, 1)
        bpy.context.view_layer.update()
        z0, z1 = self.zrange()
        self.s = times_hero * HERO_H / (z1 - z0)
        self.lift = -z0
        self.place(0, 0)

    def place(self, x, y, z=0.0, rotz=0.0):
        self.arm.location = (x, y, z + self.lift * self.s)
        self.arm.scale = (self.s,) * 3
        self.arm.rotation_euler = (0, 0, R(rotz))
        bpy.context.view_layer.update()

    def ground(self, z=0.0, hide=("p2", "gum_l")):
        """Après une pose : remet les roues (le point le plus bas) sur le sol z."""
        bpy.context.view_layer.update()
        z0, _ = self.zrange(hide)
        self.arm.location.z += z - z0
        bpy.context.view_layer.update()


# ---------------------------------------------------------------- pose (espace de l'armature)
def pose_reset(arm):
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def turn(arm, bone, axis, deg):
    pb = arm.pose.bones[bone]
    M = pb.matrix.copy()
    h = M.to_translation()
    ax = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}[axis] if isinstance(axis, str) else Vector(axis)
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(R(deg), 4, ax) @ Matrix.Translation(-h) @ M
    bpy.context.view_layer.update()


def shift(arm, bone, d):
    pb = arm.pose.bones[bone]
    pb.matrix = Matrix.Translation(Vector(d)) @ pb.matrix
    bpy.context.view_layer.update()


def P(arm, *ops):
    for op in ops:
        if op[0] == "m":
            shift(arm, op[1], op[2])
        else:
            turn(arm, *op)


