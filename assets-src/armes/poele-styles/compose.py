"""Turns the Blender passes into the final style-test images (system Python: PIL + numpy).

    python compose.py <workdir with A-flat.png ...> <outdir>

Per direction X: <workdir>/X-flat.png (flat colours + inverted-hull outline), X-shade.png
(white diffuse lit by one sun, used for the toon steps), D-mask.png (steel mask) and X-info.json.
Writes X-grand.png (1024, transparent), X-silhouette.png, X-52px.png (52 px then x4 nearest),
and planche-poele.png. 'actuelle' comes from reports/armes-catalogue/img/pan.png.
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

work, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
KRAFT = (0xC4, 0x9A, 0x6C)


def load(name):
    return np.asarray(Image.open(os.path.join(work, name)).convert('RGBA'), dtype=np.float32) / 255.0


def srgb2lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def hexrgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


def cos_map(shade):
    """sun-lit cosine recovered from the white-diffuse pass (albedo 0.8, sun = pi)."""
    return np.clip(srgb2lin(shade[..., :3].mean(axis=2)) / 0.8, 0, 1), shade[..., 3]


def apply_tone(flat, T3, a_obj):
    """multiply the flat colour by a tone only where the object (not the outline hull) is visible."""
    Teff = 1.0 * (1 - a_obj[..., None]) + T3 * a_obj[..., None]
    rgb = np.clip(flat[..., :3] * Teff, 0, 1)
    return np.dstack([rgb, flat[..., 3]])


# ------------------------------------------------------------------ A
def style_A():
    flat, shade = load('A-flat.png'), load('A-shade.png')
    cs, a_obj = cos_map(shade)
    dark = (cs < 0.30).astype(np.float32)[..., None]
    shadow_tint = np.array([0.66, 0.56, 0.74], dtype=np.float32)
    T3 = 1.0 * (1 - dark) + shadow_tint * dark
    return apply_tone(flat, T3, a_obj)


# ------------------------------------------------------------------ D
def style_D():
    flat, shade, mask = load('D-flat.png'), load('D-shade.png'), load('D-mask.png')
    cs, a_obj = cos_map(shade)
    steel = (mask[..., 0] > 0.5)[..., None].astype(np.float32)
    mid = ((cs >= 0.22) & (cs < 0.58)).astype(np.float32)[..., None]
    dark = (cs < 0.22).astype(np.float32)[..., None]
    lit = 1 - mid - dark
    T3 = lit * 1.0 + mid * np.array([0.84, 0.86, 0.92], np.float32) + dark * np.array([0.60, 0.64, 0.78], np.float32)
    img = apply_tone(flat, T3, a_obj)
    # stylised glint band on the steel only
    glint = ((cs > 0.93)[..., None] * steel * a_obj[..., None]).astype(np.float32)
    rgb = img[..., :3] * (1 - 0.65 * glint) + 0.65 * glint * np.array([1, 1, 1], np.float32)
    return np.dstack([rgb, img[..., 3]])


# ------------------------------------------------------------------ C
def halftone(cov, cell, angle_deg=45.0):
    """binary dot screen: ink where coverage > pattern; pattern grows dots from cell centres."""
    h, w = cov.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angle_deg)
    u = (xx * np.cos(a) + yy * np.sin(a)) / cell
    v = (-xx * np.sin(a) + yy * np.cos(a)) / cell
    pat = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + 0.5   # 1 at dot centre, 0 between
    # dot area ~ coverage: ink where pat > 1 - mapped coverage (pat is not uniform; cheap monotone map)
    thr = 1 - np.clip(cov, 0, 1) * 1.15
    return (pat > thr).astype(np.float32) * (cov > 0.02)


def shift(a, dx, dy):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]
    return out


def style_C():
    flat, shade = load('C-flat.png'), load('C-shade.png') if os.path.exists(os.path.join(work, 'C-shade.png')) else None
    cs, a_obj = cos_map(shade)
    a = flat[..., 3]
    red, tint, blue = flat[..., 0], flat[..., 1], flat[..., 2]
    # halftone shadows in blue ink: coverage rises as the surface turns away from the sun
    shadow_cov = np.clip((0.62 - cs) / 0.62, 0, 1) ** 0.9 * 0.85
    base = tint * 0.13                                        # pale tint on the bowl interior
    cov = np.maximum(shadow_cov, base) * a_obj
    ht = halftone(cov, cell=22.0)
    blue_cov = np.clip(np.maximum(blue, ht), 0, 1)
    rng = np.random.default_rng(3)
    grain = rng.normal(0, 1, a.shape).astype(np.float32)
    grain = np.asarray(Image.fromarray(((grain * 40 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255 - 0.5
    ink_noise = 1 - 0.14 * np.clip(grain * 6 + 0.5, 0, 1)    # uneven ink
    DX = 6
    red_l = shift(red * a, DX, 5) * ink_noise
    blue_l = shift(blue_cov * a, -DX // 2, -3) * ink_noise
    alpha = np.clip(np.maximum.reduce([a, red_l, blue_l]), 0, 1)
    paper = hexrgb('#F2E7CE')
    red_ink, blue_ink = hexrgb('#C9452E'), hexrgb('#1D2A58')
    paper_img = paper[None, None, :] * (1 - 0.05 * (grain[..., None] * 4))
    layer_r = 1 - red_l[..., None] * (1 - red_ink[None, None, :])
    layer_b = 1 - blue_l[..., None] * (1 - blue_ink[None, None, :])
    rgb = np.clip(paper_img * layer_r * layer_b, 0, 1)
    return np.dstack([rgb, alpha])


# ------------------------------------------------------------------ common output
def to_img(arr):
    return Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')


def fit_square(im, size=1024, margin=0.06):
    a = np.asarray(im)[..., 3]
    ys, xs = np.where(a > 8)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    im = im.crop(box)
    w, h = im.size
    inner = int(size * (1 - 2 * margin))
    s = inner / max(w, h)
    im = im.convert('RGBa').resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    canvas.paste(im, ((size - im.size[0]) // 2, (size - im.size[1]) // 2))
    return canvas


def deliver(tag, im1024):
    im1024.save(os.path.join(out, f'{tag}-grand.png'))
    a = np.asarray(im1024)[..., 3] > 127
    sil = np.where(a, 0, 255).astype(np.uint8)
    Image.fromarray(sil, 'L').convert('RGB').save(os.path.join(out, f'{tag}-silhouette.png'))
    small = im1024.convert('RGBa').resize((52, 52), Image.LANCZOS).convert('RGBA')
    small.resize((208, 208), Image.NEAREST).save(os.path.join(out, f'{tag}-52px.png'))


def main():
    results = {}
    for tag, fn in (('A', style_A), ('C', style_C), ('D', style_D)):
        im = to_img(fn())
        im = im.convert('RGBa').resize((1024, 1024), Image.LANCZOS).convert('RGBA')
        results[tag] = fit_square(im)
        deliver(tag, results[tag])
        print(tag, 'ok')
    cur = Image.open(os.path.join(REPO, 'reports/armes-catalogue/img/pan.png')).convert('RGBA')
    results['actuelle'] = fit_square(cur)
    deliver('actuelle', results['actuelle'])
    board(results)


def board(results):
    info = {t: json.load(open(os.path.join(work, f'{t}-info.json'))) for t in 'ACD'}
    F = lambda n, s: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', s)
    W = 2000
    lab_w, gap, pad = 150, 24, 30
    colw = (W - lab_w - pad - gap * 4) // 4
    head_h = 150
    row_h = [colw, colw, 260]
    H = pad + 90 + head_h + sum(row_h) + gap * 3 + 40 + pad
    bd = Image.new('RGB', (W, H), KRAFT)
    d = ImageDraw.Draw(bd)
    d.text((pad, pad), "Pan of Steel : test de style, 3 directions (rien n'est retenu)", font=F('arialbd', 40), fill=(40, 25, 15))
    d.text((pad, pad + 52), "Common, bouclier, trait loud. Même caméra, mêmes lumières. Image cadrée dans un carré, comme une icône.", font=F('arial', 24), fill=(60, 40, 25))
    cols = [
        ('actuelle', 'ACTUELLE', 'disque bleu-gris, manche fin', '3 948 triangles'),
        ('A', 'A · Brawl Stars, encre épaisse', 'rouge / crème / jaune, contour 4 %', f"{info['A']['tris']:,} tris (+ contour {info['A']['tris_hull']:,})".replace(',', ' ')),
        ('C', "C · Sérigraphie de Nigel", '2 encres sur papier, trame, lambeau', f"{info['C']['tris']:,} tris (+ contour {info['C']['tris_hull']:,})".replace(',', ' ')),
        ('D', 'D · Bricolage de tournée', 'acier, gaffer, klaxon de vélo', f"{info['D']['tris']:,} tris (+ contour {info['D']['tris_hull']:,})".replace(',', ' ')),
    ]
    y0 = pad + 100
    rows_y = []
    y = y0 + head_h
    for h in row_h:
        rows_y.append(y)
        y += h + gap
    for i, (tag, t1, t2, t3) in enumerate(cols):
        x = lab_w + pad + i * (colw + gap)
        d.rounded_rectangle((x, y0, x + colw, y0 + head_h - 14), 14, fill=(236, 214, 178))
        d.text((x + 16, y0 + 12), t1, font=F('arialbd', 27), fill=(35, 22, 12))
        d.text((x + 16, y0 + 56), t2, font=F('arial', 22), fill=(60, 40, 25))
        d.text((x + 16, y0 + 92), t3, font=F('arialbd', 22), fill=(120, 40, 20))
        # row 1: big
        r1 = results[tag].resize((colw, colw), Image.LANCZOS)
        card = Image.new('RGBA', (colw, colw), (0, 0, 0, 0))
        bd.paste(r1, (x, rows_y[0]), r1)
        # row 2: silhouette on white
        sil = Image.open(os.path.join(out, f'{tag}-silhouette.png')).resize((colw, colw), Image.LANCZOS)
        bd.paste(sil, (x, rows_y[1]))
        # row 3: 52 px x4
        s52 = Image.open(os.path.join(out, f'{tag}-52px.png'))
        cell = Image.new('RGB', (colw, row_h[2]), (236, 214, 178))
        cell.paste(s52, ((colw - 208) // 2, 14), s52)
        # same icon at true size (x1) for reference
        tiny = s52.resize((52, 52), Image.NEAREST)
        cell.paste(tiny, (colw - 52 - 14, row_h[2] - 52 - 14), tiny)
        ImageDraw.Draw(cell).text((14, row_h[2] - 34), 'à droite : taille réelle', font=F('arial', 18), fill=(60, 40, 25))
        bd.paste(cell, (x, rows_y[2]))
    for lab, ry, rh in (('GRAND', rows_y[0], row_h[0]), ('SILHOUETTE', rows_y[1], row_h[1]), ('52 PX ×4', rows_y[2], row_h[2])):
        im = Image.new('RGBA', (rh, 50), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 4), lab, font=F('arialbd', 30), fill=(40, 25, 15))
        im = im.rotate(90, expand=True)
        bd.paste(im, (pad + 40, ry), im)
    bd.save(os.path.join(out, 'planche-poele.png'))
    print('board', bd.size)


if __name__ == '__main__':
    main()
