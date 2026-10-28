"""Monte la planche d'inventaire (Pillow, Python systeme) a partir de cases/NNN.png + cases.json ecrits par artefacts_inventaire.py.
Usage : python artefacts_planche.py <dossier_cases> <etiquette AVANT|APRES> <dossier_sortie> [colonnes=4] [lignes=3]
Sortie : <dossier_sortie>/inventaire-<etiquette>.png (apercu : toutes les cases en miniature 320 px, un seul fichier)
         <dossier_sortie>/inventaire-<etiquette>-pNN.jpg (pages 4 x 3 cases a 768 px, pleine taille, etiquette lisible sous chaque case)
"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont

src, tag, out = sys.argv[1], sys.argv[2], sys.argv[3]
COLS = int(next((a.split('=')[1] for a in sys.argv if a.startswith('colonnes=')), 4)); ROWS = int(next((a.split('=')[1] for a in sys.argv if a.startswith('lignes=')), 3))
meta = json.load(open(os.path.join(src, 'cases.json'), encoding='utf8')); os.makedirs(out, exist_ok=True)
BG = (190, 195, 205); LAB = 44
F = lambda n: ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', n)

def cell(m, size):
    im = Image.new('RGBA', (size, size + LAB), BG + (255,))
    if m['file']:
        c = Image.open(os.path.join(src, 'cases', m['file'])).convert('RGBA')
        if c.size[0] != size: c = c.resize((size, size), Image.LANCZOS)
        im.alpha_composite(c, (0, 0))
    d = ImageDraw.Draw(im); fs = max(12, size // 22)
    d.rectangle([0, size, size, size + LAB], fill=(30, 34, 46)); d.text((8, size + 6), '%02d  %s' % (m['i'] + 1, m['label']), font=F(fs + 2), fill=(255, 255, 255))
    d.text((8, size + 6 + fs + 6), '%s · %d tri' % (m['kind'], m['tris']), font=F(max(10, fs - 2)), fill=(190, 200, 220))
    return im

# apercu
S = 320; cols = 10; rows = (len(meta) + cols - 1) // cols
sheet = Image.new('RGB', (cols * S, rows * (S + 26)), BG)
for k, m in enumerate(meta):
    c = cell(m, 768).convert('RGB').resize((S, int((768 + LAB) * S / 768)), Image.LANCZOS); sheet.paste(c, ((k % cols) * S, (k // cols) * (S + 26)))
sheet.save(os.path.join(out, 'inventaire-%s.png' % tag), optimize=True)
# pages
per = COLS * ROWS; pages = (len(meta) + per - 1) // per
for p in range(pages):
    sub = meta[p * per:(p + 1) * per]; W = COLS * 768; H = ROWS * (768 + LAB)
    pg = Image.new('RGB', (W, H), BG)
    for k, m in enumerate(sub): pg.paste(cell(m, 768).convert('RGB'), ((k % COLS) * 768, (k // COLS) * (768 + LAB)))
    pg.save(os.path.join(out, 'inventaire-%s-p%02d.jpg' % (tag, p + 1)), quality=88)
print('pages', pages, 'cases', len(meta))
