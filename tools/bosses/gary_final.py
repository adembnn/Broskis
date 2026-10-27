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
H, L = B.build(target=9200)
log("corps L", kit._tris(L), "tris")
MH.build(target=2800)
log("tête mascotte L", kit._tris(MH.L), "tris")
GH.build(target=1500)
log("tête Gary L", kit._tris(GH.L), "tris")
kit.H, kit.L, kit.surf = B.H, B.L, mk.Surface(B.H)

if STAGE == "body":
    VIEWS = ((0, 6), (35, 8), (90, 6), (180, 8))
    print("[sheet]", clay_set([B.L, MH.L], os.path.join(PREV, "body"), VIEWS, (0, 0, 1.0), 6.2))
    print("[sheet]", clay_set([MH.L], os.path.join(PREV, "mhead"), ((0, 4), (35, 8), (90, 4)), (0, -0.4, 1.5), 2.6, size=(500, 500)))
    print("[sheet]", clay_set([GH.L], os.path.join(PREV, "ghead"), ((0, 4), (35, 8), (90, 4)), (0, -0.25, 1.53), 1.6, size=(400, 400)))
    os._exit(0)
