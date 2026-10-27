"""Rig complet des boss (fiche #16) : os supplémentaires au Rig_Medium KayKit, visage, poids, formes (shape keys), échelle.

Le jeu ne connaît que les 41 os KayKit. Tout os AJOUTÉ ici est un os de plus dans le GLB : le mixeur du moteur
joue ses pistes si le clip en contient (animation cuite par anim_bake.py), sinon il reste à sa pose de repos.
Les 41 os et la pose de repos ne sont JAMAIS modifiés (vérifié par `verify_base_untouched`).

Conventions de nom (sans point : GLTFLoader supprime les `.` des noms d'os, `upperarm.l` devient `upperarml`) :
    sec_<chaine>_<nn>        os de mouvement secondaire (queue, oreille, cape, cheveux, barbe...) : ressort cuit
    sec_<chaine>_<l|r>_<nn>  idem, paire gauche/droite (gauche = +X, comme KayKit)
    face_<nom>               os du visage (mâchoire, paupières, sourcils, yeux, coins de bouche)
    acc_<nom>                os d'accessoire (attache d'objet, ressort d'un seul os)

Repère : le perso regarde -Y, +Z en haut, sa gauche est +X, pieds à z = 0, armature à l'origine sans rotation.

API (dans Blender, `import rig_full as rf`) :
    rf.add_chain(arm, "tail", parent="hips", start=(0,0.1,0.45), direction=(0,1,-0.15), length=0.9, n=5)
    rf.add_chain(arm, "ear", parent="head", start=(0.3,0,1.75), direction=(0.4,0,1), length=0.35, n=3, mirror=True)
    rf.add_cloth(arm, "cape", parent="chest", top_left=(0.25,0.12,1.2), top_right=(-0.25,0.12,1.2), drop=(0,0.15,-1), length=0.9, cols=3, rows=3)
    rf.add_face_rig(arm, center=(0,0,1.47), radius=0.26)
    rf.add_accessory_bone(arm, "belt", parent="hips", head=(0,-0.2,0.5), tail=(0,-0.2,0.6))
    rf.weights_for_chain(mesh, "tail", arm)        # poids de test (le kit de modélisation fait les vrais)
    rf.add_face_shapes(mesh, landmarks)            # shape keys blink / mouthA / mouthE / mouthO / mouthOpen / smirk / angry / dazed / pain
    rf.apply_boss_scale(arm, 2.2)                  # agrandit rig + meshes + clips, à faire EN DERNIER avant l'export
"""
import bpy, bmesh, math, json, os, sys, subprocess
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import lib  # noqa: E402  (lib.py n'est pas modifié ; on l'importe)

META_KEY = "rig_full"            # propriété personnalisée de l'armature (JSON), exportée en extras glTF
PACK_DIR = os.path.join(lib.CACHE, "pack")
PACK_SRC = os.path.join(lib.REPO, "public", "assets", "packs", "animations")
PACK_FILES = ["General", "CombatMelee", "CombatRanged", "MovementBasic", "MovementAdvanced", "Simulation", "Special", "Tools"]


# ------------------------------------------------------------------------------------------ cache du pack
def ensure_pack_cache(files=None):
    """Décompresse (meshopt) les GLB du pack KayKit une fois : Blender ne lit pas EXT_meshopt_compression."""
    os.makedirs(PACK_DIR, exist_ok=True)
    out = {}
    for f in files or PACK_FILES:
        dst = os.path.join(PACK_DIR, f"Rig_Medium_{f}.glb")
        if not os.path.exists(dst):
            src = os.path.join(PACK_SRC, f"Rig_Medium_{f}.glb")
            subprocess.run(f'npx -y @gltf-transform/cli@4 copy "{src}" "{dst}"', shell=True, check=True)
        out[f] = dst
    return out


# ------------------------------------------------------------------------------------------ méta (JSON sur l'armature)
def meta(arm):
    m = json.loads(arm.get(META_KEY, "{}")) if arm.get(META_KEY) else {}
    m.setdefault("chains", {})      # nom -> {bones, parent, freq, zeta, gravity, limit, group, couple}
    m.setdefault("face", {})        # nom logique -> nom d'os
    m.setdefault("acc", {})         # nom -> nom d'os
    m.setdefault("shapes", {})      # nom de mesh -> [noms de shape keys]
    m.setdefault("scale", 1.0)
    return m


def save_meta(arm, m):
    arm[META_KEY] = json.dumps(m)


def base_bone_names(arm):
    """Les 41 os KayKit d'origine (tout os qui ne commence pas par sec_/face_/acc_)."""
    return [b.name for b in arm.data.bones if not b.name.startswith(("sec_", "face_", "acc_"))]


def snapshot_base(arm):
    """Photographie des os de base (matrices de repos) pour prouver qu'on n'y touche pas."""
    return {b.name: b.matrix_local.copy() for b in arm.data.bones if not b.name.startswith(("sec_", "face_", "acc_"))}


def verify_base_untouched(arm, snap, tol=1e-5):
    """Lève une erreur si un os d'origine a bougé ou disparu. Renvoie le nombre d'os vérifiés."""
    worst = 0.0
    for name, m0 in snap.items():
        b = arm.data.bones.get(name)
        if b is None:
            raise SystemExit(f"[rig_full] os d'origine disparu : {name}")
        d = max(abs(a - b_) for ra, rb in zip(b.matrix_local, m0) for a, b_ in zip(ra, rb))
        worst = max(worst, d)
    if worst > tol:
        raise SystemExit(f"[rig_full] pose de repos modifiée (écart {worst:.2e})")
    print(f"[rig_full] {len(snap)} os d'origine intacts (écart max {worst:.1e})")
    return len(snap)


# ------------------------------------------------------------------------------------------ création d'os
class _Edit:
    """Contexte : passe l'armature en mode édition puis revient en mode objet."""
    def __init__(self, arm):
        self.arm = arm

    def __enter__(self):
        if bpy.context.object and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = self.arm
        self.arm.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        return self.arm.data.edit_bones

    def __exit__(self, *a):
        bpy.ops.object.mode_set(mode="OBJECT")


def _check_identity(arm):
    m = arm.matrix_world
    if (m - Matrix.Identity(4)).to_3x3().to_quaternion().angle > 1e-6 or m.translation.length > 1e-6 or abs(m.to_scale()[0] - 1) > 1e-6:
        raise SystemExit("[rig_full] l'armature doit être à l'origine, sans rotation ni échelle (utiliser apply_boss_scale à la fin)")


def add_bone(arm, name, parent, head, tail, roll=0.0, deform=True):
    """Ajoute UN os (coordonnées de l'armature). Renvoie son nom."""
    _check_identity(arm)
    with _Edit(arm) as eb:
        if name in eb:
            raise SystemExit(f"[rig_full] l'os {name} existe déjà")
        b = eb.new(name)
        b.head, b.tail = Vector(head), Vector(tail)
        if (b.tail - b.head).length < 1e-4:
            b.tail = b.head + Vector((0, 0, 0.05))
        b.roll = roll
        b.use_deform = deform
        b.parent = eb[parent] if parent else None
        b.use_connect = False
    return name


def add_chain_points(arm, name, parent, points, freq=2.5, zeta=0.28, gravity=3.0, limit_deg=75.0, group=None,
                     couple=0.0, kind="sec"):
    """Chaîne d'os qui suit la polyligne `points` (n+1 points -> n os). Renvoie la liste des noms.
    freq (Hz) et zeta (amortissement, <1 = dépassement) règlent le ressort cuit par anim_bake."""
    _check_identity(arm)
    pts = [Vector(p) for p in points]
    names = []
    with _Edit(arm) as eb:
        prev = eb[parent]
        for i in range(len(pts) - 1):
            bn = f"{kind}_{name}_{i + 1:02d}"
            if bn in eb:
                raise SystemExit(f"[rig_full] l'os {bn} existe déjà")
            b = eb.new(bn)
            b.head, b.tail = pts[i], pts[i + 1]
            b.parent = prev
            b.use_connect = False
            b.use_deform = True
            # roll nul : l'axe Z local suit la direction Z monde projetée (suffisant : le baker travaille en espace armature)
            prev = b
            names.append(bn)
    m = meta(arm)
    m["chains"][name] = dict(bones=names, parent=parent, freq=freq, zeta=zeta, gravity=gravity, limit=limit_deg,
                             group=group or name, couple=couple)
    save_meta(arm, m)
    return names


def _bend_dir(d, bend_deg, side_deg, i):
    """Direction du segment i : la direction de base tournée progressivement (courbe de queue, boucle d'oreille)."""
    d = d.normalized()
    up = Vector((0, 0, 1))
    right = d.cross(up)
    if right.length < 1e-6:
        right = Vector((1, 0, 0))
    right.normalize()
    q = Quaternion(right, math.radians(bend_deg) * i) @ Quaternion(up, math.radians(side_deg) * i)
    return (q @ d).normalized()


def add_chain(arm, name, parent, start, direction, length, n=4, taper=0.85, bend_deg=0.0, side_deg=0.0,
              mirror=False, **spring):
    """Chaîne droite/courbe de n os depuis `start` dans `direction` (longueur totale `length`, chaque segment `taper` fois
    le précédent). bend_deg/side_deg courbent la chaîne. mirror=True crée aussi la copie en X (gauche +X = suffixe _l,
    droite -X = suffixe _r). **spring : freq, zeta, gravity, limit_deg, couple."""
    def build(nm, sx):
        w = [taper ** i for i in range(n)]
        tot = sum(w)
        segs = [length * x / tot for x in w]
        p = Vector(start)
        d0 = Vector(direction)
        if sx < 0:
            p.x, d0.x = -p.x, -d0.x
        pts = [p.copy()]
        for i in range(n):
            d = _bend_dir(d0, bend_deg, side_deg * (1 if sx > 0 else -1), i)
            p = p + d * segs[i]
            pts.append(p.copy())
        return add_chain_points(arm, nm, parent, pts, **spring)
    if not mirror:
        return build(name, 1)
    return build(name + "_l", 1) + build(name + "_r", -1)


def add_cloth(arm, name, parent, top_left, top_right, drop, length, cols=3, rows=3, taper=1.0, **spring):
    """Cape / jupe / drapeau : `cols` chaînes parallèles de `rows` os, du bord haut (top_left -> top_right) vers `drop`.
    Les chaînes sont couplées (elles s'entraînent un peu : paramètre couple, 0.35 par défaut)."""
    spring.setdefault("couple", 0.35)
    spring.setdefault("freq", 1.8)
    spring.setdefault("zeta", 0.4)
    spring.setdefault("gravity", 6.0)
    out = []
    L, R = Vector(top_left), Vector(top_right)
    dd = Vector(drop).normalized()
    for c in range(cols):
        t = c / max(1, cols - 1)
        start = L.lerp(R, t)
        w = [taper ** i for i in range(rows)]
        segs = [length * x / sum(w) for x in w]
        pts = [start.copy()]
        for i in range(rows):
            pts.append(pts[-1] + dd * segs[i])
        out += add_chain_points(arm, f"{name}_c{c}", parent, pts, group=name, **spring)
    return out


def add_accessory_bone(arm, name, parent, head, tail=None, spring=False, **sp):
    """Os d'accessoire (attache d'objet, ou, avec spring=True, pendentif/clochette qui balance)."""
    tail = tail or (Vector(head) + Vector((0, 0, 0.12)))
    if spring:
        return add_chain_points(arm, name, parent, [head, tail], kind="acc", **sp)
    bn = add_bone(arm, f"acc_{name}", parent, head, tail)
    m = meta(arm)
    m["acc"][name] = bn
    save_meta(arm, m)
    return bn


# ------------------------------------------------------------------------------------------ visage (os)
def add_face_rig(arm, head="head", center=(0, 0, 1.47), radius=0.26, front=None, eye_dx=0.36, eye_dz=0.12, brow_dz=0.36,
                 mouth_dz=-0.34, parts=("jaw", "lids", "brows", "eyes", "mouth")):
    """Os du visage, placés relativement au centre de la tête (`center`) et à son rayon.
    eye_dx/eye_dz/brow_dz/mouth_dz : en unités de `radius`. `front` : y de la surface du visage (défaut center.y - radius).
    Pivots : mâchoire = charnière à l'arrière-bas du crâne, paupières = centre de l'oeil, sourcils = bout intérieur."""
    c = Vector(center)
    fy = c.y - radius if front is None else front
    r = radius
    names = {}
    if "jaw" in parts:
        names["jaw"] = add_bone(arm, "face_jaw", head, (c.x, c.y + 0.25 * r, c.z + mouth_dz * r * 0.6),
                                (c.x, fy, c.z + mouth_dz * r * 1.35))
    for s, sx in (("l", 1), ("r", -1)):
        ex, ez = c.x + sx * eye_dx * r, c.z + eye_dz * r
        if "lids" in parts:
            names[f"lid_up_{s}"] = add_bone(arm, f"face_lid_up_{s}", head, (ex, fy + 0.3 * r, ez), (ex, fy + 0.3 * r, ez + 0.2 * r))
            names[f"lid_lo_{s}"] = add_bone(arm, f"face_lid_lo_{s}", head, (ex, fy + 0.3 * r, ez), (ex, fy + 0.3 * r, ez - 0.2 * r))
        if "brows" in parts:
            bx = c.x + sx * eye_dx * 0.45 * r
            names[f"brow_{s}"] = add_bone(arm, f"face_brow_{s}", head, (bx, fy + 0.25 * r, c.z + brow_dz * r),
                                          (c.x + sx * eye_dx * 1.5 * r, fy + 0.25 * r, c.z + brow_dz * r))
        if "eyes" in parts:
            names[f"eye_{s}"] = add_bone(arm, f"face_eye_{s}", head, (ex, fy + 0.4 * r, ez), (ex, fy - 0.1 * r, ez))
        if "mouth" in parts:
            mx, mz = c.x + sx * 0.32 * r, c.z + mouth_dz * r
            names[f"mouth_{s}"] = add_bone(arm, f"face_mouth_{s}", head, (mx, fy + 0.3 * r, mz), (mx + sx * 0.12 * r, fy + 0.3 * r, mz))
    m = meta(arm)
    m["face"].update(names)
    m["face_geom"] = dict(center=list(c), radius=r, front=fy)
    save_meta(arm, m)
    return names


# ------------------------------------------------------------------------------------------ poids de test
def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length, t


def _skinned(mesh, arm):
    """Parente `mesh` à l'armature et ajoute le modificateur Armature s'il manque (comme lib.bind)."""
    if mesh.parent != arm:
        mesh.parent = arm
        mesh.parent_type = "OBJECT"
        mesh.matrix_parent_inverse = arm.matrix_world.inverted()
    if not any(m.type == "ARMATURE" for m in mesh.modifiers):
        mod = mesh.modifiers.new("Armature", "ARMATURE")
        mod.object = arm


def _write_weights(mesh, per_vertex):
    """per_vertex : liste (index sommet) de {nom d'os: poids}. Normalise, max 4 influences, écrit les groupes."""
    mesh.vertex_groups.clear()
    groups = {}
    for vi, wd in enumerate(per_vertex):
        top = sorted(wd.items(), key=lambda kv: -kv[1])[:4]
        tot = sum(w for _, w in top) or 1.0
        for bn, w in top:
            if w / tot < 1e-3:
                continue
            groups.setdefault(bn, []).append((vi, w / tot))
    for bn, lst in groups.items():
        vg = mesh.vertex_groups.new(name=bn)
        for vi, w in lst:
            vg.add([vi], w, "REPLACE")


def weights_for_chain(mesh, chain, arm=None, root_bone=None, root_len=0.0):
    """Poids de test d'un mesh le long d'une chaîne (nom de chaîne ou liste d'os) : chaque sommet est projeté sur la
    polyligne, les poids sont des chapeaux centrés au milieu de chaque os (partition de l'unité, transitions douces aux
    articulations). root_bone + root_len : sur les `root_len` premiers mètres de la chaîne, mélange avec l'os parent
    (attache souple au corps). Renvoie le nombre de sommets pondérés."""
    arm = arm or mesh.parent
    names = meta(arm)["chains"][chain]["bones"] if isinstance(chain, str) else list(chain)
    segs = [(arm.data.bones[n].head_local.copy(), arm.data.bones[n].tail_local.copy()) for n in names]
    n = len(segs)
    out = []
    for v in mesh.data.vertices:
        p = mesh.matrix_world @ v.co
        # point le plus proche sur la polyligne -> abscisse s dans [0, n]
        best = (1e9, 0.0)
        for i, (a, b) in enumerate(segs):
            d, t = _seg_dist(p, a, b)
            if d < best[0]:
                best = (d, i + t)
        s = best[1]
        wd = {}
        for k in range(n):
            w = max(0.0, 1.0 - abs(s - (k + 0.5)))
            if s < 0.5 and k == 0:
                w = 1.0
            if s > n - 0.5 and k == n - 1:
                w = 1.0
            if w > 0:
                wd[names[k]] = w
        if root_bone and root_len > 0:
            dist_from_root = (p - segs[0][0]).length
            a = max(0.0, 1.0 - dist_from_root / root_len)
            if a > 0:
                wd = {k: w * (1 - a) for k, w in wd.items()}
                wd[root_bone] = a
        out.append(wd)
    _write_weights(mesh, out)
    _skinned(mesh, arm)
    return len(out)


def weights_nearest_bones(mesh, bones, arm=None, power=3.0):
    """Poids de test « le plus proche » : inverse de la distance au segment de chaque os candidat (jusqu'à 4).
    Convient aux nappes (capes, cheveux en nappe) répartis sur plusieurs chaînes parallèles."""
    arm = arm or mesh.parent
    segs = [(n, arm.data.bones[n].head_local.copy(), arm.data.bones[n].tail_local.copy()) for n in bones]
    out = []
    for v in mesh.data.vertices:
        p = mesh.matrix_world @ v.co
        ws = {}
        for n, a, b in segs:
            d, _ = _seg_dist(p, a, b)
            ws[n] = 1.0 / (d + 0.01) ** power
        out.append(ws)
    _write_weights(mesh, out)
    _skinned(mesh, arm)
    return len(out)


def weights_for_cloth(mesh, name, arm=None, power=3.0):
    """Poids de test d'une nappe créée par add_cloth (toutes les chaînes du groupe)."""
    arm = arm or mesh.parent
    bones = [b for c in meta(arm)["chains"].values() if c["group"] == name for b in c["bones"]]
    return weights_nearest_bones(mesh, bones, arm, power)


def weights_single(mesh, bone, arm=None):
    """Tout le mesh à 100 % sur un os (équivalent de lib.bind sans renommer)."""
    arm = arm or mesh.parent
    _write_weights(mesh, [{bone: 1.0}] * len(mesh.data.vertices))
    _skinned(mesh, arm)


# ------------------------------------------------------------------------------------------ shape keys du visage
FACE_SHAPES = ["blink", "mouthA", "mouthE", "mouthO", "mouthOpen", "smirk", "angry", "dazed", "pain"]


def _gauss(d, r):
    return math.exp(-((d / r) ** 2))


def _shape_ops(lm, name):
    """Recette d'une forme : liste d'opérations (kind, centre, rayon, vecteur/facteur) en coordonnées de la tête.
    lm : dict eye_l eye_r mouth brow_l brow_r (Vector) + r (rayon de tête)."""
    r = lm["r"]
    el, er, mo, bl, br = lm["eye_l"], lm["eye_r"], lm["mouth"], lm["brow_l"], lm["brow_r"]
    F = Vector((0, -1, 0))      # vers l'avant
    U = Vector((0, 0, 1))
    X = Vector((1, 0, 0))
    ops = []
    if name == "blink":
        for e in (el, er):
            ops.append(("squash_z", e, 0.34 * r, 0.9))
    elif name == "mouthOpen":
        ops += [("push_below", mo, 0.5 * r, (U * -0.26 * r) + F * 0.03 * r), ("push_above", mo, 0.4 * r, U * 0.05 * r)]
    elif name == "mouthA":
        ops += [("push_below", mo, 0.45 * r, (U * -0.15 * r) + F * 0.02 * r), ("push_above", mo, 0.35 * r, U * 0.03 * r)]
    elif name == "mouthE":
        ops += [("push", mo + X * 0.3 * r, 0.3 * r, X * 0.14 * r + U * 0.04 * r), ("push", mo - X * 0.3 * r, 0.3 * r, -X * 0.14 * r + U * 0.04 * r),
                ("push_below", mo, 0.4 * r, U * -0.07 * r)]
    elif name == "mouthO":
        ops += [("push", mo + X * 0.3 * r, 0.3 * r, -X * 0.12 * r + F * 0.07 * r), ("push", mo - X * 0.3 * r, 0.3 * r, X * 0.12 * r + F * 0.07 * r),
                ("push_below", mo, 0.35 * r, U * -0.1 * r + F * 0.04 * r)]
    elif name == "smirk":
        ops += [("push", mo + X * 0.35 * r, 0.3 * r, U * 0.17 * r + X * 0.08 * r), ("push", mo - X * 0.35 * r, 0.25 * r, U * -0.04 * r),
                ("squash_z", el, 0.3 * r, 0.25)]
    elif name == "angry":
        ops += [("push", bl, 0.3 * r, U * -0.13 * r + F * 0.05 * r), ("push", br, 0.3 * r, U * -0.13 * r + F * 0.05 * r),
                ("squash_z", el, 0.3 * r, 0.3), ("squash_z", er, 0.3 * r, 0.3),
                ("push", mo + X * 0.3 * r, 0.3 * r, U * -0.07 * r), ("push", mo - X * 0.3 * r, 0.3 * r, U * -0.07 * r)]
    elif name == "dazed":
        ops += [("squash_z", el, 0.3 * r, 0.55), ("push", bl, 0.3 * r, U * 0.12 * r), ("push", br, 0.3 * r, U * -0.05 * r),
                ("push_below", mo, 0.4 * r, U * -0.1 * r + X * 0.05 * r)]
    elif name == "pain":
        ops += [("squash_z", el, 0.3 * r, 0.75), ("squash_z", er, 0.3 * r, 0.75), ("push", bl, 0.3 * r, U * 0.1 * r), ("push", br, 0.3 * r, U * 0.1 * r),
                ("push", mo + X * 0.3 * r, 0.3 * r, X * 0.12 * r), ("push", mo - X * 0.3 * r, 0.3 * r, -X * 0.12 * r),
                ("push_below", mo, 0.4 * r, U * -0.12 * r)]
    else:
        raise SystemExit(f"[rig_full] forme inconnue : {name}")
    return ops


def _apply_ops(co, ops, k_amp=1.0):
    p = co.copy()
    for kind, c, rad, val in ops:
        d = (co - c).length
        g = _gauss(d, rad)
        if g < 1e-3:
            continue
        if kind == "push":
            p += Vector(val) * g * k_amp
        elif kind == "push_below":      # seulement sous le centre (lèvre inférieure / menton)
            k = g * (1.0 if co.z <= c.z else 0.0)
            p += Vector(val) * k * k_amp
        elif kind == "push_above":
            k = g * (1.0 if co.z > c.z else 0.0)
            p += Vector(val) * k * k_amp
        elif kind == "squash_z":        # écrase verticalement vers le centre (paupière qui se ferme)
            p.z = c.z + (p.z - c.z) * (1.0 - val * g)
    return p


def add_face_shapes(mesh, landmarks, names=None, arm=None, amplitude=2.0):
    """Crée la Basis puis les shape keys du visage sur `mesh` (le mesh du visage, dans son propre objet : une forme
    coûte 3 flottants par sommet du mesh, donc pas sur le corps entier).
    landmarks : dict {eye_l, eye_r, mouth, brow_l, brow_r, r} (coordonnées de l'objet mesh, r = rayon de la tête).
    Renvoie les noms créés. Elles s'exportent en morph targets glTF (ne pas joindre ce mesh à un autre ensuite)."""
    names = names or FACE_SHAPES
    lm = {k: (Vector(v) if k != "r" else v) for k, v in landmarks.items()}
    if mesh.data.shape_keys is None:
        mesh.shape_key_add(name="Basis", from_mix=False)
    base = [v.co.copy() for v in mesh.data.vertices]
    for nm in names:
        if mesh.data.shape_keys.key_blocks.get(nm):
            continue
        sk = mesh.shape_key_add(name=nm, from_mix=False)
        ops = _shape_ops(lm, nm)
        for i, co in enumerate(base):
            sk.data[i].co = _apply_ops(co, ops, amplitude)
        sk.value = 0.0
    if arm is not None:
        m = meta(arm)
        m["shapes"][mesh.name] = [k.name for k in mesh.data.shape_keys.key_blocks if k.name != "Basis"]
        save_meta(arm, m)
    return names


# ------------------------------------------------------------------------------------------ échelle de boss
def _channelbags(action):
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                yield cb


def apply_boss_scale(arm, s):
    """Agrandit le boss d'un facteur s (ex. 2.2) en CUISANT l'échelle : sommets des meshes (et de leurs shape keys),
    positions des os, translations animées (hips.position...) de toutes les actions. L'armature reste à l'échelle 1,
    donc les clips du jeu (rotations + hips.position recalée) restent cohérents. Mémorise le facteur dans
    l'armature (extras glTF `bossScale`) pour que le moteur adapte cadence de course, pivot et capsule.
    À appeler en dernier, une seule fois."""
    m = meta(arm)
    if abs(m["scale"] - 1.0) > 1e-6:
        raise SystemExit("[rig_full] apply_boss_scale déjà appelé")
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    S = Matrix.Scale(s, 4)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.data.transform(S, shape_keys=True)
            o.data.update()
            o.location = o.location * s
    with _Edit(arm) as eb:
        for b in eb:
            b.head = b.head * s
            b.tail = b.tail * s
    for a in bpy.data.actions:
        for cb in _channelbags(a):
            for fc in cb.fcurves:
                if fc.data_path.endswith(".location"):
                    for kp in fc.keyframe_points:
                        kp.co.y *= s
                        kp.handle_left.y *= s
                        kp.handle_right.y *= s
                    fc.update()
    m["scale"] = s
    save_meta(arm, m)
    arm["bossScale"] = s
    print(f"[rig_full] échelle ×{s} cuite (meshes, os, {len(bpy.data.actions)} actions)")
    return s


# ------------------------------------------------------------------------------------------ géométrie de test
def make_tube(name, points, rx, rz=None, sides=10, sub=4):
    """Tube lisse le long d'une polyligne (queue, oreille, tentacule) pour tester une chaîne. rx/rz : rayon ou
    (début, fin) ; rz différent de rx = section aplatie. Sub segments par os pour que les poids plient bien."""
    pts = [Vector(p) for p in points]
    rx = (rx, rx) if not isinstance(rx, (tuple, list)) else rx
    rz = rx if rz is None else ((rz, rz) if not isinstance(rz, (tuple, list)) else rz)
    ring_pos, ring_r = [], []
    nseg = len(pts) - 1
    for i in range(nseg):
        for j in range(sub):
            u = j / sub
            ring_pos.append(pts[i].lerp(pts[i + 1], u))
            t = (i + u) / nseg
            ring_r.append((rx[0] + (rx[1] - rx[0]) * t, rz[0] + (rz[1] - rz[0]) * t))
    ring_pos.append(pts[-1])
    ring_r.append((rx[1] * 0.35, rz[1] * 0.35))
    bm = bmesh.new()
    rings = []
    for k, (p, (a, b)) in enumerate(zip(ring_pos, ring_r)):
        nxt = ring_pos[min(k + 1, len(ring_pos) - 1)]
        prv = ring_pos[max(k - 1, 0)]
        t = (nxt - prv).normalized()
        s = Vector((1, 0, 0)) - t * t.x
        if s.length < 1e-3:
            s = Vector((0, 0, 1)) - t * t.z
        s.normalize()
        n = t.cross(s)
        rings.append([bm.verts.new(p + s * a * math.cos(2 * math.pi * q / sides) + n * b * math.sin(2 * math.pi * q / sides))
                      for q in range(sides)])
    for k in range(len(rings) - 1):
        for q in range(sides):
            bm.faces.new((rings[k][q], rings[k][(q + 1) % sides], rings[k + 1][(q + 1) % sides], rings[k + 1][q]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    return o


def make_cloth_grid(name, top_left, top_right, drop, length, nx=10, ny=10, thickness=0.02):
    """Nappe fine (cape, drapeau) épaisse de `thickness` pour être visible des deux côtés (matériau 1 face du moteur)."""
    L, R = Vector(top_left), Vector(top_right)
    dd = Vector(drop).normalized()
    nrm = (R - L).cross(dd).normalized() * thickness * 0.5
    bm = bmesh.new()
    front, back = [], []
    for j in range(ny + 1):
        fr, bk = [], []
        for i in range(nx + 1):
            p = L.lerp(R, i / nx) + dd * length * (j / ny)
            fr.append(bm.verts.new(p + nrm))
            bk.append(bm.verts.new(p - nrm))
        front.append(fr)
        back.append(bk)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]))
            bm.faces.new((back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1]))
    for j in range(ny):      # bords latéraux
        bm.faces.new((front[j][0], front[j + 1][0], back[j + 1][0], back[j][0]))
        bm.faces.new((front[j][nx], back[j][nx], back[j + 1][nx], front[j + 1][nx]))
    for i in range(nx):
        bm.faces.new((front[ny][i], back[ny][i], back[ny][i + 1], front[ny][i + 1]))
        bm.faces.new((front[0][i], front[0][i + 1], back[0][i + 1], back[0][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    return o


def landmarks_to_local(mesh, landmarks):
    """Passe des repères du visage (coordonnées monde / armature) dans le repère d'objet du mesh (pour add_face_shapes)."""
    inv = mesh.matrix_world.inverted()
    out = {}
    for k, v in landmarks.items():
        out[k] = v if k == "r" else inv @ Vector(v)
    sc = mesh.matrix_world.to_scale()
    out["r"] = landmarks["r"] / max(sc)      # approximation : rayon exprimé en unités locales
    return out


def separate_islands(obj):
    """Sépare un mesh en îlots (pièces non connectées) ; renvoie la liste des objets (obj inclus). Conserve groupes de
    sommets, parent, modificateurs et propriétés (c'est bpy.ops.mesh.separate qui copie l'objet)."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    before = set(bpy.context.scene.objects)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return [obj] + [o for o in bpy.context.scene.objects if o not in before]


def island_center(obj):
    """Centre (monde) de la boîte englobante d'un mesh."""
    bpy.context.view_layer.update()
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices]       # sommets du mesh de base (sans pose)
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2
