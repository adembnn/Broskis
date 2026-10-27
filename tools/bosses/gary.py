"""Gary the Muskrat (boss candidat du chapitre 1, fiche #16).

La mascotte des Millbrook Muskrats. Dedans : Gary, le gars des lumières, qui réclame ses salaires.
Phase 1 : mascotte (tête de mousse énorme). Phase 2 : la tête saute (mesh `Gary_MascotHead` masqué par le
jeu, `Gary_Head` visible dessous). Tout sur le squelette KayKit Rig_Medium.

    blender --background --python tools/bosses/gary.py
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import *

lib.reset()
arm = lib.load_rig()

FUR = mat("fur", "#A8782C", 0.95)
FUR_D = mat("fur_dark", "#7C5424", 0.95)
CREAM = mat("cream", "#EBCFA3", 0.9)
SHIRT = mat("shirt", "#2F6FE0", 0.85)
SHIRT_W = mat("shirt_white", "#F4F1EA", 0.85)
GOLD = mat("gold", "#F2C230", 0.6)
WHITE = mat("white", "#F7F4EC", 0.5)
BLACK = mat("black", "#1E1714", 0.5)
PINK = mat("pink", "#E58F8F", 0.8)
SKIN = mat("skin", "#F0B38A", 0.8)
CAP = mat("cap", "#2B3F8F", 0.85)
GREY = mat("grey", "#7B8494", 0.45, 0.4)
RED = mat("red", "#D2402F", 0.6)
SWEAT = mat("sweat", "#8FD0F5", 0.2)

parts = []


def add(o, bone, name, grp=None):
    bind(o, arm, bone, name)
    # groupe de visibilité : mascotte (phase 1), humain (phase 2), canon, interrupteur, sinon corps
    if grp is None:
        grp = ("mascot" if name.startswith("Gary_MascotHead") else
               "human" if name.startswith(("Gary_Head", "Gary_Moustache", "Gary_Eyes", "Gary_Cap", "Gary_Headset", "Gary_Sweat")) else
               "cannon" if name.startswith("Gary_TShirt") else "switch" if name.startswith("Gary_LightSwitch") else "body")
    o["grp"] = grp
    parts.append(o)
    return o


def tuft(name, base, tip_dir, size, material, n=3, spread=0.06):
    """Petit bouquet de poils (cônes) pour casser les silhouettes lisses."""
    objs = []
    for i in range(n):
        off = (i - (n - 1) / 2) * spread
        loc = (base[0] + off * (1 if abs(tip_dir[0]) < .5 else 0), base[1], base[2] + off * (0 if abs(tip_dir[0]) < .5 else 1))
        c = cone(f"{name}{i}", loc, size * 0.55, 0.0, size * (1.0 - 0.18 * abs(i - (n - 1) / 2)), material, seg=10)
        tilt = (i - (n - 1) / 2) * 0.35
        c.rotation_euler = (math.radians(90) * tip_dir[1] * -1 + tilt, 0, 0) if abs(tip_dir[2]) < .5 else (tilt, 0, 0)
        objs.append(c)
    return objs


# ================= corps =================
# ventre rond (bas du maillot) + torse
belly = sphere("belly", (0, -0.03, 0.76), (0.37, 0.31, 0.33), SHIRT)
add(belly, "spine", "Gary_Belly")
chest = sphere("chest", (0, 0, 1.05), (0.40, 0.29, 0.30), SHIRT)
add(chest, "chest", "Gary_Chest")
# écusson M sur le maillot
add(cyl("patch", (0, -0.285, 1.0), 0.13, 0.03, GOLD, rot=(math.pi / 2, 0, 0), seg=32), "chest", "Gary_Emblem")
add(text_mesh("M", "M", (0, -0.31, 1.0), 0.19, BLACK, rot=(math.pi / 2, 0, 0), extrude=0.02), "chest", "Gary_EmblemM")
# col du maillot (blanc) : fine bande
collar = torus("collar", (0, -0.01, 1.25), 0.17, 0.04, SHIRT_W, rot=(0, 0, 0))
collar.scale = (1.0, 0.85, 1.0)
add(collar, "chest", "Gary_Collar")
# short en fourrure
shorts = sphere("shorts", (0, 0.01, 0.47), (0.33, 0.28, 0.2), FUR_D)
add(shorts, "hips", "Gary_Shorts")
# queue plate de rat musqué
tail = sphere("tail", (0, 0.40, 0.36), (0.13, 0.34, 0.035), FUR_D, rot=(math.radians(-12), 0, 0))
add(tail, "hips", "Gary_Tail")

# ================= membres =================
for s, side in ((1, "l"), (-1, "r")):
    # jambes : cuisse + mollet fourrure
    up = cyl(f"up{side}", (0.17 * s, 0, 0.41), 0.15, 0.30, FUR, taper=0.85)
    add(up, f"upperleg.{side}", f"Gary_UpperLeg_{side}")
    lo = cyl(f"lo{side}", (0.17 * s, 0, 0.215), 0.125, 0.22, FUR_D)
    add(lo, f"lowerleg.{side}", f"Gary_LowerLeg_{side}")
    # pied-mousse énorme
    foot = sphere(f"foot{side}", (0.17 * s, -0.12, 0.11), (0.21, 0.36, 0.13), FUR_D)
    add(foot, f"foot.{side}", f"Gary_Foot_{side}")
    toes = [sphere(f"toe{side}{i}", (0.17 * s + (i - 1) * 0.105, -0.465, 0.10), (0.07, 0.075, 0.07), CREAM) for i in range(3)]
    t = join(f"toes{side}", toes, CREAM)
    add(t, f"toes.{side}", f"Gary_Toes_{side}")
    # bras en T-pose : manche de maillot, avant-bras fourrure, gros gant blanc
    sl = cyl(f"sl{side}", (0.33 * s, 0, 1.11), 0.165, 0.26, SHIRT, rot=(0, math.pi / 2, 0))
    add(sl, f"upperarm.{side}", f"Gary_Sleeve_{side}")
    fo = cyl(f"fo{side}", (0.58 * s, 0, 1.11), 0.115, 0.30, FUR, rot=(0, math.pi / 2, 0))
    add(fo, f"lowerarm.{side}", f"Gary_Forearm_{side}")
    cuff = torus(f"cuff{side}", (0.73 * s, 0, 1.11), 0.115, 0.03, SHIRT_W, rot=(0, math.pi / 2, 0))
    add(cuff, f"wrist.{side}", f"Gary_Cuff_{side}")
    glove = sphere(f"gl{side}", (0.86 * s, 0, 1.09), (0.17, 0.15, 0.15), WHITE)
    th = sphere(f"th{side}", (0.84 * s, -0.12, 1.12), (0.07, 0.08, 0.07), WHITE)
    g = join(f"glove{side}", [glove, th], WHITE)
    add(g, f"hand.{side}", f"Gary_Glove_{side}")

# ================= tête de mascotte =================
HC = (0, 0.0, 1.66)
head = sphere("mhead", HC, (0.58, 0.52, 0.50), FUR, seg=32, rings=18)
add(head, "head", "Gary_MascotHead")                       # (le jeu le masque en phase 2)
mh = []                                                       # tous les détails de la tête de mascotte
muzzle = sphere("muzzle", (0, -0.40, 1.52), (0.30, 0.21, 0.21), CREAM); mh.append(muzzle)
nose = sphere("nose", (0, -0.60, 1.62), (0.10, 0.075, 0.07), BLACK); mh.append(nose)
for s in (1, -1):
    tooth = box(f"tooth{s}", (0.05 * s, -0.575, 1.40), (0.085, 0.04, 0.13), WHITE, bevel=0.015)
    mh.append(tooth)
    # yeux : blanc + pupille + paupière lourde (Gary n'a pas dormi)
    eye = sphere(f"eye{s}", (0.215 * s, -0.40, 1.78), (0.155, 0.10, 0.16), WHITE); mh.append(eye)
    pup = sphere(f"pup{s}", (0.215 * s, -0.495, 1.76), (0.055, 0.03, 0.06), BLACK); mh.append(pup)
    lid = sphere(f"lid{s}", (0.215 * s, -0.41, 1.855), (0.165, 0.105, 0.085), FUR); mh.append(lid)
    brow = box(f"brow{s}", (0.215 * s, -0.43, 1.97), (0.19, 0.05, 0.05), FUR_D, bevel=0.02, rot=(0, math.radians(-10 * s), 0)); mh.append(brow)
    ear = sphere(f"ear{s}", (0.40 * s, 0.04, 2.0), (0.15, 0.07, 0.15), FUR, rot=(0, math.radians(20 * s), 0)); mh.append(ear)
    ein = sphere(f"ein{s}", (0.405 * s, -0.01, 2.0), (0.09, 0.04, 0.09), PINK, rot=(0, math.radians(20 * s), 0)); mh.append(ein)
    cheek = sphere(f"cheek{s}", (0.30 * s, -0.33, 1.52), (0.12, 0.08, 0.10), FUR_D); mh.append(cheek)
    for k, ang in enumerate((-14, 0, 14)):
        wh = cyl(f"wh{s}{k}", (0.36 * s, -0.47, 1.50 + (k - 1) * 0.045), 0.008, 0.30, WHITE,
                 rot=(0, math.radians(90 + ang * s), math.radians(12 * (k - 1) * s)), seg=6)
        mh.append(wh)
# houppe de mousse sur le crâne
for i, x in enumerate((-0.09, 0.0, 0.09)):
    mh.append(cone(f"crest{i}", (x, 0.0, 2.17), 0.055, 0.0, 0.16 - 0.03 * abs(i - 1), FUR_D, seg=10))
# colerette sombre en bas de la tête (l'ouverture du costume)
rim = torus("rim", (0, 0, 1.20), 0.40, 0.045, BLACK)
rim.scale = (1.0, 0.92, 1.0)
mh.append(rim)
# on regroupe par couleur pour rester à 1 matériau par mesh
by_mat = {}
for o in mh:
    by_mat.setdefault(o.data.materials[0].name, []).append(o)
for k, objs in by_mat.items():
    m = join(f"MH_{k}", objs)
    add(m, "head", f"Gary_MascotHead_{k}")

# ================= tête de Gary (révélée en phase 2) =================
GC = (0, 0, 1.47)
gh = [sphere("gskull", GC, (0.255, 0.235, 0.275), SKIN)]
gh.append(sphere("gnose", (0, -0.235, 1.43), (0.06, 0.07, 0.06), SKIN))
for s in (1, -1):
    gh.append(sphere(f"geye{s}", (0.09 * s, -0.205, 1.50), (0.045, 0.03, 0.05), WHITE))
    gh.append(sphere(f"gear{s}", (0.255 * s, 0, 1.45), (0.04, 0.05, 0.07), SKIN))
by = {}
for o in gh:
    by.setdefault(o.data.materials[0].name, []).append(o)
for k, objs in by.items():
    add(join(f"GH_{k}", objs), "head", f"Gary_Head_{k}")
# détails de Gary : moustache, cernes, casquette STAFF, casque audio, goutte de sueur
add(box("gmoust", (0, -0.235, 1.375), (0.20, 0.05, 0.05), BLACK, bevel=0.02), "head", "Gary_Moustache")
add(join("gpupils", [sphere(f"gp{s}", (0.09 * s, -0.232, 1.50), (0.02, 0.012, 0.025), BLACK) for s in (1, -1)]
         + [box(f"gbag{s}", (0.09 * s, -0.215, 1.455), (0.085, 0.02, 0.025), FUR_D, bevel=0.008) for s in (1, -1)], BLACK),
    "head", "Gary_Eyes")
add(join("gcap", [sphere("capdome", (0, 0.0, 1.60), (0.275, 0.255, 0.16), CAP),
                  box("capbill", (0, -0.30, 1.58), (0.26, 0.20, 0.04), CAP, bevel=0.015)], CAP), "head", "Gary_Cap")
add(box("gcapband", (0, -0.27, 1.64), (0.20, 0.03, 0.06), WHITE, bevel=0.01), "head", "Gary_CapLabel")
add(join("gset", [torus("hsband", (0, 0, 1.58), 0.27, 0.018, GREY, rot=(0, math.radians(90), 0)),
                  sphere("hsmuff", (0.275, 0, 1.47), (0.07, 0.09, 0.09), GREY),
                  cyl("hsmic", (0.24, -0.15, 1.40), 0.008, 0.20, GREY, rot=(math.radians(60), 0, 0), seg=8),
                  sphere("hsmicball", (0.235, -0.24, 1.37), (0.02, 0.02, 0.02), BLACK)], GREY), "head", "Gary_Headset")
add(sphere("gsweat", (-0.26, -0.15, 1.58), (0.03, 0.025, 0.05), SWEAT), "head", "Gary_Sweat")
# cou (visible quand la tête saute)
add(cyl("neck", (0, 0, 1.30), 0.10, 0.14, SKIN), "head", "Gary_Neck")

# ================= accessoires de main =================
# T-Shirt Cannon (arme gagnée) : tube gris, bandes rouges, poignée, réservoir, tee-shirt roulé qui dépasse.
# Géométrie posée AU CREUX DE LA MAIN DROITE (x = -0.86, z = 1.09) en T-pose, canon vers l'avant (-Y).
HX, HZ = -0.86, 1.09
cn = [cyl("cbarrel", (HX, -0.34, HZ), 0.105, 0.70, GREY, rot=(math.pi / 2, 0, 0)),
      cyl("cband", (HX, -0.20, HZ), 0.112, 0.08, RED, rot=(math.pi / 2, 0, 0)),
      cyl("cband2", (HX, -0.50, HZ), 0.112, 0.08, RED, rot=(math.pi / 2, 0, 0)),
      box("chandle", (HX, -0.04, HZ - 0.14), (0.07, 0.07, 0.22), BLACK, bevel=0.02),
      cyl("ctank", (HX, 0.12, HZ + 0.05), 0.085, 0.26, WHITE, rot=(math.pi / 2, 0, 0))]
cannon = join("cannon", cn, GREY)
add(cannon, "handslot.r", "Gary_TShirtCannon")
roll = cyl("shirtroll", (HX, -0.74, HZ), 0.085, 0.16, SHIRT_W, rot=(math.pi / 2, 0, 0))
add(roll, "handslot.r", "Gary_TShirtRoll")
# Interrupteur géant (phase 2) : plaque blanche + bascule, dans la main gauche
sw = join("switch", [box("swplate", (0.86, -0.02, 1.15), (0.30, 0.04, 0.46), WHITE, bevel=0.02),
                     box("swtog", (0.86, -0.07, 1.2), (0.10, 0.07, 0.20), RED, bevel=0.02)], WHITE)
add(sw, "handslot.l", "Gary_LightSwitch")

# le canon est masqué sur le mesh de repos du bras gauche, l'interrupteur aussi : le jeu choisit (visible)
# ------------------------------------------------------------------ clips signature (rotations d'os)
# axes déterminés par essai (voir tools/bosses/probe_axes.py) : X = avant/arrière, Z = tourne
a = new_action(arm, "bellyflop")
key = lambda f, b, e: key_rot(arm, b, f, e)
for f in (1, 8, 16, 26, 34, 46, 58):
    for b in ("hips", "spine", "chest", "head", "upperarm.l", "upperarm.r", "upperleg.l", "upperleg.r"):
        key(f, b, (0, 0, 0))
# 8 : accroupi, 16 : bond (bras levés), 26 : à plat ventre, 34 : tenu, 46 : se relève
key(8, "hips", (28, 0, 0)); key(8, "spine", (-24, 0, 0))
key(16, "hips", (10, 0, 0)); key(16, "spine", (14, 0, 0)); key(16, "upperarm.l", (0, 0, -150)); key(16, "upperarm.r", (0, 0, 150))
key(26, "hips", (78, 0, 0)); key(26, "spine", (8, 0, 0)); key(26, "head", (-35, 0, 0)); key(26, "upperarm.l", (0, 0, -150)); key(26, "upperarm.r", (0, 0, 150))
key(34, "hips", (84, 0, 0)); key(34, "head", (-40, 0, 0)); key(34, "upperarm.l", (0, 0, -110)); key(34, "upperarm.r", (0, 0, 110))
key(46, "hips", (30, 0, 0)); key(46, "spine", (-20, 0, 0))
key_loc(arm, "hips", 1, (0, 0, 0)); key_loc(arm, "hips", 8, (0, 0, -0.12)); key_loc(arm, "hips", 16, (0, 0, 0.55))
key_loc(arm, "hips", 26, (0, 0.18, -0.28)); key_loc(arm, "hips", 34, (0, 0.20, -0.30)); key_loc(arm, "hips", 46, (0, 0, -0.1)); key_loc(arm, "hips", 58, (0, 0, 0))
arm.animation_data.action = None

# ------------------------------------------------------------------ vérif + export + aperçus
tris = lib.check(arm)
os.makedirs(os.path.join(lib.OUT, "gary"), exist_ok=True)

if "--render" in sys.argv:       # aperçus Blender (matériaux simples, rendu toon) : avant la palette
    import render_boss
    P1_HIDE = ["Gary_LightSwitch", "Gary_Head_", "Gary_Cap", "Gary_Headset", "Gary_Moustache", "Gary_Eyes", "Gary_Sweat"]
    P2_HIDE = ["Gary_MascotHead", "Gary_TShirt"]
    render_boss.run("gary", arm, variants=[("phase1", P1_HIDE), ("phase2", P2_HIDE)], target=(0, 0, 1.0), dist=5.4,
                    clips=[("idle", .3, 25, 8), ("run", .15, 90, 5), ("throw", .5, 35, 8), ("hit", .4, 25, 8),
                           ("death", .95, 35, 20), ("bellyflop", 0.2, 75, 6), ("bellyflop", 0.43, 75, 6), ("cheer", .5, 25, 8)])
else:                            # export du GLB du jeu : texture palette + une pièce par (os, groupe)
    lib.bake_palette("gary", os.path.join(lib.OUT, "gary"))
    n = lib.merge_by_bone_group("Gary")
    tris = lib.check(arm)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(lib.OUT, "gary", "gary.blend"))
    lib.export_glb(os.path.join(lib.OUT, "gary", "gary.glb"))
    print("[gary] exporté :", tris, "triangles,", n, "pièces")
