# Frying pan ("Pan of Steel", preset-frying-pan): disc facing the camera (+Z in glTF),
# handle going down so the grip is at the origin. Built in Blender coords:
# up = +Z, face = -Y. Pan ~0.46 m tall with handle (catalogue sizeM).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from common import argv, load_palette, clear, make_palette_material, paint, cyl, sphere, join, move_origin_to, finish

args = argv()
palette_path, glb, png = args[0], args[1], args[2]
names, colors, idx = load_palette(palette_path)
clear()
mat = make_palette_material(names, colors)
N = len(names)

R, WALL = 0.13, 0.035  # real pan: 26 cm body, walls 3.5 cm high

# Body: shallow cylinder, axis along Blender Y (face toward -Y = glTF +Z).
body = cyl((0, 0, 0.28), R, WALL, vertices=24, rot=(math.pi / 2, 0, 0), bevel=0.008)
# Inner face slightly recessed, lighter metal.
inner = cyl((0, -WALL / 2 + 0.004, 0.28), R - 0.032, 0.006, vertices=24, rot=(math.pi / 2, 0, 0))
# Rim ring around the edge for the chunky toy look.
bpy_torus = None
import bpy
bpy.ops.mesh.primitive_torus_add(major_radius=R - 0.004, minor_radius=0.008,
                                 major_segments=24, minor_segments=8,
                                 location=(0, -WALL / 2 - 0.002, 0.28), rotation=(math.pi / 2, 0, 0))
rim = bpy.context.active_object
# Handle: flattened rounded bar going down from the body edge.
handle = cyl((0, 0, 0.28 - R - 0.085), 0.018, 0.17, vertices=12, bevel=0.006)
handle.scale.x = 1.6
import bpy as _b
_b.context.view_layer.objects.active = handle
_b.ops.object.transform_apply(scale=True)
# Hanging hole at the end of the handle: a small torus instead of a boolean (cheaper).
_b.ops.mesh.primitive_torus_add(major_radius=0.016, minor_radius=0.009,
                                major_segments=16, minor_segments=8,
                                location=(0, 0, 0.28 - R - 0.17))
hole = _b.context.active_object
hole.scale.z = 0.6
_b.ops.object.transform_apply(scale=True)

parts = [(body, "arme-pan-corps"), (inner, "arme-pan-fond"), (rim, "arme-pan-corps"),
         (handle, "arme-pan-manche"), (hole, "encre")]
for o, c in parts:
    paint(o, mat, idx[c], N)

obj = join([p[0] for p in parts], "frying-pan")
move_origin_to(obj, (0, 0, 0.0))
finish(obj, palette_path, None, glb, png, preview_target=(0, 0, 0.14), preview_dist=1.0)
