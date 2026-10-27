"""Quack Attack, style D (Common, grenade): rubber duck, gaffer belt, oversized grenade ring pin.
Run: blender -b -P duck_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['body', 'wing', 'beak', 'eye', 'shine', 'gaffer', 'ring', 'pin', 'clamp']
begin(MATS)

body = ellipsoid((0, 0.17, 0), (0.22, 0.16, 0.16), 'body', 22, 14)
tail = lathe(*chaikin([(0, 0), (0.06, 0), (0.045, 0.06), (0.0, 0.12)], ['body'] * 3, 1), 8, 'y')
place(tail, (-0.20, 0.23, 0), axis=(-0.9, 0.8, 0))
head = ellipsoid((0.14, 0.38, 0), (0.125, 0.12, 0.12), 'body', 22, 14)
beak = ellipsoid((0.27, 0.355, 0), (0.085, 0.03, 0.07), 'beak', 16, 8)
eyes = [ellipsoid((0.215, 0.415, s * 0.075), (0.026, 0.034, 0.026), 'eye', 8, 5, outline=False) for s in (1, -1)]
shines = [ellipsoid((0.232, 0.428, s * 0.072), (0.009, 0.012, 0.009), 'shine', 6, 4, outline=False) for s in (1, -1)]
brows = []
for s in (1, -1):
    rot = Matrix.Rotation(math.radians(-24 * s), 3, 'X')
    brows.append(ellipsoid((0.20, 0.462, s * 0.075), (0.012, 0.012, 0.05), 'eye', 8, 5, rot=Matrix.Rotation(math.radians(30 * s), 3, 'X'), outline=False))
wings = [ellipsoid((-0.03, 0.18, s * 0.152), (0.09, 0.06, 0.03), 'wing', 14, 8, rot=Matrix.Rotation(math.radians(-14), 3, 'Z')) for s in (1, -1)]

# gaffer belt round the belly + orange zip tie
belt = lathe(*chaikin([(0, -0.032), (0.166, -0.032), (0.174, 0.0), (0.166, 0.032), (0, 0.032)], ['gaffer'] * 4, 1), 14, 'x')
xform(belt, Matrix.Translation((0.02, 0.17, 0)))
belt['hull_t'] = 0.008

# the absurd piece (Common = small): a grenade ring pin, far too big, stuck in the top of the head
ring = torus(0.085, 0.015, 'ring', 28, 8)
xform(ring, Matrix.Rotation(math.pi / 2, 4, 'X'))      # ring plane = XY (faces the camera)
place(ring, (0.12, 0.60, 0))
pin = lathe(*chaikin([(0, 0.46), (0.014, 0.46), (0.014, 0.53), (0, 0.53)], ['pin'] * 3, 0), 8, 'y')
xform(pin, Matrix.Translation((0.12, 0, 0)))
collar = lathe(*chaikin([(0, 0.50), (0.034, 0.50), (0.034, 0.525), (0, 0.525)], ['clamp'] * 3, 0), 10, 'y')
xform(collar, Matrix.Translation((0.12, 0, 0)))
for P_ in (ring, pin):
    P_['hull_t'] = 0.008

parts = [body, tail, head, beak, belt, ring, pin, collar] + eyes + shines + brows + wings
for P_ in (body, head, tail):
    P_.setdefault('hull_t', 0.010)
HEX = {'body': '#FFD21A', 'wing': '#F2AC00', 'beak': '#FF7A12', 'eye': '#1A1B1F', 'shine': '#FFFFFF', 'gaffer': '#5E6269',
       'ring': '#E0302B', 'pin': '#D5DAE0', 'clamp': '#FF6A13'}
finish('duck', workdir, HERE, parts, MATS, HEX, {'body', 'pin', 'ring'}, 0.010, (0.0, 0.03, 0.0), 12.0, 28.0, 1.12, glb=Matrix.Rotation(-math.pi / 2, 3, 'Y'))  # glb pose: +Z = beak, +Y up (WEAPON_FX.slotPose.grenade)
