"""Accessoires : chaises pliantes (geometrie commune, chaise seule, rangee liee), chariot a chaises et chariot de balles. Lot G.

Ce que ce module garantit (mesure par tools/.../lot-g/controle_lot_g.py, chiffres dans reports/arenes-v1/assets-3d/lot-g.md) :
  - tout est fait de volumes a faces PLANES (boites, prismes extrudes) : aucun quad non plan, donc aucune facette diagonale ;
  - les aretes vives (angle > 40 degres) sont marquees `sharp` avant la cuisson du contour : un dossier, une assise ou une marche sont ombres a plat,
    sans degrade en diagonale ni couture (le defaut D22 venait des normales lissees d'une boite a 8 sommets partages) ; les tubes ronds (>= 10 pans) et les balles restent lisses ;
  - rien ne depasse : chaque piece s'arrete au coeur de la piece qu'elle rejoint (ou 5 mm dedans), a au moins 12 mm de toute face parallele voisine (pas de z-fighting).
Variantes : CHAIR_SPECS (6 chaises distinctes : couleur d'assise de la palette, hauteur de dossier, inclinaison, usure en forme simple = coin d'assise ou de dossier coupe, bande de scotch).
"""
from gym3_props_base import *
import bmesh
from mathutils import Matrix

# ================================================================== utilitaires de geometrie (faces planes, aretes vives)
def _mark(A): return len(A.bm.verts)

def _since(A, n):
    A.bm.verts.ensure_lookup_table(); return [A.bm.verts[i] for i in range(n, len(A.bm.verts))]

def _crease(A, verts, deg=40.0):
    """Marque vives (non lissees) les aretes des `verts` dont l'angle entre les deux faces depasse `deg` : boites et prismes ombres a plat, tubes de >= 10 pans, roues et balles restent lisses."""
    vs = set(verts); lim = math.radians(deg); A.bm.normal_update()
    for e in A.bm.edges:
        if e.verts[0] in vs and e.verts[1] in vs and len(e.link_faces) == 2:
            f0, f1 = e.link_faces
            if f0.normal.angle(f1.normal, 0.0) >= lim: e.smooth = False

def _prism(A, pts, origin, U, Vv, N, t, surf):
    """Polygone convexe `pts` (u, v) extrude de `t` le long de N (U x V = N), centre sur le plan : un dessus, un dessous et des cotes plans (aucun quad gauche)."""
    O = Vector(origin); U, Vv, N = Vector(U), Vector(Vv), Vector(N)
    lo = [A.bm.verts.new(O + U * u + Vv * v - N * (t / 2)) for u, v in pts]
    hi = [A.bm.verts.new(O + U * u + Vv * v + N * (t / 2)) for u, v in pts]
    cap = bmesh.ops.triangulate(A.bm, faces=[A.bm.faces.new(hi), A.bm.faces.new(lo[::-1])])['faces']      # dessus et dessous en triangles : leur coque d'encre reste plane
    fs = list(cap)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); fs.append(A.bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
    bmesh.ops.recalc_face_normals(A.bm, faces=fs)
    A._uv_box(fs, surf)

def _cut_rect(w, h, corner, c):
    """Rectangle centre de largeur w (u) et hauteur h (v), sens trigonometrique, dont le coin `corner` ((+-1, +-1)) est coupe en biais de c : l'usure en forme simple."""
    P = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; out = []
    for k, p in enumerate(P):
        if (1 if p[0] > 0 else -1, 1 if p[1] > 0 else -1) != tuple(corner): out.append(p); continue
        a, b = P[k - 1], P[(k + 1) % 4]
        da = ((a[0] - p[0]), (a[1] - p[1])); db = ((b[0] - p[0]), (b[1] - p[1]))
        la = math.hypot(*da); lb = math.hypot(*db)
        out += [(p[0] + da[0] / la * c, p[1] + da[1] / la * c), (p[0] + db[0] / lb * c, p[1] + db[1] / lb * c)]
    return out

# ================================================================== chaises pliantes
# Cotes (m) : avant = +x, assise de 0,46 x 0,48 sur 3,5 cm d'epaisseur (dessus a 0,485), pieds carres de 6 cm.
# REGLE DE LA COQUE D'ENCRE : le contour est un Solidify de 0,035 m (decalage de 0,0202 m par face d'une boite). Une piece mince qui entre dans une plus epaisse (barreau dans un pied, panneau entre deux montants)
# fait ressortir sa coque de 0,0202 m hors de la grande : trait sombre en travers du pied. On garde donc demi-epaisseur(piece) + 0,0202 <= demi-epaisseur(hote) : pieds de 6 cm, barreaux et panneau de 1,8 cm.
SEAT_X, SEAT_Y, SEAT_T, SEAT_Z = 0.46, 0.48, 0.035, 0.4675
LEG = 0.06; LEG_XF, LEG_XR, LEG_Y = 0.17, -0.175, 0.17
TH = 0.018                 # epaisseur des barreaux et du panneau de dossier
UP_W = 0.034               # largeur (en y) des montants de dossier : leurs faces ne sont pas dans le plan de celles des pieds (13 mm d'ecart entre coques)
LEG_TOP = 0.462            # le pied s'arrete dans l'epaisseur de l'assise (0,45 a 0,485), a 2 cm sous le dessus : la coque d'encre ne ressort pas
BACK_Z0 = 0.56             # bas du dossier

CHAIR_SPECS = [
    {'seat': 'rubber', 'back_h': 0.20, 'lean': 0.10, 'wear': ()},                                   # la chaise de base : assise bleue
    {'seat': 'green',  'back_h': 0.26, 'lean': 0.12, 'wear': ('seat_chip',)},                       # dossier haut, coin d'assise coupe
    {'seat': 'yellow', 'back_h': 0.15, 'lean': 0.08, 'wear': ('tape',)},                            # dossier bas, un pied scotche
    {'seat': 'navy',   'back_h': 0.22, 'lean': 0.16, 'wear': ('back_chip',)},                       # penchee, coin de dossier coupe
    {'seat': 'rubber', 'back_h': 0.26, 'lean': 0.13, 'wear': ('tape', 'back_chip')},                # bleue haute, scotchee et ebrechee
    {'seat': 'green',  'back_h': 0.17, 'lean': 0.09, 'wear': ('seat_chip', 'tape')},                # verte basse, usee des deux cotes
]

def chair_geom(A, o=(0, 0, 0), yaw=0.0, back_lean=0.1, spec=None):
    """Chaise pliante d'ecole : cadre d'acier en tubes carres (pieds, barreaux, longerons), assise et dossier colores. Avant = +x. `spec` : un element de CHAIR_SPECS ; `back_lean` ne sert que sans spec."""
    sp = dict(CHAIR_SPECS[0], lean=back_lean) if spec is None else spec
    n0 = _mark(A); lean = sp['lean']; bh = sp['back_h']; sl, cl = math.sin(lean), math.cos(lean); wear = sp['wear']
    # pieds : 4 pieds verticaux jusqu'a l'assise
    for sy in (-1, 1):
        for x in (LEG_XF, LEG_XR): A.box((LEG, LEG, LEG_TOP), (x, sy * LEG_Y, LEG_TOP / 2), 'steel')
    # montants du dossier : prolongent les pieds arriere, inclines de `lean` vers l'arriere, du coeur de l'assise jusqu'a 4 cm au-dessus du dossier
    zb = SEAT_Z; top = BACK_Z0 + bh + 0.04; Lu = (top - zb) / cl
    for sy in (-1, 1):
        c = V(LEG_XR - sl * Lu / 2, sy * LEG_Y, zb + cl * Lu / 2)
        A.box((LEG, UP_W, Lu), c, 'steel', rot=(0, -lean, 0))
    # barreaux : lateraux (z 0,18), avant (z 0,27 : sa coque ne tombe pas dans le plan du dessus des barreaux lateraux) et arriere (z 0,30), de 1,8 cm, qui s'arretent au coeur des pieds
    for sy in (-1, 1): A.box((LEG_XF - LEG_XR, TH, 0.03), ((LEG_XF + LEG_XR) / 2, sy * LEG_Y, 0.18), 'steel')
    A.box((TH, 2 * LEG_Y, 0.03), (LEG_XF, 0, 0.27), 'steel')
    A.box((TH, 2 * LEG_Y, 0.03), (LEG_XR, 0, 0.30), 'steel')
    # assise : boite, ou prisme au coin avant coupe (usure)
    seat = sp['seat']
    if 'seat_chip' in wear:
        _prism(A, _cut_rect(SEAT_X, SEAT_Y, (1, 1), 0.09), (0, 0, SEAT_Z), (1, 0, 0), (0, 1, 0), (0, 0, 1), SEAT_T, seat)
    else: A.box((SEAT_X, SEAT_Y, SEAT_T), (0, 0, SEAT_Z), seat)
    # dossier : panneau de 1,8 cm pose sur l'axe des montants, entre eux (1,2 cm dans chaque montant), meme inclinaison ; il reste en retrait de 21 mm de chaque face des montants
    sc = (BACK_Z0 + bh / 2 - zb) / cl; P = V(LEG_XR - sl * sc, 0, zb + cl * sc)
    if 'back_chip' in wear:
        _prism(A, _cut_rect(0.33, bh, (1, 1), 0.07), P, (0, 1, 0), (-sl, 0, cl), (cl, 0, sl), TH, seat)
    else: A.box((TH, 0.33, bh), P, seat, rot=(0, -lean, 0))
    # scotch : une bande jaune enroulee autour du pied avant gauche, sous l'assise (au-dessus des barreaux)
    if 'tape' in wear: A.box((LEG + 0.03, LEG + 0.03, 0.04), (LEG_XF, -LEG_Y, 0.38), 'yellow')
    new = _since(A, n0); _crease(A, new)
    bmesh.ops.transform(A.bm, matrix=Matrix.Translation(o) @ Matrix.Rotation(yaw, 4, 'Z'), verts=new)
    return new

def _index(name):
    d = ''.join(ch for ch in name if ch.isdigit()); return int(d) if d else 0

def chair_single(name, loc, yaw, kind='phys', mass=3.5):
    """Chaise a ramasser : la variante vient du numero du nom (chair0..chair5 -> CHAIR_SPECS[0..5])."""
    A = Acc(); chair_geom(A, spec=CHAIR_SPECS[_index(name) % len(CHAIR_SPECS)])
    return A.build(name, loc=loc, yaw=yaw, coll='Phys', kind=kind, mass=mass, collider='box', outline=OL, bseg=1)

def chair_row(name, loc, yaw, n=4):
    """Rangee de n chaises cote a cote, liees (un seul corps) : le 'fracas' du plan. Chaque rangee tire ses n variantes (sans doublon) ; chaque chaise a un leger decalage et un leger lacet (au moins 2 degres : ses faces ne tombent jamais dans le plan de celles de la bande) ;
    deux bandes de scotch jaune (qui remplacent le scotch d'un pied) ligaturent les pieds arriere et les pieds avant de deux chaises voisines."""
    A = Acc(); rng = random.Random(1000 + 37 * _index(name)); pitch = 0.56
    order = rng.sample(range(len(CHAIR_SPECS)), n); xs = []
    for i in range(n):
        ox = rng.uniform(-0.006, 0.006); xs.append(ox); jaw = rng.choice((-1, 1)) * rng.uniform(0.035, 0.05)
        chair_geom(A, (ox, (i - (n - 1) / 2) * pitch, 0), jaw, spec=dict(CHAIR_SPECS[order[i]], lean=CHAIR_SPECS[order[i]]['lean'] + rng.uniform(-0.015, 0.015), wear=tuple(w for w in CHAIR_SPECS[order[i]]['wear'] if w != 'tape')))
    for i in range(n - 1):
        yc = (i - (n - 1) / 2 + 0.5) * pitch; w = pitch - 2 * LEG_Y + LEG + 0.04; xm = (xs[i] + xs[i + 1]) / 2
        n0 = _mark(A)
        for x in (LEG_XR, LEG_XF): A.box((LEG + 0.05, w, 0.04), (x + xm, yc, 0.38), 'yellow')
        _crease(A, _since(A, n0))
    return A.build(name, loc=loc, yaw=yaw, coll='Break', kind='break', mass=4.0 * n, collider='box', outline=OL, bseg=1)

# ================================================================== chariot a chaises
def chair_cart(loc, yaw):
    """Chariot a chaises : plateau jaune sur roulettes a fourches, poignee en U, et une pile de 14 vraies chaises PLIEES (assise dessus, pieds replies dessous qui depassent a l'avant), d'assises de couleurs
    differentes, empilees a la main (decalage en zigzag : leurs coques ne tombent jamais dans le meme plan). Pas de rebords : leurs faces tombaient a 10 mm de la coque des assises."""
    A = Acc(); rng = random.Random(11); n0 = _mark(A)
    A.box((1.1, 0.62, 0.05), (0, 0, 0.20), 'yellow')                                                 # plateau : 0,175 a 0,225
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box((0.06, 0.09, 0.085), (sx * 0.30, sy * 0.22, 0.1425), 'steel')                      # fourche : du haut de la roue (0,12) a 9 mm de la face basse du plateau (haut a 0,185)
            A.cyl(0.06, 0.06, 0.05, (sx * 0.30, sy * 0.22, 0.06), 'rubber', rot=(PI / 2, 0, 0), seg=12)
    # pile de 14 chaises pliees : couche k = pieds replies (2 barres de 6 x 5,25 cm, de 57 cm, qui depassent de 19 cm a l'avant) sous une assise de 2,5 cm. Les epaisseurs (barre 5,25 cm, assise 2,5 cm, recouvrement
    # de 9,5 mm, pas de 5,85 cm) sont choisies pour que les plans de coque (0,0202 m) de deux couches voisines restent a 12 mm au moins les uns des autres ; decalage en zigzag (4 cm en x, 2 cm en y) d'une couche a la suivante.
    cols = ['rubber', 'green', 'yellow', 'navy', 'rubber', 'green', 'yellow', 'rubber', 'navy', 'green', 'rubber', 'yellow', 'green', 'navy']; cx = 0.05; HB, ST, OV = 0.0525, 0.025, 0.0095
    for k in range(14):
        z0 = 0.22 + k * (HB - OV + ST - OV); jx = 0.02 if k % 2 else -0.02; jy = 0.01 if k % 2 else -0.01
        for sy in (-1, 1): A.box((0.57, LEG, HB), (cx + 0.135 + jx, sy * LEG_Y + jy, z0 + HB / 2), 'steel')
        st = 0.04 if k == 13 else ST                                  # la derniere assise est plus epaisse : sa face haute (0,083) reste au-dessus de la coque des barres (0,0727)
        A.box((SEAT_X, SEAT_Y, st), (cx + jx, jy, z0 + HB - OV + st / 2), cols[k])
    # poignee en U a l'arriere : deux montants (pieds du chariot, hors du plateau), barre haute et barre basse plus larges que les montants
    for sy in (-1, 1): A.box((0.05, 0.05, 1.20), (-0.50, sy * 0.30, 0.19 + 1.20 / 2), 'steel')
    A.box((0.08, 0.60, 0.05), (-0.50, 0, 1.34), 'steel')
    A.box((0.08, 0.60, 0.04), (-0.50, 0, 0.70), 'steel')
    _crease(A, _since(A, n0))
    return A.build('chaircart', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=55, collider='box', outline=OL)

# ================================================================== chariot de balles
def ball_cart(loc, yaw):
    """Chariot de balles : cage de tubes carres (contour fin), 9 balles de l'ecole en spheres lissees de 14 x 9 segments (comme les ballons), en pyramide 6 + 2 + 1 dont chaque balle penetre ses voisines de ~1 cm,
    plateau sur roulettes a fourches, poignee ronde a l'arriere. Plus de bande sur la balle du haut. 9 balles et non 14 : a 14 x 9 segments avec contour, 14 balles feraient 6 300 triangles."""
    A = Acc(); n0 = _mark(A)
    A.box((1.06, 0.66, 0.04), (0, 0, 0.25), 'steel')                                                  # plateau : 0,23 a 0,27
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box((0.06, 0.09, 0.14), (sx * 0.36, sy * 0.24, 0.18), 'steel')                          # fourche : de 0,11 (haut de la roue) a 0,25 (au milieu du plateau)
            A.cyl(0.07, 0.07, 0.05, (sx * 0.36, sy * 0.24, 0.07), 'rubber', rot=(PI / 2, 0, 0), seg=12)
            A.box((0.045, 0.045, 0.83), (sx * 0.45, sy * 0.28, 0.25 + 0.83 / 2), 'steel')            # montants de la cage : 0,25 a 1,08
    for z in (0.50, 0.78, 1.01):
        for sy in (-1, 1): A.box((0.90, 0.016, 0.035), (0, sy * 0.28, z), 'steel')                    # longerons des grands cotes (minces en y : 14,5 mm de retrait sur le montant)
    for z in (0.64, 0.92):
        for sx in (-1, 1): A.box((0.016, 0.56, 0.05), (sx * 0.45, 0, z), 'steel')                      # traverses des bouts, a d'autres hauteurs que les longerons : leurs coques ne se croisent pas
    R = 0.115; px = 0.215; zb = 0.382; yb = 0.125; dz = 0.14; dz2 = 0.19
    balls = [(x * px, s * yb, zb) for x in (-1, 0, 1) for s in (-1, 1)] + [(-px / 2, 0, zb + dz), (px / 2, 0, zb + dz)] + [(0, 0, zb + dz + dz2)]
    for i, p in enumerate(balls): A.sphere(R, p, 'yellow' if i == 3 else 'cream', seg=14, rings=9)
    # poignee : deux bras ronds du montant arriere (0,9) a la barre de prise (1,22), barre qui depasse de chaque bras
    for sy in (-1, 1): A.tube((-0.45, sy * 0.28, 0.9), (-0.81, sy * 0.28, 1.22), 0.016, 'steel', seg=10)
    A.tube((-0.81, -0.31, 1.22), (-0.81, 0.31, 1.22), 0.016, 'steel', seg=10)
    _crease(A, _since(A, n0))
    return A.build('ballcart', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=40, collider='box', outline=FINE)

# ---- Le lot H (gym3_props_mobilier.py) definit encore l'ancien ball_cart et `from gym3_props_chaises import *` passe avant `from gym3_props_mobilier import *` : sans ceci, l'ancien gagnerait.
# A SUPPRIMER a la fusion, quand ball_cart aura disparu de gym3_props_mobilier.py.
try:
    import gym3_props_mobilier as _mobilier           # importe ce module (chair_geom existe deja) : pas de cycle bloquant
    _mobilier.ball_cart = ball_cart
except ImportError:
    pass
