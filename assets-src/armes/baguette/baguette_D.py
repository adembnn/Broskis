"""Crust Buster, style D (Rare, shoot): baguette-pistol with a cheese wedge taped on as a scope.
Run: blender -b -P baguette_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['bread', 'crumb', 'score', 'grip', 'gaffer', 'cheese', 'hole', 'dark']
begin(MATS)


def soft(P):
    P['smooth'] = True
    return P


prof = []
N = 18
for k in range(N + 1):
    x = -0.30 + 0.56 * k / N
    r = 0.085 * max(1 - (x / 0.31) ** 6, 0.001) ** 0.5
    prof.append((r, x))
prof.append((0.0, 0.26))
loaf = lathe(prof, ['bread'] * N + ['crumb'], 18, 'x')
scores = []
for k in range(5):
    x = -0.20 + 0.095 * k
    scores.append(ellipsoid((x, 0.078, 0.0), (0.040, 0.010, 0.048), 'score', 10, 5,
                            rot=Matrix.Rotation(math.radians(48), 3, 'Y'), outline=False))
grip = soft(prism([(-0.20, 0.02), (-0.04, 0.02), (-0.07, -0.23), (-0.22, -0.23)], -0.052, 0.052, 'grip'))
trig = soft(prism([(0.0, -0.05), (0.05, -0.05), (0.03, -0.13), (-0.01, -0.13)], -0.018, 0.018, 'dark'))
guard = sweep([(-0.04, -0.06, 0), (-0.04, -0.17, 0), (0.07, -0.16, 0), (0.10, -0.06, 0)], [0.014] * 4, 'dark', segs=6)
muzzle = ellipsoid((0.258, 0.0, 0.0), (0.012, 0.050, 0.050), 'dark', 12, 6, outline=False)
straps = []
for x in (-0.12, 0.10):
    b = lathe(*chaikin([(0, x - 0.016), (0.092, x - 0.016), (0.098, x), (0.092, x + 0.016), (0, x + 0.016)], ['gaffer'] * 4, 0), 14, 'x')
    b['hull_t'] = 0.008
    straps.append(b)

# the absurd piece (Rare = medium): a cheese wedge taped on top as a scope
wedge = soft(prism([(-0.12, 0.0), (0.12, 0.0), (0.12, 0.17)], -0.075, 0.075, 'cheese', round_iters=1))
xform(wedge, Matrix.Translation((0.0, 0.085, 0)))
holes = [ellipsoid((px, 0.085 + py, 0.078), (rr, rr, 0.012), 'hole', 10, 5, outline=False)
         for px, py, rr in ((0.04, 0.045, 0.026), (0.085, 0.10, 0.018), (-0.03, 0.02, 0.016))]
parts = [loaf, grip, trig, guard, wedge, muzzle] + straps + scores + holes
for P_ in (loaf, grip, wedge, guard):
    P_['hull_t'] = 0.010
HEX = {'bread': '#E39A3B', 'crumb': '#F6E3B0', 'score': '#F8D48F', 'grip': '#D8322B', 'gaffer': '#5E6269',
       'cheese': '#FFD21A', 'hole': '#C99800', 'dark': '#2B2D31'}
finish('baguette', workdir, HERE, parts, MATS, HEX, {'bread', 'cheese', 'grip'}, 0.010, (-0.13, -0.10, 0.0), 10.0, 24.0, 1.10, glb=Matrix.Identity(3))  # glb pose: blaster: muzzle +X, +Y up (aim)
