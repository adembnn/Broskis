"""Lot 1 « textures et feuilles » de la piscine (#13) : cases floues refaites NETTES, dalles sans taches, ciel reduit.
Appele par tex_cartoon_normalize.py apres l'ecriture des feuilles par Blender (python systeme : numpy, Pillow). Tout est dessine a 4x par Pen (pool_signs_b2) puis reduit : bords lisses, encre >= 4 px.
Cases (feuille, rectangle) :
  density  d_vend (512,512)        distributeur : corps teal, vitrine creme avec 3 canettes, trappe et boutons  (L6 : c'etait une case `city` de gratte-ciel)
  density  d_sign_swim (768,512)   panneau baignade : soleil centre et 2 vagues epaisses (L7, couture au milieu)
  density  d_sign_star (0,768)     panneau etoile : une etoile pleine d'un seul ton (L7, etoile en 2 tons)
  terrain  plaster_a (512,768)     buvette : rayures verticales teal / creme, aucun motif a couper (L3 : etoiles et pois coupes, flous)
  terrain  concrete_a/b/c          dalles : la tache sombre au milieu est retiree (L2 gradins, L1 taches brunes ternes) ; les aplats ne changent pas
Ciel : 4096 x 2048 -> 2048 x 1024 (T7).
"""
import os, sys, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pool_signs_b2 import Pen, C, lite, star_pts, S, INK
HERE = os.path.dirname(os.path.abspath(__file__)); XDIR = os.path.join(HERE, 'tex-densite', '_B1x'); DENS = os.path.join(HERE, 'tex-densite')

def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
def save(p, a): Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(p)

def fill(p, col): p.d.rectangle([0, 0, p.w * S, p.h * S], fill=col + (255,))
def band(p, y0, y1, col): p.d.rectangle([0, int(y0 * S), p.w * S, int(y1 * S)], fill=col + (255,))

def tint_top(img, col, new, y1):
    """Les pixels exactement de la couleur `col` au-dessus de la ligne y1 prennent `new` (2e ton du haut, sans toucher l'encre ni les autres couleurs)."""
    c = np.array(col, np.float32) / 255; m = (np.abs(img[..., :3] - c[None, None, :]).max(-1) < 0.012); m[int(y1):] = False
    img = img.copy(); img[m, :3] = np.array(new, np.float32) / 255; return img

def vend(n=256):
    p = Pen(n, n); fill(p, C['teal'])
    p.rbox(26, 36, 230, 167, 16, C['cream'], ink=5)                                                      # vitrine
    for k, col in enumerate((C['coral'], C['yellow'], C['coral'])):
        cx = 66 + k * 62; p.rbox(cx - 22, 66, cx + 22, 138, 10, col, ink=4); p.rbox(cx - 22, 90, cx + 22, 114, 2, C['cream'])   # canette + etiquette
    p.rbox(32, 186, 150, 242, 12, INK); p.rbox(44, 198, 138, 230, 8, lite(C['teal'], 0.28))              # trappe de sortie
    p.rbox(170, 186, 226, 242, 12, C['yellow'], ink=4); p.disc(198, 206, 13, C['coral'], ink=3); p.disc(198, 232, 5, INK)
    return tint_top(p.done(), C['teal'], lite(C['teal'], 0.28), 34)                                      # bandeau du haut : 2e ton

def sign_swim(n=256):
    p = Pen(n, n); fill(p, C['blue'])
    p.rbox(14, 14, n - 14, n - 14, 28, C['cream'], ink=6); p.rbox(26, 26, n - 26, n - 26, 20, C['blue'])
    p.disc(n / 2, 82, 38, C['yellow'], ink=5)                                                             # soleil centre : se lit des deux cotes d'une couture
    for yy in (150, 204):
        pts = [(x / 2, yy + 12 * math.sin((x / 2 - 42) / 172 * 2 * math.pi * 1.5 + math.pi / 2)) for x in range(84, 431)]       # un point tous les 0,5 px
        for w, col in ((30, INK), (20, C['cream'])):
            for (x, y) in pts: p.disc(x, y, w / 2, col)                                                                         # trace faite de disques : pas de joint entre segments
    return tint_top(p.done(), C['blue'], lite(C['blue'], 0.22), 56)

def sign_star(n=256):
    p = Pen(n, n); fill(p, C['yellow']); p.rbox(14, 14, n - 14, n - 14, 28, C['yellow'], ink=6)
    p.poly(star_pts(n / 2, 140, 82, 38), C['blue'], ink=6)
    return tint_top(p.done(), C['yellow'], lite(C['yellow'], 0.35), 56)

def awning(n=256):
    """Buvette : 4 bandes verticales de 64 px, teal / creme, separees par 6 px d'encre. Aucune forme a couper : un decalage d'UV au hasard donne toujours des rayures."""
    p = Pen(n, n)
    for k in range(4): p.d.rectangle([k * 64 * S, 0, (k + 1) * 64 * S, n * S], fill=(C['teal'] if k % 2 == 0 else C['cream']) + (255,))
    for x in (64, 128, 192): p.d.rectangle([(x - 3) * S, 0, (x + 3) * S, n * S], fill=INK + (255,))
    return p.done()

def dalle_sans_tache(cell):
    """Dalle de plage : retire la tache sombre du milieu. Les pixels de l'interieur (y 56..200) qui ne sont ni base ni encre et plus proches de l'ombre que de la base prennent la base."""
    c = cell.copy(); rgb = c[..., :3].astype(np.float64)
    reg = (rgb[192:204, 40:216].reshape(-1, 3) * 255).round().astype(np.int32); keys, cnt = np.unique(reg, axis=0, return_counts=True); base = keys[cnt.argmax()] / 255.0
    bot = rgb[226, 128]
    d = lambda col: np.sqrt(((rgb - col[None, None, :]) ** 2).sum(-1))
    yy = np.arange(256)[:, None] * np.ones((1, 256)); xx = np.ones((256, 1)) * np.arange(256)[None, :]
    inner = (yy >= 44) & (yy <= 200) & (xx >= 18) & (xx <= 238)
    tache = inner & (d(base) > 0.02) & (d(base) < 0.30) & (d(bot) < d(base) + 0.02)
    # pixels de bord de tache (teintes intermediaires) : proches de la base et pas de l'encre
    tache |= inner & (d(base) > 0.02) & (d(base) < 0.10)
    c[tache, :3] = base
    import scipy.ndimage as nd
    zone = nd.binary_dilation(tache, iterations=8) & inner; med = nd.median_filter(c[..., :3], size=(7, 7, 1)); c[zone, :3] = med[zone]     # miettes de bord de tache : mediane locale
    return c

def cells():
    """Redessine les cases de density et de terrain (feuilles deja ecrites et normalisees)."""
    dl = json.load(open(os.path.join(DENS, 'layout.json'))); dp = os.path.join(DENS, 'density.png'); d = load(dp)
    for name, fn in (('d_vend', vend), ('d_sign_swim', sign_swim), ('d_sign_star', sign_star)):
        x, y, w, h = dl[name]; d[y:y + h, x:x + w] = fn(w)
    save(dp, d)
    lay = json.load(open(os.path.join(XDIR, 'layout.json')))['terrain']; tp = os.path.join(XDIR, 'terrain.png'); t = load(tp)
    x, y, w, h = lay['plaster_a']; t[y:y + h, x:x + w] = awning(w)
    for k in ('concrete_a', 'concrete_b', 'concrete_c'):
        x, y, w, h = lay[k]; t[y:y + h, x:x + w] = dalle_sans_tache(t[y:y + h, x:x + w])
    save(tp, t); print('lot 1 : cases redessinees (d_vend, d_sign_swim, d_sign_star, plaster_a, 3 dalles)')

def sky(size=(2048, 1024)):
    p = os.path.join(XDIR, 'sky.png'); im = Image.open(p).convert('RGBA')
    if im.size[0] > size[0]: im = im.resize(size, Image.LANCZOS); im.save(p); print('lot 1 : ciel', size)
