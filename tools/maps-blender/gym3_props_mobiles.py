"""Accessoires : objets mobiles (echelle de Gary, cireuse, paniers de basket, bascule, tremplin). Lot I.
Noms et proprietes du jeu inchanges : move_ladder_gary, move_polisher, move_hoop_E / move_hoop_W, move_seesaw, move_springboard ; mass et collider conserves.
Regles de construction de ce lot (mesurees par gym3_checks.py : 0 piece flottante, 0 face coplanaire a moins de 12 mm) :
  - toute piece touche la voisine (elle la traverse d'au moins 1 cm) ; une piece posee sur une autre y entre de 1 cm ;
  - deux faces de meme orientation qui se recouvrent sont ecartees de 15 mm au moins (saillie des cadres, des bandes, des couches) ;
  - un tube qui tourne (cable, filet) est UN seul maillage a anneaux partages (`sweep`) : la coque d'encre n'a ni trou ni eclat aux coudes.
Aucune texture nouvelle : les accessoires lisent les cases de props.png (steel, cream, navy, wood, yellow...), donc aucun appel de dessin de plus.
"""
from gym3_props_base import *
import bmesh


# ================================================================== outils : tube continu
def spline(pts, sub=3, zmin=None):
    """Courbe de Catmull-Rom passant par `pts` (sub points par intervalle) ; zmin borne la hauteur (un cable ne passe pas sous le sol)."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
        for s in range(sub):
            t = s / sub; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    if zmin is not None:
        for p in out: p.z = max(p.z, zmin)
    return out


def sweep(A, pts, r, surf, sides=6, caps=True, radii=None):
    """Tube a section ronde le long de la polyligne `pts` : anneaux de sommets PARTAGES entre segments consecutifs (un seul maillage lisse).
    radii = rayon par point (affinage), sinon r constant."""
    P = [Vector(p) for p in pts]; n = len(P)
    tans = [((P[min(i + 1, n - 1)] - P[max(i - 1, 0)])).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0)); nrm = tans[0].cross(ref).normalized()
    rings = []
    for i in range(n):
        t = tans[i]
        if i: nrm = (nrm - t * nrm.dot(t)).normalized()                     # transport parallele : pas de vrille
        bn = t.cross(nrm).normalized(); ri = r if radii is None else radii[i]
        rings.append([A.bm.verts.new(P[i] + (nrm * math.cos(2 * PI * k / sides) + bn * math.sin(2 * PI * k / sides)) * ri) for k in range(sides)])
    fs = []
    for i in range(n - 1):
        for k in range(sides):
            fs.append(A.bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k])))
    if caps:
        fs.append(A.bm.faces.new(rings[0][::-1])); fs.append(A.bm.faces.new(rings[-1]))
    bmesh.ops.recalc_face_normals(A.bm, faces=fs)
    A._uv_box(set(fs), surf)
    return A


def lean(A, a, b, r, surf, seg=8, r2=None):
    """Manche : tube conique de a vers b."""
    return A.tube(a, b, r, surf, seg=seg, r2=r2)


def frame_ring(A, cy, cz, wo, ho, wi, hi, x0, x1, surf):
    """Cadre rectangulaire dans le plan yz, de x0 a x1 : anneau prismatique a 16 sommets partages (coins a onglet, aucune barre qui en recouvre une autre)."""
    def loop(w, h, x): return [A.bm.verts.new((x, cy + sy * w / 2, cz + sz * h / 2)) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    of, ob, inf, inb = loop(wo, ho, x1), loop(wo, ho, x0), loop(wi, hi, x1), loop(wi, hi, x0); fs = []
    for i in range(4):
        j = (i + 1) % 4
        fs += [A.bm.faces.new((of[i], of[j], inf[j], inf[i])), A.bm.faces.new((ob[j], ob[i], inb[i], inb[j])),
               A.bm.faces.new((ob[i], ob[j], of[j], of[i])), A.bm.faces.new((inf[i], inf[j], inb[j], inb[i]))]
    bmesh.ops.recalc_face_normals(A.bm, faces=fs)
    A._uv_box(set(fs), surf)


# ================================================================== echelle de Gary
def ladder_yz(z, top=2.03):
    """Demi-ecartement des montants et decalage en x a la hauteur z (les deux montants avant sont symetriques en y)."""
    t = (top - z) / top
    return 0.22 + 0.08 * t, 0.55 * t


def janitor_ladder(loc, yaw):
    """Echelle de Gary, ouverte (escabeau a plateau) : deux montants avant a vraies marches, deux montants arriere entretoises, plateau marine portant
    le seau (anse, pinceau), le thermos et la radio ; une serpilliere appuyee sur le bord du plateau, tete au sol. Gary est hors cadre. Avant = +x."""
    A = Acc(); TOP = 2.03
    for sy in (-1, 1):
        A.tube((0.0, sy * 0.22, TOP), (0.55, sy * 0.30, 0.0), 0.022, 'steel', seg=6)        # montants avant
        A.tube((0.0, sy * 0.22, TOP), (-0.55, sy * 0.30, 0.0), 0.02, 'steel', seg=6)        # montants arriere
        y_, x_ = ladder_yz(0.95)
        A.tube((x_, sy * y_, 0.95), (-x_, sy * y_, 0.95), 0.012, 'steel', seg=4)             # compas (relie montant avant et arriere)
    for z in (0.30, 0.58, 0.86, 1.14, 1.42, 1.70):                                           # 6 marches pleines entre les deux montants, dont les bouts finissent au centre des montants (dans leur epaisseur)
        y, x = ladder_yz(z)
        A.box((0.16, 2 * y, 0.055), (x, 0, z), 'cream')
    for z in (0.55, 1.35):                                                                   # traverses du dos
        y, x = ladder_yz(z)
        A.tube((-x, -y, z), (-x, y, z), 0.012, 'steel', seg=4)
    A.box((0.62, 0.58, 0.05), (0, 0, TOP), 'navy')                                           # plateau
    zt = TOP + 0.025                                                                          # dessus du plateau
    bx, by, bh = -0.05, 0.1, 0.28
    A.cyl(0.12, 0.15, bh, (bx, by, zt + bh / 2 - 0.01), 'yellow', seg=8)                    # seau
    zb = zt + bh - 0.01
    sweep(A, [(bx + 0.15 * math.cos(a), by, zb - 0.02 + 0.17 * math.sin(a)) for a in [PI * k / 4 for k in range(5)]], 0.02, 'steel', sides=4)   # anse (un seul tube)
    A.tube((bx, by, zb - 0.1), (bx + 0.05, by + 0.02, zb + 0.3), 0.012, 'wood', seg=4, r2=0.02)         # pinceau pose dans le seau
    A.cyl(0.045, 0.045, 0.22, (-0.15, -0.17, zt + 0.1), 'green', seg=6)                     # thermos
    A.cyl(0.062, 0.062, 0.05, (-0.15, -0.17, zt + 0.225), 'cream', seg=6)                   # son bouchon
    A.box((0.1, 0.07, 0.15), (0.14, -0.17, zt + 0.065), 'cream')                              # radio de poche
    # serpilliere : le manche s'appuie sur l'arete avant du plateau et sort de 19 cm au-dessus ; la tete (cylindre clair + 6 meches) pose au sol
    tip = Vector((0.80, 0.12, 0.20)); edge = Vector((0.31, 0.10, zt)); d = (edge - tip).normalized(); top_ = edge + d * 0.19
    A.tube(tip, top_, 0.014, 'wood', seg=4, r2=0.014)
    A.cyl(0.085, 0.085, 0.14, tuple(tip), 'cream', seg=8)
    for k in range(6):
        a = 2 * PI * k / 6
        A.tube((tip.x + 0.05 * math.cos(a), tip.y + 0.05 * math.sin(a), 0.22), (tip.x + 0.15 * math.cos(a), tip.y + 0.15 * math.sin(a), 0.045), 0.009, 'cream', seg=3)
    return A.build('ladder_gary', loc=loc, yaw=yaw, coll='Move', kind='move', mass=9, collider='box', outline=OL)


# ================================================================== cireuse
def polisher(loc, yaw):
    """Cireuse a parquet, cable branche sur rien. Avant = +x. Le cable est un tube continu qui sort du dos de la poignee, descend derriere la machine
    et se couche en boucle sur le sol jusqu'a une fiche sans prise ; il ne croise ni la poignee ni le plateau."""
    A = Acc()
    A.cyl(0.3, 0.3, 0.10, (0, 0, 0.10), 'rubber', seg=12)                                    # jupe de caoutchouc, dessous a 5 cm du sol
    A.cyl(0.27, 0.27, 0.08, (0, 0, 0.16), 'steel', seg=12)                                   # plateau
    A.cyl(0.19, 0.2, 0.35, (0, 0, 0.325), 'cream', seg=10)                                   # carter
    A.cyl(0.14, 0.14, 0.13, (0, 0, 0.515), 'green', seg=8)                                  # capot du moteur
    for sy in (-1, 1):
        A.tube((-0.08, sy * 0.08, 0.54), (-0.58, sy * 0.16, 1.10), 0.018, 'steel', seg=4)     # deux bras de poignee
    A.tube((-0.6, -0.34, 1.13), (-0.6, 0.34, 1.13), 0.016, 'steel', seg=4)                   # barre
    for sy in (-1, 1):
        A.cyl(0.055, 0.055, 0.15, (-0.6, sy * 0.30, 1.13), 'rubber', rot=(PI / 2, 0, 0), seg=6)     # poignees en caoutchouc
    A.box((0.09, 0.1, 0.06), (-0.6, 0, 1.18), 'yellow')                                     # interrupteur
    path = [(-0.62, 0.0, 1.19), (-0.76, 0.0, 1.15), (-0.92, 0.0, 0.9), (-1.0, 0.12, 0.55), (-0.95, 0.35, 0.22), (-0.8, 0.62, 0.08),
            (-0.5, 0.9, 0.04), (0.0, 1.12, 0.035), (0.5, 1.08, 0.035), (0.88, 0.8, 0.035), (0.98, 0.4, 0.035)]      # rayon de courbure >= 13 cm (la coque d'encre fait 6 cm)
    sweep(A, spline(path, sub=2, zmin=0.035), 0.0276, 'rubber', sides=5)
    end = Vector(path[-1]); a_ = math.atan2(path[-1][1] - path[-2][1], path[-1][0] - path[-2][0])
    A.box((0.12, 0.14, 0.12), (end.x + 0.03 * math.cos(a_), end.y + 0.03 * math.sin(a_), 0.062), 'cream', rot=(0, 0, a_))                      # fiche sans prise (dessous a 2 mm du sol)
    return A.build('polisher', loc=loc, yaw=yaw, coll='Move', kind='move', mass=45, collider='cylinder', outline=OL)


# ================================================================== paniers de basket
HOOP_PIVOT = (-2.45, 0.0, 0.0)        # charniere (racine des bras sur la platine murale) : repere de l'objet, +x = vers le terrain, mur a x = -2,5
HOOP_ANGLE = -1.40                    # rotation autour de y pour le relever (le bras monte contre le mur)


def hoop(name, loc, yaw, tilt=0.0):
    """Panier suspendu, ABAISSE au repos (pose de base). Origine de l'objet = hauteur de pose du jeu (6,6 m) : l'ensemble pend sous l'origine, le cercle est
    a 3,05 m du sol, le panneau 2,0 x 1,2 m (bas a 2,9 m) regarde le terrain (+x), le mur est a 2,5 m derriere (-x).
    Structure : platine sur le mur, deux bras horizontaux, deux jambes de force, tete d'accrochage, mat vertical derriere le panneau.
    Pose relevee : un empty enfant `<objet>_pose_relevee` (rotation de HOOP_ANGLE autour de y, au pivot HOOP_PIVOT) et les proprietes d'objet
    pose_relevee_pivot / pose_relevee_axe / pose_relevee_angle : le jeu ne l'applique que quand l'objet bouge. `tilt` reste un parametre (0 = abaisse)."""
    A = Acc()
    zc, BW, BH = -3.2, 2.0, 1.2                                                              # centre, largeur (y), hauteur (z) du panneau
    A.box((0.08, BW, BH), (0, 0, zc), 'cream')                                              # panneau
    frame_ring(A, 0, zc, BW + 0.04, BH + 0.04, BW - 0.16, BH - 0.16, -0.07, 0.07, 'navy')                      # cadre marine (coins a onglet, 3 cm de saillie)
    zr = zc - 0.35                                                                           # hauteur du cercle (3,05 m du sol)
    zq0 = zr + 0.20                                                                          # carre de cible : bas
    frame_ring(A, 0, zq0 + 0.25, 0.76, 0.58, 0.60, 0.42, 0.02, 0.075, 'navy')                              # carre de cible
    A.box((0.20, 0.12, 0.12), (0.10, 0, zr), 'yellow')                                      # patte du cercle
    cx, R = 0.42, 0.27
    A.torus(R, 0.032, (cx, 0, zr), lambda a: 'yellow', seg=14, rseg=4)                       # cercle
    nz, nb = 6, 2
    for dirn in (1, -1):                                                                     # filet : 6 brins par sens, tordus de 60 degres, qui se croisent a mi-hauteur
        for k in range(nz):
            a0 = 2 * PI * k / nz; pts = []
            for i in range(nb + 1):
                u = i / nb; ang = a0 + dirn * (PI / 3) * u; rad = R + (0.13 - R) * u ** 0.85
                pts.append((cx + rad * math.cos(ang), rad * math.sin(ang), zr - 0.55 * u))
            sweep(A, pts, 0.012, 'cream', sides=3)
    A.torus(0.13, 0.026, (cx, 0, zr - 0.55), lambda a: 'cream', seg=8, rseg=4)             # bague basse du filet
    # structure : platine, bras, jambes de force, tete, mat
    A.box((0.3, 1.2, 1.85), (-2.45, 0, -0.675), 'navy')                                     # platine murale (enfoncee de 15 cm dans le mur, face avant a 9 cm devant la fresque ; haut a 6,85 m, sous la corniche de 7 m)
    for sy in (-1, 1):
        A.box((2.3, 0.1, 0.1), (-1.3, sy * 0.4, 0.0), 'steel')                                  # bras horizontaux
        A.tube((-2.45, sy * 0.4, -1.4), (-0.85, sy * 0.4, -0.04), 0.03, 'steel', seg=4)     # jambes de force
    A.box((0.3, 1.0, 0.26), (-0.20, 0, 0.0), 'navy')                                        # tete d'accrochage
    A.box((0.20, 0.24, 3.3), (-0.12, 0, -1.6), 'navy')                                      # mat vertical derriere le panneau (sa face avant est dans l'epaisseur du panneau)
    ob = A.build(name, loc=loc, rot=(0, tilt, yaw), coll='Move', kind='move', mass=180, collider='box', outline=0.012)
    ob['pose_relevee_pivot'] = HOOP_PIVOT; ob['pose_relevee_axe'] = 'y'; ob['pose_relevee_angle'] = HOOP_ANGLE
    e = bpy.data.objects.new(ob.name + '_pose_relevee', None); e.empty_display_size = 0.4; e.empty_display_type = 'ARROWS'
    e.location = HOOP_PIVOT; e.rotation_euler = (0, HOOP_ANGLE, 0); e.parent = ob
    ob.users_collection[0].objects.link(e)
    return ob


# ================================================================== bascule
def tilt_x(a, y, z, c):
    """Point local (y, z) d'une planche inclinee de `a` autour de x et centree en c -> (y, z) monde."""
    return c[0] + y * math.cos(a) - z * math.sin(a), c[1] + y * math.sin(a) + z * math.cos(a)


def seesaw(loc, yaw):
    """Banc a bascule sur tapis roule : planche de gym (une seule piece de bois) posee sur un rouleau de tapis bleu marine, deux butees jaunes en bout,
    cinq bandes antiderapantes marine en saillie de 16 mm. Avant = +x."""
    A = Acc(); a = 0.07; c = (0.0, 0.415)
    before = set(A.bm.faces); A.cyl(0.2, 0.2, 1.1, (0, 0, 0.2), 'navy', rot=(PI / 2, 0, 0), seg=16); A.bm.normal_update()
    A._uv_box([f for f in A.bm.faces if f not in before and abs(f.normal.y) > 0.99], 'cream')       # les deux fonds du rouleau en creme (pas de flasque : elle percait la planche)
    A.box((0.34, 2.6, 0.06), (0, c[0], c[1]), 'wood', rot=(a, 0, 0))                          # planche
    for y in (-0.8, -0.4, 0.0, 0.4, 0.8):
        yy, zz = tilt_x(a, y, 0.026, c); A.box((0.30, 0.07, 0.04), (0, yy, zz), 'navy', rot=(a, 0, 0))     # bandes antiderapantes
    for sy in (-1, 1):
        yy, zz = tilt_x(a, sy * 1.22, 0.08, c); A.box((0.40, 0.09, 0.12), (0, yy, zz), 'yellow', rot=(a, 0, 0))   # butees de bout
    return A.build('seesaw', loc=loc, yaw=yaw, coll='Move', kind='move', mass=35, collider='box', outline=OL)


# ================================================================== tremplin
def springboard(loc, yaw):
    """Tremplin de gym (trampette) devant un caisson de saut. Avant = +x. La trampette monte vers le caisson : socle de bois, quatre ressorts, plateau marine
    incline de 11 degres coiffe d'un tapis de saut ; le caisson est fait de couches de largeurs differentes (3 cm de decrochement : pas de face confondue)."""
    A = Acc(); a = -0.2; zc = 0.24
    A.box((0.95, 1.06, 0.08), (0, 0, 0.04), 'wood')                                        # socle
    for sx in (-0.3, 0.3):
        xl = (sx - 0.00695) / 0.980; zb = 0.1987 * xl - 0.0343 + zc                         # dessous du plateau a l'abscisse sx
        for sy in (-1, 1): A.tube((sx, sy * 0.48, 0.07), (sx, sy * 0.40, zb + 0.02), 0.022, 'steel', seg=6)   # ressorts (inclines vers l'exterieur : visibles de cote)
    A.box((0.8, 1.0, 0.07), (0, 0, zc), 'navy', rot=(0, a, 0))                              # plateau
    A.box((0.72, 0.92, 0.05), (0.05 * math.sin(a), 0, zc + 0.05 * math.cos(a)), 'rubber', rot=(0, a, 0))     # tapis de saut (entre de 1 cm dans le plateau, saillie de 4 cm)
    A.box((0.92, 0.92, 0.16), (1.1, 0, 0.08), 'green')
    A.box((0.86, 0.86, 0.16), (1.1, 0, 0.23), 'navy')
    A.box((0.92, 0.92, 0.16), (1.1, 0, 0.38), 'green')
    A.box((0.98, 0.98, 0.07), (1.1, 0, 0.485), 'wood')
    return A.build('springboard', loc=loc, yaw=yaw, coll='Move', kind='move', mass=60, collider='box', outline=OL)
