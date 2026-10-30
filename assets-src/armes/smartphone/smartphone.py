# BROSKIS - Smartphone grenade ("Doom Scroller"). Headless, re-runnable:
#   blender.exe --background --python smartphone.py [-- --nobake] [-- --tag v1]
# Blender: +Z up, upright, screen facing -Y (glTF +Z after export_yup).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, noise

OUT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(OUT, "raw"); PREV = os.path.join(OUT, "previews"); TEX = os.path.join(OUT, "tex")
for d in (RAW, PREV, TEX):
    os.makedirs(d, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SKIP_BAKE = "--nobake" in ARGS
TAG = ARGS[ARGS.index("--tag") + 1] if "--tag" in ARGS else "v1"
NAME = "smartphone"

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

def tris_of(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def lathe(name, prof, nseg, fn):
    """prof: list of (x, r); r == 0 -> single pole vertex. fn(x, r, th) -> Vector."""
    bm = bmesh.new(); rings = []
    for x, r in prof:
        if r <= 1e-7:
            rings.append(bm.verts.new(fn(x, 0.0, 0.0)))
        else:
            rings.append([bm.verts.new(fn(x, r, 2 * math.pi * j / nseg)) for j in range(nseg)])
    for a, b in zip(rings, rings[1:]):
        la, lb = isinstance(a, list), isinstance(b, list)
        for j in range(nseg):
            k = (j + 1) % nseg
            if la and lb: bm.faces.new((a[j], a[k], b[k], b[j]))
            elif la: bm.faces.new((a[j], a[k], b))
            elif lb: bm.faces.new((a, b[k], b[j]))
    return to_obj(name, bm)

def superellipse(n=16, p=4.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        pts.append((math.copysign(abs(c) ** (2 / p), c), math.copysign(abs(s) ** (2 / p), s)))
    return pts

def sweep(name, pts, sec, side=Vector((0, 1, 0))):
    """pts: list of (pos, half_w (in-plane normal), half_h (along side)). Capped tube."""
    bm = bmesh.new(); rings = []
    P = [Vector(p[0]) for p in pts]
    for i, (p, w, h) in enumerate(pts):
        tg = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        nrm = side.cross(tg).normalized()
        rings.append([bm.verts.new(P[i] + nrm * (cx * w) + side * (cy * h)) for cx, cy in sec])
    n = len(sec)
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    for ring, p in ((rings[0], P[0]), (rings[-1], P[-1])):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / n)
        for j in range(n):
            bm.faces.new((ring[j], ring[(j + 1) % n], c))
    return to_obj(name, bm)

def bez(p0, p1, p2, p3, t):
    a = 1 - t
    return p0 * a**3 + p1 * 3 * a * a * t + p2 * 3 * a * t * t + p3 * t**3

def rbox(name, center, half):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0, matrix=Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*half, 1.0)))
    return to_obj(name, bm)

def ellipsoid(name, segs, rings, radii, center, basis=Matrix.Identity(3)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        d = v.co
        v.co = basis @ Vector((d.x * radii[0], d.y * radii[1], d.z * radii[2])) + Vector(center)
    return to_obj(name, bm)

def bevel(ob, width, segs=3, angle=35):
    b = ob.modifiers.new("bev", 'BEVEL')
    b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle)
    b.width = width; b.segments = segs
    b.harden_normals = True; b.use_clamp_overlap = True
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="bev")

def smooth(ob, angle=40):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))

def torus(name, R_, rr, rz, nu, nv, mat):
    bm = bmesh.new(); rows = []
    for i in range(nu):
        a = 2 * math.pi * i / nu; row = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rad = R_ + rr * math.cos(b)
            row.append(bm.verts.new(mat @ Vector((rad * math.cos(a), rad * math.sin(a), rz * math.sin(b)))))
        rows.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rows[i][j], rows[(i + 1) % nu][j], rows[(i + 1) % nu][(j + 1) % nv], rows[i][(j + 1) % nv]))
    return to_obj(name, bm)

def slab(name, cx, cz, hw, hh, y0, y1, lip=0.012, p=5.0, n=44):
    """Rounded-rectangle slab in the XZ plane from y0 (back) to y1 (face), with a soft bevelled face edge."""
    dy = 1.0 if y1 > y0 else -1.0
    layers = [(y0, 0.0), (y1 - dy * lip, 0.0), (y1 - dy * lip * 0.35, lip * 0.35), (y1, lip)]
    sec = superellipse(n, p)
    bm = bmesh.new(); rings = []
    for y, ins in layers:
        rings.append([bm.verts.new(Vector((cx + (hw - ins) * a, y, cz + (hh - ins) * b))) for a, b in sec])
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    for ring, (y, _) in ((rings[0], layers[0]), (rings[-1], layers[-1])):
        c = bm.verts.new(Vector((cx, y, cz)))
        for j in range(n):
            bm.faces.new((ring[j], ring[(j + 1) % n], c))
    return to_obj(name, bm)

# ---------------------------------------------------------------- phone body
W, H, T = 0.74, 1.26, 0.25          # width (X), height (Z), thickness (Y); screen faces -Y
ZC = H / 2
FY = -T / 2                          # front face plane
parts = {}
body = rbox("body", (0, 0, ZC), (W / 2, T / 2, H / 2))
# screen slab: sits proud of the front, rounded corners
SW, SH, SZ = 0.29, 0.47, ZC + 0.05   # half width, half height, centre z
parts['screen'] = slab("screen", 0, SZ, SW, SH, FY + 0.02, FY - 0.018, lip=0.014)
# speaker slot + front camera dot
parts['speaker'] = rbox("speaker", (0, FY - 0.002, SZ + SH + 0.065), (0.085, 0.012, 0.016))
# home button (lathe along -Y)
def yfn(cx, cz):
    return lambda x, r, th: Vector((cx + r * math.cos(th), FY - x, cz + r * math.sin(th)))
HB = SZ - SH - 0.085
parts['home'] = lathe("home", [(-0.02, 0), (-0.02, 0.062), (0.012, 0.062), (0.020, 0.050), (0.012, 0.030), (0.012, 0)], 28, yfn(0, HB))
# rugged corner bumpers (orange)
for sx in (-1, 1):
    for sz, tag in ((0, 'b'), (1, 't')):
        parts[f'bump{tag}{"R" if sx > 0 else "L"}'] = rbox(f"bump{tag}{sx}", (sx * (W / 2 - 0.03), 0, sz * H + (0.03 if sz == 0 else -0.03)),
                                                           (0.085, T / 2 + 0.022, 0.085))
# side buttons
parts['volU'] = rbox("volU", (-W / 2 - 0.012, 0, ZC + 0.26), (0.03, 0.05, 0.075))
parts['volD'] = rbox("volD", (-W / 2 - 0.012, 0, ZC + 0.08), (0.03, 0.05, 0.075))
# back camera bump + lens
parts['cam'] = rbox("cam", (-0.17, T / 2 + 0.012, H - 0.24), (0.12, 0.03, 0.12))
def ybfn(cx, cz):
    return lambda x, r, th: Vector((cx + r * math.cos(th), T / 2 + x, cz + r * math.sin(th)))
parts['lens'] = lathe("lens", [(0.0, 0), (0.0, 0.065), (0.052, 0.065), (0.058, 0.055), (0.050, 0.035), (0.050, 0)], 24, ybfn(-0.17, H - 0.24))

# ---------------------------------------------------------------- grenade cue on top: fuze collar, spoon lever, pin + ring
def zfn(cx, cy):
    return lambda x, r, th: Vector((cx + r * math.cos(th), cy + r * math.sin(th), x))
FX = -0.06
parts['fuze'] = lathe("fuze", [(H - 0.05, 0), (H - 0.05, 0.13), (H + 0.07, 0.13), (H + 0.07, 0.15), (H + 0.12, 0.15),
                               (H + 0.12, 0.10), (H + 0.20, 0.10), (H + 0.20, 0)], 32, zfn(FX, 0))
# spoon lever: arcs over the fuze, then runs down the right side, flaring out like a grenade spoon
S0 = Vector((FX - 0.10, 0, H + 0.235)); S1 = Vector((FX + 0.30, 0, H + 0.30)); S2 = Vector((W / 2 + 0.10, 0, H + 0.12))
S3 = Vector((W / 2 + 0.085, 0, H - 0.70))
lv = []
NL = 24
for k in range(NL + 1):
    t = k / NL
    p = bez(S0, S1, S2, S3, t)
    lv.append((p, 0.034, 0.060 + 0.022 * ss(0.25, 1.0, t)))
parts['lever'] = sweep("lever", lv, superellipse(16, 5.0))
# pin through the fuze (along Y) and the pull ring hanging on the front
PZ = H + 0.10
parts['pin'] = lathe("pin", [(-0.22, 0), (-0.22, 0.022), (0.06, 0.022), (0.06, 0)], 10,
                     lambda x, r, th: Vector((FX + 0.13 + r * math.cos(th), x, PZ + r * math.sin(th))))
RC = Vector((FX + 0.27, FY - 0.13, H + 0.12))
ring_m = Matrix.Translation(RC) @ Matrix.Rotation(math.radians(-15), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X')
parts['ring'] = torus("ring", 0.115, 0.024, 0.024, 28, 8, ring_m)
# little link from the pin to the ring
parts['link'] = lathe("link", [(0.0, 0), (0.0, 0.018), (1.0, 0.018), (1.0, 0)], 8,
                      lambda x, r, th: (Vector((FX + 0.13, -0.20, PZ)).lerp(RC + Vector((-0.08, 0.0, 0.07)), x)
                                        + Vector((r * math.cos(th), r * math.sin(th) * 0.7, r * math.sin(th) * 0.7))))
# notification badge on the screen corner ("the group chat is blowing up")
parts['badge'] = ellipsoid("badge", 20, 10, (0.075, 0.022, 0.075), (SW - 0.075, FY - 0.03, SZ + SH - 0.075))

# ---------------------------------------------------------------- materials (bake)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

# shadow (cooler/deeper), base, highlight (warmer), gloss, edge
PAL = {
    'green':   ('#2E7A4A', '#5DB84E', '#9EDC6A', '#DDFBB0', '#C6F296'),
    'greendk': ('#245E3C', '#3F9447', '#6FBE5A', '#C0EC9A', '#A8E080'),
    'orange':  ('#C2501E', '#F2862E', '#FFB25C', '#FFE0B0', '#FFD0A0'),
    'screen':  ('#3A9CB0', '#5FD3DC', '#A6F4F0', '#EFFFFF', '#D8FFFF'),
    'badge':   ('#B8321E', '#E0452B', '#FF7A55', '#FFC2A8', '#FFB89C'),
    'metal':   ('#6C7680', '#9CA6AE', '#D2D8D8', '#F2F2EA', '#F2F2EA'),
    'ink':     ('#1E140E', '#2B1D14', '#3E2C20', '#6A5444', '#5A4434'),
}
PART_MAT = {'body': 'green', 'screen': 'screen', 'speaker': 'ink', 'home': 'greendk', 'volU': 'orange', 'volD': 'orange',
            'cam': 'greendk', 'lens': 'ink', 'fuze': 'orange', 'lever': 'metal', 'pin': 'metal', 'ring': 'metal',
            'link': 'metal', 'badge': 'badge'}
for k in ('btR', 'btL', 'bbR', 'bbL'): PART_MAT[k.replace('b', 'bump', 1)] = 'orange'
SIZE = 1.6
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
    def mix(fac_sock, a, b):
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.clamp_factor = True
        if isinstance(fac_sock, float): mx.inputs[0].default_value = fac_sock
        else: l.new(fac_sock, mx.inputs[0])
        if isinstance(a, tuple): mx.inputs[6].default_value = a
        else: l.new(a, mx.inputs[6])
        if isinstance(b, tuple): mx.inputs[7].default_value = b
        else: l.new(b, mx.inputs[7])
        return mx.outputs[2]
    def maprange(sock, a, b, c=0.0, d=1.0, smooth=True):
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
    tc = n.new('ShaderNodeTexCoord')
    pos = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], pos.inputs[0])
    X, Y, Z = pos.outputs['X'], pos.outputs['Y'], pos.outputs['Z']
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 16
    ao.inputs['Distance'].default_value = 0.04 * SIZE
    aof = math_('POWER', ao.outputs['AO'], 1.3)
    c = mix(aof, sh, base)
    if key == 'screen':
        # glow: brighter toward the top, two diagonal glass sheens
        c = mix(math_('MULTIPLY', maprange(Z, SZ - SH, SZ + SH, smooth=False), 0.45), c, lin('#9DF0EC'))
        v = math_('ADD', X, math_('MULTIPLY', math_('SUBTRACT', Z, SZ), 0.75))
        sh1 = maprange(math_('ABSOLUTE', math_('ADD', v, 0.13)), 0.055, 0.040)
        sh2 = maprange(math_('ABSOLUTE', math_('ADD', v, 0.01)), 0.020, 0.012)
        c = mix(math_('MULTIPLY', math_('MAXIMUM', sh1, sh2), 0.45), c, lin('#E6FFFF'))
        # cracks around an impact point: jittered radial lines + rings + voronoi shards
        IX, IZ = 0.09, SZ + 0.14
        dx = math_('SUBTRACT', X, IX); dz = math_('SUBTRACT', Z, IZ)
        rr = math_('SQRT', math_('ADD', math_('MULTIPLY', dx, dx), math_('MULTIPLY', dz, dz)))
        ang = math_('ARCTAN2', dz, dx)
        jn = n.new('ShaderNodeTexNoise'); jn.inputs['Scale'].default_value = 5.0; jn.inputs['Detail'].default_value = 3.0
        l.new(tc.outputs['Object'], jn.inputs['Vector'])
        a2 = math_('ADD', ang, math_('MULTIPLY', math_('SUBTRACT', jn.outputs['Fac'], 0.5), 0.9))
        f = math_('ABSOLUTE', math_('SINE', math_('MULTIPLY', a2, 4.5)))
        reach = math_('ADD', 0.28, math_('MULTIPLY', jn.outputs['Fac'], 0.30))     # uneven line lengths
        fade = math_('MAXIMUM', math_('SUBTRACT', 1.0, math_('DIVIDE', rr, reach)), 0.0)
        thr = math_('ADD', math_('MULTIPLY', fade, 0.013), 0.0001)          # metric half width of a crack
        q = math_('DIVIDE', math_('DIVIDE', math_('MULTIPLY', rr, f), 4.5), thr)
        radial_w = math_('MULTIPLY', maprange(q, 1.0, 0.6), maprange(fade, 0.0, 0.08))
        radial_c = math_('MULTIPLY', maprange(q, 0.45, 0.2), maprange(fade, 0.0, 0.08))
        g = math_('ABSOLUTE', math_('SINE', math_('MULTIPLY', rr, math.pi / 0.075)))
        brk = maprange(jn.outputs['Fac'], 0.42, 0.52)
        ringm = math_('MULTIPLY', math_('MULTIPLY', maprange(g, 0.24, 0.12), maprange(rr, 0.20, 0.16)), brk)
        ringm = math_('MULTIPLY', ringm, maprange(rr, 0.03, 0.05))
        vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 7.0
        l.new(tc.outputs['Object'], vo.inputs['Vector'])
        vmask = maprange(rr, 0.30, 0.18)
        edge_w = math_('MULTIPLY', maprange(vo.outputs['Distance'], 0.065, 0.040), vmask)
        edge_c = math_('MULTIPLY', maprange(vo.outputs['Distance'], 0.028, 0.012), vmask)
        vc = n.new('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value = 7.0
        l.new(tc.outputs['Object'], vc.inputs['Vector'])
        cs = n.new('ShaderNodeSeparateColor'); l.new(vc.outputs['Color'], cs.inputs[0])
        c = mix(math_('MULTIPLY', math_('MULTIPLY', cs.outputs[0], vmask), 0.35), c, lin('#3FA9BC'))
        dark = math_('MAXIMUM', math_('MAXIMUM', radial_w, edge_w), ringm)
        c = mix(math_('MULTIPLY', dark, 0.85), c, lin('#2A7486'))
        core = math_('MAXIMUM', math_('MAXIMUM', radial_c, edge_c), math_('MULTIPLY', ringm, 0.6))
        core = math_('MAXIMUM', core, maprange(rr, 0.045, 0.025))
        c = mix(core, c, lin('#F4FFFF'))
    if key == 'badge':
        # white "!" on the notification badge
        bx, bz = SW - 0.075, SZ + SH - 0.075
        lx = math_('ABSOLUTE', math_('SUBTRACT', X, bx)); lz = math_('SUBTRACT', Z, bz)
        bar = math_('MULTIPLY', maprange(lx, 0.016, 0.011),
                    math_('MULTIPLY', maprange(lz, -0.012, -0.006), maprange(lz, 0.050, 0.044)))
        dz2 = math_('ADD', lz, 0.034)
        dot = maprange(math_('SQRT', math_('ADD', math_('MULTIPLY', lx, lx), math_('MULTIPLY', dz2, dz2))), 0.017, 0.012)
        fy = maprange(sep.outputs['Y'], -0.3, -0.6)   # only on the front of the badge
        c = mix(math_('MULTIPLY', math_('MAXIMUM', bar, dot), fy), c, lin('#FFFFFF'))
    if key == 'green':
        # pineapple-grenade grooves painted on the back
        gx = math_('ABSOLUTE', math_('SUBTRACT', math_('FRACT', math_('DIVIDE', math_('ADD', X, 0.11), 0.22)), 0.5))
        gz = math_('ABSOLUTE', math_('SUBTRACT', math_('FRACT', math_('DIVIDE', math_('ADD', math_('SUBTRACT', Z, ZC), 0.11), 0.22)), 0.5))
        ln = math_('MAXIMUM', maprange(gx, 0.41, 0.46), maprange(gz, 0.41, 0.46))
        back = math_('MULTIPLY', maprange(sep.outputs['Y'], 0.6, 0.85), math_('MULTIPLY', maprange(Z, 0.12, 0.16), maprange(Z, H - 0.12, H - 0.16)))
        back = math_('MULTIPLY', back, maprange(math_('ABSOLUTE', X), 0.25, 0.22))
        c = mix(math_('MULTIPLY', math_('MULTIPLY', ln, back), 0.6), c, lin('#2E7A4A'))
    # top light
    top = math_('MULTIPLY', maprange(sep.outputs['Z'], 0.35, 1.0, smooth=False), 0.40)
    c = mix(top, c, hi)
    # gloss streak
    dp = n.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    l.new(geo.outputs['Normal'], dp.inputs[0]); dp.inputs[1].default_value = Vector((-0.62, -0.55, 0.56)).normalized()
    g = math_('MULTIPLY', maprange(dp.outputs['Value'], 0.80, 0.93), 0.55)
    c = mix(g, c, gl)
    # edge highlight
    bv = n.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = 0.01 * SIZE
    dp2 = n.new('ShaderNodeVectorMath'); dp2.operation = 'DOT_PRODUCT'
    l.new(bv.outputs['Normal'], dp2.inputs[0]); l.new(geo.outputs['Normal'], dp2.inputs[1])
    e = maprange(dp2.outputs['Value'], 0.975, 0.86, smooth=False)
    up = maprange(sep.outputs['Z'], -0.2, 0.6, smooth=False)
    e = math_('MULTIPLY', math_('MULTIPLY', e, up), 0.85)
    c = mix(e, c, ed)
    # noise
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0
    nf = maprange(nz.outputs['Fac'], 0.0, 1.0, 0.94, 1.06, smooth=False)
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

# ---------------------------------------------------------------- per-part shading + bevel
BEV = {'body': (0.10, 4, 35), 'speaker': (0.010, 1, 35), 'home': (0.006, 1, 35), 'volU': (0.02, 2, 35), 'volD': (0.02, 2, 35),
       'cam': (0.035, 2, 35), 'lens': (0.006, 1, 35), 'fuze': (0.012, 2, 35), 'lever': (0.007, 2, 60)}
for k in ('btR', 'btL', 'bbR', 'bbL'): BEV[k.replace('b', 'bump', 1)] = (0.04, 2, 35)
parts['body'] = body
for name, ob in parts.items():
    ob.data.materials.append(MATS[PART_MAT[name]])
    if name in BEV:
        t0 = tris_of(ob)
        w, sg, ang = BEV[name]
        bevel(ob, w, sg, angle=ang)
        print(f"[{NAME}] part {name}: {t0} -> {tris_of(ob)} tris")
    smooth(ob, 40)

# join
bpy.ops.object.select_all(action='DESELECT')
for ob in parts.values(): ob.select_set(True)
obj = body; bpy.context.view_layer.objects.active = obj
bpy.ops.object.join()
obj.name = "DoomScroller"; obj.data.name = "DoomScroller"

# normals: recalc per island, then verify via signed volume per island
bm = bmesh.new(); bm.from_mesh(obj.data)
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
bm.to_mesh(obj.data); bm.free()
tris = tris_of(obj)
print(f"[{NAME}] islands={len(islands)} inverted={bad} tris={tris}")
print(f"[{NAME}] island volumes:", ["%.5f" % v for v in vols])

# UV: single map
me = obj.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj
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

fm = bpy.data.materials.new("DoomScroller"); fm.use_nodes = True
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

# grip
grip = bpy.data.objects.new("grip", None); grip.empty_display_size = 0.1
scene.collection.objects.link(grip); grip.parent = obj
grip.location = (0.0, 0.0, 0.33)
print(f"[{NAME}] grip at", tuple(round(v, 4) for v in grip.location))

# export
bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); grip.select_set(True)
bpy.context.view_layer.objects.active = obj
GLB = os.path.join(RAW, NAME + ".glb")
if not SKIP_BAKE:
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True,
                              export_apply=True, export_image_format='AUTO', export_materials='EXPORT', export_extras=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAW, NAME + ".blend"))

# ---------------------------------------------------------------- previews
bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
hi_ = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
target = (lo + hi_) / 2
cam_d = bpy.data.cameras.new("cam"); cam_d.type = 'ORTHO'; cam_d.ortho_scale = max(hi_ - lo) * 1.15
cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
VIEWS = {'front': Vector((0, -1, 0.05)), 'three4': Vector((0.75, -0.95, 0.65)),
         'side': Vector((1, 0, 0.05)), 'back': Vector((-0.3, 1, 0.35))}
scene.render.resolution_x = scene.render.resolution_y = 640
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("w"); scene.world = world
world.color = (0.55, 0.55, 0.6)

def shoot(tag, views):
    files = []
    for vn, v in views.items():
        cam.location = target + v.normalized() * 6
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        f = os.path.join(PREV, f"{tag}_{vn}.png"); scene.render.filepath = f
        bpy.ops.render.render(write_still=True); files.append(f)
    return files

def sheet(files, outname):
    ims = [bpy.data.images.load(f) for f in files]
    w, h = ims[0].size
    arr = np.zeros((h * 2, w * 2, 4), dtype=np.float32)
    for k, im in enumerate(ims):
        px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        r, c = 1 - k // 2, k % 2
        arr[r * h:(r + 1) * h, c * w:(c + 1) * w] = px
    out = bpy.data.images.new("sheet", w * 2, h * 2, alpha=False)
    out.pixels = arr.ravel().tolist()
    out.filepath_raw = os.path.join(PREV, outname); out.file_format = 'PNG'; out.save()

scene.render.engine = 'BLENDER_WORKBENCH'
sh_ = scene.display.shading
if SKIP_BAKE:
    sh_.light = 'STUDIO'; sh_.color_type = 'MATERIAL'; sh_.show_cavity = True
    sheet(shoot(f"clay_{TAG}", VIEWS), f"sheet_clay_{TAG}.png")
else:
    sh_.light = 'FLAT'; sh_.color_type = 'TEXTURE'; sh_.background_type = 'WORLD'
    sheet(shoot(f"albedo_{TAG}", VIEWS), f"sheet_albedo_{TAG}.png")
# silhouette
sh_.light = 'FLAT'; sh_.color_type = 'SINGLE'; sh_.single_color = (0, 0, 0)
sh_.show_cavity = False
sh_.background_type = 'WORLD'; world.color = (1, 1, 1)
scene.render.resolution_x = scene.render.resolution_y = 256
shoot(f"silhouette_{TAG}", {'front': VIEWS['front']})
world.color = (0.55, 0.55, 0.6)
if not SKIP_BAKE:
    scene.render.resolution_x = scene.render.resolution_y = 640
    sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 2.5
    sun = bpy.data.objects.new("sun", sun_d); scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30))
    scene.render.engine = 'CYCLES'; scene.cycles.samples = 24
    shoot(f"lit_{TAG}", {'three4': VIEWS['three4']})
print(f"[{NAME}] done")
