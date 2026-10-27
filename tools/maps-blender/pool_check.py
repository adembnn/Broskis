"""Mesures sur les rendus de la piscine (python systeme + Pillow + numpy). Ajoute les resultats a reports/arenes-v1/piscine/mesures.txt.
Lancer : python tools/maps-blender/pool_check.py
Mesures : rouge reserve au heros, teinte du heros, bots, ecart ligne d'eau / carrelage, carrelage cramé, teinte de l'aqua,
contraste en niveaux de gris, epaisseur du contour, bord eclaire (rim).
"""
import os, sys, json, subprocess, tempfile
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reports', 'arenes-v1', 'piscine')

def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def hsv(a):
    mx = a.max(axis=2); mn = a.min(axis=2); d = mx - mn
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = d > 1e-6; dd = np.where(m, d, 1)
    rc = (mx - r) / dd; gc = (mx - g) / dd; bc = (mx - b) / dd
    h = np.where(r == mx, bc - gc, np.where(g == mx, 2.0 + rc - bc, 4.0 + gc - rc)); h = (h / 6.0) % 1.0
    h = np.where(m, h, 0)
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    return h * 360, s, mx

def dil(m, k):
    out = m.copy()
    for _ in range(k):
        o = out.copy(); o[1:] |= out[:-1]; o[:-1] |= out[1:]; o[:, 1:] |= out[:, :-1]; o[:, :-1] |= out[:, 1:]; out = o
    return out

def ero(m, k): return ~dil(~m, k)

BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.0/blender.exe'
AUDIT_PY = """
import bpy, json
used = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for m in o.data.materials:
        if m: used.setdefault(m.name, set()).add(o.name)
res = []
for name, objs in sorted(used.items()):
    m = bpy.data.materials[name]; nodes = list(m.node_tree.nodes) if m.use_nodes else []
    imgs = sorted({n.image.name for n in nodes if n.type == 'TEX_IMAGE' and n.image})
    prin = any(n.type == 'BSDF_PRINCIPLED' for n in nodes); emi = any(n.type == 'EMISSION' for n in nodes)
    res.append([name, 'image' if imgs else ('emissif' if emi and not prin else 'aplat'), imgs, len(objs)])
print('AUDITJSON' + json.dumps(res))
"""

def audit_materials():
    """Liste chaque materiau de pool.blend : seuls les emissifs (lampes, fenetres, hublots, etoiles, balises) et le contour peuvent ne pas avoir d'image."""
    blend = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pool.blend')
    f = os.path.join(tempfile.gettempdir(), 'pool_audit.py'); open(f, 'w').write(AUDIT_PY)
    out = subprocess.run([BLENDER, '-b', blend, '--python', f], capture_output=True, text=True).stdout
    res = json.loads([l for l in out.splitlines() if l.startswith('AUDITJSON')][0][9:])
    allowed = lambda n: n.startswith('M_glow_') or n == 'M_ink'
    L = ['', f'AUDIT DES MATERIAUX (pool_check.py sur pool.blend) : {len(res)} materiaux utilises']
    bad = 0
    for name, kind, imgs, nobj in res:
        ok = kind == 'image' or (kind == 'emissif' and allowed(name))
        if not ok: bad += 1
        L.append(f'  {name}: {kind}' + (f' ({", ".join(imgs)})' if imgs else '') + f', {nobj} objets' + ('' if ok else '  <-- FAUTE : aplat sans image'))
    L.append(f'RESULTAT : {bad} materiau non emissif sans image (cible 0) ' + ('OK' if bad == 0 else 'ECHEC'))
    return L

def flat_regions(a, blk=8, thr=0.035):
    """Surfaces plates : blocs de 8x8 dont l'ecart-type de luminance, rapporte a la luminance moyenne, est sous le seuil ; amas connexes en % de l'ecran."""
    L = lum(a); h, w = L.shape; bh, bw = h // blk, w // blk
    B = L[:bh * blk, :bw * blk].reshape(bh, blk, bw, blk).swapaxes(1, 2).reshape(bh, bw, -1)
    rel = B.std(axis=2) / (B.mean(axis=2) + 0.04)
    flat = rel < thr; seen = np.zeros_like(flat); regs = []
    for y in range(bh):
        for x in range(bw):
            if flat[y, x] and not seen[y, x]:
                st = [(y, x)]; seen[y, x] = True; n = 0; sx = sy = 0
                while st:
                    cy, cx = st.pop(); n += 1; sx += cx; sy += cy
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < bh and 0 <= nx < bw and flat[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; st.append((ny, nx))
                regs.append((n * blk * blk / (h * w), sx / n / bw, sy / n / bh))
    return sorted(regs, reverse=True)

lines = ['', 'MESURES SUR LES RENDUS 832x384 (pool_check.py)']
flat_lines = ['', 'SURFACES PLATES (ecart-type de luminance du bloc / luminance moyenne sous 0,035 pour 8 px, 0,03 pour 16 px ; faute si un amas depasse 3 % de l ecran ; le test a 8 px est plus fin que les joints a 50 cm)']
tot_nonfight = 0; tot_red = 0
for f in sorted(os.listdir(OUT)):
    if not (f.startswith('combat') and f.endswith('_832x384.png')): continue
    a = np.asarray(Image.open(os.path.join(OUT, f)).convert('RGB')).astype(float) / 255
    h, w = a.shape[:2]; L = lum(a); H, S, V = hsv(a)
    hero = ((H < 18) | (H > 350)) & (S > 0.62) & (V > 0.55)
    nh = int(hero.sum())
    bot = (H > 38) & (H < 56) & (S > 0.75) & (V > 0.75)
    fight = dil(hero, 10) | dil(bot, 4)
    red = ((H < 30) | (H > 350)) & (S > 0.55) & ~fight
    nonf = int((~fight).sum()); tot_nonfight += nonf; tot_red += int(red.sum())
    bottom = np.zeros(hero.shape, bool); bottom[int(h * 0.55):] = True
    aqua = (H > 160) & (H < 195) & (S > 0.08) & (V > 0.4) & bottom & ~dil(hero, 6)
    line = (H > 205) & (H < 235) & (S > 0.25) & bottom & ~dil(hero, 6)
    clip = float((L[aqua] > 0.93).mean()) if aqua.any() else 0
    hue_aqua = float(np.median(H[aqua])) if aqua.any() else -1
    la = float(np.median(L[aqua])) if aqua.any() else -1; ll = float(np.median(L[line])) if line.any() else -1
    lm = dil(line, 1) & ~ero(line, 1); lring = dil(line, 9) & ~dil(line, 3) & aqua
    ldiff = float(L[lring].mean() - L[ero(line, 1)].mean()) if lring.any() and ero(line, 1).any() else -1
    hero_h = float(np.mean(((H[hero] + 180) % 360) - 180)) if nh else -999
    ink = (L < 0.2) & (V < 0.4)
    per = int((hero & ~ero(hero, 1)).sum()); ink_ring = int((ink & dil(hero, 8) & ~hero).sum())
    thick = ink_ring / max(per, 1)
    edge_in = hero & ~ero(hero, 3); edge_out = dil(hero, 7) & ~dil(hero, 4)
    gray_floor = float(np.median(L[bottom & ~fight])) if (bottom & ~fight).any() else -1
    lh = float(L[hero].mean()) if nh else -1
    ein = float(L[edge_in].mean()) if edge_in.any() else -1; eout = float(L[edge_out].mean()) if edge_out.any() else -1
    lines.append(f'{f}: heros {nh} px, teinte moyenne {hero_h:.0f} deg ; bots jaunes {int(bot.sum())} px ; '
                 f'rouge hors combattants {100 * red.sum() / nonf:.2f} % ; aqua teinte {hue_aqua:.0f} deg, {100 * clip:.1f} % de l aqua cramé (L>0,93), luminance aqua {la:.2f} ; '
                 f'lignes d eau luminance {ll:.2f}, ecart local avec le carrelage voisin {ldiff:.2f} ; luminance heros {lh:.2f} contre sol {gray_floor:.2f} (ecart {100 * abs(lh - gray_floor) / max(gray_floor, 1e-6):.0f} %) ; '
                 f'contour du heros {thick:.1f} px ; bord interieur du heros {ein:.2f} contre fond voisin {eout:.2f} (plus clair : {"oui" if ein > eout else "non"})')
    g = Image.fromarray((np.clip(L, 0, 1) * 255).astype('uint8')); g.save(os.path.join(OUT, f.replace('.png', '_gris.png')))
    parts = []
    for blk, thr in ((8, 0.035), (16, 0.03)):
        regs = flat_regions(a, blk, thr); big = [r for r in regs if r[0] > 0.03]
        parts.append(f'blocs {blk} px : plus grand amas {100 * regs[0][0] if regs else 0:.1f} %' + (f' (centre x {regs[0][1]:.2f}, y {regs[0][2]:.2f})' if regs else '') + f', amas > 3 % : {len(big)}')
    flat_lines.append(f'  {f}: ' + ' ; '.join(parts))
lines.append(f'TOTAL rouge hors combattants (teinte 0-30 deg, saturation > 0,55) sur les captures 832x384 : {100 * tot_red / max(tot_nonfight, 1):.2f} % (cible < 1,5 %)')
lines += flat_lines + audit_materials()
with open(os.path.join(OUT, 'mesures.txt'), 'a', encoding='utf8') as fh: fh.write('\n'.join(lines) + '\n')
print('\n'.join(lines))
