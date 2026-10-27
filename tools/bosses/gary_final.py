"""Gary the Muskrat, modèle FINAL (fiche #16, direction B « Le gril »). Script canonique, rejouable.

Corps lisse unique (union voxel + QuadriFlow, model_kit), têtes lisses séparées (mascotte phase 1, Gary phase 2),
détails durs posés sur la peau, poids par chaînes d'os (calculés ici : les bras du boss sont allongés, le transfert
depuis le Barbarian KayKit ne convient pas), atlas peint 1024 avec textes peints (décalques), rig complet
(rig_full), clips cuits (anim_bake) et clips signature, export à l'échelle de boss.

    blender --background --python tools/bosses/gary_final.py -- --stage body|detail|skin|bake|all [--size 1024] [--quick]

Ne modifie aucun outil des techniciens : tout ce qui diffère est ici (ou dans gary_tex.py / gary_anim.py).
Repère du rig KayKit : face vers -Y, gauche du perso = +X, pieds à z = 0, unités du rig (le héros fait ~2,17).
"""
import bpy, bmesh, math, os, sys, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(line_buffering=True)
import model_kit as mk
import rig_full as rf

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d=None: ARGV[ARGV.index(k) + 1] if k in ARGV else d
STAGE = opt("--stage", "all")
SIZE = int(opt("--size", "1024"))
OUT = os.path.join(mk.REPO, "assets-src", "bosses", "gary")
PREV = opt("--prev", os.path.join(os.environ.get("GARY_SCRATCH", os.path.join(mk.REPO, "tools", "bosses", "_cache")), "gary_prev"))
os.makedirs(OUT, exist_ok=True)
os.makedirs(PREV, exist_ok=True)
R = math.radians
T0 = time.time()


def log(*a):
    print(f"[gary {time.time() - T0:6.1f}s]", *a, flush=True)


# ======================================================================================= rig : proportions du boss
kit = mk.Kit("gary", voxel=0.012)
arm = kit.arm


def _qf_nosym(L, target_tris):
    """QuadriFlow SANS symétrie : Gary est asymétrique (queue, poing gauche énorme, flanc enfoncé)."""
    bpy.ops.object.select_all(action="DESELECT")
    L.select_set(True)
    bpy.context.view_layer.objects.active = L
    try:
        r = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=False,
                                             preserve_attributes=False, smooth_normals=True, mode="FACES",
                                             target_faces=int(target_tris / 2), seed=3)
    except RuntimeError as e:
        log("quadriflow a échoué", e)
        return False
    return "FINISHED" in r


kit._quadriflow = _qf_nosym

SH_X, SH_Z, K_ARM = 0.70, 1.30, 1.5


def reshape():
    """Épaules larges et hautes, bras ×1,5 (mêmes os, mêmes noms ; les clips ne portent que des rotations)."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for s, side in ((1, "l"), (-1, "r")):
        hs, hand = eb[f"handslot.{side}"], eb[f"hand.{side}"]
        off_h, off_t = hs.head - hand.head, hs.tail - hand.head
        p = Vector((SH_X * s, 0, SH_Z))
        for n in (f"upperarm.{side}", f"lowerarm.{side}", f"wrist.{side}", f"hand.{side}"):
            b = eb[n]
            d = (b.tail - b.head) * K_ARM
            d.z = 0
            b.head, b.tail = p, p + d
            p = b.tail
        hs.head = hand.head + off_h * K_ARM
        hs.tail = hand.head + off_t * K_ARM
    bpy.ops.object.mode_set(mode="OBJECT")


reshape()
J = lambda b: arm.data.bones[b].head_local.copy()
TL = lambda b: arm.data.bones[b].tail_local.copy()
SNAP = rf.snapshot_base(arm)
log("bras : épaule", tuple(round(x, 3) for x in J("upperarm.l")), "main", tuple(round(x, 3) for x in J("hand.l")),
    "bout", tuple(round(x, 3) for x in TL("hand.l")))

# ======================================================================================= matières peintes (12 au plus)
# Rampes (ombre, base, lumière) du dossier §4, décalées en teinte. Albédo moyen/clair : le jeu écrase les sombres.
RG = kit.region
RG("fur", "fur", ("#94603F", "#B98250", "#DDAA70"), scale=55.0)
RG("jersey", "fabric", ("#2F8C7C", "#3FAE8F", "#7FD3B4"), scale=40.0)
RG("mustard", "fabric", ("#D69A3A", "#F2C24E", "#FCE39A"), scale=45.0)
RG("foam", "foam", ("#C9B49A", "#F2DDB4", "#FBF6EA"), scale=18.0)
RG("dark", "paint", ("#4A4F68", "#646A80", "#9097A6"), scale=14.0)
RG("silver", "metal", ("#9097A6", "#C8CDD6", "#EEF0F3"), scale=30.0)
RG("mat", "foam", ("#3B66B0", "#4F86D6", "#8FB6EC"), scale=10.0)
RG("orange", "paint", ("#C8642E", "#EC8A3A", "#F7B57A"), scale=12.0)
RG("tail", "leather", ("#857169", "#A68F82", "#C8B5A8"), scale=26.0)
RG("card", "paint", ("#B88A55", "#D2AA74", "#E8CC9C"), scale=16.0)
RG("skin", "skin", ("#D99A78", "#EDB58C", "#F7D2B2"), scale=14.0, blush="#F0A08A")
RG("lens", "paint", ("#F2E2B0", "#FFF1C2", "#FFFCEE"), scale=8.0, emit=True)
FU, JE, MU, FO, DK, SI, MA, OR, TA, CA, SK, LE = (kit.rid(n) for n in
                                                  ("fur", "jersey", "mustard", "foam", "dark", "silver", "mat", "orange", "tail", "card", "skin", "lens"))
for g in ("body", "p1_mhead", "p1_parL", "p2_ghead", "p2_flail", "cannon"):
    kit.group(g)

# ======================================================================================= volumes : outils de suivi des « parties »
PART = {"body": [], "mhead": [], "ghead": []}       # partie (pour les poids) de chaque sommet source, par corps lisse


class Body:
    """Un corps lisse : volumes additifs + creux, et la partie (bras, jambe...) de chaque sommet source."""

    def __init__(self, key):
        self.key, self.vol, self.cut = key, mk.Geo(), mk.Geo()
        self.parts = []

    def _rec(self, part, fn, *a, **k):
        n0 = len(self.vol.bm.verts)
        fn(*a, **k)
        self.parts += [part] * (len(self.vol.bm.verts) - n0)

    def blob(self, part, *a, **k):
        self._rec(part, self.vol.blob, *a, **k)

    def limb(self, part, *a, **k):
        self._rec(part, self.vol.limb, *a, **k)

    def spindle(self, part, *a, **k):
        self._rec(part, self.vol.spindle, *a, **k)

    def build(self, target):
        kit.vol, kit.cut = self.vol, self.cut
        H, L = kit.build_body(target_tris=target)
        self.H, self.L = H, L
        # QuadriFlow laisse parfois de petits trous (zones fines) : on les bouche, normales vers l'extérieur
        bm = bmesh.new()
        bm.from_mesh(L.data)
        nb = sum(1 for e in bm.edges if e.is_boundary)
        if nb:
            bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(L.data)
        bm.free()
        for p in L.data.polygons:
            p.use_smooth = True
        log(f"{self.key}: {nb} arêtes de bord bouchées")
        # partie de chaque sommet de L (sommet source le plus proche)
        self.vol.bm.verts.ensure_lookup_table()
        kd = KDTree(len(self.vol.bm.verts))
        for i, v in enumerate(self.vol.bm.verts):
            kd.insert(v.co, i)
        kd.balance()
        self.kd = kd
        self.lpart = [self.parts[kd.find(v.co)[1]] for v in L.data.vertices]
        return H, L


# ======================================================================================= CORPS (union lisse)
B = Body("body")
b, lb = B.blob, B.limb
for s, sd in ((1, "l"), (-1, "r")):
    pass
# --- torse : maillot (ventre étroit, poitrail large, bosse du dos : voûté), triangle inversé
b("torso", (0, -0.05, 0.80), (0.56, 0.50, 0.44), JE)                 # ventre
b("torso", (0, 0.03, 1.15), (0.84, 0.56, 0.40), JE)                  # poitrail
b("torso", (0, 0.12, 1.36), (0.62, 0.44, 0.26), JE)                  # haut du dos / empiècement
b("torso", (0, 0.36, 1.26), (0.54, 0.28, 0.34), JE)                  # bosse : il est voûté
b("torso", (0, -0.12, 1.40), (0.30, 0.28, 0.13), TA)                 # col de mousse écrasée (sombre), sous la tête
for s, sd in ((1, "l"), (-1, "r")):
    b("torso", (0.42 * s, 0.12, 1.47), (0.36, 0.32, 0.22), JE)        # trapèzes
    b(f"sh_{sd}", (0.80 * s, 0.02, 1.31), (0.31, 0.31, 0.31), JE)     # épaule / manche
    lb(f"sh_{sd}", [(0.78 * s, 0.01, 1.30), (0.92 * s, 0.01, 1.30), (1.02 * s, 0.01, 1.30)], [0.30, 0.285, 0.27], JE, sides=22)
# --- short de fourrure, bassin
b("hips", (0, 0.03, 0.50), (0.50, 0.46, 0.27), FU)
# --- jambes : cuisses de fourrure, genoux, chaussettes moutarde, pieds palmés énormes
for s, sd in ((1, "l"), (-1, "r")):
    x = 0.20 * s
    lb(f"leg_{sd}", [(x, 0.0, 0.52), (x, -0.01, 0.40), (x, 0.0, 0.29)], [0.26, 0.245, 0.215], FU)
    b(f"leg_{sd}", (x, -0.015, 0.29), (0.215, 0.21, 0.19), FU)                       # genou
    lb(f"leg_{sd}", [(x, 0.01, 0.25), (x, 0.02, 0.17), (x, 0.02, 0.10)], [0.195, 0.19, 0.185], MU)   # chaussette
    b(f"foot_{sd}", (x * 1.05, -0.12, 0.085), (0.26, 0.37, 0.10), FU)                # pied
    b(f"foot_{sd}", (x * 1.05, 0.08, 0.10), (0.20, 0.17, 0.10), FU)                  # talon de mousse
    for j in range(5):                                                                 # 5 orteils frangés
        tx = x * 1.05 + (j - 2) * 0.098
        lb(f"toe_{sd}", [(tx, -0.36, 0.085), (tx * 1.0 + (j - 2) * 0.012, -0.47, 0.07), (tx + (j - 2) * 0.02, -0.535, 0.055)],
           [0.062, 0.058, 0.04], FU, sides=14, per_seg=4)
    b(f"toe_{sd}", (x * 1.05, -0.43, 0.035), (0.25, 0.085, 0.028), SK)               # palmure rose
# --- bras : avant-bras qui s'épaissit vers la main, poignet moutarde, gants de mousse à 4 doigts (poing gauche ×1,45)
for s, sd, g in ((1, "l", 1.45), (-1, "r", 1.0)):
    E, W, Hh, He = J(f"lowerarm.{sd}"), J(f"wrist.{sd}"), J(f"hand.{sd}"), TL(f"hand.{sd}")
    z = SH_Z
    lb(f"arm_{sd}", [(0.95 * s, 0, z), (E.x, 0, z - 0.005), ((E.x + W.x) / 2, 0, z - 0.01), (W.x, 0, z - 0.01)],
       [0.23, 0.225, 0.245, 0.27 * (1 + (g - 1) * 0.3)], FU)
    lb(f"arm_{sd}", [(W.x - 0.05 * s, 0, z - 0.01), (Hh.x + 0.02 * s, 0, z - 0.01)], [0.29 * (1 + (g - 1) * 0.3), 0.29 * (1 + (g - 1) * 0.3)], MU)
    pc = Vector((Hh.x + 0.13 * s * g, 0, z - 0.02))                                    # paume
    b(f"glove_{sd}", pc, (0.21 * g, 0.175 * g, 0.20 * g), FO)
    for j, dy in enumerate((-0.105, 0.0, 0.105)):                                      # 3 doigts + pouce = 4
        f0 = pc + Vector((0.12 * s * g, dy * g, -0.02 * g))
        f1 = pc + Vector((0.25 * s * g, dy * g * 1.05, -0.06 * g))
        f2 = pc + Vector((0.31 * s * g, dy * g * 1.05, -0.13 * g))
        lb(f"glove_{sd}", [f0, f1, f2], [0.072 * g, 0.07 * g, 0.06 * g], FO, sides=16, per_seg=4)
        b(f"glove_{sd}", f2 + Vector((0.005 * s, 0, -0.01 * g)), (0.05 * g, 0.055 * g, 0.045 * g), TA)   # bout des doigts sali
    lb(f"glove_{sd}", [pc + Vector((0.02 * s, -0.12 * g, 0.03 * g)), pc + Vector((0.09 * s * g, -0.22 * g, 0.06 * g)),
                       pc + Vector((0.15 * s * g, -0.25 * g, 0.03 * g))], [0.075 * g, 0.068 * g, 0.055 * g], FO, sides=16, per_seg=4)
# --- queue plate en gouvernail (aplatie sur les côtés), qui balaie vers la gauche et relève la pointe
TAIL_PTS = [(0, 0.40, 0.46), (0.03, 0.70, 0.40), (0.16, 1.00, 0.37), (0.40, 1.24, 0.43), (0.66, 1.38, 0.60), (0.84, 1.42, 0.84)]
lb("tail", TAIL_PTS, [0.15, 0.13, 0.115, 0.10, 0.08, 0.035], TA, sides=20, per_seg=6, aspect=1.7)

C = B.cut
# plis creusés : flanc gauche enfoncé, pli sous le ventre, creux d'aisselle, plis de la chaussette, sillons des doigts
C.blob((0.60, -0.30, 0.80), (0.16, 0.10, 0.20), JE, rot=(0, 0, R(-40)))
C.limb([(-0.42, -0.36, 0.48), (-0.15, -0.50, 0.44), (0.15, -0.50, 0.44), (0.42, -0.36, 0.48)], [0.035] * 4, JE)
for s in (1, -1):
    C.limb([(0.36 * s, -0.38, 1.05), (0.50 * s, -0.30, 1.12), (0.60 * s, -0.22, 1.18)], [0.03, 0.035, 0.025], JE)      # pli du poitrail
    for zz in (0.215, 0.135):
        C.torus((0.20 * s, 0.015, zz), (0, 0, 1), 0.198, 0.012, MU, segs=28, sides=6)                                 # côtes de la chaussette

# ======================================================================================= TÊTE DE MASCOTTE (corps lisse à part : groupe p1_mhead)
HC = Vector((0, -0.28, 1.58))          # centre du crâne de mousse
MH = Body("mhead")
mb, ml = MH.blob, MH.limb
mb("mhead", HC, (0.40, 0.37, 0.35), FU)                                          # crâne
mb("mhead", HC + Vector((0, 0.07, 0.17)), (0.31, 0.29, 0.20), TA)                # calotte délavée, plus foncée
ml("mhead", [HC + Vector((0, -0.06, -0.05)), HC + Vector((0, -0.30, -0.09)), HC + Vector((0, -0.52, -0.12)), HC + Vector((0, -0.70, -0.11))],
   [0.30, 0.235, 0.165, 0.10], FU, aspect=0.85, sides=24)                        # museau en coin (rongeur, pas ours) qui sort du crâne
mb("mhead", HC + Vector((0, -0.30, 0.02)), (0.24, 0.26, 0.20), FU)              # front qui descend vers le museau
mb("mhead", HC + Vector((0, -0.52, -0.175)), (0.15, 0.22, 0.085), FO)            # museau clair
for s in (1, -1):
    mb("mhead", HC + Vector((0.08 * s, -0.66, -0.15)), (0.07, 0.06, 0.055), FO)    # coussinets des moustaches
    mb("mhead", HC + Vector((0.22 * s, -0.24, -0.15)), (0.14, 0.15, 0.12), FU)      # joues
    for j in range(3):                                                                 # mèches des joues (volumiques)
        a0 = HC + Vector((0.34 * s, -0.12 + 0.07 * j, -0.20))
        ml("mhead", [a0, a0 + Vector((0.08 * s, 0.01, -0.06)), a0 + Vector((0.15 * s, 0.03, -0.12))], [0.05, 0.035, 0.008], FU, sides=12, per_seg=3)
    mb(f"mear_{'l' if s > 0 else 'r'}", HC + Vector((0.355 * s, 0.13, 0.10)), (0.06, 0.04, 0.075), TA, rot=(0, R(-25 * s), R(20 * s)))   # oreilles minuscules plaquées
mb("mhead", HC + Vector((0, -0.77, -0.085)), (0.085, 0.062, 0.062), DK)           # nez en plastique
mb("mjaw", HC + Vector((0, -0.36, -0.25)), (0.18, 0.22, 0.09), FU)              # mâchoire de mousse
mb("mjaw", HC + Vector((0, -0.50, -0.22)), (0.13, 0.07, 0.045), DK)             # filet noir de la bouche (Gary voit par là)
MC = MH.cut
MC.limb([HC + Vector((-0.17, -0.47, -0.23)), HC + Vector((0, -0.56, -0.235)), HC + Vector((0.17, -0.47, -0.23))], [0.025] * 3, FU)   # commissure

# ======================================================================================= TÊTE DE GARY (phase 2, à l'intérieur de la mascotte)
GC = Vector((0, -0.25, 1.53))
GH = Body("ghead")
gb = GH.blob
gb("ghead", GC + Vector((0, 0, 0.02)), (0.215, 0.205, 0.245), SK)               # crâne
gb("ghead", GC + Vector((0, -0.05, -0.10)), (0.185, 0.165, 0.12), SK)           # mâchoire
gb("ghead", GC + Vector((0, -0.215, -0.005)), (0.05, 0.058, 0.065), SK)         # nez
for s in (1, -1):
    gb("ghead", GC + Vector((0.205 * s, 0.0, -0.01)), (0.035, 0.05, 0.065), SK)   # oreilles
    gb("ghead", GC + Vector((0.11 * s, -0.17, -0.07)), (0.07, 0.05, 0.05), SK)    # joues
gb("ghead", GC + Vector((0, -0.205, -0.075)), (0.115, 0.04, 0.032), TA)         # moustache en brosse
gb("ghead", GC + Vector((0, 0.08, 0.0)), (0.205, 0.14, 0.19), TA)               # cheveux (nuque)
gb("ghead", GC + Vector((0, -0.02, -0.25)), (0.13, 0.12, 0.10), SK)             # cou
GCUT = GH.cut
GCUT.limb([GC + Vector((-0.06, -0.19, -0.115)), GC + Vector((0, -0.205, -0.12)), GC + Vector((0.06, -0.19, -0.115))], [0.016] * 3, SK)   # bouche


# ======================================================================================= aperçus
def clay_set(objs, prefix, views, target, dist, size=(560, 700), mats=False):
    import preview
    cam = preview._scene(*size)
    next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0.35
    m = bpy.data.materials.new("_clayx")
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.42, 0.33, 0.28, 1)
    bs.inputs["Roughness"].default_value = 0.8
    keep = {}
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            keep[o] = o.hide_render
            o.hide_render = o not in objs
    prev = {}
    if not mats:
        for o in objs:
            prev[o] = list(o.data.materials)
            o.data.materials.clear()
            o.data.materials.append(m)
    paths = []
    for i, (az, el) in enumerate(views):
        preview.aim(cam, target, az, el, dist)
        p = f"{prefix}_{i}.png"
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    for o, ms in prev.items():
        o.data.materials.clear()
        for mm in ms:
            o.data.materials.append(mm)
    for o, h in keep.items():
        o.hide_render = h
    preview.sheet(paths, prefix + "_sheet.png", len(paths))
    for p in paths:
        os.remove(p)
    return prefix + "_sheet.png"


# ======================================================================================= construction des corps lisses
H, L = B.build(target=7600)
log("corps L", kit._tris(L), "tris")
MH.build(target=2300)
log("tête mascotte L", kit._tris(MH.L), "tris")
GH.build(target=1300)
log("tête Gary L", kit._tris(GH.L), "tris")
kit.H, kit.L, kit.surf = B.H, B.L, mk.Surface(B.H)

if STAGE == "body":
    VIEWS = ((0, 6), (35, 8), (90, 6), (180, 8))
    print("[sheet]", clay_set([B.L, MH.L], os.path.join(PREV, "body"), VIEWS, (0, 0, 1.0), 6.2))
    print("[sheet]", clay_set([MH.L], os.path.join(PREV, "mhead"), ((0, 4), (35, 8), (90, 4)), (0, -0.4, 1.5), 2.6, size=(500, 500)))
    print("[sheet]", clay_set([GH.L], os.path.join(PREV, "ghead"), ((0, 4), (35, 8), (90, 4)), (0, -0.25, 1.53), 1.6, size=(400, 400)))
    os._exit(0)

# ======================================================================================= RIG : os supplémentaires (rig_full)
for s, sd in ((1, "l"), (-1, "r")):
    pass
rf.add_face_rig(arm, head="head", center=tuple(HC), radius=0.40, front=-0.66, eye_dx=0.40, eye_dz=0.12, brow_dz=0.42,
                mouth_dz=-0.55, parts=("jaw", "lids", "brows", "eyes"))
rf.add_chain(arm, "mear", "head", start=(0.33, -0.17, 1.66), direction=(0.55, 0.35, 0.6), length=0.15, n=2, mirror=True,
             freq=4.5, zeta=0.22, gravity=2.0, limit_deg=40)
WH_START = Vector((0.12, -0.94, 1.43))
rf.add_chain(arm, "whisk", "head", start=tuple(WH_START), direction=(1.0, 0.12, -0.12), length=0.34, n=2, mirror=True,
             freq=5.0, zeta=0.18, gravity=1.0, limit_deg=35)
FAN_C = HC + Vector((0.03, 0.04, 0.345))
rf.add_accessory_bone(arm, "fan", "head", tuple(FAN_C), tuple(FAN_C + Vector((0, 0, 0.12))))
SPOT_C = HC + Vector((0.0, -0.20, 0.33))
rf.add_accessory_bone(arm, "spot", "head", tuple(SPOT_C), tuple(SPOT_C + Vector((0, -0.12, 0))))


def resample(pts, n):
    P = [Vector(p) for p in pts]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    tot = sum(seg)
    out = []
    for k in range(n):
        d = tot * k / (n - 1)
        i = 0
        while i < len(seg) - 1 and d > seg[i]:
            d -= seg[i]
            i += 1
        out.append(P[i].lerp(P[i + 1], min(1.0, d / max(seg[i], 1e-9))))
    return out


rf.add_chain_points(arm, "tail", "hips", resample(TAIL_PTS, 7), freq=1.7, zeta=0.24, gravity=1.5, limit_deg=55)
rf.add_accessory_bone(arm, "belly", "spine", (0, -0.05, 0.80), (0, -0.05, 0.95))
TRUSS_TOP = Vector((0, 0.30, 2.20))
rf.add_chain_points(arm, "truss", "chest", [(0, 0.20, 1.62), tuple(TRUSS_TOP)], freq=3.6, zeta=0.30, gravity=0.8, limit_deg=10)
PAR_C = {s: Vector((0.88 * s, -0.16, 1.60)) for s in (1, -1)}
PAR_D = {s: Vector((0.05 * s, -1.0, -0.13)).normalized() for s in (1, -1)}
for s, sd in ((1, "l"), (-1, "r")):
    rf.add_accessory_bone(arm, f"par_{sd}", "sec_truss_01", tuple(PAR_C[s]), tuple(PAR_C[s] + PAR_D[s] * 0.3))
    fr = PAR_C[s] + PAR_D[s] * 0.23
    for k, up in ((1, 1), (2, -1)):
        h = fr + Vector((0, 0, 0.205 * up))
        rf.add_chain_points(arm, f"door{sd}{k}", f"acc_par_{sd}", [tuple(h), tuple(h + PAR_D[s] * 0.15 + Vector((0, 0, 0.05 * up)))],
                            freq=5.5, zeta=0.12, gravity=3.0, limit_deg=40)
SIGNF_TOP, SIGNF_C = Vector((0, -0.42, 1.42)), Vector((0, -0.70, 0.88))
rf.add_chain_points(arm, "signf", "chest", [tuple(SIGNF_TOP), tuple(SIGNF_C)], freq=1.5, zeta=0.32, gravity=5.0, limit_deg=22)
SIGNB_TOP, SIGNB_C = Vector((0, 0.60, 1.44)), Vector((0, 0.70, 1.18))
rf.add_chain_points(arm, "signb", "chest", [tuple(SIGNB_TOP), tuple(SIGNB_C)], freq=2.2, zeta=0.35, gravity=4.0, limit_deg=16)
KEYS_TOP = Vector((0.30, -0.53, 0.55))
rf.add_chain_points(arm, "keys", "hips", [tuple(KEYS_TOP), tuple(KEYS_TOP + Vector((0.0, -0.02, -0.16)))], freq=3.2, zeta=0.15, gravity=6.0, limit_deg=60)
CORD_TOP = Vector((-0.50, 0.32, 0.52))
rf.add_chain_points(arm, "cord", "hips", [tuple(CORD_TOP + Vector((0, 0, -0.14 * k))) for k in range(4)], freq=1.9, zeta=0.2, gravity=6.0, limit_deg=60)
CAN_Z = 1.64
rf.add_accessory_bone(arm, "cannon", "lowerarm.r", (-1.12, -0.03, CAN_Z), (-1.6, -0.03, CAN_Z))
rf.add_accessory_bone(arm, "pump", "acc_cannon", (-1.06, -0.03, CAN_Z), (-0.96, -0.03, CAN_Z))
NEEDLE_C = Vector((-1.30, -0.165, 0.99))
rf.add_accessory_bone(arm, "needle", "acc_cannon", tuple(NEEDLE_C), tuple(NEEDLE_C + Vector((0, 0, 0.05))))
GCAP_C = GC + Vector((0, 0, 0.15))
rf.add_accessory_bone(arm, "gcap", "head", tuple(GCAP_C), tuple(GCAP_C + Vector((0, 0, 0.12))))
FLAIL_TOP = Vector((1.74, 0.0, 1.17))
rf.add_chain_points(arm, "flail", "hand.l", [tuple(FLAIL_TOP + Vector((0, 0, -0.16 * k))) for k in range(4)], freq=1.4, zeta=0.12, gravity=9.0, limit_deg=80)
rf.verify_base_untouched(arm, SNAP)
log("os :", len(arm.data.bones), "dont", len(arm.data.bones) - 41, "ajoutés")
BN = {b.name for b in arm.data.bones}
CH = rf.meta(arm)["chains"]

# ======================================================================================= DÉTAILS (pièces posées)
D = kit.det
BIND = {}          # item -> {os: poids} (pièce rigide liée explicitement)
VW = {}            # index de sommet du det -> {os: poids} (pièces souples : moustaches, ficelles, câbles, têtes)


class bound:
    """with bound({...}): toutes les pièces créées dans le bloc sont liées à ces os (None = poids de la peau dessous)."""

    def __init__(self, w):
        self.w = w

    def __enter__(self):
        self.n0 = D.items

    def __exit__(self, *a):
        if self.w is not None:
            for it in range(self.n0, D.items):
                BIND[it] = self.w


def item(group="body"):
    return kit.item_geo(None, group)


def obox(c, xd, yd, size, region, it, bevel=0.01, seg=1):
    """Boîte orientée : axes x = xd, y = yd (z = x×y), tailles size."""
    xd = Vector(xd).normalized()
    yd = (Vector(yd) - xd * Vector(yd).dot(xd)).normalized()
    zd = xd.cross(yd)
    M = Matrix((xd, yd, zd)).transposed().to_4x4()
    M.translation = Vector(c)
    n0 = len(D.bm.verts)
    g = bmesh.ops.create_cube(D.bm, size=1.0, matrix=M @ Matrix.Diagonal((size[0], size[1], size[2], 1)))
    if bevel > 0:
        edges = list({e for v in g["verts"] for e in v.link_edges})
        bmesh.ops.bevel(D.bm, geom=edges, offset=bevel, segments=seg, profile=0.6, affect="EDGES")
    D._tag(D._since(n0), region, it)


def rod(a, b_, r, region, it, sides=8, r2=None):
    a, b_ = Vector(a), Vector(b_)
    D.cylinder((a + b_) / 2, b_ - a, r, (b_ - a).length, region, sides=sides, item=it, r2=r2)


def chain_weights(p, bones, root=None, root_len=0.0):
    """Poids « chapeau » le long d'une polyligne d'os (partition de l'unité) + attache souple à l'os racine."""
    segs = [(arm.data.bones[n].head_local, arm.data.bones[n].tail_local) for n in bones]
    best = (1e9, 0.0)
    for i, (a, b_) in enumerate(segs):
        d, t = rf._seg_dist(p, a, b_)
        if d < best[0]:
            best = (d, i + t)
    s_ = best[1]
    n = len(bones)
    wd = {}
    for k in range(n):
        w = max(0.0, 1.0 - abs(s_ - (k + 0.5)))
        if (s_ < 0.5 and k == 0) or (s_ > n - 0.5 and k == n - 1):
            w = 1.0
        if w > 0:
            wd[bones[k]] = wd.get(bones[k], 0) + w
    if root and root_len > 0:
        a = max(0.0, 1.0 - (p - segs[0][0]).length / root_len)
        if a > 0:
            wd = {k: w * (1 - a) for k, w in wd.items()}
            wd[root] = wd.get(root, 0) + a
    return wd


def soft(start_vert, fn):
    """Les sommets du det créés depuis start_vert reçoivent fn(co) comme poids."""
    D.bm.verts.ensure_lookup_table()
    for i in range(start_vert, len(D.bm.verts)):
        VW[i] = fn(D.bm.verts[i].co)


def ell(cx, cy, z, rx, ry, n=20, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n), z) for i in range(n)]


def ring_x(x, cy, cz, r, n=16):
    return [(x, cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


_last = [0]


def TT(label):
    n = kit.det_tris()
    log(f"détail {label}: +{n - _last[0]} tris (total {n})")
    _last[0] = n


sn = lambda p: kit.surf.snap(p)

# ---------------------------------------------------------------- maillot : galons moutarde, ceinture de gaffer, fermeture éclair
with bound(None):
    kit.band(ell(0, -0.02, 0.62, 0.60, 0.53, 24), 0.075, 0.028, "mustard", closed=True, off=-0.006, spacing=0.10)          # ourlet du maillot
    kit.band(ell(0, 0.0, 0.525, 0.56, 0.50, 24), 0.10, 0.035, "dark", closed=True, off=-0.006, spacing=0.10, profile="flat")               # ceinture de gaffer
    kit.band(ell(0, -0.10, 1.43, 0.34, 0.31, 18), 0.07, 0.03, "mustard", closed=True, off=-0.004, spacing=0.09)           # col
    for s in (1, -1):
        kit.band(ring_x(1.0 * s, 0.01, 1.30, 0.30), 0.08, 0.03, "mustard", closed=True, off=-0.006, spacing=0.09)          # bord de manche
    kit.band([(0, 0.62, 1.36), (0, 0.66, 1.15), (0, 0.58, 0.90), (0, 0.48, 0.66)], 0.045, 0.018, "silver", profile="flat")   # fermeture éclair (dos)
    kit.plate((0, 0.50, 0.70), (0.05, 0.10, 0.025), "silver", bevel=0.008)                                   # tirette
    kit.ridge([(0.42, -0.38, 1.20), (0.62, -0.20, 1.32), (0.78, 0.0, 1.50)], 0.012, "mustard")             # coutures d'épaule
    kit.ridge([(-0.42, -0.38, 1.20), (-0.62, -0.20, 1.32), (-0.78, 0.0, 1.50)], 0.012, "mustard")
    kit.stitches([(0.48, -0.34, 0.66), (0.66, -0.20, 0.82), (0.62, -0.30, 0.98), (0.44, -0.44, 0.92)], "dark", gap=0.06)   # mousse enfoncée recousue
    kit.plate((0, 0.36, 1.50), (0.08, 0.10, 0.02), "foam", bevel=0.006, rot=(0, 0, R(12)))                   # étiquette de lavage
TT("maillot")
# ---------------------------------------------------------------- tapis de gym bleus en épaulettes, sanglés au gaffer (repris de C)
for s, sd in ((1, "l"), (-1, "r")):
    with bound({"chest": 0.72, f"upperarm.{sd}": 0.28}):
        for j, (dz, w, d_, h) in enumerate(((0.0, 0.66, 0.70, 0.15), (0.135, 0.54, 0.58, 0.13))):
            it = item()
            c = Vector((0.63 * s, 0.07, 1.70 + dz))
            obox(c, (math.cos(R(-20 * s)), 0, math.sin(R(-20 * s))), (0, 1, 0), (w, d_, h), MA, it, bevel=0.05, seg=2)
            it = item()                                                                                       # galon (bord du tapis)
            obox(c + Vector((0, -d_ / 2 + 0.005, 0)), (math.cos(R(-20 * s)), 0, math.sin(R(-20 * s))), (0, 1, 0), (w * 0.96, 0.02, h * 0.55), MU, it, bevel=0.005)
        it = item()
        obox(Vector((0.60 * s, 0.07, 1.78)), (math.cos(R(-20 * s)), 0, math.sin(R(-20 * s))), (0, 1, 0), (0.09, 0.74, 0.33), DK, it, bevel=0.015)   # sangle de gaffer
TT("tapis")
# ---------------------------------------------------------------- bas du corps : chaussettes, patch de genou, griffes, talons de baskets
for s, sd in ((1, "l"), (-1, "r")):
    x = 0.20 * s
    with bound(None):
        kit.band(ell(x, 0.015, 0.175, 0.195, 0.195, 18), 0.035, 0.014, "jersey", closed=True, off=-0.004, spacing=0.09, profile="flat")    # rayure de chaussette
    with bound({f"toes.{sd}": 1.0}):
        for j in range(5):
            tx = x * 1.05 + (j - 2) * 0.098 + (j - 2) * 0.02
            it = item()
            D.cylinder((tx, -0.575, 0.05), (0.0, -1.0, -0.25), 0.032, 0.09, FO, sides=6, item=it, r2=0.004)       # griffes crème
    with bound({f"foot.{sd}": 1.0}):
        it = item()
        obox((x * 1.05, 0.215, 0.085), (1, 0, 0), (0, 1, 0), (0.20, 0.10, 0.12), FO, it, bevel=0.03)             # talon de la vraie basket
        it = item()
        obox((x * 1.05, 0.22, 0.022), (1, 0, 0), (0, 1, 0), (0.22, 0.12, 0.04), DK, it, bevel=0.01)              # semelle
with bound(None):
    kit.plate((0.20, -0.22, 0.31), (0.17, 0.14, 0.025), "jersey", bevel=0.01, rot=(0, 0, R(8)))               # rapiéçage du genou gauche
    kit.stitches([(0.13, -0.23, 0.38), (0.27, -0.23, 0.39), (0.28, -0.23, 0.24), (0.13, -0.23, 0.24), (0.13, -0.23, 0.38)], "dark", gap=0.04)
TT("jambes")
# ---------------------------------------------------------------- ceinture : gradateur à LED, rouleaux de gaffer, mousqueton de clés
with bound({"hips": 0.7, "spine": 0.3}):
    it = item()
    dc = Vector((0.46, -0.40, 0.56))
    xd, yd = Vector((math.cos(R(-38)), math.sin(R(-38)), 0)), Vector((-math.sin(R(-38)), math.cos(R(-38)), 0))
    obox(dc, xd, yd, (0.30, 0.13, 0.20), DK, it, bevel=0.02)
    for j in range(3):
        it = item()
        D.cylinder(dc + xd * (-0.09 + j * 0.07) - yd * 0.075 + Vector((0, 0, 0.04)), -yd, 0.025, 0.04, SI, sides=8, item=it)
    for j, reg in enumerate((OR, JE)):
        it = item()
        D.blob(dc + xd * (-0.07 + j * 0.06) - yd * 0.068 - Vector((0, 0, 0.055)), 0.02, reg, sub=1, item=it)        # LED (« rouge » et verte)
    for k, (cx, cy, reg, rr) in enumerate(((-0.52, -0.16, SI, 0.085), (-0.55, 0.0, DK, 0.075))):
        it = item()
        D.torus((cx, cy, 0.50), (1, 0.2, 0), rr, 0.035, reg, segs=14, sides=6, item=it)                         # rouleaux de gaffer et de scotch
with bound({"sec_keys_01": 1.0}):
    it = item()
    D.torus(KEYS_TOP + Vector((0, -0.01, -0.03)), (0, 1, 0), 0.045, 0.012, SI, segs=12, sides=5, item=it)         # mousqueton
    for j in range(3):
        it = item()
        obox(KEYS_TOP + Vector(((j - 1) * 0.03, -0.02, -0.12)), (math.cos(R(70 + 20 * j)), 0, math.sin(R(70 + 20 * j))), (0, 1, 0), (0.10, 0.012, 0.03), SI, it, bevel=0.004)
TT("ceinture")
# ---------------------------------------------------------------- rallonge orange : bobine autour de la manche gauche, câble dans le dos, prise qui pend
with bound({"upperarm.l": 0.8, "chest": 0.2}):
    for j, (dx, rr) in enumerate(((0.0, 0.33), (0.07, 0.315))):
        it = item()
        D.torus((0.90 + dx, 0.02, 1.31), (1, 0.15, 0.1), rr, 0.04, OR, segs=18, sides=6, item=it)
with bound(None):
    cord_path = [(0.82, 0.20, 1.48), (0.50, 0.56, 1.30), (0.10, 0.70, 1.02), (-0.30, 0.60, 0.76), (-0.48, 0.40, 0.56)]
    pp = [sn(p) for p in cord_path]
    it = item()
    D.limb([loc + nrm * 0.035 for loc, nrm in pp] + [CORD_TOP], [0.035] * 6, OR, sides=8, per_seg=4, item=it)
cbones = CH["cord"]["bones"]
n0 = len(D.bm.verts)
it = item()
D.limb([CORD_TOP + Vector((0, 0, -0.14 * k + 0.02)) for k in range(4)], [0.035] * 4, OR, sides=8, per_seg=3, item=it)
it2 = item()
D.box(CORD_TOP + Vector((0, 0, -0.46)), (0.09, 0.07, 0.12), OR, bevel=0.015, item=it2)                             # prise
for dx in (-0.02, 0.02):
    D.box(CORD_TOP + Vector((dx, 0, -0.545)), (0.012, 0.025, 0.05), SI, bevel=0.0, item=it2)
soft(n0, lambda co: chain_weights(co, cbones, root="hips", root_len=0.06))
TT("rallonge")
# ---------------------------------------------------------------- pancarte de grève devant (UNPAID SINCE MARCH), ficelles, scotch
SIGN_F = dict(c=SIGNF_C, size=(1.0, 0.03, 0.50), tilt=R(-6))
with bound({"sec_signf_01": 1.0}):
    it = item()
    obox(SIGNF_C, (1, 0, 0), (0, math.cos(SIGN_F["tilt"]), math.sin(SIGN_F["tilt"])), SIGN_F["size"], CA, it, bevel=0.008)
    for s in (1, -1):
        it = item()
        obox(SIGNF_C + Vector((0.44 * s, -0.025, 0.21)), (math.cos(R(35 * s)), 0, math.sin(R(35 * s))), (0, 1, 0), (0.15, 0.012, 0.055), SI, it, bevel=0.0)
for s in (1, -1):
    n0 = len(D.bm.verts)
    it = item()
    a, b_ = SIGNF_C + Vector((0.40 * s, -0.01, 0.23)), Vector((0.24 * s, -0.36, 1.42))
    D.limb([a, a.lerp(b_, 0.5) + Vector((0, -0.03, 0)), b_], [0.014] * 3, DK, sides=6, per_seg=3, item=it)
    soft(n0, lambda co, a=a, b_=b_: (lambda t: {"sec_signf_01": 1 - t, "chest": t})(max(0.0, min(1.0, (co - a).dot(b_ - a) / (b_ - a).length_squared))))
# ---------------------------------------------------------------- pancarte du dos (PAY ME, NIGEL)
SIGN_B = dict(c=SIGNB_C, size=(0.74, 0.03, 0.42), tilt=R(10))
with bound({"sec_signb_01": 1.0}):
    it = item()
    obox(SIGNB_C, (1, 0, 0), (0, math.cos(SIGN_B["tilt"]), math.sin(SIGN_B["tilt"])), SIGN_B["size"], CA, it, bevel=0.008)
    for s in (1, -1):
        it = item()
        obox(SIGNB_C + Vector((0.33 * s, 0.025, 0.18)), (math.cos(R(-40 * s)), 0, math.sin(R(-40 * s))), (0, 1, 0), (0.16, 0.012, 0.055), SI, it, bevel=0.0)
TT("pancartes")
# ---------------------------------------------------------------- queue : bande de scotch argent
tp = resample(TAIL_PTS, 7)
with bound(None):
    for t_i in (3,):
        c0, d0 = tp[t_i], (tp[t_i + 1] - tp[t_i - 1]).normalized()
        up = Vector((0, 0, 1))
        sd_ = d0.cross(up).normalized()
        up = sd_.cross(d0).normalized()
        pts = [c0 + sd_ * math.cos(a) * 0.20 + up * math.sin(a) * 0.30 for a in [i * 2 * math.pi / 16 for i in range(16)]]
        kit.band([tuple(p) for p in pts], 0.07, 0.012, "silver", closed=True, off=-0.004)
TT("queue")

# ---------------------------------------------------------------- poutre d'alu en V boulonnée (2 demi-poutres triangulées) + étriers de gaffer
TBONE = CH["truss"]["bones"][0]
with bound({TBONE: 1.0}):
    for s in (1, -1):
        end = Vector((0.88 * s, 0.04, 1.80))
        offs = (Vector((0, -0.08, 0)), Vector((0, 0.08, 0)), Vector((0, 0.0, 0.13)))
        it = item()
        for o in offs:
            rod(TRUSS_TOP + o, end + o, 0.042, SI, it, sides=8)
        for j in range(5):
            t0, t1 = j / 5, (j + 1) / 5
            a = TRUSS_TOP.lerp(end, t0) + offs[j % 2]
            b_ = TRUSS_TOP.lerp(end, t1) + offs[2]
            rod(a, b_, 0.02, SI, it, sides=6)
            rod(TRUSS_TOP.lerp(end, t1) + offs[0], TRUSS_TOP.lerp(end, t1) + offs[1], 0.016, SI, it, sides=5)
        it = item()
        obox(end + Vector((0, 0, 0.05)), (1, 0, 0), (0, 1, 0), (0.12, 0.24, 0.26), DK, it, bevel=0.02)          # bout de poutre scotché
        it = item()
        mid = TRUSS_TOP.lerp(end, 0.55)
        obox(mid + Vector((0, 0.0, -0.06)), (1, 0, 0), (0, 1, 0), (0.10, 0.26, 0.30), DK, it, bevel=0.015)       # étrier de gaffer
        it = item()
        rod(mid + Vector((0, 0.0, -0.12)), Vector((0.50 * s, 0.10, 1.80)), 0.035, DK, it, sides=6)
    it = item()
    obox(TRUSS_TOP + Vector((0, 0, 0.05)), (1, 0, 0), (0, 1, 0), (0.22, 0.24, 0.24), SI, it, bevel=0.03)             # raccord central
    for s in (1, -1):
        D.cylinder(TRUSS_TOP + Vector((0.06 * s, -0.125, 0.07)), (0, -1, 0), 0.025, 0.03, DK, sides=6, item=it)  # boulons
TT("poutre")


# ---------------------------------------------------------------- projecteurs PAR (le gauche à part : phase 2 il est arraché)
def par_can(c, d, side, group, bone, doors=True, door_bones=None):
    """Projecteur PAR : corps, bague, lentille (zone émissive), lyre, câble de sécurité, volets coupe-flux."""
    up = Vector((0, 0, 1))
    xs = d.cross(up).normalized()
    up = xs.cross(d).normalized()
    with bound({bone: 1.0}):
        it = item(group)
        D.cylinder(c, d, 0.165, 0.44, DK, sides=14, item=it, r2=0.205)
        D.cylinder(c - d * 0.24, d, 0.11, 0.06, DK, sides=10, item=it, r2=0.16)
        it = item(group)
        D.torus(c + d * 0.225, d, 0.205, 0.028, SI, segs=16, sides=5, item=it)                                       # bague
        it = item(group)
        D.cylinder(c + d * 0.215, d, 0.185, 0.03, LE, sides=16, item=it)                                             # lentille
        D.cylinder(c + d * 0.245, d, 0.16, 0.03, LE, sides=16, item=it, r2=0.10)                                      # lentille bombée
        it = item(group)
        for sx in (1, -1):
            obox(c + xs * 0.235 * sx, d, up, (0.18, 0.12, 0.03), SI, it, bevel=0.008)                                # lyre
        obox(c + up * 0.30, xs, d, (0.52, 0.06, 0.05), SI, it, bevel=0.01)
        rod(c + up * 0.30, c + up * 0.30 + up * 0.09, 0.03, SI, it, sides=6)
        D.cylinder(c + xs * 0.27 * side, xs, 0.045, 0.05, DK, sides=8, item=it)                                      # molette
    if doors:
        for k, upd in ((1, 1), (2, -1)):
            h = c + d * 0.23 + up * 0.205 * upd
            w = {door_bones[k - 1]: 1.0} if door_bones else {bone: 1.0}
            with bound(w):
                it = item(group)
                obox(h + d * 0.075 + up * 0.025 * upd, xs, d, (0.40, 0.15, 0.018), DK, it, bevel=0.004)


for s, sd in ((1, "l"), (-1, "r")):
    par_can(PAR_C[s], PAR_D[s], s, "p1_parL" if s > 0 else "body", f"acc_par_{sd}",
            door_bones=[CH[f"door{sd}1"]["bones"][0], CH[f"door{sd}2"]["bones"][0]])
    n0 = len(D.bm.verts)
    it = item("p1_parL" if s > 0 else "body")
    a, b_ = PAR_C[s] + Vector((0, 0.08, 0.20)), Vector((0.78 * s, 0.04, 1.88))
    D.limb([a, a.lerp(b_, 0.5) + Vector((0, 0.04, -0.03)), b_], [0.012] * 3, SI, sides=5, per_seg=3, item=it)      # câble de sécurité
    BIND[it] = {f"acc_par_{s > 0 and 'l' or 'r'}": 1.0}
TT("projecteurs")

# ---------------------------------------------------------------- phase 2 : le PAR gauche au bout de sa rallonge (fléau)
fb = CH["flail"]["bones"]
n0 = len(D.bm.verts)
it = item("p2_flail")
D.limb([FLAIL_TOP + Vector((0, 0, -0.16 * k + 0.05)) for k in range(4)], [0.034] * 4, OR, sides=8, per_seg=3, item=it)
soft(n0, lambda co: chain_weights(co, fb, root="hand.l", root_len=0.05))
FL_C = FLAIL_TOP + Vector((0, 0, -0.48 - 0.22))
par_can(FL_C, Vector((0, 0.15, -1)).normalized(), 1, "p2_flail", fb[-1], doors=False)
with bound({"hand.l": 1.0}):
    it = item("p2_flail")
    D.torus(FLAIL_TOP + Vector((0, 0, 0.04)), (0, 0, 1), 0.09, 0.03, OR, segs=14, sides=6, item=it)                  # boucle autour du poing
TT("fléau")

# ---------------------------------------------------------------- T-SHIRT CANNON scotché à l'avant-bras droit (arme gagnée : mesh à part)
with bound({"acc_cannon": 1.0}):
    it = item("cannon")
    D.cylinder((-1.60, -0.03, CAN_Z), (1, 0, 0), 0.13, 1.0, FO, sides=14, item=it)                                  # tube PVC
    it = item("cannon")
    D.cylinder((-2.11, -0.03, CAN_Z), (1, 0, 0), 0.158, 0.12, FO, sides=14, item=it)                                # bouche (jaunie)
    D.torus((-2.17, -0.03, CAN_Z), (1, 0, 0), 0.13, 0.03, MU, segs=18, sides=6, item=it)
    it = item("cannon")
    D.blob((-2.19, -0.03, CAN_Z), (0.06, 0.12, 0.12), JE, sub=2, item=it)                                           # tee-shirt roulé
    D.torus((-2.2, -0.03, CAN_Z), (1, 0, 0), 0.10, 0.025, FO, segs=16, sides=5, item=it)
    for x in (-1.28, -1.62, -1.92):
        it = item("cannon")
        D.cylinder((x, -0.03, CAN_Z), (1, 0, 0), 0.142, 0.065, DK, sides=14, item=it)                               # bandes de gaffer
    for x in (-1.20, -1.42):
        it = item("cannon")
        D.torus((x, -0.02, 1.46), (1, 0, 0), 0.27, 0.03, DK, segs=14, sides=4, item=it, squash=(1.42, 1.0))         # sangles canon + avant-bras
    it = item("cannon")
    D.cylinder((-1.25, -0.06, 0.99), (1, 0, 0), 0.088, 0.44, SI, sides=14, item=it)                                 # bouteille de CO2
    D.blob((-1.03, -0.06, 0.99), (0.06, 0.07, 0.07), SI, sub=2, item=it)
    D.cylinder((-0.99, -0.06, 0.99), (1, 0, 0), 0.03, 0.05, DK, sides=8, item=it)
    it = item("cannon")
    D.cylinder((-1.30, -0.13, 0.99), (0, -1, 0), 0.065, 0.04, FO, sides=16, item=it)                                # manomètre
    D.torus((-1.30, -0.15, 0.99), (0, -1, 0), 0.065, 0.012, SI, segs=16, sides=5, item=it)
    it = item("cannon")
    D.limb([(-0.97, -0.06, 0.99), (-0.92, -0.16, 1.20), (-0.98, -0.14, 1.48), (-1.10, -0.05, CAN_Z - 0.06)], [0.025] * 4, DK, sides=6, per_seg=3, item=it)   # tuyau
    it = item("cannon")
    D.cylinder((-1.10, -0.03, CAN_Z), (1, 0, 0), 0.115, 0.04, DK, sides=14, item=it)                                # culasse
with bound({"acc_pump": 1.0}):
    it = item("cannon")
    rod((-1.12, -0.03, CAN_Z), (-0.98, -0.03, CAN_Z), 0.025, SI, it, sides=6)
    obox((-0.97, -0.03, CAN_Z), (0, 1, 0), (1, 0, 0), (0.20, 0.04, 0.05), OR, it, bevel=0.012)                      # poignée de pompe (gâchette)
with bound({"acc_needle": 1.0}):
    it = item("cannon")
    obox(NEEDLE_C + Vector((0, -0.02, 0.02)), (0, 0, 1), (0, -1, 0), (0.05, 0.008, 0.008), DK, it, bevel=0.0)       # aiguille
TT("canon")

# ---------------------------------------------------------------- TÊTE DE MASCOTTE : la peau lisse + yeux, sourcils de scotch, dents, moustaches...
def append_body_mesh(obj, group, weight_fn, parts):
    """Ajoute un corps lisse (L d'une tête) au det comme un item, avec ses ids de matière ; poids par sommet."""
    me = obj.data
    reg = np.zeros(len(me.vertices))
    me.attributes["region"].data.foreach_get("value", reg)
    it = item(group)
    n0 = len(D.bm.verts)
    vs = [D.bm.verts.new(v.co) for v in me.vertices]
    for p in me.polygons:
        try:
            D.bm.faces.new([vs[i] for i in p.vertices])
        except ValueError:
            pass
    for v, r_, pt in zip(vs, reg, parts):
        D._tag([v], int(round(r_)), it)
    D.bm.verts.ensure_lookup_table()
    for k, (v, pt) in enumerate(zip(vs, parts)):
        VW[n0 + k] = weight_fn(v.co, pt)
    return it


def mhead_w(co, pt):
    if pt.startswith("mear"):
        sd = pt[-1]
        return chain_weights(co, CH[f"mear_{sd}"]["bones"], root="head", root_len=0.06)
    jaw = max(0.0, min(1.0, (HC.z - 0.19 - co.z) / 0.07)) * max(0.0, min(1.0, (HC.y - 0.12 - co.y) / 0.10))
    if pt == "mjaw":
        jaw = max(jaw, 0.85 if co.z < HC.z - 0.21 else jaw)
    return {"head": 1 - jaw, "face_jaw": jaw} if jaw > 0 else {"head": 1.0}


MH_ITEM = append_body_mesh(MH.L, "p1_mhead", mhead_w, MH.lpart)
GH_ITEM = append_body_mesh(GH.L, "p2_ghead", lambda co, pt: {"head": 1.0}, GH.lpart)
SMOOTH_ITEMS = {MH_ITEM: MH, GH_ITEM: GH}
kit.surf = mk.Surface(MH.H)
EYE = {}
for s, sd in ((1, "l"), (-1, "r")):
    loc, nrm = kit.surf.snap(HC + Vector((0.16 * s, -0.42, 0.07)))
    EYE[s] = loc - nrm * 0.02
    with bound({"head": 1.0}):
        it = item("p1_mhead")
        D.blob(EYE[s], (0.105, 0.075, 0.12), FO, sub=2, item=it)                                                     # œil de plastique bombé
    with bound({f"face_eye_{sd}": 1.0}):
        it = item("p1_mhead")
        off = Vector((0.035, -0.06, -0.01)) if s > 0 else Vector((0.0, -0.06, 0.045))                                # pupilles qui regardent ailleurs
        D.blob(EYE[s] + off, (0.042, 0.024, 0.048), DK, sub=1, item=it)
    with bound({f"face_lid_up_{sd}": 1.0}):
        it = item("p1_mhead")
        D.blob(EYE[s] + Vector((0, -0.006, 0.05)), (0.112, 0.08, 0.07), TA, sub=2, item=it)                       # paupière baissée à moitié (il boude)
    with bound({"head": 1.0}):
        kit.band([HC + Vector((0.05 * s, -0.36, 0.30)), HC + Vector((0.16 * s, -0.34, 0.345)), HC + Vector((0.28 * s, -0.25, 0.30))],
                 0.045, 0.022, "tail", group="p1_mhead", spacing=0.035)                                               # sourcils d'origine, gentils
    with bound({f"face_brow_{sd}": 1.0}):
        for k, (zi, zo, xi) in enumerate(((0.16, 0.30, 0.035), (0.19, 0.27, 0.06))):                                 # gaffer argent collé en V (colère)
            kit.band([HC + Vector((xi * s, -0.47, zi)), HC + Vector((0.165 * s, -0.43, (zi + zo) / 2 + 0.01)), HC + Vector((0.30 * s, -0.33, zo))],
                     0.085, 0.012, "silver", group="p1_mhead", profile="flat", off=0.004 + k * 0.007, spacing=0.035)
with bound({"head": 1.0}):
    it = item("p1_mhead")
    D.blob(HC + Vector((-0.03, -0.80, -0.055)), (0.03, 0.018, 0.02), FO, sub=2, item=it)                             # reflet du nez
    for s, ln in ((1, 0.13), (-1, 0.095)):                                                                            # incisives orange, la droite ébréchée
        it = item("p1_mhead")
        obox(HC + Vector((0.042 * s, -0.725, -0.255 - (ln - 0.13) / 2)), (1, 0, 0), (0, 1, 0), (0.07, 0.04, ln), OR, it, bevel=0.012)
    it = item("p1_mhead")
    D.cylinder(FAN_C + Vector((0, 0, -0.03)), (0, 0.05, 1), 0.135, 0.05, SI, sides=14, item=it)                     # grille de ventilateur
    for j in (-1, 0, 1):
        obox(FAN_C + Vector((j * 0.05, 0, 0.0)), (0, 1, 0), (1, 0, 0), (0.25, 0.016, 0.016), DK, it, bevel=0.0)
    for k, (a_, b2) in enumerate((((0.24, -0.14, 0.07), (0.33, 0.10, 0.27)), ((0.25, 0.08, 0.06), (0.32, -0.12, 0.27)))):   # croix de scotch sur une déchirure
        kit.band([HC + Vector(a_), HC + Vector(b2)], 0.075, 0.012, "silver", group="p1_mhead", profile="flat", off=0.003 + 0.005 * k, spacing=0.04)
    kit.ridge([HC + Vector((0, -0.28, 0.27)), HC + Vector((0, -0.08, 0.36)), HC + Vector((0, 0.14, 0.33)), HC + Vector((0, 0.33, 0.12))], 0.013, "tail", group="p1_mhead")   # couture du crâne
    it = item("p1_mhead")
    D.torus(HC + Vector((0, 0.02, -0.30)), (0, 0, 1), 0.30, 0.05, TA, segs=18, sides=5, item=it)  # bord du col de la tête
with bound({"acc_fan": 1.0}):
    it = item("p1_mhead")
    for k in range(3):
        a = k * 2 * math.pi / 3
        obox(FAN_C + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.03)), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0.3), (0.11, 0.05, 0.01), DK, it, bevel=0.0)
with bound({"acc_spot": 1.0}):                                                                                       # poursuite à pince sur le crâne
    it = item("p1_mhead")
    D.cylinder(SPOT_C + Vector((0, -0.02, 0.04)), (0, -1, -0.15), 0.06, 0.17, DK, sides=12, item=it)
    D.cylinder(SPOT_C + Vector((0, -0.11, 0.03)), (0, -1, -0.15), 0.05, 0.02, LE, sides=12, item=it)
    obox(SPOT_C + Vector((0, 0.02, -0.02)), (1, 0, 0), (0, 1, 0), (0.10, 0.06, 0.05), SI, it, bevel=0.01)
wb = {sd: CH[f"whisk_{sd}"]["bones"] for sd in ("l", "r")}
for s, sd in ((1, "l"), (-1, "r")):
    for j in range(2):                                                                                                # moustaches : colliers de serrage
        n0 = len(D.bm.verts)
        it = item("p1_mhead")
        a = Vector((0.11 * s, -0.94, 1.445 - 0.04 * j))
        D.limb([a, a + Vector((0.18 * s, 0.03, -0.02 - 0.02 * j)), a + Vector((0.36 * s, 0.08, -0.03 - 0.05 * j))], [0.014, 0.012, 0.009], DK, sides=5, per_seg=2, item=it)
        soft(n0, lambda co, sd=sd: chain_weights(co, wb[sd], root="head", root_len=0.05))
TT("tête mascotte")
# ---------------------------------------------------------------- TÊTE DE GARY (phase 2) : yeux, sourcils, casquette STAFF, casque audio à micro, sueur
kit.surf = mk.Surface(GH.H)
with bound({"head": 1.0}):
    for s in (1, -1):
        loc, nrm = kit.surf.snap(GC + Vector((0.085 * s, -0.2, 0.05)))
        it = item("p2_ghead")
        D.blob(loc - nrm * 0.005, (0.045, 0.022, 0.05), FO, sub=1, item=it)
        it = item("p2_ghead")
        D.blob(loc + nrm * 0.014 + Vector((-0.004 * s, 0, -0.004)), (0.02, 0.012, 0.024), DK, sub=1, item=it)
        it = item("p2_ghead")
        obox(loc + Vector((0.0, -0.01, 0.075)), (math.cos(R(12 * s)), 0, math.sin(R(12 * s))), (0, 1, 0), (0.095, 0.03, 0.024), TA, it, bevel=0.008)
    it = item("p2_ghead")
    D.torus(GC + Vector((0, 0.0, 0.08)), (1, 0, 0), 0.25, 0.017, DK, segs=20, sides=5, item=it)                      # arceau du casque
    for s in (1, -1):
        D.blob(GC + Vector((0.225 * s, 0.0, -0.005)), (0.05, 0.08, 0.09), DK, sub=2, item=it)
    D.limb([GC + Vector((-0.23, -0.04, -0.04)), GC + Vector((-0.17, -0.18, -0.10)), GC + Vector((-0.07, -0.22, -0.11))], [0.012] * 3, DK, sides=5, per_seg=3, item=it)
    D.blob(GC + Vector((-0.06, -0.225, -0.11)), (0.025, 0.025, 0.025), DK, sub=1, item=it)
    it = item("p2_ghead")
    D.blob(GC + Vector((0.17, -0.12, 0.11)), (0.018, 0.014, 0.03), LE, sub=1, item=it)                               # goutte de sueur
with bound({"acc_gcap": 1.0}):
    it = item("p2_ghead")
    D.blob(GCAP_C + Vector((0, 0.01, 0.0)), (0.232, 0.225, 0.135), MA, sub=2, item=it)                                # casquette STAFF
    obox(GCAP_C + Vector((0, -0.29, -0.03)), (1, 0, 0), (0, math.cos(R(-10)), math.sin(R(-10))), (0.25, 0.20, 0.03), MA, it, bevel=0.012)
    D.blob(GCAP_C + Vector((0, 0.0, 0.13)), (0.03, 0.03, 0.02), MA, sub=1, item=it)
kit.surf = mk.Surface(B.H)
TT("tête Gary")
kit.det.swatch_flag = False

mesh = kit.assemble()
log("assemblé :", kit._tris(mesh), "tris")
NL = len(B.L.data.vertices) if False else None
if STAGE == "detail":
    VIEWS = ((0, 6), (35, 8), (90, 6), (180, 8))
    print("[sheet]", clay_set([mesh], os.path.join(PREV, "detail"), VIEWS, (0, 0, 1.1), 6.6))
    print("[sheet]", clay_set([mesh], os.path.join(PREV, "detail_head"), ((0, 4), (30, 10), (90, 4)), (0, -0.5, 1.55), 2.8, size=(560, 560)))
    os._exit(0)
