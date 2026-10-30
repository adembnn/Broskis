"""Montage rapide de captures (essais) : python -I tools/arenes/nuit_montage.py sortie.png fichier1 fichier2 ... [--col N] [--titres a,b,c]"""
import sys
from PIL import Image, ImageDraw
args = sys.argv[1:]; out = args[0]; rest = args[1:]
col = 2; titres = None
if '--col' in rest: i = rest.index('--col'); col = int(rest[i + 1]); del rest[i:i + 2]
if '--titres' in rest: i = rest.index('--titres'); titres = rest[i + 1].split(','); del rest[i:i + 2]
ims = [Image.open(f).convert('RGB') for f in rest]
w, h = ims[0].size; rows = (len(ims) + col - 1) // col; bar = 22 if titres else 0
M = Image.new('RGB', (w * col, (h + bar) * rows), (20, 20, 20)); d = ImageDraw.Draw(M)
for k, im in enumerate(ims):
    x, y = (k % col) * w, (k // col) * (h + bar)
    M.paste(im, (x, y + bar))
    if titres: d.text((x + 6, y + 5), titres[k] if k < len(titres) else '', fill=(255, 255, 255))
M.save(out)
