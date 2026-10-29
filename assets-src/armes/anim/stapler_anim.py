# BROSKIS - Stapler "fire" clip: jaw (red top arm) hinges at the rear pin.
# Works on a COPY: opens weapons-v2.blend, never saves over it.
#   blender.exe --background --python stapler_anim.py
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "weapons-v2.blend")
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.data.scenes['Stapler']
bpy.context.window.scene = sc
sc.render.fps = 30; sc.render.fps_base = 1.0
sc.frame_start = 0; sc.frame_end = 6

body = bpy.data.objects['Stapler']
PIVOT = Vector((-0.150, 0.0, 0.074))  # hinge pin centre (island bbox x -0.161..-0.139, z 0.063..0.085)

# --- select the jaw: the connected pieces that sit above the steel strip
#     (red top arm x -0.175..0.076 z 0.064..0.128 + its two rivet caps at x~-0.135 z~0.095)
me = body.data
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
seen = set(); islands = []
for f in bm.faces:
    if f.index in seen: continue
    st = [f]; seen.add(f.index); cur = []
    while st:
        g = st.pop(); cur.append(g)
        for v in g.verts:
            for h in v.link_faces:
                if h.index not in seen: seen.add(h.index); st.append(h)
    islands.append(cur)
jaw_faces = []
for isl in islands:
    vs = {v for f in isl for v in f.verts}
    mn = [min(v.co[k] for v in vs) for k in range(3)]; mx = [max(v.co[k] for v in vs) for k in range(3)]
    arm = mn[2] > 0.060 and mn[0] < -0.17 and mx[0] < 0.09          # top arm shell
    rivet = mn[2] > 0.085 and mx[0] < -0.12 and mn[0] > -0.15        # caps on the arm side
    if arm or rivet:
        jaw_faces += [f.index for f in isl]
        print(f"[stapler] jaw island: {len(isl)} faces min={[round(x,3) for x in mn]} max={[round(x,3) for x in mx]}")
bm.free()
assert len(jaw_faces) > 0
for p in me.polygons: p.select = p.index in jaw_faces
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
bpy.ops.object.mode_set(mode='OBJECT')
for p in me.polygons: p.select = p.index in jaw_faces
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.separate(type='SELECTED')
bpy.ops.object.mode_set(mode='OBJECT')
jaw = [o for o in bpy.context.selected_objects if o is not body][0]
jaw.name = "jaw"; jaw.data.name = "StaplerJaw"
# origin at the hinge, parented to the body (body is at identity)
jaw.data.transform(Matrix.Translation(-PIVOT))
jaw.parent = body; jaw.matrix_parent_inverse = Matrix.Identity(4)
jaw.location = PIVOT
print(f"[stapler] body faces={len(body.data.polygons)} jaw faces={len(jaw.data.polygons)}")

# --- action "fire": open -18 deg about Y (front end up), hold, snap shut. 0.18 s @ 30 fps
jaw.rotation_mode = 'QUATERNION'
KEYS = [(0.0, 0.0), (2.4, -18.0), (3.3, -18.0), (5.4, 0.0)]  # (frame, deg) -> 0, .08, .11, .18 s
for fr, deg in KEYS:
    jaw.rotation_quaternion = Quaternion((0, 1, 0), math.radians(deg))
    jaw.keyframe_insert("rotation_quaternion", frame=fr)
act = jaw.animation_data.action; act.name = "fire"
def fcurves(a):
    if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])):
        return list(a.fcurves)
    out = []
    for layer in a.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out
for fc in fcurves(act):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
jaw.rotation_quaternion = (1, 0, 0, 0)

# bake bookkeeping (per-face material index list) would be exported as a huge mesh extra: drop it on the copy
for m in (body.data, jaw.data):
    if "bake_mat_idx" in m: del m["bake_mat_idx"]

# --- export with grip renamed (the other scene's 'grip' is moved aside first)
other = bpy.data.objects.get("grip")
if other: other.name = "grip__fryingpan_tmp"
g = bpy.data.objects['grip_stapler']; g.name = "grip"
bpy.ops.object.select_all(action='DESELECT')
for o in (body, jaw, g): o.select_set(True)
bpy.context.view_layer.objects.active = body
GLB = os.path.join(HERE, "stapler-anim.glb")
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, use_active_scene=True,
                          export_yup=True, export_apply=True, export_image_format='AUTO',
                          export_materials='EXPORT', export_extras=True,
                          export_animations=True, export_animation_mode='ACTIONS',
                          export_force_sampling=False, export_anim_slide_to_zero=False)
g.name = "grip_stapler"
if other: other.name = "grip"
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "stapler-anim.blend"))
print("[stapler] exported", GLB)
