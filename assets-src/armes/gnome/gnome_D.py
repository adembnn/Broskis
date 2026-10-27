"""Gnome Wrecker, style D (Rare, throw): grumpy garden gnome with a gaffer-taped rocket on its back.
Run: blender -b -P gnome_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['coat', 'hat', 'beard', 'skin', 'boot', 'grass', 'belt', 'buckle', 'eye', 'gaffer',
        'rocket', 'rred', 'flame', 'dark']
begin(MATS)

base = lathe(*chaikin([(0, 0.0), (0.18, 0.0), (0.18, 0.035), (0, 0.035)], ['grass'] * 3, 0), 16, 'y')
boots = [ellipsoid((0.045, 0.07, s * 0.065), (0.085, 0.04, 0.048), 'boot', 10, 6) for s in (1, -1)]
body = ellipsoid((0.0, 0.20, 0), (0.125, 0.145, 0.12), 'coat', 14, 9)
belt = lathe(*chaikin([(0, 0.115), (0.123, 0.115), (0.123, 0.148), (0, 0.148)], ['belt'] * 3, 0), 14, 'y')
buckle = ellipsoid((0.125, 0.132, 0.0), (0.012, 0.026, 0.026), 'buckle', 8, 5)
arms = [ellipsoid((0.04, 0.205, s * 0.125), (0.055, 0.095, 0.042), 'coat', 10, 6, rot=Matrix.Rotation(math.radians(-18), 3, 'Z')) for s in (1, -1)]
hands = [ellipsoid((0.07, 0.115, s * 0.125), (0.034, 0.034, 0.034), 'skin', 8, 5) for s in (1, -1)]
beard = ellipsoid((0.085, 0.265, 0), (0.085, 0.105, 0.095), 'beard', 12, 8)
head = ellipsoid((0.07, 0.365, 0), (0.095, 0.085, 0.095), 'skin', 12, 8)
nose = ellipsoid((0.165, 0.350, 0), (0.040, 0.040, 0.040), 'skin', 10, 6)
eyes = [ellipsoid((0.150, 0.390, s * 0.050), (0.014, 0.020, 0.014), 'eye', 8, 5, outline=False) for s in (1, -1)]
brows = [ellipsoid((0.148, 0.418, s * 0.052), (0.012, 0.012, 0.042), 'eye', 8, 5,
                   rot=Matrix.Rotation(math.radians(28 * s), 3, 'X'), outline=False) for s in (1, -1)]
hat = lathe(*chaikin([(0, 0.0), (0.125, 0.0), (0.105, 0.10), (0.06, 0.22), (0.0, 0.30)], ['hat'] * 4, 1), 14, 'y')
place(hat, (0.03, 0.415, 0), axis=(-0.22, 1.0, 0))
tapebelly = lathe(*chaikin([(0, 0.185), (0.130, 0.185), (0.132, 0.20), (0.130, 0.225), (0, 0.225)], ['gaffer'] * 4, 0), 14, 'y')
tapebelly['hull_t'] = 0.008

# the absurd piece (Rare = medium): a rocket strapped to the back, nozzle pointing down-back
rk = lathe([(0.0, -0.03), (0.032, -0.03), (0.040, 0.0), (0.052, 0.04), (0.054, 0.20), (0.054, 0.23), (0.048, 0.29), (0.030, 0.36), (0.0, 0.42)],
           ['dark', 'dark', 'rocket', 'rocket', 'rred', 'rred', 'rred', 'rred'], 12, 'y')
fins = [ellipsoid((0.0, 0.03, s * 0.068), (0.012, 0.070, 0.050), 'rred', 8, 5) for s in (1, -1)]
fin3 = ellipsoid((-0.068, 0.03, 0.0), (0.050, 0.070, 0.012), 'rred', 8, 5)
flame = lathe([(0.032, -0.03), (0.050, -0.09), (0.024, -0.19), (0.0, -0.25)], ['flame'] * 3, 12, 'y')
tp = [gaffer_wrap(0.058, 0.07, 0.10, laps=1, segs=10), gaffer_wrap(0.058, 0.17, 0.20, laps=1, segs=10)]
rocket = [rk, flame, fin3] + fins + tp
RT = Matrix.Translation((-0.20, 0.17, 0)) @ Vector((0, 1, 0)).rotation_difference(Vector((-0.30, 1.0, 0)).normalized()).to_matrix().to_4x4()
for P_ in rocket:
    xform(P_, RT)
    P_['hull_t'] = 0.009
parts = [base] + boots + [body, belt, buckle] + arms + hands + [beard, head, nose] + eyes + brows + [hat, tapebelly] + rocket
for P_ in parts:
    P_.setdefault('hull_t', 0.010)
HEX = {'coat': '#2F7BE0', 'hat': '#E0302B', 'beard': '#F7F4EC', 'skin': '#F2A58A', 'boot': '#6A4326', 'grass': '#4FA83A',
       'belt': '#26272B', 'buckle': '#FFD21A', 'eye': '#1A1B1F', 'gaffer': '#5E6269',
       'rocket': '#F2F2F2', 'rred': '#E0302B', 'flame': '#FF8A12', 'dark': '#2B2D31'}
finish('gnome', workdir, HERE, parts, MATS, HEX, {'coat', 'hat', 'rocket'}, 0.010, (0.0, 0.02, 0.0), 14.0, 40.0, 1.10, glb=Matrix.Rotation(-math.pi / 2, 3, 'Y'))  # glb pose: throwable: face +Z, +Y up
