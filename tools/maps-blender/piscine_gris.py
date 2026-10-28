"""Ecrit les versions en niveaux de gris (_gris) des rendus 832x384 de reports/arenes-v1/piscine/ (python systeme : Pillow)."""
import os, glob
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reports', 'arenes-v1', 'piscine')
for f in glob.glob(os.path.join(D, 'combat*_832x384.png')): Image.open(f).convert('L').convert('RGB').save(f[:-4] + '_gris.png')
