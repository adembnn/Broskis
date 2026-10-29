"""Forme des personnages du gymnase (lot A) : maillages soudes et ombrage lisse (D06), bas de cape net (D05).
Fonctions pures sur des Mesh Blender (aucun fichier lu, aucun reseau) :
  clean_part(me, crease_deg)   soude les sommets par position (les UV restent par coin de face : la couleur de palette ne bouge pas), supprime les normales d'origine du glb,
                               lisse tout, ne garde de vives que les aretes a plus de `crease_deg` (ceinture, col, bottes) : plus de facettes qui accrochent la lumiere sans logique.
  aim_shield(me, pivot, forward)  tourne un bouclier autour de la main pour que sa face regarde `forward` (le glb le tient a plat, a hauteur de genou, face au ciel : il ne protege rien).
  hem_cape(me, hem)            coupe les dents de scie du bas de la cape par un plan horizontal ; le bord devient une ligne droite nette.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

CREASE_DEG = 48.0        # au-dela, l'arete reste vive : ceinture, col, revers de bottes, bord de cape ; en dessous tout est lisse
WELD = 1e-5


def drop_custom_normals(me):
    """Retire les normales personnalisees du glb (elles dessinent les facettes d'origine) : l'ombrage vient ensuite des aretes vives marquees."""
    for nm in ('custom_normal',):
        a = me.attributes.get(nm)
        if a is not None:
            try: me.attributes.remove(a)
            except Exception: pass


def clean_part(me, crease_deg=CREASE_DEG, weld=WELD):
    drop_custom_normals(me)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bm.normal_update(); bm.edges.ensure_lookup_table()
    lim = math.radians(crease_deg)
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) <= lim
        else: e.smooth = True
    bm.to_mesh(me); bm.free()
    drop_custom_normals(me)
    me.update()
    return me


def hem_cape(me, cut_below=0.020, row_tol=0.012, regular_min=0.8):
    """Coupe le bas en dents de scie : reperage des rangees de sommets (meme hauteur a `row_tol` pres), derniere rangee « reguliere » (au moins `regular_min` fois la plus fournie),
    coupe horizontale `cut_below` plus bas que cette rangee, tout ce qui est dessous disparait. Rend le Mesh (modifie en place)."""
    bm = bmesh.new(); bm.from_mesh(me)
    zs = sorted(v.co.z for v in bm.verts)
    rows = []                                           # (z moyen, effectif)
    for z in zs:
        if rows and abs(z - rows[-1][0] / rows[-1][1]) <= row_tol: rows[-1][0] += z; rows[-1][1] += 1
        else: rows.append([z, 1])
    rows = [(a / n, n) for a, n in rows]
    nmax = max(n for _, n in rows)
    reg = [z for z, n in rows if n >= regular_min * nmax]
    if not reg: bm.free(); return me
    z_last = min(reg)
    z_cut = z_last - cut_below
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=Vector((0, 0, z_cut)), plane_no=Vector((0, 0, 1)), clear_inner=True, clear_outer=False)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    return me


def aim_shield(me, pivot, forward, up_bias=0.0):
    """Tourne le maillage (deja en repere monde) autour du point `pivot` (la main) pour que la normale de sa face plane (axe de plus faible etendue) regarde `forward`.
    Rotation minimale (on prend le signe de la normale le plus proche de `forward`)."""
    import numpy as np
    co = np.array([tuple(v.co) for v in me.vertices]); c = co.mean(0); w, vec = np.linalg.eigh(np.cov((co - c).T))
    n = Vector(tuple(vec[:, 0])); f = Vector(forward).normalized()
    if n.dot(f) < 0: n = -n
    q = n.rotation_difference(f)
    piv = Vector(pivot); m = Matrix.Translation(piv) @ q.to_matrix().to_4x4() @ Matrix.Translation(-piv)
    me.transform(m); me.update()
    return me


def add_shield_rim(me, inner=0.80, outer=0.97, lift=0.012, seg=28, mat_index=1):
    """Ajoute sur la face avant du bouclier (deja oriente vers -y) un anneau plat qui porte le liseré clair : couronne entre inner x R et outer x R, posee `lift` devant la face.
    La coque d'encre et les cases de palette n'en savent rien : l'anneau prend le materiau d'indice `mat_index` (a ajouter par l'appelant). Retourne le rayon R."""
    bm = bmesh.new(); bm.from_mesh(me)
    xs = [v.co.x for v in bm.verts]; zs = [v.co.z for v in bm.verts]; cx = (max(xs) + min(xs)) / 2; cz = (max(zs) + min(zs)) / 2
    R = max(max(xs) - min(xs), max(zs) - min(zs)) / 2; yf = min(v.co.y for v in bm.verts) - lift
    ring = []
    for r in (inner * R, outer * R):
        ring.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg), yf, cz + r * math.sin(2 * math.pi * i / seg))) for i in range(seg)])
    for i in range(seg):
        j = (i + 1) % seg
        f = bm.faces.new((ring[0][i], ring[1][i], ring[1][j], ring[0][j])); f.material_index = mat_index; f.smooth = False
        if f.normal.y > 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); me.update()
    return R
