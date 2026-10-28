"""Piscine D3 (palette B2) SANS decor lointain, rejouable. Retire maisons, tours, collines, skyline, grande roue, chateau d'eau, panneaux geants lointains,
dome de ciel, lune, arbres et jouets geants ; garde bassin, margelle, plage (sol 3D jusqu'a 30 m), cloture, gradins/fans/snack de Nigel, props jouables et panneaux proches.
Deux modes (une seule scene par processus Blender) :
  blender -b --factory-startup --python fond360_sans_decor.py -- bake [keep=tree]   : 6 faces de cube depuis le centre de l'arene (decor lointain SEUL, lune remontee et agrandie)
                                                                                      puis `python fond360_assemble.py P` assemble pano/P_bake.webp
  blender -b --factory-startup --python fond360_sans_decor.py -- render [keep=tree] : scene sans decor + cylindre de panorama (meme mecanisme que src/scene/maps/sky.ts),
                                                                                      rendus 832x384 et 1600x900 (vue de jeu, camera tournee de +90 et -90 degres) et
                                                                                      mesures avant/apres dans rendus/provisoire/stats_avant_apres.json
Rien de visuel n'est retenu : le panorama provisoire sert de reference de composition et de remplacant jusqu'a l'image generee."""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fond360 as F          # sans argument d'option : n'execute rien a l'import
import fond360_base as FB
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'render'
KEEP_TREES = 'keep=tree' in argv
OUTD = os.path.join(FB.OUT, 'rendus', 'provisoire')
PANOF = os.path.join(FB.OUT, 'pano', 'P_bake.webp')
GPU_MIPS = 4.0 / 3.0


def raise_moon():
    """Pour le bake seulement : la lune de la scene est a 5 deg d'elevation, cachee derriere les tours. On la remonte a ~15 deg et on la grossit x1,5 (meme azimut)."""
    o = bpy.data.objects.get('static_moon')
    if not o: return
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    for v in bm.verts: v.co = c + (v.co - c) * 1.5 + Vector((0, 0, 47.5))
    bm.to_mesh(me); bm.free()
    for m in me.materials:      # la lune est un disque de la feuille decals, eclaire comme un decor : de nuit elle sort brune ; on la rend emissive (couleur de l'image)
        if not (m and m.node_tree): continue
        tex = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'), None); bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if tex and bsdf:
            m.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color']); bsdf.inputs['Emission Strength'].default_value = 1.6


def run_bake():
    PD = FB.load_pd(); ns = FB.build_scene(PD)
    raise_moon()
    # bouchon de sol : le sol exterieur a un trou (bassin + plage) ; on le comble d'un disque couleur d'asphalte (la rue) pour que le panorama n'ait pas de vide sous l'horizon (reference 3:2 lisible)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=40.0, segments=48); me = bpy.data.meshes.new('plug'); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new('plug_mat'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission')
    e_.inputs['Color'].default_value = F.srgb('#454D6E'); e_.inputs['Strength'].default_value = 0.9; nt.links.new(e_.outputs[0], o_.inputs[0]); me.materials.append(m)
    ob = bpy.data.objects.new('static_plug_sol', me); ob.location = (0, 0, -0.03); bpy.context.scene.collection.objects.link(ob)
    keep = {'far'} | ({'tree'} if KEEP_TREES else set())
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and not (F.cls(o) in keep or o.name in ('static_ground_outer', 'static_plug_sol')): o.hide_render = True
    ns['setup_render'](2048, 2048, samples=64)
    from mathutils import Matrix
    odir = os.path.join(FB.OUT, 'pano', 'faces_P'); os.makedirs(odir, exist_ok=True)
    faces = dict(px=((1, 0, 0), (0, 0, 1)), nx=((-1, 0, 0), (0, 0, 1)), py=((0, 1, 0), (0, 0, 1)), ny=((0, -1, 0), (0, 0, 1)), pz=((0, 0, 1), (0, 1, 0)), nz=((0, 0, -1), (0, 1, 0)))
    sc = bpy.context.scene
    for k, (f, u) in faces.items():
        f = Vector(f); u = Vector(u); r = f.cross(u); rot = Matrix((r, u, -f)).transposed()
        cd = bpy.data.cameras.new('bk_' + k); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(94); cd.clip_end = 600; cd.clip_start = 0.1
        ob = bpy.data.objects.new('bk_' + k, cd); sc.collection.objects.link(ob); ob.location = (0, 0, F.EYE); ob.rotation_euler = rot.to_euler()
        sc.camera = ob; sc.render.resolution_x = 2048; sc.render.resolution_y = 2048; sc.render.filepath = os.path.join(odir, k + '.png'); bpy.ops.render.render(write_still=True)
    print('BAKE FINI', odir)


def gpu_mb(px, compressed): return px * (1.0 if compressed else 4.0) * GPU_MIPS / 1e6


def run_render():
    PD = FB.load_pd(); ns = FB.build_scene(PD)
    ns['setup_render'](832, 384)
    avant = F.scene_stats(ns); avant.pop('scene_images', None) if False else None
    remove = ['far', 'giant'] + ([] if KEEP_TREES else ['tree'])
    n = F.remove(remove); F.crop_ground(F.GROUND_RECT)
    caps = json.load(open(os.path.join(FB.OUT, 'pano', 'caps.json')))
    w, h = F.img_size(PANOF)
    F.pano_cylinder('pano_P', PANOF, F.RAYON, w, h, caps['P_horizon'], phi0=math.radians(caps['phi0_deg']), color_top=caps['P_top'], color_bot=caps['P_bot'])
    apres = F.scene_stats(ns)
    pano_px = w * h; pano_bytes = os.path.getsize(PANOF)
    res = dict(objets_retires=n, avant=avant, apres=apres, pano=dict(W=w, H=h, px=pano_px, webp_octets=pano_bytes, appels_de_dessin=3, materiaux=3))
    for k, s in (('avant', avant), ('apres', apres)):
        extra = pano_px if k == 'apres' else 0
        res[k + '_memoire'] = dict(px_total=s['scene_img_px'] + extra, gpu_rgba8_Mo=round(gpu_mb(s['scene_img_px'] + extra, False), 1), gpu_compresse_8bpp_Mo=round(gpu_mb(s['scene_img_px'] + extra, True), 1))
    res['apres']['draw_calls_total'] = apres['draw_calls_scene'] + 3; res['apres']['materials_total'] = apres['materials_scene'] + 3
    os.makedirs(OUTD, exist_ok=True)
    json.dump(res, open(os.path.join(OUTD, 'stats_avant_apres.json'), 'w'), indent=1)
    P, O = F.cams_pts(ns)
    hero, charger = F.setup_fighters(PD, ns, P, O)
    sc = bpy.context.scene
    for W, H in ((832, 384), (1600, 900)):
        for tag, rot in (('jeu', 0.0), ('rot+90', 90.0), ('rot-90', -90.0)):
            F.ROT = rot
            cams = F.build_cams(ns, W, H, '%s%d' % (tag, W)); cam = cams['rot90'] if rot else cams['jeu']
            ns['render'](cam, os.path.join(OUTD, '%s_%d.png' % (tag, W)), W, H)
    # raccord : camera au centre dirigee vers la couture (phi0), sans combattants
    F.raccord_view(ns, OUTD, hero)
    print('RENDER FINI', json.dumps({k: v for k, v in res.items() if k in ('objets_retires', 'avant_memoire', 'apres_memoire')}))


if MODE == 'bake': run_bake()
elif MODE == 'render': run_render()
