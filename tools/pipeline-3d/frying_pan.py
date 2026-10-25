# Frying pan: shallow bowl + slab handle. ~0.46 m long before in-game normalisation.
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
import mathutils
from common import CARTON, ENCRE, cyl, cube, finish, material, reset, rotate_all

reset()
metal = material('encre', ENCRE)      # the game's "ink" reads as dark metal
wood = material('carton', CARTON)

# Bowl: bevelled cylinder, slightly flared rim ring.
cyl('bowl', (0, 0, 0.06), 0.30, 0.12, metal, vertices=20, bevel=0.03)
cyl('rim', (0, 0, 0.13), 0.305, 0.03, metal, vertices=20, bevel=0.012)
# Handle sticking out +X, hanging hole as a dark button.
cube('handle', (0.48, 0, 0.09), (0.42, 0.10, 0.05), wood, bevel=0.02)
cyl('rivet', (0.29, 0, 0.09), 0.028, 0.06, metal, vertices=10, rot=(0, 1.5708, 0))

# Stand the pan up: bowl axis +Z -> Blender -Y (glTF +Z, face forward), handle +X -> Blender -Z (grip down).
rotate_all(mathutils.Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))))
finish('frying-pan')
