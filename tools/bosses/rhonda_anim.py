"""Rink Rat Rhonda · rig complet + animation entière (fiche #16). Relit le modèle produit par rhonda_final.py --stage model.

    blender --background --python tools/bosses/rhonda_anim.py -- [--out <glb brut>] [--quick] [--sheet clip1,clip2]
    puis : node tools/assets/optimise.mjs <glb brut> <dossier> --texture 1024   (voir tools/bosses/build-rhonda.mjs)

Os ajoutés (rig_full, noms sans point) : visage (face_jaw, paupières, sourcils, yeux, coins de bouche), chignon en ressort
(sec_puff_01..03), créoles (sec_hoop_l/r), patins de location en pendule (sec_rentf / sec_rentb), bouts de lacets
(sec_lacel / sec_lacer), accessoires : acc_gum (bulle : ÉCHELLE = minuteur de l'alerte), acc_helmet (casque lancé à la
transition), acc_shades (lunettes, apparition), acc_skate_r (le patin droit qui part au K.O. = l'arme gagnée),
acc_wheel_lf/lb/rf/rb (un os par essieu : les 2 roues d'un truck tournent ensemble).

GLISSE SANS FOULÉE : les clips de locomotion du jeu (run, walk, strafeL/R, backpedal) sont REMPLACÉS par des clips de patin
cuits ici (poussée latérale alternée, buste penché, croisés en virage) ; le moteur garde le premier clip d'un nom et ceux du
GLB passent avant le pack, donc le moteur joue la glisse sans aucun changement de code. Aucune translation de racine.
"""
import bpy, math, os, sys, json, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib  # noqa: E402
import rig_full as rf  # noqa: E402
import anim_bake as ab  # noqa: E402
import model_kit as mk  # noqa: E402

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d=None: ARGV[ARGV.index(k) + 1] if k in ARGV else d
WORK = os.path.join(lib.CACHE, "rhonda")
SRC = os.path.join(lib.REPO, "assets-src", "bosses", "rhonda")
OUTGLB = opt("--out", os.path.join(WORK, "rhonda_raw.glb"))
PREV = os.path.join(lib.REPO, "reports", "bosses", "final", "rhonda")
QUICK = "--quick" in ARGV
HERO_H = 2.05                     # hauteur du héros (gabarit KayKit, unités du rig)
TIMES_HERO = 2.1

bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "rhonda_model.blend"))
arm = bpy.data.objects["Rig"]
arm.animation_data_create()
arm.animation_data.action = None
mk.reset_pose(arm)
INFO = json.load(open(os.path.join(SRC, "rhonda_items.json")))
TAG = {int(k): v for k, v in INFO["items"].items()}
HC = Vector(INFO["head_center"])
parts = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Rhonda_")}
for o in list(bpy.data.objects):          # objets de travail (H, référence KayKit)
    if o.type == "MESH" and o.name not in parts:
        bpy.data.objects.remove(o, do_unlink=True)
print("[anim] meshes :", {k: len(v.data.polygons) for k, v in parts.items()}, flush=True)
snap = rf.snapshot_base(arm)
J = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
LX = J["upperleg.l"][0].x

# ====================================================================================== OS EN PLUS
FRONT = HC.y - 0.19
rf.add_face_rig(arm, center=tuple(HC), radius=0.21, front=FRONT, eye_dx=0.074 / 0.21, eye_dz=0.02 / 0.21, brow_dz=0.085 / 0.21,
                mouth_dz=-0.088 / 0.21)
rf.add_chain_points(arm, "puff", "head", [HC + Vector((0, 0.055, 0.16)), HC + Vector((0, 0.06, 0.25)), HC + Vector((0, 0.065, 0.33)),
                                          HC + Vector((0, 0.07, 0.44))], freq=3.4, zeta=0.3, gravity=2.0, limit_deg=24)
for s, side in ((1, "l"), (-1, "r")):
    rf.add_chain_points(arm, f"hoop_{side}", "head", [HC + Vector((0.195 * s, -0.005, -0.04)), HC + Vector((0.195 * s, -0.005, -0.12))],
                        freq=2.4, zeta=0.18, gravity=4.0, limit_deg=60)
ST = [Vector(p) for p in INFO["strap"]]
RF, RB = Vector(INFO["rentals"]["rental_f"]), Vector(INFO["rentals"]["rental_b"])
rf.add_chain_points(arm, "rentf", "chest", [ST[0], ST[0] + Vector((0, 0, -0.08)), RF + Vector((0, 0, -0.12))], freq=1.7, zeta=0.22,
                    gravity=6.0, limit_deg=55)
rf.add_chain_points(arm, "rentb", "chest", [ST[-1], ST[-1] + Vector((0, 0, -0.08)), RB + Vector((0, 0, -0.12))], freq=1.6, zeta=0.22,
                    gravity=6.0, limit_deg=55)
rf.add_accessory_bone(arm, "gum", "head", tuple(HC + Vector((-0.035, -0.178, -0.09))), tuple(HC + Vector((-0.035, -0.26, -0.09))))
HEL = Vector(INFO["helmet"]["center"])
rf.add_accessory_bone(arm, "helmet", "head", tuple(HEL), tuple(HEL + Vector((0, 0, 0.15))))
rf.add_accessory_bone(arm, "shades", "head", tuple(HC + Vector((0, -0.2, 0.025))), tuple(HC + Vector((0, -0.2, 0.12))))
rf.add_accessory_bone(arm, "skate_r", "foot.r", (-LX, -0.095, 0.30), (-LX, -0.35, 0.30))
W = {k: Vector(v) for k, v in INFO["wheels"].items()}
for key in ("lf", "lb", "rf", "rb"):
    par = "foot.l" if key[0] == "l" else "acc_skate_r"
    rf.add_accessory_bone(arm, f"wheel_{key}", par, tuple(W[key]), tuple(W[key] + Vector((0.12, 0, 0))))
for s, side in ((1, "l"), (-1, "r")):
    x = s * LX
    rf.add_chain_points(arm, f"lace{side}", f"lowerleg.{side}" if side == "l" else "acc_skate_r",
                        [Vector((x, -0.13, 0.53)), Vector((x + 0.035 * s, -0.17, 0.47)), Vector((x + 0.05 * s, -0.18, 0.40))],
                        freq=3.2, zeta=0.2, gravity=5.0, limit_deg=70)
rf.verify_base_untouched(arm, snap)
M = rf.meta(arm)
print(f"[rig] {len(arm.data.bones)} os dont {len(arm.data.bones) - 41} ajoutés", flush=True)

# ====================================================================================== POIDS DES OS EN PLUS


def item_of(obj):
    a = np.zeros(len(obj.data.vertices))
    obj.data.attributes["item"].data.foreach_get("value", a)
    return a


def set_w(obj, idx, wd):
    idx = list(map(int, idx))
    if not idx:
        return
    for g in obj.vertex_groups:
        g.remove(idx)
    for b, w in wd.items():
        (obj.vertex_groups.get(b) or obj.vertex_groups.new(name=b)).add(idx, w, "REPLACE")


def set_w_each(obj, idx, wds):
    for g in obj.vertex_groups:
        g.remove(list(map(int, idx)))
    for i, wd in zip(idx, wds):
        tot = sum(wd.values()) or 1
        top = sorted(wd.items(), key=lambda kv: -kv[1])[:4]
        tot = sum(w for _, w in top) or 1
        for b, w in top:
            if w / tot > 1e-3:
                (obj.vertex_groups.get(b) or obj.vertex_groups.new(name=b)).add([int(i)], w / tot, "REPLACE")


def chain_hats(p, bones, root=None, root_len=0.0):
    segs = [(arm.data.bones[b].head_local, arm.data.bones[b].tail_local) for b in bones]
    best = (1e9, 0.0)
    for i, (a, b) in enumerate(segs):
        d, t = rf._seg_dist(p, a, b)
        if d < best[0]:
            best = (d, i + t)
    s = best[1]
    n = len(bones)
    wd = {}
    for k in range(n):
        w = max(0.0, 1.0 - abs(s - (k + 0.5)))
        if (s < 0.5 and k == 0) or (s > n - 0.5 and k == n - 1):
            w = 1.0
        if w > 0:
            wd[bones[k]] = w
    if root and root_len > 0:
        a = max(0.0, 1.0 - (p - segs[0][0]).length / root_len)
        wd = {k: w * (1 - a) for k, w in wd.items()}
        wd[root] = wd.get(root, 0) + a
    return wd


ITEM_BONE = {"pupil_l": "face_eye_l", "pupil_r": "face_eye_r", "lid_l": "face_lid_up_l", "lid_r": "face_lid_up_r",
             "brow_l": "face_brow_l", "brow_r": "face_brow_r", "hoop_l": "sec_hoop_l_01", "hoop_r": "sec_hoop_r_01",
             "gum": "acc_gum", "scrunchie": "sec_puff_01", "helmet": "acc_helmet", "shades": "acc_shades",
             "rental_f": "sec_rentf_02", "rental_b": "sec_rentb_02", "boot_r": "acc_skate_r", "cuff_r": "acc_skate_r", "bow_r": "acc_skate_r",
             "wheel_lf": "acc_wheel_lf", "wheel_lb": "acc_wheel_lb", "wheel_rf": "acc_wheel_rf", "wheel_rb": "acc_wheel_rb"}
for name, o in parts.items():
    it = item_of(o)
    for iid in np.unique(it):
        if iid < 0:
            continue
        tag = TAG.get(int(iid), "")
        idx = np.where(it == iid)[0]
        if tag in ITEM_BONE:
            set_w(o, idx, {ITEM_BONE[tag]: 1.0})
        elif tag == "guard":
            set_w(o, idx, {"face_jaw": 0.5, "head": 0.5})
        elif tag.startswith("laceend_"):
            side = tag[8]
            co = [o.data.vertices[i].co for i in idx]
            set_w_each(o, idx, [chain_hats(p, M["chains"][f"lace{side}"]["bones"]) for p in co])
# cou : fondu poitrine -> tête (le transfert KayKit mettait tout le cou sur la tête : déchirure au col quand elle penche)
NZ0, NZ1 = J["head"][0].z - 0.03, J["head"][0].z + 0.13
for o in (parts["Rhonda_body"], parts["Rhonda_head"]):
    it_ = item_of(o)
    cz = np.array([v.co[:] for v in o.data.vertices])
    sel_ = np.where((it_ < 0) & (cz[:, 2] > NZ0 - 0.06) & (cz[:, 2] < NZ1) & (np.hypot(cz[:, 0], cz[:, 1] - HC.y) < 0.15))[0]
    t_ = np.clip((cz[sel_, 2] - NZ0) / (NZ1 - NZ0), 0, 1)
    t_ = t_ * t_ * (3 - 2 * t_)
    set_w_each(o, sel_, [{"chest": float(1 - t), "head": float(t)} for t in t_])
    print(f"[poids] cou {o.name}: {len(sel_)} sommets", flush=True)
# tête : chignon (chaîne), mâchoire, coins de bouche
head = parts["Rhonda_head"]
it = item_of(head)
co = np.array([v.co[:] for v in head.data.vertices])
reg = np.zeros(len(co))
head.data.attributes["region"].data.foreach_get("value", reg)
bun = np.where((it < 0) & (co[:, 2] > HC.z + 0.165) & (co[:, 1] > HC.y - 0.06))[0]
set_w_each(head, bun, [chain_hats(Vector(co[i]), M["chains"]["puff"]["bones"], "head", 0.12) for i in bun])
MZ = HC.z - 0.088
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
jw = sm((MZ - 0.004 - co[:, 2]) / 0.03) * sm(((HC.y - 0.03) - co[:, 1]) / 0.07) * sm((co[:, 2] - (HC.z - 0.235)) / 0.04)
jw[it >= 0] = 0
mouth_w = {}
for side, sx in (("l", 1), ("r", -1)):
    c = np.array([0.067 * sx, HC.y - 0.17, MZ + (0.012 if sx > 0 else 0)])
    d = np.linalg.norm(co - c, axis=1)
    mouth_w[side] = np.exp(-(d / 0.022) ** 2) * 0.8 * (it < 0)
sel = np.where((jw > 0.01) | (mouth_w["l"] > 0.02) | (mouth_w["r"] > 0.02))[0]
wds = []
for i in sel:
    wd = {"face_jaw": float(jw[i]), "face_mouth_l": float(mouth_w["l"][i]), "face_mouth_r": float(mouth_w["r"][i])}
    wd["head"] = max(0.0, 1.0 - sum(wd.values()))
    wds.append(wd)
set_w_each(head, sel, wds)
print(f"[poids] chignon {len(bun)} sommets, mâchoire/bouche {len(sel)} sommets", flush=True)

# ---- formes du visage (shape keys) sur le mesh de la tête
LM = {"eye_l": HC + Vector((0.074, -0.17, 0.02)), "eye_r": HC + Vector((-0.074, -0.17, 0.02)), "mouth": HC + Vector((0.005, -0.18, -0.088)),
      "brow_l": HC + Vector((0.075, -0.178, 0.09)), "brow_r": HC + Vector((-0.075, -0.178, 0.075)), "r": 0.21}
rf.add_face_shapes(head, rf.landmarks_to_local(head, LM), arm=arm, amplitude=1.7)

# ====================================================================================== ANIMATION
# --- 1. clips du jeu (pack + KayKit) recuits sur le squelette retouché : translations de hanche x 1,57 (jambes plus longues)
LEGK = (J["upperleg.l"][0].z - J["foot.l"][0].z) / (0.519 - 0.145)
_pf = ab.primary_frames


def primary_frames_rh(a_, spec, cache):
    dur, times, frames = _pf(a_, spec, cache)
    for f in frames:
        if "hips" in f and f["hips"][1] is not None:
            q, l = f["hips"]
            f["hips"] = (q, l * LEGK)
    return dur, times, frames


ab.primary_frames = primary_frames_rh
ab.EXPR["chew"] = dict(b={"jaw": (9, 0, 0), "mouth_l": (0, -10, 0)}, s={"smirk": 0.6, "mouthE": 0.2})
ab.EXPR["blow"] = dict(b={"lid_up": (14, 0, 0), "brow_l": (0, -12, 0)}, s={"mouthO": 0.9})
ab.EXPR["smug"] = dict(b={"brow_l": (0, -16, 0), "brow_r": (0, 6, 0), "lid_up": (16, 0, 0), "mouth_l": (0, -16, 0)}, s={"smirk": 1.0})
for k in ("hit", "hitB"):
    ab.CLIP_EXPR[k] = [(0, "smug", 0.5), (0.12, "pain", 1.0), (0.6, "angry", 0.8), (1, "smug", 0.4)]
for a_ in list(bpy.data.actions):        # les clips du pack déjà importés par le kit gêneraient le cache d'anim_bake (noms .001)
    if a_.name not in ab.OWN_CLIPS:
        bpy.data.actions.remove(a_)
t0 = time.time()
rep = ab.bake_game_clips(arm, only=({"idle", "run", "hit", "jump", "jumpStart", "jumpAir", "jumpLand"} if QUICK else None))
ab.bake_face_clips(arm)
print(f"[anim] {len(rep)} clips du jeu recuits en {time.time() - t0:.0f} s", flush=True)

# --- 2. clips signature (pose à pose) : poses posées au sol automatiquement (roues au sol, bassin recalé)
FK0 = ab.FK(arm)
SOLES = {}
for s, side in ((1, "l"), (-1, "r")):
    SOLES[side] = [Vector((s * LX, -0.277, 0.0)), Vector((s * LX, 0.108, 0.0))]


def ground_z(pose):
    basis = {b: (FK0.conj_rest(b, ab.intent_rot(d.get("p", 0), d.get("r", 0), d.get("y", 0))), None) for b, d in pose.items() if b in FK0.rest}
    Mx = FK0.pose(basis)
    z = []
    for side in ("l", "r"):
        fb = f"foot.{side}"
        Mrel = Mx[fb] @ FK0.rest[fb].inverted()
        z += [(Mrel @ p).z for p in SOLES[side]]
    return min(z)


def mirror(pose):
    out = {}
    for b, d in pose.items():
        nb = b.replace(".l", ".T").replace(".r", ".l").replace(".T", ".r") if (b.endswith(".l") or b.endswith(".r")) else b
        nd = dict(d)
        if "r" in nd:
            nd["r"] = -nd["r"]
        if "y" in nd:
            nd["y"] = -nd["y"]
        if "loc" in nd:
            nd["loc"] = (-nd["loc"][0], nd["loc"][1], nd["loc"][2])
        out[nb] = nd
    return out


def merge(*ps):
    out = {}
    for p in ps:
        for b, d in p.items():
            out[b] = {**out.get(b, {}), **d}
    return out


def scaled(pose, k):
    return {b: {c: (v * k if c in ("p", "r", "y") else v) for c, v in d.items()} for b, d in pose.items()}


ALL_BODY = ["hips", "spine", "chest", "head", "upperarm.l", "lowerarm.l", "wrist.l", "hand.l", "upperarm.r", "lowerarm.r", "wrist.r", "hand.r",
            "upperleg.l", "lowerleg.l", "foot.l", "upperleg.r", "lowerleg.r", "foot.r"]


class Clip:
    """Clip pose à pose : chaque clé porte une pose COMPLÈTE (deltas p/r/y en degrés depuis la pose de repos en T) ;
    le bassin est recalé pour que la roue la plus basse touche le sol (sauf air=True). Canaux en plus : échelle (bulle,
    lunettes, pupilles), cible monde d'un os (casque lancé, patin qui part, patin de location dans la main)."""
    def __init__(self, name, frames, loop=False):
        self.name, self.n, self.loop = name, frames, loop
        self.sig = ab.Signature(arm, name, base=None, loop=loop)
        self.scale = {}          # os -> [(frame, valeur, ease)]
        self.blinks = []
        self.targets = []        # (os, fonction frame -> Matrix armature ou None)

    def key(self, f, pose, ease="inout", mark=None, air=False, lift=0.0):
        p = {b: dict(pose.get(b, {})) for b in set(ALL_BODY) | set(pose)}
        hl = p["hips"].get("loc", (0, 0, 0))
        dz = 0.0 if air else -ground_z({b: d for b, d in p.items() if b != "hips" or True})
        p["hips"]["loc"] = (hl[0], hl[1], hl[2] + dz + lift)
        self.sig.key(f, p, ease=ease, mark=mark)
        return self

    def expr(self, f, e, w=1.0):
        self.sig.expression(f, e, w)
        return self

    def sc(self, bone, f, v, ease="inout"):
        self.scale.setdefault(bone, []).append((f, v, ease))
        return self

    def bake(self):
        orig = ab.write_clip

        def wc(*a, **k):
            if self.blinks:
                k["blink_frac"] = self.blinks
            return orig(*a, **k)
        ab.write_clip = wc
        try:
            act = self.sig.bake()
        finally:
            ab.write_clip = orig
        frames = list(range(self.n + 1))
        ch = {}
        for bone, ks in self.scale.items():
            ks = sorted(ks)
            vals = []
            for f in frames:
                v = ks[0][1] if f <= ks[0][0] else ks[-1][1]
                for (fa, va, _), (fb, vb, eb) in zip(ks, ks[1:]):
                    if fa <= f <= fb:
                        u = 0 if fb == fa else (f - fa) / (fb - fa)
                        v = va + (vb - va) * ab.EASES[eb](u)
                        break
                vals.append(max(v, 0.001))
            for c in range(3):
                ch[(f'pose.bones["{bone}"].scale', c)] = (frames, vals)
        if ch:
            write_ch(act, ch)
        for bone, fn in self.targets:
            bake_target(act, bone, fn, self.n)
        act.frame_start, act.frame_end = 0, self.n
        return act


def write_ch(act, ch):
    arm.animation_data.action = act
    try:
        arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    ab._write(arm, act, ch)
    arm.animation_data.action = None


def bake_target(act, bone, fn, n):
    """Pose un os à une matrice monde (repère armature) image par image, d'après la pose déjà cuite de ses parents."""
    arm.animation_data.action = act
    try:
        arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    pb = arm.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    vals = {"location": [], "rotation_quaternion": []}
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        Mt = fn(f)
        if Mt is None:
            pb.matrix_basis = Matrix.Identity(4)
        else:
            pb.matrix = Mt
        bpy.context.view_layer.update()
        mb = pb.matrix_basis.copy()
        l, q, _ = mb.decompose()
        if vals["rotation_quaternion"] and vals["rotation_quaternion"][-1].dot(q) < 0:
            q = -q
        vals["location"].append(l)
        vals["rotation_quaternion"].append(q)
        # la pose cuite se réévalue à frame_set : on garde la valeur pour l'écrire à la fin
    arm.animation_data.action = None
    pb.matrix_basis = Matrix.Identity(4)       # sinon la pose restée sur l'os serait échantillonnée dans tous les autres clips
    for cb in ab._cbs(act):
        for fc in list(cb.fcurves):
            if fc.data_path in (f'pose.bones["{bone}"].location', f'pose.bones["{bone}"].rotation_quaternion'):
                cb.fcurves.remove(fc)
    fr = list(range(n + 1))
    ch = {}
    for c in range(3):
        ch[(f'pose.bones["{bone}"].location', c)] = (fr, [v[c] for v in vals["location"]])
    for c in range(4):
        ch[(f'pose.bones["{bone}"].rotation_quaternion', c)] = (fr, [v[c] for v in vals["rotation_quaternion"]])
    write_ch(act, ch)


def world_of(act, bone, f):
    """Matrice armature d'un os à l'image f du clip cuit (évaluée par Blender)."""
    arm.animation_data.action = act
    try:
        arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    m = arm.pose.bones[bone].matrix.copy()
    arm.animation_data.action = None
    return m


# ---------------------------------------------------------------- bibliothèque de poses (deltas depuis la pose en T)
ARMS = {"upperarm.l": dict(r=70, y=-8), "lowerarm.l": dict(y=-22), "upperarm.r": dict(r=-70, y=8), "lowerarm.r": dict(y=22)}
POINT_R = {"upperarm.r": dict(r=-6, y=80), "lowerarm.r": dict(y=4), "hand.r": dict(y=-6), "chest": dict(y=12)}
HAND_HIP_L = {"upperarm.l": dict(r=52, y=34), "lowerarm.l": dict(y=-100), "wrist.l": dict(y=-20)}
STANCE = merge(
    {"hips": dict(r=5, y=-8), "spine": dict(p=4, r=-3), "chest": dict(p=-7, y=6), "head": dict(p=-12, y=-12, r=-4),
     "upperleg.l": dict(p=-12, r=-6), "lowerleg.l": dict(p=24), "foot.l": dict(p=-12),
     "upperleg.r": dict(p=-34, r=8, y=10), "lowerleg.r": dict(p=18), "foot.r": dict(p=24)},
    ARMS, HAND_HIP_L)
POWER = merge(STANCE, POINT_R)


def glide_pose(push, lean=1.0):
    """Poussée de patin : la jambe `push` (l/r) pousse sur le côté et en arrière, l'autre glisse fléchie ; bras croisés."""
    base = {"hips": dict(p=16 * lean, y=10, r=-5), "spine": dict(p=12 * lean), "chest": dict(p=6 * lean, y=-12),
            "head": dict(p=-26 * lean, y=4),
            "upperleg.l": dict(p=8, r=-24), "lowerleg.l": dict(p=14), "foot.l": dict(p=-8, y=-10),
            "upperleg.r": dict(p=-40, r=4), "lowerleg.r": dict(p=58), "foot.r": dict(p=-22),
            "upperarm.l": dict(r=58, y=36), "lowerarm.l": dict(y=-18), "upperarm.r": dict(r=-52, y=58), "lowerarm.r": dict(y=46)}
    return base if push == "l" else mirror(base)


CROUCH = {"hips": dict(p=14), "spine": dict(p=24), "chest": dict(p=10, y=14), "head": dict(p=-44, y=-8),
          "upperleg.l": dict(p=-72, r=-8), "lowerleg.l": dict(p=96), "foot.l": dict(p=-24),
          "upperleg.r": dict(p=-50, r=10), "lowerleg.r": dict(p=84), "foot.r": dict(p=-34),
          "upperarm.l": dict(r=38, y=62), "lowerarm.l": dict(y=-20), "upperarm.r": dict(r=-34, y=58), "lowerarm.r": dict(y=74)}
TUCK = {"hips": dict(p=34, y=-8), "spine": dict(p=20), "chest": dict(p=10, y=-22), "head": dict(p=-58, y=14),
        "upperleg.l": dict(p=-62, r=-6), "lowerleg.l": dict(p=86), "foot.l": dict(p=-26),
        "upperleg.r": dict(p=-44, r=8), "lowerleg.r": dict(p=70), "foot.r": dict(p=-30),
        "upperarm.l": dict(r=42, y=-62), "lowerarm.l": dict(y=-70), "upperarm.r": dict(r=-48, y=-64), "lowerarm.r": dict(y=20)}
WHEEL_BONES = ["acc_wheel_lf", "acc_wheel_lb", "acc_wheel_rf", "acc_wheel_rb"]


def wheels(deg):
    return {b: dict(p=deg) for b in WHEEL_BONES}


CLIPS, MARKS = {}, {}


def done(c):
    a = c.bake()
    CLIPS[c.name] = a
    MARKS[c.name] = dict(c.sig.marks, duree_s=round(c.n / ab.FPS, 3))
    return a


# ---- idle_roll (repos : pousse-glisse sur place, poids d'un patin à l'autre, mâche, regard en coin) 4 s
c = Clip("idle_roll", 120, loop=True)
A = POWER if False else STANCE
B = merge(STANCE, {"hips": dict(r=-2, y=-2, loc=(0.03, 0, 0)), "spine": dict(p=6, r=2), "chest": dict(p=-5, y=0), "head": dict(p=-8, y=-20, r=2),
                   "upperleg.l": dict(p=-16, r=-4), "lowerleg.l": dict(p=30), "upperleg.r": dict(p=-26, r=10, y=4), "lowerleg.r": dict(p=24)})
c.key(0, merge(A, wheels(0))).key(30, merge(B, wheels(-25))).key(60, merge(A, wheels(0))).key(90, merge(B, wheels(25))).key(120, merge(A, wheels(0)))
for f in range(0, 121, 12):
    c.expr(f, "smug", 0.7).expr(f + 6, "chew", 0.9) if f < 120 else c.expr(f, "smug", 0.7)
c.blinks = [0.2, 0.62, 0.9]
done(c)

# ---- glide (= run du jeu) : poussées alternées, 1,2 s, roues qui roulent
c = Clip("glide", 36, loop=True)
c.key(0, merge(glide_pose("l"), wheels(0)), "inout").key(18, merge(glide_pose("r"), wheels(540)), "inout")
c.key(36, merge(glide_pose("l"), wheels(1080)), "inout")
c.expr(0, "smug", 0.6).expr(36, "smug", 0.6)
c.sig.keys = [(f, p, "linear" if False else e) for f, p, e in c.sig.keys]
done(c)

# ---- carve_rim (virage couché à 25°, croisés) : strafeL ; strafeR = miroir
for nm, mir in (("carve_rim", False), ("carve_rim_r", True)):
    c = Clip(nm, 48, loop=True)
    lean = {"hips": dict(r=-22, p=12, y=14), "spine": dict(p=8, r=-6), "chest": dict(y=-10), "head": dict(p=-22, r=20, y=-16),
            "upperleg.l": dict(p=-34, r=-10), "lowerleg.l": dict(p=58), "foot.l": dict(p=-20, r=14),
            "upperleg.r": dict(p=-30, r=-6), "lowerleg.r": dict(p=50), "foot.r": dict(p=-16, r=14),
            "upperarm.l": dict(r=-28, y=-4), "lowerarm.l": dict(y=-20), "upperarm.r": dict(r=-78, y=20), "lowerarm.r": dict(y=30)}
    cross = merge(lean, {"upperleg.r": dict(p=-46, r=-26, y=-8), "lowerleg.r": dict(p=70), "upperleg.l": dict(p=-26, r=-4)})
    P = (lambda q: mirror(q)) if mir else (lambda q: q)
    c.key(0, P(merge(lean, wheels(0)))).key(16, P(merge(cross, wheels(240)))).key(32, P(merge(lean, wheels(480))))
    c.key(48, P(merge(lean, wheels(720))))
    c.expr(0, "smug", 0.8).expr(48, "smug", 0.8)
    done(c)

# ---- glide_back (backpedal) : poussées en C, buste droit, roues à l'envers
c = Clip("glide_back", 40, loop=True)
gb = lambda side: merge(glide_pose(side, 0.2), {"upperleg.l" if side == "l" else "upperleg.r": dict(p=-20, r=-18 if side == "l" else 18)})
c.key(0, merge(gb("l"), wheels(0))).key(20, merge(gb("r"), wheels(-300))).key(40, merge(gb("l"), wheels(-600)))
c.expr(0, "angry", 0.4).expr(40, "angry", 0.4)
done(c)

# ---- glide_slow (walk) : la même glisse, amplitude 60 %, 1,6 s
c = Clip("glide_slow", 48, loop=True)
c.key(0, merge(scaled(glide_pose("l"), 0.6), wheels(0))).key(24, merge(scaled(glide_pose("r"), 0.6), wheels(360)))
c.key(48, merge(scaled(glide_pose("l"), 0.6), wheels(720)))
c.expr(0, "chew", 0.6).expr(12, "smug", 0.7).expr(24, "chew", 0.6).expr(36, "smug", 0.7).expr(48, "chew", 0.6)
c.blinks = [0.4]
done(c)

# ---- drop_in_antic (1,1 s) : frein, accroupie, poids en arrière, la BULLE gonfle (minuteur de l'alerte : échelle 1 -> 5,5)
c = Clip("drop_in_antic", 33)
brake = merge(STANCE, {"foot.r": dict(p=34), "upperleg.r": dict(p=-40), "hips": dict(p=-6, loc=(0, 0.06, 0)), "spine": dict(p=-6),
                       "upperarm.l": dict(r=20, y=10), "upperarm.r": dict(r=-20, y=-10)})
c.key(0, STANCE).key(7, brake, "snap", mark="frein").key(16, CROUCH, "out").key(33, merge(CROUCH, {"hips": dict(p=18), "head": dict(p=-48)}),
                                                                                 "inout", mark="pret")
c.sc("acc_gum", 0, 1.0).sc("acc_gum", 5, 1.0).sc("acc_gum", 33, 5.5, "in")
c.expr(0, "smug", 0.6).expr(6, "blow", 1.0).expr(33, "blow", 1.0)
done(c)

# ---- drop_in_go (0,15 s) : POP de la bulle, détente
c = Clip("drop_in_go", 5)
c.key(0, merge(CROUCH, {"hips": dict(p=18), "head": dict(p=-48)})).key(5, merge(TUCK, wheels(90)), "snap", mark="depart")
c.sc("acc_gum", 0, 5.5).sc("acc_gum", 1, 6.2, "out").sc("acc_gum", 2, 0.01, "snap").sc("acc_gum", 5, 0.01)
c.expr(0, "blow", 1.0).expr(2, "surprise", 0.6).expr(5, "angry", 1.0)
done(c)

# ---- drop_in_travel (0,4 s, boucle) : position de vitesse, épaulière devant
c = Clip("drop_in_travel", 12, loop=True)
bob = merge(TUCK, {"hips": dict(p=36, loc=(0, 0, -0.025)), "head": dict(p=-60)})
c.key(0, merge(TUCK, wheels(0))).key(6, merge(bob, wheels(360))).key(12, merge(TUCK, wheels(720)))
c.sc("acc_gum", 0, 0.01).sc("acc_gum", 12, 0.01)
c.expr(0, "angry", 1.0).expr(12, "angry", 1.0)
done(c)

# ---- drop_in_hit (0,3 s) : coup d'épaule puis recul
c = Clip("drop_in_hit", 9)
hitp = merge(TUCK, {"chest": dict(p=4, y=-40), "spine": dict(y=-18), "hips": dict(p=20), "upperarm.l": dict(r=62, y=-20), "head": dict(p=-40, y=24)})
c.key(0, TUCK).key(3, hitp, "snap", mark="impact").key(9, merge(STANCE, {"hips": dict(loc=(0, 0.12, 0))}), "out")
c.sc("acc_gum", 0, 0.01).sc("acc_gum", 9, 0.01)
c.expr(0, "angry", 1.0).expr(3, "shout", 1.0).expr(9, "smug", 0.8)
done(c)

# ---- drop_in_bail (0,8 s) : percute le mur d'en face, tombe sur le dos
c = Clip("drop_in_bail", 24)
slam = merge(TUCK, {"hips": dict(p=-10), "spine": dict(p=-20), "chest": dict(p=-20), "head": dict(p=20),
                    "upperarm.l": dict(r=-40, y=-30), "upperarm.r": dict(r=40, y=30), "lowerarm.l": dict(y=-30), "lowerarm.r": dict(y=30)})
fall = merge(slam, {"hips": dict(p=-50, loc=(0, 0.35, -0.15)), "upperleg.l": dict(p=-70), "upperleg.r": dict(p=-50), "lowerleg.l": dict(p=30),
                    "lowerleg.r": dict(p=50)})
LIE = {"hips": dict(p=-84, loc=(0, 0.75, -0.62)), "spine": dict(p=6), "chest": dict(p=4), "head": dict(p=30, y=20),
       "upperleg.l": dict(p=-70, r=-14), "lowerleg.l": dict(p=40), "upperleg.r": dict(p=-90, r=10), "lowerleg.r": dict(p=20),
       "upperarm.l": dict(r=10, y=-10), "lowerarm.l": dict(y=-30), "upperarm.r": dict(r=-10, y=10), "lowerarm.r": dict(y=30)}
c.key(0, TUCK).key(4, slam, "snap", mark="mur").key(12, fall, "linear", air=True).key(24, LIE, "bounce", air=True, mark="au_sol")
c.sc("acc_gum", 0, 0.01).sc("acc_gum", 24, 0.01)
c.expr(0, "angry", 1.0).expr(4, "surprise", 1.0).expr(12, "pain", 1.0).expr(24, "dazed", 1.0)
done(c)

# ---- stun_bail (1,8 s, boucle) : sur le dos, tourne comme une toupie, patins en l'air (FENÊTRE)
c = Clip("stun_bail", 54, loop=True)
for k, f in enumerate((0, 13, 27, 40, 54)):
    kick = 14 if k % 2 else -14
    c.key(f, merge(LIE, {"hips": dict(p=-84, y=360 * f / 54, loc=(0, 0.75, -0.62)), "upperleg.l": dict(p=-80 + kick), "upperleg.r": dict(p=-80 - kick),
                         "upperarm.l": dict(r=-10 - kick, y=-20), "upperarm.r": dict(r=10 - kick, y=20)}, wheels(f * 20)), "linear", air=True)
c.expr(0, "dazed", 1.0).expr(54, "dazed", 1.0)
done(c)

# ---- hip_check_antic (0,9 s) : roule à côté de toi, armée des hanches ; hip_check (0,2 s) : hanche dehors, bras en l'air
c = Clip("hip_check_antic", 27)
coil = merge(STANCE, {"hips": dict(y=38, r=-12), "spine": dict(y=-12), "chest": dict(y=-24, p=4), "head": dict(y=-30, p=-14),
                      "upperleg.l": dict(p=-30), "lowerleg.l": dict(p=46), "upperleg.r": dict(p=-30, r=4), "lowerleg.r": dict(p=40),
                      "upperarm.l": dict(r=-20, y=10), "lowerarm.l": dict(y=-70), "upperarm.r": dict(r=20, y=-10), "lowerarm.r": dict(y=70)})
c.key(0, STANCE).key(18, coil, "out", mark="armee").key(27, merge(coil, {"hips": dict(y=44)}), "inout")
c.expr(0, "smug", 0.7).expr(14, "smug", 1.0).expr(27, "angry", 0.8)
done(c)
c = Clip("hip_check", 6)
check = merge(coil, {"hips": dict(y=-42, r=20, loc=(0.12, 0, 0)), "spine": dict(y=6, r=-8), "chest": dict(y=16), "head": dict(y=10, p=-6),
                     "upperarm.l": dict(r=-70, y=0), "lowerarm.l": dict(y=-20), "upperarm.r": dict(r=70, y=0), "lowerarm.r": dict(y=20)})
c.key(0, merge(coil, {"hips": dict(y=44)})).key(2, check, "snap", mark="impact").key(6, check, "linear")
c.expr(0, "angry", 0.8).expr(2, "shout", 1.0).expr(6, "laugh", 0.8)
done(c)

# ---- parried_spin (1,6 s) : part en toupie, bras qui moulinent (FENÊTRE)
c = Clip("parried_spin", 48)
spin = merge(STANCE, {"upperarm.l": dict(r=-10, y=0), "upperarm.r": dict(r=10, y=0), "lowerarm.l": dict(y=-10), "lowerarm.r": dict(y=10),
                      "head": dict(p=10)})
for k, f in enumerate((0, 8, 16, 24, 32)):
    c.key(f, merge(spin, {"hips": dict(y=180 * k), "upperarm.l": dict(r=-30 if k % 2 else 20), "upperarm.r": dict(r=30 if k % 2 else -20)}),
          "linear")
c.key(48, merge(STANCE, {"hips": dict(y=720, r=8), "head": dict(p=14, r=-12)}), "out")
c.expr(0, "surprise", 1.0).expr(16, "dazed", 1.0).expr(48, "dazed", 0.8)
done(c)

# ---- rental_antic (1,0 s) : arrache un patin de location, le fait tourner deux fois par les lacets ; rental_throw (0,25 s)
WIND = merge(STANCE, {"upperarm.r": dict(r=62, y=20), "lowerarm.r": dict(y=40), "chest": dict(y=20, p=-6), "head": dict(y=-18, p=-14),
                      "upperleg.r": dict(p=-20, r=10)})
c = Clip("rental_antic", 30)
grab = merge(STANCE, {"upperarm.r": dict(r=-30, y=70), "lowerarm.r": dict(y=120), "chest": dict(y=-14), "head": dict(y=10, p=-4)})
c.key(0, STANCE).key(8, grab, "out", mark="arrache").key(16, WIND, "inout").key(30, merge(WIND, {"chest": dict(y=26)}), "inout")
c.expr(0, "smug", 0.7).expr(8, "smug", 1.0).expr(16, "laugh", 0.6).expr(30, "angry", 0.9)
done(c)
c = Clip("rental_throw", 8)
sling = merge(STANCE, {"upperarm.r": dict(r=-10, y=86), "lowerarm.r": dict(y=0), "chest": dict(y=-22, p=10), "spine": dict(y=-10),
                       "head": dict(y=6, p=-10), "upperleg.r": dict(p=-44)})
c.key(0, merge(WIND, {"chest": dict(y=26)})).key(3, sling, "snap", mark="lacher").key(8, sling, "linear")
c.expr(0, "angry", 0.9).expr(3, "shout", 1.0).expr(8, "smug", 0.8)
done(c)

# ---- lace_check (1,5 s, FENÊTRE) : sur un patin, l'autre levé devant elle, relace ; souffle
c = Clip("lace_check", 45)
lace = {"hips": dict(p=10), "spine": dict(p=30), "chest": dict(p=18), "head": dict(p=22, y=8),
        "upperleg.l": dict(p=-14, r=-4), "lowerleg.l": dict(p=26), "foot.l": dict(p=-12),
        "upperleg.r": dict(p=-88, r=6), "lowerleg.r": dict(p=64), "foot.r": dict(p=8),
        "upperarm.l": dict(r=42, y=-72), "lowerarm.l": dict(y=-44), "upperarm.r": dict(r=-46, y=72), "lowerarm.r": dict(y=44)}
c.key(0, STANCE).key(10, lace, "out")
for k, f in enumerate((16, 22, 28, 34)):
    c.key(f, merge(lace, {"lowerarm.l": dict(y=-44 - (8 if k % 2 else 0)), "lowerarm.r": dict(y=44 + (0 if k % 2 else 8))}), "inout")
c.key(45, STANCE, "inout")
c.expr(0, "smug", 0.5).expr(10, "neutral").expr(36, "blow", 0.8).expr(45, "smug", 0.7)
c.blinks = [0.5]
done(c)

# ---- hit_light (0,35 s) : tête en arrière, la bulle s'écrase
c = Clip("hit_light", 11)
c.key(0, STANCE).key(3, merge(STANCE, {"head": dict(p=-34, y=8), "chest": dict(p=-12), "spine": dict(p=-6)}), "snap").key(11, STANCE, "out")
c.sc("acc_gum", 0, 1.0).sc("acc_gum", 3, 0.35, "snap").sc("acc_gum", 11, 1.0)
c.expr(0, "smug", 0.5).expr(3, "pain", 1.0).expr(11, "angry", 0.6)
done(c)

# ---- hit_heavy (0,7 s) : recule d'un mètre sur ses roues, moulinets de bras
c = Clip("hit_heavy", 21)
back = merge(STANCE, {"hips": dict(p=-12, loc=(0, 0.35, 0)), "spine": dict(p=-14), "head": dict(p=-24), "upperarm.l": dict(r=-20, y=-40),
                      "upperarm.r": dict(r=20, y=40)})
back2 = merge(back, {"hips": dict(loc=(0, 0.6, 0)), "upperarm.l": dict(r=10, y=60), "upperarm.r": dict(r=-10, y=-60)})
c.key(0, STANCE).key(4, back, "snap").key(12, merge(back2, wheels(-200)), "out").key(21, merge(STANCE, {"hips": dict(loc=(0, 0.6, 0))}), "inout")
c.sc("acc_gum", 0, 1.0).sc("acc_gum", 4, 0.3, "snap").sc("acc_gum", 21, 1.0)
c.expr(0, "smug", 0.4).expr(4, "pain", 1.0).expr(14, "angry", 1.0).expr(21, "angry", 0.8)
done(c)

# ---- stunned (1,5 s, boucle) : tête qui dodeline, roues qui roulent sur place
c = Clip("stunned", 45, loop=True)
woz = lambda a: merge(STANCE, {"head": dict(p=12 + 10 * math.sin(a), r=14 * math.cos(a), y=0), "chest": dict(p=8, r=-6 * math.cos(a)),
                               "upperarm.l": dict(r=78, y=0), "upperarm.r": dict(r=-78, y=0), "lowerarm.l": dict(y=-6), "lowerarm.r": dict(y=6),
                               "upperleg.l": dict(p=-20), "lowerleg.l": dict(p=36), "upperleg.r": dict(p=-20, r=6), "lowerleg.r": dict(p=36)})
for k in range(5):
    c.key(k * 11 if k < 4 else 45, merge(woz(k * math.pi / 2), wheels(20 * math.sin(k * math.pi / 2))), "inout")
c.expr(0, "dazed", 1.0).expr(45, "dazed", 1.0)
done(c)

# ---- disco_lap (phase 2, 2,6 s) : un tour complet autour de toi, roues allumées, couchée dans le virage
c = Clip("disco_lap", 78)
dl = merge({"hips": dict(r=-26, p=14, y=16), "spine": dict(p=8, r=-8), "head": dict(p=-20, r=22, y=-30),
            "upperleg.l": dict(p=-40, r=-10), "lowerleg.l": dict(p=66), "upperleg.r": dict(p=-30, r=-6), "lowerleg.r": dict(p=50),
            "upperarm.l": dict(r=-60, y=10), "lowerarm.l": dict(y=-40), "upperarm.r": dict(r=-82, y=24), "lowerarm.r": dict(y=40)})
for k, f in enumerate((0, 13, 26, 39, 52, 65, 78)):
    x = merge(dl, {"upperleg.r": dict(p=-46, r=-26)}) if k % 2 else dl
    c.key(f, merge(x, wheels(f * 25)), "inout")
c.expr(0, "smug", 1.0).expr(30, "laugh", 0.8).expr(78, "smug", 1.0)
done(c)

# ---- disco_dizzy (1,5 s, FENÊTRE) : s'arrête, pupilles qui rapetissent
c = Clip("disco_dizzy", 45)
c.key(0, dl).key(8, merge(STANCE, {"head": dict(p=10, r=12)}), "out")
for k, f in enumerate((16, 26, 36)):
    c.key(f, merge(STANCE, {"head": dict(p=12, r=-14 if k % 2 else 14), "chest": dict(r=6 if k % 2 else -6),
                            "upperarm.l": dict(r=76, y=0), "upperarm.r": dict(r=-76, y=0)}), "inout")
c.key(45, STANCE, "inout")
for b in ("face_eye_l", "face_eye_r"):
    c.sc(b, 0, 1.0).sc(b, 10, 0.45, "out").sc(b, 38, 0.45).sc(b, 45, 1.0)
c.expr(0, "surprise", 0.8).expr(10, "dazed", 1.0).expr(45, "dazed", 0.6)
done(c)

# ---- victory_taunt (= cheer, 3 s, boucle) : tours lents, mains derrière la tête, bulle
c = Clip("victory_taunt", 90, loop=True)
hb = {"upperarm.l": dict(r=-50, y=34), "lowerarm.l": dict(y=-150), "upperarm.r": dict(r=50, y=-34), "lowerarm.r": dict(y=150),
      "head": dict(p=-14, y=-14), "chest": dict(p=-10)}
c.key(0, merge(glide_pose("l", 0.3), hb, wheels(0))).key(45, merge(glide_pose("r", 0.3), hb, wheels(400))).key(90, merge(glide_pose("l", 0.3), hb, wheels(800)))
c.sc("acc_gum", 0, 1.0).sc("acc_gum", 30, 2.6, "in").sc("acc_gum", 60, 1.0, "out").sc("acc_gum", 90, 1.0)
c.expr(0, "smug", 1.0).expr(20, "blow", 0.8).expr(60, "laugh", 0.9).expr(90, "smug", 1.0)
done(c)

# ---- idle_taunt (3,2 s) : souffle une bulle moyenne, POP sur son nez, la décolle du doigt, te pointe
c = Clip("idle_taunt", 96)
peel = merge(STANCE, {"upperarm.l": dict(r=-30, y=-74), "lowerarm.l": dict(y=-128), "head": dict(p=-6, y=-6)})
c.key(0, STANCE).key(40, STANCE).key(46, merge(STANCE, {"head": dict(p=-20)}), "snap").key(58, peel, "out").key(68, peel)
c.key(80, POWER, "back", mark="pointe").key(96, POWER)
c.sc("acc_gum", 0, 1.0).sc("acc_gum", 40, 3.4, "in").sc("acc_gum", 44, 0.01, "snap").sc("acc_gum", 96, 0.01)
c.expr(0, "smug", 0.7).expr(10, "blow", 1.0).expr(44, "surprise", 1.0).expr(58, "angry", 0.4).expr(80, "smug", 1.0).expr(96, "smug", 1.0)
done(c)

# ---- turn_pivot (0,4 s) : pivote sur son frein
c = Clip("turn_pivot", 12)
piv = merge(STANCE, {"foot.r": dict(p=34), "hips": dict(y=-40), "chest": dict(y=-20), "head": dict(y=-20)})
c.key(0, STANCE).key(5, piv, "out").key(12, STANCE, "back")
c.expr(0, "smug", 0.7).expr(12, "smug", 0.7)
done(c)

# ---- phase_transition (2,4 s) : 0,3 arrache le casque · 0,7 le lance · 1,3 lunettes · 1,9 frappe les freins (roues allumées)
c = Clip("phase_transition", 72)
grabh = merge(STANCE, {"upperarm.r": dict(r=64, y=-20), "lowerarm.r": dict(y=96), "upperarm.l": dict(r=-64, y=20), "lowerarm.l": dict(y=-96),
                       "head": dict(p=8)})
throwh = merge(STANCE, {"upperarm.r": dict(r=-8, y=84), "lowerarm.r": dict(y=4), "chest": dict(y=30, p=12), "spine": dict(y=12),
                        "head": dict(p=-14, y=-14), "upperleg.r": dict(p=-46)})
shades = merge(STANCE, {"upperarm.l": dict(r=-22, y=-78), "lowerarm.l": dict(y=-104), "head": dict(p=-10, y=0)})
stomp = merge(STANCE, {"foot.r": dict(p=36), "upperleg.r": dict(p=-40), "upperleg.l": dict(p=-30), "lowerleg.l": dict(p=48),
                       "upperarm.l": dict(r=-10, y=0), "upperarm.r": dict(r=10, y=0), "lowerarm.l": dict(y=-10), "lowerarm.r": dict(y=10),
                       "head": dict(p=-18)})
c.key(0, STANCE).key(4, merge(STANCE, {"head": dict(p=-26), "chest": dict(p=-12)}), "snap", mark="coup").key(9, grabh, "out", mark="arrache")
c.key(14, merge(grabh, {"upperarm.r": dict(r=70, y=-50), "chest": dict(y=-16)}), "inout").key(21, throwh, "snap", mark="lance")
c.key(31, throwh).key(39, shades, "inout", mark="lunettes").key(48, shades).key(57, stomp, "snap", mark="freins").key(72, POWER, "inout")
c.sc("acc_shades", 0, 0.01).sc("acc_shades", 39, 0.01).sc("acc_shades", 45, 1.15, "back").sc("acc_shades", 49, 1.0)
c.expr(0, "pain", 0.8).expr(9, "angry", 1.0).expr(21, "shout", 1.0).expr(40, "smug", 0.8).expr(57, "shout", 0.9).expr(72, "angry", 0.8)
act = done(c)
REST_HEL = arm.data.bones["acc_helmet"].matrix_local.copy()
REST_HEAD = arm.data.bones["head"].matrix_local.copy()
REST_HANDR = arm.data.bones["hand.r"].matrix_local.copy()
mh = {f: world_of(act, "head", f) for f in range(73)}
mr = {f: world_of(act, "hand.r", f) for f in range(73)}
on_head = lambda f: mh[f] @ REST_HEAD.inverted() @ REST_HEL


def in_hand(f):
    """Casque tenu par la main droite (coque au-dessus de la paume), légèrement basculé."""
    return (Matrix.Translation(mr[f].translation + Vector((0, -0.05, 0.10))) @ Matrix.Rotation(math.radians(-20), 4, "X")
            @ Matrix.Translation(-REST_HEL.translation) @ REST_HEL)


def helmet_path(f):
    if f <= 9:
        return on_head(f)
    if f <= 14:
        u = (f - 9) / 5
        a, b = on_head(f), in_hand(f)
        return Matrix.LocRotScale(a.translation.lerp(b.translation, u), a.to_quaternion().slerp(b.to_quaternion(), u), None)
    if f <= 21:
        return in_hand(f)
    t = (f - 21) / 30.0                                # vol : vers l'avant (-Y), en cloche, en tournant
    p0 = in_hand(21).translation
    pos = p0 + Vector((0.2 * t, -6.0 * t, 1.6 * t - 2.6 * t * t))
    return Matrix.Translation(pos) @ Matrix.Rotation(-t * 9.0, 4, "X") @ Matrix.Translation(-REST_HEL.translation) @ REST_HEL


bake_target(act, "acc_helmet", helmet_path, 72)

# ---- ko (2,2 s) : recule sans contrôle, tombe à la renverse, son patin droit part en l'air et retombe près de toi
c = Clip("ko", 66)
wind1 = merge(back, {"hips": dict(loc=(0, 0.3, 0)), "upperarm.l": dict(r=-60, y=-20), "upperarm.r": dict(r=60, y=40)})
wind2 = merge(back, {"hips": dict(loc=(0, 0.65, 0)), "upperarm.l": dict(r=30, y=60), "upperarm.r": dict(r=-30, y=-60)})
kick = merge(fall, {"hips": dict(p=-60, loc=(0, 0.95, -0.2)), "upperleg.r": dict(p=-110), "lowerleg.r": dict(p=0), "foot.r": dict(p=-20)})
c.key(0, STANCE).key(5, back, "snap").key(14, merge(wind1, wheels(-200)), "inout").key(22, merge(wind2, wheels(-400)), "inout")
c.key(32, kick, "inout", air=True, mark="patin_part").key(46, merge(LIE, {"hips": dict(loc=(0, 1.15, -0.62))}), "bounce", air=True)
c.key(66, merge(LIE, {"hips": dict(loc=(0, 1.15, -0.62)), "head": dict(p=36, y=30)}), "inout", air=True, mark="ko")
c.expr(0, "pain", 1.0).expr(14, "surprise", 1.0).expr(32, "pain", 1.0).expr(46, "dazed", 1.0).expr(66, "dazed", 1.0)
act = done(c)
REST_SK = arm.data.bones["acc_skate_r"].matrix_local.copy()
mf = {f: world_of(act, "foot.r", f) for f in range(67)}
REST_FR = arm.data.bones["foot.r"].matrix_local.copy()
on_foot = lambda f: mf[f] @ REST_FR.inverted() @ REST_SK


def skate_path(f):
    if f <= 32:
        return on_foot(f)
    t = min(1.0, (f - 32) / 26.0)                      # part en l'air, retombe devant elle (près de toi)
    p0 = on_foot(32).translation
    land = Vector((-0.5, -1.6, 0.30))
    pos = p0.lerp(land, t) + Vector((0, 0, 2.4 * t * (1 - t)))
    if f > 58:
        pos.z += 0.06 * math.sin((f - 58) * 1.3) * math.exp(-(f - 58) * 0.4)
    rot = Matrix.Rotation(-t * 4 * math.pi, 4, "X") if t < 1 else Matrix.Identity(4)
    return Matrix.Translation(pos) @ rot @ Matrix.Translation(-REST_SK.translation) @ REST_SK


bake_target(act, "acc_skate_r", skate_path, 66)

# ---- intro (6 s) : descend du plongeoir, deux tours de margelle, arrêt au frein, bulle, POP, doigt pointé
c = Clip("intro", 180)
c.key(0, merge(CROUCH, {"head": dict(p=-20)})).key(14, merge(TUCK, {"hips": dict(loc=(0, 0, 0.5))}), "out", air=True)
c.key(26, merge(CROUCH, wheels(0)), "in", mark="atterrit")
for k, f in enumerate((40, 56, 72, 88, 104)):
    c.key(f, merge(glide_pose("l" if k % 2 else "r"), wheels(f * 18)), "inout")
c.key(118, merge(brake, wheels(1900)), "snap", mark="frein").key(128, STANCE)
c.key(150, STANCE).key(160, POWER, "back", mark="pointe").key(180, POWER)
c.sc("acc_gum", 0, 1.0).sc("acc_gum", 128, 1.0).sc("acc_gum", 148, 3.8, "in").sc("acc_gum", 150, 0.01, "snap").sc("acc_gum", 180, 0.01)
c.expr(0, "smug", 0.8).expr(26, "smug", 1.0).expr(118, "angry", 0.6).expr(128, "blow", 1.0).expr(150, "surprise", 0.5).expr(160, "smug", 1.0)
done(c)

# ---- noms du jeu : la glisse remplace la course, etc. (le moteur prend le PREMIER clip d'un nom, ceux du GLB d'abord)
ALIAS = {"idle": "idle_roll", "run": "glide", "walk": "glide_slow", "strafeL": "carve_rim", "strafeR": "carve_rim_r", "backpedal": "glide_back",
         "hit": "hit_light", "hitB": "hit_heavy", "death": "ko", "deathB": "ko", "cheer": "victory_taunt", "cheering": "victory_taunt",
         "spawnAir": "intro"}
for game, src in ALIAS.items():
    old = bpy.data.actions.get(game)
    if old:
        bpy.data.actions.remove(old)
    a = bpy.data.actions[src].copy()
    a.name = game
    a["boss_clip"] = True
    a.use_fake_user = True
    if src in ab.MORPH_LOG:
        ab.MORPH_LOG[game] = ab.MORPH_LOG[src]
print(f"[anim] clips signature : {sorted(CLIPS)}", flush=True)
# chaque clip porte des pistes pour TOUS les os d'accessoire (au repos s'ils ne bougent pas) : un os sans piste garderait
# la pose du clip précédent (Blender à l'échantillonnage, three.js au mélange)
FORCE = ["acc_helmet", "acc_skate_r", "acc_shades", "acc_gum", "face_eye_l", "face_eye_r"] + WHEEL_BONES
for a_ in [a for a in bpy.data.actions if a.get("boss_clip")]:
    have = {(fc.data_path, fc.array_index) for cb in ab._cbs(a_) for fc in cb.fcurves}
    f0, f1 = a_.frame_range
    ch = {}
    for b in FORCE:
        for prop, n_, rest in (("location", 3, (0, 0, 0)), ("rotation_quaternion", 4, (1, 0, 0, 0)), ("scale", 3, (1, 1, 1))):
            for i in range(n_):
                dp = f'pose.bones["{b}"].{prop}'
                if (dp, i) not in have:
                    ch[(dp, i)] = ([f0, f1], [rest[i], rest[i]])
    if ch:
        write_ch(a_, ch)

# ====================================================================================== aperçu des poses (Blender) puis export
if "--debug-spike" in ARGV:
    a_ = bpy.data.actions["glide"]
    mk.reset_pose(arm)
    P0s = {n_: mk._deformed(o) for n_, o in parts.items()}
    arm.animation_data.action = a_
    arm.animation_data.action_slot = a_.slots[0]
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    for name_, o in parts.items():
        P = mk._deformed(o)
        E = np.array([e.vertices[:] for e in o.data.edges])
        L0 = np.linalg.norm(P0s[name_][E[:, 0]] - P0s[name_][E[:, 1]], axis=1)
        L_ = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) - L0
        k = int(np.argmax(L_))
        vi = E[k][0]
        tag = TAG.get(int(item_of(o)[vi]), "corps")
        print(f"[spike] {name_:16s} arête max {L_[k]:.3f} sommet {vi} pièce {tag} groupes "
              f"{[(o.vertex_groups[g.group].name, round(g.weight, 2)) for g in o.data.vertices[vi].groups]}", flush=True)
        a_v, b_v = E[k]
        itx = item_of(o)
        print(f"[spike]    arête {a_v}-{b_v} repos {tuple(np.round(P0s[name_][a_v], 3))} {tuple(np.round(P0s[name_][b_v], 3))} "
              f"items {itx[a_v]} {itx[b_v]} co {tuple(round(x, 3) for x in o.data.vertices[a_v].co)}; "
              f"nb arêtes > 0.05 : {int((L_ > 0.05).sum())}", flush=True)
    arm.animation_data.action = None
if "--debug-bones" in ARGV:
    for nm in ("idle_roll", "glide"):
        for b in ("foot.r", "acc_skate_r", "acc_wheel_rf", "acc_wheel_lf", "sec_lacer_01", "sec_rentf_02"):
            m_ = world_of(bpy.data.actions[nm], b, 0)
            print(f"[dbg] {nm} {b:14s} pose {tuple(round(x, 3) for x in m_.translation)} repos {tuple(round(x, 3) for x in arm.data.bones[b].head_local)}",
                  flush=True)
    a_ = bpy.data.actions["idle_roll"]
    for cb in ab._cbs(a_):
        for fc in cb.fcurves:
            if "acc_wheel_rf" in fc.data_path or "acc_skate_r" in fc.data_path:
                print("[dbg] courbe", fc.data_path, fc.array_index, [round(k.co.y, 3) for k in fc.keyframe_points[:3]], flush=True)
if opt("--sheet"):
    import preview
    names = opt("--sheet").split(",")
    poses = []
    for nm in names:
        a = bpy.data.actions[nm]
        f0, f1 = a.frame_range
        for k in range(4):
            poses.append((nm, round(f0 + (f1 - f0) * k / 3)))
    p1 = [o for n, o in parts.items() if not n.startswith("Rhonda_p2")]
    for n, o in parts.items():
        o.hide_render = n.startswith("Rhonda_p2")
    out = preview.pose_sheet(arm, p1, poses, os.path.join(WORK, "poses"), cols=4, clay_mat=False, target=(0, 0, 1.3), dist=7.5, az=30, el=6,
                             size=(380, 460))
    print("[sheet]", out, flush=True)

# échelle de boss : 2,1 x la hauteur du héros (phase 1, au repos, roues au sol -> sommet du chignon)
zmax = max((o.matrix_world @ v.co).z for n, o in parts.items() if not n.startswith("Rhonda_p2") for v in o.data.vertices)
S = round(TIMES_HERO * HERO_H / zmax, 4)
print(f"[échelle] hauteur au repos {zmax:.3f} u -> bossScale {S}", flush=True)
for o in parts.values():                         # attributs de travail : inutiles en jeu
    for nm in ("pcol", "regA", "regB", "regC", "region", "item", "grp", "swatch", "along"):
        a = o.data.attributes.get(nm)
        if a:
            o.data.attributes.remove(a)
if "--no-export" not in ARGV:
    mk.reset_pose(arm)
    ab.export_boss(OUTGLB, arm, scale=S)
    meta = rf.meta(arm)
    json.dump(dict(bossScale=S, bones=len(arm.data.bones), clips=sorted(a.name for a in bpy.data.actions if a.get("boss_clip")),
                   marks=MARKS, aliases=ALIAS, chains=list(meta["chains"]), shapes=meta["shapes"]),
              open(os.path.join(SRC, "rhonda_rig.json"), "w"), indent=1)
print("[done] anim", flush=True)
sys.stdout.flush()
os._exit(0)
