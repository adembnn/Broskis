"""Bibliotheque Blender de The Local Kid : primitives bmesh, UV par rampe de tons / decalques, squelette KayKit Rig_Medium,
transfert de poids, export glb. Aucune valeur de design ici (elles sont dans localkid_params.py et build_localkid.py).

Convention : Z haut, le perso regarde -Y, sa gauche = +X, pieds a z = 0, pose de repos en T (celle du Knight, jamais modifiee).
"""
import bpy, bmesh, math, os, sys, json, subprocess
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CACHE = os.path.join(HERE, '_cache')
BUILD = os.path.join(HERE, '_build')
sys.path.insert(0, HERE)
from localkid_params import *

# ------------------------------------------------------------------ squelette
def decompress(name):
    """Les GLB du jeu sont compresses meshopt (illisibles par Blender) : on les decompresse une fois (npx gltf-transform)."""
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, name + '.glb')
    if not os.path.exists(dst):
        src = os.path.join(REPO, 'public', 'assets', 'characters', name + '.glb')
        subprocess.run(f'npx -y @gltf-transform/cli@4 copy "{src}" "{dst}"', shell=True, check=True)
    return dst


def load_rig():
    """Scene vide + armature Rig_Medium du Knight + ses 13 clips. Renvoie (armature, mesh de reference des poids).
    Le mesh de reference est le corps du Knight (sans armes, bouclier, casque, cape) : il sert uniquement au transfert de poids."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30          # cadence des clips KayKit : durees identiques au Knight (a 24 i/s les clips tombaient sur des images fractionnaires)
    bpy.ops.import_scene.gltf(filepath=decompress('knight'))
    arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
    arm.name = 'Rig'
    keep = ['Knight_Body', 'Knight_ArmLeft', 'Knight_ArmRight', 'Knight_Head', 'Knight_LegLeft', 'Knight_LegRight']
    refs = [bpy.data.objects[n] for n in keep]
    for o in list(bpy.context.scene.objects):
        if o.type != 'ARMATURE' and o not in refs:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in refs:
        o.select_set(True)
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.objects.active = refs[0]
    bpy.ops.object.join()
    ref = bpy.context.active_object
    ref.name = '_KnightRef'
    for a in bpy.data.actions:
        a.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = None
    return arm, ref


# ------------------------------------------------------------------ primitives (bmesh, coordonnees monde)
def _sgnpow(x, e):
    return math.copysign(abs(x) ** e, x)


def ellipsoid(bm, c, r, segs=16, rings=10, rot=None, n=2.0):
    """Ellipsoide (poles le long de z local). rot : Matrix 3x3 appliquee autour du centre. n > 2 : section horizontale carree arrondie."""
    c = Vector(c)
    R = rot if rot is not None else Matrix.Identity(3)
    top = bm.verts.new(c + R @ Vector((0, 0, r[2])))
    bot = bm.verts.new(c + R @ Vector((0, 0, -r[2])))
    rows = []
    for i in range(1, rings):
        phi = math.pi * i / rings
        row = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            x = r[0] * _sgnpow(math.cos(th), 2.0 / n) * math.sin(phi)
            y = r[1] * _sgnpow(math.sin(th), 2.0 / n) * math.sin(phi)
            z = r[2] * math.cos(phi)
            row.append(bm.verts.new(c + R @ Vector((x, y, z))))
        rows.append(row)
    for k in range(segs):
        k2 = (k + 1) % segs
        bm.faces.new((top, rows[0][k], rows[0][k2]))
        bm.faces.new((bot, rows[-1][k2], rows[-1][k]))
        for i in range(len(rows) - 1):
            bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][k2], rows[i][k2]))
    return rows


def loft(bm, stations, segs=16, cap0=0.0, cap1=0.0):
    """Surface balayee : chaque station = dict(c=centre, a=axe 1, b=axe 2 (unitaires), ra, rb, n=exposant superellipse).
    cap0/cap1 : longueur de l'arrondi aux deux bouts (0 = bout plat)."""
    rings = []
    for st in stations:
        c, a, b = Vector(st['c']), Vector(st['a']), Vector(st['b'])
        ra, rb, n = st['ra'], st['rb'], st.get('n', 2.0)
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            x = ra * _sgnpow(math.cos(th), 2.0 / n)
            y = rb * _sgnpow(math.sin(th), 2.0 / n)
            ring.append(bm.verts.new(c + a * x + b * y))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    for ring, st, other, ln in ((rings[0], stations[0], stations[1], cap0), (rings[-1], stations[-1], stations[-2], cap1)):
        d = (Vector(st['c']) - Vector(other['c'])).normalized()
        tip = bm.verts.new(Vector(st['c']) + d * ln)
        first = ring is rings[0]
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((tip, ring[k], ring[k2]) if first else (tip, ring[k2], ring[k]))
    return rings


def finish_closed(bm):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()


# ------------------------------------------------------------------ UV : rampes de tons et decalques
class Atlas:
    def __init__(self, tex):
        self.L = TEXTURES[tex]

    def ramp_uv(self, name, k):
        """k dans [0, 2] : 0 = ombre, 1 = base, 2 = lumiere (centres des trois tons)."""
        x, y, w, h = self.L['ramp_' + name]
        return ((x + SW * 0.5 + SW * k) / TEX_SIZE, 1.0 - (y + h * 0.5) / TEX_SIZE)

    def decal_uv(self, name, fx, fy):
        """fx, fy dans [0, 1] (fy vers le haut) -> UV dans la case du decalque."""
        x, y, w, h = self.L[name]
        fx = min(max(fx, 0.012), 0.988); fy = min(max(fy, 0.012), 0.988)     # jamais hors de la case : pas de fuite vers la case voisine
        return ((x + fx * w) / TEX_SIZE, 1.0 - (y + (1.0 - fy) * h) / TEX_SIZE)


ATL = {t: Atlas(t) for t in TEXTURES}
LIGHT = Vector((0.0, -0.25, 1.0)).normalized()     # lumiere peinte : du dessus (invariante par rotation du perso autour de la verticale)
T_S, T_L = -0.60, 0.95                              # intervalle des tons ; frontieres a 25 % et 75 % : t = -0,21 et 0,56 (une normale horizontale reste franchement en ton de base)


def tone_k(t):
    return max(0.0, min(1.0, (t - T_S) / (T_L - T_S))) * 2.0


class Part:
    """Un morceau de geometrie : son bmesh, sa rampe par defaut, ses regles de UV (decalques, rampes par zone), son os rigide eventuel."""

    def __init__(self, name, group, ramp, rigid=None, shade=True):
        self.name, self.group, self.ramp, self.rigid, self.shade = name, group, ramp, rigid, shade
        self.bm = bmesh.new()
        self.wfn = None          # fonction (co) -> {os: poids} : poids analytiques le long d'une chaine (bras, jambe), sans transfert
        self.xform = None        # Matrix 4x4 appliquee APRES le calcul des UV (ex. masque releve)
        self.rules = []          # (predicat(face)->bool, ('ramp', nom, k_fixe|None) | ('decal', fonction(co, face)->(u, v)))

    def rule_ramp(self, pred, ramp, k=None):
        self.rules.append((pred, ('ramp', ramp, k)))

    def rule_decal(self, pred, fn):
        self.rules.append((pred, ('decal', fn)))

    def to_object(self):
        bm = self.bm
        bm.normal_update()
        uvl = bm.loops.layers.uv.verify()
        for f in bm.faces:
            f.smooth = True
            kind, rule = None, None
            for pred, r in self.rules:
                if pred(f):
                    kind, rule = r[0], r
                    break
            for lp in f.loops:
                if kind == 'decal':
                    lp[uvl].uv = rule[1](lp.vert.co, f)
                else:
                    ramp = rule[1] if kind == 'ramp' else self.ramp
                    k = rule[2] if (kind == 'ramp' and rule[2] is not None) else (tone_k(lp.vert.normal.dot(LIGHT)) if self.shade else 1.0)
                    lp[uvl].uv = ATL[GROUP_TEX[self.group]].ramp_uv(ramp, k)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if self.xform is not None:
            me.transform(self.xform)
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(obj)
        if self.rigid:
            vg = obj.vertex_groups.new(name=self.rigid)
            vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
        elif self.wfn:
            vgs = {}
            for v in me.vertices:
                for b, w in self.wfn(v.co).items():
                    if w > 1e-4:
                        if b not in vgs:
                            vgs[b] = obj.vertex_groups.new(name=b)
                        vgs[b].add([v.index], float(w), 'REPLACE')
        obj['group'] = self.group
        return obj


def ramp(x, a, b):
    """0 en a, 1 en b (a < b ou a > b), marche douce."""
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def arm_weights(side):
    """Manche : poids le long du bras (x). Epaule = poitrine -> bras, coude = bras -> avant-bras, poignet = avant-bras -> poignet."""
    s = '.l' if side > 0 else '.r'
    def fn(co):
        ax = abs(co.x)
        up = ramp(ax, 0.08, 0.42); elb = ramp(ax, 0.28, 0.64); wr = ramp(ax, 0.64, 0.80)
        return {'chest': 1 - up, 'upperarm' + s: up * (1 - elb), 'lowerarm' + s: elb * (1 - wr), 'wrist' + s: wr}
    return fn


def leg_weights(side):
    """Jambe de jean : poids le long de la jambe (z). Hanche, genou (fenetre 0,23-0,36) ; le revers du jean (z < 0,23) suit le tibia :
    pas de fenetre de cheville (un tube large qui tourne sur la cheville s'etire), la basket (rigide sur le pied) passe sous le revers."""
    s = '.l' if side > 0 else '.r'
    def fn(co):
        z = co.z
        hip = ramp(z, 0.34, 0.70); knee = ramp(z, 0.12, 0.46)
        return {'hips': hip, 'upperleg' + s: (1 - hip) * knee, 'lowerleg' + s: (1 - knee)}
    return fn


def torso_weights(co):
    """Torse du sweat : hanches -> colonne -> poitrine par la hauteur (le transfert depuis le Knight etirait le haut de la poitrine)."""
    z = co.z
    hip = 1 - ramp(z, 0.40, 0.70); chest = ramp(z, 0.76, 1.12)
    return {'hips': hip, 'spine': (1 - hip) * (1 - chest), 'chest': (1 - hip) * chest}




def centroid(f):
    return f.calc_center_median()


def join_objects(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    return o


# ------------------------------------------------------------------ poids
DEFORM_SKIP = ('IK', 'control', 'kneeIK', 'heelIK', 'elbowIK', 'handIK', 'root')


def transfer_weights(obj, ref, arm, smooth_passes=3, max_influence=4):
    """Les sommets sans groupe (non rigides) prennent les poids du Knight au point le plus proche (face la plus proche, interpolee),
    puis lissage topologique, 4 influences max, normalisation. Les sommets rigides gardent leur os a 100 %."""
    bones = [b.name for b in arm.data.bones]
    bi = {b: i for i, b in enumerate(bones)}
    me = obj.data
    n = len(me.vertices)
    W = np.zeros((n, len(bones)), np.float32)
    rigid = np.zeros(n, bool)
    gname = {g.index: g.name for g in obj.vertex_groups}
    for v in me.vertices:
        for g in v.groups:
            if gname[g.group] in bi and g.weight > 0:
                W[v.index, bi[gname[g.group]]] = g.weight
                rigid[v.index] = True
    # reference triangulee + BVH
    bmr = bmesh.new()
    bmr.from_mesh(ref.data)
    dl = bmr.verts.layers.deform.verify()
    bmesh.ops.triangulate(bmr, faces=bmr.faces)
    bmr.faces.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bmr)
    rg = {g.index: g.name for g in ref.vertex_groups}

    def vw(v):
        out = np.zeros(len(bones), np.float32)
        for gi, w in v[dl].items():
            nm = rg[gi]
            if nm in bi:
                out[bi[nm]] = w
        return out

    for v in me.vertices:
        if rigid[v.index]:
            continue
        co = v.co.copy()
        loc, nor, idx, dist = bvh.find_nearest(co)
        f = bmr.faces[idx]
        a, b, c = [vv.co for vv in f.verts]
        v0, v1, v2 = b - a, c - a, loc - a
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01 or 1e-12
        wb = (d11 * d20 - d01 * d21) / den
        wc = (d00 * d21 - d01 * d20) / den
        wa = 1 - wb - wc
        ws = [max(0.0, wa), max(0.0, wb), max(0.0, wc)]
        s = sum(ws) or 1.0
        W[v.index] = sum(w / s * vw(vv) for w, vv in zip(ws, f.verts))
    bmr.free()
    # les os de controle / IK ne deforment rien : leur part revient aux hanches
    for b in bones:
        if b.startswith(DEFORM_SKIP[:-1]) or b.startswith('control') or b == 'root':
            W[:, bi['hips']] += W[:, bi[b]]
            W[:, bi[b]] = 0
    # lissage topologique (hors sommets rigides)
    adj = [[] for _ in range(n)]
    for e in me.edges:
        a, b = e.vertices
        adj[a].append(b)
        adj[b].append(a)
    for _ in range(smooth_passes):
        W2 = W.copy()
        for i in range(n):
            if not rigid[i] and adj[i]:
                W2[i] = W[i] * 0.5 + W[adj[i]].mean(axis=0) * 0.5
        W = W2
    top = np.argsort(-W, axis=1)[:, max_influence:]
    np.put_along_axis(W, top, 0.0, axis=1)
    s = W.sum(axis=1, keepdims=True)
    s[s == 0] = 1.0
    W /= s
    obj.vertex_groups.clear()
    groups = {b: obj.vertex_groups.new(name=b) for b in bones}
    for i in range(n):
        for j in np.nonzero(W[i] > 1e-4)[0]:
            groups[bones[j]].add([i], float(W[i, j]), 'REPLACE')
    obj.parent = arm
    obj.matrix_parent_inverse = Matrix.Identity(4)
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    return W


# ------------------------------------------------------------------ matiere (une seule : l'atlas)
def make_material(png_path, name):
    img = bpy.data.images.load(png_path)
    img.colorspace_settings.name = 'sRGB'
    img.pack()
    m = bpy.data.materials.new('LocalKid_' + name)
    m.use_nodes = True
    nt = m.node_tree
    for nd_ in list(nt.nodes):
        nt.nodes.remove(nd_)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img
    tx.interpolation = 'Linear'
    bs.inputs['Roughness'].default_value = 0.85
    for nm in ('Specular IOR Level', 'Specular'):
        if nm in bs.inputs:
            bs.inputs[nm].default_value = 0.5
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    return m


def tri_count(objs):
    t = 0
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        t += len(me.loop_triangles)
    return t


def export_glb(path, objs, arm, keep_actions):
    for a in list(bpy.data.actions):
        if a.name not in keep_actions:
            bpy.data.actions.remove(a)
    for o in list(bpy.context.scene.objects):
        if o is not arm and o not in objs:
            bpy.data.objects.remove(o, do_unlink=True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', export_apply=False, export_animations=True,
        export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_def_bones=False,
        export_extras=True, export_image_format='AUTO',
    )
