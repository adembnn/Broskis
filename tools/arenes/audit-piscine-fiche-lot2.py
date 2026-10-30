"""[lot 2] Fiches AVANT / APRES des objets 000 (plage), 001 (margelle), 003 (flaque) et planche avant/apres (Pillow, python systeme).
  python audit-piscine-fiche-lot2.py <inventaire-apres.json>
Entrees : reports/arenes-v1/assets-3d/{inventaire.json (avant), rendus-isoles/ (avant), lot2/avant/, lot2/avant-extra/, lot2/apres/, lot2/apres-extra/, lot2/apres-iso/}.
Sorties : lot2/fiche-NNN-<nom>.jpg (1600 x 1536 : rangee AVANT puis rangee APRES, meme mise en page que les fiches de l'audit) et reports/arenes-v1/assets-3d/lot2-pool-avant-apres.jpg.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A3 = os.path.join(ROOT, 'reports', 'arenes-v1', 'assets-3d'); L2 = os.path.join(A3, 'lot2')
INV0 = json.load(open(os.path.join(A3, 'inventaire.json')))
INV1 = json.load(open(sys.argv[1]))
try:
    F = ImageFont.truetype('arial.ttf', 15); FB = ImageFont.truetype('arialbd.ttf', 17); FT = ImageFont.truetype('arialbd.ttf', 26)
except Exception:
    F = FB = FT = ImageFont.load_default()

def meshinfo(inv, name):
    for n in inv['nodes']:
        if n['name'] == name:
            mi = n['meshes'][0]; m = inv['meshes'][mi]
            return dict(mi=mi, tris=m['tris'], inkdup=m.get('inkDupPct'), size=n['size'], sheets=m['sheets'], mats=m['mats'])
    return None

def load(p, size=None):
    for q in (p, p[:-4] + '.jpg', p[:-4] + '.png'):
        if q and os.path.exists(q):
            im = Image.open(q).convert('RGB')
            return im.resize(size, Image.LANCZOS) if size else im
    return None

def panel(size, text):
    im = Image.new('RGB', size, (45, 45, 50)); d = ImageDraw.Draw(im); d.text((24, size[1] // 2 - 14), text, font=FT, fill=(255, 235, 150)); return im

def row(tag, name, iso_dir, iso_names, moteur, info, removed=False):
    R = Image.new('RGB', (1600, 768), (27, 27, 32)); d = ImageDraw.Draw(R)
    a = load(os.path.join(iso_dir, iso_names[0])) if iso_names else None
    R.paste(a if a else panel((768, 768), 'objet retire' if removed else 'pas de rendu isole'), (0, 0))
    R.paste(load(moteur, (832, 384)) or panel((832, 384), 'pas de capture'), (768, 0))
    b = load(os.path.join(iso_dir, iso_names[1]), (384, 384)) if len(iso_names) > 1 else None
    R.paste(b if b else Image.new('RGB', (384, 384), (45, 45, 50)), (768, 384))
    x, y = 768 + 384 + 12, 384 + 10
    d.text((x, y), f'{tag}  {name}', font=FB, fill=(255, 235, 150)); y += 26
    for t in info:
        if t: d.text((x, y), t[:48], font=F, fill=(220, 220, 220)); y += 21
    return R

def info_of(mi):
    if mi is None: return ['objet retire du glb', '0 triangle']
    return [f"tris {mi['tris']}", 'feuilles : ' + ', '.join(mi['sheets']), f"encre : {mi['inkdup']} % sommets doubles" if mi['inkdup'] else '', f"taille (m) : {mi['size']}"]

OBJ = [('000', 'static_terrain', 'terrain'), ('001', 'static_coping', 'coping'), ('003', 'static_puddle_bonde', 'puddle')]
for nid, name, short in OBJ:
    m0, m1 = meshinfo(INV0, name), meshinfo(INV1, name)
    iso0 = os.path.join(A3, 'rendus-isoles'); b0 = [f'{nid}_{name}_a.png', f'{nid}_{name}_c.png' if name != 'static_puddle_bonde' else f'{nid}_{name}_b.png']
    if name == 'static_terrain': b0[1] = f'{nid}_{name}_b.png'
    i1 = None
    if m1:
        iso1 = os.path.join(L2, 'apres-iso'); n1 = f"{m0['mi']:03d}"          # numerotation d'origine : le rendu isole APRES porte le numero du maillage de l'inventaire d'origine
        b1 = [f'{n1}_{name}_a.png', f'{n1}_{name}_b.png' if name == 'static_terrain' else f'{n1}_{name}_c.png']
    else:
        iso1, b1 = None, []
    S = Image.new('RGB', (1600, 1536), (0, 0, 0))
    S.paste(row('AVANT ' + nid, name, iso0, b0, os.path.join(L2, 'avant', '832x384', f'{nid}_{name}.jpg'), info_of(m0)), (0, 0))
    S.paste(row('APRES ' + nid, name, iso1 or '', b1, os.path.join(L2, 'apres', '832x384', f'{nid}_{name}.jpg'), info_of(m1), removed=m1 is None), (0, 768))
    S.save(os.path.join(L2, f'fiche-{nid}-{short}.jpg'), quality=93)
    print('fiche', nid, name, 'avant', m0['tris'] if m0 else None, 'apres', m1['tris'] if m1 else 0)

# planche avant / apres : captures moteur, avant a gauche, apres a droite
ROWS = [('001 margelle (cadrage de l audit, 832x384)', 'avant/832x384/001_static_coping.jpg', 'apres/832x384/001_static_coping.jpg', (832, 384)),
        ('000 plage et bassin (832x384)', 'avant/832x384/000_static_terrain.jpg', 'apres/832x384/000_static_terrain.jpg', (832, 384)),
        ('003 flaque de la bonde (832x384)', 'avant/832x384/003_static_puddle_bonde.jpg', 'apres/832x384/003_static_puddle_bonde.jpg', (832, 384)),
        ('angle nord-ouest vu du bassin (1600x900 reduit)', 'avant-extra/1600x900/coin_nw_dedans.jpg', 'apres-extra/1600x900/coin_nw_dedans.jpg', (832, 468)),
        ('angle nord-ouest vu de la plage (1600x900 reduit)', 'avant-extra/1600x900/coin_nw_dehors.jpg', 'apres-extra/1600x900/coin_nw_dehors.jpg', (832, 468)),
        ('margelle de pres (1600x900 reduit)', 'avant-extra/1600x900/margelle_longueur.jpg', 'apres-extra/1600x900/margelle_longueur.jpg', (832, 468)),
        ('plage vue de dessus (1600x900 reduit)', 'avant-extra/1600x900/plage_haut.jpg', 'apres-extra/1600x900/plage_haut.jpg', (832, 468)),
        ('plage en rasant (1600x900 reduit)', 'avant-extra/1600x900/plage_rasant.jpg', 'apres-extra/1600x900/plage_rasant.jpg', (832, 468)),
        ('emplacement de la flaque (1600x900 reduit)', 'avant-extra/1600x900/flaque_zone.jpg', 'apres-extra/1600x900/flaque_zone.jpg', (832, 468))]
H = 30 + sum(r[3][1] + 30 for r in ROWS) + 10
B = Image.new('RGB', (1664 + 24, H), (27, 27, 32)); d = ImageDraw.Draw(B); y = 8
d.text((12, y), 'AVANT', font=FT, fill=(255, 120, 120)); d.text((12 + 832 + 12, y), 'APRES (lot 2 : margelle, plage, flaque)', font=FT, fill=(140, 255, 160)); y += 36
for title, a, b, sz in ROWS:
    d.text((12, y), title, font=FB, fill=(255, 235, 150)); y += 24
    B.paste(load(os.path.join(L2, a), sz) or panel(sz, 'manquant'), (12, y)); B.paste(load(os.path.join(L2, b), sz) or panel(sz, 'manquant'), (12 + 832 + 12, y)); y += sz[1] + 6
B = B.crop((0, 0, B.width, y + 4)); B.save(os.path.join(A3, 'lot2-pool-avant-apres.jpg'), quality=86)
print('planche', B.size)
