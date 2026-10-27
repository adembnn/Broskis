"""Captain Keelhaul : concepts 3D (fiche #16, chapitre 2, piscine municipale vidée).

Blocages 3D de 3 directions (A Figurehead, B Curtain Call, C Shipshape) + gabarit héros KayKit, posables par un
mini-squelette d'empties qui reprend les noms du Rig_Medium (hips, chest, head, upperarm.l…). Concept seulement :
le modèle final se reconstruit sur le vrai squelette (voir reports/bosses/design/keelhaul/dossier.md).

    blender --background --python tools/bosses/concept_keelhaul.py -- sheet     # A/B/C : vues, silhouettes, alignement, téléphone
    blender --background --python tools/bosses/concept_keelhaul.py -- poses     # direction C : poses clés + gros plans

Les PNG bruts vont dans reports/bosses/design/keelhaul/_rendus/ (assemblés en planches par planche_keelhaul.py).
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # lecture seule : primitives + chemin du rig KayKit

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "sheet"
OUT = os.path.join(lib.REPO, "reports", "bosses", "design", "keelhaul", "_rendus")
os.makedirs(OUT, exist_ok=True)
R = math.radians


# ============================================================ matériaux toon (aperçu)
def _sock(node, ident):
    for s in node.inputs:
        if s.identifier == ident:
            return s
    raise KeyError(ident)


def _lin(h):
    return (*lib.hex_to_lin(h), 1.0)


def toon(name, hexv, kind="solid", hex2=None, scale=4.0, emit=0.0):
    """Toon 3 tons chaud + liseré. kind : solid, checker, stripes, worn (papier mâché : journal sous la peinture),
    planks, news (journal plein), emit."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    for n in list(N):
        N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    L.new(em.outputs["Emission"], out.inputs["Surface"])
    if kind == "emit":
        em.inputs["Color"].default_value = _lin(hexv)
        em.inputs["Strength"].default_value = 1.0 + emit
        return m
    tc = N.new("ShaderNodeTexCoord")
    base = None
    if kind == "checker":
        ck = N.new("ShaderNodeTexChecker")
        ck.inputs["Color1"].default_value = _lin(hexv)
        ck.inputs["Color2"].default_value = _lin(hex2)
        ck.inputs["Scale"].default_value = scale
        L.new(tc.outputs["Object"], ck.inputs["Vector"])
        base = ck.outputs["Color"]
    elif kind in ("stripes", "planks"):
        wv = N.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = scale
        wv.inputs["Distortion"].default_value = 0.0
        L.new(tc.outputs["Object"], wv.inputs["Vector"])
        rp = N.new("ShaderNodeValToRGB")
        rp.color_ramp.interpolation = "CONSTANT"
        rp.color_ramp.elements[0].color = _lin(hexv)
        rp.color_ramp.elements[1].position = 0.5 if kind == "stripes" else 0.86
        rp.color_ramp.elements[1].color = _lin(hex2)
        L.new(wv.outputs["Fac"], rp.inputs["Fac"])
        base = rp.outputs["Color"]
    elif kind in ("worn", "news"):
        # journal : fond crème + lignes de texte grises (bandes fines)
        wv = N.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = 60.0
        wv.inputs["Distortion"].default_value = 1.5
        L.new(tc.outputs["Object"], wv.inputs["Vector"])
        rpn = N.new("ShaderNodeValToRGB")
        rpn.color_ramp.interpolation = "CONSTANT"
        rpn.color_ramp.elements[0].color = _lin("#E9E1CC")
        rpn.color_ramp.elements[1].position = 0.78
        rpn.color_ramp.elements[1].color = _lin("#A9A291")
        L.new(wv.outputs["Fac"], rpn.inputs["Fac"])
        news = rpn.outputs["Color"]
        if kind == "news":
            base = news
        else:
            nz = N.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = scale
            nz.inputs["Detail"].default_value = 3.0
            L.new(tc.outputs["Object"], nz.inputs["Vector"])
            th = N.new("ShaderNodeValToRGB")
            th.color_ramp.interpolation = "CONSTANT"
            th.color_ramp.elements[0].color = (0, 0, 0, 1)
            th.color_ramp.elements[1].position = 0.66
            th.color_ramp.elements[1].color = (1, 1, 1, 1)
            L.new(nz.outputs["Fac"], th.inputs["Fac"])
            mx = N.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            L.new(th.outputs["Color"], _sock(mx, "Factor_Float"))
            _sock(mx, "A_Color").default_value = _lin(hexv)
            L.new(news, _sock(mx, "B_Color"))
            base = mx.outputs[2]
    diff = N.new("ShaderNodeBsdfDiffuse")
    s2r = N.new("ShaderNodeShaderToRGB")
    L.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    ramp = N.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].color = (0.66, 0.50, 0.60, 1)       # ombre : violet chaud (pas de noir : le grade du jeu l'écrase)
    e = cr.elements.new(0.22)
    e.color = (0.88, 0.76, 0.76, 1)
    cr.elements[2 if len(cr.elements) > 2 else 1].position = 0.55
    cr.elements[-1].color = (1.0, 0.97, 0.92, 1)
    L.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    mul = N.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    _sock(mul, "Factor_Float").default_value = 1.0
    L.new(ramp.outputs["Color"], _sock(mul, "A_Color"))
    if base is None:
        _sock(mul, "B_Color").default_value = _lin(hexv)
    else:
        L.new(base, _sock(mul, "B_Color"))
    # liseré chaud (rim) : le perso se détache du décor
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    rr = N.new("ShaderNodeValToRGB")
    rr.color_ramp.interpolation = "CONSTANT"
    rr.color_ramp.elements[0].color = (0, 0, 0, 1)
    rr.color_ramp.elements[1].position = 0.82
    rr.color_ramp.elements[1].color = (0.20, 0.13, 0.08, 1)
    L.new(lw.outputs["Facing"], rr.inputs["Fac"])
    add = N.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    _sock(add, "Factor_Float").default_value = 1.0
    L.new(mul.outputs[2], _sock(add, "A_Color"))
    L.new(rr.outputs["Color"], _sock(add, "B_Color"))
    L.new(add.outputs[2], em.inputs["Color"])
    return m


# ---- palette (albédos clairs/moyens, rampes décalées en teinte : voir dossier §3)
PAL = {
    "glove": "#C27E52", "plumC": "#8A3263", "plumC_d": "#6E2752", "velvet": "#C8424A", "teal_v": "#3F86A8", "teal_vd": "#2F6A8C", "plum": "#A8406E", "plum_d": "#86345E", "velvet_d": "#9E2F45", "gold": "#E8B23A", "gold_d": "#C98A2E",
    "cloth_r": "#DB4A3E", "cloth_w": "#F4E7CE", "skin": "#EBA57D", "skin_r": "#E58466",
    "beard": "#D2662E", "beard_d": "#A9472A", "skin_n": "#E99A7E", "navy": "#4A6890", "cream": "#F5EBD6",
    "hull": "#B5733F", "hull_l": "#D49A5C", "boot": "#86493A", "sole": "#6B4436",
    "foam": "#F6C744", "foam_o": "#F08A3A", "white": "#FBF6EC", "ink": "#3A2A33", "green": "#58B062",
    "pink": "#F09AB8", "teal": "#4DBFB4", "silver": "#CBD2DC", "brown_g": "#A0612F", "blue_p": "#5E8FD6",
}
_M = {}
COAT = {"key": "velvet"}   # couleur du velours de la direction en cours


def M(key, kind="solid", hex2=None, scale=4.0, emit=0.0, hexv=None):
    k = (key, kind, hex2, scale, emit, hexv)
    if k not in _M:
        _M[k] = toon(f"m_{key}_{kind}", hexv or PAL.get(key, key), kind, PAL.get(hex2, hex2) if hex2 else None, scale, emit)
    return _M[k]


def setmat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


# ============================================================ primitives (lib, puis matériau toon)
def sph(name, loc, scale, m, rot=(0, 0, 0), seg=None):
    o = lib.sphere(name, loc, scale, lib.mat("tmp", "#ffffff"), seg=seg, rot=rot)
    return setmat(o, m)


def bx(name, loc, size, m, bevel=0.03, rot=(0, 0, 0)):
    return setmat(lib.box(name, loc, size, lib.mat("tmp", "#ffffff"), bevel=bevel, rot=rot), m)


def cy(name, loc, r, d, m, rot=(0, 0, 0), seg=16, taper=None, bevel=0.0):
    return setmat(lib.cyl(name, loc, r, d, lib.mat("tmp", "#ffffff"), rot=rot, seg=seg, bevel=bevel, taper=taper), m)


def co(name, loc, r1, r2, d, m, rot=(0, 0, 0), seg=16):
    return setmat(lib.cone(name, loc, r1, r2, d, lib.mat("tmp", "#ffffff"), rot=rot, seg=seg), m)


def tor(name, loc, R_, r, m, rot=(0, 0, 0)):
    return setmat(lib.torus(name, loc, R_, r, lib.mat("tmp", "#ffffff"), rot=rot), m)


def seg(name, a, b, r, m, r2=None, sides=14):
    """Cylindre (ou tronc de cône) entre deux points a -> b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2, depth=d.length,
                                    location=(a + b) / 2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for p in o.data.polygons:
        p.use_smooth = True
    return setmat(o, m)


def txt(name, s, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.02):
    return setmat(lib.text_mesh(name, s, loc, size, lib.mat("tmp", "#ffffff"), rot=rot, extrude=extrude), m)


def grid_mesh(name, fn, nx, ny, sx, sy, m, solid=0.0, origin=(0, 0, 0)):
    """Surface z = fn(x, y) (cloth, bâche) sur une grille nx*ny de taille sx*sy."""
    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -sx / 2 + sx * i / nx
            y = -sy / 2 + sy * j / ny
            p = fn(x, y)
            row.append(bm.verts.new((origin[0] + p[0], origin[1] + p[1], origin[2] + p[2])))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    if solid:
        md = o.modifiers.new("solid", "SOLIDIFY")
        md.thickness = solid
    return setmat(o, m)


def ring_mesh(name, outline, z0, z1, m, flare=1.0, thick=0.08, sheer=None):
    """Coque ouverte : contour (liste de (x, y)) extrudé de z0 à z1, évasé en haut, épaisseur thick."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in outline]
    hi = [bm.verts.new((x * flare, y * flare, z1 + (sheer(x, y) if sheer else 0))) for x, y in outline]
    n = len(outline)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    md = o.modifiers.new("solid", "SOLIDIFY")
    md.thickness = thick
    md.offset = 1.0
    md2 = o.modifiers.new("sub", "SUBSURF")
    md2.levels = 1
    md2.render_levels = 1
    return setmat(o, m)


def tube(name, pts, r, m, closed=False):
    """Corde / galon / ressort : une courbe à section ronde."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    return o


# ============================================================ mini-squelette (noms du Rig_Medium + os ajoutés)
class Rig:
    def __init__(self, tag):
        self.tag = tag
        self.j = {}
        self.wl = {}
        self.parts = []
        self.groups = {}

    def joint(self, name, loc, parent=None):
        e = bpy.data.objects.new(f"{self.tag}_{name}", None)
        e.empty_display_size = 0.1
        bpy.context.collection.objects.link(e)
        e.location = loc
        self.wl[name] = Vector(loc)
        if parent:
            e.parent = self.j[parent]
            e.matrix_parent_inverse = Matrix.Translation(self.wl[parent]).inverted()
        e.rotation_mode = "XYZ"
        self.j[name] = e
        return e

    def add(self, o, joint, grp=None):
        o.parent = self.j[joint]
        o.matrix_parent_inverse = Matrix.Translation(self.wl[joint]).inverted()
        o.name = f"{self.tag}_{o.name}"
        self.parts.append(o)
        if grp:
            self.groups.setdefault(grp, []).append(o)
        return o

    def pose(self, rots):
        for e in self.j.values():
            e.rotation_mode = "XYZ"
            e.rotation_euler = (0, 0, 0)
        for k, v in rots.items():
            if k in self.j:
                if len(v) == 4:                       # ordre d'Euler explicite, ex. (78, -40, 0, "YXZ")
                    self.j[k].rotation_mode = v[3]
                self.j[k].rotation_euler = tuple(R(x) for x in v[:3])
        bpy.context.view_layer.update()

    def hide(self, flag):
        for o in self.parts:
            o.hide_render = flag

    def show_group(self, grp, flag):
        for o in self.groups.get(grp, []):
            o.hide_render = not flag


# ============================================================ modules partagés
def head_joints(rg, hz, s=1.0, big=1.0):
    """Os de la tête et du visage, calés sur le centre de la tête hz (échelle s)."""
    J = rg.joint
    J("head", (0, 0, hz - 0.4 * s), "chest")
    J("jaw", (0, -0.1, hz - 0.14 * s), "head")
    J("hat", (0, 0, hz + 0.3 * s), "head")
    J("plume", (0.3 * s * big, 0.22 * s * big, hz + 0.63 * s * big), "hat")
    for sx, sd in ((1, "l"), (-1, "r")):
        J(f"brow.{sd}", (sx * 0.17 * s, -0.38 * s, hz + 0.2 * s), "head")
        J(f"lid.{sd}", (sx * 0.17 * s, -0.3 * s, hz + 0.07 * s), "head")
        J(f"braid.{sd}", (sx * 0.17 * s, -0.3 * s, hz - 0.7 * s), "jaw")


def build_head(rg, hz, hs=1.0, jaw_open=0.0):
    """Tête (os head), mâchoire/barbe (os jaw), sourcils, bandeau-napperon, boucle d'oreille rideau."""
    s = hs
    H = "head"
    a = rg.add
    a(sph("head", (0, 0, hz), (0.46 * s, 0.44 * s, 0.47 * s), M("skin")), H)
    a(sph("nose", (0, -0.43 * s, hz - 0.02 * s), (0.15 * s, 0.13 * s, 0.13 * s), M("skin_n")), H)
    for sx in (-1, 1):
        a(sph(f"cheek{sx}", (sx * 0.24 * s, -0.33 * s, hz - 0.1 * s), 0.13 * s, M("skin")), H)
        a(sph(f"ear{sx}", (sx * 0.45 * s, 0.0, hz), (0.07 * s, 0.1 * s, 0.13 * s), M("skin")), H)
        # sourcils : grosses mèches épaisses en V (fierté, colère comique)
        b = sph(f"brow{sx}", (sx * 0.18 * s, -0.42 * s, hz + 0.27 * s), (0.22 * s, 0.09 * s, 0.085 * s), M("beard_d"),
                rot=(0, R(-26 * sx), 0))
        a(b, "brow.l" if sx > 0 else "brow.r")
    # oeil droit (côté -x) : grand, pupille vers l'avant ; oeil gauche : bandeau en napperon de papier
    a(sph("eyeW", (-0.19 * s, -0.37 * s, hz + 0.08 * s), (0.19 * s, 0.1 * s, 0.21 * s), M("white")), "lid.r")
    a(sph("pupil", (-0.17 * s, -0.46 * s, hz + 0.06 * s), (0.095 * s, 0.045 * s, 0.11 * s), M("ink")), "lid.r")
    a(sph("glint", (-0.14 * s, -0.5 * s, hz + 0.1 * s), 0.028 * s, M("white")), "lid.r")
    # paupière supérieure (os lid.r) : un demi-capuchon de peau, l'oeil plissé de défi
    a(sph("lid", (-0.19 * s, -0.39 * s, hz + 0.2 * s), (0.2 * s, 0.09 * s, 0.08 * s), M("skin"), rot=(R(-10), R(14), 0)), "lid.r")
    a(cy("patch", (0.2 * s, -0.4 * s, hz + 0.07 * s), 0.21 * s, 0.03 * s, M("white"), rot=(R(90), 0, R(-22)), seg=24), H)
    for q in range(14):   # dentelle du napperon : festons visibles
        th = 2 * math.pi * q / 14
        cxp = Vector((0.2 * s, -0.4 * s, hz + 0.07 * s)) + Vector((math.cos(th) * 0.22 * s * math.cos(R(22)), -math.cos(th) * 0.22 * s * math.sin(R(22)), math.sin(th) * 0.22 * s))
        a(sph(f"lace{q}", cxp + Vector((0, -0.02 * s, 0)), 0.035 * s, M("cream")), H)
    a(tor("patchRing", (0.2 * s, -0.43 * s, hz + 0.07 * s), 0.12 * s, 0.012 * s, M("pink"), rot=(R(90), 0, R(-22))), H)
    a(sph("patchDot", (0.2 * s, -0.435 * s, hz + 0.07 * s), (0.05 * s, 0.01 * s, 0.05 * s), M("pink")), H)
    a(tor("patchStrap", (0, 0, hz + 0.1 * s), 0.47 * s, 0.018 * s, M("ink"), rot=(R(10), R(-22), 0)), H)
    # boucle d'oreille : un anneau de tringle à rideau
    a(tor("earring", (0.47 * s, -0.02 * s, hz - 0.15 * s), 0.07 * s, 0.018 * s, M("gold"), rot=(0, R(90), 0)), H)
    # mâchoire : bouche, dents, barbe, tresses à boules de bingo
    jz = hz - 0.14 * s
    J = "jaw"
    a(sph("mouth", (0, -0.36 * s, jz - 0.04 * s), (0.17 * s, 0.07 * s, 0.07 * s + 0.06 * jaw_open * s), M("velvet_d")), J)
    a(bx("teeth", (0, -0.42 * s, jz), (0.24 * s, 0.05 * s, 0.06 * s), M("white"), bevel=0.015), J)
    a(sph("beard", (0, -0.2 * s, jz - 0.3 * s), (0.52 * s, 0.36 * s, 0.42 * s), M("beard")), J)
    a(sph("beardTip", (0, -0.24 * s, jz - 0.66 * s), (0.3 * s, 0.25 * s, 0.24 * s), M("beard")), J)
    for sx in (-1, 1):
        a(sph(f"sideburn{sx}", (sx * 0.38 * s, -0.12 * s, hz - 0.1 * s), (0.12 * s, 0.17 * s, 0.24 * s), M("beard")), H)
        bj = "braid.l" if sx > 0 else "braid.r"
        for k in range(3):
            a(sph(f"braid{sx}{k}", (sx * 0.17 * s, -0.33 * s, jz - (0.72 + 0.15 * k) * s), 0.075 * s, M("beard_d")), bj)
        # boule de bingo au bout de la tresse (le bingo du mercredi)
        a(sph(f"bingo{sx}", (sx * 0.17 * s, -0.33 * s, jz - 1.22 * s), 0.11 * s, M("white")), bj)
        a(tor(f"bingoBand{sx}", (sx * 0.17 * s, -0.33 * s, jz - 1.22 * s), 0.104 * s, 0.028 * s,
              M("blue_p" if sx > 0 else "cloth_r"), rot=(R(90), 0, 0)), bj)
    # moustache en guidon (ressort de la boîte à malice)
    for sx in (-1, 1):
        a(sph(f"must{sx}", (sx * 0.17 * s, -0.42 * s, jz + 0.06 * s), (0.2 * s, 0.09 * s, 0.075 * s), M("beard"),
              rot=(0, R(18 * sx), 0)), "jaw")
        a(sph(f"mustCurl{sx}", (sx * 0.37 * s, -0.4 * s, jz + 0.15 * s), (0.06 * s, 0.06 * s, 0.1 * s), M("beard"),
              rot=(0, R(-30 * sx), 0)), "jaw")
    # nuque : cheveux roux + catogan noué d'une serviette de table à carreaux
    a(sph("hairBack", (0, 0.12 * s, hz - 0.02 * s), (0.47 * s, 0.38 * s, 0.4 * s), M("beard")), H)
    a(sph("ponyKnot", (0, 0.46 * s, hz - 0.12 * s), (0.14 * s, 0.1 * s, 0.12 * s), M("cloth_r", "checker", "cloth_w", 30.0)), H)
    a(sph("ponytail", (0, 0.52 * s, hz - 0.42 * s), (0.13 * s, 0.11 * s, 0.3 * s), M("beard_d"), rot=(R(-12), 0, 0)), H)
    # mèches sous le chapeau
    for k, (x, y) in enumerate(((-0.4, 0.12), (0.4, 0.12), (-0.26, 0.34), (0.26, 0.34), (0, 0.42))):
        a(co(f"hair{k}", (x * s, y * s, hz + 0.18 * s), 0.1 * s, 0, 0.26 * s, M("beard"),
             rot=(R(-70 if y > 0.3 else 0), R(-70 * (1 if x > 0 else -1) if y < 0.3 else 0), 0)), H)


def build_hat(rg, hz, hs=1.0, big=1.0):
    """Tricorne en papier mâché peint, galon d'or, assiette-tête-de-mort + couverts croisés, plumeau en plumet."""
    s = hs * big
    z0 = hz + 0.33 * hs
    T = "hat"
    a = rg.add
    a(sph("hatCrown", (0, 0.02, z0 + 0.12 * s), (0.44 * s, 0.42 * s, 0.3 * s), M("navy", "worn", scale=3.0)), T)
    corners = (R(270), R(30), R(150))

    def brim(x, y):
        r = math.hypot(x, y)
        th = math.atan2(y, x)
        d = min(abs((th - c + math.pi) % (2 * math.pi) - math.pi) for c in corners)
        up = math.sin(min(d * 1.5, math.pi / 2)) ** 2
        k = max(0.0, (r - 0.3 * s) / (0.6 * s))
        return (x, y, z0 + 0.02 + up * k * 0.42 * s)

    # bord : disque (grille polaire) déformé
    bm = bmesh.new()
    rings, segs = 6, 48
    vv = []
    for i in range(rings + 1):
        rr = 0.3 * s + 0.62 * s * i / rings
        row = []
        for j in range(segs):
            th = 2 * math.pi * j / segs
            d = min(abs((th - c + math.pi) % (2 * math.pi) - math.pi) for c in corners)
            pinch = 1.0 - 0.18 * math.sin(min(d * 1.5, math.pi / 2)) * (i / rings)   # forme triangulaire vue du dessus
            row.append(bm.verts.new(brim(rr * pinch * math.cos(th), rr * pinch * math.sin(th))))
        vv.append(row)
    for i in range(rings):
        for j in range(segs):
            bm.faces.new((vv[i][j], vv[i][(j + 1) % segs], vv[i + 1][(j + 1) % segs], vv[i + 1][j]))
    me = bpy.data.meshes.new("brim")
    bm.to_mesh(me)
    edge = [tuple(v.co) for v in vv[-1]]
    bm.free()
    o = bpy.data.objects.new("hatBrim", me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    md = o.modifiers.new("solid", "SOLIDIFY")
    md.thickness = 0.05
    setmat(o, M("navy", "worn", scale=3.0))
    a(o, T)
    a(tube("hatTrim", edge, 0.035 * s, M("gold"), closed=True), T)
    # emblème : assiette-crâne + fourchette et couteau croisés
    ez = z0 + 0.27 * s
    ey = -0.52 * s
    for k, ang in enumerate((55, -55)):
        a(bx(f"cutlery{k}", (0, ey + 0.02, ez), (0.07 * s, 0.03, 0.82 * s), M("silver"), bevel=0.01,
             rot=(0, R(ang), 0)), T)
        # dents de la fourchette / lame du couteau au bout
        tip = Vector((math.sin(R(ang)) * 0.41 * s, ey + 0.02, ez + math.cos(R(ang)) * 0.41 * s))
        a(sph(f"cutTip{k}", tip, (0.07 * s, 0.03, 0.09 * s), M("silver")), T)
    a(cy("plate", (0, ey, ez), 0.17 * s, 0.035, M("white"), rot=(R(90 - 12), 0, 0), seg=24), T)
    for q in range(12):   # bord festonné de l'assiette en carton
        th = 2 * math.pi * q / 12
        a(sph(f"plateScal{q}", (math.cos(th) * 0.18 * s, ey - 0.01, ez + math.sin(th) * 0.18 * s), 0.032 * s, M("cream")), T)
    for sx in (-1, 1):
        a(sph(f"plateEye{sx}", (sx * 0.06 * s, ey - 0.03, ez + 0.03 * s), 0.035 * s, M("ink")), T)
    a(sph("plateNose", (0, ey - 0.03, ez - 0.04 * s), (0.02 * s, 0.01, 0.025 * s), M("ink")), T)
    # plumet : un plumeau teint (rose / turquoise)
    P = "plume"
    px, py, pz = 0.3 * s, 0.22 * s, z0 + 0.3 * s
    for k in range(7):
        ang = R(-50 + 17 * k)
        L_ = (0.55 + 0.12 * math.sin(k * 1.7)) * s * big
        a(sph(f"feather{k}", (px + math.sin(ang) * 0.25 * L_, py + 0.25 * L_ * 0.4, pz + math.cos(ang) * L_ * 0.55),
              (0.07 * s, 0.05 * s, 0.33 * L_), M("pink" if k % 2 else "teal"), rot=(R(-20), ang, 0)), P)
    a(cy("dusterHandle", (px, py, pz - 0.05), 0.04 * s, 0.25 * s, M("brown_g")), P)


def build_arm(rg, sx, sh, ua, fa, r_up, r_lo, fist, cuff="checker"):
    """Bras pendant : manche de velours rideau, revers à carreaux, dentelle de napperon, gant de cuir."""
    side = "l" if sx > 0 else "r"
    U, Lo, Hd = f"upperarm.{side}", f"lowerarm.{side}", f"hand.{side}"
    x, y, z = sh
    el = (x + sx * 0.1, y, z - ua)
    wr = (x + sx * 0.14, y - 0.05, z - ua - fa)
    a = rg.add
    V = M(COAT["key"])
    a(sph(f"delt{sx}", sh, r_up * 1.25, V), U)
    a(seg(f"upArm{sx}", sh, el, r_up, V, r2=r_up * 0.9), U)
    a(sph(f"elbow{sx}", el, r_up * 0.92, V), Lo)
    a(seg(f"foreArm{sx}", el, wr, r_lo, V, r2=r_lo * 0.95), Lo)
    cz = (Vector(el) * 0.25 + Vector(wr) * 0.75)
    if cuff == "checker":
        a(seg(f"cuff{sx}", cz, Vector(wr) + Vector((0, 0, -0.05)), r_lo * 1.32, M("cloth_r", "checker", "cloth_w", 9.0),
              r2=r_lo * 1.5), Lo)
    else:
        a(seg(f"cuff{sx}", cz, Vector(wr) + Vector((0, 0, -0.05)), r_lo * 1.3, M("gold"), r2=r_lo * 1.45), Lo)
    a(tor(f"cuffTrim{sx}", Vector(wr) + Vector((0, 0, -0.04)), r_lo * 1.48, 0.035, M("gold")), Lo)
    a(tor(f"lace{sx}", Vector(wr) + Vector((0, 0, -0.1)), r_lo * 1.05, 0.06, M("cream")), Lo)
    hc = Vector(wr) + Vector((0, 0, -fist * 0.9))
    a(sph(f"fist{sx}", hc, (fist, fist * 0.95, fist * 1.05), M("glove")), Hd)
    a(sph(f"thumb{sx}", hc + Vector((-sx * fist * 0.55, -fist * 0.6, fist * 0.2)), fist * 0.4, M("glove")), Hd)
    for k in range(4):
        a(sph(f"knuck{sx}{k}", hc + Vector((sx * fist * 0.15 * (k - 1.5) * 1.2, -fist * 0.82, -fist * 0.25)),
              fist * 0.26, M("glove")), Hd)
    return wr, hc


def build_leg(rg, sx, hip, knee_z, r_th, r_sh, boot_r, foot_len):
    side = "l" if sx > 0 else "r"
    x = hip[0]
    a = rg.add
    kn = (x, 0, knee_z)
    a(seg(f"thigh{sx}", hip, kn, r_th, M("cloth_w", "stripes", "cloth_r", 7.0), r2=r_sh * 1.05), f"upperleg.{side}")
    a(sph(f"knee{sx}", kn, r_sh * 1.05, M("cloth_w", "stripes", "cloth_r", 7.0)), f"lowerleg.{side}")
    a(seg(f"shin{sx}", kn, (x, 0, 0.6), r_sh, M("cloth_w", "stripes", "cloth_r", 7.0), r2=r_sh * 0.9), f"lowerleg.{side}")
    F = f"foot.{side}"
    a(seg(f"bootShaft{sx}", (x, 0, 0.12), (x, 0, 0.62), boot_r, M("boot"), r2=boot_r * 1.05), F)
    a(co(f"bootCuff{sx}", (x, 0, 0.72), boot_r * 1.05, boot_r * 1.45, 0.24, M("boot")), F)
    a(tor(f"bootCuffTrim{sx}", (x, 0, 0.84), boot_r * 1.42, 0.03, M("gold_d")), F)
    a(sph(f"bootFoot{sx}", (x, -foot_len * 0.35, 0.15), (boot_r * 1.0, foot_len * 0.62, 0.17), M("boot")), F)
    a(sph(f"bootToe{sx}", (x, -foot_len * 0.82, 0.17), (boot_r * 0.72, 0.22, 0.15), M("boot")), "toes." + side)
    a(bx(f"sole{sx}", (x, -foot_len * 0.35, 0.03), (boot_r * 2.0, foot_len * 1.25, 0.08), M("sole"), bevel=0.03), F)
    a(bx(f"buckle{sx}", (x, -foot_len * 0.62, 0.3), (0.24, 0.04, 0.18), M("gold"), bevel=0.02), F)
    a(bx(f"buckleIn{sx}", (x, -foot_len * 0.64, 0.3), (0.13, 0.04, 0.08), M("boot"), bevel=0.01), F)


def build_oar(rg, joint, grip, up=1.0, length=3.2):
    """Rame en mousse (frite de piscine jaune, pale ovale, ruban de masquage)."""
    a = rg.add
    g = Vector(grip)
    top = g + Vector((0, 0, up * length * 0.25))
    bot = g - Vector((0, 0, up * length * 0.75))
    a(seg("oarShaft", top, bot, 0.085, M("foam")), joint, "oar")
    for k in range(3):
        a(cy(f"oarTape{k}", g + Vector((0, 0, (0.15 - k * 0.22) * up)), 0.095, 0.08, M("cream")), joint, "oar")
    bc = bot - Vector((0, 0, 0.45 * up))
    a(sph("oarBlade", bc, (0.42, 0.13, 0.75), M("foam")), joint, "oar")
    a(sph("oarTip", bc - Vector((0, 0, 0.55 * up)), (0.32, 0.12, 0.25), M("foam_o")), joint, "oar")
    a(cy("oarKnob", top + Vector((0, 0, 0.06 * up)), 0.13, 0.12, M("foam_o")), joint, "oar")


def build_epaulette(rg, sx, c, r, fr_len, n=11):
    a = rg.add
    a(cy(f"epaul{sx}", c, r, 0.12, M("gold"), rot=(0, R(-14 * sx), 0), seg=24), "chest")
    a(sph(f"epaulBoss{sx}", Vector(c) + Vector((0, 0, 0.06)), (r * 0.6, r * 0.6, 0.12), M(COAT["key"])), "chest")
    F = f"fringe.{'l' if sx > 0 else 'r'}"
    for k in range(n):
        th = R(-100 + 200 * k / (n - 1))
        p = Vector(c) + Vector((sx * r * math.cos(th) * 0.95 + sx * 0.05, r * math.sin(th) * 0.95, -0.03))
        if sx * (p.x - c[0]) < -0.05:
            continue
        a(cy(f"fringe{sx}{k}", p - Vector((0, 0, fr_len / 2)), 0.035, fr_len, M("gold_d"), seg=6), F)
        a(sph(f"fringeEnd{sx}{k}", p - Vector((0, 0, fr_len)), 0.05, M("gold")), F)


def build_parrot(rg, base):
    """Polly : perroquet en papier mâché sur ressort (os parrot : rebond secondaire)."""
    a = rg.add
    b = Vector(base)
    coil = [(b.x + 0.08 * math.cos(t * 0.9), b.y + 0.08 * math.sin(t * 0.9), b.z + t * 0.025) for t in range(0, 16)]
    a(tube("spring", coil, 0.018, M("silver")), "chest")
    P = "parrot"
    pb = b + Vector((0, 0, 0.62))
    a(sph("parBody", pb, (0.17, 0.2, 0.26), M("green", "worn", scale=8.0), rot=(R(-15), 0, 0)), P)
    a(sph("parHead", pb + Vector((0, -0.1, 0.27)), 0.14, M("green")), P)
    a(co("parBeak", pb + Vector((0, -0.25, 0.25)), 0.07, 0.0, 0.16, M("foam_o"), rot=(R(100), 0, 0)), P)
    for sx in (-1, 1):
        a(sph(f"parEye{sx}", pb + Vector((sx * 0.09, -0.17, 0.32)), 0.04, M("white")), P)
        a(sph(f"parPup{sx}", pb + Vector((sx * 0.1, -0.2, 0.32)), 0.02, M("ink")), P)
        a(sph(f"parWing{sx}", pb + Vector((sx * 0.16, 0.03, -0.02)), (0.05, 0.16, 0.22), M("teal"), rot=(R(-20), 0, 0)), P)
    a(sph("parTail", pb + Vector((0, 0.2, -0.27)), (0.07, 0.06, 0.24), M("cloth_r"), rot=(R(-35), 0, 0)), P)
    a(bx("parTag", pb + Vector((0.26, -0.08, -0.12)), (0.24, 0.02, 0.3), M("cream"), bevel=0.01, rot=(0, R(-14), 0)), P)
    a(bx("parTagPrice", pb + Vector((0.26, -0.1, -0.12)), (0.16, 0.01, 0.06), M("cloth_r"), bevel=0.0, rot=(0, R(-14), 0)), P)
    a(tube("parTagString", [tuple(pb + Vector((0.12, -0.05, 0.05))), tuple(pb + Vector((0.24, -0.08, 0.04)))], 0.008, M("ink")), P)
    # pattes sur la plaque du ressort
    a(cy("parFoot", b + Vector((0, 0, 0.38)), 0.11, 0.04, M("foam_o")), P)


def build_medals(rg, c):
    a = rg.add
    c = Vector(c)
    cols = ("cloth_r", "blue_p", "green")
    for k in range(3):
        p = c + Vector((0.2 * k, 0, -0.04 * k))
        a(bx(f"ribbon{k}", p + Vector((0, 0, 0.12)), (0.12, 0.03, 0.16), M(cols[k]), bevel=0.01), "chest")
        a(sph(f"medalBall{k}", p + Vector((0, -0.02, -0.06)), 0.1, M("white")), "chest")
        a(tor(f"medalBand{k}", p + Vector((0, -0.02, -0.06)), 0.095, 0.03, M(cols[k]), rot=(R(90), 0, 0)), "chest")
    # rosette « BEST HALL '99 »
    r = c + Vector((-0.08, -0.03, -0.42))
    a(cy("rosette", r, 0.17, 0.04, M("gold"), rot=(R(90), 0, 0), seg=20), "chest")
    a(cy("rosetteIn", r + Vector((0, -0.03, 0)), 0.1, 0.04, M("cloth_r"), rot=(R(90), 0, 0), seg=20), "chest")
    for sx in (-1, 1):
        a(bx(f"rosetteTail{sx}", r + Vector((sx * 0.06, 0, -0.2)), (0.07, 0.02, 0.26), M("cloth_r"), bevel=0.01,
             rot=(0, R(12 * sx), 0)), "chest")


# ============================================================ les 3 directions
def build_C(tag, show_prow=True):
    """C · SHIPSHAPE : le bateau-déguisement porté à la taille (bretelles), le torse sort de la coque comme un mât."""
    COAT["key"] = "plumC"
    rg = Rig(tag)
    J = rg.joint
    HZ, HS = 4.22, 1.34
    J("root", (0, 0, 0))
    J("hips", (0, 0, 1.45), "root")
    J("spine", (0, 0, 1.95), "hips")
    J("chest", (0, 0, 2.75), "spine")
    head_joints(rg, HZ, HS)
    for s, sd in ((1, "l"), (-1, "r")):
        J(f"upperarm.{sd}", (s * 1.4, 0, 3.36), "chest")
        J(f"lowerarm.{sd}", (s * 1.52, 0, 2.46), f"upperarm.{sd}")
        J(f"hand.{sd}", (s * 1.58, -0.05, 1.6), f"lowerarm.{sd}")
        J(f"fringe.{sd}", (s * 1.4, 0, 3.75), "chest")
        J(f"upperleg.{sd}", (s * 0.46, 0, 1.3), "hips")
        J(f"lowerleg.{sd}", (s * 0.46, 0, 0.72), f"upperleg.{sd}")
        J(f"foot.{sd}", (s * 0.46, 0, 0.15), f"lowerleg.{sd}")
        J(f"toes.{sd}", (s * 0.46, -0.4, 0.12), f"foot.{sd}")
    J("parrot", (1.2, 0.05, 4.35), "chest")
    J("cape", (0, 0.6, 3.55), "chest")
    J("prow", (0, -2.4, 1.6), "hips")
    J("hull", (0, 0, 1.45), "hips")
    J("lantern", (0, 2.66, 2.6), "hull")
    a = rg.add

    # --- jambes
    for s in (1, -1):
        build_leg(rg, s, (s * 0.46, 0, 1.3), 0.72, 0.34, 0.29, 0.32, 0.8)
    # --- torse : velours de rideau, torse en V qui sort de la coque comme un mât
    a(sph("belly", (0, 0, 2.05), (1.0, 0.88, 0.8), M("plumC")), "spine")
    a(sph("chestMass", (0, 0, 2.95), (1.32, 0.92, 0.82), M("plumC")), "chest")
    a(sph("shoulders", (0, 0.05, 3.38), (1.35, 0.78, 0.42), M("plumC")), "chest")
    # ouverture du manteau : chemise crème + jabot de napperons
    a(sph("shirt", (0, -0.7, 2.7), (0.46, 0.28, 0.95), M("cream")), "chest")
    for k in range(3):
        a(cy(f"jabot{k}", (0, -0.86 - 0.03 * k, 3.25 - 0.22 * k), 0.3 - 0.05 * k, 0.05, M("white"),
             rot=(R(70), 0, 0), seg=20), "chest")
        a(tor(f"jabotLace{k}", (0, -0.87 - 0.03 * k, 3.25 - 0.22 * k), 0.3 - 0.05 * k, 0.028, M("cream"),
              rot=(R(70), 0, 0)), "chest")
    for sx in (-1, 1):
        a(seg(f"galon{sx}", (sx * 0.46, -0.78, 3.3), (sx * 0.56, -0.8, 2.05), 0.05, M("gold")), "chest")
        for k in range(4):
            a(sph(f"button{sx}{k}", (sx * 0.72, -0.8 + k * 0.01, 3.15 - 0.28 * k), 0.09, M("gold")), "chest")
        # col relevé (velours, bord doré)
        a(bx(f"collar{sx}", (sx * 0.48, 0.15, 3.72), (0.55, 0.13, 0.5), M("plumC_d"), bevel=0.05,
             rot=(R(-15), 0, R(-25 * sx))), "chest")
    build_medals(rg, (0.72, -0.8, 3.2))
    # --- cape : la nappe à carreaux du Jolly Roger (tache de sauce : présage de la saucière)
    def cape_fn(x, y):
        v = (y + 1.0) / 2.0                        # 0 en haut -> 1 en bas
        z = 3.6 - v * 1.75
        ang = x / 1.35
        rad = 0.8 + v * 0.6
        return (math.sin(ang) * rad * 1.4, 0.2 + math.cos(ang) * rad * 0.9, z - 0.06 * math.cos(x * 5) * v)
    cap = grid_mesh("cape", cape_fn, 18, 10, 3.1, 2.0, M("cloth_r", "checker", "cloth_w", 3.0), solid=0.03)
    a(cap, "cape")
    a(sph("gravyStain", (0.6, 1.32, 2.35), (0.3, 0.06, 0.22), M("brown_g")), "cape")
    # --- épaulettes à franges de rideau
    for s in (1, -1):
        build_epaulette(rg, s, (s * 1.4, 0.0, 3.86), 0.46, 0.5, n=13)
    # --- bras (gauche = poing, droit = tient la rame)
    for s in (1, -1):
        build_arm(rg, s, (s * 1.4, 0, 3.36), 0.9, 0.86, 0.4, 0.35, 0.4)
    build_oar(rg, "hand.r", (-1.62, -0.05, 1.24), up=-1.0, length=3.6)
    # --- tête + chapeau
    build_head(rg, HZ, HS)
    build_hat(rg, HZ, HS, big=1.08)
    build_parrot(rg, (1.2, 0.05, 3.85))

    # --- la coque : déguisement de bateau porté à la taille, bretelles en corde dorée.
    # Critique DA : la coque doit sortir de la silhouette -> 2,2 x la largeur d'épaules d'avant en arrière,
    # proue qui dépasse de 2 unités devant le ventre et remonte vers le menton, poupe qui dépasse derrière.
    RX, RY, Y0 = 1.45, 2.7, -1.55            # Y0 : ligne de coupe de la proue détachable (phase 2)

    def outline(n=56, rx=RX, ry=RY):
        pts = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x = rx * math.sin(t)
            y = -ry * math.cos(t)
            if y < 0:   # proue pointue
                c_ = math.cos(t)              # 1 à la pointe de la proue
                x *= 1.0 - 0.62 * c_ ** 2.2
                y *= 1.0 + 0.12 * c_ ** 2
            else:       # poupe carrée
                x = max(-rx * 0.86, min(rx * 0.86, x * 1.12))
                y = min(y, ry * 0.94)
            pts.append((x, y))
        return pts
    ol = outline()

    def sheer(x, y):   # ligne de pont relevée à la proue et à la poupe
        return 0.95 * max(0.0, -y / 3.0) ** 2 + 0.55 * max(0.0, y / RY) ** 3

    def xw(y):         # demi-largeur de la coque à l'ordonnée y (côté x > 0)
        side = sorted([(py, px) for px, py in ol if px >= 0])
        for (y1, x1), (y2, x2) in zip(side, side[1:]):
            if y1 <= y <= y2:
                return x1 + (x2 - x1) * (y - y1) / max(1e-6, y2 - y1)
        return side[-1][1]
    n = len(ol)
    idx = [i for i in range(n) if ol[i][1] > Y0]
    main = ol[idx[0] - 1: idx[-1] + 2]
    bow = ol[idx[-1]:] + ol[:idx[0] + 1]

    def hull_set(pts, tag, closed_loop, joint, grp):
        a(ring_mesh(f"{tag}Shell", pts, 0.95, 1.95, M("hull", "worn", scale=1.0), flare=1.1, thick=0.09, sheer=sheer), joint, grp)
        a(tube(f"{tag}Gunwale", [(x * 1.11, y * 1.11, 1.97 + sheer(x, y)) for x, y in pts], 0.09, M("hull_l"), closed=closed_loop), joint, grp)
        a(tube(f"{tag}Stripe", [(x * 1.075, y * 1.075, 1.62 + 0.6 * sheer(x, y)) for x, y in pts], 0.07, M("cream"), closed=closed_loop), joint, grp)
        for k, f in enumerate((0.27, 0.48, 0.86)):   # lignes de bordé peintes
            k_ = (1.0 + 0.1 * f) * 1.05
            a(tube(f"{tag}Plank{k}", [(x * k_, y * k_, 0.95 + f * (1.0 + sheer(x, y))) for x, y in pts], 0.025,
                   M("brown_g"), closed=closed_loop), joint, grp)
        a(tube(f"{tag}Keel", [(x, y, 0.98) for x, y in pts], 0.06, M("hull_l"), closed=closed_loop), joint, grp)
    hull_set(main, "hull", False, "hull", "hull")
    PR = "prow"
    hull_set(bow, "bow", False, PR, "prow")
    # hublots en assiettes en carton, canons en rouleaux d'essuie-tout, lettrage, rustines
    for s_ in (1, -1):
        for k, yy in enumerate((-1.1, -0.1, 0.9, 1.9)):
            xx = s_ * (xw(yy) * 1.045 + 0.14)
            a(cy(f"porthole{s_}{k}", (xx, yy, 1.36), 0.19, 0.05, M("white"), rot=(0, R(90), 0), seg=24), "hull", "hull")
            a(cy(f"portIn{s_}{k}", (xx + s_ * 0.02, yy, 1.36), 0.11, 0.05, M("blue_p"), rot=(0, R(90), 0), seg=20), "hull", "hull")
            for q in range(10):   # bord festonné de l'assiette en carton
                th = 2 * math.pi * q / 10
                a(sph(f"portScal{s_}{k}{q}", (xx + s_ * 0.01, yy + 0.19 * math.cos(th), 1.36 + 0.19 * math.sin(th)), 0.045,
                      M("cream")), "hull", "hull")
        for k, yy in enumerate((-0.6, 1.3)):
            xx = s_ * (xw(yy) * 1.1 + 0.2)
            a(cy(f"cannon{s_}{k}", (xx, yy, 1.8), 0.11, 0.46, M("silver"), rot=(0, R(90), 0)), "hull", "hull")
            a(cy(f"cannonEnd{s_}{k}", (xx + s_ * 0.24, yy, 1.8), 0.12, 0.04, M("hull_l"), rot=(0, R(90), 0)), "hull", "hull")
        a(bx(f"patch{s_}", (s_ * (xw(0.4) * 1.03 + 0.13), 0.4, 1.15), (0.05, 0.62, 0.38), M("news", "news"), bevel=0.02,
             rot=(R(8 * s_), 0, 0)), "hull", "hull")
        a(bx(f"tape{s_}", (s_ * (xw(0.4) * 1.03 + 0.16), 0.4, 1.15), (0.03, 0.8, 0.08), M("cream"), bevel=0.01,
             rot=(R(-30), 0, 0)), "hull", "hull")
        a(txt(f"hullName{s_}", "JOLLY ROGER", (s_ * (xw(0.5) * 1.1 + 0.16), 0.5, 1.9), 0.26, M("cream"),
              rot=(math.pi / 2, 0, s_ * math.pi / 2)), "hull", "hull")
    # bretelles (corde dorée) : avant -> épaule -> dos
    for s_ in (1, -1):
        a(tube(f"brace{s_}", [(s_ * 0.55, -1.05, 1.95), (s_ * 0.62, -0.75, 2.9), (s_ * 0.66, -0.2, 3.38),
                              (s_ * 0.62, 0.55, 3.0), (s_ * 0.55, 0.95, 1.95)], 0.05, M("gold")), "chest")
    # poupe : lampion (masque d'émission) + petit drapeau à carreaux
    ys = RY * 0.94 * 1.05
    a(cy("lanternPole", (0, ys, 2.75), 0.045, 1.1, M("brown_g")), "lantern", "hull")
    a(sph("lantern", (0, ys, 3.45), (0.27, 0.27, 0.33), M("foam_o", "emit", emit=0.3)), "lantern", "hull")
    a(cy("lanternCap", (0, ys, 3.8), 0.14, 0.07, M("ink")), "lantern", "hull")
    a(bx("sternFlag", (0.42, ys + 0.02, 3.1), (0.7, 0.02, 0.42), M("cloth_r", "checker", "cloth_w", 12.0), bevel=0.0), "lantern", "hull")
    # louche accrochée à la coque (objet de la salle)
    lx = -(xw(1.4) * 1.1 + 0.08)
    a(seg("ladle", (lx + 0.05, 1.4, 2.0), (lx - 0.05, 1.5, 1.4), 0.035, M("silver")), "hull", "hull")
    a(sph("ladleBowl", (lx - 0.06, 1.52, 1.3), (0.15, 0.15, 0.09), M("silver")), "hull", "hull")
    # --- la proue (phase 2 : il l'arrache et charge avec) : étrave + figure de proue à SON effigie, x2,5, dorée
    tipy = -RY * 1.12 * 1.11
    stem = [(0, tipy + 0.05, 0.98), (0, tipy - 0.12, 1.7), (0, tipy - 0.22, 2.5)]
    a(tube("prowStem", stem, 0.17, M("hull", "worn", scale=1.0)), PR, "prow")
    fy, fz = tipy - 0.32, 2.62                      # buste posé au bout de l'étrave, tourné vers le joueur
    G, Gd = M("gold"), M("gold_d")
    a(sph("figBust", (0, fy, fz), (0.42, 0.36, 0.42), G), PR, "prow")
    a(sph("figBelly", (0, fy + 0.05, fz - 0.35), (0.36, 0.32, 0.3), G), PR, "prow")
    a(sph("figHead", (0, fy - 0.06, fz + 0.55), (0.36, 0.34, 0.37), G), PR, "prow")
    a(sph("figBeard", (0, fy - 0.27, fz + 0.32), (0.3, 0.18, 0.3), Gd), PR, "prow")
    a(sph("figNose", (0, fy - 0.4, fz + 0.56), 0.09, G), PR, "prow")
    for sx in (-1, 1):
        a(sph(f"figBrow{sx}", (sx * 0.13, fy - 0.33, fz + 0.72), (0.15, 0.06, 0.05), Gd, rot=(0, R(-26 * sx), 0)), PR, "prow")
        a(sph(f"figMust{sx}", (sx * 0.13, fy - 0.38, fz + 0.45), (0.15, 0.07, 0.06), Gd, rot=(0, R(18 * sx), 0)), PR, "prow")
    a(cy("figPatch", (0.13, fy - 0.33, fz + 0.62), 0.1, 0.03, Gd, rot=(R(90), 0, 0)), PR, "prow")
    a(sph("figEye", (-0.13, fy - 0.35, fz + 0.62), (0.07, 0.03, 0.08), M("ink")), PR, "prow")
    a(sph("figHatCrown", (0, fy, fz + 0.86), (0.34, 0.32, 0.2), Gd), PR, "prow")
    a(co("figHatBrim", (0, fy, fz + 0.8), 0.6, 0.2, 0.18, Gd, seg=3, rot=(0, 0, R(-90))), PR, "prow")
    # beaupré sous le buste + 3 fanions
    a(seg("bowsprit", (0, tipy + 0.2, 2.15), (0, tipy - 1.0, 2.5), 0.06, M("brown_g")), PR, "prow")
    a(sph("bowspritKnob", (0, tipy - 1.02, 2.51), 0.1, M("gold")), PR, "prow")
    pts = [Vector((0, tipy - 1.0, 2.5)).lerp(Vector((0, tipy + 0.1, 1.2)), t) + Vector((0, 0, -0.15 * math.sin(math.pi * t)))
           for t in [i / 4 for i in range(5)]]
    a(tube("jibLine", [tuple(p_) for p_ in pts], 0.015, M("ink")), PR, "prow")
    for k, col in zip(range(1, 4), ("cloth_r", "foam", "teal")):
        a(co(f"flag{k}", pts[k] - Vector((0, 0, 0.11)), 0.11, 0.0, 0.22, M(col), rot=(R(180), 0, 0), seg=3), PR, "prow")
    # phase 2 : bord déchiré de la coque (lambeaux de journal, carton brut), caché tant que la proue est en place
    wcut = xw(Y0) * 1.08
    for k in range(13):
        t = (k - 6) / 6
        a(bx(f"rip{k}", (t * wcut * 0.95, Y0 * 1.08 - 0.03, 1.55 + 0.35 * math.sin(k * 2.1) * 0.5 + 0.25),
             (0.2, 0.05, 0.5 + 0.25 * math.cos(k * 1.3)), M("news", "news"), bevel=0.01,
             rot=(R(-20 + 18 * math.sin(k)), R(22 * t), 0)), "hull", "p2")
    a(bx("ripCard", (0, Y0 * 1.08 + 0.02, 1.45), (wcut * 1.9, 0.04, 0.95), M("#B98F66"), bevel=0.01), "hull", "p2")
    rg.show_group("p2", False)
    if not show_prow:
        rg.show_group("prow", False)
    return rg


def build_A(tag):
    """A · FIGUREHEAD : tonneau géant en velours bleu, la proue sanglée sur le ventre comme une cuirasse."""
    COAT["key"] = "teal_v"
    rg = Rig(tag)
    J = rg.joint
    J("root", (0, 0, 0))
    J("hips", (0, 0, 1.15), "root")
    J("spine", (0, 0, 1.7), "hips")
    J("chest", (0, 0, 2.5), "spine")
    head_joints(rg, 3.98, 1.25)
    for s, sd in ((1, "l"), (-1, "r")):
        J(f"upperarm.{sd}", (s * 1.45, 0, 3.05), "chest")
        J(f"lowerarm.{sd}", (s * 1.55, 0, 2.2), f"upperarm.{sd}")
        J(f"hand.{sd}", (s * 1.59, -0.05, 1.4), f"lowerarm.{sd}")
        J(f"fringe.{sd}", (s * 1.4, 0, 3.3), "chest")
        J(f"upperleg.{sd}", (s * 0.55, 0, 1.05), "hips")
        J(f"lowerleg.{sd}", (s * 0.55, 0, 0.6), f"upperleg.{sd}")
        J(f"foot.{sd}", (s * 0.55, 0, 0.15), f"lowerleg.{sd}")
        J(f"toes.{sd}", (s * 0.55, -0.4, 0.12), f"foot.{sd}")
    J("parrot", (1.2, 0.05, 3.9), "chest")
    J("cape", (0, 0.55, 3.25), "chest")
    J("prow", (0, -1.2, 2.0), "spine")
    a = rg.add
    for s in (1, -1):
        build_leg(rg, s, (s * 0.55, 0, 1.05), 0.6, 0.4, 0.33, 0.36, 0.8)
    a(sph("barrel", (0, 0, 2.2), (1.45, 1.2, 1.45), M("teal_v")), "spine")
    a(sph("shirtA", (0, -0.9, 2.6), (0.5, 0.35, 0.8), M("cream")), "chest")
    for k in range(3):
        a(cy(f"jabotA{k}", (0, -1.05 - 0.02 * k, 3.1 - 0.2 * k), 0.26 - 0.04 * k, 0.05, M("white"), rot=(R(70), 0, 0), seg=20), "chest")
    a(cy("belt", (0, 0, 1.45), 1.28, 0.32, M("ink"), seg=32), "hips")
    a(bx("beltBuckle", (0, -1.3, 1.45), (0.5, 0.1, 0.4), M("gold"), bevel=0.04), "hips")
    # basques du manteau
    for s in (1, -1):
        a(bx(f"tail{s}", (s * 0.45, 0.95, 0.95), (0.6, 0.12, 1.1), M("teal_vd"), bevel=0.08, rot=(R(-12), 0, R(10 * s))), "hips")
        build_epaulette(rg, s, (s * 1.35, 0.0, 3.25), 0.42, 0.45)
        build_arm(rg, s, (s * 1.45, 0, 3.05), 0.85, 0.8, 0.38, 0.34, 0.38)
    build_medals(rg, (0.75, -0.95, 3.0))
    # proue-cuirasse
    # demi-coque pointue sanglée sur le ventre (planches peintes, journal qui perce)
    bow = []
    for i in range(25):
        t = -math.pi / 2 + math.pi * i / 24
        bow.append((1.05 * math.sin(t) * (1 - 0.5 * math.cos(t) ** 3), -0.95 - 1.15 * math.cos(t) ** 1.3))
    shA = lambda x, y: 0.45 * max(0.0, (-y - 0.95) / 1.15) ** 2
    a(ring_mesh("prowA", bow, 1.35, 2.6, M("hull", "worn", scale=2.2), flare=1.05, thick=0.08, sheer=shA), "prow")
    a(tube("prowRimA", [(x * 1.06, y * 1.06, 2.62 + shA(x, y)) for x, y in bow], 0.07, M("hull_l")), "prow")
    a(tube("prowStripeA", [(x * 1.03, y * 1.03, 2.0 + 0.6 * shA(x, y)) for x, y in bow], 0.06, M("cream")), "prow")
    for k, sx in enumerate((-1, 1)):
        a(cy(f"portA{k}", (sx * 0.78, -1.55, 1.75), 0.15, 0.05, M("white"), rot=(R(90), 0, R(-50 * sx)), seg=20), "prow")
    a(tube("prowStrap", [(1.2, -0.6, 2.4), (1.4, 0.5, 2.4), (-1.4, 0.5, 2.4), (-1.2, -0.6, 2.4)], 0.06, M("boot")), "spine")
    a(sph("figBustA", (0, -2.3, 3.0), (0.26, 0.22, 0.3), M("gold")), "prow")
    a(sph("figHeadA", (0, -2.4, 3.37), 0.2, M("gold")), "prow")
    a(co("figHatA", (0, -2.4, 3.57), 0.28, 0.05, 0.15, M("gold_d")), "prow")
    def cape_fn(x, y):
        v = (y + 1.0) / 2.0
        ang = x / 1.4
        rad = 1.05 + v * 0.55
        return (math.sin(ang) * rad * 1.3, 0.15 + math.cos(ang) * rad * 0.85, 3.25 - v * 2.3)
    a(grid_mesh("capeA", cape_fn, 18, 10, 3.2, 2.0, M("cloth_r", "checker", "cloth_w", 3.0), solid=0.03), "cape")
    build_head(rg, 3.98, 1.25)
    build_hat(rg, 3.98, 1.25)
    build_parrot(rg, (1.25, 0.05, 3.4))
    build_oar(rg, "hand.r", (-1.59, -0.05, 1.05), up=-1.0, length=3.4)
    return rg


def build_B(tag):
    """B · CURTAIN CALL : grand, épaules immenses, la redingote = le rideau de scène prune jusqu'au sol, frangé d'or."""
    COAT["key"] = "plum"
    rg = Rig(tag)
    J = rg.joint
    J("root", (0, 0, 0))
    J("hips", (0, 0, 1.8), "root")
    J("spine", (0, 0, 2.3), "hips")
    J("chest", (0, 0, 3.0), "spine")
    head_joints(rg, 4.42, 1.12, big=1.35)
    for s, sd in ((1, "l"), (-1, "r")):
        J(f"upperarm.{sd}", (s * 1.5, 0, 3.6), "chest")
        J(f"lowerarm.{sd}", (s * 1.62, 0, 2.6), f"upperarm.{sd}")
        J(f"hand.{sd}", (s * 1.66, -0.05, 1.7), f"lowerarm.{sd}")
        J(f"fringe.{sd}", (s * 1.4, 0, 3.8), "chest")
        J(f"upperleg.{sd}", (s * 0.38, 0, 1.7), "hips")
        J(f"lowerleg.{sd}", (s * 0.38, 0, 0.9), f"upperleg.{sd}")
        J(f"foot.{sd}", (s * 0.38, 0, 0.15), f"lowerleg.{sd}")
        J(f"toes.{sd}", (s * 0.38, -0.4, 0.12), f"foot.{sd}")
    J("parrot", (1.3, 0.05, 4.4), "chest")
    J("cape", (0, 0.55, 3.7), "chest")
    a = rg.add
    for s in (1, -1):
        build_leg(rg, s, (s * 0.38, 0, 1.7), 0.9, 0.26, 0.22, 0.27, 0.7)
    a(sph("torsoB", (0, 0, 3.05), (1.0, 0.7, 0.95), M("plum")), "chest")
    a(sph("shouldersB", (0, 0.05, 3.55), (1.45, 0.72, 0.45), M("plum")), "chest")
    a(sph("shirtB", (0, -0.55, 3.0), (0.38, 0.22, 0.8), M("cream")), "chest")
    for k in range(3):
        a(cy(f"jabotB{k}", (0, -0.7 - 0.02 * k, 3.55 - 0.2 * k), 0.24 - 0.04 * k, 0.05, M("white"), rot=(R(70), 0, 0), seg=20), "chest")
    # redingote-rideau : cloche ouverte devant, jusqu'aux chevilles, frange d'or au bas
    def coat_fn(x, y):
        v = (y + 1.0) / 2.0
        ang = x
        rad = (0.85 + v * 0.75) * (1 + 0.07 * math.cos(ang * 14) * (0.3 + v))   # plis verticaux du rideau
        return (math.sin(ang) * rad * 1.05, math.cos(ang) * rad * 0.85 + 0.05, 2.45 - v * 2.15)
    a(grid_mesh("coatB", coat_fn, 96, 10, 2 * 2.55, 2.0, M("plum"), solid=0.05), "hips")
    hem = [(math.sin(t) * 1.6 * 1.05, math.cos(t) * 1.6 * 0.85 + 0.05, 0.32) for t in [(-2.55 + 5.1 * i / 40) for i in range(41)]]
    a(tube("coatHem", hem, 0.09, M("gold")), "hips")
    for k in range(0, 41, 2):
        p = hem[k]
        a(cy(f"hemFringe{k}", (p[0], p[1], p[2] - 0.12), 0.035, 0.22, M("gold_d"), seg=6), "hips")
    a(tube("tieBack", [(0.95, -0.55, 2.4), (0.0, -0.8, 2.3), (-0.95, -0.55, 2.4)], 0.07, M("gold")), "spine")
    a(sph("tassel", (0.2, -0.85, 1.95), (0.12, 0.1, 0.25), M("gold")), "spine")
    for s in (1, -1):
        build_epaulette(rg, s, (s * 1.42, 0.0, 3.8), 0.58, 0.6, n=14)
        build_arm(rg, s, (s * 1.5, 0, 3.6), 1.0, 0.9, 0.3, 0.27, 0.34, cuff="gold")
    build_medals(rg, (0.55, -0.64, 3.45))
    build_head(rg, 4.42, 1.12)
    build_hat(rg, 4.42, 1.12, big=1.35)
    build_parrot(rg, (1.35, 0.05, 3.9))
    build_oar(rg, "hand.r", (-1.66, -0.05, 1.35), up=-1.0, length=3.6)
    return rg


# ============================================================ héros (gabarit KayKit Rig_Medium, échelle 1,0)
def build_hero(loc=(0, 0, 0), rotz=0.0, clip="idle", frac=0.0):
    before = set(bpy.data.objects)
    lib._ensure_rig_glb()
    src = os.path.join(lib.CACHE, "rogue_hooded.glb")   # même Rig_Medium ; capuche + masque = le plus proche de The Local Kid
    if not os.path.exists(src):
        import subprocess
        subprocess.run(f'npx -y @gltf-transform/cli@4 copy "{os.path.join(lib.REPO, "public", "assets", "characters", "rogue_hooded.glb")}" "{src}"',
                       shell=True, check=True)
    bpy.ops.import_scene.gltf(filepath=src)
    new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == "ARMATURE"][0]
    keep = {"Rogue_ArmLeft": "cloth_r", "Rogue_ArmRight": "cloth_r", "Rogue_Body": "cloth_r",
            "Rogue_Head_Hooded": None, "Rogue_LegLeft": "#4F6A9A", "Rogue_LegRight": "#4F6A9A"}
    for o in new:
        if o.type != "MESH":
            continue
        if o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if keep[o.name]:
            setmat(o, M(keep[o.name]))
        else:
            src = o.data.materials[0]
            img = None
            for n in src.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    img = n.image
            m = toon("hero_head", "#ffffff")
            nt = m.node_tree
            ti = nt.nodes.new("ShaderNodeTexImage")
            ti.image = img
            mul = [n for n in nt.nodes if n.type == "MIX" and n.blend_type == "MULTIPLY"][0]
            # capuche verte du gabarit -> rouge (sweat de The Local Kid) : là où G > R, on remplace par du rouge
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(ti.outputs["Color"], sep.inputs["Color"])
            sub = nt.nodes.new("ShaderNodeMath")
            sub.operation = "SUBTRACT"
            nt.links.new(sep.outputs[1], sub.inputs[0])
            nt.links.new(sep.outputs[0], sub.inputs[1])
            k4 = nt.nodes.new("ShaderNodeMath")
            k4.operation = "MULTIPLY"
            k4.use_clamp = True
            k4.inputs[1].default_value = 12.0
            nt.links.new(sub.outputs[0], k4.inputs[0])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(k4.outputs[0], _sock(mx, "Factor_Float"))
            nt.links.new(ti.outputs["Color"], _sock(mx, "A_Color"))
            _sock(mx, "B_Color").default_value = _lin(PAL["cloth_r"])
            nt.links.new(mx.outputs[2], _sock(mul, "B_Color"))
            setmat(o, m)
    arm.name = "HeroRig"
    arm.location = loc
    arm.rotation_euler = (0, 0, rotz)
    act = bpy.data.actions.get(clip)
    if act:
        arm.animation_data.action = act
        f0, f1 = act.frame_range
        bpy.context.scene.frame_set(int(f0 + (f1 - f0) * frac))
    hero_parts = [o for o in bpy.data.objects if o.parent == arm and o.type == "MESH"]
    return arm, hero_parts


# ============================================================ rendu
def setup(w, h, floor=True, bg="#F1DDB8"):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    wn = sc.world.node_tree
    for n in list(wn.nodes):
        wn.nodes.remove(n)
    # fond vu par la caméra = bg ; lumière ambiante faible et chaude (sinon le toon n'a plus d'ombre)
    bgn = wn.nodes.new("ShaderNodeBackground")
    bgn.name = "Background"
    amb = wn.nodes.new("ShaderNodeBackground")
    amb.inputs["Color"].default_value = _lin("#E9C8B8")
    amb.inputs["Strength"].default_value = 0.32
    lp = wn.nodes.new("ShaderNodeLightPath")
    mx = wn.nodes.new("ShaderNodeMixShader")
    wo = wn.nodes.new("ShaderNodeOutputWorld")
    wn.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"])
    wn.links.new(amb.outputs["Background"], mx.inputs[1])
    wn.links.new(bgn.outputs["Background"], mx.inputs[2])
    wn.links.new(mx.outputs["Shader"], wo.inputs["Surface"])
    bgn.inputs["Color"].default_value = _lin(bg)
    bgn.inputs["Strength"].default_value = 1.0
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 1.0
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = R(128)
    for ls in list(fs.linesets):
        fs.linesets.remove(ls)
    ls = fs.linesets.new("outline")
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_by_collection = True
    fcol = bpy.data.collections.new("_noline")
    sc.collection.children.link(fcol)
    ls.collection = fcol
    ls.collection_negation = "EXCLUSIVE"
    ls.linestyle.color = (0.16, 0.09, 0.09)
    ls.linestyle.thickness = 3.2
    ls2 = fs.linesets.new("inner")
    ls2.select_silhouette = False
    ls2.select_border = False
    ls2.select_crease = True
    ls2.select_by_collection = True
    ls2.collection = fcol
    ls2.collection_negation = "EXCLUSIVE"
    ls2.linestyle.color = (0.16, 0.09, 0.09)
    ls2.linestyle.thickness = 1.4
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
        fl = bpy.context.active_object
        fl.name = "_floor"
        for c in fl.users_collection:
            c.objects.unlink(fl)
        fcol.objects.link(fl)
        setmat(fl, toon("floor", "#EED7AE"))
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 6), rotation=(R(56), R(6), R(-34)))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    sun.data.angle = R(0.5)
    sc.eevee.taa_render_samples = 32
    try:
        sc.eevee.shadow_ray_count = 3
        sc.eevee.shadow_step_count = 12
        sc.eevee.shadow_resolution_scale = 1.0
    except Exception:
        pass
    sun.data.color = (1.0, 0.92, 0.82)
    sun.name = "_sun"
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "_cam"
    sc.camera = cam
    cam.data.lens = 70
    cam.data.clip_end = 600
    return cam, fcol


def aim(cam, target, az, el, dist):
    lib.aim(cam, target, az, el, dist)


def shot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("[shot]", path)


REST_POSE = {
    "upperarm.r": (0, 30, 0), "lowerarm.r": (-78, 0, 0), "hand.r": (78, -42, 0, "YXZ"),
    "upperarm.l": (4, -24, 0), "lowerarm.l": (-12, 8, 0),
    "upperleg.l": (0, -9, 0), "upperleg.r": (0, 9, 0), "foot.l": (0, 9, 0), "foot.r": (0, -9, 0),
    "spine": (5, 0, 0), "chest": (5, 0, 0), "head": (4, 0, 0), "brow.l": (0, 12, 0), "brow.r": (0, -12, 0),
}


# ============================================================ planche A/B/C
def run_sheet():
    lib.reset()
    cam, fcol = setup(760, 980)
    rigs = {"A": build_A("A"), "B": build_B("B"), "C": build_C("C")}
    hero, hero_parts = build_hero()
    for k, rg in rigs.items():
        rg.pose(REST_POSE)
    # 1) vues face / trois-quarts / dos, une direction à la fois
    for k, rg in rigs.items():
        for kk, r2 in rigs.items():
            r2.hide(kk != k)
        for o in hero_parts:
            o.hide_render = True
        for az, lab in ((0, "face"), (35, "trois-quarts"), (180, "dos")):
            aim(cam, (0.25, -0.4, 2.6), az, 7, 19.0)
            shot(os.path.join(OUT, f"{k}_{lab}.png"))
    # 2) silhouettes (alpha) face et dos, pour les lectures 60 px / 110 px
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.use_freestyle = False
    bpy.data.objects["_floor"].hide_render = True
    for k, rg in rigs.items():
        for kk, r2 in rigs.items():
            r2.hide(kk != k)
        for az, lab in ((0, "face"), (35, "trois-quarts"), (180, "dos"), (90, "profil")):
            aim(cam, (0.25, -0.4, 2.6), az, 7, 19.0)
            shot(os.path.join(OUT, f"{k}_sil_{lab}.png"))
    sc.render.film_transparent = False
    sc.render.use_freestyle = True
    bpy.data.objects["_floor"].hide_render = False
    # 3) alignement à l'échelle (caméra orthographique) : héros + A + B + C
    sc.render.resolution_x, sc.render.resolution_y = 2200, 900
    xs = {"hero": -7.6, "A": -3.6, "B": 1.6, "C": 7.4}
    hero.location = (xs["hero"], 0, 0)
    for o in hero_parts:
        o.hide_render = False
    for k, rg in rigs.items():
        rg.hide(False)
        rg.j["root"].location = (xs[k], 0, 0)
        rg.j["root"].rotation_euler = (0, 0, R(-18))
    hero.rotation_euler = (0, 0, R(-18))
    bpy.context.view_layer.update()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 19.4
    cam.location = (0.2, -40, 2.6)
    cam.rotation_euler = (R(90), 0, 0)
    shot(os.path.join(OUT, "alignement.png"))
    cam.data.type = "PERSP"
    # 4) test téléphone 915x412 dans la piscine : caméra du jeu (RTVIEW) convertie en unités KayKit
    for k, rg in rigs.items():
        rg.j["root"].rotation_euler = (0, 0, 0)
    bpy.data.objects["_floor"].hide_render = True
    pool = build_pool()
    phone_shots(cam, rigs, hero, hero_parts, variants=PHONE_VARIANTS)


PHONE_VARIANTS = (("", 6.5, 3.6, 2.0, 0.62, -0.4), ("_camboss", 8.5, 4.6, 2.0, 0.5, 0.6))


def run_phone():
    lib.reset()
    cam, fcol = setup(1830, 824, floor=False)
    rigs = {"A": build_A("A"), "B": build_B("B"), "C": build_C("C")}
    for rg in rigs.values():
        rg.pose(REST_POSE)
    hero, hero_parts = build_hero()
    build_pool()
    phone_shots(cam, rigs, hero, hero_parts, variants=PHONE_VARIANTS)


def build_pool(origin=(0, 300, 0)):
    """Piscine municipale vidée, plein air : bol (pente petit bain -> grand bain), bord, plongeoirs, la nappe-pont."""
    ox, oy, oz = origin
    objs = []
    tile = toon("tile", "#BFE3EE", "checker", "#E9F6F8", scale=1.2)
    tile_d = toon("tile_d", "#5E9FD0", "checker", "#7DB8E0", scale=1.2)
    W, Lg = 22.0, 34.0

    def floor_z(y):   # y local : -Lg/2 (petit bain, côté héros) -> +Lg/2 (grand bain)
        t = (y + Lg / 2) / Lg
        return -1.6 - 2.2 * max(0.0, (t - 0.45) / 0.55) ** 1.4
    # fond du bol
    o = grid_mesh("poolFloor", lambda x, y: (x, y, floor_z(y)), 12, 40, W, Lg, tile, origin=origin)
    objs.append(o)
    # parois
    for sx in (-1, 1):
        bm = bmesh.new()
        n = 40
        top = [bm.verts.new((ox + sx * W / 2, oy - Lg / 2 + Lg * i / n, oz)) for i in range(n + 1)]
        bot = [bm.verts.new((ox + sx * W / 2, oy - Lg / 2 + Lg * i / n, oz + floor_z(-Lg / 2 + Lg * i / n))) for i in range(n + 1)]
        for i in range(n):
            bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
        me = bpy.data.meshes.new("wall")
        bm.to_mesh(me)
        bm.free()
        w = bpy.data.objects.new(f"poolWall{sx}", me)
        bpy.context.collection.objects.link(w)
        setmat(w, tile_d)
        objs.append(w)
    for sy in (-1, 1):
        zb = floor_z(sy * Lg / 2)
        o = bx(f"poolEnd{sy}", (ox, oy + sy * Lg / 2, oz + zb / 2), (W, 0.1, -zb), tile_d, bevel=0)
        objs.append(o)
    # margelle + plage (bord, niveau 2)
    deck = toon("deck", "#F2E4C8", "checker", "#E6D3B0", scale=0.5)
    for sx in (-1, 1):
        objs.append(bx(f"deckS{sx}", (ox + sx * (W / 2 + 4), oy, oz - 0.15), (8, Lg + 16, 0.3), deck, bevel=0))
        objs.append(bx(f"coping{sx}", (ox + sx * (W / 2 + 0.3), oy, oz + 0.05), (0.6, Lg + 0.6, 0.2), toon("cop", "#F7F1E4"), bevel=0.05))
    for sy in (-1, 1):
        objs.append(bx(f"deckE{sy}", (ox, oy + sy * (Lg / 2 + 4), oz - 0.15), (W + 16, 8, 0.3), deck, bevel=0))
    # plongeoirs (niveau 3) au grand bain
    for k, (xx, hh) in enumerate(((-5.5, 3.0), (5.5, 5.5))):
        objs.append(bx(f"tower{k}", (ox + xx, oy + Lg / 2 + 2.2, oz + hh / 2), (1.6, 1.6, hh), toon("tw", "#F0EBE0"), bevel=0.08))
        objs.append(bx(f"board{k}", (ox + xx, oy + Lg / 2 - 1.2, oz + hh + 0.1), (1.0, 5.5, 0.2), toon("bd", "#5E8FD6"), bevel=0.06))
    # échelles inox
    for sx in (-1, 1):
        for kk in (-0.35, 0.35):
            objs.append(seg(f"ladder{sx}{kk}", (ox + sx * (W / 2 - 0.2), oy - 6 + kk, oz + 0.8), (ox + sx * (W / 2 - 0.2), oy - 6 + kk, oz - 1.4), 0.06, toon("st", "#D5DCE6")))
    # la nappe-pont : les nappes à carreaux du Jolly Roger cousues ensemble, posées sur le bol
    cl = grid_mesh("deckCloth", lambda x, y: (x, y, floor_z(y) + 0.14 + 0.03 * math.sin(x * 0.9 + y * 0.4)), 30, 60, W - 1.0, Lg - 4,
                   toon("clothFloor", PAL["cloth_r"], "checker", PAL["cloth_w"], scale=0.9), origin=(ox, oy - 1, oz))
    objs.append(cl)
    # clôture, fanions de Nigel, panneaux
    fence = toon("fence", "#7FA7C6")
    for k in range(-8, 9):
        objs.append(seg(f"post{k}", (ox + k * 3.2, oy + Lg / 2 + 7.5, oz), (ox + k * 3.2, oy + Lg / 2 + 7.5, oz + 3.0), 0.07, fence))
    objs.append(bx("fenceTop", (ox, oy + Lg / 2 + 7.5, oz + 3.0), (52, 0.1, 0.12), fence, bevel=0))
    objs.append(bx("sign", (ox - 9, oy + Lg / 2 + 7.4, oz + 2.0), (4.0, 0.12, 1.2), toon("sign", "#F4EBD6"), bevel=0.05))
    objs.append(txt("signTxt", "NO RUNNING", (ox - 9, oy + Lg / 2 + 7.3, oz + 2.0), 0.6, toon("signT", "#C8424A")))
    bun = [(ox - 20 + 40 * t / 20, oy + Lg / 2 + 6.0, oz + 6.5 - 1.6 * math.sin(math.pi * t / 20)) for t in range(21)]
    objs.append(tube("bunting", bun, 0.03, toon("bl", "#3A2A33")))
    for t in range(1, 20):
        p = bun[t]
        objs.append(co(f"bflag{t}", (p[0], p[1], p[2] - 0.3), 0.3, 0, 0.55, toon(f"bf{t%4}", ("#DB4A3E", "#F6C744", "#4DBFB4", "#F09AB8")[t % 4]),
                       rot=(R(180), 0, 0), seg=3))
    # pelouse au-delà de la plage (4 bandes : le bol reste ouvert)
    g = toon("grass", "#A9C98A")
    for sx in (-1, 1):
        objs.append(bx(f"grassS{sx}", (ox + sx * (W / 2 + 8 + 30), oy, oz - 0.2), (60, 200, 0.3), g, bevel=0))
        objs.append(bx(f"grassE{sx}", (ox, oy + sx * (Lg / 2 + 8 + 30), oz - 0.2), (200, 60, 0.3), g, bevel=0))
    return objs


def phone_shots(cam, rigs, hero, hero_parts, origin=(0, 300, 0), variants=(("", 6.5, 3.6, 2.0, 0.62, -0.4),)):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1830, 824     # 915 x 412 à 2x
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = _lin("#F6C9A0")
    ls = sc.view_layers[0].freestyle_settings.linesets
    ls["outline"].linestyle.thickness = 2.2
    ls["inner"].linestyle.thickness = 1.0
    ox, oy, oz = origin
    W, Lg = 22.0, 34.0
    def floor_z(y):
        t = (y + Lg / 2) / Lg
        return -1.6 - 2.2 * max(0.0, (t - 0.45) / 0.55) ** 1.4
    k07 = 1 / 0.7                       # mètres du jeu -> unités KayKit (fighterScale 0,7)
    hy = -6.0
    by = hy + 6.0 * k07                 # boss à 6 m du héros
    hz, bz = floor_z(hy), floor_z(by)
    hero.location = (ox, oy + hy, oz + hz)
    hero.rotation_euler = (0, 0, R(180))
    for o in hero_parts:
        o.hide_render = False
    # caméra RTVIEW (src/scene/camera/tokens.ts) : 6,5 m derrière, 3,6 m au-dessus des pieds, 2 m à droite,
    # FOV vertical 45°, visée à 62 % vers l'adversaire et 0,4 m sous le sol. Variante « boss » : plus haute et reculée.
    hpos = Vector((ox, oy + hy, oz + hz))
    bpos = Vector((ox, oy + by, oz + bz))
    axis = (bpos - hpos).normalized()
    right = Vector((axis.y, -axis.x, 0)).normalized() * -1
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 24
    cam.data.lens = 24 / (2 * math.tan(R(45) / 2))
    for suffix, dist, haut, lat, visee, vh in variants:
        cpos = hpos - axis * dist * k07 + Vector((0, 0, haut * k07)) + right * lat * k07
        look = hpos.lerp(bpos, visee) + Vector((0, 0, vh * k07))
        cam.location = cpos
        cam.rotation_euler = (look - cpos).to_track_quat("-Z", "Y").to_euler()
        for k, rg in rigs.items():
            for kk, r2 in rigs.items():
                r2.hide(kk != k)
                r2.j["root"].location = (ox, oy + by, oz + bz) if kk == k else (900, 900, 0)
                r2.j["root"].rotation_euler = (0, 0, 0)
            bpy.context.view_layer.update()
            shot(os.path.join(OUT, f"{k}_telephone{suffix}.png"))
    cam.data.sensor_fit = "AUTO"
    cam.data.sensor_width = 36
    return cpos


# ============================================================ poses clés de la direction C
POSES = {
    # le coup de la nappe, anticipation (alerte 1,1 s) : accroupi, poings fermés sur l'ourlet, dos cambré, il hurle
    "nappe_anticipation": {
        "root": (0, 0, 0), "hips": (18, 0, 0), "spine": (14, 0, 0), "chest": (10, 0, 0), "head": (-28, 0, 0),
        "jaw": (14, 0, 0), "hat": (-8, 6, 0), "plume": (-25, 0, 0), "brow.l": (0, 25, 0), "brow.r": (0, -25, 0),
        "upperarm.l": (-60, 18, 0), "lowerarm.l": (-25, 0, 0), "upperarm.r": (-60, -18, 0), "lowerarm.r": (-25, 0, 0),
        "upperleg.l": (-45, -18, 0), "lowerleg.l": (70, 0, 0), "foot.l": (-25, 0, 0),
        "upperleg.r": (-45, 18, 0), "lowerleg.r": (70, 0, 0), "foot.r": (-25, 0, 0),
        "parrot": (20, 0, -15), "cape": (-10, 0, 0), "braid.l": (20, 0, 0), "braid.r": (20, 0, 0),
    },
    # impact : il se jette en arrière, la nappe fouette au-dessus de lui
    "nappe_impact": {
        "hips": (-16, 0, 0), "spine": (-14, 0, 0), "chest": (-10, 0, 0), "head": (-4, 0, 0), "jaw": (26, 0, 0),
        "hat": (-28, -14, 0), "plume": (45, 0, 0), "brow.l": (0, -18, 0), "brow.r": (0, 18, 0),
        "upperarm.l": (-35, 0, 0), "lowerarm.l": (-50, 0, 0), "upperarm.r": (-35, 0, 0), "lowerarm.r": (-50, 0, 0),
        "upperleg.l": (-38, 0, 0), "lowerleg.l": (12, 0, 0), "foot.l": (20, 0, 0),
        "upperleg.r": (28, 0, 0), "lowerleg.r": (30, 0, 0),
        "parrot": (-40, 0, 10), "cape": (35, 0, 0), "braid.l": (-45, 0, 0), "braid.r": (-45, 0, 0),
    },
    # transition de phase : il arrache la proue et la brandit au-dessus de sa tête
    "transition": {
        "hips": (4, 0, 0), "spine": (-8, 0, 0), "chest": (-10, 0, 0), "head": (-12, 0, 0), "jaw": (20, 0, 0),
        "hat": (-6, 14, 0), "brow.l": (0, 20, 0), "brow.r": (0, -20, 0),
        "upperarm.l": (-170, 0, 0), "lowerarm.l": (-10, 0, 0), "upperarm.r": (-170, 0, 0), "lowerarm.r": (-10, 0, 0),
        "upperleg.l": (-10, -16, 0), "lowerleg.l": (12, 0, 0), "upperleg.r": (-10, 16, 0), "lowerleg.r": (12, 0, 0),
        "parrot": (0, 0, 25), "cape": (15, 0, 0),
    },
    # phase 2 : la charge au bélier (proue tenue devant, tête baissée)
    "belier": {
        "hips": (16, 0, 0), "spine": (12, 0, 0), "chest": (10, 0, 0), "head": (-22, 0, 0), "jaw": (10, 0, 0),
        "hat": (-10, 0, 0), "plume": (45, 0, 0), "brow.l": (0, 25, 0), "brow.r": (0, -25, 0),
        "upperarm.l": (-75, 8, 0), "lowerarm.l": (-45, 0, 0), "upperarm.r": (-75, -8, 0), "lowerarm.r": (-45, 0, 0),
        "upperleg.l": (-55, 0, 0), "lowerleg.l": (60, 0, 0), "upperleg.r": (35, 0, 0), "lowerleg.r": (30, 0, 0),
        "parrot": (30, 0, 0), "cape": (55, 0, 0), "braid.l": (50, 0, 0), "braid.r": (50, 0, 0),
    },
    # phase 1 : charge à la rame (« ROW, ROW, RAM ») : la rame balaie à hauteur de hanche
    "rame": {
        "hips": (10, 0, 25), "spine": (6, 0, 15), "chest": (0, 0, 20), "head": (-8, 0, -30), "jaw": (12, 0, 0),
        "upperarm.r": (-70, -20, 60), "lowerarm.r": (-20, 0, 0), "upperarm.l": (-80, 30, 40), "lowerarm.l": (-60, 0, 0),
        "upperleg.l": (-40, 0, 0), "lowerleg.l": (50, 0, 0), "upperleg.r": (25, 0, 0), "lowerleg.r": (20, 0, 0),
        "cape": (30, 0, 0), "plume": (30, 0, 0), "brow.l": (0, 20, 0), "brow.r": (0, -20, 0),
    },
}


def cloth_patch(name, origin, fn, size=(16, 16), res=(64, 64)):
    return grid_mesh(name, fn, res[0], res[1], size[0], size[1],
                     toon(f"cl_{name}", PAL["cloth_r"], "checker", PAL["cloth_w"], scale=0.9), origin=origin)


def run_poses():
    lib.reset()
    cam, fcol = setup(1200, 1000, bg="#F3D7B0")
    floor = bpy.data.objects["_floor"]
    setmat(floor, toon("poolTile", "#BFE3EE", "checker", "#E9F6F8", scale=0.6))
    rg = build_C("C")
    hero, hero_parts = build_hero()
    for o in hero_parts:
        o.hide_render = True
    # --- héros en gros plan, trois-quarts, avec détail
    rg.pose(REST_POSE)
    floor.hide_render = False
    setmat(floor, toon("floorWarm", "#EED7AE"))
    for az, lab in ((-35, "detail_tq"), (30, "detail_tq2")):
        aim(cam, (0, 0, 2.6), az, 10, 13.5)
        shot(os.path.join(OUT, f"C_{lab}.png"))
    cam.data.lens = 110
    rg.show_group("oar", False)
    aim(cam, (0, -0.2, 3.95), -22, 4, 9.5)
    shot(os.path.join(OUT, "C_tete.png"))
    aim(cam, (0, 0, 3.95), 155, 10, 9.5)
    shot(os.path.join(OUT, "C_tete_dos.png"))
    rg.show_group("oar", True)
    cam.data.lens = 70
    setmat(floor, toon("poolTile", "#BFE3EE", "checker", "#E9F6F8", scale=0.6))
    # --- coup de la nappe : ANTICIPATION. Il est au grand bain, hors de la nappe ; il tient l'ourlet.
    rg.pose(POSES["nappe_anticipation"])
    hands = (rg.j["hand.l"].matrix_world.translation + rg.j["hand.r"].matrix_world.translation) / 2

    def ant_fn(x, y):
        yw = y - 8.6                           # nappe de y = -16,6 à -0,6 (devant ses pieds)
        z = 0.03
        dist = -0.6 - yw                       # distance au bord tenu
        if dist < 1.8:                          # l'ourlet monte vers les poings
            u = 1.0 - dist / 1.8
            z += (hands.z - 0.15) * u ** 2.2
            yw += 0.35 * u ** 2
        # plis de tension en éventail qui convergent vers lui (l'alerte au sol)
        ang = math.atan2(x, max(0.3, dist + 0.5))
        z += 0.16 * max(0.0, math.cos(ang * 9)) ** 6 * min(1.0, dist / 2.0) * max(0.0, 1 - dist / 12)
        return (x * (1 - 0.05 * max(0, 1 - dist / 4)), yw, z)
    cl = cloth_patch("clothAnt", (0, 0, 0), ant_fn, size=(14, 16), res=(90, 80))
    hero.location = (-1.6, -7.8, 0.05)
    hero.rotation_euler = (0, 0, R(165))
    for o in hero_parts:
        o.hide_render = False
    aim(cam, (-0.3, -3.8, 1.3), 32, 20, 19.5)
    shot(os.path.join(OUT, "C_pose_nappe_anticipation.png"))
    bpy.data.objects.remove(cl, do_unlink=True)
    # --- coup de la nappe : IMPACT. Il tire comme à la corde ; une vague de nappe roule vers lui, le héros glisse dessus.
    rg.pose(POSES["nappe_impact"])
    hands = (rg.j["hand.l"].matrix_world.translation + rg.j["hand.r"].matrix_world.translation) / 2

    def hump(s_, c, w):
        return math.exp(-((s_ - c) / w) ** 2)

    def imp_fn(x, y):
        s_ = (y + 8) / 16                      # 0 : dans ses poings ; 1 : bout libre, loin devant
        yw = hands.y - 0.3 - s_ * 14.0
        if s_ < 0.07:
            z = hands.z + (0.08 - hands.z) * (s_ / 0.07) ** 0.7
        else:
            z = 0.08
        h1, h2 = hump(s_, 0.33, 0.075), hump(s_, 0.58, 0.06)
        z += 2.1 * h1 + 0.75 * h2 + 0.08 * math.sin(x * 1.3 + s_ * 30) * (1 - s_)
        yw += 0.9 * h1 + 0.3 * h2               # la crête penche vers lui
        return (x * (1 + 0.1 * (1 - s_)), yw, z)
    cl = cloth_patch("clothImp", (0, 0, 0), imp_fn, size=(8.5, 16), res=(60, 140))
    crest_y = hands.y - 0.3 - 0.33 * 14.0 + 0.9
    hero.location = (0.6, crest_y - 0.5, 1.75)
    hero.rotation_euler = (R(22), R(-14), R(170))
    hero.animation_data.action = bpy.data.actions.get("hit")
    bpy.context.scene.frame_set(6)
    props = [sph("duck", (-2.4, crest_y - 0.2, 2.2), (0.32, 0.42, 0.32), M("foam"), rot=(R(30), R(25), 0)),
             co("duckBeak", (-2.4, crest_y - 0.6, 2.3), 0.12, 0, 0.25, M("foam_o"), rot=(R(80), 0, 0)),
             cy("pan", (2.7, crest_y - 2.6, 1.1), 0.5, 0.1, M("silver"), rot=(R(40), R(25), 0)),
             seg("panHandle", (2.7, crest_y - 2.6, 1.1), (3.6, crest_y - 2.9, 1.5), 0.07, M("ink")),
             bx("bingoCard", (-1.4, crest_y - 4.3, 1.0), (0.9, 0.05, 0.7), M("cream"), rot=(R(60), R(20), 0))]
    for k in range(5):   # traits de vitesse au sol (glissade) : bandes crème
        props.append(bx(f"speed{k}", (-2.5 + k * 1.2, crest_y - 3.2 - 0.4 * k, 0.12), (0.06, 2.2, 0.02), M("white"), bevel=0))
    aim(cam, (0, -2.3, 1.9), -84, 15, 24.5)
    shot(os.path.join(OUT, "C_pose_nappe_impact.png"))
    for o in props + [cl]:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in hero_parts:
        o.hide_render = True
    # --- charge à la rame (phase 1)
    rg.pose(POSES["rame"])
    aim(cam, (0, -0.5, 2.3), 28, 10, 15.5)
    shot(os.path.join(OUT, "C_pose_rame.png"))

    pr = rg.j["prow"]
    wl_prow = Matrix.Translation(rg.wl["prow"])

    def hold_prow(target, rot_deg, grip):
        pr.matrix_world = (Matrix.Translation(target) @ Euler([R(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
                           @ Matrix.Translation(-Vector(grip)) @ wl_prow)
        bpy.context.view_layer.update()

    rg.show_group("p2", True)
    # --- transition de phase : la proue arrachée, brandie au-dessus de la tête
    rg.pose(POSES["transition"])
    hl = rg.j["hand.l"].matrix_world.translation
    hr = rg.j["hand.r"].matrix_world.translation
    rg.show_group("oar", False)
    hold_prow((hl + hr) / 2 + Vector((0, -0.2, 0.45)), (-14, 0, 0), (0, -2.5, 1.6))
    aim(cam, (0, -0.6, 3.6), -30, 10, 19.0)
    shot(os.path.join(OUT, "C_pose_transition.png"))
    # --- phase 2 : charge au bélier, proue tenue à l'horizontale, figure de proue en avant
    rg.pose(POSES["belier"])
    hl = rg.j["hand.l"].matrix_world.translation
    hr = rg.j["hand.r"].matrix_world.translation
    hold_prow((hl + hr) / 2 + Vector((0, -0.75, -0.45)), (-4, 0, 0), (0, -2.1, 1.6))
    aim(cam, (0, -2.4, 2.1), -66, 7, 18.0)
    shot(os.path.join(OUT, "C_pose_belier.png"))


def run_measure():
    """Hauteurs réelles (chapeau compris, rame et plumet exclus) + largeur, écrites dans _rendus/mesures.json."""
    import json
    lib.reset()
    rigs = {"A": build_A("A"), "B": build_B("B"), "C": build_C("C")}
    hero, hero_parts = build_hero()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def bounds(objs):
        zs, xs = [], []
        for o in objs:
            ev = o.evaluated_get(dg)
            for c in ev.bound_box:
                w = ev.matrix_world @ Vector(c)
                zs.append(w.z)
                xs.append(w.x)
        return max(zs), max(xs) - min(xs)
    res = {}
    for k, rg in rigs.items():
        rg.pose(REST_POSE)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        skip = set(rg.groups.get("oar", []))
        body = [o for o in rg.parts if o.type == "MESH" and o not in skip and "feather" not in o.name and "duster" not in o.name]
        res[k] = dict(zip(("hauteur", "largeur"), bounds(body)))
        tops = sorted(((bounds([o])[0], o.name) for o in body), reverse=True)[:4]
        print("[tops]", k, [(round(z, 2), n) for z, n in tops])
    res["hero"] = dict(zip(("hauteur", "largeur"), bounds(hero_parts)))
    with open(os.path.join(OUT, "mesures.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("[mesures]", res)


def run_test(which="C"):
    lib.reset()
    cam, fcol = setup(760, 980)
    rg = {"A": build_A, "B": build_B, "C": build_C}[which](which)
    rg.pose(REST_POSE)
    for az, lab in ((35, "tq"), (0, "face")):
        aim(cam, (0, 0, 2.55), az, 7, 15.5)
        shot(os.path.join(OUT, f"_test_{which}_{lab}.png"))


if MODE.startswith("test"):
    run_test(MODE[4:] or "C")
elif MODE == "measure":
    run_measure()
elif MODE == "phone":
    run_phone()
elif MODE == "sheet":
    run_sheet()
elif MODE == "poses":
    run_poses()
print("[concept_keelhaul] ok", MODE)
