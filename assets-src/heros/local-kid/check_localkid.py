"""Controle de la peau de The Local Kid sur TOUS les clips que le jeu joue : etirement des aretes (longueur posee / longueur au repos),
sommets sans poids, influences, noms d'os. Blender, sans rendu.

    blender -b --factory-startup --python check_localkid.py -- --glb _build/local-kid-worn.glb --out chemin.txt

Un poids qui tire se voit ici avant de se voir a l'ecran : une arete dont la longueur depasse x1,6 (ou tombe sous x0,5) est un poids a corriger.
Les pieces rigides (un seul os a 100 %) ne s'etirent jamais : elles sont comptees mais ne peuvent pas fausser le test.
"""
import bpy, os, sys, json, subprocess
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
GLB = opt('--glb', os.path.join(HERE, '_build', 'local-kid-worn.glb'))
OUT = opt('--out', os.path.join(HERE, '_build', 'etirement.txt'))
PACKS = os.path.join(REPO, 'public', 'assets', 'packs', 'animations')
CACHE = os.path.join(HERE, '_cache', 'packs')
# clips du moteur : les 13 du perso + ceux de animation/pack.ts (PACK_CLIPS) + saut en 3 temps
WANT = ['Throw', 'Ranged_1H_Aiming', 'Ranged_1H_Shoot', 'Melee_2H_Attack_Chop', 'Melee_Block', 'Melee_Blocking', 'Melee_Block_Hit', 'Melee_Block_Attack',
        'Melee_2H_Idle', 'Holding_A', 'Holding_B', 'Holding_C', 'Ranged_Magic_Raise', 'Ranged_Bow_Aiming_Idle', 'Use_Item', 'Interact', 'Death_B', 'Spawn_Air',
        'Running_A', 'Running_Strafe_Left', 'Running_Strafe_Right', 'Walking_Backwards', 'Dodge_Forward', 'Cheering', 'Jump_Start', 'Jump_Idle', 'Jump_Land',
        'Hit_A', 'Hit_B']

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
PREFIX = opt('--prefix', 'LocalKid')
SKIP = ('Sword', 'Shield', 'Helmet', 'Cape')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith(PREFIX) and not any(k in o.name for k in SKIP)]
own = {a.name for a in bpy.data.actions}
for f in sorted(os.listdir(PACKS)):
    if not f.endswith('.glb'):
        continue
    dst = os.path.join(CACHE, f)
    if not os.path.exists(dst):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(f'npx -y @gltf-transform/cli@4 copy "{os.path.join(PACKS, f)}" "{dst}"', shell=True, check=True)
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=dst)
    for o in set(bpy.context.scene.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
actions = [a for a in bpy.data.actions if a.name in own or a.name in WANT]
arm.animation_data_create()
for t in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(t)       # l'import cree des pistes NLA : elles fausseraient la pose


def pose(a, frame):
    arm.animation_data.action = a
    try:
        if a.slots:
            arm.animation_data.action_slot = a.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()


def eval_coords(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.array([v.co[:] for v in me.vertices], np.float64)
    ev.to_mesh_clear()
    return co


lines = []
# ---- structure
bones = {b.name for b in arm.data.bones}
need = ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'lowerarm.l', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r', 'foot.l', 'toes.l', 'root']
lines.append(f'os : {len(bones)} (Knight : 41) ; manquants parmi {len(need)} indispensables : {[b for b in need if b not in bones] or "aucun"}')
lines.append('clips du glb : ' + ', '.join(sorted(own)))
tris = 0
for o in meshes:
    me = o.data
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    nw = 0; over = 0; sums = []
    for v in me.vertices:
        ws = [g.weight for g in v.groups if g.weight > 1e-4]
        if not ws: nw += 1
        if len(ws) > 4: over += 1
        sums.append(sum(ws))
    lines.append(f'{o.name}: {len(me.vertices)} sommets, sans poids {nw}, plus de 4 influences {over}, somme des poids min {min(sums):.3f} max {max(sums):.3f}')
lines.append(f'triangles : {tris}')

# ---- etirement
rest = {}
arm.animation_data.action = None
arm.data.pose_position = 'REST'
bpy.context.view_layer.update()
for o in meshes:
    rest[o.name] = eval_coords(o)
arm.data.pose_position = 'POSE'
edges = {o.name: np.array([e.vertices[:] for e in o.data.edges]) for o in meshes}
worst_all = []
rows = []
for a in sorted(actions, key=lambda x: x.name):
    f0, f1 = a.frame_range
    frames = np.unique(np.linspace(f0, f1, 9).astype(int))
    mx, p99 = 0.0, 0.0; mn = 9.0; wv = None
    for fr in frames:
        pose(a, fr)
        for o in meshes:
            co = eval_coords(o); r0 = rest[o.name]; ed = edges[o.name]
            l0 = np.linalg.norm(r0[ed[:, 0]] - r0[ed[:, 1]], axis=1); l1 = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1)
            ok = l0 > 0.03          # aretes de plus de 3 cm de repos : les micro-aretes (pôles, calottes) font des rapports absurdes
            ratio = l1[ok] / l0[ok]
            if ratio.max() > mx:
                mx = ratio.max(); k = np.argmax(ratio); idx = np.nonzero(ok)[0][k]; wv = (o.name, int(fr), tuple(np.round(r0[ed[idx, 0]], 2)))
            mn = min(mn, np.percentile(ratio, 1)); p99 = max(p99, np.percentile(ratio, 99))
    rows.append((a.name, mx, mn, p99, wv))
rows.sort(key=lambda r: -r[1])
lines.append('')
lines.append('ETIREMENT (longueur posee / longueur au repos des aretes ; 9 images par clip ; alerte au-dessus de 1,6 ou sous 0,5)')
lines.append(f'{"clip":28s} {"max":>6s} {"min":>6s} {"p99":>6s}  arete la plus etiree (piece, image, position au repos)')
for n, mx, mn, p99, wv in rows:
    flag = ' <== ALERTE' if (mx > 1.6 or mn < 0.5) else ''
    lines.append(f'{n:28s} {mx:6.2f} {mn:6.2f} {p99:6.2f}  {wv}{flag}')
lines.append(f'\n{len(rows)} clips testes ; alertes : {sum(1 for r in rows if r[1] > 1.6 or r[2] < 0.5)}')
open(OUT, 'w', encoding='utf8').write('\n'.join(lines) + '\n')
json.dump({n: dict(max=float(mx), min=float(mn), p99=float(p99), where=str(wv)) for n, mx, mn, p99, wv in rows}, open(OUT.rsplit('.', 1)[0] + '.json', 'w'), indent=1)
print('\n'.join(lines[:14]))
print('...')
print('\n'.join(lines[-8:]))
sys.stdout.flush()
os._exit(0)
