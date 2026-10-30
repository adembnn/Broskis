"""Planches de l'audit du gymnase (Pillow, python systeme).
python audit_gym_planche.py globale            -> reports/arenes-v1/assets-3d/gymnase/planche-inventaire.png (64 objets, vue A)
python audit_gym_planche.py paires <dossier>   -> feuilles de travail 1536x1536 (2 objets, vues A et B, taille reelle 768)
"""
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
D = os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'gymnase')
inv = os.path.join(D, 'inventaire')
files = sorted(f for f in os.listdir(inv) if f.endswith('.png') and not f.endswith('_B.png'))
if sys.argv[1] == 'globale':
    cols = 8; T = 320; rows = (len(files) + cols - 1) // cols
    W = Image.new('RGB', (cols * T, rows * (T + 18)), (27, 23, 53)); dr = ImageDraw.Draw(W)
    for k, f in enumerate(files):
        im = Image.open(os.path.join(inv, f)).convert('RGB').resize((T, T), Image.LANCZOS); x, y = (k % cols) * T, (k // cols) * (T + 18)
        W.paste(im, (x, y + 18)); dr.text((x + 4, y + 3), f[:-4], fill=(250, 240, 210))
    W.save(os.path.join(D, 'planche-inventaire.png')); print('planche', len(files))
else:
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    objs = [f for f in files if '_wallpanel_' not in f]
    walls = [f for f in files if '_wallpanel_' in f]
    for n in range(0, len(objs), 2):
        pair = objs[n:n + 2]
        W = Image.new('RGB', (1536, 1536), (27, 23, 53)); dr = ImageDraw.Draw(W)
        for r, f in enumerate(pair):
            for c, suf in enumerate(('.png', '_B.png')):
                p = os.path.join(inv, f[:-4] + suf)
                if os.path.exists(p): W.paste(Image.open(p).convert('RGB'), (c * 768, r * 768))
            dr.rectangle((0, r * 768, 400, r * 768 + 14), fill=(0, 0, 0)); dr.text((3, r * 768 + 1), f[:-4], fill=(255, 255, 0))
        W.save(os.path.join(out, f'paire_{n // 2:02d}.png'))
    for n in range(0, len(walls), 8):
        grp = walls[n:n + 8]
        W = Image.new('RGB', (1536, 768), (27, 23, 53)); dr = ImageDraw.Draw(W)
        for k, f in enumerate(grp):
            im = Image.open(os.path.join(inv, f)).convert('RGB').resize((384, 384), Image.LANCZOS); x, y = (k % 4) * 384, (k // 4) * 384
            W.paste(im, (x, y)); dr.text((x + 3, y + 2), f[:-4], fill=(255, 255, 0))
        W.save(os.path.join(out, f'murs_{n // 8}.png'))
    print('paires ok')
