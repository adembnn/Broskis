"""Planches de l'audit piscine (Pillow, python systeme).
  python audit-piscine-planches.py fiches   -> reports/arenes-v1/assets-3d/_fiches/fiche-NN.jpg : 2 objets par image (rendu isole a 768 px, vue b reduite, capture moteur 832x384, infos)
  python audit-piscine-planches.py inventaire -> reports/arenes-v1/assets-3d/planche-inventaire-pNN.jpg : tous les objets en vignettes etiquetees
Entrees : inventaire.json, rendus-isoles/, rendus-isoles-persos-armes/, rendus-moteur/832x384/.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A3 = os.path.join(ROOT, 'reports', 'arenes-v1', 'assets-3d')
INV = json.load(open(os.path.join(A3, 'inventaire.json')))
ISO = os.path.join(A3, 'rendus-isoles'); ISO2 = os.path.join(A3, 'rendus-isoles-persos-armes'); MOT = os.path.join(A3, 'rendus-moteur', '832x384')
try:
    F = ImageFont.truetype('arial.ttf', 15); FB = ImageFont.truetype('arialbd.ttf', 17)
except Exception:
    F = FB = ImageFont.load_default()

first = {}
for n in INV['nodes']:
    for mi in n['meshes']:
        first.setdefault(mi, n)
objs = []
for mi, n in sorted(first.items(), key=lambda kv: kv[1]['node']):
    m = INV['meshes'][mi]
    inst = sum(1 for x in INV['nodes'] if mi in x['meshes'])
    bp = os.path.join(ISO, f'{mi:03d}_{n["name"]}_b.png'); cp = os.path.join(ISO, f'{mi:03d}_{n["name"]}_c.png')
    objs.append(dict(id=f'{mi:03d}', name=n['name'], a=os.path.join(ISO, f'{mi:03d}_{n["name"]}_a.png'), b=cp if (os.path.exists(cp) or os.path.exists(cp[:-4] + '.jpg')) else bp,
                     m=os.path.join(MOT, f'{mi:03d}_{n["name"]}.jpg'), tris=m['tris'], sheets=m['sheets'], mats=m['mats'], inst=inst, inkdup=m['inkDupPct'], size=n['size']))
import glob
for p in sorted(glob.glob(os.path.join(ISO2, '*_a.png')) + glob.glob(os.path.join(ISO2, '*_a.jpg'))):
    nm = os.path.basename(p)[:-6]
    objs.append(dict(id='P-' + nm, name=nm, a=p, b=p.replace('_a.', '_b.'), m=None, tris=None, sheets=[], mats=[], inst=1, inkdup=None, size=None))

def load(p, size=None, mode='RGB'):
    if p and not os.path.exists(p) and p.endswith('.png') and os.path.exists(p[:-4] + '.jpg'): p = p[:-4] + '.jpg'   # rendus isoles stockes en JPEG dans le depot
    if p and os.path.exists(p):
        im = Image.open(p).convert('RGB')
        return im.resize(size, Image.LANCZOS) if size else im
    return Image.new('RGB', size or (768, 768), (60, 20, 20))

def row(o):
    R = Image.new('RGB', (1600, 768), (27, 27, 32)); d = ImageDraw.Draw(R)
    R.paste(load(o['a']), (0, 0))
    R.paste(load(o['m'], (832, 384)) if o['m'] else Image.new('RGB', (832, 384), (45, 45, 50)), (768, 0))
    R.paste(load(o['b'], (384, 384)), (768, 384))
    x, y = 768 + 384 + 12, 384 + 10
    d.text((x, y), f"{o['id']}  {o['name']}", font=FB, fill=(255, 235, 150)); y += 26
    info = [f"tris {o['tris']}  x{o['inst']} instance(s)" if o['tris'] is not None else 'hors glb de la piscine',
            'feuilles : ' + ', '.join(o['sheets']) if o['sheets'] else '', 'materiaux : ' + ', '.join(o['mats']) if o['mats'] else '',
            f"encre : {o['inkdup']} % sommets doubles" if o['inkdup'] else '', f"taille (m) : {o['size']}" if o['size'] else '']
    for t in info:
        if t: d.text((x, y), t[:48], font=F, fill=(220, 220, 220)); y += 21
    return R

if sys.argv[1] == 'fiches':
    out = os.path.join(A3, '_fiches'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    for k in range(0, len(objs), 2):
        S = Image.new('RGB', (1600, 1536), (0, 0, 0))
        for j, o in enumerate(objs[k:k + 2]): S.paste(row(o), (0, 768 * j))
        S.save(os.path.join(out, f'fiche-{k // 2 + 1:02d}.jpg'), quality=93)
    print('fiches', (len(objs) + 1) // 2, 'objets', len(objs))
else:
    cols, rows_, T = 8, 5, 320
    for pg in range(0, len(objs), cols * rows_):
        chunk = objs[pg:pg + cols * rows_]
        S = Image.new('RGB', (cols * T, rows_ * (T + 22)), (27, 27, 32)); d = ImageDraw.Draw(S)
        for k, o in enumerate(chunk):
            x, y = (k % cols) * T, (k // cols) * (T + 22)
            S.paste(load(o['a'], (T, T)), (x, y + 22)); d.text((x + 4, y + 3), f"{o['id']} {o['name']}"[:40], font=F, fill=(255, 235, 150))
        S.save(os.path.join(A3, f'planche-inventaire-p{pg // (cols * rows_) + 1:02d}.jpg'), quality=88)
    print('planches', (len(objs) + cols * rows_ - 1) // (cols * rows_), 'objets', len(objs))
