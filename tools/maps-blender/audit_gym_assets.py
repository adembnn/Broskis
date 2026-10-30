"""Audit des assets 3D du gymnase (lecture seule : ne modifie ni la scene ni les textures).
Lancer : blender -b --factory-startup --python audit_gym_assets.py -- inv|game|close
Sorties : reports/arenes-v1/assets-3d/gymnase/{objets.json,inventaire/*.png,jeu/*.png,gros-plans/*.png}
"""
import os, sys, math, json
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = args[0] if args else 'inv'
import gym3
from gym3 import *
from char_lib import character, place_char
OUTD = os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'gymnase')
for d in ('inventaire', 'jeu', 'gros-plans'): os.makedirs(os.path.join(OUTD, d), exist_ok=True)
BIG = {'terrain': ((9, 0, 6), (-3, 4, 4)), 'floor_decals': ((9, 0, 6), (-3, 4, 4)), 'wall_dressing': ((-18, 2.5, -8.4), (7, 3, 3)), 'ring_structure': ((8, 0.8, 6.2), (3, 2.5, 4)),
       'ring_posts': ((7.7, 2.2, 7.7), (3, 1.5, 3.5)), 'ring_ropes': ((7.7, 1.8, 0), (4, 1.5, 3)), 'ring_rig': ((9, 6, 0), (-1, -3, 8)), 'roof': ((0, 8, 0), (0, -6, 9)), 'ceiling': ((0, 9, 0), (0, -8, 9)),
       'stage': ((0, 2, 13.5), (3, 3, -7)), 'bleachers': ((-5, 1.5, -12), (1, 3, 5)), 'fans_cardboard': ((-4, 2.6, -12.5), (1, 2, 6)), 'set_dressing': ((16, 3, 11), (-5, 2, -3)),
       'judges_table': None}


def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def tris_of(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    me.calc_loop_triangles(); n = len(me.loop_triangles); e.to_mesh_clear(); return n


def info(o):
    mats = []
    for m in o.data.materials:
        if not m: continue
        imgs = sorted({n.image.name for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}) if m.use_nodes else []
        emis = any(n.bl_idname == 'ShaderNodeEmission' for n in m.node_tree.nodes) if m.use_nodes else False
        mats.append({'mat': m.name, 'images': imgs, 'emissif': emis})
    uvs = [u.name for u in o.data.uv_layers]
    return {'name': o.name, 'collection': o.users_collection[0].name if o.users_collection else '', 'tris': tris_of(o), 'verts': len(o.data.vertices),
            'mods': [m.type for m in o.modifiers], 'materials': mats, 'uv': uvs, 'mass': o.get('mass'), 'collider': o.get('collider'),
            'dims_m': [round(x, 3) for x in o.dimensions], 'loc': [round(x, 2) for x in o.matrix_world.translation], 'parent': o.parent.name if o.parent else None}


def build_all():
    build_scene()
    chars = [character('knight', '#AF430B', 1.8, 'idle'), character('rogue_hooded', '#1F78C8', 1.65, 'run', 6), character('barbarian', '#2B3A9E', 2.25, 'idle'), character('mage', '#0A5C99', 1.6, 'cast', 4)]
    for m_ in bpy.data.materials:
        if m_.name == 'M_props': m_.use_backface_culling = True
    return chars


def groups_of(chars):
    cnames = ['perso_hero_knight', 'perso_bot_rogue', 'perso_bot_barbarian', 'perso_bot_mage']
    for k, ch in enumerate(chars): place_char(ch, (-6 + 3 * k, 0, 17), (0, 0)); ch.hide_render = True
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name != 'Fighters' and o.parent is None]
    groups = [(o.name, [o]) for o in sorted(meshes, key=lambda o: o.name)]
    for nm, ch in zip(cnames, chars): groups.append((nm, [ch] + list(ch.children)))
    return groups


def cam_for(name, objs, variant=0):
    base = name.split('_', 1)[1] if name.split('_')[0] in ('static', 'phys', 'break', 'move') else name
    big = next((v for k, v in BIG.items() if base == k or base.startswith(k)), 'auto')
    if big and big != 'auto':
        foc, off = big; f_ = Vector(G(*foc)); cam_p = f_ + Vector(G(*off)) - Vector(G(0, 0, 0))
        if variant: cam_p = f_ + Vector((-(cam_p - f_).x, -(cam_p - f_).y, (cam_p - f_).z * 0.8))
    else:
        los = [bbox(o) for o in objs if o.type in ('MESH', 'EMPTY')]
        lo = Vector((min(b[0].x for b in los), min(b[0].y for b in los), min(b[0].z for b in los))); hi = Vector((max(b[1].x for b in los), max(b[1].y for b in los), max(b[1].z for b in los)))
        f_ = (lo + hi) / 2; r = max((hi - lo).length / 2, 0.3); d = r / math.sin(math.radians(17)) * 1.05
        ang = 0.9 + (math.pi if variant else 0)
        cam_p = f_ + Vector((math.cos(ang), -math.sin(ang), 0)) * d * 0.88 + Vector((0, 0, d * (0.45 if not variant else 0.2)))
        if name.startswith('perso_'):
            cam_p = f_ + Vector((1.0, -0.2, 0)) * d * 0.9 + Vector((0, 0, d * 0.3))
            if variant: cam_p = f_ + Vector((-1.0, 0.2, 0)) * d * 0.9 + Vector((0, 0, d * 0.3))
    return f_, cam_p


def run_inv():
    chars = build_all(); groups = groups_of(chars)
    allobjs = [o for o in bpy.data.objects if o.type == 'MESH']
    data = []
    for nm, objs in groups:
        rows = [info(o) for o in objs if o.type == 'MESH'] + [info(c) for o in objs for c in o.children if c.type == 'MESH' and c not in objs]
        data.append({'groupe': nm, 'tris_total': sum(r['tris'] for r in rows), 'parts': rows})
    json.dump(data, open(os.path.join(OUTD, 'objets.json'), 'w'), indent=1)
    sc = bpy.context.scene; setup_render(768, 768, samples=48)
    for idx, (name, objs) in enumerate(groups):
        for o in allobjs: o.hide_render = True
        for o in objs:
            o.hide_render = False
            for c in o.children: c.hide_render = False
        for variant in (0, 1):
            if variant and name.startswith('static_wallpanel'): continue
            f_, cam_p = cam_for(name, objs, variant)
            cam = make_cam('cam_inv', cam_p, f_, 768, 768, 40); cam.data.clip_start = 0.05
            sc.camera = cam; sc.render.filepath = os.path.join(OUTD, 'inventaire', f'{idx:02d}_{name}{"_B" if variant else ""}.png'); bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
    print('inventaire', len(groups))


def setup_game(chars):
    rim = light('rim', 'SPOT', (0, 0, 8), RIM, (1.0, 0.92, 0.8), size=0.4, spot=50, blend=0.6, shadow=False)
    key = light('hero_key', 'SPOT', (0, 0, 8), KEY, (1.0, 0.95, 0.88), size=0.5, spot=30, blend=0.7, shadow=False)
    return rim, key


def show(r, on):
    r.hide_render = not on
    for c in r.children: c.hide_render = not on


def fight(chars, rim, key, P, O):
    hero, charger, heavy, shooter = chars
    for r in chars: show(r, False)
    show(hero, True); show(charger, True)
    place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
    dv = Vector((O[0] - P[0], 0, O[2] - P[2])); dv.normalize(); rp_ = Vector(O) + dv * 3.2; rim.location = G(rp_.x, O[1] + 3.8, rp_.z)
    rim.rotation_euler = (Vector(G((P[0] + O[0]) / 2, P[1] + 1.0, (P[2] + O[2]) / 2)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    kp = Vector(P) - dv * 4.0; key.location = G(kp.x, P[1] + 5.2, kp.z); key.rotation_euler = (Vector(G(P[0], P[1] + 1.0, P[2])) - key.location).to_track_quat('-Z', 'Y').to_euler()


def run_game():
    chars = build_all(); rim, key = setup_game(chars)
    shots = [('g1_ring', (0.0, RING_Y, -4.0), (-1.2, RING_Y, 4.4)),
             ('g2_est', (11.4, 0.0, 0.6), (8.6, 0.0, -1.6)),
             ('g3_couloir', (-10.6, 0.0, -9.2), (-4.2, 0.0, -9.6)),
             ('g4_scene', (7.4, 0.0, 11.6), (1.0, STAGE_Y, 13.6)),
             ('g5_ouest', (-11.0, 0.0, 3.0), (-8.0, 0.0, 8.0)),
             ('g6_ring_sud', (3.0, RING_Y, 5.5), (-3.0, RING_Y, -3.5)),
             ('g7_gradins_nord', (-4.0, 0.0, -9.0), (2.0, 0.0, -5.0)),
             ('g8_coin_ring', (6.0, RING_Y, 6.0), (0.0, RING_Y, 0.0))]
    sel = args[1:]
    for nm, P, O in shots:
        if sel and nm not in sel: continue
        fight(chars, rim, key, P, O)
        for (W_, H_, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
            c = game_cam('cam_' + nm + suf, P, O, W_, H_)
            render(c, os.path.join(OUTD, 'jeu', f'{nm}{suf}.png'), W_, H_)
    print('jeu fini')


def run_close():
    chars = build_all(); rim, key = setup_game(chars)
    hero, charger, heavy, shooter = chars
    for r in chars: show(r, False)
    spec = json.load(open(os.path.join(OUTD, 'gros-plans.json')))
    sel = args[1:]
    for s in spec:
        if sel and s['nom'] not in sel: continue
        for r in chars: show(r, False)
        ch = {'hero': hero, 'charger': charger, 'heavy': heavy, 'shooter': shooter}
        for k, v in (s.get('persos') or {}).items():
            show(ch[k], True); place_char(ch[k], tuple(v['pos']), tuple(v['face']))
        if s.get('persos'):
            hp = s['persos'].get('hero', next(iter(s['persos'].values())))['pos']
            rim.location = G(hp[0] + 2, hp[1] + 3.8, hp[2] + 2); rim.rotation_euler = (Vector(G(hp[0], hp[1] + 1, hp[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
            key.location = G(hp[0] - 2, hp[1] + 5.2, hp[2] - 3); key.rotation_euler = (Vector(G(hp[0], hp[1] + 1, hp[2])) - key.location).to_track_quat('-Z', 'Y').to_euler()
        W_, H_ = s.get('res', [1600, 900])
        c = make_cam('cam_' + s['nom'], G(*s['cam']), G(*s['look']), W_, H_, s.get('fov', 45))
        render(c, os.path.join(OUTD, 'gros-plans', s['nom'] + '.png'), W_, H_)
    print('gros plans', len(spec))


{'inv': run_inv, 'game': run_game, 'close': run_close}[MODE]()
