"""Boite a outils de la piscine (#13) : accumulateur de maillage, materiaux image, UV par case, decalques.
Regle de livraison : chaque materiau est une couleur unie ou une image (terrain / props / decals), aucun shader procedural.
Le contour est une coque inversee (geometrie), le bevel est un modificateur de geometrie : tout est reproductible en jeu.
"""
import bpy, bmesh, math, os, json, random
from mathutils import Vector, Matrix, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
TEX = os.path.join(HERE, 'pool-tex')
LAY = json.load(open(os.path.join(TEX, 'layout.json')))
RNG = random.Random(13)

def configure(tex_dir, solids=None, glows=None, seed=None):
    """Pointe la boite a outils vers un autre jeu de textures (gym3-tex/...) et enregistre des couleurs unies ou des emissifs de plus.
    La piscine n'appelle pas cette fonction : son comportement ne change pas."""
    global TEX, LAY
    TEX = tex_dir; LAY = json.load(open(os.path.join(tex_dir, 'layout.json')))
    if solids: SOLIDS.update(solids)
    if glows: GLOWS.update(glows)
    if seed is not None: RNG.seed(seed)

def G(x, y, z):
    """Repere du jeu (x est, y haut, z nord) vers Blender : (x, -z, y)."""
    return Vector((x, -z, y))

INK = (0.026, 0.012, 0.006, 1)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)

# ------------------------------------------------------------------ materiaux
MATS = {}
IMGSIZE = {'terrain': 1024, 'props': 1024, 'decals': 1024, 'city': 1024, 'puddlemat': 1024, 'decals_glow': 1024, 'sky': 1024}

def img_mat(key, alpha=False, rough=0.88, spec=0.18, file=None, metallic=0.0):
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(os.path.join(TEX, (file or key) + '.png')); tx.interpolation = 'Linear'
    bs.inputs['Roughness'].default_value = rough
    if metallic: bs.inputs['Metallic'].default_value = metallic
    for n in ('Specular IOR Level', 'Specular'):
        if n in bs.inputs: bs.inputs[n].default_value = spec
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    if alpha:
        nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    nt.links.new(bs.outputs[0], out.inputs[0])
    MATS[key] = m; return m

def solid_mat(key, hexcol, rough=0.7):
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = srgb(hexcol); bs.inputs['Roughness'].default_value = rough
    nt.links.new(bs.outputs[0], out.inputs[0]); MATS[key] = m; return m

def image_glow_mat(key, file, strength=2.2, alpha=True):
    """Emissif a image (lune, ciel) : l'image porte la couleur, l'emission la fait briller."""
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(os.path.join(TEX, file + '.png')); tx.interpolation = 'Linear'; em.inputs['Strength'].default_value = strength
    nt.links.new(tx.outputs['Color'], em.inputs['Color'])
    if alpha:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(tx.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    else: nt.links.new(em.outputs[0], out.inputs[0])
    MATS[key] = m; return m

def glow_mat(key, hexcol, strength=6.0):
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb(hexcol); em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0]); MATS[key] = m; return m

def ink_mat():
    if 'ink' in MATS: return MATS['ink']
    m = bpy.data.materials.new('M_ink'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = INK
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    try: m.use_backface_culling_shadow = True
    except Exception: pass
    MATS['ink'] = m; return m

GLOWS = {'glow_warm': ('#FFC46B', 8.0), 'glow_cyan': ('#3FD8E0', 6.0), 'glow_white': ('#FFF6E6', 6.0),
         'glow_red': ('#FF5A3A', 5.0), 'glow_win': ('#FFD58A', 2.4)}
ALIAS = {'red': 'blue', 'navy': 'blue', 'fabric_red': 'fabric_teal', 'tile_e': 'tile_b', 'navy_b': 'navy', 'concrete_d': 'concrete_c'}
SPECIAL = set()
SOLIDS = {}

def resolve(surf):
    """nom de surface -> (cle de materiau, rect pixel (x,y,w,h) ou None)."""
    surf = ALIAS.get(surf, surf)
    if surf == 'puddle': return 'puddlemat', LAY['city']['puddle']
    if surf == 'moon_glow': return 'decals_glow', LAY['decals']['moon']
    for sheet in ('props', 'terrain', 'city', 'decals'):
        if surf in LAY[sheet]: return sheet, LAY[sheet][surf]
    if surf in SPECIAL: return surf, None
    if surf in GLOWS: return surf, None
    if surf in SOLIDS: return surf, None
    raise KeyError(surf)

def get_mat(key):
    if key == 'props': return img_mat('props', alpha=True)
    if key in ('terrain',): return img_mat('terrain')
    if key == 'decals': return img_mat('decals', alpha=True)
    if key == 'city': return img_mat('city')
    if key == 'puddlemat': return img_mat('puddlemat', file='city', rough=0.05, spec=0.9, metallic=0.25)
    if key == 'decals_glow': return image_glow_mat('decals_glow', 'decals', 2.2)
    if key == 'sky': return image_glow_mat('sky', 'sky', 1.0, alpha=False)
    if key in GLOWS: return glow_mat(key, *GLOWS[key])
    if key in SOLIDS: return solid_mat(key, SOLIDS[key])
    raise KeyError(key)

def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

# ------------------------------------------------------------------ accumulateur
def rot_m(rot):
    return Euler(rot, 'XYZ').to_matrix().to_4x4()

class Acc:
    """Accumule de la geometrie (coordonnees locales) ; build() en fait un objet."""
    def __init__(self):
        self.bm = bmesh.new(); self.uvl = self.bm.loops.layers.uv.new('UVMap')
        self.slots = []; self.nodes = {}

    def _slot(self, key):
        if key not in self.slots: self.slots.append(key)
        return self.slots.index(key)

    def _faces(self, verts):
        fs = set()
        for v in verts:
            for f in v.link_faces: fs.add(f)
        return fs

    def _uv_box(self, faces, surf, density=1.0):
        key, rect = resolve(surf); si = self._slot(key); self.bm.normal_update()
        W = IMGSIZE.get(key, 1024)
        for f in faces:
            f.material_index = si
            if rect is None:
                for l in f.loops: l[self.uvl].uv = (0.5, 0.5)
                continue
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            ia, ib = [(1, 2), (0, 2), (0, 1)][ax]
            pa = [l.vert.co[ia] * density for l in f.loops]; pb = [l.vert.co[ib] * density for l in f.loops]
            ea, eb = max(pa) - min(pa), max(pb) - min(pb)
            sc = min(1.0, 0.94 / max(ea, 1e-6), 0.94 / max(eb, 1e-6))
            oa = 0.03 + RNG.random() * max(0.0, 0.94 - ea * sc); ob = 0.03 + RNG.random() * max(0.0, 0.94 - eb * sc)
            for l, a, b in zip(f.loops, pa, pb):
                u = oa + (a - min(pa)) * sc; v = ob + (b - min(pb)) * sc
                x, y, w, h = rect
                l[self.uvl].uv = ((x + u * w) / W, 1 - (y + v * h) / W)

    def _place(self, verts, M):
        bmesh.ops.transform(self.bm, matrix=M, verts=verts)

    # -------- primitives
    def box(self, size, loc, surf, rot=(0, 0, 0), density=1.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        S = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
        self._place(r['verts'], Matrix.Translation(loc) @ rot_m(rot) @ S)
        self._uv_box(self._faces(r['verts']), surf, density); return self

    def cyl(self, r1, r2, h, loc, surf, rot=(0, 0, 0), seg=14, caps=True, density=1.0, cap_surf=None):
        r = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
        self._place(r['verts'], Matrix.Translation(loc) @ rot_m(rot))
        fs = self._faces(r['verts'])
        self._uv_box(fs, surf, density)
        if cap_surf:
            caps_ = [f for f in fs if abs(f.normal.z if rot == (0, 0, 0) else 0) > 0.99]
            if caps_: self._uv_box(caps_, cap_surf, density)
        return self

    def sphere(self, radii, loc, surf, rot=(0, 0, 0), seg=14, rings=9, density=1.0):
        rx, ry, rz = radii if isinstance(radii, (tuple, list)) else (radii,) * 3
        r = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=1.0)
        S = Matrix.Diagonal((rx, ry, rz, 1.0))
        self._place(r['verts'], Matrix.Translation(loc) @ rot_m(rot) @ S)
        self._uv_box(self._faces(r['verts']), surf, density); return self

    def tube(self, a, b, r, surf, seg=6, caps=True, r2=None, density=1.0):
        a, b = Vector(a), Vector(b); d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        res = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        self._place(res['verts'], Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())
        self._uv_box(self._faces(res['verts']), surf, density); return self

    def polytube(self, pts, r, surf, sides=6, density=1.0):
        for p, q in zip(pts[:-1], pts[1:]):
            if (Vector(q) - Vector(p)).length > 1e-4: self.tube(p, q, r, surf, seg=sides, caps=False, density=density)
        return self

    def cone(self, r, h, loc, surf, rot=(0, 0, 0), seg=14, r2=0.0):
        return self.cyl(r, r2, h, loc, surf, rot=rot, seg=seg)

    def torus(self, R, r, loc, surf_fn, rot=(0, 0, 0), seg=18, rseg=7, density=1.0):
        """Anneau : surf_fn(angle_deg) -> nom de surface (pour les bouees rouges et blanches)."""
        M = Matrix.Translation(loc) @ rot_m(rot)
        vs = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; row = []
            for j in range(rseg):
                b = 2 * math.pi * j / rseg
                row.append(self.bm.verts.new(M @ Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))))
            vs.append(row)
        for i in range(seg):
            groups = {}
            for j in range(rseg):
                f = self.bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % rseg], vs[i][(j + 1) % rseg]))
                groups.setdefault(surf_fn(360 * (i + 0.5) / seg), []).append(f)
            for s_, fl in groups.items(): self._uv_box(fl, s_, density)
        return self

    def poly(self, pts, surf, density=1.0, double=False):
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs); fs = [f]
        if double: fs.append(self.bm.faces.new([self.bm.verts.new(Vector(p)) for p in pts[::-1]]))
        self._uv_box(fs, surf, density); return self

    def quad_uv(self, pts, surf, uvs, flip=False):
        """Quad avec UV explicites (uvs en 0..1 dans la case ou le decalque). pts dans l'ordre bl, br, tr, tl."""
        key, rect = resolve(surf); si = self._slot(key); W = IMGSIZE.get(key, 1024)
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs if not flip else vs[::-1]); f.material_index = si
        x, y, w, h = rect
        uu = uvs if not flip else uvs[::-1]
        for l, (u, v) in zip(f.loops, uu): l[self.uvl].uv = ((x + u * w) / W, 1 - (y + v * h) / W)
        return f

    def decal(self, name, center, width, height, face, up=(0, 0, 1), off=0.004, double=False):
        """Quad portant le decalque `name` (alpha). face = vers le spectateur."""
        key, rect = resolve(name)
        face = Vector(face).normalized(); upv = Vector(up).normalized()
        right = upv.cross(face).normalized(); upt = face.cross(right).normalized()
        c = Vector(center) + face * off
        bl = c - right * width / 2 - upt * height / 2; br = c + right * width / 2 - upt * height / 2
        tr = c + right * width / 2 + upt * height / 2; tl = c - right * width / 2 + upt * height / 2
        self.quad_uv([bl, br, tr, tl], name, [(0, 1), (1, 1), (1, 0), (0, 0)])
        if double:
            c2 = Vector(center) - face * off
            bl, br, tr, tl = [c2 - right * width / 2 - upt * height / 2, c2 + right * width / 2 - upt * height / 2,
                              c2 + right * width / 2 + upt * height / 2, c2 - right * width / 2 + upt * height / 2]
            self.quad_uv([br, bl, tl, tr], name, [(1, 1), (0, 1), (0, 0), (1, 0)])
        return self

    def tilequad(self, pts, surf, u_len=1.0, v_len=1.0, rot90=0, flip=False, lat=None):
        """Quad de terrain : pts bl, br, tr, tl ; u_len/v_len = taille en m (la case entiere = 1 m) ; rot/flip aleatoires."""
        u0 = 0.0; v0 = 0.0
        uvs = [(0, v_len), (u_len, v_len), (u_len, 0), (0, 0)]
        uvs = [(u, v) for (u, v) in uvs]
        # decalage dans la case + quart de tour + miroir pour casser la repetition (les joints restent alignes)
        k = rot90 % 4
        c = [(u - 0.5, v - 0.5) for u, v in [(0, 1), (1, 1), (1, 0), (0, 0)]]
        for _ in range(k): c = [(-v, u) for u, v in c]
        if flip: c = [(-u, v) for u, v in c]
        base = [(u + 0.5, v + 0.5) for u, v in c]
        # partie de case utilisee si le quad est plus petit qu'1 m
        uvs = [(bu * u_len, bv * v_len) for bu, bv in base]
        uvs = [(0.014 + u * 0.972, 0.014 + v * 0.972) for u, v in uvs]
        return self.quad_uv(pts, surf, uvs)

    # -------- sortie
    def build(self, name, loc=(0, 0, 0), yaw=0.0, rot=None, coll='Static', kind=None, mass=None, collider=None, bevel=0.0,
              outline=0.0, smooth=True, parent=None, bseg=2):
        me = bpy.data.meshes.new(name); self.bm.normal_update(); self.bm.to_mesh(me); self.bm.free()
        ob = bpy.data.objects.new(name, me)
        for k in self.slots: me.materials.append(get_mat(k))
        if not self.slots: me.materials.append(get_mat('props'))
        ob.location = loc; ob.rotation_euler = rot if rot is not None else (0, 0, yaw)
        collection(coll).objects.link(ob)
        for p in me.polygons: p.use_smooth = smooth
        if bevel:
            b = ob.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = bseg; b.limit_method = 'ANGLE'
            b.angle_limit = math.radians(35); b.harden_normals = True; b.use_clamp_overlap = True
            wn = ob.modifiers.new('WNormal', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
        if outline:
            me.materials.append(ink_mat())
            s = ob.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = outline; s.offset = 1
            s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(me.materials) - 1
        if kind:
            ob.name = f'{kind}_{name}'
            if mass is not None: ob['mass'] = float(mass)
            if collider: ob['collider'] = collider
        if parent: ob.parent = parent
        return ob

def empty(name, loc, kind=None, mass=None, collider=None, coll='Static'):
    e = bpy.data.objects.new(f'{kind}_{name}' if kind else name, None); e.location = loc; e.empty_display_size = 0.4
    if mass is not None: e['mass'] = float(mass)
    if collider: e['collider'] = collider
    collection(coll).objects.link(e); return e

def stats():
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0; per = {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        if o.users_collection and o.users_collection[0].name in ('Fighters', 'Ghost'): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        t = sum(len(p.vertices) - 2 for p in me.polygons); tris += t; per[o.name] = t
        ev.to_mesh_clear()
    return tris, per


# ------------------------------------------------------------------ aides de scene partagees (gymnase ; la piscine garde ses copies dans pool.py)
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for coll_ in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for d in list(coll_): coll_.remove(d)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    MATS.clear()

def light(name, kind, loc, energy, color, target=None, size=None, spot=None, blend=0.5, rot=None, shadow=True, parent=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'SPOT': d.spot_size = math.radians(spot or 60); d.spot_blend = blend; d.shadow_soft_size = size or 0.3
    if kind == 'AREA': d.size = size or 3
    if kind == 'POINT': d.shadow_soft_size = size or 0.2
    if kind == 'SUN': d.angle = math.radians(size or 8)
    d.use_shadow = shadow
    ob = bpy.data.objects.new(name, d); ob.location = loc; collection('Lights').objects.link(ob)
    if target is not None:
        dv = Vector(target) - Vector(loc); ob.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    if rot: ob.rotation_euler = rot
    return ob

CAM = dict(dist=6.5, h=3.6, lat=2.0, aim=0.62, aimh=-0.4, fov=45)

def make_cam(name, loc, look, W, H, fov=45, ortho=None):
    cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; d = Vector(look) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov); cd.clip_end = 400
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho; cd.sensor_fit = 'HORIZONTAL'
    return ob

def game_cam_pos(P, O):
    """Position de la camera du jeu (6,5 m derriere le joueur, 3,6 m plus haut, 2 m sur le cote) et point vise, en repere jeu."""
    P = Vector(P); O = Vector(O)
    f = Vector((O.x - P.x, 0, O.z - P.z)); f.normalize()
    right = Vector((-f.z, 0, f.x))
    cam = P - f * CAM['dist'] + right * CAM['lat'] + Vector((0, CAM['h'], 0))
    aim = P.lerp(O, CAM['aim']); aim.y = P.y + CAM['aimh']
    return cam, aim

def game_cam(name, P, O, W, H):
    cam, aim = game_cam_pos(P, O)
    return make_cam(name, G(*cam), G(*aim), W, H, CAM['fov'])

def fighter(name, hexkey, yaw, bulk=1.0):
    """Mannequin de 1,8 m (collection Fighters, exclue des mesures)."""
    A = Acc(); s = bulk; body = hexkey
    for sx in (-1, 1):
        A.box((0.22 * s, 0.24 * s, 0.52), (0, sx * 0.15 * s, 0.26), body)
        A.box((0.15 * s, 0.15 * s, 0.5 * s), (0, sx * 0.40 * s, 0.82), body)
    A.box((0.36 * s, 0.56 * s, 0.56), (0, 0, 0.8), body)
    A.sphere((0.36, 0.38, 0.38), (0, 0, 1.42), 'fighter_skin')
    for sx in (-1, 1): A.sphere((0.045, 0.045, 0.07), (0.33, sx * 0.13, 1.47), 'fighter_dark', seg=8, rings=6)
    o = A.build(name, coll='Fighters', bevel=0.03, outline=0.022, bseg=2)
    o.rotation_euler = (0, 0, yaw); return o

def place(ob, P, face):
    """Pose un mannequin au point P (x, y, z jeu), regardant vers le point `face` (x, z jeu)."""
    ob.location = G(*P); d = Vector((face[0] - P[0], -(face[1] - P[2]), 0)); ob.rotation_euler = (0, 0, math.atan2(d.y, d.x))

def setup_render(W, H, samples=48, exposure=-0.2):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = exposure
    try:
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_raytracing = False
    except Exception: pass

def render(cam, path, W, H, samples=48, exposure=-0.2):
    sc = bpy.context.scene; setup_render(W, H, samples, exposure); sc.camera = cam; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
