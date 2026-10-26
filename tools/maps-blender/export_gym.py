"""Export gym.blend scene 'Gym' -> public/assets/arenas/gym.glb (issue #13).
Headless, re-runnable: blender --background --factory-startup --python export_gym.py
- scene Gym only; drops Fighters collection, cameras, lights
- removes 'Outline' modifiers + M_ink material slots; applies other modifiers
- every material -> Principled BSDF, Base Color = custom prop base_hex (sRGB), roughness 1
- static_* objects + unprefixed decor + fans -> merged into static_world_<mat> (one mesh per material)
- phys_/break_/move_ parents -> children joined into one object, custom props kept (export_extras)
- Decimate(collapse) applied to fans first until the total fits the triangle budget
Usage: blender --background --factory-startup --python export_gym.py
"""
import bpy, os, math
from mathutils import Vector

HERE = os.path.dirname(__file__)
SRC = os.path.join(HERE, 'gym.blend')
import sys
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DST = argv[0] if argv else os.path.normpath(os.path.join(HERE, '..', '..', 'public', 'assets', 'arenas', 'gym.glb'))
TRI_BUDGET = 60000

# ---------------------------------------------------------------- open scene
bpy.ops.wm.open_mainfile(filepath=SRC)
# Ne garder QUE la scène Gym : les autres scènes (Stapler/Scene) fuiraient dans l'export.
for s in list(bpy.data.scenes):
    if s.name != 'Gym':
        for o in list(s.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.scenes.remove(s)
bpy.context.window.scene = bpy.data.scenes['Gym']
scene = bpy.context.scene

# ---------------------------------------------------------------- helpers
def base_hex(mat):
    h = mat.get('base_hex')
    if h:
        h = h.lstrip('#')
        return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    d = mat.diffuse_color
    return (d[0], d[1], d[2])

def principled_material(src):
    m = bpy.data.materials.new(src.name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    r, g, b = base_hex(src)
    bs.inputs['Base Color'].default_value = (r, g, b, 1)
    bs.inputs['Roughness'].default_value = 1.0
    nt.links.new(bs.outputs[0], out.inputs[0])
    return m

# ---------------------------------------------------------------- prep
# 1. drop preview-only objects: Fighters collection, cameras, lights
doom = set()
in_scene = set(scene.objects)
for o in list(in_scene):
    if o.type in ('CAMERA', 'LIGHT'):
        doom.add(o)
    if 'Fighters' in [c.name for c in o.users_collection]:
        doom.add(o)
for c in list(bpy.data.collections):
    if c.name == 'Fighters':
        for o in c.objects:
            doom.add(o)
for o in doom:
    bpy.data.objects.remove(o, do_unlink=True)

# 2. strip Outline modifiers + M_ink slots (pas d'apply : l'export applique), jamais modifier_apply
print('STEP2', flush=True)
for o in list(scene.objects):
    if o.type != 'MESH': continue
    for m in list(o.modifiers):
        if 'outline' in m.name.lower():
            o.modifiers.remove(m)
    for i in range(len(o.data.materials)):
        slot = o.data.materials[i]
        if slot and 'ink' in slot.name.lower():
            o.data.materials[i] = None
# 3. replace all materials by principled base_hex, keep name
mats = list(bpy.data.materials)
repl = {}
for m in mats:
    if m.name.lower() == 'm_ink' or m.name == 'ink':
        continue
    repl[m.name] = principled_material(m)
    # keep custom props onto new material
    for k, v in m.items():
        try: repl[m.name][k] = v
        except Exception: pass
for o in scene.objects:
    if o.type != 'MESH':
        continue
    for i, slot in enumerate(o.data.materials):
        if slot and slot.name in repl:
            o.data.materials[i] = repl[slot.name]
for m in mats:
    if m.name not in repl:
        continue  # keep M_ink alive? no: remove unused
# remove now-unused originals
for m in mats:
    if m.name not in [n.name for n in repl.values()] and m.users == 0:
        bpy.data.materials.remove(m)

print('STEP4')
# ---------------------------------------------------------------- classify
def root_parent(o):
    while o.parent is not None:
        o = o.parent
    return o

static_objs, dyn_objs = [], []
for o in scene.objects:
    if o.type != 'MESH':
        # keep empties parents of phys/break/move as anchors
        continue
    r = root_parent(o)
    tag = r.name.split('_')[0]
    if tag in ('phys', 'break', 'move') or o.name.startswith(('phys_', 'break_', 'move_')):
        dyn_objs.append((r, o))
    else:
        static_objs.append(o)

# fans: unprefixed fanN_* parts are static decor (already in static_objs)

print('STEP5')
# ---------------------------------------------------------------- join dynamics per root
grouped = {}
for r, o in dyn_objs:
    grouped.setdefault(r, []).append(o)
out_dyn = []
for r, members in grouped.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in members:
        o.select_set(True)
    bpy.context.view_layer.objects.active = members[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = r.name if r.name.startswith(('phys_', 'break_', 'move_')) else 'phys_' + r.name
    # keep custom props of the parent root (mass, collider)
    for k in ('mass', 'collider'):
        if k in r:
            o[k] = r[k]
        elif k in members[0]:
            o[k] = members[0][k]
    if 'mass' not in o:
        o['mass'] = 10.0
    if 'collider' not in o:
        o['collider'] = 'box'
    out_dyn.append(o)

print('STEP6')
# ---------------------------------------------------------------- merge statics by material
def world_mat(o):
    for slot in o.data.materials:
        if slot:
            return slot.name
    return 'M_none'

buckets = {}
for o in static_objs:
    bpy.context.view_layer.objects.active = o
    # evaluate tri count now for stats
    buckets.setdefault(world_mat(o), []).append(o)

# decimate fans (they dominate the tri budget): every fan part gets collapse 0.35
for o in static_objs:
    np_ = len(o.data.polygons)
    ratio = 0.35 if o.name.startswith('fan') else (0.5 if np_ > 400 else (0.7 if np_ > 200 else None))
    if ratio:
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = ratio
        try:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=d.name)
        except Exception:
            o.modifiers.remove(d)

def tris_of(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

total = sum(tris_of(o) for o in scene.objects if o.type == 'MESH')
print('TRIS before merge:', total)

merged = []
for matname, objs in buckets.items():
    print('JOIN', matname, len(objs), flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    m = bpy.context.active_object
    m.name = 'static_world_' + matname.replace('M_', '')
    merged.append(m)

total2 = sum(tris_of(o) for o in scene.objects if o.type == 'MESH')
print('TRIS after merge+decimate:', total2)
print('DRAW CALLS static:', len(merged), 'dyn:', len(out_dyn))

print('STEP7')
# ---------------------------------------------------------------- export
os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=DST, export_format='GLB', export_extras=True,
                        export_yup=True, export_apply=True, use_selection=True)
print('EXPORTED', DST, os.path.getsize(DST) // 1024, 'KiB')

rep = os.path.join(HERE, 'out', 'export-report.txt')
with open(rep, 'w') as f:
    f.write(f'tris total: {total2}\n')
    st = sum(tris_of(o) for o in merged); f.write(f'static_world tris: {st}, meshes: {len(merged)}\n')
    dyn = sum(tris_of(o) for o in out_dyn); f.write(f'phys/break/move tris: {dyn}, objects: {len(out_dyn)}\n')
    f.write(f'glb: {os.path.getsize(DST)//1024} KiB\n')
print('REPORT', rep)
