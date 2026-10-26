# BROSKIS - Ceramic garden gnome throwable ("Gnome Wrecker"). Headless, re-runnable:
#   blender.exe --background --python gnome.py [-- --nobake] [--tag=itN]
# Blender: +Z up, gnome faces -Y (glTF +Z after export_yup). Grip at the base.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(OUT, "raw"); PREV = os.path.join(OUT, "previews"); TEX = os.path.join(OUT, "tex")
for d in (RAW, PREV, TEX):
    os.makedirs(d, exist_ok=True)
SKIP_BAKE = "--nobake" in sys.argv
TAG = next((a.split("=")[1] for a in sys.argv if a.startswith("--tag=")), "v1")
NAME = "gnome"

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

def sphere(name, segs, rings, fn):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = fn(v.co.normalized())
    return to_obj(name, bm)

def frame(z):
    z = z.normalized(); up = Vector((0, 0, 1))
    x = up.cross(z)
    if x.length < 1e-4: x = Vector((1, 0, 0))
    x.normalize(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()

def ellipsoid(name, radii, center, basis=Matrix.Identity(3), warp=None, segs=48, rings=24):
    def fn(d):
        p = Vector((d.x * radii[0], d.y * radii[1], d.z * radii[2]))
        if warp: p = warp(p)
        return basis @ p + Vector(center)
    return sphere(name, segs, rings, fn)

def torus(name, R, rr, rz, nu, nv, mat):
    bm = bmesh.new(); rows = []
    for i in range(nu):
        a = 2 * math.pi * i / nu; row = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rad = R + rr * math.cos(b)
            row.append(bm.verts.new(mat @ Vector((rad * math.cos(a), rad * math.sin(a), rz * math.sin(b)))))
        rows.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rows[i][j], rows[(i + 1) % nu][j], rows[(i + 1) % nu][(j + 1) % nv], rows[i][(j + 1) % nv]))
    return to_obj(name, bm)

def bez(p0, p1, p2, p3, t):
    a = 1 - t
    return p0 * a**3 + p1 * 3 * a * a * t + p2 * 3 * a * t * t + p3 * t**3

def capsule(name, a, b, r0, r1):
    """Sausage from a to b (ellipsoid along the axis, slight taper)."""
    a, b = Vector(a), Vector(b); ax = b - a; L = ax.length
    B = frame(ax)
    def w(p):
        k = (p.z / (L / 2 + r0) + 1) / 2
        s = r0 + (r1 - r0) * k
        p.x *= s / r0; p.y *= s / r0
        return p
    return ellipsoid(name, (r0, r0, L / 2 + r0), (a + b) / 2, B, w, 32, 16)

# ---------------------------------------------------------------- layout
groups = {}      # organic groups: unioned by voxel remesh, then decimated to a budget
fixed = {}       # crisp parts kept as built

# grass base (bevelled rounded slab) - the fist holds it
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=0.33, radius2=0.31, depth=0.11,
                      matrix=Matrix.Translation((0, 0, 0.055)))
fixed['base'] = to_obj("base", bm)

# boots, toes up a little
for s, nm in ((1, 'R'), (-1, 'L')):
    def boot_w(p):
        p.z += 1.6 * max(0.0, -p.y - 0.04) ** 2
        if p.z < -0.03: p.z = -0.03 + (p.z + 0.03) * 0.3
        return p
    groups.setdefault('boots', []).append(
        ellipsoid("boot" + nm, (0.10, 0.15, 0.09), (s * 0.125, -0.07, 0.16),
                  Matrix.Rotation(math.radians(-s * 12), 3, 'Z'), boot_w))

# tunic: bell / pear with a belly
TC = Vector((0, 0.02, 0.44)); TR = (0.29, 0.27, 0.32)
def tunic_w(p):
    k = p.z / TR[2]
    flare = 1.0 + 0.16 * max(0.0, -k) ** 1.4
    shoulder = 1.0 - 0.10 * max(0.0, k) ** 2
    p.x *= flare * shoulder; p.y *= flare * shoulder
    if p.y < 0: p.y *= 1.0 + 0.10 * (1 - k * k)       # belly forward
    if p.z < -0.24: p.z = -0.24 + (p.z + 0.24) * 0.2   # flat hem
    return p
groups['tunic'] = [ellipsoid("tunic", TR, TC, warp=tunic_w, segs=64, rings=32)]
for s, nm in ((1, 'R'), (-1, 'L')):
    groups['tunic'].append(capsule("arm" + nm, (s * 0.22, 0.02, 0.62), (s * 0.31, -0.07, 0.42), 0.085, 0.10))

# belt + buckle
BZ = 0.275
fixed["belt"] = torus("belt", 0.268, 0.028, 0.042, 32, 6,
                      Matrix.Translation((0, -0.005, BZ)) @ Matrix.Diagonal((1.0, 1.0, 1.0, 1.0)))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -0.29, BZ)) @ Matrix.Diagonal((0.16, 0.05, 0.115, 1.0)))
fixed['buckle'] = to_obj("buckle", bm)

# skin: head, ears, mitten hands
HC = Vector((0, -0.02, 0.84)); HR = (0.20, 0.19, 0.20)
groups['skin'] = [ellipsoid("head", HR, HC)]
for s, nm in ((1, 'R'), (-1, 'L')):
    groups['skin'].append(ellipsoid("ear" + nm, (0.035, 0.06, 0.075), (s * 0.20, 0.0, 0.86),
                                    Matrix.Rotation(math.radians(s * 15), 3, 'Y')))
    groups['skin'].append(ellipsoid("hand" + nm, (0.08, 0.085, 0.085), (s * 0.325, -0.085, 0.37)))
# big round nose
def nose_w(p):
    if p.z < 0: p.x *= 1.0 + 0.12 * (-p.z / 0.085)
    return p
groups['nose'] = [ellipsoid("nose", (0.090, 0.080, 0.085), (0, -0.235, 0.795), warp=nose_w)]

# beard: main shield coming to a point + cheek fluff + moustache + brows
def beard_w(p):
    k = p.z / 0.22
    if k < 0:
        p.z *= 1.42
        p.x *= 1.0 - 0.50 * (-k) ** 1.6
        p.z -= 0.045 * (0.5 + 0.5 * math.cos(p.x / 0.26 * 3 * math.pi)) * ss(-0.4, -1.0, k)   # scalloped hem
    p.y += 0.16 * (p.x / 0.26) ** 2                    # wraps around the body
    p.y -= 0.13 * max(0.0, -k) ** 1.2                  # lower beard rides over the belly
    return p
groups['beard'] = [ellipsoid("beard", (0.26, 0.11, 0.22), (0, -0.20, 0.64), warp=beard_w, segs=64, rings=32)]
for s, nm in ((1, 'R'), (-1, 'L')):
    groups['beard'].append(ellipsoid("cheek" + nm, (0.11, 0.10, 0.13), (s * 0.135, -0.12, 0.73)))
    def mou_w(p, s=s):
        k = (p.x * s) / 0.10
        p.z -= 0.05 * max(0.0, k) ** 2                 # tips droop
        return p
    groups['beard'].append(ellipsoid("mous" + nm, (0.10, 0.05, 0.048), (s * 0.085, -0.255, 0.725),
                                     Matrix.Rotation(math.radians(s * 8), 3, 'Y'), mou_w))
    groups['beard'].append(ellipsoid("brow" + nm, (0.065, 0.035, 0.03), (s * 0.085, -0.185, 0.945),
                                     Matrix.Rotation(math.radians(-s * 12), 3, 'Y')))
groups['beard'].append(ellipsoid("nape", (0.20, 0.16, 0.10), (0, 0.01, 0.70)))

# pointy hat: tilted forward base, tip flops forward
H0 = Vector((0, 0.0, 0.965)); H1 = Vector((0, -0.05, 1.25)); H2 = Vector((0, -0.08, 1.50)); H3 = Vector((0.13, -0.27, 1.46))
def hat_r(t):
    r = 0.255 * (1 - t) ** 0.95 + 0.018
    r += 0.022 * (1 - ss(0.0, 0.08, t))                # rolled rim
    return r
bm = bmesh.new(); NH = 50; NV = 40; rings_ = []
for i in range(NH):
    t = i / (NH - 1)
    c = bez(H0, H1, H2, H3, t)
    tg = (bez(H0, H1, H2, H3, min(1, t + 0.01)) - bez(H0, H1, H2, H3, max(0, t - 0.01))).normalized()
    B = frame(tg)
    rr = hat_r(t)
    ring = []
    for j in range(NV):
        a = 2 * math.pi * j / NV
        ring.append(bm.verts.new(c + B @ Vector((rr * math.cos(a), rr * 1.0 * math.sin(a), 0))))
    rings_.append(ring)
for i in range(NH - 1):
    for j in range(NV):
        bm.faces.new((rings_[i][j], rings_[i][(j + 1) % NV], rings_[i + 1][(j + 1) % NV], rings_[i + 1][j]))
for ring, c in ((rings_[0], H0 - Vector((0, 0, 0.02))), (rings_[-1], H3 + (H3 - H2).normalized() * 0.02)):
    pole = bm.verts.new(c)
    for j in range(NV):
        bm.faces.new((ring[j], ring[(j + 1) % NV], pole))
groups['hat'] = [to_obj("hat", bm)]

# eyes on the face, peeking between nose and brim
for s, nm in ((1, 'R'), (-1, 'L')):
    dn = Vector((s * 0.40, -0.86, 0.30)).normalized()
    pos = HC + Vector((dn.x * HR[0], dn.y * HR[1], dn.z * HR[2])) * 0.985
    B = frame(dn)
    fixed['eye' + nm] = ellipsoid("eye" + nm, (0.040, 0.052, 0.018), pos, B, segs=12, rings=6)
    fixed['hl' + nm] = ellipsoid("hl" + nm, (0.013, 0.015, 0.006), pos + B @ Vector((-s * 0.008, 0.018, 0.016)), B, segs=8, rings=4)

BUDGET = {'beard': 1350, 'hat': 650, 'tunic': 1100, 'skin': 650, 'nose': 220, 'boots': 380}
PART_MAT = {'beard': 'white', 'hat': 'red', 'tunic': 'blue', 'skin': 'skin', 'nose': 'nose', 'boots': 'brown',
            'base': 'grass', 'belt': 'brown', 'buckle': 'gold', 'eyeR': 'ink', 'eyeL': 'ink', 'hlR': 'hl', 'hlL': 'hl'}

# ---------------------------------------------------------------- materials (bake)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

# shadow (cooler), base, highlight (warmer), gloss, edge
PAL = {
    'red':   ('#A8322E', '#E0452B', '#FF7A50', '#FFB08E', '#FFB89C'),
    'blue':  ('#2E58A8', '#4A8FE0', '#7EB8F2', '#DCEBFF', '#C4DDFF'),
    'white': ('#AEB6D0', '#F3EEE4', '#FFFDF6', '#FFFFFF', '#FFFFFF'),
    'skin':  ('#C97B6E', '#F5B894', '#FFD3B0', '#FFEEDD', '#FFE4D2'),
    'nose':  ('#C2565E', '#F07F78', '#FFA898', '#FFE2D8', '#FFD0C4'),
    'brown': ('#5A3428', '#8E5A36', '#B47C4E', '#E8C4A0', '#D4AA84'),
    'gold':  ('#C08A1A', '#F7C325', '#FFE070', '#FFF7D0', '#FFF0B8'),
    'grass': ('#3F7E44', '#78BE46', '#A6DC68', '#E2F6B8', '#D6F0A8'),
    'ink':   ('#1E140E', '#2B1D14', '#3E2C20', '#8A7868', '#6A5444'),
    'hl':    ('#E6E2DA', '#FFFFFF', '#FFFFFF', '#FFFFFF', '#FFFFFF'),
}
SIZE = 1.5
IMG = bpy.data.images.new(NAME + "_albedo", 1024, 1024, alpha=False)
IMG.colorspace_settings.name = 'sRGB'

def bake_mat(key):
    sh, base, hi, gl, ed = [lin(c) for c in PAL[key]]
    m = bpy.data.materials.new("bake_" + key); m.use_nodes = True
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
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Normal'], sep.inputs[0])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 16
    ao.inputs['Distance'].default_value = (0.08 if key == 'white' else 0.04) * SIZE
    aof = math_('POWER', ao.outputs['AO'], 1.3)
    c = mix(aof, sh, base)
    if key == 'white':
        # painted beard strands: thin wavy cool lines running down the beard
        tc = n.new('ShaderNodeTexCoord')
        wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs['Scale'].default_value = 3.6; wv.inputs['Distortion'].default_value = 4.0
        wv.inputs['Detail'].default_value = 1.0; wv.inputs['Detail Scale'].default_value = 1.5
        l.new(tc.outputs['Object'], wv.inputs['Vector'])
        strand = maprange(wv.outputs['Fac'], 0.16, 0.02, smooth=True)
        c = mix(math_('MULTIPLY', strand, 0.45), c, sh)
    top = math_('MULTIPLY', maprange(sep.outputs['Z'], 0.35, 1.0), 0.40)
    c = mix(top, c, hi)
    dp = n.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    l.new(geo.outputs['Normal'], dp.inputs[0]); dp.inputs[1].default_value = Vector((-0.62, -0.55, 0.56)).normalized()
    g = math_('MULTIPLY', maprange(dp.outputs['Value'], 0.80, 0.93, smooth=True), 0.55)
    c = mix(g, c, gl)
    bv = n.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = 0.01 * SIZE
    dp2 = n.new('ShaderNodeVectorMath'); dp2.operation = 'DOT_PRODUCT'
    l.new(bv.outputs['Normal'], dp2.inputs[0]); l.new(geo.outputs['Normal'], dp2.inputs[1])
    e = maprange(dp2.outputs['Value'], 0.975, 0.86)
    up = maprange(sep.outputs['Z'], -0.2, 0.6)
    e = math_('MULTIPLY', math_('MULTIPLY', e, up), 0.85)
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

MATS = {k: bake_mat(k) for k in PAL}

def select_only(*obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]

# ---------------------------------------------------------------- build parts
parts = {}
fixed_tris = 0
for name, ob in fixed.items():
    select_only(ob)
    if name in ('base', 'buckle'):
        bev = ob.modifiers.new("bev", 'BEVEL')
        bev.limit_method = 'ANGLE'; bev.angle_limit = math.radians(40)
        bev.width = {'base': 0.035, 'buckle': 0.018, 'belt': 0.01}[name]; bev.segments = 2
        bev.harden_normals = True; bev.use_clamp_overlap = True
        bpy.ops.object.modifier_apply(modifier="bev")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    parts[name] = ob; fixed_tris += tris_of(ob)
print(f"[{NAME}] fixed parts tris={fixed_tris}")

for gname, obs in groups.items():
    select_only(*obs)
    bpy.ops.object.join()
    ob = obs[0]; ob.name = gname
    rm = ob.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.0065
    bpy.ops.object.modifier_apply(modifier="rm")
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for _ in range(6):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(ob.data); bm.free()
    hi = tris_of(ob)
    dec = ob.modifiers.new("dec", 'DECIMATE'); dec.ratio = BUDGET[gname] / hi
    bpy.ops.object.modifier_apply(modifier="dec")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(70))
    print(f"[{NAME}] group {gname}: {hi} -> {tris_of(ob)} tris")
    parts[gname] = ob

for name, ob in parts.items():
    ob.data.materials.clear(); ob.data.materials.append(MATS[PART_MAT[name]])

select_only(parts['tunic'], *[o for k, o in parts.items() if k != 'tunic'])
bpy.ops.object.join()
gn = parts['tunic']; gn.name = "GnomeWrecker"; gn.data.name = "GnomeWrecker"

# normals: recalc per island, verify signed volume per island
bm = bmesh.new(); bm.from_mesh(gn.data)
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
bm.to_mesh(gn.data); bm.free()
TRIS = tris_of(gn)
print(f"[{NAME}] islands={len(islands)} inverted={bad} tris={TRIS}")
print(f"[{NAME}] island volumes:", ["%.4f" % v for v in vols])

# UV
me = gn.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="UVMap")
select_only(gn)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method='FRACTION', island_margin=0.006,
                         area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- bake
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

if not SKIP_BAKE:
    fm = bpy.data.materials.new("GnomeWrecker"); fm.use_nodes = True
    fn_ = fm.node_tree.nodes; fn_.clear()
    fout = fn_.new('ShaderNodeOutputMaterial'); bsdf = fn_.new('ShaderNodeBsdfPrincipled')
    fm.node_tree.links.new(bsdf.outputs[0], fout.inputs['Surface'])
    tex = fn_.new('ShaderNodeTexImage'); tex.image = IMG
    fm.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.6
    me.materials.clear(); me.materials.append(fm)
    for p in me.polygons: p.material_index = 0
    for m in list(MATS.values()): bpy.data.materials.remove(m)
    IMG.pack()
while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])

# grip: centre of the grass base
grip = bpy.data.objects.new("grip", None); grip.empty_display_size = 0.1
scene.collection.objects.link(grip); grip.parent = gn
grip.location = (0.0, 0.0, 0.055)
print(f"[{NAME}] grip at", tuple(grip.location))

if not SKIP_BAKE:
    select_only(gn, grip)
    GLB = os.path.join(RAW, NAME + ".glb")
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_yup=True, export_apply=True, export_image_format='AUTO',
                              export_materials='EXPORT', export_extras=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAW, NAME + ".blend"))

# ---------------------------------------------------------------- previews
bb = [gn.matrix_world @ Vector(c) for c in gn.bound_box]
target = sum(bb, Vector()) / 8
cam_d = bpy.data.cameras.new("cam"); cam_d.type = 'ORTHO'; cam_d.ortho_scale = 1.85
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
    sh_.light = 'STUDIO'; sh_.color_type = 'MATERIAL'; sh_.show_cavity = True
    for k, m in MATS.items(): m.diffuse_color = lin(PAL[k][1])
    shoot(f"clay_{TAG}", VIEWS); sys.exit(0)
sh_.light = 'FLAT'; sh_.color_type = 'TEXTURE'; sh_.background_type = 'WORLD'
shoot(f"albedo_{TAG}", VIEWS)
sh_.color_type = 'SINGLE'; sh_.single_color = (0, 0, 0)
world.color = (1, 1, 1)
scene.render.resolution_x = scene.render.resolution_y = 200
shoot(f"sil_{TAG}", {'front': VIEWS['front']})
scene.render.resolution_x = scene.render.resolution_y = 640
world.color = (0.55, 0.55, 0.6)
sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 2.5
sun = bpy.data.objects.new("sun", sun_d); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30))
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24
shoot(f"lit_{TAG}", {'three4': VIEWS['three4']})
print(f"[{NAME}] done")
