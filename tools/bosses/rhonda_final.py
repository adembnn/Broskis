"""Rink Rat Rhonda · MODÈLE FINAL (fiche #16, boss du chapitre 2, direction A « Jammer Queen »).

Corps lisse unique (union voxel + QuadriFlow, model_kit), détails durs posés sur la peau, décalques peints (textes « 77 »,
« RINK RAT », « RR », lacets, autocollants, visage) cuits dans un atlas 1024, squelette KayKit Rig_Medium aux proportions
retouchées SANS changer l'orientation d'un seul os (jambes longues, épaules larges : les clips du pack restent justes).

    blender --background --python tools/bosses/rhonda_final.py -- --stage body|detail|model [--size 1024]
    blender --background --python tools/bosses/rhonda_final.py -- --stage regrade [--hue 6 --sat 1.1 --boost 0.85]
    (rig + animation : tools/bosses/rhonda_anim.py, qui relit le .blend produit par --stage model)

Sorties : assets-src/bosses/rhonda/ (atlas, items.json), tools/bosses/_cache/rhonda/rhonda_model.blend (non commité),
aperçus reports/bosses/final/rhonda/.
Unités : celles du rig KayKit (pieds/roues à z = 0, face vers -Y, gauche du perso = +X). L'échelle de boss vient à la fin.
"""
import bpy, bmesh, math, os, sys, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_kit as mk  # noqa: E402
import texture_bake as tb  # noqa: E402

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d=None: ARGV[ARGV.index(k) + 1] if k in ARGV else d
STAGE = opt("--stage", "model")
SIZE = int(opt("--size", "1024"))
OUT = os.path.join(mk.REPO, "assets-src", "bosses", "rhonda")
PREV = os.path.join(mk.REPO, "reports", "bosses", "final", "rhonda")
WORK = os.path.join(mk.CACHE, "rhonda")
for d in (OUT, PREV, WORK):
    os.makedirs(d, exist_ok=True)
R = math.radians
LIN = mk.lib.hex_to_lin

# couleur du grade (compensation du rendu du jeu) : réglée sur captures moteur (voir README-model, « Compensation »)
GRADE = dict(hue=float(opt("--hue", "0")), sat=float(opt("--sat", "1.05")), boost=float(opt("--boost", "1.0")),
             enc=float(opt("--enc", "1.0")), lift=float(opt("--lift", "0.0")),
             shade=float(opt("--shade", "0.80")), hi=float(opt("--hi", "1.08")))


def _box(x, r):
    """Flou boîte séparable (numpy, sommes cumulées) : lisse l'AO bruitée avant de la seuiller en aplats."""
    for ax in (0, 1):
        c = np.cumsum(np.pad(x, [(r + 1, r) if a == ax else (0, 0) for a in range(x.ndim)], mode="edge"), axis=ax)
        hi_, lo_ = [slice(None)] * x.ndim, [slice(None)] * x.ndim
        hi_[ax], lo_[ax] = slice(2 * r + 1, None), slice(None, -(2 * r + 1))
        x = (c[tuple(hi_)] - c[tuple(lo_)]) / (2 * r + 1)
    return x


def compose_cel(A, AO, UP, g):
    """« Cel peint » (direction A de la planche concept) : albédo en aplats, lumière peinte en 3 bandes NETTES
    (ombre froide sous les formes et dans les creux / ton de base / reflet chaud sur le dessus), sans bruit,
    sans saleté ni usure. Le moteur ajoute sa propre lumière douce par-dessus : la peinture reste discrète."""
    sm = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
    ao = _box(np.clip(AO, 0, 1), 5)
    up = _box(UP, 1)
    shadow = np.maximum(1 - sm(0.30, 0.34, up), 1 - sm(0.38, 0.43, ao))         # dessous des formes + creux profonds
    high = sm(0.86, 0.89, up) * (1 - shadow)
    cool = np.array((0.84, 0.86, 1.0), dtype=np.float32) * g["shade"]           # ombre : plus sombre, vers le prune
    warm = np.array((1.03, 1.0, 0.95), dtype=np.float32) * g["hi"]
    light = 1.0 + (cool - 1.0) * shadow + (warm - 1.0) * high
    out = A * light * g["boost"]
    out = tb.hue_sat(np.clip(out, 0, 1), g["hue"], g["sat"]).astype(np.float32)
    return g["lift"] + (1 - g["lift"]) * np.clip(out, 0, 1)


def recompose_cel(outdir):
    z = np.load(os.path.join(mk.CACHE, "rhonda_passes.npz"))
    out = compose_cel(z["A"], z["AO"], z["UP"], GRADE)
    path = os.path.join(outdir, "rhonda_albedo.png")
    tb.save_srgb(out, path, GRADE["enc"])
    return path


if STAGE == "regrade":
    if "--variant" in ARGV:        # essai de couleurs : PNG à part, sans toucher au .blend (voir glb-swap-texture.mjs)
        png = recompose_cel(WORK)
        print("[regrade] variante", png, GRADE, flush=True)
        sys.stdout.flush()
        os._exit(0)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "rhonda_model.blend"))
    png = recompose_cel(OUT)
    for im in bpy.data.images:
        if im.name.endswith("_albedo"):
            im.filepath = png
            im.reload()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "rhonda_model.blend"))
    print("[regrade]", GRADE, flush=True)
    sys.stdout.flush()
    os._exit(0)

# ====================================================================================== proportions (retouche du squelette)
# Jambes longues (tibia x1,75, cuisse x1,45), buste x1,1, épaules x1,3, bras x1,1 ; tout le perso monte de LIFT (les patins
# sont SOUS le pied). Chaque os garde EXACTEMENT son orientation de repos (seules la position de sa tête et sa longueur
# changent) : les rotations absolues des clips glTF du pack restent donc valides, et le moteur recale hips.position
# (fitClipToRig). Les clips du corps sont de toute façon recuits par rhonda_anim.py.
LIFT, SHIN, THIGH, TORSO, SH, ARM, HIPW = 0.30, 1.75, 1.45, 1.10, 1.30, 1.10, 1.06
ANKLE, KNEE, HIPJ = 0.145, 0.292, 0.519


def F(p):
    x, y, z = p
    if z <= ANKLE:
        z2 = z
    elif z <= KNEE:
        z2 = ANKLE + (z - ANKLE) * SHIN
    elif z <= HIPJ:
        z2 = ANKLE + (KNEE - ANKLE) * SHIN + (z - KNEE) * THIGH
    else:
        z2 = ANKLE + (KNEE - ANKLE) * SHIN + (HIPJ - KNEE) * THIGH + (z - HIPJ) * TORSO
    ax, sg = abs(x), (1 if x >= 0 else -1)
    t = min(1.0, max(0.0, (z - 0.80) / 0.15))          # bassin -> épaules : transition douce de la largeur
    up = 0.212 * SH + (ax - 0.212) * ARM if ax > 0.212 else ax * SH
    ax2 = ax * HIPW * (1 - t) + up * t
    return Vector((sg * ax2, y, z2 + LIFT))


def retarget(arm, ref):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    snap = {b.name: (b.head.copy(), b.tail.copy(), b.matrix.copy()) for b in eb}
    for b in eb:
        b.use_connect = False
    for b in eb:
        if b.name == "root":
            continue
        h, t, M = snap[b.name]
        nh, nt = F(h), F(t)
        M2 = M.copy()
        M2.translation = nh
        b.matrix = M2
        b.length = max((nt - nh).length, 0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    worst = 0.0
    for n_, b in arm.data.bones.items():
        A, B = b.matrix_local.to_3x3(), snap[n_][2].to_3x3()
        worst = max(worst, max(abs(A[i][j] - B[i][j]) for i in range(3) for j in range(3)))
    print(f"[retarget] orientation des os : écart max {worst:.2e} (doit être ~0)", flush=True)
    # le mesh de référence des poids (Barbarian KayKit) suit les nouvelles proportions
    bpy.ops.object.select_all(action="DESELECT")
    ref.select_set(True)
    bpy.context.view_layer.objects.active = ref
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for v in ref.data.vertices:
        v.co = F(v.co)
    ref.data.update()


class RhondaKit(mk.Kit):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        retarget(self.arm, self.ref)
        self.J = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in self.arm.data.bones}


kit = RhondaKit("rhonda", voxel=0.0105)
J = kit.J
for n in ("hips", "spine", "chest", "head", "upperleg.l", "lowerleg.l", "foot.l", "toes.l", "upperarm.l", "lowerarm.l", "wrist.l", "hand.l"):
    h, t = J[n]
    print(f"[joint] {n:12s} ({h.x:+.3f},{h.y:+.3f},{h.z:+.3f}) -> ({t.x:+.3f},{t.y:+.3f},{t.z:+.3f})")
HIPZ = J["upperleg.l"][0].z          # articulation de hanche
KNEEZ = J["lowerleg.l"][0].z
ANKZ = J["foot.l"][0].z
SHZ = J["upperarm.l"][0].z           # épaule
LX = J["upperleg.l"][0].x            # écart des jambes
SHX = J["upperarm.l"][0].x
ELX = J["lowerarm.l"][0].x
WRX = J["wrist.l"][0].x
HANDX = J["hand.l"][0].x
HEADZ = J["head"][0].z
print(f"[joint] hanche {HIPZ:.3f} genou {KNEEZ:.3f} cheville {ANKZ:.3f} épaule {SHZ:.3f} tête {HEADZ:.3f}", flush=True)

# ====================================================================================== matières peintes (12 au plus)
# (ombre décalée vers le froid/prune, base, lumière chaude) ; albédos clairs/moyens : le jeu écrase les sombres
Rg = kit.region
# CEL (retour d'Adem, « la vibe cartoon est partie ») : seule la couleur du MILIEU sert, en aplat (pas de bruit,
# tissage, grain de cuir ni brins) ; l'ombre et le reflet sont des bandes nettes posées par compose_cel.
Rg("skin", "skin", ("#A8664E", "#C48A64", "#E2A878"), scale=16.0)
Rg("jersey", "fabric", ("#8E2457", "#D63CA8", "#E0538A"), scale=70.0)
Rg("cream", "paint", ("#D8C3B4", "#F6E8D0", "#FFF8EA"), scale=10.0)
Rg("choc", "leather", ("#6B3A33", "#8E4E2C", "#A8683F"), scale=26.0)
Rg("hair", "fur", ("#5A3038", "#66341F", "#8E5034"), scale=55.0)
Rg("pink", "paint", ("#C8417C", "#F0588F", "#FF86B0"), scale=12.0)
Rg("teal", "plain", ("#2E8A93", "#3FB6AE", "#6FD3C9"), scale=14.0)
Rg("steel", "metal", ("#8E8AA3", "#B4B8C2", "#DADDE4"), scale=30.0)
Rg("white", "fabric", ("#C9C3D6", "#F6F1EA", "#FFFFFF"), scale=60.0)
Rg("ink", "paint", ("#3A2830", "#4A3238", "#5E4248"), scale=8.0)
Rg("tan", "leather", ("#A8703F", "#D7A26C", "#EBC08C"), scale=24.0)
Rg("glow", "plain", ("#FF8CC8", "#FFB8DE", "#FFEAF6"), scale=8.0)
if "--grain" not in ARGV:
    tb.region_color = lambda b, spec, tc: tb.hex_lin(spec["colors"][1])       # aplat (le kit n'est pas modifié)
SKIN, JER, CREAM, CHOC, HAIR, PINK, TEAL, STEEL, WHITE, INK, TAN, GLOW = (kit.rid(n) for n in (
    "skin", "jersey", "cream", "choc", "hair", "pink", "teal", "steel", "white", "ink", "tan", "glow"))
# couleurs directes (attribut pcol) pour les petites pièces : pas de région en plus
PC_HEX = dict(jerd="#A8288A", mustard="#F2B530", tape="#A3A7B0", orange="#EE7A32", mirror="#8FE3EE", bubble="#FF9CC2",
              lid="#58B9C9", freck="#A86A52", guard="#FF7FB0", white="#FBF7F0", ink="#3A2830", cream="#F4E9D8",
              choc="#8A5236", pink="#F0588F", teal="#3FB6AE", steel="#B4B8C2", jersey="#D63CA8", lips="#B0605A")
for g in ("body", "head", "p1helmet", "p2shades", "p1wheels", "p2wheels", "skateR"):
    kit.group(g)

V, C, D = kit.vol, kit.cut, kit.det
PC = D.bm.verts.layers.float_color.new("pcol")
ITEM_W, ITEM_TAG = {}, {}


def new_item(group, tag=None, w=None):
    it = kit.item_geo(None, group)
    if tag:
        ITEM_TAG[it] = tag
    if w:
        ITEM_W[it] = w
    return it


def paint(n0, key):
    lin = LIN(PC_HEX[key])
    D.bm.verts.ensure_lookup_table()
    for i in range(n0, len(D.bm.verts)):
        D.bm.verts[i][PC] = (*lin, 1.0)


def nv():
    return len(D.bm.verts)


# ====================================================================================== VOLUMES (corps lisse)
# ---- bassin, short de derby moulant, taille fine, cage thoracique en V, maillot
V.blob((0, 0.015, HIPZ + 0.02), (0.255, 0.20, 0.16), CHOC)                                     # bassin (short)
V.blob((0.105, 0.075, HIPZ - 0.01), (0.135, 0.12, 0.13), CHOC, mirror=True)                     # fessiers (short)
# buste d'un seul tenant (tube à section ovale : large en X) : taille fine -> cage en V -> épaules
V.limb([(0, 0.01, HIPZ + 0.06), (0, 0.0, HIPZ + 0.22), (0, -0.01, SHZ - 0.27), (0, 0.0, SHZ - 0.10), (0, 0.015, SHZ + 0.04)],
       [0.165, 0.152, 0.185, 0.205, 0.17], JER, sides=28, per_seg=6, aspect=1.42)
V.blob((0, -0.05, SHZ - 0.12), (0.25, 0.15, 0.12), JER)                                         # poitrine (sobre)
V.blob((0, 0.06, SHZ - 0.07), (0.27, 0.13, 0.20), JER)                                          # dos (dorsaux)
V.limb([(0, 0.0, SHZ + 0.06), (0, -0.008, SHZ + 0.17), (0, -0.02, HEADZ + 0.10)], [0.088, 0.082, 0.085], SKIN)   # cou
# ---- bras : manche courte, biceps, coudière, avant-bras, protège-poignet (pièce), mains
V.blob((SHX + 0.06, 0.0, SHZ - 0.005), (0.125, 0.13, 0.125), JER, mirror=True)                  # épaule dans la manche
V.limb([(SHX + 0.02, 0.0, SHZ), (SHX + 0.15, 0.005, SHZ)], [0.118, 0.11], JER, mirror=True)     # manche
V.limb([(SHX + 0.10, 0.0, SHZ), (SHX + 0.19, 0.008, SHZ + 0.006), (ELX - 0.01, 0.014, SHZ)], [0.092, 0.10, 0.082], SKIN, mirror=True)
V.blob((ELX + 0.005, 0.02, SHZ), (0.082, 0.098, 0.096), CHOC, mirror=True)                      # coudière
V.limb([(ELX + 0.03, 0.012, SHZ), (ELX + 0.13, 0.006, SHZ + 0.004), (WRX + 0.01, 0.0, SHZ)], [0.08, 0.084, 0.064], SKIN, mirror=True)
for s in (1, -1):
    hx = HANDX
    V.blob((s * (hx + 0.005), 0.0, SHZ - 0.004), (0.078, 0.064, 0.082), SKIN)                   # paume
    V.limb([(s * (hx - 0.03), -0.055, SHZ - 0.01), (s * (hx + 0.02), -0.088, SHZ - 0.012), (s * (hx + 0.065), -0.08, SHZ - 0.014)],
           [0.03, 0.028, 0.024], SKIN)                                                            # pouce
    if s > 0:      # main gauche : poing fermé (4 jointures + doigts repliés)
        for k in range(4):
            V.blob((hx + 0.075, -0.045 + k * 0.03, SHZ + 0.004), (0.03, 0.017, 0.03), SKIN)
        V.blob((hx + 0.06, 0.0, SHZ - 0.05), (0.045, 0.062, 0.035), SKIN)
    else:          # main droite : index tendu (elle te désigne), les autres repliés
        V.limb([(-(hx + 0.04), -0.045, SHZ + 0.005), (-(hx + 0.12), -0.048, SHZ + 0.005), (-(hx + 0.19), -0.046, SHZ + 0.002)],
               [0.027, 0.025, 0.021], SKIN)
        for k in range(3):
            V.blob((-(hx + 0.07), -0.012 + k * 0.03, SHZ - 0.005), (0.03, 0.017, 0.03), SKIN)
        V.blob((-(hx + 0.055), 0.015, SHZ - 0.05), (0.04, 0.05, 0.032), SKIN)
# ---- jambes : cuisse (peau), jambe de short, genouillère, mollet en chaussette tube
V.limb([(LX, 0.0, HIPZ), (LX, -0.004, HIPZ - 0.16), (LX, -0.008, KNEEZ + 0.04)], [0.135, 0.12, 0.092], SKIN, mirror=True)
V.limb([(LX, 0.006, HIPZ + 0.04), (LX + 0.003, 0.0, HIPZ - 0.10)], [0.148, 0.142], CHOC, mirror=True)
V.blob((LX, -0.055, KNEEZ + 0.005), (0.112, 0.105, 0.098), CHOC, mirror=True)                  # genouillère
V.limb([(LX, -0.004, KNEEZ - 0.02), (LX, 0.004, KNEEZ - 0.12), (LX, 0.014, ANKZ + 0.02)], [0.086, 0.088, 0.072], WHITE, mirror=True)
V.blob((LX, 0.035, KNEEZ - 0.11), (0.075, 0.065, 0.085), WHITE, mirror=True)                    # mollet
# ---- tête : petite, mâchoire carrée, pommettes, nez, oreilles ; cheveux plaqués (phase 2) et chignon haut
HC = Vector((0, -0.012, HEADZ + 0.235))
V.blob(HC + Vector((0, 0.02, 0.02)), (0.19, 0.195, 0.205), SKIN)                                # crâne
V.blob(HC + Vector((0, -0.065, -0.085)), (0.158, 0.135, 0.11), SKIN)                             # mâchoire carrée
V.blob(HC + Vector((0, -0.14, -0.13)), (0.07, 0.055, 0.05), SKIN)                                # menton
V.blob(HC + Vector((0.088, -0.118, -0.03)), (0.07, 0.06, 0.05), SKIN, mirror=True)              # pommettes
V.blob(HC + Vector((0, -0.19, -0.03)), (0.03, 0.034, 0.036), SKIN, sub=5)                        # nez
V.blob(HC + Vector((0, -0.178, 0.01)), (0.022, 0.03, 0.04), SKIN)                                # arête du nez
V.blob(HC + Vector((0.188, 0.0, -0.015)), (0.03, 0.042, 0.056), SKIN, mirror=True)              # oreilles
V.blob(HC + Vector((0, 0.04, 0.06)), (0.202, 0.2, 0.18), HAIR)                                   # cheveux plaqués
V.blob(HC + Vector((0, 0.10, -0.03)), (0.17, 0.12, 0.15), HAIR)                                  # nuque
V.limb([HC + Vector((0, 0.055, 0.16)), HC + Vector((0, 0.06, 0.235))], [0.072, 0.078], HAIR)     # base du chignon
BUN = HC + Vector((0, 0.065, 0.33))
V.blob(BUN, (0.125, 0.115, 0.105), HAIR)
import random
_r = random.Random(7)
for k in range(8):                                                                              # nuage bosselé
    a = k * 2 * math.pi / 8 + _r.uniform(-0.2, 0.2)
    el = _r.uniform(-0.2, 0.9)
    p = BUN + Vector((0.10 * math.cos(a) * math.cos(el), 0.095 * math.sin(a) * math.cos(el), 0.085 * math.sin(el)))
    V.blob(p, 0.062 * _r.uniform(0.85, 1.15), HAIR)
# plis creusés : orbites, sillon de la bouche (sourire en coin relevé à gauche = +X), fossette, plis du short
for s in (1, -1):
    C.blob(HC + Vector((0.074 * s, -0.175, 0.02)), (0.05, 0.028, 0.036), SKIN)
C.limb([HC + Vector((-0.058, -0.168, -0.088)), HC + Vector((-0.01, -0.181, -0.092)), HC + Vector((0.04, -0.176, -0.087)),
        HC + Vector((0.07, -0.162, -0.074))], [0.0085, 0.009, 0.009, 0.0075], SKIN, sides=10, per_seg=3)
C.limb([(-0.20, -0.17, HIPZ - 0.03), (0, -0.2, HIPZ - 0.05), (0.20, -0.17, HIPZ - 0.03)], [0.012] * 3, CHOC, sides=8)
kit.keep_detail(HC + Vector((0, -0.12, -0.02)), 0.17)
for s in (1, -1):
    kit.keep_detail((s * (HANDX + 0.05), -0.02, SHZ), 0.12)

H, L = kit.build_body(target_tris=int(opt("--body-tris", "9000")))


def render_views(objs, prefix, views=((0, 6), (35, 6), (90, 6), (180, 6)), target=(0, 0, 1.25), dist=7.0, size=(560, 760), clay=False):
    import preview
    cam = preview._scene(*size)
    keep = {o.name for o in objs}
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in keep
    m = None
    saved = {}
    if clay:
        m = bpy.data.materials.new("_clay")
        m.use_nodes = True
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = (0.72, 0.64, 0.57, 1)
        bs.inputs["Roughness"].default_value = 0.8
        for o in objs:
            saved[o] = list(o.data.materials)
            o.data.materials.clear()
            o.data.materials.append(m)
    paths = []
    for i, (az, el) in enumerate(views):
        preview.aim(cam, target, az, el, dist)
        p = f"{prefix}_{i}.png"
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    for o, ms in saved.items():
        o.data.materials.clear()
        for mm in ms:
            o.data.materials.append(mm)
    preview.sheet(paths, prefix + ".png", len(paths))
    for p in paths:
        os.remove(p)
    return prefix + ".png"


if STAGE == "body":
    print("[sheet]", render_views([L], os.path.join(WORK, "body_clay"), clay=True, target=(0, 0, 1.3), dist=6.6))
    sys.stdout.flush()
    os._exit(0)

# ====================================================================================== DÉTAILS (pièces dures posées)
S = kit.surf


def ring(c, rx, ry, z, n=18, axis="z"):
    if axis == "z":
        return [(c[0] + rx * math.cos(2 * math.pi * i / n), c[1] + ry * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    # anneau autour de l'axe X (bras) : c = (x, y, z) centre, rx = rayon en y, ry = rayon en z
    return [(c[0], c[1] + rx * math.cos(2 * math.pi * i / n), c[2] + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---- maillot : col rond et ourlet chocolat, deux bandes crème sur la poitrine, liserés de manche
kit.band(ring((0, 0.0), 0.11, 0.105, SHZ + 0.105), 0.045, 0.024, "choc", closed=True, off=-0.004)
kit.band(ring((0, 0.0), 0.215, 0.19, HIPZ + 0.13), 0.05, 0.02, "choc", closed=True, off=-0.004)
# (cel : plus de bandes de poitrine, le « 77 » géant prend la place, comme sur la planche concept)
for s in (1, -1):
    kit.band(ring((s * (SHX + 0.15), 0.004, SHZ), 0.12, 0.12, 0, 16, axis="x"), 0.03, 0.014, "cream", closed=True, off=-0.003)
    kit.band([(s * 0.33, 0.0, HIPZ + 0.09), (s * 0.31, -0.005, HIPZ - 0.02), (s * 0.315, -0.005, HIPZ - 0.10)], 0.036, 0.012,
             "cream", off=-0.003)                                                                   # bandes latérales du short
    # sangles crème de genouillère
    kit.band(ring((s * LX, -0.03), 0.112, 0.105, KNEEZ, 16), 0.04, 0.016, "cream", closed=True, off=-0.002)     # une sangle large
    # chaussettes tube : deux grosses rayures (framboise, sarcelle) lisibles de loin
    for k, reg in enumerate(("jersey", "teal")):
        kit.band(ring((s * LX, 0.006), 0.09, 0.09, KNEEZ - 0.09 - k * 0.042, 16), 0.032, 0.01, reg, closed=True, off=-0.003)
print("[detail] bandes", kit.det_tris(), flush=True)

# ---- protège-poignets framboise foncé + attelle blanche ; coudes : sangle
for s, side in ((1, "l"), (-1, "r")):
    it = new_item("body", f"wristguard_{side}", {f"wrist.{side}": 0.6, f"lowerarm.{side}": 0.4})
    n0 = nv()
    D.limb([(s * (WRX - 0.05), 0.0, SHZ), (s * (WRX + 0.05), 0.0, SHZ)], [0.083, 0.08], JER, sides=16, per_seg=2, item=it)
    paint(n0, "jerd")
    n0 = nv()
    D.box((s * WRX, -0.003, SHZ - 0.082), (0.13, 0.05, 0.022), WHITE, bevel=0.008, item=it)
    paint(n0, "white")

# ---- épaulières de derby géantes (V crème) + seconde coque sur le bras + rebords chocolat + croix de scotch (gauche)
PADS = {}
for s, side in ((1, "l"), (-1, "r")):
    c = Vector((s * 0.43, 0.0, SHZ + 0.135))
    rot = (0, R(-14 * s), 0)
    it = new_item("body", f"pad_{side}", {"chest": 0.55, f"upperarm.{side}": 0.45})
    D.blob(c, (0.285, 0.245, 0.15), CREAM, rot=rot, sub=3, item=it)
    M = Euler(rot).to_matrix()
    n0 = nv()
    D.torus(c + M @ Vector((0, 0, -0.085)), M @ Vector((0, 0, 1)), 0.255, 0.032, CHOC, segs=28, sides=7, item=it, squash=(1.0, 0.86))
    PADS[side] = (c, M)
    it2 = new_item("body", f"pad2_{side}", {f"upperarm.{side}": 1.0})
    c2 = Vector((s * (SHX + 0.325), 0.0, SHZ + 0.025))
    D.blob(c2, (0.13, 0.165, 0.11), CREAM, rot=(0, R(22 * s), 0), sub=2, item=it2)
    M2 = Euler((0, R(22 * s), 0)).to_matrix()
    D.torus(c2 + M2 @ Vector((0, 0, -0.06)), M2 @ Vector((0, 0, 1)), 0.115, 0.022, CHOC, segs=20, sides=6, item=it2, squash=(0.82, 1.0))
c, M = PADS["l"]
for a in (35, -35):
    it = new_item("body", "tape", {"chest": 0.55, "upperarm.l": 0.45})
    top = c + M @ Vector((-0.02, -0.06, 0.15))
    n0 = nv()
    D.box(top, (0.24, 0.055, 0.016), STEEL, rot=(R(-12), R(-14), R(a)), bevel=0.005, item=it)
    paint(n0, "tape")
print("[detail] épaulières", kit.det_tris(), flush=True)

# ---- bandoulière (lacet crème) sur l'épaule gauche + deux patins de location qui pendent (pointures 9 devant, 11 derrière)
STRAP = [(0.22, -0.235, HIPZ + 0.33), (0.29, -0.17, SHZ - 0.02), (0.30, -0.06, SHZ + 0.25), (0.30, 0.07, SHZ + 0.25), (0.29, 0.18, SHZ - 0.02),
         (0.22, 0.25, HIPZ + 0.33)]
it = new_item("body", "strap", {"chest": 1.0})
n0 = nv()
D.limb(STRAP, [0.017] * len(STRAP), CREAM, sides=8, per_seg=4, caps=True, item=it)
paint(n0, "cream")
RENTALS = {}


def rental(tag, top, face):
    """Patin de location : bottine fauve, platine acier, 4 roues orange, étiquette blanche. face = -1 devant (bout vers -Y)."""
    it = new_item("body", tag)
    x, y, z = top
    cz = z - 0.20
    D.box((x, y, cz + 0.02), (0.13, 0.20, 0.17), TAN, bevel=0.045, item=it)             # tige
    D.blob((x, y + 0.08 * face, cz - 0.04), (0.075, 0.12, 0.065), TAN, sub=2, item=it)   # bout
    D.box((x, y + 0.03 * face, cz - 0.10), (0.10, 0.27, 0.022), STEEL, bevel=0.006, item=it)
    n0 = nv()
    for wy in (-0.085, 0.10):
        for wx in (-0.06, 0.06):
            D.cylinder((x + wx, y + wy * face, cz - 0.14), (1, 0, 0), 0.04, 0.032, TAN, sides=10, item=it)
    paint(n0, "orange")
    n0 = nv()
    D.box((x + 0.072, y, cz + 0.05), (0.012, 0.09, 0.075), WHITE, bevel=0.004, item=it)    # étiquette (pointure peinte)
    paint(n0, "white")
    RENTALS[tag] = Vector((x, y, cz))
    return it


rental("rental_f", STRAP[0], -1)
rental("rental_b", STRAP[-1], 1)
print("[detail] location", kit.det_tris(), flush=True)

# ---- PATINS (pièce signature, x1,4) : bottine crème, embout chocolat, talon « RR », platine, trucks, frein rose, roues sarcelle
WHEELS = {}


def skate(s, side):
    grp = "body" if side == "l" else "skateR"
    x = s * LX
    fw = {f"foot.{side}": 1.0}
    it = new_item(grp, f"boot_{side}", fw)
    D.blob((x, -0.095, 0.398), (0.19, 0.335, 0.148), CREAM, sub=3, item=it)                   # bottine
    D.blob((x, -0.345, 0.375), (0.155, 0.11, 0.10), CHOC, sub=2, item=it)                     # embout
    D.blob((x, 0.175, 0.39), (0.15, 0.09, 0.115), CHOC, sub=2, item=it)                       # talon
    D.box((x, -0.088, 0.269), (0.18, 0.56, 0.036), STEEL, bevel=0.01, item=it)                 # platine
    for wy in (-0.277, 0.108):
        D.box((x, wy, 0.207), (0.21, 0.06, 0.07), STEEL, bevel=0.014, item=it)                 # trucks
    n0 = nv()
    D.cylinder((x, -0.40, 0.20), (0, -math.sin(R(28)), -math.cos(R(28))), 0.072, 0.15, PINK, sides=14, bevel=0.01, item=it)  # frein
    paint(n0, "pink")
    it2 = new_item(grp, f"cuff_{side}", {f"lowerleg.{side}": 0.75, f"foot.{side}": 0.25})
    D.limb([(x, 0.0, 0.45), (x, 0.004, 0.565)], [0.13, 0.125], CREAM, sides=18, per_seg=2, item=it2)          # tige montante
    D.torus((x, 0.004, 0.565), (0, 0, 1), 0.125, 0.024, CHOC, segs=20, sides=6, item=it2)                     # rebord
    # nœud rose (2 boucles) devant le haut de la tige
    itb = new_item(grp, f"bow_{side}", {f"lowerleg.{side}": 1.0})
    n0 = nv()
    for k in (1, -1):
        D.torus((x + 0.045 * k, -0.13, 0.535), (0.25 * k, -1, 0.35), 0.036, 0.011, PINK, segs=12, sides=5, item=itb)
    D.blob((x, -0.128, 0.53), 0.018, PINK, sub=1, item=itb)
    paint(n0, "pink")
    # bouts de lacet qui pendent (chaîne d'os lace_<côté>)
    for k in (1, -1):
        itl = new_item(grp, f"laceend_{side}{'a' if k > 0 else 'b'}")
        n0 = nv()
        D.limb([(x + 0.02 * k, -0.135, 0.52), (x + 0.04 * k, -0.17, 0.47), (x + 0.05 * k, -0.18, 0.40)], [0.011, 0.01, 0.009], PINK,
               sides=6, per_seg=3, item=itl)
        paint(n0, "pink")
    # roues (2 maillages : sarcelle en phase 1, rose « allumée » en phase 2) et moyeux
    for wy, fb in ((-0.277, "f"), (0.108, "b")):
        WHEELS[(side, fb)] = Vector((x, wy, 0.129))
        for wx in (-0.136, 0.136):
            for grp_w, reg in (("p1wheels", TEAL), ("p2wheels", GLOW)):
                itw = new_item(grp_w, f"wheel_{side}{fb}")
                cx = x + wx
                # pneu arrondi : tube court d'axe X, bords adoucis (une roue = ~120 triangles)
                D.limb([(cx - 0.052, wy, 0.129), (cx - 0.04, wy, 0.129), (cx + 0.04, wy, 0.129), (cx + 0.052, wy, 0.129)],
                       [0.108, 0.129, 0.129, 0.108], reg, sides=14, per_seg=1, item=itw)
                n0 = nv()
                D.cylinder((cx + 0.006 * (1 if wx > 0 else -1), wy, 0.129), (1, 0, 0), 0.052, 0.112, CREAM, sides=8, item=itw)  # moyeu
                paint(n0, "cream" if grp_w == "p1wheels" else "white")


for s, side in ((1, "l"), (-1, "r")):
    skate(s, side)
print("[detail] patins", kit.det_tris(), flush=True)

# ---- VISAGE (groupe head) : yeux, pupilles, paupières turquoise, eye-liner, sourcils, protège-dents, créoles, bulle
for s, side in ((1, "l"), (-1, "r")):
    e = HC + Vector((0.074 * s, -0.163, 0.02))
    it = new_item("head", f"eye_{side}", {"head": 1.0})
    n0 = nv()
    D.blob(e, (0.052, 0.03, 0.04), WHITE, sub=2, item=it)
    paint(n0, "white")
    it = new_item("head", f"pupil_{side}")
    n0 = nv()
    D.blob(e + Vector((0.02, -0.026, -0.006)), (0.019, 0.008, 0.023), INK, sub=2, item=it)       # regard en coin (vers sa gauche)
    paint(n0, "ink")
    it = new_item("head", f"lid_{side}")
    n0 = nv()
    D.blob(e + Vector((0, -0.002, 0.02)), (0.055, 0.031, 0.025), TEAL, rot=(R(-10), R(-8 * s), 0), sub=2, item=it)   # mi-clos
    paint(n0, "lid")
    n0 = nv()
    D.limb([e + Vector((0.05 * s, -0.004, 0.006)), e + Vector((0.078 * s, 0.012, 0.024))], [0.009, 0.003], INK, sides=6, per_seg=2, item=it)
    paint(n0, "ink")
    it = new_item("head", f"brow_{side}")
    n0 = nv()
    if s > 0:    # sourcil gauche levé et arqué
        pts = [HC + Vector((0.028, -0.18, 0.075)), HC + Vector((0.075, -0.176, 0.098)), HC + Vector((0.12, -0.152, 0.088))]
    else:        # sourcil droit plat
        pts = [HC + Vector((-0.028, -0.181, 0.068)), HC + Vector((-0.075, -0.177, 0.072)), HC + Vector((-0.12, -0.152, 0.064))]
    D.limb(pts, [0.013, 0.016, 0.01], HAIR, sides=8, per_seg=3, item=it)
    it = new_item("head", f"hoop_{side}")
    n0 = nv()
    D.torus(HC + Vector((0.195 * s, -0.005, -0.08)), (1, 0, 0), 0.042, 0.009, CREAM, segs=16, sides=6, item=it)
    paint(n0, "mustard")
it = new_item("head", "guard", {"face_jaw": 0.4, "head": 0.6})
n0 = nv()
D.blob(HC + Vector((0.052, -0.17, -0.088)), (0.021, 0.012, 0.011), PINK, sub=2, item=it)        # protège-dents au coin
paint(n0, "guard")
it = new_item("head", "gum")
n0 = nv()
D.blob(HC + Vector((-0.035, -0.218, -0.09)), 0.042, PINK, sub=3, item=it)                       # bulle (petite au repos)
paint(n0, "bubble")
it = new_item("head", "scrunchie")
n0 = nv()
D.torus(HC + Vector((0, 0.058, 0.215)), (0, 0.15, 1), 0.08, 0.026, PINK, segs=20, sides=7, item=it)
paint(n0, "pink")
print("[detail] visage", kit.det_tris(), flush=True)

# ---- CASQUE de jammer (groupe p1helmet) : coque crème coupée en biais, trou du chignon, rebord chocolat, étoile géante, jugulaire


def helmet_shell(it):
    c = HC + Vector((0, 0.025, 0.065))
    rs = Vector((0.232, 0.232, 0.205))
    n0 = nv()
    g = bmesh.ops.create_icosphere(D.bm, subdivisions=3, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*rs, 1)))
    vs = g["verts"]
    nrm = Vector((0, math.sin(0.40), math.cos(0.40)))          # plan de coupe incliné : plus haut devant
    cut_c = c + Vector((0, 0, -0.06))
    kill = [v for v in vs if (v.co - cut_c).dot(nrm) < 0 or ((v.co.x ** 2 + (v.co.y - c.y - 0.04) ** 2) < 0.085 ** 2 and v.co.z > c.z + 0.1)]
    bmesh.ops.delete(D.bm, geom=kill, context="VERTS")
    faces = list({f for v in D._since(n0) for f in v.link_faces})
    sol = bmesh.ops.solidify(D.bm, geom=faces, thickness=0.022)
    D._tag(D._since(n0), CREAM, it)
    return c, rs, nrm, cut_c


it = new_item("p1helmet", "helmet")
HCEN, HRS, HN, HCUT = helmet_shell(it)
# rebord chocolat le long de la coupe (ellipse dans le plan incliné)
rim = []
for i in range(28):
    a = 2 * math.pi * i / 28
    d = Vector((math.cos(a), math.sin(a) * math.cos(0.40), -math.sin(a) * math.sin(0.40)))     # direction dans le plan de coupe
    # intersection exacte rayon (HCUT + t d) / ellipsoïde (centre HCEN, rayons HRS + épaisseur)
    rs_ = HRS + Vector((0.011, 0.011, 0.011))
    o_ = Vector(((HCUT.x - HCEN.x) / rs_.x, (HCUT.y - HCEN.y) / rs_.y, (HCUT.z - HCEN.z) / rs_.z))
    dd = Vector((d.x / rs_.x, d.y / rs_.y, d.z / rs_.z))
    A_, B_, C_ = dd.dot(dd), 2 * o_.dot(dd), o_.dot(o_) - 1
    t_ = (-B_ + math.sqrt(max(B_ * B_ - 4 * A_ * C_, 0))) / (2 * A_)
    rim.append(HCUT + d * t_)
n0 = nv()
D._sweep(rim, [0.02] * len(rim), CHOC, 7, False, True, it)
# trou du chignon : bourrelet chocolat
D.torus(HCEN + Vector((0, 0.04, 0.17)), (0, 0.18, 1), 0.085, 0.016, CHOC, segs=18, sides=6, item=it)
# étoile de jammer géante (relief) devant
STAR_AT = None


def star_geo(center, normal, ro, ri, depth, region, it, n=5, spin=0.0):
    q = Vector((0, 0, 1)).rotation_difference(Vector(normal))
    Mx = Matrix.Translation(center) @ q.to_matrix().to_4x4()
    vs = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.pi / 2 + spin + i * math.pi / n
        vs.append(D.bm.verts.new(Mx @ Vector((r * math.cos(a), r * math.sin(a), 0))))
    f = D.bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(D.bm, geom=[f])
    nv_ = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in nv_:
        v.co += Vector(normal).normalized() * depth
    allv = vs + nv_
    D._tag(allv, region, it)
    bmesh.ops.recalc_face_normals(D.bm, faces=list({f for v in allv for f in v.link_faces}))


def on_helmet(az, el, lift=0.0):
    a, e = R(az), R(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    p = Vector((HCEN.x + HRS.x * d.x, HCEN.y + HRS.y * d.y, HCEN.z + HRS.z * d.z))
    n = Vector((d.x / HRS.x, d.y / HRS.y, d.z / HRS.z)).normalized()
    return p + n * (0.022 + lift), n


p, n = on_helmet(0, 30, -0.012)
STAR_AT = (p, n)
n0 = nv()
star_geo(p, n, 0.13, 0.058, 0.02, WHITE, it)
paint(n0, "white")
# jugulaire chocolat sous le menton (sur l'os du casque)
for s in (1, -1):
    n0 = nv()
    D.limb([HC + Vector((0.172 * s, -0.035, -0.02)), HC + Vector((0.14 * s, -0.09, -0.13)), HC + Vector((0.0, -0.13, -0.175))],
           [0.011, 0.011, 0.011], CHOC, sides=6, per_seg=4, item=it)
print("[detail] casque", kit.det_tris(), flush=True)

# ---- PHASE 2 (groupe p2shades) : lunettes miroir de soirée disco + bandeau éponge framboise
it = new_item("p2shades", "shades")
for s in (1, -1):
    n0 = nv()
    D.blob(HC + Vector((0.08 * s, -0.198, 0.022)), (0.075, 0.026, 0.052), TEAL, rot=(0, 0, R(-6 * s)), sub=2, item=it)
    paint(n0, "mirror")
n0 = nv()
D.box(HC + Vector((0, -0.215, 0.05)), (0.30, 0.02, 0.022), JER, bevel=0.008, item=it)
paint(n0, "jerd")
for s in (1, -1):
    n0 = nv()
    D.limb([HC + Vector((0.15 * s, -0.19, 0.045)), HC + Vector((0.195 * s, -0.08, 0.04)), HC + Vector((0.196 * s, -0.01, 0.02))],
           [0.008] * 3, JER, sides=5, per_seg=3, item=it)
    paint(n0, "jerd")
it = new_item("p2shades", "headband", {"head": 1.0})
D.torus(HC + Vector((0, 0.02, 0.10)), (0, 0.21, 1), 0.198, 0.036, JER, segs=30, sides=8, item=it, squash=(1.03, 1.0))
print("[detail] phase 2", kit.det_tris(), flush=True)

# Défaut de Geo._since (signalé) : les biseaux bmesh réutilisent les cases libérées par des suppressions antérieures, donc
# des sommets créés par un biseau peuvent apparaître AVANT n0 et ne jamais recevoir leur pièce/matière (item 0 = un autre
# objet : poids moyennés avec le protège-poignet, pointes étirées en animation). Correction : vote majoritaire par
# composante connexe (une composante = une primitive, toujours d'une seule pièce).
from collections import Counter
D.bm.verts.ensure_lookup_table()
_seen = set()
_fixed = 0
for v0 in D.bm.verts:
    if v0.index in _seen:
        continue
    comp, stack = [], [v0]
    _seen.add(v0.index)
    while stack:
        v = stack.pop()
        comp.append(v)
        for e in v.link_edges:
            w = e.other_vert(v)
            if w.index not in _seen:
                _seen.add(w.index)
                stack.append(w)
    votes = Counter((round(v[D.itm]), round(v[D.reg])) for v in comp)
    (it_m, reg_m), _ = votes.most_common(1)[0]
    ref = next(v for v in comp if (round(v[D.itm]), round(v[D.reg])) == (it_m, reg_m))
    for v in comp:
        if round(v[D.itm]) != it_m or round(v[D.reg]) != reg_m:
            v[D.itm], v[D.reg], v[PC], v[D.swa], v[D.alo] = ref[D.itm], ref[D.reg], ref[PC], ref[D.swa], ref[D.alo]
            _fixed += 1
print(f"[detail] sommets réattribués à leur pièce (biseaux) : {_fixed}", flush=True)
# pcol : la valeur par défaut d'un calque couleur est (1,1,1,1) = « peint en blanc » ; on remet à zéro tout ce qui n'a
# pas été peint, et le corps (H, L) reçoit un pcol nul (sinon l'attribut absent se lit alpha = 1, couleur noire)
for v in D.bm.verts:
    c_ = v[PC]
    if min(c_) > 0.9999:
        v[PC] = (0.0, 0.0, 0.0, 0.0)
for ob in (kit.H, kit.L):
    a_ = ob.data.attributes.get("pcol") or ob.data.attributes.new("pcol", "FLOAT_COLOR", "POINT")
    a_.data.foreach_set("color", np.zeros(len(ob.data.vertices) * 4, dtype=np.float32))
mesh = kit.assemble()
# le visage et le cou (au-dessus du col) deviennent le groupe « head » (mesh à shape keys séparé du corps)
me = mesh.data
n = len(me.vertices)
co = np.empty(n * 3)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
itm = np.zeros(n)
me.attributes["item"].data.foreach_get("value", itm)
reg = np.zeros(n)
me.attributes["region"].data.foreach_get("value", reg)
grp = np.zeros(n, dtype=np.float32)
me.attributes["grp"].data.foreach_get("value", grp)
head_zone = (itm < 0) & (co[:, 2] > SHZ + 0.125) & (np.hypot(co[:, 0], co[:, 1]) < 0.30)
grp[head_zone] = kit.groups["head"]
me.attributes["grp"].data.foreach_set("value", grp)
print(f"[head] {int(head_zone.sum())} sommets du corps passent dans le mesh de la tête", flush=True)
json.dump(dict(items={str(k): v for k, v in ITEM_TAG.items()}, weights={str(k): v for k, v in ITEM_W.items()},
               wheels={f"{k[0]}{k[1]}": list(v) for k, v in WHEELS.items()}, rentals={k: list(v) for k, v in RENTALS.items()},
               head_center=list(HC), bun=list(BUN), helmet=dict(center=list(HCEN), radii=list(HRS)), strap=[list(p) for p in STRAP],
               joints={k: [list(h), list(t)] for k, (h, t) in J.items()}),
          open(os.path.join(OUT, "rhonda_items.json"), "w"), indent=1)
print("[tris] total après assemblage", kit._tris(mesh), flush=True)
if STAGE == "detail":
    print("[sheet]", render_views([mesh], os.path.join(WORK, "detail_clay"), clay=True, target=(0, 0, 1.3), dist=6.6))
    sys.stdout.flush()
    os._exit(0)

# ====================================================================================== DÉCALQUES PEINTS (textes, lacets, visage)
# Des formes plates posées 3,5 mm au-dessus de la surface, ajoutées aux SOURCES de la cuisson « sélection vers actif » :
# le rayon de cuisson les touche avant la peau, leur couleur (attribut pcol) s'imprime dans l'atlas. Aucune géométrie en jeu.
mesh_bvh = BVHTree.FromObject(kit.mesh, bpy.context.evaluated_depsgraph_get())
H_bvh = BVHTree.FromObject(kit.H, bpy.context.evaluated_depsgraph_get())
DECALS = []
FONT = None
for fp in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\impact.ttf"):
    if os.path.exists(fp):
        FONT = bpy.data.fonts.load(fp)
        break


def shape_text(txt, size):
    bpy.ops.object.text_add(location=(0, 0, 0))
    o = bpy.context.active_object
    o.data.body = txt
    o.data.size = size
    if FONT:
        o.data.font = FONT
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.extrude = 0.0
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bpy.data.objects.remove(o, do_unlink=True)
    return bm


def shape_poly(pts):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    return bm


def shape_circle(r, n=18):
    return shape_poly([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)])


def shape_star(ro, ri, n=5, spin=0.0):
    return shape_poly([((ro if i % 2 == 0 else ri) * math.cos(math.pi / 2 + spin + i * math.pi / n),
                        (ro if i % 2 == 0 else ri) * math.sin(math.pi / 2 + spin + i * math.pi / n)) for i in range(2 * n)])


def shape_line(pts, w):
    """Trait épais le long d'une polyligne 2D (lacets, bouche)."""
    bm = bmesh.new()
    P = [Vector((x, y, 0)) for x, y in pts]
    L_, R_ = [], []
    for i, p in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x, 0))
        L_.append(bm.verts.new(p + nn * w / 2))
        R_.append(bm.verts.new(p - nn * w / 2))
    for i in range(len(P) - 1):
        bm.faces.new((L_[i], R_[i], R_[i + 1], L_[i + 1]))
    return bm


def decal(name, bm, center, N, U, key, scale=1.0, off=0.0035, cuts=2, bvhs=None, grp="body"):
    """Pose la forme 2D (plan XY) en `center`, normale N, axe horizontal U, projetée sur la surface (le plus extérieur de
    H et du mesh assemblé)."""
    bvhs = bvhs or (H_bvh, mesh_bvh)
    N, U = Vector(N).normalized(), Vector(U).normalized()
    Vv = N.cross(U).normalized()
    U = Vv.cross(N).normalized()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    c = Vector(center)
    for v in bm.verts:
        w = c + U * v.co.x * scale + Vv * v.co.y * scale
        best = None
        for bv in bvhs:
            hit = bv.ray_cast(w + N * 0.25, -N, 0.6)
            if hit[0] is not None and (best is None or hit[3] < best[3]):
                best = hit
        v.co = (best[0] + N * off) if best else w
    me = bpy.data.meshes.new("_decal_" + name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("_decal_" + name, me)
    bpy.context.scene.collection.objects.link(o)
    nvx = len(me.vertices)
    for nm in ("regA", "regB", "regC"):
        me.attributes.new(nm, "FLOAT_COLOR", "POINT")
    me.attributes.new("region", "FLOAT", "POINT")
    pc = me.attributes.new("pcol", "FLOAT_COLOR", "POINT")
    lin = LIN(PC_HEX[key])
    pc.data.foreach_set("color", np.tile(np.array([*lin, 1.0], dtype=np.float32), nvx))
    me.attributes.new("grp", "FLOAT", "POINT").data.foreach_set("value", np.full(nvx, kit.groups[grp], dtype=np.float32))
    o.hide_render = True
    o["on_item"] = H_bvh not in bvhs
    DECALS.append(o)
    return o


FRONT, BACK = (Vector((0, -1, 0)), Vector((1, 0, 0))), (Vector((0, 1, 0)), Vector((-1, 0, 0)))
# maillot : « 77 » devant, « RINK RAT » + « 77 » géant dans le dos
decal("num_f", shape_text("77", 0.25), (0, -0.2, SHZ - 0.10), *FRONT, "white")
decal("num_b", shape_text("77", 0.30), (0, 0.2, SHZ - 0.19), *BACK, "white")
decal("name_b", shape_text("RINK RAT", 0.072), (0, 0.2, SHZ + 0.005), *BACK, "cream")
# visage : bouche en coin, lèvre, fossette, taches de rousseur
MOUTH = [(-0.058, -0.088), (-0.01, -0.092), (0.04, -0.087), (0.07, -0.074)]
decal("mouth", shape_line([(x, z) for x, z in MOUTH], 0.011), HC + Vector((0, -0.18, 0)), *FRONT, "ink", off=0.0025, cuts=1, bvhs=(H_bvh,))
decal("lip", shape_line([(x * 0.85, z - 0.013) for x, z in MOUTH[:3]], 0.01), HC + Vector((0, -0.18, 0)), *FRONT, "lips", off=0.002, cuts=1,
      bvhs=(H_bvh,))
# (cel : taches de rousseur, fossette et éraflures retirées, illisibles à 110 px)
# patins : deux GROS croisements de lacets roses, « RR » au talon
sk_grp = lambda side: "body" if side == "l" else "skateR"
for s, side in ((1, "l"), (-1, "r")):
    x = s * LX
    Nl = Vector((0, -0.55, 0.84))
    for k in range(2):
        cy, cz = -0.285 + k * 0.09, 0.475 + k * 0.04
        for sg in (1, -1):
            decal(f"lace{side}{k}{sg}", shape_line([(-0.055, -0.03 * sg), (0.055, 0.03 * sg)], 0.028), (x, cy, cz), Nl, (1, 0, 0), "pink",
                  cuts=1, bvhs=(mesh_bvh,), grp=sk_grp(side))
    decal(f"rr{side}", shape_text("RR", 0.10), (x, 0.24, 0.40), *BACK, "cream", bvhs=(mesh_bvh,), grp=sk_grp(side))
# patins de location : pointures sur les étiquettes
for tag, txt in (("rental_f", "9"), ("rental_b", "11")):
    p = RENTALS[tag]
    decal("size_" + tag, shape_text(txt, 0.06), (p.x + 0.072, p.y, p.z + 0.05), (1, 0, 0), (0, 1, 0), "ink", off=0.003, bvhs=(mesh_bvh,))
# casque : cœur framboise de l'étoile, 5 autocollants, 3 aérations
p, n = STAR_AT
decal("star_in", shape_star(0.088, 0.039), p + n * 0.02, n, Vector((1, 0, 0)), "jersey", off=0.003, bvhs=(mesh_bvh,), grp="p1helmet")
# (cel : 2 gros autocollants au lieu de 5 petits, plus d'aérations)
for k, (az, el, kind) in enumerate(((-75, 24, "bolt"), (75, 28, "disc"))):
    q, nq = on_helmet(az, el)
    Uq = Vector((0, 0, 1)).cross(nq).normalized()
    shp, key = {"bolt": (shape_star(0.085, 0.032, 3, 0.4), "pink"), "disc": (shape_circle(0.07), "teal")}[kind]
    decal(f"stk{k}", shp, q, nq, Uq, key, bvhs=(mesh_bvh,), grp="p1helmet")
print(f"[decals] {len(DECALS)} décalques", flush=True)

# ---- extension de texture_bake (sans modifier l'outil) : couleur directe pcol + décalques comme sources de cuisson
_orig_alb, _orig_dc = tb.make_albedo_material, tb._detail_copy


def _alb_pcol(k):
    m = _orig_alb(k)
    nt = m.node_tree
    b = tb.NB(nt)
    em = next(nd for nd in nt.nodes if nd.type == "EMISSION")
    cur = em.inputs["Color"].links[0].from_socket
    at = b.n("ShaderNodeAttribute", attribute_name="pcol", attribute_type="GEOMETRY")
    tc = b.n("ShaderNodeTexCoord").outputs["Object"]
    var = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", b.noise(tc, 45.0, 4, 0.5), 0.5), 0.16), 1.0)
    vm = b.n("ShaderNodeVectorMath", operation="SCALE")
    b.link(at.outputs["Color"], vm.inputs[0])
    b.link(var, vm.inputs["Scale"])
    mask = b.math("MULTIPLY", b.math("SUBTRACT", at.outputs["Alpha"], 0.3), 2.5, clamp=True)
    out = b.mix(mask, cur, vm.outputs[0])
    b.link(out, em.inputs["Color"])
    return m


def _dc_decals(k):
    c = _orig_dc(k)
    objs = []
    for o in DECALS:
        cp = o.copy()
        cp.data = o.data.copy()
        bpy.context.scene.collection.objects.link(cp)
        objs.append(cp)
    if c:
        objs.append(c)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[-1]
    bpy.ops.object.join()
    j = bpy.context.active_object
    j.name = "_detcopy"
    return j


_orig_unwrap = tb.unwrap
tb.make_albedo_material, tb._detail_copy = _alb_pcol, _dc_decals
# densité de texels : le corps (textes du maillot) d'abord, les petites pièces moins (16 roues, rivets...)
tb.unwrap = lambda k, size, item_density=0.7: _orig_unwrap(k, size, item_density=float(opt("--item-density", "0.42")))

# ====================================================================================== PEAU (poids) + test d'étirement


def set_item_weights(obj, wmap):
    """Remplace les poids des pièces rigides dont les os existent (les autres attendent rhonda_anim.py)."""
    me = obj.data
    itm = np.zeros(len(me.vertices))
    me.attributes["item"].data.foreach_get("value", itm)
    have = {b.name for b in kit.arm.data.bones}
    for it, w in wmap.items():
        if not all(b in have for b in w):
            continue
        idx = np.where(itm == int(it))[0].tolist()
        if not idx:
            continue
        for g in obj.vertex_groups:
            g.remove(idx)
        for b, ww in w.items():
            (obj.vertex_groups.get(b) or obj.vertex_groups.new(name=b)).add(idx, ww, "REPLACE")


kit.skin()
set_item_weights(kit.mesh, ITEM_W)
CLIPS = ["idle", "run", "throw", "hit", "death", "cheer", "jump", "Melee_Unarmed_Attack_Punch_A", "Melee_Unarmed_Attack_Kick",
         "Melee_2H_Attack_Spin", "Melee_1H_Attack_Chop", "Melee_Block_Hit", "Death_B", "Hit_B", "Dodge_Left", "Crouching", "Throw", "Interact"]
if "--no-stretch" not in ARGV:
    res = mk.stretch_test(kit.arm, [kit.mesh], CLIPS, frames=5)
    json.dump(res, open(os.path.join(OUT, "rhonda_stretch.json"), "w"), indent=1)

# ====================================================================================== TEXTURE (atlas peint 1024) + découpe
DECAL_ITEM = {o.name for o in DECALS if o.get("on_item")}


def unwrap_rh(k, size, item_density):
    """Smart UV + densité homogène, pièces rigides rétrécies (le corps et ses textes d'abord), empaquetage Blender."""
    obj = k.mesh
    me = obj.data
    for uv in list(me.uv_layers):
        me.uv_layers.remove(uv)
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002, area_weight=0.9, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    itm = np.zeros(len(me.vertices))
    me.attributes["item"].data.foreach_get("value", itm)
    uvd = me.uv_layers[0].data
    for p in me.polygons:
        if itm[p.vertices[0]] >= 0:
            for li in p.loop_indices:
                uvd[li].uv = uvd[li].uv * item_density
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    t = time.time()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.0035, shape_method="CONVEX")
    bpy.ops.object.mode_set(mode="OBJECT")
    k.swatch_rows, k.strip = [], 0.0
    k._log(f"UV : empaquetage {time.time() - t:.1f} s")


def bake_pass(target, sources, kind, mat_src, image, samples, cage, selected=True):
    for o in sources:
        o.data.materials.clear()
        o.data.materials.append(mat_src)
    nt = target.data.materials[0].node_tree
    node = nt.nodes["_bakeimg"]
    node.image = image
    nt.nodes.active = node
    bpy.context.scene.cycles.samples = samples
    bpy.ops.object.select_all(action="DESELECT")
    for o in sources:
        o.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.bake(type=kind, use_selected_to_active=selected, cage_extrusion=cage, max_ray_distance=(cage * 2.5 if cage < 0.05 else 0.0),
                        margin=12, margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")


def join_copies(objs, name):
    cps = []
    for o in objs:
        cp = o.copy()
        cp.data = o.data.copy()
        cp.parent = None
        cp.modifiers.clear()
        bpy.context.scene.collection.objects.link(cp)
        cps.append(cp)
    bpy.ops.object.select_all(action="DESELECT")
    for o in cps:
        o.select_set(True)
    bpy.context.view_layer.objects.active = cps[0]
    if len(cps) > 1:
        bpy.ops.object.join()
    j = bpy.context.active_object
    j.name = name
    return j


GROUP_SHIFT = {"p2wheels": (6, 0, 0), "p2shades": (-6, 0, 0), "p1helmet": (0, 0, 6), "skateR": (0, 6, 0)}


def shift_groups(obj, sign):
    me = obj.data
    g = np.zeros(len(me.vertices))
    me.attributes["grp"].data.foreach_get("value", g)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    for name, d in GROUP_SHIFT.items():
        co[np.round(g) == kit.groups[name]] += np.array(d) * sign
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def bake_rh(k, size, outdir, name, grade):
    """Cuisson en DEUX couches : le corps depuis H (+ décalques du corps, cage 6 cm) et les pièces rigides depuis
    elles-mêmes (+ leurs décalques, cage 1,2 cm, groupes superposés écartés) : aucune pièce ne déteint sur sa voisine
    (roues phase 1 / phase 2 confondues, rebords sur les épaulières...). Masque des pièces cuit directement."""
    g = {**tb.GRADE, **grade}
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.light_settings.distance = 0.45
    obj = k.mesh
    mk.reset_pose(k.arm)       # la pose laissée par l'import des clips déformerait la cible (rayons de cuisson ratés)
    unwrap_rh(k, size, float(opt("--item-density", "0.45")))
    items_obj = _orig_dc(k)                                  # pièces rigides seules (copie)
    body_src = join_copies([k.H] + [o for o in DECALS if o.name not in DECAL_ITEM], "_src_body")
    item_src = join_copies([items_obj] + [o for o in DECALS if o.name in DECAL_ITEM], "_src_items")
    bpy.data.objects.remove(items_obj, do_unlink=True)
    m = bpy.data.materials.new("_bake_target")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    node = nt.nodes.new("ShaderNodeTexImage")
    node.name = "_bakeimg"
    # masque des pièces : émission = (item >= 0), cuite directement sur la cible
    b = tb.NB(nt)
    at = b.n("ShaderNodeAttribute", attribute_name="item", attribute_type="GEOMETRY")
    msk = b.math("GREATER_THAN", at.outputs["Fac"], -0.5)
    tb._emit_out(nt, b, b.mix(msk, (0, 0, 0), (1, 1, 1)))
    obj.data.materials.clear()
    obj.data.materials.append(m)
    img = {}
    for key in ("mask", "albedo_b", "ao_b", "edge_b", "up_b", "albedo_i", "ao_i", "edge_i", "up_i"):
        img[key] = bpy.data.images.new(f"_b_{key}", size, size, alpha=False, float_buffer=True)
        img[key].colorspace_settings.name = "Non-Color"
    t0 = time.time()
    nt.nodes.active = node
    node.image = img["mask"]
    sc.cycles.samples = 4
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, margin=12, margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
    alb = tb.make_albedo_material(k)
    edge, up = tb.mat_edge(k), tb.mat_up(k)
    for lay, src, cage in (("b", body_src, 0.06), ("i", item_src, 0.012)):
        if lay == "i":
            shift_groups(obj, 1)
            shift_groups(src, 1)
        bake_pass(obj, [src], "EMIT", alb, img["albedo_" + lay], 4, cage)
        bake_pass(obj, [src], "EMIT", edge, img["edge_" + lay], 4, cage)
        bake_pass(obj, [src], "EMIT", up, img["up_" + lay], 4, cage)
        bake_pass(obj, [src], "AO", alb, img["ao_" + lay], 40, cage)
        if lay == "i":
            shift_groups(obj, -1)
            shift_groups(src, -1)
        k._log(f"couche {lay} cuite ({time.time() - t0:.0f} s)")
    Mk = tb._read(img["mask"])[:, :, 0:1]
    if "--debug-bake" in ARGV:
        Ai, Ab = tb._read(img["albedo_i"]), tb._read(img["albedo_b"])
        m_ = Mk[:, :, 0] > 0.5
        print(f"[dbg] masque {m_.mean():.3f} · pièces noires (couche i) {(Ai[m_].max(axis=1) < 0.01).mean():.3f} · "
              f"corps noir (couche b) {(Ab[~m_].max(axis=1) < 0.01).mean():.3f}", flush=True)
        np.save(os.path.join(WORK, "dbg_mask.npy"), Mk[:, :, 0])
    mix = lambda key, ch=None: (lambda a, c: a * Mk + c * (1 - Mk))(*(tb._read(img[f"{key}_{l}"])[:, :, ch] if ch is not None else
                                                                     tb._read(img[f"{key}_{l}"]) for l in ("i", "b")))
    A = mix("albedo")
    AO = mix("ao", slice(0, 1))
    EDGE = mix("edge", slice(0, 1)) * (1 - 0.5 * Mk)          # usure d'arête moitié moins forte sur les petites pièces
    UP = mix("up", slice(0, 1))
    EM = np.zeros_like(AO)
    os.makedirs(mk.CACHE, exist_ok=True)
    np.savez_compressed(os.path.join(mk.CACHE, f"{name}_passes.npz"), A=A, AO=AO, EDGE=EDGE, UP=UP, EM=EM,
                        meta=json.dumps(dict(rows=[], regions=k.regions, strip=0.0)))
    out = compose_cel(A, AO, UP, GRADE)
    path = os.path.join(outdir, f"{name}_albedo.png")
    tb.save_srgb(out, path, g["enc"])
    for o in (body_src, item_src):
        bpy.data.objects.remove(o, do_unlink=True)
    tb.final_material(k, path)
    return path


t0 = time.time()
png = bake_rh(kit, SIZE, OUT, "rhonda", GRADE)
print(f"[bake] {time.time() - t0:.0f} s -> {png}", flush=True)
for o in DECALS:
    bpy.data.objects.remove(o, do_unlink=True)
parts = kit.split_groups(max_meshes=8)
try:
    tb.verify(kit, SIZE, max_tris=int(opt("--max-tris", "25000")), max_meshes=8)
except SystemExit as e:
    print("[verify]", e, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "rhonda_model.blend"))

# ---- aperçus Blender texturés (phase 1 / phase 2) : le jugement des couleurs se fait dans le MOTEUR, pas ici
P1 = [o for o in parts if not o.name.startswith(("Rhonda_p2",))]
P2 = [o for o in parts if not o.name.startswith(("Rhonda_p1",))]
sh1 = render_views(P1, os.path.join(WORK, "tex_p1"), views=((0, 4), (35, 6), (90, 4), (180, 6)), target=(0, 0, 1.3), dist=6.6)
sh2 = render_views(P2, os.path.join(WORK, "tex_p2"), views=((0, 4), (35, 6)), target=(0, 0, 1.3), dist=6.6)
fc = render_views(P1, os.path.join(WORK, "tex_face"), views=((20, 4),), target=(0, -0.05, HEADZ + 0.22), dist=1.6, size=(700, 700))
print("[done] modèle", flush=True)
sys.stdout.flush()
os._exit(0)
