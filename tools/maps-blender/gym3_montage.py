"""Montage de comparaison : combat1 de la piscine (etalon) et combat1 du gymnase cote a cote, pour juger qu'ils se lisent comme un meme jeu.
Lancer : python tools/maps-blender/gym3_montage.py  (la piscine est lue dans le worktree ar-piscine, branche proto/ar-piscine)
"""
import os
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
POOL = os.environ.get('POOL_IMG', os.path.abspath(os.path.join(ROOT, '..', 'ar-piscine', 'reports', 'arenes-v1', 'piscine', 'combat1_longueur.png')))
GYM = os.path.join(ROOT, 'reports', 'arenes-v1', 'gymnase', 'combat1_ring.png')
a = Image.open(POOL).convert('RGB').resize((800, 450), Image.LANCZOS); b = Image.open(GYM).convert('RGB').resize((800, 450), Image.LANCZOS)
out = Image.new('RGB', (1610, 490), (20, 20, 24)); out.paste(a, (0, 40)); out.paste(b, (810, 40))
d = ImageDraw.Draw(out); d.text((10, 14), 'PISCINE (etalon) - combat1', fill=(235, 235, 235)); d.text((820, 14), 'GYMNASE v3 - combat1', fill=(235, 235, 235))
out.save(os.path.join(ROOT, 'reports', 'arenes-v1', 'gymnase', 'comparaison-piscine-gymnase.png'))
print('ok', POOL)
