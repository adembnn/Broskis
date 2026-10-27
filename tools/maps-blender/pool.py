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

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PASS = next((a for a in argv if a.isdigit()), '1')
FAST = '--fast' in argv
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
TILE_W = [('tile_a', .50), ('tile_e', .10), ('tile_b', .16), ('tile_d', .14), ('tile_c', .10)]
BEACH_W = [('concrete_a', .45), ('concrete_b', .35), ('concrete_c', .12), ('concrete_d', .08)]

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
    # --- sol exterieur sombre (grandes dalles, faible densite)
    for xa in range(-60, 60, 6):
        for ya in range(-48, 48, 6):
            if xa + 6 > -17.5 and xa < 17.5 and ya + 6 > -11 and ya < 11: continue
            tq(A, [Vector((xa, ya, -0.02)), Vector((xa + 6, ya, -0.02)), Vector((xa + 6, ya + 6, -0.02)), Vector((xa, ya + 6, -0.02))], 'concrete_dark', 1, 1)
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

def build_lights():
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#22305A'); bg.inputs[1].default_value = 1.0
    # lune : lumiere froide, rasante (cle froide faible, la cle chaude vient des projecteurs de chantier)
    s = light('moon', 'SUN', (0, 0, 20), 0.7, (0.62, 0.72, 1.0), size=6)
    s.rotation_euler = (math.radians(55), math.radians(8), math.radians(-35))
    # projecteurs de chantier loues par Nigel (chauds) : deux mats aux coins, visent le bassin
    for nm, loc in (('flood_A', G(-15.5, 4.3, -9.8) + Vector((0.6, 0, 0))), ('flood_B', G(15.5, 4.3, 9.8) - Vector((0.6, 0, 0)))):
        light(nm, 'SPOT', loc, 21000, (1.0, 0.74, 0.42), target=G(0, -0.9, 0), size=0.8, spot=80, blend=0.8)
    light('flood_C', 'SPOT', G(-18.3, 3.6, 0.0), 6000, (1.0, 0.72, 0.4), target=G(-8, -0.5, 0), size=0.5, spot=90, blend=0.9)   # lampe du snack
    light('fill', 'AREA', (0, 0, 14), 330, (0.55, 0.7, 1.0), target=(0, 0, 0), size=30)
    # contre-jour cyan des projecteurs encastres du bassin
    for nm, loc in (('pool_W', G(-12.2, -0.35, 0)), ('pool_E', G(12.2, -0.6, 0)), ('pool_N', G(0, -0.8, 7.2)), ('pool_S', G(0, -0.8, -7.2))):
        light(nm, 'SPOT', loc, 260, (0.55, 0.95, 1.0), target=G(0, -1.0, 0), size=1.2, spot=130, blend=1.0)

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
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.35
    try:
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_raytracing = False
    except Exception: pass

def render(cam, path, W, H):
    sc = bpy.context.scene; setup_render(W, H); sc.camera = cam; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def sky_and_moon():
    """Etoiles (petits quads emissifs) et lune (disque emissif) : de la geometrie, pas un shader de ciel."""
    A = Acc(); rng = random.Random(5)
    for i in range(160):
        az = rng.uniform(0, 2 * math.pi); el = rng.uniform(0.18, 1.2); r = 150
        p = Vector((r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el)))
        sz = rng.uniform(0.5, 1.1)
        A.poly([p + Vector((-sz, 0, -sz)), p + Vector((sz, 0, -sz)), p + Vector((sz, 0, sz)), p + Vector((-sz, 0, sz))], 'glow_white', double=True)
    A.sphere(5.0, Vector((-60, -110, 90)), 'glow_white', seg=16, rings=10)
    A.build('sky', coll='Static', kind='static', smooth=False)

def place(ob, P, face):
    """Pose un mannequin au point P du plan (x, y, z jeu), regardant vers le point `face` (x, z jeu)."""
    ob.location = G(*P); d = Vector((face[0] - P[0], -(face[1] - P[2]), 0)); ob.rotation_euler = (0, 0, math.atan2(d.y, d.x))

def main():
    clear(); bpy.context.scene.unit_settings.system = 'METRIC'
    build_terrain(); build_coping(); build_lights(); sky_and_moon()
    pool_props.build_all()
    hero = fighter('hero', 'fighter_red', 0.0)
    bot = fighter('bot_charger', 'fighter_orange', 0.0, 1.15)
    bot2 = fighter('bot_heavy', 'fighter_orange', 0.0, 1.35)
    bot3 = fighter('bot_shooter', 'fighter_orange', 0.0, 0.95)
    tris, per = stats()
    fy = floor_y
    shots = [   # nom, joueur, adversaire (x, y, z) jeu ; le y des pieds suit le profil du bassin
        ('combat1_longueur', (-8.5, fy(-8.5), -2.6), (8.0, fy(8.0), 2.0)),
        ('combat2_mouette', (0.5, fy(0.5), -4.5), (5.5, fy(5.5), -1.5)),
        ('combat3_gradins', (-3, fy(-3), 4.5), (3.5, fy(3.5), 6.0)),
    ]
    for nm, P, O in shots:
        bot2.hide_render = bot3.hide_render = True
        place(hero, P, (O[0], O[2])); place(bot, O, (P[0], P[2]))
        for (W, H, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
            if FAST and suf: continue
            c = game_cam('cam_' + nm + suf, P, O, W, H)
            render(c, os.path.join(OUT, f'p{PASS}_{nm}{suf}.png'), W, H)
    # plan de la bande : joueur, Charger, Heavy, Shooter aux points du plan R-H
    bot2.hide_render = bot3.hide_render = False
    place(hero, (-9, fy(-9), 0), (9, 0)); place(bot, (9, -1.2, -5), (-9, 0)); place(bot2, (11, -1.2, 3), (-9, 0)); place(bot3, (15, 0, 5), (-9, 0))
    wide = make_cam('cam_wide', G(31, 15.5, -19), G(-3.5, -1.2, 3.0), 1600, 900, 40)
    render(wide, os.path.join(OUT, f'p{PASS}_affiche.png'), 1600, 900)
    if not FAST:
        top = make_cam('cam_top', G(0, 60, 0), G(0, 0, 0), 1600, 900, 40, ortho=44); top.rotation_euler = (0, 0, math.pi); top.data.clip_start = 30
        render(top, os.path.join(OUT, f'p{PASS}_dessus.png'), 1600, 900)
        for h in (hero, bot, bot2, bot3): h.hide_render = True
        close = [('gros_plan_mouette', G(1.2, 1.1, 3.4), G(5, -0.1, 0.0), 40),
                 ('gros_plan_chariot', G(-3.6, 0.9, 6.2), G(-6, 0.1, 3.5), 40),
                 ('gros_plan_panneau_nigel', G(5.4, 1.45, 7.2), G(3.2, 1.2, 10.92), 36)]
        for nm, loc, look, fov in close:
            render(make_cam('cam_' + nm, loc, look, 1600, 900, fov), os.path.join(OUT, f'p{PASS}_{nm}.png'), 1600, 900)
    write_measures(tris, per)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'pool.blend'))

def write_measures(tris, per):
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name != 'Fighters']
    tagged = [o for o in objs if o.name.split('_')[0] in ('phys', 'break', 'move')]
    kinds = {k: len([o for o in objs if o.name.startswith(k + '_')]) for k in ('static', 'phys', 'break', 'move')}
    used = sorted({m.name for o in objs for m in o.data.materials if m})
    textured = [m for m in used if m in ('M_terrain', 'M_props', 'M_decals')]
    lines = ['MESURES piscine passe ' + PASS,
             f'triangles (apres modificateurs, contours inclus, sans les mannequins) : {tris}  (budget R-C : 80 000)',
             f'objets de scene : {len(objs)} ; par type : {kinds}',
             f'materiaux utilises ({len(used)}) : ' + ', '.join(used),
             f'  dont textures (images 1024) : {textured}',
             'textures PNG : ' + ', '.join(f"{n} {bpy.data.images[n].size[0]}x{bpy.data.images[n].size[1]}" for n in sorted(bpy.data.images.keys()) if n.endswith('.png')),
             'objets physiques nommes (phys/break/move) : ' + ', '.join(sorted(o.name for o in tagged)),
             'plus gros objets (triangles) :'] + [f'  {k} {v}' for k, v in sorted(per.items(), key=lambda kv: -kv[1])[:14]]
    open(os.path.join(OUT, 'mesures.txt'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

main()
