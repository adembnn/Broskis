"""Assemble reports/arenes-v1/fond360/planche-fonds-A-F.png : une ligne par option (titre, vue de jeu 832x384, vue 1600x900 reduite, camera tournee de 90 degres), chiffres cles sous le titre.
Usage : python fond360_planche.py   (apres fond360_mesures.py)"""
import os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360')
M = json.load(open(os.path.join(OUT, 'mesures.json')))
def font(sz, bold=False):
    for p in (('C:/Windows/Fonts/seguisb.ttf', 'C:/Windows/Fonts/arialbd.ttf') if bold else ('C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf')):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
NAMES = {
    'A': ('A', 'Tout en 3D', 'La piscine D3 actuelle : maisons, arbres, grande roue, ciel en objets. La référence.'),
    'B': ('B', 'Panorama cuit', 'Le décor lointain est photographié depuis Blender (6 faces de cube) puis collé sur un cylindre. Même rendu qu\'en A, sans les objets.'),
    'C': ('C', 'Panorama peint à plat', 'Un seul décor dessiné par script : formes rondes, trois bandes de bâtiments, lune jaune, encre épaisse. Aucun objet 3D lointain.'),
    'D': ('D', 'Trois couches peintes', 'Même peinture que C, découpée en 3 cylindres (ciel 300 m, skyline 120 m, toits et arbres 50 m) : légère parallaxe quand la caméra bouge.'),
    'E': ('E', 'Fond minimal', 'Ciel de nuit, énorme lune, faisceaux de projecteurs de chantier, collines basses. Presque rien : tout l\'accent sur l\'arène.'),
    'F': ('F', 'Hybride cuit + 3D proche', 'Panorama cuit (B, refait sans les arbres) + les objets proches en vrai 3D : arbres, tours de projecteurs, jouets géants.'),
}
COLW = (832, 683, 832); ROWH = 384; PAD = 18; LEFT = 430; HEAD = 190; ROWGAP = 26
Wtot = LEFT + sum(COLW) + PAD * 5; Htot = HEAD + 6 * (ROWH + ROWGAP + 74) + 40
img = Image.new('RGB', (Wtot, Htot), (248, 244, 232)); d = ImageDraw.Draw(img)
INK = (24, 26, 56)
d.text((PAD * 2, 20), 'FOND DE LA PISCINE : 6 FAÇONS DE FAIRE LE DÉCOR LOINTAIN', font=font(46, True), fill=INK)
d.rounded_rectangle((PAD * 2, 90, PAD * 2 + 1260, 138), 10, fill=(255, 216, 74), outline=INK, width=3)
d.text((PAD * 2 + 16, 96), 'MAQUETTES DE COMPARAISON — RIEN DE VISUEL N\'EST RETENU', font=font(30, True), fill=INK)
d.text((PAD * 2, 148), 'Mêmes caméra de jeu, lumière, héros et bot dans les six lignes. Rendus Blender (Eevee) ; panoramas fabriqués par script, aucune génération payante.', font=font(24), fill=(70, 70, 90))
heads = ('Vue de jeu 832×384 (écran mobile)', 'Vue de jeu 1600×900 (réduite à 43 %)', 'Caméra tournée de 90° autour du héros (832×384)')
x = LEFT + PAD
for i, h in enumerate(heads):
    d.text((x, HEAD - 38), h, font=font(24, True), fill=INK); x += COLW[i] + PAD
y = HEAD
for opt in 'ABCDEF':
    od = os.path.join(OUT, 'rendus', opt); L, nm, desc = NAMES[opt]; st = M.get(opt, {})
    d.rounded_rectangle((PAD, y, PAD + 78, y + 78), 14, fill=INK); d.text((PAD + 20, y + 2), L, font=font(60, True), fill=(255, 216, 74))
    d.text((PAD + 94, y + 10), nm, font=font(30, True), fill=INK)
    words = desc.split(' '); lines = []; cur = ''
    for w in words:
        if d.textlength(cur + ' ' + w, font=font(21)) > LEFT - PAD * 3 - 4: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for k, ln in enumerate(lines[:6]): d.text((PAD, y + 92 + k * 27), ln, font=font(21), fill=(50, 50, 70))
    if st:
        mm = sum((p['W'] * p['H']) for p in st.get('panos', [])); mo = sum(p['file_bytes'] for p in st.get('panos', [])) / 1e6
        d.text((PAD, y + ROWH - 34), '%s tri · %d appels · %s Mo WebP' % (format(st['triangles_scene'], ',').replace(',', ' '), st['draw_calls_total'], ('%.2f' % mo) if mo else '—'), font=font(22, True), fill=INK)
    x = LEFT + PAD
    for i, f in enumerate(('jeu_832.png', 'jeu_1600.png', 'rot90_832.png')):
        p = os.path.join(od, f)
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            if i == 1: im = im.resize((683, 384), Image.LANCZOS)
            img.paste(im, (x, y)); d.rectangle((x - 1, y - 1, x + im.width, y + im.height), outline=INK, width=2)
        x += COLW[i] + PAD
    y += ROWH + ROWGAP + 74 - 74 + 0
    y += 0
img = img.crop((0, 0, Wtot, y + 20))
img.save(os.path.join(OUT, 'planche-fonds-A-F.png')); print(img.size)
