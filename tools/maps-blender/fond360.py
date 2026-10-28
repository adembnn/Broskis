"""[Options A a F ABANDONNEES : Adem a tranche pour une image 360 generee ; ce fichier ne sert plus que de bibliotheque (cls, crop_ground, pano_cylinder, scene_stats, cameras) a fond360_sans_decor.py.]
Fond 360 (fiche #13) : rend une option de fond (A a F) de la piscine D3 palette B2, memes cameras, meme lumiere, meme heros.
Lancer (depuis ce dossier) :
  blender -b --factory-startup --python fond360.py -- opt=A [fast]
  blender -b --factory-startup --python fond360.py -- bake=B        # 6 faces de cube depuis le centre de l'arene (pour le panorama cuit)
Sorties : reports/arenes-v1/fond360/rendus/<opt>/*.png + stats.json ; panoramas lus dans reports/arenes-v1/fond360/pano/.
Rien de visuel n'est retenu : maquettes de comparaison. Aucun fichier existant n'est modifie (pool_density.py est lu en memoire)."""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fond360_base as FB
OUT = FB.OUT
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OPT = next((a.split('=')[1] for a in argv if a.startswith('opt=')), None)
BAKE = next((a.split('=')[1] for a in argv if a.startswith('bake=')), None)
FAST = 'fast' in argv
PANO = os.path.join(OUT, 'pano')
EXPO = -0.2
EYE = 3.0                  # hauteur d'oeil du panorama (m) : hauteur moyenne de la camera de jeu ; l'horizon du panorama est cale dessus
RAYON = 300.0              # sky.ts : RAYON
GROUND_RECT = (30.0, 30.0) # sol 3D conserve pour |x| <= 30 et |y| <= 30 ; au-dela, c'est le panorama qui peint le sol
GIANTS = ('phys_toy_duck.002', 'phys_toy_whale.001', 'static_beach_ball_giant')
FAR_PFX = ('static_house_', 'static_tower', 'static_hill', 'static_water_tower', 'static_ferris', 'static_billboard', 'static_pylon', 'static_skyline', 'static_skydome', 'static_moon')
ROT = float(next((a.split('=')[1] for a in argv if a.startswith('rot=')), -90))

PHI0 = 0.0
HZ_PAINT = 0.62
PANO_CAPS = ('#10215F', '#0B6A85')
CAPS_FILE = os.path.join(PANO, 'caps.json')
CAPS_ALL = {}
if os.path.exists(CAPS_FILE):
    CAPS_ALL = json.load(open(CAPS_FILE)); PHI0 = math.radians(CAPS_ALL.get('phi0_deg', 0.0)); HZ_PAINT = CAPS_ALL.get('horizon', 0.62)


def cls(o):
    n = o.name
    if n.startswith('static_tree_'): return 'tree'
    if n in ('static_flood_A_mast', 'static_flood_B_mast'): return 'mast'
    if n in GIANTS: return 'giant'
    if n.startswith(FAR_PFX) and n != 'static_tower5m': return 'far'
    return None


def crop_ground(rect):
    o = bpy.data.objects['static_ground_outer']; bm = bmesh.new(); bm.from_mesh(o.data)
    dead = [f for f in bm.faces if all(abs(v.co.x) > rect[0] or abs(v.co.y) > rect[1] for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(o.data); bm.free()


def remove(groups):
    n = 0
    for o in list(bpy.data.objects):
        if cls(o) in groups: bpy.data.objects.remove(o, do_unlink=True); n += 1
    return n


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]; return (*lin, 1.0)


# ------------------------------------------------------------------ cylindre de panorama (meme mecanisme que src/scene/maps/sky.ts)
def emission_mat(name, img_path=None, color=None, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 2 ** (-EXPO)   # annule l'exposition du rendu : l'image s'affiche telle quelle
    if img_path:
        tx = nt.nodes.new('ShaderNodeTexImage'); img = bpy.data.images.load(img_path); img.colorspace_settings.name = 'sRGB'; img.alpha_mode = 'STRAIGHT'
        tx.image = img; tx.interpolation = 'Linear'; tx.extension = 'REPEAT'; nt.links.new(tx.outputs['Color'], em.inputs['Color'])
        if alpha:
            tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(tx.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
            m.surface_render_method = 'DITHERED'
        else: nt.links.new(em.outputs[0], out.inputs[0])
    else:
        em.inputs['Color'].default_value = srgb(color); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def pano_cylinder(name, path, R, W, H, horizon, alpha=False, phi0=0.0, color_top='#10215F', color_bot='#0B6A85'):
    """Cylindre de rayon R, hauteur 2*pi*R*H/W (une image = un tour), horizon a la fraction `horizon` depuis le haut, centre a (0,0,EYE).
    Colonne u <-> azimut phi = phi0 - 2*pi*u (l'image se lit a l'endroit vue de l'interieur). Paroi a l'interieur, 96 segments + 2 bouchons."""
    h = 2 * math.pi * R * H / W; z_top = horizon * h; z_bot = -(1 - horizon) * h; N = 96
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    ring_t = []; ring_b = []
    for i in range(N + 1):
        u = i / N; phi = phi0 - 2 * math.pi * u
        ring_t.append(bm.verts.new((R * math.cos(phi), R * math.sin(phi), EYE + z_top))); ring_b.append(bm.verts.new((R * math.cos(phi), R * math.sin(phi), EYE + z_bot)))
    for i in range(N):
        f = bm.faces.new((ring_b[i], ring_b[i + 1], ring_t[i + 1], ring_t[i]))
        for l, (uu, vv) in zip(f.loops, ((i / N, 0), ((i + 1) / N, 0), ((i + 1) / N, 1), (i / N, 1))): l[uvl].uv = (uu, vv)
        f.material_index = 0
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, c.y, 0))) > 0: f.normal_flip()
    for ring, mi in ((ring_t[:-1], 1), (ring_b[:-1], 2)):
        f = bm.faces.new(ring); f.material_index = mi
    bm.to_mesh(me); bm.free()
    mats = [emission_mat(name + '_wall', path, alpha=alpha), None, None]
    if not alpha:
        mats[1] = emission_mat(name + '_top', color=color_top); mats[2] = emission_mat(name + '_bot', color=color_bot)
    else:
        for i in (1, 2):
            m = bpy.data.materials.new(name + '_nocap'); m.use_nodes = True; m.node_tree.nodes.clear(); o_ = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); t_ = m.node_tree.nodes.new('ShaderNodeBsdfTransparent')
            m.node_tree.links.new(t_.outputs[0], o_.inputs[0]); mats[i] = m
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    try: ob.visible_shadow = False; ob.visible_glossy = False; ob.visible_diffuse = False
    except Exception: pass
    return ob


def img_size(path):
    im = bpy.data.images.load(path); w, h = im.size; bpy.data.images.remove(im); return w, h


# ------------------------------------------------------------------ mesures de scene
def scene_stats(ns):
    tris, per = ns['stats']()
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.users_collection and o.users_collection[0].name not in ('Fighters', 'Ghost') and not o.name.startswith('pano_')]
    def mats_of(o):
        idx = {p.material_index for p in o.data.polygons}; return len(idx) + (1 if any(m.type == 'SOLIDIFY' for m in o.modifiers) else 0)
    smats = set(); dyn = {}; usedm = set()
    for o in objs:
        isdyn = o.name.split('_')[0] in ('phys', 'break', 'move')
        names = {o.data.materials[p.material_index].name if p.material_index < len(o.data.materials) else '?' for p in o.data.polygons}
        if any(m.type == 'SOLIDIFY' for m in o.modifiers): names.add('M_ink')
        usedm |= names
        if isdyn: dyn[o.data.name] = mats_of(o)
        else: smats |= names
    calls = len(smats) + sum(dyn.values())
    imgs = {}
    for o in objs:
        for m in o.data.materials:
            if m and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > 0: imgs[n.image.name] = tuple(n.image.size)
    return dict(triangles_scene=tris, draw_calls_scene=calls, materials_scene=len(usedm), scene_images={k: list(v) for k, v in imgs.items()},
                scene_img_px=int(sum(w * h for w, h in imgs.values())), objects=len(objs))


# ------------------------------------------------------------------ vues
def build_cams(ns, W, H, tag):
    fy = ns['floor_y']
    P = (-8.5, fy(-8.5), -2.6); O = (8.0, fy(8.0), 2.0)
    out = {}
    out['jeu'] = ns['game_cam']('cam_jeu_' + tag, P, O, W, H)
    dx, dz = O[0] - P[0], O[2] - P[2]; th = math.radians(ROT)
    O2 = (P[0] + dx * math.cos(th) - dz * math.sin(th), O[1], P[2] + dx * math.sin(th) + dz * math.cos(th))
    out['rot90'] = ns['game_cam']('cam_rot_' + tag, P, O2, W, H)
    return out


def cams_pts(ns):
    fy = ns['floor_y']; return (-8.5, fy(-8.5), -2.6), (8.0, fy(8.0), 2.0)


def setup_fighters(PD, ns, P, O):
    from pool_lib import G
    C = PD['CHARS_B2']; ns['tinted_char_mat'] = (lambda objs, tint: PD['char_mat_v4'](ns, objs, tint))
    hero = ns['character']('knight', C['hero'], 1.8, 'idle'); charger = ns['character']('rogue_hooded', C['charger'], 1.65, 'run', 6)
    ns['place_char'](hero, P, (O[0], O[2])); ns['place_char'](charger, O, (P[0], P[2]))
    rim = bpy.data.objects['rim_E']; rim.location = G(P[0] + 7.5, 3.6, P[2]); rim.rotation_euler = (Vector(G(P[0] - 1, 1.2, P[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    return hero, charger


def render_views(ns, hero, odir):
    os.makedirs(odir, exist_ok=True)
    sizes = ((832, 384), (1600, 900)) if not FAST else ((832, 384),)
    sc = bpy.context.scene
    for W, H in sizes:
        cams = build_cams(ns, W, H, '%d' % W)
        for k, cam in cams.items():
            ns['render'](cam, os.path.join(odir, '%s_%d.png' % (k, W)), W, H)
        saved = {o: o.hide_render for o in bpy.data.objects}; keep = set(hero.children) | {hero}
        for o in bpy.data.objects: o.hide_render = o not in keep
        for k, cam in cams.items():
            ns['setup_render'](W, H, samples=8); sc.render.film_transparent = True; sc.camera = cam
            sc.render.filepath = os.path.join(odir, 'masque_%s_%d.png' % (k, W)); bpy.ops.render.render(write_still=True)
        sc.render.film_transparent = False
        for o, v in saved.items(): o.hide_render = v


def raccord_view(ns, odir, hero):
    """Camera au centre de l'arene, dirigee vers la couture du panorama (azimut phi0), sans combattants : on verifie le raccord a 100 %."""
    for o in list(hero.children) + [hero]: o.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith('char_') or (o.parent and o.parent.name.startswith('char_')): o.hide_render = True
    d = Vector((math.cos(PHI0), math.sin(PHI0), 0))
    cam = ns['make_cam']('cam_raccord', Vector((0, 0, EYE)), Vector((0, 0, EYE)) + d * 50 + Vector((0, 0, -4)), 1600, 600, 70)
    ns['render'](cam, os.path.join(odir, 'raccord_1600x600.png'), 1600, 600)


def run_option():
    PD = FB.load_pd(); ns = FB.build_scene(PD)
    ns['setup_render'](832, 384)
    panos = []
    P_ = lambda n: os.path.join(PANO, n)
    if OPT != 'A':
        keep3d = ('tree', 'mast', 'giant') if OPT == 'F' else ()
        remove([g for g in ('far', 'tree', 'mast', 'giant') if g not in keep3d]); crop_ground(GROUND_RECT)
        top, bot = PANO_CAPS
        if OPT in ('B', 'F'):
            f = 'B_bake.webp' if OPT == 'B' else 'F_bake.webp'; w, h = img_size(P_(f))
            panos.append(dict(file=f, W=w, H=h, R=RAYON, ob=pano_cylinder('pano_' + OPT, P_(f), RAYON, w, h, CAPS_ALL.get(f[0] + '_horizon', 0.62), phi0=PHI0, color_top=CAPS_ALL.get(f[0] + '_top', top), color_bot=CAPS_ALL.get(f[0] + '_bot', bot))))
        elif OPT in ('C', 'E'):
            f = {'C': 'C_peint.webp', 'E': 'E_minimal.webp'}[OPT]; w, h = img_size(P_(f))
            panos.append(dict(file=f, W=w, H=h, R=RAYON, ob=pano_cylinder('pano_' + OPT, P_(f), RAYON, w, h, HZ_PAINT, phi0=PHI0, color_top=CAPS_ALL.get(OPT + '_top', top), color_bot=CAPS_ALL.get(OPT + '_bot', bot))))
        elif OPT == 'D':
            lay = json.load(open(P_('D_layers.json')))
            for f, R in (('D_ciel.webp', 300.0), ('D_skyline.webp', 120.0), ('D_proche.webp', 50.0)):
                w, h = img_size(P_(f))
                panos.append(dict(file=f, W=w, H=h, R=R, ob=pano_cylinder('pano_D_' + f[2:-5], P_(f), R, w, h, lay[f]['horizon'], alpha=(f != 'D_ciel.webp'), phi0=PHI0, color_top=CAPS_ALL.get('D_top', top), color_bot=CAPS_ALL.get('D_bot', bot))))
    st = scene_stats(ns)
    pano_calls = sum((3 if p['file'] in ('D_ciel.webp',) or OPT != 'D' else 1) for p in panos)
    st['draw_calls_pano'] = pano_calls; st['draw_calls_total'] = st['draw_calls_scene'] + pano_calls
    st['panos'] = [dict(file=p['file'], W=p['W'], H=p['H'], R=p['R'], file_bytes=os.path.getsize(P_(p['file']))) for p in panos]
    P, O = cams_pts(ns)
    hero, charger = setup_fighters(PD, ns, P, O)
    odir = os.path.join(OUT, 'rendus', OPT)
    render_views(ns, hero, odir)
    if panos: raccord_view(ns, odir, hero)
    json.dump(st, open(os.path.join(odir, 'stats.json'), 'w'), indent=1); print('STATS', json.dumps({k: v for k, v in st.items() if k != 'scene_images'}))


# ------------------------------------------------------------------ cuisson : 6 faces de cube depuis le centre (decor lointain seul, meme lumiere)
def run_bake():
    PD = FB.load_pd(); ns = FB.build_scene(PD)
    sets = dict(B=('far', 'tree', 'giant'), F=('far',))[BAKE]
    for o in list(bpy.data.objects):
        c = cls(o)
        if o.type == 'MESH' and (c in sets or o.name == 'static_ground_outer'): continue
        if o.type == 'MESH': o.hide_render = True
    ns['setup_render'](2048, 2048, samples=64)
    odir = os.path.join(OUT, 'pano', 'faces_' + BAKE); os.makedirs(odir, exist_ok=True)
    faces = dict(px=((1, 0, 0), (0, 0, 1)), nx=((-1, 0, 0), (0, 0, 1)), py=((0, 1, 0), (0, 0, 1)), ny=((0, -1, 0), (0, 0, 1)), pz=((0, 0, 1), (0, 1, 0)), nz=((0, 0, -1), (0, 1, 0)))
    sc = bpy.context.scene
    for k, (f, u) in faces.items():
        f = Vector(f); u = Vector(u); r = f.cross(u); rot = Matrix((r, u, -f)).transposed()
        cd = bpy.data.cameras.new('bk_' + k); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(94); cd.clip_end = 600; cd.clip_start = 0.1
        ob = bpy.data.objects.new('bk_' + k, cd); sc.collection.objects.link(ob); ob.location = (0, 0, EYE); ob.rotation_euler = rot.to_euler()
        sc.camera = ob; sc.render.resolution_x = 2048; sc.render.resolution_y = 2048; sc.render.filepath = os.path.join(odir, k + '.png'); bpy.ops.render.render(write_still=True)
    print('BAKE FINI', odir)


if BAKE: run_bake()
elif OPT: run_option()
