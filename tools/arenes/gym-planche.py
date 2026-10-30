"""Planche des 9 captures moteur du gymnase (lot K phase 2, dont la casse) -> reports/arenes-v1/assets-3d/lotK2-gym-moteur.jpg. Usage : python tools/arenes/gym-planche.py"""
import os, glob
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src = sorted(glob.glob(os.path.join(ROOT, 'reports', 'arenes-v1', 'assets-3d', 'lotK', 'moteur-*.png')))
W, H = 800, 450
sheet = Image.new('RGB', (W * 3, H * 3), (20, 20, 24)); d = ImageDraw.Draw(sheet)
for i, f in enumerate(src[:9]):
    im = Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS); x, y = (i % 3) * W, (i // 3) * H
    sheet.paste(im, (x, y)); d.rectangle([x, y, x + 330, y + 22], fill=(0, 0, 0)); d.text((x + 6, y + 5), os.path.basename(f)[7:-4], fill=(255, 255, 255))
out = os.path.join(ROOT, 'reports', 'arenes-v1', 'assets-3d', 'lotK2-gym-moteur.jpg'); sheet.save(out, quality=86); print(out, sheet.size)
