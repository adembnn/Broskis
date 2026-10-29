"""The Local Kid : modele 3D du heros (fiche #36, suite de #12 et #24). Script canonique, rejouable :

    python make_atlas.py                                  # texture (Python systeme)
    blender -b --factory-startup --python build_localkid.py -- --mask worn --out _build/local-kid-worn.glb

Options (apres `--`) :
    --variant boy|girl    meme corps et meme squelette ; girl = queue de cheval + capuche un peu plus petite (voir VARIANTS)
    --mask worn|up        masque de papier sur le visage (worn) ou releve sur le front (up) : les deux sont livrables, Adem choisit
    --out chemin.glb      glb brut (non optimise ; l'optimisation est faite par build-localkid.mjs)

Squelette : celui du Knight KayKit (Rig_Medium, 41 os, pose de repos en T inchangee, os `handslot.l/.r` conserves pour les armes),
ses 13 clips sont repris tels quels : le glb remplace le Knight sans toucher au code des animations.
Maillage : 4 meshes (LocalKid_head, _hoodie, _limbs, _mask) sur 1 matiere / 1 texture ; le jeu ajoute lui-meme le contour d'encre.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import localkid_lib as L
from localkid_params import *

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
VARIANT = opt('--variant', 'boy')
MASK = opt('--mask', 'worn')
OUT = opt('--out', os.path.join(L.BUILD, f'local-kid-{MASK}.glb'))

INK_SCALE = float(opt('--ink', '1.8'))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LK = {'boy': 'LocalKid', 'girl': 'LocalKid'}


# =============================================================================================== TETE
def head_parts(girl=False):
    parts = []
    C, R = Vector(HEAD_C), HEAD_R
    # crane : ellipsoide pur, visage peint (projection de face) sur la zone avant
    p = L.Part('head', 'head', 'skin', rigid='head')
    L.ellipsoid(p.bm, C, R, segs=20, rings=14)
    L.finish_closed(p.bm)
    def face_zone(f):
        c = f.calc_center_median()
        return c.y < -0.17 and abs(c.x) < 0.455 and 1.28 < c.z < 2.27
    def face_uv(co, f):
        return L.ATL['main'].decal_uv('face', 0.5 + co.x / FACE_W, 0.5 + (co.z - FACE_ZC) / FACE_W)
    p.rule_decal(face_zone, face_uv)
    parts.append(p)
    # nez : un leger renflement de la peau du crane (pas de piece a part : le contour d'encre ne cerne pas un bouton)
    Nz = Vector((0.0, HEAD_C[1] - 0.494, 1.69))
    for v in p.bm.verts:
        dist = (v.co - Nz).length
        if dist < 0.16:
            n = Vector(((v.co.x - C.x) / R[0] ** 2, (v.co.y - C.y) / R[1] ** 2, (v.co.z - C.z) / R[2] ** 2)).normalized()
            v.co += n * 0.05 * math.exp(-(dist / 0.075) ** 2)
    p.bm.normal_update()
    # oreilles
    for sx in (1, -1):
        q = L.Part('ear', 'head', 'skin', rigid='head')
        L.ellipsoid(q.bm, (sx * 0.535, 0.0, 1.75), (0.085, 0.10, 0.125), segs=8, rings=5)
        L.finish_closed(q.bm); parts.append(q)
    # cheveux : calotte dont le bord suit EXACTEMENT la ligne de naissance (grille en azimut / elevation, pas de marches),
    # un peu plus grande que le crane
    HAIRLINE = [(0, 46), (50, 35), (90, 12), (130, -8), (180, -30)] if girl else [(0, 46), (50, 35), (90, 16), (130, 2), (180, -18)]
    def hl(az):
        az = abs(az)
        for (a0, e0), (a1, e1) in zip(HAIRLINE, HAIRLINE[1:]):
            if az <= a1:
                u = (az - a0) / (a1 - a0); u = u * u * (3 - 2 * u); return e0 + (e1 - e0) * u
        return HAIRLINE[-1][1]
    p = L.Part('hair', 'head', 'hair', rigid='head')
    NAZ, NEL = 32, 8
    OFF = 0.05
    def bump(az, el, az0, el0, waz, wel, amp):
        da = (az - az0 + 180) % 360 - 180
        return amp * math.exp(-((da / waz) ** 2 + ((el - el0) / wel) ** 2))
    def hair_h(az, el):
        if girl:
            # cheveux longs ramasses en queue de cheval : meche de devant balayee de l'autre cote, meches laterales plus longues qui encadrent le visage,
            # volume en haut de la nuque (la queue s'y attache)
            return (bump(az, el, 20, 58, 30, 15, 0.10) + bump(az, el, 100, 24, 26, 24, 0.075) + bump(az, el, -100, 24, 26, 24, 0.075)
                    + bump(az, el, 180, 50, 26, 20, 0.06) + bump(az, el, -30, 68, 22, 12, 0.04))
        # coupe courte : une meche de devant balayee vers le cote droit du perso, deux petits volumes au-dessus des oreilles, un epi de couronne
        return (0.005 * math.sin(math.radians(az) * 3) * max(0.0, (el - 40) / 50) + bump(az, el, -22, 58, 30, 15, 0.115) + bump(az, el, 100, 34, 22, 14, 0.06)
                + bump(az, el, -100, 34, 22, 14, 0.06) + bump(az, el, 172, 66, 24, 14, 0.075) + bump(az, el, 28, 68, 22, 12, 0.05))
    rowsv = []
    for j in range(NEL + 1):
        row = []
        for i in range(NAZ):
            az = -180 + 360.0 * i / NAZ
            el = hl(az) + (88.0 - hl(az)) * j / NEL
            row.append(p.bm.verts.new(Vector(head_point(az, el, OFF + hair_h(az, el)))))
        rowsv.append(row)
    pole = p.bm.verts.new(Vector(head_point(0, 90, OFF + hair_h(0, 90))))
    for j in range(NEL):
        for i in range(NAZ):
            i2 = (i + 1) % NAZ
            p.bm.faces.new((rowsv[j][i], rowsv[j][i2], rowsv[j + 1][i2], rowsv[j + 1][i]))
    for i in range(NAZ):
        i2 = (i + 1) % NAZ
        p.bm.faces.new((rowsv[NEL][i], rowsv[NEL][i2], pole))
    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    # bord franc : une lisiere epaisse vers l'interieur (le bord n'est pas un fil de papier)
    edge = [e for e in p.bm.edges if e.is_boundary]
    ext = bmesh.ops.extrude_edge_only(p.bm, edges=edge)
    inner_verts = [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in inner_verts:
        d = (v.co - C); v.co = C + d * ((d.length - 0.045) / d.length)
    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces)
    p.bm.normal_update()
    parts.append(p)
    if girl:
        # queue de cheval : elastique rouge (meme rouge que le sweat) puis une queue epaisse qui part en arriere et retombe dans le dos de la tete
        base = Vector(head_point(180, 38, 0.06))
        q = L.Part('tie', 'head', 'hoodie', rigid='head', shade=False)
        L.ellipsoid(q.bm, base + Vector((0, 0.04, 0.0)), (0.10, 0.07, 0.075), segs=10, rings=5)
        L.finish_closed(q.bm); q.rule_ramp(lambda f: True, 'hoodie', 1.0); parts.append(q)
        q = L.Part('ponytail', 'head', 'hair', rigid='head')
        pts = [(0.00, 0.07, 0.00), (0.00, 0.16, -0.08), (0.01, 0.22, -0.22), (0.02, 0.25, -0.40), (0.00, 0.25, -0.58), (-0.02, 0.23, -0.74)]
        rad = [0.085, 0.105, 0.112, 0.102, 0.085, 0.040]
        st = []
        for (dx, dy, dz), r in zip(pts, rad):
            c = base + Vector((dx, dy, dz))
            st.append(dict(c=c, a=X, b=Y, ra=r, rb=r * 0.9))
        L.loft(q.bm, st, segs=8, cap0=0.02, cap1=0.05)
        L.finish_closed(q.bm); parts.append(q)
    return parts


# =============================================================================================== MASQUE + ELASTIQUE
def mask_parts():
    parts = []
    p = L.Part('mask', 'mask', 'paper', rigid='head', shade=False)
    bm = p.bm
    cols, rows = MASK_COLS, MASK_ROWS
    S = [-1 + 2 * i / cols for i in range(cols + 1)]
    T = [j / rows for j in range(rows + 1)]
    e = EYEHOLE
    def hole_r(s, t):
        return min(math.hypot((s - sg * e['s']) / e['rs'], (t - e['t']) / e['rt']) for sg in (-1, 1))
    def snap(s, t):
        # les sommets voisins d'un trou d'oeil sont ramenes sur l'ellipse : un trou rond, pas en escalier
        for sg in (-1, 1):
            ds, dt = (s - sg * e['s']) / e['rs'], (t - e['t']) / e['rt']
            r = math.hypot(ds, dt)
            if r < 1.45 and r > 1e-6:
                return sg * e['s'] + ds / r * e['rs'], e['t'] + dt / r * e['rt']
        return s, t
    def near_hole(i, j):
        for di in (-1, 0):
            for dj in (-1, 0):
                ci, cj = i + di, j + dj
                if 0 <= ci < cols and 0 <= cj < rows and in_hole((S[ci] + S[ci + 1]) / 2, (T[cj] + T[cj + 1]) / 2):
                    return True
        return False
    def in_hole(s, t):
        for sg in (-1, 1):
            if ((s - sg * e['s']) / e['rs']) ** 2 + ((t - e['t']) / e['rt']) ** 2 < 1.0:
                return True
        return False
    def vpos(i, j, off):
        s, t = S[i], T[j]
        if near_hole(i, j):
            s, t = snap(s, t)
        return Vector(mask_point(s, t, off))
    outer = [[bm.verts.new(vpos(i, j, MASK_OFF_OUT)) for i in range(cols + 1)] for j in range(rows + 1)]
    inner = [[bm.verts.new(vpos(i, j, MASK_OFF_IN)) for i in range(cols + 1)] for j in range(rows + 1)]
    st = {}
    cell = {}
    for j in range(rows):
        for i in range(cols):
            sc, tc = (S[i] + S[i + 1]) / 2, (T[j] + T[j + 1]) / 2
            if in_hole(sc, tc):
                continue
            cell[(i, j)] = (sc, tc)
    faces_o, faces_i, faces_r = [], [], []
    for (i, j), (sc, tc) in cell.items():
        fo = bm.faces.new((outer[j][i], outer[j][i + 1], outer[j + 1][i + 1], outer[j + 1][i]))
        fi = bm.faces.new((inner[j][i], inner[j + 1][i], inner[j + 1][i + 1], inner[j][i + 1]))
        st[fo] = ('o', sc, tc); st[fi] = ('i', sc, tc)
        # murs : le long de tout bord de patch ou de trou
        for (di, dj, a, b, na, nb) in ((0, -1, (i, j), (i + 1, j), 0, 0), (1, 0, (i + 1, j), (i + 1, j + 1), 0, 0), (0, 1, (i + 1, j + 1), (i, j + 1), 0, 0), (-1, 0, (i, j + 1), (i, j), 0, 0)):
            if (i + di, j + dj) not in cell:
                w = bm.faces.new((outer[a[1]][a[0]], inner[a[1]][a[0]], inner[b[1]][b[0]], outer[b[1]][b[0]]))
                st[w] = ('r', sc, tc)
    L.finish_closed(bm)
    def uvmask(co, f):
        # le patch (s, t) est recalcule depuis la position : angle d'azimut / elevation autour du centre de la tete
        d = co - Vector(HEAD_C)
        el = math.degrees(math.atan2(d.z / HEAD_R[2], math.hypot(d.x / HEAD_R[0], d.y / HEAD_R[1])))
        az = math.degrees(math.atan2(d.x / HEAD_R[0], -d.y / HEAD_R[1]))
        t = (el - MASK_EL0) / (MASK_EL1 - MASK_EL0)
        w = mask_az(max(0.0, min(1.0, t)))
        s = max(-1.0, min(1.0, az / w))
        return L.ATL['mask'].decal_uv('mask', (s + 1) / 2, max(0.0, min(1.0, t)))
    # face exterieure : decalque ; murs et face interieure : papier ombre (a plat)
    def ring_outer(f):
        d = f.calc_center_median() - Vector(HEAD_C)
        k = math.sqrt((d.x / HEAD_R[0]) ** 2 + (d.y / HEAD_R[1]) ** 2 + (d.z / HEAD_R[2]) ** 2)
        return k > 1.0 + (MASK_OFF_OUT + MASK_OFF_IN) / 2 / HEAD_R[0] * 0.98
    def is_outer(f):
        d = f.calc_center_median() - Vector(HEAD_C)
        return f.normal.dot(d.normalized()) > 0.6 and ring_outer(f)
    p.rule_decal(is_outer, uvmask)
    p.rule_ramp(lambda f: f.normal.dot((f.calc_center_median() - Vector(HEAD_C)).normalized()) < -0.6, 'paper', 1.0)
    p.rule_ramp(lambda f: True, 'paper', 0.0)
    parts.append(p)
    # elastique : bande de latitude constante, qui part de dessous les bords du masque et passe derriere la tete
    q = L.Part('band', 'mask', 'band', rigid='head', shade=False)
    el_b, a0, a1, n_az, ring_n = 9.0, 50.0, 310.0, 22, 6
    secs = []
    for k in range(n_az + 1):
        az = a0 + (a1 - a0) * k / n_az
        c = Vector(head_point(az, el_b, 0.055))
        nrm = (c - Vector(HEAD_C)); nrm.z = 0; nrm.normalize()
        sec = []
        for m in range(ring_n):
            th = 2 * math.pi * m / ring_n
            sec.append(q.bm.verts.new(c + nrm * (0.02 * math.cos(th)) + Z * (0.045 * math.sin(th))))
        secs.append(sec)
    for k in range(n_az):
        for m in range(ring_n):
            m2 = (m + 1) % ring_n
            q.bm.faces.new((secs[k][m], secs[k + 1][m], secs[k + 1][m2], secs[k][m2]))
    q.bm.faces.new(secs[0][::-1]); q.bm.faces.new(secs[-1])
    L.finish_closed(q.bm)
    q.rule_ramp(lambda f: True, 'band', None)
    parts.append(q)
    if MASK == 'up':
        rot = Matrix.Rotation(math.radians(-34), 4, 'X')
        T0 = Matrix.Translation(Vector(HEAD_C))
        for pt in parts:
            pt.xform = T0 @ rot @ T0.inverted()
    return parts


# =============================================================================================== SWEAT
def hoodie_parts(girl=False):
    parts = []
    # torse : superellipses empilees ; bande de bas cotelee (un peu plus large), epaules, col
    stt = []
    # stations calees sur les decalques : poche entre 0,46 et 0,64, etoile entre 0,64 et 1,06
    prof_torso = prof = [(0.34, 0.425, 0.385, 2.5), (0.38, 0.455, 0.415, 2.5), (0.46, 0.440, 0.398, 2.5), (0.64, 0.442, 0.40, 2.4),
            (0.85, 0.452, 0.405, 2.4), (0.95, 0.460, 0.404, 2.4), (1.06, 0.468, 0.402, 2.4), (1.20, 0.448, 0.37, 2.4), (1.30, 0.34, 0.30, 2.2)]
    for z, rx, ry, n in prof:
        stt.append(dict(c=(0, 0.01, z), a=X, b=Y, ra=rx, rb=ry, n=n))
    p = L.Part('torso', 'hoodie', 'hoodie')
    p.wfn = L.torso_weights
    L.loft(p.bm, stt, segs=20, cap0=0.0, cap1=0.05)
    L.finish_closed(p.bm)
    # decalques peints sur le torse : etoile devant, poche devant, grande etoile derriere (le signe qui se lit de DOS)
    S, SZ = 0.42, 0.85
    def star_zone(f):
        c = f.calc_center_median()
        return abs(c.x) < S / 2 + 0.02 and c.y < -0.10 and SZ - S / 2 - 0.02 < c.z < SZ + S / 2 + 0.02 and f.normal.y < -0.25
    p.rule_decal(star_zone, lambda co, f: L.ATL['main'].decal_uv('star', 0.5 + co.x / S, 0.5 + (co.z - SZ) / S))
    PW, PH, PZ = 0.54, 0.225, 0.55
    p.rule_decal(lambda f: abs(f.calc_center_median().x) < PW / 2 + 0.02 and f.calc_center_median().y < -0.10 and 0.44 < f.calc_center_median().z < 0.64 and f.normal.y < -0.25,
                 lambda co, f: L.ATL['main'].decal_uv('pocket', 0.5 + co.x / PW, 0.5 + (co.z - PZ) / PH))
    BS, BZ = 0.62, 0.72
    p.rule_decal(lambda f: abs(f.calc_center_median().x) < BS / 2 + 0.02 and f.calc_center_median().y > 0.10 and BZ - BS / 2 - 0.02 < f.calc_center_median().z < BZ + BS / 2 + 0.02 and f.normal.y > 0.25,
                 lambda co, f: L.ATL['main'].decal_uv('star', 0.5 - co.x / BS, 0.5 + (co.z - BZ) / BS))
    parts.append(p)
    # capuche retombee en bourrelet autour de la nuque, dans le dos ; la doublure se voit par le dessus
    p = L.Part('hood', 'hoodie', 'hoodie', rigid='chest')
    L.ellipsoid(p.bm, (0, 0.30, 1.28), (0.36, 0.20, 0.10) if girl else (0.40, 0.22, 0.115), segs=14, rings=6)    # fille : capuche un peu plus petite et plus haute
    L.finish_closed(p.bm)
    p.rule_ramp(lambda f: f.normal.z > 0.45, 'lining', 1.0)
    parts.append(p)
    # cordons et embouts : suivent la surface du torse (sinon ils s'enfoncent dans le sweat)
    def torso_y(x, z):
        zs = [q[0] for q in prof_torso]
        for (z0, rx0, ry0, n0), (z1, rx1, ry1, n1) in zip(prof_torso, prof_torso[1:]):
            if z <= z1:
                u = (z - z0) / (z1 - z0); rx = rx0 + (rx1 - rx0) * u; ry = ry0 + (ry1 - ry0) * u; n = n0 + (n1 - n0) * u
                k = max(0.0, 1.0 - (abs(x) / rx) ** n) ** (1.0 / n)
                return 0.01 - ry * k
        return -0.3
    for sx in (-1, 1):
        p = L.Part('cord', 'hoodie', 'paper', shade=False)
        p.wfn = L.torso_weights
        zs = [1.27, 1.20, 1.14]
        xs = [0.115, 0.125, 0.13]
        st2 = [dict(c=(sx * x, torso_y(x, z) - 0.028, z), a=X, b=Y, ra=0.036, rb=0.036) for x, z in zip(xs, zs)]
        L.loft(p.bm, st2, segs=6, cap0=0.02, cap1=0.045)
        L.finish_closed(p.bm); p.rule_ramp(lambda f: True, 'paper', 1.0); parts.append(p)
    # manches : tubes un peu plus gros que le bras du Knight, poignet cotele
    for sx in (1, -1):
        p = L.Part('sleeve', 'hoodie', 'hoodie')
        prof = [(0.20, 0.190), (0.38, 0.175), (0.46, 0.168), (0.54, 0.162), (0.62, 0.159), (0.69, 0.158), (0.715, 0.166), (0.83, 0.155)]
        p.wfn = L.arm_weights(sx)
        st3 = [dict(c=(sx * x, 0.0, 1.107), a=Y, b=Z, ra=r, rb=r, n=2.0) for x, r in prof]
        L.loft(p.bm, st3, segs=12, cap0=0.0, cap1=0.0)
        L.finish_closed(p.bm); parts.append(p)
    return parts


# =============================================================================================== JAMBES, PIEDS, MAINS
def limb_parts():
    parts = []
    p = L.Part('hips', 'limbs', 'denim', rigid='hips')
    L.ellipsoid(p.bm, (0, 0.0, 0.46), (0.31, 0.28, 0.17), segs=10, rings=5)
    L.finish_closed(p.bm); parts.append(p)
    for sx in (1, -1):
        # jambe de jean
        p = L.Part('leg', 'limbs', 'denim')
        p.wfn = L.leg_weights(sx)
        prof = [(0.60, 0.190), (0.48, 0.182), (0.40, 0.176), (0.34, 0.172), (0.29, 0.169), (0.24, 0.170), (0.20, 0.188), (0.165, 0.198)]
        st = [dict(c=(sx * 0.171, 0.0, z), a=X, b=Y, ra=r, rb=r) for z, r in prof]
        L.loft(p.bm, st, segs=12, cap0=0.0, cap1=0.0)
        L.finish_closed(p.bm); parts.append(p)
        # basket : de la pointe au talon, rubans rouges sur le bout, semelle sombre
        p = L.Part('shoe', 'limbs', 'sneaker', rigid='foot.l' if sx > 0 else 'foot.r')
        prof = [(0.19, 0.115, 0.125, 0.115), (0.10, 0.120, 0.140, 0.120), (-0.05, 0.115, 0.145, 0.115), (-0.20, 0.092, 0.140, 0.092), (-0.26, 0.080, 0.130, 0.080), (-0.31, 0.070, 0.115, 0.070)]
        st = [dict(c=(sx * 0.171, y, zc), a=X, b=Z, ra=rx, rb=rz, n=2.4) for y, zc, rx, rz in prof]
        L.loft(p.bm, st, segs=12, cap0=0.05, cap1=0.06)
        L.finish_closed(p.bm)
        p.rule_ramp(lambda f: f.calc_center_median().z < 0.034, 'sole', 1.0)
        p.rule_ramp(lambda f: f.calc_center_median().y < -0.23 and f.calc_center_median().z > 0.034, 'hoodie', 1.0)
        parts.append(p)
        # tige de la basket (cheville)
        p = L.Part('shoecollar', 'limbs', 'sneaker', rigid='foot.l' if sx > 0 else 'foot.r')
        L.ellipsoid(p.bm, (sx * 0.171, 0.045, 0.215), (0.150, 0.155, 0.095), segs=10, rings=5)
        L.finish_closed(p.bm); parts.append(p)
        # poing : peau au bout (articulations), gant sans doigts sur le dos de la main cote poignet, 3 doigts replies et un pouce
        hb = 'hand.l' if sx > 0 else 'hand.r'
        p = L.Part('fist', 'limbs', 'glove', rigid=hb)
        L.ellipsoid(p.bm, (sx * 0.945, 0.0, 1.107), (0.125, 0.12, 0.115), segs=10, rings=6)
        L.finish_closed(p.bm)
        p.rule_ramp(lambda f, sx=sx: sx * f.normal.x > 0.30, 'skin', 1.0)
        parts.append(p)
        for dz in (-0.062, 0.0, 0.062):
            p = L.Part('finger', 'limbs', 'skin', rigid=hb)
            L.ellipsoid(p.bm, (sx * 1.04, -0.015, 1.107 + dz), (0.055, 0.05, 0.036), segs=6, rings=4)
            L.finish_closed(p.bm); parts.append(p)
        p = L.Part('thumb', 'limbs', 'skin', rigid=hb)
        L.ellipsoid(p.bm, (sx * 0.95, -0.122, 1.14), (0.058, 0.07, 0.048), segs=6, rings=4)
        L.finish_closed(p.bm); parts.append(p)
    return parts


VARIANTS = {
    # Un seul corps, un seul squelette, memes poids, meme sweat, meme masque, memes textures : la fille ne change que la coiffure (cheveux longs en queue de cheval)
    # et la coupe de la capuche (un peu plus petite et plus haute). Tenues, animations et textures restent donc partagees.
    'boy': dict(head=head_parts, hoodie=hoodie_parts, limbs=limb_parts),
    'girl': dict(head=lambda: head_parts(True), hoodie=lambda: hoodie_parts(True), limbs=limb_parts),
}


# =============================================================================================== ASSEMBLAGE
def main():
    if VARIANT not in VARIANTS:
        raise SystemExit(f'variante inconnue : {VARIANT!r}')
    v = VARIANTS[VARIANT]
    arm, ref = L.load_rig()
    arm['inkScale'] = INK_SCALE    # extras du noeud Rig : epaisseur du contour d'encre du moteur x INK_SCALE pour ce modele (voir loader.ts / toon.ts)
    arm['teamGlow'] = 0.0      # extras du noeud Rig : le moteur coupe la lueur d'equipe pour ce modele (voir loader.ts)
    arm['hero'] = 'The Local Kid ' + VARIANT + ' mask-' + MASK
    base_actions = {a.name for a in bpy.data.actions}
    mats = {t: L.make_material(os.path.join(L.BUILD, f'tex_{t}.png'), t) for t in TEXTURES}
    all_parts = v['head']() + mask_parts() + v['hoodie']() + v['limbs']()
    groups = {}
    for pt in all_parts:
        # controle : part des faces tournees vers l'interieur (normale . direction du centre de la tete < 0 pour les pieces de tete)
        if pt.group in ('head', 'mask') and os.environ.get('LK_DEBUG'):
            pt.bm.normal_update()
            bad = sum(1 for f in pt.bm.faces if f.normal.dot(f.calc_center_median() - Vector(HEAD_C)) < 0)
            print('[normales]', pt.name, len(pt.bm.faces), 'faces dont', bad, 'vers l interieur')
        groups.setdefault(pt.group, []).append(pt.to_object())
    objs = []
    for g, lst in groups.items():
        o = L.join_objects(lst, 'LocalKid_' + g)
        o.data.materials.clear(); o.data.materials.append(mats[GROUP_TEX[g]])
        objs.append(o)
    for o in objs:
        L.transfer_weights(o, ref, arm)
    bpy.data.objects.remove(ref, do_unlink=True)
    tris = L.tri_count(objs)
    print('[build] triangles', tris, {o.name: len(o.data.polygons) for o in objs})
    L.export_glb(OUT, objs, arm, base_actions)
    print('[build] glb ->', OUT)
    sys.stdout.flush()
    os._exit(0)


main()
