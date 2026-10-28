"""Piscine #13, lot « couleurs des bots » : 3 options A / B / C de palette pour les 4 bots du chapitre 2 (Charger, Shooter, Heavy, Lobber), rendues dans la piscine validee (D3, palette B2).
Rien n'est retenu : variantes de bots seulement. Aucun fichier de la scene n'est modifie : pool_density.py est lu et execute en memoire (sans son main), comme pool_density le fait de pool.py.
Lancer (depuis ce dossier) :
  blender -b --factory-startup --python pool_bots_abc.py -- A      (puis B, puis C ; ou : sh pool_bots_run.sh)
Sorties : reports/arenes-v1/style/bots-abc/<option>/{jeu_1600.png, jeu_832x384.png, alignes_1600.png, specs.json} ; masques (mesures) dans $BOTS_MASKS (defaut : dossier temporaire).
Memes positions pour les 3 options : heros, 3 bots, Lobber derriere le Heavy. Les proportions par type (fiche #14 : Charger petit, Shooter grand et fin, Heavy massif) sont les memes dans les 3 options.
"""
import bpy, bmesh, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
if HERE not in sys.path: sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OPT = argv[0] if argv else 'A'
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'style', 'bots-abc', OPT); os.makedirs(OUT, exist_ok=True)
MASKS = os.environ.get('BOTS_MASKS', os.path.join(os.environ.get('TEMP', '/tmp'), 'bots_masks')); os.makedirs(MASKS, exist_ok=True)

# ------------------------------------------------------------------ palettes (tous les gris et teintes sont des couleurs de BASE ; eclat et ombre sont derives par recolor : base +34 % vers le blanc, base x 0,64)
# main = tissu ; alt = moitie basse (option C) ; metal = ceintures, sangles, plaques (None = d'origine) ; acc = couleur de l'objet tenu et des accessoires ; acc2 = bord du bouclier / meche de la bombe
HERO = '#A8400A'      # tel que dans pool_density.CHARS_B2 (rendu valide) : non touche
SPECS = {
    'A': dict(titre='A · Une teinte sombre par type',
              charger=dict(main='#0A4A47', acc='#0A4A47'), shooter=dict(main='#26211F', metal='#4A4541', acc='#26211F'),
              heavy=dict(main='#65605B', acc='#65605B', acc2='#E6DFD0'), lobber=dict(main='#381C06', acc='#26211F', acc2='#F2F2F2')),
    'B': dict(titre='B · Echelle de valeur + un signal clair par type',
              charger=dict(main='#6F6A64', metal='#B9E21F', acc='#B9E21F'), shooter=dict(main='#2C2927', metal='#F6E4B0', acc='#F6E4B0'),
              heavy=dict(main='#151312', metal='#7FE0B0', acc='#151312', acc2='#7FE0B0'), lobber=dict(main='#4A4541', metal='#F2F2F2', acc='#26211F', acc2='#F2F2F2')),
    'C': dict(titre='C · Maillot bicolore haut / bas + silhouette (accessoires)',
              charger=dict(main='#0A4A47', alt='#26211F', acc='#C6F03A'), shooter=dict(main='#26211F', alt='#65605B', metal='#4A4541', acc='#F6E4B0'),
              heavy=dict(main='#65605B', alt='#151312', acc='#65605B', acc2='#7FE0B0'), lobber=dict(main='#381C06', alt='#26211F', acc='#26211F', acc2='#F2F2F2')),
}
SP = SPECS[OPT]
# proportions par type (fiche #14) : hauteur en m, largeur (x) relative
BODY = dict(charger=dict(model='rogue_hooded', h=1.45, wx=1.0, action='run', frame=6), shooter=dict(model='mage', h=2.0, wx=0.85, action='cast', frame=4),
            heavy=dict(model='barbarian', h=2.4, wx=1.3, action='idle', frame=0), lobber=dict(model='skeleton_mage', h=1.8, wx=1.0, action='idle', frame=0))

# ------------------------------------------------------------------ pool_density en memoire (sans son main) avec les memes arguments que pool_density_run4.sh : render D3 pal=B2
sys.argv = [sys.argv[0], '--', 'render', 'D3', 'pal=B2']
_p = os.path.join(HERE, 'pool_density.py'); _src = open(_p, encoding='utf8').read().rsplit('\nmain()', 1)[0]
PD = {'__file__': _p, '__name__': 'pool_density_exec'}; exec(compile(_src, 'pool_density.py', 'exec'), PD)
hexc = PD['hexc']

def recolor(a, spec):
    """Comme pool_density.recolor_palette (3 bandes plates par case : eclat, base, ombre) : la peau, le cuir, l'or, le blanc et le sombre gardent leur identite ;
    le tissu sature prend spec['main'], le metal / gris prend spec['metal'] s'il est donne."""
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

def image_from(px_top_down, name):
    h, w = px_top_down.shape[:2]; img = bpy.data.images.new(name, w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(np.ascontiguousarray(np.dstack([px_top_down[..., :3], np.ones((h, w), np.float32)])[::-1]).ravel()); img.pack(); return img

ZCUT = []     # noeuds « seuil de hauteur » a regler une fois le perso construit
def bot_mat(objs, spec, key):
    """Materiau image (palette recolorisee). Avec spec['alt'] : deux palettes melangees selon la hauteur (coordonnee objet z) = maillot bicolore haut / bas."""
    src = None
    for o in objs:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree:
            for n in o.data.materials[0].node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and (src is None or 'Head' in o.name or 'Skull' in o.name): src = n.image
    print('PALETTE', key, src.name, tuple(src.size))
    w, h = src.size; px = np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    def tex_node(nt, spec_, nm):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image_from(recolor(px, spec_), nm); t.interpolation = 'Closest'; return t
    m = bpy.data.materials.new('M_bot_' + key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.8
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bs.inputs: bs.inputs[n_].default_value = 0.0
    t1 = tex_node(nt, spec, 'bot_%s_top' % key)
    if spec.get('alt'):
        t2 = tex_node(nt, dict(spec, main=spec['alt'], metal=spec.get('metal')), 'bot_%s_bas' % key)
        co = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(co.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], lt.inputs[0]); nt.links.new(lt.outputs[0], mix.inputs['Factor'])
        nt.links.new(t1.outputs['Color'], mix.inputs['A']); nt.links.new(t2.outputs['Color'], mix.inputs['B']); nt.links.new(mix.outputs['Result'], bs.inputs['Base Color']); ZCUT.append(lt)
    else:
        nt.links.new(t1.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(bs.outputs[0], out.inputs[0]); return m

# ------------------------------------------------------------------ accessoires (primitives a contour d'encre)
def prop(ns, root, name, kind, color, loc_m, size_m, rot=(0, 0, 0)):
    """kind : sphere (size = rayon) | cone (r, h) | disc (r, epaisseur ; axe = y) . loc_m : metres depuis les pieds, x = droite du perso, y = vers l'arriere (devant = -y), z = haut."""
    bm = bmesh.new()
    if kind == 'sphere': bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=size_m[0])
    elif kind == 'cone': bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=size_m[0], radius2=0.0, depth=size_m[1])
    elif kind == 'disc':
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=size_m[0], radius2=size_m[0], depth=size_m[1])
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))     # axe du cylindre : z -> y (le disque regarde devant)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = (kind == 'sphere')
    m = bpy.data.materials.new('M_' + name); m.use_nodes = True; nt = m.node_tree; bsd = nt.nodes['Principled BSDF']
    bsd.inputs['Base Color'].default_value = ns['srgb'](color); bsd.inputs['Roughness'].default_value = 0.8
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bsd.inputs: bsd.inputs[n_].default_value = 0.0
    me.materials.append(m); me.materials.append(ns['ink_mat']())
    ob = bpy.data.objects.new(name, me); ns['collection']('Fighters').objects.link(ob)
    s = ob.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = 0.04; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = 1
    ob.parent = root; sx, sy, sz = root.scale; ob.location = (loc_m[0] / sx, loc_m[1] / sy, loc_m[2] / sz); ob.rotation_euler = rot
    return ob

def accessories(ns, root, typ, spec, h, wx):
    acc, acc2 = spec.get('acc', '#2B2927'), spec.get('acc2', '#FFFFFF'); w = 0.5
    if typ == 'heavy':
        prop(ns, root, 'bouclier', 'disc', acc, (-0.62 * wx, -0.55, 1.15), (0.58, 0.12)); prop(ns, root, 'bouclier_umbo', 'sphere', acc2, (-0.62 * wx, -0.64, 1.15), (0.17,))
        if OPT == 'C':
            for sx in (-1, 1): prop(ns, root, 'epaulette%d' % sx, 'sphere', acc2, (sx * 0.80, 0.0, h * 0.64), (0.27,))
    elif typ == 'lobber':
        if OPT == 'C': prop(ns, root, 'bombe', 'sphere', acc, (0.0, -0.1, h + 0.20), (0.30,)); prop(ns, root, 'meche', 'cone', acc2, (0.0, -0.1, h + 0.60), (0.06, 0.20))
        else: prop(ns, root, 'bombe', 'sphere', acc, (0.40, -0.45, 0.95), (0.23,)); prop(ns, root, 'meche', 'cone', acc2, (0.40, -0.45, 1.24), (0.05, 0.16))
    elif typ == 'charger' and OPT == 'C': prop(ns, root, 'crete', 'cone', acc, (0.0, 0.03, h + 0.10), (0.15, 0.62))
    elif typ == 'shooter' and OPT == 'C': prop(ns, root, 'chapeau', 'cone', acc, (0.0, 0.0, h + 0.17), (0.24, 0.62)); prop(ns, root, 'bord', 'disc', acc, (0.0, 0.0, h - 0.03), (0.32, 0.04), rot=(math.pi / 2, 0, 0))


# ------------------------------------------------------------------ coque d'encre soudee (copie de weld_hull de tools/maps-blender/gym3_hull.py, branche origin/proto/ar-gymnase)
def weld_hull(obj, thickness, mat, name=None, dist=1e-5):
    """Les sommets sont soudes PAR POSITION (UV et normales d'origine ignorees), les normales recalculees, la coque repoussee puis retournee : plus de pointes aux coutures d'UV."""
    me = obj.data.copy(); me.materials.clear()
    bm = bmesh.new(); bm.from_mesh(me)
    for l in list(bm.loops.layers.uv.keys()): bm.loops.layers.uv.remove(bm.loops.layers.uv[l])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    moves = [(v, v.normal.copy() * thickness) for v in bm.verts]
    for v, d in moves: v.co += d
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in bm.faces: f.material_index = 0
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    h = bpy.data.objects.new(name or (obj.name + '_hull'), me)
    for c in obj.users_collection: c.objects.link(h)
    h.parent = obj.parent; h.matrix_parent_inverse = obj.matrix_parent_inverse.copy(); h.location = obj.location.copy(); h.rotation_euler = obj.rotation_euler.copy(); h.scale = obj.scale.copy()
    return h

def weld_char(ns, root):
    """Remplace le contour SOLIDIFY de chaque piece du perso (mesh a sommets dedoubles = pointes) par une coque soudee de meme epaisseur (0,06)."""
    for o in list(root.children):
        if o.type != 'MESH' or 'Outline' not in o.modifiers: continue
        t = o.modifiers['Outline'].thickness; o.modifiers.remove(o.modifiers['Outline']); weld_hull(o, t, ns['ink_mat'](), o.name + '_hull')

ns_ref = []
# ------------------------------------------------------------------ scene
def main():
    ns = PD['load_pool'](); PD['NS'] = ns; PD['prepare'](ns, 1)
    PD['place_houses'](); PD['layers']('D3'); PD['extra_lights']('D3'); PD['strip_thin_outlines']()
    PD['REDUCE'].update(PD['reduce_calls']()); PD['level_stats'](ns, 'D3')
    from pool_lib import G
    fy = ns['fy'] if 'fy' in ns else ns['floor_y']; character = ns['character']; place_char = ns['place_char']; render = ns['render']
    cur = {}; KEEP0 = ns['KEEP']; KEEP_SKEL = tuple(KEEP0) + ('Skull', 'Jaw', 'Eyes')
    # heros : exactement comme le rendu valide (pool_density.char_mat_v4, teinte vermillon, armure teintee)
    def tcm(objs, tint):
        if cur['key'] == 'hero': return PD['char_mat_v4'](ns, objs, tint)
        cur['mat'] = bot_mat(objs, cur['spec'], cur['key']); cur['head'] = bot_mat(objs, dict(cur['spec'], metal=None), cur['key'] + '_tete'); return cur['mat']
    ns['tinted_char_mat'] = tcm
    cur.update(key='hero', spec=None); hero = character('knight', HERO, 1.8, 'idle'); weld_char(ns, hero)
    roots = {}
    for typ, b in BODY.items():
        cur.update(key=typ, spec=SP[typ]); ns['KEEP'] = KEEP_SKEL if b['model'].startswith('skeleton') else KEEP0
        r = character(b['model'], '#000000', b['h'], b['action'], b['frame'])
        for c in r.children:         # la tete garde sa texture d'origine dans character() : on lui donne la palette du bot (capuche, cheveux gardes par recolor)
            if 'Head' in c.name: c.data.materials[0] = cur['head']
        k = r.scale[0]; r.scale = (k * b['wx'], k, k)
        parts = [c for c in r.children]; lo = min(v.co.z for o in parts for v in o.data.vertices); hi = max(v.co.z for o in parts for v in o.data.vertices)
        for lt in ZCUT: lt.inputs[1].default_value = lo + 0.52 * (hi - lo)          # coupe a ~52 % de la hauteur : haut = main, bas = alt
        ZCUT.clear()
        weld_char(ns, r); accessories(ns, r, typ, SP[typ], b['h'], b['wx']); roots[typ] = r
    allr = [hero] + list(roots.values())
    def show(*rs):
        for r in allr:
            for c in r.children: c.hide_render = r not in rs
    # positions (jeu) : memes pour les 3 options
    P = (-6.0, fy(-6.0), -0.3); POS = dict(charger=(-3.0, 0.9), shooter=(1.8, 1.6), heavy=(0.2, -2.3), lobber=(2.6, -0.9)); O = (0.8, fy(0.8), 0.0)
    show(*allr); place_char(hero, P, (O[0], O[2]))
    for typ, (x, z) in POS.items(): place_char(roots[typ], (x, fy(x), z), (P[0], P[2]))
    rim = bpy.data.objects['rim_E']; rim.location = G(P[0] + 7.5, 3.6, P[2]); rim.rotation_euler = (Vector(G(P[0] - 1, 1.2, P[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    cams = {}
    for W, H_, suf in ((1600, 900, '_1600'), (832, 384, '_832x384')):
        c = ns['game_cam']('cam_jeu' + suf, P, O, W, H_); cams[suf] = c; render(c, os.path.join(OUT, 'jeu' + suf + '.png'), W, H_)
    # masques (mesures) a 832x384 : un rendu transparent par perso
    sc = bpy.context.scene; c = cams['_832x384']
    for nm, r in [('hero', hero)] + list(roots.items()):
        saved = {o: o.hide_render for o in bpy.data.objects}; keep = set(r.children) | {r}
        for o in bpy.data.objects: o.hide_render = o not in keep
        ns['setup_render'](832, 384, samples=4); sc.render.film_transparent = True; sc.camera = c; sc.render.filepath = os.path.join(MASKS, '%s_%s.png' % (OPT, nm)); bpy.ops.render.render(write_still=True)
        sc.render.film_transparent = False
        for o, v in saved.items(): o.hide_render = v
    show(); render(c, os.path.join(MASKS, '%s_vide.png' % OPT), 832, 384); show(*allr)          # meme vue sans aucun perso : sert a savoir quels pixels d'un bot sont vraiment visibles (mesures)
    # alignes : le heros et les 4 bots de face
    xs = dict(hero=-2.9, charger=-1.4, shooter=0.1, heavy=2.3, lobber=4.4)
    for nm, r in [('hero', hero)] + list(roots.items()): place_char(r, (-2.0, fy(-2.0), xs[nm]), (-11.0, xs[nm]))
    show(*allr)
    hid = [o for o in bpy.data.objects if 'cart' in o.name.lower() and o.type == 'MESH']; [setattr(o, 'hide_render', True) for o in hid]; print('CHARIOTS MASQUES (alignes seulement)', len(hid))
    render(ns['make_cam']('cam_alignes', G(-11.5, 1.4, 0.75), G(-2.0, 1.0, 0.75), 1600, 900, 36), os.path.join(OUT, 'alignes_1600.png'), 1600, 900)
    json.dump(dict(option=OPT, hero=HERO, specs=SP, body=BODY, pos=dict(hero=(P[0], P[2]), **POS)), open(os.path.join(OUT, 'specs.json'), 'w'), indent=1, ensure_ascii=False)
    print('FINI', OPT)

main()
