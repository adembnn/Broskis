"""Doom Scroller, style D (Epic, grenade): one idea, a phone with a dynamite bundle gaffer-taped to its side.
Run: blender -b -P phone_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['case', 'screen', 'bar', 'badge', 'dyn', 'cap', 'label', 'fuse', 'spark', 'sparkin', 'gaffer', 'notch']
begin(MATS)


def soft(P):
    P['smooth'] = True
    return P


def rrect(w, h, c=0.03):
    c = min(c, w * 0.9, h * 0.9)
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


case = soft(prism(rrect(0.115, 0.225, 0.045), -0.020, 0.020, 'case', round_iters=1))
screen = soft(prism(rrect(0.098, 0.205, 0.032), 0.019, 0.026, 'screen', outline=False, round_iters=1))
bars = []
for (cx, cy, w, h) in ((0.0, 0.135, 0.075, 0.034), (0.0, 0.055, 0.075, 0.034), (-0.02, -0.01, 0.055, 0.012), (-0.01, -0.045, 0.065, 0.012),
                       (0.0, -0.10, 0.075, 0.034), (-0.02, -0.16, 0.055, 0.012)):
    b = prism(rrect(w, h), 0.026, 0.031, 'bar', outline=False, round_iters=1)
    xform(b, Matrix.Translation((cx, cy, 0)))
    bars.append(b)
badge = ellipsoid((0.085, 0.195, 0.032), (0.030, 0.030, 0.014), 'badge', 12, 7, outline=False)
notch = ellipsoid((0.0, 0.205, 0.028), (0.012, 0.012, 0.006), 'notch', 8, 4, outline=False)
parts = [case, screen, badge, notch] + bars

# the absurd piece (Epic = big): a bundle of three dynamite sticks taped to the phone, lit fuse
sticks = []
for (x, z) in ((0.215, 0.0), (0.315, 0.0), (0.265, -0.088)):
    st = lathe([(0.0, -0.215), (0.050, -0.215), (0.052, -0.20), (0.052, 0.20), (0.050, 0.215), (0.0, 0.215)],
               ['dyn', 'dyn', 'dyn', 'dyn', 'cap'], 14, 'y')
    lb = lathe(*chaikin([(0, -0.045), (0.056, -0.045), (0.056, 0.045), (0, 0.045)], ['label'] * 3, 0), 14, 'y')
    for P_ in (st, lb):
        xform(P_, Matrix.Translation((x, 0, z)))
    sticks += [st, lb]
fuse = sweep([(0.265, 0.21, -0.03), (0.275, 0.27, -0.02), (0.33, 0.31, 0.0), (0.32, 0.37, 0.0)], [0.010] * 4, 'fuse', segs=6)


def star(r1, r2, n=8):
    return [((r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n), (r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / n)) for i in range(2 * n)]


spark = prism(star(0.075, 0.032), -0.012, 0.012, 'spark', round_iters=0)
sparkin = prism(star(0.045, 0.022), 0.012, 0.018, 'sparkin', outline=False, round_iters=0)
for P_ in (spark, sparkin):
    xform(P_, Matrix.Translation((0.32, 0.42, 0.0)))
tapes = []
for (y0, y1) in ((0.08, 0.115), (-0.14, -0.105)):
    t = prism([(-0.125, y0), (0.37, y0), (0.37, y1), (-0.125, y1)], -0.135, 0.056, 'gaffer', round_iters=1)
    tapes.append(t)
parts += sticks + [fuse, spark, sparkin] + tapes
for P_ in parts:
    P_.setdefault('hull_t', 0.010)
spark['hull_t'] = 0.009
HEX = {'case': '#2D3E78', 'screen': '#35D6E6', 'bar': '#F4FBFF', 'badge': '#E0302B', 'dyn': '#E0302B', 'cap': '#F7E7C0',
       'label': '#F7E7C0', 'fuse': '#2B2D31', 'spark': '#FF8A12', 'sparkin': '#FFE23A', 'gaffer': '#5E6269', 'notch': '#101114'}
finish('phone', workdir, HERE, parts, MATS, HEX, {'case', 'screen', 'dyn'}, 0.010, (0.0, -0.10, 0.0), 8.0, 20.0, 1.10, glb=Matrix.Identity(3))  # glb pose: grenade: screen +Z, +Y up (poseByModel keeps its rotation)
