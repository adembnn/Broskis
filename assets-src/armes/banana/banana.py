# BROSKIS - Banana boomerang throwable ("Boomernana"). Headless, re-runnable:
#   blender.exe --background --python banana.py [-- --nobake]
# Blender: +Z up, banana arch seen from -Y (glTF +Z after export_yup). Grip on the stem.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, noise

OUT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(OUT, "raw"); PREV = os.path.join(OUT, "previews"); TEX = os.path.join(OUT, "tex")
for d in (RAW, PREV, TEX):
    os.makedirs(d, exist_ok=True)
SKIP_BAKE = "--nobake" in sys.argv
TAG = next((a.split("=")[1] for a in sys.argv if a.startswith("--tag=")), "v1")
NAME = "banana"
BUDGET = 5200

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def tris_of(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def to_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

def tube(name, centers, frames, radius_fn, nv):
    """Closed tube: rings around each centre (frame = (N, B)), poles at both ends."""
    bm = bmesh.new(); rings = []
    for i, (c, (N, B)) in enumerate(zip(centers, frames)):
        ring = []
        for j in range(nv):
            th = 2 * math.pi * j / nv
            r = radius_fn(i, th)
            ring.append(bm.verts.new(c + N * (r * math.cos(th)) + B * (r * math.sin(th))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(nv):
            bm.faces.new((a[j], a[(j + 1) % nv], b[(j + 1) % nv], b[j]))
    for ring, c in ((rings[0], centers[0]), (rings[-1], centers[-1])):
        pole = bm.verts.new(c)
        for j in range(nv):
            bm.faces.new((ring[j], ring[(j + 1) % nv], pole))
    return to_obj(name, bm)

# ---------------------------------------------------------------- spine
RS = 0.54
A0, A1 = math.radians(162), math.radians(20)
ZOFF = -0.30
def arc(u):
    a = A0 + (A1 - A0) * u
    return Vector((RS * math.cos(a), 0.0, RS * math.sin(a) + ZOFF))
def arc_n(u):
    a = A0 + (A1 - A0) * u
    return Vector((math.cos(a), 0.0, math.sin(a)))
Y = Vector((0, 1, 0))

# body profile (fraction of RMAX), u in [U_NUB, 1]
RMAX = 0.205
U_NUB = -0.045
def body_r(u):
    if u < 0:
        k = u / U_NUB                     # 0 at nub base -> 1 at nub end
        return 0.050 * (1.0 - 0.18 * k) * math.sqrt(max(0.0, 1 - ss(0.75, 1.0, k) ** 2 * 0.85))
    left = 0.32 + 0.68 * ss(0.0, 0.32, u) ** 0.6
    right = 1.0 - 0.64 * ss(0.50, 1.0, u)
    belly = 1.0 + 0.05 * math.sin(math.pi * u)
    return RMAX * left * right * belly

def pent(th, sharp):
    # rounded pentagon cross-section: corners 1.0, faces ~0.82 (softened by `sharp`)
    seg = 2 * math.pi / 5
    x = ((th + seg / 2) % seg) - seg / 2
    p = math.cos(seg / 2) / math.cos(x)
    return (p ** sharp) / (1.0 + 0.0 * sharp)

NU = 240; NV = 64
us = [U_NUB + (1.0 - U_NUB) * i / (NU - 1) for i in range(NU)]
centers, frames = [], []
for u in us:
    centers.append(arc(u)); frames.append((arc_n(u), Y))
def body_rad(i, th):
    u = us[i]
    sharp = 1.05 * ss(-0.02, 0.18, u) * (1 - 0.4 * ss(0.85, 1.0, u))
    r = body_r(u) * pent(th - math.pi / 2, sharp)   # a ridge on the outer (convex) side
    r *= 1.0 + 0.012 * noise.noise(Vector((u * 9, th, 0.3)))
    return r
body = tube("body", centers, frames, body_rad, NV)

# stem: continues from the arc end, bends down, flared cut end
T_END = (arc(1.0) - arc(0.995)).normalized()
STEM_L = 0.22
NS = 60
S0 = arc(0.965)
stem_c, stem_f, stem_s = [], [], []
P = S0.copy(); D = T_END.copy()
for i in range(NS):
    s = i / (NS - 1)
    stem_c.append(P.copy()); stem_s.append(s)
    nrm = Y.cross(D).normalized()
    stem_f.append((nrm, Y))
    P = P + D * (STEM_L / (NS - 1))
    ang = math.radians(-30) / (NS - 1)            # gentle droop
    D = (Matrix.Rotation(ang, 3, 'Y') @ D).normalized()
STEM_END = stem_c[-1].copy(); STEM_DIR = (stem_c[-1] - stem_c[-2]).normalized()
def stem_rad(i, th):
    s = stem_s[i]
    base = 0.082 - 0.020 * ss(0.0, 0.45, s) + 0.022 * ss(0.80, 0.97, s)
    sq = 1.0 / (abs(math.cos(th + math.pi / 4)) ** 4 + abs(math.sin(th + math.pi / 4)) ** 4) ** 0.25
    r = base * (0.86 + 0.14 * (sq - 1.0) / 0.19)
    if s > 0.985:
        r *= 0.6                                   # flat-ish cut face
    return r
stem = tube("stem", stem_c, stem_f, stem_rad, 24)

# ---------------------------------------------------------------- union, decimate
bpy.ops.object.select_all(action='DESELECT')
for ob in (body, stem): ob.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
rm = body.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.0065
bpy.ops.object.modifier_apply(modifier="rm")
# soften the body/stem junction only
bm = bmesh.new(); bm.from_mesh(body.data)
J = arc(0.985)
sel = [v for v in bm.verts if (v.co - J).length < 0.11]
for _ in range(25):
    bmesh.ops.smooth_vert(bm, verts=sel, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
for _ in range(4):
    bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(body.data); bm.free()
hi = tris_of(body)
dec = body.modifiers.new("dec", 'DECIMATE'); dec.ratio = BUDGET / hi
bpy.ops.object.modifier_apply(modifier="dec")
ban = body; ban.name = "Boomernana"; ban.data.name = "Boomernana"

# ---------------------------------------------------------------- normals check
bm = bmesh.new(); bm.from_mesh(ban.data)
bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.faces.ensure_lookup_table()
seen = set(); islands = []
for f in bm.faces:
    if f.index in seen: continue
    stack = [f]; isl = []; seen.add(f.index)
    while stack:
        g = stack.pop(); isl.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index); stack.append(h)
    islands.append(isl)
vols = []
for isl in islands:
    vol = 0.0
    for f in isl:
        vs = [v.co for v in f.verts]
        for k in range(1, len(vs) - 1):
            vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
    vols.append(vol)
bad = sum(1 for v in vols if v <= 0)
bm.to_mesh(ban.data); bm.free()
TRIS = tris_of(ban)
print(f"[{NAME}] islands={len(islands)} inverted={bad} tris={TRIS}")
print(f"[{NAME}] island volumes:", ["%.4f" % v for v in vols])

bpy.ops.object.select_all(action='DESELECT'); ban.select_set(True); bpy.context.view_layer.objects.active = ban
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(80))

# UV
me = ban.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method='FRACTION', island_margin=0.006,
                         area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- bake material
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

# shadow, base, highlight, gloss, edge
PAL = {
    'yellow': ('#D9971C', '#FFD43A', '#FFE57A', '#FFF2B8', '#FFF3C4'),
    'ochre':  ('#B97A12', '#EBB02A', '#F7CB55', '#FFE9A8', '#FFE6A0'),
    'green':  ('#5C8F2A', '#8DC43C', '#B9E06A', '#E4F5B4', '#E0F2B0'),
    'brown':  ('#4A2C1C', '#74472A', '#94643E', '#C49A72', '#B08460'),
}
SIZE = 1.4
IMG = bpy.data.images.new(NAME + "_albedo", 1024, 1024, alpha=False)
IMG.colorspace_settings.name = 'sRGB'

def bake_mat():
    m = bpy.data.materials.new("bake_" + NAME); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    n.clear()
    out = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission')
    l.new(em.outputs[0], out.inputs['Surface'])
    geo = n.new('ShaderNodeNewGeometry')
    def mix(fac, a, b, blend='MIX'):
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.clamp_factor = True; mx.blend_type = blend
        if isinstance(fac, float): mx.inputs[0].default_value = fac
        else: l.new(fac, mx.inputs[0])
        if isinstance(a, tuple): mx.inputs[6].default_value = a
        else: l.new(a, mx.inputs[6])
        if isinstance(b, tuple): mx.inputs[7].default_value = b
        else: l.new(b, mx.inputs[7])
        return mx.outputs[2]
    def maprange(sock, a, b, c=0.0, d=1.0, smooth=False):
        mr = n.new('ShaderNodeMapRange'); mr.clamp = True
        if smooth: mr.interpolation_type = 'SMOOTHSTEP'
        l.new(sock, mr.inputs['Value'])
        mr.inputs['From Min'].default_value = a; mr.inputs['From Max'].default_value = b
        mr.inputs['To Min'].default_value = c; mr.inputs['To Max'].default_value = d
        return mr.outputs['Result']
    def math_(op, a, b=None):
        mn = n.new('ShaderNodeMath'); mn.operation = op
        if isinstance(a, float): mn.inputs[0].default_value = a
        else: l.new(a, mn.inputs[0])
        if b is not None:
            if isinstance(b, float): mn.inputs[1].default_value = b
            else: l.new(b, mn.inputs[1])
        return mn.outputs[0]
    # analytic zone masks from object-space position (crisp, independent of the low-poly mesh)
    tc = n.new('ShaderNodeTexCoord')
    ps = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], ps.inputs[0])
    px, py, pz = ps.outputs[0], ps.outputs[1], ps.outputs[2]
    dz = math_('SUBTRACT', pz, ZOFF)
    phi = math_('ARCTAN2', dz, px)
    u = math_('MULTIPLY', math_('SUBTRACT', phi, A0), 1.0 / (A1 - A0))
    green = maprange(u, 0.86, 1.05, smooth=True)
    nub = maprange(u, -0.006, -0.016, smooth=True)
    vd = n.new('ShaderNodeVectorMath'); vd.operation = 'SUBTRACT'
    l.new(tc.outputs['Object'], vd.inputs[0]); vd.inputs[1].default_value = STEM_END
    vdot = n.new('ShaderNodeVectorMath'); vdot.operation = 'DOT_PRODUCT'
    l.new(vd.outputs[0], vdot.inputs[0]); vdot.inputs[1].default_value = STEM_DIR
    cut = maprange(vdot.outputs['Value'], -0.016, -0.010)
    brown = math_('MAXIMUM', nub, cut)
    rho = math_('SQRT', math_('ADD', math_('MULTIPLY', px, px), math_('MULTIPLY', dz, dz)))
    th = math_('ARCTAN2', py, math_('SUBTRACT', rho, RS))
    inner = maprange(math_('COSINE', th), -0.05, -0.55, smooth=True)
    inner = math_('MULTIPLY', inner, math_('SUBTRACT', 1.0, green))
    c5 = math_('COSINE', math_('MULTIPLY', math_('SUBTRACT', th, math.pi / 2), 5.0))
    ridge = maprange(c5, -0.82, -0.97, smooth=True)
    ridge = math_('MULTIPLY', math_('MULTIPLY', ridge, math_('SUBTRACT', 1.0, green)), maprange(u, 0.02, 0.12))
    slots = []
    for k in range(5):
        c = mix(math_('MULTIPLY', inner, 0.9), lin(PAL['yellow'][k]), lin(PAL['ochre'][k]))
        c = mix(math_('MULTIPLY', ridge, 0.35), c, lin(PAL['yellow'][3]))
        c = mix(green, c, lin(PAL['green'][k]))
        c = mix(brown, c, lin(PAL['brown'][k]))
        slots.append(c)
    sh, base, hi, gl, ed = slots
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Normal'], sep.inputs[0])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 16
    ao.inputs['Distance'].default_value = 0.05 * SIZE
    aof = math_('POWER', ao.outputs['AO'], 1.3)
    c = mix(aof, sh, base)
    top = math_('MULTIPLY', maprange(sep.outputs['Z'], 0.35, 1.0), 0.40)
    c = mix(top, c, hi)
    dp = n.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    l.new(geo.outputs['Normal'], dp.inputs[0]); dp.inputs[1].default_value = Vector((-0.62, -0.55, 0.56)).normalized()
    g = math_('MULTIPLY', maprange(dp.outputs['Value'], 0.80, 0.93, smooth=True), 0.55)
    c = mix(g, c, gl)
    bv = n.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = 0.012 * SIZE
    dp2 = n.new('ShaderNodeVectorMath'); dp2.operation = 'DOT_PRODUCT'
    l.new(bv.outputs['Normal'], dp2.inputs[0]); l.new(geo.outputs['Normal'], dp2.inputs[1])
    e = maprange(dp2.outputs['Value'], 0.985, 0.90)
    up = maprange(sep.outputs['Z'], -0.2, 0.6)
    e = math_('MULTIPLY', math_('MULTIPLY', e, up), 0.8)
    c = mix(e, c, ed)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0
    nf = maprange(nz.outputs['Fac'], 0.0, 1.0, 0.94, 1.06)
    cn = n.new('ShaderNodeCombineColor')
    for k in range(3): l.new(nf, cn.inputs[k])
    c = mix(1.0, c, cn.outputs[0], blend='MULTIPLY')
    l.new(c, em.inputs['Color'])
    it = n.new('ShaderNodeTexImage'); it.image = IMG
    n.active = it; it.select = True
    return m

BM = bake_mat()
me.materials.clear(); me.materials.append(BM)

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 64
scene.render.bake.margin = 12
scene.render.bake.margin_type = 'EXTEND'
ALB = os.path.join(TEX, NAME + "_albedo.png")
if not SKIP_BAKE:
    bpy.ops.object.bake(type='EMIT')
    IMG.filepath_raw = ALB; IMG.file_format = 'PNG'; IMG.save()
    print(f"[{NAME}] baked ->", ALB)

fm = bpy.data.materials.new("Boomernana"); fm.use_nodes = True
fn_ = fm.node_tree.nodes; fn_.clear()
fout = fn_.new('ShaderNodeOutputMaterial'); bsdf = fn_.new('ShaderNodeBsdfPrincipled')
fm.node_tree.links.new(bsdf.outputs[0], fout.inputs['Surface'])
tex = fn_.new('ShaderNodeTexImage'); tex.image = IMG
fm.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.8
me.materials.clear(); me.materials.append(fm)
while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
if not SKIP_BAKE: IMG.pack()
bpy.data.materials.remove(BM)

# grip: middle of the stem (the fist closes on the stem)
GRIP = stem_c[NS // 2].copy()
grip = bpy.data.objects.new("grip", None); grip.empty_display_size = 0.1
scene.collection.objects.link(grip); grip.parent = ban
grip.location = GRIP
print(f"[{NAME}] grip at", tuple(round(x, 3) for x in grip.location))

if not SKIP_BAKE:
    bpy.ops.object.select_all(action='DESELECT'); ban.select_set(True); grip.select_set(True)
    bpy.context.view_layer.objects.active = ban
    GLB = os.path.join(RAW, NAME + ".glb")
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_yup=True, export_apply=True, export_image_format='AUTO',
                              export_materials='EXPORT', export_extras=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAW, NAME + ".blend"))

# ---------------------------------------------------------------- previews
bb = [ban.matrix_world @ Vector(c) for c in ban.bound_box]
target = sum(bb, Vector()) / 8
cam_d = bpy.data.cameras.new("cam"); cam_d.type = 'ORTHO'; cam_d.ortho_scale = 1.9
cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
VIEWS = {'front': Vector((0, -1, 0.05)), 'three4': Vector((0.75, -0.95, 0.65)),
         'side': Vector((1, 0, 0.05)), 'back': Vector((-0.3, 1, 0.35))}
scene.render.resolution_x = scene.render.resolution_y = 640
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wn.clear()
wb = wn.new('ShaderNodeBackground'); wo = wn.new('ShaderNodeOutputWorld')
world.node_tree.links.new(wb.outputs[0], wo.inputs[0])
wb.inputs['Color'].default_value = (0.55, 0.55, 0.6, 1); wb.inputs['Strength'].default_value = 0.7
world.color = (0.55, 0.55, 0.6)

def shoot(tag, views):
    for vn, v in views.items():
        cam.location = target + v.normalized() * 6
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(PREV, f"{tag}_{vn}.png")
        bpy.ops.render.render(write_still=True)

scene.render.engine = 'BLENDER_WORKBENCH'
sh_ = scene.display.shading
if SKIP_BAKE:
    sh_.light = 'STUDIO'; sh_.color_type = 'SINGLE'; sh_.show_cavity = True
    shoot(f"clay_{TAG}", VIEWS); sys.exit(0)
sh_.light = 'FLAT'; sh_.color_type = 'TEXTURE'; sh_.background_type = 'WORLD'
shoot(f"albedo_{TAG}", VIEWS)
# black silhouette
sh_.color_type = 'SINGLE'; sh_.single_color = (0, 0, 0); sh_.background_type = 'VIEWPORT'
sh_.background_color = (1, 1, 1); world.color = (1, 1, 1); sh_.light = 'FLAT'
scene.render.resolution_x = scene.render.resolution_y = 200
shoot(f"sil_{TAG}", {'front': VIEWS['front']})
scene.render.resolution_x = scene.render.resolution_y = 640
world.color = (0.55, 0.55, 0.6)
# lit look
sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 2.5
sun = bpy.data.objects.new("sun", sun_d); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30))
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24
shoot(f"lit_{TAG}", {'three4': VIEWS['three4']})
print(f"[{NAME}] done")
