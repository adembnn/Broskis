"""Montage de comparaison : combat1 de la piscine D3 (etalon, palette B2) et combat1 du gymnase cote a cote, en 832x384 (vue telephone), pour juger qu'ils se lisent comme un meme jeu.
Lancer : python tools/maps-blender/gym3_montage.py
"""
import os
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
POOL = os.path.join(ROOT, 'reports', 'arenes-v1', 'style', 'rendus-densite', 'D3', 'combat1_832x384.png')
GYM = os.path.join(ROOT, 'reports', 'arenes-v1', 'gymnase', 'combat1_ring_832x384.png')
a = Image.open(POOL).convert('RGB'); b = Image.open(GYM).convert('RGB')
out = Image.new('RGB', (a.width + b.width + 10, a.height + 30), (27, 23, 53)); out.paste(a, (0, 30)); out.paste(b, (a.width + 10, 30))
d = ImageDraw.Draw(out); d.text((10, 10), 'PISCINE D3 (etalon, palette B2) - combat1 832x384', fill=(240, 240, 240)); d.text((a.width + 20, 10), 'GYMNASE B2 - combat1 832x384', fill=(240, 240, 240))
out.save(os.path.join(ROOT, 'reports', 'arenes-v1', 'gymnase', 'comparaison-piscine-gymnase.png')); print('ok')
