"""Textures du gymnase : feuille decals.png (1024, bannieres, affiches, panneaux, tableau, signes, confettis, avec alpha, contour d'encre >= 4 px). Lot F.
"""
from gym3_tex_base import *

# ================================================================ decalques (alpha, contour d'encre >= 4 px)
DCFG = {'sign_skirt': (8, 1.0), 'scoreboard': (8, 1.0), 'poster_nigel': (4, 2.0), 'board_soldout': (8, 1.0), 'banner_champs': (8, 1.5), 'banner_b': (8, 1.0), 'banner_c': (8, 1.0), 'banner_d': (8, 1.0), 'banner_e': (8, 1.0), 'cut_a': (8, 1.5), 'cut_b': (6, 3.0), 'cut_c': (6, 2.0), 'cut_d': (8, 1.5), 'cut_e': (6, 2.0), 'cut_f': (6, 3.0), 'flag_a': (8, 1.0), 'flag_b': (8, 1.0), 'fansign_brosky': (8, 1.5), 'valance': (8, 1.0), 'scuff_a': (8, 1.0), 'scuff_b': (8, 1.0), 'scuff_c': (8, 1.0), 'scuff_d': (8, 1.0), 'tape_a': (8, 1.0), 'tape_b': (8, 1.5), 'exit': (8, 1.0), 'soda_note': (8, 3.0), 'soda_front': (8, 1.0), 'crate_sign': (8, 1.0)}       # (suréchantillonnage k, puissance de melange pw) par decalque : le plus lisse que l'audit « cartoon » accepte (seuils inchanges), cherche decalque par decalque dans l'ordre (8,1) (8,1.5) (8,2) (6,1.5) (6,2) (4,2) (8,3) (6,3) (4,3)
_CUR = [4, 3.0]
def dc(w, h, col=None, z=1.0):
    """Canevas de decalque : k fois la resolution puis reduction, alpha a couverture exacte (le jeu decoupe a alpha 0,5 : contour lisse, plus d'escalier), zoom z (conception a l'echelle 1, sortie w*z x h*z)."""
    return newc(w, h, col, k=_CUR[0], z=z, pw=_CUR[1], aa=True)

def d_skirt(w=512, h=112):
    TEXTS.append('skirt')
    c = dc(w, h, CREAM)                                       # bord de papier creme tout autour, scotche aux coins
    orect(c, 8, 8, w - 8, h - 8, NAVY, r=4, ink=4)
    printed(c, 'CRANKSHAFT WRESTLING', 33, w / 2, 19, CREAM, INK, weight=1.0, rot=-1.5)
    x0 = w / 2 - text_width('SINCE 1937', 24, 0.5) / 2
    c.text('SINCE 19', 24, x0 + 3, 69, INK, weight=1.2, anchor='l', track=0.5); w1, _ = c.text('SINCE 19', 24, x0, 66, YEL, weight=1.2, anchor='l', track=0.5)
    px = x0 + w1 + 1
    c.rect(px - 2, 62, px + 17, 92, NAVY, r=1); c.text('3', 24, px + 8, 67, YEL, weight=1.3, anchor='c', track=0.4); c.text('7', 24, px + 22, 66, YEL, weight=1.2, anchor='l', track=0.5)
    for (tx, ty) in ((12, 8), (w - 12, 8), (12, h - 8), (w - 12, h - 8)): tape(c, tx, ty)
    return c.a

def d_scoreboard(w=320, h=130):
    TEXTS.append('scoreboard')
    c = dc(w, h, z=1.4); orect(c, 0, 0, w, h, C('#2B3A9E'), r=8, ink=5)
    c.text('HOME', 20, w * 0.25, 19, CREAM, weight=1.4, anchor='c', track=1.0); c.text('GUEST', 20, w * 0.75, 19, CREAM, weight=1.4, anchor='c', track=1.0)
    for x in (0.19, 0.31, 0.69): c.text('0', 56, w * x, 48, YEL, weight=1.6, anchor='c')
    c.text('0', 56, w * 0.81, 48, C('#6F7DC8'), weight=1.6, anchor='c')       # une ampoule grillee
    c.disk(w * 0.5, 72, 7, 7, YEL); c.disk(w * 0.5, 94, 7, 7, YEL)
    return c.a

def nigel_face(c, cx, cy, s=1.0):
    odisk(c, cx, cy + 62 * s, 70 * s, 58 * s, BLUE)                       # veston
    opoly(c, [(cx - 20 * s, cy + 36 * s), (cx, cy + 88 * s), (cx + 20 * s, cy + 36 * s)], WHITE, ink=3)
    opoly(c, [(cx - 7 * s, cy + 46 * s), (cx + 7 * s, cy + 46 * s), (cx + 9 * s, cy + 96 * s), (cx, cy + 108 * s), (cx - 9 * s, cy + 96 * s)], YEL, ink=3)
    odisk(c, cx, cy, 50 * s, 54 * s, C('#F8CFA4'))
    opoly(c, [(cx - 46 * s, cy - 30 * s), (cx - 30 * s, cy - 78 * s), (cx - 12 * s, cy - 44 * s), (cx, cy - 86 * s), (cx + 14 * s, cy - 44 * s), (cx + 32 * s, cy - 78 * s), (cx + 46 * s, cy - 30 * s), (cx + 20 * s, cy - 52 * s), (cx - 20 * s, cy - 52 * s)], INK, ink=3)
    odisk(c, cx - 18 * s, cy - 6 * s, 9 * s, 12 * s, WHITE, ink=3); odisk(c, cx + 18 * s, cy - 6 * s, 9 * s, 12 * s, WHITE, ink=3)
    c.disk(cx - 16 * s, cy - 4 * s, 4 * s, 5 * s, INK); c.disk(cx + 20 * s, cy - 4 * s, 4 * s, 5 * s, INK)
    c.poly([(cx - 52 * s, cy + 16 * s), (cx - 26 * s, cy + 6 * s), (cx, cy + 18 * s), (cx + 26 * s, cy + 6 * s), (cx + 54 * s, cy + 16 * s), (cx + 36 * s, cy + 38 * s), (cx, cy + 28 * s), (cx - 36 * s, cy + 38 * s)], INK)
    c.disk(cx, cy + 42 * s, 15 * s, 9 * s, C('#8A3A2E'))

def d_poster(w=220, h=320):
    TEXTS.append('poster_nigel')
    c = dc(w, h); orect(c, 0, 0, w, h, C('#FFF0C4'), r=4, ink=5)
    c.text('TUESDAY', 36, w / 2, 14, BLUE, weight=0.85, anchor='c', rot=-2.5, track=0.6); c.text('NIGHT', 24, w / 2, 56, INK, weight=1.2, anchor='c', rot=2.0, track=0.8)
    nigel_face(c, w / 2, 168, 0.78)
    c.seg((w / 2 + 40, 218), (w / 2 + 76, 180), 6, INK); odisk(c, w / 2 + 80, 176, 10, 10, C('#BFE6E3'), ink=3)
    c.text('MILLBROOK GYM', 18, w / 2, 262, INK, weight=1.5, anchor='c', track=0.8); c.text('BYO CHAIR', 17, w / 2, 290, CORAL, weight=1.6, anchor='c', rot=-2, track=0.8)
    for (tx, ty) in ((16, 12), (w - 16, 12), (16, h - 12), (w - 16, h - 12)): tape(c, tx, ty)
    return c.a

def d_soldout(w=270, h=180):
    TEXTS.append('soldout')
    c = dc(w, h); orect(c, 0, 0, w, h, WHITE, r=6, ink=5)
    c.text('TONIGHT', 22, w / 2, 16, BLUE, weight=1.2, anchor='c', track=0.8); c.text('SOLD OUT', 40, w / 2, 48, CORAL, weight=0.85, anchor='c', track=0.7); c.text('14/14', 30, w / 2, 108, BLUE, weight=1.0, anchor='c', track=0.8)
    c.seg((w / 2 - 70, 98), (w / 2 + 74, 96), 4, CORAL)
    return c.a

def emblem(c, kind, cx, cy, s, col):
    """Emblemes de bannieres : gros aplats a contour d'encre (aucun detail de moins de 12 px)."""
    if kind == 'knight':                     # couronne
        opoly(c, [(cx - 30 * s, cy + 20 * s), (cx - 30 * s, cy - 18 * s), (cx - 14 * s, cy - 2 * s), (cx, cy - 22 * s), (cx + 14 * s, cy - 2 * s), (cx + 30 * s, cy - 18 * s), (cx + 30 * s, cy + 20 * s)], col, ink=3)
    elif kind == 'ball':
        odisk(c, cx, cy, 26 * s, 26 * s, col, ink=3); c.seg((cx - 26 * s, cy), (cx + 26 * s, cy), 5, INK); c.seg((cx, cy - 26 * s), (cx, cy + 26 * s), 5, INK)
    elif kind == 'star': ostar(c, cx, cy, 34 * s, col, ink=3)
    else:                                    # coupe
        opoly(c, [(cx - 24 * s, cy - 24 * s), (cx + 24 * s, cy - 24 * s), (cx + 16 * s, cy + 8 * s), (cx - 16 * s, cy + 8 * s)], col, ink=3)
        c.rect(cx - 8 * s, cy + 8 * s, cx + 8 * s, cy + 24 * s, col, r=0); orect(c, cx - 22 * s, cy + 22 * s, cx + 22 * s, cy + 36 * s, col, r=2, ink=3)

def d_banner(kind, w=110, h=200):
    bg = {'champs': '#52B848', 'b': '#FBF1D0', 'c': '#FFC93C', 'd': '#5AA8EA', 'e': '#1E64D8'}[kind]
    fg = {'champs': '#FFC93C', 'b': '#1E64D8', 'c': '#1E64D8', 'd': '#FBF1D0', 'e': '#FFC93C'}[kind]
    c = dc(w, h); orect(c, 0, 0, w, h, C(bg), r=3, ink=5)
    if kind == 'champs':
        TEXTS.append('banner_champs')
        c.text('STATE', 17, w / 2, 14, C(fg), weight=1.55, anchor='c', track=0.8); c.text('CHAMPS', 17, w / 2, 36, C(fg), weight=1.55, anchor='c', track=0.7)
        emblem(c, 'cup', w / 2, 92, 1.3, C(fg)); c.text('1994', 22, w / 2, 148, C(fg), weight=1.45, anchor='c')
    else:
        emblem(c, {'b': 'knight', 'c': 'star', 'd': 'ball', 'e': 'cup'}[kind], w / 2, 80, 1.5, C(fg))
        c.rect(18, 140, w - 18, 152, C(fg), r=0); c.rect(18, 164, w - 18, 176, C(fg), r=0)
    return c.a

def limb(c, p0, p1, w, col):
    c.seg(p0, p1, w + 8, INK); c.seg(p0, p1, w, col)

def d_cutout(kind, w=130, h=200):
    """Fan en carton decoupe : silhouette arrondie a contour d'encre, tete enorme, bras leves, pancarte, megaphone ou doigt de mousse ; couleurs pastel (S <= 35 %, le heros est a 94 %)."""
    c = dc(w, h); cx = 65
    shirt = [C('#A8BEE6'), C('#B5D8AE'), C('#E8D3A0'), C('#9FD0D6'), C('#C8D6A0'), C('#D8C9A8')][kind]
    skin = [C('#F3D8C0'), C('#E8C4A6'), C('#F6E0CC'), C('#EBCFB4'), C('#F2D2B8'), C('#E4BE9E')][kind]
    hair = C('#8A7468'); cap = [C('#9DB8D8'), None, C('#A8C8A0'), None, C('#E0CE98'), None][kind]
    sign = C('#FFF0C4')
    hy = 98 if kind in (1, 5) else 84
    def arm_up(side, hi=True, hold=None):
        sh = (cx + side * 30, hy + 52); hd = (cx + side * 52, hy - (24 if hi else -4))
        limb(c, sh, hd, 20, shirt); odisk(c, hd[0], hd[1], 11, 11, skin, ink=3); return hd
    if kind == 0:
        arm_up(-1); arm_up(1)
    elif kind == 1:
        hd = arm_up(1); c.seg((hd[0], hd[1] - 4), (hd[0], 6), 18, INK); c.seg((hd[0], hd[1] - 4), (hd[0], 6), 10, C('#C8A878'))
        orect(c, hd[0] - 26, 2, hd[0] + 26, 40, sign, r=4, ink=4); c.rect(hd[0] - 18, 15, hd[0] + 18, 27, C('#7FA8E0'), r=0)
        limb(c, (cx - 30, hy + 52), (cx - 46, hy + 82), 20, shirt)
    elif kind == 2:
        limb(c, (cx - 34, hy + 56), (cx + 22, hy + 92), 20, shirt); limb(c, (cx + 34, hy + 56), (cx - 22, hy + 92), 20, shirt)
    elif kind == 3:
        hd = arm_up(1); opoly(c, [(hd[0] - 12, hd[1] - 8), (hd[0] + 12, hd[1] - 8), (hd[0] + 6, hd[1] - 54), (hd[0] - 6, hd[1] - 54)], C('#F0D890'), ink=4)
        limb(c, (cx - 30, hy + 52), (cx - 46, hy + 82), 20, shirt)
    elif kind == 4:
        arm_up(1); limb(c, (cx - 30, hy + 52), (cx - 38, hy + 90), 20, shirt)
    else:
        a1 = arm_up(-1); a2 = arm_up(1); c.seg((a2[0], a2[1] - 4), (a2[0] + 6, 6), 16, INK); c.seg((a2[0], a2[1] - 4), (a2[0] + 6, 6), 9, C('#C8A878'))
        opoly(c, [(a2[0] + 6, 0), (a2[0] + 6, 40), (a2[0] - 38, 20)], C('#B8D4F0'), ink=4)
    # torse arrondi, tete enorme
    odisk(c, cx, hy + 100, 40, 54, shirt)
    odisk(c, cx, hy, 32, 34, skin)
    if kind in (0, 2, 4) and cap is not None:
        opoly(c, [(cx - 34, hy - 6), (cx - 26, hy - 30), (cx, hy - 40), (cx + 26, hy - 30), (cx + 34, hy - 6), (cx + 18, hy - 14), (cx - 18, hy - 14)], cap, ink=3)
    else:
        opoly(c, [(cx - 30, hy - 8), (cx - 22, hy - 32), (cx, hy - 38), (cx + 22, hy - 32), (cx + 30, hy - 8), (cx + 16, hy - 18), (cx - 16, hy - 18)], hair, ink=3)
    for sg in (-1, 1): odisk(c, cx + sg * 12, hy - 2, 7, 8, WHITE, ink=2); c.disk(cx + sg * 12 + 1, hy - 1, 3, 3.5, INK)
    if kind in (0, 5): c.disk(cx, hy + 20, 9, 7, INK)
    elif kind == 4:
        opoly(c, [(cx + 8, hy + 14), (cx + 46, hy + 2), (cx + 46, hy + 34), (cx + 8, hy + 24)], C('#E0CE98'), ink=3)
    else: c.line_poly([(cx - 12, hy + 16), (cx, hy + 24), (cx + 12, hy + 16)], 5, INK)
    return c.a

def d_fansign(w=170, h=110):
    TEXTS.append('fansign_brosky')
    c = dc(w, h); orect(c, 0, 0, w, h, C('#FFF0C4'), r=4, ink=5)
    c.text('BROSKY', 28, w / 2, 14, BLUE, weight=1.0, anchor='c', rot=-2, track=0.7); c.text('#1', 34, w / 2, 56, INK, weight=0.95, anchor='c', rot=2)
    return c.a

def d_flag(kind, w=110, h=170):
    """Drapeaux d'ecole : champ uni, gros emblème, bande de pied ; ni texte ni petit detail."""
    c = dc(w, h)
    if kind == 0:
        orect(c, 0, 0, w, h, GREEN, r=3, ink=5); ostar(c, w / 2, 70, 38, YEL, ink=4); c.rect(14, 126, w - 14, 142, YEL, r=0)
    else:
        orect(c, 0, 0, w, h, YEL, r=3, ink=5); c.rect(14, 14, 42, h - 14, BLUE, r=0); c.rect(w - 42, 14, w - 14, h - 14, BLUE, r=0); odisk(c, w / 2, 84, 22, 22, WHITE, ink=4)
    return c.a

def d_valance(w=400, h=64):
    TEXTS.append('valance')
    c = dc(w, h, z=1.4); orect(c, 0, 0, w, h, GREEN, r=4, ink=5)
    printed(c, 'OLIVER!', 30, w * 0.25, 14, CREAM, INK, weight=1.0, rot=2.0, track=0.7)
    c.text('TOMORROW 7PM', 18, w * 0.745, 20, YEL, weight=1.75, anchor='c', track=0.6)
    c.seg((w * 0.56, 48), (w * 0.9, 47), 7, YEL)
    return c.a

def d_confetti(kind, n=96):
    """Autocollants du sol (a la place des traces de semelles) : etoile, pastille, losange, vague ; contour d'encre, teintes douces, 2 tons."""
    c = dc(n, n, z=4 / 3)
    if kind == 0: ostar(c, n / 2, n / 2, 42, C('#FFD166')); c.disk(n / 2, n / 2, 11, 11, C('#FFF0C4'))
    elif kind == 1: odisk(c, n / 2, n / 2, 36, 36, C('#8FE0E8')); odisk(c, n / 2, n / 2, 16, 16, WHITE, ink=4)
    elif kind == 2: opoly(c, [(n / 2, 6), (n - 8, n / 2), (n / 2, n - 6), (8, n / 2)], C('#BEE9A6')); opoly(c, [(n / 2, 30), (n - 32, n / 2), (n / 2, n - 30), (32, n / 2)], C('#E8F6DC'), ink=3)
    else:
        pts = [(10, 62), (30, 28), (48, 64), (66, 28), (86, 62)]
        orect(c, 8, 28, n - 8, n - 28, C('#5AA8EA'), r=14, ink=5); c.rect(22, 40, n - 22, 56, WHITE, r=0)
    return c.a

def d_tape(i, n=64):
    """Marque de repetition : une croix de scotch (bras droits de 14 px) avec un carre blanc au centre."""
    c = dc(n, n); col = BLUEL if i == 0 else CREAM
    c.rect(4, 20, n - 4, n - 20, INK, r=0); c.rect(20, 4, n - 20, n - 4, INK, r=0)
    c.rect(10, 25, n - 10, n - 25, col, r=0); c.rect(25, 10, n - 25, n - 10, col, r=0); c.rect(24, 24, n - 24, n - 24, WHITE, r=0)
    return c.a

def d_exit(w=96, h=64):
    c = dc(w, h); orect(c, 0, 0, w, h, GREEN, r=5, ink=4)
    cx, cy = 56, 32; odisk(c, cx + 2, cy - 17, 6, 6, WHITE, ink=2)
    c.seg((cx + 1, cy - 8), (cx - 3, cy + 5), 8, WHITE); c.seg((cx - 3, cy + 5), (cx + 7, cy + 18), 6, WHITE); c.seg((cx - 3, cy + 5), (cx - 14, cy + 15), 6, WHITE)
    c.seg((cx + 1, cy - 6), (cx + 13, cy - 2), 5, WHITE); c.seg((cx + 1, cy - 6), (cx - 11, cy), 5, WHITE)
    c.rect(10, 28, 28, 36, WHITE, r=0); c.poly([(26, 20), (40, 32), (26, 44)], WHITE)
    return c.a

def d_soda_note(w=170, h=96):
    TEXTS.append('soda_note')
    c = dc(w, h); orect(c, 0, 0, w, h, WHITE, r=3, ink=4)
    c.text('OUT OF ORDER', 18, w / 2, 14, CORAL, weight=1.5, anchor='c', rot=-1.5, track=0.75); c.text('EXCEPT GRAPE', 16, w / 2, 52, INK, weight=2.1, anchor='c', rot=1.5, track=0.6)
    tape(c, w / 2, 4)
    return c.a

def d_soda_front(w=140, h=260):
    c = dc(w, h); orect(c, 0, 0, w, h, CREAM, r=6, ink=5); orect(c, 10, 14, w - 10, 150, C('#2B3A9E'), r=4, ink=4)
    cols = [C('#8FE0E8'), C('#BEE9A6'), C('#FFD166')]
    for r in range(2):
        for k in range(3):
            x = 20 + k * 36; y = 24 + r * 60; orect(c, x, y, x + 30, y + 50, cols[(k + r) % 3], r=3, ink=3)
    orect(c, 18, 166, w - 18, 216, C('#BFE6E3'), r=4, ink=4); c.rect(28, 176, w - 28, 206, INK, r=2)
    odisk(c, w - 34, 240, 12, 12, YEL, ink=3)
    return c.a

def d_crate_sign(n=128):
    c = dc(n, n); orect(c, 8, 8, n - 8, n - 8, CREAM, r=6, ink=5)
    odisk(c, 64, 50, 24, 22, C('#BFE6E3')); c.line_poly([(44, 42), (60, 54), (52, 68), (70, 76)], 6, INK)
    opoly(c, [(64, 104), (50, 88), (58, 88), (58, 76), (70, 76), (70, 88), (78, 88)], INK, ink=2)
    return c.a

DECALS = [('sign_skirt', d_skirt), ('scoreboard', d_scoreboard), ('poster_nigel', d_poster), ('board_soldout', d_soldout),
          ('banner_champs', lambda: d_banner('champs')), ('banner_b', lambda: d_banner('b')), ('banner_c', lambda: d_banner('c')),
          ('banner_d', lambda: d_banner('d')), ('banner_e', lambda: d_banner('e')),
          ('cut_a', lambda: d_cutout(0)), ('cut_b', lambda: d_cutout(1)), ('cut_c', lambda: d_cutout(2)), ('cut_d', lambda: d_cutout(3)), ('cut_e', lambda: d_cutout(4)), ('cut_f', lambda: d_cutout(5)),
          ('flag_a', lambda: d_flag(0)), ('flag_b', lambda: d_flag(1)),
          ('fansign_brosky', d_fansign), ('valance', d_valance),
          ('scuff_a', lambda: d_confetti(0)), ('scuff_b', lambda: d_confetti(1)), ('scuff_c', lambda: d_confetti(2)), ('scuff_d', lambda: d_confetti(3)),
          ('tape_a', lambda: d_tape(0)), ('tape_b', lambda: d_tape(1)),
          ('exit', d_exit), ('soda_note', d_soda_note), ('soda_front', d_soda_front), ('crate_sign', d_crate_sign)]

SCALE = {}
def _wrap(name, f):
    def g():
        _CUR[0], _CUR[1] = DCFG.get(name, (4, 3.0)); return bleed(f())      # bleed : couleur d'encre etalee dans les pixels transparents voisins (plus de noir melange au bord par le filtrage bilineaire)
    return g
DECALS = [(k, _wrap(k, f)) for k, f in DECALS]
