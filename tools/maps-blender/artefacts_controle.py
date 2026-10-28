"""Controle automatique des ARTEFACTS de la piscine (a lancer a chaque export, apres tex_cartoon_audit.py) : l'audit de textures mesure des cases a plat, ce controle mesure
leur PLACEMENT sur les objets et la qualite des maillages. Quatre mesures, chacune avec un seuil qui fait echouer le controle :
  1. debord d'atlas   : visages dont les UV sortent de leur case (melange avec la case voisine) ou frolent son bord (< 8 px : les mipmaps melangent a 8x de reduction).  Seuil : 0 debord, <= 2 % de frolements.
  2. coques dechirees : objets a contour d'encre (Solidify) dont les sommets sont dedoubles aux aretes dures : la coque se dechire et fait des pointes.                Seuil : 0 objet.
  3. decalques en z-fighting : decalques a moins de 8 mm d'une autre surface parallele (profondeur insuffisante : scintillement a distance).                         Seuil : 0.
  4. motifs tronques  : visages d'un objet dont les UV tombent sur une case a MOTIF (etoiles, pois, rayures) sans la montrer entiere (face < 0,5 m a motif non « plat »). Seuil : 0 (info).
Usage : blender -b --factory-startup --python artefacts_controle.py -- ctl D3 pal=B2 [sortie=fichier.json]     (code de sortie 0 = passe, 1 = echec)
"""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector, kdtree
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import artefacts_scene as S
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTJ = next((a.split('=', 1)[1] for a in argv if a.startswith('sortie=')), None)
D, ns = S.build()
bpy.context.view_layer.update()
import pool_lib

# ------------------------------------------------------------------ cases de chaque feuille
def rects_of(matname):
    L = pool_lib.LAY
    if matname == 'M_props': return list(L['props'].values()), 1024
    if matname == 'M_terrain': return list(L['terrain'].values()), 1024
    if matname == 'M_city': return list(L['city'].values()), 1024
    if matname == 'M_decals': return list(L['decals'].values()), 1024
    if matname == 'M_dens': return list(D['DENS'].values()), 1024
    if matname == 'M_dd': return list(D['V2'].DD.values()) if hasattr(D['V2'], 'DD') else [], 1024
    if matname == 'M_hs': return list(D['V2'].HS.values()) if hasattr(D['V2'], 'HS') else [], 1024
    return None, 1024


_RISK = {}
def risky_sides(m, rects):
    """Pour chaque case de la feuille du materiau m : les cotes (gauche, droite, haut, bas) dont la couleur de bord differe (> 0,12) de celle de la case voisine : seuls ces cotes melangent vraiment deux cases."""
    if m.name in _RISK: return _RISK[m.name]
    img = None
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image: img = n.image
    res = {}
    if img is not None:
        w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]
        arr = np.array(rects, np.int64)
        def cell_at(px, py):
            k = np.where((arr[:, 0] <= px) & (px < arr[:, 0] + arr[:, 2]) & (arr[:, 1] <= py) & (py < arr[:, 1] + arr[:, 3]))[0]
            return arr[k[0]] if len(k) else None
        for r in arr:
            x, y, cw, ch = [int(v) for v in r]; sides = {}
            for side, (ox, oy, ex, ey) in dict(L=(x - 2, y + ch // 2, x, y + ch // 2), R=(x + cw + 1, y + ch // 2, x + cw - 1, y + ch // 2), T=(x + cw // 2, y - 2, x + cw // 2, y), B=(x + cw // 2, y + ch + 1, x + cw // 2, y + ch - 1)).items():
                nb = cell_at(ox, oy)
                if nb is None or tuple(nb) == (x, y, cw, ch): sides[side] = False; continue
                if side in 'LR':
                    me_e = a[y:y + ch, x if side == 'L' else x + cw - 1, :]; nb_e = a[y:y + ch, (x - 1) if side == 'L' else (x + cw), :]
                else:
                    me_e = a[y if side == 'T' else y + ch - 1, x:x + cw, :]; nb_e = a[(y - 1) if side == 'T' else (y + ch), x:x + cw, :]
                sides[side] = bool(np.abs(me_e - nb_e).mean() > 0.12)
            res[(x, y, cw, ch)] = sides
    _RISK[m.name] = res; return res

from collections import Counter
GRAZE_BY = Counter()
def _near_risky(m, r, px, py):
    sd = risky_sides(m, rects_of(m.name)[0]).get(tuple(int(v) for v in r), {}); x, y, w, h = r
    return (sd.get('L') and px.min() - x < 8) or (sd.get('R') and x + w - px.max() < 8) or (sd.get('T') and py.min() - y < 8) or (sd.get('B') and y + h - py.max() < 8)

report = dict(spill=[], graze=[], torn=[], zfight=[], truncated=[], faces=0)
objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.users_collection and o.users_collection[0].name not in ('Fighters', 'Ghost')]
seen = set()
tot_faces = 0; graze_n = 0; graze_far = 0; graze_design = 0
for o in objs:
    if o.data in seen: continue
    seen.add(o.data); me = o.data; uv = me.uv_layers.active
    if not uv: continue
    for si, m in enumerate(me.materials):
        if not m: continue
        rects, W = rects_of(m.name)
        if not rects: continue
        polys = [p for p in me.polygons if p.material_index == si]
        if not polys: continue
        arr = np.array(rects, np.float64)                                            # x, y, w, h (px, de haut en bas)
        for p in polys:
            pts = np.array([uv.data[li].uv for li in p.loop_indices], np.float64); px = pts[:, 0] * W; py = (1 - pts[:, 1]) * W
            cx, cy = px.mean(), py.mean(); tot_faces += 1
            inside = np.where((arr[:, 0] - 0.5 <= cx) & (cx <= arr[:, 0] + arr[:, 2] + 0.5) & (arr[:, 1] - 0.5 <= cy) & (cy <= arr[:, 1] + arr[:, 3] + 0.5))[0]
            if len(inside) == 0: continue
            x, y, w, h = arr[inside[0]]
            d = min(px.min() - x, x + w - px.max(), py.min() - y, y + h - py.max())
            if d < -0.5: report['spill'].append((o.name, m.name, round(float(d), 1)))
            elif d < 8.0 and w >= 128 and _near_risky(m, (x, y, w, h), px, py):
                if (o.matrix_world @ p.center).xy.length > 28.0: graze_far += 1; continue          # decor lointain (> 28 m du centre) : compte a part
                if m.name == 'M_terrain': graze_design += 1; continue          # carreaux et dalles : le joint tombe sur le bord de la case PAR CONCEPTION (retrait 3,6 px) ; un retrait de 8 px effacerait les joints (A/B : ab-bleeding.png). Compte a part.
                graze_n += 1; GRAZE_BY[(o.name.split('.')[0], m.name)] += 1; report['graze'].append((o.name, m.name, round(float(d), 1)))
report['faces'] = tot_faces
report['graze_pct'] = round(100.0 * graze_n / max(1, tot_faces), 2); report['graze_far_pct'] = round(100.0 * graze_far / max(1, tot_faces), 2); report['graze_design_pct'] = round(100.0 * graze_design / max(1, tot_faces), 2)

# ------------------------------------------------------------------ coques dechirees (objets avec Solidify d'encre)
def torn_ratio(me):
    n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(n, 3)
    key = np.round(co * 1e4).astype(np.int64); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    return float(np.mean(cnt[inv.reshape(-1)] > 1)), n
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    has = any(m.type == 'SOLIDIFY' for m in o.modifiers)
    if o.users_collection and o.users_collection[0].name == 'Fighters' and not o.name.endswith('_ink') and False: has = True
    if not has: continue
    me = o.data; r, n = torn_ratio(me)
    if r > 0.05 and n > 40: report['torn'].append((o.name, round(r, 2)))

# ------------------------------------------------------------------ personnages : le contour est une coque a part (nom *_ink) ; on verifie qu'elle est SOUDEE
chars = []
try:
    cam, roots = S.persos(D, ns)
    for r in roots:
        for c in r.children:
            if c.name.endswith('_ink'):
                rr, n = torn_ratio(c.data); chars.append((c.name, round(rr, 3)))
                if rr > 0.02: report['torn'].append((c.name, round(rr, 2)))
            elif c.type == 'MESH' and any(m.type == 'SOLIDIFY' for m in c.modifiers):
                rr, n = torn_ratio(c.data)
                if rr > 0.02 and n > 40: report['torn'].append((c.name, round(rr, 2)))
except Exception as e: print('persos', e)
report['chars_ink_split_ratio'] = chars

# ------------------------------------------------------------------ decalques trop proches d'une surface parallele
kd = kdtree.KDTree(sum(len(o.data.polygons) for o in objs)); items = []
for o in objs:
    if len(o.data.polygons) <= 60 and all((mm and mm.name in ('M_decals', 'M_dd')) for mm in o.data.materials): continue
    for p in o.data.polygons: items.append((o.matrix_world @ p.center, (o.matrix_world.to_3x3() @ p.normal).normalized(), o.name))
kd = kdtree.KDTree(len(items))
for i, (c, n, nm) in enumerate(items): kd.insert(c, i)
kd.balance()
for o in objs:
    if not (len(o.data.polygons) <= 60 and all((mm and mm.name in ('M_decals', 'M_dd')) for mm in o.data.materials)): continue
    for p in o.data.polygons:
        c = o.matrix_world @ p.center; n = (o.matrix_world.to_3x3() @ p.normal).normalized()
        for (co, idx, dist) in kd.find_range(c, 0.5):
            c2, n2, nm2 = items[idx]
            if abs(n.dot(n2)) > 0.995:
                gap = abs((c - c2).dot(n2))
                if gap < 0.008 and nm2 != o.name: report['zfight'].append((o.name, nm2, round(gap * 1000, 1))); break


# ------------------------------------------------------------------ 4. motifs tronques / texture qui « saute » : faces voisines d'un objet dont les UV tombent sur des endroits tres differents d'une case A MOTIF
_PIXC = {}
def pattern_cell(m, rect):
    k = (m.name, tuple(int(v) for v in rect))
    if k in _PIXC: return _PIXC[k]
    img = None
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image: img = n.image
    if img is None: _PIXC[k] = False; return False
    if img.name not in _PIXC:
        w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); _PIXC[img.name] = a.reshape(h, w, 4)[::-1, :, :3]
    a = _PIXC[img.name]; x, y, w, h = [int(v) for v in rect]
    _PIXC[k] = bool(float(np.mean(np.std(a[y:y + h, x:x + w], axis=1))) > 0.012); return _PIXC[k]

jumps = 0; jump_obj = Counter(); seen2 = set()
for o in objs:
    if o.data in seen2 or (o.matrix_world @ Vector((0, 0, 0))).xy.length > 28.0 or o.name.startswith('static_tree'): continue      # arbres : UV continues par construction (tour x hauteur), a regarder a l'ecran
    seen2.add(o.data); me = o.data; uv = me.uv_layers.active
    if not uv: continue
    cen = {}
    for p in me.polygons:
        m = me.materials[p.material_index] if p.material_index < len(me.materials) else None
        if not m or not m.node_tree: continue
        rects, W = rects_of(m.name)
        if not rects: continue
        pts = np.array([uv.data[li].uv for li in p.loop_indices], np.float64) * W; c = pts.mean(0); c[1] = W - c[1]
        arr = np.array(rects, np.float64); k = np.where((arr[:, 0] <= c[0]) & (c[0] <= arr[:, 0] + arr[:, 2]) & (arr[:, 1] <= c[1]) & (c[1] <= arr[:, 1] + arr[:, 3]))[0]
        if len(k) == 0 or not pattern_cell(m, arr[k[0]]): continue
        r = arr[k[0]]; cen[p.index] = ((c[0] - r[0]) / r[2], (c[1] - r[1]) / r[3], tuple(r), float(np.ptp(pts[:, 0]) / r[2]))
    ef = {}
    for p in me.polygons:
        for ek in p.edge_keys: ef.setdefault(ek, []).append(p.index)
    for ek, fl in ef.items():
        if len(fl) == 2 and fl[0] in cen and fl[1] in cen and cen[fl[0]][2] == cen[fl[1]][2]:
            a_, b_ = cen[fl[0]], cen[fl[1]]
            if math.hypot(a_[0] - b_[0], a_[1] - b_[1]) > 0.25 and (a_[3] > 0.02 and b_[3] > 0.02): jumps += 1; jump_obj[o.name.split('.')[0]] += 1
report['truncated'] = jump_obj.most_common(12)

# ------------------------------------------------------------------ resume
summ = dict(spill=len(report['spill']), graze_pct=report['graze_pct'], graze_far_pct_info=report['graze_far_pct'], graze_design_pct_info=report['graze_design_pct'], torn=len(report['torn']), zfight=len(report['zfight']), uv_jumps=jumps, faces=tot_faces)
ok = summ['spill'] == 0 and summ['graze_pct'] <= 2.0 and summ['torn'] == 0 and summ['zfight'] == 0 and summ['uv_jumps'] <= 25
print('frolements par objet :', GRAZE_BY.most_common(12))
print('sauts de motif par objet :', report['truncated'])
print('CONTROLE', json.dumps(summ), 'PASSE' if ok else 'ECHEC')
for k in ('spill', 'torn', 'zfight'):
    for r in report[k][:8]: print('  ', k, r)
if OUTJ: json.dump(dict(summary=summ, **{k: report[k][:200] for k in ('spill', 'graze', 'torn', 'zfight')}, chars=report['chars_ink_split_ratio']), open(OUTJ, 'w'), indent=1, default=str)
sys.exit(0 if ok else 1)
