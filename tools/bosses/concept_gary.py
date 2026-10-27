"""Concepts 3D de Gary the Muskrat (fiche #16, refonte après le retour d'Adem sur la V1).

Trois directions de silhouette (A/B/C), bâties sur le squelette KayKit Rig_Medium du jeu (mêmes 41 noms d'os ;
épaules élargies et bras allongés en mode édition, les clips du jeu restent valables car ils tournent les os), chaque
pièce attachée à un os, donc posée par de vraies rotations d'os. Puis les poses clés de la direction retenue (B).
Ce sont des CONCEPTS de blocage : rien n'est exporté vers le jeu. Images dans reports/bosses/design/gary/_frames.

    blender --background --python tools/bosses/concept_gary.py -- A        (ou B, C, keys)
"""
import bpy, math, os, sys, json, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
from lib import mat, sphere, box, cyl, cone, torus, text_mesh

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["B"]
MODE = ARGS[0]
OUTD = os.path.join(lib.REPO, "reports", "bosses", "design", "gary", "_frames")
os.makedirs(OUTD, exist_ok=True)
R = math.radians

lib.reset()
lib._mats.clear()
arm = lib.load_rig()

# ------------------------------------------------------------------ palette (albédos clairs/moyens : le grade du jeu
# pousse vers le rose et écrase les sombres ; les rampes glissent en teinte, jamais vers le noir)
FUR = mat("fur", "#B98250", .95)          # châtaigne
FUR_D = mat("fur_d", "#94603F", .95)      # ombre peinte : vers le rouge brique, pas vers le noir
FUR_L = mat("fur_l", "#DDAA70", .95)
CREAM = mat("cream", "#F2DDB4", .9)
JERSEY = mat("jersey", "#3FAE8F", .85)    # vert Muskrats
JERSEY_D = mat("jersey_d", "#2F8C7C", .85)
TRIM = mat("trim", "#F2C24E", .7)         # moutarde
TEETH = mat("teeth", "#F59B3A", .5)       # les incisives d'un rat musqué sont orange : c'est vrai
NOSE = mat("nose", "#6E4A4E", .5)
EYE = mat("eye", "#FBF6EA", .3)
PUPIL = mat("pupil", "#2B2422", .3)
ZIP = mat("zip", "#3A3533", .5)           # colliers de serrage = moustaches
TAPE = mat("tape", "#BFC3CA", .5)         # scotch argent
GAFF = mat("gaff", "#5A5966", .7)         # gaffer noir (moyen)
TAIL = mat("tail", "#857169", .8)
TAIL_L = mat("tail_l", "#A68F82", .8)
GLOVE = mat("glove", "#F6EEDC", .8)
DIRT = mat("dirt", "#C9B49A", .9)
PINK = mat("pink", "#E79A93", .8)
CARD = mat("card", "#CFA068", .95)        # carton
INK = mat("ink", "#2E2420", .8)
METAL = mat("metal", "#646A78", .45, .3)
METAL_L = mat("metal_l", "#9097A6", .4, .3)
ALU = mat("alu", "#C8CDD6", .35, .3)          # poutre claire : ne rime pas avec les gradins
TAPE_L = mat("tape_l", "#D4D8DE", .5)     # sourcils de scotch argent, lisibles à 110 px
CORD = mat("cord", "#EC8A3A", .6)         # rallonge orange
EXT = mat("ext", "#D8463A", .5)           # extincteur rouge (réservoir du canon)
PVC = mat("pvc", "#E9E6DD", .6)
MAT = mat("gymmat", "#4F86D6", .8)        # tapis de gym bleu
LENS = mat("lens", "#FFE6A0", .2)
LED_R = mat("led_r", "#FF5A4A", .2)
LED_G = mat("led_g", "#7CF08A", .2)
SKIN = mat("skin", "#EDB58C", .8)
SKIN_D = mat("skin_d", "#D99A78", .8)
CAP = mat("cap", "#4766B8", .85)
HAIR = mat("hair", "#8A5A3C", .9)
SWEAT = mat("sweat", "#9ED8F5", .2)
STUFF = mat("stuff", "#F7F1E2", .9)       # rembourrage qui sort
# héros (The Local Kid) : sweat rouge, masque de papier
H_RED = mat("h_red", "#D8473C", .85)
H_PAPER = mat("h_paper", "#F4E8CF", .9)
H_JEANS = mat("h_jeans", "#5876B0", .85)
H_SHOE = mat("h_shoe", "#F3EEE4", .7)
# gymnase (test téléphone)
WOOD = mat("wood", "#DDA66C", .8)
CANVAS = mat("canvas", "#F1E6CF", .9)
ROPE_R = mat("rope_r", "#D8473C", .6)
ROPE_W = mat("rope_w", "#F4EFE6", .6)
WALL = mat("wall", "#F3E2C4", .9)
BLEACH = mat("bleach", "#EAD3AA", .9)
BANNER = mat("banner", "#3FAE8F", .85)

EMIT = {"lens": "#FFF1C2", "led_r": "#FF5A4A", "led_g": "#7CF08A"}
BOSS = []


def add(o, bone, grp="body"):
    lib.bind(o, arm, bone)
    o["grp"] = grp
    BOSS.append(o)
    return o


def txt(name, s, loc, size, m, rot=(R(90), 0, 0), ex=.015):
    o = text_mesh(name, s, loc, size, m, rot=rot, extrude=ex)
    o["tex"] = 1      # en production : peint dans la texture, pas modélisé
    return o


# ================================================================== squelette : proportions du boss
def reshape(sh_x, sh_z, k_arm):
    """Épaules plus larges et plus hautes, bras plus longs (mêmes os, mêmes noms : les clips tournent les os)."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for s, side in ((1, "l"), (-1, "r")):
        hs = eb[f"handslot.{side}"]
        hand = eb[f"hand.{side}"]
        off_h, off_t = hs.head - hand.head, hs.tail - hand.head
        p = Vector((sh_x * s, 0, sh_z))
        for n in (f"upperarm.{side}", f"lowerarm.{side}", f"wrist.{side}", f"hand.{side}"):
            b = eb[n]
            d = (b.tail - b.head) * k_arm
            d.z = 0
            b.head = p
            b.tail = p + d
            p = b.tail
        hs.head = hand.head + off_h * k_arm
        hs.tail = hand.head + off_t * k_arm
    bpy.ops.object.mode_set(mode="OBJECT")


def J(b):
    return arm.data.bones[b].head_local.copy()


def T(b):
    return arm.data.bones[b].tail_local.copy()


# ================================================================== pièces communes
def mascot_head(C, k, style, grp="mhead"):
    """Tête de mousse de rat musqué : museau en coin (rongeur, pas ours), incisives orange, oreilles minuscules,
    moustaches en colliers de serrage, yeux de plastique, grille de ventilateur sur le crâne.
    style : grin (sourire de mascotte figé), tape (sourcils de gaffer collés en colère), wreck (tête défoncée)."""
    X, Y, Z = C
    A = lambda o: add(o, "head", grp)
    A(sphere("cran", (X, Y + .02 * k, Z), (.56 * k, .52 * k, .50 * k), FUR, seg=32, rings=18))
    A(sphere("crown", (X, Y + .12 * k, Z + .22 * k), (.42 * k, .40 * k, .30 * k), FUR_D))
    A(sphere("snout", (X, Y - .50 * k, Z - .12 * k), (.29 * k, .48 * k, .23 * k), FUR))
    A(sphere("muzzle", (X, Y - .68 * k, Z - .22 * k), (.25 * k, .32 * k, .14 * k), CREAM))
    A(sphere("nose", (X, Y - 1.00 * k, Z - .07 * k), (.12 * k, .085 * k, .085 * k), NOSE))
    A(sphere("nose_hl", (X - .03 * k, Y - 1.075 * k, Z - .04 * k), (.03 * k, .012 * k, .02 * k), EYE))
    for s in (1, -1):
        A(sphere(f"pad{s}", (X + .13 * k * s, Y - .84 * k, Z - .19 * k), (.11 * k, .10 * k, .09 * k), CREAM))
        A(sphere(f"cheek{s}", (X + .38 * k * s, Y - .20 * k, Z - .18 * k), (.19 * k, .19 * k, .18 * k), FUR))
        for j in range(3):
            A(cone(f"tuft{s}{j}", (X + .54 * k * s, Y - .14 * k + j * .1 * k, Z - .26 * k), .06 * k, 0, .18 * k, FUR,
                   rot=(0, R(120 * s), R(-10 + 10 * j)), seg=8))
        # oreilles minuscules, basses, plaquées : la silhouette ne doit pas dire « ours »
        A(sphere(f"ear{s}", (X + .47 * k * s, Y + .16 * k, Z + .14 * k), (.085 * k, .06 * k, .09 * k), FUR_D,
                 rot=(0, R(-30 * s), R(25 * s))))
        for j in range(3):   # moustaches = colliers de serrage noirs
            A(box(f"wh{s}{j}", (X + .34 * k * s, Y - .86 * k, Z - .13 * k - j * .05 * k), (.40 * k, .012 * k, .022 * k),
                  ZIP, bevel=0, rot=(0, R((6 + 9 * j) * s), R(-14 * s))))
        ex, ez = X + .23 * k * s, Z + .08 * k
        A(sphere(f"eye{s}", (ex, Y - .40 * k, ez), (.16 * k, .11 * k, .17 * k), EYE))
        if style == "grin":
            # yeux grands ouverts, pupilles minuscules : le sourire figé qui fait peur
            A(sphere(f"pup{s}", (ex - .01 * k * s, Y - .51 * k, ez + .01 * k), (.035 * k, .02 * k, .04 * k), PUPIL))
            A(box(f"brow{s}", (ex, Y - .45 * k, Z + .34 * k), (.22 * k, .07 * k, .06 * k), FUR_D, bevel=.025 * k,
                  rot=(0, R(16 * s), 0)))
        elif style == "tape2":
            px = .20 * k * s + (.03 * k if s > 0 else .02 * k)
            A(sphere(f"pup{s}", (X + px, Y - .505 * k, ez - .05 * k), (.07 * k, .03 * k, .07 * k), PUPIL))
            A(sphere(f"lid{s}", (ex, Y - .40 * k, ez + .04 * k), (.18 * k, .13 * k, .13 * k), FUR_D,
                     rot=(0, R(-18 * s), 0)))
            A(box(f"brow_old{s}", (ex, Y - .40 * k, Z + .40 * k), (.20 * k, .06 * k, .05 * k), FUR_D, bevel=.02 * k,
                  rot=(0, R(18 * s), 0)))
            A(box(f"brow_tape{s}", (ex - .02 * k * s, Y - .53 * k, Z + .22 * k), (.36 * k, .03 * k, .20 * k), TAPE_L,
                  bevel=.006, rot=(0, R(-30 * s), 0)))
        elif style == "tape":
            px = .20 * k * s + (.04 * k if s > 0 else .015 * k)
            A(sphere(f"pup{s}", (X + px, Y - .505 * k, ez - .03 * k), (.07 * k, .03 * k, .08 * k), PUPIL))
            A(sphere(f"lid{s}", (ex, Y - .41 * k, ez + .10 * k), (.175 * k, .125 * k, .10 * k), FUR_D,
                     rot=(0, R(-22 * s), 0)))
            # les sourcils d'origine (gentils, arqués) + deux bandes de gaffer collées en V par-dessus
            A(box(f"brow_old{s}", (ex, Y - .43 * k, Z + .36 * k), (.20 * k, .06 * k, .05 * k), FUR_D, bevel=.02 * k,
                  rot=(0, R(18 * s), 0)))
            A(box(f"brow_tape{s}", (ex - .01 * k * s, Y - .50 * k, Z + .24 * k), (.30 * k, .02 * k, .075 * k), GAFF,
                  bevel=0, rot=(0, R(-28 * s), 0)))
        else:   # wreck
            if s > 0:
                A(sphere(f"pup{s}", (ex, Y - .505 * k, ez), (.07 * k, .03 * k, .08 * k), PUPIL))
                A(sphere(f"lid{s}", (ex, Y - .41 * k, ez + .12 * k), (.175 * k, .125 * k, .09 * k), FUR_D,
                         rot=(0, R(-25), 0)))
            else:   # l'œil droit pend au bout d'un fil
                o = BOSS[-1]
                o.location = (ex - .05 * k, Y - .52 * k, ez - .28 * k)
                A(sphere("socket", (ex, Y - .38 * k, ez), (.12 * k, .06 * k, .13 * k), INK))
                A(cyl("thread", (ex - .02 * k, Y - .48 * k, ez - .12 * k), .006 * k, .22 * k, INK, seg=5))
                A(sphere(f"pup{s}", (ex - .05 * k, Y - .63 * k, ez - .30 * k), (.06 * k, .025 * k, .07 * k), PUPIL))
            A(box(f"brow{s}", (ex, Y - .47 * k, Z + .28 * k), (.25 * k, .08 * k, .075 * k), FUR_D, bevel=.025 * k,
                  rot=(0, R(-24 * s), 0)))
    # bouche : le filet noir par lequel Gary voit ; incisives orange (la droite ébréchée)
    if style == "grin":
        A(sphere("smile", (X, Y - .62 * k, Z - .38 * k), (.34 * k, .16 * k, .11 * k), INK))
        A(sphere("tongue", (X, Y - .70 * k, Z - .44 * k), (.16 * k, .08 * k, .05 * k), PINK))
        for s in (1, -1):
            A(sphere(f"smilecorner{s}", (X + .30 * k * s, Y - .56 * k, Z - .30 * k), (.06 * k, .05 * k, .05 * k), FUR_D))
    else:
        A(box("mouthmesh", (X, Y - .70 * k, Z - .36 * k), (.36 * k, .14 * k, .08 * k), INK, bevel=.02 * k))
    A(box("tooth_l", (X + .06 * k, Y - .86 * k, Z - .40 * k), (.105 * k, .05 * k, .19 * k), TEETH, bevel=.015 * k))
    A(box("tooth_r", (X - .06 * k, Y - .86 * k, Z - .375 * k), (.105 * k, .05 * k, .14 * k), TEETH, bevel=.015 * k,
          rot=(0, R(6), 0)))
    # crâne : grille de ventilateur, scotch argent croisé, couture centrale
    A(cyl("fan", (X + .02 * k, Y + .08 * k, Z + .50 * k), .15 * k, .06 * k, METAL_L, seg=20))
    for j in (-1, 0, 1):
        A(box(f"fanbar{j}", (X + .02 * k + j * .06 * k, Y + .08 * k, Z + .535 * k), (.018 * k, .27 * k, .02 * k), METAL,
              bevel=0))
    A(box("tape1", (X - .30 * k, Y + .02 * k, Z + .38 * k), (.30 * k, .08 * k, .015 * k), TAPE, bevel=.004,
          rot=(R(4), R(-38), R(30))))
    A(box("tape2", (X - .30 * k, Y + .02 * k, Z + .38 * k), (.30 * k, .08 * k, .015 * k), TAPE, bevel=.004,
          rot=(R(4), R(-38), R(-40))))
    seam = torus("seam", (X, Y + .02 * k, Z + .01 * k), .515 * k, .009 * k, FUR_D, rot=(0, R(90), 0))
    seam.scale = (1, 1.01, .97)
    A(seam)
    A(torus("rim", (X, Y + .02 * k, Z - .44 * k), .36 * k, .06 * k, FUR_D))
    if style == "wreck":
        A(sphere("dent", (X - .40 * k, Y - .05 * k, Z + .18 * k), (.12 * k, .2 * k, .16 * k), FUR_D))
        A(cone("stuffing", (X + .50 * k, Y + .2 * k, Z + .28 * k), .07 * k, 0, .14 * k, STUFF, rot=(0, R(60), 0), seg=8))


def human_head(C, k=1.0, grp="ghead", face="surprised"):
    """La vraie tête de Gary (phase 2) : casquette STAFF, casque audio à micro, moustache en brosse, sueur."""
    X, Y, Z = C
    A = lambda o: add(o, "head", grp)
    A(sphere("gskull", (X, Y, Z), (.25 * k, .24 * k, .28 * k), SKIN))
    A(sphere("gjaw", (X, Y - .05 * k, Z - .13 * k), (.21 * k, .19 * k, .14 * k), SKIN))
    A(sphere("gnose", (X, Y - .25 * k, Z - .02 * k), (.065 * k, .07 * k, .075 * k), SKIN_D))
    A(box("gmoust", (X, Y - .235 * k, Z - .10 * k), (.20 * k, .06 * k, .055 * k), HAIR, bevel=.02 * k))
    op = .07 if face == "surprised" else .03
    A(sphere("gmouth", (X, Y - .21 * k, Z - .17 * k), (.06 * k, .03 * k, op * k), INK))
    for s in (1, -1):
        A(sphere(f"geye{s}", (X + .095 * k * s, Y - .205 * k, Z + .05 * k), (.06 * k, .03 * k, .07 * k), EYE))
        A(sphere(f"gpup{s}", (X + .095 * k * s, Y - .232 * k, Z + .045 * k), (.025 * k, .012 * k, .03 * k), PUPIL))
        rot = R(-14 * s) if face == "angry" else R(10 * s)
        A(box(f"gbrow{s}", (X + .10 * k * s, Y - .215 * k, Z + .15 * k), (.11 * k, .03 * k, .03 * k), HAIR, bevel=.01 * k,
              rot=(0, rot, 0)))
        A(sphere(f"gear{s}", (X + .25 * k * s, Y, Z - .01 * k), (.04 * k, .06 * k, .075 * k), SKIN))
        A(sphere(f"gsweat{s}", (X + .21 * k * s, Y - .14 * k, Z + .12 * k), (.025 * k, .02 * k, .045 * k), SWEAT))
    A(sphere("gcap", (X, Y + .01 * k, Z + .14 * k), (.27 * k, .26 * k, .16 * k), CAP))
    A(box("gbill", (X, Y - .30 * k, Z + .14 * k), (.27 * k, .22 * k, .035 * k), CAP, bevel=.015 * k, rot=(R(-8), 0, 0)))
    A(box("gstaff", (X, Y - .245 * k, Z + .21 * k), (.17 * k, .02 * k, .06 * k), EYE, bevel=.005))
    A(torus("gband", (X, Y, Z + .06 * k), .275 * k, .02 * k, METAL, rot=(0, R(90), 0)))
    A(sphere("gmuff", (X + .28 * k, Y, Z - .02 * k), (.07 * k, .09 * k, .10 * k), METAL))
    A(cyl("gmic", (X + .20 * k, Y - .17 * k, Z - .10 * k), .01 * k, .24 * k, METAL, rot=(R(70), 0, R(-35)), seg=6))
    A(sphere("gmicb", (X + .10 * k, Y - .26 * k, Z - .13 * k), (.025 * k,) * 3, INK))
    for j in range(4):
        A(cone(f"ghair{j}", (X + (-.2 + j * .13) * k, Y + .14 * k, Z + .05 * k), .05 * k, 0, .12 * k, HAIR,
               rot=(R(60), R(-30 + 20 * j), 0), seg=6))
    # cordon STAFF qui pend du col
    A(torus("glany", (X, Y - .05 * k, Z - .36 * k), .16 * k, .012 * k, CAP, rot=(R(70), 0, 0)))


def arms(r_up, r_lo, sleeve=None, taper=1.15):
    for s, side in ((1, "l"), (-1, "r")):
        S, E, W = J(f"upperarm.{side}"), J(f"lowerarm.{side}"), J(f"wrist.{side}")
        add(sphere(f"delt{s}", S + Vector((.06 * s, 0, .03)), (r_up * 1.5,) * 3, sleeve or FUR), f"upperarm.{side}")
        if sleeve:
            add(torus(f"sleevehem{s}", S + Vector((.30 * s, 0, 0)), r_up * 1.12, .04, TRIM, rot=(0, R(90), 0)),
                f"upperarm.{side}")
        add(cyl(f"uarm{s}", (S + E) / 2, r_up, (E - S).length, FUR, rot=(0, R(90 * s), 0)), f"upperarm.{side}")
        add(sphere(f"elbow{s}", E, (r_up * .98,) * 3, FUR), f"lowerarm.{side}")
        add(cyl(f"farm{s}", (E + W) / 2, r_lo, (W - E).length + .04, FUR, rot=(0, R(90 * s), 0), taper=taper),
            f"lowerarm.{side}")
        add(sphere(f"fpatch{s}", (E + W) / 2 + Vector((0, -r_lo * .8, r_lo * .4)), (r_lo * .5, r_lo * .3, r_lo * .4),
                   FUR_L), f"lowerarm.{side}")


def glove(s, g):
    """Gant de mousse à 4 doigts (main de rongeur), salissures au bout des doigts. s=+1 gauche, -1 droit."""
    side = "l" if s > 0 else "r"
    H = J(f"hand.{side}")
    A = lambda o: add(o, f"hand.{side}")
    c = H + Vector((.09 * g * s, 0, -.01))
    A(sphere(f"palm{s}", c, (.17 * g, .145 * g, .17 * g), GLOVE))
    for j, dy in enumerate((-.09, 0, .09)):
        A(sphere(f"fng{s}{j}", c + Vector((.17 * g * s, dy * g, -.03 * g)), (.12 * g, .056 * g, .066 * g), GLOVE))
        A(sphere(f"fdirt{s}{j}", c + Vector((.26 * g * s, dy * g, -.04 * g)), (.04 * g, .05 * g, .05 * g), DIRT))
    A(sphere(f"thumb{s}", c + Vector((.02 * s, -.15 * g, .03)), (.06 * g, .10 * g, .06 * g), GLOVE))
    add(torus(f"cuff{s}", J(f"wrist.{side}"), .15 * g, .05 * g, TRIM, rot=(0, R(90), 0)), f"wrist.{side}")


def foot(s, f):
    """Pied palmé de mousse (les pattes arrière du rat musqué sont frangées) ; le talon des baskets de Gary dépasse."""
    side = "l" if s > 0 else "r"
    add(sphere(f"foot{s}", (.18 * s, -.12, .10), (.22 * f, .36 * f, .11 * f), FUR_D), f"foot.{side}")
    add(box(f"heel{s}", (.18 * s, .17 * f, .07), (.16, .08, .12), H_SHOE, bevel=.03), f"foot.{side}")
    for j in range(5):
        x = .18 * s + (j - 2) * .085 * f
        add(sphere(f"toe{s}{j}", (x, -.44 * f, .07), (.06 * f, .09 * f, .06 * f), FUR), f"toes.{side}")
        add(cone(f"claw{s}{j}", (x, -.53 * f, .06), .03 * f, 0, .08 * f, CREAM, rot=(R(90), 0, 0), seg=6), f"toes.{side}")
    add(sphere(f"web{s}", (.18 * s, -.40 * f, .05), (.22 * f, .06 * f, .025 * f), PINK), f"toes.{side}")


def legs(r_up, r_lo, patch=True):
    for s, side in ((1, "l"), (-1, "r")):
        add(cyl(f"thigh{s}", (.18 * s, 0, .41), r_up, .30, FUR, taper=.85), f"upperleg.{side}")
        add(sphere(f"knee{s}", (.18 * s, -.01, .29), (r_lo * 1.05,) * 3, FUR), f"lowerleg.{side}")
        add(cyl(f"shin{s}", (.18 * s, .01, .19), r_lo, .22, FUR), f"lowerleg.{side}")
        add(torus(f"sock{s}", (.18 * s, .01, .11), r_lo * .95, .04, TRIM), f"lowerleg.{side}")
    if patch:   # rapiéçage au genou gauche (carré de jersey + points)
        add(box("kpatch", (.18, -r_lo - .02, .28), (.16, .03, .14), JERSEY_D, bevel=.01, rot=(0, R(8), 0)), "lowerleg.l")
        for j in range(4):
            add(box(f"kst{j}", (.11 + j * .045, -r_lo - .045, .35), (.012, .01, .04), INK, bevel=0), "lowerleg.l")


def tail(base, n=7, w=.085, h=.28, side=1, up=.7):
    """Queue de rat musqué : aplatie sur les côtés (un gouvernail), écailles en bandes, réparée au scotch.
    Chaîne de n segments (en jeu : os tail_01..tail_06 en ressort). Elle balaie vers un côté et relève la pointe
    pour se lire en silhouette, de face comme de dos."""
    x0, y0, z0 = base
    pts = []
    for i in range(n):
        t = i / (n - 1)
        pts.append(Vector((x0 + side * 1.15 * t ** 1.5, y0 + .95 * math.sin(t * 1.35), z0 - .30 * t + up * t ** 2.5)))
    for i, p in enumerate(pts):
        f = 1 - .08 * i
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        yaw = math.atan2(-d.x, d.y)
        pitch = math.atan2(d.z, math.hypot(d.x, d.y))
        m = TAIL if i % 2 == 0 else TAIL_L
        add(sphere(f"tail{i}", p, (w * f, .25, h * f), m, rot=(pitch, 0, yaw)), "hips")
        if i == 3:
            o = torus(f"ttape{i}", p, 1, .25, TAPE, rot=(pitch + R(90), 0, yaw))
            o.scale = (w * f * 1.1, h * f * 1.02, .14)
            add(o, "hips")


def jersey_text(z_num, y_front, size, wordmark_z=None, wsize=.13, wy=None):
    add(txt("num", "00", (0, y_front, z_num), size, EYE, ex=.02), "spine")
    if wordmark_z:
        add(txt("word", "MUSKRATS", (0, wy if wy is not None else y_front, wordmark_z), wsize, TRIM), "chest")


def back_sign(loc, bone, w=.66, h=.42):
    x, y, z = loc
    add(box("sign", (x, y, z), (w, .025, h), CARD, bevel=.008), bone)
    add(txt("sign_t1", "UNPAID", (x, y + .02, z + .07), .16, INK, rot=(R(90), 0, R(180)), ex=.006), bone)
    add(txt("sign_t2", "SINCE MARCH", (x, y + .02, z - .1), .09, INK, rot=(R(90), 0, R(180)), ex=.006), bone)
    for dx in (-1, 1):
        add(box(f"stape{dx}", (x + dx * w * .45, y + .02, z + h * .45), (.16, .01, .05), TAPE, bevel=0,
                rot=(0, R(35 * dx), 0)), bone)


def zipper(y, z0, z1, bone):
    add(box("zip", (0, y, (z0 + z1) / 2), (.05, .02, z1 - z0), METAL_L, bevel=.005), bone)
    add(box("zippull", (.03, y + .02, z0 + .05), (.04, .015, .09), METAL, bevel=.005), bone)


def tshirt_cannon(big=1.0):
    """T-Shirt Cannon : tube PVC + extincteur rouge comme réservoir, scotchés à l'avant-bras droit, le canon sort du
    poing. Un tee-shirt roulé dépasse de la bouche. (Arme gagnée : même objet, à la taille du héros.)"""
    s = -1
    H, E, W = J("hand.r"), J("lowerarm.r"), J("wrist.r")
    L = 1.05 * big
    cx = H.x + s * (L / 2 - .15)
    A = lambda o: add(o, "hand.r")
    A(cyl("barrel", (cx, -.02, H.z + .16), .15 * big, L, PVC, rot=(0, R(90), 0), seg=20))
    A(cyl("muzzle", (cx + s * L / 2, -.02, H.z + .16), .18 * big, .12, PVC, rot=(0, R(90), 0), seg=20))
    A(cyl("shirt", (cx + s * (L / 2 + .03), -.02, H.z + .16), .13 * big, .12, JERSEY, rot=(0, R(90), 0), seg=16))
    A(cyl("shirtstripe", (cx + s * (L / 2 + .04), -.02, H.z + .16), .135 * big, .03, EYE, rot=(0, R(90), 0), seg=16))
    for j in (-.3, .05, .32):
        A(cyl(f"cband{j}", (cx + s * j * L, -.02, H.z + .16), .16 * big, .07, GAFF, rot=(0, R(90), 0), seg=20))
    mid = (E + W) / 2
    add(cyl("tank", mid + Vector((0, -.02, -.26)), .12 * big, .6, ALU, rot=(0, R(90), 0), seg=16), "lowerarm.r")
    add(sphere("tankcap", mid + Vector((s * .33, -.02, -.26)), (.07, .07, .07), METAL), "lowerarm.r")
    add(box("gauge", mid + Vector((0, -.15, -.24)), (.09, .03, .09), EYE, bevel=.01), "lowerarm.r")
    add(cyl("hose", W + Vector((0, -.02, -.12)), .03, .3, INK, seg=6), "lowerarm.r")
    for j in (-.12, .12):
        add(cyl(f"strap{j}", mid + Vector((j, 0, -.12)), .2, .06, GAFF, rot=(0, R(90), 0), seg=14), "lowerarm.r")


def hero(loc, rotz=0.0, name="_hero"):
    """The Local Kid (doublure de blocage à l'échelle du jeu : 2,15 de haut, proportions KayKit)."""
    objs = []
    o = lambda x: objs.append(x)
    for s in (1, -1):
        o(cyl(f"h_leg{s}", (.15 * s, 0, .30), .12, .46, H_JEANS))
        o(sphere(f"h_shoe{s}", (.15 * s, -.07, .08), (.14, .21, .09), H_SHOE))
        o(cyl(f"h_arm{s}", (.42 * s, 0, .92), .1, .5, H_RED, rot=(0, R(-14 * s), 0)))
        o(sphere(f"h_hand{s}", (.48 * s, -.02, .63), (.11, .11, .11), H_PAPER))
    o(sphere("h_body", (0, 0, .86), (.37, .29, .45), H_RED))
    o(box("h_pocket", (0, -.27, .72), (.36, .05, .16), H_RED, bevel=.03))
    o(sphere("h_hood", (0, .07, 1.62), (.54, .48, .53), H_RED))
    o(sphere("h_mask", (0, -.04, 1.62), (.49, .45, .48), H_PAPER))
    for s in (1, -1):
        o(sphere(f"h_eyehole{s}", (.17 * s, -.47, 1.66), (.10, .04, .065), INK))
    o(cone("h_star", (0, -.46, 1.88), .12, 0, .04, H_RED, rot=(R(90), 0, 0), seg=5))
    o(box("h_mouth", (0, -.47, 1.43), (.14, .03, .04), INK, bevel=.01))
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for x in objs:
        x.parent = e
        x.name = "_h_" + x.name
    e.location = loc
    e.rotation_euler = (0, 0, rotz)
    return e, objs


# ================================================================== les 3 directions
def build_A():
    """A · LA POIRE XXL : le costume est trop grand (racheté d'occasion à un lycée plus riche) et Gary l'a rembourré.
    Forme : poire, la masse est en bas. Menace = un sumo qui avance ; rire = le sourire de mascotte figé."""
    reshape(.50, 1.22, 1.25)
    add(sphere("belly", (0, -.08, .80), (.98, .82, .70), JERSEY, seg=32, rings=18), "spine")
    add(sphere("chest", (0, .02, 1.22), (.70, .56, .40), JERSEY, seg=28, rings=14), "chest")
    add(sphere("shorts", (0, .02, .48), (.70, .58, .30), FUR_D), "hips")
    o = torus("hem", (0, -.04, .40), .80, .05, TRIM)
    o.scale = (1, .82, 1)
    add(o, "hips")
    add(sphere("dent1", (.80, -.40, .70), (.24, .12, .28), JERSEY_D, rot=(0, 0, R(-45))), "spine")
    add(sphere("dent2", (-.70, -.50, .98), (.16, .09, .18), JERSEY_D, rot=(0, 0, R(35))), "spine")
    add(box("safetypin", (.40, -.83, 1.0), (.12, .015, .025), METAL_L, bevel=0), "spine")
    jersey_text(.78, -.92, .55, 1.28, .14, wy=-.56)
    legs(.22, .19)
    arms(.18, .20, sleeve=JERSEY)
    for s in (1, -1):
        glove(s, 1.45)
        foot(s, 1.3)
    mascot_head((0, -.04, 1.94), .92, "grin")
    tail((0, .70, .40), side=1)
    zipper(.80, .50, 1.40, "spine")
    back_sign((0, .84, .95), "spine")
    add(box("label", (0, .55, 1.55), (.09, .02, .12), EYE, bevel=.005), "chest")
    tshirt_cannon(1.1)


def tube(name, a, b, r, m, bone, grp="rig", seg=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cyl(name, (a + b) / 2, r, d.length, m, seg=seg)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return add(o, bone, grp)


def build_B():
    """B · LE GRIL (v2, après la critique DA) : Gary a boulonné le matériel de lumière de Nigel sur le costume.
    Une poutre d'alu en V au-dessus de la tête (des cornes), deux projecteurs PAR à hauteur des yeux, juste à
    l'extérieur (une deuxième paire d'yeux), des tapis de gym bleus en épaulettes plus hauts que les yeux, une
    pancarte de grève « UNPAID SINCE MARCH » pendue devant le ventre. Forme : triangle inversé dur.
    L'alerte au sol EST un rond de projecteur : la blague de Nigel (« GARY, THE LIGHTS! ») devient la mécanique."""
    reshape(.70, 1.30, 1.5)
    add(sphere("belly", (0, -.04, .78), (.55, .48, .46), JERSEY, seg=28, rings=16), "spine")
    add(sphere("chest", (0, .04, 1.20), (1.02, .62, .50), JERSEY, seg=32, rings=16), "chest")
    for s in (1, -1):
        add(sphere(f"trap{s}", (.44 * s, .12, 1.52), (.40, .34, .26), JERSEY), "chest")
        # épaulettes en tapis de gym bleus (repris de C), plus hautes que la ligne des yeux
        for j, (dz, w, d) in enumerate(((.0, .62, .66), (.13, .50, .54))):
            add(box(f"mat{s}{j}", (.66 * s, .06, 1.70 + dz), (w, d, .15), MAT, bevel=.06, rot=(0, R(-20 * s), 0)), "chest")
        add(box(f"matstrap{s}", (.66 * s, .06, 1.76), (.08, .70, .32), GAFF, bevel=.01, rot=(0, R(-20 * s), 0)), "chest")
    add(sphere("shorts", (0, .02, .52), (.48, .44, .28), FUR_D), "hips")
    o = torus("hem", (0, -.02, .50), .52, .045, TRIM)
    o.scale = (1, .9, 1)
    add(o, "spine")
    legs(.25, .22)
    arms(.24, .26, sleeve=JERSEY)
    glove(1, 2.25)       # le poing gauche, énorme, qui pend jusqu'au genou
    glove(-1, 1.6)
    for s in (1, -1):
        foot(s, 1.35)
    mascot_head((0, -.30, 1.54), .70, "tape2")
    add(cyl("follow", (0, -.30, 1.96), .06, .16, METAL, rot=(R(70), 0, 0)), "head", "mhead")
    add(cyl("follow_EMIT", (0, -.38, 1.93), .05, .02, LENS, rot=(R(70), 0, 0)), "head", "mhead")
    # poutre d'alu claire en V au-dessus de la tête (deux demi-poutres triangulées)
    top = Vector((0, .30, 2.18))
    for s in (1, -1):
        end = Vector((.86 * s, .02, 1.78))
        for k, off in enumerate((Vector((0, 0, 0)), Vector((0, .16, 0)), Vector((0, .08, .13)))):
            tube(f"truss{s}{k}", top + off, end + off, .045, ALU, "chest")
        for j in range(5):
            t0, t1 = j / 5, (j + 1) / 5
            a = top.lerp(end, t0) + (Vector((0, 0, 0)) if j % 2 else Vector((0, .16, 0)))
            b = top.lerp(end, t1) + Vector((0, .08, .13))
            tube(f"diag{s}{j}", a, b, .02, ALU, "chest", seg=5)
        add(box(f"yoke{s}", (.42 * s, .22, 1.70), (.14, .12, .40), GAFF, bevel=.03), "chest", "rig")
        # PAR à hauteur des yeux, juste à l'extérieur de la tête
        x, y, z = .86 * s, -.20, 1.58
        add(cyl(f"par{s}", (x, y, z), .21, .46, METAL, rot=(R(100), 0, R(-6 * s)), seg=18), "chest", "rig")
        add(cyl(f"parlens{s}_EMIT", (x + .02 * s, y - .235, z - .04), .18, .03, LENS, rot=(R(100), 0, R(-6 * s)), seg=18),
            "chest", "rig")
        add(cyl(f"parhalo{s}_HALO", (x + .02 * s, y - .27, z - .05), .30, .01, LENS, rot=(R(100), 0, R(-6 * s)), seg=24),
            "chest", "rig")
        add(torus(f"parclamp{s}", (x, y + .10, z + .02), .12, .03, GAFF, rot=(0, R(90), 0)), "chest", "rig")
        for b in range(2):   # volets coupe-flux
            add(box(f"door{s}{b}", (x, y - .30, z + .20 - b * .44), (.42, .02, .14), METAL, bevel=0,
                    rot=(R(100 - 45 + b * 90), 0, 0)), "chest", "rig")
        add(cyl(f"safety{s}", (x, y + .05, z + .22), .012, .32, ALU, rot=(R(-20), 0, 0), seg=5), "chest", "rig")
    # rallonge orange : bobine sur l'épaule, câble qui descend dans le dos (l'orange est réservé à son attaque)
    tube("cordback", (.62, .50, 1.66), (.50, .44, .62), .04, CORD, "chest", "body", seg=6)
    add(torus("coil1", (.80, .05, 1.36), .17, .045, CORD, rot=(0, R(60), 0)), "upperarm.l")
    add(torus("coil2", (.83, .05, 1.36), .14, .045, CORD, rot=(0, R(70), 0)), "upperarm.l")
    # pancarte de grève devant le ventre, pendue au cou par deux ficelles (la blague se voit de face)
    add(box("picket", (0, -.74, .84), (1.0, .03, .50), CARD, bevel=.01, rot=(R(-4), 0, 0)), "spine")
    add(txt("picket_t1", "UNPAID", (0, -.765, .93), .24, INK, rot=(R(86), 0, 0), ex=.006), "spine")
    add(txt("picket_t2", "SINCE MARCH", (0, -.76, .74), .13, INK, rot=(R(86), 0, 0), ex=.006), "spine")
    for s in (1, -1):
        tube(f"string{s}", (.44 * s, -.73, 1.07), (.22 * s, -.44, 1.60), .014, INK, "chest", "body", seg=5)
        add(box(f"ptape{s}", (.44 * s, -.76, 1.06), (.14, .01, .05), TAPE, bevel=0, rot=(0, R(30 * s), 0)), "spine")
    # ceinture : gradateur à LED, rouleaux de gaffer, mousqueton de clés
    o = torus("belt", (0, -.01, .60), .56, .055, GAFF)
    o.scale = (1, .9, 1)
    add(o, "spine")
    # bloc gradateur sur la hanche gauche (4 boutons, LED)
    add(box("dimmer", (.44, -.36, .56), (.30, .14, .20), METAL, bevel=.02, rot=(0, 0, R(-35))), "spine")
    for j in range(3):
        add(cyl(f"knob{j}", (.36 + j * .07, -.46 + j * .05, .60), .024, .04, INK, rot=(R(90), 0, R(-35)), seg=8), "spine")
    add(sphere("led_r_EMIT", (.50, -.40, .52), (.026,) * 3, LED_R), "spine")
    add(sphere("led_g_EMIT", (.45, -.44, .52), (.026,) * 3, LED_G), "spine")
    add(torus("gtape1", (.55, -.10, .50), .09, .04, GAFF, rot=(R(90), 0, R(60))), "spine")
    add(torus("gtape2", (.55, .05, .48), .08, .035, TAPE, rot=(R(90), 0, R(75))), "spine")
    add(torus("carab", (-.48, -.26, .50), .055, .013, METAL_L, rot=(R(90), 0, 0)), "spine")
    for j in range(3):
        add(box(f"key{j}", (-.48 + (j - 1) * .03, -.28, .40), (.02, .006, .09), METAL_L, bevel=0,
                rot=(0, R(-20 + 20 * j), 0)), "spine")
    # dos : « PAY ME, NIGEL » + 00, étiquette de lavage
    x, y, z = 0, .68, 1.20
    add(box("sign", (x, y, z), (.70, .025, .40), CARD, bevel=.008), "chest")
    add(txt("sign_t1", "PAY ME,", (x, y + .02, z + .07), .14, INK, rot=(R(90), 0, R(180)), ex=.006), "chest")
    add(txt("sign_t2", "NIGEL", (x, y + .02, z - .09), .14, INK, rot=(R(90), 0, R(180)), ex=.006), "chest")
    add(txt("num", "00", (0, .56, .80), .34, EYE, rot=(R(90), 0, R(180)), ex=.02), "spine")
    add(box("label", (0, .50, 1.60), (.09, .02, .12), EYE, bevel=.005), "chest")
    add(sphere("dent1", (.52, -.34, .76), (.15, .08, .19), JERSEY_D, rot=(0, 0, R(-40))), "spine")
    tail((0, .55, .42), side=1)
    tshirt_cannon(1.15)


def build_C():
    """C · LE TAS DE TAPIS : Gary a bourré le costume de tapis de gym bleus pour encaisser. Bossu, il marche sur les
    poings, deux mains de mousse géantes « #1 » qui te montrent du doigt. Forme : horizontale, gorille."""
    reshape(.60, 1.24, 1.65)
    add(sphere("belly", (0, -.04, .80), (.52, .46, .44), JERSEY, seg=28, rings=16), "spine")
    add(sphere("chest", (0, .08, 1.14), (.84, .62, .48), JERSEY, seg=32, rings=16), "chest")
    add(sphere("hump", (0, .34, 1.36), (.60, .44, .34), FUR_D), "chest")
    add(sphere("shorts", (0, .02, .52), (.48, .44, .28), FUR_D), "hips")
    jersey_text(.80, -.50, .34, 1.20, .13, wy=-.56)
    legs(.24, .21)
    arms(.25, .28, taper=1.2)
    for s in (1, -1):
        side = "l" if s > 0 else "r"
        S = J(f"upperarm.{side}")
        for j, (dz, w, d) in enumerate(((.24, .62, .70), (.40, .52, .60))):
            add(box(f"mat{s}{j}", S + Vector((.05 * s, .04, dz)), (w, d, .17), MAT, bevel=.06, rot=(0, R(-22 * s), 0)),
                f"upperarm.{side}")
        add(box(f"strap{s}", S + Vector((.05 * s, .04, .30)), (.08, .74, .34), GAFF, bevel=.01, rot=(0, R(-22 * s), 0)),
            f"upperarm.{side}")
        if s > 0:
            add(txt("matlabel", "PE DEPT", S + Vector((.06 * s, -.32, .25)), .08, EYE, ex=.005), f"upperarm.{side}")
        # mains de mousse #1 : le poing pend, l'index montre le joueur (-Y)
        H = J(f"hand.{side}")
        c = H + Vector((.18 * s, 0, 0))
        hb = f"hand.{side}"
        # main de mousse : l'index prolonge le bras (il montre là où le bras pointe), pouce levé, « #1 » devant
        add(box(f"ff{s}", c, (.46, .52, .50), TRIM, bevel=.14), hb)
        add(box(f"ffidx{s}", c + Vector((.46 * s, 0, .10)), (.78, .20, .20), TRIM, bevel=.08), hb)
        add(box(f"ffthumb{s}", c + Vector((.02 * s, -.12, .34)), (.16, .18, .26), TRIM, bevel=.07), hb)
        add(txt(f"ff1{s}", "#1", c + Vector((0, -.27, -.04)), .30, JERSEY, ex=.015), hb)
        add(torus(f"cuff{s}", J(f"wrist.{side}"), .24, .06, TRIM, rot=(0, R(90), 0)), f"wrist.{side}")
        foot(s, 1.35)
    mascot_head((0, -.26, 1.50), .9, "wreck")
    tail((0, .62, .45), side=-1, up=1.4)
    back_sign((0, .74, 1.18), "chest", w=.6, h=.38)
    add(box("label", (0, .55, 1.50), (.09, .02, .12), EYE, bevel=.005), "chest")
    # le canon à t-shirts est monté sur la bosse (canon d'épaule)
    add(cyl("shoulder_cannon", (-.40, .30, 1.82), .15, 1.1, PVC, rot=(R(72), 0, 0), seg=18), "chest")
    add(cyl("sc_tank", (-.10, .52, 1.62), .12, .5, EXT, rot=(R(72), 0, 0), seg=14), "chest")
    add(cyl("sc_shirt", (-.40, -.20, 1.98), .13, .12, JERSEY, rot=(R(72), 0, 0), seg=14), "chest")
    for j in (-.2, .2):
        add(cyl(f"sc_band{j}", (-.40, .30 + j * .9, 1.82 + j * .3), .17, .06, GAFF, rot=(R(72), 0, 0), seg=14), "chest")


# ================================================================== pose (rotations en espace armature)
def rotw(bone, axis, deg):
    pb = arm.pose.bones[bone]
    M = pb.matrix.copy()
    h = M.translation.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(R(deg), 4, axis) @ Matrix.Translation(-h) @ M
    bpy.context.view_layer.update()


def movew(bone, v):
    pb = arm.pose.bones[bone]
    pb.matrix = Matrix.Translation(Vector(v)) @ pb.matrix
    bpy.context.view_layer.update()


def rest():
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()


def pose(steps):
    rest()
    for st in steps:
        if st[0] == "move":
            movew(st[1], st[2])
        else:
            rotw(*st)


def boss_meshes():
    return [o for o in BOSS if not o.hide_render]


def ground():
    arm.location.z = 0
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    zmin = 1e9
    for o in boss_meshes():
        if o.parent != arm:
            continue
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        for v in me.vertices:
            zmin = min(zmin, (eo.matrix_world @ v.co).z)
        eo.to_mesh_clear()
    arm.location.z -= zmin
    bpy.context.view_layer.update()


def stats():
    deps = bpy.context.evaluated_depsgraph_get()
    t, ttex, zmax, xs = 0, 0, 0, []
    for o in boss_meshes():
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        if o.get("tex"):
            ttex += n
        else:
            t += n
        for v in me.vertices:
            w = eo.matrix_world @ v.co
            zmax = max(zmax, w.z)
            xs.append(w.x)
        eo.to_mesh_clear()
    return t, ttex, zmax, max(xs) - min(xs)


POSES = {
    # A : le sumo qui avance, ventre en avant, gant gauche ouvert vers toi, canon calé sur la hanche
    "A": [("upperleg.l", "Y", -14), ("upperleg.r", "Y", 14), ("upperleg.l", "X", -16), ("upperleg.r", "X", 4),
          ("lowerleg.l", "X", 26), ("lowerleg.r", "X", 10),
          ("spine", "X", -6), ("chest", "X", 8), ("chest", "Z", -10), ("head", "X", 12), ("head", "Z", 8),
          ("upperarm.l", "Y", 40), ("upperarm.l", "Z", -45), ("lowerarm.l", "Z", -40),
          ("upperarm.r", "Y", -45), ("upperarm.r", "Z", 50), ("lowerarm.r", "Z", 25)],
    # B : la garde du lourd, épaules en avant, canon braqué, poing gauche qui pend jusqu'au genou
    "B": [("upperleg.l", "Y", -14), ("upperleg.r", "Y", 14), ("upperleg.l", "X", -14), ("lowerleg.l", "X", 24),
          ("upperleg.r", "X", 4), ("lowerleg.r", "X", 12),
          ("spine", "X", 8), ("chest", "X", 6), ("chest", "Z", 12), ("head", "X", 10), ("head", "Z", -8),
          ("upperarm.l", "Y", 68), ("upperarm.l", "Z", -14), ("lowerarm.l", "Z", -30), ("lowerarm.l", "Y", 10),
          ("upperarm.r", "Y", -62), ("upperarm.r", "Z", 18), ("lowerarm.r", "Z", 28)],
    # C : le gorille, appuyé sur une main de mousse, l'autre index braqué sur toi
    "C": [("upperleg.l", "Y", -18), ("upperleg.r", "Y", 18), ("upperleg.l", "X", -34), ("upperleg.r", "X", -34),
          ("lowerleg.l", "X", 50), ("lowerleg.r", "X", 50),
          ("spine", "X", 30), ("chest", "X", 14), ("head", "X", -38),
          ("upperarm.l", "Y", 62), ("upperarm.l", "Z", -42), ("lowerarm.l", "Z", -10),
          ("upperarm.r", "Z", 82), ("upperarm.r", "Y", 8), ("lowerarm.r", "Y", 6)],
}
SCALE = {"A": 2.0, "B": 2.05, "C": 2.1}


# ================================================================== scène et rendus
def gym_props():
    """Gymnase de Millbrook sommaire pour le test téléphone : parquet, ring 16 m, cordes, gradins, 14 fans en carton."""
    P = [box("_g_floor", (0, 6, -.06), (60, 60, .1), WOOD, bevel=0),
         box("_g_ring", (0, 3.5, -.02), (16, 16, .06), CANVAS, bevel=0)]
    for x in (-8, 8):
        for y in (-4.5, 11.5):
            P.append(cyl(f"_g_post{x}{y}", (x, y, .8), .12, 1.6, METAL_L, seg=10))
    for h, m in ((.6, ROPE_R), (1.0, ROPE_W), (1.4, ROPE_R)):
        for (a, b) in (((-8, -4.5), (-8, 11.5)), ((8, -4.5), (8, 11.5)), ((-8, 11.5), (8, 11.5))):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            rot = (R(90), 0, 0) if a[0] == b[0] else (0, R(90), 0)
            P.append(cyl(f"_g_rope{h}{mx}{my}", (mx, my, h), .04, L, m, rot=rot, seg=6))
    for i in range(5):
        P.append(box(f"_g_bl{i}", (0, 17 + i * .9, .35 + i * .45), (30, .9, .7 + i * .9), BLEACH, bevel=0))
    P.append(box("_g_wall", (0, 22, 5), (60, .3, 10), WALL, bevel=0))
    P.append(box("_g_banner", (0, 21.8, 8.2), (16, .1, 1.6), BANNER, bevel=0))
    P.append(text_mesh("_g_bt", "HOME OF THE MILLBROOK MUSKRATS", (0, 21.7, 8.2), .85, EYE, rot=(R(90), 0, 0)))
    rnd = random.Random(4)
    for i in range(14):
        x = rnd.uniform(-12, 12)
        row = rnd.randint(0, 3)
        c = [H_RED, JERSEY, TRIM, CAP, CREAM][i % 5]
        P.append(box(f"_g_fan{i}", (x, 17.2 + row * .9, 1.55 + row * .45), (.7, .05, 1.1), c, bevel=.02))
        P.append(sphere(f"_g_fanh{i}", (x, 17.2 + row * .9, 2.35 + row * .45), (.3, .05, .3), SKIN))
    return P


def emissive_fix(strength=1.6):
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and "_EMIT" in o.name:
            src = o.data.materials[0].name.replace("_toon", "").split(".")[0]
            col = EMIT.get(src, "#FFF1C2")
            m = bpy.data.materials.new("emit_" + o.name)
            m.use_nodes = True
            nt = m.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            e = nt.nodes.new("ShaderNodeEmission")
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            e.inputs["Color"].default_value = (*lib.hex_to_lin(col), 1)
            e.inputs["Strength"].default_value = strength
            nt.links.new(e.outputs["Emission"], out.inputs["Surface"])
            o.data.materials[0] = m


def toon_contrast():
    """Rampe toon un peu plus contrastée que l'aperçu par défaut (plus de forme lisible)."""
    for m in bpy.data.materials:
        if m.name.endswith("_toon") and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "VALTORGB":
                    els = n.color_ramp.elements
                    els[1].position, els[2].position = .42, .70


def set_bg(rgb):
    bg = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"][0]
    bg.inputs["Color"].default_value = (*lib.hex_to_lin(rgb), 1)


def show(objs, flag):
    for o in objs:
        o.hide_render = not flag


def project_box(cam, objs):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in objs:
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        for v in me.vertices:
            c = world_to_camera_view(sc, cam, eo.matrix_world @ v.co)
            xs.append(c.x)
            ys.append(c.y)
        eo.to_mesh_clear()
    W, H = sc.render.resolution_x, sc.render.resolution_y
    return [min(xs) * W, (1 - max(ys)) * H, max(xs) * W, (1 - min(ys)) * H]


def no_outline(objs):
    col = bpy.data.collections["_floorcol"]
    for o in objs:
        if col not in o.users_collection:
            col.objects.link(o)
        for c in list(o.users_collection):
            if c is not col:
                c.objects.unlink(o)


def setup(w, h):
    cam = lib.setup_render(w, h)
    emissive_fix(3.0)
    toon_contrast()
    sun = bpy.data.objects["_sun"]
    sun.rotation_euler = (R(52), 0, R(38))
    sun.data.energy = 3.0
    bpy.ops.object.light_add(type="SUN", rotation=(R(-62), 0, R(20)))   # contre-jour chaud qui découpe le dos
    rim = bpy.context.active_object
    rim.name = "_rim"
    rim.data.energy = 1.6
    rim.data.color = (1.0, .85, .65)
    halos = [o for o in bpy.context.scene.objects if "_HALO" in o.name]
    beam_material(halos, .45)
    no_outline(halos)
    return cam


def game_camera(cam, boss_y=7.0):
    """Caméra du jeu en solo : 6,5 m derrière le héros, 3,6 m de haut, 2 m à droite, FOV vertical 45°."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 915, 412
    cam.data.type = "PERSP"
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = R(45)
    cam.location = (2.0, -6.5, 3.6)
    tgt = Vector((0, boss_y * .62, 1.2))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()


def render_direction(D):
    {"A": build_A, "B": build_B, "C": build_C}[D]()
    hero_e, hero_objs = hero((-2.3, 0, 0))
    gym = gym_props()
    cam = setup(900, 1000)
    floor = bpy.data.objects["_floor"]
    arm.scale = (SCALE[D],) * 3
    pose(POSES[D])
    ground()
    tris, ttex, H, W = stats()
    info = {"dir": D, "tris": tris, "tris_text": ttex, "height": round(H, 2), "width": round(W, 2),
            "hero_height": 2.15, "ratio_h": round(H / 2.15, 2)}
    sc = bpy.context.scene
    # 1) face / trois-quarts / dos, sans le héros
    show(hero_objs + gym, False)
    set_bg("#F1E3C8")
    size = max(H, W * .8)
    for az, lab in ((0, "front"), (35, "34"), (180, "back")):
        lib.aim(cam, (0, 0, H * .47), az, 7, size * 2.05)
        lib.render(os.path.join(OUTD, f"{D}_{lab}.png"))
    # 2) alignement à l'échelle avec le héros (orthographique, même échelle pour A/B/C)
    show(hero_objs, True)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 7.6
    sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
    lib.aim(cam, (-.5, 0, 3.0), -18, 3, 20)
    lib.render(os.path.join(OUTD, f"{D}_lineup.png"))
    # 3) test téléphone 915×412 à l'échelle du jeu, dans le gymnase
    show(gym, True)
    floor.hide_render = True
    hero_e.location = (0, 0, 0)
    hero_e.rotation_euler = (0, 0, R(180))
    arm.location.x, arm.location.y = 0.0, 7.0
    game_camera(cam)
    set_bg("#E9C9A0")
    lib.render(os.path.join(OUTD, f"{D}_phone.png"))
    info["phone_bbox"] = project_box(cam, boss_meshes())
    info["phone_hero_bbox"] = project_box(cam, hero_objs)
    json.dump(info, open(os.path.join(OUTD, f"{D}_info.json"), "w"))
    print("[concept]", info)


# ------------------------------------------------------------------ poses clés de la direction retenue (B)
KEYS = {
    # SPOTLIGHT DROP · anticipation : dressé sur la pointe, bras au ciel, les deux PAR braqués sur le rond au sol
    "sig_antic": [("upperleg.l", "Y", -12), ("upperleg.r", "Y", 12), ("upperleg.l", "X", -16), ("upperleg.r", "X", -16),
                  ("lowerleg.l", "X", 36), ("lowerleg.r", "X", 36),
                  ("spine", "X", -16), ("chest", "X", -12), ("head", "X", 22),
                  ("upperarm.l", "Y", -60), ("upperarm.r", "Y", 60), ("lowerarm.l", "Y", -25), ("lowerarm.r", "Y", 25)],
    # SPOTLIGHT DROP · impact : à plat ventre dans le rond, bras en croix, la queue fouette
    "sig_impact": [("hips", "X", 84), ("head", "X", -50),
                   ("upperarm.l", "Z", -75), ("upperarm.r", "Z", 75), ("upperarm.l", "Y", -8), ("upperarm.r", "Y", 8),
                   ("upperleg.l", "Y", -20), ("upperleg.r", "Y", 20), ("upperleg.l", "X", 30), ("upperleg.r", "X", 30)],
    # transition de phase : la tête saute, Gary dessous, bras écartés, surpris
    "phase": [("upperleg.l", "Y", -10), ("upperleg.r", "Y", 10), ("spine", "X", -10), ("chest", "X", -6),
              ("upperarm.l", "Y", 25), ("upperarm.r", "Y", -25), ("upperarm.l", "Z", -25), ("upperarm.r", "Z", 25),
              ("lowerarm.l", "Y", -60), ("lowerarm.r", "Y", 60)],
    # phase 2 · garde : plus vif, tassé, canon levé
    "p2": [("upperleg.l", "Y", -16), ("upperleg.r", "Y", 16), ("upperleg.l", "X", -18), ("lowerleg.l", "X", 30),
           ("upperleg.r", "X", -6), ("lowerleg.r", "X", 18),
           ("spine", "X", 14), ("chest", "Z", -14), ("head", "X", -4),
           ("upperarm.l", "Y", 40), ("upperarm.l", "Z", -50), ("lowerarm.l", "Z", -60),
           ("upperarm.r", "Y", -10), ("upperarm.r", "Z", 60), ("lowerarm.r", "Y", -30)],
}


def bake_and_free(objs):
    """Fige la pose sur ces pièces et les détache du squelette (pour les faire voler)."""
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="Armature")
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw


def spot_disc(loc, r, name):
    """Rond de projecteur au sol (l'alerte) : disque clair + anneau rouge épais (forme + couleur, pas la couleur seule)."""
    d = cyl(name + "_EMIT", (loc[0], loc[1], .015), r, .01, LENS, seg=48)
    ring = torus(name + "_ringR_EMIT", (loc[0], loc[1], .03), r, .07, LED_R)
    ticks = []
    for j in range(8):   # crans comme un viseur
        a = j * math.pi / 4
        ticks.append(box(f"{name}_tick{j}_EMIT", (loc[0] + math.cos(a) * (r + .25), loc[1] + math.sin(a) * (r + .25), .03),
                         (.45, .12, .02), LED_R, bevel=0, rot=(0, 0, a)))
    return [d, ring] + ticks


def beam(src, dst, r0, r1, name):
    """Cône de lumière translucide d'un PAR vers le sol (aperçu)."""
    d = Vector(dst) - Vector(src)
    o = cone(name, (Vector(src) + Vector(dst)) / 2, r1, r0, d.length, LENS, seg=24)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


def beam_material(objs, fac=.28):
    m = bpy.data.materials.new("beam")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*lib.hex_to_lin("#FFF4CF"), 1)
    e.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = fac
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    for o in objs:
        o.data.materials[0] = m
        o["nofs"] = 1


def lens_world(sign):
    deps = bpy.context.evaluated_depsgraph_get()
    o = [x for x in BOSS if x.name.startswith(f"parlens{sign}")][0]
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    c = sum((eo.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    eo.to_mesh_clear()
    return c


def render_keys():
    build_B()
    human_head((0, -.30, 1.60), .95, grp="ghead", face="surprised")
    human_head((0, -.30, 1.60), .95, grp="ghead_a", face="angry")
    # col de mousse du costume par lequel la tête de Gary dépasse (visible quand la tête de mascotte est partie)
    o = torus("suitneck", (0, -.28, 1.40), .30, .08, FUR_D, rot=(R(-20), 0, 0))
    add(o, "chest", "p2")
    for o in BOSS:
        o.hide_render = o.get("grp") in ("ghead", "ghead_a", "p2")
    hero_e, hero_objs = hero((3.0, -4.6, 0), rotz=R(205))
    disc = spot_disc((3.0, -4.6), 1.9, "spot")
    cam = setup(1200, 900)
    set_bg("#E9C9A0")
    arm.scale = (SCALE["B"],) * 3

    # 1) anticipation (fenêtre d'alerte 1,0 s) : rond au sol sur le héros, Gary dressé, les PAR braqués
    pose(KEYS["sig_antic"]); ground()
    bms = [beam(lens_world(s), (3.0 + s * .3, -4.6, 0), .3, 1.7, f"_beam{s}") for s in (1, -1)]
    beam_material(bms)
    no_outline(bms)
    lib.aim(cam, (1.4, -2.0, 3.0), -26, 12, 20)
    lib.render(os.path.join(OUTD, "K_sig_antic.png"))
    show(bms, False)
    # 2) impact : Gary s'écrase à plat ventre dans le rond ; le héros est sorti du rond à temps
    pose(KEYS["sig_impact"]); ground()
    arm.location.x, arm.location.y = 3.0, -1.6
    arm.rotation_euler = (0, 0, R(30))
    hero_e.location = (-1.6, -6.2, 0)
    show(disc[1:], False)
    cols = [beam(lens_world(s), lens_world(s) + Vector((s * .4, .3, 9)), .25, .55, f"_col{s}") for s in (1, -1)]
    beam_material(cols, .38)
    no_outline(cols)
    lib.aim(cam, (1.8, -3.0, 2.4), -28, 16, 20)
    lib.render(os.path.join(OUTD, "K_sig_impact.png"))
    show(disc + cols, False)
    arm.location.x, arm.location.y, arm.rotation_euler = 0, 0, (0, 0, 0)
    # 3) transition de phase : la tête de mousse saute (objet physique), Gary dessous, en sueur
    pose(KEYS["phase"]); ground()
    for o in BOSS:
        o.hide_render = o.get("grp") == "ghead_a"
    mhead = [o for o in BOSS if o.get("grp") == "mhead"]
    bake_and_free(mhead)
    piv = Vector((0, -.3, 1.70 * SCALE["B"] + arm.location.z))
    M = Matrix.Translation(piv + Vector((1.4, -.4, 2.0))) @ Matrix.Rotation(R(38), 4, "Y") @ \
        Matrix.Rotation(R(-30), 4, "X") @ Matrix.Translation(-piv)
    for o in mhead:
        o.matrix_world = M @ o.matrix_world
    hero_e.location = (3.2, -5.0, 0)
    lib.aim(cam, (.6, -.8, 3.6), -20, 6, 19)
    lib.render(os.path.join(OUTD, "K_phase.png"))
    show(mhead, False)
    show(hero_objs, False)
    for o in BOSS:
        if o.get("grp") == "ghead":
            o.hide_render = True
        if o.get("grp") == "ghead_a":
            o.hide_render = False
    # 4) phase 2 : le PAR gauche arraché de la poutre, balancé au bout de sa rallonge comme un fléau
    pose(KEYS["p2"]); ground()
    lamp = [o for o in BOSS if o.get("grp") == "rig" and any(o.name.startswith(k) for k in
            ("par1", "parlens1", "parhalo1", "door1", "parclamp1", "safety1"))]
    bake_and_free(lamp)
    pb = arm.pose.bones["hand.l"]
    hand = arm.matrix_world @ pb.head
    deps = bpy.context.evaluated_depsgraph_get()
    cen = sum((o.matrix_world.translation for o in lamp), Vector()) / len(lamp)
    tgt = hand + Vector((1.2, -.7, .5))
    M = Matrix.Translation(tgt) @ Matrix.Rotation(R(-35), 4, "Z") @ Matrix.Rotation(R(25), 4, "X") @         Matrix.Translation(-cen)
    for o in lamp:
        o.matrix_world = M @ o.matrix_world
    d = tgt - hand
    cable = cyl("_cable", (hand + tgt) / 2, .05, d.length, CORD, seg=8)
    cable.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    cable.data.materials[0] = [m for m in bpy.data.materials if m.name.startswith("cord_toon")][0]         if any(m.name.startswith("cord_toon") for m in bpy.data.materials) else cable.data.materials[0]
    lib.aim(cam, (0, 0, 2.5), -32, 8, 15)
    lib.render(os.path.join(OUTD, "K_p2_34.png"))
    lib.aim(cam, (0, 0, 2.5), 155, 8, 15)
    lib.render(os.path.join(OUTD, "K_p2_back.png"))
    print("[keys] ok")


if MODE in ("A", "B", "C"):
    render_direction(MODE)
elif MODE == "keys":
    render_keys()
