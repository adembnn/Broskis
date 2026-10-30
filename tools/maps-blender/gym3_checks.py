"""Controles geometriques du gymnase v3 (lot 0 du chantier assets 3D) : chiffres par objet, rejouables apres chaque lot. Lecture seule : ne modifie ni la scene ni les textures.
Lancer :  blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- [--out=checks] [--vs=checks-depart] [--no-persos]
Sorties :  reports/arenes-v1/assets-3d/gymnase/<out>.json et <out>.md   (<out> vaut `checks` par defaut ; `checks-depart` est la ligne de base du lot 0 : ne pas l'ecraser)
           --vs=<nom> : affiche en plus les objets dont un compteur change par rapport a <nom>.json

Controles (chaque seuil est une constante en tete de fichier ; unites : metres, repere monde apres placement) :
  triangles          triangles de l'objet evalue (modificateurs et coque d'encre inclus), comme `tris` de objets.json ; `groupes` = les 64 groupes de objets.json (objet + enfants) avec comparaison.
  coplanaires_12mm   paires de faces de MEME orientation (produit scalaire des normales > 0,9995), chevauchantes (aire > 10 cm2 apres decoupe), dont l'ecart de profondeur maximal sur la zone commune est < 11,9 mm
                     (marge de 0,1 mm sous 12 mm : un decalque pose a exactement 12 mm ne compte pas) = candidates au z-fighting. Compte les paires dans l'objet ; `coplanaires_inter` = paires avec un AUTRE objet de la scene
                     (comptees pour chacun des deux) ; `dont_coque` = paires dont une face au moins est de la coque d'encre. Les 4 personnages ne sont pas analyses ici.
  pieces_flottantes  composantes connexes (faces reliees par des sommets) sans contact avec une autre composante de l'objet : ni sommet a moins de 1 mm de l'autre, ni triangles qui se coupent.
                     Hors coque d'encre et hors decalques (plaques posees a 12 mm par construction : comptees a part dans `decalques`). Une composante entierement enfermee dans une autre compte comme flottante.
  coque_pointes      sommets de coque d'encre a plus de 2 x l'epaisseur de leur sommet source. Pour les accessoires, le sommet source est le sommet de meme rang (la coque est la 2e moitie des sommets, verifie par
                     la mesure) ; pour les personnages (coque soudee par position), la distance a la surface source. ATTENTION : coque = decalage exact le long de la normale, donc ce compteur vaut 0 par construction
                     tant que le contour reste un decalage regulier ; il garde contre une regression, il ne voit pas les pointes visuelles de D04.
  coque_plis         (diagnostic) sommets de coque a moins de 0,5 x l'epaisseur de la surface source : la coque est entree dans un pli ou dans un voisin ; c'est ce qui hérisse les contours des personnages.
  facettes_60        aretes entre deux faces lissees (non marquees vives) dont l'angle dièdre depasse 60 degres : l'ombrage les arrondit, la lumiere y accroche une facette. Hors coque d'encre.
"""
import os, sys, json, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTNAME = next((a.split('=', 1)[1] for a in ARGS if a.startswith('--out=')), 'checks')
VS = next((a.split('=', 1)[1] for a in ARGS if a.startswith('--vs=')), None)
WITH_PERSOS = '--no-persos' not in ARGS
sys.argv = [sys.argv[0], '--']                       # gym3 lit sa propre ligne de commande (passe, --fast...) : on ne lui transmet rien

import gym3
from gym3 import *
import pool_lib

# ------------------------------------------------------------------ seuils
Z_GAP = 0.012 - 1e-4          # ecart de profondeur maxi (m) pour parler de z-fighting
Z_AREA = 1e-5                 # aire commune minimale (m2)
Z_DOT = 0.9995                # meme orientation (environ 1,8 degre)
FLOAT_GAP = 0.001             # contact entre composantes (m)
SPIKE_K = 2.0                 # pointe : sommet de coque a plus de SPIKE_K x l'epaisseur de son sommet source
FOLD_K = 0.5                  # pli : sommet de coque a moins de FOLD_K x l'epaisseur de la surface source
FACET_DEG = 60.0              # angle diedre
OUTD = os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'gymnase')
os.makedirs(OUTD, exist_ok=True)


def is_decal(me, p):
    m = me.materials[p.material_index] if p.material_index < len(me.materials) else None
    return bool(m) and m.name == 'M_decals'


def hull_split(ob):
    """Pour un accessoire a coque cuite : (indices des faces de coque, indice du premier sommet de coque) ; ([], None) sinon.
    La coque est la 2e moitie des sommets (Solidify evalue : sommets sources, puis copies decalees) et ses faces portent l'UV de la bande d'encre de la case 'rubber'."""
    me = ob.data; n = len(me.vertices); uvl = me.uv_layers.active
    if ob.name.endswith('_hull') or not uvl or n % 2: return [], None
    x, y, w, h = pool_lib.LAY['props']['rubber']; W = pool_lib.IMGSIZE.get('props', 1024); u = (x + 0.5 * w) / W; v = 1 - (y + 0.9 * h) / W
    half = n // 2; hf = []
    for p in me.polygons:
        if min(p.vertices) >= half and all(abs(uvl.data[li].uv[0] - u) < 1e-4 and abs(uvl.data[li].uv[1] - v) < 1e-4 for li in p.loop_indices): hf.append(p.index)
    if not hf: return [], None
    hs = set(hf); srcv = {i for p in me.polygons if p.index not in hs for i in p.vertices}
    if max(srcv) >= half: return [], None            # structure inattendue : on ne devine pas
    return hf, half


# ------------------------------------------------------------------ pieces flottantes
def components(me, skip):
    """Composantes connexes des faces hors `skip` (indices) : liste de listes d'indices de faces."""
    parent = {}
    def find(a):
        while parent.setdefault(a, a) != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    keep = [p for p in me.polygons if p.index not in skip]
    for p in keep:
        vs = list(p.vertices)
        for a in vs[1:]: parent[find(a)] = find(vs[0])
    comp = {}
    for p in keep: comp.setdefault(find(p.vertices[0]), []).append(p.index)
    return list(comp.values())


def floating(ob, hull_faces):
    me = ob.data; M = ob.matrix_world; hs = set(hull_faces)
    decal = {p.index for p in me.polygons if is_decal(me, p)}
    skip = hs | decal; ndec = len(decal - hs)
    comps = components(me, skip)
    if len(comps) <= 1: return 0, len(comps), ndec, []
    co = [M @ v.co for v in me.vertices]
    allp = [p for c in comps for p in c]; polys = [list(me.polygons[i].vertices) for i in allp]
    owner = {}
    for ci, c in enumerate(comps):
        for i in c: owner[i] = ci
    pidx_owner = [owner[i] for i in allp]
    tree = BVHTree.FromPolygons(co, polys, epsilon=0.0)
    lone = []
    for ci, c in enumerate(comps):
        touch = False
        vs = sorted({i for fi in c for i in me.polygons[fi].vertices})
        for vi in vs:
            for (_, _, k, _) in tree.find_nearest_range(co[vi], FLOAT_GAP):
                if pidx_owner[k] != ci: touch = True; break
            if touch: break
        if not touch:
            sub = BVHTree.FromPolygons(co, [list(me.polygons[fi].vertices) for fi in c], epsilon=0.0)
            for (_, kb) in sub.overlap(tree):
                if pidx_owner[kb] != ci: touch = True; break
        if not touch:
            c0 = sum((co[i] for i in vs), Vector()) / len(vs)
            lone.append([round(c0.x, 2), round(c0.y, 2), round(c0.z, 2)])
    lone.sort()
    return len(lone), len(comps), ndec, lone


# ------------------------------------------------------------------ coque d'encre
def hull_stats(ob, hull_faces, half):
    """(pointes, plis, epaisseur locale nominale, nombre de sommets de coque) pour un accessoire a coque cuite."""
    me = ob.data; hs = set(hull_faces); src_polys = [list(p.vertices) for p in me.polygons if p.index not in hs]
    co = [v.co.copy() for v in me.vertices]; tree = BVHTree.FromPolygons(co, src_polys, epsilon=0.0)
    disp = [(co[i + half] - co[i]).length for i in range(half)]
    t = float(np.median(disp)); spikes = sum(1 for d in disp if d > SPIKE_K * t + 1e-9)
    folds = 0
    for i in range(half):
        hit = tree.find_nearest(co[i + half])
        if hit[0] is not None and hit[3] < FOLD_K * t: folds += 1
    return spikes, folds, t, half


def hull_stats_perso(hull, src):
    """Coque soudee par position : la correspondance de rang n'existe plus, on mesure a la surface du maillage source (meme repere local)."""
    t = 0.06                                                          # epaisseur passee a weld_hull par char_lib.character
    co = [v.co.copy() for v in src.data.vertices]; tree = BVHTree.FromPolygons(co, [list(p.vertices) for p in src.data.polygons], epsilon=0.0)
    spikes = folds = 0
    for v in hull.data.vertices:
        hit = tree.find_nearest(v.co)
        if hit[0] is None: continue
        if hit[3] > SPIKE_K * t + 1e-9: spikes += 1
        if hit[3] < FOLD_K * t: folds += 1
    return spikes, folds, t, len(hull.data.vertices)


# ------------------------------------------------------------------ facettes
def facets(ob, hull_faces):
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    hs = set(hull_faces); n = 0; lim = math.radians(FACET_DEG)
    for e in bm.edges:
        if len(e.link_faces) != 2 or not e.smooth: continue
        f0, f1 = e.link_faces
        if f0.index in hs or f1.index in hs or not (f0.smooth and f1.smooth): continue
        if f0.normal.angle(f1.normal, 0.0) > lim: n += 1
    bm.free(); return n


# ------------------------------------------------------------------ faces coplanaires (toute la scene d'un coup)
def clip(subject, clipper):
    """Sutherland-Hodgman : decoupe le polygone `subject` par le polygone convexe `clipper` (listes de (u, v), clipper dans le sens trigonometrique)."""
    out = subject
    for i in range(len(clipper)):
        a = clipper[i]; b = clipper[(i + 1) % len(clipper)]; inp = out; out = []
        if not inp: break
        def side(p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(inp)):
            p = inp[j]; q = inp[(j + 1) % len(inp)]; sp = side(p); sq = side(q)
            if sp >= 0: out.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def poly_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def coplanar(objs):
    """objs = [(ob, hull_faces)] : retourne {nom: {'intra': n, 'inter': n, 'coque': n}} et la liste des paires inter-objets."""
    faces = []                                     # (objet, indice de face, est_coque, sommets monde)
    for oi, (ob, hf) in enumerate(objs):
        me = ob.data; M = ob.matrix_world; hs = set(hf)
        for p in me.polygons:
            if len(p.vertices) < 3: continue
            faces.append((oi, p.index, p.index in hs, [M @ me.vertices[i].co for i in p.vertices]))
    N = len(faces); nor = np.zeros((N, 3)); p0 = np.zeros((N, 3)); lo = np.zeros((N, 3)); hi = np.zeros((N, 3)); ok = np.ones(N, bool)
    for k, (_, _, _, vs) in enumerate(faces):
        a = np.array([tuple(v) for v in vs]); nn = np.zeros(3)
        for i in range(len(a)):
            c, d = a[i], a[(i + 1) % len(a)]
            nn += np.array([(c[1] - d[1]) * (c[2] + d[2]), (c[2] - d[2]) * (c[0] + d[0]), (c[0] - d[0]) * (c[1] + d[1])])
        L = np.linalg.norm(nn)
        if L < 1e-12: ok[k] = False
        else: nor[k] = nn / L
        p0[k] = a[0]; lo[k] = a.min(0) - 0.012; hi[k] = a.max(0) + 0.012
    order = np.argsort(lo[:, 0]); lox = lo[order, 0]
    res = {}; inter = []
    def slot(name): return res.setdefault(name, {'intra': 0, 'inter': 0, 'coque': 0, 'ex': []})
    for ii in range(N):
        i = order[ii]
        if not ok[i]: continue
        end = np.searchsorted(lox, hi[i, 0], side='right'); cand = order[ii + 1:end]
        if len(cand) == 0: continue
        m = ok[cand] & (lo[cand, 1] <= hi[i, 1]) & (hi[cand, 1] >= lo[i, 1]) & (lo[cand, 2] <= hi[i, 2]) & (hi[cand, 2] >= lo[i, 2]) & (nor[cand] @ nor[i] > Z_DOT)
        cand = cand[m]
        if len(cand) == 0: continue
        gap = np.abs((p0[cand] - p0[i]) @ nor[i]); cand = cand[gap < 0.05]       # filtre large sur l'ecart au plan ; la mesure exacte suit
        if len(cand) == 0: continue
        n = nor[i]; ref = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0]); U = np.cross(n, ref); U /= np.linalg.norm(U); Vv = np.cross(n, U)
        def proj(vs): return [(float((np.array(tuple(v)) - p0[i]) @ U), float((np.array(tuple(v)) - p0[i]) @ Vv)) for v in vs]
        Pi = proj(faces[i][3])
        if poly_area(Pi) < 0: Pi = Pi[::-1]
        for j in cand:
            Pj = proj(faces[j][3])
            if poly_area(Pj) < 0: Pj = Pj[::-1]
            ov = clip(Pj, Pi)
            if len(ov) < 3 or poly_area(ov) < Z_AREA: continue
            nj = nor[j]; den = float(nj @ n); worst = 0.0
            for (u, v) in ov:                                               # profondeur du plan j au-dessus du plan i, au point (u, v) de la zone commune
                t = float(nj @ (p0[j] - p0[i]) - u * (nj @ U) - v * (nj @ Vv)) / den
                worst = max(worst, abs(t))
            if worst >= Z_GAP: continue
            oi, oj = faces[i][0], faces[j][0]; hull = faces[i][2] or faces[j][2]
            cu = sum(u for u, _ in ov) / len(ov); cv = sum(v for _, v in ov) / len(ov); c = Vector(p0[i] + cu * U + cv * Vv)      # centre de la zone commune (ne depend pas de l'ordre des faces)
            ex = {'ecart_mm': round(worst * 1000, 2), 'aire_cm2': round(poly_area(ov) * 1e4, 1), 'centre_monde': [round(c.x, 2), round(c.y, 2), round(c.z, 2)], 'coque': bool(hull), 'objets': sorted({objs[oi][0].name, objs[oj][0].name})}
            if oi == oj: s = slot(objs[oi][0].name); s['intra'] += 1; s['coque'] += hull; s['ex'].append(ex)
            else:
                for o_ in (oi, oj): s = slot(objs[o_][0].name); s['inter'] += 1; s['coque'] += hull; s['ex'].append(ex)
                inter.append(ex)
    key = lambda e: (e['centre_monde'], e['aire_cm2'], e['ecart_mm'], e['objets'])
    for v in res.values(): v['ex'].sort(key=key)
    inter.sort(key=key)
    return res, inter


# ------------------------------------------------------------------ programme
def tris_of(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons); e.to_mesh_clear(); return n


def main():
    t0 = time.time()
    build_scene()
    chars = []
    if WITH_PERSOS:
        chars = [character('knight', '#AF430B', 1.8, 'idle'), character('rogue_hooded', '#1F78C8', 1.65, 'run', 6), character('barbarian', '#2B3A9E', 2.25, 'idle'), character('mage', '#0A5C99', 1.6, 'cast', 4)]
        for k, ch in enumerate(chars): place_char(ch, (-6 + 3 * k, 0, 17), (0, 0))
    bpy.context.view_layer.update()
    cnames = ['perso_hero_knight', 'perso_bot_rogue', 'perso_bot_barbarian', 'perso_bot_mage']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    scene_objs = [o for o in meshes if not (o.users_collection and o.users_collection[0].name == 'Fighters')]
    # --- groupes comme objets.json (objet de tete + enfants ; personnages = racine + parties + coques)
    tops = sorted([o for o in scene_objs if o.parent is None], key=lambda o: o.name)
    groups = [(o.name, [o] + [c for c in o.children if c.type == 'MESH']) for o in tops] + [(nm, [c for c in ch.children if c.type == 'MESH']) for nm, ch in zip(cnames, chars)]
    tri = {o.name: tris_of(o) for o in meshes}
    gtris = {nm: sum(tri[o.name] for o in objs) for nm, objs in groups}
    # --- accessoires : coque, pieces flottantes, facettes
    per = {}
    hull_of = {}
    for o in scene_objs:
        hf, half = hull_split(o); hull_of[o.name] = (hf, half)
        r = {'groupe': next((nm for nm, objs in groups if o in objs), o.name), 'triangles': tri[o.name], 'faces': len(o.data.polygons), 'sommets': len(o.data.vertices)}
        fl, ncomp, ndec, lone = floating(o, hf)
        r.update({'pieces_flottantes': fl, 'composantes': ncomp, 'decalques': ndec, 'flottantes_positions_monde': lone[:12]})
        if half:
            sp, fo, t, nv = hull_stats(o, hf, half); r.update({'coque_pointes': sp, 'coque_plis': fo, 'coque_epaisseur_locale_m': round(t, 4), 'coque_sommets': nv, 'coque_epaisseur_monde_m': round(t * max(o.matrix_world.to_scale()), 4)})
        else: r.update({'coque_pointes': 0, 'coque_plis': 0, 'coque_epaisseur_locale_m': 0.0, 'coque_sommets': 0, 'coque_epaisseur_monde_m': 0.0})
        r['facettes_60'] = facets(o, hf)
        per[o.name] = r
    # --- personnages : parties et coques
    for nm, ch in zip(cnames, chars):
        for h in [c for c in ch.children if c.type == 'MESH' and c.name.endswith('_hull')]:
            src = next(c for c in ch.children if c.type == 'MESH' and c.name + '_hull' == h.name)
            sp, fo, t, nv = hull_stats_perso(h, src)
            for part, has in ((src, False), (h, True)):
                r = {'groupe': nm, 'triangles': tri[part.name], 'faces': len(part.data.polygons), 'sommets': len(part.data.vertices)}
                if has: r.update({'coque_pointes': sp, 'coque_plis': fo, 'coque_epaisseur_locale_m': t, 'coque_sommets': nv, 'coque_epaisseur_monde_m': round(t * ch.scale[0], 4)})
                else: r.update({'coque_pointes': 0, 'coque_plis': 0, 'coque_epaisseur_locale_m': 0.0, 'coque_sommets': 0, 'coque_epaisseur_monde_m': 0.0})
                r['facettes_60'] = facets(part, []) if not has else 0
                r.update({'pieces_flottantes': None, 'composantes': None, 'decalques': 0})
                per[part.name] = r
    # --- faces coplanaires (scene hors personnages)
    cp, inter = coplanar([(o, hull_of[o.name][0]) for o in scene_objs])
    for o in scene_objs:
        s = cp.get(o.name, {'intra': 0, 'inter': 0, 'coque': 0, 'ex': []})
        per[o.name].update({'coplanaires_12mm': s['intra'], 'coplanaires_inter': s['inter'], 'dont_coque': s['coque'], 'coplanaires_exemples': s['ex'][:4]})
    for k, r in per.items(): r.setdefault('coplanaires_12mm', None); r.setdefault('coplanaires_inter', None); r.setdefault('dont_coque', None)
    # --- comparaison avec objets.json (64 groupes)
    comp = None
    oj = os.path.join(OUTD, 'objets.json')
    if os.path.exists(oj) and WITH_PERSOS:
        ref = {g['groupe']: g['tris_total'] for g in json.load(open(oj, encoding='utf8'))}
        diffs = [(g, ref[g], gtris.get(g)) for g in ref if gtris.get(g) != ref[g]] + [(g, None, gtris[g]) for g in gtris if g not in ref]
        comp = {'groupes_compares': len(ref), 'differences': len(diffs), 'detail': diffs}
    tot = lambda k: sum((r[k] or 0) for r in per.values())
    data = {'meta': {'script': 'tools/maps-blender/gym3_checks.py', 'blender': bpy.app.version_string, 'secondes': round(time.time() - t0, 1),
                     'seuils': {'z_fighting_ecart_max_m': Z_GAP, 'z_fighting_aire_min_m2': Z_AREA, 'contact_flottant_m': FLOAT_GAP, 'pointe_x_epaisseur': SPIKE_K, 'pli_x_epaisseur': FOLD_K, 'facette_degres': FACET_DEG},
                     'persos_inclus': WITH_PERSOS},
            'totaux': {'objets': len(per), 'groupes': len(groups), 'triangles_scene_hors_persos': sum(tri[o.name] for o in scene_objs), 'coplanaires_12mm': tot('coplanaires_12mm'), 'paires_inter_objets': len(inter),
                       'pieces_flottantes': tot('pieces_flottantes'), 'coque_pointes': tot('coque_pointes'), 'coque_plis': tot('coque_plis'), 'facettes_60': tot('facettes_60')},
            'comparaison_objets_json': comp, 'groupes': [{'groupe': nm, 'tris_total': gtris[nm]} for nm, _ in groups], 'objets': per,
            'paires_inter_objets': inter}
    json.dump(data, open(os.path.join(OUTD, OUTNAME + '.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    write_md(data, os.path.join(OUTD, OUTNAME + '.md'))
    print('CHECKS', json.dumps(data['totaux']))
    if comp: print('CHECKS objets.json :', comp['groupes_compares'], 'groupes compares,', comp['differences'], 'difference(s)', comp['detail'])
    if VS and os.path.exists(os.path.join(OUTD, VS + '.json')): diff_vs(data, json.load(open(os.path.join(OUTD, VS + '.json'), encoding='utf8')))
    print('CHECKS ecrit', os.path.join(OUTD, OUTNAME + '.json'), 'en', data['meta']['secondes'], 's')


COLS = [('triangles', 'tris'), ('coplanaires_12mm', 'coplan.'), ('coplanaires_inter', 'coplan. inter'), ('dont_coque', 'dont coque'), ('pieces_flottantes', 'flott.'), ('composantes', 'compos.'), ('decalques', 'decal.'),
        ('coque_pointes', 'pointes'), ('coque_plis', 'plis'), ('facettes_60', 'facettes')]


def write_md(d, path):
    t = d['totaux']; m = d['meta']
    L = [f'# Controles geometriques du gymnase v3 : {os.path.basename(path)[:-3]}', '',
         f'Genere par `tools/maps-blender/gym3_checks.py` (Blender {m["blender"]}, {m["secondes"]} s). Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks --vs=checks-depart`. '
         'Definitions et seuils : en-tete du script.', '',
         f'Totaux : {t["objets"]} objets (dont les 4 personnages en pieces), {t["triangles_scene_hors_persos"]} triangles de scene hors personnages ; paires coplanaires < 12 mm : {t["coplanaires_12mm"]} dans les objets + {t["paires_inter_objets"]} entre objets ; '
         f'pieces flottantes : {t["pieces_flottantes"]} ; pointes de coque : {t["coque_pointes"]} ; plis de coque (diagnostic) : {t["coque_plis"]} ; facettes > 60 degres : {t["facettes_60"]}.', '']
    c = d['comparaison_objets_json']
    if c: L += [f'Comparaison avec `objets.json` : {c["groupes_compares"]} groupes compares, {c["differences"]} difference(s) de `tris_total`.', '']
    L += ['Lecture : `coplan.` = paires de faces de meme orientation a moins de 12 mm et qui se chevauchent (z-fighting probable) ; `coplan. inter` = avec un autre objet ; `flott.` = composantes sans contact (1 mm) avec une autre ; '
          '`decal.` = plaques de decalque (non comptees comme flottantes) ; `pointes` = sommets de coque a plus de 2 x l\'epaisseur de leur source (0 tant que la coque est un decalage regulier) ; `plis` = sommets de coque a moins de 0,5 x l\'epaisseur de la surface ; '
          '`facettes` = aretes lissees a plus de 60 degres.', '',
         '| objet | ' + ' | '.join(h for _, h in COLS) + ' |', '|---|' + '---:|' * len(COLS)]
    for k in sorted(d['objets']):
        r = d['objets'][k]; L.append(f'| `{k}` | ' + ' | '.join('' if r.get(c) is None else str(r.get(c)) for c, _ in COLS) + ' |')
    flo = [(k, r['flottantes_positions_monde']) for k, r in sorted(d['objets'].items()) if r.get('pieces_flottantes')]
    if flo:
        L += ['', '## Pieces flottantes (centre de la composante, repere monde Blender x, y, z ; 12 premieres par objet)', '']
        for k, pos in flo: L.append(f'- `{k}` : {d["objets"][k]["pieces_flottantes"]} sur {d["objets"][k]["composantes"]} composantes ; ex. ' + ', '.join(str(p) for p in pos[:6]))
    if d['paires_inter_objets']:
        agg = {}
        for e in d['paires_inter_objets']:
            a, b = e['objets']; r = agg.setdefault((a, b), [0, 0, e]); r[0] += 1; r[1] += e['coque']
        L += ['', '## Paires coplanaires entre objets (nombre ; dont avec la coque ; exemple : ecart max en mm, aire en cm2, centre monde)', ''] +              [f'- `{a}` / `{b}` : {n} ({h} avec la coque) ; ex. {e["ecart_mm"]} mm, {e["aire_cm2"]} cm2, {e["centre_monde"]}' for (a, b), (n, h, e) in sorted(agg.items(), key=lambda kv: -kv[1][0])]
    open(path, 'w', encoding='utf8').write('\n'.join(L) + '\n')


def diff_vs(new, old):
    print('CHECKS comparaison avec la ligne de base :')
    for k, r in sorted(new['objets'].items()):
        o = old['objets'].get(k)
        ch = [f'{h} {o.get(c)} -> {r.get(c)}' for c, h in COLS if o is None or o.get(c) != r.get(c)]
        if ch: print('  ', k, '; '.join(ch))


if __name__ == "__main__": main()
