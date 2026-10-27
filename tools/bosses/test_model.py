"""Personnage-test de l'outillage de modélisation (fiche #16) : « Brutus », videur géant (boss imposant, ×2,2 le héros).

Sert de preuve : corps lisse unique + détails + peau skinnée sur le rig KayKit + atlas peint + glb du jeu.

    blender --background --python tools/bosses/test_model.py -- [--stage body|detail|skin|bake|all] [--size 2048]
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_kit as mk
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STAGE = ARGV[ARGV.index("--stage") + 1] if "--stage" in ARGV else "all"
if STAGE == "regrade":   # re-compose l'atlas depuis les passes cuites, remplace la texture du .blend, ré-exporte le glb (~15 s)
    import texture_bake as tb
    import json
    grade = {k: float(ARGV[ARGV.index("--" + k) + 1]) for k in ("boost", "lift", "gamma", "enc", "hue", "sat") if "--" + k in ARGV}
    if "--tint" in ARGV:
        grade["tint"] = tuple(float(x) for x in ARGV[ARGV.index("--tint") + 1].split(","))
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets-src", "bosses", "test")
    d = os.path.abspath(d)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(d, "test.blend"))
    png = tb.recompose("test", d, grade)
    for im in bpy.data.images:
        if im.name.endswith("_albedo"):
            im.filepath = png
            im.reload()
    mk.lib.export_glb(os.path.join(d, "test.glb"))
    print("[regrade]", grade, flush=True)
    os._exit(0)
SIZE = int(ARGV[ARGV.index("--size") + 1]) if "--size" in ARGV else 2048
OUT = os.path.join(mk.REPO, "assets-src", "bosses", "test")
PREV = os.path.join(mk.REPO, "reports", "bosses", "modele")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PREV, exist_ok=True)

kit = mk.Kit("brutus", voxel=0.011)
R = kit.region
# ------------------------------------------------------------------------------------ matières peintes
# colors = (ombre froide, base, lumière chaude). Albédo moyen/clair : le jeu écrase les tons sombres.
R("skin", "skin", ("#C8785E", "#EDA27A", "#FFC9A0"), scale=14.0, blush="#F08070")
R("hair", "fur", ("#7A3A12", "#C0661C", "#F0A23C"), scale=60.0, stripe=1.0)
R("vest", "fabric", ("#C9701A", "#EFA21F", "#FFCF55"), scale=30.0, quilt=0.34)
R("shirt", "fabric", ("#8FA6D8", "#F4F1E6", "#FFFFF4"), scale=60.0, stripes=(7.0, "#D9483B"))
R("pants", "fabric", ("#3F5C9A", "#5F86C9", "#8FB4E8"), scale=80.0, denim=True)
R("leather", "leather", ("#8A4A2A", "#B96A3C", "#E19A62"), scale=22.0)
R("metal", "metal", ("#7A8499", "#B7C0CF", "#F2F6FF"), scale=30.0)
R("rubber", "foam", ("#4A4F68", "#6E7494", "#9CA3C4"), scale=18.0)
R("white", "paint", ("#C9C3D6", "#F4F0E6", "#FFFFFF"), scale=12.0)
R("glass", "paint", ("#4C9EC9", "#8FDCF2", "#E6FBFF"), scale=10.0, emit=True)
R("tape", "fabric", ("#C9C3B0", "#F2EEDC", "#FFFFFA"), scale=50.0)
R("ink", "paint", ("#5A3F66", "#8A6A8E", "#B896B8"), scale=8.0)
SK, HA, VE, SH, PA, LE, ME, RU, WH, GL, TA, IK = (kit.rid(n) for n in ("skin", "hair", "vest", "shirt", "pants", "leather", "metal", "rubber", "white", "glass", "tape", "ink"))
kit.group("body")

V, C = kit.vol, kit.cut
# ------------------------------------------------------------------------------------ volumes organiques
# jambes : pantalon épais + bottes énormes (coquilles légèrement plus grandes que la peau dessous)
V.blob((0, 0.02, 0.56), (0.42, 0.33, 0.24), PA)                                   # bassin
for s in (1, -1):
    V.limb([(0.25 * s, 0.0, 0.58), (0.25 * s, -0.01, 0.40), (0.25 * s, 0.02, 0.26)], [0.19, 0.175, 0.16], PA)
    V.limb([(0.25 * s, 0.02, 0.30), (0.25 * s, 0.02, 0.15)], [0.165, 0.18], LE)             # tige de botte
    V.blob((0.25 * s, -0.10, 0.115), (0.2, 0.37, 0.15), LE)                       # botte
    V.blob((0.25 * s, -0.36, 0.09), (0.15, 0.12, 0.085), RU)                         # bout de botte (rubber)
    V.blob((0.25 * s, -0.05, 0.035), (0.205, 0.41, 0.05), RU)                         # semelle
# torse : ventre rond (maillot rayé), poitrail large (gilet matelassé), épaules/deltoïdes en peau
V.blob((0, -0.04, 0.82), (0.50, 0.44, 0.34), SH)
V.blob((0, 0.0, 1.10), (0.58, 0.38, 0.33), VE)
V.spindle((-0.30, 0.0, 1.30), (0.30, 0.0, 1.30), 0.2, VE, bulge=1.0)             # dos / épaules
V.blob((0, 0.02, 1.34), (0.38, 0.28, 0.14), VE)                                     # haut du gilet
# bras nus : épaule ronde, biceps, avant-bras énormes, poing
for s in (1, -1):
    V.blob((0.46 * s, 0.0, 1.14), (0.24, 0.23, 0.25), SK)                           # deltoïde
    V.limb([(0.34 * s, 0.0, 1.11), (0.50 * s, 0.01, 1.107), (0.70 * s, 0.0, 1.107)], [0.20, 0.19, 0.16], SK)
    V.spindle((0.50 * s, -0.01, 1.16), (0.66 * s, -0.01, 1.14), 0.17, SK, bulge=1.0)  # biceps
    V.limb([(0.66 * s, 0.0, 1.107), (0.80 * s, 0.0, 1.107)], [0.165, 0.175], LE)      # bracelet de force
    V.blob((0.93 * s, -0.02, 1.10), (0.20, 0.19, 0.19), SK)                          # poing
    for k in range(4):                                                                 # phalanges
        V.blob((1.05 * s, -0.12 + k * 0.075, 1.10), (0.06, 0.05, 0.055), SK)
    V.blob((0.97 * s, -0.17, 1.17), (0.09, 0.07, 0.07), SK)                          # pouce
# cou + tête : crâne, mâchoire lourde, joues, nez, arcade, oreilles
V.limb([(0, 0.0, 1.30), (0, 0.0, 1.50)], [0.23, 0.22], SK)
V.blob((0, 0.0, 1.74), (0.50, 0.47, 0.50), SK)                                       # crâne
V.blob((0, -0.10, 1.55), (0.44, 0.40, 0.30), SK)                                    # mâchoire
V.blob((0, -0.36, 1.47), (0.19, 0.15, 0.13), SK)                                    # menton
V.blob((0, -0.47, 1.68), (0.11, 0.12, 0.10), SK, sub=5)                              # nez
V.blob((0, -0.44, 1.64), (0.14, 0.09, 0.12), SK)                                    # pont du nez
for s in (1, -1):
    V.blob((0.30 * s, -0.27, 1.62), (0.19, 0.17, 0.17), SK)                          # joues
    V.blob((0.50 * s, 0.03, 1.72), (0.075, 0.12, 0.15), SK, rot=(0, math.radians(-12 * s), 0))   # oreilles
    V.blob((0.215 * s, -0.40, 1.88), (0.17, 0.10, 0.075), SK, rot=(0, math.radians(-12 * s), 0))  # paupière lourde
V.limb([(-0.40, -0.30, 1.97), (-0.20, -0.43, 1.93), (0, -0.46, 1.915), (0.20, -0.43, 1.93), (0.40, -0.30, 1.97)],
       [0.055, 0.075, 0.08, 0.075, 0.055], HA)                                        # arcade sourcilière (sourcils broussailleux)
# barbe (masse de poils sous la mâchoire), moustache, crête : volumes ; les mèches viennent par-dessus
V.blob((0, -0.27, 1.40), (0.34, 0.20, 0.16), HA)
V.blob((0, -0.20, 1.31), (0.26, 0.19, 0.11), HA)
for s in (1, -1):
    V.spindle((0.03 * s, -0.47, 1.575), (0.21 * s, -0.41, 1.56), 0.05, HA, bulge=1.0)
V.limb([(0, -0.14, 2.20), (0, 0.04, 2.25), (0, 0.27, 2.12)], [0.045, 0.05, 0.04], HA)
# mèches VOLUMIQUES (fusionnées dans la peau) : les brins séparés blanchissent dans le moteur (contours + lumière de bord)
import random
rr = random.Random(5)
for k in range(5):                                                      # crête : 5 pointes espacées d'avant en arrière, couchées vers l'arrière
    y = -0.20 + k * 0.115
    h = 0.34 + 0.08 * math.sin(k * 1.7)
    V.limb([(0, y, 2.10), (0, y + 0.03, 2.10 + h * 0.5), (0, y + 0.13, 2.10 + h)], [0.075, 0.058, 0.01], HA, sides=14, per_seg=4)
for k in range(11):                                                     # barbe : mèches pendantes autour du menton
    t = -1.35 + k * 0.27
    base = (0.34 * math.sin(t), -0.14 - 0.31 * math.cos(t), 1.42)
    ln = 0.20 + 0.09 * math.cos(t) + 0.03 * rr.random()
    V.limb([base, (base[0] * 1.05, base[1] - 0.04, base[2] - ln * 0.5), (base[0] * 1.1, base[1] - 0.07, base[2] - ln)], [0.085, 0.07, 0.012], HA, sides=14, per_seg=4)
for k in range(7):                                                      # col de fourrure derrière et sur les côtés du cou
    a = math.radians(40 + k * 46)
    base = (0.30 * math.cos(a), 0.30 * math.sin(a), 1.36)
    V.limb([base, (base[0] * 1.2, base[1] * 1.2, 1.34), (base[0] * 1.5, base[1] * 1.5, 1.24)], [0.10, 0.085, 0.015], HA, sides=14, per_seg=4)
# plis creusés (soustractifs)
for k in range(10):                                                     # sillons entre les mèches de la barbe
    t = -1.35 + (k + 0.5) * 0.27
    C.limb([(0.40 * math.sin(t), -0.14 - 0.37 * math.cos(t), 1.43), (0.42 * math.sin(t), -0.14 - 0.39 * math.cos(t), 1.26)], [0.02, 0.012], HA, sides=8, per_seg=2)
C.limb([(-0.20, -0.45, 1.54), (-0.10, -0.50, 1.515), (0, -0.505, 1.52), (0.10, -0.50, 1.515), (0.20, -0.45, 1.54)], [0.026] * 5, SK)  # bouche
for s in (1, -1):
    C.limb([(0.12 * s, -0.485, 1.60), (0.24 * s, -0.46, 1.54), (0.28 * s, -0.42, 1.47)], [0.02, 0.022, 0.018], SK)           # sillon nasogénien
    C.blob((0.215 * s, -0.435, 1.78), (0.15, 0.08, 0.10), SK)                        # orbite
C.limb([(-0.40, -0.38, 0.62), (-0.18, -0.50, 0.60), (0.18, -0.50, 0.60), (0.40, -0.38, 0.62)], [0.03] * 4, SH)            # pli sous le ventre
C.limb([(-0.30, -0.40, 1.00), (0, -0.46, 0.96), (0.30, -0.40, 1.00)], [0.022] * 3, SH)                                    # pli vest/ventre
# détail protégé de la décimation : visage, poings
kit.keep_detail((0, -0.35, 1.65), 0.45)
for s in (1, -1):
    kit.keep_detail((0.97 * s, -0.05, 1.10), 0.25)


H, L = kit.build_body(target_tris=15000)
if STAGE == "body":
    import preview
    preview.clay(kit, os.path.join(PREV, "body"))
    raise SystemExit(0)

# ------------------------------------------------------------------------------------ détails (posés sur la peau H)
D = kit.det
_last = [0]


def T(label):
    n = kit.det_tris()
    print(f"[detail] {label}: +{n - _last[0]} tris (total {n})")
    _last[0] = n


sn = kit.surf.snap


def ellipse(cx, cy, z, rx, ry, n=16, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n), z) for i in range(n)]


def eyeball(s):
    it = kit.item_geo("body")
    D.blob((0.215 * s, -0.405, 1.775), (0.098, 0.075, 0.105), WH, item=it, sub=2)
    it = kit.item_geo("body")
    D.blob((0.215 * s + 0.01 * (-s), -0.468, 1.765), (0.046, 0.022, 0.055), IK, item=it, sub=2)


for s in (1, -1):
    eyeball(s)
T("yeux")
# ceinture + boucle + clous
belt = ellipse(0, -0.03, 0.625, 0.46, 0.42, 20)
kit.band(belt, 0.12, 0.04, "leather", group="gear", closed=True, off=-0.006)
kit.plate((0, -0.52, 0.625), (0.23, 0.17, 0.05), "metal", group="gear", bevel=0.02)
kit.plate((0, -0.53, 0.625), (0.13, 0.085, 0.05), "leather", group="gear", bevel=0.015, off=0.025)
kit.rivets([(x, -0.54, 0.625 + z) for x in (-0.1, 0.1) for z in (-0.06, 0.06)], 0.014, "metal", group="gear")
kit.rivets([(0.46 * math.cos(a), -0.03 + 0.42 * math.sin(a), 0.625) for a in [math.radians(d) for d in range(0, 360, 22)] if abs(math.sin(a) + 1) > 0.28],
           0.016, "metal", group="gear")
T("ceinture")
# gilet : fermeture éclair, poches, ourlet, coutures
kit.band([(0, -0.40, 1.42), (0, -0.44, 1.2), (0, -0.46, 0.98)], 0.045, 0.02, "metal", group="gear", profile="flat", spacing=None)
kit.plate((0, -0.45, 1.0), (0.07, 0.09, 0.03), "metal", group="gear", bevel=0.01)
for s in (1, -1):
    kit.plate((0.27 * s, -0.37, 1.02), (0.2, 0.15, 0.03), "leather", group="gear", bevel=0.012, rot=(0, 0, math.radians(-8 * s)))
    kit.stitches([(0.27 * s + dx, -0.38, 1.02 + dz) for dx, dz in ((-0.1, 0.075), (0.1, 0.075), (0.1, -0.075), (-0.1, -0.075), (-0.1, 0.075))],
                 "tape", group="gear", gap=0.05)
    kit.ridge([(0.22 * s, -0.32, 1.40), (0.36 * s, -0.20, 1.34), (0.50 * s, -0.02, 1.34)], 0.014, "tape", group="gear")   # couture d'épaule
kit.ridge(ellipse(0, -0.02, 0.93, 0.50, 0.44, 16, 0.35, 2 * math.pi - 0.35), 0.016, "tape", group="gear", closed=False)       # ourlet
T("gilet")
# bracelets de force : sangle + rivets ; bandes de scotch aux poings ; clous de poing
for s in (1, -1):
    for x in (0.665, 0.795):
        kit.band([(x * s, 0.19 * math.cos(a), 1.107 + 0.19 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 0.065, 0.025, "metal",
                 group="gear", closed=True, off=-0.004)
    kit.rivets([(0.73 * s, 0.19 * math.cos(a), 1.107 + 0.19 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]], 0.012, "metal", group="gear")
    kit.rivets([(0.99 * s, -0.05 - k * 0.07, 1.285) for k in range(3)], 0.022, "metal", group="gear")
T("bracelets")
# bottes : lacets, sangles, boucles, couture de pantalon
for s in (1, -1):
    kit.stitches([(0.25 * s, -0.17, 0.20 + 0.02 * k) for k in range(1, 8)], "white", group="body", gap=0.04, size=(0.09, 0.012, 0.014))
    kit.band([(0.25 * s + 0.185 * math.cos(a), 0.02 + 0.185 * math.sin(a), 0.40) for a in [i * math.pi / 8 for i in range(16)]], 0.07, 0.03, "rubber",
             group="gear", closed=True, off=-0.006)
    kit.plate((0.25 * s + 0.05 * s, -0.20, 0.40), (0.09, 0.07, 0.03), "metal", group="gear", bevel=0.01)
    kit.plate((0.25 * s, -0.18, 0.48 + 0.0), (0.24, 0.12, 0.03), "tape", group="gear", bevel=0.012, off=0.0)              # genouillère
    kit.stitches([(0.25 * s + dx, -0.20, 0.48 + dz) for dx, dz in ((-0.1, 0.05), (0.1, 0.05), (0.1, -0.05), (-0.1, -0.05), (-0.1, 0.05))],
                 "leather", group="gear", gap=0.045)
    kit.ridge([(0.43 * s, 0.0, 0.60), (0.44 * s, 0.01, 0.45), (0.43 * s, 0.02, 0.34)], 0.013, "tape", group="gear")
T("bottes")
# visage : dents (bande sur la bouche), sourcils, anneaux d'oreille
kit.band([(-0.15, -0.46, 1.535), (-0.07, -0.495, 1.52), (0.07, -0.495, 1.52), (0.15, -0.46, 1.535)], 0.034, 0.012, "white", group="body", profile="flat")
kit.stitches([(x, -0.5, 1.52) for x in (-0.08, -0.04, 0.0, 0.04, 0.08)], "ink", group="body", gap=0.03, size=(0.004, 0.006, 0.03), cross=False)
for s in (1, -1):
    it = kit.item_geo("body")
    D.torus((0.535 * s, 0.03, 1.62), (1, 0, 0), 0.055, 0.012, kit.rid("metal"), item=it, segs=16, sides=6)
T("visage")
# lunettes de chantier sur le front + sangle
head_strap = ellipse(0, 0.0, 1.97, 0.49, 0.46, 20)
kit.band(head_strap, 0.07, 0.03, "leather", group="head", closed=True, off=-0.006)
for s in (1, -1):
    loc, nrm = sn((0.185 * s, -0.5, 2.05))
    it = kit.item_geo("head")
    D.torus(loc + nrm * 0.015, nrm, 0.095, 0.024, kit.rid("metal"), item=it, segs=18, sides=6)
    it = kit.item_geo("head")
    D.cylinder(loc + nrm * 0.015, nrm, 0.086, 0.036, GL, sides=18, item=it)
loc, nrm = sn((0, -0.5, 2.05))
it = kit.item_geo("head")
D.box(loc + nrm * 0.01, (0.1, 0.03, 0.03), kit.rid("metal"), bevel=0.008, item=it)
T("lunettes")
T("poils")
kit.det.swatch_flag = False

mesh = kit.assemble()
print("[test] tris après assemblage:", kit._tris(mesh))
if STAGE == "detail":
    import preview
    preview.clay(kit, os.path.join(PREV, "detail"), obj=mesh)
    raise SystemExit(0)

CLIPS = ["idle", "run", "throw", "hit", "death", "cheer", "jump",
         "Melee_Unarmed_Attack_Punch_A", "Melee_Unarmed_Attack_Kick", "Melee_2H_Attack_Spin", "Melee_1H_Attack_Chop", "Melee_Block_Hit",
         "Death_B", "Hit_B", "Dodge_Left", "Crouching", "Throw", "Interact"]
if STAGE in ("skin", "bake", "all"):
    kit.skin()
    # os réservés : groupe `beard.1` (futur os de barbe) ; test de apply_reserved sur une COPIE avec un os temporaire
    kit.reserve_bone_group("beard.1", "head", kit.along_axis_weights((0, -0.30, 1.50), (0, -0.45, 1.10), region_mask=lambda co: co.y < -0.1 and 1.1 < co.z < 1.55))
    rj = kit.reserved_dump(os.path.join(OUT, "test_reserved.json"))
    real = kit.mesh
    cp = real.copy()
    cp.data = real.data.copy()
    bpy.context.scene.collection.objects.link(cp)
    bpy.context.view_layer.objects.active = kit.arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = kit.arm.data.edit_bones.new("beard.1")
    eb.head, eb.tail, eb.parent = (0, -0.30, 1.50), (0, -0.45, 1.10), kit.arm.data.edit_bones["head"]
    bpy.ops.object.mode_set(mode="OBJECT")
    kit.mesh = cp
    kit.apply_reserved()
    vg = cp.vertex_groups["beard.1"]
    moved = [v.index for v in cp.data.vertices if any(g.group == vg.index and g.weight > 1e-4 for g in v.groups)]
    dev = max(abs(sum(g.weight for g in v.groups) - 1.0) for v in cp.data.vertices)
    print(f"[reserve] beard.1 : {len(moved)} sommets reçoivent une part du futur os, écart max de normalisation {dev:.4f}")
    kit.mesh = real
    bpy.data.objects.remove(cp, do_unlink=True)
    bpy.context.view_layer.objects.active = kit.arm
    bpy.ops.object.mode_set(mode="EDIT")
    kit.arm.data.edit_bones.remove(kit.arm.data.edit_bones["beard.1"])
    bpy.ops.object.mode_set(mode="OBJECT")
    res = mk.stretch_test(kit.arm, [kit.mesh], CLIPS, frames=5)
    if STAGE == "skin":
        import preview  # noqa
        poses = [(c, r["frame"]) for c, r in res.items() if c in ("idle", "run", "throw", "death", "cheer", "Melee_Unarmed_Attack_Punch_A", "Melee_2H_Attack_Spin",
                                                              "Death_B", "Crouching", "Hit_B", "Melee_Block_Hit", "jump")]
        print("[sheet]", preview.pose_sheet(kit.arm, [kit.mesh], poses, os.path.join(PREV, "poses_clay")))
        raise SystemExit(0)

import texture_bake as tb
import preview
png, emit = tb.bake(kit, SIZE, OUT, "test")
parts = kit.split_groups()
tb.verify(kit, SIZE)
# aperçus Blender du modèle texturé (Eevee) : tour de table + poses
views = [(0, 8), (35, 8), (90, 8), (180, 8)]
cam = preview._scene(520, 700)
paths = []
for i, (az, el) in enumerate(views):
    preview.aim(cam, (0, 0, 1.15), az, el, 6.2)
    pth = os.path.join(PREV, f"tex_{i}.png")
    bpy.context.scene.render.filepath = pth
    bpy.ops.render.render(write_still=True)
    paths.append(pth)
preview.sheet(paths, os.path.join(PREV, "tex_turn.png"), 4)
for pth in paths:
    os.remove(pth)
res = mk.stretch_test(kit.arm, parts, CLIPS, frames=5)
poses = [(c, r["frame"]) for c, r in res.items() if c in ("run", "throw", "death", "cheer", "Melee_Unarmed_Attack_Punch_A", "Melee_2H_Attack_Spin",
                                                      "Crouching", "Hit_B")]
preview.pose_sheet(kit.arm, parts, poses, os.path.join(PREV, "poses_tex"), clay_mat=False, dist=6.0)
glb = kit.export(os.path.join(OUT, "test.glb"), scale=float(ARGV[ARGV.index("--scale") + 1]) if "--scale" in ARGV else 2.2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "test.blend"))
print("[done]", glb, flush=True)
os._exit(0)
