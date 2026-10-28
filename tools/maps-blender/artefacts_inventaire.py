"""Inventaire des objets de la piscine (fiche #13, lot « artefacts ») : UN rendu en gros plan (768 x 768) par objet distinct de la scene D3 (palette B2),
sous la lumiere de la scene (projecteurs, lune, contre-jour du jeu). L'objet est deplace au centre du bassin, tourne dans son repere et rendu seul, fond transparent ;
les grosses pieces fusionnees (terrain, gradins, ville du fond...) sont rendues en place par une fenetre de quelques metres.
Lancer :  blender -b --factory-startup --python artefacts_inventaire.py -- inv D3 pal=B2 sortie=<dossier> [seulement=mot1,mot2] [taille=768]
Sortie : <dossier>/cases/NNN.png (RGBA) + <dossier>/cases.json (etiquettes). La planche est montee par artefacts_planche.py (Python systeme, Pillow).
"""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import artefacts_scene as S

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTDIR = next((a.split('=', 1)[1] for a in argv if a.startswith('sortie=')), os.path.join(os.environ.get('TEMP', '/tmp'), 'inventaire'))
ONLY = next((a.split('=', 1)[1].split(',') for a in argv if a.startswith('seulement=')), None)
SIZE = int(next((a.split('=', 1)[1] for a in argv if a.startswith('taille=')), 768))
D, ns = S.build()
bpy.context.view_layer.update()
import pool_lib
from pool_lib import G

# ---------------------------------------------------------------- personnages (comme pool_density.run_render)
C = D['CHARS_B2']; ns['tinted_char_mat'] = (lambda objs, tint: D['char_mat_v4'](ns, objs, tint))
CHARS = [('hero (The Local Kid)', 'knight', C['hero'], 1.8, 'idle', 0), ('charger (rogue)', 'rogue_hooded', C['charger'], 1.65, 'run', 6),
         ('shooter (mage)', 'mage', C['shooter'], 1.6, 'cast', 4), ('heavy (barbare)', 'barbarian', C['heavy'], 2.25, 'idle', 0)]
char_roots = []
for lab, nm, tint, h, act, fr in CHARS:
    char_roots.append((lab, ns['character'](nm, tint, h, act, fr)))

# ---------------------------------------------------------------- classement des objets
def verts_world(o):
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(n, 3)
    M = np.array(o.matrix_world, np.float32); return co @ M[:3, :3].T + M[:3, 3]

def bbox(objs):
    pts = np.concatenate([verts_world(o) for o in objs if o.type == 'MESH' and len(o.data.vertices)]); return pts.min(0), pts.max(0), pts

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.users_collection and o.users_collection[0].name not in ('Fighters', 'Ghost')]
def is_decal(o):
    return len(o.data.polygons) <= 60 and all((m and m.name in ('M_decals', 'M_dd', 'M_city')) for m in o.data.materials) and not o.name.startswith('static_floor_marks') and not o.name.startswith('static_waterline')
decals = [o for o in meshes if is_decal(o)]
decals_small = [o for o in decals if float(np.linalg.norm(np.ptp(verts_world(o), axis=0))) < 4.0]      # les decalques fusionnes (gradins, grillage...) appartiennent a leur region

# regions : (etiquette, noms d'objets, cote de la fenetre en m, direction de la camera en repere jeu (x est, y haut, z nord))
REGIONS = [
    ('sol du bassin + lignes + reperes', ['static_terrain', 'static_waterline_v2', 'static_floor_marks'], 7.0, (0.5, 0.55, 1.0)),
    ('margelle + plage', ['static_coping'], 7.0, (0.4, 0.5, 1.0), (-6.0, -0.1, 8.6)),
    ('terrain exterieur (rue, pelouse)', ['static_ground_outer', 'static_puddle_bonde'], 14.0, (0.3, 0.7, 1.0)),
    ('grillage + poteaux + panneaux', ['static_fence', 'static_fence_posts', 'static_fence_signs'], 6.0, (0.4, 0.35, 1.0)),
    ('gradins + foule', ['static_stands', 'static_fans_real', 'static_fans_cardboard', 'static_fans_decals'], 9.0, (0.4, 0.45, -1.0)),
    ('buvette', ['static_snack', 'static_snack_decals', 'static_snack_dressing'], 8.0, (0.5, 0.4, 1.0)),
    ('fanions + guirlande ampoules', ['static_bunting', 'static_bulb_string'], 9.0, (0.3, 0.2, 1.0), (4.0, 2.8, 10.4)),
    ('tuyaux + accessoires du bassin', ['static_pipes_valve', 'static_pool_fittings', 'static_lane_line_floats', 'static_extension_cord'], 7.0, (0.5, 0.5, 1.0), (-9.0, -0.3, 7.0)),
    ('guirlandes (fanions, ampoules)', ['static_garland_e', 'static_garland_n', 'static_garland_s', 'static_garland_w'], 9.0, (0.3, 0.1, 1.0), (-8.0, 3.0, 10.2)),
    ('echafaudage (tower5m)', ['static_tower5m'], 8.0, (0.5, 0.3, 1.0)),
    ('ville du fond (skyline)', ['static_skyline'], 70.0, (-1.0, 0.25, 0.4)),
]
used = set(); regions = []
for reg in REGIONS:
    lab, names, S_, dirv = reg[:4]; ctr = reg[4] if len(reg) > 4 else None
    objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects and not bpy.data.objects[n].hide_render]
    if objs: regions.append((lab, objs, S_, dirv, ctr)); used.update(objs)
SKIP = {'static_skydome', 'static_moon'}
singles = {}
for o in sorted(meshes, key=lambda o: o.name):
    if o in used or o in decals or o.name in SKIP: continue
    singles.setdefault(o.data.name, []).append(o)

items = []
for dn, objs in singles.items():
    o = objs[0]; kind = o.name.split('_')[0]; short = o.name.split('_', 1)[1] if '_' in o.name else o.name
    short = short.split('.')[0]
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    items.append(dict(label='%s%s' % (short, (' x%d' % len(objs)) if len(objs) > 1 else ''), tris=tris, objs=[o], mode='studio', kind=kind))
for lab, objs, S_, dirv, ctr in regions:
    items.append(dict(label=lab, tris=sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), objs=objs, mode='place', S=S_, dir=dirv, ctr=ctr, kind='region'))
for lab, root in char_roots:
    items.append(dict(label=lab, tris=sum(len(c.data.polygons) for c in root.children), objs=[root] + list(root.children), mode='studio', kind='perso', root=root))

order = {'perso': 0, 'phys': 1, 'break': 1, 'move': 1, 'static': 2, 'region': 3}
items.sort(key=lambda it: (order.get(it['kind'], 2), it['label']))
if ONLY: items = [it for it in items if any(k in it['label'] for k in ONLY)]

# ---------------------------------------------------------------- rendu
sc = bpy.context.scene
every = [o for o in bpy.data.objects if o.type in ('MESH', 'EMPTY', 'ARMATURE')]

def render_item(idx, it):
    objs = it['objs']; extra = []; moved = {}
    if it['mode'] == 'studio':
        main = [o for o in objs if o.type == 'MESH']
        lo, hi, pts = bbox(main)
        for dcl in decals_small:
            dlo, dhi, _ = bbox([dcl])
            if np.all(dlo < hi + 0.25) and np.all(dhi > lo - 0.25): extra.append(dcl)
        if extra: lo, hi, pts = bbox(main + extra)
        c = (lo + hi) / 2; yaw = 0.0
        if it['kind'] not in ('perso', 'region'): yaw = main[0].rotation_euler.z
        T = Matrix.Rotation(-yaw, 4, 'Z') @ Matrix.Translation((-c[0], -c[1], -lo[2]))
        for o in ([it['root']] if it['kind'] == 'perso' else main + extra):
            moved[o] = o.matrix_world.copy(); o.matrix_world = T @ moved[o]
        bpy.context.view_layer.update()
        lo2, hi2, _ = bbox(main + extra); c2 = (lo2 + hi2) / 2; r = float(np.linalg.norm(hi2 - lo2)) / 2
        look = Vector(c2); dv = Vector((-0.55, -0.80, 0.0)).normalized()
        fov = 28.0
        dist = max(r, 0.3) / math.sin(math.radians(fov / 2)) * 0.92
        loc = look + dv * dist * math.cos(math.radians(22)) + Vector((0, 0, dist * math.sin(math.radians(22))))
        vis = set(main + extra) | (set(objs) if it['kind'] == 'perso' else set())
    else:
        lo, hi, pts = bbox(objs); med = np.median(pts, axis=0); look = Vector(G(*it['ctr'])) if it.get('ctr') else Vector(med)
        S_ = it['S']; dg = Vector(G(*it['dir'])); dg.normalize()
        fov = 36.0; dist = S_ / (2 * math.tan(math.radians(fov / 2))) * 1.25
        loc = look + dg * dist; vis = set(objs)
    saved = {o: o.hide_render for o in every}
    for o in every: o.hide_render = o not in vis
    cam = ns['make_cam']('cam_inv', loc, look, SIZE, SIZE, fov)
    path = os.path.join(OUTDIR, 'cases', '%03d.png' % idx); os.makedirs(os.path.dirname(path), exist_ok=True)
    ns['setup_render'](SIZE, SIZE); sc.render.film_transparent = True; sc.camera = cam; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    for o, v in saved.items(): o.hide_render = v
    for o, M in moved.items(): o.matrix_world = M
    bpy.context.view_layer.update()
    return path

meta = []
for idx, it in enumerate(items):
    try: p = render_item(idx, it)
    except Exception:
        import traceback; traceback.print_exc(); p = None
    meta.append(dict(i=idx, label=it['label'], tris=it['tris'], kind=it['kind'], file=os.path.basename(p) if p else None, mode=it['mode']))
    print('OK', idx, it['label'], flush=True)
json.dump(meta, open(os.path.join(OUTDIR, 'cases.json'), 'w'), indent=1, ensure_ascii=False)
