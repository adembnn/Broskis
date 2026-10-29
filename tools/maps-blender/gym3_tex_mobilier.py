"""Decalques du mobilier de plateau (lot H) : panneau « sol glissant », cartes des juges, halo d'ampoule, flancs et dos du distributeur, flancs et dos de la sono, plaque du boitier de gradins.
Ce fichier AJOUTE ses cases a la liste DECALS de gym3_tex_decals.py (modifiee en place, sans toucher aux fichiers du lot F), puis lance l'assemblage de gym3_tex_main.py.
Lancer (a la place de gym3_tex.py, qui ne connait pas ces cases) :  blender -b --factory-startup --python tools/maps-blender/gym3_tex_mobilier.py
Aucun texte : tout est dessine en formes (le compte TEXTS du gymnase reste a 8). Memes regles que le reste : aplats, 2 a 3 tons, encre >= 4 px, aucun bruit.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import numpy as np
from gym3_tex_base import *
import gym3_tex_decals as _D

# ---------------------------------------------------------------- panneau « sol glissant » : plaque jaune en trapeze, bonhomme qui glisse, flaque
def d_wet(w=128, h=200):
    c = newc(w, h)
    top = 21                                                                # le haut de la plaque est plus etroit : trapeze (calque sur le prisme de gym3_props_mobilier.wetfloor)
    pts = [(3, h - 3), (w - 3, h - 3), (w - 3 - top, 3), (3 + top, 3)]
    c.poly([(x, y) for x, y in pts], INK)
    inner = [(10, h - 10), (w - 10, h - 10), (w - 10 - top * 0.9, 10), (10 + top * 0.9, 10)]
    c.poly(inner, YEL)
    # bonhomme qui glisse : tete, torse penche, bras jetes, une jambe qui part en avant
    c.disk(80, 56, 13, 13, INK)
    c.seg((72, 76), (54, 118), 17, INK)                                     # torse
    c.seg((70, 84), (100, 70), 9, INK); c.seg((66, 90), (34, 80), 9, INK)    # bras jetes
    c.seg((56, 118), (34, 150), 11, INK); c.seg((34, 150), (22, 168), 10, INK)   # jambe arriere
    c.seg((58, 120), (88, 144), 11, INK); c.seg((88, 144), (110, 134), 10, INK)  # jambe qui glisse
    odisk(c, 62, 181, 38, 6, BLUEL, ink=3)                                  # flaque
    return c.a

# ---------------------------------------------------------------- cartes des juges (visage neutre / sourire) : on ne sait jamais ce qu'ils pensent
def d_jcard(kind, w=72, h=54):
    c = newc(w, h); orect(c, 0, 0, w, h, CREAM, r=3, ink=3)
    odisk(c, w / 2, h / 2 + 1, 13, 13, YEL, ink=3)
    if kind == 0: c.seg((w / 2 - 6, h / 2 + 7), (w / 2 + 6, h / 2 + 7), 4.6, INK)
    else: c.disk(w / 2, h / 2 + 4, 9, 9, INK); c.rect(w / 2 - 11, h / 2 - 6, w / 2 + 11, h / 2 + 4, YEL, r=0)     # sourire : demi-disque
    for sg in (-1, 1): c.disk(w / 2 + sg * 5, h / 2 - 3, 2.8, 2.8, INK)
    return c.a

# ---------------------------------------------------------------- halo d'ampoule : deux anneaux plats (le centre reste transparent : l'ampoule se voit au travers)
def d_halo(n=64):
    c = newc(n, n)
    c.disk(n / 2, n / 2, 31, 31, YELL); c.disk(n / 2, n / 2, 24, 24, CREAM)
    A = c.c.a; K_ = A.shape[0] // n; yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]
    hole = (xx - A.shape[1] / 2 + 0.5) ** 2 + (yy - A.shape[0] / 2 + 0.5) ** 2 < (14 * K_) ** 2
    A[hole] = 0
    return c.a

# ---------------------------------------------------------------- distributeur : flanc (grappe de raisin sur fond marine) et dos (tole, aerations, trappe cadenassee)
def d_soda_side(w=96, h=192):
    c = newc(w, h); orect(c, 0, 0, w, h, C('#2B3A9E'), r=6, ink=5)
    for k in range(3):
        y0 = 14 + k * 9; c.rect(10, y0, w - 10, y0 + 4, WHITE, r=0)
    cx, cy = w / 2, 108
    for (dx, dy) in ((-22, -22), (0, -26), (22, -22), (-11, 0), (11, 0), (0, 22)):
        odisk(c, cx + dx, cy + dy, 13, 13, TEALL, ink=3)
    c.seg((cx, cy - 38), (cx + 6, cy - 54), 7, INK); c.seg((cx, cy - 38), (cx + 6, cy - 54), 3.4, GREEN)
    opoly(c, [(cx + 6, cy - 54), (cx + 30, cy - 66), (cx + 26, cy - 44)], GREEN, ink=3)
    c.rect(10, h - 22, w - 10, h - 12, YEL, r=0)
    return c.a

def d_soda_back(w=96, h=176):
    c = newc(w, h); orect(c, 0, 0, w, h, CREAM, r=6, ink=5)
    for k in range(6): c.rect(14, 16 + k * 11, w - 14, 22 + k * 11, INK, r=1)                       # grille d'aeration
    orect(c, 14, 92, w - 14, 150, TEALL, r=4, ink=4); odisk(c, w - 30, 121, 7, 7, YEL, ink=3)       # trappe et cadenas
    c.rect(w / 2 - 4, 150, w / 2 + 4, 166, INK, r=0)                                                # cable de secteur
    return c.a

# ---------------------------------------------------------------- sono de Nigel : flanc (adhesif jaune, autocollant, event) et dos (prises)
def d_pa_side(w=80, h=160):
    c = newc(w, h); orect(c, 0, 0, w, h, SAND, r=4, ink=4)
    for (y0, y1) in ((26, 56), (104, 134)):
        opoly(c, [(0, y0 + 10), (w, y0 - 10), (w, y1 - 10), (0, y1 + 10)], YELL, ink=3)
    ostar(c, 40, 80, 20, TEALL, ink=3)
    orect(c, 22, 132, 58, 150, INK, r=3, ink=0); c.rect(26, 136, 54, 146, TEALD, r=2)
    return c.a

def d_pa_back(w=112, h=168):
    c = newc(w, h); orect(c, 0, 0, w, h, NAVY, r=4, ink=4)
    for k in range(3): odisk(c, 24 + k * 32, 38, 11, 11, TEALL, ink=3); c.disk(24 + k * 32, 38, 4, 4, INK)
    opoly(c, [(56, 76), (84, 122), (28, 122)], YEL, ink=3); c.rect(53, 90, 59, 106, INK, r=0); c.disk(56, 113, 3.4, 3.4, INK)
    c.rect(18, 140, w - 18, 154, CREAM, r=2)
    return c.a

# ---------------------------------------------------------------- boitier de commande des gradins : plaque de porte (fleches haut/bas, bande de danger)
def d_ctrl(w=64, h=88):
    c = newc(w, h); orect(c, 0, 0, w, h, CREAM, r=3, ink=3)
    opoly(c, [(32, 12), (50, 38), (14, 38)], GREEN, ink=3); opoly(c, [(32, 74), (50, 48), (14, 48)], CORAL, ink=3)
    return c.a

MOBILIER_DECALS = [('wet_face', d_wet), ('jcard_flat', lambda: d_jcard(0)), ('jcard_smile', lambda: d_jcard(1)), ('halo', d_halo),
                   ('soda_side', d_soda_side), ('soda_back', d_soda_back), ('pa_side', d_pa_side), ('pa_back', d_pa_back), ('ctrl_plate', d_ctrl)]

def pack_mieux(items, W, H, pad=3):
    """Rangement MaxRects (meilleur ajustement du plus petit cote), plusieurs ordres essayes : le rangement guillotine de tex_lib ne place pas les 9 cases en plus.
    Meme contrat que tex_lib.pack : {nom: (x, y, w, h)} ; marge `pad` entre cases ; echoue si rien ne rentre."""
    import random
    def attempt(order):
        free = [(0, 0, W, H)]; pos = {}
        for name, w, h in order:
            rw, rh = w + pad, h + pad; best = None
            for (fx, fy, fw, fh) in free:
                if rw <= fw + pad and rh <= fh + pad:
                    sc = (min(fw - rw, fh - rh), max(fw - rw, fh - rh))
                    if best is None or sc < best[0]: best = (sc, fx, fy)
            if best is None: return None
            _, x, y = best; pos[name] = (x, y, w, h); nf = []
            for (fx, fy, fw, fh) in free:
                if x >= fx + fw or x + rw <= fx or y >= fy + fh or y + rh <= fy: nf.append((fx, fy, fw, fh)); continue
                if x > fx: nf.append((fx, fy, x - fx, fh))
                if x + rw < fx + fw: nf.append((x + rw, fy, fx + fw - x - rw, fh))
                if y > fy: nf.append((fx, fy, fw, y - fy))
                if y + rh < fy + fh: nf.append((fx, y + rh, fw, fy + fh - y - rh))
            free = [r for r in nf if not any(o is not r and o[0] <= r[0] and o[1] <= r[1] and o[0] + o[2] >= r[0] + r[2] and o[1] + o[3] >= r[1] + r[3] for o in nf)]
        return pos
    keys = [lambda it: (-max(it[1], it[2]), -(it[1] * it[2])), lambda it: -(it[1] * it[2]), lambda it: (-it[2], -it[1]), lambda it: (-it[1], -it[2])]
    for k in keys:
        r = attempt(sorted(items, key=k))
        if r: return r
    rng = random.Random(7)
    for _ in range(400):
        order = sorted(items, key=lambda it: -(it[1] * it[2]) * rng.uniform(0.6, 1.4)); r = attempt(order)
        if r: return r
    raise RuntimeError('decals.png trop petit meme avec MaxRects')

def main():
    for name, fn in MOBILIER_DECALS:
        if name not in [n for n, _ in _D.DECALS]: _D.DECALS.append((name, fn))      # liste partagee avec gym3_tex_main (meme objet)
    import gym3_tex_main
    gym3_tex_main.pack = pack_mieux                                        # remplace le rangement de la feuille de decalques (variable du module, pas un fichier du lot F)
    gym3_tex_main.main()

if __name__ == '__main__': main()
