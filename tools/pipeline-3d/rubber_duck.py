# Rubber duck (organic stress test): body/head spheres, beak cones, tail cone, dot eyes.
# ALERTE yellow is the only yellow in the palette; beak uses P1 (the palette has no orange).
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
import mathutils
from common import ALERTE, ENCRE, P1, cone, finish, material, reset, rotate_all, sphere

reset()
yellow = material('alerte', ALERTE)
beak = material('p1', P1)
ink = material('encre', ENCRE)

# Body: egg lying along X, tail up at the back (-X).
sphere('body', (0, 0, 0.11), (0.16, 0.115, 0.115), yellow, seg=20, rings=12)
cone('tail', (-0.16, 0, 0.17), 0.065, 0.005, 0.14, yellow, vertices=10,
     rot=(0, -0.75, 0), scale=(1, 0.6, 1))
# Head with a soft neck blend (overlapping spheres read as one in toon shading).
sphere('head', (0.10, 0, 0.27), (0.088, 0.085, 0.088), yellow, seg=20, rings=12)
# Beak: two squashed cones, top and bottom — big and flat, the duck's most read feature.
cone('beak-top', (0.20, 0, 0.285), 0.05, 0.015, 0.10, beak, vertices=12,
     rot=(0, 1.5708, 0), scale=(1, 0.95, 0.42))
cone('beak-low', (0.19, 0, 0.255), 0.042, 0.012, 0.075, beak, vertices=12,
     rot=(0, 1.5708, 0), scale=(1, 0.9, 0.32))
# Eyes: flat ink dots slightly proud of the head.
sphere('eye-l', (0.155, 0.072, 0.305), (0.016, 0.016, 0.016), ink, seg=10, rings=6)
sphere('eye-r', (0.155, -0.072, 0.305), (0.016, 0.016, 0.016), ink, seg=10, rings=6)

# Beak +X -> Blender -Y (glTF +Z, forward).
rotate_all(mathutils.Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1))))
finish('rubber-duck')
