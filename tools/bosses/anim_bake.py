"""Cuisson des animations d'un boss (fiche #16) : clips du jeu + mouvement secondaire + visage + clips signature.

Tout est calculé en Python (mathutils) à partir des courbes des actions, puis écrit en keyframes à chaque image à 30 i/s
(la cadence d'origine des clips KayKit : mêmes durées que les clips du pack, donc les repères de lâcher mesurés par
src/scene/animation/pack.ts restent justes). Utilisation, dans Blender, APRÈS le modèle et rig_full :

    import anim_bake as ab
    ab.bake_game_clips(arm)                        # tous les clips que le jeu demande, avec queue/oreilles/tissu/visage
    sig = ab.Signature(arm, "boss_slam", base="idle")
    sig.key(0,  {"chest": dict(p=-8), "upperarm.l": dict(r=-70)})              # anticipation
    sig.key(10, {"chest": dict(p=35), "upperarm.l": dict(r=40)}, ease="snap")   # impact
    sig.key(26, {}, ease="inout")                                              # récupération (retour à la base)
    sig.expression(0, "angry"); sig.expression(10, "shout"); sig.expression(26, "neutral")
    sig.bake()
    ab.export_boss(path, arm, scale=2.2)

Axes des deltas de pose (p, r, y en degrés ; repère de l'armature, appliqués APRÈS la pose de base, autour de la tête de l'os,
dans le repère de repos du parent) :
    p = pitch, autour de X : + penche vers l'avant (le haut va vers le devant)
    r = roll,  autour de Y : + incline vers la gauche du perso (+X) ; pour un bras tendu en T : + baisse le bras gauche, lève le droit
    y = yaw,   autour de Z : + tourne vers la gauche du perso ; pour un bras en T : + le bras gauche part vers l'arrière
    loc = (x, y, z) : translation en mètres dans l'armature (hips seulement : accroupi, bond, plongeon)
"""
import bpy, math, json, os, re, sys
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import lib  # noqa: E402
import rig_full as rf  # noqa: E402

FPS = 30                      # cadence d'origine des clips KayKit (le pack est à 30 i/s)
SRC_FPS_OWN = 24              # les 13 clips du perso, importés par lib.load_rig à 24 i/s (fractions d'images)
SUB = 4                       # sous-pas de simulation par image
MORPH_LOG = {}                # clip -> valeurs de shape keys à injecter dans le GLB (voir inject-morph.mjs)

# ------------------------------------------------------------------------------------------ quels clips le jeu demande
LOOPS = {"idle", "run", "walk", "strafeL", "strafeR", "backpedal", "jumpAir", "cheer", "cheering", "idleLong"}
# clips joués par la couche HAUT DU CORPS du moteur (playUpper) : il n'y lit que les rotations des os de buste/bras, donc
# les os supplémentaires n'y servent à rien ; la version du pack suffit (on ne les exporte pas, sauf include_upper=True).
UPPER_ONLY = {"throwP", "aim1h", "shoot1h", "slam", "guardUp", "guardHold", "guardHit", "guardCounter", "bowAim",
              "blockHit2", "melee2hIdle", "holdA", "holdB", "holdC", "magicRaise", "useItem", "interact",
              "block", "throw", "cast", "castLong", "raise"}
# clips du perso KayKit (barbarian.glb) : le moteur les joue tels quels sur tout modèle
OWN_CLIPS = ["idle", "run", "hit", "hitB", "death", "cheer", "jump", "dodge", "block", "throw", "cast", "castLong", "raise"]
# clips de saut du pack (src/scene/fighters/loader.ts MOVEMENT_CLIPS) + marche
EXTRA_PACK = {"jumpStart": ("MovementBasic", "Jump_Start"), "jumpAir": ("MovementBasic", "Jump_Idle"),
              "jumpLand": ("MovementBasic", "Jump_Land"), "walk": ("MovementBasic", "Walking_A")}


def pack_table():
    """PACK_CLIPS lu directement dans src/scene/animation/pack.ts (jamais recopié : pas de dérive)."""
    src = open(os.path.join(lib.REPO, "src", "scene", "animation", "pack.ts"), encoding="utf8").read()
    blk = src[src.index("export const PACK_CLIPS"):]
    blk = blk[:blk.index("};")]
    table = {}
    for m in re.finditer(r"^\s*(\w+):\s*\['(\w+)',\s*'([\w-]+)'\]", blk, re.M):
        table[m.group(1)] = (m.group(2), m.group(3))
    table.pop("runRef", None)
    return table


def game_clip_specs(include_upper=False):
    """nom du jeu -> ('own', action) | ('pack', fichier, clip). Dans l'ordre d'importance."""
    specs = {n: ("own", n) for n in OWN_CLIPS}
    for n, (f, c) in {**pack_table(), **EXTRA_PACK}.items():
        specs[n] = ("pack", f, c)
    if not include_upper:
        specs = {n: s for n, s in specs.items() if n not in UPPER_ONLY or s[0] == "own"}
    return specs


# ------------------------------------------------------------------------------------------ actions (Blender 5, couches)
def _cbs(action):
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                yield cb


class Curves:
    """Lecture rapide des courbes d'une action : (os, propriété, index) -> FCurve."""
    def __init__(self, action):
        self.fc = {}
        for cb in _cbs(action):
            for f in cb.fcurves:
                m = re.match(r'pose\.bones\["([^"]+)"\]\.(\w+)', f.data_path)
                if m:
                    self.fc[(m.group(1), m.group(2), f.array_index)] = f

    def bones(self):
        return {k[0] for k in self.fc}

    def quat(self, bone, frame):
        f = [self.fc.get((bone, "rotation_quaternion", i)) for i in range(4)]
        if f[0] is None:
            return None
        return Quaternion([f[i].evaluate(frame) if f[i] else (1.0 if i == 0 else 0.0) for i in range(4)]).normalized()

    def loc(self, bone, frame):
        f = [self.fc.get((bone, "location", i)) for i in range(3)]
        if f[0] is None and f[1] is None and f[2] is None:
            return None
        return Vector([f[i].evaluate(frame) if f[i] else 0.0 for i in range(3)])


def _write(action_owner, action, channels):
    """channels : {(data_path, index): (frames, values)} -> courbes linéaires, une clé par image."""
    for (dp, idx), (frames, values) in channels.items():
        fc = action.fcurve_ensure_for_datablock(action_owner, dp, index=idx)
        n = len(frames)
        fc.keyframe_points.add(n)
        co = [0.0] * (2 * n)
        co[0::2] = frames
        co[1::2] = values
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.update()


def new_clip_action(arm, name):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    a = bpy.data.actions.new(name)
    a.use_fake_user = True
    arm.animation_data.action = a
    return a


# ------------------------------------------------------------------------------------------ cinématique directe (FK)
class FK:
    """Pose matricielle d'après les bases (rotation + translation) de chaque os : même formule que Blender,
    M = M_parent @ (rest_parent^-1 @ rest) @ base."""
    def __init__(self, arm):
        self.arm = arm
        bones = list(arm.data.bones)
        depth = {}
        for b in bones:
            d, p = 0, b
            while p.parent:
                d += 1
                p = p.parent
            depth[b.name] = d
        self.order = [b.name for b in sorted(bones, key=lambda b: depth[b.name])]
        self.rest = {b.name: b.matrix_local.copy() for b in bones}
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in bones}
        self.rel = {n: (self.rest[self.parent[n]].inverted() @ self.rest[n]) if self.parent[n] else self.rest[n].copy() for n in self.order}
        self.rest_rot = {n: self.rest[n].to_3x3().normalized() for n in self.order}

    def pose(self, basis):
        """basis : nom -> (Quaternion|None, Vector|None, Vector|None scale) ; os absents = repos. Renvoie nom -> Matrix."""
        M = {}
        for n in self.order:
            t = basis.get(n) or (None, None)
            q, loc = t[0], t[1]
            sc = t[2] if len(t) > 2 else None
            B = Matrix.LocRotScale(loc or Vector((0, 0, 0)), q or Quaternion(), sc or Vector((1, 1, 1)))
            p = self.parent[n]
            M[n] = ((M[p] if p else Matrix.Identity(4)) @ self.rel[n]) @ B
        return M

    def conj_rest(self, bone, R):
        """Rotation R (repère parent-repos, 3x3) -> quaternion de base de l'os : R_rest^-1 R R_rest."""
        Rr = self.rest_rot[bone]
        return (Rr.inverted() @ R @ Rr).to_quaternion()


def intent_rot(p=0.0, r=0.0, y=0.0):
    """Matrice 3x3 : pitch (X) puis roll (Y) puis yaw (Z), degrés."""
    return (Euler((0, 0, math.radians(y)), "XYZ").to_matrix() @ Euler((0, math.radians(r), 0), "XYZ").to_matrix()
            @ Euler((math.radians(p), 0, 0), "XYZ").to_matrix())


# ------------------------------------------------------------------------------------------ import du pack
_PACK_ACTIONS = {}


def import_pack_actions(files):
    """Importe chaque fichier du pack une fois (cache décompressé) ; ne garde que les actions (supprime mannequin et
    armature importés). Renvoie {(fichier, clip): action}. Les clips sont à FPS (30) : image = secondes × 30."""
    rf.ensure_pack_cache(files)
    sc = bpy.context.scene
    keep_fps = sc.render.fps
    sc.render.fps = FPS
    for f in files:
        if any(k[0] == f for k in _PACK_ACTIONS):
            continue
        before = set(bpy.data.objects)
        before_actions = set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=os.path.join(rf.PACK_DIR, f"Rig_Medium_{f}.glb"))
        for a in set(bpy.data.actions) - before_actions:
            a.use_fake_user = True
            _PACK_ACTIONS[(f, a.name)] = a
        for o in set(bpy.data.objects) - before:
            bpy.data.objects.remove(o, do_unlink=True)
    sc.render.fps = keep_fps
    return _PACK_ACTIONS


def sample_times(duration, loop):
    """Instants d'échantillonnage (s) : une image par 1/FPS, et l'instant final exact."""
    n = max(1, round(duration * FPS))
    return [k / FPS for k in range(n + 1)]


def _is_ik(name):
    """Os de contrôle IK du Rig_Medium (genou, coude, talon...) : le moteur ne s'en sert pas, on ne les exporte pas animés."""
    return "IK" in name or name.startswith("control-")


def primary_frames(arm, spec, specs_cache):
    """Échantillonne un clip source -> (durée, liste de bases par instant). bases : os -> (quat, loc)."""
    if spec[0] == "own":
        act = bpy.data.actions[spec[1]]
        fps_src = SRC_FPS_OWN
    else:
        act = specs_cache[(spec[1], spec[2])]
        fps_src = FPS
    cv = Curves(act)
    f0, f1 = act.frame_range
    dur = (f1 - f0) / fps_src
    times = sample_times(dur, False)
    bones = [b for b in cv.bones() if b in arm.pose.bones and not _is_ik(b)]
    frames = []
    for t in times:
        fr = f0 + t * fps_src
        d = {}
        for b in bones:
            q = cv.quat(b, fr)
            loc = cv.loc(b, fr) if b == "hips" else None
            if q is not None or loc is not None:
                d[b] = (q, loc)
        frames.append(d)
    return dur, times, frames


# ------------------------------------------------------------------------------------------ mouvement secondaire
def secondary_motion(arm, fk, times, frames, loop, chains=None):
    """Ressort-amorti (suivi / dépassement) des chaînes de rig_full, calculé sur le mouvement des os parents.
    Renvoie {os: [Quaternion par instant]}. Pour une boucle : réchauffe sur 3 tours, enregistre le suivant."""
    meta = rf.meta(arm)
    chains = chains or meta["chains"]
    if not chains:
        return {}
    N = len(times)
    # matrices FK des parents à chaque instant (hors os de chaîne : leur base est l'identité)
    mats = [fk.pose(f) for f in frames]
    dt = 1.0 / FPS
    h = dt / SUB
    bones = arm.data.bones
    data = []        # une entrée par chaîne
    for cname, c in chains.items():
        seq = []
        prev = None
        for i, bn in enumerate(c["bones"]):
            b = bones[bn]
            seq.append(dict(name=bn, rel=fk.rel[bn], L=b.length, parent=(c["parent"] if i == 0 else c["bones"][i - 1]),
                            k=(2 * math.pi * c["freq"] * (1.0 - 0.07 * i)) ** 2, cd=2 * c["zeta"] * 2 * math.pi * c["freq"] * (1.0 - 0.07 * i),
                            x=None, v=Vector(), lim=math.radians(c["limit"]), grav=Vector((0, 0, -c["gravity"]))))
        data.append(dict(name=cname, seq=seq, group=c["group"], couple=c.get("couple", 0.0)))
    groups = {}
    for d in data:
        groups.setdefault(d["group"], []).append(d)
    out = {s["name"]: [] for d in data for s in d["seq"]}

    def interp_parent(a, b, u, pname):
        Ma, Mb = mats[a][pname], mats[b][pname]
        la, qa, _ = Ma.decompose()
        lb, qb, _ = Mb.decompose()
        return Matrix.LocRotScale(la.lerp(lb, u), qa.slerp(qb, u), None)

    def step(a, b, u, record):
        # snapshot des pointes pour le couplage (nappes)
        snap = {s["name"]: s["x"].copy() for d in data for s in d["seq"] if s["x"] is not None}
        for d in data:
            Mp = {}
            prevM = None
            for i, s in enumerate(d["seq"]):
                Mpar = interp_parent(a, b, u, s["parent"]) if i == 0 else prevM
                Mno = Mpar @ s["rel"]
                head = Mno.translation
                R = Mno.to_3x3().normalized()
                qn = R.to_quaternion()
                Y = R @ Vector((0, 1, 0))
                Dp = head + Y * s["L"]
                if s["x"] is None:
                    s["x"] = Dp.copy()
                    s["v"] = Vector()
                acc = s["k"] * (Dp - s["x"]) - s["cd"] * s["v"] + s["grav"]
                if d["couple"] > 0:
                    nb = [snap[g["seq"][i]["name"]] for g in groups[d["group"]] if g is not d and snap.get(g["seq"][i]["name"]) is not None
                          and abs(_col(g["name"]) - _col(d["name"])) == 1]
                    if nb:
                        mean = sum(nb, Vector()) / len(nb)
                        acc += d["couple"] * s["k"] * (mean - s["x"])
                s["v"] += acc * h
                s["x"] += s["v"] * h
                dirv = s["x"] - head
                if dirv.length < 1e-6:
                    dirv = Y.copy()
                dirv.normalize()
                ang = Y.angle(dirv, 0.0)
                if ang > s["lim"]:
                    dirv = Y.slerp(dirv, s["lim"] / ang)
                s["x"] = head + dirv * s["L"]
                s["v"] -= dirv * s["v"].dot(dirv)
                swing = Y.rotation_difference(dirv)
                qb_ = qn.inverted() @ swing @ qn
                prevM = Mno @ qb_.to_matrix().to_4x4()
                if record is not None:
                    q = qb_
                    last = out[s["name"]]
                    if last and last[-1].dot(q) < 0:
                        q = Quaternion((-q.w, -q.x, -q.y, -q.z))
                    record[s["name"]] = q

    # pré-chauffage : on tient la première pose, puis (boucle) 3 tours
    for _ in range(int(0.6 * FPS)):
        for _s in range(SUB):
            step(0, 0, 0.0, None)
    n_cycle = N - 1 if loop else N - 1
    if loop:
        for _ in range(3):
            for k in range(n_cycle):
                for sub in range(SUB):
                    step(k, k + 1, sub / SUB, None)
    # passe enregistrée
    for k in range(N):
        rec = {}
        if k < N - 1:
            step(k, k + 1, 0.0, rec)
            for sub in range(1, SUB):
                step(k, k + 1, sub / SUB, None)
        else:
            step(N - 1, N - 1, 0.0, rec)
        for nm, q in rec.items():
            out[nm].append(q)
    if loop:           # on referme la boucle : dernière valeur = première
        for nm in out:
            out[nm][-1] = out[nm][0].copy()
    return out


def _col(chain_name):
    m = re.search(r"c(\d+)$", chain_name)
    return int(m.group(1)) if m else 0


# ------------------------------------------------------------------------------------------ visage
EXPR = {
    "neutral": {},
    # b : os logique -> (pitch, roll, yaw) ; os sans côté = les deux côtés (roll/yaw inversés à droite) ; s : shape keys
    "angry":   dict(b={"brow": (0, -24, 0), "lid_up": (16, 0, 0), "jaw": (4, 0, 0)}, s={"angry": 1.0}),
    "shout":   dict(b={"brow": (0, -18, 0), "lid_up": (10, 0, 0), "jaw": (30, 0, 0), "mouth": (0, -14, 0)}, s={"mouthA": 1.0, "angry": 0.5}),
    "pain":    dict(b={"brow": (0, 16, 0), "lid_up": (42, 0, 0), "lid_lo": (-14, 0, 0), "jaw": (20, 0, 0)}, s={"pain": 1.0}),
    "dazed":   dict(b={"lid_up": (26, 0, 0), "brow_l": (0, -10, 0), "brow_r": (0, 6, 0), "jaw": (12, 0, 0)}, s={"dazed": 1.0}),
    "smirk":   dict(b={"brow_l": (0, -14, 0), "brow_r": (0, 8, 0), "lid_up": (12, 0, 0), "mouth": (0, -22, 0)}, s={"smirk": 1.0}),
    "laugh":   dict(b={"brow": (0, -12, 0), "lid_up": (22, 0, 0), "jaw": (26, 0, 0), "mouth": (0, -26, 0)}, s={"mouthA": 0.8, "smirk": 0.6}),
    "surprise": dict(b={"brow": (0, -8, 0), "lid_up": (-14, 0, 0), "jaw": (22, 0, 0)}, s={"mouthO": 1.0}),
    "effort":  dict(b={"brow": (0, -20, 0), "lid_up": (14, 0, 0), "jaw": (8, 0, 0), "mouth": (0, 10, 0)}, s={"angry": 0.8, "mouthE": 0.4}),
    "blink":   dict(b={"lid_up": (58, 0, 0), "lid_lo": (-12, 0, 0)}, s={"blink": 1.0}),
}

# expression pilotée par le clip : (fraction de la durée, expression, intensité)
CLIP_EXPR = {
    "idle": [(0, "neutral", 0)],
    "run": [(0, "effort", 0.45), (1, "effort", 0.45)],
    "walk": [(0, "neutral", 0)],
    "strafeL": [(0, "effort", 0.4), (1, "effort", 0.4)],
    "strafeR": [(0, "effort", 0.4), (1, "effort", 0.4)],
    "backpedal": [(0, "angry", 0.4), (1, "angry", 0.4)],
    "hit": [(0, "neutral", 0), (0.12, "pain", 1.0), (0.6, "pain", 0.8), (1, "dazed", 0.5)],
    "hitB": [(0, "neutral", 0), (0.12, "pain", 1.0), (0.6, "pain", 0.8), (1, "dazed", 0.5)],
    "death": [(0, "pain", 1.0), (0.4, "pain", 0.9), (0.7, "dazed", 1.0), (1, "dazed", 1.0)],
    "deathB": [(0, "pain", 1.0), (0.4, "pain", 0.9), (0.7, "dazed", 1.0), (1, "dazed", 1.0)],
    "cheer": [(0, "smirk", 0.7), (0.3, "laugh", 1.0), (0.7, "laugh", 0.8), (1, "smirk", 0.7)],
    "cheering": [(0, "smirk", 0.7), (0.3, "laugh", 1.0), (0.7, "laugh", 0.8), (1, "smirk", 0.7)],
    "jump": [(0, "effort", 0.6), (0.5, "surprise", 0.4), (1, "neutral", 0)],
    "jumpStart": [(0, "effort", 0.7), (1, "effort", 0.4)],
    "jumpAir": [(0, "surprise", 0.45), (1, "surprise", 0.45)],
    "jumpLand": [(0, "effort", 0.6), (1, "neutral", 0)],
    "dodge": [(0, "effort", 0.7), (1, "neutral", 0)],
    "dodgeF": [(0, "effort", 0.7), (1, "neutral", 0)],
    "spawnAir": [(0, "surprise", 0.9), (1, "neutral", 0)],
    "throw": [(0, "effort", 0.6), (0.4, "shout", 1.0), (1, "neutral", 0)],
    "cast": [(0, "effort", 0.5), (0.5, "shout", 0.8), (1, "neutral", 0)],
    "castLong": [(0, "effort", 0.5), (0.6, "shout", 0.9), (1, "neutral", 0)],
    "raise": [(0, "effort", 0.5), (1, "angry", 0.6)],
    "block": [(0, "angry", 0.6), (1, "angry", 0.4)],
}
BLINKS = {"idle": [0.5, 0.93], "walk": [0.55], "cheer": [0.45], "cheering": [0.45], "jumpAir": [0.5]}   # clips où l'on cligne


def _expr_vector(arm, name, weight):
    """expression -> {canal: valeur} ; canaux : ('bone', os réel, 'p'|'r'|'y') et ('shape', nom)."""
    face = rf.meta(arm)["face"]
    e = EXPR.get(name, {})
    v = {}
    for key, (p, r, y) in e.get("b", {}).items():
        targets = []
        if key in face:
            targets = [(key, -1 if key.endswith("_r") else 1)]   # brow_r : même sens visuel que brow_l
        else:
            targets = [(key + "_l", 1), (key + "_r", -1)]
        for tk, s in targets:
            if tk in face:
                v[("bone", face[tk], "p")] = v.get(("bone", face[tk], "p"), 0) + p * weight
                v[("bone", face[tk], "r")] = v.get(("bone", face[tk], "r"), 0) + r * s * weight
                v[("bone", face[tk], "y")] = v.get(("bone", face[tk], "y"), 0) + y * s * weight
    for sname, w in e.get("s", {}).items():
        v[("shape", sname)] = v.get(("shape", sname), 0) + w * weight
    return v


def _smooth(u):
    return u * u * (3 - 2 * u)


def face_channels(arm, times, timeline, blink_frac=()):
    """timeline : [(t en secondes, expression, intensité)]. Renvoie {canal: [valeur par instant]}. Les clignements
    (fractions de la durée) montent la paupière à 'blink' sur 4 images (fermer 1, tenir 1, rouvrir 2)."""
    face = rf.meta(arm)["face"]
    if not face and not rf.meta(arm)["shapes"]:
        return {}
    pts = [(t, _expr_vector(arm, e, w)) for t, e, w in timeline]
    keys = set(k for _, v in pts for k in v)
    dur = times[-1]
    blinkv = _expr_vector(arm, "blink", 1.0)
    keys |= set(blinkv)
    out = {k: [] for k in keys}
    blink_frames = []
    for bf in blink_frac:
        f0 = round(bf * dur * FPS)
        blink_frames += [(f0, 0.9), (f0 + 1, 1.0), (f0 + 2, 0.55), (f0 + 3, 0.15)]
    bl = {f: w for f, w in blink_frames}
    for i, t in enumerate(times):
        # interpolation entre deux points de la ligne de temps
        if not pts:
            cur = {}
        elif t <= pts[0][0]:
            cur = pts[0][1]
        elif t >= pts[-1][0]:
            cur = pts[-1][1]
        else:
            cur = {}
            for (ta, va), (tb, vb) in zip(pts, pts[1:]):
                if ta <= t <= tb:
                    u = _smooth((t - ta) / max(1e-6, tb - ta))
                    cur = {k: va.get(k, 0) * (1 - u) + vb.get(k, 0) * u for k in set(va) | set(vb)}
                    break
        bw = bl.get(i, 0.0)
        for k in keys:
            val = cur.get(k, 0.0)
            if bw and k in blinkv:
                bv = blinkv[k] * bw
                val = max(val, bv) if bv >= 0 else min(val, bv)
            out[k].append(val)
    return out


# ------------------------------------------------------------------------------------------ écriture d'un clip
def _timeline(clip, dur):
    tl = CLIP_EXPR.get(clip, [(0, "neutral", 0)])
    return [(f * dur, e, w) for f, e, w in tl]


def write_clip(arm, fk, name, dur, times, frames, loop, secondary=True, face=True, breath=False, expr_timeline=None,
               blink_frac=None, shape_meshes=None):
    """Écrit l'action `name` : bases primaires + secondaire + visage (+ respiration du ventre si l'os acc_belly existe)."""
    m = rf.meta(arm)
    N = len(times)
    frames_i = [round(t * FPS) for t in times]
    chan = {}
    # 1. primaire : on écrit les rotations (et hips.location) des os présents dans le clip
    bones = sorted({b for f in frames for b in f})
    for b in bones:
        qs, ls = [], []
        for f in frames:
            q, loc = f.get(b, (None, None))
            qs.append(q or Quaternion())
            ls.append(loc)
        pre = qs[0]
        for i, q in enumerate(qs):
            if i and qs[i - 1].dot(q) < 0:
                qs[i] = Quaternion((-q.w, -q.x, -q.y, -q.z))
        if any(not (abs(q.w - 1) < 1e-6) for q in qs) or True:
            for c in range(4):
                chan[(f'pose.bones["{b}"].rotation_quaternion', c)] = (frames_i, [q[c] for q in qs])
        if b == "hips" and any(l is not None for l in ls):
            for c in range(3):
                chan[(f'pose.bones["{b}"].location', c)] = (frames_i, [(l[c] if l is not None else 0.0) for l in ls])
    # 2. secondaire
    if secondary and m["chains"]:
        sec = secondary_motion(arm, fk, times, frames, loop)
        for bn, qs in sec.items():
            for c in range(4):
                chan[(f'pose.bones["{bn}"].rotation_quaternion', c)] = (frames_i, [q[c] for q in qs])
    # 3. visage : os en « intention » (repère de repos du parent), shape keys séparées
    shape_vals = {}
    if face and (m["face"] or m["shapes"]):
        tl = expr_timeline if expr_timeline is not None else _timeline(name, dur)
        bf = BLINKS.get(name, []) if blink_frac is None else blink_frac
        fc = face_channels(arm, times, tl, bf)
        bonekeys = {}
        for (kind, *rest), vals in fc.items():
            if kind == "bone":
                bonekeys.setdefault(rest[0], {})[rest[1]] = vals
            else:
                shape_vals[rest[0]] = vals
        for bn, axes in bonekeys.items():
            qs = []
            for i in range(N):
                R = intent_rot(axes.get("p", [0] * N)[i], axes.get("r", [0] * N)[i], axes.get("y", [0] * N)[i])
                qs.append(fk.conj_rest(bn, R))
            for i in range(1, N):
                if qs[i - 1].dot(qs[i]) < 0:
                    qs[i] = Quaternion((-qs[i].w, -qs[i].x, -qs[i].y, -qs[i].z))
            for c in range(4):
                chan[(f'pose.bones["{bn}"].rotation_quaternion', c)] = (frames_i, [q[c] for q in qs])
    # 4. respiration du ventre (os acc_belly : scale)
    if breath and "belly" in m["acc"]:
        bn = m["acc"]["belly"]
        ph = [math.sin(2 * math.pi * (t / max(dur, 1e-6))) for t in times]
        for c in range(3):
            chan[(f'pose.bones["{bn}"].scale', c)] = (frames_i, [1.0 + 0.03 * p for p in ph])
    a = new_clip_action(arm, name)
    a["boss_clip"] = True
    MORPH_LOG.pop(name, None)
    _write(arm, a, chan)
    a.use_frame_range = True
    a.frame_start, a.frame_end = 0, frames_i[-1]
    # shape keys : l'exporteur glTF de Blender 5 n'écrit pas leurs pistes sur un mesh skinné -> sidecar JSON, injecté
    # dans le GLB par inject-morph.mjs (voir export_boss)
    if shape_vals:
        meshes = {}
        for mesh_name, keys in m["shapes"].items():
            meshes[mesh_name] = {k: [max(0.0, min(1.0, v)) for v in shape_vals.get(k, [0.0] * N)] for k in keys}
        MORPH_LOG[name] = dict(times=list(times), meshes=meshes)
    arm.animation_data.action = None
    return a


def repeat_frames(times, frames, n):
    """Répète un cycle n fois (idle long : plusieurs respirations/clignements sans boucle visible)."""
    dur = times[-1]
    N = len(times) - 1
    t2, f2 = [], []
    for c in range(n):
        for k in range(N):
            t2.append(c * dur + times[k])
            f2.append(frames[k])
    t2.append(n * dur)
    f2.append(frames[-1])
    return t2, f2


def bake_game_clips(arm, only=None, secondary=True, face=True, include_upper=False, idle_repeat=4):
    """Cuit tous les clips que le jeu demande (voir game_clip_specs). Renvoie un rapport {nom: dict}."""
    bpy.context.scene.render.fps = FPS
    rf.ensure_pack_cache()
    specs = game_clip_specs(include_upper)
    if only:
        specs = {n: s for n, s in specs.items() if n in only}
    files = sorted({s[1] for s in specs.values() if s[0] == "pack"})
    cache = import_pack_actions(files)
    fk = FK(arm)
    arm.animation_data_create()
    report = {}
    for name, spec in specs.items():
        dur, times, frames = primary_frames(arm, spec, cache)
        loop = name in LOOPS
        if name == "idle" and idle_repeat > 1:
            times, frames = repeat_frames(times, frames, idle_repeat)
            dur = times[-1]
        write_clip(arm, fk, name, dur, times, frames, loop, secondary, face, breath=(name == "idle"))
        report[name] = dict(src=spec, duration=round(dur, 3), frames=len(times))
    # clips « visage seul » (pour un moteur qui joue le visage en parallèle du corps)
    return report


# ------------------------------------------------------------------------------------------ clips signature pose à pose
EASES = {
    "linear": lambda u: u,
    "in": lambda u: u * u * u,
    "out": lambda u: 1 - (1 - u) ** 3,
    "inout": lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2,
    "snap": lambda u: 1 - (1 - u) ** 5,                       # démarre très vite, finit doucement (frappe)
    "back": lambda u: 1 + 2.70158 * (u - 1) ** 3 + 1.70158 * (u - 1) ** 2,    # dépasse puis revient
    "bounce": lambda u: (7.5625 * u * u if u < 1 / 2.75 else 7.5625 * (u - 1.5 / 2.75) ** 2 + 0.75 if u < 2 / 2.75 else
                         7.5625 * (u - 2.25 / 2.75) ** 2 + 0.9375 if u < 2.5 / 2.75 else 7.5625 * (u - 2.625 / 2.75) ** 2 + 0.984375),
    "hold": lambda u: 0.0 if u < 1 else 1.0,                  # tient la pose précédente puis saute
}


class Signature:
    """Clip signature pose à pose : anticipation / impact / récupération avec courbes d'accélération et dépassement.
    `base` : clip de départ (pose figée à base_t, en secondes) sur lequel s'ajoutent les deltas (p, r, y, loc) ; None = T-pose.
    key(frame, {os: dict(p=,r=,y=,loc=)}, ease=) : une clé. L'ease est celle de l'ARRIVÉE sur cette clé.
    Un os absent d'une clé garde sa valeur précédente (un os jamais cité reste à la base)."""
    def __init__(self, arm, name, base="idle", base_t=0.0, loop=False):
        self.arm, self.name, self.base, self.base_t, self.loop = arm, name, base, base_t, loop
        self.keys = []         # (frame, {bone: dict}, ease)
        self.exprs = []        # (frame, expr, weight)
        self.marks = {}

    def key(self, frame, pose=None, ease="inout", mark=None):
        self.keys.append((frame, pose or {}, ease))
        if mark:
            self.marks[mark] = frame
        return self

    def expression(self, frame, expr, weight=1.0):
        self.exprs.append((frame, expr, weight))
        return self

    def _base_basis(self, fk):
        if self.base is None:
            return {}
        act = bpy.data.actions.get(self.base)
        if act is None:
            raise SystemExit(f"[anim_bake] clip de base inconnu : {self.base} (cuire les clips du jeu d'abord)")
        cv = Curves(act)
        fr = self.base_t * FPS
        base = {}
        for b in cv.bones():
            if b in self.arm.pose.bones:
                q = cv.quat(b, fr)
                if q is not None:
                    base[b] = (q, cv.loc(b, fr) if b == "hips" else None)
        return base

    def bake(self, secondary=True, face=True):
        fk = FK(self.arm)
        base = self._base_basis(fk)
        ks = sorted(self.keys, key=lambda k: k[0])
        end = ks[-1][0]
        # état courant des deltas par os
        bones = sorted({b for _, pose, _ in ks for b in pose})
        comps = ("p", "r", "y")
        timeline = {b: {c: [] for c in comps + ("lx", "ly", "lz")} for b in bones}
        # valeurs aux clés (report des valeurs précédentes)
        cur = {b: dict(p=0.0, r=0.0, y=0.0, lx=0.0, ly=0.0, lz=0.0) for b in bones}
        key_vals = []
        for f, pose, ease in ks:
            for b, d in pose.items():
                for c in comps:
                    if c in d:
                        cur[b][c] = d[c]
                if "loc" in d:
                    cur[b]["lx"], cur[b]["ly"], cur[b]["lz"] = d["loc"]
            key_vals.append((f, {b: dict(cur[b]) for b in bones}, ease))
        if key_vals[0][0] > 0:
            key_vals.insert(0, (0, {b: dict(p=0.0, r=0.0, y=0.0, lx=0.0, ly=0.0, lz=0.0) for b in bones}, "linear"))
        n = int(end) + 1
        frames = []
        times = [i / FPS for i in range(n)]
        for i in range(n):
            # intervalle de clés contenant i
            for (fa, va, _), (fb, vb, eb) in zip(key_vals, key_vals[1:]):
                if fa <= i <= fb:
                    u = 0.0 if fb == fa else (i - fa) / (fb - fa)
                    e = EASES[eb](u) if eb != "hold" else (1.0 if i >= fb else 0.0)
                    vals = {b: {k: va[b][k] + (vb[b][k] - va[b][k]) * e for k in va[b]} for b in bones}
                    break
            else:
                vals = key_vals[-1][1] if i > key_vals[-1][0] else key_vals[0][1]
            basis = {b: (q, l) for b, (q, l) in base.items()}
            for b, v in vals.items():
                R = intent_rot(v["p"], v["r"], v["y"])
                dq = fk.conj_rest(b, R)
                q0, l0 = base.get(b, (Quaternion(), None))
                q = dq @ (q0 or Quaternion())
                loc = l0
                if any(abs(v[k]) > 1e-9 for k in ("lx", "ly", "lz")):
                    d = fk.rest_rot[b].inverted() @ Vector((v["lx"], v["ly"], v["lz"]))
                    loc = (l0 or Vector()) + d
                basis[b] = (q, loc)
            frames.append(basis)
        dur = times[-1]
        tl = None
        if self.exprs:
            tl = [(f / FPS, e, w) for f, e, w in sorted(self.exprs)]
        fk2 = FK(self.arm)
        a = write_clip(self.arm, fk2, self.name, dur, times, frames, self.loop, secondary, face, expr_timeline=tl, blink_frac=[])
        print(f"[signature] {self.name}: {n} images, {dur:.2f} s, repères {self.marks}")
        return a


# ------------------------------------------------------------------------------------------ export
def export_boss(path, arm, scale=None, keep_extra=()):
    """Exporte le GLB du boss : armature + meshes + clips cuits (actions marquées boss_clip), échelle optionnelle
    (rf.apply_boss_scale, à ne faire qu'une fois), puis injecte les pistes de morph targets."""
    import subprocess, tempfile
    if scale and scale != 1.0:
        rf.apply_boss_scale(arm, scale)
    arm.animation_data.action = None
    for a in list(bpy.data.actions):          # on ne garde que les clips du boss (pas les clips du pack importés)
        if not a.get("boss_clip") and a.name not in keep_extra:
            bpy.data.actions.remove(a)
        else:
            a.use_fake_user = True
    bpy.context.scene.render.fps = FPS
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", export_apply=False, export_animations=True,
        export_animation_mode="ACTIONS", export_yup=True, export_skins=True, export_def_bones=False,
        export_extras=True, export_morph=True, export_morph_normal=False, export_morph_tangent=False,
        export_force_sampling=True, export_frame_step=1, export_optimize_animation_size=True,
    )
    if MORPH_LOG:
        side = os.path.join(tempfile.mkdtemp(prefix="morph_"), "morph.json")
        json.dump(dict(clips=MORPH_LOG), open(side, "w"))
        subprocess.run(["node", os.path.join(HERE, "inject-morph.mjs"), path, side], check=True)
    subprocess.run(["node", os.path.join(HERE, "strip-static.mjs"), path], check=True)
    print("[anim_bake] exporté", path, round(os.path.getsize(path) / 1024), "Ko (brut : optimiser avec tools/assets/optimise.mjs)")


# ------------------------------------------------------------------------------------------ clips « visage seul »
FACE_CLIPS = ["neutral", "angry", "pain", "dazed", "smirk", "laugh", "shout", "surprise", "effort"]


def bake_face_clips(arm, dur=1.0):
    """Clips `face_<expression>` qui ne portent QUE les os du visage et les morph targets (boucles d'une seconde).
    Un moteur qui joue le visage en parallèle du corps (mixer.clipAction(face_pain).play() à côté du clip du corps) les
    déclenche sur les événements du combat (coup reçu, tir, KO, victoire) sans toucher aux clips du corps : utile quand
    l'attaque passe par la couche haut du corps (qui ne lit pas le visage). Cuire alors les clips du corps avec face=False."""
    fk = FK(arm)
    times = sample_times(dur, True)
    for e in FACE_CLIPS:
        write_clip(arm, fk, "face_" + e, dur, times, [{} for _ in times], True, secondary=False, face=True,
                   expr_timeline=[(0, e, 1.0), (dur, e, 1.0)], blink_frac=[0.5] if e == "neutral" else [])
    return ["face_" + e for e in FACE_CLIPS]
