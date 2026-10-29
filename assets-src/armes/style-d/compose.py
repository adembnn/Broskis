"""Turns the Blender passes into the style-D deliverables (system Python: PIL + numpy).

    python compose.py images <workdir> <outroot> [name ...]   # grand / silhouette / 52px per weapon
    python compose.py board <outroot>                          # planche-8-armes.png

<workdir> holds <name>-flat.png (flat colours + inverted-hull outline), <name>-shade.png
(white diffuse lit by one sun, drives the 3 toon steps), <name>-mask.png (shiny mask) and
<name>-info.json. Output: <outroot>/<name>/{grand,silhouette,52px}.png + info.json.
"""
import sys, os, json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
KRAFT = (0xC4, 0x9A, 0x6C)
CARD = (236, 214, 178)
INK = (40, 25, 15)

# name -> (title, category, rarity, current picture, absurd part)
META = {
    'duck':     ('Quack Attack', 'Grenade', 'Common', 'duck.png', 'bague de grenade géante'),
    'pan':      ('Pan of Steel', 'Bouclier', 'Common', 'pan.png', 'klaxon de vélo'),
    'banana':   ('Boomernana', 'Lancer', 'Common', 'banana.png', 'faux œil + serre-câble'),
    'stapler':  ('Crimson Clincher', 'Tir', 'Rare', 'stapler.png', 'lance-pierre scotché'),
    'baguette': ('Crust Buster', 'Tir', 'Rare', 'baguette.png', 'quartier de fromage'),
    'chair':    ('Spin Blocker', 'Bouclier', 'Rare', 'chair.png', 'hélice géante sur tige'),
    'gnome':    ('Gnome Wrecker', 'Lancer', 'Rare', 'gnome.png', 'fusée scotchée'),
    'phone':    ('Doom Scroller', 'Grenade', 'Epic', 'phone.png', 'fagot de dynamite'),
}
ORDER = ['duck', 'pan', 'banana', 'stapler', 'baguette', 'chair', 'gnome', 'phone']
RARITY_COL = {'Common': (150, 150, 150), 'Rare': (40, 120, 220), 'Epic': (150, 60, 200), 'Legendary': (230, 150, 20)}


def F(n, s):
    return ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', s)


def load(work, name):
    return np.asarray(Image.open(work + '/' + name).convert('RGBA'), dtype=np.float32) / 255.0


def srgb2lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def tone(work, name):
    flat = load(work, f'{name}-flat.png')
    shade = load(work, f'{name}-shade.png')
    mask = load(work, f'{name}-mask.png')
    cs = np.clip(srgb2lin(shade[..., :3].mean(axis=2)) / 0.8, 0, 1)
    a_obj = shade[..., 3]
    shiny = (mask[..., 0] > 0.5)[..., None].astype(np.float32)
    mid = ((cs >= 0.22) & (cs < 0.58)).astype(np.float32)[..., None]
    dark = (cs < 0.22).astype(np.float32)[..., None]
    lit = 1 - mid - dark
    T3 = lit * 1.0 + mid * np.array([0.84, 0.86, 0.92], np.float32) + dark * np.array([0.60, 0.64, 0.78], np.float32)
    Teff = 1.0 * (1 - a_obj[..., None]) + T3 * a_obj[..., None]
    rgb = np.clip(flat[..., :3] * Teff, 0, 1)
    glint = ((cs > 0.93)[..., None] * shiny * a_obj[..., None]).astype(np.float32)
    rgb = rgb * (1 - 0.55 * glint) + 0.55 * glint
    return np.dstack([rgb, flat[..., 3]])


def to_img(arr):
    return Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')


def fit_square(im, size=1024, margin=0.06):
    a = np.asarray(im)[..., 3]
    ys, xs = np.where(a > 8)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    w, h = im.size
    s = int(size * (1 - 2 * margin)) / max(w, h)
    im = im.convert('RGBa').resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    canvas.paste(im, ((size - im.size[0]) // 2, (size - im.size[1]) // 2))
    return canvas


def deliver(out, name, im):
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, 'grand.png'))
    a = np.asarray(im)[..., 3] > 127
    Image.fromarray(np.where(a, 0, 255).astype(np.uint8), 'L').convert('RGB').save(os.path.join(d, 'silhouette.png'))
    small = im.convert('RGBa').resize((52, 52), Image.LANCZOS).convert('RGBA')
    small.resize((208, 208), Image.NEAREST).save(os.path.join(d, '52px.png'))
    small.save(os.path.join(d, '52px-reel.png'))


def images(work, out, names):
    for n in names:
        im = to_img(tone(work, n))
        deliver(out, n, fit_square(im))
        shutil.copy(os.path.join(work, f'{n}-info.json'), os.path.join(out, n, 'info.json'))
        print(n, 'ok')


def board(out):
    W = 2000
    pad, gap = 30, 14
    colw = (W - 2 * pad - gap * 7) // 8
    head = 150
    rows = [colw, colw, colw, 250]
    H = pad + 160 + head + sum(rows) + gap * 4 + 190 + pad
    bd = Image.new('RGB', (W, H), KRAFT)
    d = ImageDraw.Draw(bd)
    d.text((pad, pad), "Les 8 armes en style D · bricolage de tournée", font=F('arialbd', 42), fill=INK)
    d.text((pad, pad + 54), "Rien de visuel n'est retenu avant validation d'Adem.", font=F('arialbd', 26), fill=(150, 40, 20))
    d.text((pad, pad + 90), "Haut en bas : l'arme actuelle (rendu du jeu) · la nouvelle en grand · silhouette noire · 52 px agrandi ×4 (taille réelle à droite). Rien n'est lissé.", font=F('arial', 22), fill=(60, 40, 25))
    d.text((pad, pad + 118), "Budget : 3 000 triangles par arme au plus (le contour double le maillage dans le jeu, plafond 6 000).", font=F('arial', 22), fill=(60, 40, 25))
    y0 = pad + 160
    ys = []
    y = y0 + head
    for h in rows:
        ys.append(y)
        y += h + gap
    for i, n in enumerate(ORDER):
        title, cat, rar, cur, absurd = META[n]
        info = json.load(open(os.path.join(out, n, 'info.json')))
        x = pad + i * (colw + gap)
        d.rounded_rectangle((x, y0, x + colw, y0 + head - 10), 12, fill=CARD)
        d.text((x + 10, y0 + 8), title, font=F('arialbd', 21), fill=INK)
        d.text((x + 10, y0 + 38), cat, font=F('arial', 18), fill=(60, 40, 25))
        d.rounded_rectangle((x + 10, y0 + 66, x + 10 + 104, y0 + 92), 8, fill=RARITY_COL[rar])
        d.text((x + 20, y0 + 68), rar, font=F('arialbd', 20), fill=(255, 255, 255))
        d.text((x + 10, y0 + 100), f"{info['tris']:,} tris".replace(',', ' '), font=F('arialbd', 19), fill=(120, 40, 20))
        d.text((x + 10, y0 + 124), '', font=F('arial', 16), fill=INK)
        # row 0: current
        c = Image.open(os.path.join(REPO, 'reports/armes-catalogue/img', cur)).convert('RGBA')
        c = c.resize((colw, colw), Image.LANCZOS)
        cell = Image.new('RGB', (colw, colw), (214, 190, 150))
        cell.paste(c, (0, 0), c)
        bd.paste(cell, (x, ys[0]))
        # row 1: new, big
        g = Image.open(os.path.join(out, n, 'grand.png')).convert('RGBA').resize((colw, colw), Image.LANCZOS)
        bd.paste(g, (x, ys[1]), g)
        # row 2: silhouette
        s = Image.open(os.path.join(out, n, 'silhouette.png')).resize((colw, colw), Image.LANCZOS)
        bd.paste(s, (x, ys[2]))
        # row 3: 52 px x4 + true size
        s52 = Image.open(os.path.join(out, n, '52px.png')).convert('RGBA')
        tiny = Image.open(os.path.join(out, n, '52px-reel.png')).convert('RGBA')
        cell = Image.new('RGB', (colw, rows[3]), CARD)
        cell.paste(s52, ((colw - 208) // 2, 8), s52)
        cell.paste(tiny, (colw - 52 - 6, rows[3] - 52 - 6), tiny)
        ImageDraw.Draw(cell).text((8, rows[3] - 24), 'taille réelle →', font=F('arial', 16), fill=(60, 40, 25))
        bd.paste(cell, (x, ys[3]))
    # captions under the board: the absurd part per weapon
    yc = ys[3] + rows[3] + gap + 6
    d.text((pad, yc), 'Pièce absurde (grandit avec la rareté : petite en Common, moyenne en Rare, grosse en Epic) :', font=F('arialbd', 22), fill=INK)
    for i, n in enumerate(ORDER):
        title, cat, rar, cur, absurd = META[n]
        x = pad + i * (colw + gap)
        d.text((x, yc + 40), title, font=F('arialbd', 17), fill=INK)
        words = absurd.split(' ')
        line, ly = '', yc + 66
        for w in words:
            if d.textlength(line + ' ' + w, font=F('arial', 17)) > colw:
                d.text((x, ly), line.strip(), font=F('arial', 17), fill=(60, 40, 25)); ly += 22; line = ''
            line += ' ' + w
        d.text((x, ly), line.strip(), font=F('arial', 17), fill=(60, 40, 25))
    for lab, ry in (('ACTUELLE', ys[0]), ('NOUVELLE', ys[1]), ('SILHOUETTE', ys[2]), ('52 PX ×4', ys[3])):
        d.text((pad + 6, ry + 4), lab, font=F('arialbd', 15), fill=(90, 50, 30))
    bd = bd.crop((0, 0, W, yc + 150))
    bd.save(os.path.join(out, 'planche-8-armes.png'))
    print('board', bd.size)


def board_big(out):
    """2 rows x 4: each weapon about 470 px wide, no 52 px row (readable on screen)."""
    W, pad, gap = 2000, 30, 20
    colw = (W - 2 * pad - gap * 3) // 4
    cell_h = colw + 70
    H = pad + 90 + 2 * (cell_h + gap)
    bd = Image.new('RGB', (W, H), KRAFT)
    d = ImageDraw.Draw(bd)
    d.text((pad, pad), "Les 8 armes en style D · en grand", font=F('arialbd', 38), fill=INK)
    d.text((pad, pad + 48), "Rien de visuel n'est retenu avant validation d'Adem.", font=F('arialbd', 24), fill=(150, 40, 20))
    for i, n in enumerate(ORDER):
        title, cat, rar, cur, absurd = META[n]
        x = pad + (i % 4) * (colw + gap)
        y = pad + 90 + (i // 4) * (cell_h + gap)
        d.rounded_rectangle((x, y, x + colw, y + cell_h), 14, fill=CARD)
        d.text((x + 14, y + 10), title, font=F('arialbd', 26), fill=INK)
        d.rounded_rectangle((x + colw - 140, y + 12, x + colw - 14, y + 42), 8, fill=RARITY_COL[rar])
        d.text((x + colw - 128, y + 14), rar, font=F('arialbd', 22), fill=(255, 255, 255))
        d.text((x + 14, y + 44), f"{cat} · {absurd}", font=F('arial', 19), fill=(60, 40, 25))
        g = Image.open(os.path.join(out, n, 'grand.png')).convert('RGBA').resize((colw, colw), Image.LANCZOS)
        bd.paste(g, (x, y + 70), g)
    bd.save(os.path.join(out, 'planche-8-armes-grand.png'))
    print('board big', bd.size)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'images':
        images(sys.argv[2], sys.argv[3], sys.argv[4:] or ORDER)
    elif mode == 'big':
        board_big(sys.argv[2])
    else:
        board(sys.argv[2])
