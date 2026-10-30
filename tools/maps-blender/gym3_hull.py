"""Coque d'encre propre (inverted hull) des personnages : surface a distance constante de la source, calculee par champ de distance (SDF) et non plus par decalage des sommets.
Pourquoi : l'ancienne coque repoussait chaque sommet le long de sa normale. Dans un pli etroit du KayKit (manche, genou, ceinture, aisselle) deux faces voisines se croisent : la coque se perce, se
dechire et laisse des eclats noirs sur le tissu. Ici la coque est l'isosurface « distance = epaisseur » du maillage source (noeud Mesh to SDF Grid puis Grid to Mesh de Blender 5) :
un pli est comble, un angle convexe est arrondi, aucun sommet n'est plus pres de la surface que l'epaisseur (a l'erreur du voxel pres). Sources ouvertes (manches, cape, trous de cou) : la coque
enveloppe la tole des deux cotes, ce qui donne enfin un contour a la cape.
  - les petits ilots de la source (yeux, sourcils, bouche, boucle, ecusson) sont ignores pour le calcul et leurs trous rebouches : ils n'ont pas a avoir un anneau d'encre autour d'eux ;
  - la surface est decimee (Decimate collapse) pour tenir le budget de triangles, puis ses faces sont retournees (materiau d'encre cull-back : seul le liseré exterieur se voit).
Fonction publique : weld_hull(obj, thickness, mat, name=None, tris, voxel, close, floor_z, ...) -> nouvel objet (meme collection, meme parent, meme transformation que obj).
Unites : celles de l'objet source (metres locaux avant l'echelle de la racine). Ne lit aucun fichier, aucun reseau.
"""
import bpy, bmesh
from mathutils import Vector

CLOSE = 0.02           # rayon de la fermeture morphologique (unites locales) : bouche les fentes de moins de 4 cm
VOXEL = 0.012          # taille de voxel du champ de distance (unites locales) : erreur de position <= ~0,006 pour une epaisseur de 0,04 a 0,06


def _islands(bm):
    """Ilots de faces relies par un sommet (le maillage est deja soude par position) -> liste de listes de faces."""
    seen = set(); out = []
    for f in bm.faces:
        if f.index in seen: continue
        stack = [f]; seen.add(f.index); cur = []
        while stack:
            g = stack.pop(); cur.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        out.append(cur)
    return out


def hull_source(me, t, dist=1e-5):
    """Copie soudee par position du maillage, sans UV ni normales d'origine, privee des ilots engloutis : un ilot (oeil, sourcil, bouche, boucle, ecusson, oreille plate) dont tous les sommets
    sont a moins de `t` de l'ilot principal serait de toute facon enveloppe par sa coque ; garder sa propre coque dessine un anneau d'encre parasite a son pied. Les trous laisses sont rebouches. Rend un Mesh neuf."""
    from mathutils.bvhtree import BVHTree
    src = me.copy(); src.materials.clear()
    bm = bmesh.new(); bm.from_mesh(src)
    for l in list(bm.loops.layers.uv.keys()): bm.loops.layers.uv.remove(bm.loops.layers.uv[l])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.faces.index_update(); bm.verts.index_update()
    isl = _islands(bm)
    if len(isl) > 1:
        isl.sort(key=len, reverse=True)
        main = isl[0]
        co = [v.co.copy() for v in bm.verts]; tree = BVHTree.FromPolygons(co, [[v.index for v in f.verts] for f in main], epsilon=0.0)
        drop = []
        for fs in isl[1:]:
            vs = {v for f in fs for v in f.verts}
            if max(tree.find_nearest(v.co)[3] for v in vs) < t * 0.95: drop += fs
        if drop:
            bmesh.ops.delete(bm, geom=drop, context='FACES')
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
            hole = [e for e in bm.edges if e.is_boundary]
            if hole and len(hole) < 400: bmesh.ops.holes_fill(bm, edges=hole, sides=32)
    bm.to_mesh(src); bm.free()
    return src


def sdf_offset(me, t, voxel=VOXEL, band=None, close=0.0):
    """Isosurface « distance a `me` = t » (Mesh to SDF Grid puis Grid to Mesh, adaptivite nulle) : Mesh neuf.
    close > 0 : fermeture morphologique de rayon `close` (isosurface a t + close, puis champ de distance de cette surface et isosurface a - close) : les fentes de moins de 2 x close
    entre deux parties de la source (oreille / crane, manche / torse, menton / col) sont bouchees au lieu de laisser une ailette noire visible ; la coque ne se rapproche jamais de la source."""
    tmp = bpy.data.objects.new('_hull_src', me.copy()); bpy.context.scene.collection.objects.link(tmp)
    ng = bpy.data.node_groups.new('_hull_gn', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
    def stage(src_socket, thr, band_m):
        m2s = ng.nodes.new('GeometryNodeMeshToSDFGrid'); m2s.inputs['Voxel Size'].default_value = voxel; m2s.inputs['Band Width'].default_value = int(round(band_m / voxel)) + 3
        g2m = ng.nodes.new('GeometryNodeGridToMesh'); g2m.inputs['Threshold'].default_value = thr; g2m.inputs['Adaptivity'].default_value = 0.0
        ng.links.new(src_socket, m2s.inputs['Mesh']); ng.links.new(m2s.outputs[0], g2m.inputs['Grid']); return g2m.outputs[0]
    out = stage(gi.outputs[0], t + close, t + close)
    if close > 0: out = stage(out, -close, close)
    ng.links.new(out, go.inputs[0])
    md = tmp.modifiers.new('gn', 'NODES'); md.node_group = ng
    dg = bpy.context.evaluated_depsgraph_get(); res = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.node_groups.remove(ng)
    return res


def decimate(me, tris):
    """Reduit `me` a environ `tris` triangles (Decimate collapse, triangulation, forme preservee). Rend un Mesh neuf."""
    me.calc_loop_triangles(); n = len(me.loop_triangles)
    if n <= tris: return me
    tmp = bpy.data.objects.new('_hull_dec', me); bpy.context.scene.collection.objects.link(tmp)
    md = tmp.modifiers.new('dec', 'DECIMATE'); md.decimate_type = 'COLLAPSE'; md.ratio = max(0.002, tris / n); md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(tmp, do_unlink=True); return out


def push_out(me, full, t, k=0.8, passes=4):
    """Garde-fou : tout sommet de coque a moins de k x t de la SURFACE COMPLETE de la source (ilots engloutis compris : barbe, sourcils, boucle) est repousse a k x t le long de
    (sommet - point le plus proche). Corrige les quelques sommets que l'ecart des ilots laisse trop pres ; ne deplace que vers l'exterieur."""
    from mathutils.bvhtree import BVHTree
    co = [v.co.copy() for v in full.vertices]; tree = BVHTree.FromPolygons(co, [list(p.vertices) for p in full.polygons], epsilon=0.0)
    moved = 0
    for _ in range(passes):
        n = 0
        for v in me.vertices:
            loc, nor, idx, d = tree.find_nearest(v.co)
            if loc is not None and d < k * t:
                dirv = (v.co - loc); dirv = dirv.normalized() if dirv.length > 1e-9 else nor
                v.co = loc + dirv * (k * t); n += 1
        moved += n
        if not n: break
    me.update(); return moved


def weld_hull(obj, thickness, mat, name=None, tris=700, voxel=VOXEL, close=CLOSE, floor_z=None, dist=1e-5):
    """Coque d'encre de `obj` : surface a `thickness` de la source (champ de distance), decimee a ~`tris` triangles, faces retournees, ombrage lisse. Memes parent et transformation que `obj`."""
    src = hull_source(obj.data, thickness, dist)
    me = sdf_offset(src, thickness, voxel, close=close); bpy.data.meshes.remove(src)
    me = decimate(me, tris)
    full = obj.data.copy(); bmf = bmesh.new(); bmf.from_mesh(full); bmesh.ops.remove_doubles(bmf, verts=bmf.verts, dist=dist); bmf.to_mesh(full); bmf.free()
    push_out(me, full, thickness); bpy.data.meshes.remove(full)
    if floor_z is not None:      # pied : la coque ne descend pas plus bas que max(0,6 x epaisseur, 0,032) sous la semelle (0,032 : au-dela du seuil de pli de gym3_checks) (le sol cache le reste) ; sans cela le coin effile ou la coque rejoint le sol est visible
        zmin = floor_z - max(0.6 * thickness, 0.032)
        for v in me.vertices:
            if v.co.z < zmin: v.co.z = zmin
        me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    # orientation : Grid to Mesh oriente toutes les faces dans le meme sens (vers les distances croissantes, donc vers l'exterieur de la source), y compris celles des poches vides fermees entre deux
    # surfaces proches ; recalc_face_normals retournerait ces poches (elles se verraient alors comme des traits noirs sur la peau). On ne retourne donc que d'un bloc, d'apres le volume signe total.
    vol = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in bm.faces) / 3.0
    if vol > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)        # cible : normales vers la source (materiau d'encre cull-back)
    for f in bm.faces: f.material_index = 0; f.smooth = True
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat)
    h = bpy.data.objects.new(name or (obj.name + '_hull'), me)
    for c in obj.users_collection: c.objects.link(h)
    h.parent = obj.parent; h.matrix_parent_inverse = obj.matrix_parent_inverse.copy(); h.location = obj.location.copy(); h.rotation_euler = obj.rotation_euler.copy(); h.scale = obj.scale.copy()
    return h
