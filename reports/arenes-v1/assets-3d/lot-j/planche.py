"""Planche avant / apres du lot J (python systeme, Pillow). Usage : python planche.py <dossier des rendus png> <sortie.jpg> ; convertit aussi chaque rendu en jpg dans lot-j/img/."""
import sys, os
from PIL import Image, ImageDraw
src, dst = sys.argv[1], sys.argv[2]
names = ['break_chairrow0', 'break_chairrow1', 'break_chairrow2', 'break_judges_table', 'break_crates', 'break_gradins_box', 'break_merch', 'break_nigel_booth', 'break_soda']
T = 384; cols = 3; rows = 3
W = Image.new('RGB', (cols * 2 * T, rows * (T + 22)), (27, 23, 53)); d = ImageDraw.Draw(W)
img_out = os.path.join(os.path.dirname(os.path.abspath(dst)), 'lot-j', 'img'); os.makedirs(img_out, exist_ok=True)
for i, n in enumerate(names):
    cx, cy = (i % cols) * 2 * T, (i // cols) * (T + 22)
    for j, tag in enumerate(('intact', 'casse')):
        im = Image.open(os.path.join(src, f'{n}_{tag}.png')).convert('RGB')
        im.save(os.path.join(img_out, f'{n}_{tag}.jpg'), quality=88)
        W.paste(im.resize((T, T), Image.LANCZOS), (cx + j * T, cy + 22))
        d.text((cx + j * T + 6, cy + 5), f'{n}  {"AVANT (intact)" if tag == "intact" else "APRES (casse)"}', fill=(250, 240, 210))
W.save(dst, quality=88); print(W.size)
