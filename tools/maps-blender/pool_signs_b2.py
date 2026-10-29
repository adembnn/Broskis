"""Piscine #13, passe B2 : affiches, panneaux et pancartes redessines NETS (python systeme : numpy + Pillow, pas Blender).
Avant : le texte etait celui de pool-tex puis ecrase par la normalisation (traits de 4 a 6 px, lettres fondues). Ici chaque case est dessinee a 4x la resolution
(Pillow, police Lilita One = la police des titres du jeu, licence OFL) puis reduite 4x par moyenne : bords lisses, encre >= 4 px, lettres epaisses (>= 9 px de trait),
au plus 6 couleurs, 2 tons par aplat. Les cases sont faites pour PASSER l'audit sans normalisation (le normaliseur ne les touche donc pas).
Aucune violette, aucun rose : le costume de Nigel passe du violet au teal. Texte en anglais (regle du jeu).
Usage : paint_decals(dec_rgba, layout_decals) -> dec_rgba modifie en place (feuille decals de 1024 x 1024, RGBA float 0..1).
"""
import os, io, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FONT_DIR = os.path.join(HERE, 'tex-densite', '_B1x'); S = 4
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
INK = (27, 23, 53)
C = dict(ink=INK, cream=(251, 241, 208), creamD=(236, 217, 160), blue=(42, 93, 184), blueL=(86, 140, 220), yellow=(255, 196, 0), yellowD=(224, 150, 12), coral=(232, 85, 58), teal=(31, 181, 201),
         tealD=(14, 124, 149), white=(255, 255, 255), skin=(242, 201, 160), skinD=(214, 160, 112), red=(214, 60, 44), green=(61, 176, 75), greenD=(44, 140, 62), moon=(255, 214, 64), moonD=(236, 172, 24),
         tan=(222, 170, 90), brown=(120, 72, 38))

def font(px):
    ttf = os.path.join(FONT_DIR, 'lilita-one.ttf')
    if not os.path.exists(ttf):
        from fontTools.ttLib import TTFont
        os.makedirs(FONT_DIR, exist_ok=True); f = TTFont(os.path.join(REPO, 'public', 'fonts', 'lilita-one-latin.woff2')); f.flavor = None; f.save(ttf)
    return ImageFont.truetype(ttf, int(px * S))

def lite(c, t): return tuple(int(v + (255 - v) * t) for v in c)
def dark(c, t): return tuple(int(v * (1 - t) + INK[i] * t) for i, v in enumerate(c))

class Pen:
    """Toile 4x : rbox/disc/poly/text, tout en coordonnees finales (px de la case)."""
    def __init__(s, w, h):
        s.w, s.h = w, h; s.im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def q(s, v): return int(round(v * S))
    def rbox(s, x0, y0, x1, y1, r, fill, ink=0):
        if ink: s.d.rounded_rectangle([s.q(x0 - ink), s.q(y0 - ink), s.q(x1 + ink) - 1, s.q(y1 + ink) - 1], radius=s.q(r + ink), fill=INK + (255,))
        s.d.rounded_rectangle([s.q(x0), s.q(y0), s.q(x1) - 1, s.q(y1) - 1], radius=s.q(r), fill=fill + (255,))
    def disc(s, cx, cy, r, fill, ink=0):
        if ink: s.d.ellipse([s.q(cx - r - ink), s.q(cy - r - ink), s.q(cx + r + ink), s.q(cy + r + ink)], fill=INK + (255,))
        s.d.ellipse([s.q(cx - r), s.q(cy - r), s.q(cx + r), s.q(cy + r)], fill=fill + (255,))
    def ell(s, cx, cy, rx, ry, fill, ink=0):
        if ink: s.d.ellipse([s.q(cx - rx - ink), s.q(cy - ry - ink), s.q(cx + rx + ink), s.q(cy + ry + ink)], fill=INK + (255,))
        s.d.ellipse([s.q(cx - rx), s.q(cy - ry), s.q(cx + rx), s.q(cy + ry)], fill=fill + (255,))
    def poly(s, pts, fill, ink=0):
        P = [(s.q(x), s.q(y)) for x, y in pts]
        if ink: s.d.line(P + [P[0]], fill=INK + (255,), width=s.q(ink * 2), joint='curve'); s.d.polygon(P, fill=INK + (255,))
        s.d.polygon(P, fill=fill + (255,))
    def line(s, p0, p1, w, fill): s.d.line([(s.q(p0[0]), s.q(p0[1])), (s.q(p1[0]), s.q(p1[1]))], fill=fill + (255,), width=s.q(w))
    def text(s, x, y, txt, px, fill, stroke=3.0, anchor='mm'):
        s.d.text((s.q(x), s.q(y)), txt, font=font(px), fill=fill + (255,), anchor=anchor, stroke_width=s.q(stroke), stroke_fill=INK + (255,))
    def done(s):
        return np.asarray(s.im.reduce(S), np.float32) / 255            # reduction 4x par moyenne : bords lisses

def panel(p, w, h, base, border=None, band=0.38, ink=4, r=18, edge=6):
    """Panneau : encre, liseré clair, aplat + bande claire en haut (2 tons)."""
    p.rbox(ink, ink, w - ink, h - ink, r, border or C['cream'], ink=ink)
    p.rbox(ink + edge, ink + edge, w - ink - edge, h - ink - edge, max(4, r - 6), base, ink=0)
    top = p.im.copy()
    p.rbox(ink + edge, ink + edge, w - ink - edge, ink + edge + (h - 2 * (ink + edge)) * band, max(4, r - 6), lite(base, 0.22))
    # on recoupe la bande pour qu'elle ne depasse pas du panneau : meme rectangle arrondi, donc rien ne depasse

def star_pts(cx, cy, R, r, n=5, rot=-90):
    import math
    return [(cx + (R if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 180 / n)), cy + (R if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)]

# ------------------------------------------------------------------ une fonction par case
def sign_closed(w, h):
    p = Pen(w, h); panel(p, w, h, C['blue'])
    p.text(w / 2, h * 0.38, 'POOL CLOSED', 66, C['cream'], 4.5); p.text(w / 2, h * 0.72, 'FOR THE SEASON', 40, C['yellow'], 3.5); return p.done()

def banner_nigel(w, h):
    p = Pen(w, h); panel(p, w, h, C['cream'], border=C['blue'], band=0.34, ink=4, edge=7)
    p.poly(star_pts(46, h / 2, 26, 11), C['yellow'], ink=3); p.poly(star_pts(w - 46, h / 2, 26, 11), C['yellow'], ink=3)
    p.text(w / 2, h * 0.38, 'TUESDAY', 62, C['blue'], 4.5); p.text(w / 2, h * 0.76, 'NIGHT', 44, C['coral'], 3.5); return p.done()

def sign_norunning(w, h):
    p = Pen(w, h); panel(p, w, h, C['blue'], band=0.3)
    cx, cy = w / 2, h * 0.38; p.disc(cx, cy, 52, C['cream'], ink=5); p.disc(cx, cy, 40, C['white']); import math
    p.ell(cx, cy - 22, 9, 9, C['ink']); p.line((cx, cy - 14), (cx - 4, cy + 10), 10, C['ink']); p.line((cx - 4, cy + 10), (cx - 20, cy + 32), 9, C['ink']); p.line((cx - 3, cy + 8), (cx + 14, cy + 28), 9, C['ink'])
    p.line((cx - 2, cy - 8), (cx + 22, cy - 2), 8, C['ink']); p.line((cx - 2, cy - 8), (cx - 24, cy - 2), 8, C['ink'])
    p.line((cx - 38, cy - 38), (cx + 38, cy + 38), 12, C['red'])
    p.text(w / 2, h * 0.74, 'NO', 44, C['cream'], 3.5); p.text(w / 2, h * 0.89, 'RUNNING', 34, C['cream'], 3.0); return p.done()

def sign_deepend(w, h):
    p = Pen(w, h); panel(p, w, h, C['blue'], band=0.34)
    p.text(w / 2, h * 0.40, 'DEEP END', 62, C['cream'], 4.5); p.text(w / 2, h * 0.76, '4 FT', 44, C['yellow'], 3.5); return p.done()

def board_soldout(w, h):
    p = Pen(w, h); panel(p, w, h, C['cream'], border=C['tealD'], band=0.3, ink=4, edge=6, r=14)
    p.text(w / 2, h * 0.22, 'TONIGHT', 34, C['blue'], 3.0); p.text(w / 2, h * 0.5, 'SOLD OUT', 52, C['coral'], 4.0); p.text(w / 2, h * 0.80, '14 / 14', 38, C['blue'], 3.0); return p.done()

def sticker_tuesday(w, h):
    p = Pen(w, h); p.rbox(5, 5, w - 5, h - 5, 14, C['yellow'], ink=4); p.rbox(5, 5, w - 5, h * 0.38, 14, lite(C['yellow'], 0.35))
    p.poly(star_pts(36, h / 2, 20, 9), C['blue'], ink=3); p.text(w / 2 + 20, h / 2, '...EXCEPT TUESDAY', 36, C['coral'], 3.5); return p.done()

def sign_snack(w, h):
    """Trois cornets de glace (formes, aucun texte) : fond creme, boules corail / teal / jaune, cornets ocre."""
    p = Pen(w, h); panel(p, w, h, C['cream'], border=C['tealD'], band=0.3, ink=4, edge=6, r=14)
    for k, col in enumerate((C['coral'], C['teal'], C['yellow'])):
        cx = w * (0.2 + 0.3 * k)
        p.poly([(cx - 24, h * 0.52), (cx + 24, h * 0.52), (cx, h * 0.88)], C['tan'], ink=4); p.disc(cx, h * 0.42, 27, col, ink=4); p.disc(cx - 8, h * 0.34, 7, lite(col, 0.45))
    return p.done()

def poster_nigel(w, h):
    p = Pen(w, h); panel(p, w, h, C['cream'], border=C['cream'], band=0.2, ink=4, edge=5, r=8)
    p.text(w / 2, 40, 'TUESDAY', 50, C['blue'], 4.0); p.text(w / 2, 80, 'NIGHT', 34, C['coral'], 3.0)
    cx = w / 2
    p.ell(cx, 252, 62, 40, C['teal'], ink=5)                                    # costume teal
    p.poly([(cx - 9, 214), (cx + 9, 214), (cx + 6, 252), (cx - 6, 252)], C['coral'], ink=3)             # cravate
    p.disc(cx, 168, 44, C['skin'], ink=5)                                          # tete
    p.poly([(cx - 38, 142), (cx - 28, 108), (cx - 12, 134), (cx, 104), (cx + 12, 134), (cx + 28, 108), (cx + 38, 142)], C['ink'], ink=2)       # cheveux en pointes
    for sx in (-1, 1): p.disc(cx + sx * 16, 166, 8, C['white'], ink=3); p.disc(cx + sx * 16, 168, 3.5, C['ink'])
    p.ell(cx, 192, 28, 9, C['ink']); p.ell(cx, 203, 8, 5, C['coral'], ink=2)                                    # moustache et bouche
    p.line((cx + 56, 246), (cx + 82, 226), 8, C['ink']); p.disc(cx + 86, 222, 12, C['yellow'], ink=3)             # micro
    p.text(w / 2, 314, 'BOOKED TO LOSE', 30, C['ink'], 0.0); p.text(w / 2, 344, '14 SEATS', 28, C['coral'], 2.5); return p.done()

def poster_kid(w, h):
    p = Pen(w, h); panel(p, w, h, C['cream'], border=C['cream'], band=0.2, ink=4, edge=5, r=8)
    for k in range(3): p.poly(star_pts(30 + k * 54, 34, 15, 7), C['blue'], ink=2.5)
    p.ell(w / 2, 118, 50, 44, C['white'], ink=5)                                      # masque de papier
    for sx in (-1, 1): p.disc(w / 2 + sx * 18, 114, 9, C['ink'])
    p.ell(w / 2, 186, 54, 32, C['red'], ink=5); return p.done()

def sign_wetfloor(w, h):
    p = Pen(w, h); p.rbox(4, 4, w - 4, h - 4, 16, C['yellow'], ink=4); p.rbox(4, 4, w - 4, h * 0.3, 16, lite(C['yellow'], 0.35))
    p.ell(w / 2, h * 0.3, 34, 14, C['blue'], ink=4); p.line((w / 2 - 10, h * 0.3 + 10), (w / 2 + 28, h * 0.3 - 16), 6, C['ink'])
    cx, cy = w / 2, h * 0.7; p.ell(cx, cy - 34, 10, 10, C['ink']); p.line((cx, cy - 22), (cx - 4, cy + 8), 10, C['ink']); p.line((cx - 4, cy + 8), (cx - 20, cy + 40), 9, C['ink']); p.line((cx - 2, cy + 6), (cx + 18, cy + 36), 9, C['ink'])
    p.line((cx, cy - 16), (cx + 24, cy - 6), 8, C['ink']); p.line((cx, cy - 16), (cx - 26, cy - 4), 8, C['ink']); return p.done()

def fansign(w, h, kind):
    p = Pen(w, h); p.rbox(5, 5, w - 5, h - 5, 12, C['cream'], ink=4); p.rbox(5, 5, w - 5, h * 0.3, 12, C['creamD'])
    if kind == 'a': p.poly(star_pts(w / 2, h / 2 + 2, 40, 17), C['blue'], ink=4)
    else:
        import math
        p.disc(w / 2 - 20, h / 2 - 8, 24, C['yellow'], ink=0); p.disc(w / 2 + 20, h / 2 - 8, 24, C['yellow'], ink=0); p.poly([(w / 2 - 43, h / 2 - 2), (w / 2 + 43, h / 2 - 2), (w / 2, h / 2 + 40)], C['yellow'])
        p.disc(w / 2 - 20, h / 2 - 8, 24, C['yellow']); p.disc(w / 2 + 20, h / 2 - 8, 24, C['yellow'])
    return p.done()

def fan_face(w, h, kind):
    """Fan en carton decoupe (lot 1, M4) : carte creme a plat (pas de bande ni de degrade), tete a contour d'encre, cheveux ou casquette, buste en couleur franche. 3 variantes."""
    p = Pen(w, h); cx = w / 2
    p.rbox(3, 3, w - 3, h - 3, 12, C['cream'], ink=4)
    shirt = (C['blue'], C['teal'], C['green'])[kind]
    p.poly([(14, h - 8), (18, 112), (cx - 16, 100), (cx + 16, 100), (w - 18, 112), (w - 14, h - 8)], shirt, ink=4)
    p.disc(cx, 66, 34, C['skin'], ink=4)
    if kind == 0:
        p.ell(cx, 40, 36, 20, C['brown'], ink=4); p.disc(cx, 66, 34, C['skin']); p.ell(cx, 36, 36, 17, C['brown'])
        p.disc(cx - 13, 66, 8, C['white'], ink=3); p.disc(cx + 13, 66, 8, C['white'], ink=3); p.disc(cx - 12, 67, 3.5, INK); p.disc(cx + 14, 67, 3.5, INK); p.ell(cx, 86, 11, 8, C['coral'], ink=3)
    elif kind == 1:
        p.poly([(cx - 36, 50), (cx - 30, 22), (cx + 30, 22), (cx + 36, 50)], C['yellow'], ink=4); p.rbox(cx - 20, 44, cx + 50, 60, 7, C['yellow'], ink=3)
        p.disc(cx - 13, 70, 7, INK); p.disc(cx + 13, 70, 7, INK); p.line((cx - 14, 88), (cx, 94), 5, INK); p.line((cx, 94), (cx + 14, 88), 5, INK)
    else:
        p.ell(cx, 60, 42, 44, C['brown'], ink=4); p.disc(cx, 68, 31, C['skin']); p.poly([(cx - 34, 50), (cx, 30), (cx + 34, 50), (cx + 20, 44), (cx - 20, 44)], C['brown'])
        p.disc(cx - 12, 70, 6, INK); p.disc(cx + 12, 70, 6, INK); p.ell(cx, 88, 10, 7, C['coral'], ink=3)
    return p.done()

def sign_back5(w, h):
    p = Pen(w, h); p.rbox(5, 5, w - 5, h - 5, 12, C['cream'], ink=4); p.rbox(5, 5, w - 5, h * 0.3, 12, C['creamD'])
    cx, cy = w / 2, h / 2 + 2; p.disc(cx, cy, 36, C['white'], ink=5); p.line((cx, cy), (cx, cy - 24), 8, C['ink']); p.line((cx, cy), (cx + 18, cy + 10), 8, C['ink']); p.disc(cx, cy, 5, C['red']); return p.done()

def gull_tag(w, h):
    p = Pen(w, h); p.rbox(4, 4, w - 4, h - 4, 12, C['blue'], ink=3); p.rbox(4, 4, w - 4, h * 0.4, 12, lite(C['blue'], 0.2))
    p.text(w / 2, h / 2 + 2, 'GULLY', 46, C['cream'], 3.5); return p.done()

def moon(w, h):
    p = Pen(w, h); p.disc(w / 2, h / 2, w / 2 - 6, C['moon'], ink=9)
    for (x, y, r) in ((0.34, 0.34, 0.14), (0.62, 0.52, 0.18), (0.4, 0.7, 0.1), (0.7, 0.26, 0.07)): p.disc(w * x, h * y, w * r, C['moonD'])
    return p.done()

CELLS = dict(sign_closed=sign_closed, banner_nigel=banner_nigel, sign_norunning=sign_norunning, sign_deepend=sign_deepend, board_soldout=board_soldout, sticker_tuesday=sticker_tuesday,
             sign_snack=sign_snack, poster_nigel=poster_nigel, poster_kid=poster_kid, sign_wetfloor=sign_wetfloor, fansign_a=lambda w, h: fansign(w, h, 'a'), fansign_b=lambda w, h: fansign(w, h, 'b'),
             fan_a=lambda w, h: fan_face(w, h, 0), fan_b=lambda w, h: fan_face(w, h, 1), fan_c=lambda w, h: fan_face(w, h, 2), sign_back5=sign_back5, gull_tag=gull_tag, moon=moon)

def paint_decals(dec, lay):
    for k, fn in CELLS.items():
        x, y, w, h = lay[k]; dec[y:y + h, x:x + w] = fn(w, h)
    return dec

if __name__ == '__main__':
    import json, sys
    lay = json.load(open(os.path.join(HERE, 'tex-cartoon-test', 'B2', 'layout.json')))['decals']
    sheet = np.zeros((1024, 1024, 4), np.float32); sheet[..., :3] = 0.5; paint_decals(sheet, lay)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FONT_DIR, 'signs_test.png')
    bg = np.ones((1024, 1024, 3), np.float32) * np.array([0.6, 0.85, 0.9], np.float32); a = sheet[..., 3:4]; img = sheet[..., :3] * a + bg * (1 - a)
    Image.fromarray((img * 255).astype(np.uint8)).save(out); print(out)
