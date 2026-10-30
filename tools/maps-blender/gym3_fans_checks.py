"""Controles du lot B (fans en carton, gradins) : lecture seule. Complete gym3_checks.py (qu'il ne modifie pas) avec les mesures propres aux cartons.
Lancer :  blender -b --factory-startup --python tools/maps-blender/gym3_fans_checks.py
Sortie :  reports/arenes-v1/assets-3d/gymnase/lot-b-fans.json  +  affichage des totaux.
Mesures (metres, repere monde) :
  epaisseur   pour chaque piece connexe de `static_fans_cardboard` (hors jambes de force, boites et manches) : plus petite etendue de la boite orientee (analyse en composantes principales). Cible : >= 0,04 sur tous les cartons.
  enterres    sommets de `static_fans_cardboard` situes a l'interieur d'un AUTRE objet de la scene (lancer de rayon vers le haut depuis le sommet releve de 3 mm ; nombre impair de traversees = a l'interieur).
              Un carton pose sur le banc a son pied exactement sur la surface : releve de 3 mm il est dehors. Cible : 0 sommet enterre de plus de 3 mm.
  poses       cases d'impression distinctes lues dans les UV des faces avant des cartons (independant du script de placement), et nombre de cartons.
  contours    sommets de silhouette par carton, trous decoupes, triangles de l'objet.
"""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.argv = [sys.argv[0], '--']
import gym3
from gym3 import *
import gym3_props_fans as GF
import gym3_tex_fans as TF
import pool_lib

OUTD = os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'gymnase')
THICK_MIN = 0.04; BURY_MM = 0.003


def components(me):
    parent = list(range(len(me.vertices)))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for p in me.polygons:
        vs = list(p.vertices)
        for a in vs[1:]: parent[find(a)] = find(vs[0])
    comp = {}
    for v in range(len(me.vertices)): comp.setdefault(find(v), []).append(v)
    return list(comp.values())


def oriented_min_extent(P):
    c = P - P.mean(0); u, s, vt = np.linalg.svd(c, full_matrices=False)
    proj = c @ vt.T; return float((proj.max(0) - proj.min(0)).min())


def run():
    build_scene()
    dg = bpy.context.evaluated_depsgraph_get()
    fans = next(o for o in bpy.data.objects if o.name == 'static_fans_cardboard')
    ev = fans.evaluated_get(dg); me = ev.to_mesh(); M = fans.matrix_world
    co = np.array([tuple(M @ v.co) for v in me.vertices])
    uvl = me.uv_layers.active
    meta = GF.META; cells = {k: v for k, v in meta['cells'].items() if k.startswith('pose_')}; W = meta['size']
    comps = components(me); slabs = []; others = 0
    vcomp = {}
    for ci, vs in enumerate(comps):
        for v in vs: vcomp[v] = ci
    # faces par composante, UV moyen -> case d'impression
    cell_hits = {}; comp_cell = {}
    for p in me.polygons:
        ci = vcomp[p.vertices[0]]
        for li in p.loop_indices:
            u, v = uvl.data[li].uv; px = u * W; py = (1 - v) * W
            for k, (x, y, w, h) in cells.items():
                if x <= px < x + w and y <= py < y + h: comp_cell.setdefault(ci, {}).setdefault(k, 0); comp_cell[ci][k] += 1
    thick = []; slab_cells = []
    for ci, vs in enumerate(comps):
        P = co[vs]
        if len(vs) < 20 or ci not in comp_cell: others += 1; continue
        k = max(comp_cell[ci], key=comp_cell[ci].get)
        # un carton = composante dont des faces pointent dans une case d'impression
        slabs.append(ci); slab_cells.append(k); thick.append(oriented_min_extent(P))
    # enterres : sommets dans un autre objet
    others_obj = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != fans.name and not o.hide_render and (not o.users_collection or o.users_collection[0].name not in ('Fighters', 'Ghost'))]
    bvhs = []
    for o in others_obj:
        e = o.evaluated_get(dg); m2 = e.to_mesh(); m2.transform(o.matrix_world)
        bm = bmesh.new(); bm.from_mesh(m2)
        uvl = bm.loops.layers.uv.active                                   # la coque d'encre (decalage de 3,5 cm, normales vers l'interieur, cachee par le culling) n'est pas de la matiere : on l'ecarte
        if uvl is not None:
            x, y, w_, h_ = pool_lib.LAY['props']['rubber']; iu = (x + 0.5 * w_) / pool_lib.IMGSIZE['props']; iv = 1 - (y + 0.9 * h_) / pool_lib.IMGSIZE['props']
            ink = [f for f in bm.faces if all(abs(l[uvl].uv[0] - iu) < 1e-4 and abs(l[uvl].uv[1] - iv) < 1e-4 for l in f.loops)]
            bmesh.ops.delete(bm, geom=ink, context='FACES')
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bvhs.append((o.name, BVHTree.FromBMesh(bm), [min(v.co[i] for v in bm.verts) for i in range(3)], [max(v.co[i] for v in bm.verts) for i in range(3)])); bm.free(); e.to_mesh_clear()
    def inside(p):
        for name, t, lo, hi in bvhs:
            if not all(lo[i] - 1e-6 <= p[i] <= hi[i] + 1e-6 for i in range(3)): continue
            n = 0; o = Vector(p); d = Vector((0, 0, 1))
            while True:
                hit = t.ray_cast(o, d)
                if hit[0] is None: break
                n += 1; o = hit[0] + d * 1e-5
                if n > 50: break
            if n % 2 == 1: return name
        return None
    buried = []; depths = {}
    for i, p in enumerate(co):
        nm = inside((p[0], p[1], p[2] + BURY_MM))
        if nm: buried.append((i, nm))
    by_obj = {}
    for i, nm in buried: by_obj[nm] = by_obj.get(nm, 0) + 1
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    res = {'cartons': len(slabs), 'poses_distinctes_UV': len(set(slab_cells)), 'poses_dans_la_feuille': len(cells), 'poses_utilisees_script': len(GF.POSE_STATS.get('poses', [])),
           'epaisseur_min_m': round(min(thick), 4), 'epaisseur_moy_m': round(float(np.mean(thick)), 4), 'epaisseur_max_m': round(max(thick), 4), 'cartons_sous_0_04': sum(1 for t in thick if t < THICK_MIN),
           'sommets_total': len(co), 'sommets_enterres_plus_de_3mm': len(buried), 'enterres_par_objet': by_obj, 'triangles_objet': tris,
           'trous_decoupes': GF.POSE_STATS.get('trous'), 'sommets_silhouette_moy': round(float(np.mean(GF.POSE_STATS.get('verts', [0]))), 1), 'pieces_non_carton': others,
           'cases_utilisees': sorted(set(slab_cells))}
    ev.to_mesh_clear()
    json.dump(res, open(os.path.join(OUTD, 'lot-b-fans.json'), 'w'), indent=1)
    print('LOTB', json.dumps(res))


run()
