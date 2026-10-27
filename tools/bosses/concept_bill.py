"""Big Bill Tornado · concepts 3D (fiche #16). Rien de visuel n'est retenu tant qu'Adem n'a pas choisi.

Trois directions de silhouette sur le squelette KayKit Rig_Medium du jeu (os des bras écartés et allongés,
hanches élargies : seulement des translations d'os, orientations gardées, donc les clips restent valables) :
  A · THE TIRE   (cercle)            : un tonneau, la ceinture EST un pneu à enjoliveur.
  B · THE TORNADO (triangle inversé) : torse énorme, petites jambes, banane en tornade, bleu de travail noué.
  C · THE SHOP   (carré)             : bleu de travail rouge boutonné, brosse carrée, un frigo qui marche.

    blender --background --python tools/bosses/concept_bill.py -- [--views turn,lineup,poses,phone] [--only B]

Rendus : reports/bosses/design/bill/_renders/ (les planches sont assemblées par board_bill.py).
"""
import bpy, bmesh, math, os, sys
from math import pi, cos, sin, radians
from mathutils import Vector, Euler, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import mat, sphere, box, cyl, cone, torus, text_mesh

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


VIEWS = arg("--views", "turn,lineup,poses,phone").split(",")
ONLY = arg("--only", "ABC")
REC = "B"                                  # direction poussée (expressions, phase 2, poses)
OUTR = os.path.join(lib.REPO, "reports", "bosses", "design", "bill", "_renders")
os.makedirs(OUTR, exist_ok=True)
HERO_H = 2.42                              # hauteur du héros KayKit (mesurée sur barbarian.glb)
TARGET_RATIO = 2.1                         # Bill = 2,1 fois la hauteur du héros

# ------------------------------------------------------------------ palette (albédos clairs / moyens)
def palette():
    """Après lib.reset() (sinon les matériaux sont effacés)."""
    global RED, RED_D, CREAM, SKIN, SKIN_R, SILVER, SILVER_D, TIRE, TIRE_D, CHROME, GOLD, DENIM, DENIM_D, LEATHER, LEATHER_D, WHITE, INK, GREASE, ORANGE, TAN, ROPE, STEEL, BLUE_PAD, SING, MUST, JEAN, JEAN_D, SKIN_L
    lib._mats.clear()
    RED = mat("red", "#D9472F", 0.7)           # rouge Tire & Lube
    RED_D = mat("red_d", "#B23A2E", 0.7)
    CREAM = mat("cream", "#F3E2BE", 0.8)
    SKIN = mat("skin", "#EBA47C", 0.8)
    SKIN_R = mat("skin_r", "#E58C72", 0.8)     # nez, oreilles (chaud, jamais brun sombre)
    SILVER = mat("silver", "#EEEAE3", 0.6)     # cheveux, moustache
    SILVER_D = mat("silver_d", "#BFC6CF", 0.6)
    TIRE = mat("tire", "#545A68", 0.9)         # pneu : ardoise relevée, jamais noir pur
    TIRE_D = mat("tire_d", "#434857", 0.9)
    CHROME = mat("chrome", "#D5DEE8", 0.3, 0.5)
    GOLD = mat("gold", "#F2BC3C", 0.4, 0.3)
    DENIM = mat("denim", "#6E8FB4", 0.85)      # bleu de travail
    DENIM_D = mat("denim_d", "#5A779B", 0.85)
    LEATHER = mat("leather", "#A0663F", 0.7)
    LEATHER_D = mat("leather_d", "#7E4F33", 0.7)
    WHITE = mat("white", "#F7F4EE", 0.6)
    INK = mat("ink", "#3A2E2C", 0.6)           # pupilles, bouche (le plus sombre autorisé)
    GREASE = mat("grease", "#7A6A62", 0.9)
    ORANGE = mat("orange", "#FF8A3D", 0.6)     # alertes au sol, cône
    TAN = mat("tan", "#D9B98C", 0.8)
    ROPE = mat("rope", "#E04A3A", 0.8)
    STEEL = mat("steel", "#9AA7B6", 0.4, 0.4)
    BLUE_PAD = mat("bluepad", "#4F7FC9", 0.8)
    # B après critique DA : 3 valeurs nettes (maillot sombre, jean moyen, peau claire), le rouge reste au héros
    SING = mat("singlet", "#343A4A", 0.7)
    MUST = mat("mustard", "#E0A82E", 0.6)
    JEAN = mat("jean", "#7A98BC", 0.85)
    JEAN_D = mat("jean_d", "#6582A6", 0.85)
    SKIN_L = mat("skin_l", "#F0B48C", 0.8)




# ------------------------------------------------------------------ géométrie
def _mesh_obj(name, verts, faces, material, subsurf=1):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    if subsurf:
        m = o.modifiers.new("subsurf", "SUBSURF")
        m.levels = m.render_levels = subsurf
    return o


def sweep(name, pts, rads, material, n=18, p=2.0, ref=(1, 0, 0), subsurf=1, cap=True):
    """Tube de section superellipse (p=2 rond, p=4 carré) le long d'un chemin, rayons (rx, ry) par point."""
    pts = [Vector(q) for q in pts]
    m = len(pts)
    verts, faces = [], []
    R = Vector(ref)
    for i, c in enumerate(pts):
        T = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        N1 = R - R.dot(T) * T
        if N1.length < 1e-3:
            alt = Vector((0, 1, 0)) if abs(T.y) < 0.9 else Vector((1, 0, 0))
            N1 = alt - alt.dot(T) * T
        N1.normalize()
        N2 = T.cross(N1)
        rx, ry = rads[i]
        for k in range(n):
            a = 2 * pi * k / n
            ca, sa = cos(a), sin(a)
            x = math.copysign(abs(ca) ** (2 / p), ca) * rx
            y = math.copysign(abs(sa) ** (2 / p), sa) * ry
            verts.append(c + N1 * x + N2 * y)
    for i in range(m - 1):
        for k in range(n):
            faces.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    if cap:
        verts.append(pts[0])
        c0 = len(verts) - 1
        faces += [(c0, (k + 1) % n, k) for k in range(n)]
        verts.append(pts[-1])
        c1 = len(verts) - 1
        base = (m - 1) * n
        faces += [(c1, base + k, base + (k + 1) % n) for k in range(n)]
    return _mesh_obj(name, verts, faces, material, subsurf)


def column(name, z_rads, material, cx=0.0, n=24, p=2.0, subsurf=1):
    """Corps vertical : z_rads = [(z, rx, ry, cy)]."""
    pts = [(cx, q[3], q[0]) for q in z_rads]
    return sweep(name, pts, [(q[1], q[2]) for q in z_rads], material, n=n, p=p, ref=(1, 0, 0), subsurf=subsurf)


def limb(name, a, b, radii, material, n=16, p=2.0, ref=(0, 0, 1), subsurf=1):
    a, b = Vector(a), Vector(b)
    k = len(radii)
    pts = [a.lerp(b, i / (k - 1)) for i in range(k)]
    return sweep(name, pts, radii, material, n=n, p=p, ref=ref, subsurf=subsurf)


def ell(name, loc, scale, material, rot=(0, 0, 0)):
    return sphere(name, loc, scale, material, rot=rot)


# ------------------------------------------------------------------ squelette
def edit_rig(arm, sh_x, sh_z, arm_s, hip_x):
    """Écarte et allonge les bras, écarte les hanches (translations seules : orientations d'os gardées)."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for side, s in (("l", 1), ("r", -1)):
        o = eb[f"upperarm.{side}"].head.copy()
        new = Vector((sh_x * s, o.y, sh_z))
        chain = [f"upperarm.{side}", f"lowerarm.{side}", f"wrist.{side}", f"hand.{side}", f"handslot.{side}",
                 f"elbowIK.{side}", f"handIK.{side}"]
        old = {n: (eb[n].head.copy(), eb[n].tail.copy()) for n in chain}
        for n in chain:
            h, t = old[n]
            eb[n].head = new + (h - o) * arm_s
            eb[n].tail = new + (t - o) * arm_s
        legs = [n for n in eb.keys() if n.endswith("." + side) and not n.startswith(("upperarm", "lowerarm", "wrist", "hand", "elbowIK"))]
        dx = (hip_x - abs(eb[f"upperleg.{side}"].head.x)) * s
        old = {n: (eb[n].head.copy(), eb[n].tail.copy()) for n in legs}
        for n in legs:
            h, t = old[n]
            eb[n].head = h + Vector((dx, 0, 0))
            eb[n].tail = t + Vector((dx, 0, 0))
    bpy.ops.object.mode_set(mode="OBJECT")


def load_rig_new():
    """Comme lib.load_rig, mais ne touche qu'aux objets importés (plusieurs squelettes dans la scène)."""
    before = set(bpy.data.objects)
    acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=lib._ensure_rig_glb())
    new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == "ARMATURE"][0]
    for o in new:
        if o.type != "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)
    arm.animation_data_create()
    for a in bpy.data.actions:
        a.use_fake_user = True
    arm.animation_data.action = None
    return arm


def B_(arm, n):
    return arm.data.bones[n].head_local.copy()


def T_(arm, n):
    return arm.data.bones[n].tail_local.copy()


class Builder:
    def __init__(self, arm, tag):
        self.arm, self.tag, self.parts = arm, tag, []

    head_dz = 0.0
    head_k = 1.0
    head_c = Vector((0, -0.02, 1.62))

    def add(self, o, bone, name, grp="body"):
        if bone == "head" and self.head_k != 1.0:
            c, k = self.head_c, self.head_k
            o.location = c + (o.location - c) * k
            o.scale = o.scale * k
        if bone == "head" and self.head_dz:
            o.location.z += self.head_dz
        lib.bind(o, self.arm, bone, f"{self.tag}_{name}")
        o["grp"] = grp
        o["dir"] = self.tag
        self.parts.append(o)
        return o

    def add_list(self, objs, bone, name, grp="body"):
        """Plusieurs pièces de couleurs différentes : une fusion par matériau (1 matériau par mesh)."""
        by = {}
        for o in objs:
            by.setdefault(o.data.materials[0].name, []).append(o)
        for k, group in by.items():
            o = lib.join(f"{name}_{k}", group, group[0].data.materials[0]) if len(group) > 1 else group[0]
            self.add(o, bone, f"{name}_{k}", grp)


def group(name, objs, loc, rot=(0, 0, 0)):
    """Objet de décor multi-couleurs : un Empty parent (pas de fusion, donc un matériau par pièce)."""
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location, e.rotation_euler = loc, rot
    e["parts"] = [o.name for o in objs]
    return e


def hide_any(o):
    o.hide_render = True
    if o.type == "EMPTY":
        for c in o.children:
            c.hide_render = True


def gparts(e):
    return [bpy.data.objects[n] for n in e["parts"]]


_toon_cache = {}


def toon_new():
    """Version toon (comme lib._toonify_for_render) pour les objets créés après setup_render."""
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.data.materials or o.data.materials[0] is None:
            continue
        src = o.data.materials[0]
        if "_toon" in src.name or src.name.startswith("floor"):
            continue
        hexv = src.get("base_hex", "#cccccc")
        if hexv not in _toon_cache:
            # même recette que lib._toonify_for_render (rampe 3 tons, ombre froide), une fois par couleur
            m = bpy.data.materials.new(src.name + "_toon")
            m.use_nodes = True
            nt = m.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            emit = nt.nodes.new("ShaderNodeEmission")
            diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
            s2r = nt.nodes.new("ShaderNodeShaderToRGB")
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.interpolation = "CONSTANT"
            ramp.color_ramp.elements[0].color = (0.62, 0.55, 0.72, 1)
            ramp.color_ramp.elements.new(0.30).color = (0.88, 0.84, 0.9, 1)
            ramp.color_ramp.elements.new(0.62).color = (1.0, 0.98, 0.94, 1)
            mixc = nt.nodes.new("ShaderNodeMix")
            mixc.data_type = "RGBA"
            mixc.blend_type = "MULTIPLY"
            mixc.inputs["Factor"].default_value = 1.0
            mixc.inputs["B"].default_value = (*lib.hex_to_lin(hexv), 1)
            nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
            nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], mixc.inputs["A"])
            nt.links.new(mixc.outputs["Result"], emit.inputs["Color"])
            nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
            _toon_cache[hexv] = m
        o.data.materials[0] = _toon_cache[hexv]


# ------------------------------------------------------------------ pièces partagées
def hubcap(name, loc, r, facing=-1, spokes=5):
    """Enjoliveur chromé : disque, jante, rayons, cache central, écrous dorés. facing=-1 : regarde -Y."""
    y = loc[1]
    objs = [cyl(name + "d", loc, r, 0.035, CHROME, rot=(pi / 2, 0, 0), seg=28)]
    objs.append(torus(name + "rim", (loc[0], y + facing * 0.018, loc[2]), r * 0.97, r * 0.09, STEEL, rot=(pi / 2, 0, 0)))
    for i in range(spokes):
        a = 2 * pi * i / spokes + pi / 2
        objs.append(box(f"{name}sp{i}", (loc[0] + cos(a) * r * 0.5, y + facing * 0.03, loc[2] + sin(a) * r * 0.5),
                        (r * 0.85, 0.02, r * 0.16), CHROME, bevel=0.006, rot=(0, -a, 0)))
    objs.append(sphere(name + "cap", (loc[0], y + facing * 0.03, loc[2]), (r * 0.3, r * 0.18, r * 0.3), GOLD))
    for i in range(spokes):
        a = 2 * pi * i / spokes + pi / 2 + pi / spokes
        objs.append(cyl(f"{name}nut{i}", (loc[0] + cos(a) * r * 0.42, y + facing * 0.035, loc[2] + sin(a) * r * 0.42),
                        r * 0.07, 0.03, GOLD, rot=(pi / 2, 0, 0), seg=6))
    return objs


def tire_ring(name, loc, R, r, material=None, rot=(0, 0, 0), treads=22, scale=(1, 1, 1)):
    """Pneu : tore + pavés de bande de roulement."""
    material = material or TIRE
    t = torus(name, loc, R, r, material, rot=rot)
    t.scale = scale
    objs = [t]
    M = Euler(rot).to_matrix()
    for i in range(treads):
        a = 2 * pi * i / treads
        p = Vector((cos(a) * (R + r * 0.8) * scale[0], sin(a) * (R + r * 0.8) * scale[1], 0))
        b = box(f"{name}t{i}", Vector(loc) + M @ p, (r * 0.5, r * 0.35, r * 1.5), TIRE_D, bevel=0.01,
                rot=(Euler(rot).to_matrix() @ Euler((0, 0, a)).to_matrix()).to_euler())
        objs.append(b)
    return objs


def boot(bd, side, s, toe_y=-0.33, w=0.14, h=0.13, mat_=None, sole=None, steel=True):
    mat_, sole = mat_ or LEATHER, sole or TIRE
    arm = bd.arm
    f = B_(arm, f"foot.{side}")
    x = f.x
    shoe = sweep(f"boot{side}", [(x, 0.13, 0.10), (x, 0.06, 0.12), (x, -0.06, 0.11), (x, toe_y + 0.08, 0.10), (x, toe_y, 0.085)],
                 [(w * 0.8, h * 0.8), (w, h), (w, h * 0.95), (w * 1.02, h * 0.8), (w * 0.7, h * 0.55)], mat_, ref=(1, 0, 0), n=16)
    bd.add(shoe, f"foot.{side}", f"Boot_{side}")
    sl = box(f"sole{side}", (x, (toe_y + 0.14) / 2, 0.03), (w * 2.15, 0.14 - toe_y + 0.06, 0.06), sole, bevel=0.025)
    bd.add(sl, f"foot.{side}", f"Sole_{side}")
    ribs = [box(f"rib{side}{i}", (x, 0.12 - i * 0.07, 0.004), (w * 2.1, 0.03, 0.03), TIRE_D, bevel=0.008) for i in range(7)]
    bd.add(lib.join(f"ribs{side}", ribs, TIRE_D), f"foot.{side}", f"Tread_{side}")
    if steel:
        bd.add(ell(f"toecap{side}", (x, toe_y + 0.05, 0.085), (w * 0.85, 0.09, 0.07), STEEL), f"toes.{side}", f"SteelToe_{side}")
    laces = [box(f"lace{side}{i}", (x, -0.02 - i * 0.05, 0.22 - i * 0.025), (w * 1.1, 0.012, 0.018), CREAM, bevel=0.005,
                 rot=(radians(-25), 0, radians(10 * (1 if i % 2 else -1)))) for i in range(4)]
    bd.add(lib.join(f"laces{side}", laces, CREAM), f"foot.{side}", f"Laces_{side}")
    cuff = limb(f"bootcuff{side}", (x, 0.02, 0.17), (x, 0.02, 0.30), [(w * 0.95, w * 0.9)] * 3, mat_, ref=(1, 0, 0))
    bd.add(cuff, f"lowerleg.{side}", f"BootCuff_{side}")


def fist(bd, side, s, size=0.14, glove=None):
    """Poing énorme : paume, 4 jointures, pouce, bande de strap."""
    arm = bd.arm
    h0, h1 = B_(arm, f"hand.{side}"), T_(arm, f"hand.{side}")
    c = h0.lerp(h1, 0.55)
    m = glove or SKIN
    palm = ell(f"palm{side}", c, (size * 1.05, size * 0.95, size * 0.92), m)
    kn = [ell(f"kn{side}{i}", (c.x + s * size * 0.75, c.y - size * 0.55 + i * size * 0.37, c.z + size * 0.25), (size * 0.32,) * 3, m)
          for i in range(4)]
    th = ell(f"th{side}", (c.x - s * size * 0.05, c.y - size * 0.85, c.z - size * 0.15), (size * 0.38, size * 0.3, size * 0.3), m)
    bd.add(lib.join(f"fist{side}", [palm, th] + kn, m), f"hand.{side}", f"Fist_{side}")


def tape(bd, side, s, r=0.12, n=3):
    arm = bd.arm
    w0, w1 = B_(arm, f"wrist.{side}"), T_(arm, f"wrist.{side}")
    objs = []
    for i in range(n):
        p = w0.lerp(w1, (i + 0.5) / n)
        objs.append(cyl(f"tape{side}{i}", p, r * (1.02 + 0.03 * (i % 2)), (w1 - w0).length / n * 0.95, WHITE, rot=(0, pi / 2, 0), seg=14))
    bd.add(lib.join(f"tape{side}", objs, WHITE), f"wrist.{side}", f"Tape_{side}")
    smear = ell(f"smear{side}", (w0.x + s * 0.03, w0.y - r * 0.95, w0.z + 0.02), (0.035, 0.012, 0.025), GREASE)
    bd.add(smear, f"wrist.{side}", f"Grease_{side}")


def eyes(bd, c, dx, y, z, brow_mat, angry=18, size=0.042, grp="face"):
    """Yeux plissés sous des sourcils lourds (en colère = sourcils en V)."""
    objs_w, objs_p, objs_b = [], [], []
    for s in (1, -1):
        objs_w.append(ell(f"ew{s}", (c.x + dx * s, y, z), (size, size * 0.6, size * 0.8), WHITE))
        objs_p.append(ell(f"ep{s}", (c.x + dx * s * 0.92, y - size * 0.5, z - size * 0.05), (size * 0.48, size * 0.3, size * 0.55), INK))
        objs_b.append(box(f"eb{s}", (c.x + dx * s * 1.05, y - 0.01, z + size * 1.25), (size * 2.9, size * 1.1, size * 0.95), brow_mat,
                          bevel=0.012, rot=(0, radians(angry * s), 0)))
    bd.add(lib.join("eyesw", objs_w, WHITE), "head", "EyeWhites", grp)
    bd.add(lib.join("eyesp", objs_p, INK), "head", "Pupils", grp)
    bd.add(lib.join("brows", objs_b, brow_mat), "head", "Brows", "body")


def handlebar(name, c, y, z, span, curl, thick, material):
    objs = []
    for s in (1, -1):
        pts = [(c.x, y, z), (c.x + s * span * 0.3, y + 0.005, z - 0.012), (c.x + s * span * 0.6, y + 0.025, z - 0.015),
               (c.x + s * span * 0.85, y + 0.055, z + curl * 0.2), (c.x + s * span, y + 0.075, z + curl * 0.65),
               (c.x + s * span * 0.95, y + 0.08, z + curl), (c.x + s * span * 0.82, y + 0.075, z + curl * 1.05)]
        rr = [thick, thick * 1.1, thick * 0.95, thick * 0.75, thick * 0.55, thick * 0.4, thick * 0.25]
        objs.append(sweep(f"{name}{s}", pts, [(r, r * 0.85) for r in rr], material, n=12, ref=(0, 0, 1)))
    return lib.join(name, objs, material)


def tornado_quiff(name, base, height, r0, r1, turns, tube0, tube1, lean):
    """Banane en ENTONNOIR de tornade : étroite à la racine, large en haut, penchée vers l'avant."""
    pts, rads = [], []
    N = 72
    for i in range(N + 1):
        t = i / N
        a = 2 * pi * turns * t + pi / 2
        r = r0 + (r1 - r0) * t ** 0.9
        pts.append((base[0] + r * cos(a), base[1] + r * sin(a) * 0.9 + lean * t ** 1.3, base[2] + height * t))
        tb = tube0 + (tube1 - tube0) * t
        rads.append((tb, tb * 0.8))
    return pts, rads


def quiff_objs(name, base, material, height=0.30, r0=0.05, r1=0.21, turns=2.6, lean=-0.24):
    pts, rads = tornado_quiff(name, base, height, r0, r1, turns, 0.07, 0.055, lean)
    spiral = sweep(name + "sp", pts, rads, material, n=12, ref=(0, 0, 1))
    # cœur plein de l'entonnoir (sinon on voit à travers la spirale)
    core = []
    for i in range(7):
        t = i / 6
        core.append(((base[0], base[1] + lean * t ** 1.3, base[2] + height * t * 0.97), (r0 + (r1 - r0) * t ** 0.9) * 0.92))
    corem = sweep(name + "core", [c[0] for c in core], [(c[1], c[1] * 0.9) for c in core], SILVER_D, n=16, ref=(1, 0, 0))
    return [spiral, corem]


def pompadour(name):
    """Banane argent qui monte de la nuque et s'enroule vers l'avant en spirale : la tornade de Bill."""
    pts = [(0, 0.13, 1.72), (0, 0.06, 1.82), (0, -0.04, 1.91), (0, -0.14, 1.965)]
    rads = [(0.17, 0.07), (0.18, 0.075), (0.175, 0.075), (0.165, 0.07)]
    C = Vector((0, -0.245, 1.885))
    K = 22
    for i in range(K + 1):
        t = i / K
        th = 1.85 * pi * t
        r = 0.085 * (1 - 0.8 * t)
        pts.append((0, C.y - r * sin(th), C.z + r * cos(th)))
        rads.append((0.155 * (1 - 0.55 * t), 0.065 * (1 - 0.6 * t)))
    main = sweep(name, pts, rads, SILVER, n=14, ref=(1, 0, 0))
    # sillons du peigne : 3 lignes plus sombres qui suivent la vague
    grooves = []
    for gx in (-0.07, 0.0, 0.07):
        gp = [(gx * (1 - 0.3 * k / 6), q[1] - 0.004, q[2] + rads[k][1] * 0.92) for k, q in enumerate(pts[:7])]
        grooves.append(sweep(f"{name}g{gx}", gp, [(0.012, 0.012)] * len(gp), SILVER_D, n=6, ref=(0, 0, 1), subsurf=0))
    main = [main] + grooves
    # deux mèches latérales qui suivent le mouvement (os quiff.side)
    side = []
    for s_ in (1, -1):
        side.append(sweep(f"{name}s{s_}", [(s_ * 0.13, 0.06, 1.74), (s_ * 0.16, -0.04, 1.83), (s_ * 0.15, -0.14, 1.88), (s_ * 0.12, -0.21, 1.86)],
                          [(0.035, 0.05), (0.04, 0.06), (0.035, 0.05), (0.015, 0.02)], SILVER_D, n=10, ref=(0, 0, 1)))
    return main + side


# ------------------------------------------------------------------ objets de la salle (Airplane Spin)
def folding_chair(name, loc, rot, s=1.0):
    objs = [box(name + "seat", (0, 0, 0.45 * s), (0.42 * s, 0.40 * s, 0.05 * s), TAN, bevel=0.015),
            box(name + "back", (0, 0.22 * s, 0.78 * s), (0.42 * s, 0.05 * s, 0.22 * s), TAN, bevel=0.015)]
    for x in (-0.18, 0.18):
        objs.append(cyl(name + f"l{x}", (x * s, 0.0, 0.42 * s), 0.018 * s, 0.9 * s, STEEL, rot=(radians(18), 0, 0), seg=8))
        objs.append(cyl(name + f"m{x}", (x * s, 0.06 * s, 0.42 * s), 0.018 * s, 0.9 * s, STEEL, rot=(radians(-22), 0, 0), seg=8))
    return group(name, objs, loc, rot)


def can(name, loc, rot, s=1.0, m=None):
    m = m or RED
    return group(name, [cyl(name + "b", (0, 0, 0), 0.06 * s, 0.2 * s, m, seg=14),
                        cyl(name + "t", (0, 0, 0.105 * s), 0.055 * s, 0.015 * s, STEEL, seg=14),
                        cyl(name + "band", (0, 0, 0.0), 0.062 * s, 0.06 * s, CREAM, seg=14)], loc, rot)


def traffic_cone(name, loc, rot, s=1.0):
    return group(name, [cone(name + "c", (0, 0, 0.3 * s), 0.17 * s, 0.03 * s, 0.6 * s, ORANGE),
                        cyl(name + "w", (0, 0, 0.33 * s), 0.11 * s, 0.08 * s, WHITE),
                        box(name + "b", (0, 0, 0.02 * s), (0.42 * s, 0.42 * s, 0.04 * s), ORANGE, bevel=0.02)], loc, rot)


def basketball(name, loc, s=1.0):
    return group(name, [sphere(name + "s", (0, 0, 0), 0.16 * s, ORANGE),
                        torus(name + "t1", (0, 0, 0), 0.162 * s, 0.01 * s, INK),
                        torus(name + "t2", (0, 0, 0), 0.162 * s, 0.01 * s, INK, rot=(pi / 2, 0, 0))], loc)


# ================================================================== DIRECTION A · THE TIRE (cercle)
def build_A(arm):
    edit_rig(arm, 0.50, 1.10, 1.12, 0.25)
    bd = Builder(arm, "A")
    # tonneau : bas du corps en collant rouge, tout le torse rond
    bd.add(column("pelvis", [(0.30, 0.10, 0.10, 0), (0.36, 0.40, 0.34, 0), (0.50, 0.56, 0.46, -0.02), (0.68, 0.62, 0.50, -0.04)], RED), "hips", "Pelvis")
    bd.add(column("belly", [(0.60, 0.62, 0.50, -0.04), (0.80, 0.66, 0.54, -0.06), (1.00, 0.64, 0.52, -0.05)], TIRE), "spine", "Belly")
    bd.add(column("chest", [(0.95, 0.64, 0.52, -0.05), (1.12, 0.60, 0.48, -0.04), (1.28, 0.48, 0.40, -0.02), (1.40, 0.28, 0.26, 0), (1.45, 0.08, 0.08, 0)], TIRE), "chest", "Chest")
    # bretelles du maillot-pneu et col
    bd.add(column("neckskin", [(1.30, 0.30, 0.26, 0), (1.42, 0.26, 0.24, 0), (1.50, 0.12, 0.12, 0)], SKIN), "chest", "Neck")
    for s in (1, -1):
        bd.add(sweep(f"strap{s}", [(s * 0.22, -0.40, 1.15), (s * 0.30, -0.22, 1.38), (s * 0.32, 0.0, 1.42), (s * 0.30, 0.22, 1.38), (s * 0.22, 0.40, 1.15)],
                     [(0.06, 0.03)] * 5, RED, ref=(0, 0, 1)), "chest", f"Strap{s}")
    # la ceinture EST un pneu, enjoliveur devant
    bd.add_list(tire_ring("belt", (0, -0.03, 0.66), 0.62, 0.11, scale=(1, 0.82, 1)), "hips", "BeltTire")
    bd.add_list(hubcap("hub", (0, -0.56, 0.66), 0.20), "hips", "Hubcap")
    bd.add(text_mesh("bill", "BILL", (0, -0.535, 1.02), 0.12, CREAM), "spine", "NamePatch")
    bd.add(text_mesh("tl", "TIRE & LUBE", (0, 0.53, 0.95), 0.11, CREAM, rot=(pi / 2, 0, pi)), "spine", "BackPrint")
    # bras courts et épais
    for s, side in ((1, "l"), (-1, "r")):
        u0, u1 = B_(arm, f"upperarm.{side}"), T_(arm, f"upperarm.{side}")
        bd.add(ell(f"delt{side}", u0 + Vector((s * 0.05, 0, 0.04)), (0.24, 0.24, 0.22), SKIN), f"upperarm.{side}", f"Delt_{side}")
        bd.add(limb(f"ua{side}", u0, u1, [(0.18, 0.17), (0.19, 0.18), (0.16, 0.15)], SKIN), f"upperarm.{side}", f"UpperArm_{side}")
        l0, l1 = B_(arm, f"lowerarm.{side}"), T_(arm, f"lowerarm.{side}")
        bd.add(limb(f"fa{side}", l0, l1, [(0.14, 0.13), (0.17, 0.16), (0.12, 0.11)], SKIN), f"lowerarm.{side}", f"Forearm_{side}")
        tape(bd, side, s, 0.115)
        fist(bd, side, s, 0.15)
    # jambes en collant rouge, genouillères-pneus
    for s, side in ((1, "l"), (-1, "r")):
        g0, g1 = B_(arm, f"upperleg.{side}"), T_(arm, f"upperleg.{side}")
        bd.add(limb("th" + side, g0 + Vector((0, 0, 0.06)), g1, [(0.19, 0.19), (0.17, 0.17), (0.14, 0.14)], RED, ref=(1, 0, 0)), f"upperleg.{side}", f"Thigh_{side}")
        k0, k1 = B_(arm, f"lowerleg.{side}"), T_(arm, f"lowerleg.{side}")
        bd.add(limb("sh" + side, k0, k1, [(0.13, 0.13), (0.14, 0.14), (0.12, 0.12)], RED, ref=(1, 0, 0)), f"lowerleg.{side}", f"Shin_{side}")
        bd.add_list(tire_ring(f"kp{side}", (k0.x, -0.13, k0.z + 0.01), 0.075, 0.04, rot=(pi / 2, 0, 0), treads=10), f"lowerleg.{side}", f"KneeTire_{side}")
        boot(bd, side, s, w=0.15)
    # tête : crâne chauve, moustache de morse, sourcils argent
    hc = Vector((0, -0.03, 1.60))
    bd.add(ell("skull", hc, (0.20, 0.21, 0.22), SKIN), "head", "Skull")
    bd.add(ell("jaw", (0, -0.07, 1.50), (0.21, 0.17, 0.13), SKIN), "head", "Jaw")
    bd.add(ell("nose", (0, -0.25, 1.57), (0.065, 0.06, 0.06), SKIN_R), "head", "Nose")
    for s in (1, -1):
        bd.add(ell(f"ear{s}", (s * 0.20, 0, 1.58), (0.05, 0.07, 0.07), SKIN_R), "head", f"Ear{s}")
    eyes(bd, hc, 0.08, -0.205, 1.64, SILVER)
    walrus = [ell(f"wal{i}", (s * (0.03 + 0.05 * i), -0.235 + 0.015 * i, 1.50 - 0.025 * i), (0.06, 0.04, 0.06 - 0.008 * i), SILVER)
              for i in range(4) for s in (1, -1)]
    bd.add(lib.join("walrus", walrus, SILVER), "head", "Moustache")
    bd.add(ell("mouth", (0, -0.225, 1.445), (0.07, 0.02, 0.02), INK), "head", "Mouth", "face")
    return bd


# ================================================================== DIRECTION B · THE TORNADO (triangle inversé)
def build_B(arm, full=False):
    edit_rig(arm, 0.50, 1.19, 1.38, 0.19)
    bd = Builder(arm, "B")
    bd.head_dz = 0.10
    bd.head_k = 1.3
    # bassin + bleu de travail (le haut est noué à la taille)
    bd.add(column("pelvis", [(0.34, 0.08, 0.08, 0.01), (0.38, 0.25, 0.21, 0.01), (0.52, 0.29, 0.24, 0), (0.70, 0.33, 0.26, -0.01)], JEAN), "hips", "Pelvis")
    # ventre / taille (maillot rouge)
    bd.add(column("waist", [(0.62, 0.34, 0.26, -0.01), (0.78, 0.37, 0.28, -0.03), (0.98, 0.44, 0.32, -0.05)], SING), "spine", "Waist")
    # torse : la masse du personnage
    bd.add(column("chest", [(0.92, 0.42, 0.31, -0.05), (1.06, 0.54, 0.36, -0.07), (1.19, 0.60, 0.37, -0.06), (1.29, 0.57, 0.34, -0.03),
                            (1.38, 0.44, 0.28, 0.0), (1.45, 0.20, 0.16, 0.02), (1.47, 0.06, 0.06, 0.02)], SKIN_L, n=28), "chest", "Torso")
    # maillot rouge : bas du torse + bretelles
    bd.add(column("singlet", [(0.90, 0.445, 0.33, -0.05), (1.04, 0.555, 0.375, -0.07), (1.14, 0.595, 0.385, -0.065), (1.22, 0.585, 0.37, -0.05), (1.25, 0.50, 0.33, -0.04)], SING, n=28), "chest", "SingletTop")
    bd.add(column("band", [(1.02, 0.572, 0.392, -0.07), (1.09, 0.604, 0.405, -0.068)], MUST, n=28, subsurf=1), "chest", "ChestBand")
    for s in (1, -1):
        bd.add(sweep(f"strap{s}", [(s * 0.20, -0.37, 1.10), (s * 0.27, -0.30, 1.30), (s * 0.30, -0.06, 1.42), (s * 0.30, 0.18, 1.36), (s * 0.22, 0.33, 1.12)],
                     [(0.07, 0.025)] * 5, SING, ref=(0, 0, 1)), "chest", f"Strap{s}", "phase1" if s < 0 else "body")
        # pectoraux et trapèzes
        bd.add(ell(f"pec{s}", (s * 0.21, -0.31, 1.15), (0.24, 0.12, 0.15), SING), "chest", f"Pec{s}")
        bd.add(ell(f"trap{s}", (s * 0.22, 0.04, 1.38), (0.24, 0.17, 0.12), SKIN_L, rot=(0, radians(-28 * s), 0)), "chest", f"Trap{s}")
    # encolure en U (le maillot de catch se lit tout de suite)
    bd.add(ell("scoop", (0, -0.335, 1.275), (0.22, 0.11, 0.115), SKIN_L), "chest", "Scoop")
    bd.add(cyl("patch", (0.24, -0.43, 1.12), 0.075, 0.02, CREAM, rot=(pi / 2 - 0.25, 0, 0), seg=20), "chest", "NamePatchBg")
    bd.add(text_mesh("billp", "BILL", (0.24, -0.445, 1.12), 0.045, RED_D, rot=(pi / 2 - 0.25, 0, 0)), "chest", "NamePatchTxt")
    # phase 2 : la bretelle droite a lâché et pend devant
    bd.add(sweep("strapsnap", [(-0.20, -0.37, 1.20), (-0.26, -0.43, 1.05), (-0.30, -0.44, 0.92)], [(0.07, 0.025), (0.065, 0.025), (0.06, 0.022)], SING, ref=(1, 0, 0)),
           "chest", "StrapSnapped", "phase2")
    # ceinture de champion : cuir doré, plaques latérales, enjoliveur au centre
    belt = column("belt", [(0.68, 0.385, 0.30, -0.015), (0.84, 0.40, 0.31, -0.02)], LEATHER, n=28, subsurf=0)
    bd.add(belt, "hips", "Belt")
    plates = []
    for s in (1, -1):
        plates.append(box(f"plate{s}", (s * 0.30, -0.22, 0.76), (0.16, 0.05, 0.11), GOLD, bevel=0.02, rot=(0, 0, radians(38 * s))))
        for k in range(3):
            plates.append(cyl(f"stud{s}{k}", (s * (0.34 + 0.0 * k), 0.06 * k - 0.12, 0.725), 0.018, 0.02, GOLD,
                              rot=(0, pi / 2, 0), seg=6))
    bd.add(lib.join("plates", plates, GOLD), "hips", "BeltPlates")
    bd.add_list(hubcap("hub", (0, -0.345, 0.76), 0.215), "hips", "Hubcap", "hubcap")
    bd.add(text_mesh("y96", "'96", (0, -0.415, 0.69), 0.06, RED_D), "hips", "BeltYear", "hubcap")
    # manches du bleu nouées devant (os de tissu en vrai : sleeve_knot)
    knot = [ell("knot", (-0.20, 0.27, 0.63), (0.10, 0.08, 0.08), JEAN)]
    for j, dx in enumerate((-0.05, 0.05)):
        knot.append(sweep(f"slv{j}", [(-0.20 + dx, 0.28, 0.61), (-0.20 + dx * 2.2, 0.32, 0.50), (-0.20 + dx * 3.2, 0.33, 0.40), (-0.20 + dx * 3.6, 0.32, 0.33)],
                          [(0.06, 0.03), (0.065, 0.03), (0.06, 0.03), (0.05, 0.025)], JEAN, ref=(1, 0, 0)))
    # le reste du bleu de travail fait le tour de la taille
    knot.append(column("wrap", [(0.585, 0.355, 0.275, -0.01), (0.66, 0.37, 0.285, -0.015)], JEAN_D, n=28))
    bd.add_list(knot, "hips", "SleeveKnot", "cloth")
    # chiffon d'atelier dans la poche arrière + trousseau
    rag = sweep("rag", [(0.24, 0.27, 0.56), (0.25, 0.30, 0.46), (0.245, 0.29, 0.38)], [(0.07, 0.012), (0.075, 0.012), (0.07, 0.012)], RED_D, ref=(1, 0, 0))
    bd.add(rag, "hips", "Rag", "cloth")
    keys = [torus("kr", (-0.38, -0.05, 0.62), 0.04, 0.008, STEEL, rot=(0, pi / 2, 0))] + \
           [box(f"key{i}", (-0.39, -0.05 + 0.025 * (i - 1), 0.55), (0.012, 0.022, 0.07), GOLD if i == 1 else STEEL, bevel=0.004, rot=(radians(12 * (i - 1)), 0, 0)) for i in range(3)]
    bd.add_list(keys, "hips", "Keys", "cloth")
    # démonte-pneu en croix glissé dans la ceinture, côté gauche
    wr = [cyl("lw1", (0.36, -0.20, 0.70), 0.022, 0.42, STEEL, rot=(0, radians(25), 0), seg=8),
          cyl("lw2", (0.36, -0.20, 0.70), 0.022, 0.42, STEEL, rot=(0, radians(-65), 0), seg=8)]
    bd.add_list(wr, "hips", "LugWrench")
    # dos : « MILLBROOK TIRE & LUBE » + pneu dessiné
    bd.add(text_mesh("back1", "CHAMP", (0, 0.40, 1.08), 0.16, MUST, rot=(pi / 2, 0, pi), extrude=0.02), "chest", "BackPrint")
    bd.add(text_mesh("back2", "'96", (0, 0.36, 0.90), 0.14, MUST, rot=(pi / 2, 0, pi), extrude=0.02), "spine", "BackPrint2")
    # bras : deltoïdes énormes, avant-bras Popeye
    for s, side in ((1, "l"), (-1, "r")):
        u0, u1 = B_(arm, f"upperarm.{side}"), T_(arm, f"upperarm.{side}")
        bd.add(ell(f"delt{side}", u0 + Vector((s * 0.08, 0, 0.03)), (0.23, 0.23, 0.22), SKIN_L), f"upperarm.{side}", f"Delt_{side}")
        bd.add(limb(f"ua{side}", u0 + Vector((s * 0.05, 0, 0)), u1, [(0.17, 0.16), (0.18, 0.17), (0.15, 0.14), (0.12, 0.12)], SKIN_L), f"upperarm.{side}", f"UpperArm_{side}")
        bd.add(ell(f"bi{side}", u0.lerp(u1, 0.55) + Vector((0, -0.07, 0.04)), (0.13, 0.1, 0.11), SKIN_L), f"upperarm.{side}", f"Bicep_{side}")
        l0, l1 = B_(arm, f"lowerarm.{side}"), T_(arm, f"lowerarm.{side}")
        bd.add(limb(f"fa{side}", l0, l1, [(0.12, 0.11), (0.17, 0.15), (0.19, 0.17), (0.15, 0.14), (0.115, 0.11)], SKIN_L), f"lowerarm.{side}", f"Forearm_{side}")
        tape(bd, side, s, 0.12)
        fist(bd, side, s, 0.155)
    # jambes : bleu de travail large, genouillères, bottes de sécurité
    for s, side in ((1, "l"), (-1, "r")):
        g0, g1 = B_(arm, f"upperleg.{side}"), T_(arm, f"upperleg.{side}")
        bd.add(limb("th" + side, g0 + Vector((0, 0, 0.08)), g1, [(0.18, 0.17), (0.17, 0.16), (0.15, 0.15)], JEAN, ref=(1, 0, 0)), f"upperleg.{side}", f"Thigh_{side}")
        k0, k1 = B_(arm, f"lowerleg.{side}"), T_(arm, f"lowerleg.{side}")
        bd.add(limb("sh" + side, k0 + Vector((0, 0, 0.03)), k1 + Vector((0, 0, -0.02)), [(0.14, 0.14), (0.15, 0.15), (0.16, 0.16)], JEAN, ref=(1, 0, 0)), f"lowerleg.{side}", f"Shin_{side}")
        bd.add_list(tire_ring(f"kp{side}", (k0.x, -0.16, k0.z + 0.01), 0.11, 0.06, rot=(pi / 2, 0, 0), treads=10), f"lowerleg.{side}", f"KneeTire_{side}")
        bd.add(box(f"patch{side}", (k0.x + s * 0.1, -0.06, k0.z + 0.14), (0.02, 0.09, 0.08), GREASE, bevel=0.01), f"upperleg.{side}", f"Patch_{side}")
        boot(bd, side, s, w=0.15)
    # -------- tête (petite par rapport au corps : il paraît adulte et immense)
    hc = Vector((0, -0.02, 1.62))
    bd.add(ell("skull", hc, (0.185, 0.19, 0.20), SKIN_L), "head", "Skull")
    bd.add(ell("jaw", (0, -0.06, 1.50), (0.215, 0.18, 0.13), SKIN_L), "head", "Jaw")
    bd.add(ell("chin", (0, -0.17, 1.46), (0.10, 0.07, 0.07), SKIN_L), "head", "Chin")
    bd.add(ell("nose", (0, -0.225, 1.585), (0.065, 0.06, 0.058), SKIN_R), "head", "Nose")
    for s in (1, -1):
        bd.add(ell(f"ear{s}", (s * 0.175, 0.0, 1.60), (0.04, 0.06, 0.065), SKIN_R), "head", f"Ear{s}")
        bd.add(box(f"sb{s}", (s * 0.165, -0.05, 1.58), (0.03, 0.07, 0.11), SILVER, bevel=0.012), "head", f"Sideburn{s}")
    eyes(bd, hc, 0.075, -0.18, 1.65, SILVER, angry=20, size=0.045)
    bd.add(handlebar("stache", hc, -0.225, 1.525, 0.24, 0.12, 0.042, SILVER), "head", "Moustache")
    # bouche : sourire de champion (dents) · rugissement (phase 2) · K.O. (étourdi)
    bd.add_list([ell("gm", (0, -0.195, 1.475), (0.08, 0.03, 0.03), INK),
                     box("gt", (0, -0.212, 1.482), (0.12, 0.02, 0.025), WHITE, bevel=0.008)], "head", "MouthGrin", "face_grin")
    bd.add_list([ell("rm", (0, -0.19, 1.455), (0.085, 0.04, 0.06), INK),
                     box("rt", (0, -0.215, 1.495), (0.12, 0.02, 0.02), WHITE, bevel=0.006)], "head", "MouthRoar", "face_roar")
    bd.add(sweep("wob", [(-0.07 + 0.035 * i, -0.205, 1.47 + 0.012 * (1 if i % 2 else -1)) for i in range(5)], [(0.012, 0.012)] * 5, INK, ref=(0, 0, 1)),
           "head", "MouthDizzy", "face_dizzy")
    # cheveux : arrière et côtés argent + la banane en TORNADE (signature)
    back = ell("hairback", (0, 0.05, 1.66), (0.18, 0.16, 0.16), SILVER)
    bd.add(back, "head", "HairBack")
    bd.add_list(pompadour("quiff"), "head", "Quiff", "quiff")
    # crayon de pression des pneus derrière l'oreille droite
    bd.add(cyl("gauge", (-0.19, -0.02, 1.66), 0.012, 0.13, STEEL, rot=(radians(70), 0, radians(20)), seg=8), "head", "Gauge")
    if full:
        # phase 2 : banane défaite (mèches sauvages), bretelle cassée, corde de ring en lasso dans la main droite
        strands = []
        for i in range(7):
            a = radians(-70 + i * 23)
            strands.append(sweep(f"wild{i}", [(0.0, -0.05, 1.76), (sin(a) * 0.12, -0.05 + cos(a) * 0.02, 1.84), (sin(a) * 0.24, -0.02, 1.80 - 0.02 * (i % 3))],
                                 [(0.05, 0.05), (0.04, 0.04), (0.012, 0.012)], SILVER, ref=(0, 1, 0)))
        bd.add(lib.join("wild", strands, SILVER), "head", "HairWild", "hairwild")
        for i, p in enumerate(((0.24, -0.02, 1.70), (-0.24, -0.02, 1.70), (0.30, 0.0, 1.80), (-0.31, 0.0, 1.81))):
            bd.add(ell(f"steam{i}", p, (0.07, 0.07, 0.09) if i < 2 else (0.05, 0.05, 0.06), WHITE), "head", f"Steam{i}", "steam")
        for s_ in (1, -1):
            bd.add(ell(f"flush{s_}", (s_ * 0.11, -0.16, 1.57), (0.06, 0.03, 0.04), RED), "head", f"Flush{s_}", "steam")
        # étoiles d'étourdissement = écrous dorés qui orbitent
        nuts = [cyl(f"dnut{i}", (cos(2 * pi * i / 6) * 0.30, sin(2 * pi * i / 6) * 0.30, 2.02 + 0.03 * sin(4 * pi * i / 6)), 0.055, 0.035, GOLD, rot=(radians(70), 0, 2 * pi * i / 6), seg=6) for i in range(6)]
        bd.add(lib.join("dizzynuts", nuts, GOLD), "head", "DizzyNuts", "dizzy")
        # spirales dans les yeux (étourdi)
        sp = []
        for s in (1, -1):
            pts = [(s * 0.075 + 0.036 * (1 - t / 20) * cos(t * 0.9), -0.222, 1.65 + 0.03 * (1 - t / 20) * sin(t * 0.9)) for t in range(21)]
            sp.append(sweep(f"sp{s}", pts, [(0.009, 0.009)] * 21, INK, n=6, ref=(0, 1, 0), subsurf=0))
        bd.add(lib.join("spirals", sp, INK), "head", "EyeSpirals", "face_dizzy")
    return bd


# ================================================================== DIRECTION C · THE SHOP (carré)
def build_C(arm):
    edit_rig(arm, 0.44, 1.16, 1.25, 0.23)
    bd = Builder(arm, "C")
    P = 4.0
    bd.add(column("pelvis", [(0.34, 0.12, 0.10, 0), (0.38, 0.38, 0.26, 0), (0.70, 0.42, 0.28, 0)], RED, p=P), "hips", "Pelvis")
    bd.add(column("waist", [(0.62, 0.42, 0.28, 0), (0.98, 0.47, 0.31, -0.02)], RED, p=P), "spine", "Waist")
    bd.add(column("chest", [(0.92, 0.47, 0.31, -0.02), (1.10, 0.55, 0.34, -0.03), (1.30, 0.56, 0.33, -0.02), (1.40, 0.42, 0.26, 0), (1.44, 0.15, 0.12, 0)], RED, p=P, n=28), "chest", "Chest")
    # empiècement crème, maillot de corps blanc dans l'ouverture, fermeture éclair
    bd.add(box("yoke", (0, -0.33, 1.25), (0.95, 0.03, 0.12), CREAM, bevel=0.015), "chest", "Yoke")
    bd.add(box("vee", (0, -0.335, 1.17), (0.14, 0.03, 0.30), WHITE, bevel=0.03), "chest", "Undershirt")
    bd.add(box("zip", (0, -0.33, 0.85), (0.025, 0.03, 0.55), STEEL, bevel=0.005), "spine", "Zip")
    bd.add(box("tag", (0.25, -0.345, 1.10), (0.18, 0.02, 0.09), WHITE, bevel=0.02), "chest", "NameTag")
    bd.add(text_mesh("bill", "BILL", (0.25, -0.36, 1.10), 0.055, RED_D), "chest", "NameText")
    bd.add(text_mesh("back", "TIRE & LUBE", (0, 0.335, 1.12), 0.09, CREAM, rot=(pi / 2, 0, pi)), "chest", "BackPrint")
    bd.add(column("belt", [(0.66, 0.435, 0.295, 0), (0.78, 0.44, 0.30, 0)], LEATHER, p=P, n=28, subsurf=0), "hips", "Belt")
    bd.add_list(hubcap("hub", (0, -0.32, 0.72), 0.15), "hips", "Hubcap")
    for s, side in ((1, "l"), (-1, "r")):
        u0, u1 = B_(arm, f"upperarm.{side}"), T_(arm, f"upperarm.{side}")
        bd.add(limb(f"ua{side}", u0, u1, [(0.18, 0.17), (0.18, 0.17), (0.16, 0.15)], RED, p=P), f"upperarm.{side}", f"Sleeve_{side}")
        bd.add(limb(f"roll{side}", u1 - Vector((s * 0.06, 0, 0)), u1 + Vector((s * 0.02, 0, 0)), [(0.19, 0.18)] * 3, CREAM, p=P), f"upperarm.{side}", f"Roll_{side}")
        l0, l1 = B_(arm, f"lowerarm.{side}"), T_(arm, f"lowerarm.{side}")
        bd.add(limb(f"fa{side}", l0, l1, [(0.13, 0.12), (0.16, 0.15), (0.13, 0.12)], SKIN, p=3), f"lowerarm.{side}", f"Forearm_{side}")
        tape(bd, side, s, 0.11)
        fist(bd, side, s, 0.15)
        g0, g1 = B_(arm, f"upperleg.{side}"), T_(arm, f"upperleg.{side}")
        bd.add(limb("th" + side, g0 + Vector((0, 0, 0.08)), g1, [(0.19, 0.17), (0.18, 0.16), (0.17, 0.16)], RED, ref=(1, 0, 0), p=P), f"upperleg.{side}", f"Thigh_{side}")
        k0, k1 = B_(arm, f"lowerleg.{side}"), T_(arm, f"lowerleg.{side}")
        bd.add(limb("sh" + side, k0, k1, [(0.17, 0.16), (0.18, 0.17), (0.18, 0.17)], RED, ref=(1, 0, 0), p=P), f"lowerleg.{side}", f"Shin_{side}")
        boot(bd, side, s, w=0.16, toe_y=-0.36)
    hc = Vector((0, -0.02, 1.62))
    bd.add(box("head", (0, -0.02, 1.60), (0.34, 0.34, 0.36), SKIN, bevel=0.08), "head", "Skull")
    bd.add(box("jaw", (0, -0.06, 1.48), (0.38, 0.30, 0.14), SKIN, bevel=0.06), "head", "Jaw")
    bd.add(box("flattop", (0, -0.02, 1.84), (0.36, 0.34, 0.16), SILVER, bevel=0.03), "head", "FlatTop")
    bd.add(ell("nose", (0, -0.20, 1.59), (0.055, 0.055, 0.05), SKIN_R), "head", "Nose")
    for s in (1, -1):
        bd.add(ell(f"ear{s}", (s * 0.18, 0.0, 1.60), (0.04, 0.06, 0.065), SKIN_R), "head", f"Ear{s}")
    eyes(bd, hc, 0.075, -0.19, 1.655, SILVER, angry=12)
    bd.add(lib.join("chev", [box(f"ch{s}", (s * 0.07, -0.205, 1.525), (0.15, 0.05, 0.06), SILVER, bevel=0.015, rot=(0, radians(-14 * s), 0)) for s in (1, -1)], SILVER), "head", "Moustache")
    bd.add(box("mouth", (0, -0.195, 1.465), (0.12, 0.02, 0.02), INK, bevel=0.006), "head", "Mouth", "face")
    bd.add(cyl("pen", (-0.18, -0.02, 1.67), 0.012, 0.14, STEEL, rot=(radians(70), 0, radians(20)), seg=8), "head", "Pen")
    return bd


# ================================================================== héros (gabarit KayKit, pour l'échelle)
def load_hero():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=lib._ensure_rig_glb())
    new = [o for o in bpy.data.objects if o not in before]
    harm = [o for o in new if o.type == "ARMATURE"][0]
    harm.name = "HeroRig"
    keep = []
    for o in new:
        if o.type == "MESH":
            low = o.name.lower()
            if any(k in low for k in ("axe", "mug", "shield", "hat", "cape", "ico")):
                o.hide_render = True
                continue
            for m in o.data.materials:
                if m is not None:
                    m["base_hex"] = "#9DB4CF"
            o["hero"] = True
            keep.append(o)
            print("[bill] hero mesh", o.name, round(bbox_h([o]), 3))
    if harm.animation_data:
        harm.animation_data.action = None
    return harm, keep


def bbox_h(objs):
    zs = []
    for o in objs:
        if o.type != "MESH" or o.hide_render:
            continue
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
        for v in e.to_mesh().vertices:
            zs.append((e.matrix_world @ v.co).z)
        e.to_mesh_clear()
    return max(zs) - min(zs) if zs else 0


# ================================================================== poses (rotations d'os, degrés, repère local)
def reset_pose(arm):
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)


def pose(arm, d, hips_loc=None):
    reset_pose(arm)
    for b, e in d.items():
        arm.pose.bones[b].rotation_quaternion = Euler([radians(x) for x in e], "XYZ").to_quaternion()
    if hips_loc:
        arm.pose.bones["hips"].location = hips_loc
    bpy.context.view_layer.update()


RELAX = {"upperarm.l": (-62, -8, 0), "upperarm.r": (-62, 8, 0), "lowerarm.l": (0, 0, -25), "lowerarm.r": (0, 0, 25)}
POSES = {
    # idle de champion : bras le long du corps, poings serrés, menton levé
    "idle": dict(RELAX, **{"hips": (6, 0, 0), "spine": (6, 0, 0), "chest": (4, 0, 0), "head": (-14, 0, 0),
                           "upperleg.l": (-22, 0, -12), "upperleg.r": (-22, 0, 12), "lowerleg.l": (28, 0, 0), "lowerleg.r": (28, 0, 0),
                           "foot.l": (-6, 0, 0), "foot.r": (-6, 0, 0)}),
    # Airplane Spin · anticipation : il s'enroule, bras écartés, genoux fléchis, regard sur le joueur
    "spin_wind": {"hips": (6, -10, 0), "spine": (8, -22, 0), "chest": (4, -20, 0), "head": (-4, 38, 0),
                  "upperarm.l": (12, 25, 0), "upperarm.r": (12, 25, 0), "lowerarm.l": (0, 0, 8), "lowerarm.r": (0, 0, -8),
                  "upperleg.l": (-30, 0, -10), "upperleg.r": (-30, 0, 10), "lowerleg.l": (45, 0, 0), "lowerleg.r": (45, 0, 0),
                  "foot.l": (-15, 0, 0), "foot.r": (-15, 0, 0)},
    # Airplane Spin · en rotation : penché, bras en hélice, une jambe levée
    "spin": {"hips": (0, 30, -8), "spine": (-6, 10, -10), "chest": (-6, 6, -8), "head": (-22, 0, 8),
             "upperarm.l": (25, -6, 0), "upperarm.r": (-25, 6, 0),
             "upperleg.l": (-8, 0, -18), "lowerleg.l": (20, 0, 0), "upperleg.r": (-50, 0, 20), "lowerleg.r": (70, 0, 0)},
    # étourdi 2 s : affaissé, bras ballants, tête qui roule
    "dizzy": {"hips": (10, 0, 8), "spine": (14, 0, -6), "chest": (10, 0, -8), "head": (-6, -10, 14),
              "upperarm.l": (-70, 0, 0), "upperarm.r": (-55, 20, 0), "lowerarm.l": (0, 0, -10), "lowerarm.r": (0, 0, 40),
              "upperleg.l": (-12, 0, -12), "upperleg.r": (-6, 0, 14), "lowerleg.l": (20, 0, 0), "lowerleg.r": (10, 0, 0)},
    # transition · il arrache la corde : penché en arrière, deux mains sur la corde, pied sur le poteau
    "rip": {"hips": (-4, -25, 0), "spine": (-12, -10, 4), "chest": (-10, -10, 4), "head": (-4, 10, 0),
            "upperarm.l": (-25, -70, 0), "upperarm.r": (-10, 95, 0), "lowerarm.l": (0, 0, -25), "lowerarm.r": (0, 0, 25),
            "upperleg.r": (-25, 0, 18), "lowerleg.r": (25, 0, 0), "upperleg.l": (15, 0, -10), "lowerleg.l": (20, 0, 0)},
    # transition · corde arrachée, levée en lasso au-dessus de la tête, rugissement
    "lasso": {"hips": (0, 0, 0), "spine": (-10, -8, 0), "chest": (-12, -8, 4), "head": (-16, 6, 0),
              "upperarm.r": (78, 0, 0), "lowerarm.r": (0, 0, 10), "upperarm.l": (-35, -25, 0), "lowerarm.l": (0, 0, -70),
              "upperleg.l": (-25, 0, -12), "lowerleg.l": (30, 0, 0), "upperleg.r": (10, 0, 12), "lowerleg.r": (10, 0, 0)},
}


# ================================================================== rendu
def set_vis(objs, visible):
    for o in objs:
        o.hide_render = not visible


def vis_dir(bd, extra_hide=()):
    for o in bd.parts:
        g = o.get("grp", "body")
        o.hide_render = g in extra_hide


def render_to(cam, name, w, h):
    toon_new()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    lib.render(os.path.join(OUTR, name + ".png"))


def export_concept():
    """GLB de concept (phase 1) pour la vérif dans le vrai moteur : NON commité, pas le modèle final."""
    lib.reset()
    palette()
    arm = load_rig_new()
    arm.name = "Rig"
    bd = build_B(arm, full=False)
    for o in list(bd.parts):
        if o.get("grp") in {"face_roar", "face_dizzy", "phase2"}:
            bpy.data.objects.remove(o, do_unlink=True)
    lib.bake_palette("bill_concept", os.path.join(lib.HERE, "_cache"))
    n = lib.merge_by_bone_group("Bill")
    h = bbox_h([o for o in bpy.context.scene.objects if o.type == "MESH"])
    s = TARGET_RATIO * 2.1728 / h
    arm.scale = (s,) * 3
    tris = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
    lib.export_glb(os.path.join(lib.REPO, "public", "assets", "bosses", "bill-concept.glb"))
    print(f"[bill] export: {tris} tris, {n} pieces, scale {s:.3f}")


def main():
    if "export" in VIEWS:
        return export_concept()
    lib.reset()
    palette()
    builders = {}
    S = {}
    for d in "ABC":
        if d not in ONLY:
            continue
        arm = load_rig_new()
        arm.name = f"Rig_{d}"
        bd = {"A": build_A, "B": lambda a: build_B(a, full=True), "C": build_C}[d](arm)
        builders[d] = bd
    hero_arm, hero = load_hero()
    hh = bbox_h(hero)
    print("[bill] hero height", hh)
    for d, bd in builders.items():
        hide = {"face_roar", "face_dizzy", "hairwild", "steam", "dizzy", "phase2"}
        vis_dir(bd, hide)
        h = bbox_h([o for o in bd.parts if not o.hide_render])
        S[d] = TARGET_RATIO * hh / h
        bd.arm.scale = (S[d],) * 3
        print(f"[bill] {d}: raw height {h:.3f}, scale {S[d]:.3f}, tris", sum(len(p.vertices) - 2 for o in bd.parts for p in o.data.polygons))
    bpy.context.view_layer.update()
    cam = lib.setup_render(800, 1000)
    sc = bpy.context.scene
    sc.render.line_thickness = 1.0
    sc.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 3.2
    [n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"][0].inputs["Color"].default_value = (0.95, 0.80, 0.62, 1)
    sun = bpy.data.objects["_sun"]
    sun.rotation_euler = (radians(52), 0, radians(-35))
    sun.data.angle = radians(3)
    allparts = [o for bd in builders.values() for o in bd.parts]
    fx = []

    def only(d, show_hero=False):
        for k, bd in builders.items():
            if k == d:
                vis_dir(bd, {"face_roar", "face_dizzy", "hairwild", "steam", "dizzy", "phase2"})
            else:
                set_vis(bd.parts, False)
        set_vis(hero, show_hero)

    H = TARGET_RATIO * hh
    if "turn" in VIEWS:
        for d, bd in builders.items():
            only(d)
            reset_pose(bd.arm)
            bd.arm.location = (0, 0, 0)
            pose(bd.arm, POSES["idle"])
            for az, lab in ((0, "front"), (35, "three4"), (180, "back")):
                lib.aim(cam, (0, 0, H * 0.47), az, 6, H * 2.15)
                render_to(cam, f"{d}_{lab}", 700, 900)
                if lab in ("front", "back"):   # silhouette pure (fond transparent, sans sol) pour le test 60 / 110 px
                    sc.render.film_transparent = True
                    bpy.data.objects["_floor"].hide_render = True
                    render_to(cam, f"{d}_sil_{lab}", 700, 900)
                    sc.render.film_transparent = False
                    bpy.data.objects["_floor"].hide_render = False
    if "lineup" in VIEWS:
        xs = {"hero": 0.0, "A": 3.3, "B": 8.4, "C": 13.4}
        set_vis(hero, True)
        hero_arm.location = (xs["hero"], 0, 0)
        for d, bd in builders.items():
            vis_dir(bd, {"face_roar", "face_dizzy", "hairwild", "steam", "dizzy", "phase2"})
            bd.arm.location = (xs[d] + (0.6 if d == "A" else 0), 0, 0)
            pose(bd.arm, POSES["idle"])
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 18.5
        cam.location = (7.0, -30, H * 0.5)
        cam.rotation_euler = (radians(90), 0, 0)
        render_to(cam, "lineup", 1800, 760)
        cam.data.type = "PERSP"
        for d, bd in builders.items():
            bd.arm.location = (0, 0, 0)
        hero_arm.location = (0, 0, 0)
    if REC in builders and ("poses" in VIEWS or "phone" in VIEWS):
        bd = builders[REC]
        only(REC)
        arm = bd.arm
        objs_fx = []

        def scene_obj(o, m=None):
            for p in [o]:
                p["fx"] = True
            objs_fx.append(o)
            return o

        if "poses" in VIEWS:
            # --- anticipation de l'Airplane Spin : cercle d'alerte au sol, objets qui commencent à glisser
            R = 2.6 * S[REC] / 2.4
            ring = scene_obj(torus("alertRing", (0, 0, 0.02), R, 0.07, ORANGE))
            ring.scale = (1, 1, 0.15)
            arrows = []
            for i in range(3):
                a0 = 2 * pi * i / 3
                pts = [(cos(a0 + t * 0.09) * (R - 0.35 - t * 0.012), sin(a0 + t * 0.09) * (R - 0.35 - t * 0.012), 0.02) for t in range(14)]
                arrows.append(sweep(f"arr{i}", pts, [(0.07 * (1 - t / 16), 0.012) for t in range(14)], ORANGE, n=8, ref=(0, 0, 1), subsurf=0))
            for o in arrows:
                scene_obj(o)
            props = [folding_chair("ch1", (1.9, -1.4, 0), (0, 0, radians(30)), 1.0), folding_chair("ch2", (-2.2, 0.6, 0), (0, 0, radians(-70)), 1.0),
                     can("can1", (1.3, -2.0, 0.1), (0, 0, 0)), can("can2", (-1.0, -2.1, 0.06), (pi / 2, 0, 0.4)),
                     traffic_cone("cone1", (-2.0, -1.2, 0), (0, 0, 0)), basketball("bb", (2.4, 0.4, 0.16))]
            for o in props:
                scene_obj(o)
            # le visage regarde : sourire de champion, banane en tornade
            vis_dir(bd, {"face_roar", "face_dizzy", "hairwild", "steam", "dizzy", "phase2"})
            pose(arm, POSES["spin_wind"], hips_loc=(0, -0.06, 0))
            lib.aim(cam, (0, 0, H * 0.42), 25, 18, H * 2.5)
            render_to(cam, "pose_spin_wind", 1000, 900)
            # --- en rotation : les objets orbitent en spirale, traînées
            for o in props:
                hide_any(o)
            orbit = []
            kinds = [folding_chair, can, traffic_cone, basketball, folding_chair, can, folding_chair, traffic_cone, can]
            for i, mk in enumerate(kinds):
                a = radians([-150, -25, 20, 60, 100, 140, 175, 215, -60][i])
                r = 3.9 - 0.10 * i
                z = [3.4, 3.0, 1.4, 2.2, 3.4, 4.2, 2.6, 1.6, 0.9][i]
                loc = (cos(a) * r, sin(a) * r, z)
                if mk is basketball:
                    o = basketball(f"ob{i}", loc, 1.6)
                elif mk is can:
                    o = can(f"ob{i}", loc, (radians(60 * i), radians(30), 0), 2.2)
                else:
                    o = mk(f"ob{i}", loc, (radians(25 * i), radians(40 + 20 * i), a), 1.3)
                orbit.append(scene_obj(o))
                trail = [(cos(a - t * 0.05) * r, sin(a - t * 0.05) * r, z - 0.04 * t) for t in range(14)]
                orbit.append(scene_obj(sweep(f"tr{i}", trail, [(0.07 * (1 - t / 15), 0.07 * (1 - t / 15)) for t in range(14)], WHITE, n=6, ref=(0, 0, 1), subsurf=0)))
            # arcs de vitesse au niveau des poings
            for j in range(2):
                rr = 2.9 + 0.3 * j
                arc = [(cos(radians(200 + 4 * t + 40 * j)) * rr, sin(radians(200 + 4 * t + 40 * j)) * rr, 2.4 + 0.15 * j) for t in range(22)]
                orbit.append(scene_obj(sweep(f"sp{j}", arc, [(0.05, 0.05)] * 22, WHITE, n=6, ref=(0, 0, 1), subsurf=0)))
            dust = scene_obj(torus("dust", (0, 0, 0.1), R * 0.75, 0.18, CREAM))
            dust.scale = (1, 1, 0.5)
            pose(arm, POSES["spin"], hips_loc=(0, 0.04, 0))
            lib.aim(cam, (0, 0, H * 0.45), 20, 14, H * 2.6)
            render_to(cam, "pose_spin", 1000, 900)
            for o in orbit + [dust, ring] + arrows:
                hide_any(o)
            # --- étourdi 2 s (fenêtre de frappe) : écrous dorés en orbite, yeux en spirale
            vis_dir(bd, {"face_grin", "face_roar", "quiff", "dizzy", "steam", "phase2"})
            for o in bd.parts:
                if o.name.endswith("Pupils"):
                    o.hide_render = True
            pose(arm, POSES["dizzy"], hips_loc=(0, -0.05, 0))
            lib.aim(cam, (0, 0, H * 0.45), 30, 10, H * 2.3)
            render_to(cam, "pose_dizzy", 1000, 900)
            # --- transition de phase : poteau de coin + 3 cordes ; il arrache la corde du haut
            Sx = S[REC] / 2.4
            post_x, post_y = 2.9, -1.9
            far = (-6.0, -1.9)
            post = scene_obj(cyl("post", (post_x, post_y, 1.6 * Sx), 0.13 * Sx, 3.2 * Sx, STEEL))
            pads = [scene_obj(box(f"pad{i}", (post_x, post_y, (0.9 + 0.75 * i) * Sx), (0.34 * Sx, 0.34 * Sx, 0.40 * Sx), BLUE_PAD, bevel=0.06)) for i in range(3)]
            for i in range(2):
                z = (0.9 + 0.75 * i) * Sx
                scene_obj(sweep(f"rope{i}", [(post_x, post_y, z), (far[0], far[1], z)], [(0.05 * Sx, 0.05 * Sx)] * 2, ROPE, n=10, subsurf=0))
            pose(arm, POSES["rip"], hips_loc=(0, -0.02, 0))
            hand_r = arm.matrix_world @ arm.pose.bones["hand.r"].tail
            hand_l = arm.matrix_world @ arm.pose.bones["hand.l"].tail
            ztop = 2.4 * Sx
            first, second = sorted([hand_l, hand_r], key=lambda v: -(v.x))
            top = scene_obj(sweep("ropetop", [(post_x, post_y, ztop), tuple(first), tuple(second), (far[0], far[1], ztop)],
                                  [(0.055 * Sx, 0.055 * Sx)] * 4, ROPE, n=10, subsurf=0))
            # le tendeur saute : boulons et éclats
            bolts = [scene_obj(cyl(f"bolt{i}", (post_x + 0.2 - 0.25 * i, post_y - 0.4 - 0.2 * i, ztop + 0.25 + 0.2 * i), 0.06, 0.18, STEEL, rot=(radians(40 * i), radians(70), 0), seg=6)) for i in range(3)]
            vis_dir(bd, {"face_grin", "face_dizzy", "hairwild", "dizzy", "phase2"})
            lib.aim(cam, (0.6, -0.5, H * 0.45), -28, 10, H * 2.5)
            render_to(cam, "pose_rip", 1000, 900)
            top.hide_render = True
            for b in bolts:
                b.hide_render = True
            # lasso : boucle au-dessus de la tête, corde qui pend de la main
            pose(arm, POSES["lasso"], hips_loc=(0, -0.03, 0))
            hr = arm.matrix_world @ arm.pose.bones["handslot.r"].head
            loop_c = Vector((hr.x, hr.y, hr.z + 0.55 * Sx))
            pts = [tuple(hr)] + [(loop_c.x + cos(a) * 1.5 * Sx, loop_c.y + 1.5 * Sx + sin(a) * 1.5 * Sx, loop_c.z + 0.25 * Sx + 0.55 * Sx * sin(a))
                                 for a in [radians(-90 + 15 * k) for k in range(25)]]
            for j in range(2):
                arc = [(loop_c.x + cos(a) * (1.75 + 0.2 * j) * Sx, loop_c.y + 1.5 * Sx + sin(a) * (1.75 + 0.2 * j) * Sx, loop_c.z + 0.25 * Sx + 0.6 * Sx * sin(a))
                       for a in [radians(150 + 6 * k + 50 * j) for k in range(14)]]
                scene_obj(sweep(f"lsa{j}", arc, [(0.035, 0.035)] * 14, WHITE, n=6, ref=(0, 0, 1), subsurf=0))
            lasso = scene_obj(sweep("lasso", pts, [(0.05 * Sx, 0.05 * Sx)] * len(pts), ROPE, n=10, subsurf=0))
            tail = scene_obj(sweep("ltail", [tuple(hr), (hr.x + 0.4 * Sx, hr.y - 0.5 * Sx, hr.z - 1.0 * Sx), (hr.x + 0.9 * Sx, hr.y - 0.9 * Sx, 0.1)],
                                   [(0.05 * Sx, 0.05 * Sx)] * 3, ROPE, n=10, subsurf=0))
            vis_dir(bd, {"face_grin", "face_dizzy", "quiff", "dizzy", "phase1"})
            lib.aim(cam, (0, 0, H * 0.55), 22, 8, H * 2.7)
            render_to(cam, "pose_lasso", 1000, 900)
            for o in objs_fx:
                hide_any(o)
        if "phone" in VIEWS:
            # vue de jeu : caméra derrière le héros, au-dessus, comme le combat sur téléphone (915×412)
            vis_dir(bd, {"face_roar", "face_dizzy", "hairwild", "steam", "dizzy", "phase2"})
            set_vis(hero, True)
            pose(arm, POSES["idle"])
            arm.location = (0, 3.5, 0)
            arm.rotation_euler = (0, 0, 0)
            hero_arm.location = (0.4, -3.0, 0)
            hero_arm.rotation_euler = (0, 0, pi)
            fl = bpy.data.objects["_floor"]
            fl.data.materials[0].node_tree.nodes  # (sol toon déjà)
            ringf = scene_obj(box("canvas", (0, 0.5, 0.0), (16, 16, 0.02), CREAM, bevel=0.0))
            for i in range(3):
                z = 0.9 + 0.75 * i
                for (a, b) in (((-8, 8.5), (8, 8.5)), ((-8, -7.5), (-8, 8.5)), ((8, -7.5), (8, 8.5))):
                    scene_obj(sweep(f"pr{i}{a}", [(a[0], a[1], z), (b[0], b[1], z)], [(0.05, 0.05)] * 2, ROPE, n=8, subsurf=0))
            for (x, y) in ((-8, 8.5), (8, 8.5)):
                scene_obj(cyl(f"cp{x}", (x, y, 1.6), 0.12, 3.2, STEEL))
            cam.data.lens = 28
            cam.location = (0.4 + 0.0, -3.0 - 6.2, 4.6)
            d = Vector((0, 3.5, 1.4)) - cam.location
            cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            render_to(cam, "phone_raw", 1830, 824)
    print("[bill] done ->", OUTR)


main()
