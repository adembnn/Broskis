"""Contact sheet for a pack folder: imports every model, lays out a grid with name labels,
renders one 1600x900 EEVEE image per pack to tools/maps-blender/out/sheet-<pack>.png.
Usage: blender --background --factory-startup --python contact_sheet.py -- <packdir> [outname]
Prints per model: triangles + bounding-box size (m).
"""
import bpy, os, sys, math, glob
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PACK = argv[0] if argv else os.path.join(os.path.dirname(__file__), 'packs', 'polyfork-school')
NAME = argv[1] if len(argv) > 1 else os.path.basename(PACK.rstrip('/\\'))
OUTDIR = os.path.join(os.path.dirname(__file__), 'out')
os.makedirs(OUTDIR, exist_ok=True)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

files = sorted([f for f in glob.glob(PACK + '/**/*.*', recursive=True) if f.lower().endswith(('.glb', '.gltf', '.fbx', '.obj'))])
print('IMPORT', len(files), 'models from', PACK)

COLS = 10
GAP = 2.4
entries = []
for i, f in enumerate(files):
    before = set(bpy.data.objects)
    try:
        if f.lower().endswith(('.glb', '.gltf')):
            bpy.ops.import_scene.gltf(filepath=f)
        elif f.lower().endswith('.fbx'):
            bpy.ops.import_scene.fbx(filepath=f)
        else:
            bpy.ops.wm.obj_import(filepath=f)
    except Exception as e:
        print('SKIP', os.path.basename(f), e)
        continue
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    if not meshes:
        continue
    # bounding box of all new meshes
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3); tris = 0
    for o in meshes:
        tris += len(o.data.polygons)
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    col, row = i % COLS, i // COLS
    x0, y0 = col * GAP, -row * GAP
    dx = (mn.x + mx.x) / 2 - x0; dz = mn.z
    for o in new:
        o.location.x -= dx; o.location.z -= dz; o.location.y -= (mn.y + mx.y) / 2 - y0
    # name label (text object, flat, small)
    bpy.ops.object.text_add(location=(x0 - 1.0, y0 + 1.0, 0.01), rotation=(0, 0, 0))
    t = bpy.context.active_object; t.name = 'label'; t.data.body = os.path.basename(f).split('.')[0].replace('-', ' ')[:18]
    t.data.size = 0.22; t.data.align_x = 'CENTER'
    entries.append((os.path.basename(f), tris, tuple(mx - mn)))
    print(f'{os.path.basename(f):50s} tris={tris:5d} size={[round(v,2) for v in (mx-mn)]}')

# ground + lights + camera framing the grid
bpy.ops.mesh.primitive_plane_add(size=COLS * GAP + 40, location=(COLS * GAP / 2 - GAP / 2, -len(files) / COLS * GAP / 2, -0.01))
gp = bpy.context.active_object
gm = bpy.data.materials.new('ground'); gm.diffuse_color = (0.28, 0.28, 0.28, 1)
gp.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20))
s = bpy.context.active_object; s.data.energy = 3; s.data.angle = 0.4; s.rotation_euler = (math.radians(35), 0, math.radians(-25))
bpy.ops.object.light_add(type='AREA', location=(0, -4, 16))
a = bpy.context.active_object; a.data.energy = 1200; a.data.size = 20
bpy.data.worlds['World'].use_nodes = True
bpy.data.worlds['World'].node_tree.nodes['Background'].inputs[0].default_value = (0.16, 0.16, 0.18, 1)

rows = math.ceil(len(entries) / COLS)
cx = COLS * GAP / 2 - GAP / 2; cy = -rows * GAP / 2 + GAP / 2
dist = max(COLS, rows) * GAP * 1.35
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd)
bpy.context.collection.objects.link(cam)
cam.location = (cx, cy + dist * 0.55, dist)
d = Vector((cx, cy, 0)) - Vector(cam.location)
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cd.lens = 35
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1600; sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.camera = cam
sc.view_settings.view_transform = 'Standard'
sc.render.filepath = os.path.join(OUTDIR, 'sheet-' + NAME + '.png')
bpy.ops.render.render(write_still=True)
print('SAVED', sc.render.filepath)
