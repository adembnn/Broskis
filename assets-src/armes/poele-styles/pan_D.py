"""Direction D: patched-up touring-company pan (gaffer tape, safety-orange ties, bicycle horn).
Run: blender -b -P pan_D.py -- <workdir>"""
import os, sys, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pan_common import *
from mathutils import Matrix, Vector

workdir = args()[0]
os.makedirs(workdir, exist_ok=True)
clean_scene()
MATS = ['ext', 'int', 'rim', 'gaffer', 'gafpatch', 'bulb', 'flare', 'mouth', 'clamp']
mats = make_materials(MATS)
hull_mat = make_hull_material()

ctrl = [(0, 0), (0.11, 0), (0.17, 0.01), (0.2, 0.05), (0.205, 0.088),
        (0.182, 0.092), (0.17, 0.056), (0.125, 0.026), (0.06, 0.02), (0, 0.02)]
tags = ['ext', 'ext', 'ext', 'ext', 'rim', 'int', 'int', 'int', 'int']
pts, tg = chaikin(ctrl, tags, 2)
bowl = lathe(pts, tg, 28, 'y')

# steel shank + gaffer-wrapped grip (lumpy tape wraps)
shank = lathe(*chaikin([(0, 0.185), (0.018, 0.185), (0.016, 0.30), (0.016, 0.41), (0, 0.41)], ['ext'] * 4, 1), 12, 'x')
wrap = [(0, 0.28), (0.027, 0.28)]
h = 0.288
for i in range(8):
    wrap += [(0.030, h), (0.036, h + 0.007), (0.030, h + 0.014)]
    h += 0.016
wrap += [(0.028, h + 0.004), (0, h + 0.004)]
grip = lathe(*chaikin(wrap, ['gaffer'] * (len(wrap) - 1), 1), 12, 'x')
tie1 = lathe(*chaikin([(0, 0.255), (0.028, 0.255), (0.028, 0.283), (0, 0.283)], ['clamp'] * 3, 1), 12, 'x', outline=False)
pivot = Vector((0.2, 0.06, 0))
R = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(5), 4, 'Z') @ Matrix.Translation(-pivot) @ Matrix.Translation((0, 0.046, 0))
for P_ in (shank, grip, tie1):
    xform(P_, R)
for P_ in (bowl, shank, grip):
    P_['hull_t'] = 0.010

# --- gaffer patch over a hole in the bowl floor: two crossed strips
fy = 0.02
def strip(w, d, ang, y0, off=(0, 0)):
    rect = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    poly = chaikin_closed(rect, 3)
    c, s_ = math.cos(ang), math.sin(ang)
    poly = [(off[0] + x * c - z * s_, off[1] + x * s_ + z * c) for x, z in poly]
    P = extruded_polygon(poly, y0, 0.004, 'gafpatch', outline=True)
    P['hull_t'] = 0.004
    return P
s1 = strip(0.20, 0.068, math.radians(24), fy - 0.001, (0.0, 0.0))
s2 = strip(0.20, 0.068, math.radians(-40), fy + 0.0025, (0.0, 0.0))

# --- the absurd piece: a bicycle horn clamped to the rim (back-left), pointing outward and up
d_xz = Vector((-0.80, -0.60, 0)).normalized()
rim_pt = Vector((d_xz.x * 0.195, 0.075, d_xz.y * 0.195))
tilt = math.radians(38)
axis = Vector((d_xz.x * math.cos(tilt), math.sin(tilt), d_xz.y * math.cos(tilt))).normalized()
align = Vector((0, 1, 0)).rotation_difference(axis).to_matrix().to_4x4()
HM = Matrix.Translation(rim_pt) @ align
bulb = ellipsoid((0, 0.040, 0), (0.044, 0.050, 0.044), 'bulb', 12, 8)
horn_prof = [(0, 0.078), (0.015, 0.078), (0.015, 0.135), (0.027, 0.175), (0.050, 0.215), (0.0, 0.215)]
hp_, ht_ = chaikin(horn_prof, ['flare'] * 5, 1)
ht_[-1] = 'mouth'; ht_[-2] = 'mouth'
horn = lathe(hp_, ht_, 14, 'y')
collar = lathe(*chaikin([(0, 0.002), (0.049, 0.002), (0.049, 0.046), (0, 0.046)], ['clamp'] * 3, 1), 14, 'y')
horn_parts = [bulb, horn, collar]
for P_ in horn_parts:
    xform(P_, HM)
    P_['hull_t'] = 0.0085
collar['outline'] = True

parts = [bowl, shank, grip, tie1, s1, s2] + horn_parts
obj, hobj = build_objects(parts, MATS, mats, 0.010, 'pan_D')
tip = Vector((0.2, 0.06, 0)) + Matrix.Rotation(math.radians(5), 3, 'Z') @ Vector((0.14, 0.0, 0))
add_grip((tip.x, tip.y, tip.z), obj)
hobj.parent = obj
hobj.data.materials.append(hull_mat)

setup_scene()
HEX = {'ext': '#AEB8C2', 'int': '#6C7783', 'rim': '#E6EBEF', 'gaffer': '#5A5E65', 'gafpatch': '#3E4046',
       'bulb': '#D8332B', 'flare': '#CDD4DA', 'mouth': '#2B2D31', 'clamp': '#FF6A13'}
steel = {'ext': 1, 'int': 1, 'rim': 1, 'flare': 1}
passes = {
    'flat': {'palette': {k: hexlin(v) for k, v in HEX.items()}, 'outline': hexlin('#15161A')},
    'mask': {'palette': {k: (steel.get(k, 0),) * 3 + (1.0,) for k in HEX}, 'outline': None},
}
run_passes(workdir, 'D', mats, hull_mat, hobj, passes)
info = {'style': 'D', 'tris': tri_count(parts), 'tris_hull': tri_count(parts, only_outline=True),
        'objects': 1, 'materials': len(MATS)}
json.dump(info, open(os.path.join(workdir, 'D-info.json'), 'w'))
hobj.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pan-D.blend'))
print('DONE', info)
