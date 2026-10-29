# BROSKIS - Baguette blaster ("Crust Buster"). Headless, re-runnable:
#   blender.exe --background --python baguette.py [-- --nobake] [-- --tag v1]
# Blender: +Z up, muzzle (torn crumb end) along +X, grip down -> glTF +X muzzle / +Y up.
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
NAME = "baguette"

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

# ---------------------------------------------------------------- loaf
R = 0.20            # loaf radius
XT, XB, XF = -0.98, -0.34, 0.74   # rear tip, end of taper, front cut (muzzle face)
A_ARCH = 0.06       # gentle arch of the loaf axis
SQ = 0.94            # vertical squash of the section
K, D0, P, HW, SL = 1.35, -0.56, 0.235, 0.062, 0.17   # scores: slope, first centre, pitch, half width, half length (arc)
NSC = 5

def rad(x):
    return R * (1 + 0.07 * math.sin(math.pi * min(1.0, max(0.0, (x - XB) / (XF - XB)))))

def zc(x):
    return A_ARCH * (1 - (x / 0.9) ** 2)

def score_disp(x, th):
    s = th * R
    d = x - K * s
    t = (d - D0) / P
    if t < -0.6 or t > NSC - 0.4:
        return 0.0
    fr = t - math.floor(t + 0.5)
    u = fr * P / HW
    lm = 1 - ss(SL * 0.65, SL, abs(s))
    def bump(v, w):
        q = 1 - (v / w) ** 2
        return q * q if q > 0 else 0.0
    rm = ss(-0.62, -0.45, t) * (1 - ss(NSC - 0.55, NSC - 0.42, t))
    return lm * rm * (-0.17 * bump(u + 0.15, 0.95) + 0.12 * bump(u - 0.85, 0.5))

def loaf_fn(x, r, th):
    cap = x >= XF - 1e-6
    rr = r * (1 + (score_disp(x, th) if not cap else 0.0))
    y = rr * math.sin(th); z = rr * math.cos(th) * SQ
    fl = -0.80 * R
    if z < fl: z = fl + (z - fl) * 0.3
    if x >= XF - 0.05:
        # torn crust rim + bulging, rough crumb face
        q = Vector((math.cos(th) * 2.2, math.sin(th) * 2.2, 0.0))
        rim = ss(0.80 * R, 0.97 * R, r)
        tear = abs(noise.noise(q * 2.4 + Vector((3.1, 0, 0)))) + 0.5 * abs(noise.noise(q * 6.0 + Vector((0, 7.7, 0))))
        x = (x + rim * (0.045 * tear - 0.010) - (1 - rim) * 0.012 * (1 - (r / R) ** 2)
             + 0.011 * noise.noise(Vector((y, z, 0.3)) * 20.0) * (1 - rim))
    return Vector((x, y, z + zc(x)))

prof = []
NR, NBODY, NCAP = 46, 140, 26
for i in range(NR):
    u = 1 - i / NR                      # 1 at tip -> 0 at end of taper
    x = XB + (XT - XB) * u
    prof.append((x, R * max(0.0, 1 - u * u) ** 0.72 if i else 0.0))
CR = 0.045
for i in range(NBODY):
    x = XB + (XF - CR - XB) * i / NBODY
    prof.append((x, rad(x)))
RF = R
for i in range(9):
    a = 0.5 * math.pi * i / 8
    prof.append((XF - CR + CR * math.sin(a), RF - CR + CR * math.cos(a)))
for i in range(1, NCAP + 1):
    prof.append((XF, (RF - CR) * (1 - i / NCAP)))
loaf = lathe("loaf", prof, 112, loaf_fn)

parts = {}
# ---------------------------------------------------------------- muzzle tube (steel) + ink bore
ZM = zc(XF)
def axfn(x, r, th):
    return Vector((x, r * math.sin(th), ZM + r * math.cos(th)))
XM = XF + 0.035
RT, RB = 0.100, 0.068
parts['tube'] = lathe("tube", [(XF - 0.16, 0), (XF - 0.16, RT - 0.01), (XM + 0.02, RT - 0.01), (XM + 0.02, RT + 0.012),
                               (XM + 0.075, RT + 0.012), (XM + 0.075, RB), (XM + 0.02, RB), (XM + 0.02, 0)], 28, axfn)
parts['bore'] = lathe("bore", [(XM + 0.021, 0), (XM + 0.021, RB - 0.001), (XM + 0.05, RB - 0.001), (XM + 0.05, 0)], 20, axfn)

# ---------------------------------------------------------------- straps hugging the loaf
def strap(name, xs, hw, th_):
    bm = bmesh.new(); n = 44; rings = []
    for j in range(n):
        a = 2 * math.pi * j / n
        ring = []
        for dx, dr in ((-hw, -0.012), (hw, -0.012), (hw, th_), (-hw, th_)):
            c = loaf_fn(xs + dx, rad(xs + dx) + dr, a)
            ring.append(bm.verts.new(c))
        rings.append(ring)
    for j in range(n):
        a, b = rings[j], rings[(j + 1) % n]
        for q in range(4):
            bm.faces.new((a[q], a[(q + 1) % 4], b[(q + 1) % 4], b[q]))
    return to_obj(name, bm)
parts['strap_f'] = strap("strap_f", XF - 0.17, 0.040, 0.022)

# ---------------------------------------------------------------- receiver, grip, trigger
ZB = zc(-0.15) - 0.80 * R * 1.0       # loaf underside near the grip
parts['receiver'] = rbox("receiver", (-0.17, 0, ZB - 0.035), (0.21, 0.095, 0.085))
parts['screw'] = lathe("screw", [(-0.02, 0), (-0.02, 0.032), (0.008, 0.032), (0.016, 0.022), (0.016, 0)], 20,
                       lambda x, r, th: Vector((-0.06 + r * math.cos(th), -0.085 - x, ZB - 0.03 + r * math.sin(th))))
GT = Vector((-0.24, 0, ZB - 0.07)); GB = Vector((-0.40, 0, ZB - 0.56))
gp = []
for i in range(13):
    t = i / 12
    p = GT.lerp(GB, t) + Vector((0.025 * math.sin(math.pi * t), 0, 0))   # slight palm swell at the back... front
    w = 0.088 + 0.010 * math.sin(math.pi * t) + 0.012 * ss(0.8, 1.0, t)
    gp.append((p, w, 0.072 + 0.006 * math.sin(math.pi * t)))
parts['grip'] = sweep("grip", gp, superellipse(20, 3.2))
gax = (GB - GT).normalized(); gside = Vector((0, 1, 0)); gfw = gside.cross(gax)
GBASIS = Matrix((gfw, gside, gax)).transposed()
for s, nm in ((1, 'R'), (-1, 'L')):
    parts['panel' + nm] = ellipsoid("panel" + nm, 16, 8, (0.062, 0.022, 0.17), GT.lerp(GB, 0.55) + Vector((0.01, s * 0.064, 0)), GBASIS)
# trigger guard: loop from receiver front down and back into the grip front
T0 = Vector((-0.02, 0, ZB - 0.10)); T3 = Vector((-0.26, 0, ZB - 0.27))
tg = [(bez(T0, T0 + Vector((0.03, 0, -0.10)), T3 + Vector((0.12, 0, -0.06)), T3, k / 14), 0.020, 0.032) for k in range(15)]
parts['guard'] = sweep("guard", tg, superellipse(12, 3.0))
Q0 = Vector((-0.10, 0, ZB - 0.10)); Q3 = Vector((-0.12, 0, ZB - 0.215))
tr = [(bez(Q0, Q0 + Vector((0.03, 0, -0.04)), Q3 + Vector((0.035, 0, 0.02)), Q3, k / 8), 0.017 - 0.004 * k / 8, 0.020) for k in range(9)]
parts['trigger'] = sweep("trigger", tr, superellipse(12, 3.0))

# ---------------------------------------------------------------- materials (bake)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

# shadow (cooler/deeper), base, highlight (warmer), gloss, edge
PAL = {
    'crust': ('#A9552C', '#DE943E', '#FFCB6E', '#FFF0C2', '#FFE3A0'),
    'crumb': ('#C9A87A', '#F3E3C3', '#FFF5DE', '#FFFBEF', '#FFF8E8'),
    'toast': ('#8E4A26', '#C7783A', '#EBA35A', '#FFD8A0', '#F6BF80'),
    'red':   ('#B8321E', '#E0452B', '#FF7A55', '#FFC2A8', '#FFB89C'),
    'metal': ('#6C7680', '#9CA6AE', '#D2D8D8', '#F2F2EA', '#F2F2EA'),
    'ink':   ('#1E140E', '#2B1D14', '#3E2C20', '#6A5444', '#5A4434'),
}
PART_MAT = {'loaf': 'crust', 'tube': 'metal', 'bore': 'ink', 'strap_f': 'metal', 'receiver': 'red', 'screw': 'metal',
            'grip': 'red', 'panelR': 'crumb', 'panelL': 'crumb', 'guard': 'red', 'trigger': 'metal'}
SIZE = 1.7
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
    if key == 'crust':
        # painted scores (same analytic function as the geometry): pale flour in the cut, light ear
        x2 = math_('MULTIPLY', X, X)
        zcs = math_('ADD', math_('MULTIPLY', x2, -A_ARCH / 0.81), A_ARCH)
        zz = math_('DIVIDE', math_('SUBTRACT', Z, zcs), SQ)
        th = math_('ARCTAN2', Y, zz)
        s = math_('MULTIPLY', th, R)
        d = math_('SUBTRACT', X, math_('MULTIPLY', s, K))
        t = math_('DIVIDE', math_('SUBTRACT', d, D0), P)
        fr = math_('SUBTRACT', t, math_('FLOOR', math_('ADD', t, 0.5)))
        u = math_('DIVIDE', math_('MULTIPLY', fr, P), HW)
        cut = math_('MULTIPLY', maprange(u, -1.05, -0.75), maprange(u, 0.25, 0.55, 1.0, 0.0))
        ear = maprange(math_('ABSOLUTE', math_('SUBTRACT', u, 0.85)), 0.45, 0.15)
        lm = maprange(math_('ABSOLUTE', s), SL * 0.95, SL * 0.7)
        rm = math_('MULTIPLY', maprange(t, -0.62, -0.45), maprange(t, NSC - 0.55, NSC - 0.42, 1.0, 0.0))
        msk = math_('MULTIPLY', lm, rm)
        c = mix(math_('MULTIPLY', cut, msk), c, lin('#FCEAB8'))
        c = mix(math_('MULTIPLY', math_('MULTIPLY', ear, msk), 0.45), c, lin('#FFE9B0'))
        # toasted tip and toasted rim near the cut face
        tip = maprange(X, -0.62, -0.97)
        c = mix(math_('MULTIPLY', tip, 0.55), c, lin('#C46E30'))
        # golden-brown flanks, lighter golden top
        flank = maprange(sep.outputs['Z'], 0.35, -0.35)
        c = mix(math_('MULTIPLY', flank, 0.45), c, lin('#C2702E'))
        # pale underside
        under = maprange(sep.outputs['Z'], -0.55, -0.9)
        c = mix(math_('MULTIPLY', under, 0.35), c, lin('#F2C47A'))
        # flour dust on the top
        fd = n.new('ShaderNodeTexNoise'); fd.inputs['Scale'].default_value = 60.0; fd.inputs['Detail'].default_value = 1.0
        l.new(tc.outputs['Object'], fd.inputs['Vector'])
        dust = math_('MULTIPLY', maprange(fd.outputs['Fac'], 0.60, 0.70), maprange(sep.outputs['Z'], 0.55, 0.9))
        c = mix(math_('MULTIPLY', dust, 0.55), c, lin('#FFF4D8'))
    if key == 'crumb':
        # crumb pores + scorched ring around the muzzle
        vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 34.0
        l.new(tc.outputs['Object'], vo.inputs['Vector'])
        pore = maprange(vo.outputs['Distance'], 0.22, 0.08)
        c = mix(math_('MULTIPLY', pore, 0.55), c, lin('#CDAE7E'))
        rr = math_('SQRT', math_('ADD', math_('MULTIPLY', Y, Y), math_('MULTIPLY', math_('SUBTRACT', Z, ZM), math_('SUBTRACT', Z, ZM))))
        burn = maprange(rr, 0.155, 0.09)
        c = mix(math_('MULTIPLY', burn, 0.85), c, lin('#9A5426'))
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
BEV = {'receiver': 0.035, 'tube': 0.008, 'strap_f': 0.007, 'grip': 0.016, 'screw': 0.004,
       'guard': 0.006, 'trigger': 0.005}
for name, ob in parts.items():
    ob.data.materials.append(MATS[PART_MAT[name]])
    if name in BEV:
        t0 = tris_of(ob)
        bevel(ob, BEV[name], 3 if name == 'receiver' else (1 if name in ('strap_f', 'tube', 'screw') else 2),
              angle=60 if name in ('grip', 'guard', 'trigger') else 35)
        print(f"[{NAME}] part {name}: {t0} -> {tris_of(ob)} tris")
    smooth(ob, 40)

# ---- loaf: decimate to fill the budget
others = sum(tris_of(ob) for ob in parts.values())
budget = 5900 - others
hi_tris = tris_of(loaf)
print(f"[{NAME}] others={others} loaf hi={hi_tris} -> target {budget}")
dec = loaf.modifiers.new("dec", 'DECIMATE'); dec.ratio = budget / hi_tris
bpy.context.view_layer.objects.active = loaf
bpy.ops.object.modifier_apply(modifier="dec")
bm = bmesh.new(); bm.from_mesh(loaf.data); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(loaf.data); bm.free()
loaf.data.materials.append(MATS['crust']); loaf.data.materials.append(MATS['crumb'])
for p in loaf.data.polygons:
    c = p.center
    p.material_index = 1 if (c.x > XF - 0.075 and p.normal.x > 0.55 and math.hypot(c.y, c.z - ZM) < 0.92 * R) else 0
smooth(loaf, 50)
parts['loaf'] = loaf

# join
bpy.ops.object.select_all(action='DESELECT')
for ob in parts.values(): ob.select_set(True)
obj = loaf; bpy.context.view_layer.objects.active = obj
bpy.ops.object.join()
obj.name = "CrustBuster"; obj.data.name = "CrustBuster"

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

fm = bpy.data.materials.new("CrustBuster"); fm.use_nodes = True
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
grip.location = tuple(GT.lerp(GB, 0.45) + Vector((0.012, 0, 0)))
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
