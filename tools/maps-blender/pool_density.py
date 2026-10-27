"""Piscine #13, lot « densite du decor » : 3 niveaux de densite (D1 respire, D2 fourni, D3 plein de vie) en COUCHES ADDITIVES
sur la scene de la piscine au style B (tex-cartoon-test/B), rendus sous les memes cameras que le reste du test.
Nouveau fichier : pool.py, pool_props.py, pool_lib.py et tex_cartoon_test.py ne sont ni modifies ni relances en ecriture (ils sont lus et executes en memoire).
Lancer (depuis ce dossier) :
  blender -b --factory-startup --python pool_density.py -- tex                       # ecrit la feuille de textures density.png (style B)
  blender -b --factory-startup --python pool_density.py -- render D2 [--fast] [eco=0]  # rend AVANT | D1 | D2 | D3 (une scene par processus) + stats
  blender -b --factory-startup --python pool_density.py -- stats D3 eco=0            # compte seulement (triangles, props, instances, appels de dessin)
  blender -b --factory-startup --python pool_density.py -- top D2                    # vue de dessus de controle (hors depot)
Sorties : reports/arenes-v1/style/rendus-densite/<niveau>/{combat1,combat3,affiche}_{1600,832x384}.png, masque_heros.png, stats_eco<0|1>.json
« eco » = les economies de triangles (immeubles du fond en volumes simples sans faces dos au bassin, ciel et margelle simplifies, cylindres et spheres plafonnes).
Option pal=B1 (defaut) ou pal=B2 : palette des textures de la piscine (tex-cartoon-test/<pal>).
Convention des niveaux : D1 = AVANT + couche 1 ; D2 = D1 + couche 2 ; D3 = D2 + couche 3. AVANT = scene du style B sans couche.
"""
import bpy, bmesh, os, sys, json, math, random, time, shutil
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
if HERE not in sys.path: sys.path.insert(0, HERE)
TEXOUT = os.path.join(HERE, 'tex-cartoon-test'); DENS_DIR = os.path.join(HERE, 'tex-densite')
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'style', 'rendus-densite')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'tex'
TAG = next((a for a in argv if a in ('AVANT', 'D1', 'D2', 'D3')), 'D1')
ECO = 0 if 'eco=0' in argv else 1
FAST = '--fast' in argv

# ------------------------------------------------------------------ outils de dessin de tex_cartoon_test (lus en memoire, sans sa fonction main)
def load_src(fname):
    path = os.path.join(HERE, fname); src = open(path, encoding='utf8').read().rsplit('\nmain()', 1)[0]
    ns = {'__file__': path, '__name__': fname[:-3] + '_exec'}; exec(compile(src, fname, 'exec'), ns); return ns
T = load_src('tex_cartoon_test.py')
PAL_NAME = next((a.split('=')[1] for a in argv if a.startswith('pal=')), 'B1')      # palette sans rose de tex_cartoon_test (B1 aqua classique ou B2 accents chauds)
T['use_palette'](PAL_NAME)
Cv, tones, INK, cov, zone, fillsd = T['Cv'], T['tones'], T['INK'], T['cov'], T['zone'], T['fillsd']
disc, star, rect, pill, diag_stripes, sd_rbox, hexc, H0 = T['disc'], T['star'], T['rect'], T['pill'], T['diag_stripes'], T['sd_rbox'], T['hexc'], T['H']
CELL = 256

# ------------------------------------------------------------------ palette de la couche (herite de la palette B de tex_cartoon_test quand elle a la cle ; ni rose ni violet)
def hp(k, d): return H0.get(k, d)
P = dict(teal=hp('teal', '#2FB5B0'), tealL=hp('tealL', '#7ED6CF'), tealD=hp('tealD', '#146F6D'), yellow=hp('yellow', '#FFC93C'), yellowL=hp('yellowL', '#FFD166'),
         navy=hp('navy', '#2B2F7F'), navyD=hp('navyD', '#1E2A78'), cream=hp('cream', '#F6E4B0'), white='#FFFFFF',
         sky='#43B3F0', skyD='#1E79C8', amber='#F2A516', green='#49B265', greenL='#A8D94B', greenD='#2E8050', wood='#D49A58', woodD='#9A6532', sand='#EBCB8B',
         sandL='#F6E4B0', mintW='#9FE3C0', skyW='#9CD3F0', sandW='#F0D49A')

def band(c, col):
    hi, base, sh = tones(col); c.fill(base); c.paint(cov(c.yy - 70), hi); c.paint(cov(196 - c.yy), sh); return hi, base, sh

def stripes(c, col2, n=4, w=0.5, ink=3.0):
    P_ = CELL / n; t = c.xx % P_; d = np.abs(t - P_ / 2) - P_ * w / 2
    c.paint(cov(d - ink), INK); c.paint(cov(d), tones(col2)[1])

def cell_stripe(a, b):
    c = Cv(CELL); band(c, a); stripes(c, b); return c.img

def cell_dots(base, dot, rng, k=7):
    c = Cv(CELL); band(c, base)
    for q in range(k): disc(c, 'B', rng.uniform(30, 226), rng.uniform(30, 226), rng.uniform(14, 28), dot, ink_w=3.5)
    return c.img

def cell_stars(base, st, dt, rng):
    c = Cv(CELL); band(c, base)
    star(c, 'B', 70 + rng.uniform(-10, 10), 76, 44, st, ink_w=4.0); star(c, 'B', 186, 150, 36, st, ink_w=4.0); star(c, 'B', 76, 196, 22, dt, ink_w=3.0)
    disc(c, 'B', 200, 52, 17, dt, ink_w=3.5); disc(c, 'B', 140, 226, 12, st, ink_w=3.0)
    return c.img

def cell_leaf(rng):
    c = Cv(CELL); band(c, P['green'])
    for q, (x, y, r) in enumerate(((60, 66, 40), (178, 60, 34), (120, 150, 46), (206, 190, 32), (46, 204, 34))):
        disc(c, 'B', x, y, r, P['greenL'] if q % 2 else P['greenD'], ink_w=3.5)
    disc(c, 'B', 140, 228, 14, P['yellowL'], ink_w=3.0); disc(c, 'B', 22, 128, 11, P['yellowL'], ink_w=3.0)
    return c.img

def cell_wood():
    c = Cv(CELL); hi, base, sh = band(c, P['wood'])
    for k in range(5):
        y = k * 51.2; c.rbox(-4, y - 2.5, CELL + 4, y + 2.5, 0, INK)
    for (x, y) in ((70, 26), (190, 128), (110, 204)): disc(c, 'B', x, y, 8, P['woodD'], ink_w=2.5)
    return c.img

def cell_vend():
    c = Cv(CELL); band(c, P['teal'])
    c.rbox(30, 30, 160, 200, 8, INK); c.rbox(36, 36, 154, 194, 5, hexc(P['navyD']))
    cols = (P['yellow'], P['sky'], P['greenL'], P['white'])
    for r_ in range(3):
        for q in range(3): rect(c, 'B', 44 + q * 36, 44 + r_ * 50, 70 + q * 36, 84 + r_ * 50, cols[(q + r_) % 4], r=5, ink_w=2.5)
    c.rbox(176, 36, 236, 100, 8, INK); c.rbox(182, 42, 230, 94, 5, hexc(P['yellow'])); disc(c, 'B', 206, 68, 14, P['white'], ink_w=3.0)
    c.rbox(176, 124, 236, 196, 8, INK); c.rbox(182, 130, 230, 190, 5, hexc(P['yellowL']))
    c.rbox(-4, 214, CELL + 4, 222, 0, INK)
    return c.img

def cell_sign(kind):
    c = Cv(CELL); c.fill(INK); face = P['cream'] if kind == 'swim' else P['yellow']
    c.rbox(14, 14, 242, 242, 26, hexc(face)); hi, base, sh = tones(face); c.paint(cov(sd_rbox(c.xx, c.yy, 14, 14, 242, 242, 26)) * cov(c.yy - 80), hi)
    c.rbox(30, 30, 226, 226, 16, INK); c.rbox(36, 36, 220, 220, 11, hexc(face))
    if kind == 'swim':
        disc(c, 'B', 176, 78, 28, P['yellow'], ink_w=3.5)
        for k in range(3):
            yy = 140 + k * 26; xs_ = np.arange(CELL, dtype=np.float32) + 0.5; wv = yy + 8 * np.sin(c.xx / 18.0)
            c.paint(cov(np.abs(c.yy - wv) - 6) * cov(sd_rbox(c.xx, c.yy, 46, 46, 210, 210, 6)), hexc(P['teal']))
    else:
        star(c, 'B', 128, 128, 70, P['navy'], ink_w=4.0)
    return c.img

def cell_house(col, accent):
    c = Cv(CELL); hi, base, sh = band(c, col)
    c.rbox(-4, 196, CELL + 4, 204, 0, INK)
    c.rbox(62, 50, 194, 176, 12, INK); c.rbox(68, 56, 188, 170, 8, hexc(P['cream'])); c.rbox(76, 64, 180, 162, 6, INK); c.rbox(82, 70, 174, 156, 4, hexc(P['navyD']))
    c.poly([(86, 156), (106, 156), (146, 70), (126, 70)], hexc('#3B4DB8')); c.rbox(124, 66, 132, 160, 0, INK); c.rbox(80, 110, 176, 117, 0, INK)
    c.rbox(56, 168, 200, 186, 5, INK); c.rbox(61, 172, 195, 182, 3, hexc(accent))
    disc(c, 'B', 36, 40, 12, P['yellowL'], ink_w=2.5); disc(c, 'B', 220, 30, 9, P['white'], ink_w=2.5)
    return c.img

DENS = {}      # nom -> [x, y, w, h] dans density.png
def paint_density():
    rng = np.random.default_rng(909); zone('near'); import random as _r; r2 = _r.Random(909)
    cells = [('d_teal_stripe', cell_stripe(P['teal'], P['cream'])), ('d_yellow_stripe', cell_stripe(P['yellow'], P['amber'])), ('d_blue_stripe', cell_stripe(P['sky'], P['cream'])),
             ('d_sand_stripe', None), ('d_sky_dots', cell_dots(P['sky'], P['white'], r2)), ('d_yellow_dots', cell_dots(P['yellow'], P['white'], r2)),
             ('d_cream_stars', cell_stars(P['cream'], P['teal'], P['yellow'], r2)), ('d_navy_stars', cell_stars(P['navy'], P['yellow'], P['white'], r2)),
             ('d_leaf', cell_leaf(r2)), ('d_wood', cell_wood()), ('d_vend', cell_vend()), ('d_sign_swim', cell_sign('swim')), ('d_sign_star', cell_sign('star')),
             ('d_house_sand', cell_house(P['sandW'], P['teal'])), ('d_house_mint', cell_house(P['mintW'], P['yellow'])), ('d_house_sky', cell_house(P['skyW'], P['teal']))]
    c = Cv(CELL); band(c, P['sand']); diag_stripes(c, 'B', np.ones((CELL, CELL), np.float32), P['navy'], P=84, w=34); cells[3] = ('d_sand_stripe', c.img)
    sheet = np.zeros((1024, 1024, 4), np.float32); sheet[..., 3] = 1
    for i, (nm, im) in enumerate(cells):
        x, y = (i % 4) * CELL, (i // 4) * CELL; sheet[y:y + CELL, x:x + CELL, :3] = im; sheet[y:y + CELL, x:x + CELL, 3] = 1; DENS[nm] = [x, y, CELL, CELL]
    os.makedirs(DENS_DIR, exist_ok=True); T['save_png'](os.path.join(DENS_DIR, 'density.png'), sheet)
    json.dump(DENS, open(os.path.join(DENS_DIR, 'layout.json'), 'w'), indent=1)

# ------------------------------------------------------------------ scene : pool.py en memoire + style B
def load_pool():
    path = os.path.join(HERE, 'pool.py'); src = open(path, encoding='utf8').read().rsplit('\nmain()', 1)[0]
    ns = {'__file__': path, '__name__': 'pool_exec'}; exec(compile(src, 'pool.py', 'exec'), ns); return ns

def install_dens():
    import pool_lib
    DENS.update(json.load(open(os.path.join(DENS_DIR, 'layout.json')))); pool_lib.IMGSIZE['dens'] = 1024
    for k, v in (('glow_sun', ('#FFE066', 7.0)), ('glow_teal', ('#5FF0E0', 5.0))): pool_lib.GLOWS[k] = v
    if not hasattr(pool_lib, '_orig_resolve'):
        pool_lib._orig_resolve = pool_lib.resolve; pool_lib._orig_get_mat = pool_lib.get_mat
    def my_resolve(surf):
        if surf in DENS: return 'dens', DENS[surf]
        return pool_lib._orig_resolve(surf)
    def my_get_mat(key):
        if key == 'dens':
            if 'dens' in pool_lib.MATS: return pool_lib.MATS['dens']
            m = bpy.data.materials.new('M_dens'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); tx = nt.nodes.new('ShaderNodeTexImage')
            tx.image = bpy.data.images.load(os.path.join(DENS_DIR, 'density.png')); tx.interpolation = 'Linear'; bs.inputs['Roughness'].default_value = 0.88
            for n in ('Specular IOR Level', 'Specular'):
                if n in bs.inputs: bs.inputs[n].default_value = 0.18
            nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], out.inputs[0]); pool_lib.MATS['dens'] = m; return m
        return pool_lib._orig_get_mat(key)
    pool_lib.resolve = my_resolve; pool_lib.get_mat = my_get_mat

# ------------------------------------------------------------------ economies (volumes simples, plafonds de segments) : actives avec eco=1
def building_lite(A, cx, cy, w, d, h, ang, rng, kind, lit=0.4, front_door=False):
    """Immeuble du fond en volume simple : une facade texturee par module de 4 m, SANS les faces qui tournent le dos au bassin,
    un toit plat et une seule corniche ; plus de parapets, gouttieres, descentes, cheminees ni antennes (l'encre et la fenetre sont dans la texture)."""
    import pool_props
    V = pool_props.V; PI = math.pi
    fac = ['fac_brick', 'fac_plaster', 'fac_block', 'fac_stucco'][kind % 4]
    nz = max(1, int(round(h / 4))); h = nz * 4.0
    ca, sa = math.cos(ang), math.sin(ang)
    def Tt(lx, ly, lz): return V(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, lz)
    faces = [((0, -1), w, (-w / 2, -d / 2), (1, 0)), ((1, 0), d, (w / 2, -d / 2), (0, 1)), ((0, 1), w, (w / 2, d / 2), (-1, 0)), ((-1, 0), d, (-w / 2, d / 2), (0, -1))]
    dist = math.hypot(cx, cy) + 1e-6
    for fi, (n, L, o, r) in enumerate(faces):
        nw = (n[0] * ca - n[1] * sa, n[0] * sa + n[1] * ca)
        if (nw[0] * -cx + nw[1] * -cy) / dist < -0.35: continue                  # face tournee vers l'exterieur : jamais vue depuis le bassin
        nm = int(math.ceil(L / 4.0 - 1e-6))
        for fl in range(nz):
            for m in range(nm):
                u0 = m * 4.0; u1 = min(L, u0 + 4.0); uf = (u1 - u0) / 4.0
                cell = 'shutter' if (fl == 0 and fi == 0 and m == 0 and front_door) else fac
                p0 = Tt(o[0] + r[0] * u0, o[1] + r[1] * u0, fl * 4.0); p1 = Tt(o[0] + r[0] * u1, o[1] + r[1] * u1, fl * 4.0)
                A.quad_uv([p0, p1, V(p1.x, p1.y, fl * 4.0 + 4.0), V(p0.x, p0.y, fl * 4.0 + 4.0)], cell, [(0, 1), (uf, 1), (uf, 0), (0, 0)])
                if uf >= 0.99 and cell != 'shutter' and rng.random() < lit:
                    c = Tt(o[0] + r[0] * (u0 + 2.0), o[1] + r[1] * (u0 + 2.0), fl * 4.0 + 2.2); nl = Tt(n[0] * 0.03, n[1] * 0.03, 0) - Tt(0, 0, 0)
                    t1 = V(r[0] * ca - r[1] * sa, r[0] * sa + r[1] * ca, 0); cc = c + nl
                    A.poly([cc - t1 * 0.62 - V(0, 0, 0.7), cc + t1 * 0.62 - V(0, 0, 0.7), cc + t1 * 0.62 + V(0, 0, 0.7), cc - t1 * 0.62 + V(0, 0, 0.7)], 'glow_win', double=False)
    roof = 'roof_tiles' if kind % 2 else 'roof_tar'
    A.tilequad([Tt(-w / 2, -d / 2, h), Tt(w / 2, -d / 2, h), Tt(w / 2, d / 2, h), Tt(-w / 2, d / 2, h)], roof, 1.0, 1.0, 0, False)
    A.box((w + 0.3, d + 0.3, 0.5), Tt(0, 0, h + 0.1), 'concrete_b', rot=(0, 0, ang))

def apply_eco_before():
    import pool_lib, pool_props
    pool_props.building = building_lite
    if not hasattr(pool_lib.Acc, '_cyl0'): pool_lib.Acc._cyl0 = pool_lib.Acc.cyl; pool_lib.Acc._sph0 = pool_lib.Acc.sphere; pool_lib.Acc._tube0 = pool_lib.Acc.tube
    def cyl(self, r1, r2, h, loc, surf, rot=(0, 0, 0), seg=14, caps=True, density=1.0, cap_surf=None):
        r = max(r1, r2); seg = max(6, min(seg, 10 if r >= 0.25 else (8 if r >= 0.1 else 6)))
        return pool_lib.Acc._cyl0(self, r1, r2, h, loc, surf, rot=rot, seg=seg, caps=caps, density=density, cap_surf=cap_surf)
    def sphere(self, radii, loc, surf, rot=(0, 0, 0), seg=14, rings=9, density=1.0):
        r = max(radii) if isinstance(radii, (tuple, list)) else radii
        s_, g_ = (4, 2) if r < 0.08 else ((6, 4) if r < 0.15 else ((8, 5) if r < 0.45 else ((10, 6) if r < 1.5 else (12, 7))))
        return pool_lib.Acc._sph0(self, radii, loc, surf, rot=rot, seg=min(seg, s_), rings=min(rings, g_), density=density)
    def tube(self, a, b, r, surf, seg=6, caps=True, r2=None, density=1.0):
        seg = 4 if r < 0.035 else min(seg, 5 if r < 0.1 else 8)
        return pool_lib.Acc._tube0(self, a, b, r, surf, seg=seg, caps=caps and r >= 0.035, r2=r2, density=density)
    pool_lib.Acc.cyl = cyl; pool_lib.Acc.sphere = sphere; pool_lib.Acc.tube = tube

def restore_eco():
    import pool_lib
    if hasattr(pool_lib.Acc, '_cyl0'): pool_lib.Acc.cyl = pool_lib.Acc._cyl0; pool_lib.Acc.sphere = pool_lib.Acc._sph0; pool_lib.Acc.tube = pool_lib.Acc._tube0

def apply_eco_after(ns):
    """Ciel : 24 x 14 segments au lieu de 48 x 32 (texture equirectangulaire, aucune difference de rendu) ; margelle : sans biseau (le contour fait le travail)."""
    import pool_lib
    o = bpy.data.objects.get('static_skydome')
    if o: bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new('skydome'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=320)
    uvl = bm.loops.layers.uv.new('UVMap'); R = 320.0
    for f in bm.faces:
        us = []
        for l in f.loops:
            c = l.vert.co; u = 0.5 + math.atan2(c.y, c.x) / (2 * math.pi); v = 0.5 + math.asin(max(-1, min(1, c.z / R))) / math.pi; l[uvl].uv = (u, v); us.append(u)
        if max(us) - min(us) > 0.5:
            for l in f.loops:
                if l[uvl].uv[0] < 0.5: l[uvl].uv = (l[uvl].uv[0] + 1.0, l[uvl].uv[1])
    bm.to_mesh(me); bm.free(); me.materials.append(pool_lib.get_mat('sky'))
    ob = bpy.data.objects.new('static_skydome', me); pool_lib.collection('Static').objects.link(ob)
    try: ob.visible_shadow = False
    except Exception: pass
    c = bpy.data.objects.get('static_coping')
    if c: c.modifiers.clear()

def strip_thin_outlines():
    """Economie : un contour d'encre de 3 cm ou moins (a l'echelle de l'objet) fait moins de 1,3 px a 12 m sur un ecran de 832 x 384 : on supprime la coque (elle double les triangles).
    Les contours epais (>= 3,5 cm : accessoires de combat, couvertures, geants) restent."""
    n = 0
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        for m in list(o.modifiers):
            if m.type == 'SOLIDIFY' and m.thickness * max(abs(o.scale[0]), 1e-6) <= 0.031: o.modifiers.remove(m); n += 1
    return n

# ------------------------------------------------------------------ preparation de la scene (identique a render_set de tex_cartoon_test pour le style B)
def prepare(ns, eco):
    import pool_lib
    tex = os.path.join(TEXOUT, PAL_NAME)
    pool_lib.TEX = tex; pool_lib.LAY.clear(); pool_lib.LAY.update(json.load(open(os.path.join(tex, 'layout.json'))))
    pool_lib.ALIAS.pop('plaster_b', None); pool_lib.ALIAS.pop('gravel', None); pool_lib.ALIAS.pop('navy', None); pool_lib.ALIAS['plaster_b'] = 'plaster_a'
    if not hasattr(pool_lib, '_orig_tq_call'): pool_lib._orig_tq_call = pool_lib.Acc.tilequad
    def tq(self, pts, surf, u_len=1.0, v_len=1.0, rot90=0, flip=False, lat=None):
        if surf == 'navy' and u_len < v_len * 0.5: surf = 'navy_t'
        if surf.startswith('tile_') and len(pts) == 4:
            nz = abs((pts[1] - pts[0]).cross(pts[3] - pts[0]).normalized().z)
            if nz < 0.5: surf = 'wall_t'
        return pool_lib._orig_tq_call(self, pts, surf, u_len, v_len, rot90, flip, lat)
    pool_lib.Acc.tilequad = tq
    install_dens()
    pool_lib.RNG.seed(13); ns['RNG'].seed(13)
    if eco: apply_eco_before()
    ns['clear'](); bpy.context.scene.unit_settings.system = 'METRIC'
    ns['build_terrain'](); ns['build_coping'](); ns['build_lights'](); ns['build_sky'](); T['light_v2'](ns)
    ns['pool_props'].build_all()
    o = bpy.data.objects.get('static_floor_decals')
    if o: o.hide_render = True
    if eco: apply_eco_after(ns)

# ------------------------------------------------------------------ couches
def layers(level):
    import pool_density_props as D
    k = int(level[1]); R = random.Random(2610)
    mk, dup, V, PI = D.mk, D.dup, D.V, math.pi
    lv = 'D1'
    # ---------------- couche 1 (D1) : sol de combat (6 couverts bas, 2 hauts), couronne (10 props), 2 plans de fond
    mk(D.ring_stack(), 'cover_rings', -0.2, 2.8, 0.3, kind='phys', mass=30, zone='Z0', level=lv)
    mk(D.board_bin(), 'cover_boards', 2.7, -5.4, -0.2, kind='phys', mass=35, zone='Z0', level=lv)
    mk(D.mat_stack(), 'cover_mats', 12.0, 2.0, 0.2, kind='phys', mass=40, zone='Z0', level=lv)
    mk(D.barrier(), 'cover_barrier', 7.0, 5.9, 0.2, kind='phys', mass=80, zone='Z0', level=lv)
    mk(D.planter(), 'cover_planter', -0.6, -3.0, 0.1, kind='phys', mass=25, zone='Z0', level=lv)
    mk(D.crate_cube(), 'cover_crate', 11.4, -6.2, 0.3, kind='phys', mass=20, zone='Z0', level=lv)
    mk(D.palm_pot(), 'high_palm', 11.8, 6.3, 0.0, kind='phys', mass=60, zone='Z0', level=lv)
    mk(D.sign_board(), 'high_board', -1.5, -6.4, PI / 2, kind='phys', mass=50, zone='Z0', level=lv)
    para = mk(D.parasol('d_yellow_dots', 'd_cream_stars'), 'parasol', -11.8, -9.4, 0.0, zone='Z1', level=lv)
    dup(para, -5.5, 9.7, 1.0)
    rp = mk(D.ring_pile(), 'ring_pile', 3.5, -9.2, 0.4, kind='phys', mass=2, zone='Z1', level=lv)
    mk(D.board_rack(), 'board_rack', 7.0, -9.7, PI, kind='phys', mass=10, zone='Z1', level=lv)
    mk(D.vending(), 'vending', 9.4, 10.0, PI, zone='Z1', level=lv)
    pl = mk(D.planter(0.45, 1.2), 'planter_beach', -8.0, -10.2, 0.0, kind='phys', mass=20, zone='Z1', level=lv)
    dup(pl, 4.2, 10.2, PI)
    duck = mk(D.toy_duck(), 'toy_duck', -0.2, -9.1, 0.5, kind='phys', mass=1, zone='Z1', level=lv)
    mk(D.sign_post(), 'sign_swim', 12.0, 8.9, PI * 0.9, zone='Z1', level=lv)
    tw = mk(D.towel('d_teal_stripe'), 'towel', -4.4, 8.8, 0.3, zone='Z1', level=lv, outline=0.02)
    dup(tw, -3.6, 9.3, 1.1); dup(tw, 5.6, -8.5, 2.0)
    gar = D.garland(V(-16.0, 10.2, 2.7), V(16.0, 10.2, 2.7), 0.9, 30); mk(gar, 'garland_s', 0, 0, y=0.0, outline=0.0, zone='Z1', level=lv)
    ## plans de fond
    trees = D.tree(); tr = None
    for i, y in enumerate(range(-12, 14, 5)):
        if tr is None: tr = mk(trees, 'tree', 21.5, -y, R.uniform(0, 6), outline=0.0, zone='Z2', level=lv, scale=R.uniform(0.9, 1.15))
        else: dup(tr, 21.5, -y + R.uniform(-0.6, 0.6), R.uniform(0, 6), scale=R.uniform(0.85, 1.2))
    hb = D.hedge_block(); hbo = None
    for i, y in enumerate(range(-14, 15, 3)):
        if hbo is None: hbo = mk(hb, 'hedge', 19.8, -y, PI / 2, outline=0.0, zone='Z2', level=lv)
        else: dup(hbo, 19.8, -y, PI / 2)
    faces = ['d_house_sand', 'd_house_mint', 'd_house_sky']
    for i, y in enumerate(range(-42, 43, 14)):
        w, d, h = R.choice(((8, 9, 8), (9, 8, 12), (10, 9, 8), (8, 8, 12)))
        mk(D.house(w, d, h, faces[i % 3], roof='roof_tiles' if i % 2 else 'roof_tar', rng=R, chimney=(i % 3 == 0)), 'house_a%d' % i, 46 + R.uniform(-2, 2), -y, PI / 2 + R.uniform(-0.1, 0.1), outline=0.0, zone='Z2', level=lv)
    if k < 2: return
    # ---------------- couche 2 (D2) : couronne dense (+20 props), 2 plans de fond de plus (4 au total)
    lv = 'D2'
    for (x, z, a) in ((-9.0, -9.9, 0.4), (3.0, 9.9, 0.0), (13.5, -9.8, 0.8)): dup(para, x, z, a)
    rp2 = dup(rp, 14.6, 3.2, 1.0); dup(rp, -12.6, -6.2, 2.0)
    mk(D.board_rack(), 'board_rack2', -13.7, 3.4, 0.0, kind='phys', mass=10, zone='Z1', level=lv)
    mk(D.bench2(), 'bench2', 6.8, 10.5, PI, kind='phys', mass=25, zone='Z1', level=lv)
    mk(D.bin2(), 'bin_a', 11.0, 10.4, 0.0, kind='phys', mass=8, zone='Z1', level=lv)
    mk(D.bin2(), 'bin_b', -1.9, -10.2, 0.0, kind='phys', mass=8, zone='Z1', level=lv)
    dup(pl, -4.2, -10.3, 0.0); dup(pl, 8.8, -10.3, 0.0); dup(pl, 15.0, 10.2, PI)
    mk(D.toy_turtle(), 'toy_turtle', 12.4, -8.3, 0.8, kind='phys', mass=1, zone='Z1', level=lv)
    mk(D.toy_whale(), 'toy_whale', -13.4, -8.4, 0.3, kind='phys', mass=2, zone='Z1', level=lv)
    dup(duck, 16.0, 7.3, 2.2)
    mk(D.noodles(), 'noodles', -8.4, 10.2, 0.0, kind='phys', mass=5, zone='Z1', level=lv);
    sp = mk(D.sign_post('d_sign_star', 0.8, 0.8), 'sign_star', -13.0, -10.3, 0.2, zone='Z1', level=lv)
    dup(sp, 15.8, -6.0, 1.9)
    mk(D.sign_post('d_sign_swim', 0.8, 0.5, 1.4), 'sign_swim2', -16.4, 6.0, 1.6, zone='Z1', level=lv)
    tw2 = dup(tw, -11.0, -8.4, 0.0); tw3 = dup(tw, 12.0, 9.6, 0.6)
    mk(D.towel('d_sky_dots', True), 'towel_roll', 3.4, 8.9, 0.4, zone='Z1', level=lv, outline=0.02);
    mk(D.towel_line((-3.5, 10.0, 0), (1.0, 10.0, 0)), 'towel_line', 0, 0, y=0.0, outline=0.0, zone='Z1', level=lv)
    gar2 = D.garland(V(-17.0, -10.5, 3.2), V(17.0, -10.5, 3.2), 1.0, 34); mk(gar2, 'garland_n', 0, 0, y=0.0, outline=0.0, zone='Z1', level=lv)
    ## plans de fond 2 et 4
    bb = D.billboard(); b0 = mk(bb, 'billboard', 34, 15.0, -PI / 2, outline=0.0, zone='Z2', level=lv)
    mk(D.billboard(7.0, 3.0, 8.0, 'd_navy_stars'), 'billboard2', 38, -17.0, -PI / 2, outline=0.0, zone='Z2', level=lv)
    mk(D.pylon_sign(), 'pylon', 30.0, -12.5, -PI / 2, outline=0.0, zone='Z2', level=lv)
    mk(D.pylon_sign(18.0), 'pylon2', 41.0, 14.5, -PI / 2 + 0.2, outline=0.0, zone='Z2', level=lv)
    for i, y in enumerate(range(-56, 57, 14)):
        w, d, h = R.choice(((9, 9, 12), (10, 9, 16), (8, 10, 12), (11, 9, 8)))
        mk(D.house(w, d, h, faces[(i + 1) % 3], roof='roof_tiles' if i % 2 == 0 else 'roof_tar', rng=R), 'house_b%d' % i, 62 + R.uniform(-3, 3), -(y + 7), PI / 2 + R.uniform(-0.12, 0.12), outline=0.0, zone='Z2', level=lv)
    mk(D.water_tower(), 'water_tower_big', 88.0, -20.0, 0.0, outline=0.0, zone='Z2', level=lv)
    for i, (x, y, w, h, f) in enumerate(((84, -30, 14, 40, 'd_house_sky'), (100, -8, 12, 52, 'd_house_mint'), (96, 46, 15, 36, 'd_house_sand'), (110, -48, 14, 44, 'd_house_sky'))):
        mk(D.tower_block(w, 12, h, f), 'tower%d' % i, x, -y, PI / 2, outline=0.0, zone='Z2', level=lv)
    mk(D.hill(60, 16), 'hill_a', 130, 10, outline=0.0, zone='Z2', level=lv, y=-4); mk(D.hill(50, 12), 'hill_b', 125, -55, outline=0.0, zone='Z2', level=lv, y=-4)
    if k < 3: return
    # ---------------- couche 3 (D3) : jouets geants, bannieres, guirlandes, foule caricaturale, grande roue, lumiere
    lv = 'D3'
    for o in [o for o in bpy.data.objects if o.name.startswith(('static_tree', 'static_hedge')) and abs(o.location.y) < 10.5]: bpy.data.objects.remove(o, do_unlink=True)      # les geants remplacent la file d'arbres
    dup(duck, 20.6, -9.0, PI, scale=4.6, zone='Z2', level=lv)
    mk(D.beach_ball(), 'beach_ball_giant', 20.4, 7.2, 0.0, kind='static', outline=0.07, zone='Z2', level=lv, scale=3.4)
    dup(next(o for o in bpy.data.objects if o.name.startswith('phys_toy_whale')), 20.6, 0.0, PI / 2, scale=4.8, zone='Z2', level=lv)
    dup(next(o for o in bpy.data.objects if o.name.startswith('phys_toy_turtle')), 20.6, 11.8, PI, scale=3.4, zone='Z2', level=lv)
    bn = D.banner(); bo = mk(bn, 'banner', 17.2, -4.2, PI / 2, outline=0.0, zone='Z1', level=lv)
    for (x, z, a) in ((17.2, 4.4, PI / 2), (17.2, -9.2, PI / 2), (17.2, 9.2, PI / 2)): dup(bo, x, z, a)
    for x in (-15.0, -7.5, 0.0, 7.5, 15.0): dup(bo, x, -10.7, 0.0, y=0.0)
    gar3 = D.garland(V(-17.0, 9.0, 3.9), V(-17.0, -9.0, 3.9), 0.7, 22); mk(gar3, 'garland_w', 0, 0, y=0.0, outline=0.0, zone='Z1', level=lv)
    gar4 = D.garland(V(17.0, 9.0, 3.9), V(17.0, -9.0, 3.9), 0.7, 22); mk(gar4, 'garland_e', 0, 0, y=0.0, outline=0.0, zone='Z1', level=lv)
    gar5 = D.garland(V(-17.5, 10.8, 5.0), V(17.5, -10.8, 5.0), 1.6, 26); mk(gar5, 'garland_x', 0, 0, y=0.0, outline=0.0, zone='Z1', level=lv)
    D.build_fans_extra(lv, 20)
    mk(D.ferris_wheel(), 'ferris_wheel', 70.0, 18.0, 0.0, outline=0.0, zone='Z2', level=lv)
    mk(D.pylon_sign(11.0), 'pylon3', 28.0, 7.0, -PI / 2 - 0.3, outline=0.0, zone='Z2', level=lv)
    mk(D.billboard(9.0, 3.4, 9.0, 'd_navy_stars'), 'billboard3', 52.0, -6.0, -PI / 2, outline=0.0, zone='Z2', level=lv)

def extra_lights(level):
    if level != 'D3': return
    import pool_lib
    from pool_lib import G
    for nm, loc, col, en in (('neon_wheel', G(66, 14, 18), (0.45, 0.95, 0.9), 40000), ('neon_sign', G(28, 12, -12.5), (1.0, 0.85, 0.35), 15000), ('neon_bb', G(50, 12, -6), (0.5, 0.9, 1.0), 20000)):
        d = bpy.data.lights.new(nm, 'POINT'); d.energy = en; d.color = col; d.shadow_soft_size = 1.0; d.use_shadow = False
        ob = bpy.data.objects.new(nm, d); ob.location = loc; pool_lib.collection('Lights').objects.link(ob)

# ------------------------------------------------------------------ mesures de budget
def visible_tris(objs, per):
    """Triangles des objets entiers dont la boite englobante touche le champ de la camera de jeu (indicatif : le jeu fusionne par secteur pour que le culling serve)."""
    from bpy_extras.object_utils import world_to_camera_view
    from pool_lib import G
    res = {}
    sc = bpy.context.scene
    for nm, P, O in (('combat1', (-8.5, floor_y_(-8.5), -2.6), (8.0, floor_y_(8.0), 2.0)), ('combat3', (-3, floor_y_(-3), 4.5), (3.5, floor_y_(3.5), 6.0))):
        cam = NS['game_cam']('cam_vis_' + nm, P, O, 832, 384); tot = 0
        for o in objs:
            pts = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
            if any(p.z <= 0 for p in pts): ok = any(p.z > 0 for p in pts) and (max(p.z for p in pts) > 0)
            else:
                ok = not (max(p.x for p in pts) < 0 or min(p.x for p in pts) > 1 or max(p.y for p in pts) < 0 or min(p.y for p in pts) > 1)
            if ok: tot += per.get(o.name, 0)
        res[nm] = tot; bpy.data.objects.remove(cam, do_unlink=True)
    return res

def floor_y_(x):
    if x <= -5: return -0.6
    if x < 3: return -0.6 - 0.6 * (x + 5) / 8
    return -1.2

def level_stats(ns, level):
    import pool_density_props as D
    tris, per = ns['stats']()
    dg = bpy.context.evaluated_depsgraph_get()
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.users_collection and o.users_collection[0].name not in ('Fighters', 'Ghost')]
    new = [o for o in objs if 'level' in o.keys()]
    zt = {}; uniq = set(); uniq_tris = 0; inst = 0
    for o in new:
        t = per.get(o.name, 0); zt[o['zone']] = zt.get(o['zone'], 0) + t
        if o.data.name in uniq: inst += 1
        else: uniq.add(o.data.name); uniq_tris += t
    def mats_of(o):
        idx = {p.material_index for p in o.data.polygons}; return len(idx) + (1 if any(m.type == 'SOLIDIFY' for m in o.modifiers) else 0)
    calls_now = sum(mats_of(o) for o in objs)
    smats = set(); dyn = {}
    for o in objs:
        base = o.name.split('_')[0]
        if base in ('phys', 'break', 'move'): dyn[o.data.name] = mats_of(o)
        else:
            for p in o.data.polygons: smats.add(o.data.materials[p.material_index].name if p.material_index < len(o.data.materials) else '?')
            if any(m.type == 'SOLIDIFY' for m in o.modifiers): smats.add('M_ink')
    calls_merged = len(smats) + sum(dyn.values())
    new_props = [o for o in new if not o.name.split('_', 1)[-1].startswith(('garland', 'towel_line'))]
    shared = {}
    for o in objs: shared[o.data.name] = shared.get(o.data.name, 0) + 1
    scene_inst = sum(v - 1 for v in shared.values() if v > 1)
    vis = visible_tris(objs, per)
    kinds = {}
    for o in new:
        for m in o.data.materials:
            if not m or m.name in kinds: continue
            nodes = m.node_tree.nodes if m.node_tree else []
            kinds[m.name] = 'texture' if any(n.type == 'TEX_IMAGE' for n in nodes) else ('emissif' if any(n.type == 'EMISSION' for n in nodes) else 'aplat')
    return dict(z0=z0_occupancy(), new_materials=kinds, visible_tris=vis, tag=level, eco=ECO, triangles=tris, new_objects=len(new), new_props=len(new_props), new_instances=inst, new_unique_meshes=len(uniq), new_tris_total=sum(zt.values()), new_tris_unique=uniq_tris,
                tris_by_zone=zt, scene_instances=scene_inst, draw_calls_now=calls_now, draw_calls_merged=calls_merged, fits_80k=bool(tris <= 80000),
                biggest=sorted(per.items(), key=lambda kv: -kv[1])[:45], new_list=sorted([(o.name, o['level'], per.get(o.name, 0)) for o in new], key=lambda r: -r[2])[:60])

def z0_occupancy():
    """Sol de combat (bassin 25 x 15 m = 375 m2) : surface au sol des objets poses dedans (boites englobantes, existants compris) et plus petit passage entre deux d'entre eux."""
    rects = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or o.name.split('_')[0] not in ('phys', 'break', 'move'): continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        x0, x1 = min(v.x for v in bb), max(v.x for v in bb); y0, y1 = min(v.y for v in bb), max(v.y for v in bb); zt = max(v.z for v in bb)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if abs(cx) <= 12.4 and abs(cy) <= 7.4 and zt > 0.35 - 1.2: rects.append((o.name, x0, x1, y0, y1))
    area = sum((r[2] - r[1]) * (r[4] - r[3]) for r in rects); gaps = []
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]; dx = max(a[1] - b[2], b[1] - a[2], 0); dy = max(a[3] - b[4], b[3] - a[4], 0); gaps.append((math.hypot(dx, dy), a[0], b[0]))
    gaps.sort()
    return dict(objects=len(rects), footprint_m2=round(area, 1), free_pct=round(100 * (1 - area / 375.0), 1), tightest_gaps=[(round(g, 2), a, b) for g, a, b in gaps[:3]])

# ------------------------------------------------------------------ verification des lignes de vue (> 1,2 m entre camera et combat)
def blockers(cam_loc, targets, level):
    out = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'level' not in o.keys() or o.hide_render or 'garland' in o.name: continue      # guirlandes : fils et fanions fins, au-dessus de 3 m
        g = o.get('ground', 0.0); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        if hi.z < g + 1.2: continue
        lo.z = max(lo.z, g + 1.2); lo -= Vector((0.25, 0.25, 0)); hi += Vector((0.25, 0.25, 0))
        for t in targets:
            d = t - cam_loc; tmin, tmax = 0.0, 1.0; ok = True
            for ax in range(3):
                if abs(d[ax]) < 1e-9:
                    if cam_loc[ax] < lo[ax] or cam_loc[ax] > hi[ax]: ok = False; break
                else:
                    t1 = (lo[ax] - cam_loc[ax]) / d[ax]; t2 = (hi[ax] - cam_loc[ax]) / d[ax]
                    if t1 > t2: t1, t2 = t2, t1
                    tmin = max(tmin, t1); tmax = min(tmax, t2)
                    if tmin > tmax: ok = False; break
            if ok: out.append(o.name); break
    return out

# ------------------------------------------------------------------ rendus
def run_render(ns, level):
    from pool_lib import G
    fy = ns['fy'] if 'fy' in ns else ns['floor_y']; character = ns['character']; place_char = ns['place_char']; render = ns['render']
    C = T['CHARS_NEW']
    ns['tinted_char_mat'] = (lambda objs, tint: T['char_mat_v2'](ns, objs, tint))
    hero = character('knight', C['hero'], 1.8, 'idle'); charger = character('rogue_hooded', C['charger'], 1.65, 'run', 6)
    shooter = character('mage', C['shooter'], 1.6, 'cast', 4); heavy = character('barbarian', C['heavy'], 2.25, 'idle')
    allc = [hero, charger, shooter, heavy]
    def show(*roots):
        for r in allc: [setattr(c_, 'hide_render', r not in roots) for c_ in r.children]
    out = os.path.join(OUT, level); os.makedirs(out, exist_ok=True)
    rim = bpy.data.objects['rim_E']; report = {}
    shots = [('combat1', (-8.5, fy(-8.5), -2.6), (8.0, fy(8.0), 2.0)), ('combat3', (-3, fy(-3), 4.5), (3.5, fy(3.5), 6.0))]
    for nm, P, O in shots:
        show(hero, charger); place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
        rim.location = G(P[0] + 7.5, 3.6, P[2]); rim.rotation_euler = (Vector(G(P[0] - 1, 1.2, P[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
        c0 = ns['game_cam']('cam_' + nm, P, O, 832, 384)
        report[nm] = blockers(c0.location, [G(P[0], P[1] + 1.4, P[2]), G(O[0], O[1] + 1.4, O[2]), G((P[0] + O[0]) / 2, (P[1] + O[1]) / 2 + 1.4, (P[2] + O[2]) / 2)], level)
        for (W, H_, suf) in (((1600, 900, '_1600'), (832, 384, '_832x384')) if not FAST else ((832, 384, '_832x384'),)):
            c = ns['game_cam']('cam_%s%s' % (nm, suf), P, O, W, H_); render(c, os.path.join(out, nm + suf + '.png'), W, H_)
        if nm == 'combat1':
            sc = bpy.context.scene; keep = set(hero.children) | {hero}; saved = {o: o.hide_render for o in bpy.data.objects}
            for o in bpy.data.objects: o.hide_render = o not in keep
            ns['setup_render'](1600, 900, samples=4); sc.render.film_transparent = True; sc.camera = bpy.data.objects['cam_combat1_1600'] if 'cam_combat1_1600' in bpy.data.objects else c
            sc.render.filepath = os.path.join(out, 'masque_heros.png'); bpy.ops.render.render(write_still=True); sc.render.film_transparent = False
            for o, v in saved.items(): o.hide_render = v
    show(hero, charger, shooter, heavy)
    place_char(hero, (-9, fy(-9), 0), (9, 0)); place_char(charger, (-2.0, fy(-2.0), -2.6), (-9, 0)); place_char(shooter, (3.5, fy(3.5), 4.0), (-9, 0)); place_char(heavy, (4.5, fy(4.5), -4.2), (-9, 0))
    for (W, H_, suf) in (((1600, 900, '_1600'), (832, 384, '_832x384')) if not FAST else ((832, 384, '_832x384'),)):
        wide = ns['make_cam']('cam_affiche' + suf, G(-44, 19, 12), G(10, 0.0, -1), W, H_, 40); render(wide, os.path.join(out, 'affiche' + suf + '.png'), W, H_)
    wl = G(-44, 19, 12)
    report['affiche'] = blockers(wl, [G(-9, fy(-9) + 1.4, 0), G(4.5, fy(4.5) + 1.4, -4.2), G(3.5, fy(3.5) + 1.4, 4.0)], level)
    return report

def run_top(ns, level):
    from pool_lib import G
    scratch = os.environ.get('DENS_SCRATCH', os.path.join(os.environ.get('TEMP', '/tmp'), 'dens_top')); os.makedirs(scratch, exist_ok=True)
    top = ns['make_cam']('cam_top', G(10, 80, 0), G(10, 0, 0), 1280, 720, 40, ortho=64); top.rotation_euler = (0, 0, math.pi); top.data.clip_start = 20
    ns['render'](top, os.path.join(scratch, 'top_%s.png' % level), 1280, 720)

def main():
    global NS
    if MODE == 'tex':
        paint_density(); print('density.png ecrit', DENS_DIR); return
    ns = load_pool(); NS = ns; prepare(ns, ECO)
    lv = 'AVANT' if TAG == 'AVANT' else TAG
    if lv != 'AVANT':
        layers(TAG); extra_lights(TAG)
    if ECO: strip_thin_outlines()
    st = level_stats(ns, TAG)
    out = os.path.join(OUT, TAG); os.makedirs(out, exist_ok=True)
    if MODE == 'stats':
        json.dump(st, open(os.path.join(out, 'stats_eco%d.json' % ECO), 'w'), indent=1); print(json.dumps(st)); return
    if MODE == 'top': run_top(ns, TAG); return
    t0 = time.time(); rep = run_render(ns, TAG); st['sightline_blockers'] = rep; st['render_seconds'] = round(time.time() - t0)
    json.dump(st, open(os.path.join(out, 'stats_eco%d.json' % ECO), 'w'), indent=1); print(json.dumps(st))

main()
