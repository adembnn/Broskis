"""Les 4 bots du chapitre 2 + le heros dans la scene de la piscine, avec les couleurs CHOISIES par Adem (option B de reports/arenes-v1/style/planche-bots-ABC.png) :
Charger #6F6A64 (signal vert acide), Shooter #2C2927 (signal creme), Heavy #151312 (signal menthe), Lobber #4A4541 (signal blanc).
Reprend pool_bots_abc.py (option B seule, sans A ni C) ; le contour d'encre vient de pool.character() (coque soudee *_ink), donc plus de weld_char a refaire.
Le bouclier noir du Heavy porte un LISERE menthe (un anneau de la couleur du signal autour du disque noir) pour se lire comme un objet et non comme un trou.
Usage : bots = pool_bots.build(D, ns)   -> dict(hero=racine, charger=..., shooter=..., heavy=..., lobber=...)   (D = dictionnaire de pool_density, ns = dictionnaire de pool.py)
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

HERO = '#A8400A'
SPEC = dict(charger=dict(main='#6F6A64', metal='#B9E21F', acc='#B9E21F'), shooter=dict(main='#2C2927', metal='#F6E4B0', acc='#F6E4B0'),
            heavy=dict(main='#151312', metal='#7FE0B0', acc='#151312', acc2='#7FE0B0'), lobber=dict(main='#4A4541', metal='#F2F2F2', acc='#26211F', acc2='#F2F2F2'))
BODY = dict(charger=dict(model='rogue_hooded', h=1.45, wx=1.0, action='run', frame=6), shooter=dict(model='mage', h=2.0, wx=0.85, action='cast', frame=4),
            heavy=dict(model='barbarian', h=2.4, wx=1.3, action='idle', frame=0), lobber=dict(model='skeleton_mage', h=1.8, wx=1.0, action='idle', frame=0))

def recolor(hexc, a, spec):
    """3 bandes plates par case (eclat, base, ombre) : peau, cuir, or, blanc et sombre gardent leur identite ; le tissu sature prend spec['main'], le metal / gris prend spec['metal']."""
    out = a.copy(); tc = hexc(spec['main']); mc = hexc(spec['metal']) if spec.get('metal') else None
    def hsv(c):
        mx, mn = float(c.max()), float(c.min()); d = mx - mn; s = d / mx if mx > 0 else 0.0
        if d == 0: return 0.0, s, mx
        r, g, b = c; h = (((g - b) / d) % 6 if mx == r else ((b - r) / d + 2 if mx == g else (r - g) / d + 4)) * 60; return h, s, mx
    for r in range(4):
        for c in range(8):
            x0, y0 = c * 128, r * 256; blk = a[y0:y0 + 256, x0:x0 + 128, :3]; base = blk[128, 40].copy(); h, s, v = hsv(base)
            skin = 8 <= h <= 42 and 0.12 <= s <= 0.55 and v >= 0.70; brown = 5 <= h <= 45 and s >= 0.25 and v < 0.70; gold = 38 <= h <= 62 and s >= 0.55 and v >= 0.6
            if s >= 0.30 and not (skin or brown or gold): base = tc.copy()
            elif mc is not None and s < 0.30 and 0.28 <= v < 0.95: base = mc.copy()
            elif v < 0.28: base = np.clip(base + (0.30 - v) * 0.8, 0, 1)
            hi = np.clip(base + np.maximum((1 - base) * 0.34, 0.11), 0, 1); sh = np.clip(base * 0.64, 0, 1)
            out[y0:y0 + 86, x0:x0 + 128, :3] = hi; out[y0 + 86:y0 + 171, x0:x0 + 128, :3] = base; out[y0 + 171:y0 + 256, x0:x0 + 128, :3] = sh
    return out

def _image(px, name):
    h, w = px.shape[:2]; img = bpy.data.images.new(name, w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(np.ascontiguousarray(np.dstack([px[..., :3], np.ones((h, w), np.float32)])[::-1]).ravel()); img.pack(); return img

def bot_mat(hexc, objs, spec, key):
    src = None
    for o in objs:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree:
            for n in o.data.materials[0].node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and (src is None or 'Head' in o.name or 'Skull' in o.name): src = n.image
    w, h = src.size; px = np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    m = bpy.data.materials.new('M_bot_' + key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.8
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bs.inputs: bs.inputs[n_].default_value = 0.0
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = _image(recolor(hexc, px, spec), 'bot_%s' % key); t.interpolation = 'Closest'
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], out.inputs[0]); return m

def prop(ns, root, name, kind, color, loc_m, size_m, rot=(0, 0, 0)):
    """Accessoire a contour d'encre. kind : sphere (rayon) | cone (r, h) | disc (r, epaisseur ; axe = y). loc_m : metres depuis les pieds, x = droite, y = arriere (devant = -y), z = haut."""
    bm = bmesh.new()
    if kind == 'sphere': bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=size_m[0])
    elif kind == 'cone': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=size_m[0], radius2=0.0, depth=size_m[1])
    elif kind == 'disc':
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=size_m[0], radius2=size_m[0], depth=size_m[1])
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = (kind == 'sphere')
    m = bpy.data.materials.new('M_' + name); m.use_nodes = True; bsd = m.node_tree.nodes['Principled BSDF']
    bsd.inputs['Base Color'].default_value = ns['srgb'](color); bsd.inputs['Roughness'].default_value = 0.8
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bsd.inputs: bsd.inputs[n_].default_value = 0.0
    me.materials.append(m); me.materials.append(ns['ink_mat']())
    ob = bpy.data.objects.new(name, me); ns['collection']('Fighters').objects.link(ob)
    s = ob.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = 0.04; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = 1
    ob.parent = root; sx, sy, sz = root.scale; ob.location = (loc_m[0] / sx, loc_m[1] / sy, loc_m[2] / sz); ob.rotation_euler = rot
    return ob

def accessories(ns, root, typ, spec, h, wx):
    acc, acc2 = spec.get('acc', '#2B2927'), spec.get('acc2', '#FFFFFF')
    if typ == 'heavy':
        prop(ns, root, 'bouclier_lisere', 'disc', acc2, (-0.62 * wx, -0.55, 1.15), (0.66, 0.10))          # lisere clair : anneau menthe de 8 cm autour du disque noir
        prop(ns, root, 'bouclier', 'disc', acc, (-0.62 * wx, -0.55, 1.15), (0.55, 0.17))
        prop(ns, root, 'bouclier_umbo', 'sphere', acc2, (-0.62 * wx, -0.66, 1.15), (0.17,))
    elif typ == 'lobber':
        prop(ns, root, 'bombe', 'sphere', acc, (0.40, -0.45, 0.95), (0.23,)); prop(ns, root, 'meche', 'cone', acc2, (0.40, -0.45, 1.24), (0.05, 0.16))

def build(D, ns, hero_h=1.8):
    """Construit le heros et les 4 bots (hors positionnement). Retourne dict nom -> racine."""
    hexc = D['hexc']; character = ns['character']; cur = {}; KEEP0 = ns['KEEP']; KEEP_SKEL = tuple(KEEP0) + ('Skull', 'Jaw', 'Eyes')
    def tcm(objs, tint):
        if cur['key'] == 'hero': return D['char_mat_v4'](ns, objs, tint)
        cur['head'] = bot_mat(hexc, objs, dict(cur['spec'], metal=None), cur['key'] + '_tete'); return bot_mat(hexc, objs, cur['spec'], cur['key'])
    ns['tinted_char_mat'] = tcm
    cur.update(key='hero', spec=None); roots = dict(hero=character('knight', HERO, hero_h, 'idle'))
    for typ, b in BODY.items():
        cur.update(key=typ, spec=SPEC[typ]); ns['KEEP'] = KEEP_SKEL if b['model'].startswith('skeleton') else KEEP0
        r = character(b['model'], '#000000', b['h'], b['action'], b['frame'])
        for c in r.children:
            if 'Head' in c.name and c.type == 'MESH' and not c.name.endswith('_ink'): c.data.materials[0] = cur['head']
        k = r.scale[0]; r.scale = (k * b['wx'], k, k); accessories(ns, r, typ, SPEC[typ], b['h'], b['wx']); roots[typ] = r
    ns['KEEP'] = KEEP0
    return roots
