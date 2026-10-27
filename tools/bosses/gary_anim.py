"""Gary the Muskrat : animation ENTIÈRE (fiche #16). Ouvre le modèle skinné de gary_final.py, cuit :
  * les clips du jeu (anim_bake : mouvement secondaire de la queue, oreilles, moustaches, poutre, volets, pancartes,
    clés, prise, fléau ; visage ; clignements ; respiration du ventre) ;
  * des pistes ajoutées : hélice du crâne, pupilles qui ne tiennent pas en place, projecteurs qui oscillent ;
  * les clips « visage seul » face_* ;
  * les clips signature du dossier (§6) : alerte et attaques, réactions, transition de phase, phase 2, K.O., entrée...
puis exporte à l'échelle de boss (bossScale dans les extras du nœud Rig).

    blender --background --python tools/bosses/gary_anim.py -- --blend <gary_skinned.blend> --out <gary_raw.glb> [--scale S] [--quick]
"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(line_buffering=True)
import rig_full as rf
import anim_bake as ab

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d=None: ARGV[ARGV.index(k) + 1] if k in ARGV else d
bpy.ops.wm.open_mainfile(filepath=opt("--blend"))
arm = bpy.data.objects["Rig"]
FPS = ab.FPS
R = math.radians
log = lambda *a: print("[anim]", *a, flush=True)

# ------------------------------------------------------------------------------------- échelle : 2,7 fois le héros (poutre comprise)
HERO_H = 2.17
zmax = max((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Gary_p2") for v in o.data.vertices)
SCALE = float(opt("--scale", 0)) or round(2.7 * HERO_H / zmax, 3)
log(f"hauteur du modèle {zmax:.3f} (unités du rig) -> échelle de boss ×{SCALE}")

# ------------------------------------------------------------------------------------- visage : expressions propres à Gary
ab.EXPR["sulk"] = dict(b={"brow": (0, -8, 0), "lid_up": (18, 0, 0)}, s={"angry": 0.35})                 # il boude (paupières mi-closes)
ab.EXPR["flop"] = dict(b={"brow": (0, -20, 0), "lid_up": (34, 0, 0), "jaw": (28, 0, 0)}, s={"squash": 1.0, "mouthO": 0.8})
ab.EXPR["hurt"] = dict(b={"brow": (0, 18, 0), "lid_up": (44, 0, 0), "jaw": (22, 0, 0)}, s={"pain": 1.0, "dent": 1.0})
ab.EXPR["puff"] = dict(b={"jaw": (16, 0, 0), "lid_up": (10, 0, 0)}, s={"mouthO": 0.7, "dazed": 0.3})
ab.CLIP_EXPR["idle"] = [(0, "sulk", 0.7), (1, "sulk", 0.7)]
ab.CLIP_EXPR["walk"] = [(0, "sulk", 0.6), (1, "sulk", 0.6)]
ab.CLIP_EXPR["hitB"] = [(0, "neutral", 0), (0.12, "hurt", 1.0), (0.6, "hurt", 0.8), (1, "dazed", 0.5)]

# ------------------------------------------------------------------------------------- 1. clips du jeu + visage seul
QUICK = "--quick" in ARGV
rep = ab.bake_game_clips(arm, only=({"idle", "run", "hit", "cheer", "walk"} if QUICK else None))
ab.bake_face_clips(arm)
GAME = sorted(rep)
log(f"{len(GAME)} clips du jeu cuits")

fk = ab.FK(arm)


def channel(action, bone, prop, n_idx, frames, values_by_idx):
    arm.animation_data.action = action
    for i in range(n_idx):
        fc = action.fcurve_ensure_for_datablock(arm, f'pose.bones["{bone}"].{prop}', index=i)
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(frames))
        co = [0.0] * (2 * len(frames))
        co[0::2] = frames
        co[1::2] = values_by_idx[i]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.update()
    arm.animation_data.action = None


def rot_track(action, bone, fn):
    """fn(t, dur) -> (axe monde, angle en degrés) ; écrit la rotation (repère de repos du parent, comme anim_bake)."""
    f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
    dur = (f1 - f0) / FPS
    frames = list(range(f0, f1 + 1))
    qs = []
    for f in frames:
        ax, deg = fn((f - f0) / FPS, dur)
        q = fk.conj_rest(bone, Matrix.Rotation(R(deg), 3, Vector(ax)))
        if qs and qs[-1].dot(q) < 0:
            q = Quaternion((-q.w, -q.x, -q.y, -q.z))
        qs.append(q)
    channel(action, bone, "rotation_quaternion", 4, frames, [[q[c] for q in qs] for c in range(4)])


def loc_track(action, bone, fn):
    """fn(t, dur) -> déplacement MONDE (unités du rig) ; converti dans le repère de repos de l'os."""
    f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
    dur = (f1 - f0) / FPS
    frames = list(range(f0, f1 + 1))
    Rr = fk.rest_rot[bone].inverted()
    vals = [Rr @ Vector(fn((f - f0) / FPS, dur)) for f in frames]
    channel(action, bone, "location", 3, frames, [[v[c] for v in vals] for c in range(3)])


def cyc(rate, dur):
    """Nombre entier de cycles proche de rate × dur (les boucles se referment)."""
    return max(1, round(rate * dur))


def fan(action, rate=1.4):
    rot_track(action, "acc_fan", lambda t, d: ((0, 0, 1), 360.0 * cyc(rate, d) * t / max(d, 1e-6)))


def pupils(action, amp=9.0, rate=0.7):
    for k, bn in enumerate(("face_eye_l", "face_eye_r")):
        rot_track(action, bn, lambda t, d, k=k: ((0, 0, 1), amp * math.sin(2 * math.pi * cyc(rate, d) * t / d + k * 1.9)
                                                 + 0.5 * amp * math.sin(2 * math.pi * cyc(rate * 2.3, d) * t / d + k)))


def par_sway(action, amp=5.0, rate=0.45):
    for k, bn in enumerate(("acc_par_l", "acc_par_r")):
        rot_track(action, bn, lambda t, d, k=k: ((0, 0, 1), amp * math.sin(2 * math.pi * cyc(rate, d) * t / d + k * 2.2)))


for name in GAME:
    a = bpy.data.actions[name]
    fan(a, 2.6 if name in ("run", "hit", "hitB", "throw", "cast", "castLong") else 1.2)
    pupils(a, 9.0 if name in ("idle", "walk", "cheer") else 5.0)
    if name in ("idle", "walk", "cheer"):
        par_sway(a)

# ------------------------------------------------------------------------------------- 2. clips signature (dossier §6)
SIG = []


def S(name, base="idle", base_t=0.0, loop=False):
    s = ab.Signature(arm, name, base=base, base_t=base_t, loop=loop)
    SIG.append(s)
    return s


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = {**out.get(k, {}), **v}
    return out


ZERO = lambda bones: {b: dict(p=0, r=0, y=0) for b in bones}
CORE = ["hips", "spine", "chest", "head", "upperarm.l", "upperarm.r", "lowerarm.l", "lowerarm.r", "upperleg.l", "upperleg.r",
        "lowerleg.l", "lowerleg.r", "acc_par_l", "acc_par_r", "acc_mhead"]
REST = merge(ZERO(CORE), {"hips": dict(loc=(0, 0, 0))})

# --- SPOTLIGHT DROP (signature) : viser, alerte 1,0 s, bond, plat ventre, étourdi, se relever
TRACK_END = {"upperarm.l": dict(r=-55, p=-25), "upperarm.r": dict(r=55, p=-25), "chest": dict(y=0, p=-4), "acc_par_l": dict(p=22, y=0),
             "acc_par_r": dict(p=22, y=0), "head": dict(p=-4)}
s = S("spot_track")
s.key(0, {})
s.key(6, {"upperarm.l": dict(r=-55, p=-20), "upperarm.r": dict(r=55, p=-20), "chest": dict(y=14), "head": dict(y=10),
          "acc_par_l": dict(y=22, p=14), "acc_par_r": dict(y=22, p=14)}, ease="out")
s.key(12, {"chest": dict(y=-12), "head": dict(y=-8), "acc_par_l": dict(y=-20, p=18), "acc_par_r": dict(y=-20, p=18)}, ease="inout")
s.key(18, TRACK_END, ease="inout", mark="vise")
s.expression(0, "sulk", 0.6).expression(8, "angry", 1.0).expression(18, "angry", 1.0)

LOCK = {"hips": dict(p=-4, loc=(0, 0.02, 0.07)), "spine": dict(p=-8), "chest": dict(p=-12, y=0), "head": dict(p=-12),
        "upperarm.l": dict(p=-168, r=-14), "upperarm.r": dict(p=-168, r=14), "lowerarm.l": dict(p=-12), "lowerarm.r": dict(p=-12),
        "acc_par_l": dict(p=30, y=0), "acc_par_r": dict(p=30, y=0)}
s = S("spot_lock")
s.key(0, TRACK_END)
s.key(9, LOCK, ease="back", mark="alerte")
s.key(16, {"upperarm.l": dict(p=-172, r=-10), "upperarm.r": dict(p=-164, r=18), "head": dict(p=-15)}, ease="inout")
s.key(23, {"upperarm.l": dict(p=-165, r=-17), "upperarm.r": dict(p=-171, r=11), "head": dict(p=-10)}, ease="inout")
s.key(30, LOCK, ease="inout", mark="fin_alerte")
s.expression(0, "angry", 1.0).expression(9, "shout", 1.0).expression(30, "shout", 0.8)

LEAP_END = {"hips": dict(p=50, loc=(0, -0.30, 0.50)), "spine": dict(p=-14), "chest": dict(p=-16), "head": dict(p=-20),
            "upperarm.l": dict(p=-175, r=-25), "upperarm.r": dict(p=-175, r=25), "lowerarm.l": dict(p=0), "lowerarm.r": dict(p=0),
            "upperleg.l": dict(p=-35), "upperleg.r": dict(p=-35), "acc_par_l": dict(p=30), "acc_par_r": dict(p=30)}
s = S("spot_leap")
s.key(0, LOCK)
s.key(4, {"hips": dict(p=10, loc=(0, 0.0, -0.12)), "spine": dict(p=14), "chest": dict(p=10), "upperarm.l": dict(p=-110, r=-30),
          "upperarm.r": dict(p=-110, r=30), "upperleg.l": dict(p=30), "upperleg.r": dict(p=30)}, ease="out", mark="appel")
s.key(9, {"hips": dict(p=22, loc=(0, -0.16, 0.56)), "spine": dict(p=-10), "chest": dict(p=-14), "upperarm.l": dict(p=-178, r=-20),
          "upperarm.r": dict(p=-178, r=20), "upperleg.l": dict(p=-20), "upperleg.r": dict(p=-20)}, ease="snap")
s.key(14, LEAP_END, ease="inout", mark="sommet")
s.expression(0, "shout", 0.8).expression(5, "effort", 1.0).expression(14, "shout", 1.0)

FLOP = {"hips": dict(p=84, loc=(0, -0.38, 0.20)), "spine": dict(p=-6), "chest": dict(p=-10), "head": dict(p=-26),
        "upperarm.l": dict(p=-60, r=-75), "upperarm.r": dict(p=-60, r=75), "lowerarm.l": dict(p=-10), "lowerarm.r": dict(p=-10),
        "upperleg.l": dict(p=-12), "upperleg.r": dict(p=-12), "acc_par_l": dict(p=-60), "acc_par_r": dict(p=-60)}
s = S("spot_flop")
s.key(0, LEAP_END)
s.key(6, FLOP, ease="snap", mark="impact")
s.key(8, {"hips": dict(p=84, loc=(0, -0.38, 0.26))}, ease="out")
s.key(11, FLOP, ease="bounce")
s.expression(0, "shout", 1.0).expression(6, "flop", 1.0).expression(11, "flop", 0.7)

STUN = merge(FLOP, {"acc_par_l": dict(p=-170, y=0), "acc_par_r": dict(p=-170, y=0), "head": dict(p=-20)})
s = S("spot_stunned", loop=True)
s.key(0, STUN)
for k, f in enumerate((15, 30, 45, 60)):
    yy = (4, -4, 4, 0)[k]
    s.key(f, {"hips": dict(p=84, y=yy, loc=(0, -0.38, 0.20)), "acc_par_l": dict(p=-170, y=(3, -4, 2, 0)[k]),
              "acc_par_r": dict(p=-170, y=(-3, 4, -2, 0)[k])}, ease="inout")
s.expression(0, "dazed", 1.0).expression(60, "dazed", 1.0)

s = S("spot_getup")
s.key(0, STUN)
s.key(10, {"hips": dict(p=42, loc=(0, -0.26, 0.04)), "spine": dict(p=10), "chest": dict(p=6), "head": dict(p=-10),
           "upperarm.l": dict(p=-30, r=-25), "upperarm.r": dict(p=-30, r=25), "upperleg.l": dict(p=-70), "upperleg.r": dict(p=-70),
           "lowerleg.l": dict(p=80), "lowerleg.r": dict(p=80), "acc_par_l": dict(p=-10), "acc_par_r": dict(p=-10)}, ease="inout", mark="genoux")
s.key(18, {"hips": dict(p=12, loc=(0, -0.10, -0.05)), "spine": dict(p=6), "chest": dict(p=4), "head": dict(p=0),
           "upperleg.l": dict(p=-10), "upperleg.r": dict(p=-10), "lowerleg.l": dict(p=10), "lowerleg.r": dict(p=10)}, ease="inout")
s.key(27, REST, ease="inout", mark="garde")
s.expression(0, "dazed", 1.0).expression(14, "angry", 0.6).expression(27, "sulk", 0.7)

# --- T-SHIRT VOLLEY : pompe ×3, aiguille au rouge, tir, souffle dans le canon
AIM = {"upperarm.r": dict(p=-82, r=8), "lowerarm.r": dict(p=-6), "chest": dict(y=16), "spine": dict(y=6), "head": dict(y=-10),
       "upperarm.l": dict(p=-55, y=-38), "lowerarm.l": dict(y=-55)}
s = S("volley_antic")
s.key(0, {})
s.key(5, AIM, ease="out")
for k, f in enumerate((10, 15, 20, 25, 30)):
    s.key(f, {"lowerarm.l": dict(y=-55 + (18 if k % 2 == 0 else 0)), "chest": dict(y=16 + (3 if k % 2 == 0 else 0))}, ease="inout")
s.key(30, AIM, ease="inout", mark="tir")
s.expression(0, "effort", 0.6).expression(10, "angry", 1.0).expression(30, "angry", 1.0)
s = S("volley_fire")
s.key(0, AIM)
s.key(2, {"upperarm.r": dict(p=-100, r=14), "chest": dict(y=28, p=-6), "spine": dict(p=-4), "head": dict(p=-8)}, ease="snap", mark="tir")
s.key(15, AIM, ease="inout")
s.expression(0, "angry", 1.0).expression(2, "shout", 1.0).expression(15, "angry", 0.7)
s = S("volley_recover")
s.key(0, AIM)
s.key(8, {"upperarm.r": dict(p=-60, r=30, y=0), "lowerarm.r": dict(y=-95), "chest": dict(y=-8), "head": dict(y=14, p=6)}, ease="inout", mark="souffle")
s.key(18, {"lowerarm.r": dict(y=-100), "head": dict(y=16, p=8)}, ease="inout")
s.key(24, REST, ease="inout")
s.expression(0, "angry", 0.6).expression(8, "puff", 1.0).expression(20, "puff", 1.0).expression(24, "sulk", 0.6)

# --- CORD SWEEP : enroule la rallonge, balaie à hauteur de chevilles, s'emmêle et tombe assis
WIND = {"upperarm.l": dict(r=-60, p=-35), "lowerarm.l": dict(y=-40), "chest": dict(y=-22), "spine": dict(y=-8), "hips": dict(loc=(0, 0, -0.05))}
s = S("cord_antic")
s.key(0, {})
for k, f in enumerate((6, 12, 18, 24)):
    s.key(f, merge(WIND, {"lowerarm.l": dict(y=-40 + (30 if k % 2 else -10)), "upperarm.l": dict(r=-60 + (8 if k % 2 else -8), p=-35)}), ease="inout")
s.key(27, WIND, ease="inout", mark="tendu")
s.expression(0, "effort", 0.7).expression(27, "angry", 1.0)
SWEEP = {"upperarm.l": dict(r=-82, p=-20, y=60), "lowerarm.l": dict(y=0), "chest": dict(y=55), "spine": dict(y=22), "hips": dict(y=14, loc=(0, 0, -0.10))}
s = S("cord_sweep")
s.key(0, WIND)
s.key(6, SWEEP, ease="snap", mark="balayage")
s.key(11, merge(SWEEP, {"chest": dict(y=68), "upperarm.l": dict(r=-82, p=-20, y=72)}), ease="out")
s.key(18, merge(SWEEP, {"chest": dict(y=58)}), ease="inout")
s.expression(0, "angry", 1.0).expression(6, "shout", 1.0).expression(18, "effort", 0.8)
SIT = {"hips": dict(p=-22, y=0, loc=(0, 0.16, -0.30)), "spine": dict(p=10), "chest": dict(p=8, y=0), "head": dict(p=8),
       "upperleg.l": dict(p=-78), "upperleg.r": dict(p=-70), "lowerleg.l": dict(p=30), "lowerleg.r": dict(p=40),
       "upperarm.l": dict(r=-55, p=10, y=0), "upperarm.r": dict(r=55, p=10)}
s = S("cord_trip")
s.key(0, SWEEP)
s.key(8, {"hips": dict(p=-12, y=6, loc=(0, 0.08, -0.04)), "upperarm.l": dict(r=-95, p=-30, y=0), "upperarm.r": dict(r=95, p=-30), "chest": dict(y=20)}, ease="out", mark="trébuche")
s.key(16, SIT, ease="bounce", mark="assis")
s.key(32, SIT, ease="linear")
s.key(45, REST, ease="inout")
s.expression(0, "shout", 0.8).expression(8, "surprise", 1.0).expression(16, "dazed", 1.0).expression(40, "angry", 0.6)

# --- réactions
s = S("hit_light")
s.key(0, {})
s.key(3, {"head": dict(p=-12, r=6), "chest": dict(p=-7), "acc_mhead": dict(p=-12, r=8)}, ease="snap", mark="coup")
s.key(11, {"head": dict(p=0, r=0), "chest": dict(p=0), "acc_mhead": dict(p=0, r=0)}, ease="back")
s.expression(0, "sulk", 0.6).expression(3, "pain", 0.9).expression(11, "angry", 0.6)
s = S("hit_heavy")
s.key(0, {})
s.key(4, {"hips": dict(p=-10, loc=(0, 0.26, 0.0)), "spine": dict(p=-10), "chest": dict(p=-16), "head": dict(p=-20), "acc_mhead": dict(p=-16, r=-12),
          "upperarm.l": dict(r=-45, p=-30), "upperarm.r": dict(r=45, p=-30)}, ease="snap", mark="coup")
s.key(12, {"hips": dict(p=-4, loc=(0, 0.30, 0.0)), "chest": dict(p=-6), "head": dict(p=-6), "acc_mhead": dict(p=-4, r=-4)}, ease="out")
s.key(21, merge(REST, {"hips": dict(p=0, loc=(0, 0.0, 0.0))}), ease="inout")
s.expression(0, "neutral", 0).expression(4, "hurt", 1.0).expression(14, "hurt", 0.7).expression(21, "angry", 0.6)
s = S("parried")
s.key(0, {})
GROPE = {"upperarm.l": dict(p=-150, r=-20), "upperarm.r": dict(p=-150, r=20), "lowerarm.l": dict(p=-40), "lowerarm.r": dict(p=-40), "head": dict(p=-6)}
s.key(6, GROPE, ease="out", mark="aveuglé")
for k, f in enumerate((14, 22, 30, 38)):
    sgn = 1 if k % 2 else -1
    s.key(f, merge(GROPE, {"head": dict(y=14 * sgn, p=-6), "chest": dict(y=10 * sgn), "lowerarm.l": dict(p=-40 + 20 * sgn), "lowerarm.r": dict(p=-40 - 20 * sgn)}), ease="inout")
s.key(45, REST, ease="inout")
s.expression(0, "surprise", 1.0).expression(40, "angry", 0.8)
s = S("stunned_loop", loop=True)
for k, f in enumerate((0, 8, 15, 23, 30)):
    a_ = 2 * math.pi * k / 4
    s.key(f, {"head": dict(r=8 * math.sin(a_), p=6 * math.cos(a_)), "acc_mhead": dict(r=6 * math.sin(a_ + 0.6)), "chest": dict(r=4 * math.sin(a_ - 0.5)),
              "upperarm.l": dict(r=-14), "upperarm.r": dict(r=14)}, ease="inout")
s.expression(0, "dazed", 1.0).expression(30, "dazed", 1.0)

# --- transition de phase : la tête saute, Gary surpris regarde la tête, arrache le PAR gauche
s = S("phase_pop")
s.key(0, {})
s.key(5, {"head": dict(p=-18), "chest": dict(p=-10), "upperarm.l": dict(r=-30), "upperarm.r": dict(r=30)}, ease="snap", mark="coup")
s.key(9, {"acc_mhead": dict(p=-40, r=25)}, ease="snap", mark="tete_saute")
s.key(24, {"acc_mhead": dict(p=-160, r=90), "head": dict(p=4), "chest": dict(p=-2)}, ease="out")
s.key(40, {"head": dict(y=38, p=24), "chest": dict(y=14), "upperarm.l": dict(r=-20), "upperarm.r": dict(r=20)}, ease="inout", mark="regarde")
s.key(56, {"head": dict(y=10, p=-10), "upperarm.l": dict(p=-170, r=-20), "lowerarm.l": dict(p=-30), "chest": dict(y=-10)}, ease="inout", mark="attrape")
s.key(70, {"upperarm.l": dict(p=-90, r=-70), "lowerarm.l": dict(p=-10), "chest": dict(y=-32, p=6), "spine": dict(y=-10)}, ease="snap", mark="arrache")
s.key(96, {"upperarm.l": dict(p=-40, r=-20), "lowerarm.l": dict(p=-50), "chest": dict(y=0, p=4), "spine": dict(y=0), "head": dict(y=0, p=0)}, ease="inout", mark="phase2")
s.expression(0, "sulk", 0.6).expression(5, "pain", 1.0).expression(16, "surprise", 1.0).expression(44, "surprise", 0.8).expression(70, "shout", 1.0).expression(96, "angry", 0.8)

# --- phase 1 : repos et provocation
s = S("p1_idle", loop=True)
for k, f in enumerate((0, 18, 36, 54, 72)):
    up = k % 2
    s.key(f, {"chest": dict(p=8 + 3 * up), "spine": dict(p=4), "head": dict(p=6 - 3 * up), "hips": dict(loc=(0, 0, -0.03 * up)),
              "upperarm.l": dict(r=-12 - 4 * up), "upperarm.r": dict(r=12 + 4 * up)}, ease="inout")
s.expression(0, "sulk", 0.8).expression(72, "sulk", 0.8)
s = S("p1_taunt")
s.key(0, {})
TAP = {"upperarm.r": dict(p=-40, y=30), "lowerarm.r": dict(y=62), "head": dict(p=12, y=-10), "chest": dict(y=-8)}
s.key(8, TAP, ease="out")
for k, f in enumerate((14, 20, 26, 32, 38)):
    s.key(f, {"lowerarm.r": dict(y=62 + (12 if k % 2 == 0 else 0))}, ease="inout", mark="tape" if k == 0 else None)
s.key(48, {"upperarm.r": dict(p=0, y=0), "lowerarm.r": dict(y=0), "upperarm.l": dict(p=-12, r=8), "lowerarm.l": dict(y=-72), "head": dict(p=10, y=18), "chest": dict(y=10)}, ease="inout", mark="gradateur")
s.key(58, {"lowerarm.l": dict(y=-72, r=40), "acc_par_l": dict(p=24), "acc_par_r": dict(p=24)}, ease="inout")
s.key(64, {"acc_par_l": dict(p=0), "acc_par_r": dict(p=0)}, ease="snap")
s.key(70, {"lowerarm.l": dict(y=-72, r=-20), "acc_par_l": dict(p=24), "acc_par_r": dict(p=24)}, ease="inout")
s.key(76, {"acc_par_l": dict(p=0), "acc_par_r": dict(p=0)}, ease="snap")
s.key(90, REST, ease="inout")
s.expression(0, "sulk", 0.6).expression(10, "smirk", 1.0).expression(48, "angry", 0.8).expression(70, "smirk", 1.0).expression(90, "sulk", 0.6)

# --- phase 2 : Gary sans tête de mousse, fléau
P2 = {"upperarm.l": dict(p=-42, r=-22), "lowerarm.l": dict(p=-52), "upperarm.r": dict(p=-30, r=10), "chest": dict(p=4), "head": dict(p=-4)}
s = S("p2_idle", loop=True)
for k, f in enumerate((0, 14, 27, 41, 54)):
    up = k % 2
    s.key(f, merge(P2, {"hips": dict(loc=(0, 0, 0.05 * up)), "chest": dict(p=4 - 3 * up), "head": dict(p=-4 + 4 * up, y=6 * (1 if k == 1 else -1 if k == 3 else 0))}), ease="inout")
s.expression(0, "puff", 0.7).expression(27, "angry", 0.6).expression(54, "puff", 0.7)
s = S("flail_antic")
s.key(0, P2)
for k, f in enumerate((8, 16, 24, 30)):
    a_ = 2 * math.pi * k / 4
    s.key(f, {"upperarm.l": dict(p=-150 + 15 * math.sin(a_), r=-30 + 25 * math.cos(a_), y=0), "lowerarm.l": dict(p=-10), "chest": dict(y=-12 + 8 * math.sin(a_)),
              "hips": dict(loc=(0, 0, -0.06))}, ease="linear", mark="alerte" if k == 0 else None)
s.expression(0, "angry", 0.8).expression(30, "shout", 1.0)
s = S("flail_spin")
s.key(0, {"upperarm.l": dict(p=-150, r=-30), "lowerarm.l": dict(p=-10), "hips": dict(loc=(0, 0, -0.06), y=0)})
for k, f in enumerate((7, 14, 21, 27)):
    s.key(f, {"hips": dict(y=-(k + 1) * 90, loc=(0, 0, -0.06)), "upperarm.l": dict(p=-20, r=-88), "lowerarm.l": dict(p=0), "chest": dict(p=-6)},
          ease="linear", mark="coup" if k == 1 else None)
s.expression(0, "shout", 1.0).expression(27, "dazed", 0.8)

# --- K.O., entrée, victoire
s = S("ko")
s.key(0, {})
s.key(12, {"hips": dict(y=-100, loc=(0, 0, 0.02)), "head": dict(p=-14), "upperarm.l": dict(r=-60), "upperarm.r": dict(r=60)}, ease="out", mark="tourne")
s.key(24, {"hips": dict(y=-170, p=-10, loc=(0, 0.04, -0.02)), "head": dict(p=10, r=12)}, ease="inout")
KO = {"hips": dict(y=-180, p=-24, loc=(0, 0.14, -0.31)), "spine": dict(p=14), "chest": dict(p=14), "head": dict(p=28, r=14),
      "upperleg.l": dict(p=-80), "upperleg.r": dict(p=-74), "lowerleg.l": dict(p=26), "lowerleg.r": dict(p=36),
      "upperarm.l": dict(r=-35, p=8), "upperarm.r": dict(r=35, p=8), "lowerarm.l": dict(p=0), "lowerarm.r": dict(p=0)}
s.key(36, KO, ease="bounce", mark="assis")
s.key(54, merge(KO, {"acc_par_l": dict(p=50)}), ease="snap", mark="par_g_eteint")
s.key(66, merge(KO, {"acc_par_l": dict(p=50), "acc_par_r": dict(p=55)}), ease="snap", mark="par_d_eteint")
s.key(90, merge(KO, {"acc_par_l": dict(p=52), "acc_par_r": dict(p=58), "head": dict(p=34, r=18)}), ease="inout", mark="fin")
s.expression(0, "pain", 1.0).expression(30, "dazed", 1.0).expression(90, "dazed", 1.0)
s = S("entrance")
CROUCH = {"hips": dict(loc=(0, 0, -0.16)), "spine": dict(p=14), "chest": dict(p=26), "head": dict(p=22),
          "upperarm.l": dict(r=-6), "upperarm.r": dict(r=6), "acc_par_l": dict(p=40), "acc_par_r": dict(p=40)}
s.key(0, CROUCH)
s.key(50, CROUCH, ease="linear", mark="noir")
s.key(62, merge(CROUCH, {"acc_par_l": dict(p=-12), "acc_par_r": dict(p=-12)}), ease="snap", mark="lumieres")
s.key(92, {"hips": dict(loc=(0, 0, 0.0)), "spine": dict(p=-6), "chest": dict(p=-12), "head": dict(p=-12),
           "upperarm.l": dict(r=-75, p=-30), "upperarm.r": dict(r=75, p=-30), "acc_par_l": dict(p=6), "acc_par_r": dict(p=6)}, ease="back", mark="tadam")
s.key(120, {"upperarm.l": dict(r=-85, p=-10), "upperarm.r": dict(r=85, p=-10), "lowerarm.l": dict(y=85), "lowerarm.r": dict(y=-85), "chest": dict(p=-6), "head": dict(p=-4)}, ease="inout", mark="biceps")
s.key(132, {"lowerarm.l": dict(y=100), "lowerarm.r": dict(y=-100)}, ease="inout")
s.key(150, {"upperarm.l": dict(r=-10, p=-88), "lowerarm.l": dict(y=0), "upperarm.r": dict(r=20, p=0), "lowerarm.r": dict(y=0), "chest": dict(y=12)}, ease="snap", mark="pointe")
s.key(180, REST, ease="inout", mark="carte")
s.expression(0, "sulk", 1.0).expression(62, "angry", 1.0).expression(92, "shout", 1.0).expression(120, "smirk", 1.0).expression(150, "angry", 1.0).expression(180, "sulk", 0.7)
s = S("win_taunt")
s.key(0, {})
COUNT = {"upperarm.l": dict(p=-48, y=-30), "upperarm.r": dict(p=-48, y=30), "lowerarm.l": dict(y=-60), "lowerarm.r": dict(y=60), "head": dict(p=18)}
s.key(10, COUNT, ease="out", mark="compte")
for k, f in enumerate((18, 26, 34, 42)):
    s.key(f, {"lowerarm.r": dict(y=60 + (14 if k % 2 == 0 else 0))}, ease="inout")
s.key(56, {"upperarm.l": dict(p=0, y=0, r=-14), "lowerarm.l": dict(y=0), "upperarm.r": dict(p=-30, y=36), "lowerarm.r": dict(y=80, r=30), "head": dict(p=0, y=-20), "chest": dict(y=-10)}, ease="inout", mark="pouce")
s.key(75, REST, ease="inout")
s.expression(0, "smirk", 0.8).expression(12, "laugh", 1.0).expression(56, "smirk", 1.0).expression(75, "smirk", 0.6)

if QUICK:
    SIG[:] = [x for x in SIG if x.name in ("spot_lock", "spot_flop", "phase_pop", "volley_antic")]
for s in SIG:
    s.bake()
log(f"{len(SIG)} clips signature cuits")

# ------------------------------------------------------------------------------------- 3. pistes en plus des clips signature
A = bpy.data.actions
for s in SIG:
    a = A[s.name]
    stopped = s.name in ("stunned_loop", "spot_stunned", "ko")
    if not stopped:
        fan(a, 2.8 if s.name not in ("p1_idle", "p1_taunt", "entrance") else 1.2)
    pupils(a, 4.0 if s.name not in ("p1_idle", "stunned_loop", "spot_stunned") else 12.0)
if "volley_antic" in A:
    a = A["volley_antic"]
    loc_track(a, "acc_pump", lambda t, d: (0.09 * max(0.0, math.sin(2 * math.pi * 3 * max(0.0, t - 0.2) / 0.8)) if t > 0.2 else 0.0, 0, 0))
    rot_track(a, "acc_needle", lambda t, d: ((0, -1, 0), -205 * min(1.0, max(0.0, (t - 0.2) / 0.8))))
for nm in ("volley_fire", "volley_recover"):
    if nm in A:
        rot_track(A[nm], "acc_needle", lambda t, d: ((0, -1, 0), -205 * max(0.0, 1 - t / 0.25)))
if "phase_pop" in A:      # la tête de mousse saute (0,3 s) puis retombe derrière lui, à gauche ; le jeu la remplace par un objet physique
    def head_fly(t, d):
        t0, t1 = 9 / FPS, 30 / FPS
        if t < t0:
            return (0, 0, 0)
        u = min(1.0, (t - t0) / (t1 - t0))
        return (0.9 * u, 0.55 * u, 1.05 * 4 * u * (1 - u) - 1.25 * u * u)
    loc_track(A["phase_pop"], "acc_mhead", head_fly)
if "ko" in A:             # la casquette saute, le canon tombe
    loc_track(A["ko"], "acc_gcap", lambda t, d: (0, 0.1 * min(1, max(0, (t - 1.2) / 0.3)), 0.35 * math.sin(math.pi * min(1, max(0, (t - 1.2) / 0.5)))))
    rot_track(A["ko"], "acc_gcap", lambda t, d: ((1, 0, 0), -70 * min(1, max(0, (t - 1.2) / 0.5))))
    loc_track(A["ko"], "acc_cannon", lambda t, d: (0, -0.15 * min(1, max(0, (t - 1.6) / 0.3)), -0.8 * min(1, max(0, (t - 1.6) / 0.3)) ** 2))

# ------------------------------------------------------------------------------------- 4. repères pour le gameplay + export
marks = {s.name: {k: round(v / FPS, 3) for k, v in s.marks.items()} for s in SIG}
arm["gary_marks"] = json.dumps(marks)
out = opt("--out")
ab.export_boss(out, arm, scale=SCALE)
json.dump(dict(scale=SCALE, model_height=zmax, game=GAME, signature=[s.name for s in SIG], marks=marks),
          open(os.path.splitext(out)[0] + "_anim.json", "w"), indent=1)
log("exporté", out)
os._exit(0)
