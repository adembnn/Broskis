"""Direction A: Brawl Stars, thick ink. Run: blender -b -P pan_A.py -- <workdir>"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pan_common import *
from mathutils import Matrix, Vector

workdir = args()[0]
os.makedirs(workdir, exist_ok=True)
clean_scene()
MATS = ['ext', 'int', 'acc', 'lisere']
mats = make_materials(MATS)
hull_mat = make_hull_material()

# --- bowl: diameter 0.42 m, fat rounded rim
ctrl = [(0, 0), (0.11, 0), (0.17, 0.014), (0.205, 0.058), (0.213, 0.094),
        (0.178, 0.1), (0.163, 0.06), (0.122, 0.032), (0.06, 0.027), (0, 0.027)]
tags = ['ext', 'ext', 'ext', 'ext', 'lisere', 'int', 'int', 'int', 'int']
pts, tg = chaikin(ctrl, tags, 2)
bowl = lathe(pts, tg, 28, 'y')

# --- handle: SHORT and twice too thick, round bulb end (axis along +X)
hctrl = [(0, 0.185), (0.032, 0.185), (0.043, 0.23), (0.043, 0.32), (0.057, 0.358), (0.057, 0.40), (0.03, 0.43), (0, 0.436)]
hp, ht = chaikin(hctrl, ['acc'] * (len(hctrl) - 1), 2)
handle = lathe(hp, ht, 14, 'x')
pivot = Vector((0.2, 0.05, 0))
R = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(6), 4, 'Z') @ Matrix.Translation(-pivot) @ Matrix.Translation((0, 0.05, 0))
xform(handle, R)

# --- one idea: a fist-shaped bump in the bowl floor (seen from above: fingers on the far side)
fy = 0.027
fist = []
fist.append(ellipsoid((0, fy + 0.002, -0.008), (0.080, 0.030, 0.060), 'acc', 12, 7))
for x in (-0.0705, -0.0235, 0.0235, 0.0705):
    fist.append(ellipsoid((x, fy + 0.006, 0.048), (0.026, 0.034, 0.030), 'acc', 10, 6))
th = Matrix.Rotation(math.radians(8), 3, 'Y')
fist.append(ellipsoid((0.0, fy + 0.030, -0.014), (0.066, 0.017, 0.021), 'acc', 12, 6, rot=th))
fist.append(ellipsoid((0.0, fy + 0.002, -0.075), (0.042, 0.022, 0.030), 'acc', 10, 6))
for P_ in fist:
    xform(P_, Matrix.Diagonal(Vector((1.25, 1.0, -1.25, 1.0))))   # knuckles on the far side, bigger
    P_['hull_t'] = 0.005

parts = [bowl, handle] + fist
HULL_T = 0.016      # ~4 % of the object height (0.5 m)
obj, hobj = build_objects(parts, MATS, mats, HULL_T, 'pan_A')
tip = Vector((0.2, 0.05, 0)) + Matrix.Rotation(math.radians(7), 3, 'Z') @ Vector((0.14, 0.0, 0))
add_grip((tip.x, tip.y, tip.z), obj)
hobj.parent = obj
hull_mat_slot = hobj.data.materials.append(hull_mat)

setup_scene()
HEX = {'ext': '#E8402F', 'int': '#FFEFCB', 'acc': '#FFC21A', 'lisere': '#FF9A7E'}
passes = {'flat': {'palette': {k: hexlin(v) for k, v in HEX.items()}, 'outline': hexlin('#2B1511')}}
run_passes(workdir, 'A', mats, hull_mat, hobj, passes)

info = {'style': 'A', 'tris': tri_count(parts), 'tris_hull': tri_count(parts, only_outline=True),
        'objects': 1, 'materials': len(MATS), 'outline_world_m': HULL_T}
json.dump(info, open(os.path.join(workdir, 'A-info.json'), 'w'))
hobj.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pan-A.blend'))
print('DONE', info)
