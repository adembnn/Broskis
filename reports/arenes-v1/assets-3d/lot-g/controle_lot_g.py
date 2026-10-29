"""Controle du lot G (chaises, rangees, chariots) : facettes diagonales, quads non plans, triangles, variantes de chaise. Lecture seule.
Lancer :  blender -b --factory-startup --python controle_lot_g.py -- TAG        (variable LOTG_WT = racine du depot a controler ; defaut : la racine du depot qui contient ce script, quatre dossiers plus haut)
Definitions (sur le maillage evalue, contour d'encre cuit inclus ; `coque` = faces dont l'UV est la bande d'encre) :
  quads_non_plans     polygones de >= 4 sommets dont un sommet s'ecarte de plus de 0,1 mm du plan des trois premiers : leur triangulation fait une diagonale.
  facettes_diagonales faces PLANES de >= 4 sommets dont l'ombrage "coule" par-dessus une arete vive : pour au moins une arete a plus de 50 degres de la voisine g, une normale de coin de la face a une
                      composante vers la normale de g superieure de plus de 0,1 a celle de la normale de la face. C'est le defaut D22 : une boite lissee (8 sommets partages) penche ses normales de coin vers
                      les faces voisines (degrade sombre en diagonale, coutures) ; une arete marquee vive coupe les normales de coin, donc 0. Un cylindre de >= 10 pans ou une sphere : 0 (sa normale ne penche pas vers un chapeau a 90 degres).
  variantes_chaises   nombre de chaises seules (phys_chair0..5) de geometrie distincte (empreinte des sommets arrondis au mm) et de couleurs distinctes.
"""
import os, sys, json, math, hashlib
WT = os.environ.get('LOTG_WT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
TM = os.path.join(WT, 'tools', 'maps-blender'); sys.path.insert(0, TM)
TAG = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'apres'
sys.argv = [sys.argv[0], '--']
import bpy, bmesh
import gym3
from gym3 import *
import pool_lib
from mathutils import Vector

WANT = ('phys_chair', 'break_chairrow', 'phys_ballcart')

def is_hull(me, p, uvl, u, v):
    return all(abs(uvl.data[li].uv[0] - u) < 1e-4 and abs(uvl.data[li].uv[1] - v) < 1e-4 for li in p.loop_indices)

def measure(ob):
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh()
    x, y, w, h = pool_lib.LAY['props']['rubber']; W = pool_lib.IMGSIZE.get('props', 1024); u = (x + 0.5 * w) / W; v = 1 - (y + 0.9 * h) / W
    uvl = me.uv_layers.active; cn = me.corner_normals
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    r = {'triangles': sum(len(p.vertices) - 2 for p in me.polygons), 'quads': 0, 'quads_non_plans': 0, 'facettes_diagonales': 0, 'dont_coque': 0}
    for p in me.polygons:
        if len(p.vertices) < 4: continue
        r['quads'] += 1; vs = [me.vertices[i].co for i in p.vertices]
        n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
        planar = True
        if n.length > 1e-12:
            n.normalize()
            if max(abs((q - vs[0]).dot(n)) for q in vs[3:]) > 1e-4: r['quads_non_plans'] += 1; planar = False
        if not planar: continue
        f = bm.faces[p.index]; lean = 0.0; nf = Vector(p.normal)
        cn_of = {me.loops[li].vertex_index: Vector(cn[li].vector) for li in p.loop_indices}
        for ed in f.edges:
            if len(ed.link_faces) != 2 or ed.calc_face_angle(0.0) < math.radians(50): continue
            g = ed.link_faces[0] if ed.link_faces[1] == f else ed.link_faces[1]; ng = Vector(g.normal)
            for vtx in ed.verts: lean = max(lean, cn_of[vtx.index].dot(ng) - nf.dot(ng))
        if lean > 0.1:
            r['facettes_diagonales'] += 1
            if uvl and is_hull(me, p, uvl, u, v): r['dont_coque'] += 1
    bm.free()
    # empreinte de geometrie : sommets arrondis au mm, sans la position de l'objet
    pts = sorted((round(c.x, 3), round(c.y, 3), round(c.z, 3)) for c in (vv.co for vv in me.vertices))
    r['empreinte'] = hashlib.md5(repr(pts).encode()).hexdigest()[:8]
    cols = sorted({m.name for m in ob.data.materials if m}); r['materiaux'] = cols
    # couleurs d'assise : cases props utilisees (par UV des faces non coque)
    lay = pool_lib.LAY['props']; used = set()
    for p in me.polygons:
        if uvl is None: break
        uu, vv = uvl.data[p.loop_indices[0]].uv; px, py = uu * W, (1 - vv) * W
        for k, (x0, y0, w0, h0) in lay.items():
            if x0 <= px < x0 + w0 and y0 <= py < y0 + h0: used.add(k)
    r['cases_props'] = sorted(used)
    e.to_mesh_clear(); return r

def main():
    build_scene()
    res = {}
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type == 'MESH' and (o.name.startswith(WANT) or o.name == 'phys_chaircart'): res[o.name] = measure(o)
    singles = [k for k in res if k.startswith('phys_chair') and k != 'phys_chaircart']
    rows = [k for k in res if k.startswith('break_chairrow')]
    summary = {'objets': len(res), 'chaises_seules_distinctes': len({res[k]['empreinte'] for k in singles}), 'rangees_distinctes': len({res[k]['empreinte'] for k in rows}),
               'couleurs_assise_distinctes_chaises_seules': len({tuple(c for c in res[k]['cases_props'] if c in ('rubber', 'green', 'yellow', 'navy', 'cream')) for k in singles}),
               'quads_non_plans_chaises': sum(res[k]['quads_non_plans'] for k in singles + rows + ['phys_chaircart']),
               'facettes_diagonales_chaises': sum(res[k]['facettes_diagonales'] for k in singles + rows + ['phys_chaircart']),
               'facettes_diagonales_ballcart': res.get('phys_ballcart', {}).get('facettes_diagonales')}
    out = {'tag': TAG, 'resume': summary, 'objets': res}
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), TAG); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'controle.json'), 'w'), indent=1)
    print('LOTG_RESUME', json.dumps(summary))
    for k, r in res.items(): print('LOTG', k, 'tris', r['triangles'], 'quads', r['quads'], 'non_plans', r['quads_non_plans'], 'diag', r['facettes_diagonales'], '(coque', r['dont_coque'], ') emp', r['empreinte'], r['cases_props'])
main()
