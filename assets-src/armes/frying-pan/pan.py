"""Pan of Steel, style D (Common, shield): enamel pan, gaffer patch, bicycle horn clamped to the rim.
Run: blender -b -P pan.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['ext', 'int', 'rim', 'gaffer', 'gafpatch', 'bulb', 'flare', 'mouth', 'clamp']
begin(MATS)

ctrl = [(0, 0), (0.11, 0), (0.17, 0.01), (0.2, 0.05), (0.205, 0.088),
        (0.182, 0.092), (0.17, 0.056), (0.125, 0.026), (0.06, 0.02), (0, 0.02)]
tags = ['ext', 'ext', 'ext', 'ext', 'rim', 'int', 'int', 'int', 'int']
pts, tg = chaikin(ctrl, tags, 1)
bowl = lathe(pts, tg, 27, 'y')

shank = lathe(*chaikin([(0, 0.185), (0.018, 0.185), (0.016, 0.30), (0.016, 0.41), (0, 0.41)], ['ext'] * 4, 1), 10, 'x')
grip = gaffer_wrap(0.030, 0.285, 0.41, laps=6, segs=10)
grip = xform(grip, Matrix.Rotation(-math.pi / 2, 4, 'Z'))      # built along Y -> along X
tie1 = lathe(*chaikin([(0, 0.255), (0.030, 0.255), (0.030, 0.283), (0, 0.283)], ['clamp'] * 3, 1), 10, 'x', outline=False)
pivot = Vector((0.2, 0.06, 0))
R = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(5), 4, 'Z') @ Matrix.Translation(-pivot) @ Matrix.Translation((0, 0.046, 0))
for P_ in (shank, grip, tie1):
    xform(P_, R)
for P_ in (bowl, shank, grip):
    P_['hull_t'] = 0.010


def strip(w, d, ang, y0, off=(0, 0)):
    rect = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    poly = chaikin_closed(rect, 2)
    c, s_ = math.cos(ang), math.sin(ang)
    poly = [(off[0] + x * c - z * s_, off[1] + x * s_ + z * c) for x, z in poly]
    P = extruded_polygon(poly, y0, 0.004, 'gafpatch', outline=True)
    P['hull_t'] = 0.004
    return P
s1 = strip(0.20, 0.07, math.radians(24), 0.019)
s2 = strip(0.20, 0.07, math.radians(-40), 0.0235)

# the absurd piece (Common = small): a bicycle horn clamped to the rim, back-left, sticking out and up
d_xz = Vector((-0.80, -0.60, 0)).normalized()
rim_pt = Vector((d_xz.x * 0.195, 0.075, d_xz.y * 0.195))
tilt = math.radians(30)
axis = Vector((d_xz.x * math.cos(tilt), math.sin(tilt), d_xz.y * math.cos(tilt))).normalized()
HM = Matrix.Translation(rim_pt) @ Vector((0, 1, 0)).rotation_difference(axis).to_matrix().to_4x4()
bulb = ellipsoid((0, 0.045, 0), (0.054, 0.060, 0.054), 'bulb', 16, 10)
horn_prof = [(0, 0.092), (0.018, 0.092), (0.018, 0.150), (0.030, 0.195), (0.060, 0.245), (0.0, 0.245)]
hp_, ht_ = chaikin(horn_prof, ['flare'] * 5, 1)
ht_[-1] = 'mouth'; ht_[-2] = 'mouth'
horn = lathe(hp_, ht_, 16, 'y')
collar = lathe(*chaikin([(0, 0.0), (0.050, 0.0), (0.050, 0.034), (0, 0.034)], ['clamp'] * 3, 1), 12, 'y')
horn_parts = [bulb, horn, collar]
for P_ in horn_parts:
    xform(P_, HM)
    P_['hull_t'] = 0.0085

parts = [bowl, shank, grip, tie1, s1, s2] + horn_parts
tip = Vector((0.2, 0.06, 0)) + Matrix.Rotation(math.radians(5), 3, 'Z') @ Vector((0.14, 0.0, 0))
HEX = {'ext': '#E6E1D2', 'int': '#1FA7A8', 'rim': '#FFFFFF', 'gaffer': '#5E6269', 'gafpatch': '#43464D',
       'bulb': '#E0302B', 'flare': '#F2B91C', 'mouth': '#2B2D31', 'clamp': '#FF6A13'}
finish('pan', workdir, HERE, parts, MATS, HEX, {'ext', 'rim', 'flare', 'int'}, 0.010, tuple(tip), 50.0, -52.0, 1.10, glb=Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))))  # glb pose: bowl normal +Z, handle down -Y (shield, aimFace)
