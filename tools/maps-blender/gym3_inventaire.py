"""Inventaire en gros plan de chaque objet distinct du gymnase (un rendu 768x768 par objet, sous la lumiere du jeu, les autres objets masques) + planche etiquetee.
Lancer : blender -b --factory-startup --python gym3_inventaire.py -- AVANT|APRES        puis  python gym3_inventaire.py planche AVANT|APRES   (python systeme, Pillow)
Sorties : reports/arenes-v1/gymnase/inventaire/<TAG>/NN_nom.png et reports/arenes-v1/gymnase/inventaire-<TAG>.png
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
if 'planche' in sys.argv[:3] and 'bpy' not in sys.modules:
    from PIL import Image, ImageDraw
    tag = sys.argv[sys.argv.index('planche') + 1]; d = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase', 'inventaire', tag)
    files = sorted(f for f in os.listdir(d) if f.endswith('.png')); cols = 8; T = 320; rows = (len(files) + cols - 1) // cols
    W = Image.new('RGB', (cols * T, rows * (T + 18)), (27, 23, 53)); dr = ImageDraw.Draw(W)
    for k, f in enumerate(files):
        im = Image.open(os.path.join(d, f)).convert('RGB').resize((T, T), Image.LANCZOS); x, y = (k % cols) * T, (k // cols) * (T + 18)
        W.paste(im, (x, y + 18)); dr.text((x + 4, y + 3), f[:-4], fill=(250, 240, 210))
    W.save(os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase', f'inventaire-{tag}.png')); print('planche', len(files)); sys.exit(0)

import bpy, math, json
from mathutils import Vector
sys.argv = [sys.argv[0], '--'] + (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
TAG = next((a for a in sys.argv if a in ('AVANT', 'APRES')), 'APRES')
if HERE not in sys.path: sys.path.insert(0, HERE)
import gym3
from gym3 import *
from char_lib import character, place_char

# vues des grands objets : (point visee en repere jeu, decalage camera en repere jeu)
BIG = {'terrain': ((9, 0, 6), (-3, 4, 4)), 'floor_decals': ((9, 0, 6), (-3, 4, 4)), 'wall_dressing': ((-18, 2.5, -8.4), (7, 3, 3)), 'ring_structure': ((8, 0.8, 6.2), (3, 2.5, 4)),
       'ring_posts': ((7.7, 2.2, 7.7), (3, 1.5, 3.5)), 'ring_ropes': ((7.7, 1.8, 0), (4, 1.5, 3)), 'ring_rig': ((9, 6, 0), (-1, -3, 8)), 'roof': ((0, 8, 0), (0, -6, 9)), 'ceiling': ((0, 9, 0), (0, -8, 9)),
       'stage': ((0, 2, 13.5), (3, 3, -7)), 'bleachers': ((-5, 1.5, -12), (1, 3, 5)), 'fans_cardboard': ((-4, 2.6, -12.5), (1, 2, 6)), 'set_dressing': ((16, 3, 11), (-5, 2, -3)),
       'judges_table': None}

def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi

def run():
    build_scene()
    chars = [character('knight', '#AF430B', 1.8, 'idle'), character('rogue_hooded', '#1F78C8', 1.65, 'run', 6), character('barbarian', '#2B3A9E', 2.25, 'idle'), character('mage', '#0A5C99', 1.6, 'cast', 4)]
    cnames = ['perso_hero_knight', 'perso_bot_rogue', 'perso_bot_barbarian', 'perso_bot_mage']
    for m_ in bpy.data.materials:
        if m_.name == 'M_props': m_.use_backface_culling = True
    for k, ch in enumerate(chars): place_char(ch, (-6 + 3 * k, 0, 17), (0, 0)); ch.hide_render = True
    # une lumiere de plus pour que les objets loin du ring soient eclaires comme en jeu (lumiere du sol)
    out = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase', 'inventaire', TAG); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name != 'Fighters' and o.parent is None]
    groups = [(o.name, [o]) for o in sorted(meshes, key=lambda o: o.name)]
    for nm, ch in zip(cnames, chars): groups.append((nm, [ch] + list(ch.children)))
    allobjs = [o for o in bpy.data.objects if o.type == 'MESH']
    sc = bpy.context.scene; setup_render(768, 768, samples=24)
    for idx, (name, objs) in enumerate(groups):
        for o in allobjs: o.hide_render = True
        for o in objs:
            o.hide_render = False
            for c in o.children: c.hide_render = False
        base = name.split('_', 1)[1] if name.split('_')[0] in ('static', 'phys', 'break', 'move') else name
        big = next((v for k, v in BIG.items() if base == k or base.startswith(k)), 'auto')
        if big and big != 'auto':
            foc, off = big; f_ = Vector(G(*foc)); cam_p = f_ + Vector(G(*off)) - Vector(G(0, 0, 0))
        else:
            los = [bbox(o) for o in objs if o.type == 'MESH' or o.type == 'EMPTY']
            lo = Vector((min(b[0].x for b in los), min(b[0].y for b in los), min(b[0].z for b in los))); hi = Vector((max(b[1].x for b in los), max(b[1].y for b in los), max(b[1].z for b in los)))
            f_ = (lo + hi) / 2; r = max((hi - lo).length / 2, 0.3); d = r / math.sin(math.radians(17)) * 1.05
            cam_p = f_ + Vector((math.cos(0.9), -math.sin(0.9), 0)) * d * 0.88 + Vector((0, 0, d * 0.45))
            if name.startswith('perso_'): cam_p = f_ + Vector((1.0, -0.2, 0)) * d * 0.9 + Vector((0, 0, d * 0.3))
        cam = make_cam('cam_inv', cam_p, f_, 768, 768, 40); cam.data.clip_start = 0.05
        sc.camera = cam; sc.render.filepath = os.path.join(out, f'{idx:02d}_{name}.png'); bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
    print('inventaire', TAG, len(groups))

run()
