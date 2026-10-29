"""Textures du gymnase : feuille terrain.png (1024, 7 cases de 256 px = 1 m : 3 parquets, 3 murs peints, toile du ring) + rectangles opaques (rideaux, fenetre, bande de securite, raquette, cartes, lignes). Lot F.
"""
from gym3_tex_base import *

# ================================================================ terrain (cases de 256 px = 1 m)
def parquet_cell(n, v):
    """Parquet cartoon regulier : 4 planches de 25 cm de large (constante), 2 tons de creme clair en alternance, un joint de bout par planche decale d'un quart, joints nets d'un ton plus fonce."""
    A, B, J = C('#FBF2D6'), C('#F1E4BE'), C('#D6C48E')
    c = newc(n, n, A); rh = n // 4
    for r in range(4):
        y0 = r * rh
        c.rect(0, y0, n, y0 + rh, A if r % 2 == 0 else B, r=0)
        xc = (r * n // 4 + 40) % n
        c.rect(xc - 3, y0, xc + 3, y0 + rh, J, r=0)
        c.rect(0, y0, n, y0 + 5, J, r=0)
    return c.a[..., :3]

def brick_cell(n, base1, base2, mortar):
    """Briques peintes en gros : 3 rangs au metre, 2 briques par metre, contour d'encre de 4 px, joints d'un ton clair."""
    c = newc(n, n, mortar); rows = 3; rh = n // rows; bw = n // 2
    for r in range(rows):
        off = (r % 2) * (bw // 2)
        for k in range(-1, 3):
            x0 = k * bw + off; col = base1 if (k + r) % 2 == 0 else base2
            orect(c, x0 + 5, r * rh + 5, x0 + bw - 5, (r + 1) * rh - 5, col, r=8, ink=4)
    return c.a[..., :3]

def canvas_cell(n):
    """Toile du ring : laizes de 12,5 cm en deux tons de creme (un seul sens, pas de quadrillage)."""
    c = newc(n, n, C('#FFE9A0')); S = n // 8
    for k in range(0, 8, 2): c.rect(0, k * S, n, (k + 1) * S, C('#FFD468'), r=0)
    return c.a[..., :3]

TERRAIN = ['parquet_a', 'parquet_b', 'parquet_c', 'brick', 'brick_green', 'block', 'canvas']

def make_terrain(n):
    return {'parquet_a': parquet_cell(n, 'a'), 'parquet_b': parquet_cell(n, 'b'), 'parquet_c': parquet_cell(n, 'c'),
            'brick': brick_cell(n, C('#F4C45C'), C('#F0B040'), CREAM), 'brick_green': brick_cell(n, C('#52B848'), C('#46A63F'), CREAM),
            'block': brick_cell(n, C('#5AA8EA'), C('#74B8F0'), CREAM), 'canvas': canvas_cell(n)}

def d_curtain(w=128, h=384):
    """Rideau turquoise : 4 plis de 32 px en 2 tons (une seule teinte), frange doree separee par un trait d'encre."""
    c = newc(w, h, C('#1FB5C9')); bw = 32
    for k in range(w // bw): c.rect(k * bw, 0, (k + 1) * bw, h, C('#1FB5C9') if k % 2 == 0 else C('#0E7C95'), r=0)
    c.rect(0, h - 32, w, h, YEL, r=0); c.rect(0, h - 40, w, h - 32, INK, r=0)
    return c.a

def d_curtain_back(w=128, h=384):
    """Rideau de fond de scene : 4 grands plis de 32 px, 3 tons de bleu."""
    c = newc(w, h, C('#2C44A0')); tones = [C('#3A55B8'), C('#2C44A0'), C('#4C6AD0'), C('#2C44A0')]
    for k in range(4): c.rect(k * 32, 0, (k + 1) * 32, h, tones[k], r=0)
    return c.a

def d_hazard(w=512, h=32):
    """Bande de securite : blocs jaune / encre / moutarde / encre de 24 px (hachures droites, pas de diagonale crenelee)."""
    c = newc(w, h, YEL)
    for k in range(w // 24 + 1):
        x = k * 24
        if k % 4 == 1 or k % 4 == 3: c.rect(x, 0, x + 24, h, INK, r=0)
        elif k % 4 == 2: c.rect(x, 0, x + 24, h, C('#FFF0A8'), r=0)
    return c.a

def d_paint_key(n=128):
    """Raquette peinte : turquoise clair en larges bandes de 2 tons."""
    c = newc(n, n, C('#C2F0E8'))
    for k in range(0, 4, 2): c.rect(0, k * 32, n, k * 32 + 32, C('#8EDCD0'), r=0)
    return c.a

def d_line(w=256, h=24, core='#FFFFFF', edge='#FFE9A8'):
    c = newc(w, h, C(edge)); c.rect(0, 6, w, h - 6, C(core), r=0); return c.a

def d_cards(n=128):
    c = newc(n, n, C('#F2B01E')); pal = [GREEN, BLUEL, YELL, GREEN]
    for r in range(2):
        for k in range(2):
            x = 8 + k * 60; y = 8 + r * 60; orect(c, x, y, x + 52, y + 52, pal[r * 2 + k], r=4, ink=4); c.rect(x + 12, y + 20, x + 40, y + 32, CREAM, r=0)
    return c.a

def d_window(w=248, h=192):
    """Vue de nuit : ciel bleu clair, 3 immeubles bleus a grosses fenetres jaunes, 4 vitres cernees d'encre epaisse."""
    c = newc(w, h, C('#5AA8EA'))
    for (x0, bw, bh) in ((12, 100, 104), (134, 48, 80), (196, 42, 128)):
        c.rect(x0, h - bh, x0 + bw, h, C('#1E64D8'), r=0)
        for wx in range(x0 + 10, x0 + bw - 28, 40):
            for wy in range(int(h - bh + 16), h - 40, 46): c.rect(wx, wy, wx + 28, wy + 30, YEL, r=0)
    c.rect(w / 2 - 8, 0, w / 2 + 8, h, INK, r=0); c.rect(0, h / 2 - 8, w, h / 2 + 8, INK, r=0)
    c.rect(0, 0, w, 12, INK, r=0); c.rect(0, h - 12, w, h, INK, r=0); c.rect(0, 0, 12, h, INK, r=0); c.rect(w - 12, 0, w, h, INK, r=0)
    return c.a

OPAQUE = [('curtain', d_curtain, (10, 522)), ('curtain_back', d_curtain_back, (148, 522)), ('window_night', d_window, (290, 522)), ('hazard', d_hazard, (290, 750)), ('paint_key', d_paint_key, (552, 530)), ('cards', d_cards, (700, 530)), ('line_cream', d_line, (552, 670)), ('line_gold', lambda: d_line(core='#FFC93C', edge='#F2B01E'), (552, 704))]      # rectangles de la feuille terrain, a >= 10 px des cases et entre eux
