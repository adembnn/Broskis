"""Crimson Clincher, style D (Rare, shoot): red stapler-gun, slide swung open, gaffer-taped slingshot fork on top.
Run: blender -b -P stapler_D.py -- <workdir>      (see ../style-d/common.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style-d'))
from common import *

workdir = args()[0]
MATS = ['red', 'base', 'steel', 'gaffer', 'wood', 'band', 'tie']
begin(MATS)


def soft(P):
    P['smooth'] = True
    return P


# dark jaw (base) + red slide hinged at the back and swung open so the mouth reads; muzzle +X
HINGE = Vector((-0.25, 0.10, 0))
jaw = soft(prism([(-0.26, 0.02), (0.28, 0.02), (0.30, 0.05), (0.28, 0.09), (-0.26, 0.09)], -0.062, 0.062, 'base', round_iters=1))
anvil = soft(prism([(0.17, 0.085), (0.30, 0.085), (0.30, 0.105), (0.17, 0.105)], -0.04, 0.04, 'steel', round_iters=1))
slide = soft(prism([(-0.25, 0.10), (0.27, 0.10), (0.30, 0.15), (0.27, 0.22), (-0.22, 0.22), (-0.27, 0.16)], -0.07, 0.07, 'red', round_iters=1))
nozzle = soft(prism([(0.22, 0.12), (0.31, 0.12), (0.31, 0.15), (0.22, 0.15)], -0.025, 0.025, 'steel', round_iters=1))
OPEN = Matrix.Translation(HINGE) @ Matrix.Rotation(math.radians(13), 4, 'Z') @ Matrix.Translation(-HINGE)
for P_ in (slide, nozzle):
    xform(P_, OPEN)
grip = soft(prism([(-0.27, 0.06), (-0.10, 0.06), (-0.13, -0.17), (-0.27, -0.17)], -0.052, 0.052, 'red'))
trig = soft(prism([(-0.08, 0.04), (-0.02, 0.04), (-0.03, -0.04), (-0.065, -0.04)], -0.02, 0.02, 'base'))
hinge = lathe(*chaikin([(0, -0.085), (0.036, -0.085), (0.036, 0.085), (0, 0.085)], ['steel'] * 3, 0), 14, 'x')
hinge = xform(hinge, Matrix.Rotation(math.pi / 2, 4, 'X'))
xform(hinge, Matrix.Translation(HINGE))
wrap = soft(prism([(-0.275, -0.02), (-0.105, -0.02), (-0.115, -0.11), (-0.278, -0.11)], -0.058, 0.058, 'gaffer'))
parts = [jaw, anvil, slide, nozzle, grip, trig, hinge, wrap]

# the absurd piece (Rare = medium): a Y-shaped wooden fork taped on top, rubber band stretched across
foot = Vector((0.08, 0.22, 0))
fork_top = Vector((0.08, 0.37, 0))
stem = sweep([foot, foot + Vector((0.005, 0.07, 0)), fork_top], [0.024, 0.022, 0.022], 'wood', segs=8)
armL = sweep([fork_top, Vector((0.02, 0.47, 0)), Vector((-0.02, 0.58, 0))], [0.022, 0.020, 0.024], 'wood', segs=8)
armR = sweep([fork_top, Vector((0.14, 0.47, 0)), Vector((0.18, 0.58, 0))], [0.022, 0.020, 0.024], 'wood', segs=8)
elastic = sweep([(-0.02, 0.58, 0), (0.02, 0.48, 0.0), (0.08, 0.42, 0), (0.14, 0.48, 0.0), (0.18, 0.58, 0)], [0.013] * 5, 'band', segs=6)
tape = gaffer_wrap(0.036, 0.215, 0.28, laps=3, segs=10)
xform(tape, Matrix.Translation((0.08, 0, 0)))
tie = lathe(*chaikin([(0, 0.295), (0.034, 0.295), (0.034, 0.315), (0, 0.315)], ['tie'] * 3, 0), 10, 'y', outline=False)
xform(tie, Matrix.Translation((0.08, 0, 0)))
parts += [stem, armL, armR, elastic, tape, tie]
for P_ in parts:
    P_.setdefault('hull_t', 0.010)
HEX = {'red': '#E0262B', 'base': '#34373E', 'steel': '#C7CDD4', 'gaffer': '#5E6269',
       'wood': '#9A6235', 'band': '#FFD21A', 'tie': '#FF6A13'}
finish('stapler', workdir, HERE, parts, MATS, HEX, {'red', 'steel'}, 0.010, (-0.20, -0.06, 0.0), 12.0, 24.0, 1.10, glb=Matrix.Identity(3))  # glb pose: blaster: muzzle +X, +Y up (aim)
