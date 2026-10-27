"""Textures PEINTES scriptées pour les boss (fiche #16) : dépliage UV, cuisson d'un atlas albédo + masque d'émission.

Principe (même idée que « haute -> basse définition » d'un artiste) :
  * H (peau haute définition, ~110k tris, `model_kit.Kit.H`) porte des matières PROCÉDURALES par région (fourrure,
    tissu matelassé, cuir, métal rayé, peau...). Elles sont définies en coordonnées d'objet : aucune couture visible.
  * Le vrai mesh du jeu (`kit.mesh`, ~20k tris) reçoit un dépliage UV propre (Smart UV Project sur les îlots utiles).
  * Cuisson Cycles « sélectionné vers actif » de plusieurs passes dans UN atlas :
      albédo (matières par région), AO (occlusion), usure d'arête (pointiness), lumière du haut, masque d'émission.
  * Composition numpy : albédo x AO x rampe de teinte décalée (ombres froides, lumières chaudes) + usure d'arête,
    puis compensation du grade du jeu (le jeu éclaircit les couleurs de matériau et écrase les tons sombres :
    l'albédo vise le moyen/clair ; boost mesuré x1,6 sur les palettes, voir lib.bake_palette).
  * Les petits items (mèches, rivets, points de couture) n'ont pas d'îlot : leurs UV pointent un petit « swatch »
    (rampe de la matière) en bas de l'atlas -> des centaines de mèches sans coût d'atlas.
  * Export PNG sRGB (le glb embarque le PNG ; `tools/assets/optimise.mjs --texture 2048` le passe en WebP).

Utilisé par test_model.py :  texture_bake.bake(kit, size=2048, outdir=...)
"""
import bpy, bmesh, math, os, time
import numpy as np
from mathutils import Vector

import model_kit as mk

SWATCH_ROW = 14         # pixels de haut par matière dans la bande de swatches (>= 14 : sinon les mips mélangent les lignes voisines)
# Compensation du grade du jeu. `enc` = exposant d'encodage : 1/2.4 = sRGB exact (pâle dans le jeu), 1.0 = on stocke les
# valeurs linéaires telles quelles (la recette de lib.bake_palette) -> plus sombre/saturé, ce que le jeu éclaircit. Mesuré dans
# le moteur (voir README-model.md) : enc 1.0, boost 0.8, teinte +16 deg (ACES tire le orange vers le rose), saturation x1,15.
GRADE = dict(boost=0.8, lift=0.0, gamma=1.0, enc=1.0, cool=(0.78, 0.84, 1.00), warm=(1.08, 1.02, 0.92), tint=(1.0, 1.0, 1.0), hue=16.0, sat=1.15)


def hex_lin(h):
    return mk.lib.hex_to_lin(h)


# ======================================================================================= nœuds
class NB:
    """Petit constructeur de nœuds shader."""

    def __init__(self, nt):
        self.nt = nt

    def n(self, kind, x=0, y=0, **props):
        node = self.nt.nodes.new(kind)
        node.location = (x, y)
        for k, v in props.items():
            setattr(node, k, v)
        return node

    def link(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        m = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if hasattr(v, "node"):
                self.link(v, m.inputs[i])
            else:
                m.inputs[i].default_value = v
        return m.outputs[0]

    def ramp(self, fac, stops):
        r = self.n("ShaderNodeValToRGB")
        r.color_ramp.interpolation = "LINEAR"
        els = r.color_ramp.elements
        while len(els) > 2:
            els.remove(els[-1])
        els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
        els[1].position, els[1].color = stops[1][0], (*stops[1][1], 1)
        for pos, col in stops[2:]:
            e = els.new(pos)
            e.color = (*col, 1)
        self.link(fac, r.inputs["Fac"])
        return r.outputs["Color"]

    def noise(self, vec, scale, detail=5.0, rough=0.55, stretch=(1, 1, 1)):
        mp = self.n("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale * stretch[0], scale * stretch[1], scale * stretch[2])
        self.link(vec, mp.inputs["Vector"])
        nz = self.n("ShaderNodeTexNoise", noise_dimensions="3D")
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rough
        self.link(mp.outputs["Vector"], nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def voronoi(self, vec, scale, feature="F1", out="Distance"):
        mp = self.n("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale,) * 3
        self.link(vec, mp.inputs["Vector"])
        v = self.n("ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature=feature)
        self.link(mp.outputs["Vector"], v.inputs["Vector"])
        return v.outputs[out]

    def mix(self, fac, a, b):
        m = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MIX")
        if hasattr(fac, "node"):
            self.link(fac, m.inputs[0])
        else:
            m.inputs[0].default_value = fac
        for i, v in ((6, a), (7, b)):
            if hasattr(v, "node"):
                self.link(v, m.inputs[i])
            else:
                m.inputs[i].default_value = (*v, 1) if len(v) == 3 else v
        return m.outputs[2]

    def mul(self, a, b, fac=1.0):
        m = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        m.inputs[0].default_value = fac
        for i, v in ((6, a), (7, b)):
            if hasattr(v, "node"):
                self.link(v, m.inputs[i])
            else:
                m.inputs[i].default_value = (*v, 1)
        return m.outputs[2]


def region_color(b, spec, tc):
    """Sortie couleur (linéaire) de la matière peinte d'une région, selon son `kind` et ses paramètres."""
    cs, cm, cl = (hex_lin(c) for c in spec["colors"])
    stops = [(0.0, cs), (0.5, cm), (1.0, cl)]
    sc = spec.get("scale", 20.0)
    kind = spec["kind"]
    n1 = b.noise(tc, sc, 6, 0.55)
    low = b.noise(tc, sc * 0.12, 3, 0.5)
    if kind == "skin":
        fac = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", n1, 0.5), 0.5), 0.58)
        col = b.ramp(fac, stops)
        bl = spec.get("blush")
        if bl:
            m = b.math("MULTIPLY", b.math("SUBTRACT", low, 0.42, clamp=True), 1.6, clamp=True)
            col = b.mix(b.math("MULTIPLY", m, 0.55), col, hex_lin(bl))
        return col
    if kind == "fur":
        s = b.noise(tc, sc, 4, 0.7, stretch=(1, 1, 0.14))                       # brins verticaux
        fac = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", s, 0.5), 1.6), 0.5, clamp=True)
        return b.ramp(fac, stops)
    if kind == "fabric":
        weave = b.n("ShaderNodeTexChecker")
        mp = b.n("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (sc * 2.5,) * 3
        b.link(tc, mp.inputs["Vector"])
        b.link(mp.outputs["Vector"], weave.inputs["Vector"])
        weave.inputs["Scale"].default_value = 1.0
        wv = b.math("MULTIPLY", weave.outputs["Fac"], 0.10)
        fac = b.math("ADD", b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", n1, 0.5), 0.55), 0.55), wv)
        q = spec.get("quilt")
        if q:                                                                      # matelassé : coussins séparés par des coutures
            d = b.voronoi(tc, 1.0 / q, "DISTANCE_TO_EDGE", "Distance")
            pillow = b.math("MULTIPLY", b.math("SUBTRACT", b.math("MINIMUM", d, 0.12), 0.0), 1.0)
            fac = b.math("SUBTRACT", fac, b.math("MULTIPLY", b.math("SUBTRACT", 0.12, pillow, clamp=True), 1.5))
        col = b.ramp(b.math("MAXIMUM", b.math("MINIMUM", fac, 1.0), 0.0), stops)
        st = spec.get("stripes")
        if st:                                                                     # rayures horizontales (maillot)
            freq, hexc = st
            sep = b.n("ShaderNodeSeparateXYZ")
            b.link(tc, sep.inputs[0])
            sn = b.math("SINE", b.math("MULTIPLY", sep.outputs["Z"], freq * 2 * math.pi / 1.0))
            mask = b.math("GREATER_THAN", sn, 0.0)
            col = b.mix(mask, col, hex_lin(hexc))
        if spec.get("denim"):
            sep = b.n("ShaderNodeSeparateXYZ")
            b.link(tc, sep.inputs[0])
            tw = b.math("SINE", b.math("MULTIPLY", b.math("ADD", sep.outputs["X"], sep.outputs["Z"]), sc * 0.9))
            col = b.mul(col, b.mix(b.math("MULTIPLY", b.math("ADD", tw, 1.0), 0.5), (0.86, 0.9, 1.0), (1.05, 1.04, 1.02)))
        return col
    if kind == "leather":
        v = b.voronoi(tc, sc * 0.6, "F1", "Distance")
        fac = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", n1, 0.5), 0.6), b.math("MULTIPLY", v, 0.5, clamp=True))
        fac = b.math("ADD", fac, 0.28)
        return b.ramp(b.math("MINIMUM", b.math("MAXIMUM", fac, 0.0), 1.0), stops)
    if kind == "metal":
        s = b.noise(tc, sc, 5, 0.6, stretch=(1, 0.04, 1))                          # brossé
        scr = b.math("GREATER_THAN", b.noise(tc, sc * 3.0, 2, 0.5, stretch=(0.02, 1, 1.5)), 0.78)
        fac = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", s, 0.5), 0.8), 0.52)
        col = b.ramp(b.math("MINIMUM", b.math("MAXIMUM", fac, 0.0), 1.0), stops)
        return b.mix(b.math("MULTIPLY", scr, 0.5), col, hex_lin(spec["colors"][2]))
    if kind == "foam":
        fac = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", n1, 0.5), 0.7), 0.5)
        sp = b.math("GREATER_THAN", b.noise(tc, sc * 4, 1, 0.5), 0.72)
        col = b.ramp(b.math("MINIMUM", b.math("MAXIMUM", fac, 0.0), 1.0), stops)
        return b.mix(b.math("MULTIPLY", sp, 0.35), col, hex_lin(spec["colors"][2]))
    # plain / paint
    fac = b.math("ADD", b.math("MULTIPLY", b.math("SUBTRACT", n1, 0.5), 0.35), 0.55)
    return b.ramp(fac, stops)


def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, NB(nt)


def _region_masks(b, nt):
    """Sorties (une par région 0..11) : poids one-hot lissé, lu dans les attributs regA/regB/regC."""
    outs = []
    for nm in ("regA", "regB", "regC"):
        at = b.n("ShaderNodeAttribute", attribute_name=nm, attribute_type="GEOMETRY")
        sep = b.n("ShaderNodeSeparateColor")
        b.link(at.outputs["Color"], sep.inputs[0])
        outs += [sep.outputs[0], sep.outputs[1], sep.outputs[2], at.outputs["Alpha"]]
    return outs


def make_albedo_material(kit):
    m, b = _mat("_bake_albedo")
    nt = m.node_tree
    tc = b.n("ShaderNodeTexCoord").outputs["Object"]
    masks = _region_masks(b, nt)
    col = (0.5, 0.5, 0.5)
    cur = b.mix(0.0, col, col)
    for name, spec in kit.regions.items():
        rc = region_color(b, spec, tc)
        i = spec["id"]
        mask = b.math("MULTIPLY", b.math("SUBTRACT", masks[i], 0.3), 2.5, clamp=True)
        cur = b.mix(mask, cur, rc)
    _emit_out(nt, b, cur)
    return m


def _emit_out(nt, b, col):
    em = b.n("ShaderNodeEmission")
    out = b.n("ShaderNodeOutputMaterial")
    b.link(col, em.inputs["Color"])
    b.link(em.outputs["Emission"], out.inputs["Surface"])
    return out


def make_scalar_material(name, builder):
    m, b = _mat(name)
    val = builder(b)
    gray = b.n("ShaderNodeCombineColor")
    for i in range(3):
        b.link(val, gray.inputs[i])
    _emit_out(m.node_tree, b, gray.outputs[0])
    return m


def mat_edge(kit):
    def build(b):
        g = b.n("ShaderNodeNewGeometry")
        r = b.n("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = 0.5
        r.color_ramp.elements[1].position = 0.62
        b.link(g.outputs["Pointiness"], r.inputs["Fac"])
        return r.outputs["Color"]
    return make_scalar_material("_bake_edge", build)


def mat_up(kit):
    def build(b):
        g = b.n("ShaderNodeNewGeometry")
        sep = b.n("ShaderNodeSeparateXYZ")
        b.link(g.outputs["Normal"], sep.inputs[0])
        return b.math("ADD", b.math("MULTIPLY", sep.outputs["Z"], 0.5), 0.5, clamp=True)
    return make_scalar_material("_bake_up", build)


def mat_emit(kit):
    def build(b):
        masks = _region_masks(b, None)
        acc = None
        for name, spec in kit.regions.items():
            if spec.get("emit"):
                m = masks[spec["id"]]
                acc = m if acc is None else b.math("ADD", acc, m, clamp=True)
        return acc if acc is not None else b.math("MULTIPLY", masks[0], 0.0)
    return make_scalar_material("_bake_emit", build)


# ======================================================================================= UV
def pack_islands(me, size, strip, item_density=0.7, pad_px=5):
    """Empaquetage maison (étagères) des îlots non-swatch dans [0,1] x [strip,1] : le packer de Blender laissait 1/3 de
    l'atlas vide avec des centaines de petits îlots. Les pièces rigides (items) ont une densité `item_density` fois celle
    du corps. Rotation de 90° autorisée pour remplir les étagères."""
    itm = np.zeros(len(me.vertices))
    me.attributes["item"].data.foreach_get("value", itm)
    swv = np.zeros(len(me.vertices))
    me.attributes["swatch"].data.foreach_get("value", swv)
    uvd = me.uv_layers[0].data
    polys = [p for p in me.polygons if not all(swv[v] > 0.5 for v in p.vertices)]
    parent = {p.index: p.index for p in polys}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    seen = {}
    for p in polys:
        for li in p.loop_indices:
            u, v = uvd[li].uv
            k = (me.loops[li].vertex_index, round(u * 2e4), round(v * 2e4))
            if k in seen:
                ra, rb = find(p.index), find(seen[k])
                if ra != rb:
                    parent[ra] = rb
            else:
                seen[k] = p.index
    isl = {}
    for p in polys:
        isl.setdefault(find(p.index), []).append(p)
    items = []
    for plist in isl.values():
        loops = [li for p in plist for li in p.loop_indices]
        uv = np.array([uvd[li].uv[:] for li in loops])
        mn, mx = uv.min(axis=0), uv.max(axis=0)
        w, h = (mx - mn)
        is_item = all(itm[v] >= 0 for p in plist for v in p.vertices)
        d = item_density if is_item else 1.0
        rot = h > w * 1.15
        items.append(dict(loops=loops, uv=uv, mn=mn, w=(h if rot else w) * d, h=(w if rot else h) * d, rot=rot, d=d))
    items.sort(key=lambda it: -it["h"])
    pad = pad_px / size

    def layout(scale):
        x = y = rowh = 0.0
        pos = []
        for it in items:
            w, h = it["w"] * scale + pad, it["h"] * scale + pad
            if x + w > 1.0:
                x, y, rowh = 0.0, y + rowh, 0.0
            pos.append((x, y))
            x += w
            rowh = max(rowh, h)
        return pos, y + rowh
    lo, hi = 1e-4, 50.0
    avail = 1.0 - strip
    for _ in range(40):
        mid = (lo + hi) / 2
        if layout(mid)[1] <= avail:
            lo = mid
        else:
            hi = mid
    pos, _ = layout(lo)
    for it, (px, py) in zip(items, pos):
        uv = it["uv"] - it["mn"]
        if it["rot"]:
            uv = np.stack([uv[:, 1], uv[:, 0]], axis=1)          # échange u/v (symétrie : sans conséquence pour une texture procédurale)
        uv = uv * it["d"] * lo
        for li, (u, v) in zip(it["loops"], uv):
            uvd[li].uv = (px + pad / 2 + u, strip + py + pad / 2 + v)
    return lo

def unwrap(kit, size, item_density=0.7):
    """Smart UV Project des faces non-swatch + UV des faces swatch (mèches, rivets) vers la bande de rampes."""
    obj = kit.mesh
    me = obj.data
    used = sorted({int(round(x)) for x in kit._swatch_regions})
    strip = (len(used) * SWATCH_ROW + 6) / size if used else 0.0
    bm = bmesh.new()
    bm.from_mesh(me)
    sw = bm.verts.layers.float["swatch"]
    n_sw = sum(1 for f in bm.faces if all(v[sw] > 0.5 for v in f.verts))
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for uv in list(me.uv_layers):
        me.uv_layers.remove(uv)
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(me)
    sw = bm.verts.layers.float["swatch"]
    bm.faces.ensure_lookup_table()
    bpy.ops.mesh.select_all(action="DESELECT")
    for f in bm.faces:
        f.select_set(not all(v[sw] > 0.5 for v in f.verts))
    bm.select_flush_mode()
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0.002, area_weight=0.9, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()                  # densité de texels homogène : le corps garde sa surface, les petits items rétrécissent
    bpy.ops.object.mode_set(mode="OBJECT")
    # remap des îlots dans [strip, 1] ; faces swatch : u = position le long de la mèche, v = ligne de la matière
    uvl = me.uv_layers[0]
    pack_islands(me, size, strip, item_density=item_density)
    reg = np.zeros(len(me.vertices))
    me.attributes["region"].data.foreach_get("value", reg)
    alo = np.zeros(len(me.vertices))
    me.attributes["along"].data.foreach_get("value", alo)
    swv = np.zeros(len(me.vertices))
    me.attributes["swatch"].data.foreach_get("value", swv)
    for poly in me.polygons:
        vs = poly.vertices
        is_sw = all(swv[v] > 0.5 for v in vs)
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            if is_sw:
                row = used.index(int(round(reg[vi])))
                uvl.data[li].uv = (0.02 + 0.96 * float(alo[vi]), (row * SWATCH_ROW + SWATCH_ROW / 2) / size)
    kit.swatch_rows = used
    kit.strip = strip
    kit._log(f"UV : {len(me.polygons) - n_sw} faces dépliées, {n_sw} faces swatch, bande {strip * size:.0f}px")


# ======================================================================================= cuisson
def _bake_pass(kit, kind, sources, target, size, mat, image, samples):
    for o in sources:
        for i in range(len(o.material_slots)):
            o.material_slots[i].material = mat
        if not o.material_slots:
            o.data.materials.append(mat)
    nt = target.data.materials[0].node_tree
    node = nt.nodes["_bakeimg"]
    node.image = image
    nt.nodes.active = node
    sc = bpy.context.scene
    sc.cycles.samples = samples
    bpy.ops.object.select_all(action="DESELECT")
    for o in sources:
        o.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    t0 = time.time()
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.06, max_ray_distance=0.0,
                        margin=14, margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
    kit._log(f"cuisson {kind}/{mat.name} {samples} éch. : {time.time() - t0:.1f} s")


def _read(image):
    w, h = image.size
    a = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[:, :, :3].copy()


def bake(kit, size=2048, outdir=None, name=None, ao_samples=48, grade=None):
    """Déplie `kit.mesh`, cuit l'atlas, compose, sauvegarde `<outdir>/<name>_albedo.png` (+ `_emit.png`), et pose
    le matériau final (1 Principled + atlas) sur le mesh. Renvoie les chemins."""
    grade = {**GRADE, **(grade or {})}
    name = name or kit.name
    outdir = outdir or os.path.join(mk.REPO, "assets-src", "bosses", name)
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.light_settings.distance = 0.45        # portée de l'AO cuite
    obj = kit.mesh
    unwrap(kit, size)
    # sources : H (corps) + copie des items non-swatch (pour que leur AO/usure/albédo se cuisent depuis eux-mêmes)
    sources = [kit.H]
    detcopy = _detail_copy(kit)
    if detcopy:
        sources.append(detcopy)
    # cible : matériau avec le nœud image
    m = bpy.data.materials.new("_bake_target")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    node = nt.nodes.new("ShaderNodeTexImage")
    node.name = "_bakeimg"
    obj.data.materials.clear()
    obj.data.materials.append(m)
    img = {k: bpy.data.images.new(f"_b_{k}", size, size, alpha=False, float_buffer=True) for k in ("albedo", "ao", "edge", "up", "emit")}
    for im in img.values():
        im.colorspace_settings.name = "Non-Color"
    alb = make_albedo_material(kit)
    _bake_pass(kit, "EMIT", sources, obj, size, alb, img["albedo"], 4)
    _bake_pass(kit, "EMIT", sources, obj, size, mat_edge(kit), img["edge"], 4)
    _bake_pass(kit, "EMIT", sources, obj, size, mat_up(kit), img["up"], 4)
    if any(s.get("emit") for s in kit.regions.values()):
        _bake_pass(kit, "EMIT", sources, obj, size, mat_emit(kit), img["emit"], 4)
    _bake_pass(kit, "AO", sources, obj, size, alb, img["ao"], ao_samples)
    A = _read(img["albedo"])
    AO = _read(img["ao"])[:, :, 0:1]
    EDGE = _read(img["edge"])[:, :, 0:1]
    UP = _read(img["up"])[:, :, 0:1]
    EM = _read(img["emit"])[:, :, 0:1]
    import json
    os.makedirs(mk.CACHE, exist_ok=True)
    np.savez_compressed(os.path.join(mk.CACHE, f"{name}_passes.npz"), A=A, AO=AO, EDGE=EDGE, UP=UP, EM=EM,
                        meta=json.dumps(dict(rows=kit.swatch_rows, regions=kit.regions, strip=kit.strip)))
    out = compose(kit, A, AO, EDGE, UP, grade)
    out = paint_swatches(kit, out, size, grade)
    path = os.path.join(outdir, f"{name}_albedo.png")
    save_srgb(out, path, grade["enc"])
    epath = None
    if EM.max() > 0:
        epath = os.path.join(outdir, f"{name}_emit.png")
        save_srgb(np.repeat(EM, 3, axis=2), epath)
    # nettoyage + matériau final
    for o in (detcopy,):
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    final_material(kit, path)
    kit._log(f"atlas {size}² -> {path}")
    return path, epath


def _detail_copy(kit):
    """Copie de kit.mesh réduite aux faces de détail non-swatch (les items) pour les cuire contre eux-mêmes."""
    me = kit.mesh.data
    itm = np.zeros(len(me.vertices))
    me.attributes["item"].data.foreach_get("value", itm)
    swv = np.zeros(len(me.vertices))
    me.attributes["swatch"].data.foreach_get("value", swv)
    if not np.any((itm >= 0) & (swv < 0.5)):
        return None
    c = kit.mesh.copy()
    c.data = me.copy()
    c.name = "_detcopy"
    c.parent = None
    c.modifiers.clear()
    bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new()
    bm.from_mesh(c.data)
    itl = bm.verts.layers.float["item"]
    swl = bm.verts.layers.float["swatch"]
    kill = [f for f in bm.faces if not all(v[itl] >= 0 and v[swl] < 0.5 for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(c.data)
    bm.free()
    for uv in list(c.data.uv_layers):
        c.data.uv_layers.remove(uv)
    c.data.materials.clear()
    return c


# ======================================================================================= composition
def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def hue_sat(rgb, hue_deg, sat):
    """Rotation de teinte + saturation (numpy, HSV). Sert à contrer la dérive du grade du jeu (ACES tire le orange vers le rose)."""
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    r, gch, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hr = ((gch - b) / np.where(m, d, 1)) % 6
    hg = (b - r) / np.where(m, d, 1) + 2
    hb = (r - gch) / np.where(m, d, 1) + 4
    h = np.where(mx == r, hr, np.where(mx == gch, hg, hb)) * m
    h = (h / 6.0 + hue_deg / 360.0) % 1.0
    sv = np.where(mx > 1e-6, d / np.where(mx > 1e-6, mx, 1), 0) * sat
    sv = np.clip(sv, 0, 1)
    k = h * 6.0
    i = np.floor(k).astype(int) % 6
    f = k - np.floor(k)
    p_, q_, t_ = mx * (1 - sv), mx * (1 - sv * f), mx * (1 - sv * (1 - f))
    out = np.stack([np.choose(i, [mx, q_, p_, p_, t_, mx]), np.choose(i, [t_, mx, mx, q_, p_, p_]), np.choose(i, [p_, p_, t_, mx, mx, q_])], axis=-1)
    return out


def compose(kit, A, AO, EDGE, UP, g):
    """Albédo linéaire x lumière peinte. Hue-shifted ramp : l'ombre tire vers le froid, la lumière vers le chaud."""
    ao = np.clip(AO, 0, 1)
    light = np.clip(ao * 0.62 + UP * 0.38, 0, 1)
    light = light * light * (3 - 2 * light)
    cool = np.array(g["cool"], dtype=np.float32)
    warm = np.array(g["warm"], dtype=np.float32)
    tint = cool + (warm - cool) * light
    out = A * tint
    # usure d'arête : éclaircit le bord (métal/cuir/peinture) sans toucher la peau
    wear = EDGE * 0.35
    out = out + (1.0 - out) * wear * np.array([1.0, 0.97, 0.9], dtype=np.float32)
    # compensation du grade du jeu : remonte les tons sombres (ACES + rampe toon les écrasent)
    out = out * g["boost"] * np.array(g.get("tint", (1, 1, 1)), dtype=np.float32)
    if g.get("hue") or g.get("sat", 1.0) != 1.0:
        out = hue_sat(np.clip(out, 0, 1), g.get("hue", 0.0), g.get("sat", 1.0)).astype(np.float32)
    out = g["lift"] + (1 - g["lift"]) * np.clip(out, 0, 1)
    out = np.power(np.clip(out, 0, 1), g["gamma"])
    return out


def recompose(name, outdir, grade=None):
    """Re-compose l'atlas depuis les passes cuites (npz) avec un autre grade : 1 s au lieu de 2 min. Renvoie le PNG."""
    import json
    z = np.load(os.path.join(mk.CACHE, f"{name}_passes.npz"))
    meta = json.loads(str(z["meta"]))
    g = {**GRADE, **(grade or {})}

    class K:
        pass
    k = K()
    k.swatch_rows = meta["rows"]
    k.regions = meta["regions"]
    out = compose(k, z["A"], z["AO"], z["EDGE"], z["UP"], g)
    size = out.shape[0]
    out = paint_swatches(k, out, size, g)
    path = os.path.join(outdir, f"{name}_albedo.png")
    save_srgb(out, path, g["enc"])
    return path


def paint_swatches(kit, img, size, g):
    """Bande de rampes (ombre -> base -> lumière) en bas de l'atlas, une ligne par matière utilisée par des items swatch."""
    for row, rid in enumerate(kit.swatch_rows):
        spec = next(s for s in kit.regions.values() if s["id"] == rid)
        cs, cm, cl = (np.array(hex_lin(c), dtype=np.float32) for c in spec["colors"])
        for x in range(size):
            t = x / (size - 1)
            col = cs + (cm - cs) * (t / 0.5) if t < 0.5 else cm + (cl - cm) * ((t - 0.5) / 0.5)
            col = col * np.array(g["warm"], dtype=np.float32) * 0.96 * g["boost"] * np.array(g.get("tint", (1, 1, 1)), dtype=np.float32)
            col = g["lift"] + (1 - g["lift"]) * np.clip(col, 0, 1)
            col = np.power(np.clip(col, 0, 1), g["gamma"])
            if g.get("hue") or g.get("sat", 1.0) != 1.0:
                col = hue_sat(col[None, :], g.get("hue", 0.0), g.get("sat", 1.0))[0]
            y0 = row * SWATCH_ROW
            img[y0:y0 + SWATCH_ROW, x, :] = col
    return img


def save_srgb(lin, path, enc=None):
    h, w = lin.shape[:2]
    s = srgb(lin) if enc is None or enc < 0.5 else np.power(np.clip(lin, 0, 1), enc)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = s
    im = bpy.data.images.new("_out", w, h, alpha=False)
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def final_material(kit, path):
    """Matériau du jeu : UN Principled + l'atlas (rugosité haute, pas de métal : le loader retoone de toute façon)."""
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "sRGB"
    img.name = f"{kit.name}_albedo"
    m = bpy.data.materials.new(f"{kit.name}_atlas")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    kit.mesh.data.materials.clear()
    kit.mesh.data.materials.append(m)
    kit.atlas_material = m
    return m


# ======================================================================================= vérification automatique
def verify(kit, size, max_tris=25000, max_materials=3, max_meshes=4):
    """Garde-fous (erreur = non fusionnable) : atlas, matériaux, triangles, normales vers l'extérieur, poids."""
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("_")]
    errs, rep = [], {}
    tris = 0
    mats = set()
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        for m in o.data.materials:
            mats.add(m.name)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        before = [f.normal.copy() for f in bm.faces]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        flipped = sum(1 for f, n in zip(bm.faces, before) if f.normal.dot(n) < 0)
        bm.free()
        rep[o.name] = dict(flipped=flipped, faces=len(o.data.polygons))
        if flipped > 0.01 * len(o.data.polygons):
            errs.append(f"{o.name}: {flipped} faces à normales inversées")
        gs = [g.name for g in o.vertex_groups]
        if not gs:
            errs.append(f"{o.name}: pas de poids")
    imgs = [i for i in bpy.data.images if i.name.endswith("_albedo")]
    if not imgs:
        errs.append("pas d'atlas")
    else:
        if imgs[0].size[0] != size:
            errs.append(f"atlas {imgs[0].size[0]} != {size}")
    if tris > max_tris:
        errs.append(f"{tris} triangles > {max_tris}")
    if len(mats) > max_materials:
        errs.append(f"{len(mats)} matériaux > {max_materials}")
    if len(meshes) > max_meshes:
        errs.append(f"{len(meshes)} meshes > {max_meshes}")
    print(f"[verify] {tris} tris, {len(mats)} matériau(x), {len(meshes)} mesh(es), flipped={rep}")
    if errs:
        raise SystemExit("VERIF ÉCHEC:\n" + "\n".join(errs))
    return tris
