"""Spin Blocker, style D (Rare, shield): orange office chair, gaffer strap, giant propeller on a stick.
Run: blender -b -P chair_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['seat', 'frame', 'metal', 'caster', 'gaffer', 'bladeR', 'bladeY', 'hub']
begin(MATS)


def soft(P):
    P['smooth'] = True
    return P


def turn_back(P, x):
    """prism built in XY (width along X) -> backrest plane (width along Z), moved to x"""
    xform(P, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return P


sq = chaikin_closed([(-0.17, -0.18), (0.17, -0.18), (0.17, 0.18), (-0.17, 0.18)], 2)
seat = soft(extruded_polygon(sq, 0.20, 0.075, 'seat', outline=True))
back = turn_back(soft(prism([(-0.17, 0.27), (0.17, 0.27), (0.18, 0.66), (-0.18, 0.66)], -0.04, 0.04, 'seat')), -0.19)
shell = turn_back(soft(prism([(-0.185, 0.255), (0.185, 0.255), (0.195, 0.675), (-0.195, 0.675)], -0.02, 0.02, 'frame')), -0.235)
strap = turn_back(soft(prism([(-0.21, 0.30), (-0.14, 0.30), (0.21, 0.60), (0.14, 0.60)], -0.06, 0.06, 'gaffer', round_iters=1)), -0.165)
arms = []
for sgn in (1, -1):
    arms.append(sweep([(-0.17, 0.31, sgn * 0.215), (0.0, 0.32, sgn * 0.215), (0.12, 0.32, sgn * 0.215)], [0.020] * 3, 'frame', segs=7))
    arms.append(sweep([(0.04, 0.32, sgn * 0.215), (0.04, 0.27, sgn * 0.19), (0.04, 0.22, sgn * 0.17)], [0.018] * 3, 'frame', segs=7))
post = lathe(*chaikin([(0, 0.05), (0.032, 0.05), (0.026, 0.20), (0, 0.20)], ['metal'] * 3, 1), 14, 'y')
legs, wheels = [], []
for i in range(5):
    a = math.radians(90 + 72 * i)
    end = (0.24 * math.cos(a), 0.035, 0.24 * math.sin(a))
    legs.append(sweep([(0, 0.07, 0), (end[0] * 0.5, 0.055, end[2] * 0.5), end], [0.022, 0.018, 0.016], 'metal', segs=6))
    wheels.append(ellipsoid((end[0], 0.028, end[2]), (0.032, 0.028, 0.032), 'caster', 10, 6))

# the absurd piece (Rare = medium): a huge propeller on a stick on top of the backrest
base = Vector((-0.19, 0.66, 0.0))
pstick = lathe(*chaikin([(0, 0.0), (0.014, 0.0), (0.014, 0.14), (0, 0.14)], ['metal'] * 3, 0), 8, 'y')
hub = ellipsoid((0, 0.15, 0), (0.030, 0.030, 0.030), 'hub', 10, 6)
b1 = ellipsoid((0.0, 0.15, 0.0), (0.17, 0.014, 0.050), 'bladeR', 14, 7)
b2 = ellipsoid((0.0, 0.15, 0.0), (0.050, 0.014, 0.17), 'bladeY', 14, 7)
TILT = Matrix.Translation((0, 0.15, 0)) @ Matrix.Rotation(math.radians(-38), 4, 'Z') @ Matrix.Rotation(math.radians(24), 4, 'X') @ Matrix.Translation((0, -0.15, 0))
for P_ in (b1, b2):
    xform(P_, TILT)
prop = [pstick, hub, b1, b2]
for P_ in prop:
    xform(P_, Matrix.Translation(base))
parts = [seat, back, shell, strap, post] + arms + legs + wheels + prop
for P_ in parts:
    P_.setdefault('hull_t', 0.010)
HEX = {'seat': '#EC6A2C', 'frame': '#34445F', 'metal': '#A4ADB8', 'caster': '#1F2025', 'gaffer': '#5E6269',
       'bladeR': '#E0302B', 'bladeY': '#FFD21A', 'hub': '#FF6A13'}
finish('chair', workdir, HERE, parts, MATS, HEX, {'metal', 'seat', 'bladeR', 'bladeY'}, 0.010, (-0.19, 0.45, 0.0), 16.0, 38.0, 1.10, glb=Matrix.Rotation(math.pi / 2, 3, 'Y'))  # glb pose: shield: backrest toward +Z (the enemy), grip on the backrest (aimFace)
