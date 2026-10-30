"""Piscine #13, integration moteur : construit la scene D3 / palette B2 (comme pool_density_run4.sh), prepare les materiaux pour le glTF
(un Principled par materiau, culling des faces arriere pour l'encre) et exporte public/assets/arenas/pool.glb.
Lancer depuis ce dossier (apres `tex pal=B2` et tex_cartoon_normalize.py) :
  blender -b --factory-startup --python pool_export.py -- dump          # liste les objets (nom, type, triangles, boite) sans exporter
  blender -b --factory-startup --python pool_export.py -- export        # ecrit pool.glb + pool.manifest.json (decor lointain 3D INCLUS : ancienne version)
  blender -b --factory-startup --python pool_export.py -- export sans-decor   # ecrit pool.glb SANS decor lointain 3D (le fond est alors un panorama : fiche #13, fond360)
  blender -b --factory-startup --python pool_export.py -- export decor3d      # ecrit pool-decor3d.glb : meme scene AVEC decor lointain 3D, pour comparer (`?decor=3d`)
  (`dump sans-decor` liste la scene sans decor lointain.)
Repere : le jeu est y haut (x est, z sud) ; Blender (x, -z, y) ; l'exporteur glTF (y haut) redonne le repere du jeu.
Ne touche pas aux scripts de la piscine : pool_density.py est lu et execute en memoire (comme pool_density.py le fait pour pool.py).
"""
import bpy, os, sys, json, math

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT_GLB = os.path.join(REPO, 'public', 'assets', 'arenas', 'pool.glb')
OUT_MANIFEST = os.path.join(REPO, 'reports', 'arenes-v1', 'integration', 'pool.manifest.json')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'dump'
SANS_DECOR = 'sans-decor' in argv           # retire maisons, tours, collines, skyline, grande roue, chateau d'eau, panneaux lointains, dome de ciel, lune, arbres, jouets geants
DECOR3D = 'decor3d' in argv                 # ecrit pool-decor3d.glb (la scene complete) a cote de pool.glb
if DECOR3D:
    OUT_GLB = os.path.join(os.path.dirname(OUT_GLB), 'pool-decor3d.glb')
    OUT_MANIFEST = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360', 'jeu', 'pool-decor3d.manifest.json')
elif SANS_DECOR:
    OUT_MANIFEST = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360', 'jeu', 'pool.manifest.json')

# On rejoue exactement la commande `pool_density.py -- stats D3 pal=B2` (eco=1 : economies de triangles et d'appels de dessin).
sys.argv = [sys.argv[0], '--', 'stats', 'D3', 'pal=B2']
if HERE not in sys.path: sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'pool_density.py'), encoding='utf8').read().rsplit('\nmain()', 1)[0]
D = {'__file__': os.path.join(HERE, 'pool_density.py'), '__name__': 'pool_density_exec'}
exec(compile(src, 'pool_density.py', 'exec'), D)

def build_scene():
    ns = D['load_pool'](); D['NS'] = ns; D['prepare'](ns, D['ECO'])
    D['place_houses'](); D['layers']('D3'); D['extra_lights']('D3')
    D['strip_thin_outlines']()
    D['REDUCE'].update(D['reduce_calls']())
    return ns

# ------------------------------------------------------------------ collisions des elements statiques (decrites ici, lues par le moteur dans les extras du glb)
# Le moteur construit : static_terrain en maillage triangulaire (sol + parois du bassin), static_coping/margelle incluse dans le terrain si elle y est,
# et les extras `collider` des objets phys_/break_/move_ (box, cylinder, convex, sphere) avec `mass`.
STATIC_COLLIDERS = {
    'static_terrain': 'trimesh',
}

def normalise_materials():
    """Un materiau glTF lisible : Principled BSDF avec image en Base Color ; les emissifs passent en Emission (image ou couleur) ;
    l'encre reste noire, mate, avec culling des faces arriere (la coque inversee du contour est cuite dans le maillage)."""
    done = {}
    for m in list(bpy.data.materials):
        if not m.users or not m.use_nodes: continue
        nt = m.node_tree; nodes = nt.nodes
        out = next((n for n in nodes if n.type == 'OUTPUT_MATERIAL'), None)
        tex = next((n for n in nodes if n.type == 'TEX_IMAGE'), None)
        emi = next((n for n in nodes if n.type == 'EMISSION'), None)
        prin = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
        kind = 'principled'
        if m.name == 'M_ink':
            col = tuple(emi.inputs[0].default_value) if emi else (0.026, 0.012, 0.006, 1)
            nodes.clear(); out = nodes.new('ShaderNodeOutputMaterial'); bs = nodes.new('ShaderNodeBsdfPrincipled')
            bs.inputs['Base Color'].default_value = col; bs.inputs['Roughness'].default_value = 1.0
            nt.links.new(bs.outputs[0], out.inputs[0]); m.use_backface_culling = True; kind = 'ink'
        elif emi and not prin:
            strength = float(emi.inputs['Strength'].default_value)
            col = tuple(emi.inputs['Color'].default_value)
            teximg = tex.image if tex else None
            nodes.clear(); out = nodes.new('ShaderNodeOutputMaterial'); bs = nodes.new('ShaderNodeBsdfPrincipled')
            bs.inputs['Base Color'].default_value = (0, 0, 0, 1)
            if teximg is not None:
                tx = nodes.new('ShaderNodeTexImage'); tx.image = teximg
                nt.links.new(tx.outputs['Color'], bs.inputs['Emission Color'])
            else: bs.inputs['Emission Color'].default_value = col
            bs.inputs['Emission Strength'].default_value = 1.0
            nt.links.new(bs.outputs[0], out.inputs[0]); kind = 'emissive'
        done[m.name] = kind
    return done

# Lot 4 (decision d'Adem 2026-10-28) : plus aucun decor lointain en objets 3D. Derriere la map, un panorama 360 peint (cylindre de src/scene/maps/sky.ts)
# porte le ciel, la lune, la skyline, les maisons, les tours, les collines, les arbres, la grande roue, le chateau d'eau et les panneaux/pylones lointains.
# Reste en 3D : bassin, margelle, plage, cloture, gradins/snack/Nigel, props jouables, panneaux proches, jouets geants, tour de 5 m, mats de projecteurs.
FAR_PREFIXES = ('static_house_', 'static_tower', 'static_hill', 'static_tree_', 'static_ferris', 'static_pylon', 'static_billboard',
                'static_water_tower', 'static_skyline', 'static_skydome', 'static_moon')
FAR_KEEP = ('static_tower5m',)           # la tour de 5 m est un element de la plage (a cote du bassin), pas du decor lointain
GROUND_RECT = (30.0, 30.0)              # sol 3D conserve pour |x| <= 30 et |y| <= 30 ; au-dela, c'est le panorama qui peint la rue

def is_far(o):
    return o.name.startswith(FAR_PREFIXES) and o.name not in FAR_KEEP

def crop_ground():
    """static_ground_outer (340 x 340 m) : on retire les faces entierement hors du carre de 60 m (le panorama peint la rue au-dela)."""
    import bmesh
    o = bpy.data.objects.get('static_ground_outer')
    if not o: return 0
    bm = bmesh.new(); bm.from_mesh(o.data)
    dead = [f for f in bm.faces if all(abs(v.co.x) > GROUND_RECT[0] or abs(v.co.y) > GROUND_RECT[1] for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(o.data); bm.free()
    return len(dead)

def clean_objects():
    """Garde seulement ce qui sert au jeu : maillages visibles hors collections Fighters/Ghost et hors decor lointain (is_far). Les lumieres et camera ne sont pas exportees."""
    keep = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        if is_far(o): continue
        if o.hide_render or o.hide_viewport: continue
        if o.users_collection and o.users_collection[0].name in ('Fighters', 'Ghost'): continue
        keep.append(o)
    return keep

def dump(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); t = sum(len(p.vertices) - 2 for p in me.polygons); ev.to_mesh_clear()
        bb = [o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
        mn = (min(v.x for v in bb), min(-v.y for v in bb), min(v.z for v in bb)); mx = (max(v.x for v in bb), max(-v.y for v in bb), max(v.z for v in bb))
        rows.append(dict(name=o.name, tris=t, mats=[m.name if m else '' for m in o.data.materials], mass=o.get('mass'), collider=o.get('collider'),
                         min=[round(x, 2) for x in mn], max=[round(x, 2) for x in mx], mods=[m.type for m in o.modifiers], data=o.data.name, coll=o.users_collection[0].name if o.users_collection else ''))
    return rows

def retirer_decor_lointain():
    """Meme classement et meme recadrage du sol que fond360_sans_decor.py (fond360.py : cls, remove, crop_ground) : le sol 3D s'arrete a 30 m, au-dela c'est le panorama."""
    import fond360 as F
    n = F.remove(['far', 'giant', 'tree']); F.crop_ground(F.GROUND_RECT)
    print('DECOR LOINTAIN RETIRE :', n, 'objets')

def main():
    ns = build_scene()
    print('sol exterieur : faces retirees', crop_ground())
    if SANS_DECOR: retirer_decor_lointain()
    objs = clean_objects()
    rows = dump(objs)
    if MODE == 'dump':
        for r in sorted(rows, key=lambda r: r['name']):
            print('%-34s %6d tri  %-9s mass=%s coll=%s  min=%s max=%s  mats=%s mods=%s' % (r['name'], r['tris'], r['coll'], r['mass'], r['collider'], r['min'], r['max'], ','.join(r['mats']), ','.join(r['mods'])))
        print('TOTAL objets', len(rows), 'triangles', sum(r['tris'] for r in rows))
        for o in bpy.data.objects:
            if o.type == 'EMPTY': print('EMPTY', o.name, tuple(round(v, 2) for v in o.location), dict(o.items()))
        return
    for o in bpy.data.objects:                       # les chariots roulent sur la pente : presque pas de frottement (les autres : 0,7 par defaut dans le moteur)
        if o.name.endswith('_cart'): o['friction'] = 0.04
    mk = normalise_materials()
    for n, c in STATIC_COLLIDERS.items():
        o = bpy.data.objects.get(n)
        if o: o['collider'] = c
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.name.split('_')[0] in ('static', 'phys', 'break', 'move'): o.select_set(True)
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    kw = dict(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=True, export_extras=True, export_yup=True,
              export_image_format='WEBP', export_texcoords=True, export_normals=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
              export_animations=False, export_skins=False, export_morph=False, export_texture_dir='')
    try: bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        print('param inconnu', e); kw.pop('export_texture_dir', None); bpy.ops.export_scene.gltf(**kw)
    os.makedirs(os.path.dirname(OUT_MANIFEST), exist_ok=True)
    json.dump(dict(objects=rows, materials=mk), open(OUT_MANIFEST, 'w'), indent=1)
    print('EXPORT OK', OUT_GLB, os.path.getsize(OUT_GLB), 'octets;', len(rows), 'objets;', sum(r['tris'] for r in rows), 'triangles')

main()
