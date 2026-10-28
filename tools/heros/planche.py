"""Planche de contact avec etiquettes (Pillow). Usage :
    python tools/heros/planche.py sortie.png --cols 5 --cell 384 --title "Titre" 'img1.png|etiquette1' 'img2.png|etiquette2' ...
Chaque image est reduite a --cell (carre ou --cellw x --cellh) ; l'etiquette est ecrite sous l'image."""
import sys, argparse
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('items', nargs='+')
ap.add_argument('--cols', type=int, default=5)
ap.add_argument('--cell', type=int, default=384)
ap.add_argument('--cellw', type=int, default=0)
ap.add_argument('--cellh', type=int, default=0)
ap.add_argument('--title', default='')
ap.add_argument('--bg', default='#F3E3C3')
a = ap.parse_args()
cw = a.cellw or a.cell
ch = a.cellh or a.cell
try:
    font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 20)
    big = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 30)
except Exception:
    font = big = ImageFont.load_default()
rows = (len(a.items) + a.cols - 1) // a.cols
top = 56 if a.title else 8
W = a.cols * (cw + 8) + 8
H = top + rows * (ch + 40) + 8
sheet = Image.new('RGB', (W, H), a.bg)
d = ImageDraw.Draw(sheet)
if a.title:
    d.text((12, 10), a.title, fill='#2B1D14', font=big)
for i, it in enumerate(a.items):
    path, _, label = it.partition('|')
    im = Image.open(path).convert('RGB')
    im.thumbnail((cw, ch), Image.LANCZOS)
    x = 8 + (i % a.cols) * (cw + 8); y = top + (i // a.cols) * (ch + 40)
    sheet.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2))
    d.text((x + 4, y + ch + 6), label, fill='#2B1D14', font=font)
sheet.save(a.out)
print('planche ->', a.out, sheet.size)
