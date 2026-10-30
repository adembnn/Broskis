# BROSKIS - Rubber duck grenade ("Quack Attack"). Headless, re-runnable:
#   blender.exe --background --python duck.py
# Blender: +Z up, duck faces -Y (glTF +Z after export_yup).
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(OUT, "raw"); PREV = os.path.join(OUT, "previews"); TEX = os.path.join(OUT, "tex")
for d in (RAW, PREV, TEX):
    os.makedirs(d, exist_ok=True)
SKIP_BAKE = "--nobake" in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def to_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

GROOVE = {}
def sphere(name, segs, rings, fn, attr=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    lay = bm.verts.layers.float_color.new("groove") if attr else None
    for v in bm.verts:
        v.co = fn(v.co.normalized())
        if attr:
            g = GROOVE['last']; v[lay] = (g, g, g, 1.0)
    return to_obj(name, bm)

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

def frame(z):
    z = z.normalized(); up = Vector((0, 0, 1))
    x = up.cross(z)
    if x.length < 1e-4: x = Vector((1, 0, 0))
    x.normalize(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()  # columns

def ellipsoid(name, segs, rings, radii, center, basis=Matrix.Identity(3), warp=None):
    def fn(d):
        p = Vector((d.x * radii[0], d.y * radii[1], d.z * radii[2]))
        if warp: p = warp(p)
        return basis @ p + Vector(center)
    return sphere(name, segs, rings, fn)

# ---------------------------------------------------------------- shapes
BC = Vector((0, 0.08, 0.44)); BR = (0.50, 0.62, 0.42)
HC = Vector((0, -0.37, 0.98)); HR = (0.37, 0.35, 0.36)
SEG, RING = 160, 80
FILLET_IT = 60
NECK_C, NECK_R = (0, -0.22, 0.81), (0.30, 0.30, 0.19)

def body_fn(u):
    # high-res body, grenade pillows from continuous functions (decimated later)
    d = Vector((u.x, u.y, u.z))
    a = math.atan2(d.y, d.x); e = math.asin(max(-1, min(1, d.z)))
    sv = abs(math.sin(7 * a)); sh = abs(math.sin(e * math.pi / math.radians(24)))
    pillow = min(sv / 0.6, 1.0) ** 0.6 * min(sh / 0.6, 1.0) ** 0.6
    w = max(ss(-0.80, -0.45, d.y), 0.45 * ss(0.42, 0.62, abs(d.x)))
    w *= (1 - ss(0.45, 0.68, d.y)) * (1 - ss(0.62, 0.85, d.z)) * (1 - ss(-0.45, -0.70, d.z))
    r = 1 - 0.10 * w * (1 - pillow)
    p = Vector((d.x * BR[0] * r, d.y * BR[1] * r, d.z * BR[2] * r))
    # chest: fuller, rounder front
    f = ss(-0.2, -0.9, d.y)
    p.z += 0.04 * f
    # tail flick
    t = ss(0.45, 1.0, d.y)
    p.z += 0.42 * t ** 1.6 + 0.05 * t * d.z
    p.y += 0.10 * t
    p.x *= (1 - 0.55 * t)
    # flat seat
    if p.z < -0.30:
        p.z = -0.30 + (p.z + 0.30) * 0.25
    return p + BC

parts = {}
body_hi = sphere("body", SEG, RING, body_fn)

def head_warp(p):
    # cheeks puff slightly, crown a bit taller
    p.z *= 1.0 + 0.06 * max(0.0, p.z / HR[2])
    return p
head_hi = ellipsoid("head", 64, 32, HR, HC, warp=head_warp)
# neck blend blob: fills the crease between head and back
neck_hi = ellipsoid("neck", 48, 24, NECK_R, NECK_C)

def beak_warp(scale_smile):
    def w(p):
        p.z += scale_smile * p.x * p.x * ss(0.1, -1.0, p.y / 0.2)
        p.x *= 1.0 + 0.25 * ss(0.0, -0.2, p.y)   # wider at the tip (duck bill)
        return p
    return w
tilt = Matrix.Rotation(math.radians(-8), 3, 'X')
parts['beak_up'] = ellipsoid("beak_up", 16, 8, (0.22, 0.22, 0.072), HC + Vector((0, -0.31, -0.07)), tilt, beak_warp(0.9))
def lower_warp(p):
    # one curved lower bill: U-shaped smile, corners rise to the upper bill, tip drops open
    k = p.x / 0.19
    p.z += 0.09 * k * k
    p.z -= 0.02 * ss(0.0, -0.15, p.y) * (1 - k * k)
    p.x *= 1.0 + 0.35 * ss(0.05, -0.15, p.y)
    return p
tilt2 = Matrix.Rotation(math.radians(24), 3, 'X')
parts['beak_lo'] = ellipsoid("beak_lo", 16, 6, (0.19, 0.16, 0.045), HC + Vector((0, -0.27, -0.20)), tilt2, lower_warp)
parts['mouth'] = ellipsoid("mouth", 10, 5, (0.15, 0.14, 0.075), HC + Vector((0, -0.27, -0.13)))

for s, nm in ((1, 'R'), (-1, 'L')):
    dn = Vector((s * 0.50, -0.76, 0.40)).normalized()
    pos = HC + Vector((dn.x * HR[0], dn.y * HR[1], dn.z * HR[2])) * 0.975
    B = frame(dn)
    parts['eye' + nm] = ellipsoid("eye" + nm, 16, 6, (0.082, 0.104, 0.034), pos, B)
    hp = pos + B @ Vector((-s * 0.014, 0.036, 0.028))
    parts['hl' + nm] = ellipsoid("hl" + nm, 8, 4, (0.03, 0.034, 0.012), hp, B)

for s, nm in ((1, 'R'), (-1, 'L')):
    def wing_warp(p, s=s):
        k = p.y / 0.25
        p.z += 0.12 * max(0.0, k) ** 2          # tip flicks up at the back
        p.x += s * 0.02 * (1 - min(1.0, (p.z / 0.16) ** 2))
        return p
    rot = Matrix.Rotation(math.radians(-s * 6), 3, 'Z') @ Matrix.Rotation(math.radians(s * 10), 3, 'Y')
    parts['wing' + nm] = ellipsoid("wing" + nm, 16, 8, (0.075, 0.25, 0.16), (s * 0.455, 0.12, 0.50), rot, wing_warp)

# grenade collar around the neck
CR = 0.265
CC = HC + Vector((0, 0.03, -0.27)); CROT = Matrix.Rotation(math.radians(-10), 3, 'X')
parts['collar'] = torus("collar", CR, 0.07, 0.10, 24, 6, Matrix.Translation(CC) @ CROT.to_4x4())

# safety lever: bevelled bent bar from collar back over the back
def bez(p0, p1, p2, p3, t):
    a = 1 - t
    return p0 * a**3 + p1 * 3 * a * a * t + p2 * 3 * a * t * t + p3 * t**3
L0 = CC + CROT @ Vector((0, CR + 0.02, 0.09))
L1, L2, L3 = L0 + Vector((0, 0.22, 0.14)), Vector((0, 0.40, 0.98)), Vector((0, 0.58, 0.86))
bm = bmesh.new(); N = 14; secs = []
for k in range(N + 1):
    t = k / N
    p = bez(L0, L1, L2, L3, t)
    tg = (bez(L0, L1, L2, L3, min(1, t + 0.01)) - bez(L0, L1, L2, L3, max(0, t - 0.01))).normalized()
    nrm = Vector((1, 0, 0)).cross(tg).normalized()
    hw = 0.12 - 0.03 * t; ht = 0.05
    sec = [bm.verts.new(p + Vector((x * hw, 0, 0)) + nrm * (y * ht)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    secs.append(sec)
for k in range(N):
    a, b = secs[k], secs[k + 1]
    for q in range(4):
        bm.faces.new((a[q], a[(q + 1) % 4], b[(q + 1) % 4], b[q]))
bm.faces.new(secs[0][::-1]); bm.faces.new(secs[-1])
parts['lever'] = to_obj("lever", bm)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(CC + CROT @ Vector((0, CR + 0.005, 0.05)))
                      @ CROT.to_4x4() @ Matrix.Diagonal((0.20, 0.13, 0.14, 1.0)))
parts['hinge'] = to_obj("hinge", bm)

# pin ring on the front-right of the collar
ang = math.radians(-35)
cp = CC + CROT @ Vector((CR * math.cos(ang), CR * math.sin(ang), 0))
outd = (CROT @ Vector((math.cos(ang), math.sin(ang), 0))).normalized()
tang = (CROT @ Vector((-math.sin(ang), math.cos(ang), 0))).normalized()
rc = cp + outd * 0.20 + Vector((0, 0, -0.06))
B = frame(tang)
parts['ring'] = torus("ring", 0.155, 0.03, 0.03, 18, 6, Matrix.Translation(rc) @ B.to_4x4())
# pin stub
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.022, radius2=0.022, depth=0.15,
                      matrix=Matrix.Translation(cp + outd * 0.04) @ frame(outd).to_4x4())
parts['pin'] = to_obj("pin", bm)

# ---------------------------------------------------------------- materials (bake)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

PAL = {
    'yellow': ('#D99A1E', '#FFC93C', '#FFE48A', '#FFF3C4', '#FFF8DC'),
    'beak':   ('#C2501E', '#F27A2E', '#FFA45C', '#FFD0A0', '#FFD8B0'),
    'ink':    ('#1E140E', '#2B1D14', '#3E2C20', '#8A7868', '#6A5444'),
    'white':  ('#E6E2DA', '#FFFFFF', '#FFFFFF', '#FFFFFF', '#FFFFFF'),
    'red':    ('#B8321E', '#E0452B', '#FF7A55', '#FFC2A8', '#FFB89C'),
    'mouth':  ('#8A2E22', '#B8432E', '#D86A50', '#E89A80', '#E8A08A'),
    'metal':  ('#6C7680', '#9CA6AE', '#D2D8D8', '#F2F2EA', '#F2F2EA'),
}
PART_MAT = {'body': 'yellow_body', 'mouth': 'mouth', 'hinge': 'metal', 'head': 'yellow', 'wingR': 'yellow', 'wingL': 'yellow',
            'beak_up': 'beak', 'beak_lo': 'beak', 'eyeR': 'ink', 'eyeL': 'ink',
            'hlR': 'white', 'hlL': 'white', 'collar': 'red', 'lever': 'metal', 'ring': 'metal', 'pin': 'metal'}
SIZE = 1.4  # approx object size (m)
GW0, GW1 = 0.10, 0.26  # painted groove line width (in |sin| units)
IMG = bpy.data.images.new("duck_albedo", 1024, 1024, alpha=False)
IMG.colorspace_settings.name = 'sRGB'

def bake_mat(key):
    groove = key.endswith('_body')
    sh, base, hi, gl, ed = [lin(c) for c in PAL[key.replace('_body', '')]]
    m = bpy.data.materials.new("bake_" + key); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    n.clear()
    out = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission')
    l.new(em.outputs[0], out.inputs['Surface'])
    geo = n.new('ShaderNodeNewGeometry')
    def mix(fac_sock, a, b):
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.clamp_factor = True
        l.new(fac_sock, mx.inputs[0])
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
    # AO
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 16
    ao.inputs['Distance'].default_value = 0.04 * SIZE
    aof = math_('POWER', ao.outputs['AO'], 1.3)
    c = mix(aof, sh, base)
    if groove:
        # painted grenade grooves: same analytic function as the geometry, from object-space position
        tc = n.new('ShaderNodeTexCoord')
        vs = n.new('ShaderNodeVectorMath'); vs.operation = 'SUBTRACT'
        l.new(tc.outputs['Object'], vs.inputs[0]); vs.inputs[1].default_value = BC
        vd = n.new('ShaderNodeVectorMath'); vd.operation = 'DIVIDE'
        l.new(vs.outputs[0], vd.inputs[0]); vd.inputs[1].default_value = Vector(BR)
        vn = n.new('ShaderNodeVectorMath'); vn.operation = 'NORMALIZE'; l.new(vd.outputs[0], vn.inputs[0])
        q = n.new('ShaderNodeSeparateXYZ'); l.new(vn.outputs[0], q.inputs[0])
        az = math_('ARCTAN2', q.outputs['Y'], q.outputs['X'])
        el = math_('ARCSINE', q.outputs['Z'])
        sv = math_('ABSOLUTE', math_('SINE', math_('MULTIPLY', az, 7.0)))
        sh_ = math_('ABSOLUTE', math_('SINE', math_('MULTIPLY', el, math.pi / math.radians(24))))
        line = math_('MAXIMUM', maprange(sv, GW0, GW1, 1.0, 0.0, smooth=True),
                                maprange(sh_, GW0, GW1, 1.0, 0.0, smooth=True))
        adx = math_('ABSOLUTE', q.outputs['X'])
        w = math_('MAXIMUM', maprange(q.outputs['Y'], -0.80, -0.45, smooth=True),
                             math_('MULTIPLY', maprange(adx, 0.42, 0.62, smooth=True), 0.6))
        w = math_('MULTIPLY', w, maprange(q.outputs['Y'], 0.45, 0.68, 1.0, 0.0, smooth=True))
        w = math_('MULTIPLY', w, maprange(q.outputs['Z'], 0.62, 0.85, 1.0, 0.0, smooth=True))
        w = math_('MULTIPLY', w, maprange(q.outputs['Z'], -0.45, -0.70, 1.0, 0.0, smooth=True))
        pz = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], pz.inputs[0])
        w = math_('MULTIPLY', w, maprange(pz.outputs['Z'], 0.74, 0.84, 1.0, 0.0, smooth=True))
        gr = math_('MULTIPLY', math_('MULTIPLY', line, w), 0.9)
        c = mix(gr, c, tuple(x * 0.8 for x in sh[:3]) + (1.0,))
    # top light
    top = math_('MULTIPLY', maprange(sep.outputs['Z'], 0.35, 1.0), 0.40)
    c = mix(top, c, hi)
    # gloss streak
    dp = n.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    l.new(geo.outputs['Normal'], dp.inputs[0]); dp.inputs[1].default_value = Vector((-0.62, 0.55, 0.56)).normalized()
    # light dir in Blender space: game camera looks at -Y side -> streak from upper-left-front
    dp.inputs[1].default_value = Vector((-0.62, -0.55, 0.56)).normalized()
    g = math_('MULTIPLY', maprange(dp.outputs['Value'], 0.80, 0.93, smooth=True), 0.55)
    c = mix(g, c, gl)
    # edge highlight
    bv = n.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = 0.01 * SIZE
    dp2 = n.new('ShaderNodeVectorMath'); dp2.operation = 'DOT_PRODUCT'
    l.new(bv.outputs['Normal'], dp2.inputs[0]); l.new(geo.outputs['Normal'], dp2.inputs[1])
    e = maprange(dp2.outputs['Value'], 0.975, 0.86)
    up = maprange(sep.outputs['Z'], -0.2, 0.6)
    e = math_('MULTIPLY', math_('MULTIPLY', e, up), 0.85)
    c = mix(e, c, ed)
    # noise
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0
    nf = maprange(nz.outputs['Fac'], 0.0, 1.0, 0.94, 1.06)
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs[0].default_value = 1.0
    l.new(c, mul.inputs[6])
    cn = n.new('ShaderNodeCombineColor')
    for k in range(3): l.new(nf, cn.inputs[k])
    l.new(cn.outputs[0], mul.inputs[7])
    l.new(mul.outputs[2], em.inputs['Color'])
    it = n.new('ShaderNodeTexImage'); it.image = IMG
    n.active = it; it.select = True
    return m

MATS = {k: bake_mat(k) for k in list(PAL) + ['yellow_body']}

# ---------------------------------------------------------------- per-part shading + bevel
for name, ob in parts.items():
    ob.data.materials.append(MATS[PART_MAT[name]])
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    if name not in ('lever', 'hinge'):
        continue
    bev = ob.modifiers.new("bev", 'BEVEL')
    bev.limit_method = 'ANGLE'; bev.angle_limit = math.radians(40)
    bev.width = 0.014 if name == 'lever' else 0.022; bev.segments = 2
    bev.harden_normals = True; bev.use_clamp_overlap = True
    t0 = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    bpy.ops.object.modifier_apply(modifier="bev")
    print(f"[duck] part {name}: {t0} -> {sum(len(p.vertices) - 2 for p in ob.data.polygons)} tris")

# ---- merged head + neck + body (voxel union, neck fillet, decimate to fill the budget)
bpy.ops.object.select_all(action='DESELECT')
for ob in (body_hi, head_hi, neck_hi): ob.select_set(True)
bpy.context.view_layer.objects.active = body_hi
bpy.ops.object.join()
rm = body_hi.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.009
bpy.ops.object.modifier_apply(modifier="rm")
bm = bmesh.new(); bm.from_mesh(body_hi.data)
def fe(p, c, r):
    return Vector(((p.x - c[0]) / r[0], (p.y - c[1]) / r[1], (p.z - c[2]) / r[2])).length - 1.0
sel = []
for v in bm.verts:
    cw = 1.0 - (min(abs(fe(v.co, BC, BR)), abs(fe(v.co, NECK_C, NECK_R))) + abs(fe(v.co, HC, HR))) / 0.40
    if cw > 0 and v.co.z > 0.5: sel.append(v)
print(f"[duck] neck fillet verts: {len(sel)}")
for _ in range(FILLET_IT):
    bmesh.ops.smooth_vert(bm, verts=sel, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(body_hi.data); bm.free()
others = sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in parts.values())
budget = 3990 - others
hi_tris = sum(len(p.vertices) - 2 for p in body_hi.data.polygons)
print(f"[duck] others={others} merged hi={hi_tris} -> target {budget}")
dec = body_hi.modifiers.new("dec", 'DECIMATE'); dec.ratio = budget / hi_tris
bpy.context.view_layer.objects.active = body_hi
bpy.ops.object.modifier_apply(modifier="dec")
bm = bmesh.new(); bm.from_mesh(body_hi.data); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(body_hi.data); bm.free()
body_hi.data.materials.clear(); body_hi.data.materials.append(MATS['yellow_body'])
bpy.ops.object.select_all(action='DESELECT'); body_hi.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
parts['body'] = body_hi

# join
bpy.ops.object.select_all(action='DESELECT')
for ob in parts.values(): ob.select_set(True)
duck = parts['body']; bpy.context.view_layer.objects.active = duck
bpy.ops.object.join()
duck.name = "RubberDuck"; duck.data.name = "RubberDuck"

# normals: recalc per island, then verify via signed volume per island
bm = bmesh.new(); bm.from_mesh(duck.data)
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
report = []
bad = 0
for isl in islands:
    vol = 0.0
    for f in isl:
        vs = [v.co for v in f.verts]
        for k in range(1, len(vs) - 1):
            vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
    report.append(vol)
    if vol <= 0: bad += 1
bm.to_mesh(duck.data); bm.free()
tris = sum(len(p.vertices) - 2 for p in duck.data.polygons)
print(f"[duck] islands={len(islands)} inverted={bad} tris={tris}")
print("[duck] island volumes:", ["%.4f" % v for v in report])

# UV: single map
me = duck.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action='DESELECT'); duck.select_set(True); bpy.context.view_layer.objects.active = duck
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
ALB = os.path.join(TEX, "duck_albedo.png")
if not SKIP_BAKE:
    bpy.ops.object.bake(type='EMIT')
    IMG.filepath_raw = ALB; IMG.file_format = 'PNG'; IMG.save()
    print("[duck] baked ->", ALB)

# final material
fm = bpy.data.materials.new("RubberDuck"); fm.use_nodes = True
fn_ = fm.node_tree.nodes; fn_.clear()
fout = fn_.new('ShaderNodeOutputMaterial'); bsdf = fn_.new('ShaderNodeBsdfPrincipled')
fm.node_tree.links.new(bsdf.outputs[0], fout.inputs['Surface'])
tex = fm.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = IMG
fm.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85
me.materials.clear(); me.materials.append(fm)
# bake-only data: drop colour attributes (GLTFLoader would multiply them into the albedo)
while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
for a in [a.name for a in me.attributes if a.name == 'groove']: me.attributes.remove(me.attributes[a])
if not SKIP_BAKE: IMG.pack()
for p in me.polygons: p.material_index = 0
for m in list(MATS.values()): bpy.data.materials.remove(m)

# grip
grip = bpy.data.objects.new("grip", None); grip.empty_display_size = 0.1
scene.collection.objects.link(grip); grip.parent = duck
grip.location = (0.0, 0.06, 0.14)
print("[duck] grip at", tuple(grip.location))

# export
bpy.ops.object.select_all(action='DESELECT'); duck.select_set(True); grip.select_set(True)
bpy.context.view_layer.objects.active = duck
GLB = os.path.join(RAW, "rubber-duck.glb")
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_yup=True,
                          export_apply=True, export_image_format='AUTO', export_materials='EXPORT', export_extras=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAW, "rubber-duck.blend"))

# ---------------------------------------------------------------- previews
cam_d = bpy.data.cameras.new("cam"); cam_d.type = 'ORTHO'; cam_d.ortho_scale = 2.0
cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
target = Vector((0, 0.05, 0.62))
VIEWS = {'front': Vector((0, -1, 0.05)), 'three4': Vector((0.75, -0.95, 0.65)),
         'side': Vector((1, 0, 0.05)), 'back': Vector((-0.3, 1, 0.35))}
scene.render.resolution_x = scene.render.resolution_y = 640
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wn.clear()
wb = wn.new('ShaderNodeBackground'); wo = wn.new('ShaderNodeOutputWorld')
world.node_tree.links.new(wb.outputs[0], wo.inputs[0])
wb.inputs['Color'].default_value = (0.55, 0.55, 0.6, 1)
wb.inputs['Strength'].default_value = 0.7
world.color = (0.55, 0.55, 0.6)

def shoot(tag):
    for vn, v in VIEWS.items():
        cam.location = target + v.normalized() * 6
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(PREV, f"{tag}_{vn}.png")
        bpy.ops.render.render(write_still=True)

# flat albedo look (what the toon shader receives)
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'FLAT'; scene.display.shading.color_type = 'TEXTURE'
if SKIP_BAKE:
    scene.display.shading.light = 'STUDIO'; scene.display.shading.color_type = 'SINGLE'
    scene.display.shading.show_cavity = True
    shoot("clay_v2"); sys.exit(0)
scene.display.shading.background_type = 'WORLD'
shoot("albedo_v2")
# lit look
sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 2.5
sun = bpy.data.objects.new("sun", sun_d); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30))
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24
VIEWS = {'three4': VIEWS['three4']}
shoot("lit_v2")
print("[duck] done")
