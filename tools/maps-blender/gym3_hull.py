"""Coque d'encre propre (inverted hull) pour tout maillage, y compris ceux dont les sommets sont dedoubles par les coutures d'UV ou les normales coupees (personnages KayKit) :
les sommets sont soudes PAR POSITION (les UV et les normales d'origine sont ignores), les normales sont recalculees, la coque est repoussee le long de ces normales soudees puis retournee.
Sans cette soudure, chaque couture ecarte ses deux copies : des pointes et des morceaux de coque detaches apparaissent autour des personnages (defaut de la piscine et du gymnase, passe d'inventaire).
Fonction generique, a partager : weld_hull(obj, thickness, mat, name) -> nouvel objet (meme collection, meme parent, meme transformation que obj).
"""
import bpy, bmesh

def weld_hull(obj, thickness, mat, name=None, dist=1e-5):
    me = obj.data.copy()
    me.materials.clear()
    bm = bmesh.new(); bm.from_mesh(me)
    for l in list(bm.loops.layers.uv.keys()): bm.loops.layers.uv.remove(bm.loops.layers.uv[l])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    moves = [(v, v.normal.copy() * thickness) for v in bm.verts]
    for v, d in moves: v.co += d
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in bm.faces: f.material_index = 0
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    h = bpy.data.objects.new(name or (obj.name + '_hull'), me)
    for c in obj.users_collection: c.objects.link(h)
    h.parent = obj.parent; h.matrix_parent_inverse = obj.matrix_parent_inverse.copy(); h.location = obj.location.copy(); h.rotation_euler = obj.rotation_euler.copy(); h.scale = obj.scale.copy()
    return h
