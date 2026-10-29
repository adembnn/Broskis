"""Peint la texture unique de The Local Kid (1024 x 1024), style B « Brawl Stars » : aplats nets, 2 a 3 tons par matiere,
encre epaisse, motifs >= 24 px. Python systeme (numpy, scipy, Pillow), pas Blender.

    python make_atlas.py            -> _build/localkid_atlas.png + _build/layout.json

Contenu : 10 rampes de 3 tons (ombre | base | lumiere) que la modelisation echantillonne par sommet (voir build_localkid.py :
l'ombre et la lumiere sont posees par la direction de la normale, avec une frontiere nette), plus 3 decalques peints
(visage, masque de papier, etoile du sweat, poche). Ecrit uniquement sous _build/ (non commite) ; la texture finale est
embarquee dans le .glb.
"""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw
import scipy.ndimage as nd
from localkid_params import *

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, '_build')
SS = 4   # surechantillonnage des decalques


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def star(cx, cy, ro, ri, rot_deg):
    pts = []
    for k in range(10):
        r = ro if k % 2 == 0 else ri
        a = math.radians(rot_deg - 90 + k * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def new_decal(w, h, bg):
    im = Image.new('RGB', (w * SS, h * SS), hexrgb(bg))
    return im, ImageDraw.Draw(im)


def down(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


# ------------------------------------------------------------------ visage
def paint_face():
    W = H = 256
    px = lambda x: 128 + x / FACE_W * W                   # monde -> pixel de la case
    pz = lambda z: 128 - (z - FACE_ZC) / FACE_W * H
    S = RAMPS['skin']; ink = hexrgb(INK)
    im, d = new_decal(W, H, S[1])
    f = lambda v: v * SS
    def ell(cx, cz, rx, rz, fill):
        d.ellipse([f(px(cx) - rx / FACE_W * W), f(pz(cz) - rz / FACE_W * H), f(px(cx) + rx / FACE_W * W), f(pz(cz) + rz / FACE_W * H)], fill=hexrgb(fill) if isinstance(fill, str) else fill)
    # tons : lumiere au front et aux joues, ombre sous la bouche
    ell(0.0, 2.17, 0.30, 0.085, S[2])
    for sx in (-1, 1):
        ell(sx * 0.30, 1.60, 0.10, 0.075, S[2])
    ell(0.0, 1.30, 0.40, 0.11, S[0])
    # yeux : ovales d'encre avec reflets (le trou du masque les cadre)
    for sx in (-1, 1):
        ell(sx * EYE_X, EYE_Z, 0.078, 0.095, ink)
        ell(sx * EYE_X - 0.026, EYE_Z + 0.036, 0.026, 0.026, '#FFFFFF')
        ell(sx * EYE_X + 0.028, EYE_Z - 0.04, 0.012, 0.012, '#FFFFFF')
    # sourcils : traits epais, bout interieur plus bas (determine)
    for sx in (-1, 1):
        a = (sx * 0.075, BROW_Z - 0.035); b = (sx * 0.30, BROW_Z + 0.04)
        d.line([f(px(a[0])), f(pz(a[1])), f(px(b[0])), f(pz(b[1]))], fill=ink, width=f(11))
        for p in (a, b):
            d.ellipse([f(px(p[0]) - 5.5), f(pz(p[1]) - 5.5), f(px(p[0]) + 5.5), f(pz(p[1]) + 5.5)], fill=ink)
    # nez : petit arc sous la bosse
    d.arc([f(px(-0.055)), f(pz(1.725)), f(px(0.055)), f(pz(1.625))], 20, 160, fill=ink, width=f(7))
    # bouche : grand sourire en croissant, rangee de dents, fossette
    cx, cz, wd, dp = 0.0, MOUTH_Z, 0.17, 0.085
    top = [(cx + wd * math.cos(math.radians(a)), cz + 0.03 - 0.0 * math.sin(math.radians(a))) for a in (180, 0)]
    pts = [(px(cx - wd), pz(cz + 0.035))]
    for k in range(0, 21):
        a = math.pi * k / 20
        pts.append((px(cx - wd * math.cos(a)), pz(cz + 0.035 - dp * math.sin(a))))
    pts.append((px(cx + wd), pz(cz + 0.035)))
    d.polygon([(f(x), f(y)) for x, y in pts], fill=ink)
    d.polygon([(f(px(cx - wd * 0.78)), f(pz(cz + 0.034))), (f(px(cx + wd * 0.78)), f(pz(cz + 0.034))),
               (f(px(cx + wd * 0.70)), f(pz(cz + 0.034 - 0.028))), (f(px(cx - wd * 0.70)), f(pz(cz + 0.034 - 0.028)))], fill=hexrgb('#FFF9EA'))
    d.line([f(px(cx - wd)), f(pz(cz + 0.035)), f(px(cx + wd)), f(pz(cz + 0.035))], fill=ink, width=f(7))
    d.line([f(px(cx + wd + 0.01)), f(pz(cz + 0.07)), f(px(cx + wd + 0.035)), f(pz(cz + 0.045))], fill=ink, width=f(7))
    return down(im, W, H)


# ------------------------------------------------------------------ masque de papier (patch (s, t) -> case de 384 px)
def paint_mask():
    W = H = 384
    k = W / 256.0                                         # les constantes ci-dessous sont celles du dessin a 256 px
    P = RAMPS['paper']; R = RAMPS['hoodie']; ink = hexrgb(INK)
    im, d = new_decal(W, H, P[1])
    f = lambda v: v * k * SS
    # tons du papier : lumiere en haut a gauche, ombre en bas (pli)
    d.ellipse([f(-60), f(-70), f(170), f(60)], fill=hexrgb(P[2]))
    d.polygon([(f(0), f(212)), (f(256), f(190)), (f(256), f(256)), (f(0), f(256))], fill=hexrgb(P[0]))
    # grande etoile rouge sur le front et le nez, ton d'ombre decale puis ton de base
    cx, cy = 128, 104
    pts = star(cx, cy, 104, 50, -8)
    d.polygon([(f(x + 7), f(y + 7)) for x, y in pts], fill=hexrgb(R[0]))
    d.polygon([(f(x), f(y)) for x, y in pts], fill=hexrgb(R[1]))
    d.polygon([(f(pts[0][0]), f(pts[0][1] + 6)), (f(pts[1][0] - 6), f(pts[1][1] + 6)), (f(pts[9][0] + 6), f(pts[9][1] + 6))], fill=hexrgb(R[2]))
    d.polygon([(f(x), f(y)) for x, y in pts], outline=ink, width=int(8 * k * SS))
    # anneaux d'encre autour des trous d'oeil (les trous eux-memes sont dans la geometrie)
    e = EYEHOLE
    for sx in (-1, 1):
        ex = (sx * e['s'] + 1) / 2 * 256; ey = (1 - e['t']) * 256
        rx, ry = e['rs'] * 128, e['rt'] * 256
        d.ellipse([f(ex - rx - 9), f(ey - ry - 9), f(ex + rx + 9), f(ey + ry + 9)], fill=ink)
        d.ellipse([f(ex - rx + 2), f(ey - ry + 2), f(ex + rx - 2), f(ey + ry - 2)], fill=hexrgb(P[1]))
    # bord du papier : cadre d'encre
    d.rectangle([0, 0, W * SS - 1, H * SS - 1], outline=ink, width=int(10 * k * SS))
    return down(im, W, H)


# ------------------------------------------------------------------ etoile du sweat (transfert thermocolle)
def paint_star():
    W = H = 192
    R = RAMPS['hoodie']; P = RAMPS['paper']; ink = hexrgb(INK)
    im, d = new_decal(W, H, R[1])
    f = lambda v: v * SS
    cx, cy = 96, 100
    d.polygon([(f(x + 8), f(y + 8)) for x, y in star(cx, cy, 78, 38, 12)], fill=hexrgb(R[0]))
    d.polygon([(f(x), f(y)) for x, y in star(cx, cy, 78, 38, 12)], fill=hexrgb(P[1]), outline=ink, width=f(7))
    return down(im, W, H)


# ------------------------------------------------------------------ poche kangourou peinte (pas de geometrie : plus de coussin ni de coin d'encre)
def paint_pocket():
    W, H = 192, 80
    R = RAMPS['hoodie']; ink = hexrgb(INK)
    im, d = new_decal(W, H, R[1])
    f = lambda v: v * SS
    # poche : trapeze un peu plus sombre cerne d'encre (traits epais : pas de coutures fines), deux ouvertures en biais
    poly = [(14, 10), (178, 10), (190, 74), (2, 74)]
    d.polygon([(f(x), f(y)) for x, y in poly], fill=hexrgb(R[0]))
    d.line([(f(x), f(y)) for x, y in poly + [poly[0]]], fill=ink, width=f(8), joint='curve')
    for (x0, y0, x1, y1) in ((28, 30, 14, 62), (164, 30, 178, 62)):
        d.line([(f(x0), f(y0)), (f(x1), f(y1))], fill=ink, width=f(9))
    return down(im, W, H)


# ------------------------------------------------------------------ rampes
def paint_ramp(name):
    cols = RAMPS[name]
    im = Image.new('RGB', (RAMP_W, RAMP_H))
    d = ImageDraw.Draw(im)
    for k, c in enumerate(cols):
        d.rectangle([k * SW, 0, (k + 1) * SW - 1, RAMP_H - 1], fill=hexrgb(c))
    return im


def finish(canvas, path):
    a = np.asarray(canvas).copy()
    # remplissage des marges : chaque pixel vide prend la couleur du plus proche pixel peint (pas de fuite de noir aux mips)
    empty = a[..., 3] == 0
    idx = nd.distance_transform_edt(empty, return_distances=False, return_indices=True)
    a = a[tuple(idx)]
    a[..., 3] = 255
    Image.fromarray(a, 'RGBA').save(path)


def build():
    os.makedirs(BUILD, exist_ok=True)
    painters = {'face': paint_face, 'star': paint_star, 'pocket': paint_pocket, 'mask': paint_mask}
    for tex, layout in TEXTURES.items():
        canvas = Image.new('RGBA', (TEX_SIZE, TEX_SIZE), (0, 0, 0, 0))
        for name, rect in layout.items():
            im = painters[name]() if name in painters else paint_ramp(name[5:])
            assert im.size == (rect[2], rect[3]), (name, im.size, rect)
            canvas.paste(im.convert('RGBA'), rect[:2])
        out = os.path.join(BUILD, f'tex_{tex}.png')
        finish(canvas, out)
        print('texture ->', out)
    json.dump({'size': TEX_SIZE, 'textures': TEXTURES, 'ramps': {n: list(RAMPS[n]) for n in RAMPS}, 'sw': SW}, open(os.path.join(BUILD, 'layout.json'), 'w'), indent=1)


if __name__ == '__main__':
    build()
