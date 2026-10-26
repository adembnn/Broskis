# BROSKIS - Rubber duck "squeeze" clip (shape key + morph-weight action).
# Works on a COPY of duck/raw/rubber-duck.blend (never saved over).
#   blender.exe --background --python duck_anim.py
import bpy, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "duck", "raw", "rubber-duck.blend")
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
sc.render.fps = 30; sc.render.fps_base = 1.0
sc.frame_start = 0; sc.frame_end = 8

duck = bpy.data.objects['RubberDuck']
bpy.context.view_layer.objects.active = duck
# modifiers must be applied BEFORE shape keys (export_apply drops shape keys otherwise)
for m in list(duck.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)
assert not duck.modifiers

me = duck.data
zs = [v.co.z for v in me.vertices]
Z0, Z1 = min(zs), max(zs)                 # seat ... crown
CX, CY = 0.0, 0.0
ZB = 0.45                                 # body belly height: where the bulge peaks
H = Z1 - Z0
basis = duck.shape_key_add(name="Basis", from_mix=False)
sk = duck.shape_key_add(name="squeeze", from_mix=False)
SQ, BX, BY = 0.15, 0.08, 0.06
for i, v in enumerate(me.vertices):
    p = v.co
    # bulge profile: full at the belly, fades toward seat and crown (head still widens a bit)
    t = (p.z - ZB) / H
    prof = max(0.35, math.exp(-(t / 0.45) ** 2))
    if p.z < ZB: prof = max(prof, 0.6)
    nx = CX + (p.x - CX) * (1 + BX * prof)
    ny = CY + (p.y - CY) * (1 + BY * prof)
    nz = Z0 + (p.z - Z0) * (1 - SQ)        # squash toward the seat (grip stays put)
    sk.data[i].co = Vector((nx, ny, nz))
print(f"[duck] shape key squeeze: Z0={Z0:.3f} Z1={Z1:.3f}")

# action "squeeze" on the shape-key datablock: 0 -> 1 -> 0 over 0.25 s (7.5 frames @ 30 fps)
key = me.shape_keys
KEYS = [(0.0, 0.0), (2.5, 1.0), (7.5, 0.0)]       # 0, .083 s (fast squeeze), .25 s (slower release)
for fr, w in KEYS:
    sk.value = w
    sk.keyframe_insert("value", frame=fr)
act = key.animation_data.action; act.name = "squeeze"
def fcurves(a):
    if len(getattr(a, "fcurves", []) or []): return list(a.fcurves)
    out = []
    for layer in a.layers:
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out
for fc in fcurves(act):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
sk.value = 0.0

grip = bpy.data.objects['grip']
bpy.ops.object.select_all(action='DESELECT'); duck.select_set(True); grip.select_set(True)
GLB = os.path.join(HERE, "duck-anim.glb")
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, use_active_scene=True,
                          export_yup=True, export_apply=True, export_image_format='AUTO',
                          export_materials='EXPORT', export_extras=True,
                          export_morph=True, export_morph_normal=True,
                          export_animations=True, export_animation_mode='ACTIONS',
                          export_force_sampling=False, export_anim_slide_to_zero=False)
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "duck-anim.blend"))
print("[duck] exported", GLB)
