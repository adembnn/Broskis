"""Gymnase v3, lot J : casse et physique. Applique APRES la construction de la scene (accroche : derniere ligne de gym3.py), travaille par nom d'objet, ne modifie aucun fichier de construction.

Ce que fait `apply()` :
  1. chaque `break_<nom>` (un maillage) devient un EMPTY racine `break_<nom>` (meme transformation, `mass` total, `collider` = box) dont les enfants sont les morceaux `break_<nom>_p1...` (maillages, `mass` et `collider` = box chacun,
     origine au centre de la boite du morceau). Les morceaux sont des grappes de composantes de l'ancien maillage : AUCUNE coupe de geometrie, donc aucune face ajoutee ; chaque morceau garde la coque d'encre cuite de ses faces
     (la coque est la 2e moitie des sommets, une composante par composante source : elle suit son morceau).
  2. etat casse : chaque morceau porte `casse_loc` (x, y, z, repere de la racine) et `casse_rot` (euler XYZ, radians) = sa pose de repos une fois brise : pose sur une face stable, ras du sol (z mini = 0), au moins 12 mm de jeu avec tout autre morceau
     (coques comprises), jamais flottant. Le tapis (`tapis` = 1, cle `rug` : tapis des juges) reste a sa place et ne compte pas dans les jeux entre morceaux. Le moteur peut s'en servir comme pose finale ou laisser la physique faire.
  3. `gradins_box_halo` (enfant du boitier) : la racine porte `cache_si_casse = "gradins_box_halo"` et le halo `visible_si_casse = 0`.
  4. colliders : `move_bleachers` -> `collider = "boxes"` (un parallelepipede par rang, enfants `colbox_bleachers_N`, JSON dans `collider_boxes`) ; `static_stage` -> idem (estrade, marches, colonnes).
     Un `colbox_*` est un EMPTY cube : sa position est le centre, son echelle la demi-taille (repere de l'objet parent, Blender).
  Aucune face n'est ajoutee ni retiree (solde de triangles : 0) ; l'ordre des sommets (sources puis coque, meme rang) est conserve pour que gym3_checks reconnaisse la coque de chaque morceau.
Modes (ligne de commande) :  blender -b --factory-startup --python gym3_casse.py -- verifier|rendre [--out=dossier]
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

CLR = 0.013          # jeu minimal entre morceaux casses (m, repere racine ; echelle >= 1, donc >= 13 mm dans le monde)
MIN_PIECES = 3

# ------------------------------------------------------------------ decoupe : un predicat par morceau, premier qui correspond ; predicat None = reste (repli)
def _band(v, cuts):
    return sum(1 for c in cuts if v >= c)

def _chair_row(c, d):
    return _band(c[1], (-0.6, 0.02, 0.58))

def _judges(c, d):
    if d[2] < 0.07 and d[1] > 2.0 and c[2] < 0.1: return 'rug'
    if c[0] < -0.55: return 'chair%d' % _band(c[1], (-0.4, 0.4))
    return 'top' if (c[2] >= 0.72 and c[0] > -0.5) else 'body'

def _merch(c, d):
    if d[2] > 1.5 and d[0] < 0.2 and d[1] < 0.2: return 'postL' if c[1] < 0 else 'postR'
    return 'rail' if c[2] >= 1.35 else 'table'

def _crates(c, d):
    return 'top' if c[2] > 0.5 else 'side' if c[1] < -0.3 else 'bottom'

def _gradins_box(c, d):
    return 'head' if 1.25 <= c[2] <= 1.65 else 'beacon' if c[2] > 1.65 else 'post' if c[2] > 0.1 else 'base'

def _booth(c, d):
    if c[2] >= 2.25: return 'roof'
    if c[2] > 1.88 and c[0] > 0.28: return 'sign'
    if d[2] > 1.0 or (c[0] < -0.3 and c[2] > 1.1): return 'frame'
    return 'base' if (c[2] < 0.55 and d[2] < 0.6) else 'counter'

def _soda(c, d):
    if c[2] > 1.78: return 'cap'
    if c[0] > 0.4 and c[2] < 0.2 and d[2] < 0.3: return 'cans'
    if c[0] > 0.38 and d[0] < 0.2: return 'front'
    return 'body'

# nom d'objet -> (fonction de classement, ordre des morceaux)
SPECS = {
    'break_chairrow0': (_chair_row, (0, 1, 2, 3)), 'break_chairrow1': (_chair_row, (0, 1, 2, 3)), 'break_chairrow2': (_chair_row, (0, 1, 2, 3)),
    'break_judges_table': (_judges, ('body', 'top', 'chair0', 'chair1', 'chair2', 'rug')),
    'break_merch': (_merch, ('table', 'rail', 'postL', 'postR')),
    'break_crates': (_crates, ('bottom', 'side', 'top')),
    'break_gradins_box': (_gradins_box, ('post', 'head', 'beacon', 'base')),
    'break_nigel_booth': (_booth, ('counter', 'frame', 'roof', 'sign', 'base')),
    'break_soda': (_soda, ('body', 'front', 'cap', 'cans')),
}

# ------------------------------------------------------------------ maillage : composantes, coque
def poly_comps(me):
    parent = list(range(len(me.vertices)))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for p in me.polygons:
        vs = p.vertices
        for a in vs[1:]: parent[find(a)] = find(vs[0])
    return [find(p.vertices[0]) for p in me.polygons], find

def is_decal(me, p):
    m = me.materials[p.material_index] if p.material_index < len(me.materials) else None
    return bool(m) and m.name == 'M_decals'

def classify(me):
    """-> (sources, hull_of) : sources = {racine: [indices de polygones]} des composantes source (sommets < moitie), hull_of[racine] = racine de la coque ; decals = ensemble des racines de decalques."""
    n = len(me.vertices); half = n // 2
    cid, find = poly_comps(me)
    comp = {}
    for p, r in zip(me.polygons, cid): comp.setdefault(r, []).append(p.index)
    src = {r: ps for r, ps in comp.items() if min(me.polygons[ps[0]].vertices) < half}
    for r, ps in src.items():
        assert all(max(me.polygons[i].vertices) < half for i in ps), 'structure source/coque inattendue'
    hull_of = {r: find(me.polygons[ps[0]].vertices[0] + half) for r, ps in src.items()}
    decals = {r for r, ps in src.items() if all(is_decal(me, me.polygons[i]) for i in ps)}
    return comp, src, hull_of, decals

def bbox_of(me, ps):
    vs = {v for i in ps for v in me.polygons[i].vertices}
    co = [me.vertices[v].co for v in vs]
    lo = Vector((min(c[0] for c in co), min(c[1] for c in co), min(c[2] for c in co))); hi = Vector((max(c[0] for c in co), max(c[1] for c in co), max(c[2] for c in co)))
    return lo, hi

def sub_mesh(me, polys, name):
    """Nouveau maillage des seuls polygones `polys` (materiaux, UV et lissage conserves)."""
    keep = set(polys); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for m in me.materials: out.materials.append(m)
    return out

# ------------------------------------------------------------------ etat casse
ORIENT = [Matrix.Rotation(a, 3, 'X') for a in (0, math.pi / 2, math.pi, -math.pi / 2)] + [Matrix.Rotation(a, 3, 'Y') for a in (math.pi / 2, -math.pi / 2)]

def _bvh(verts, polys): return BVHTree.FromPolygons(verts, polys, epsilon=0.0)

def _clear_of(vw, pw, others):
    """Vrai si le morceau (sommets vw, polygones pw) ne touche aucun autre et reste a CLR au moins (distance sommet -> surface dans les deux sens + recouvrement)."""
    t = _bvh(vw, pw)
    for (tv, tp, tt) in others:
        if t.overlap(tt): return False
        for v in vw:
            r = tt.find_nearest(v, CLR)
            if r[0] is not None: return False
        for v in tv:
            r = t.find_nearest(v, CLR)
            if r[0] is not None: return False
    return True

def compute_poses(root, pieces):
    rng = random.Random(root.name)
    data = []
    for pc in pieces:
        me = pc.data; verts = [v.co.copy() for v in me.vertices]; polys = [list(p.vertices) for p in me.polygons]
        data.append((pc, verts, polys, max(v.z for v in verts) - min(v.z for v in verts)))
    gc = sum((Vector((pc.location.x, pc.location.y, 0)) for pc in pieces), Vector()) / len(pieces)
    placed = []; poses = {}
    for pc, verts, polys, h in sorted(data, key=lambda t: -len(t[1])):
        c0 = pc.location.copy()
        hs = []
        for R in ORIENT:
            zs = [(R @ v).z for v in verts]; hs.append(max(zs) - min(zs))
        mh = min(hs); cand = [i for i, x in enumerate(hs) if x <= mh * 1.35 + 0.02]
        flat = bool(pc.get('tapis'))
        R0 = ORIENT[0] if (flat or (0 in cand and h < 0.5)) else ORIENT[rng.choice(cand)]      # un morceau bas reste a l'endroit (ses accessoires dessus), un morceau haut se couche
        yaw = 0.0 if flat else rng.uniform(-0.9, 0.9) if len(pieces) < 5 else rng.uniform(-math.pi, math.pi)
        R = Matrix.Rotation(yaw, 3, 'Z') @ R0
        rv = [R @ v for v in verts]; dz = -min(v.z for v in rv)
        d0 = Vector((c0.x, c0.y, 0)) - gc
        d0 = d0.normalized() if d0.length > 0.05 else Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
        found = None
        for k in range(0, 120):
            if flat: break
            for a in (0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9, 2.6, -2.6, math.pi):
                dd = Matrix.Rotation(a, 3, 'Z') @ d0; pos = Vector((c0.x + dd.x * k * 0.04, c0.y + dd.y * k * 0.04, dz))
                vw = [pos + v for v in rv]
                if _clear_of(vw, polys, placed): found = (pos, vw); break
            if found: break
        if flat:
            pos = Vector((c0.x, c0.y, dz)); vw = [pos + v for v in rv]; found = (pos, vw)
        if not found: raise RuntimeError('pas de pose casse pour ' + pc.name)
        pos, vw = found
        poses[pc.name] = (pos, R.to_euler('XYZ'))
        if not flat: placed.append((vw, polys, _bvh(vw, polys)))
    return poses


def touch_graph(me, src, decals):
    """Graphe de contact des composantes source (hors decalques) : arete si les surfaces se coupent ou se touchent a moins de 1 mm (meme critere que gym3_checks)."""
    co = [v.co for v in me.vertices]; roots = [r for r in src if r not in decals]
    trees = {r: BVHTree.FromPolygons(co, [list(me.polygons[i].vertices) for i in src[r]], epsilon=0.0) for r in roots}
    vsets = {r: sorted({v for i in src[r] for v in me.polygons[i].vertices}) for r in roots}
    edges = {r: set() for r in roots}
    for i, a in enumerate(roots):
        for b in roots[i + 1:]:
            hit = trees[a].overlap(trees[b]) != []
            if not hit: hit = any(trees[b].find_nearest(co[v], 0.001)[0] is not None for v in vsets[a]) or any(trees[a].find_nearest(co[v], 0.001)[0] is not None for v in vsets[b])
            if hit: edges[a].add(b); edges[b].add(a)
    return edges

def rebalance(groups, edges, vol):
    """Un morceau ne doit pas contenir de composante qui ne touche aucune autre du meme morceau : chaque amas isole (hors le plus gros) passe au morceau voisin avec lequel il a le plus de contacts.
    Un amas sans voisin reste en place (piece deja flottante dans la scene d'origine)."""
    owner = {r: k for k, rs in groups.items() for r in rs}
    for _ in range(6):
        moved = False
        for k in list(groups):
            rs = set(groups[k]); seen = set(); clusters = []
            for r in rs:
                if r in seen: continue
                stack = [r]; cl = set()
                while stack:
                    x = stack.pop()
                    if x in cl: continue
                    cl.add(x); stack += [y for y in edges[x] if y in rs and y not in cl]
                seen |= cl; clusters.append(cl)
            if len(clusters) < 2: continue
            clusters.sort(key=lambda c: -sum(vol[r] for r in c))
            for cl in clusters[1:]:
                votes = {}
                for r in cl:
                    for y in edges[r]:
                        if owner[y] != k: votes[owner[y]] = votes.get(owner[y], 0) + 1
                if not votes: continue
                dest = max(votes, key=votes.get)
                for r in cl: groups[k].remove(r); groups[dest].append(r); owner[r] = dest
                moved = True
        if not moved: break
    for k in [k for k, v in groups.items() if not v]: del groups[k]

# ------------------------------------------------------------------ transformation d'un objet break_ en racine + morceaux
def split_break(ob):
    spec = SPECS.get(ob.name)
    if spec is None: return None
    classify_fn, order = spec
    me = ob.data; comp, src, hull_of, decals = classify(me)
    groups = {}; dec_list = []
    for r, ps in src.items():
        lo, hi = bbox_of(me, ps); c = (lo + hi) / 2; d = hi - lo
        if r in decals: dec_list.append((r, c)); continue
        key = classify_fn(c, d); groups.setdefault(key, []).append(r)
    assert set(groups) <= set(order), (ob.name, sorted(map(str, groups)))
    cv = {r: max(1e-4, math.prod(bbox_of(me, src[r])[1] - bbox_of(me, src[r])[0])) for r in src}
    rebalance(groups, touch_graph(me, src, decals), cv)
    boxes = {r: bbox_of(me, src[r]) for k, rs in groups.items() for r in rs}
    for r, c in dec_list:          # un decalque suit le morceau dont la boite est la plus proche de son centre
        def dist(b): lo, hi = b; return Vector([max(lo[i] - c[i], 0, c[i] - hi[i]) for i in range(3)]).length
        host = min(boxes, key=lambda x: dist(boxes[x]))
        groups[next(k for k, rs in groups.items() if host in rs)].append(r)
    order = [k for k in order if k in groups]
    assert len(order) >= MIN_PIECES, (ob.name, order)
    name = ob.name; mass = float(ob.get('mass', 10.0)); children = list(ob.children); coll = ob.users_collection[0]
    ob.name = name + '__old'
    root = bpy.data.objects.new(name, None); root.empty_display_size = 0.4
    root.location = ob.location; root.rotation_euler = ob.rotation_euler; root.scale = ob.scale
    coll.objects.link(root)
    if ob.parent: root.parent = ob.parent
    vols = []; pieces = []; cvol = lambda r: max(1e-4, math.prod(bbox_of(me, src[r])[1] - bbox_of(me, src[r])[0]))
    for i, key in enumerate(order, 1):
        rs = groups[key]; polys = []
        for r in rs:
            polys += src[r]
            polys += comp[hull_of[r]]
        pm = sub_mesh(me, polys, f'{name}_p{i}')
        co = [v.co for v in pm.vertices]
        lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co))); hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
        ctr = (lo + hi) / 2
        for v in pm.vertices: v.co -= ctr
        po = bpy.data.objects.new(f'{name}_p{i}', pm); po.location = ctr; po.parent = root
        coll.objects.link(po); pieces.append(po); po['piece'] = key; po['tapis'] = 1 if key == 'rug' else 0
        vols.append(sum(cvol(r) for r in rs if r not in decals) or 1e-4)
    tot = sum(vols)
    for po, v in zip(pieces, vols):
        po['mass'] = round(max(0.2, mass * v / tot), 2); po['collider'] = 'box'
    root['mass'] = mass; root['collider'] = 'box'; root['casse_pieces'] = len(pieces)
    for ch in children:                     # halo, etc. : meme repere local qu'avant
        m = ch.matrix_parent_inverse.copy(); ch.parent = root; ch.matrix_parent_inverse = m
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
    poses = compute_poses(root, pieces)
    for po in pieces:
        pos, rot = poses[po.name]
        po['casse_loc'] = [round(x, 4) for x in pos]; po['casse_rot'] = [round(x, 5) for x in rot]
    return root

BLEACHERS_ROWS = 5

def add_colbox(parent, name, lo, hi):
    e = bpy.data.objects.new(name, None); e.empty_display_type = 'CUBE'; e.empty_display_size = 1.0
    e.location = [(a + b) / 2 for a, b in zip(lo, hi)]; e.scale = [(b - a) / 2 for a, b in zip(lo, hi)]
    (parent.users_collection[0]).objects.link(e); e.parent = parent
    return e

def multibox(ob, tag, boxes):
    for k, (lo, hi) in enumerate(boxes, 1): add_colbox(ob, f'colbox_{tag}_{k}', lo, hi)
    ob['collider'] = 'boxes'
    ob['collider_boxes'] = json.dumps([[round(c, 3) for c in (*lo, *hi)] for lo, hi in boxes])

def bleachers_collider(ob):
    co = [v.co for v in ob.data.vertices]
    x0, x1 = min(c.x for c in co), max(c.x for c in co)
    D, H, y0 = 0.9, 0.45, 10.6           # constantes de build_bleachers (5 rangs de 0,45 m, profondeur 0,9 m, premier bord a y = 10,6 en repere Blender)
    boxes = [((x0 + 0.03, y0 + D * i, 0.0), (x1 - 0.03, y0 + D * (i + 1), H * (i + 1))) for i in range(BLEACHERS_ROWS)]
    assert abs(max(c.y for c in co) - (y0 + D * BLEACHERS_ROWS + 0.0)) < 0.5, 'gradins deplaces : colliders a recalculer'
    multibox(ob, 'bleachers', boxes)

def stage_collider(ob):
    S = 1.2
    # estrade (|x| < 10,4, y de -15,9 a -13,0), deux marches de chaque cote, deux colonnes d'avant-scene ; reperes Blender
    boxes = [((-10.4, -15.9, 0.0), (10.4, -13.0, S))]
    for sx in (-1, 1):
        a, b = sorted((sx * 10.4, sx * 10.8)); boxes.append(((a, -15.2, 0.0), (b, -13.0, 0.8)))
        a, b = sorted((sx * 10.8, sx * 11.2)); boxes.append(((a, -15.2, 0.0), (b, -13.0, 0.4)))
        boxes.append(((sx * 9.9 - 0.25, -15.0, S), (sx * 9.9 + 0.25, -14.5, S + 5.2)))
    multibox(ob, 'stage', boxes)

def apply():
    roots = []
    for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name in SPECS]:
        r = split_break(ob)
        if r: roots.append(r)
    halo = bpy.data.objects.get('gradins_box_halo')
    root = bpy.data.objects.get('break_gradins_box')
    if halo and root:
        root['cache_si_casse'] = 'gradins_box_halo'; halo['visible_si_casse'] = 0
    b = bpy.data.objects.get('move_bleachers')
    if b: bleachers_collider(b)
    s = bpy.data.objects.get('static_stage')
    if s: stage_collider(s); s['mass'] = 0.0
    return roots

def install():
    """Branche apply() derriere build_scene (gym3_scene, gym3_rendu et gym3). Appelee en derniere ligne de gym3.py."""
    import gym3_scene, gym3_rendu
    if os.environ.get('GYM_NOCASSE'): return       # ligne de base : scene d'integration sans le lot J
    orig = gym3_scene.build_scene
    if getattr(orig, '_casse', False): return
    def build_scene_casse(*a, **k):
        r = orig(*a, **k)
        apply()
        return r
    build_scene_casse._casse = True
    gym3_scene.build_scene = build_scene_casse; gym3_rendu.build_scene = build_scene_casse
    g = sys.modules.get('gym3')
    if g is not None: g.build_scene = build_scene_casse
    m = sys.modules.get('__main__')
    if m is not None and hasattr(m, 'build_scene'): m.build_scene = build_scene_casse


# ================================================================== verification, table et rendus (lances par `blender --python gym3_casse.py -- verifier|rendre`)
def roots_():
    return sorted((o for o in bpy.data.objects if o.type == 'EMPTY' and o.name in SPECS), key=lambda o: o.name)

def pieces_of(root): return sorted((c for c in root.children if c.type == 'MESH' and c.name.startswith(root.name + '_p')), key=lambda c: c.name)

def set_state(root, broken):
    for po in pieces_of(root):
        if broken:
            po.location = Vector(po['casse_loc']); po.rotation_euler = Euler(po['casse_rot'], 'XYZ')
        else:
            po.location = po['loc0']; po.rotation_euler = (0, 0, 0)
    for ch in root.children:
        if ch.type == 'MESH' and ch.get('visible_si_casse') == 0: ch.hide_render = broken; ch.hide_viewport = broken
    bpy.context.view_layer.update()

def snapshot():
    for r in roots_():
        for po in pieces_of(r): po['loc0'] = list(po.location)

def world_geom(po):
    M = po.matrix_local   # repere racine
    return [M @ v.co for v in po.data.vertices], [list(p.vertices) for p in po.data.polygons]

def hull_counts(me):
    """(faces de coque, autres faces : source + decalques) d'un morceau : la coque est reconnue a son UV sur la bande d'encre de la case rubber."""
    import pool_lib
    x, y, w, h = pool_lib.LAY['props']['rubber']; W = pool_lib.IMGSIZE.get('props', 1024); u = (x + 0.5 * w) / W; v = 1 - (y + 0.9 * h) / W
    uvl = me.uv_layers.active; nh = ns = 0
    for p in me.polygons:
        if all(abs(uvl.data[li].uv[0] - u) < 1e-4 and abs(uvl.data[li].uv[1] - v) < 1e-4 for li in p.loop_indices): nh += 1
        else: ns += 1
    return nh, ns

def verify():
    snapshot(); L = []; bad = 0
    def chk(ok, msg):
        nonlocal bad
        L.append(('PASS ' if ok else 'FAIL ') + msg); bad += 0 if ok else 1
    for r in roots_():
        ps = pieces_of(r)
        chk(len(ps) >= MIN_PIECES, f'{r.name} : {len(ps)} morceaux (>= {MIN_PIECES})')
        chk(sorted(p.name for p in ps) == sorted(f'{r.name}_p{i}' for i in range(1, len(ps) + 1)), f'{r.name} : noms _p1.._p{len(ps)}')
        chk('mass' in r and r.get('collider') == 'box' and all('mass' in p and 'collider' in p for p in ps), f'{r.name} : mass et collider sur la racine et sur chaque morceau (masse totale {r["mass"]:.0f} kg, somme {sum(p["mass"] for p in ps):.1f})')
        for p in ps:
            nh, ns = hull_counts(p.data)
            chk(nh >= 1 and nh == ns, f"{p.name} : coque d'encre soudee a son morceau ({nh} faces de coque pour {ns} faces source)")
        placed = []
        set_state(r, True)
        for p in ps:
            vw, pw = world_geom(p); z0 = min(v.z for v in vw)
            disp = (Vector(p['casse_loc']) - Vector(p['loc0'])).length
            chk(abs(z0) <= 0.001, f'{p.name} casse : z mini {z0 * 1000:+.2f} mm (au repos sur le sol, jamais flottant) ; deplacement {disp * 1000:.0f} mm')
            if not p.get('tapis'): placed.append((p.name, vw, pw, _bvh(vw, pw)))
        for i in range(len(placed)):
            for j in range(i + 1, len(placed)):
                a, b = placed[i], placed[j]
                if a[3].overlap(b[3]): chk(False, f'{a[0]} / {b[0]} se traversent a l etat casse'); continue
                d = min([b[3].find_nearest(v)[3] for v in a[1]] + [a[3].find_nearest(v)[3] for v in b[1]])
                chk(d >= 0.012, f'{a[0]} / {b[0]} : jeu {d * 1000:.1f} mm (>= 12 mm)')
        set_state(r, False)
    h = bpy.data.objects.get('gradins_box_halo'); rg = bpy.data.objects.get('break_gradins_box')
    chk(bool(h and rg and rg.get('cache_si_casse') == 'gradins_box_halo' and h.get('visible_si_casse') == 0 and h.parent == rg), 'break_gradins_box cache gradins_box_halo (cache_si_casse + visible_si_casse = 0, enfant de la racine)')
    for nm, mn in (('move_bleachers', 5), ('static_stage', 4)):
        o = bpy.data.objects.get(nm); bx = json.loads(o['collider_boxes']) if o and 'collider_boxes' in o else []
        kids = [c for c in o.children if c.name.startswith('colbox_')] if o else []
        chk(o is not None and o.get('collider') == 'boxes' and len(bx) >= mn and len(kids) == len(bx), f'{nm} : collider multi-boites ({len(bx)} boites, {len(kids)} empties colbox_*), masse {o.get("mass") if o else None}')
    print('\n'.join(L)); print('VERIF', 'OK' if not bad else f'{bad} ECHEC(S)')
    return L, bad

def table():
    snapshot(); rows = ['| objet | morceau | contenu | masse (kg) | collider | pose cassee (x, y, z en m ; rotation x, y, z en degres, repere de la racine) |', '|---|---|---|---|---|---|']
    for r in roots_():
        rows.append(f'| `{r.name}` (racine) | - | {len(pieces_of(r))} morceaux | {r["mass"]:g} | {r["collider"]} | - |')
        for p in pieces_of(r):
            rows.append(f'| | `{p.name}` | {p["piece"]} | {p["mass"]:g} | {p["collider"]} | ({", ".join("%.2f" % x for x in p["casse_loc"])} ; {", ".join("%.0f" % math.degrees(x) for x in p["casse_rot"])}) |')
    for nm in ('move_bleachers', 'static_stage'):
        o = bpy.data.objects[nm]
        rows.append(f'| `{nm}` | {len(json.loads(o["collider_boxes"]))} colbox | {o["collider"]} | {o.get("mass", 0):g} | boxes | - |')
    return '\n'.join(rows)

def render_all(outdir, only=None):
    from gym3 import make_cam, setup_render, G
    snapshot(); os.makedirs(outdir, exist_ok=True)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for m_ in bpy.data.materials:
        if m_.name == 'M_props': m_.use_backface_culling = True
    setup_render(768, 768, samples=24)
    keep = [o for o in meshes if o.name.startswith('static_terrain')]
    for r in roots_():
        if only and r.name not in only: continue
        ps = pieces_of(r); fixed_halo = [c for c in r.children if c.type == 'MESH' and c.get('visible_si_casse') == 0]
        for o in meshes: o.hide_render = True
        for o in keep + ps + fixed_halo: o.hide_render = False
        pts = []
        for br in (False, True):
            set_state(r, br)
            for p in ps: pts += [r.matrix_world @ (p.matrix_local @ Vector(c)) for c in p.bound_box]
        set_state(r, False)
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        ctr = (lo + hi) / 2; rad = max((hi - lo).length / 2, 0.5); dist = rad / math.sin(math.radians(17)) * 0.95
        cam_p = ctr + Vector((math.cos(0.9), -math.sin(0.9), 0)) * dist * 0.88 + Vector((0, 0, dist * 0.45))
        for tag, br in (('intact', False), ('casse', True)):
            set_state(r, br)
            cam = make_cam('cam_j', cam_p, ctr, 768, 768, 40); cam.data.clip_start = 0.05
            sc = bpy.context.scene; sc.camera = cam; sc.render.filepath = os.path.join(outdir, f'{r.name}_{tag}.png'); bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
        set_state(r, False)
        for o in meshes: o.hide_render = False

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
    sys.path.insert(0, HERE); sys.argv = [sys.argv[0], '--']
    import gym3
    gym3.build_scene()
    OUTD = next((a.split('=', 1)[1] for a in argv if a.startswith('--out=')), os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'lot-j'))
    ONLY = next((a.split('=', 1)[1].split(',') for a in argv if a.startswith('--only=')), None)
    if 'verifier' in argv:
        L, bad = verify(); os.makedirs(OUTD, exist_ok=True)
        open(os.path.join(OUTD, 'verifier.txt'), 'w', encoding='utf8').write('\n'.join(L) + f'\nVERIF {"OK" if not bad else str(bad) + " ECHEC(S)"}\n')
        open(os.path.join(OUTD, 'table.md'), 'w', encoding='utf8').write(table() + '\n')
    if 'rendre' in argv: render_all(os.path.join(OUTD, 'img'), ONLY)
