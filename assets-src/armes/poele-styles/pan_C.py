"""Direction C: screen-print poster, 2 inks. Run: blender -b -P pan_C.py -- <workdir>
Flat pass uses ink codes: R = red ink, B = blue ink, G = 'tint' region (interior, gets a halftone tint)."""
import os, sys, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pan_common import *
from mathutils import Matrix, Vector

workdir = args()[0]
os.makedirs(workdir, exist_ok=True)
clean_scene()
MATS = ['ext', 'int', 'rim', 'han', 'band', 'paper', 'ptxt', 'pred']
mats = make_materials(MATS)
hull_mat = make_hull_material()

ctrl = [(0, 0), (0.11, 0), (0.17, 0.012), (0.203, 0.055), (0.21, 0.09),
        (0.182, 0.094), (0.166, 0.058), (0.124, 0.03), (0.06, 0.025), (0, 0.025)]
tags = ['ext', 'ext', 'ext', 'ext', 'rim', 'int', 'int', 'int', 'int']
pts, tg = chaikin(ctrl, tags, 2)
bowl = lathe(pts, tg, 28, 'y')

hctrl = [(0, 0.185), (0.03, 0.185), (0.03, 0.25), (0.028, 0.36), (0.045, 0.405), (0.043, 0.445), (0.02, 0.47), (0, 0.475)]
hp, ht = chaikin(hctrl, ['han'] * (len(hctrl) - 1), 2)
handle = lathe(hp, ht, 14, 'x')
sleeve = lathe(*chaikin([(0, 0.285), (0.037, 0.285), (0.037, 0.33), (0, 0.33)], ['band'] * 3, 1), 14, 'x', outline=False)
pivot = Vector((0.2, 0.06, 0))
R = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(6), 4, 'Z') @ Matrix.Translation(-pivot) @ Matrix.Translation((0, 0.048, 0))
xform(handle, R); xform(sleeve, R)
for P_ in (bowl, handle):
    P_['hull_t'] = 0.0085

# --- torn poster scrap lying on the bowl floor
fy = 0.025
rnd = random.Random(7)
poly = []
for i in range(14):
    a = 2 * math.pi * i / 14
    rr = 0.118 * (1 + rnd.uniform(-0.12, 0.12))
    poly.append((rr * math.cos(a) * 1.05, rr * math.sin(a) * 0.85))
rot = Matrix.Rotation(math.radians(-7), 4, 'Y')
patch = extruded_polygon(poly, fy - 0.001, 0.005, 'paper', outline=True)
patch['hull_t'] = 0.0035
xform(patch, Matrix.Translation((0, 0, 0.0)) @ rot)
# red band under the words
band = extruded_polygon([(-0.100, 0.044), (0.096, 0.040), (0.100, 0.066), (-0.094, 0.070)], fy + 0.003, 0.0015, 'pred', outline=False)
xform(band, rot)

# --- words (flat glyph meshes from a font)
font = bpy.data.fonts.load('C:/Windows/Fonts/impact.ttf')
def text_part(body, size, pos):
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body = body; cu.font = font; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.0; cu.resolution_u = 3; cu.fill_mode = 'FRONT'
    ob = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    P = new_part(False, False)
    M = Matrix.Translation(pos) @ rot @ Matrix.Rotation(math.radians(-90), 4, 'X')
    P['v'] = [tuple(M @ v.co) for v in me.vertices]
    for poly_ in me.polygons:
        P['f'].append(list(poly_.vertices)); P['m'].append('ptxt')
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob)
    return P
y_txt = fy + 0.0075
t1 = text_part('BOOKED', 0.052, (0, y_txt, -0.036))
t2 = text_part('TO LOSE', 0.042, (0, y_txt, 0.010))

parts = [bowl, handle, sleeve, patch, band, t1, t2]
obj, hobj = build_objects(parts, MATS, mats, 0.0085, 'pan_C')
tip = Vector((0.2, 0.06, 0)) + Matrix.Rotation(math.radians(6), 3, 'Z') @ Vector((0.14, 0.002, 0))
add_grip((tip.x, tip.y, tip.z), obj)
hobj.parent = obj
hobj.data.materials.append(hull_mat)

setup_scene()
CODE = {'ext': (1, 0, 0), 'int': (0, 1, 0), 'rim': (1, 0, 0), 'han': (0, 0, 1), 'band': (1, 0, 0),
        'paper': (0, 0, 0), 'ptxt': (0, 0, 1), 'pred': (1, 0, 0)}
passes = {'flat': {'palette': {k: (v[0], v[1], v[2], 1.0) for k, v in CODE.items()}, 'outline': (0, 0, 1, 1)}}
run_passes(workdir, 'C', mats, hull_mat, hobj, passes)
info = {'style': 'C', 'tris': tri_count(parts), 'tris_hull': tri_count(parts, only_outline=True),
        'objects': 1, 'materials': len(MATS)}
json.dump(info, open(os.path.join(workdir, 'C-info.json'), 'w'))
hobj.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pan-C.blend'))
print('DONE', info)
