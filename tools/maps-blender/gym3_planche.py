"""Planche de toutes les textures du gymnase (python systeme : numpy, Pillow ; audit par gym3_audit / tex_cartoon_audit) :
  python gym3_planche.py  -> reports/arenes-v1/gymnase/planche-toutes-textures.png : chaque case et chaque decalque avec son nom et son verdict PASS / FAIL.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tex_cartoon_audit as AU
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase'); TEX = os.path.join(HERE, 'gym3-tex')

def main():
    lay = json.load(open(os.path.join(TEX, 'layout.json'))); items = []
    for sh in ('terrain', 'props', 'decals'):
        im = Image.open(os.path.join(TEX, sh + '.png')).convert('RGBA'); arr = np.asarray(im, np.float32) / 255
        for name, (x, y, w, h) in lay[sh].items():
            if name == 'ink': continue
            r = AU.audit_cell(arr[y:y + h, x:x + w], 1.0); items.append((f'{sh}/{name}', im.crop((x, y, x + w, y + h)), r['verdict']))
    T = 176; cols = 8; rows = (len(items) + cols - 1) // cols; W = cols * (T + 10) + 10; H = rows * (T + 34) + 70
    sheet = Image.new('RGB', (W, H), (245, 240, 225)); d = ImageDraw.Draw(sheet)
    npass = sum(1 for i in items if i[2] == 'PASS')
    d.text((10, 8), f'BROSKIS - gymnase de Millbrook - toutes les textures ({len(items)} cases) - audit tex_cartoon_audit : {npass} PASS / {len(items) - npass} FAIL', fill=(27, 23, 53))
    d.text((10, 24), 'criteres : <= 6 couleurs dominantes, pas de grain, motifs >= 24 px sur 1024, encre >= 3 px, 2 a 3 tons ; seuils non modifies', fill=(27, 23, 53))
    for k, (name, im, v) in enumerate(items):
        cx = 10 + (k % cols) * (T + 10); cy = 50 + (k // cols) * (T + 34)
        bg = Image.new('RGBA', (T, T), (210, 200, 230, 255))
        for yy in range(0, T, 16):
            for xx in range(0, T, 16):
                if (xx // 16 + yy // 16) % 2: ImageDraw.Draw(bg).rectangle([xx, yy, xx + 15, yy + 15], fill=(235, 230, 245, 255))
        s = min(T / im.width, T / im.height); t2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.NEAREST)
        bg.alpha_composite(t2, ((T - t2.width) // 2, (T - t2.height) // 2)); sheet.paste(bg.convert('RGB'), (cx, cy))
        d.rectangle([cx - 1, cy - 1, cx + T, cy + T], outline=(60, 160, 70) if v == 'PASS' else (210, 50, 40), width=2)
        d.text((cx, cy + T + 4), name, fill=(27, 23, 53)); d.text((cx, cy + T + 16), v, fill=(60, 140, 70) if v == 'PASS' else (210, 50, 40))
    sheet.save(os.path.join(OUT, 'planche-toutes-textures.png')); print('planche ok', npass, '/', len(items))

main()
