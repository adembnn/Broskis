"""Export a Blender Gym scene to public/assets/arenas/gym.glb (issue #13).
Headless, re-runnable. Vertex-coloured: every face gets its material's base_hex in COLOR_0,
then ALL static geometry merges into ONE mesh 'static_world' with ONE shared white material.
phys_/break_/move_ roots -> one mesh each, same vertex-colour trick, same shared material,
custom props (mass, collider) kept. Output: 1 draw call per node, engine-side MeshToonMaterial
with vertexColors:true.

Usage (arguments after Blender's `--`):
  blender --background --python export_gym.py -- [destination.glb]
blender --background --python tools/maps-blender/export_gym.py -- --source tools/maps-blender/gym-mcp-copy-2026-10-27.blend [destination.glb]

Without --source, the saved ticket copy is preferred when present; otherwise the canonical
gym.blend beside this script remains the default. A positional destination remains supported.
"""
import argparse
import bpy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORKING_COPY = os.path.join(HERE, 'gym-mcp-copy-2026-10-27.blend')
DEFAULT_SRC = WORKING_COPY if os.path.isfile(WORKING_COPY) else os.path.join(HERE, 'gym.blend')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
parser = argparse.ArgumentParser(description='Export the Millbrook Gym Blender scene as GLB.')
parser.add_argument('--source', default=DEFAULT_SRC,
                    help='source .blend file (default: saved ticket copy when present, else gym.blend)')
parser.add_argument('destination', nargs='?',
                    default=os.path.join(HERE, '..', '..', 'public', 'assets', 'arenas', 'gym.glb'),
                    help='destination .glb (default: public/assets/arenas/gym.glb)')
args = parser.parse_args(argv)
SRC = os.path.abspath(args.source)
DST = os.path.abspath(args.destination)
REPORT = os.path.join(HERE, 'out', 'export-report.txt')

if not os.path.isfile(SRC):
    raise FileNotFoundError(f'Blender source file not found: {SRC}')
if os.path.normcase(SRC) == os.path.normcase(DST):
    raise ValueError('Destination must not overwrite the source .blend file.')
if not DST.lower().endswith('.glb'):
    raise ValueError(f'Destination must be a .glb file: {DST}')

bpy.ops.wm.open_mainfile(filepath=SRC)
for s in list(bpy.data.scenes):
    if s.name != 'Gym':
        bpy.data.scenes.remove(s)
bpy.context.window.scene = bpy.data.scenes['Gym']
scene = bpy.context.scene

# Réparations des pièces interactives (position comptée deux fois, gradin mobile en tronçons) : gym_fix.py
sys.path.insert(0, HERE)
import gym_fix
gym_fix.apply(scene)

# ---------------------------------------------------------------- cleanup
doom = [o for o in scene.objects if o.type in ('CAMERA', 'LIGHT')
        or 'Fighters' in [c.name for c in o.users_collection]]
for o in doom:
    bpy.data.objects.remove(o, do_unlink=True)

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def base_rgb(mat):
    h = mat.get('base_hex')
    if h:
        h = h.lstrip('#')
        rgb = tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    else:
        d = mat.diffuse_color
        rgb = (d[0] ** (1 / 2.2), d[1] ** (1 / 2.2), d[2] ** (1 / 2.2))
    return tuple(srgb_to_lin(v) for v in rgb) + (1.0,)

# colour per polygon + strip ink/outline
for o in list(scene.objects):
    if o.type != 'MESH':
        continue
    for m in list(o.modifiers):
        if 'outline' in m.name.lower():
            o.modifiers.remove(m)
    mats = list(o.data.materials)
    colors = [base_rgb(m) if m else (1, 1, 1, 1) for m in mats]
    if not colors:
        colors = [(1, 1, 1, 1)]
    attr = o.data.color_attributes.new('COLOR_0', 'FLOAT_COLOR', 'CORNER')
    o.data.calc_loop_triangles()
    for poly in o.data.polygons:
        c = colors[min(poly.material_index, len(colors) - 1)]
        for li in poly.loop_indices:
            attr.data[li].color = c
    # single white shared material for everyone
    o.data.materials.clear()

white = bpy.data.materials.new('M_white')
white.use_nodes = True
nt = white.node_tree
p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if p is None:
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'COLOR_0'
nt.links.new(vc.outputs['Color'], p.inputs['Base Color'])
p.inputs['Roughness'].default_value = 1.0
for m in list(bpy.data.materials):
    if m != white and m.users == 0:
        bpy.data.materials.remove(m)

def root_parent(o):
    while o.parent is not None:
        o = o.parent
    return o

static_objs, grouped = [], {}
for o in scene.objects:
    if o.type != 'MESH':
        continue
    r = root_parent(o)
    if r.name.startswith(('phys_', 'break_', 'move_')) or o.name.startswith(('phys_', 'break_', 'move_')):
        grouped.setdefault(r, []).append(o)
    else:
        static_objs.append(o)

def tris(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)

# join dynamics per root -> one mesh each
out_dyn = []
for r, members in grouped.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in members:
        o.select_set(True)
    bpy.context.view_layer.objects.active = members[0]
    bpy.ops.object.join()
    j = bpy.context.active_object
    j.name = r.name if r.name.startswith(('phys_', 'break_', 'move_')) else 'phys_' + r.name
    for k in ('mass', 'collider'):
        if k in r:
            j[k] = r[k]
    j['mass'] = j.get('mass', 10.0)
    j['collider'] = j.get('collider', 'box')
    j.data.materials.append(white)
    out_dyn.append(j)

# merge ALL statics into one
bpy.ops.object.select_all(action='DESELECT')
for o in static_objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = static_objs[0]
bpy.ops.object.join()
world = bpy.context.active_object
world.name = 'static_world'
world.data.materials.append(white)

st = tris(world); dt = sum(tris(o) for o in out_dyn)
rep = (f'tris static_world: {st}\ntris dyn ({len(out_dyn)} objs): {dt}\ntris total: {st + dt}\n'
       f'static draw calls: 1 (1 mesh, 1 material)\n')
print(rep)
os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=DST, export_format='GLB', export_extras=True,
                        export_yup=True, export_apply=True, use_selection=True)
size = os.path.getsize(DST) // 1024
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, 'w') as f:
    f.write(rep + f'glb: {size} KiB\n')
print('EXPORTED', DST, size, 'KiB')
