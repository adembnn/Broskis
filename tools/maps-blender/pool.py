"""Piscine municipale videe (chapitre 2, ticket #13) : scene Blender deterministe + rendus fixes.
Lancer :  blender -b --factory-startup --python pool_tex.py   (textures, une fois)
          blender -b --factory-startup --python pool.py -- [passe] [--fast]
Repere du plan (R-H) : X est, y haut, z nord ; Blender = (x, -z, y). Gradins au nord = y Blender negatif.
Convention du jeu : objets static_ / phys_ / break_ / move_ ; proprietes mass et collider.
Aucun effet reserve a Blender : materiaux = image (terrain / props / decals) ou couleur unie ; contour = coque inversee ;
eclairage = lumieres ordinaires ; pas de volumetrie, de particules ni de shader procedural.
Ne touche aucun fichier de src/ ni de public/.
"""
import bpy, bmesh, math, os, sys, json, random, importlib
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import pool_lib; importlib.reload(pool_lib)
from pool_lib import *
import pool_props; importlib.reload(pool_props)
V = lambda x, y, z: Vector((x, y, z))

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PASS = next((a for a in argv if a.isdigit()), '1')
PFX = 'p%s_' % PASS if PASS != '5' else ''
FAST = '--fast' in argv
FLOOD = float(next((a.split('=')[1] for a in argv if a.startswith('flood=')), 14000))
WARMFILL = float(next((a.split('=')[1] for a in argv if a.startswith('fill=')), 600))
EXPO = float(next((a.split('=')[1] for a in argv if a.startswith('expo=')), -0.2))
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'piscine'); os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ scene vide
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for coll_ in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for d in list(coll_): coll_.remove(d)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    MATS.clear()

# ------------------------------------------------------------------ profil du bassin
BX0, BX1, BZ = -12.5, 12.5, 7.5          # bassin x -12.5..12.5, z +-7.5
def floor_y(x):
    if x <= -5: return -0.6
    if x < 3: return -0.6 - 0.6 * (x + 5) / 8
    return -1.2

def steps(a, b, h):
    n = max(1, int(math.ceil((b - a) / h - 1e-6))); k = (b - a) / n
    return [a + k * i for i in range(n)] + [b]

def pick(table):
    r = RNG.random(); s = 0
    for k, w in table:
        s += w
        if r <= s: return k
    return table[-1][0]
TILE_W = [('tile_a', .60), ('tile_b', .22), ('tile_d', .14), ('tile_c', .04)]
BEACH_W = [('concrete_a', .5), ('concrete_b', .38), ('concrete_c', .12)]

def tq(acc, pts, table, ul=1.0, vl=1.0):
    acc.tilequad(pts, pick(table) if isinstance(table, list) else table, ul, vl, RNG.randint(0, 3), RNG.random() < .5)

def build_terrain():
    A = Acc()
    # --- sol du bassin (3 niveaux), carreaux de 1 m, coupes en x et z
    xs = steps(-12.5, -5, 1.0) + steps(-5, 3, 1.0)[1:] + steps(3, 12.5, 1.0)[1:]
    ys = steps(-BZ, BZ, 1.0)
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            z0, z1 = floor_y(x0), floor_y(x1)
            tq(A, [Vector((x0, y0, z0)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z0))], TILE_W, x1 - x0, y1 - y0)
    # --- murs du bassin : bande marine au ras de l'eau, puis carrelage
    def wall(p, q, zb_p, zb_q, face):
        """p,q : (x,y) debut/fin ; zb = fond a chaque bout ; face = 'N' (regarde +y), 'S', 'W', 'E'."""
        L = (Vector((q[0], q[1], 0)) - Vector((p[0], p[1], 0))).length
        for (zt0, zt1, surf, vl) in ((0.0, -0.25, 'navy', 0.25), (-0.25, None, TILE_W, None)):
            def z_at(zb, zt): return zt if zt is not None else zb
            ta0, ta1 = zt0, zt0
            if zt1 is None: bb_p, bb_q = zb_p, zb_q
            else: bb_p = bb_q = zt1
            if zt1 is None and min(bb_p, bb_q) > -0.25: continue
            top = -0.25 if zt1 is None else 0.0
            P0 = Vector((p[0], p[1], top)); P1 = Vector((q[0], q[1], top))
            B0 = Vector((p[0], p[1], bb_p)); B1 = Vector((q[0], q[1], bb_q))
            # ordre bl, br, tr, tl vu de l'interieur du bassin
            if face in ('N', 'W'): pts = [B1 if face == 'N' else B0, B0 if face == 'N' else B1, P0 if face == 'N' else P1, P1 if face == 'N' else P0]
            else: pts = [B0 if face == 'S' else B1, B1 if face == 'S' else B0, P1 if face == 'S' else P0, P0 if face == 'S' else P1]
            vh = max(0.1, top - (bb_p + bb_q) / 2)
            if zt1 is None: A.tilequad(pts, pick(TILE_W), min(1.0, L), min(1.0, vh), RNG.randint(0, 1) * 2, RNG.random() < .5)
            else: A.tilequad(pts, surf, min(1.0, L), vl)
    for i in range(len(xs) - 1):                 # murs nord (y=-7.5) et sud (y=+7.5)
        x0, x1 = xs[i], xs[i + 1]
        wall((x0, -BZ), (x1, -BZ), floor_y(x0), floor_y(x1), 'N')
        wall((x0, BZ), (x1, BZ), floor_y(x0), floor_y(x1), 'S')
    for j in range(len(ys) - 1):                 # murs ouest et est
        y0, y1 = ys[j], ys[j + 1]
        wall((BX0, y0), (BX0, y1), -0.6, -0.6, 'W')
        wall((BX1, y0), (BX1, y1), -1.2, -1.2, 'E')
    # --- marches (6 m de large, contre le mur ouest) : 2 marches, nez marine
    for (xa, xb, top) in ((BX0, BX0 + 0.55, -0.2), (BX0 + 0.55, BX0 + 1.1, -0.4)):
        for j in range(-3, 3):
            tq(A, [Vector((xa, j, top)), Vector((xb, j, top)), Vector((xb, j + 1, top)), Vector((xa, j + 1, top))], TILE_W, xb - xa, 1)
            # contremarche (face vers +x) a l'avant : de top a top-0.2
            zb = top - 0.2
            A.tilequad([Vector((xb, j, zb)), Vector((xb, j + 1, zb)), Vector((xb, j + 1, top)), Vector((xb, j, top))], 'tile_a', 1, 0.2, 0, False)
        A.tilequad([Vector((xb - 0.08, -3, top + 0.004)), Vector((xb, -3, top + 0.004)), Vector((xb, 3, top + 0.004)), Vector((xb - 0.08, 3, top + 0.004))], 'navy', 0.08, 1.0) if False else None
    # --- plage de beton : 4 rectangles autour du bassin, carreaux de 1 m
    def beach_rect(x0, x1, y0, y1):
        for xa, xb in zip(steps(x0, x1, 1.0)[:-1], steps(x0, x1, 1.0)[1:]):
            for ya, yb in zip(steps(y0, y1, 1.0)[:-1], steps(y0, y1, 1.0)[1:]):
                tq(A, [Vector((xa, ya, 0)), Vector((xb, ya, 0)), Vector((xb, yb, 0)), Vector((xa, yb, 0))], BEACH_W, xb - xa, yb - ya)
    beach_rect(-17.5, 17.5, -11, -BZ); beach_rect(-17.5, 17.5, BZ, 11)
    beach_rect(-17.5, BX0, -BZ, BZ); beach_rect(BX1, 17.5, -BZ, BZ)
    # --- joints de dilatation toutes les 3 m (bandes fines sombres)
    for x in range(-15, 17, 3):
        for (y0, y1) in ((-11, -BZ), (BZ, 11)):
            A.tilequad([Vector((x - .02, y0, .003)), Vector((x + .02, y0, .003)), Vector((x + .02, y1, .003)), Vector((x - .02, y1, .003))], 'concrete_dark', 0.04, 1.0)
    for y in (-9.5, 9.5, -8.5, 8.5) if False else (-9.5, 9.5):
        A.tilequad([Vector((-17.5, y - .02, .003)), Vector((17.5, y - .02, .003)), Vector((17.5, y + .02, .003)), Vector((-17.5, y + .02, .003))], 'concrete_dark', 1.0, 0.04)
    # --- lignes de bassin (bandes marine 0,25 m en z = -6,-3,0,3,6 ; x -10,5 a 10,5), a 1 cm au-dessus du sol
    for y in (-6, -3, 0, 3, 6):
        xs_l = steps(-10.5, 10.5, 1.0)
        for xa, xb in zip(xs_l[:-1], xs_l[1:]):
            za, zb = floor_y(xa) + .02, floor_y(xb) + .02
            A.tilequad([Vector((xa, y - .125, za)), Vector((xb, y - .125, zb)), Vector((xb, y + .125, zb)), Vector((xa, y + .125, za))], 'navy', xb - xa, 0.25)
        for xe in (-10.5, 10.5):   # barre en T au bout de la ligne
            zz = floor_y(xe) + .02
            A.tilequad([Vector((xe - .125, y - .5, zz)), Vector((xe + .125, y - .5, zz)), Vector((xe + .125, y + .5, zz)), Vector((xe - .125, y + .5, zz))], 'navy', 0.25, 1.0)
    A.build('terrain', coll='Terrain', kind='static', smooth=False)

def build_coping():
    A = Acc()
    def seg(cx, cy, sx, sy, k):
        A.box((sx, sy, 0.14), (cx, cy, -0.02), 'coping_a' if k % 2 == 0 else 'coping_b')
    k = 0
    for xa, xb in zip(steps(BX0 - 0.0, BX1, 1.0)[:-1], steps(BX0, BX1, 1.0)[1:]):
        for sgn in (-1, 1):
            seg((xa + xb) / 2, sgn * (BZ + 0.13), xb - xa + (0.0), 0.34, k); k += 1
    for ya, yb in zip(steps(-BZ - 0.34, BZ + 0.34, 1.0)[:-1], steps(-BZ - 0.34, BZ + 0.34, 1.0)[1:]):
        for sgn in (-1, 1):
            seg(sgn * (BX1 + 0.13) if sgn > 0 else BX0 - 0.13, (ya + yb) / 2, 0.34, yb - ya, k); k += 1
    A.build('coping', coll='Terrain', kind='static', bevel=0.02, bseg=1)

# ------------------------------------------------------------------ eclairage
def light(name, kind, loc, energy, color, target=None, size=None, spot=None, blend=0.5, rot=None, shadow=True):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'SPOT': d.spot_size = math.radians(spot or 60); d.spot_blend = blend; d.shadow_soft_size = size or 0.3
    if kind == 'AREA': d.size = size or 3
    if kind == 'POINT': d.shadow_soft_size = size or 0.2
    if kind == 'SUN': d.angle = math.radians(size or 8)
    d.use_shadow = shadow
    ob = bpy.data.objects.new(name, d); ob.location = loc; collection('Lights').objects.link(ob)
    if target is not None:
        dv = Vector(target) - Vector(loc); ob.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    if rot: ob.rotation_euler = rot
    return ob

# ------------------------------------------------------------------ camera (valeurs de src/scene/camera/tokens.ts)
CAM = dict(dist=6.5, h=3.6, lat=2.0, aim=0.62, aimh=-0.4, fov=45)

def game_cam(name, P, O, W, H):
    """P, O = (x, y, z) jeu (pieds) du joueur et de l'adversaire. Retourne l'objet camera."""
    P = Vector(P); O = Vector(O)
    f = Vector((O.x - P.x, 0, O.z - P.z)); f.normalize()
    right = Vector((-f.z, 0, f.x))
    cam = P - f * CAM['dist'] + right * CAM['lat'] + Vector((0, CAM['h'], 0))
    aim = P.lerp(O, CAM['aim']); aim.y = P.y + CAM['aimh']
    return make_cam(name, G(*cam), G(*aim), W, H, CAM['fov'])

def make_cam(name, loc, look, W, H, fov=45, ortho=None):
    cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; d = Vector(look) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov); cd.clip_end = 400
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho; cd.sensor_fit = 'HORIZONTAL'
    return ob

# ------------------------------------------------------------------ combattants mannequins
def fighter(name, hexkey, yaw, bulk=1.0):
    A = Acc(); s = bulk
    body = hexkey
    for sx in (-1, 1):
        A.box((0.22 * s, 0.24 * s, 0.52), (0, sx * 0.15 * s, 0.26), body)
        A.box((0.15 * s, 0.15 * s, 0.5 * s), (0, sx * 0.40 * s, 0.82), body)
    A.box((0.36 * s, 0.56 * s, 0.56), (0, 0, 0.8), body)
    A.sphere((0.36, 0.38, 0.38), (0, 0, 1.42), 'fighter_skin')
    for sx in (-1, 1): A.sphere((0.045, 0.045, 0.07), (0.33, sx * 0.13, 1.47), 'fighter_dark', seg=8, rings=6)
    o = A.build(name, coll='Fighters', bevel=0.03, outline=0.022, bseg=2)
    o.rotation_euler = (0, 0, yaw); return o

# ------------------------------------------------------------------ rendu
def setup_render(W, H, samples=48):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = EXPO
    try:
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_raytracing = True
        try: sc.eevee.shadow_pool_size = '4096'
        except Exception: pass
    except Exception: pass

def render(cam, path, W, H):
    sc = bpy.context.scene; setup_render(W, H); sc.camera = cam; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def build_lights():
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#2A3566'); bg.inputs[1].default_value = 0.8
    s = light('moon', 'SUN', (0, 0, 20), 0.7, (0.62, 0.72, 1.0), size=6)
    s.rotation_euler = (math.radians(55), math.radians(8), math.radians(-35))
    # projecteurs de chantier loues par Nigel : cle chaude, sans verdir l'aqua (blanc chaud, pas orange) ; cone large qui couvre la plage
    for nm, loc in (('flood_A', G(-15.5, 4.3, -9.8) + Vector((0.6, 0, 0))), ('flood_B', G(15.5, 4.3, 9.8) - Vector((0.6, 0, 0)))):
        light(nm, 'SPOT', loc, FLOOD, (1.0, 0.90, 0.76), target=G(0, -0.5, 0), size=0.8, spot=118, blend=0.9)
    light('flood_C', 'SPOT', G(-18.3, 3.6, 0.0), 5000, (1.0, 0.85, 0.64), target=G(-8, -0.5, 0), size=0.5, spot=100, blend=0.9)
    light('warm_fill', 'AREA', (0, 0, 9), WARMFILL, (1.0, 0.88, 0.70), target=(0, 0, 0), size=44, shadow=False)     # couvre toute la plage jouable
    light('fill', 'AREA', (0, 0, 14), 220, (0.55, 0.7, 1.0), target=(0, 0, 0), size=30, shadow=False)
    light('bulbs', 'POINT', G(0, 2.6, 11.4), 500, (1.0, 0.77, 0.42), size=0.5, shadow=False)
    for nm, loc in (('pool_W', G(-12.2, -0.35, 0)), ('pool_E', G(12.2, -0.6, 0)), ('pool_N', G(0, -0.8, 7.2)), ('pool_S', G(0, -0.8, -7.2))):
        light(nm, 'SPOT', loc, 260, (0.25, 0.85, 0.88), target=G(0, -1.0, 0), size=1.2, spot=130, blend=1.0, shadow=False)
    # lumiere de contour froide venue du grand bain (est) : detache les combattants vus de dos
    light('rim_E', 'SPOT', G(13.0, 3.4, 0.0), 3200, (0.5, 0.85, 1.0), target=G(-6, 1.0, 0), size=0.4, spot=60, blend=0.6)
    # lampadaires de la rue : flaques de lumiere chaude sur l'asphalte
    for x in (-22, -4, 14, 32):
        light(f'lamp_{x}', 'SPOT', G(x, 7.4, -12.9), 1800, (1.0, 0.77, 0.45), target=G(x, 0, -13.5), size=0.3, spot=110, blend=0.8, shadow=False)

# ------------------------------------------------------------------ ciel (geometrie : degrade par couleurs de sommets), lune, etoiles
def build_sky():
    me = bpy.data.meshes.new('skydome'); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=320)
    bm.to_mesh(me); bm.free()
    stops = [(-1.0, '#2A2F52'), (0.0, '#7A6290'), (0.07, '#4C5C9C'), (0.3, '#24376E'), (0.65, '#142250'), (1.0, '#0C1535')]
    cols = [srgb(c) for _, c in stops]
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        e = v.co.z / 320
        for k in range(len(stops) - 1):
            if stops[k][0] <= e <= stops[k + 1][0]:
                t = (e - stops[k][0]) / (stops[k + 1][0] - stops[k][0]); ca.data[i].color = [cols[k][j] * (1 - t) + cols[k + 1][j] * t for j in range(4)]; break
    m = bpy.data.materials.new('M_sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(vc.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new('static_skydome', me); collection('Static').objects.link(ob)
    try: ob.visible_shadow = False
    except Exception: pass
    # etoiles (petits cubes emissifs) et lune se levant a l'est derriere les toits bas
    A = Acc(); rng = random.Random(5)
    for i in range(130):
        az = rng.uniform(0, 2 * math.pi); el = rng.uniform(0.07, 1.35); r = 280
        p = Vector((r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el)))
        sz = rng.uniform(0.35, 0.9)
        A.box((sz, sz, sz), p, 'glow_white', rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
    mc = Vector((262, 22, 26)); A.sphere(13.0, mc, 'glow_moon', seg=24, rings=14)
    for (dy, dz, rr) in ((-4, 3, 2.6), (3, -2, 3.2), (-1, -5, 1.8), (5, 4, 1.6), (-6, -2, 1.4)):
        d = Vector((-1, dy / 13.0, dz / 13.0)).normalized()
        A.sphere((rr * 0.3, rr, rr), mc + d * 12.2, 'glow_moon2', seg=8, rings=5)
    A.build('moon_stars', coll='Static', kind='static', smooth=False)

# ------------------------------------------------------------------ personnages du jeu (KayKit, CC0) : decodes puis poses
CHAR_DIR = os.path.join(os.environ.get('TEMP', '/tmp'), 'pool_chars')
KEEP = ('Body', 'Arm', 'Leg', 'Head', 'Cape')
def decoded(name):
    import subprocess
    os.makedirs(CHAR_DIR, exist_ok=True); dst = os.path.join(CHAR_DIR, name + '.glb')
    if not os.path.exists(dst):
        subprocess.run(['node', os.path.join(HERE, 'pool_decode_glb.mjs'), os.path.join(REPO, 'public', 'assets', 'characters', name + '.glb'), dst], check=True)
    return dst

def character(name, tint, height, action='idle', frame=0):
    """Importe le personnage, ne garde que le corps (sans armes ni boucliers), le fige dans la pose, le teinte en couleur unie
    (la tete garde sa texture : visage) et le met a la taille voulue. Retourne la racine (un Empty) a placer."""
    before = set(bpy.data.objects.keys()); acts0 = set(bpy.data.actions.keys())
    bpy.ops.import_scene.gltf(filepath=decoded(name))
    new = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    rig = next(o for o in new if o.type == 'ARMATURE')
    acts = [bpy.data.actions[k] for k in bpy.data.actions.keys() if k not in acts0]
    act = next((a for a in acts if a.name.startswith(action)), acts[0])
    rig.animation_data_create(); rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(act.frame_range[0] + frame)); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    root = bpy.data.objects.new('char_' + name, None); collection('Fighters').objects.link(root)
    mat = solid_mat('char_' + tint.lstrip('#'), tint, rough=0.6); ink = ink_mat(); parts = []
    for o in new:
        if o.type != 'MESH': continue
        if not any(k in o.name for k in KEEP) or 'Helmet' in o.name or 'Hat' in o.name:
            bpy.data.objects.remove(o, do_unlink=True); continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        o.modifiers.clear(); o.parent = None; o.data = me; o.matrix_world = Matrix.Identity(4); o.vertex_groups.clear()
        if 'Head' not in o.name: me.materials.clear(); me.materials.append(mat)
        me.materials.append(ink)
        s = o.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = 0.06; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(me.materials) - 1
        for c in list(o.users_collection): c.objects.unlink(o)
        collection('Fighters').objects.link(o); parts.append(o)
    bpy.data.objects.remove(rig, do_unlink=True)
    lo, hi = 1e9, -1e9
    for o in parts:
        for v in o.data.vertices: lo = min(lo, v.co.z); hi = max(hi, v.co.z)
    k = height / max(hi - lo, 1e-3)
    for o in parts: o.parent = root; o.location.z -= lo
    root.scale = (k, k, k); root.rotation_mode = 'XYZ'
    return root

FACING = math.pi / 2     # le modele regarde vers -y de Blender : +90 degres le met face a +x

def place_char(root, P, face):
    root.location = G(*P); d = Vector((face[0] - P[0], -(face[1] - P[2]), 0))
    root.rotation_euler = (0, 0, math.atan2(d.y, d.x) + FACING)

# ------------------------------------------------------------------ rendus
def place(ob, P, face):
    ob.location = G(*P); d = Vector((face[0] - P[0], -(face[1] - P[2]), 0)); ob.rotation_euler = (0, 0, math.atan2(d.y, d.x))

def ghost_water():
    """Audace « l'eau fantome » (rendu comparatif seulement) : lignes d'eau cyan ondulees projetees par les hublots sur le carrelage sec."""
    A = Acc(); rng = random.Random(9)
    for lane in range(9):
        y0 = -7.0 + lane * 1.75
        for seg in range(3):
            ph = rng.uniform(0, 6.28); n = 70; xa = -11.5 + seg * 8.0; xb = xa + 7.4
            pts_l = []; pts_r = []
            for i in range(n + 1):
                x = xa + (xb - xa) * i / n; yy = y0 + 0.28 * math.sin(x * 0.9 + ph) + 0.1 * math.sin(x * 2.3 + ph * 2); zz = floor_y(x) + 0.03
                wd = 0.05 + 0.04 * math.sin(x * 1.3 + ph)
                pts_l.append(V(x, yy - wd, zz)); pts_r.append(V(x, yy + wd, zz))
            for i in range(n):
                A.poly([pts_l[i], pts_l[i + 1], pts_r[i + 1], pts_r[i]], 'ghost')
    ob = A.build('ghost_water', coll='Ghost', kind='static', smooth=False)
    return ob

def set_ghost(on):
    for o in bpy.data.collections.get('Ghost').objects: o.hide_render = not on
    for n in ('pool_W', 'pool_E', 'pool_N', 'pool_S'): bpy.data.objects[n].data.energy = 900 if on else 260

def main():
    clear(); bpy.context.scene.unit_settings.system = 'METRIC'
    build_terrain(); build_coping(); build_lights(); build_sky()
    pool_props.build_all()
    ghost_water(); collection('Ghost')
    tris, per = stats()
    fy = floor_y
    hero = character('knight', '#E0452B', 1.8, 'idle')
    charger = character('rogue_hooded', '#F7B500', 1.65, 'run', 6)
    heavy = character('barbarian', '#F7B500', 2.25, 'idle')
    shooter = character('mage', '#F7B500', 1.6, 'cast', 4)
    shots = [   # nom, joueur, adversaire (x, y, z) jeu ; les pieds suivent le profil du bassin
        ('combat1_longueur', (-8.5, fy(-8.5), -2.6), (8.0, fy(8.0), 2.0)),
        ('combat2_mouette', (0.5, fy(0.5), -4.5), (5.5, fy(5.5), -1.5)),
        ('combat3_gradins', (-3, fy(-3), 4.5), (3.5, fy(3.5), 6.0)),
        ('combat4_coin_est', (10.4, fy(10.4), 1.2), (1.2, fy(1.2), -2.8)),
    ]
    set_ghost(False)
    for nm, P, O in shots:
        heavy.hide_render = shooter.hide_render = True
        for r in (heavy, shooter): [setattr(c, 'hide_render', True) for c in r.children]
        for r in (hero, charger): [setattr(c, 'hide_render', False) for c in r.children]
        place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
        rim = bpy.data.objects['rim_E']; rim.location = G(P[0] + 7.5, 3.6, P[2]); rim.rotation_euler = (Vector(G(P[0] - 1, 1.2, P[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
        for (W, H, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
            if FAST and suf: continue
            c = game_cam('cam_' + nm + suf, P, O, W, H)
            render(c, os.path.join(OUT, f'{PFX}{nm}{suf}.png'), W, H)
    # plan de la bande : joueur, Charger, Heavy, Shooter aux points du plan R-H
    for r in (hero, charger, heavy, shooter): [setattr(c, 'hide_render', False) for c in r.children]
    place_char(hero, (-9, fy(-9), 0), (9, 0)); place_char(charger, (9, -1.2, -5), (-9, 0)); place_char(heavy, (11, -1.2, 3), (-9, 0)); place_char(shooter, (15, 0, 5), (-9, 0))
    wide = make_cam('cam_wide', G(-33, 7.5, 6), G(6, 1.0, -1), 1600, 900, 42)
    render(wide, os.path.join(OUT, f'{PFX}affiche.png'), 1600, 900)
    wide2 = make_cam('cam_wide2', G(31, 15.5, -19), G(-3.5, -1.2, 3.0), 1600, 900, 40)
    render(wide2, os.path.join(OUT, f'{PFX}vue_stands_snack.png'), 1600, 900)
    if not FAST:
        top = make_cam('cam_top', G(0, 60, 0), G(0, 0, 0), 1600, 900, 40, ortho=44); top.rotation_euler = (0, 0, math.pi); top.data.clip_start = 30
        render(top, os.path.join(OUT, f'{PFX}dessus.png'), 1600, 900)
        for r in (hero, charger, heavy, shooter): [setattr(c, 'hide_render', True) for c in r.children]
        close = [('gros_plan_mouette', G(-1.3, 1.2, 3.6), G(5.0, 1.0, 0.0), 40),
                 ('gros_plan_chariot', G(-3.6, 0.9, 6.2), G(-6, 0.1, 3.5), 40),
                 ('gros_plan_panneau_nigel', G(5.4, 1.45, 7.2), G(3.2, 1.2, 10.92), 36),
                 ('gros_plan_plongeoir', G(-4.0, 1.6, -3.0), G(15.2, 4.2, -5.6), 30)]
        for nm, loc, look, fov in close:
            render(make_cam('cam_' + nm, loc, look, 1600, 900, fov), os.path.join(OUT, f'{PFX}{nm}.png'), 1600, 900)
        # audace de l'eau fantome : meme point de vue (combat 2), avec / sans, deux tailles
        gd = os.path.join(OUT, 'audace-eau-fantome'); os.makedirs(gd, exist_ok=True)
        for r in (hero, charger): [setattr(c, 'hide_render', False) for c in r.children]
        nm, P, O = shots[1]
        place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
        for on in (False, True):
            set_ghost(on)
            for (W, H, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
                c = game_cam('cam_ghost', P, O, W, H); render(c, os.path.join(gd, ('avec' if on else 'sans') + suf + '.png'), W, H)
        set_ghost(False)
    write_measures(tris, per)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'pool.blend'))

def write_measures(tris, per):
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name not in ('Fighters', 'Ghost')]
    tagged = [o for o in objs if o.name.split('_')[0] in ('phys', 'break', 'move')]
    kinds = {k: len([o for o in objs if o.name.startswith(k + '_')]) for k in ('static', 'phys', 'break', 'move')}
    used = sorted({m.name for o in objs for m in o.data.materials if m})
    textured = [m for m in used if m in ('M_terrain', 'M_props', 'M_decals')]
    import re
    def mats_of(o):
        idx = {p.material_index for p in o.data.polygons}
        n = len(idx) + (1 if any(m.type == 'SOLIDIFY' for m in o.modifiers) else 0)
        return n
    calls_now = sum(mats_of(o) for o in objs)
    # plan de fusion : tous les static_ fusionnes par materiau ; les accessoires physiques gardent 1 objet chacun (+ contour),
    # les doublons (cones, chaises, poubelles, bidons, bancs) deviennent des instances d'un meme maillage, les decalques attaches sont fusionnes dans l'atlas des accessoires
    static_mats = set(); dyn = {}
    for o in objs:
        base = re.sub(r'(\.\d+|\d+)$', '', o.name)
        if o.name.startswith('static_') or o.parent is None and not o.name.split('_')[0] in ('phys', 'break', 'move'):
            for p in o.data.polygons: static_mats.add(o.data.materials[p.material_index].name if p.material_index < len(o.data.materials) else '?')
            if any(m.type == 'SOLIDIFY' for m in o.modifiers): static_mats.add('M_ink')
        else:
            dyn.setdefault(base, 0); dyn[base] += 1
    dyn_calls = 0
    for o in objs:
        if o.name.split('_')[0] in ('phys', 'break', 'move'): pass
    groups = {re.sub(r'(\.\d+|\d+)$', '', o.name) for o in tagged}
    dyn_calls = sum(mats_of(next(o for o in tagged if re.sub(r'(\.\d+|\d+)$', '', o.name) == g)) for g in groups)
    calls_after = len(static_mats) + dyn_calls
    surf = ['tile (6 cases : 4 variantes, lignes navy)', 'concrete (4)', 'coping (2)', 'plaster (2)', 'asphalt', 'gravel', 'grass', 'wood', 'steel+galv', 'paint (jaune, blanc, bleu, teal, orange)',
            'rubber', 'fabric (2)', 'vinyl (2)', 'cardboard', 'chainlink', 'skin', 'decals (panneaux, affiches, fans, feuilles, fissures, trace d eau)']
    lines = ['MESURES piscine passe ' + PASS,
             f'triangles (apres modificateurs, contours inclus, sans les personnages) : {tris}  (budget R-C : 80 000)',
             f'objets de scene : {len(objs)} ; par type : {kinds}',
             f'materiaux utilises ({len(used)}) : ' + ', '.join(used),
             f'  dont textures (images 1024) : {textured}',
             'textures PNG : ' + ', '.join(f"{n} {bpy.data.images[n].size[0]}x{bpy.data.images[n].size[1]}" for n in sorted(bpy.data.images.keys()) if n.endswith('.png') and n in ('terrain.png', 'props.png', 'decals.png')),
             f'FAMILLES DE SURFACES (liste fermee, plafond 16) : 16 = tile, concrete, coping, plaster, asphalt, gravel, grass, wood, steel(+galvanise), paint, rubber, fabric, vinyl, cardboard, chainlink, skin ; plus les decalques (alpha) qui forment une 17e feuille de texture, pas une surface. 32 cases de 256 px au total.',
             f'APPELS DE DESSIN : maintenant {calls_now} (un par objet et par materiau, contour compris) ; apres fusion {calls_after} (plafond 60). Plan : (1) tous les static_ fusionnes par materiau ({len(static_mats)} appels : {", ".join(sorted(static_mats))}) ; (2) accessoires physiques, un objet chacun ({dyn_calls} appels pour {len(groups)} maillages distincts) ; (3) cones, chaises, poubelles, bidons, bancs en instances d un meme maillage ; (4) decalques attaches aux accessoires cuits dans la feuille props pour ne pas ajouter d appel.',
             'objets physiques nommes (phys/break/move) : ' + ', '.join(sorted(o.name for o in tagged)),
             'plus gros objets (triangles) :'] + [f'  {k} {v}' for k, v in sorted(per.items(), key=lambda kv: -kv[1])[:14]]
    open(os.path.join(OUT, 'mesures.txt'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

main()
