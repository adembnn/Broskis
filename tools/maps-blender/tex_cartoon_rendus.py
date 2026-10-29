"""Audit piscine : un rendu isole 768x768 (deux vues a et b) de chaque MAILLAGE UNIQUE de public/assets/arenas/pool.glb, tel que le moteur le charge.
On importe le .glb exporte (pas la scene Blender source) : les UV, les coques d'encre et les textures vues sont ceux du fichier livre.
Lancer : blender -b --factory-startup --python audit_piscine_inventaire.py -- [--only nom1,nom2] [--out dossier]
Entree : reports/arenes-v1/assets-3d/inventaire.json (genere par tools/arenes/audit-piscine-inventaire.mjs).
Sortie : <out>/NNN_<nom>_a.png et _b.png. Rendu = Eevee, vue standard, soleil + monde gris : eclairage neutre, PAS le rendu du jeu.
"""
import bpy, sys, os, json, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = os.path.abspath(opt('--out', os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'rendus-isoles')))
ONLY = set(opt('--only', '').split(',')) - {''}
SIZE = 768
GLB = os.path.abspath(opt('--glb', os.path.join(REPO, 'public', 'assets', 'arenas', 'pool.glb')))
INV = json.load(open(os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'inventaire.json')))
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

# ---- materiaux : comme le moteur (src/scene/maps/glbArena.ts) ----------------------------------------------------------------
for m in bpy.data.materials:
    nt = m.node_tree
    if not nt:
        continue
    if m.name.startswith('M_ink'):
        # encre = noir plat, seules les faces arriere de la coque se voient (culling des faces avant dans le moteur)
        m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(n)
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (0.02, 0.02, 0.02, 1); e.inputs['Strength'].default_value = 1
        nt.links.new(e.outputs[0], out.inputs['Surface'])
        m.use_backface_culling = True
        continue
    # texture alpha -> seuil 0,5 (alphaTest du moteur, jamais de fondu)
    pb = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if pb is not None:
        pb.inputs['Roughness'].default_value = 0.92
        if 'Metallic' in pb.inputs: pb.inputs['Metallic'].default_value = 0.0
        if 'Specular IOR Level' in pb.inputs: pb.inputs['Specular IOR Level'].default_value = 0.0
        a = pb.inputs['Alpha']
        if a.is_linked:
            src = a.links[0].from_socket
            gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
            nt.links.new(src, gt.inputs[0]); nt.links.new(gt.outputs[0], a)
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE':
                n.interpolation = 'Linear'
    m.use_backface_culling = False
    if hasattr(m, 'surface_render_method'):
        m.surface_render_method = 'DITHERED'

# ---- scene : monde, soleil, rendu ------------------------------------------------------------------------------------------
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
try:
    sc.eevee.taa_render_samples = 32
except Exception:
    pass
sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.36, 0.38, 0.41, 1); bg.inputs['Strength'].default_value = 1.1
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; sun.angle = math.radians(5)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(35))
fill = bpy.data.lights.new('fill', 'SUN'); fill.energy = 0.9
fo = bpy.data.objects.new('fill', fill); sc.collection.objects.link(fo); fo.rotation_euler = (math.radians(60), 0, math.radians(215))
cam_d = bpy.data.cameras.new('cam'); cam_d.lens_unit = 'FOV'; cam_d.angle = math.radians(40); cam_d.clip_start = 0.02; cam_d.clip_end = 2000
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam

mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
by_name = {}
for o in bpy.data.objects:
    by_name.setdefault(o.name, o)

def tree(o):
    yield o
    for c in o.children:
        yield from tree(c)

def bounds(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9)); any_ = False
    for o in objs:
        if o.type != 'MESH' or o.name.endswith('__ink'):
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector((min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z))); hi = Vector((max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z))); any_ = True
    return lo, hi

def look(cam_o, loc, tgt):
    cam_o.location = loc
    d = Vector(tgt) - Vector(loc)
    cam_o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---- cibles : un noeud (le premier) par maillage unique -----------------------------------------------------------------------
first = {}
for n in INV['nodes']:
    for mi in n['meshes']:
        first.setdefault(mi, n)
targets = []
for mi, n in sorted(first.items(), key=lambda kv: kv[1]['node']):
    nm = n['name']
    if ONLY and nm not in ONLY:
        continue
    targets.append((mi, n))

# vues imposees pour les tres grandes pieces (centre, distance, hauteur relative) en repere BLENDER (x, y, z haut ; y = -z du jeu)
BIGVIEW = {
    'static_terrain': [((0, 0, -0.4), (14, -20, 14)), ((0, 0, -0.4), (-16, 14, 12))],
    'static_ground_outer': [((0, 0, 0), (30, -34, 22)), ((0, 0, 0), (-30, 34, 22))],
    'static_skydome': [((0, 0, 0), None)],
}

for k, (mi, n) in enumerate(targets):
    ob = by_name.get(n['name'])
    if ob is None:
        print('INTROUVABLE', n['name']); continue
    keep = set(tree(ob))
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o not in keep
    lo, hi = bounds(list(keep))
    c = (lo + hi) / 2; size = hi - lo; rad = max(size.length / 2, 0.15)
    dist = rad / math.sin(math.radians(20)) * 0.82
    views = []
    if n['name'] in BIGVIEW:
        for tgt, off in BIGVIEW[n['name']]:
            if off is None:
                views.append(('dome', Vector(tgt) + Vector((0, 0, 1.5)), Vector((0, -50, 6)))); views.append(('dome', Vector(tgt) + Vector((0, 0, 1.5)), Vector((0, 50, 6)))); continue
            views.append(('v', Vector(tgt) + Vector(off), Vector(tgt)))
    else:
        dims = sorted([(size.x, 'x'), (size.y, 'y'), (size.z, 'z')])
        thin = dims[0][0] < 0.06 * max(size.x, size.y, size.z, 1e-6)
        if thin:
            ax = {'x': Vector((1, 0, 0)), 'y': Vector((0, 1, 0)), 'z': Vector((0, 0, 1))}[dims[0][1]]
            views.append(('a', c + ax * dist * 0.9 + Vector((0, 0, 0.0001)), c))
            views.append(('b', c - ax * dist * 0.9 + Vector((0, 0, 0.0001)), c))
        else:
            va = Vector((0.62, -0.78, 0.52)).normalized(); vb = Vector((-0.66, 0.74, 0.42)).normalized()
            views.append(('a', c + va * dist, c)); views.append(('b', c + vb * dist, c))
    if n.get('near') and max(size) > 5 and n['name'] not in BIGVIEW:
        # piece longue ou grande : vue de proximite sur la section la plus proche du centre de l'arene (repere jeu -> Blender : x, -z, y)
        nr = n['near']; tg = Vector((nr[0], -nr[2], nr[1])); r2 = size.length / 2; d2 = min(max(r2 * 1.2, 6), 12)
        h = Vector((-tg.x, -tg.y, 0)); h = h.normalized() if h.length > 1e-6 else Vector((0.6, 0.8, 0))
        views.append(('c', tg + Vector((h.x * d2 * math.cos(0.42), h.y * d2 * math.cos(0.42), d2 * math.sin(0.42))), tg))
    for vi, (tag, loc, tgt) in enumerate(views):
        if tag == 'dome':
            cam_d.angle = math.radians(80)
        else:
            cam_d.angle = math.radians(40)
        look(cam, loc, tgt)
        t = ('a', 'b', 'c')[vi] if vi < 3 else 'c'
        sc.render.filepath = os.path.join(OUT, f'{mi:03d}_{n["name"]}_{t}.png')
        bpy.ops.render.render(write_still=True)
    if k % 10 == 0:
        print('rendu', k, '/', len(targets), n['name'], flush=True)
print('FINI', len(targets))
