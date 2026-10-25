# Stapler: base + slanted top arm + metal rail. ~0.16 m long (pocket stapler).
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
import mathutils
from common import CARTON, ENCRE, P1, cyl, cube, finish, material, reset, rotate_all

reset()
red = material('p1', P1)
ink = material('encre', ENCRE)
steel = material('vinyle', '#F0E9DC')  # token VINYLE, dull steel

TILT = -0.13  # top arm open ~7.5 deg, nose down toward -X? keep hinge at +X

# Base and its metal rail.
cube('base', (0, 0, 0.012), (0.32, 0.07, 0.024), ink, bevel=0.008)
cube('rail', (-0.02, 0, 0.032), (0.26, 0.05, 0.008), steel, bevel=0.003)
# Top arm: hinge at back (+X), nose dips at front (-X).
cube('top', (0.01, 0, 0.075), (0.30, 0.06, 0.045), red, bevel=0.012, rot=(0, TILT, 0))
# Hinge pin.
cyl('hinge', (0.145, 0, 0.055), 0.022, 0.075, ink, vertices=12, rot=(1.5708, 0, 0))
# Staple exit plate at the nose.
cube('nose', (-0.135, 0, 0.048), (0.03, 0.05, 0.02), steel, bevel=0.004, rot=(0, TILT, 0))

# Nose -X -> Blender -Y (glTF +Z, forward).
rotate_all(mathutils.Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1))))
finish('stapler')
