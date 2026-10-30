"""Planche des 8 captures moteur du gymnase (lot K) -> reports/arenes-v1/assets-3d/lotK-gym-moteur.jpg. Usage : python tools/arenes/gym-planche.py"""
import os, glob
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src = sorted(glob.glob(os.path.join(ROOT, 'reports', 'arenes-v1', 'assets-3d', 'lotK', 'moteur-*.png')))
W, H = 800, 450
sheet = Image.new('RGB', (W * 4, H * 2), (20, 20, 24)); d = ImageDraw.Draw(sheet)
for i, f in enumerate(src[:8]):
    im = Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS); x, y = (i % 4) * W, (i // 4) * H
    sheet.paste(im, (x, y)); d.rectangle([x, y, x + 330, y + 22], fill=(0, 0, 0)); d.text((x + 6, y + 5), os.path.basename(f)[7:-4], fill=(255, 255, 255))
out = os.path.join(ROOT, 'reports', 'arenes-v1', 'assets-3d', 'lotK-gym-moteur.jpg'); sheet.save(out, quality=86); print(out, sheet.size)
