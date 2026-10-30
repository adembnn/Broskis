"""Comptage des pieces flottantes (lot 3) dans un .glb de la piscine. Lancer :
  blender -b --factory-startup --python pool_accessoires_flottants.py -- <pool.glb> <nom1,nom2,...>
Pour chaque objet : les ilots de sommets (sommets confondus a 1 mm fusionnes) sont relies si leurs boites englobantes se touchent (marge 2 cm) ;
une piece est FLOTTANTE quand elle n'est reliee a aucune autre : le resultat est le nombre de composantes (1 = aucune piece flottante).
La coque d'encre est une geometrie separee posee sur chaque ilot : elle chevauche son ilot, donc ne cree pas de composante.
"""
import bpy, bmesh, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
path, names = argv[0], [n for n in argv[1].split(',') if n]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
tot = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    base = o.name.split('.')[0]
    if o.type != 'MESH' or (names and base not in names): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    seen = set(); islands = []
    for v in bm.verts:
        if v.index in seen: continue
        stack = [v]; seen.add(v.index); pts = []
        while stack:
            a = stack.pop(); pts.append(a.co.copy())
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); stack.append(b)
        islands.append((Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
    bm.free()
    m = 0.02; par = list(range(len(islands)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(islands)):
        for j in range(i + 1, len(islands)):
            a, b = islands[i], islands[j]
            if all(a[0][k] - m <= b[1][k] and b[0][k] - m <= a[1][k] for k in range(3)): par[f(i)] = f(j)
    comps = len({f(i) for i in range(len(islands))}); tot += comps - 1
    print('FLOT %-26s ilots %3d  composantes %d  %s' % (o.name, len(islands), comps, 'FLOTTANT' if comps > 1 else 'ok'))
print('FLOT TOTAL pieces flottantes (composantes - 1, somme) :', tot)
