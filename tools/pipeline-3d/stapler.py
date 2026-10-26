# Stapler ("Crimson Clincher", preset-stapler): side profile readable from +Z (glTF),
# long axis along X, sitting on its base, origin under the grip. ~0.16 m long
# (catalogue sizeM). Blender coords: up = +Z, profile faces -Y.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import bpy
from common import argv, load_palette, clear, make_palette_material, paint, cube, cyl, join, move_origin_to, finish

args = argv()
palette_path, glb, png = args[0], args[1], args[2]
names, colors, idx = load_palette(palette_path)
clear()
mat = make_palette_material(names, colors)
N = len(names)

L, W = 0.16, 0.04  # 16 cm long, 4 cm thick

# Base: flat slab with rounded edges, slightly tilted nose down? keep level.
base = cube((0, 0, 0.012), (L / 2, W / 2, 0.010), bevel=0.008)
# Metal strip on top of the base (the anvil rail).
rail = cube((0.005, 0, 0.024), (L / 2 - 0.012, W / 2 - 0.006, 0.004), bevel=0.002)
# Top arm: chunky rounded slab, hinged at the back, nose slightly raised (classic stapler stance).
hinge_x = -L / 2 + 0.014
arm = cube((hinge_x + (L - 0.02) / 2, 0, 0.052),
           ((L - 0.02) / 2, W / 2 - 0.002, 0.016), bevel=0.010, rot=(0, math.radians(-6), 0))
# Hinge cylinder at the back.
hinge = cyl((hinge_x + 0.004, 0, 0.043), 0.010, W - 0.006, vertices=12, rot=(math.pi / 2, 0, 0))
# Nose cap under the arm (the part that drives staples).
nose = cube((L / 2 - 0.016, 0, 0.040), (0.012, W / 2 - 0.004, 0.010), bevel=0.003)

parts = [(base, "arme-stapler-corps"), (rail, "arme-stapler-metal"),
         (arm, "arme-stapler-corps"), (hinge, "arme-stapler-metal"),
         (nose, "arme-stapler-metal")]
for o, c in parts:
    paint(o, mat, idx[c], N)

obj = join([p[0] for p in parts], "stapler")
move_origin_to(obj, (0, 0, 0.0))
finish(obj, palette_path, None, glb, png, preview_target=(0, 0, 0.03), preview_dist=0.5)
