"""Planche avant / apres du lot 3 de la piscine : pour chaque objet, capture moteur 832x384 AVANT (audit) | APRES (lot 3), cote a cote.
Usage : python tools/arenes/lot3-planche.py  -> reports/arenes-v1/assets-3d/lot3-pool-avant-apres.jpg (python systeme, Pillow)."""
import os, glob, re
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'reports', 'arenes-v1', 'assets-3d'))
av = {os.path.basename(p): p for p in glob.glob(os.path.join(R, 'rendus-moteur', '832x384', '*.jpg'))}
ap = sorted(glob.glob(os.path.join(R, 'lot3', 'moteur', '832x384', '*.jpg')))
S = 0.5; w, h = int(832 * S), int(384 * S); lab = 22; cols = 2
rows = []
for p in ap:
    n = os.path.basename(p)
    if n in av: rows.append((n, av[n], p))
nr = (len(rows) + cols - 1) // cols
W = cols * (2 * w + 8) + (cols - 1) * 16; H = nr * (h + lab + 6)
sheet = Image.new('RGB', (W, H), (245, 240, 228)); d = ImageDraw.Draw(sheet)
try: f = ImageFont.truetype('arial.ttf', 15)
except Exception: f = ImageFont.load_default()
for i, (n, a, b) in enumerate(rows):
    cx = (i % cols) * (2 * w + 8 + 16); cy = (i // cols) * (h + lab + 6)
    d.text((cx + 2, cy + 3), n[:-4] + '   AVANT | APRES', fill=(20, 20, 40), font=f)
    sheet.paste(Image.open(a).convert('RGB').resize((w, h), Image.LANCZOS), (cx, cy + lab)); sheet.paste(Image.open(b).convert('RGB').resize((w, h), Image.LANCZOS), (cx + w + 8, cy + lab))
out = os.path.join(R, 'lot3-pool-avant-apres.jpg'); sheet.save(out, quality=88); print(out, sheet.size, len(rows))
