# Rubber duck ("Quack Attack", preset-rubber-duck): the organic test of the spike.
# Metaballs (body + head + tail) converted to mesh, plus separate ico-spheres for
# the beak and eyes. Side profile faces +Z (glTF): long axis along X, beak toward +X.
# Built at ~50 cm then scaled to the real 9 cm (catalogue sizeM), origin under the body.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import argv, load_palette, clear, make_palette_material, paint, sphere, join, move_origin_to, decimate_to, export_glb, render_preview

args = argv()
palette_path, glb, png = args[0], args[1], args[2]
names, colors, idx = load_palette(palette_path)
clear()
mat = make_palette_material(names, colors)
N = len(names)
S = 0.09  # final height scale: the duck is ~0.5 m in build space, 9 cm in hand

# --- Metaball body (build units, ~0.5 m tall) --------------------------------
mb = bpy.data.metaballs.new("duck")
mb.resolution = 0.03
mb.render_resolution = 0.012
mobj = bpy.data.objects.new("duck", mb)
bpy.context.collection.objects.link(mobj)

def blob(co, r):
    e = mb.elements.new()
    e.co = co
    e.radius = r

blob((0.00, 0, 0.13), 0.25)   # fat body, sitting low
blob((0.17, 0, 0.33), 0.155)  # head
blob((0.09, 0, 0.235), 0.14)  # neck, joins body and head
blob((-0.235, 0, 0.21), 0.09) # tail tip, rising

bpy.context.view_layer.objects.active = mobj
mobj.select_set(True)
bpy.ops.object.convert(target="MESH")
body = bpy.context.active_object
body.scale.y = 0.8  # ducks are slimmer across than long
bpy.ops.object.transform_apply(scale=True)
for p in body.data.polygons:
    p.use_smooth = True

# --- Beak: two squashed spheres in front of the head (+X) --------------------
beak_top = sphere((0.315, 0, 0.345), (0.085, 0.055, 0.040), subdiv=2)
beak_low = sphere((0.305, 0, 0.305), (0.065, 0.045, 0.030), subdiv=2)

# --- Eyes: ON the head surface (head centre 0.17/0/0.33, r 0.155) -------------
eye = lambda y: sphere((0.255, y, 0.385), (0.022, 0.022, 0.022), subdiv=2)
eye_l, eye_r = eye(0.115), eye(-0.115)

parts = [(body, "arme-duck-corps"), (beak_top, "arme-duck-bec"), (beak_low, "arme-duck-bec"),
         (eye_l, "encre"), (eye_r, "encre")]
for o, c in parts:
    paint(o, mat, idx[c], N)

obj = join([p[0] for p in parts], "rubber-duck")
obj.scale = (S, S, S)
bpy.ops.object.transform_apply(scale=True)
move_origin_to(obj, (0, 0, 0.0))
n = decimate_to(obj, 1500)
print(f"TRIS {n}")
export_glb(glb)
render_preview(png, target=(0.02, 0, 0.04), dist=0.42)
