"""Textures du gymnase : feuille terrain.png (1024, 7 cases de 256 px = 1 m : 3 parquets, 3 murs peints, toile du ring) + rectangles opaques (rideaux, fenetre, bande de securite, raquette, cartes, lignes). Lot F.
"""
from gym3_tex_base import *

# ================================================================ terrain (cases de 256 px = 1 m)
def parquet_cell(n, v):
    """Parquet cartoon : 4 rangs de 25 cm, planches de 50 cm (deux par metre, joints de bout decales d'un rang a l'autre), 2 tons de miel tres proches (planche de base et planche vernie, un peu plus claire) alternes
    planche par planche, joints d'un ton ambre plus fonce : 3 tons en tout, a plat, aucun bruit. v decale les joints de bout (les variantes b et c ne servent plus au sol)."""
    A, B, J = C('#FFDF8C'), C('#FFE8A6'), C('#E0B058')
    c = newc(n, n, A); rh = n // 4; pl = n // 2
    offs = [(20, 84, 52, 116)[(r + (1 if v == 'b' else 2 if v == 'c' else 0)) % 4] for r in range(4)]
    for r in range(4):
        y0 = r * rh
        for q in (0, 1):
            x0 = (offs[r] + q * pl) % n; col = A if (r + q) % 2 == 0 else B
            for (xa, xb) in (((x0, x0 + pl),) if x0 + pl <= n else ((x0, n), (0, x0 + pl - n))):
                c.rect(xa, y0, xb, y0 + rh, col, r=0)
            for (xa, xb) in (((x0, x0 + 6),) if x0 + 6 <= n else ((x0, n), (0, x0 + 6 - n))):
                c.rect(xa, y0, xb, y0 + rh, J, r=0)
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
    """Bande de securite : blocs carres de 32 px (50 cm au sol) jaune / encre / jaune clair / encre, hachures droites et larges : plus de moire en perspective (les blocs de 24 px de l'ancienne bande se melangeaient a distance)."""
    c = newc(w, h, YEL)
    for k in range(w // 32 + 1):
        x = k * 32
        if k % 4 == 1 or k % 4 == 3: c.rect(x, 0, x + 32, h, INK, r=0)
        elif k % 4 == 2: c.rect(x, 0, x + 32, h, C('#FFF0A8'), r=0)
    return c.a

def d_paint_key(n=128):
    """Raquette peinte : turquoise franc en 4 larges bandes de 2 tons (pas de pastel : la piste porte la saturation de la salle)."""
    c = newc(n, n, C('#86E0DA')); b = n // 4
    for k in range(1, 4, 2): c.rect(0, k * b, n, (k + 1) * b, C('#64D0D0'), r=0)
    return c.a

def d_line(w=256, h=24, core='#1E64D8', mid='#3F82EE'):
    """Trait de terrain : un seul trait plein (aucun liseré clair qui ferait un fantome quand deux segments se recouvrent), 2 tons proches (coeur, filet central) pour tenir la regle des tons."""
    c = newc(w, h, C(core)); c.rect(0, 8, w, h - 8, C(mid), r=0); return c.a

def d_cards(n=128):
    c = newc(n, n, C('#F2B01E')); pal = [GREEN, BLUEL, YELL, GREEN]
    for r in range(2):
        for k in range(2):
            x = 8 + k * 60; y = 8 + r * 60; orect(c, x, y, x + 52, y + 52, pal[r * 2 + k], r=4, ink=4); c.rect(x + 12, y + 20, x + 40, y + 32, CREAM, r=0)
    return c.a

def d_mural(n=576):
    """Fresque du mur est (6,4 x 4,8 m, a 90 px/m, deux fois l'ancienne). Les poteaux cachent environ 20 px de conception de chaque cote, le mat du panier passe au centre (x = 140) et la main courante a y = 113 : la composition les evite.
    Rayons de soleil jaunes ; au-dessus de la main courante un diptyque (la mascotte, le rat musque de Crankshaft, dans un disque turquoise a gauche ; un ballon bleu a droite) ; en dessous une bande bleue a 4 etoiles. Gros aplats, encre epaisse, aucun texte.
    Rectangle opaque (feuille terrain). Conception a 280 x 210, sortie a 576 x 432."""
    z = n / 280.0; c = newc(280, 210, YEL, z=z, k=6, pw=2.0)
    ox, oy = 140, 104; R = 24
    for i in range(R):
        a0 = 2 * math.pi * i / R; a1 = 2 * math.pi * (i + 1) / R
        if i % 2 == 0: c.poly([(ox, oy), (ox + 420 * math.cos(a0), oy + 420 * math.sin(a0)), (ox + 420 * math.cos(a1), oy + 420 * math.sin(a1))], C('#FFF0A8'))
    br = C('#8A5A3A'); br2 = C('#B07A4E'); s = 0.52; cx, cy = 84, 62
    odisk(c, cx, cy, 86 * s, 86 * s, TEAL)
    c.seg((cx + 38 * s, cy + 56 * s), (cx + 80 * s, cy + 44 * s), 14 * s + 4, INK); c.seg((cx + 38 * s, cy + 56 * s), (cx + 80 * s, cy + 44 * s), 8 * s + 2, br)
    odisk(c, cx, cy + 34 * s, 44 * s, 40 * s, br)
    for sg in (-1, 1):
        c.seg((cx + sg * 30 * s, cy + 8 * s), (cx + sg * 62 * s, cy - 26 * s), 26 * s + 4, INK); c.seg((cx + sg * 30 * s, cy + 8 * s), (cx + sg * 62 * s, cy - 26 * s), 18 * s + 2, br)
        odisk(c, cx + sg * 66 * s, cy - 32 * s, 13 * s, 13 * s, br2); odisk(c, cx + sg * 24 * s, cy - 50 * s, 12 * s, 12 * s, br)
    odisk(c, cx, cy - 22 * s, 36 * s, 33 * s, br); odisk(c, cx, cy - 8 * s, 20 * s, 15 * s, br2); c.disk(cx, cy - 15 * s, 6 * s, 4 * s, INK)
    c.rect(cx - 8 * s, cy - 4 * s, cx - 1 * s, cy + 9 * s, WHITE, r=1); c.rect(cx + 1 * s, cy - 4 * s, cx + 8 * s, cy + 9 * s, WHITE, r=1)
    for sg in (-1, 1): odisk(c, cx + sg * 14 * s, cy - 26 * s, 6 * s, 7 * s, WHITE, ink=2); c.disk(cx + sg * 14 * s + sg, cy - 25 * s, 2.6 * s, 3 * s, INK)
    c.line_poly([(cx - 24 * s, cy - 36 * s), (cx - 6 * s, cy - 32 * s)], 5 * s + 1, INK); c.line_poly([(cx + 6 * s, cy - 32 * s), (cx + 24 * s, cy - 36 * s)], 5 * s + 1, INK)
    bx, by, br_ = 196, 62, 44                                                   # ballon bleu a coutures d'encre
    odisk(c, bx, by, br_, br_, BLUE)
    c.seg((bx - br_, by), (bx + br_, by), 5, INK); c.seg((bx, by - br_), (bx, by + br_), 5, INK)
    for sg in (-1, 1):                                                          # coutures laterales : arcs de cercles centres hors du ballon, qui se creusent vers le milieu
        pts = [(bx + sg * (1.2 * br_ - 0.72 * br_ * math.cos(t)), by + 0.72 * br_ * math.sin(t)) for t in [math.radians(d) for d in range(-90, 91, 4)]]
        c.line_poly([p for p in pts if math.hypot(p[0] - bx, p[1] - by) < br_ - 2], 5, INK)
    c.rect(0, 140, 280, 198, INK, r=0); c.rect(0, 146, 280, 192, BLUE, r=0)      # bande bleue sous la main courante, 4 etoiles
    for sx in (54, 98, 182, 226): ostar(c, sx, 169, 17, C('#FFF0A8'), ink=3)
    for (rx0, ry0, rx1, ry1) in ((0, 0, 280, 5), (0, 205, 280, 210), (0, 0, 5, 210), (275, 0, 280, 210)): c.rect(rx0, ry0, rx1, ry1, INK, r=0)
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

OPAQUE = [('muskrat', d_mural, (10, 522)), ('curtain', d_curtain, (596, 522)), ('curtain_back', d_curtain_back, (734, 522)), ('window_night', d_window, (776, 266)), ('hazard', d_hazard, (10, 964)), ('paint_key', d_paint_key, (872, 660)), ('cards', d_cards, (872, 522)),
          ('line_cream', d_line, (596, 916)), ('line_gold', lambda: d_line(core='#F0A818', mid='#FFC93C'), (596, 950))]      # rectangles de la feuille terrain, a >= 10 px des cases et entre eux (la fresque est ici depuis le lot F : opaque, 576 x 432)
