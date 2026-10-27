"""Rink Rat Rhonda · concepts 3D (fiche #16, boss candidat du chapitre 2 : la piscine municipale vidée).

Trois directions de silhouette, chacune sur sa propre copie du squelette KayKit Rig_Medium du jeu (mêmes noms d'os,
pièces attachées à 100 % à un os, proportions de repos retouchées) :
  A · « Jammer Queen »  : triangle pointe en bas (épaulières, casque de jammer, patins énormes) · recommandée
  B · « The Owner »     : cercle (blouson satin de la patronne du Rollerdrome, choucroute, petit casque perché)
  C · « Pool Shark »    : coin penché (vitesse, casque aérodynamique à aileron, queue de cheval)
plus le héros à l'échelle, une piscine bloquée (plan R-H) et la caméra du jeu (RTVIEW). Rendus toon + contour.
Concepts seulement : rien n'est exporté vers le jeu.

    blender --background --python tools/bosses/concept_rhonda.py -- [--only turn,lineup,phone,dev,face]

Rendus bruts : tools/bosses/_cache/rhonda/ (non commité). Planches : python tools/bosses/planche_rhonda.py
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rhonda_kit import *          # noqa: F401,F403 (outils, Boss, poses)
import rhonda_kit as K

# ================================================================ palettes (albédos clairs/moyens : le grade du jeu écrase les sombres)
SKIN_A = "#C98A5E"; SKIN_A_D = "#A9693F"
CREAM = "#F4E9D8"; INK = "#2A1E1A"; WHITE = "#FBF7F0"
MUST = "#F2B530"; CHOC = "#8A5236"; PINK = "#F0588F"; PINK_L = "#FF9CC2"; TEAL = "#3FB6AE"
STEEL = "#B4B8C2"; RENT = "#D7A26C"; ORANGE = "#EE7A32"; HAIR_A = "#6E3A28"; LID = "#58B9C9"; TAPE = "#A3A7B0"


# ================================================================ A · « JAMMER QUEEN » (v2 après critique DA : maillot framboise,
# le jaune est réservé à l'alerte ; vrai V d'épaulières ; patins × 1,4 ; une seule étoile géante ; phase 2 sans gag de cheveux)
JER = "#C2306A"; JER_D = "#9E2456"


def _scale_about(objs, pivot, k):
    bpy.context.view_layer.update()
    M = Matrix.Translation(Vector(pivot)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(pivot))
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    return objs


def build_A():
    b = Boss("A", dict(leg=1.55, torso=1.1, sh=1.3, arm=1.1, hipw=1.06))
    M = {k: mat(f"A_{k}", v, 0.8) for k, v in dict(skin=SKIN_A, skind=SKIN_A_D, cream=CREAM, ink=INK, white=WHITE, must=MUST,
                                                     choc=CHOC, pink=PINK, pinkl=PINK_L, teal=TEAL, steel=STEEL, rent=RENT,
                                                     orange=ORANGE, hair=HAIR_A, lid=LID, tape=TAPE, jer=JER, jerd=JER_D,
                                                     shade="#7FC9D9").items()}
    add = b.add
    HIP = (0, 0, HIPJ)
    # ---- torse : maillot framboise « ringer » 70s, deux bandes crème, col et ourlet chocolat, 77 blanc épais
    add(sphere("chest", (0, 0.0, 1.06), (0.40, 0.27, 0.27), M["jer"]), "chest")
    for zz, w in ((1.005, 0.385), (0.955, 0.36)):
        add(sphere(f"band{zz}", (0, 0.0, zz), (w, 0.262, 0.018), M["cream"]), "chest")
    add(sphere("waist", (0, 0.0, 0.80), (0.215, 0.185, 0.22), M["jer"]), "spine")
    add(torus("collar", (0, -0.005, 1.25), 0.14, 0.042, M["choc"]), "chest")
    add(torus("hem", (0, 0.0, 0.64), 0.195, 0.034, M["choc"]), "spine")
    add(text_mesh("num77f", "77", (0.0, -0.262, 1.10), 0.20, M["white"], extrude=0.02), "chest")
    add(text_mesh("num77b", "77", (0, 0.268, 1.02), 0.36, M["white"], rot=(R(90), 0, R(180)), extrude=0.02), "chest")
    add(text_mesh("nameb", "RINK RAT", (0, 0.248, 1.215), 0.085, M["cream"], rot=(R(90), 0, R(180)), extrude=0.012), "chest")
    # bandoulière : une paire de patins de location noués par les lacets sur l'épaule gauche (ses munitions), en gros
    add(tube("lace_strap", [(0.20, -0.26, 0.90), (0.24, -0.18, 1.24), (0.22, 0.0, 1.36), (0.24, 0.18, 1.24), (0.20, 0.28, 0.92)],
             0.016, M["cream"]), "chest")
    for k, (y, z, size) in enumerate(((-0.34, 0.72, "9"), (0.36, 0.76, "11"))):
        f = -1 if y < 0 else 1
        parts = [box(f"rboot{k}", (0.20, y, z + 0.09), (0.17, 0.25, 0.21), M["rent"], bevel=0.05),
                 sphere(f"rtoe{k}", (0.20, y + 0.07 * f * -1 * -1, z + 0.03), (0.09, 0.15, 0.08), M["rent"])]
        bpy.context.view_layer.update()
        add(join(f"rental{k}", parts, M["rent"]), "chest")
        add(box(f"rplate{k}", (0.20, y, z - 0.035), (0.12, 0.30, 0.025), M["steel"], bevel=0.006), "chest")
        for wy in (-0.095, 0.095):
            for wx in (-0.075, 0.075):
                add(cyl(f"rwh{k}{wy}{wx}", (0.20 + wx, y + wy, z - 0.085), 0.05, 0.04, M["orange"], rot=(0, R(90), 0), seg=12), "chest")
        add(box(f"rtag{k}", (0.20, y + 0.135 * f, z + 0.13), (0.10, 0.012, 0.08), M["white"], bevel=0.005), "chest")
        add(text_mesh(f"rtagn{k}", size, (0.20, y + 0.144 * f, z + 0.13), 0.065, M["ink"],
                      rot=(R(90), 0, R(180) if f > 0 else 0), extrude=0.004), "chest")
    # ---- short de derby moulant, bandes latérales crème
    add(sphere("shorts", (0, 0.01, 0.52), (0.25, 0.21, 0.135), M["choc"]), "hips", anchor=HIP)
    for s, sd in ((1, "l"), (-1, "r")):
        add(cyl(f"shleg{s}", (0.172 * s, 0.0, 0.44), 0.125, 0.17, M["choc"], taper=0.92), f"upperleg.{sd}", stretch=True)
        add(box(f"shstripe{s}", (0.29 * s, 0.0, 0.45), (0.018, 0.06, 0.18), M["cream"], bevel=0.007), f"upperleg.{sd}", stretch=True)
        add(cyl(f"thigh{s}", (0.171 * s, 0.0, 0.33), 0.10, 0.10, M["skin"]), f"upperleg.{sd}", stretch=True)
    # ---- jambes : genouillères chocolat à sangles crème, chaussettes tube rayées, patins × 1,4
    for s, sd in ((1, "l"), (-1, "r")):
        x = 0.171 * s
        add(sphere(f"knee{sd}", (x, -0.075, 0.29), (0.135, 0.12, 0.14), M["choc"]), f"lowerleg.{sd}")
        add(torus(f"kneestrap{sd}", (x, -0.005, 0.31), 0.112, 0.017, M["cream"]), f"lowerleg.{sd}")
        add(torus(f"kneestrap2{sd}", (x, -0.005, 0.255), 0.102, 0.016, M["cream"]), f"lowerleg.{sd}")
        add(cyl(f"sock{sd}", (x, 0.0, 0.215), 0.085, 0.13, M["white"]), f"lowerleg.{sd}", stretch=True)
        for k, c in enumerate(("jer", "teal", "jer")):
            add(torus(f"sockst{sd}{k}", (x, 0.0, 0.262 - k * 0.019), 0.086, 0.008, M[c]), f"lowerleg.{sd}", anchor="center")
        P0 = (x, -0.06, 0.0)       # pivot du grossissement du patin
        cuff = [cyl(f"cuff{sd}", (x, 0.0, 0.16), 0.105, 0.12, M["cream"], taper=1.06),
                torus(f"cuffrim{sd}", (x, 0.0, 0.22), 0.104, 0.02, M["choc"]),
                torus(f"bowl{sd}", (x - 0.04, -0.07, 0.225), 0.034, 0.01, M["pink"], rot=(R(70), 0, R(20))),
                torus(f"bowr{sd}", (x + 0.04, -0.07, 0.225), 0.034, 0.01, M["pink"], rot=(R(70), 0, R(-20))),
                tube(f"laceend{sd}", [(x, -0.085, 0.22), (x + 0.03 * s, -0.115, 0.16), (x + 0.055 * s, -0.125, 0.10)], 0.008, M["pink"])]
        _scale_about(cuff, (x, -0.04, 0.10), 1.15)
        for o in cuff:
            add(o, f"lowerleg.{sd}", "lace" if o.name.startswith("laceend") else "body", anchor="center")
        foot = [sphere(f"boot{sd}", (x, -0.085, 0.07), (0.14, 0.245, 0.105), M["cream"]),
                sphere(f"toecap{sd}", (x, -0.265, 0.055), (0.115, 0.08, 0.075), M["choc"]),
                disc(f"scuff{sd}", (x + 0.04 * s, -0.335, 0.07), 0.03, 0.01, M["cream"], normal=(0.3 * s, -1, 0.2)),
                sphere(f"heel{sd}", (x, 0.11, 0.065), (0.11, 0.065, 0.085), M["choc"]),
                text_mesh(f"heeltxt{sd}", "RR", (x, 0.178, 0.07), 0.05, M["cream"], rot=(R(90), 0, R(180)), extrude=0.006),
                box(f"plate{sd}", (x, -0.08, -0.022), (0.13, 0.40, 0.026), M["steel"], bevel=0.008),
                cyl(f"toestop{sd}", (x, -0.30, -0.07), 0.052, 0.11, M["pink"], rot=(R(-28), 0, 0), seg=14)]
        laces = []
        for k in range(4):
            yy, zz = -0.20 + k * 0.04, 0.13 + k * 0.022
            for sg in (1, -1):
                laces.append(box(f"lace{sd}{k}{sg}", (x, yy - 0.012, zz), (0.11, 0.013, 0.013), M["pink"], bevel=0.003,
                                 rot=(R(-35), 0, R(28 * sg))))
        bpy.context.view_layer.update()
        foot.append(join(f"laces{sd}", laces, M["pink"]))
        wheels = []
        for wy in (-0.215, 0.065):
            foot.append(box(f"truck{sd}{wy}", (x, wy, -0.065), (0.16, 0.045, 0.055), M["steel"], bevel=0.012))
            for wx in (-0.097, 0.097):
                wheels.append(cyl(f"wheel{sd}{wy}{wx}", (x + wx, wy, -0.122), 0.092, 0.078, M["teal"], rot=(0, R(90), 0), seg=20))
                foot.append(cyl(f"hub{sd}{wy}{wx}", (x + wx * 1.05, wy, -0.122), 0.04, 0.082, M["cream"], rot=(0, R(90), 0), seg=10))
        _scale_about(foot + wheels, P0, 1.4)
        for o in foot:
            add(o, f"foot.{sd}")
        for o in wheels:
            add(o, f"foot.{sd}", "wheel")
    # ---- bras : épaulières géantes crème en V (montent au-dessus du menton), scotch gaffer, coudières, protège-poignets
    for s, sd in ((1, "l"), (-1, "r")):
        # épaulières sur le buste (os pad.l/r du plan de rig, ici : chest) : elles restent à plat quand le bras descend
        SH = (0.212 * s, 0.0, 1.107)
        add(sphere(f"spad{sd}", (0.34 * s, 0.0, 1.23), (0.29, 0.25, 0.18), M["cream"], rot=(0, R(-14 * s), 0)), "chest", anchor=SH)
        add(torus(f"spadrim{sd}", (0.35 * s, 0.0, 1.14), 0.23, 0.036, M["choc"], rot=(0, R(-14 * s), 0)), "chest", anchor=SH)
        add(sphere(f"spad2{sd}", (0.50 * s, 0.0, 1.11), (0.14, 0.18, 0.12), M["cream"]), f"upperarm.{sd}")
        add(torus(f"spadrim2{sd}", (0.51 * s, 0.0, 1.065), 0.12, 0.026, M["choc"], rot=(0, R(20 * s), 0)), f"upperarm.{sd}")
        add(sphere(f"sleeve{sd}", (0.30 * s, 0.0, 1.07), (0.12, 0.16, 0.13), M["jer"]), f"upperarm.{sd}")
        add(cyl(f"uarm{sd}", (0.42 * s, 0.0, 1.107), 0.10, 0.18, M["skin"], rot=(0, R(90), 0)), f"upperarm.{sd}", stretch=True)
        add(sphere(f"elbow{sd}", (0.475 * s, 0.01, 1.107), (0.105, 0.12, 0.12), M["choc"]), f"lowerarm.{sd}")
        add(cyl(f"farm{sd}", (0.60 * s, 0.0, 1.107), 0.092, 0.20, M["skin"], rot=(0, R(90), 0), taper=0.92), f"lowerarm.{sd}", stretch=True)
        add(cyl(f"wguard{sd}", (0.735 * s, 0.0, 1.107), 0.102, 0.13, M["jerd"], rot=(0, R(90), 0)), f"wrist.{sd}")
        add(box(f"splint{sd}", (0.735 * s, -0.10, 1.107), (0.15, 0.022, 0.055), M["white"], bevel=0.008), f"wrist.{sd}")
        add(sphere(f"hand{sd}", (0.875 * s, 0.0, 1.10), (0.13, 0.11, 0.12), M["skin"]), f"hand.{sd}")
        add(sphere(f"thumb{sd}", (0.845 * s, -0.10, 1.13), (0.05, 0.055, 0.05), M["skin"]), f"hand.{sd}")
    add(cyl("finger", (-1.03, -0.03, 1.12), 0.036, 0.20, M["skin"], rot=(0, R(90), 0)), "hand.r")   # l'index qui désigne
    for a in (35, -35):
        add(box(f"tape{a}", (0.38, -0.07, 1.40), (0.26, 0.06, 0.012), M["tape"], bevel=0.004, rot=(R(-20), R(-14), R(a))),
            "chest", anchor=(0.212, 0.0, 1.107))
    # ---- tête : petite, mâchoire forte, regard en coin mi-clos, fard turquoise, eye-liner, sourcil levé, chewing-gum
    add(cyl("neck", (0, 0, 1.27), 0.095, 0.12, M["skin"]), "head")
    add(sphere("head", (0, -0.01, 1.47), (0.215, 0.205, 0.235), M["skin"]), "head")
    add(sphere("jaw", (0, -0.10, 1.365), (0.165, 0.125, 0.10), M["skin"]), "head")
    for s in (1, -1):
        add(sphere(f"ear{s}", (0.215 * s, 0.0, 1.45), (0.035, 0.045, 0.06), M["skin"]), "head")
        add(torus(f"hoop{s}", (0.23 * s, -0.01, 1.35), 0.05, 0.009, M["must"], rot=(0, R(90), 0)), "head")
        add(sphere(f"eyew{s}", (0.08 * s, -0.183, 1.488), (0.063, 0.03, 0.046), M["white"]), "head", "face")
        add(sphere(f"pupil{s}", (0.08 * s + 0.026, -0.208, 1.478), (0.022, 0.01, 0.026), M["ink"]), "head", "face")
        add(sphere(f"lid{s}", (0.08 * s, -0.187, 1.500), (0.071, 0.037, 0.036), M["lid"], rot=(0, R(-8 * s), 0)), "head", "face")
        add(cone(f"liner{s}", (0.152 * s, -0.16, 1.502), 0.015, 0.0, 0.075, M["ink"], rot=(0, R(-60 * s), 0), seg=8), "head", "face")
        add(box(f"brow{s}", (0.085 * s, -0.198, 1.578 + (0.022 if s > 0 else 0)), (0.115, 0.03, 0.03), M["hair"], bevel=0.012,
                rot=(0, R(-18 if s > 0 else 10), 0)), "head", "face")
        for k in range(3):
            add(sphere(f"freck{s}{k}", (0.118 * s + (k - 1) * 0.022 * s, -0.193, 1.432 + (k % 2) * 0.012), (0.007, 0.004, 0.007),
                       M["skind"]), "head", "face")
        # phase 2 : lunettes miroir de la soirée disco
        add(sphere(f"shade{s}", (0.085 * s, -0.205, 1.49), (0.085, 0.03, 0.06), M["shade"]), "head", "p2")
    add(box("shadebar", (0, -0.222, 1.515), (0.30, 0.02, 0.02), M["jerd"], bevel=0.008), "head", "p2")
    add(sphere("nose", (0, -0.222, 1.44), (0.033, 0.03, 0.03), M["skind"]), "head", "face")
    add(box("mouth", (0.02, -0.207, 1.37), (0.12, 0.02, 0.024), M["ink"], bevel=0.01, rot=(0, R(-10), 0)), "head", "face")
    add(box("mouthc", (0.085, -0.199, 1.39), (0.05, 0.02, 0.02), M["ink"], bevel=0.009, rot=(0, R(-40), 0)), "head", "face")
    add(box("guard", (0.05, -0.214, 1.374), (0.06, 0.012, 0.014), M["pink"], bevel=0.005, rot=(0, R(-10), 0)), "head", "face")
    add(sphere("dimple", (0.118, -0.19, 1.405), (0.012, 0.008, 0.012), M["ink"]), "head", "face")
    add(sphere("gum_s", (-0.05, -0.245, 1.37), 0.048, M["pinkl"]), "head", "gum_s")
    add(sphere("gum_l", (-0.03, -0.40, 1.39), 0.19, M["pinkl"]), "head", "gum_l")
    # ---- casque de jammer (phase 1) : coque crème, UNE étoile de jammer géante devant, petits autocollants, jugulaire
    HC, HS = (0, 0.02, 1.555), (0.255, 0.25, 0.205)
    add(cap("helmet", HC, HS, M["cream"], cut=-0.15, tilt=0.42), "head", "p1")
    add(torus("helmrim", (0, 0.03, 1.512), 0.245, 0.022, M["choc"], rot=(R(-21), 0, 0)), "head", "p1")
    p, n = on_ell(HC, HS, 0, 42, 0.004)
    add(star("jstar", p, 0.17, 0.075, 0.014, M["white"], normal=n), "head", "p1")
    p, n = on_ell(HC, HS, 0, 42, 0.016)
    add(star("jstar_in", p, 0.13, 0.057, 0.01, M["jer"], normal=n), "head", "p1")
    for s in (1, -1):
        add(tube(f"strap{s}", [(0.19 * s, -0.04, 1.46), (0.16 * s, -0.10, 1.34), (0.0, -0.125, 1.272)], 0.011, M["choc"]), "head", "p1")
    for k, (az, el, kind) in enumerate(((-75, 30, "bolt"), (75, 35, "disc"), (180, 30, "disc2"), (-140, 45, "rect"), (130, 50, "teal"))):
        p, n = on_ell(HC, HS, az, el, 0.004)
        rot = tuple(Vector(n).to_track_quat("Z", "Y").to_euler())
        if kind == "disc":
            add(disc(f"stk{k}", p, 0.05, 0.008, M["teal"], normal=n), "head", "p1")
        elif kind == "disc2":
            add(disc(f"stk{k}", p, 0.06, 0.008, M["steel"], normal=n), "head", "p1")   # boule disco
        elif kind == "rect":
            add(box(f"stk{k}", p, (0.13, 0.05, 0.008), M["choc"], bevel=0.004, rot=rot), "head", "p1")
        elif kind == "bolt":
            add(star(f"stk{k}", p, 0.06, 0.02, 0.008, M["pink"], normal=n, n=3, spin=0.4), "head", "p1")
        else:
            add(disc(f"stk{k}", p, 0.045, 0.008, M["teal"], normal=n), "head", "p1")
    for k in range(3):  # aérations à l'arrière
        p, n = on_ell(HC, HS, 180 + (k - 1) * 30, 28, 0.0)
        add(box(f"vent{k}", p, (0.045, 0.10, 0.03), M["choc"], bevel=0.012,
                rot=tuple(Vector(n).to_track_quat("Z", "Y").to_euler())), "head", "p1")
    # chignon haut (le même dans les deux phases : la coiffure n'est jamais le gag)
    add(cloud("puff1", (0, 0.04, 1.80), 0.15, 0.14, 0.13, M["hair"], n=7, r=0.075, seed=3), "head")
    add(torus("scrunch1", (0, 0.04, 1.725), 0.085, 0.03, M["pink"]), "head")
    # ---- phase 2 : sans casque, cheveux couchés sous un bandeau, lunettes miroir, roues allumées
    add(sphere("hairtop", (0, 0.03, 1.58), (0.225, 0.215, 0.17), M["hair"]), "head", "p2")
    add(torus("headband", (0, -0.005, 1.575), 0.215, 0.034, M["jer"], rot=(R(-12), 0, 0)), "head", "p2")
    return b


# ================================================================ B · « THE OWNER » (cercle : la patronne du Rollerdrome depuis 77)
def build_B():
    b = Boss("B", dict(leg=1.15, torso=1.08, sh=1.2, arm=1.05, hipw=1.1))
    SK = "#E2A57A"; JK = "#EF8A34"; HAIR = "#E4DCEB"; BRN = "#9A6A44"
    M = {k: mat(f"B_{k}", v, 0.7) for k, v in dict(skin=SK, jk=JK, cream=CREAM, ink=INK, hair=HAIR, brn=BRN, pink=PINK,
                                                     steel=STEEL, white=WHITE, teal=TEAL, must=MUST, lens="#8E7BB8").items()}
    add = b.add
    add(sphere("body", (0, -0.01, 0.84), (0.46, 0.40, 0.45), M["jk"]), "spine")
    add(sphere("chestB", (0, -0.02, 1.08), (0.40, 0.32, 0.22), M["jk"]), "chest")
    add(torus("waistrib", (0, 0, 0.50), 0.34, 0.055, M["cream"]), "hips", anchor=(0, 0, HIPJ))
    add(torus("collarB", (0, -0.01, 1.27), 0.17, 0.06, M["cream"]), "chest")
    add(box("zip", (0, -0.39, 0.86), (0.03, 0.02, 0.52), M["steel"], bevel=0.008, rot=(R(-6), 0, 0)), "spine")
    add(text_mesh("patch", "Rhonda", (0.18, -0.36, 1.03), 0.08, M["cream"], extrude=0.012), "chest")
    add(text_mesh("backB1", "ROLLERDROME", (0, 0.335, 1.07), 0.09, M["cream"], rot=(R(90), 0, R(180)), extrude=0.012), "chest")
    add(text_mesh("backB2", "77", (0, 0.40, 0.84), 0.30, M["cream"], rot=(R(90), 0, R(180)), extrude=0.015), "spine")
    add(tube("lanyard", [(-0.12, -0.22, 1.27), (-0.06, -0.36, 1.06), (0.0, -0.39, 0.98), (0.06, -0.36, 1.06), (0.12, -0.22, 1.27)], 0.01, M["pink"]), "chest")
    add(box("whistle", (0, -0.415, 0.95), (0.09, 0.05, 0.05), M["steel"], bevel=0.02), "chest")
    add(sphere("shortsB", (0, 0.01, 0.48), (0.32, 0.27, 0.12), M["brn"]), "hips", anchor=(0, 0, HIPJ))
    for s, sd in ((1, "l"), (-1, "r")):
        x = 0.171 * s
        add(cyl(f"thigh{sd}", (x, 0, 0.40), 0.135, 0.16, M["brn"]), f"upperleg.{sd}", stretch=True)
        add(cyl(f"sockB{sd}", (x, 0, 0.23), 0.092, 0.18, M["white"]), f"lowerleg.{sd}", stretch=True)
        for k, c in enumerate(("jk", "brn", "jk")):
            add(torus(f"sBst{sd}{k}", (x, 0, 0.30 - k * 0.026), 0.093, 0.01, M[c]), f"lowerleg.{sd}", anchor="center")
        add(sphere(f"bootB{sd}", (x, -0.07, 0.075), (0.14, 0.22, 0.115), M["brn"]), f"foot.{sd}")
        add(cyl(f"cuffB{sd}", (x, 0, 0.155), 0.115, 0.10, M["brn"]), f"lowerleg.{sd}", anchor="center")
        add(sphere(f"pom{sd}", (x, -0.19, 0.18), 0.07, M["pink"]), f"foot.{sd}")
        add(box(f"plateB{sd}", (x, -0.07, -0.025), (0.12, 0.36, 0.025), M["steel"], bevel=0.008), f"foot.{sd}")
        for wy in (-0.19, 0.055):
            for wx in (-0.095, 0.095):
                add(cyl(f"wB{sd}{wy}{wx}", (x + wx, wy, -0.115), 0.09, 0.09, M["cream"], rot=(0, R(90), 0), seg=18), f"foot.{sd}", "wheel")
        add(cyl(f"tsB{sd}", (x, -0.27, -0.07), 0.05, 0.1, M["ink"], rot=(R(-28), 0, 0)), f"foot.{sd}")
        add(sphere(f"sleeve{sd}", (0.37 * s, 0, 1.10), (0.24, 0.20, 0.20), M["jk"]), f"upperarm.{sd}")
        add(sphere(f"fsleeve{sd}", (0.59 * s, 0, 1.107), (0.18, 0.15, 0.15), M["jk"]), f"lowerarm.{sd}")
        add(torus(f"cuffrib{sd}", (0.72 * s, 0, 1.107), 0.09, 0.032, M["cream"], rot=(0, R(90), 0)), f"wrist.{sd}")
        add(sphere(f"handB{sd}", (0.85 * s, 0, 1.10), (0.115, 0.095, 0.105), M["skin"]), f"hand.{sd}")
        add(torus(f"sweatb{sd}", (0.765 * s, 0, 1.107), 0.078, 0.026, M["teal"], rot=(0, R(90), 0)), f"wrist.{sd}")
    add(sphere("headB", (0, -0.03, 1.43), (0.23, 0.21, 0.22), M["skin"]), "head")
    add(sphere("cheekB", (0, -0.12, 1.36), (0.18, 0.12, 0.09), M["skin"]), "head")
    for s in (1, -1):
        add(torus(f"glass{s}", (0.088 * s, -0.215, 1.47), 0.065, 0.015, M["pink"], rot=(R(90), 0, 0)), "head", "face")
        add(disc(f"lens{s}", (0.088 * s, -0.216, 1.47), 0.06, 0.006, M["lens"]), "head", "face")
        add(cone(f"cat{s}", (0.16 * s, -0.21, 1.505), 0.022, 0.0, 0.08, M["pink"], rot=(0, R(-55 * s), 0), seg=8), "head", "face")
        add(torus(f"hoopB{s}", (0.225 * s, -0.02, 1.32), 0.055, 0.011, M["must"], rot=(0, R(90), 0)), "head")
    add(box("lips", (0, -0.245, 1.35), (0.12, 0.03, 0.036), M["pink"], bevel=0.013), "head", "face")
    add(cloud("bouff", (0, 0.07, 1.70), 0.33, 0.31, 0.26, M["hair"], n=10, r=0.11, seed=11), "head", "p1")
    add(sphere("bouff_side", (0, 0.10, 1.55), (0.29, 0.22, 0.13), M["hair"]), "head")
    add(cap("helmB", (0, 0.07, 1.94), (0.15, 0.15, 0.11), M["teal"], cut=-0.2, tilt=0.0), "head", "p1")
    add(tube("strapB", [(0.12, 0.05, 1.88), (0.21, -0.02, 1.55), (0.12, -0.13, 1.30), (-0.12, -0.13, 1.30), (-0.21, -0.02, 1.55), (-0.12, 0.05, 1.88)],
             0.009, M["ink"]), "head", "p1")
    add(cloud("bouff2", (0, 0.08, 1.98), 0.40, 0.36, 0.48, M["hair"], n=14, r=0.15, seed=12), "head", "p2")
    return b


# ================================================================ C · « POOL SHARK » (coin : vitesse, penchée, aileron)
def build_C():
    b = Boss("C", dict(leg=1.65, torso=1.05, sh=1.1, arm=1.2, hipw=1.0))
    SK = "#B87A55"; LIME = "#A9D447"; CH = "#6B7180"; VIS = "#7FD8E8"; HAIR = "#6B3528"
    M = {k: mat(f"C_{k}", v, 0.6) for k, v in dict(skin=SK, lime=LIME, ch=CH, vis=VIS, hair=HAIR, white=WHITE, ink=INK,
                                                     pink=PINK, orange=ORANGE, steel=STEEL).items()}
    add = b.add
    add(sphere("chestC", (0, 0, 1.06), (0.33, 0.22, 0.24), M["lime"]), "chest")
    for s, sd in ((1, "l"), (-1, "r")):   # ailerons d'épaule (le requin) et coudières pointues
        add(cone(f"finS{sd}", (0.30 * s, 0.10, 1.24), 0.09, 0.0, 0.26, M["ch"], rot=(R(-55), R(25 * s), 0), seg=4), f"upperarm.{sd}")
    add(sphere("waistC", (0, 0, 0.80), (0.19, 0.17, 0.22), M["lime"]), "spine")
    add(sphere("hipsC", (0, 0.01, 0.53), (0.24, 0.20, 0.14), M["ch"]), "hips", anchor=(0, 0, HIPJ))
    add(star("boltC", (-0.06, -0.215, 1.0), 0.18, 0.05, 0.012, M["ch"], n=3, spin=0.5), "chest")
    add(text_mesh("numC", "77", (0, 0.215, 1.02), 0.22, M["ch"], rot=(R(90), 0, R(180)), extrude=0.015), "chest")
    for s, sd in ((1, "l"), (-1, "r")):
        x = 0.171 * s
        add(cyl(f"thC{sd}", (x, 0, 0.40), 0.14, 0.22, M["lime"], taper=0.82), f"upperleg.{sd}", stretch=True)
        add(cone(f"kpC{sd}", (x, -0.10, 0.29), 0.10, 0.0, 0.17, M["ch"], rot=(R(90), 0, 0), seg=14), f"lowerleg.{sd}")
        add(cyl(f"bootC{sd}", (x, 0, 0.20), 0.10, 0.18, M["white"], taper=1.1), f"lowerleg.{sd}", stretch=True)
        add(sphere(f"footC{sd}", (x, -0.08, 0.06), (0.115, 0.24, 0.09), M["white"]), f"foot.{sd}")
        add(box(f"stripeC{sd}", (x + 0.1 * s, -0.02, 0.18), (0.015, 0.14, 0.2), M["lime"], bevel=0.005), f"lowerleg.{sd}", stretch=True)
        add(box(f"plateC{sd}", (x, -0.07, -0.02), (0.11, 0.40, 0.025), M["steel"], bevel=0.008), f"foot.{sd}")
        for wy in (-0.21, 0.07):
            for wx in (-0.08, 0.08):
                add(cyl(f"wC{sd}{wy}{wx}", (x + wx, wy, -0.11), 0.08, 0.06, M["orange"], rot=(0, R(90), 0), seg=18), f"foot.{sd}", "wheel")
        add(cyl(f"tsC{sd}", (x, -0.30, -0.06), 0.045, 0.1, M["pink"], rot=(R(-30), 0, 0)), f"foot.{sd}")
        add(cyl(f"uaC{sd}", (0.35 * s, 0, 1.107), 0.07, 0.24, M["lime"], rot=(0, R(90), 0)), f"upperarm.{sd}", stretch=True)
        add(cone(f"epC{sd}", (0.47 * s, 0.07, 1.107), 0.07, 0.0, 0.17, M["ch"], rot=(R(-90), 0, 0), seg=12), f"lowerarm.{sd}")
        add(cyl(f"faC{sd}", (0.6 * s, 0, 1.107), 0.065, 0.22, M["skin"], rot=(0, R(90), 0)), f"lowerarm.{sd}", stretch=True)
        add(cyl(f"wgC{sd}", (0.735 * s, 0, 1.107), 0.08, 0.12, M["ch"], rot=(0, R(90), 0)), f"wrist.{sd}")
        add(sphere(f"hC{sd}", (0.85 * s, 0, 1.10), (0.10, 0.08, 0.09), M["skin"]), f"hand.{sd}")
    add(sphere("headC", (0, -0.02, 1.45), (0.20, 0.19, 0.22), M["skin"]), "head")
    add(sphere("jawC", (0, -0.12, 1.36), (0.13, 0.11, 0.09), M["skin"]), "head")
    add(sphere("helmC", (0, 0.10, 1.56), (0.235, 0.40, 0.20), M["ch"]), "head", "p1")
    add(cone("finC", (0, 0.10, 1.80), 0.17, 0.0, 0.36, M["ch"], rot=(R(-28), 0, 0), seg=4), "head", "p1")
    add(cap("visor", (0, -0.03, 1.50), (0.225, 0.225, 0.12), M["vis"], cut=-0.6, tilt=0.0), "head", "p1")
    add(box("grin", (0, -0.195, 1.36), (0.12, 0.02, 0.03), M["white"], bevel=0.012), "head", "face")
    pts = [(0, 0.40, 1.50), (0, 0.58, 1.40), (0, 0.74, 1.27), (0, 0.86, 1.12)]
    for k, (p, r) in enumerate(zip(pts, (0.10, 0.09, 0.075, 0.06))):
        add(sphere(f"tail{k}", p, (r, r * 1.5, r), M["hair"] if k < 3 else M["pink"]), "head")
    return b


# ================================================================ héros (gabarit KayKit, sweat rouge) et décor
def build_hero():
    arm = import_rig("hero", keep_meshes=True)
    cols = {"Body": "#E0452B", "ArmLeft": "#E0452B", "ArmRight": "#E0452B", "Head": "#F4E9D8", "LegLeft": "#3F5A8A", "LegRight": "#3F5A8A"}
    for o in list(bpy.data.objects):
        if o.parent == arm and o.type == "MESH":
            k = o.name.split(".")[0].split("_", 1)[1]
            o.data.materials.clear()
            o.data.materials.append(mat(f"hero_{k}", cols.get(k, "#E0452B"), 0.8))
            o["boss"] = "hero"
            o["grp"] = "body"
    return arm


SET = []


def set_obj(o, tag):
    o["boss"] = tag
    o["grp"] = "body"
    SET.append(o)
    return o


def build_pool(tag="pool"):
    """Bloc de la piscine vidée (plan R-H : grand bain −1,2 m, plage 0, lignes marine). Rien de visuel n'est retenu."""
    T = mat("tile", "#BFE6E4", 0.8)
    TL = mat("tile_line", "#2E4A7A", 0.8)
    CO = mat("coping", "#F1E6D2", 0.8)
    PL = mat("plage", "#E7D9BF", 0.8)
    WL = mat("wall", "#A9DCD9", 0.8)
    floor = box("deep", (0, 0, -1.25), (25, 15, 0.1), T, bevel=0)
    floor["tiles"] = 1
    set_obj(floor, tag)
    for z in (-6, -3, 0, 3, 6):
        set_obj(box(f"lane{z}", (0, z, -1.195), (21, 0.25, 0.01), TL, bevel=0), tag)
    for s in (1, -1):
        set_obj(box(f"wallx{s}", (12.5 * s + 0.15 * s, 0, -0.6), (0.3, 15.6, 1.2), WL, bevel=0.0), tag)
        set_obj(box(f"wally{s}", (0, 7.5 * s + 0.15 * s, -0.6), (25.6, 0.3, 1.2), WL, bevel=0.0), tag)
        set_obj(cyl(f"copx{s}", (12.5 * s + 0.15 * s, 0, 0.0), 0.17, 15.8, CO, rot=(R(90), 0, 0), seg=12), tag)
        set_obj(cyl(f"copy{s}", (0, 7.5 * s + 0.15 * s, 0.0), 0.17, 25.8, CO, rot=(0, R(90), 0), seg=12), tag)
        set_obj(box(f"plx{s}", (17 * s, 0, -0.1), (9, 40, 0.2), PL, bevel=0), tag)
        set_obj(box(f"ply{s}", (0, 13 * s, -0.1), (40, 10.6, 0.2), PL, bevel=0), tag)
    set_obj(box("board", (11.2, -4, 0.55), (3.2, 0.6, 0.08), mat("board", "#F2B530", 0.6), bevel=0.02), tag)
    set_obj(box("boardbase", (13.2, -4, 0.25), (0.8, 0.8, 0.6), CO, bevel=0.05), tag)
    set_obj(text_mesh("deepend", "DEEP END 4 FT", (9.0, 7.33, -0.55), 0.5, TL, rot=(R(90), 0, 0)), tag)
    for s in (1, -1):
        set_obj(tube(f"ladder{s}", [(-8 + 0.3 * s, -7.3, 0.6), (-8 + 0.3 * s, -7.0, 0.8), (-8 + 0.3 * s, -6.7, 0.5), (-8 + 0.3 * s, -6.7, -1.2)],
                     0.04, mat("chrome", "#C9CED8", 0.3)), tag)


# ================================================================ rendu toon
_toon = {}


def toon_mat(hexv, emit=None, tiles=False):
    key = (hexv, emit, tiles)
    if key in _toon:
        return _toon[key]
    m = bpy.data.materials.new(f"toon_{hexv}_{emit}_{tiles}")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    if emit:
        em.inputs["Color"].default_value = (*hex_to_lin(emit), 1)
        em.inputs["Strength"].default_value = 2.2
    else:
        diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2r = nt.nodes.new("ShaderNodeShaderToRGB")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].color = (0.60, 0.52, 0.70, 1)
        e = ramp.color_ramp.elements.new(0.28)
        e.color = (0.86, 0.82, 0.90, 1)
        e2 = ramp.color_ramp.elements.new(0.62)
        e2.color = (1.0, 0.98, 0.94, 1)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
        nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
        if tiles:
            ck = nt.nodes.new("ShaderNodeTexChecker")
            ck.inputs["Scale"].default_value = 0.5
            ck.inputs["Color1"].default_value = (*hex_to_lin(hexv), 1)
            ck.inputs["Color2"].default_value = (*hex_to_lin("#AED9D7"), 1)
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
            nt.links.new(ck.outputs["Color"], mix.inputs["B"])
        else:
            mix.inputs["B"].default_value = (*hex_to_lin(hexv), 1)
        nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    _toon[key] = m
    return m


def toonify_all():
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.data.materials or "hex" in o:
            continue
        src = o.data.materials[0]
        o["hex"] = src.get("base_hex", "#cccccc")
        o.data.materials.clear()
        o.data.materials.append(toon_mat(o["hex"], tiles=bool(o.get("tiles"))))


def glow(tag, on, color="#FF5FA8"):
    for o in bpy.context.scene.objects:
        if o.get("boss") == tag and o.get("grp") == "wheel":
            o.data.materials[0] = toon_mat(o["hex"], emit=color if on else None)


def setup(w, h, bg="#EFE2C8", floor_hex="#EDDCB8"):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.taa_render_samples = 24
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    wn = sc.world.node_tree
    for n in list(wn.nodes):
        wn.nodes.remove(n)
    bg_n = wn.nodes.new("ShaderNodeBackground")
    bg_n.name = "BG"
    wo = wn.nodes.new("ShaderNodeOutputWorld")
    wn.links.new(bg_n.outputs["Background"], wo.inputs["Surface"])
    bg_n.inputs["Color"].default_value = (*hex_to_lin(bg), 1)
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    for ls in list(fs.linesets):
        fs.linesets.remove(ls)
    ls = fs.linesets.new("outline")
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_by_collection = True
    col = bpy.data.collections.new("_noline")
    sc.collection.children.link(col)
    ls.collection = col
    ls.collection_negation = "EXCLUSIVE"
    ls.linestyle.color = (0.16, 0.10, 0.08)
    ls.linestyle.thickness = 2.6
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.001))
    fl = bpy.context.active_object
    fl.name = "_floor"
    for c in fl.users_collection:
        c.objects.unlink(fl)
    col.objects.link(fl)
    fl.data.materials.append(mat("floor", floor_hex))
    fl["boss"] = "studio"
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 6), rotation=(R(48), 0, R(32)))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.data.angle = R(3)
    sun.name = "_sun"
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "_cam"
    sc.camera = cam
    cam.data.lens = 60
    return cam


def set_bg(hexv):
    bpy.context.scene.world.node_tree.nodes["BG"].inputs["Color"].default_value = (*hex_to_lin(hexv), 1)


def res(w, h):
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = w, h


def noline(objs):
    col = bpy.data.collections["_noline"]
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)


def show(tags, hide_grps=()):
    """Montre seulement les objets dont boss ∈ tags, sauf les groupes masqués ('A:p2', 'gum_l'…)."""
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        t = o.get("boss")
        vis = t in tags
        if vis and (o.get("grp") in hide_grps or f"{t}:{o.get('grp')}" in hide_grps):
            vis = False
        o.hide_render = not vis


def aim(cam, target, az, el, dist, lens=60):
    cam.data.type = "PERSP"
    cam.data.sensor_fit = "AUTO"
    cam.data.lens = lens
    lib.aim(cam, target, az, el, dist)


def render(name):
    p = os.path.join(RAW, name + ".png")
    bpy.context.scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("[render]", p)


# ================================================================ poses (rotations en espace armature autour de la tête d'os)
# repères : +X = gauche du perso, −Y = devant. ('X', +) penche vers l'avant ; jambe en avant = ('X', −) ;
# bras gauche vers le bas = ('Y', +) ; bras droit vers le bas = ('Y', −) ; bras vers l'avant : gauche ('Z', −), droit ('Z', +).
def stance_A(a):   # poids sur le patin gauche, bassin cassé, patin droit devant sur le frein, bras tendu à fond, menton levé
    P(a, ("m", "hips", (0.06, 0, 0)), ("hips", "Y", 7), ("hips", "Z", -8),
      ("upperleg.l", "Y", -14), ("lowerleg.l", "Y", 4), ("upperleg.r", "Y", 2), ("upperleg.r", "X", -26), ("lowerleg.r", "X", 18),
      ("foot.r", "X", 26), ("spine", "Y", -9), ("chest", "Y", -4), ("chest", "X", -9), ("chest", "Z", 16),
      ("upperarm.l", "Y", 55), ("upperarm.l", "Z", 22), ("lowerarm.l", "Y", 78), ("lowerarm.l", "Z", 20),
      ("upperarm.r", "Z", 70), ("upperarm.r", "Y", 6),
      ("head", "X", -14), ("head", "Z", -18), ("head", "Y", 8))


def stance_B(a):   # bras ouverts en V : « bienvenue sur MA piste »
    P(a, ("upperleg.l", "Y", -9), ("upperleg.r", "Y", 9), ("chest", "X", -6),
      ("upperarm.l", "Y", -28), ("upperarm.l", "Z", -18), ("lowerarm.l", "Y", -25),
      ("upperarm.r", "Y", 28), ("upperarm.r", "Z", 18), ("lowerarm.r", "Y", 25),
      ("head", "X", -8), ("head", "Z", 8))


def stance_C(a):   # couchée sur l'élan, une jambe devant, bras en arrière
    P(a, ("hips", "X", 15), ("spine", "X", 14), ("chest", "X", 10), ("head", "X", -36),
      ("upperleg.l", "X", -48), ("lowerleg.l", "X", 62), ("foot.l", "X", -28),
      ("upperleg.r", "X", 12), ("lowerleg.r", "X", 28), ("foot.r", "X", -12),
      ("upperarm.l", "Y", 55), ("upperarm.l", "Z", 55), ("upperarm.r", "Y", -55), ("upperarm.r", "Z", -55))


def dash_antic_A(a):   # sur la margelle, accroupie, poids en arrière, bras armés, bulle énorme = le minuteur
    P(a, ("hips", "X", 20), ("upperleg.l", "X", -72), ("upperleg.r", "X", -40), ("upperleg.r", "Y", 10),
      ("lowerleg.l", "X", 92), ("lowerleg.r", "X", 80), ("foot.l", "X", -22), ("foot.r", "X", -36),
      ("spine", "X", 22), ("chest", "X", 12), ("chest", "Z", 18), ("head", "X", -42),
      ("upperarm.l", "Y", 40), ("upperarm.l", "Z", 70), ("lowerarm.l", "Z", 20),
      ("upperarm.r", "Y", -35), ("upperarm.r", "Z", 35), ("lowerarm.r", "Z", 60))


def dash_impact_A(a):  # couchée sur l'élan, épaulière gauche devant, jambe droite tendue derrière
    P(a, ("hips", "X", 32), ("hips", "Z", -25),
      ("upperleg.l", "X", -62), ("lowerleg.l", "X", 72), ("foot.l", "X", -12),
      ("upperleg.r", "X", 42), ("lowerleg.r", "X", 22),
      ("spine", "X", 18), ("chest", "X", 10), ("chest", "Z", -22), ("head", "X", -46), ("head", "Z", 15),
      ("upperarm.l", "Y", 72), ("upperarm.l", "Z", -55), ("lowerarm.l", "Z", -20),
      ("upperarm.r", "Y", -48), ("upperarm.r", "Z", -70), ("lowerarm.r", "Z", 10))


def phase_A(a):  # fin du lancer du casque : bras droit fouetté devant, buste vrillé, jambe gauche d'appui, cri
    P(a, ("upperleg.l", "X", -30), ("lowerleg.l", "X", 30), ("upperleg.r", "X", 30), ("lowerleg.r", "X", 20),
      ("hips", "Z", -20), ("spine", "X", 14), ("chest", "Z", -30), ("chest", "X", 10), ("head", "X", -20), ("head", "Z", 20),
      ("upperarm.r", "Z", 85), ("upperarm.r", "Y", 10), ("lowerarm.r", "Z", 10),
      ("upperarm.l", "Z", 50), ("upperarm.l", "Y", 20), ("lowerarm.l", "Z", 30))


def lace_A(a):  # étourdie après le lancer : sur un patin, l'autre levé devant elle, les deux mains sur le lacet
    P(a, ("upperleg.l", "X", -95), ("lowerleg.l", "X", 55), ("foot.l", "X", -20), ("upperleg.r", "Y", 4),
      ("spine", "X", 24), ("chest", "X", 16), ("head", "X", 26), ("head", "Z", 10),
      ("upperarm.l", "Y", 62), ("upperarm.l", "Z", -42), ("lowerarm.l", "Z", -25),
      ("upperarm.r", "Y", -62), ("upperarm.r", "Z", 55), ("lowerarm.r", "Z", 35))


STANCES = {"A": stance_A, "B": stance_B, "C": stance_C}

# ================================================================ construction
A = build_A()
B = build_B()
C = build_C()
TARGET = {"A": 2.1, "B": 1.9, "C": 2.15}       # × la hauteur du héros (phase 1, au repos)
for bb in (A, B, C):
    bb.autoscale(TARGET[bb.tag])
HERO = build_hero()
build_pool()

cam = setup(760, 980)
toonify_all()
FLOOR = bpy.data.objects["_floor"]


def pose(bb, fn, x=0.0, y=0.0, z=0.0, rotz=0.0, hide=("p2", "gum_l")):
    pose_reset(bb.arm)
    bb.place(x, y, z, rotz)
    fn(bb.arm)
    bb.ground(z, hide)


if "debug" in ONLY:   # pièces isolées loin du corps (détection des pièces mal placées)
    dg = bpy.context.evaluated_depsgraph_get()
    for bb in (A,):
        pose(bb, STANCES[bb.tag])
        for o in bb.parts:
            ev = o.evaluated_get(dg)
            vs = [o.matrix_world @ v.co for v in ev.to_mesh().vertices]
            c = sum(vs, Vector()) / len(vs)
            ext = max((v - c).length for v in vs)
            print(f"[part] {o.name:28s} c=({c.x:+.2f},{c.y:+.2f},{c.z:+.2f}) r={ext:.2f}")

if "turn" in ONLY:
    FLOOR.hide_render = False
    for bb in (A, B, C):
        pose(bb, STANCES[bb.tag])
        show({bb.tag, "studio"}, hide_grps=("p2", "gum_l"))
        for az, lab in ((0, "front"), (75 if bb.tag == "C" else 35, "three4"), (180, "back")):
            aim(cam, (0, 0, 2.2), az, 6, 11.8)
            render(f"turn_{bb.tag}_{lab}")

if "lineup" in ONLY:
    res(2400, 1150)
    xs = {"hero": -5.2, "A": -1.9, "B": 1.6, "C": 5.0}
    for bb in (A, B, C):
        pose(bb, STANCES[bb.tag], x=xs[bb.tag], rotz=-55 if bb.tag == "C" else 0)
    pose_reset(HERO)
    HERO.animation_data.action = bpy.data.actions.get("idle")
    bpy.context.scene.frame_set(5)
    HERO.location = (xs["hero"], 0, 0)
    WM = mat("lineup_wall", "#DCCDB0")
    INKM = mat("lineup_ink", "#5A4636")
    wall = [set_obj(box("_wall", (0, 1.8, 3.2), (16, 0.05, 6.4), WM, bevel=0), "lineup")]
    for k in range(0, 11):
        hgt = HERO_H * k / 4
        th = 0.05 if k % 2 == 0 else 0.018
        wall.append(set_obj(box(f"_tick{k}", (0, 1.76, hgt), (16, 0.02, th), INKM, bevel=0), "lineup"))
        if k % 2 == 0 and k:
            wall.append(set_obj(text_mesh(f"_lbl{k}", f"{k / 4:g}x", (-7.3, 1.74, hgt + 0.17), 0.28, INKM), "lineup"))
    toonify_all()
    noline(wall)
    show({"A", "B", "C", "hero", "lineup", "studio"}, hide_grps=("p2", "gum_l"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 16.0
    cam.location = (0, -30, 3.3)
    cam.rotation_euler = (R(90), 0, 0)
    render("lineup")
    # silhouettes noires (la forme seule : triangle / cercle / coin se lisent-ils ?)
    show({"A", "B", "C", "hero"}, hide_grps=("p2", "gum_l"))
    sil = toon_mat("#000000", emit="#1E1714")
    saved = {}
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not o.hide_render:
            saved[o.name] = o.data.materials[0]
            o.data.materials[0] = sil
    set_bg("#F6EEDE")
    bpy.context.scene.render.use_freestyle = False
    render("lineup_sil")
    bpy.context.scene.render.use_freestyle = True
    for n, m in saved.items():
        bpy.data.objects[n].data.materials[0] = m
    set_bg("#EFE2C8")
    for bb in (A, B, C):
        z0, z1 = bb.zrange()
        dg = bpy.context.evaluated_depsgraph_get()
        tris = sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons) for o in bb.parts)
        print(f"[taille] {bb.tag}: {z1 - z0:.2f} u = {(z1 - z0) / HERO_H:.2f} x héros (posé) · blocage {tris} triangles (toutes variantes)")
    z0, z1 = A.zrange(hide=("p1", "gum_l"))
    print(f"[taille] A phase 2: {z1 - z0:.2f} u = {(z1 - z0) / HERO_H:.2f} x héros (posé)")


# ---- test téléphone : caméra du jeu (RTVIEW : 45° vertical, 6,5 m derrière, 3,6 m au-dessus, 2 m à droite, visée à 0,62)
def game_cam(hero_p, boss_p, w=1830, h=824):
    res(w, h)
    hp, bp = Vector(hero_p), Vector(boss_p)
    ax = bp - hp
    ax.z = 0
    ax.normalize()
    right = ax.cross(Vector((0, 0, 1)))
    cam.data.type = "PERSP"
    cam.location = hp - ax * 6.5 + right * 2.0 + Vector((0, 0, 3.6))
    tgt = hp + (bp - hp) * 0.62
    tgt.z = hp.z - 0.4
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = R(45)


def px_height(bb):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    ys = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bb.parts:
        if o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        for v in ev.to_mesh().vertices:
            ys.append(world_to_camera_view(sc, cam, o.matrix_world @ v.co).y)
    return (max(ys) - min(ys)) * 412


if "phone" in ONLY:
    FLOOR.hide_render = True
    set_bg("#26304A")
    for bb in (A, B, C):
        for dist, lab in ((7.5, "near"), (13.0, "far")):
            hero_p = (-dist / 2 + 1.0, 0.5, -1.2)
            boss_p = (dist / 2 + 1.0, 0.5, -1.2)
            pose(bb, STANCES[bb.tag], x=boss_p[0], y=boss_p[1], z=-1.2, rotz=-90)
            HERO.location = hero_p
            HERO.rotation_euler = (0, 0, R(90))
            pose_reset(HERO)
            HERO.animation_data.action = bpy.data.actions.get("idle")
            bpy.context.scene.frame_set(5)
            show({bb.tag, "hero", "pool"}, hide_grps=("p2", "gum_l"))
            game_cam(hero_p, boss_p)
            px = px_height(bb)
            print(f"[phone] {bb.tag} {lab}: boss = {px:.0f} px de haut sur 412")
            with open(os.path.join(RAW, "phone_px.txt"), "a" if (bb.tag, lab) != ("A", "near") else "w", encoding="utf-8") as fpx:
                fpx.write(f"{bb.tag}_{lab} {px:.0f}\n")
            render(f"phone_{bb.tag}_{lab}")
            HERO.animation_data.action = None

# ---- développement de la direction retenue (A) : dash, transition de phase, étourdissement, phase 2
if "dev" in ONLY:
    FLOOR.hide_render = True
    set_bg("#26304A")
    res(1400, 1000)
    AL = mat("alert", "#FFE14D")
    ALD = mat("alert_dim", "#C9A03A")
    lane = []
    L0, L1, ly = 11.6, 0.6, 0.5
    for s in (1, -1):
        lane.append(set_obj(box(f"_lanerail{s}", ((L0 + L1) / 2, ly + 0.95 * s, -1.188), (L0 - L1, 0.14, 0.012), AL, bevel=0), "lane"))
    for k in range(7):
        cx = L0 - 1.0 - k * 1.5
        m = AL if k < 4 else ALD
        for s in (1, -1):   # chevron « < » : pointe vers le héros (−X)
            o = box(f"_chev{k}{s}", (cx, ly + 0.30 * s, -1.186), (1.0, 0.22, 0.012), m, bevel=0, rot=(0, 0, R(37 * s)))
            lane.append(set_obj(o, "lane" if k < 4 else "lane_dim"))
    toonify_all()
    noline(lane)
    # 1 · anticipation : sur la margelle du grand bain, accroupie, bulle énorme ; au sol, le couloir se remplit
    pose(A, dash_antic_A, x=13.0, y=ly, z=0.0, rotz=-90, hide=("p2", "gum_s"))
    HERO.location = (0.6, ly + 0.3, -1.2)
    HERO.rotation_euler = (0, 0, R(90))
    pose_reset(HERO)
    show({"A", "pool", "lane", "lane_dim", "hero"}, hide_grps=("A:p2", "gum_s"))
    aim(cam, (11.0, ly, 1.4), -84, 7, 9.5, lens=26)    # contre-plongée depuis le fond du bassin : le couloir mène à elle
    render("dev_dash_antic")
    HERO.animation_data.action = bpy.data.actions.get("idle")
    bpy.context.scene.frame_set(5)
    game_cam((0.6, ly + 0.3, -1.2), (13.0, ly, 0.0))         # la même alerte, vue par la caméra du jeu
    render("phone_A_alert")
    HERO.animation_data.action = None
    res(1400, 1000)
    # 2 · impact, vu par la caméra du jeu : couchée sur l'élan, épaulière devant ; derrière elle, ses roues ont laissé
    #     des traces de gomme sur le carrelage (elles restent jusqu'à la fin du combat : idée du directeur artistique)
    pose(A, dash_impact_A, x=3.6, y=ly, z=-1.2, rotz=-90, hide=("p2", "gum_l", "gum_s"))
    fx = []
    GM = mat("rubber", "#4A3A3C")
    for s in (1, -1):
        for k in range(2):
            fx.append(set_obj(box(f"_skid{s}{k}", (8.4, ly + s * (0.42 + 0.26 * k), -1.19), (9.0, 0.11, 0.008), GM, bevel=0), "fx"))
    for k in range(6):
        a = R(160 + k * 30)
        o = cone(f"_spark{k}", (0, 0, 0), 0.05, 0.0, 0.40 + 0.12 * (k % 3), mat("spark", "#FFF1C2"), seg=4)
        o.location = (4.9 + 0.3 * math.cos(a), ly + 0.6 * math.sin(a), -1.1)
        o.rotation_euler = (R(65), 0, a + R(90))
        fx.append(set_obj(o, "fx"))
    toonify_all()
    noline(fx)
    pose_reset(HERO)
    HERO.animation_data.action = bpy.data.actions.get("hit")
    bpy.context.scene.frame_set(6)
    HERO.location = (2.2, ly - 1.0, -1.2)      # elle l'accroche de l'épaule : il est projeté sur le côté
    HERO.rotation_euler = (0, 0, R(60))
    show({"A", "pool", "hero", "fx", "lane"}, hide_grps=("A:p2", "gum_l", "gum_s"))
    game_cam((-1.5, ly - 1.4, -1.2), (3.6, ly, -1.2))   # caméra du jeu, prise juste avant que le héros ne recule
    render("dev_dash_impact")
    HERO.animation_data.action = None
    # 3 · transition de phase : elle arrache son casque et te le lance (il devient un objet du décor), roues allumées
    res(1400, 1000)
    pose(A, phase_A, x=4.2, y=ly, z=-1.2, rotz=-90, hide=("p1", "gum_l", "gum_s"))
    pose_reset(HERO)
    HERO.location = (0.2, ly + 0.4, -1.2)
    HERO.rotation_euler = (0, 0, R(90))
    dg = bpy.context.evaluated_depsgraph_get()
    fly = []
    for o in A.parts:
        if o.get("grp") == "p1":
            ev = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev)
            c = bpy.data.objects.new("_fly_" + o.name, me)
            bpy.context.collection.objects.link(c)
            c.matrix_world = o.matrix_world.copy()
            c.data.materials.clear()
            c.data.materials.append(o.data.materials[0])
            c["hex"] = o["hex"]
            fly.append(set_obj(c, "fly"))
    hc = A.arm.matrix_world @ A.arm.pose.bones["head"].head
    pivot = hc + Vector((0, 0, 0.6))
    Mfly = Matrix.Translation(Vector((-2.3, 0.1, -0.5))) @ Matrix.Translation(pivot) @ Matrix.Rotation(R(-25), 4, "Y") @ \
        Matrix.Rotation(R(30), 4, "Z") @ Matrix.Translation(-pivot)    # en vol vers le héros, étoile de face
    for c in fly:
        c.matrix_world = Mfly @ c.matrix_world
    spin = []
    for k in range(3):   # trois arcs de rotation autour du casque (pas d'éclats d'étoiles)
        t = torus(f"_spin{k}", (0, 0, 0), 0.75 + 0.12 * k, 0.025, mat("spin", "#FFF1C2"))
        t.location = pivot + Vector((-2.3, 0.1, -0.5))
        t.rotation_euler = (R(80), R(10 * k), R(30))
        t.scale = (1, 1, 1)
        spin.append(set_obj(t, "fly2"))
    glow("A", True)
    toonify_all()
    noline(spin)
    show({"A", "pool", "fly", "fly2", "hero"}, hide_grps=("A:p1", "gum_l", "gum_s"))
    aim(cam, (2.4, ly, 1.8), 302, 6, 12.0, lens=36)
    render("dev_phase_transition")
    wheels = [p for p in A.parts if p.get("grp") == "wheel"]
    # 4 · phase 2 en pied (roues allumées, lunettes miroir, bandeau) : face et dos
    res(760, 980)
    pose(A, stance_A, x=4.0, y=ly, z=-1.2, rotz=0, hide=("p1", "gum_l", "gum_s"))
    show({"A", "pool"}, hide_grps=("A:p1", "gum_l", "gum_s"))
    aim(cam, (4.0, ly, 1.0), 0, 6, 11.8)
    render("dev_phase2_front")
    aim(cam, (4.0, ly, 1.0), 180, 6, 11.8)
    render("dev_phase2_back")
    pose(A, stance_A, x=4.75, y=0.5, z=-1.2, rotz=-90, hide=("p1", "gum_l", "gum_s"))   # phase 2 vue par la caméra du jeu
    HERO.location = (-2.75, 0.5, -1.2)
    HERO.rotation_euler = (0, 0, R(90))
    pose_reset(HERO)
    HERO.animation_data.action = bpy.data.actions.get("idle")
    bpy.context.scene.frame_set(5)
    show({"A", "pool", "hero"}, hide_grps=("A:p1", "gum_l", "gum_s"))
    game_cam((-2.75, 0.5, -1.2), (4.75, 0.5, -1.2))
    render("phone_A_p2")
    HERO.animation_data.action = None
    glow("A", False)
    # 5 · fenêtre d'étourdissement : genou à terre, elle relace son patin
    res(1000, 1000)
    pose(A, lace_A, x=4.0, y=ly, z=-1.2, rotz=-90, hide=("p2", "gum_l", "gum_s"))
    show({"A", "pool"}, hide_grps=("A:p2", "gum_l", "gum_s"))
    aim(cam, (4.0, ly, 0.6), 25, 8, 10.5, lens=45)
    render("dev_stun_lace")

if "face" in ONLY:
    FLOOR.hide_render = True
    set_bg("#EFE2C8")
    res(700, 700)
    pose(A, stance_A)
    hp = A.arm.matrix_world @ A.arm.pose.bones["head"].head
    for lab, hide in (("smug", ("A:p2", "gum_l")), ("bubble", ("A:p2", "gum_s")), ("p2", ("A:p1", "gum_l", "gum_s"))):
        show({"A"}, hide_grps=hide)
        aim(cam, (hp.x, hp.y - 0.2, hp.z + 0.55), -12, 2, 4.4)
        render(f"face_{lab}")

print("[concept_rhonda] ok")
