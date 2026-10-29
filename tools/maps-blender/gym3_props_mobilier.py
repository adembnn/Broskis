"""Accessoires : mobilier de plateau (table des juges, trophee, chariot de ballons, distributeur, caisses, panneau « sol glissant », boitier de gradins, sono, stand de merch, cabine de Nigel). Lot H.
Regles de construction du lot (mesurees par gym3_checks.py) :
  - deux faces de meme orientation qui se recouvrent sont a 12 mm de profondeur ou plus (sinon z-fighting) : les lattes depassent de >= 15 mm, les pieces voisines sont decalees ou tournees de quelques degres ;
  - toute piece touche une autre (ou la traverse) : rien ne flotte ;
  - aucune piece fine (< 3 cm) sous la coque d'encre de 3,5 cm : papiers = piles de 2 cm, fils = tubes epaissis par Acc.tube, vetements = prismes de 2,5 cm ;
  - les textes et pictogrammes sont des decalques (gym3_tex_mobilier.py), jamais des boites.
"""
import bmesh
from mathutils import Matrix
from gym3_props_base import *
from gym3_props_chaises import chair_geom


# ================================================================== outils du lot
def prism(A, prof, depth, surf, M, face_decal=None):
    """Prisme droit : profil plan [(u, v)] extrude de `depth` (centre sur 0) le long de l'axe w local ; M (4x4) place le repere local (u, v, w) dans l'objet. Faces normalisees vers l'exterieur.
    face_decal = nom d'un decalque : la grande face avant (+w) porte directement son image (UV = position dans le profil), sans quadrilatere de decalque ni coque d'encre en saillie."""
    bm = A.bm; n = len(prof)
    vb = [bm.verts.new((u, v, -depth / 2)) for u, v in prof]; vt = [bm.verts.new((u, v, depth / 2)) for u, v in prof]
    fs = [bm.faces.new(vb[::-1]), bm.faces.new(vt)] + [bm.faces.new((vb[i], vb[(i + 1) % n], vt[(i + 1) % n], vt[i])) for i in range(n)]
    bmesh.ops.transform(bm, matrix=M, verts=vb + vt)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    A._uv_box(fs, surf)
    if face_decal:
        key, (x, y, w, h) = pool_lib.resolve(face_decal); si = A._slot(key); W = IMGSIZE.get(key, 1024)
        us = [p[0] for p in prof]; vs_ = [p[1] for p in prof]; u0, u1, v0, v1 = min(us), max(us), min(vs_), max(vs_)
        top = fs[1]; top.material_index = si
        for l in top.loops:
            u, v = prof[vt.index(l.vert)]
            l[A.uvl].uv = ((x + (u - u0) / (u1 - u0) * w) / W, 1 - (y + (1 - (v - v0) / (v1 - v0)) * h) / W)
    return fs


def ball(A, r, loc, surf, belt=None, seg=8, rings=4):
    """Balle lisse : un seul ton partout (pas de bandes par orientation) ; `belt` = ton de la bande de l'equateur."""
    n0 = len(A.bm.faces); A.sphere(r, loc, surf, seg=seg, rings=rings); A.bm.faces.ensure_lookup_table()
    new = [A.bm.faces[i] for i in range(n0, len(A.bm.faces))]
    key, rect = pool_lib.resolve(surf); W = IMGSIZE.get(key, 1024); x, y, w, h = rect
    for f in new:
        for l in f.loops: l[A.uvl].uv = ((x + 0.5 * w) / W, 1 - (y + 0.5 * h) / W)
    if belt:
        eq = [f for f in new if abs(sum(v.co.z for v in f.verts) / len(f.verts) - loc[2]) < r * 0.45]
        if eq: A._uv_box(eq, belt)
        key, rect = pool_lib.resolve(belt); x, y, w, h = rect
        for f in eq:
            for l in f.loops: l[A.uvl].uv = ((x + 0.5 * w) / W, 1 - (y + 0.5 * h) / W)


def face_image(A, f, name, c, w, h, rt, upv):
    """Applique l'image `name` (case de la feuille de decalques ou du terrain) directement sur la face f : UV = position dans le rectangle w x h centre sur c (plan xy), rt = sens de la droite de l'image, upv = sens du haut. Evite un decalque flottant."""
    key, (x, y, rw, rh) = pool_lib.resolve(name); si = A._slot(key); W = IMGSIZE.get(key, 1024); f.material_index = si
    for l in f.loops:
        px, py = l.vert.co.x - c[0], l.vert.co.y - c[1]
        u = 0.5 + (px * rt[0] + py * rt[1]) / w; v = 0.5 - (px * upv[0] + py * upv[1]) / h
        l[A.uvl].uv = ((x + u * rw) / W, 1 - (y + v * rh) / W)


def halo_object(parent, name, c, r, axes=((1, 0, 0), (0, 1, 0))):
    """Halo d'ampoule : anneaux plats (decalque 'halo', centre transparent), double face, tournes vers chaque axe de `axes`. Objet ENFANT sans contour d'encre : une coque d'encre derriere un decalque flottant se verrait comme un carre noir.
    Les coordonnees sont celles du parent (meme repere, pas de decalage). Note pour le lot J (casse) : le halo suit le parent, a cacher quand le parent se brise."""
    H = Acc()
    for ax in axes:
        up = (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)
        H.decal('halo', c, 2 * r, 2 * r, ax, up=up, off=0.012, double=True)
    return H.build(name, loc=(0, 0, 0), coll='Decals', parent=parent, outline=-1)


def can(A, loc, rot, surf, r=0.05, h=0.14, seg=12):
    """Canette : corps colore, couvercle clair, languette ; rot = rotation du cylindre (axe z local)."""
    A.cyl(r, r, h, loc, surf, rot=rot, seg=seg)
    off = rot_m(rot) @ V(0, 0, h / 2 + 0.012)
    A.cyl(r * 0.62, r * 0.62, 0.05, (loc[0] + off.x, loc[1] + off.y, loc[2] + off.z), 'steel', rot=rot, seg=seg)      # couvercle : depasse de 3,7 cm, enfonce dans la canette


# ================================================================== table des juges, cloche, trophee
def judges_table(loc, yaw):
    """Table des juges : 2,8 m, nappe verte a galon dore, cloche de reception, trois cartes (neutre, neutre, sourire), piles de papiers, carafe d'eau, micro ; 3 chaises derriere (cote -x) sur un tapis de ring qui relie le tout."""
    A = Acc()
    A.box((1.95, 3.1, 0.052), (-0.36, 0, -0.014), 'navy')                                  # tapis (dessus a 12 mm, enfonce de 4 cm sous le parquet : pas de face a moins de 12 mm du pied des chaises) : relie la table et les 3 chaises
    A.box((0.82, 2.84, 0.06), (0.0, 0, 0.755), 'wood')                                  # plateau (dessus a 0,785)
    A.box((0.78, 2.78, 0.62), (0.0, 0, 0.43), 'green')                                  # nappe : jupe avant, cotes et dos
    A.box((0.03, 2.74, 0.07), (0.39, 0, 0.58), 'yellow')                                # galon dore de la nappe (un vrai ruban de 3 cm, pas un decalque)
    # cloche de reception : socle, dome, bouton (le dome est une sphere aplatie, moitie basse dans le socle)
    A.cyl(0.095, 0.095, 0.03, (0.2, 0.92, 0.795), 'steel', seg=10)
    A.sphere((0.075, 0.075, 0.06), (0.2, 0.92, 0.81), 'steel', seg=10, rings=5)
    A.sphere(0.022, (0.2, 0.92, 0.875), 'steel', seg=6, rings=3)
    # cartes de notes : cartons debout sur le plateau, face au public ; une 3e carte sourit
    for k, (y, face) in enumerate(((-0.78, 'jcard_flat'), (-0.33, 'jcard_flat'), (0.12, 'jcard_smile'))):
        yaw_c = 0.06 * (k - 1)
        A.box((0.02, 0.22, 0.17), (0.16, y, 0.865), 'cream', rot=(0, 0, yaw_c))
        A.decal(face, (0.16 + 0.01 * math.cos(yaw_c), y + 0.01 * math.sin(yaw_c), 0.865), 0.2, 0.15, (math.cos(yaw_c), math.sin(yaw_c), 0), up=(0, 0, 1))
    # piles de papiers (2 cm : lisibles, au-dessus du seuil de 12 mm), pince marine
    for (x, y, a) in ((0.0, -1.12, 0.1), (-0.05, 0.62, -0.15)):
        A.box((0.2, 0.28, 0.022), (x, y, 0.79), 'cream', rot=(0, 0, a)); A.box((0.04, 0.06, 0.08), (x, y, 0.78), 'navy')
    A.cyl(0.07, 0.065, 0.2, (0.05, 1.18, 0.89), 'cream', seg=8); A.cyl(0.078, 0.078, 0.025, (0.05, 1.18, 1.0), 'steel', seg=8)      # carafe d'eau
    # micro de table : socle, pied, tete
    A.cyl(0.08, 0.08, 0.07, (0.1, 0.35, 0.795), 'rubber', seg=8); A.tube((0.1, 0.35, 0.82), (0.1, 0.35, 1.03), 0.008, 'steel', seg=4); A.cyl(0.04, 0.045, 0.09, (0.1, 0.35, 1.06), 'rubber', seg=8)
    for sy in (-1, 0, 1):
        chair_geom(A, (-0.85, sy * 0.85, 0), 0.0, 0.1)
    return A.build('judges_table', loc=loc, yaw=yaw, coll='Break', kind='break', mass=90, collider='box', outline=OL)


def trophy(loc, yaw):
    """'BEST BEHAVED 2003' : coupe de plastique dore ecaillee sur socle de bois. Arme de salle. Contour fin (0,02) : l'objet est petit et ses anses sont minces."""
    A = Acc()
    A.box((0.24, 0.24, 0.1), (0, 0, 0.05), 'wood'); A.box((0.16, 0.16, 0.04), (0, 0, 0.12), 'navy')
    A.box((0.1, 0.02, 0.05), (0, -0.12, 0.06), 'cream')                                 # plaque (depasse du socle de 2 cm)
    A.cyl(0.055, 0.035, 0.07, (0, 0, 0.175), 'yellow', seg=10); A.cyl(0.035, 0.035, 0.08, (0, 0, 0.25), 'yellow', seg=10)
    A.sphere(0.05, (0, 0, 0.3), 'yellow', seg=8, rings=5)
    A.cyl(0.05, 0.09, 0.06, (0, 0, 0.35), 'yellow', seg=10); A.cyl(0.09, 0.115, 0.06, (0, 0, 0.41), 'yellow', seg=10); A.cyl(0.115, 0.125, 0.09, (0, 0, 0.485), 'yellow', seg=10)
    for s in (-1, 1):                                                                   # anses : un tore epais par cote (moitie dans la coupe, cachee) : une seule surface lisse, aucun joint de tube
        A.torus(0.075, 0.02, (s * 0.15, 0, 0.44), lambda a: 'yellow', rot=(PI / 2, 0, 0), seg=10, rseg=5)
    return A.build('trophy', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=1.2, collider='cylinder', outline=FINE, bseg=1)


def ball_cart(loc, yaw):
    """Chariot de ballons : cage de fil d'acier (contour fin), 8 ballons de l'ecole (vieux, creme, une bande marine), balles lisses."""
    A = Acc(); rng = random.Random(5)
    A.box((1.16, 0.6, 0.04), (0, 0, 0.24), 'steel')
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.cyl(0.07, 0.07, 0.05, (sx * 0.5, sy * 0.24, 0.07), 'rubber', rot=(PI / 2, 0, 0), seg=8); A.tube((sx * 0.5, sy * 0.24, 0.1), (sx * 0.5, sy * 0.24, 0.24), 0.02, 'steel', seg=4)     # roulette + chape
            A.tube((sx * 0.56, sy * 0.28, 0.24), (sx * 0.56, sy * 0.28, 1.2), 0.014, 'steel', seg=4)
    for z in (0.6, 0.95, 1.2):
        for sy in (-1, 1): A.tube((-0.56, sy * 0.28, z), (0.56, sy * 0.28, z), 0.01, 'steel', seg=4)
        for sx in (-1, 1): A.tube((sx * 0.56, -0.28, z), (sx * 0.56, 0.28, z), 0.01, 'steel', seg=4)
    pos = [(-0.3, -0.12, 0.38), (0.0, -0.14, 0.38), (0.3, -0.1, 0.38), (-0.14, 0.14, 0.38), (0.16, 0.12, 0.38),
           (-0.15, 0.0, 0.55), (0.15, 0.0, 0.55), (0.0, 0.0, 0.73)]
    for p in pos:
        ball(A, 0.13, (p[0] + rng.uniform(-.02, .02), p[1], p[2]), 'cream', belt='navy')
    A.tube((-0.56, -0.3, 1.0), (-0.9, -0.3, 1.3), 0.014, 'steel', seg=4); A.tube((-0.56, 0.3, 1.0), (-0.9, 0.3, 1.3), 0.014, 'steel', seg=4)
    A.tube((-0.9, -0.3, 1.3), (-0.9, 0.3, 1.3), 0.014, 'steel', seg=4)
    return A.build('ballcart', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=40, collider='box', outline=FINE)


# ================================================================== distributeur, caisses, panneau, boitier de gradins
def soda_machine(loc, yaw):
    """SODA-O-MATIC : papier colle OUT OF ORDER (EXCEPT GRAPE) ; 4 faces decorees (face avant, flancs au raisin, dos de tole) ; canettes lisibles par terre. Avant = +x."""
    A = Acc()
    A.box((0.82, 0.9, 1.8), (0, 0, 0.9), 'cream')
    A.box((0.06, 0.78, 1.58), (0.43, 0, 0.92), 'navy')
    A.box((0.9, 0.96, 0.08), (0, 0, 1.84), 'steel')
    A.box((0.08, 0.84, 0.05), (0.42, 0, 0.06), 'rubber')
    A.decal('soda_front', (0.46, 0, 0.92), 0.74, 1.4, (1, 0, 0), up=(0, 0, 1))
    A.decal('soda_note', (0.475, 0.12, 1.12), 0.46, 0.26, (1, 0, 0), up=(0, 0.1, 1))
    for s in (-1, 1): A.decal('soda_side', (0, s * 0.45, 0.92), 0.7, 1.4, (0, s, 0), up=(0, 0, 1))
    A.decal('soda_back', (-0.41, 0, 0.9), 0.74, 1.4, (-1, 0, 0), up=(0, 0, 1))
    # canettes : deux couchees contre le socle, une debout (elles se touchent : rien ne flotte)
    can(A, (0.51, 0.3, 0.05), (PI / 2, 0, 0.0), 'navy', seg=6); can(A, (0.56, 0.14, 0.05), (PI / 2, 0, 0.9), 'green', seg=8); can(A, (0.62, 0.02, 0.07), (0, 0, 0), 'yellow', seg=7)
    return A.build('soda', loc=loc, yaw=yaw, coll='Break', kind='break', mass=130, collider='box', outline=OL)


def crates(loc, yaw):
    """Caisses de merch de Nigel : une pile de 2 et une petite a cote. Pictogramme d'assiette fendue (fragile) sur chaque face avant."""
    A = Acc()
    def crate(c, size, yaw_c, sign):
        rot = (0, 0, yaw_c)
        A.box(size, c, 'cardboard', rot=rot)
        for sy in (-1, 1):                                                              # lattes laterales : depassent de 20 mm en x et z, de 15 mm en y (aucune face a moins de 12 mm)
            A.box((size[0] + 0.04, 0.04, size[2] + 0.04), (c[0] - sy * math.sin(yaw_c) * (size[1] / 2 - 0.005), c[1] + sy * math.cos(yaw_c) * (size[1] / 2 - 0.005), c[2]), 'wood', rot=rot)
        d = (math.cos(yaw_c), math.sin(yaw_c), 0)
        A.decal('crate_sign', (c[0] + d[0] * size[0] / 2, c[1] + d[1] * size[0] / 2, c[2] + 0.02), sign, sign, d, up=(0, 0, 1))
    crate(V(0, 0, 0.23), (0.8, 0.55, 0.46), 0.0, 0.34)
    crate(V(0.06, 0.04, 0.71), (0.7, 0.5, 0.5), 0.14, 0.32)
    crate(V(0.52, -0.62, 0.2), (0.5, 0.42, 0.4), -0.5, 0.26)
    return A.build('crates', loc=loc, yaw=yaw, coll='Break', kind='break', mass=60, collider='box', outline=OL, bevel=0.05)


def wetfloor(loc, yaw):
    """Panneau jaune « sol glissant » : deux plaques en trapeze (0,58 m x 0,9 m, hauteur 0,87 m) articulees en A, faces tournees de 90 degres par rapport au placement (vues de face depuis l'ouest, la camera de g5 et de c14), bonhomme qui glisse sur chaque face (decalque `wet_face`), charniere noire. Pose la ou il n'y a pas d'eau."""
    A = Acc(); th = 0.27; ct, st = math.cos(th), math.sin(th); L = 0.9; Wd = 0.58
    prof = [(-Wd / 2, -L / 2), (Wd / 2, -L / 2), (Wd / 2 - 0.19, L / 2), (-Wd / 2 + 0.19, L / 2)]       # trapeze : le haut est plus etroit (meme forme que le decalque)
    for s in (-1, 1):
        u = V(0, s, 0); v = V(-s * st, 0, ct); w = u.cross(v)
        ctr = V(s * (0.5 * L * st), 0, 0.5 * L * ct)                                    # le haut des deux plaques se rejoint en x = 0
        M = Matrix(((u.x, v.x, w.x, ctr.x), (u.y, v.y, w.y, ctr.y), (u.z, v.z, w.z, ctr.z), (0, 0, 0, 1)))
        prism(A, prof, 0.03, 'yellow', M, face_decal='wet_face')
    A.cyl(0.032, 0.032, 0.36, (0.0, 0, L * ct - 0.01), 'rubber', rot=(PI / 2, 0, 0), seg=10)         # charniere
    return A.build('wetfloor', loc=loc, yaw=yaw + PI / 2, coll='Phys', kind='phys', mass=1.5, collider='box', outline=0.02, bseg=1)


def control_post(loc, yaw):
    """Boitier de commande des gradins, sur un poteau : porte a fleches, voyants, gyrophare jaune avec halo ; le cable de secteur descend le long du poteau jusqu'a une multiprise au sol. Cassable par un tir charge (le plan : x -17, y 1,5, z -11)."""
    A = Acc()
    A.box((0.5, 0.5, 0.04), (0, 0, 0.02), 'steel'); A.tube((0, 0, 0.04), (0, 0, 1.4), 0.04, 'steel', seg=8)
    A.box((0.34, 0.26, 0.4), (0, 0, 1.5), 'steel')
    A.decal('ctrl_plate', (0.17, 0, 1.57), 0.175, 0.24, (1, 0, 0), up=(0, 0, 1))        # plaque de porte : fleches haut / bas (monter / rentrer les gradins)
    A.cyl(0.03, 0.03, 0.03, (0.175, -0.08, 1.37), 'yellow', rot=(0, PI / 2, 0), seg=6); A.cyl(0.03, 0.03, 0.03, (0.175, 0.08, 1.37), 'green', rot=(0, PI / 2, 0), seg=6)      # voyants
    A.tube((0, 0, 1.69), (0, 0, 1.9), 0.015, 'steel', seg=8)
    A.cyl(0.11, 0.1, 0.18, (0, 0, 1.98), 'yellow', seg=10); A.sphere((0.09, 0.09, 0.07), (0, 0, 2.1), 'glow_win', seg=8, rings=4)
    # cable : sort du bas du boitier cote -x, longe le poteau, court au sol, finit dans une prise de multiprise
    A.polytube([V(-0.1, 0.0, 1.31), V(-0.085, 0.0, 1.0), V(-0.085, 0.0, 0.5), V(-0.085, 0.0, 0.05), V(-0.2, 0.18, 0.03), V(-0.35, 0.28, 0.03), V(-0.5, 0.32, 0.03)], 0.01, 'rubber', sides=4)
    A.box((0.34, 0.14, 0.06), (-0.58, 0.34, 0.03), 'navy', rot=(0, 0, 0.3))           # multiprise : le cable s'y enfonce
    for k in (-1, 0, 1): A.box((0.02, 0.04, 0.02), (-0.58 + 0.1 * math.cos(0.3) * k + 0.0, 0.34 + 0.1 * math.sin(0.3) * k - 0.03, 0.065), 'rubber', rot=(0, 0, 0.3))
    o = A.build('gradins_box', loc=loc, yaw=yaw, coll='Break', kind='break', mass=30, collider='box', outline=OL)
    halo_object(o, 'gradins_box_halo', V(0, 0, 2.1), 0.2)
    return o


# ================================================================== sono, stand de merch, cabine de Nigel
def pa_stack(loc, yaw):
    """Sono bricolee de Nigel : deux caissons de bois poses sur 4 patins (flancs a l'adhesif et a l'autocollant, dos a prises), un haut-parleur de voiture et un lecteur de cassettes avec sa poignee de fil. Avant = +x."""
    A = Acc(); zo = 0.04                                                                # les caissons sont sur des patins de 4 cm
    for sy in (-0.31, 0.31):
        A.box((0.45, 0.6, 0.9), (0, sy, 0.45 + zo), 'wood')
        A.cyl(0.19, 0.19, 0.06, (0.24, sy, 0.6 + zo), 'rubber', rot=(0, PI / 2, 0), seg=10); A.cyl(0.08, 0.08, 0.135, (0.22, sy, 0.6 + zo), 'steel', rot=(0, PI / 2, 0), seg=8)       # cone et capuchon (enfonce)
        A.cyl(0.07, 0.07, 0.1, (0.22, sy, 0.22 + zo), 'rubber', rot=(0, PI / 2, 0), seg=8)                                       # tweeter
        for sx in (-0.15, 0.15): A.cyl(0.035, 0.035, 0.05, (sx, sy, 0.025), 'rubber', seg=5)                                    # patins
    A.decal('pa_side', (0, -0.61, 0.45 + zo), 0.45, 0.9, (0, -1, 0), up=(0, 0, 1)); A.decal('pa_side', (0, 0.61, 0.45 + zo), 0.45, 0.9, (0, 1, 0), up=(0, 0, 1))
    A.decal('pa_back', (-0.225, -0.31, 0.45 + zo), 0.58, 0.88, (-1, 0, 0), up=(0, 0, 1)); A.decal('pa_back', (-0.225, 0.31, 0.45 + zo), 0.58, 0.88, (-1, 0, 0), up=(0, 0, 1))
    A.cyl(0.16, 0.16, 0.12, (0.05, 0.31, 1.04 + zo - 0.04), 'steel', rot=(0, PI / 2, 0), seg=10)
    A.box((0.2, 0.5, 0.28), (0, -0.31, 1.04 + zo), 'rubber'); A.cyl(0.08, 0.08, 0.04, (0.11, -0.41, 1.04 + zo), 'steel', rot=(0, PI / 2, 0), seg=8); A.cyl(0.08, 0.08, 0.04, (0.11, -0.21, 1.04 + zo), 'steel', rot=(0, PI / 2, 0), seg=8)
    A.polytube([V(0, -0.31, 1.18 + zo), V(0.04, -0.15, 1.33 + zo), V(0.05, 0.1, 1.33 + zo), V(0.05, 0.25, 1.1 + zo)], 0.01, 'steel', sides=4)       # poignee en fil
    return A.build('pa_nigel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=26, collider='box', outline=OL)


def merch_stall(loc, yaw):
    """Etal de merch (coin ouest) : table a tretaux, jupe verte, presentoir de cartes, bol de bonbons, caisse, et une tringle de 4 tee-shirts (formes lisibles, un autocollant chacun, sans recouvrement). Avant = +x (cote client)."""
    A = Acc()
    A.box((0.8, 2.0, 0.06), (0, 0, 0.755), 'cream')                                    # plateau (dessus a 0,785)
    for sy in (-1, 1):
        A.tube((0.3, sy * 0.85, 0.0), (-0.3, sy * 0.85, 0.74), 0.02, 'steel', seg=6); A.tube((-0.3, sy * 0.85, 0.0), (0.3, sy * 0.85, 0.74), 0.02, 'steel', seg=6)
    A.box((0.04, 1.9, 0.55), (0.415, 0, 0.48), 'green')                                # jupe : depasse du plateau de 35 mm
    n0 = len(A.bm.faces); A.box((0.5, 0.5, 0.06), (0.1, 0.5, 0.79), 'wood'); face_image(A, [f for f in list(A.bm.faces)[n0:] if f.normal.z > 0.9][0], 'cards', (0.1, 0.5), 0.5, 0.5, rt=(0, -1), upv=(1, 0))      # presentoir : la face du dessus porte l'image des cartes
    A.cyl(0.14, 0.1, 0.1, (-0.1, -0.6, 0.83), 'cream', seg=8)                          # bol
    A.sphere((0.12, 0.12, 0.09), (-0.1, -0.6, 0.88), 'yellow', seg=8, rings=4)           # tas de bonbons
    A.box((0.34, 0.3, 0.16), (-0.1, 0.0, 0.86), 'steel'); A.box((0.05, 0.06, 0.05), (0.075, 0.0, 0.88), 'yellow')   # caisse + fermoir
    # tringle de tee-shirts derriere : deux montants, une barre, quatre tee-shirts en prismes de 2,6 cm
    A.tube((-0.34, -0.98, 0.0), (-0.34, -0.98, 1.8), 0.025, 'steel', seg=6); A.tube((-0.34, 0.98, 0.0), (-0.34, 0.98, 1.8), 0.025, 'steel', seg=6)
    A.tube((-0.34, -0.98, 1.75), (-0.34, 0.98, 1.75), 0.015, 'steel', seg=6)
    tee = [(0.78 * u, v) for u, v in [(-0.07, 0.2), (0.0, 0.15), (0.07, 0.2), (0.19, 0.17), (0.27, 0.04), (0.2, 0.0), (0.15, 0.05), (0.15, -0.21), (-0.15, -0.21), (-0.15, 0.05), (-0.2, 0.0), (-0.27, 0.04), (-0.19, 0.17)]]
    for k, (c, logo) in enumerate((('cream', 'scuff_b'), ('green', 'scuff_a'), ('navy', 'scuff_a'), ('cream', 'scuff_c'))):
        y = -0.66 + k * 0.44; x = -0.34
        M = Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, 1.6), (0, 0, 0, 1)))        # profil (u, v) -> (y, z), epaisseur -> x
        prism(A, tee, 0.026, c, M)
        A.decal(logo, (x + 0.013, y, 1.58), 0.15, 0.15, (1, 0, 0), up=(0, 0, 1))
    return A.build('merch', loc=loc, yaw=yaw, coll='Break', kind='break', mass=70, collider='box', outline=OL)


def nigel_booth(loc, yaw):
    """Cabine de Nigel en caisses : bureau de caisses (3 + 2) coiffe d'un plateau, tableau « SOLD OUT 14/14 » scotche sur la face, ossature a 4 montants et auvent, rideau de douche, guirlande d'ampoules pendue a l'auvent, micro a fil, un haut-parleur sur le plateau. Avant = +x."""
    A = Acc()
    def crate(c, size, yaw_c=0.0):
        rot = (0, 0, yaw_c)
        A.box(size, c, 'cardboard', rot=rot)
        for sy in (-1, 1): A.box((size[0] + 0.04, 0.04, size[2] + 0.04), (c[0] - sy * math.sin(yaw_c) * (size[1] / 2 - 0.005), c[1] + sy * math.cos(yaw_c) * (size[1] / 2 - 0.005), c[2]), 'wood', rot=rot)
    for k, y in enumerate((-0.66, 0.0, 0.66)): crate(V(0, y, 0.25), (0.7, 0.62, 0.5), 0.02 * (k - 1))
    for k, y in enumerate((-0.345, 0.345)): crate(V(-0.01, y, 0.75), (0.66, 0.62, 0.5), 0.05 * (1 - 2 * k))
    A.box((0.74, 2.34, 0.05), (0.0, 0, 1.025), 'wood')                                  # plan de travail (dessus a 1,05)
    # tableau de vente : support de carton pose sur la face, decalque entier (0,78 x 0,52 m) entre les caisses et le plateau
    A.box((0.03, 0.84, 0.58), (0.385, -0.33, 0.64), 'cream')
    A.decal('board_soldout', (0.4, -0.33, 0.64), 0.78, 0.52, (1, 0, 0), up=(0, 0, 1))
    for sy in (-1, 1): A.box((0.09, 0.06, 0.09), (0.385, -0.33 + sy * 0.3, 0.9), 'yellow')        # deux bouts de scotch qui tiennent le tableau
    # ossature : 4 montants plantes dans le plateau, 4 longerons, auvent de toile rayee
    for sx in (-1, 1):
        for sy in (-1, 1): A.tube((sx * 0.36, sy * 1.0, 1.03), (sx * 0.36, sy * 1.0, 2.3), 0.025, 'steel', seg=6)
    for sy in (-1, 1): A.tube((-0.36, sy * 1.0, 2.3), (0.36, sy * 1.0, 2.3), 0.015, 'steel', seg=6)
    for sx in (-1, 1): A.tube((sx * 0.36, -1.0, 2.3), (sx * 0.36, 1.0, 2.3), 0.015, 'steel', seg=6)
    for k in range(4):                                                                  # auvent : 4 lames de toile alternees, posees sur les longerons
        A.box((0.86, 0.55, 0.03), (0.0, -0.825 + k * 0.55, 2.36), 'yellow' if k % 2 else 'green')
    for k in range(5):                                                                  # rideau de douche : 5 panneaux pendus a l'arriere, accroches au longeron
        y = -0.8 + k * 0.4
        A.box((0.02, 0.3, 1.1), (-0.36 + 0.02 * (k % 2), y, 1.735 - 0.01 * (k % 2)), 'cream' if k % 2 else 'green'); 
    # guirlande : fil tendu entre les deux montants avant, six ampoules pendues par une douille, halo
    pts = [V(0.36, -1.0, 2.26)] + [V(0.36, -1.0 + 2.0 * t, 2.26 - 0.1 * math.sin(math.pi * t)) for t in (0.25, 0.5, 0.75)] + [V(0.36, 1.0, 2.26)]
    A.polytube(pts, 0.008, 'rubber', sides=4)
    for k in range(4):
        t = 0.125 + 0.25 * k; y = -1.0 + 2.0 * t; zc = 2.26 - 0.1 * math.sin(math.pi * t)
        A.tube((0.36, y, zc), (0.36, y, zc - 0.1), 0.008, 'rubber', seg=4); A.cyl(0.03, 0.03, 0.05, (0.36, y, zc - 0.12), 'rubber', seg=6)
        A.sphere(0.06, (0.36, y, zc - 0.2), 'glow_win', seg=8, rings=4)
    # haut-parleur de voiture : caisson sur le plateau, cone ; micro sur pied + son fil
    A.box((0.3, 0.32, 0.34), (0.0, 0.72, 1.215), 'wood'); A.cyl(0.12, 0.12, 0.05, (0.165, 0.72, 1.23), 'rubber', rot=(0, PI / 2, 0), seg=10); A.cyl(0.05, 0.05, 0.12, (0.15, 0.72, 1.23), 'steel', rot=(0, PI / 2, 0), seg=6)
    A.cyl(0.07, 0.07, 0.04, (0.2, -0.3, 1.07), 'rubber', seg=8); A.tube((0.2, -0.3, 1.08), (0.2, -0.3, 1.43), 0.01, 'steel', seg=4); A.cyl(0.04, 0.045, 0.09, (0.2, -0.3, 1.45), 'rubber', seg=8)
    A.polytube([V(0.2, -0.27, 1.075), V(0.2, -0.1, 1.075), V(0.18, 0.3, 1.07), V(0.1, 0.62, 1.1)], 0.008, 'rubber', sides=4)
    return A.build('nigel_booth', loc=loc, yaw=yaw, coll='Break', kind='break', mass=120, collider='box', outline=OL)
