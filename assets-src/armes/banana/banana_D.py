"""Boomernana, style D (Common, throw): V-shaped banana-boomerang, gaffer grip, googly eye, orange zip tie.
Run: blender -b -P banana_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['peel', 'peelshade', 'tip', 'stem', 'gaffer', 'tie', 'eyewhite', 'eye']
begin(MATS)

# boomerang arc in the XY plane: two long arms meeting at an obtuse elbow at the bottom
N = 25
path, radii = [], []
for i in range(N):
    t = i / (N - 1)                       # 0..1 along the banana
    ang = math.radians(-58 + 116 * t)     # arc sweep
    R = 0.30
    path.append((R * math.sin(ang), R * (1 - math.cos(ang)) * 1.0 + 0.0, 0.0))
    radii.append(0.074 * (math.sin(math.pi * t) ** 0.55) * 0.9 + 0.012)
peel = sweep(path, radii, 'peel', segs=10, cap_start=True, cap_end=True, squash=0.92)
# brown tip (left, low end) and green stem (right end): small cones/cylinders along the end tangents
def end_part(i0, i1, mat, length, r):
    a, b = Vector(path[i0]), Vector(path[i1])
    d = (b - a).normalized()
    pts = [a, a + d * length * 0.5, a + d * length]
    return sweep(pts, [r, r * 0.9, r * 0.5], mat, segs=6)
tipA = end_part(0, 1, 'tip', 0.05, radii[0] + 0.012)
tipA['v'] = tipA['v']
stem = end_part(N - 1, N - 2, 'stem', 0.09, 0.022)
parts = [peel, tipA, stem]
# gaffer grip on the elbow (centre of the arc): short sweep slightly fatter than the peel
mid = N // 2
gp = [path[mid - 1], path[mid], path[mid + 1]]
gr = [radii[mid - 1] * 1.18, radii[mid] * 1.22, radii[mid + 1] * 1.18]
grip = sweep(gp, gr, 'gaffer', segs=8, cap_start=False, cap_end=False, squash=0.92)
tie = sweep([path[mid + 3], path[mid + 3]], [0.001, 0.001], 'tie', segs=3) if False else None
# orange zip tie band just right of the grip
zt = sweep([path[mid + 2], path[mid + 3]], [radii[mid + 2] * 1.16, radii[mid + 3] * 1.16], 'tie', segs=8, cap_start=False, cap_end=False, squash=0.92)
parts += [grip, zt]
# the absurd piece (Common = small): a googly eye stuck on the elbow
ex = Vector(path[mid - 3])
eye_w = ellipsoid((ex.x, ex.y + 0.0, 0.058), (0.046, 0.046, 0.020), 'eyewhite', 10, 6)
eye_b = ellipsoid((ex.x + 0.006, ex.y - 0.010, 0.074), (0.020, 0.020, 0.012), 'eye', 8, 5, outline=False)
parts += [eye_w, eye_b]
for P_ in (peel, tipA, stem, grip, zt):
    P_['hull_t'] = 0.010
ROT = Matrix.Rotation(math.radians(32), 4, 'Z')
for P_ in parts:
    xform(P_, ROT)
eye_w['hull_t'] = 0.008
HEX = {'peel': '#FFD81F', 'peelshade': '#E2B300', 'tip': '#5A3A1E', 'stem': '#6FA52B', 'gaffer': '#5E6269',
       'tie': '#FF6A13', 'eyewhite': '#FFFFFF', 'eye': '#1A1B1F'}
gp0 = ROT @ Vector(path[mid])
finish('banana', workdir, HERE, parts, MATS, HEX, {'peel', 'eyewhite'}, 0.010, (gp0.x, gp0.y, 0.0), 8.0, 0.0, 1.12, glb=Matrix.Identity(3))  # glb pose: throwable, boomerang plane XY
