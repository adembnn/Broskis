"""Atlas peint de Gary (fiche #16) : texture_bake.py étendu, sans le modifier.

Ajouts par rapport à texture_bake.bake :
  * sources de cuisson supplémentaires (les têtes lisses ont leur propre peau haute définition) et pièces exclues de la
    copie des détails (sinon la tête basse définition se cuirait contre elle-même, aux frontières de couleur crénelées) ;
  * DÉCALQUES de texte peints (UNPAID SINCE MARCH, PAY ME NIGEL, 00, STAFF...) : un masque de texte rastérisé en numpy
    depuis une police Windows, projeté à plat en coordonnées d'objet, limité à une matière (région) et à une profondeur.
"""
import bpy, math, os, time
import numpy as np
from mathutils import Vector

import model_kit as mk
import texture_bake as tb


# ======================================================================================= texte -> masque (numpy)
def text_mask(text, font_path, px_w=512, aspect=4.0, margin=0.05, ss=3, outline_px=0):
    """Rastérise `text` (une ou plusieurs lignes, centrées) dans un masque float (h, w), 1 = encre. Renvoie (mask, outline)."""
    W, Hh = px_w * ss, max(8, int(px_w / aspect)) * ss
    cu = bpy.data.curves.new("_txt", "FONT")
    cu.body = text
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_line = 0.9
    try:
        cu.font = bpy.data.fonts.load(font_path, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new("_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    V = np.array([v.co[:2] for v in me.vertices], dtype=np.float64)
    T = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64)
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    lo, hi = V.min(axis=0), V.max(axis=0)
    span = hi - lo
    sc = min(W * (1 - 2 * margin) / span[0], Hh * (1 - 2 * margin) / span[1])
    P = (V - (lo + hi) / 2) * sc + np.array([W / 2, Hh / 2])
    img = np.zeros((Hh, W), dtype=np.float32)
    for a, b, c in T:
        A, B_, C = P[a], P[b], P[c]
        x0, x1 = int(max(0, np.floor(min(A[0], B_[0], C[0])))), int(min(W - 1, np.ceil(max(A[0], B_[0], C[0]))))
        y0, y1 = int(max(0, np.floor(min(A[1], B_[1], C[1])))), int(min(Hh - 1, np.ceil(max(A[1], B_[1], C[1]))))
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (B_[1] - C[1]) * (A[0] - C[0]) + (C[0] - B_[0]) * (A[1] - C[1])
        if abs(d) < 1e-12:
            continue
        l1 = ((B_[1] - C[1]) * (xs - C[0]) + (C[0] - B_[0]) * (ys - C[1])) / d
        l2 = ((C[1] - A[1]) * (xs - C[0]) + (A[0] - C[0]) * (ys - C[1])) / d
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
        img[y0:y1 + 1, x0:x1 + 1] = np.maximum(img[y0:y1 + 1, x0:x1 + 1], inside.astype(np.float32))
    out = None
    if outline_px:
        k = outline_px * ss
        dil = img.copy()
        for dy in range(-k, k + 1, max(1, k // 3)):
            for dx in range(-k, k + 1, max(1, k // 3)):
                if dx * dx + dy * dy <= k * k:
                    dil = np.maximum(dil, np.roll(np.roll(img, dy, axis=0), dx, axis=1))
        out = dil
    down = lambda m: m.reshape(Hh // ss, ss, W // ss, ss).mean(axis=(1, 3))
    return down(img), (down(out) if out is not None else None)


def mask_image(name, mask):
    h, w = mask.shape
    im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    rgba = np.zeros((h, w, 4), dtype=np.float32)
    rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = mask
    rgba[..., 3] = mask
    im.pixels.foreach_set(rgba.ravel())
    return im


class Decal:
    """Texte projeté à plat : centre c, axe horizontal ux (droite du lecteur), axe haut uy, taille (w, h) en unités du rig,
    profondeur acceptée [dmin, dmax] le long de n = ux × uy (vers le lecteur), limité à la région `region`."""

    def __init__(self, text, font, c, ux, uy, w, h, color, region, dmin=-0.05, dmax=0.05, outline=None, outline_px=0, px=512):
        self.text, self.font = text, font
        self.c, self.ux, self.uy = Vector(c), Vector(ux).normalized(), Vector(uy).normalized()
        self.n = self.uy.cross(self.ux).normalized() * -1      # vers le lecteur
        self.w, self.h = w, h
        self.color, self.region = color, region
        self.dmin, self.dmax = dmin, dmax
        self.outline, self.outline_px, self.px = outline, outline_px, px


def _decal_nodes(b, kit, tc, cur, masks, dc, idx):
    m, ol = text_mask(dc.text, dc.font, px_w=dc.px, aspect=dc.w / dc.h, outline_px=dc.outline_px)
    imgs = [(mask_image(f"_decal{idx}", m), dc.color)]
    if ol is not None and dc.outline:
        imgs.insert(0, (mask_image(f"_decal{idx}o", ol), dc.outline))
    vm = lambda op, a, v: _vmath(b, op, a, v)
    d = vm("SUBTRACT", tc, tuple(dc.c))
    u = b.math("ADD", b.math("DIVIDE", vm("DOT_PRODUCT", d, tuple(dc.ux)), dc.w), 0.5)
    v = b.math("ADD", b.math("DIVIDE", vm("DOT_PRODUCT", d, tuple(dc.uy)), dc.h), 0.5)
    dep = vm("DOT_PRODUCT", d, tuple(dc.n))
    win = b.math("MULTIPLY", b.math("GREATER_THAN", dep, dc.dmin), b.math("LESS_THAN", dep, dc.dmax))
    rmask = b.math("MULTIPLY", b.math("SUBTRACT", masks[kit.rid(dc.region)], 0.3), 2.5, clamp=True)
    win = b.math("MULTIPLY", win, rmask)
    cx = b.n("ShaderNodeCombineXYZ")
    b.link(u, cx.inputs[0])
    b.link(v, cx.inputs[1])
    for im, col in imgs:
        t = b.n("ShaderNodeTexImage")
        t.image = im
        t.extension = "CLIP"
        t.interpolation = "Linear"
        b.link(cx.outputs[0], t.inputs["Vector"])
        a = b.math("MULTIPLY", t.outputs["Alpha"], win)
        cur = b.mix(a, cur, tb.hex_lin(col))
    return cur


def _vmath(b, op, a, v):
    n = b.n("ShaderNodeVectorMath", operation=op)
    b.link(a, n.inputs[0])
    n.inputs[1].default_value = v
    return n.outputs["Value"] if op == "DOT_PRODUCT" else n.outputs["Vector"]


def make_albedo_material(kit, decals, tone=None):
    """tone = None : matières procédurales (texture_bake) ; 0/1/2 : APLAT de la teinte ombre/base/lumière (atlas « cel peint »)."""
    m, b = tb._mat("_bake_albedo" if tone is None else f"_bake_flat{tone}")
    nt = m.node_tree
    tc = b.n("ShaderNodeTexCoord").outputs["Object"]
    masks = tb._region_masks(b, nt)
    col = (0.5, 0.5, 0.5)
    cur = b.mix(0.0, col, col)
    for name, spec in kit.regions.items():
        rc = tb.region_color(b, spec, tc) if tone is None else b.mix(0.0, tb.hex_lin(spec["colors"][tone]), tb.hex_lin(spec["colors"][tone]))
        mask = b.math("MULTIPLY", b.math("SUBTRACT", masks[spec["id"]], 0.3), 2.5, clamp=True)
        cur = b.mix(mask, cur, rc)
    for i, dc in enumerate(decals):
        cur = _decal_nodes(b, kit, tc, cur, masks, dc, i)
    tb._emit_out(nt, b, cur)
    return m


# ======================================================================================= cuisson (copie de texture_bake.bake + sources/exclusions/décalques)
def _detail_copy(kit, skip_items):
    me = kit.mesh.data
    itm = np.zeros(len(me.vertices))
    me.attributes["item"].data.foreach_get("value", itm)
    swv = np.zeros(len(me.vertices))
    me.attributes["swatch"].data.foreach_get("value", swv)
    c = kit.mesh.copy()
    c.data = me.copy()
    c.name = "_detcopy"
    c.parent = None
    c.modifiers.clear()
    bpy.context.scene.collection.objects.link(c)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(c.data)
    itl = bm.verts.layers.float["item"]
    swl = bm.verts.layers.float["swatch"]
    kill = [f for f in bm.faces if not all(v[itl] >= 0 and v[swl] < 0.5 and int(round(v[itl])) not in skip_items for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(c.data)
    bm.free()
    for uv in list(c.data.uv_layers):
        c.data.uv_layers.remove(uv)
    c.data.materials.clear()
    c.vertex_groups.clear()
    return c


def bake(kit, size, outdir, name, extra_sources=(), skip_items=(), decals=(), ao_samples=48, grade=None):
    grade = {**tb.GRADE, **(grade or {})}
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.light_settings.distance = 0.45
    obj = kit.mesh
    tb.unwrap(kit, size)
    sources = [kit.H] + list(extra_sources)
    for s in extra_sources:
        s.hide_render = False
    detcopy = _detail_copy(kit, set(skip_items))
    sources.append(detcopy)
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
    img.update({k: bpy.data.images.new(f"_b_{k}", size, size, alpha=False, float_buffer=True) for k in ("t0", "t1", "t2")})
    for k in ("t0", "t1", "t2"):
        img[k].colorspace_settings.name = "Non-Color"
    alb = make_albedo_material(kit, decals)
    tb._bake_pass(kit, "EMIT", sources, obj, size, alb, img["albedo"], 4)
    for k in range(3):
        tb._bake_pass(kit, "EMIT", sources, obj, size, make_albedo_material(kit, decals, tone=k), img[f"t{k}"], 4)
    tb._bake_pass(kit, "EMIT", sources, obj, size, tb.mat_edge(kit), img["edge"], 4)
    tb._bake_pass(kit, "EMIT", sources, obj, size, tb.mat_up(kit), img["up"], 4)
    tb._bake_pass(kit, "EMIT", sources, obj, size, tb.mat_emit(kit), img["emit"], 4)
    tb._bake_pass(kit, "AO", sources, obj, size, alb, img["ao"], ao_samples)
    A = tb._read(img["albedo"])
    AO = tb._read(img["ao"])[:, :, 0:1]
    EDGE = tb._read(img["edge"])[:, :, 0:1]
    UP = tb._read(img["up"])[:, :, 0:1]
    EM = tb._read(img["emit"])[:, :, 0:1]
    import json
    os.makedirs(mk.CACHE, exist_ok=True)
    TONES = np.stack([tb._read(img[f"t{k}"]) for k in range(3)])
    np.savez_compressed(os.path.join(mk.CACHE, f"{name}_passes.npz"), A=A, AO=AO, EDGE=EDGE, UP=UP, EM=EM, TONES=TONES,
                        meta=json.dumps(dict(rows=kit.swatch_rows, regions=kit.regions, strip=kit.strip)))
    out = compose_cel(TONES, AO, EDGE, UP, EM, grade)
    out = tb.paint_swatches(kit, out, size, grade)
    path = os.path.join(outdir, f"{name}_albedo.png")
    tb.save_srgb(out, path, grade["enc"])
    bpy.data.objects.remove(detcopy, do_unlink=True)
    for s in extra_sources:
        s.hide_render = True
    tb.final_material(kit, path)
    kit._log(f"atlas {size}² -> {path}")
    return path


def compose(kit, A, AO, EDGE, UP, EM, g):
    """texture_bake.compose + les zones émissives (lentilles) restent claires : pas d'AO ni d'ombre froide (le moteur ignore
    les cartes d'émission : la lentille doit être la valeur la plus claire de l'albédo)."""
    out = tb.compose(kit, A, AO, EDGE, UP, g)
    lit = np.clip(A * np.array(g["warm"], dtype=np.float32) * 1.12, 0, 1)
    lit = tb.hue_sat(lit, g.get("hue", 0.0) * 0.5, 1.0).astype(np.float32)
    em = np.clip(EM, 0, 1)
    return out * (1 - em) + lit * em


CEL = dict(shadow_ao=0.60, light_up=0.80, light_ao=0.86, edge=0.80, edge_mix=0.45, soft=0.04)


def compose_cel(T, AO, EDGE, UP, EM, g):
    """Atlas « cel peint » (direction du concept) : aplats de couleur, 2 à 3 bandes nettes, aucun grain ni saleté.
    T[0..2] = aplat ombre / base / lumière de chaque matière ; l'ombre peinte ne va que dans les creux (AO bas),
    la lumière sur les surfaces tournées vers le haut et dégagées ; quelques arêtes franches éclaircies (éraflures)."""
    c = CEL
    sm = lambda x, a: np.clip((x - (a - c["soft"])) / (2 * c["soft"]), 0, 1)
    def blur(x, r, n=2):                       # flou de boîte séparable : l'AO cuite à 48 échantillons est granuleuse
        for _ in range(n):
            for ax in (0, 1):
                p = np.pad(x, [(r + 1, r) if a == ax else (0, 0) for a in range(x.ndim)], mode="edge")
                cs = np.cumsum(p, axis=ax)
                x = (np.take(cs, range(2 * r + 1, cs.shape[ax]), axis=ax) - np.take(cs, range(0, cs.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
        return x
    ao, up, ed = blur(AO[..., :1], c.get("blur", 3)), blur(UP[..., :1], 2), EDGE[..., :1]
    shadow = 1 - sm(ao, c["shadow_ao"])
    light = sm(up, c["light_up"]) * sm(ao, c["light_ao"])
    out = T[1] * (1 - shadow) + T[0] * shadow
    out = out * (1 - light) + T[2] * light
    edge = sm(ed, c["edge"]) * c["edge_mix"]
    out = out * (1 - edge) + T[2] * edge
    out = out * g["boost"] * np.array(g.get("tint", (1, 1, 1)), dtype=np.float32)
    if g.get("hue") or g.get("sat", 1.0) != 1.0:
        out = tb.hue_sat(np.clip(out, 0, 1), g.get("hue", 0.0), g.get("sat", 1.0)).astype(np.float32)
    em = np.clip(EM, 0, 1)
    out = out * (1 - em) + np.clip(T[2] * 1.1, 0, 1) * em
    return np.clip(out, 0, 1)


def recompose(kit_like, name, outdir, grade=None):
    import json
    z = np.load(os.path.join(mk.CACHE, f"{name}_passes.npz"))
    meta = json.loads(str(z["meta"]))
    g = {**tb.GRADE, **(grade or {})}

    class K:
        pass
    k = K()
    k.swatch_rows, k.regions = meta["rows"], meta["regions"]
    out = compose_cel(z["TONES"], z["AO"], z["EDGE"], z["UP"], z["EM"], g) if "TONES" in z else compose(k, z["A"], z["AO"], z["EDGE"], z["UP"], z["EM"], g)
    out = tb.paint_swatches(k, out, out.shape[0], g)
    path = os.path.join(outdir, f"{name}_albedo.png")
    tb.save_srgb(out, path, g["enc"])
    return path
