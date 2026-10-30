# BROSKIS - Office chair shield ("Spin Blocker"). Headless, re-runnable:
#   blender.exe --background --python office-chair.py [-- --nobake]
# Blender: +Z up, backrest front faces -Y (glTF +Z after export_yup). Grip on the gas-lift column.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(OUT, "raw"); PREV = os.path.join(OUT, "previews"); TEX = os.path.join(OUT, "tex")
for d in (RAW, PREV, TEX):
    os.makedirs(d, exist_ok=True)
SKIP_BAKE = "--nobake" in sys.argv
TAG = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--tag=")), "v1")
BUDGET = 5900

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def to_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

def frame(z, up=Vector((0, 0, 1))):
    z = z.normalized()
    x = up.cross(z)
    if x.length < 1e-4: x = Vector((1, 0, 0)).cross(z)
    x.normalize(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()

# ---------------------------------------------------------------- primitives
def rbox(name, size, r, center, rot=Matrix.Identity(3), cuts=10, puff=None, warp=None):
    """Rounded box from a subdivided cube. puff = list of (axis, sign, amount): pillow bulge on that face."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    hs = Vector(size) / 2
    h = Vector([max(1e-4, hs[k] - r[k] if isinstance(r, (tuple, list)) else hs[k] - r) for k in range(3)])
    rr = r if isinstance(r, (tuple, list)) else (r, r, r)
    for v in bm.verts:
        q = Vector([math.copysign(abs(c) ** 0.72, c) for c in v.co])
        P = Vector((q.x * hs.x, q.y * hs.y, q.z * hs.z))
        C = Vector([max(-h[k], min(h[k], P[k])) for k in range(3)])
        D = P - C
        if D.length > 1e-9:
            dn = D.normalized()
            P = C + Vector((dn.x * rr[0], dn.y * rr[1], dn.z * rr[2]))
        if puff:
            for ax, sg, amt in puff:
                o = [k for k in range(3) if k != ax]
                f = max(0.0, 1 - (P[o[0]] / hs[o[0]]) ** 2) * max(0.0, 1 - (P[o[1]] / hs[o[1]]) ** 2)
                w = ss(-0.2, 1.0, sg * P[ax] / hs[ax])
                P[ax] += sg * amt * f * w
        if warp: P = warp(P)
        v.co = rot @ P + Vector(center)
    return to_obj(name, bm)

def cyl(name, r, depth, center, axis=Vector((0, 0, 1)), segs=12, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth,
                          matrix=Matrix.Translation(Vector(center)) @ frame(Vector(axis)).to_4x4())
    return to_obj(name, bm)

def sweep(name, path, prof, closed=False, scale=None):
    """Sweep a 2D profile (list of (u,v)) along a 3D path. scale(t) -> (su, sv)."""
    bm = bmesh.new(); n = len(path); secs = []
    for i, p in enumerate(path):
        a = path[(i - 1) % n] if (closed or i > 0) else p
        b = path[(i + 1) % n] if (closed or i < n - 1) else p
        tg = (Vector(b) - Vector(a)).normalized()
        B = frame(tg, up=UPV[0])
        su, sv = scale(i / (n - 1)) if scale else (1, 1)
        secs.append([bm.verts.new(Vector(p) + B @ Vector((u * su, v * sv, 0))) for u, v in prof])
    m = len(prof)
    for i in range(n if closed else n - 1):
        s0, s1 = secs[i], secs[(i + 1) % n]
        for k in range(m):
            bm.faces.new((s0[k], s0[(k + 1) % m], s1[(k + 1) % m], s1[k]))
    if not closed:
        bm.faces.new(secs[0][::-1]); bm.faces.new(secs[-1])
    return to_obj(name, bm)
UPV = [Vector((0, 0, 1))]

def rrect_prof(w, h, r, k=2):
    """Rounded rectangle profile, k points per corner arc."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for j in range(k + 1):
            a = math.radians(a0 + 90 * j / k)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n; a = 1 - t
        out.append(p0 * a ** 3 + p1 * 3 * a * a * t + p2 * 3 * a * t * t + p3 * t ** 3)
    return out

def dome(name, r, center, normal, segs=8, rings=2):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings * 2, radius=r)
    for v in [v for v in bm.verts if v.co.z < -1e-5]:
        v.co.z = 0.0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for v in bm.verts: v.co.z *= 0.65
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ frame(Vector(normal)).to_4x4(), verts=bm.verts)
    return to_obj(name, bm)

parts = {}; PART_MAT = {}; BEVEL = {}
def add(name, ob, mat, bevel=None):
    parts[name] = ob; PART_MAT[name] = mat
    if bevel: BEVEL[name] = bevel
    return ob

# ---------------------------------------------------------------- base (5-star, casters)
HUB_Z = 0.20
add('hub', cyl('hub', 0.13, 0.12, (0, 0, HUB_Z), segs=14, r2=0.11), 'steel', 0.022)
LEG_R = 0.62
for i in range(5):
    a = math.radians(90 + 72 * i + 36)  # one leg toward +Y back, two toward the front
    d = Vector((math.cos(a), math.sin(a), 0))
    p0 = Vector((0, 0, HUB_Z)) + d * 0.06
    p3 = d * LEG_R + Vector((0, 0, 0.165))
    path = bez(p0, p0 + d * 0.22 + Vector((0, 0, 0.0)), p3 - d * 0.18 + Vector((0, 0, 0.04)), p3, 6)
    add(f'leg{i}', sweep(f'leg{i}', path, rrect_prof(0.15, 0.10, 0.035, 1), scale=lambda t: (1 - 0.32 * t, 1 - 0.18 * t)), 'steel')
    # caster: socket, fork hood, wheel
    tip = d * (LEG_R + 0.005)
    hood_rot = Matrix.Rotation(a, 3, 'Z')
    add(f'hood{i}', rbox(f'hood{i}', (0.10, 0.15, 0.08), 0.035, tip + Vector((0, 0, 0.14)), hood_rot, cuts=1), 'ink')
    tg = Vector((-d.y, d.x, 0))
    add(f'wheel{i}', cyl(f'wheel{i}', 0.078, 0.085, tip + Vector((0, 0, 0.078)), axis=tg, segs=12), 'ink', 0.02)

# ---------------------------------------------------------------- gas lift
add('housing', cyl('housing', 0.105, 0.30, (0, 0, 0.38), segs=14), 'steel', 0.02)
add('boot', cyl('boot', 0.12, 0.05, (0, 0, 0.545), segs=14), 'ink', 0.015)
add('piston', cyl('piston', 0.066, 0.16, (0, 0, 0.64), segs=12), 'chrome', 0.01)

# ---------------------------------------------------------------- seat
add('mech', rbox('mech', (0.36, 0.34, 0.08), 0.03, (0, 0.02, 0.73), cuts=2), 'steel')
lever = [Vector((0.16, 0.06, 0.72)), Vector((0.33, 0.04, 0.71)), Vector((0.42, -0.02, 0.70))]
add('lever', sweep('lever', lever, rrect_prof(0.03, 0.03, 0.012, 1)), 'steel')
add('knob', rbox('knob', (0.07, 0.07, 0.07), 0.033, (0.44, -0.035, 0.70), cuts=1), 'ink')
add('pan', rbox('pan', (0.88, 0.82, 0.06), 0.03, (0, -0.03, 0.785), cuts=2), 'steel')
add('seat', rbox('seat', (0.98, 0.90, 0.24), (0.10, 0.10, 0.09), (0, -0.04, 0.90), cuts=10,
                 puff=[(2, 1, 0.06), (1, -1, 0.03)]), 'leather')

# ---------------------------------------------------------------- backrest (tilted 10 deg back)
BP = Vector((0, 0.42, 1.00)); BR = Matrix.Rotation(math.radians(-10), 3, 'X')
def bw(p): return BR @ Vector(p) + BP
FR_W, FR_H, FR_Z = 0.98, 1.00, 0.52
for i in range(3):
    zc = 0.20 + i * 0.31
    w = 0.86 if i < 2 else 0.84
    add(f'pil{i}', rbox(f'pil{i}', (w, 0.18, 0.36), (0.10, 0.06, 0.11), bw((0, -0.03, zc)), BR, cuts=9,
                         puff=[(1, -1, 0.05)]), 'leather')
add('shell', rbox('shell', (FR_W - 0.04, 0.09, FR_H - 0.04), 0.04, bw((0, 0.11, FR_Z)), BR, cuts=4,
                  puff=[(1, 1, 0.04)]), 'steel')
# frame ring: rounded rectangle in the backrest plane
ring = []; RC = 0.13
for cx, cz, a0 in ((FR_W / 2 - RC, FR_H / 2 - RC, 0), (-FR_W / 2 + RC, FR_H / 2 - RC, 90),
                   (-FR_W / 2 + RC, -FR_H / 2 + RC, 180), (FR_W / 2 - RC, -FR_H / 2 + RC, 270)):
    for j in range(5):
        a = math.radians(a0 + 90 * j / 4)
        ring.append(bw((cx + RC * math.cos(a), 0.03, FR_Z + cz + RC * math.sin(a))))
UPV[0] = BR @ Vector((0, 1, 0))
add('frame', sweep('frame', ring, rrect_prof(0.075, 0.10, 0.03, 2), closed=True), 'steel')
UPV[0] = Vector((0, 0, 1))
# spikes on the frame: 3 per side, 3 on top
SP = []
for s in (-1, 1):
    for z in (0.20, 0.52, 0.84):
        SP.append(((s * (FR_W / 2 + 0.02), 0.03, z), (s, 0, 0)))
for x in (-0.28, 0.0, 0.28):
    SP.append(((x, 0.03, FR_Z + FR_H / 2 + 0.02), (0, 0, 1)))
for k, (p, n) in enumerate(SP):
    nn = BR @ Vector(n); L = 0.15
    add(f'spike{k}', cyl(f'spike{k}', 0.055, L, bw(p) + nn * (L / 2), axis=nn, segs=8, r2=0.004), 'steel')
# rivets on the frame front corners
for k, (x, z) in enumerate(((-0.40, 0.08), (0.40, 0.08), (-0.40, 0.96), (0.40, 0.96))):
    add(f'rivet{k}', dome(f'rivet{k}', 0.034, bw((x, -0.025, z)), BR @ Vector((0, -1, 0))), 'ink')
# back support bar: from the mechanism to the shell bottom
b0 = Vector((0, 0.16, 0.73)); b3 = bw((0, 0.17, 0.18))
path = bez(b0, b0 + Vector((0, 0.24, -0.02)), b3 + Vector((0, 0.02, -0.18)), b3, 7)
UPV[0] = Vector((1, 0, 0)).cross(Vector((0, 1, 0)))
add('bar', sweep('bar', path, rrect_prof(0.16, 0.06, 0.025, 2)), 'steel')
UPV[0] = Vector((0, 0, 1))

# ---------------------------------------------------------------- armrests (L posts, pads with yellow bands)
for s, nm in ((1, 'R'), (-1, 'L')):
    post = [Vector((s * 0.32, 0.04, 0.765)), Vector((s * 0.50, 0.04, 0.765)), Vector((s * 0.555, 0.04, 0.79)),
            Vector((s * 0.565, 0.04, 0.86)), Vector((s * 0.565, 0.04, 1.07))]
    UPV[0] = Vector((0, 1, 0))
    add('post' + nm, sweep('post' + nm, post, rrect_prof(0.10, 0.10, 0.035, 2)), 'steel')
    UPV[0] = Vector((0, 0, 1))
    add('pad' + nm, rbox('pad' + nm, (0.18, 0.56, 0.11), 0.05, (s * 0.565, -0.06, 1.12), cuts=5,
                         puff=[(2, 1, 0.015)]), 'leather')
    for k, y in enumerate((-0.24, 0.08)):
        add(f'band{nm}{k}', rbox(f'band{nm}{k}', (0.215, 0.10, 0.15), 0.055, (s * 0.565, y, 1.125), cuts=1), 'yellow')

# ---------------------------------------------------------------- materials (bake)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

PAL = {  # shadow (cooler), base, highlight (warmer), gloss, edge
    'leather': ('#6E3A3E', '#B4643C', '#E09460', '#FFD0A4', '#F4B888'),
    'steel':   ('#6C7680', '#9CA6AE', '#D2D8D8', '#F2F2EA', '#F2F2EA'),
    'chrome':  ('#7C8894', '#C4CCD2', '#F0F2EE', '#FFFFFF', '#FFFFFF'),
    'yellow':  ('#C08A1C', '#F7C325', '#FFE07A', '#FFF3C4', '#FFF8DC'),
    'ink':     ('#2A2028', '#4A3C36', '#6A5A4E', '#9A8A7A', '#8A7868'),
}
SIZE = 1.9
IMG = bpy.data.images.new("chair_albedo", 1024, 1024, alpha=False)
IMG.colorspace_settings.name = 'sRGB'

def bake_mat(key):
    sh, base, hi, gl, ed = [lin(c) for c in PAL[key]]
    m = bpy.data.materials.new("bake_" + key); m.use_nodes = True
    m.diffuse_color = base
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
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 16
    ao.inputs['Distance'].default_value = 0.04 * SIZE
    aof = math_('POWER', ao.outputs['AO'], 1.3)
    c = mix(aof, sh, base)
    top = math_('MULTIPLY', maprange(sep.outputs['Z'], 0.35, 1.0), 0.40)
    c = mix(top, c, hi)
    dp = n.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    l.new(geo.outputs['Normal'], dp.inputs[0]); dp.inputs[1].default_value = Vector((-0.62, -0.55, 0.56)).normalized()
    g = math_('MULTIPLY', maprange(dp.outputs['Value'], 0.80, 0.93, smooth=True), 0.55)
    c = mix(g, c, gl)
    bv = n.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = 0.008 * SIZE
    dp2 = n.new('ShaderNodeVectorMath'); dp2.operation = 'DOT_PRODUCT'
    l.new(bv.outputs['Normal'], dp2.inputs[0]); l.new(geo.outputs['Normal'], dp2.inputs[1])
    e = maprange(dp2.outputs['Value'], 0.975, 0.86)
    up = maprange(sep.outputs['Z'], -0.2, 0.6)
    e = math_('MULTIPLY', math_('MULTIPLY', e, up), 0.85)
    c = mix(e, c, ed)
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

MATS = {k: bake_mat(k) for k in PAL}

# ---------------------------------------------------------------- per-part: bevel, smooth, decimate to budget
SOFT = ('seat', 'pil', 'pad', 'shell', 'band', 'hood', 'mech', 'pan', 'knob')
for name, ob in parts.items():
    ob.data.materials.append(MATS[PART_MAT[name]])
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if name in BEVEL:
        bev = ob.modifiers.new("bev", 'BEVEL')
        bev.limit_method = 'ANGLE'; bev.angle_limit = math.radians(40)
        bev.width = BEVEL[name]; bev.segments = 1 if name.startswith('wheel') else 2
        bev.harden_normals = True; bev.use_clamp_overlap = True
        bpy.ops.object.modifier_apply(modifier="bev")
from collections import defaultdict
grp = defaultdict(int)
for k, o in parts.items(): grp[k.rstrip('0123456789-LR')] += tris(o)
print("[chair] tris by group:", dict(grp))
total = sum(tris(o) for o in parts.values())
soft = {k: o for k, o in parts.items() if k.startswith(SOFT)}
TARGET = {'seat': 640, 'pil': 340, 'shell': 160, 'pad': 170}
for k, ob in soft.items():
    tgt = next((v for p, v in TARGET.items() if k.startswith(p)), None)
    if tgt and tris(ob) > tgt:
        bpy.context.view_layer.objects.active = ob
        dec = ob.modifiers.new("dec", 'DECIMATE'); dec.ratio = tgt / tris(ob)
        bpy.ops.object.modifier_apply(modifier="dec")
print(f"[chair] pre-decimate total={total} -> after={sum(tris(o) for o in parts.values())}")
for name, ob in parts.items():
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40 if name not in soft else 60))

# join
bpy.ops.object.select_all(action='DESELECT')
for ob in parts.values(): ob.select_set(True)
chair = parts['seat']; bpy.context.view_layer.objects.active = chair
bpy.ops.object.join()
chair.name = "OfficeChair"; chair.data.name = "OfficeChair"

# normals: triangulate, recalc per island, verify via signed volume per island
bm = bmesh.new(); bm.from_mesh(chair.data)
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
vols = []; bad = 0
for isl in islands:
    vol = 0.0
    for f in isl:
        vs = [v.co for v in f.verts]
        for k in range(1, len(vs) - 1):
            vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
    vols.append(vol)
    if vol <= 0: bad += 1
bm.to_mesh(chair.data); bm.free()
T = tris(chair)
print(f"[chair] islands={len(islands)} inverted={bad} min_vol={min(vols):.6f} tris={T}")

# UV: single map
me = chair.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action='DESELECT'); chair.select_set(True); bpy.context.view_layer.objects.active = chair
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
ALB = os.path.join(TEX, "office-chair_albedo.png")
if not SKIP_BAKE:
    bpy.ops.object.bake(type='EMIT')
    IMG.filepath_raw = ALB; IMG.file_format = 'PNG'; IMG.save()
    print("[chair] baked ->", ALB)

fm = bpy.data.materials.new("OfficeChair"); fm.use_nodes = True
fn_ = fm.node_tree.nodes; fn_.clear()
fout = fn_.new('ShaderNodeOutputMaterial'); bsdf = fn_.new('ShaderNodeBsdfPrincipled')
fm.node_tree.links.new(bsdf.outputs[0], fout.inputs['Surface'])
tex = fn_.new('ShaderNodeTexImage'); tex.image = IMG
fm.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85
me.materials.clear(); me.materials.append(fm)
while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
if not SKIP_BAKE: IMG.pack()
for p in me.polygons: p.material_index = 0
for m in list(MATS.values()): bpy.data.materials.remove(m)

# grip: on the gas-lift column, where a fist closes around it
grip = bpy.data.objects.new("grip", None); grip.empty_display_size = 0.1
scene.collection.objects.link(grip); grip.parent = chair
grip.location = (0.0, 0.0, 0.40)
print("[chair] grip at", tuple(grip.location))

if not SKIP_BAKE:
    bpy.ops.object.select_all(action='DESELECT'); chair.select_set(True); grip.select_set(True)
    bpy.context.view_layer.objects.active = chair
    GLB = os.path.join(RAW, "office-chair.glb")
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True,
                              export_apply=True, export_image_format='AUTO', export_materials='EXPORT', export_extras=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAW, "office-chair.blend"))

# ---------------------------------------------------------------- previews
cam_d = bpy.data.cameras.new("cam"); cam_d.type = 'ORTHO'; cam_d.ortho_scale = 2.6
cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
target = Vector((0, 0.05, 1.02))
VIEWS = {'front': Vector((0, -1, 0.05)), 'three4': Vector((0.75, -0.95, 0.65)),
         'side': Vector((1, 0, 0.05)), 'back': Vector((-0.35, 1, 0.35))}
scene.render.resolution_x = scene.render.resolution_y = 640
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wn.clear()
wb = wn.new('ShaderNodeBackground'); wo = wn.new('ShaderNodeOutputWorld')
world.node_tree.links.new(wb.outputs[0], wo.inputs[0])
wb.inputs['Color'].default_value = (0.55, 0.55, 0.6, 1)
wb.inputs['Strength'].default_value = 0.7
world.color = (0.55, 0.55, 0.6)

def shoot(tag, views=None):
    for vn, v in (views or VIEWS).items():
        cam.location = target + v.normalized() * 6
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(PREV, f"{tag}_{vn}.png")
        bpy.ops.render.render(write_still=True)

scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.background_type = 'WORLD'
if SKIP_BAKE:
    scene.display.shading.light = 'STUDIO'; scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    shoot("clay_" + TAG); sys.exit(0)
scene.display.shading.light = 'FLAT'; scene.display.shading.color_type = 'TEXTURE'
shoot("albedo_" + TAG)
# black silhouette
scene.display.shading.color_type = 'SINGLE'; scene.display.shading.single_color = (0, 0, 0)
world.color = (1, 1, 1)
shoot("silhouette_" + TAG, {'three4': VIEWS['three4']})
world.color = (0.55, 0.55, 0.6)
# lit look
sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 2.5
sun = bpy.data.objects.new("sun", sun_d); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30))
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24
shoot("lit_" + TAG, {'three4': VIEWS['three4']})
print("[chair] done")
