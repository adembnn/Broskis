"""Textures du gymnase : feuille props.png (1024, 9 cases de 256 px : acier, creme, vert, marine, bois, caoutchouc, carton, jaune, peau ; chaque case = un ton de base + un eclat en haut + une ombre en bas). Lot F.
"""
from gym3_tex_base import *

# ================================================================ accessoires : un ton de base, un eclat en haut, une ombre en bas
def prop_flat(n, base, hi, lo):
    c = newc(n, n); bands(c, 0, 0, n, n, C(base), C(hi), C(lo)); return c.a[..., :3]

def wood_cell(n):
    """Planches de gradins : 3 grandes planches moutarde (2 tons), joints d'encre de 5 px."""
    c = newc(n, n, C('#F2B01E')); ph = n // 3 + 1
    for k in range(3):
        c.rect(0, k * ph, n, min(n, (k + 1) * ph), C('#F7C75A') if k % 2 == 0 else C('#F2B01E'), r=0)
        c.rect(0, k * ph - 3, n, k * ph + 3, INK, r=0)
    return c.a[..., :3]

def rubber_cell(n):
    """Caoutchouc et encre : bleu, eclat clair en haut, et en bas une BANDE D'ENCRE de 22 % : les contours des objets lisent cette bande (meme materiau, un seul appel de dessin)."""
    c = newc(n, n); c.rect(0, 0, n, n, C('#394B9C'), r=0); c.rect(0, 0, n, n * 0.27, C('#5E75CC'), r=0); c.rect(0, n * 0.78, n, n, INK, r=0)
    return c.a[..., :3]

PROPS = ['steel', 'cream', 'green', 'navy', 'wood', 'rubber', 'cardboard', 'yellow', 'skin']

def make_props(n):
    return {'steel': prop_flat(n, '#8EDCDC', '#C4F0EE', '#5FBFC4'), 'cream': prop_flat(n, '#FBF1D0', '#FFFAEA', '#EEDDA8'),
            'green': prop_flat(n, '#52B848', '#7BD16A', '#3A9440'), 'navy': prop_flat(n, '#243E8F', '#3A5CC0', '#1A2C6E'),
            'wood': wood_cell(n), 'rubber': rubber_cell(n),
            'cardboard': prop_flat(n, '#F3E0A8', '#FFF0C4', '#E6C77E'), 'yellow': prop_flat(n, '#FFC93C', '#FFE08A', '#E8A81E'),
            'skin': prop_flat(n, '#F8CFA4', '#FFE3C4', '#E6AE7C')}
