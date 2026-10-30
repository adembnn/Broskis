"""Piscine #13, LOT 3 : couverts de combat, jouets gonflables, GULLY, seau et accessoires proches, RECONSTRUITS avec leur propre feuille de texture.
Regles de ce fichier (lot 3 de l'audit audit/piscine-assets) :
  - aucun RNG, aucun `_uv_box` : chaque face recoit un PATCH de texture dessine a ses dimensions reelles (rayures, etoiles, pois ENTIERS),
    UV deterministes ; une feuille `acc` (2048 de large, hauteur fixee ici) remplace les cases `density` pour ces objets ;
  - une seule matiere `M_acc` + la coque d'encre (solidify inverse) par objet ; formes arrondies par biseau, pas de pieces flottantes ;
  - rien n'est ecrit dans pool_lib / pool_props / pool_density* : `install()` REMPLACE les constructeurs par attribut (pool_density_props.ring_stack, pool_props.gully ...)
    et ne s'applique qu'a la construction. Appel : une ligne dans pool.py, avant main().
Les surfaces sans nom ici ne sont pas touchees.
"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import pool_lib
from pool_lib import Acc, G

ACC_DIR = os.path.join(HERE, 'tex-acc')
SW, SH = 2048, 2048            # feuille (la hauteur est rognee a ACC_H quand l'usage est connu)
ACC_H = 2048
PXM = 128                      # texels par metre
GUT = 4                        # gouttiere (px) recopiee autour de chaque patch
PI = math.pi

# ------------------------------------------------------------------ outils de dessin (tex_cartoon_test lu en memoire, comme pool_density.load_src)
def _load_T():
    path = os.path.join(HERE, 'tex_cartoon_test.py'); src = open(path, encoding='utf8').read().rsplit('\nmain()', 1)[0]
    ns = {'__file__': path, '__name__': 'tex_cartoon_test_acc'}; exec(compile(src, 'tex_cartoon_test.py', 'exec'), ns); return ns
_T = None
def T():
    global _T
    if _T is None:
        _T = _load_T(); _T['use_palette']('B2'); _T['_Z']['lift'] = 0.20; _T['_Z']['shade'] = np.array([0.72, 0.70, 0.84], np.float32)
    return _T

COL = dict(ink='#1B1735', teal='#1FB5C9', tealL='#8FE0E8', tealD='#0E7C95', cream='#F3E5BD', sand='#EDC36E', mustard='#F2B01E', yellow='#FFC93C', coral='#FF6F5B',
           blue='#1E64D8', sky='#43B3F0', blueL='#7CC3F0', navy='#1B2A6B', green='#52B848', greenD='#3A9440', greenL='#A8D94B', wood='#D49A58', woodD='#9A6532',
           steel='#C4DEDC', white='#F2EBD2', orange='#F28A2E', grey='#B9B2A6', greyD='#6E6A66', rubber='#2E3A78', concrete='#D9C59B', concreteD='#B9A272')

def hexc(h): return T()['hexc'](COL.get(h, h))

def tn(col):
    b = hexc(col); hi = np.minimum(b + (1 - b) * 0.20, 0.93); sh = b * np.array([0.72, 0.70, 0.84], np.float32)
    if float(b @ np.array([0.30, 0.59, 0.11], np.float32)) < 0.25: sh = np.minimum(b + (1 - b) * 0.30, 0.93)      # teinte tres sombre : le 2e ton est plus clair, sinon il se confond avec l'encre
    return hi, b, sh

def cov(d, w=1.0): return T()['cov'](d, w)

def hard(d): return (d < 0).astype(np.float32)

def base(c, col, tone='face'):
    """Teinte de base : 2 tons (base / ombre) ou, pour les patchs d'au moins 144 px de haut, 3 tons (eclat / base / ombre), bandes a bord franc (cel shading) : chaque zone reste >= 24 px."""
    hi, b, sh = tn(col); h = float(c.h); c.fill(b); t = c.yy / h
    if tone == 'ring':                        # t = 0 equateur exterieur, .25 dessus, .5 interieur, .75 dessous
        if h >= 144: c.paint(hard(t - 0.40), hi); c.paint(hard(0.65 - t), sh)
        else: c.paint(hard(0.5 - t), sh)
    elif tone == 'top' or h < 144: c.paint(hard(0.58 - t), sh)
    else: c.paint(hard(t - 0.20), hi); c.paint(hard(0.80 - t), sh)

def ink_shape(c, d, col, ink=5.0):
    c.paint(cov(d - ink), T()['INK']); c.paint(cov(d), hexc(col))

def ink_w(c): return 4.0

def p_solid(c, a, tone='face'): base(c, a, tone)

def p_stripes(c, a, b, n, o='v', tone='face'):
    base(c, a, tone); L = c.w if o in ('v', 'd') else c.h; n = max(1, min(n, int(L // 80))); pitch = L / n; iw = ink_w(c)
    if o == 'd':
        ink_shape(c, np.abs(((c.xx - c.yy * 0.6) % pitch) - pitch / 2) - pitch * 0.22, b, iw); return
    for k in range(n):
        ctr = (k + 0.5) * pitch
        ink_shape(c, np.abs((c.xx if o == 'v' else c.yy) - ctr) - pitch * 0.25, b, iw)

def p_dots(c, a, b, nx, ny, tone='face'):
    base(c, a, tone); nx = max(1, min(nx, int(c.w // 56))); ny = max(1, min(ny, int(c.h // 56))); px, py = c.w / nx, c.h / ny; r = max(16.0, min(px, py) * 0.30); iw = ink_w(c)
    for j in range(ny):
        for i in range(nx): ink_shape(c, np.hypot(c.xx - (i + 0.5) * px, c.yy - (j + 0.5) * py) - r, b, iw)

def p_stars(c, a, b, n, tone='face'):
    base(c, a, tone); T_ = T(); mn = min(c.w, c.h); L = max(c.w, c.h); n = max(1, min(n, int(L // 70))); pitch = L / n
    R = min(max(min(pitch, mn) * (0.30 if tone == 'ring' else 0.38), 26.0), 0.46 * mn); iw = ink_w(c)
    for k in range(n):
        cx, cy = ((k + 0.5) * pitch, c.h * (0.25 if tone == 'ring' and c.h >= 144 else 0.5)) if c.w >= c.h else (c.w / 2, (k + 0.5) * pitch)
        ink_shape(c, T_['sd_star'](c, cx, cy, R, R * 0.46), b, iw)

def p_wood(c, a, n, star=None, tone='face'):
    T_ = T(); hi, b, sh = tn(a); n = max(1, min(n, int(c.h // 48))); ph = c.h / n; iw = 3.5; cyc = (b, hi, b, sh); c.fill(b)
    for k in range(n):
        c.paint(cov(np.abs(c.yy - (k + 0.5) * ph) - ph / 2), cyc[k % 4]); c.paint(cov(np.abs(c.yy - k * ph) - iw / 2), T_['INK'])
    c.paint(cov(np.abs(c.yy - c.h) - iw / 2), T_['INK'])
    if star: ink_shape(c, T_['sd_star'](c, c.w / 2, c.h / 2, min(c.w, c.h) * 0.32, min(c.w, c.h) * 0.15), star, ink_w(c))

def p_leaf(c, g='green', gl='greenL', fl='yellow', tone='face'):
    base(c, g, tone); iw = ink_w(c); r = c.h * 0.17; n = max(2, int(round(c.w / (r * 2.9)))); px = c.w / n
    for j, yy in enumerate((c.h * 0.32, c.h * 0.70)):
        for i in range(n):
            cx = (i + 0.5) * px + (0.5 * px * j) - (0.25 * px)
            ink_shape(c, np.hypot(c.xx - (cx % c.w), c.yy - yy) - r, gl, iw)

def p_frond(c, g='green', gl='greenL'):
    T_ = T(); hi, b, sh = tn(g); c.fill(hexc(gl)); iw = ink_w(c)
    c.paint(cov(c.yy - c.h / 2), b)                                  # moitie basse plus foncee
    c.paint(cov(np.abs(c.yy - c.h / 2) - iw * 0.8), T_['INK'])       # nervure centrale
    for k in range(4):
        x = c.w * (0.16 + 0.2 * k)
        for s_ in (-1, 1): c.seg((x, c.h / 2), (x + c.w * 0.07, c.h / 2 + s_ * c.h * 0.36), iw * 0.8, T_['INK'])

# ------------------------------------------------------------------ feuille (packing en etagere, cache par specification)
class Atlas:
    def __init__(s):
        s.canvas = np.zeros((SH, SW, 3), np.float32); s.canvas[:] = hexc('white')
        s.shelves = []; s.cache = {}; s.planning = False; s.reqs = {}; s.plan = None; s.plan_h = 0; s.used = 0; s.layout = {}; s.img = None; s.mat = None
    def rect(s, key, W, H, painter):
        W = max(64, int(round(W / 16.0)) * 16); H = max(64, int(round(H / 16.0)) * 16)
        ck = (key, W, H)
        if s.planning:
            s.reqs[ck] = (W + 2 * GUT, H + 2 * GUT); return (0, 0, W, H)
        if ck in s.cache: return s.cache[ck]
        tw, th = W + 2 * GUT, H + 2 * GUT
        if s.plan and ck in s.plan: x, y = s.plan[ck]
        else:
            print('acc : patch hors plan', ck)
            sh = next((q for q in s.shelves if q['h'] >= th and q['x'] + tw <= SW), None)
            if sh is None:
                y0 = s.shelves[-1]['y'] + s.shelves[-1]['h'] if s.shelves else s.plan_h
                sh = dict(y=y0, h=th, x=0); s.shelves.append(sh)
            x, y = sh['x'], sh['y']; sh['x'] += tw
        if y + th > ACC_H: raise RuntimeError('feuille acc pleine : %s' % (ck,))
        cv = T()['Cv'](H, W); painter(cv)
        tile = np.pad(np.clip(cv.img, 0, 1), ((GUT, GUT), (GUT, GUT), (0, 0)), mode='edge')
        s.canvas[y:y + th, x:x + tw] = tile; s.used = max(s.used, y + th)
        r = (x + GUT, y + GUT, W, H); s.cache[ck] = r
        s.layout['%s|%dx%d' % ('/'.join(str(k) for k in key), W, H)] = list(r); return r
    def make_plan(s):
        """Etagères a hauteur decroissante (FFDH) sur les demandes recensees par la passe a blanc."""
        items = sorted(s.reqs.items(), key=lambda kv: (-kv[1][1], -kv[1][0], str(kv[0])))
        shelves = []; plan = {}
        for ck, (tw, th) in items:
            sh = next((q for q in shelves if q['x'] + tw <= SW), None)
            if sh is None:
                y = shelves[-1]['y'] + shelves[-1]['h'] if shelves else 0
                sh = dict(y=y, h=th, x=0); shelves.append(sh)
            plan[ck] = (sh['x'], sh['y']); sh['x'] += tw
        s.plan = plan; s.plan_h = shelves[-1]['y'] + shelves[-1]['h'] if shelves else 0; return s.plan_h
    def used_h(s): return s.used
    def image(s):
        if s.img is None:
            s.img = bpy.data.images.new('acc.png', SW, ACC_H, alpha=False); s.img.colorspace_settings.name = 'sRGB'
        px = np.dstack([s.canvas[:ACC_H], np.ones((ACC_H, SW), np.float32)])
        s.img.pixels.foreach_set(np.ascontiguousarray(px[::-1]).ravel()); s.img.update()
        return s.img
    def material(s):
        if s.mat is None:
            m = bpy.data.materials.new('M_acc'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); tx = nt.nodes.new('ShaderNodeTexImage')
            tx.image = s.image(); tx.interpolation = 'Linear'; bs.inputs['Roughness'].default_value = 0.9
            for n in ('Specular IOR Level', 'Specular'):
                if n in bs.inputs: bs.inputs[n].default_value = 0.08
            nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], out.inputs[0]); s.mat = m
        return s.mat
    def save(s):
        os.makedirs(ACC_DIR, exist_ok=True); h = s.used_h(); h = min(ACC_H, int(math.ceil(h / 64.0)) * 64)
        arr = np.dstack([s.canvas[:h], np.ones((h, SW), np.float32)]); T()['save_png'](os.path.join(ACC_DIR, 'acc.png'), arr)
        json.dump(dict(size=[SW, ACC_H], used_h=s.used_h(), px_per_m=PXM, cells=s.layout), open(os.path.join(ACC_DIR, 'layout.json'), 'w'), indent=1)

ATLAS = None
def atlas():
    global ATLAS
    if ATLAS is None or ATLAS.img is not None and ATLAS.img.name not in bpy.data.images: ATLAS = Atlas()
    return ATLAS

def p_sign(c, text='soldout'):
    import subprocess, tempfile
    out = os.path.join(tempfile.gettempdir(), 'acc_sign_%s_%dx%d.png' % (text, c.w, c.h))
    try:
        subprocess.run(['python', os.path.join(HERE, 'pool_accessoires_sign.py'), str(c.w), str(c.h), out], check=True, timeout=60)
        c.img = T()['read_png'](out)[..., :3].copy()
    except Exception as e:
        print('sign sans texte :', e); base(c, 'cream', 'face')

PAINT = dict(sign=p_sign, solid=p_solid, stripes=p_stripes, dots=p_dots, stars=p_stars, wood=p_wood, leaf=p_leaf, frond=p_frond)
def S(kind, *args, **kw): return (kind, args, tuple(sorted(kw.items())))

def patch(spec, wm, hm):
    """Rectangle (x, y, w, h) de la feuille pour `spec` dessine a wm x hm metres."""
    kind, args, kw = spec; kw = dict(kw); dens = kw.pop('dens', 1); wm *= dens; hm *= dens
    if kind == 'solid': wm = hm = 0.5
    if kind in ('stars', 'dots'): wm = max(wm, 0.75); hm = max(hm, 0.75)
    return atlas().rect((kind,) + args + tuple('%s=%s' % kv for kv in sorted(kw.items())), wm * PXM, hm * PXM, lambda c: PAINT[kind](c, *args, **kw))

# ------------------------------------------------------------------ accumulateur a UV deterministes
def _uv(rect, s, t):
    x, y, w, h = rect; return ((x + s * w) / SW, 1 - (y + t * h) / ACC_H)

def _frac(a, seg):
    k = a / (2 * PI) * seg * 64; kk = round(k); return ((kk / (seg * 64.0)) % 1.0)

class AccD(Acc):
    bevel = 0.0
    def __init__(s): super().__init__(); s.slots = ['acc']; s.flat = False
    def _faces_of(s, verts): return s._faces(verts)
    def _set(s, f, rect, fn, smooth=True):
        f.material_index = 0; f.smooth = smooth
        for i, l in enumerate(f.loops): l[s.uvl].uv = _uv(rect, *fn(l, i))

    def box(s, size, loc, tex, faces=None, rot=(0, 0, 0)):
        sx, sy, sz = size; r = bmesh.ops.create_cube(s.bm, size=1.0); vs = r['verts']
        for v in vs: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        faces = faces or {}
        for f in s._faces(vs):
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); sg = 1 if n[ax] > 0 else -1; key = '+-'[sg < 0] + 'xyz'[ax]
            spec = faces.get(key, tex)
            if key[1] == 'x': w_, h_ = sy, sz; fn = lambda l, i, sg=sg: ((l.vert.co.y / sy * sg) + 0.5, 0.5 - l.vert.co.z / sz)
            elif key[1] == 'y': w_, h_ = sx, sz; fn = lambda l, i, sg=sg: ((-l.vert.co.x / sx * sg) + 0.5, 0.5 - l.vert.co.z / sz)
            else: w_, h_ = sx, sy; fn = lambda l, i, sg=sg: (l.vert.co.x / sx + 0.5, 0.5 - l.vert.co.y / sy * sg)
            if key == '-z': spec = S('solid', 'greyD', tone='none'); w_ = h_ = 0.1
            s._set(f, patch(spec, w_, h_), fn, smooth=False)
        bmesh.ops.transform(s.bm, matrix=Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=vs); return s

    def cyl(s, r1, r2, h, loc, side, cap=None, rot=(0, 0, 0), seg=12, M=None, capb=None):
        r = bmesh.ops.create_cone(s.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h); vs = r['verts']
        rm = (r1 + r2) / 2; slant = math.hypot(h, r1 - r2); cap = cap or side; capb = capb or cap
        for f in s._faces(vs):
            n = f.normal
            if abs(n.z) > 0.999:
                top = n.z > 0; rr = r2 if top else r1; spec = cap if top else capb
                s._set(f, patch(spec, 2 * rr, 2 * rr), lambda l, i, top=top, rr=rr: (l.vert.co.x / (2 * max(rr, 1e-4)) + 0.5, 0.5 - l.vert.co.y / (2 * max(rr, 1e-4)) * (1 if top else -1)))
                continue
            ss = [_frac(math.atan2(l.vert.co.y, l.vert.co.x), seg) for l in f.loops]
            if max(ss) - min(ss) > 0.5: ss = [x + 1 if x < 0.5 else x for x in ss]
            s._set(f, patch(side, 2 * PI * rm, slant), lambda l, i, ss=ss: (ss[i], 0.5 - l.vert.co.z / h))
        M = M if M is not None else Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
        bmesh.ops.transform(s.bm, matrix=M, verts=vs); return s

    def tube(s, a, b, r, side, cap=None, seg=6, r2=None):
        a, b = Vector(a), Vector(b); d = b - a; q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        return s.cyl(r, r if r2 is None else r2, d.length, None, side, cap, seg=seg, M=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())

    def ell(s, radii, loc, tex, rot=(0, 0, 0), seg=10, rings=6, proj='sph', M=None):
        rx, ry, rz = radii; r = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=rings, radius=1.0); vs = r['verts']
        for v in vs: v.co = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
        rm = (rx + ry) / 2
        if proj == 'top': spec = tex; pr = patch(spec, 2 * rx, 2 * ry)
        else: spec = tex; pr = patch(spec, 2 * PI * rm, PI * rz)
        for f in s._faces(vs):
            if proj == 'top':
                s._set(f, pr, lambda l, i: (l.vert.co.x / (2 * rx) + 0.5, 0.5 - l.vert.co.y / (2 * ry))); continue
            ss = []
            for l in f.loops:
                c = l.vert.co
                ss.append(None if math.hypot(c.x, c.y) < 1e-6 * rm else _frac(math.atan2(c.y, c.x), seg))
            known = [x for x in ss if x is not None]
            if known and max(known) - min(known) > 0.5: ss = [None if x is None else (x + 1 if x < 0.5 else x) for x in ss]; known = [x for x in ss if x is not None]
            mean = sum(known) / len(known) if known else 0.0
            ss = [mean if v is None else v for v in ss]
            s._set(f, pr, lambda l, i, ss=ss: (ss[i], math.acos(max(-1.0, min(1.0, l.vert.co.z / rz))) / PI))
        M = M if M is not None else Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
        bmesh.ops.transform(s.bm, matrix=M, verts=vs); return s

    def torus(s, R, r, loc, tex, rot=(0, 0, 0), seg=14, rseg=8):
        M = Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4(); pr = patch(tex, 2 * PI * R, 2 * PI * r); vs = []
        for i in range(seg):
            row = []
            for j in range(rseg):
                a = 2 * PI * i / seg; b = 2 * PI * j / rseg
                row.append(s.bm.verts.new(M @ Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))))
            vs.append(row)
        for i in range(seg):
            for j in range(rseg):
                f = s.bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % rseg], vs[i][(j + 1) % rseg])); f.material_index = 0; f.smooth = True
                us = (i / seg, (i + 1) / seg, (i + 1) / seg, i / seg); vv = (j / rseg, j / rseg, (j + 1) / rseg, (j + 1) / rseg)
                for l, u_, v_ in zip(f.loops, us, vv): l[s.uvl].uv = _uv(pr, u_, v_)
        return s

    def build(s, name, *a, **k):
        if atlas().planning: s.bm.free(); return None
        k['bevel'] = k.get('bevel') or s.bevel; k.setdefault('bseg', 1)
        old = pool_lib.get_mat; at = atlas()
        pool_lib.get_mat = lambda key: at.material() if key == 'acc' else old(key)
        flags = [True if k['bevel'] else f.smooth for f in s.bm.faces]
        try: ob = Acc.build(s, name, *a, **k)
        finally: pool_lib.get_mat = old
        for p, fl in zip(ob.data.polygons, flags): p.use_smooth = fl
        at.image()
        if os.environ.get('ACC_SAVE'): at.save()
        return ob

# ------------------------------------------------------------------ constructeurs
def _faces4(top, side, end=None):
    return {'+z': top, '+y': side, '-y': side, '+x': end or side, '-x': end or side}

# ---------------- les 8 couverts de combat (noms, positions, masses et colliders : ceux de pool_density.layers ; on ne remplace que les formes)
def ring_stack(level='D1'):
    """112 : trois bouees geantes empilees (1,15 m) ; rayures jaune et bleu ciel, la bouee du milieu bleue a etoiles ENTIERES."""
    A = AccD(); a = S('stripes', 'yellow', 'sky', 8, 'v', tone='ring'); b = S('stars', 'sky', 'cream', 6, tone='ring')
    for i, (dx, dy, rot) in enumerate(((0, 0, 0), (0.07, -0.05, 0.4), (-0.05, 0.06, 0.9))):
        A.torus(0.62, 0.19, (dx, dy, 0.19 + i * 0.37), b if i == 1 else a, rot=(0, 0, rot), seg=12, rseg=8)
    return A

def board_bin():
    """113 : bac de planches de natation (1,2 m) : caisse rayee, rebord creme, planches a rayures, pois et etoile."""
    A = AccD()
    A.box((1.3, 0.8, 0.75), (0, 0, 0.375), S('stripes', 'teal', 'cream', 5, 'v'), faces=_faces4(S('solid', 'teal', tone='top'), S('stripes', 'teal', 'cream', 5, 'v'), S('stripes', 'teal', 'cream', 3, 'v')))
    A.box((1.34, 0.84, 0.07), (0, 0, 0.76), S('solid', 'cream'), faces={'+z': S('stars', 'cream', 'teal', 4, tone='top')})
    specs = (S('stripes', 'yellow', 'cream', 3, 'v'), S('dots', 'sky', 'cream', 2, 2), S('dots', 'mustard', 'cream', 2, 2), S('stars', 'cream', 'teal', 1), S('dots', 'sky', 'cream', 2, 2), S('stripes', 'yellow', 'cream', 3, 'v'))
    for i, sp in enumerate(specs):
        A.box((0.34, 0.05, 0.4), (-0.52 + i * 0.21, -0.15 + 0.2 * ((i * 5) % 3) / 2, 0.98), sp, faces={'+x': S('solid', 'greyD'), '-x': S('solid', 'greyD'), '+z': S('solid', 'greyD', tone='top')})
    return A

def mat_stack():
    """114 : pile de tapis de gym (1,05 m) decales : teal a rayures creme / moutarde a rayures bleues, rayures entieres sur chaque face."""
    A = AccD(); off = ((0.06, -0.04, -0.06), (-0.08, 0.05, 0.1), (0.04, 0.03, -0.1), (-0.05, -0.05, 0.07))
    for i in range(4):
        ca, cb = (('teal', 'cream'), ('mustard', 'sky'))[i % 2]
        A.box((1.7, 0.9, 0.24), (off[i][0], off[i][1], 0.13 + i * 0.26), S('stripes', ca, cb, 4, 'v'), rot=(0, 0, off[i][2]),
              faces=_faces4(S('stripes', ca, cb, 3, 'h', tone='top'), S('stripes', ca, cb, 4, 'v'), S('stripes', ca, cb, 2, 'v')))
    return A

def barrier():
    """115 : barriere de chantier en beton (1,05 m) : bas beige, haut a chevrons jaune et bleu nuit, barre rouge et creme."""
    A = AccD()
    A.box((2.0, 0.62, 0.42), (0, 0, 0.21), S('solid', 'concrete'), faces=_faces4(S('solid', 'concrete', tone='top'), S('solid', 'concrete')))
    A.box((2.0, 0.4, 0.4), (0, 0, 0.62), S('stripes', 'yellow', 'navy', 6, 'd'), faces=_faces4(S('solid', 'yellow', tone='top'), S('stripes', 'yellow', 'navy', 6, 'd'), S('solid', 'yellow')))
    A.box((1.9, 0.2, 0.2), (0, 0, 0.92), S('stripes', 'cream', 'mustard', 6, 'v'), faces=_faces4(S('solid', 'cream', tone='top'), S('stripes', 'cream', 'mustard', 6, 'v'), S('solid', 'mustard')))
    for sx in (-0.6, 0.6): A.box((0.5, 0.64, 0.16), (sx, 0, 0.3), S('solid', 'sky'), faces={'+z': S('solid', 'sky', tone='top')})
    return A

def planter(h_bush=0.55, wide=1.4):
    """116 / 122 : bac a fleurs en bois (3 planches) et deux buissons ronds a cercles de feuillage entiers."""
    A = AccD(); wd = S('wood', 'wood', 3); lite = wide < 1.3
    A.box((wide, 0.62, 0.5), (0, 0, 0.25), wd, faces={'+z': S('solid', 'woodD', tone='top')})
    A.box((wide + 0.08, 0.7, 0.07), (0, 0, 0.52), S('wood', 'wood', 1), faces={'+z': S('solid', 'wood', tone='top')})
    for dx in (-wide * 0.2, wide * 0.2):
        A.ell((0.5, 0.42, h_bush * 0.85), (dx, 0.0, 0.52 + h_bush * 0.6), S('leaf'), seg=8 if lite else 10, rings=4 if lite else 5)
    return A

def crate_cube():
    """117 : caisse de bois (1,1 m) tamponnee d'une etoile creme sur chaque face, bandeaux creme dessus et dessous."""
    A = AccD(); A.bevel = 0.03; cr = S('wood', 'wood', 4, star='cream')
    A.box((1.1, 1.1, 1.1), (0, 0, 0.55), cr, faces={'+z': S('solid', 'wood', tone='top')})
    A.box((1.14, 1.14, 0.1), (0, 0, 1.08), S('solid', 'cream'), faces={'+z': S('stars', 'cream', 'teal', 1, tone='top')})
    A.box((1.14, 1.14, 0.1), (0, 0, 0.07), S('solid', 'cream'))
    return A

def palm_pot():
    """118 : palmier en pot (2,3 m) : pot a rayures, tronc annele, 7 palmes a nervure et deux tons (plus de mosaique)."""
    A = AccD(); fr = S('frond')
    A.cyl(0.38, 0.3, 0.6, (0, 0, 0.3), S('stripes', 'teal', 'cream', 5, 'v'), cap=S('solid', 'woodD', tone='top'), seg=10)
    A.tube((0, 0, 0.55), (0.06, 0.04, 1.65), 0.09, S('wood', 'wood', 6), seg=6, r2=0.07)
    for k in range(7):
        a = 2 * PI * k / 7; dx, dy = math.cos(a), math.sin(a)
        A.ell((0.9, 0.2, 0.08), (0.06 + dx * 0.55, 0.04 + dy * 0.55, 1.78 - 0.02 * k), fr, rot=(0, 0, a), seg=8, rings=4, proj='top')
    A.ell((0.1, 0.1, 0.1), (0.06, 0.04, 1.7), S('solid', 'mustard'), seg=6, rings=4)
    return A

def sign_board():
    """119 : panneau d'affichage libre (2,2 m) : deux poteaux, plaque bleu nuit a trois etoiles jaunes entieres, bandeaux a chevrons."""
    A = AccD()
    for sx in (-0.72, 0.72): A.tube((sx, 0, 0), (sx, 0, 2.05), 0.05, S('wood', 'wood', 10), seg=6)
    A.box((1.7, 0.1, 1.05), (0, 0, 1.55), S('solid', 'navy'), faces={'+y': S('stars', 'navy', 'yellow', 3), '-y': S('stars', 'navy', 'yellow', 3), '+z': S('solid', 'navy', tone='top')})
    for z in (2.12, 1.0): A.box((1.78, 0.14, 0.14), (0, 0, z), S('stripes', 'yellow', 'navy', 9, 'v'), faces={'+x': S('solid', 'yellow'), '-x': S('solid', 'yellow'), '+z': S('solid', 'yellow', tone='top')})
    A.box((0.5, 0.08, 0.3), (0.5, -0.07, 0.62), S('wood', 'wood', 2))
    return A

# ---------------- jouets gonflables (density_props) : toutes les pieces SE CHEVAUCHENT (aucune piece flottante)
def _sl(c, tone='face'): return S('solid', c, tone=tone)

def toy_duck():
    """123 : canard gonfle (1 m) : corps jaune a pois creme entiers, tete, queue, bec orange, ailes et yeux soudes au corps."""
    A = AccD(); body = S('dots', 'yellow', 'cream', 6, 2); y = _sl('yellow')
    A.ell((0.62, 0.45, 0.42), (0, 0, 0.5), body, seg=10, rings=6)
    A.ell((0.3, 0.28, 0.3), (0.5, 0, 0.98), y, seg=9, rings=6)
    A.ell((0.2, 0.2, 0.14), (-0.62, 0, 0.7), y, seg=8, rings=4)
    A.ell((0.17, 0.17, 0.06), (0.82, 0, 0.9), _sl('mustard'), seg=8, rings=4)
    for s in (-1, 1):
        A.ell((0.07, 0.07, 0.07), (0.72, s * 0.12, 1.08), _sl('cream'), seg=6, rings=4); A.ell((0.04, 0.04, 0.04), (0.77, s * 0.12, 1.08), _sl('navy'), seg=5, rings=3)
        A.ell((0.3, 0.07, 0.24), (-0.05, s * 0.43, 0.55), _sl('yellow'), seg=7, rings=4)
    return A

def toy_turtle():
    """126 : tortue gonflee : carapace verte a cercles clairs entiers, ventre moutarde, tete, 4 nageoires soudees."""
    A = AccD(); m = _sl('mustard')
    A.ell((0.7, 0.55, 0.3), (0, 0, 0.35), S('leaf', 'green', 'greenL', 'mustard'), seg=10, rings=5)
    A.ell((0.76, 0.6, 0.12), (0, 0, 0.2), m, seg=10, rings=4)
    A.ell((0.26, 0.22, 0.2), (0.78, 0, 0.4), m, seg=8, rings=5)
    for sx in (-0.4, 0.4):
        for sy in (-1, 1): A.ell((0.22, 0.12, 0.08), (sx, sy * 0.52, 0.22), m, rot=(0, 0, sy * 0.5 * (1 if sx > 0 else -1)), seg=6, rings=4)
    for s in (-1, 1): A.ell((0.05, 0.05, 0.05), (0.9, s * 0.1, 0.5), _sl('cream'), seg=5, rings=3)
    A.ell((0.1, 0.07, 0.07), (-0.68, 0, 0.3), m, seg=5, rings=3)
    return A

def toy_whale():
    """127 : baleine gonflee : corps bleu a pois entiers, ventre creme, queue SOUDEE par un pedoncule, jet d'eau planté dans le dos."""
    A = AccD(); sk = _sl('sky')
    A.ell((0.95, 0.5, 0.45), (0, 0, 0.55), S('dots', 'sky', 'cream', 6, 2), seg=11, rings=6)
    A.ell((0.86, 0.46, 0.2), (0.05, 0, 0.32), _sl('cream'), seg=10, rings=4)
    A.ell((0.24, 0.2, 0.22), (-0.95, 0, 0.66), sk, seg=7, rings=4)                                  # pedoncule : relie corps et nageoire
    A.ell((0.3, 0.5, 0.08), (-1.08, 0, 0.9), sk, rot=(0, -0.6, 0), seg=8, rings=4)                 # nageoire de queue
    for s in (-1, 1):
        A.ell((0.07, 0.07, 0.07), (0.7, s * 0.34, 0.8), _sl('cream'), seg=5, rings=3)
        A.ell((0.28, 0.1, 0.07), (0.1, s * 0.5, 0.42), sk, seg=6, rings=4)
    A.tube((0.62, 0, 0.8), (0.62, 0, 1.2), 0.045, _sl('cream'), seg=5)
    A.ell((0.09, 0.09, 0.09), (0.62, 0, 1.27), _sl('cream'), seg=5, rings=3)
    return A

def beach_ball():
    """068 : ballon de plage geant : 4 fuseaux jaunes et bleus entiers."""
    A = AccD(); A.ell((0.5, 0.5, 0.5), (0, 0, 0.5), S('stripes', 'yellow', 'sky', 4, 'v'), seg=12, rings=7)
    A.ell((0.12, 0.12, 0.08), (0, 0, 1.0), _sl('sky'), seg=6, rings=3)
    return A

def ring_pile():
    """120 : deux bouees empilees : rayures bleu et creme / jaune et corail."""
    A = AccD()
    A.torus(0.3, 0.09, (0, 0, 0.09), S('stripes', 'sky', 'cream', 6, 'v', tone='ring'), seg=10, rseg=6)
    A.torus(0.3, 0.09, (0.12, 0.05, 0.25), S('stripes', 'yellow', 'sky', 6, 'v', tone='ring'), rot=(0, 0, 0.5), seg=10, rseg=6)
    return A

def board_rack():
    """121 : ratelier de planches : montants acier, etagere de bois, 5 planches a rayures, pois et etoile entiers."""
    A = AccD(); st = _sl('steel')
    for sx in (-0.5, 0.5): A.tube((sx, -0.3, 0), (sx, 0.1, 1.0), 0.03, st, seg=5); A.tube((sx, 0.35, 0), (sx, 0.1, 1.0), 0.03, st, seg=5)
    A.tube((-0.5, 0.1, 1.0), (0.5, 0.1, 1.0), 0.03, st, seg=5)
    A.box((1.1, 0.5, 0.04), (0, 0.0, 0.3), S('wood', 'wood', 1), faces={'+z': S('solid', 'wood', tone='top')})
    sp = (S('stripes', 'yellow', 'cream', 3, 'v'), S('dots', 'sky', 'cream', 2, 3), S('stripes', 'mustard', 'cream', 3, 'v'), S('stars', 'cream', 'teal', 1), S('dots', 'mustard', 'cream', 2, 3))
    for i, c in enumerate(sp):
        A.box((0.2, 0.04, 0.5), (-0.4 + i * 0.2, -0.08, 0.58), c, rot=(-0.15, 0, 0), faces={'+x': _sl('greyD'), '-x': _sl('greyD'), '+z': _sl('greyD', 'top')})
    return A

def bench2():
    """124 : banc (1,7 m) : planches de bois entieres, pieds teal."""
    A = AccD(); w = S('wood', 'wood', 3)
    A.box((1.7, 0.45, 0.07), (0, 0, 0.45), w, faces={'+z': S('wood', 'wood', 3, tone='top')}); A.box((1.7, 0.07, 0.42), (0, 0.2, 0.69), w)
    for sx in (-0.75, 0.75): A.box((0.08, 0.5, 0.45), (sx, 0, 0.225), _sl('teal'))
    return A

def bin2():
    """125 : poubelle de plage : fuseaux teal et creme, couvercle jaune."""
    A = AccD(); A.cyl(0.32, 0.27, 0.8, (0, 0, 0.4), S('stripes', 'teal', 'cream', 6, 'v'), cap=_sl('teal', 'top'), seg=10)
    A.cyl(0.35, 0.35, 0.07, (0, 0, 0.83), _sl('yellow'), cap=_sl('yellow', 'top'), seg=10); return A

def noodles():
    """128 : pot a rayures entieres et 8 frites unies (plus de motif de feuille sur une frite)."""
    A = AccD(); A.cyl(0.3, 0.26, 0.5, (0, 0, 0.25), S('stripes', 'teal', 'cream', 5, 'v'), cap=_sl('teal', 'top'), seg=9)
    cols = ('sky', 'yellow', 'green', 'teal', 'mustard', 'sky', 'green', 'yellow')
    for i in range(8):
        a = 2 * PI * i / 8; A.tube((0.12 * math.cos(a), 0.12 * math.sin(a), 0.3), (0.23 * math.cos(a), 0.23 * math.sin(a), 1.5), 0.045, _sl(cols[i]), seg=5)
    return A

# ---------------- pool_props : accessoires proches (memes noms, positions et physique ; formes refaites)
OL = 0.035
def _rng(a, b): return pool_lib.RNG.uniform(a, b)

def gully(loc, yaw):
    """130 : mouette gonflable GULLY, poussable : corps creme, manteau et ailes gris, bout d'ailes bleu nuit, bec et pattes jaunes (5 teintes) ; elle se tient sur un chariot a 4 roulettes SOUDE a ses pattes."""
    A = AccD(); cr = _sl('cream'); gy = _sl('steel'); yl = _sl('yellow'); nv = _sl('navy')
    A.ell((1.2, 0.58, 0.5), (0.2, 0, 0.98), cr, rot=(0, -0.22, 0), seg=12, rings=6)
    A.ell((0.85, 0.5, 0.2), (0.3, 0, 1.3), gy, rot=(0, -0.22, 0), seg=10, rings=5)
    A.ell((0.6, 0.3, 0.12), (1.5, 0, 1.2), gy, rot=(0, 0.35, 0), seg=9, rings=5)
    for s in (-1, 1):
        A.ell((0.45, 0.62, 0.07), (0.3, s * 0.88, 1.2), gy, rot=(s * 0.3, 0.0, 0.0), seg=10, rings=5)
        A.ell((0.3, 0.2, 0.06), (0.38, s * 1.42, 1.04), nv, rot=(s * 0.3, 0.0, 0.0), seg=7, rings=4)
        A.tube((0.1, s * 0.22, 0.62), (-0.02, s * 0.22, 0.04), 0.045, yl, seg=6)
        A.ell((0.17, 0.13, 0.03), (-0.1, s * 0.22, 0.05), yl, seg=7, rings=3)
    A.tube((-0.75, 0, 1.12), (-1.05, 0, 1.52), 0.2, cr, seg=8, r2=0.17)
    A.tube((-1.05, 0, 1.52), (-1.22, 0, 1.78), 0.17, cr, seg=8, r2=0.15)
    A.ell((0.3, 0.27, 0.27), (-1.32, 0, 1.86), cr, seg=10, rings=6)
    A.cyl(0.12, 0.05, 0.74, (-1.88, 0, 1.78), yl, cap=yl, rot=(0, -PI / 2 + 0.12, 0), seg=8)
    for s in (-1, 1): A.ell((0.085, 0.085, 0.085), (-1.52, s * 0.19, 1.92), _sl('cream'), seg=6, rings=4); A.ell((0.045, 0.045, 0.045), (-1.6, s * 0.2, 1.92), nv, seg=5, rings=3)
    A.box((0.9, 0.72, 0.05), (0.0, 0.0, 0.025), _sl('sky'), faces={'+z': _sl('sky', 'top')})                  # chariot sous les pattes
    for sx in (-0.34, 0.34):
        for sy in (-1, 1): A.cyl(0.07, 0.07, 0.05, (sx, sy * 0.375, 0.07), _sl('navy'), cap=_sl('navy', 'top'), rot=(PI / 2, 0, 0), seg=8)
    o = A.build('GULLY', loc=loc, yaw=yaw, coll='Break', kind='break', mass=20, collider='convex', bevel=0, outline=0.04)
    if atlas().planning: return o
    D = pool_lib.Acc(); D.decal('gull_tag', (-0.65, 0.0, 0.9), 0.62, 0.22, (-1, 0, 0), double=False); D.build('GULLY_tag', coll='Decals', parent=o)
    return o

def mop_bucket(loc, yaw):
    """096 : seau jaune du pouce a roulettes : plateau et 4 roues SOUDES sous le seau, essoreuse acier, balai a tete creme."""
    A = AccD(); y = _sl('yellow')
    A.cyl(0.26, 0.2, 0.42, (0, 0, 0.37), S('stripes', 'yellow', 'cream', 1, 'h'), cap=_sl('yellow', 'top'), seg=12)
    A.box((0.34, 0.22, 0.1), (0, 0.24, 0.55), _sl('steel'))
    A.box((0.36, 0.36, 0.04), (0, 0, 0.14), _sl('navy'), faces={'+z': _sl('navy', 'top')})
    for sx in (-1, 1):
        for sy in (-1, 1): A.cyl(0.06, 0.06, 0.04, (sx * 0.14, sy * 0.14, 0.06), _sl('navy'), cap=_sl('navy', 'top'), rot=(0, PI / 2, 0), seg=8)
    A.tube((0.05, -0.05, 0.5), (0.5, -0.1, 1.45), 0.022, S('wood', 'wood', 6), seg=6)
    A.ell((0.1, 0.1, 0.16), (0.5, -0.1, 1.38), _sl('cream'), seg=7, rings=4)
    return A.build('mop_bucket', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=6, collider='box', bevel=0, outline=OL)

def pa_stack(loc, yaw):
    """087 : sono bricolee de Nigel : deux caissons de bois scotches (bande moutarde), hauts-parleurs a etoile, lecteur de cassettes."""
    A = AccD(); nv = _sl('navy')
    for sx in (-0.3, 0.3):
        A.box((0.6, 0.45, 0.9), (sx, 0, 0.45), S('wood', 'wood', 4), faces={'+z': _sl('wood', 'top')})
        A.box((0.62, 0.47, 0.06), (sx, 0, 0.45), _sl('mustard'), faces={'+z': _sl('mustard', 'top')})
        A.cyl(0.19, 0.19, 0.06, (sx, -0.23, 0.68), nv, cap=S('stars', 'navy', 'cream', 1), rot=(PI / 2, 0, 0), seg=12)
        A.cyl(0.07, 0.07, 0.06, (sx, -0.23, 0.22), nv, cap=_sl('navy', 'top'), rot=(PI / 2, 0, 0), seg=8)
    A.cyl(0.16, 0.16, 0.12, (0.3, -0.05, 1.0), _sl('steel'), cap=_sl('steel', 'top'), rot=(PI / 2, 0, 0), seg=10)
    A.box((0.5, 0.2, 0.28), (-0.3, 0, 1.04), nv, faces={'+z': _sl('navy', 'top')})
    for dx in (-0.1, 0.1): A.cyl(0.08, 0.08, 0.04, (-0.3 + dx, -0.11, 1.04), _sl('steel'), cap=_sl('steel', 'top'), rot=(PI / 2, 0, 0), seg=8)
    A.tube((-0.3, 0, 1.17), (-0.05, 0.1, 1.28), 0.012, _sl('steel'), seg=4)
    return A.build('pa_nigel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=22, collider='box', bevel=0, outline=OL)

def easel_board(loc, yaw):
    """099 : chevalet de Nigel : pieds de bois, panneau a texte net a 2x la densite, DOS en planches (plus de gris-bleu vierge). Le decalque 098 disparait."""
    A = AccD(); leg = S('wood', 'wood', 8)
    for s in (-1, 1): A.tube((s * 0.5, 0.0, 0.0), (s * 0.3, -0.2, 1.7), 0.03, leg, seg=6)
    A.tube((0, 0.35, 0.0), (0, 0.05, 1.56), 0.03, leg, seg=6)
    A.box((0.7, 0.34, 0.05), (0, -0.08, 1.56), S('wood', 'wood', 1), faces={'+z': S('wood', 'wood', 1, tone='top')})                          # charniere du haut : relie le pied arriere aux deux avant
    A.box((1.2, 0.24, 0.04), (0, -0.16, 0.68), S('wood', 'wood', 1), faces={'+z': S('wood', 'wood', 1, tone='top')})                       # tablette : relie le panneau aux pieds
    A.box((1.36, 0.05, 0.9), (0, -0.25, 1.1), _sl('woodD'), faces={'-y': S('sign', dens=2), '+y': S('wood', 'wood', 4), '+z': _sl('woodD', 'top')})
    return A.build('easel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=8, collider='box', bevel=0, outline=OL)

def cone(name, loc):
    """092/093 : cone de chantier : socle bleu nuit, cone orange a une bande creme entiere."""
    A = AccD()
    A.box((0.4, 0.4, 0.04), (0, 0, 0.02), _sl('navy'), faces={'+z': _sl('navy', 'top')})
    A.cyl(0.15, 0.025, 0.52, (0, 0, 0.3), S('stripes', 'mustard', 'cream', 1, 'h'), cap=_sl('mustard', 'top'), seg=10)
    return A.build(name, loc=loc, yaw=_rng(0, 3), coll='Phys', kind='phys', mass=1.2, collider='cylinder', bevel=0, outline=0.033)

def barrel(name, loc, kind='phys'):
    """094/095 : bidon de chlore : bleu a deux cerceaux creme entiers, couvercle creme, bouchon corail."""
    A = AccD(); A.cyl(0.3, 0.3, 0.88, (0, 0, 0.44), S('stripes', 'sky', 'cream', 2, 'h'), cap=_sl('cream', 'top'), seg=12)
    A.cyl(0.05, 0.05, 0.06, (0.12, 0.08, 0.91), _sl('mustard'), cap=_sl('mustard', 'top'), seg=8)
    return A.build(name, loc=loc, yaw=_rng(0, 6), coll='Phys', kind='phys', mass=30, collider='cylinder', bevel=0, outline=OL)

def trash_bin(name, loc, tilt=False):
    """104/105 : poubelle teal a bande creme, couvercle bleu nuit uni, poignee jaune (plus de carres de tons)."""
    A = AccD(); A.cyl(0.3, 0.26, 0.85, (0, 0, 0.43), S('stripes', 'teal', 'cream', 1, 'h'), cap=_sl('teal', 'top'), seg=12)
    A.cyl(0.33, 0.33, 0.07, (0, 0, 0.88), _sl('navy'), cap=_sl('navy', 'top'), seg=12)
    A.ell((0.16, 0.14, 0.2), (0.12, 0.02, 1.02), _sl('yellow'), seg=7, rings=5)
    return A.build(name, loc=loc, yaw=_rng(0, 6), coll='Phys', kind='phys', mass=9, collider='cylinder', bevel=0, outline=OL)

def lawn_chair(name, loc, yaw):
    """101-103 : chaise : assise et dossier a rayures corail et creme, pieds bleu nuit (plus de blanc pur)."""
    A = AccD(); st = S('stripes', 'mustard', 'cream', 4, 'v'); nv = _sl('navy')
    A.box((0.5, 0.46, 0.05), (0, 0, 0.42), st, faces={'+z': S('stripes', 'mustard', 'cream', 4, 'v', tone='top')})
    A.box((0.5, 0.05, 0.5), (0, 0.22, 0.68), st, rot=(0.16, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): A.tube((sx * 0.22, sy * 0.2, 0.0), (sx * 0.22, sy * 0.2, 0.42), 0.022, nv, seg=5)
        A.tube((sx * 0.25, -0.18, 0.6), (sx * 0.25, 0.18, 0.6), 0.02, nv, seg=5)
    return A.build(name, loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=3, collider='box', bevel=0, outline=OL)

def cooler(loc, yaw):
    """100 : glaciere corail, couvercle creme, poignee bleu nuit."""
    A = AccD(); A.box((0.62, 0.4, 0.38), (0, 0, 0.19), _sl('sky'), faces={'+z': _sl('sky', 'top')}); A.box((0.64, 0.42, 0.07), (0, 0, 0.42), _sl('cream'), faces={'+z': _sl('cream', 'top')})
    A.box((0.2, 0.05, 0.04), (0, -0.22, 0.4), _sl('navy'))
    return A.build('cooler', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=6, collider='box', bevel=0, outline=OL)

def folding_table(loc, yaw):
    """097 : table de Nigel : plateau teal, pieds bleu nuit, caisse corail, rouleau jaune, micro."""
    A = AccD(); nv = _sl('navy')
    A.box((1.8, 0.75, 0.05), (0, 0, 0.74), _sl('teal'), faces={'+z': S('stripes', 'teal', 'cream', 6, 'v', tone='top')})
    for sx in (-1, 1):
        A.tube((sx * 0.8, -0.3, 0.0), (sx * 0.8, 0.3, 0.72), 0.022, nv, seg=5); A.tube((sx * 0.8, 0.3, 0.0), (sx * 0.8, -0.3, 0.72), 0.022, nv, seg=5)
    A.box((0.34, 0.24, 0.16), (-0.5, 0, 0.84), _sl('sky'), faces={'+z': _sl('sky', 'top')}); A.cyl(0.07, 0.07, 0.1, (0.1, 0.1, 0.82), _sl('yellow'), cap=_sl('yellow', 'top'), rot=(0, PI / 2, 0), seg=8)
    A.tube((0.45, 0.0, 0.76), (0.45, 0.0, 1.05), 0.012, nv, seg=4); A.ell((0.045, 0.045, 0.045), (0.45, 0, 1.08), nv, seg=5, rings=3)
    return A.build('nigel_table', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=12, collider='box', bevel=0, outline=OL)

def cable_ramp(loc, yaw):
    """111 : passe-cable : dessus jaune a chevrons entiers, rampes bleu nuit (epaisseur et contour)."""
    A = AccD(); A.box((0.9, 0.34, 0.045), (0, 0, 0.022), _sl('yellow'), faces={'+z': S('stripes', 'yellow', 'navy', 4, 'd', tone='top')})
    A.box((0.92, 0.04, 0.05), (0, -0.19, 0.025), _sl('navy'), rot=(0.35, 0, 0)); A.box((0.92, 0.04, 0.05), (0, 0.19, 0.025), _sl('navy'), rot=(-0.35, 0, 0))
    return A.build('cable_ramp', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=3, collider='box', bevel=0, outline=0.033)

def lane_reel(loc, yaw):
    """108 : enrouleur de ligne d'eau : bobine a 10 rayures creme et corail, flasques teal, chassis bleu nuit (plus de blanc translucide)."""
    A = AccD(); nv = _sl('navy')
    for s in (-1, 1): A.box((0.08, 0.05, 1.1), (0, s * 0.62, 0.55), nv); A.cyl(0.07, 0.07, 0.04, (0, s * 0.62, 0.1), nv, cap=nv, rot=(PI / 2, 0, 0), seg=8)
    A.box((0.1, 1.3, 0.06), (0, 0, 0.1), nv)
    for s in (-1, 1): A.cyl(0.55, 0.55, 0.08, (0, s * 0.5, 0.66), _sl('teal'), cap=_sl('teal', 'top'), rot=(PI / 2, 0, 0), seg=16)
    A.cyl(0.3, 0.3, 0.92, (0, 0, 0.66), S('stripes', 'cream', 'sky', 10, 'v'), cap=_sl('cream', 'top'), rot=(PI / 2, 0, 0), seg=14)
    return A.build('lane_reel', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=35, collider='box', bevel=0, outline=OL)

def wetfloor_sign(loc, yaw):
    """106/107 : panneau sol mouille jaune a contour (decalque conserve)."""
    A = AccD(); y = _sl('yellow')
    A.box((0.46, 0.012, 0.8), (0, -0.2, 0.4), y, rot=(-0.3, 0, 0)); A.box((0.46, 0.012, 0.8), (0, 0.2, 0.4), y, rot=(0.3, 0, 0))
    A.box((0.46, 0.2, 0.03), (0, 0, 0.78), y)                                              # charniere : les deux panneaux forment un A
    o = A.build('wetfloor_sign', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=2, collider='box', bevel=0, outline=0.033)
    if atlas().planning: return o
    D = pool_lib.Acc(); D.decal('sign_wetfloor', (0, -0.208 - 0.02, 0.42), 0.4, 0.74, (0, -0.95, 0.3), up=(0, 0.3, 0.95)); D.build('wetfloor_decal', coll='Decals', parent=o)
    return o

def bench(loc, yaw):
    """109 : banc : planches entieres, pieds bleu nuit."""
    A = AccD(); w = S('wood', 'wood', 3)
    A.box((1.8, 0.4, 0.06), (0, 0, 0.45), w, faces={'+z': S('wood', 'wood', 3, tone='top')}); A.box((1.8, 0.06, 0.4), (0, 0.18, 0.67), w)
    for sx in (-1, 1): A.box((0.06, 0.4, 0.45), (sx * 0.8, 0, 0.225), _sl('navy'))
    return A.build('bench', loc=loc, yaw=yaw, coll='Phys', kind='phys', mass=25, collider='box', bevel=0, outline=OL)

def lifebuoy(name, loc, rot):
    """110 : bouee de sauvetage : 8 rayures corail et creme entieres."""
    A = AccD(); A.torus(0.27, 0.075, (0, 0, 0), S('stripes', 'mustard', 'cream', 8, 'v', tone='ring'), seg=14, rseg=7)
    return A.build(name, loc=loc, rot=rot, coll='Phys', kind='phys', mass=2, collider='cylinder', outline=0.033)

# ------------------------------------------------------------------ installation (une ligne dans pool.py)
def install():
    import pool_density_props as D, pool_props as P
    for n in ('ring_stack', 'board_bin', 'mat_stack', 'barrier', 'planter', 'crate_cube', 'palm_pot', 'sign_board', 'toy_duck', 'toy_turtle', 'toy_whale',
              'beach_ball', 'ring_pile', 'board_rack', 'bench2', 'bin2', 'noodles'):
        setattr(D, n, globals()[n])
    for n in ('gully', 'mop_bucket', 'pa_stack', 'easel_board', 'cone', 'barrel', 'trash_bin', 'lawn_chair', 'cooler', 'folding_table', 'cable_ramp', 'lane_reel',
              'wetfloor_sign', 'bench', 'lifebuoy'):
        setattr(P, n, globals()[n])
    global ATLAS
    st = pool_lib.RNG.getstate(); ATLAS = Atlas(); ATLAS.planning = True
    try:
        for n in ('ring_stack', 'board_bin', 'mat_stack', 'barrier', 'crate_cube', 'palm_pot', 'sign_board', 'toy_duck', 'toy_turtle', 'toy_whale', 'beach_ball', 'ring_pile', 'board_rack', 'bench2', 'bin2', 'noodles'): globals()[n]()
        planter(0.55, 1.4); planter(0.45, 1.2); z = (0, 0, 0)
        gully(z, 0); mop_bucket(z, 0); pa_stack(z, 0); easel_board(z, 0); cone('c', z); barrel('b', z); trash_bin('t', z); lawn_chair('l', z, 0); cooler(z, 0); folding_table(z, 0)
        cable_ramp(z, 0); lane_reel(z, 0); wetfloor_sign(z, 0); bench(z, 0); lifebuoy('b', z, z)
    finally: pool_lib.RNG.setstate(st)
    global ACC_H
    reqs = ATLAS.reqs; ATLAS = Atlas(); ATLAS.reqs = reqs; h = ATLAS.make_plan(); ACC_H = max(64, int(math.ceil(h / 64.0)) * 64)
    print('acc : %d patches planifies, hauteur %d' % (len(reqs), h))
