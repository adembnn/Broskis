"""Constantes partagees de The Local Kid : lues par make_atlas.py (peinture de la texture, Python systeme)
ET par build_localkid.py (modelisation, Blender). Rien d'autre ici : pas d'import Blender, pas d'import PIL.

Unites KayKit (perso = 2,3 de haut, pieds a z = 0), Z vers le haut, le perso regarde -Y, sa gauche = +X.
"""
import math, colorsys, os

ATLAS = 1024

# ------------------------------------------------------------------ couleurs (albedo stocke dans la texture)
# Chaque matiere = rampe de 3 tons nets (ombre, base, lumiere), teinte decalee : lumiere plus chaude, ombre plus froide.
# L'albedo n'est PAS la couleur a l'ecran : le moteur (ACES, exposition, lumiere de bord) la modifie. Le reglage
# du sweat se fait sur la mesure a l'ecran (voir RAPPORT-localkid.md), pas sur la valeur ici.
HOODIE_REF = '#AF430B'           # couleur de reference du heros dans toutes les mesures de contraste (vue a l'ecran, pas albedo)
HOODIE_BASE = os.environ.get('LK_HOODIE', '#862A05')   # albedo stocke ; LK_HOODIE : essais de calibrage seulement


def ramp3(base, dh=6.0, dv_dark=0.74, dv_light=1.20, ds=0.04):
    """Rampe de 3 tons a partir de la base : lumiere un peu plus chaude et plus claire, ombre un peu plus rouge et plus sombre."""
    r, g, b = (int(base[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    def mk(hh, ss, vv):
        c = colorsys.hsv_to_rgb((hh % 360) / 360, max(0, min(1, ss)), max(0, min(1, vv)))
        return '#%02X%02X%02X' % tuple(round(x * 255) for x in c)
    return (mk(h * 360 - dh, s + ds, v * dv_dark), base, mk(h * 360 + dh, s - ds, v * dv_light))


RAMPS = {
    #            ombre      base       lumiere
    'hoodie':   ramp3(HOODIE_BASE, dv_dark=0.72, dv_light=1.04),
    'lining':   ('#4E1D07', '#8A3510', '#C25A22'),
    'skin':     ('#B67A52', '#D69868', '#EAB584'),
    'hair':     ('#7A4D2E', '#94623A', '#B58352'),
    'denim':    ('#3E5878', '#547396', '#6F8FB3'),
    'sneaker':  ('#C7BCA4', '#ECE4D0', '#FFF9EA'),
    'sole':     ('#5E554C', '#7A6F64', '#968A7C'),
    'glove':    ('#5C524A', '#7E7268', '#A09488'),
    'paper':    ('#D6BC8C', '#EFDDB8', '#FFF8E6'),
    'band':     ('#A27A50', '#C49A6C', '#DDB687'),
}
INK = '#2B1D14'                  # encre du jeu (tokens.js)

# ------------------------------------------------------------------ disposition de la texture (pixels, origine en haut a gauche)
SW = 64                          # largeur d'un ton de rampe
RAMP_W, RAMP_H = 3 * SW, 64
LAYOUT = {
    'face':  (0, 0, 256, 256),
    'mask':  (256, 0, 256, 256),
    'star':  (512, 0, 192, 192),
}
_names = list(RAMPS)
for i, n in enumerate(_names):
    LAYOUT['ramp_' + n] = (16 + (i % 2) * (RAMP_W + 40), 300 + (i // 2) * (RAMP_H + 24), RAMP_W, RAMP_H)

# ------------------------------------------------------------------ tete (ellipsoide pure : le masque et les cheveux s'y accrochent)
HEAD_C = (0.0, -0.02, 1.77)
HEAD_R = (0.54, 0.50, 0.53)

def head_point(az_deg, el_deg, off=0.0):
    """Point a la surface de la tete (+ off vers l'exterieur). az = 0 : devant (-Y), +90 : cote gauche du perso (+X) ; el = 0 : equateur."""
    az, el = math.radians(az_deg), math.radians(el_deg)
    d = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))
    return tuple(HEAD_C[i] + (HEAD_R[i] + off) * d[i] for i in range(3))

# visage (projection de face sur la tete) : yeux au meme azimut que les trous du masque
FACE_W = 1.00                    # largeur monde couverte par la case 'face'
FACE_ZC = 1.76
EYE_X, EYE_Z = 0.20, 1.81
BROW_Z = 1.98
MOUTH_Z = 1.52

# ------------------------------------------------------------------ masque de papier : patch (s, t), s dans [-1, 1], t dans [0, 1]
MASK_EL0, MASK_EL1 = -17.0, 58.0         # bas (sous le nez) et haut (front) en degres d'elevation
MASK_AZ = [(0.0, 30.0), (0.27, 56.0), (0.62, 58.0), (1.0, 46.0)]   # (t, demi-largeur en azimut) : forme d'ecu
MASK_OFF_OUT, MASK_OFF_IN = 0.075, 0.03  # surface exterieure / interieure (epaisseur du papier = 0,045)
EYEHOLE = dict(s=0.45, t=0.285, rs=0.19, rt=0.13)   # trou d'oeil (symetrique), ellipse dans l'espace (s, t)
MASK_COLS, MASK_ROWS = 16, 12

def mask_az(t):
    pts = MASK_AZ
    for (t0, a0), (t1, a1) in zip(pts, pts[1:]):
        if t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return a0 + (a1 - a0) * u
    return pts[-1][1]

def mask_point(s, t, off, el_shift=0.0):
    el = MASK_EL0 + t * (MASK_EL1 - MASK_EL0) + el_shift
    return head_point(s * mask_az(t), el, off)
