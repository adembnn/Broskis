"""Gymnase v3 (#13, lot K) : export REJOUABLE vers le moteur. Sans interface : reconstruit la scene par gym3.py (build_scene, sans le decoupage d'alpha de Blender),
la prepare pour le glTF et ecrit public/assets/arenas/gym.glb (textures WebP embarquees) + src/scene/maps/gymColliders.ts (collisions statiques, lues par la MapDef).
Quand un lot (C, F, G, I...) change la scene ou les textures, relancer ce script suffit :
  blender -b --factory-startup --python tools/maps-blender/gym3_export.py -- export [--tex]     ecrit le glb, gymColliders.ts et le manifeste
  blender -b --factory-startup --python tools/maps-blender/gym3_export.py -- occl               rayons camera -> combattants sur une grille de poses : quels objets du decor masquent (a rendre estompables)
  blender -b --factory-startup --python tools/maps-blender/gym3_export.py -- dump               liste les objets (nom, triangles, materiaux, extras) sans ecrire
  --tex : rejoue d'abord les feuilles (gym3_tex_mobilier.main() : terrain / props / decals + layout.json ; fans.png et murs.png ont leurs propres scripts) ; sinon les PNG deja versionnes dans gym3-tex/ servent tels quels.
Ce que fait la preparation :
  - lumieres, camera et mannequins ne sortent pas ; hierarchie et noms static_ / phys_ / break_ / move_ gardes, extras mass / collider / friction ecrits ;
  - tous les emissifs (lentilles, neons, halos, fenetres) passent dans UN materiau `M_glow` : l'intensite est cuite dans COLOR_0 (couleur x force / GLOW_NORM), le moteur applique GLOW_NORM ;
  - M_props : faces arriere eliminees (la coque d'encre cuite dans le maillage ne se voit que par son envers, comme dans les rendus Blender) ;
  - un seul materiau par primitive : les fentes de materiau dupliquees sont fusionnees ; sommets orphelins supprimes ;
  - les gradins (`move_bleachers`) sont fixes (collider `none` : le moteur les traite en decor) ; leurs collisions en marches sont dans gymColliders.ts.
Controle : les cotes codees dans gymColliders.ts (sol, ring, scene, gradins) sont comparees aux boites des objets de la scene ; un ecart de plus de 5 cm arrete l'export (code 2).
Repere : jeu (x est, y haut, z SUD) ; Blender = (x, -z, y) ; l'exporteur glTF (y haut) redonne le repere du jeu.
"""
import os, sys, json, math

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
if HERE not in sys.path: sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = next((a for a in argv if a in ('export', 'dump', 'occl', 'trim')), 'dump')
OUT_GLB = os.path.join(REPO, 'public', 'assets', 'arenas', 'gym.glb')
OUT_TS = os.path.join(REPO, 'src', 'scene', 'maps', 'gymColliders.ts')
OUT_MANIFEST = os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'lotK-gym.manifest.json')
GLOW_NORM = 4.0           # le moteur multiplie le COLOR_0 du materiau M_glow par cette valeur (extras `gain` du materiau)
SHADOW_CASTERS = ('static_ring_structure', 'static_ring_posts')   # le ring : seul decor fixe qui projette une ombre (perf mobile)
TOL = 0.05                # ecart toleré entre les cotes de gymColliders.ts et la scene (m)

os.environ['GYM_NOCLIP'] = '1'                      # l'alpha-clip de Blender (noeud Math) n'existe pas en glTF : le moteur decoupe a 0,5 (alphaTest)
sys.argv = [sys.argv[0], '--', '1', '--fast']
if '--tex' in argv:
    import gym3_tex                                    # noqa : charge les modules de feuilles
    import gym3_tex_mobilier                           # entree reelle des feuilles : decalques du mobilier (lot H) + rangement MaxRects ; gym3_tex.main() seul perd les cases jcard_*, wet_face...
    gym3_tex_mobilier.main()
import bpy, bmesh
from mathutils import Vector
import gym3_common as C
import gym3
gym3.build_scene()

HX, HZ, HH, RING_Y, STAGE_Y = C.HX, C.HZ, C.HH, C.RING_Y, C.STAGE_Y


def game(v):                                       # point Blender -> jeu
    return (v.x, v.z, -v.y)


def bbox_game(o):
    pts = [game(o.matrix_world @ Vector(c)) for c in o.bound_box]
    return tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))


def read_colboxes():
    """Boites des colliders multi-boites du lot J (empties `colbox_<tag>_<n>`, position = centre, echelle = demi-taille, repere de l'objet parent) -> {tag: [(x0,y0,z0,x1,y1,z1) en repere JEU]}."""
    out = {}
    for e in sorted((o for o in bpy.data.objects if o.type == 'EMPTY' and o.name.startswith('colbox_')), key=lambda o: o.name):
        pts = [game(e.matrix_world @ Vector((sx, sy, sz))) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        out.setdefault(e.name.split('_')[1], []).append(tuple(min(p[i] for p in pts) for i in range(3)) + tuple(max(p[i] for p in pts) for i in range(3)))
    return out


def clean():
    """Garde les maillages et les racines `break_*` (empties du lot J, parents des morceaux) ; les lumieres de gym3, la camera et les empties `colbox_*` (deja lus) ne sortent pas."""
    for o in list(bpy.data.objects):
        if o.type == 'MESH' or (o.type == 'EMPTY' and o.name.startswith('break_')): continue
        bpy.data.objects.remove(o, do_unlink=True)


def strip_orphans():
    n = 0
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        dead = [v for v in bm.verts if not v.link_faces]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context='VERTS'); n += len(dead); bm.to_mesh(o.data); o.data.update()
        bm.free()
    return n


def glow_of(m):
    """(couleur lineaire, force) d'un materiau emissif sans image, sinon None."""
    if m is None or not m.use_nodes: return None
    em = next((n for n in m.node_tree.nodes if n.type == 'EMISSION'), None)
    if em is None or any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes): return None
    return tuple(em.inputs['Color'].default_value), float(em.inputs['Strength'].default_value)


def make_glow_material():
    m = bpy.data.materials.new('M_glow'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'COLOR_0'
    nt.links.new(ca.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 1.0
    nt.links.new(bs.outputs[0], out.inputs[0])
    m['gain'] = GLOW_NORM
    m.use_backface_culling = False
    return m


def prepare_materials():
    """Emissifs -> M_glow + COLOR_0 ; M_props sans faces arriere ; une seule fente par materiau."""
    glow = make_glow_material()
    stat = {'glow_polys': 0}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data
        old = list(me.materials)
        if not old: continue
        gl = [glow_of(m) for m in old]
        new_names, new_mats, remap = [], [], []
        for i, m in enumerate(old):
            key = 'M_glow' if gl[i] else (m.name if m else '')
            if key not in new_names:
                new_names.append(key); new_mats.append(glow if gl[i] else m)
            remap.append(new_names.index(key))
        attr = None
        if any(gl):
            attr = me.color_attributes.new('COLOR_0', 'FLOAT_COLOR', 'CORNER')
            for li in range(len(me.loops)): attr.data[li].color = (1.0, 1.0, 1.0, 1.0)
        new_idx = []
        for p in me.polygons:
            g = gl[min(p.material_index, len(old) - 1)]
            if g and attr is not None:
                col, st = g; k = min(1.0, st / GLOW_NORM)
                for li in p.loop_indices: attr.data[li].color = (col[0] * k, col[1] * k, col[2] * k, 1.0)
                stat['glow_polys'] += 1
            new_idx.append(remap[min(p.material_index, len(old) - 1)])
        me.materials.clear()                       # vider remet les indices a 0 : on les ecrit apres
        for m in new_mats: me.materials.append(m)
        for p, k in zip(me.polygons, new_idx): p.material_index = k
    for m in bpy.data.materials:
        if m.name == 'M_props': m.use_backface_culling = True
    for m in list(bpy.data.materials):
        if m.users == 0: bpy.data.materials.remove(m)
    return stat


def tag_extras():
    for o in bpy.data.objects:
        if o.name.endswith('cart'): o['friction'] = 0.12          # chariots a roulettes : glissent (le moteur combine au minimum)
        if o.name == 'move_bleachers': o['collider'] = 'none'; o['mass'] = 0.0   # fixes : leurs marches sont des collisions statiques
        if o.name in SHADOW_CASTERS: o['shadow'] = 1                              # seuls ces decors fixes projettent une ombre dans le moteur (spec.shadowOnlyTagged)
    for m in bpy.data.materials:
        if m.name == 'M_props': m['alphaClip'] = 0.5


# ------------------------------------------------------------------ triangles invisibles (decor FIXE seulement : les accessoires basculent, leur dessous peut se voir)
FIXED_LIKE = ('static_', 'move_bleachers')
NEVER_TRIM = ('static_terrain', 'static_floor_decals')


def hidden_polys(o):
    """Indices de polygones qu'aucune camera du jeu ne voit (camera dans la salle, au-dessus du parquet, sous le plafond) :
    sous_sol  : face tournee vers le bas dont le sommet le plus haut est a <= 2 cm du parquet (dessous des objets poses), ou coque d'encre entierement sous le parquet ;
    toit      : face tournee vers le haut dont tous les sommets sont au-dessus du plafond (dessus du toit et du plafond) ;
    fans_dos  : dos des cartons de fans (tournes vers le nord pour les gradins, vers le sud pour ceux de la scene : la camera ne s'y trouve jamais) et face avant de leur coque d'encre (culling) ;
    mur_ext   : face d'un panneau de mur tournee vers l'exterieur, sur la moitie exterieure de son epaisseur."""
    mw = o.matrix_world; r3 = mw.to_3x3(); out = {'sous_sol': [], 'toit': [], 'mur_ext': [], 'fans_dos': []}
    me = o.data
    for p in me.polygons:
        pts = [game(mw @ me.vertices[v].co) for v in p.vertices]
        n = r3 @ p.normal; ng = (n.x, n.z, -n.y); ymax = max(q[1] for q in pts); ymin = min(q[1] for q in pts)
        if (ng[1] < -0.5 and ymax <= 0.02) or ymax < -0.001: out['sous_sol'].append(p.index)
        elif ng[1] > 0.5 and ymin >= 8.7 and o.name in ('static_roof', 'static_ceiling', 'static_set_dressing', 'static_ring_rig'): out['toit'].append(p.index)
        elif (o.name == 'static_fans_cardboard' and ng[2] < -0.5) or (o.name == 'static_stage_fans' and ng[2] > 0.5): out['fans_dos'].append(p.index)
        elif o.name.startswith('static_wallpanel'):
            cx = sum(q[0] for q in pts) / len(pts); cz = sum(q[2] for q in pts) / len(pts)
            if (abs(ng[0]) > 0.7 and cx * ng[0] > 0 and abs(cx) > HX + 0.25) or (abs(ng[2]) > 0.7 and cz * ng[2] > 0 and abs(cz) > HZ + 0.25): out['mur_ext'].append(p.index)
    return out


def strip_hidden(apply=True):
    tot = {'sous_sol': 0, 'toit': 0, 'mur_ext': 0, 'fans_dos': 0}; per = {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.name.startswith(FIXED_LIKE) or o.name in NEVER_TRIM: continue
        h = hidden_polys(o); idx = set(i for v in h.values() for i in v)
        if not idx: continue
        tri = {k: sum(len(o.data.polygons[i].vertices) - 2 for i in v) for k, v in h.items()}
        per[o.name] = tri
        for k, v in tri.items(): tot[k] += v
        if apply:
            bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in idx], context='FACES')
            dead = [v for v in bm.verts if not v.link_faces]
            if dead: bmesh.ops.delete(bm, geom=dead, context='VERTS')
            bm.to_mesh(o.data); o.data.update(); bm.free()
    return tot, per


def casse_game_extras():
    """Pose cassee de chaque morceau (lot J : `casse_loc` / `casse_rot`, repere Blender de la racine) convertie dans le repere du glTF (y haut, relatif a la racine) :
    extras `casse_pos` [x, y, z] et `casse_quat` [x, y, z, w]. Calculee par la matrice locale reelle du morceau (parent-inverse compris), donc identique a ce que l'exporteur ecrit pour la pose intacte."""
    from mathutils import Matrix, Euler
    C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    n = 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'casse_loc' not in o: continue
        loc0, rot0 = o.location.copy(), o.rotation_euler.copy()
        o.location = Vector(o['casse_loc']); o.rotation_euler = Euler(o['casse_rot'], 'XYZ')
        bpy.context.view_layer.update()
        m = C @ o.matrix_local @ C.transposed()
        t, q, _ = m.decompose()
        o['casse_pos'] = [round(t.x, 4), round(t.y, 4), round(t.z, 4)]; o['casse_quat'] = [round(q.x, 5), round(q.y, 5), round(q.z, 5), round(q.w, 5)]
        o.location, o.rotation_euler = loc0, rot0
        n += 1
    bpy.context.view_layer.update()
    return n


def rows():
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); t = sum(len(p.vertices) - 2 for p in me.polygons); ev.to_mesh_clear()
        lo, hi = bbox_game(o)
        out.append(dict(name=o.name, parent=o.parent.name if o.parent else None, tris=t, mats=[m.name if m else '' for m in o.data.materials],
                        mass=o.get('mass'), collider=o.get('collider'), friction=o.get('friction'), min=[round(x, 2) for x in lo], max=[round(x, 2) for x in hi]))
    return sorted(out, key=lambda r: r['name'])


# ------------------------------------------------------------------ collisions statiques (cotes du plan R-I, comparees a la scene)
def box(id_, x0, x1, z0, z1, top, bottom):
    return dict(id=id_, pos=[round((x0 + x1) / 2, 3), round((top + bottom) / 2, 3), round((z0 + z1) / 2, 3)],
                collider=dict(type='box', hx=round((x1 - x0) / 2, 3), hy=round((top - bottom) / 2, 3), hz=round((z1 - z0) / 2, 3)))


def cyl(id_, x, z, r, y0, y1):
    return dict(id=id_, pos=[round(x, 3), round((y0 + y1) / 2, 3), round(z, 3)], collider=dict(type='cylinder', radius=r, halfHeight=round((y1 - y0) / 2, 3)))


def static_colliders(colboxes=None):
    colboxes = colboxes or {}
    out = []
    W = 0.6                                                    # epaisseur des murs invisibles (m), vers l'exterieur
    out.append(box('sol', -HX - W, HX + W, -HZ - W, HZ + W, 0.0, -0.5))
    out += [box('mur-nord', -HX - W, HX + W, -HZ - W, -HZ, 14.0, -0.5), box('mur-sud', -HX - W, HX + W, HZ, HZ + W, 14.0, -0.5),
            box('mur-ouest', -HX - W, -HX, -HZ - W, HZ + W, 14.0, -0.5), box('mur-est', HX, HX + W, -HZ - W, HZ + W, 14.0, -0.5)]
    out.append(box('plafond', -HX - W, HX + W, -HZ - W, HZ + W, HH + 1.0, HH - 0.25))
    out.append(box('ring', -8, 8, -8, 8, RING_Y, 0.0))        # tablier 16 x 16 m, plein jusqu'au sol (jupe)
    for sx in (-1, 1):                                          # marches d'acier aux quatre coins : palier a hauteur du tablier, puis une marche de 0,56 m
        for sy in (-1, 1):
            zc = sy * 6.2
            xa = sorted((sx * 8.0, sx * 8.7)); xb = sorted((sx * 8.7, sx * 9.4))
            out.append(box(f'ring-palier-{sx}{sy}', xa[0], xa[1], zc - 0.7, zc + 0.7, RING_Y, 0.0))
            out.append(box(f'ring-marche-{sx}{sy}', xb[0], xb[1], zc - 0.7, zc + 0.7, 0.56, 0.0))
            out.append(cyl(f'poteau-{sx}{sy}', sx * 7.7, sy * 7.7, 0.2, RING_Y, RING_Y + 1.7))
    if colboxes.get('stage'):                                   # lot J : 7 boites (estrade, 2 x 2 marches, 2 colonnes), lues dans la scene
        for k, (x0, y0, z0, x1, y1, z1) in enumerate(colboxes['stage'], 1): out.append(box(f'scene-{k}', x0, x1, z0, z1, y1, y0))
    else:
        out.append(box('scene', -10.0, 10.0, 13.0, 15.9, STAGE_Y, 0.0))
        for sx in (-1, 1):                                      # escalier de la scene : 3 marches (0,4 / 0,8 / 1,2 m)
            for (a, b, top) in ((10.8, 11.2, 0.4), (10.4, 10.8, 0.8), (10.0, 10.4, STAGE_Y)):
                xs = sorted((sx * a, sx * b)); out.append(box(f'scene-marche-{sx}-{top}', xs[0], xs[1], 13.0, 15.2, top, 0.0))
    if colboxes.get('bleachers'):                               # lot J : une boite par rang
        for k, (x0, y0, z0, x1, y1, z1) in enumerate(colboxes['bleachers']): out.append(box(f'gradin-{k}', x0, x1, z0, z1, y1, y0))
    else:
        for i in range(5):                                      # gradins : 5 rangs de 0,9 m de profondeur, 0,45 m de haut chacun
            zf = -10.6 - 0.9 * i; out.append(box(f'gradin-{i}', -16.0, 16.0, zf - 0.9, zf, 0.45 * (i + 1), 0.0))
    return out


def check_against_scene(colliders):
    """Compare les cotes en dur a la scene ; renvoie la liste des ecarts."""
    bad = []
    by = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
    def expect(label, got, want):
        if abs(got - want) > TOL: bad.append(f'{label} : scene {got:.3f} / cote {want:.3f}')
    lo, hi = bbox_game(by['static_terrain']); expect('terrain x min', lo[0], -HX); expect('terrain x max', hi[0], HX); expect('terrain z min', lo[2], -HZ); expect('terrain z max', hi[2], HZ); expect('terrain dessus', hi[1], 0.0)
    def around(label, got, want, slack=1.2):      # le maillage peut depasser la cote (rails, palettes, marches), jamais rester en deca
        if got < want - TOL or got > want + slack: bad.append(f'{label} : scene {got:.3f} / cote {want:.3f} (marge {slack} m)')
    lo, hi = bbox_game(by['static_ring_structure'])
    around('ring x max', hi[0], 9.4); around('ring x min', -lo[0], 9.4); around('ring z max', hi[2], 8.0); around('ring z min', -lo[2], 8.0)
    lo, hi = bbox_game(by['static_stage']); around('scene z min', lo[2], 13.0 - 0.08, 0.05)
    around('scene x max', hi[0], 11.2, 0.1); around('scene x min', -lo[0], 11.2, 0.1)
    lo, hi = bbox_game(by['move_bleachers']); around('gradins x max', hi[0], 16.0, 0.2); around('gradins x min', -lo[0], 16.0, 0.2); around('gradins z arriere', -lo[2], 15.1, 0.3)
    return bad


def write_ts(colliders):
    def num(v): return ('%.3f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
    lines = ["// GENERE par tools/maps-blender/gym3_export.py : ne pas editer a la main (relancer l'export).",
             "// Collisions statiques du gymnase de Millbrook (cotes du plan R-I, verifiees contre la scene Blender a chaque export). Repere du jeu, y = 0 sur le parquet.",
             "import type { StaticCollider } from './types';", '',
             f"export const GYM_HALF_X = {num(HX)};", f"export const GYM_HALF_Z = {num(HZ)};", f"export const GYM_CEILING_Y = {num(HH)};",
             f"export const GYM_RING_Y = {num(RING_Y)};", f"export const GYM_STAGE_Y = {num(STAGE_Y)};", '',
             'export const GYM_COLLIDERS: StaticCollider[] = [']
    for c in colliders:
        k = c['collider']; spec = ', '.join(f'{a}: {num(b)}' for a, b in k.items() if a != 'type')
        lines.append(f"  {{ id: '{c['id']}', pos: [{', '.join(num(v) for v in c['pos'])}], collider: {{ type: '{k['type']}', {spec} }} }},")
    lines.append('];')
    os.makedirs(os.path.dirname(OUT_TS), exist_ok=True)
    open(OUT_TS, 'w', encoding='utf8', newline='\n').write('\n'.join(lines) + '\n')


# ------------------------------------------------------------------ occlusion : quels objets du decor se retrouvent entre la camera du jeu et un combattant ?
CAM_BOUNDS = ((-HX + 0.6, 0.6, -10.3), (HX - 0.6, 4.8, 12.8))     # = cameraBounds de la MapDef (gym.ts)


def fit_in_bounds(chest, want, leve=0.7, leve_max=3.5):                # miroir de src/scene/camera/bounds.ts
    (x0, y0, z0), (x1, y1, z1) = CAM_BOUNDS
    ox = min(max(chest[0], x0), x1); oz = min(max(chest[2], z0), z1)
    dx, dz = want[0] - ox, want[2] - oz; t = 1.0
    if dx > 0 and want[0] > x1: t = min(t, (x1 - ox) / dx)
    elif dx < 0 and want[0] < x0: t = min(t, (x0 - ox) / dx)
    if dz > 0 and want[2] > z1: t = min(t, (z1 - oz) / dz)
    elif dz < 0 and want[2] < z0: t = min(t, (z0 - oz) / dz)
    lost = (1 - t) * math.hypot(dx, dz)
    y = min(max(want[1] + min(lost * leve, leve_max), y0), y1)
    return (ox + dx * t, y, oz + dz * t)


def floor_y(x, z):
    if abs(x) < 8 and abs(z) < 8: return RING_Y
    if z > 13.0 and abs(x) < 10: return STAGE_Y
    return 0.0


def occlusion_scan():
    import collections
    from pool_lib import G
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    hits = collections.Counter(); first = {}; n = 0; blocked = 0
    xs = [-17 + 3.4 * i for i in range(11)]; zs = [-9.5 + 3.1 * j for j in range(8)] + [14.2]
    dirs = [(math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)) for a in range(8)]
    for x in xs:
        for z in zs:
            for dxn, dzn in dirs:
                ox, oz = x + 3.5 * dxn, z + 3.5 * dzn
                if abs(ox) > HX - 1 or oz < -HZ + 1 or oz > HZ - 1: continue
                P = (x, floor_y(x, z), z); O = (ox, floor_y(ox, oz), oz)
                if P[1] > 0.01 and (O[1] < 0.01): continue         # pas de duel de part et d'autre d'une marche : cas rare
                for me_, op_ in ((P, O), (O, P)):
                    f = Vector((op_[0] - me_[0], 0, op_[2] - me_[2])); f.normalize(); right = Vector((-f.z, 0, f.x))
                    want = Vector(me_) - f * 6.5 + right * 2.0 + Vector((0, 3.6, 0))
                    cam = fit_in_bounds((me_[0], me_[1] + 1.2, me_[2]), (want.x, want.y, want.z))
                    n += 1; seen = set()
                    for T in (P, O):
                        for hh in (0.8, 1.5):
                            o = G(*cam); tgt = G(T[0], T[1] + hh, T[2]); d = tgt - o; dist = d.length; d.normalize()
                            org = o.copy(); remain = dist - 0.05
                            while remain > 0.02:                       # traverse les surfaces non pertinentes : on veut TOUS les objets sur le trajet
                                hit, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, org, d, distance=remain)
                                if not hit: break
                                seen.add(ob.name); step = (loc - org).length + 0.01; org = loc + d * 0.01; remain -= step
                    if seen: blocked += 1
                    for nme in seen:
                        hits[nme] += 1; first.setdefault(nme, (round(me_[0], 1), round(me_[2], 1), tuple(round(c, 1) for c in cam)))
    print('OCCLUSION : %d vues testees, %d avec au moins un objet entre la camera et un combattant' % (n, blocked))
    for nme, c in hits.most_common(): print('  %-28s %4d vues  (1re : joueur %s camera %s)' % (nme, c, first[nme][:2], first[nme][2]))


def main():
    colboxes = read_colboxes()
    clean()
    trimmed = strip_hidden(apply=(MODE != 'trim'))[0] if MODE != 'trim' else {}
    orphans = strip_orphans()
    st = prepare_materials()
    tag_extras()
    npose = casse_game_extras()
    data = rows()
    total = sum(r['tris'] for r in data)
    if MODE == 'trim':
        tot, per = strip_hidden(apply=False)
        for k, v in per.items(): print('  %-28s %s' % (k, v))
        print('TRIM total', tot, 'somme', sum(tot.values()), 'sur', total); return
    if MODE == 'dump':
        for r in data:
            print('%-30s %6d tri  mass=%s coll=%s fr=%s  min=%s max=%s  mats=%s parent=%s' % (r['name'], r['tris'], r['mass'], r['collider'], r['friction'], r['min'], r['max'], ','.join(r['mats']), r['parent']))
        print('TOTAL objets', len(data), 'poses cassees', npose, 'triangles', total, 'triangles caches retires', sum(trimmed.values()), trimmed, 'sommets orphelins supprimes', orphans, 'polygones emissifs', st['glow_polys'])
        return
    if MODE == 'occl':
        occlusion_scan(); return
    cols = static_colliders(colboxes)
    bad = check_against_scene(cols)
    if bad:
        print('ECART cotes / scene :'); [print('  -', b) for b in bad]
        sys.exit(2)
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'EMPTY'): o.select_set(True)      # les racines break_* (empties) portent la hierarchie des morceaux
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    kw = dict(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=True, export_extras=True, export_yup=True,
              export_image_format='WEBP', export_texcoords=True, export_normals=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
              export_animations=False, export_skins=False, export_morph=False, export_vertex_color='MATERIAL', export_texture_dir='')
    while True:
        try: bpy.ops.export_scene.gltf(**kw); break
        except TypeError as e:
            bad_kw = str(e).split('"')[1] if '"' in str(e) else None
            print('parametre inconnu', e, '->', bad_kw)
            if bad_kw in kw: kw.pop(bad_kw)
            else: raise
    write_ts(cols)
    os.makedirs(os.path.dirname(OUT_MANIFEST), exist_ok=True)
    json.dump(dict(objects=data, hidden_triangles_removed=trimmed, orphans_removed=orphans, glow_norm=GLOW_NORM, colliders=len(cols)), open(OUT_MANIFEST, 'w'), indent=1)
    print('EXPORT OK', OUT_GLB, os.path.getsize(OUT_GLB), 'octets;', len(data), 'objets;', total, 'triangles; collisions statiques', len(cols))


main()
