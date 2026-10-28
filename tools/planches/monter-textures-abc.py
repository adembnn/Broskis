"""Planche de la direction B (Brawl Stars) : avant rose + deux palettes sans rose B1 / B2 (passe 3) (python systeme, Pillow).
  python tools/planches/monter-textures-abc.py [MEILLEURE]   (MEILLEURE = B1 ou B2 : sert a la planche de daltonisme)
Sorties dans reports/arenes-v1/style/ : planche-textures-B.png, planche-daltonisme.png (planche-persos-comparaison.png : ancienne, non regeneree)
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'maps-blender'))
import tex_cartoon_mesures as M
REND = M.REND; STYLE = M.STYLE; TEXOUT = M.TEXOUT
def font(sz, bold=False):
    for f in (r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
BG = (255, 250, 238); INKC = (27, 23, 53)
COLS = [('B', 'AVANT : B rose (passe 2)', "margelle, bande d'horizon et nuages roses, sol creme"),
        ('B1', 'B1  aqua classique', 'sol aqua, joints blancs, margelle sable, ciel bleu nuit vers turquoise'),
        ('B2', 'B2  aqua + accents chauds', 'memes bases, margelle sable et moutarde, corail, briques plus orangees')]

def im(tag, name, w=None):
    p = os.path.join(REND, tag, name)
    if not os.path.exists(p): return Image.new('RGB', (w or 832, int((w or 832) * 9 / 16)), (230, 230, 230))
    i = Image.open(p).convert('RGB')
    if w: i = i.resize((w, int(i.height * w / i.width)), Image.LANCZOS)
    return i

def swatches(tag, w):
    """7 pastilles : cases reelles des feuilles de textures (carreau, ligne de nage, margelle, mur du bassin, brique, beton, grillage)."""
    d = M.SRC if tag == 'AVANT' else os.path.join(TEXOUT, tag); lay = json.load(open(os.path.join(d, 'layout.json')))
    keys = [('terrain', 'tile_a'), ('terrain', 'tile_b'), ('terrain', 'navy'), ('terrain', 'coping_a'), ('terrain', 'wall_t' if tag != 'AVANT' else 'tile_c'), ('city', 'fac_brick'), ('terrain', 'concrete_a'), ('props', 'chainlink')]
    cell = (w - 7 * 6) // 8; out = Image.new('RGB', (w, cell), BG)
    for i, (sh, k) in enumerate(keys):
        a = Image.open(os.path.join(d, sh + '.png')).convert('RGBA'); x, y, ww, hh = lay[sh][k]; c = a.crop((x, y, x + ww, y + hh))
        if k == 'navy': c = c.crop((0, 0, 256, 68)).resize((256, 256))
        bgc = Image.new('RGBA', c.size, (120, 120, 140, 255)); c = Image.alpha_composite(bgc, c).convert('RGB').resize((cell, cell), Image.LANCZOS); out.paste(c, (i * (cell + 6), 0))
    return out

def planche(best):
    W = 832; gut = 24; pw = 3 * W + 4 * gut
    rows = []
    # hauteur : titre 120 + par colonne (1600 reduit 468, 832x384 384, bande 832 reduit 468 + 384, large 468, pastilles 104, mesures 90)
    img = Image.new('RGB', (pw, 3000), BG); d = ImageDraw.Draw(img)
    d.text((gut, 14), 'BROSKIS · piscine · direction B (Brawl Stars) sans rose · avant / B1 / B2', font=font(40, True), fill=INKC)
    d.text((gut, 66), 'Rien de visuel n\'est retenu : test de principe pour que Adem choisisse. Meme lumiere, memes cameras, memes persos (essai R-J : heros #CF4A0A, bots bleus, boss encre + or).', font=font(24), fill=(90, 84, 120))
    y0 = 118; mm = {}
    for i, (tag, title, sub) in enumerate(COLS):
        x = gut + i * (W + gut); y = y0
        d.rectangle([x, y, x + W, y + 78], fill=(27, 23, 53)); d.text((x + 12, y + 6), title, font=font(30, True), fill=(255, 255, 255)); d.text((x + 12, y + 46), sub, font=font(20), fill=(220, 215, 245)); y += 90
        d.text((x, y), 'combat1, vue de jeu 1600x900 (reduite)', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'combat1_1600.png', W), (x, y)); y += int(W * 9 / 16) + 10
        d.text((x, y), 'combat1 a 832x384, taille reelle (telephone en paysage)', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'combat1_832x384.png'), (x, y)); y += 384 + 10
        d.text((x, y), 'la bande : heros, 3 bots' + (', boss d\'essai' if tag != 'AVANT' else ' (ancien jeu : pas de boss)') + ' (reduite)', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'bande_1600.png', W), (x, y)); y += int(W * 9 / 16) + 10
        d.text((x, y), 'plan large : facade du fond + bassin (reduit)', font=font(18), fill=INKC); y += 24
        wp = 'large_facade_bassin.png'; img.paste(im(tag, wp, W), (x, y)); y += int(W * 9 / 16) + 10
        d.text((x, y), 'cases reelles des feuilles : carreau a, b, ligne de nage, margelle, mur du bassin, brique, beton, grillage', font=font(18), fill=INKC); y += 24; sw = swatches(tag, W); img.paste(sw, (x, y)); y += sw.height + 10
        o = M.render_measures(tag, os.path.join(REND, tag)); mm[tag] = o
        t = [f'saturation moy {o["sat_moy"]:.0f} % · S>60 % : {o["s60"]:.0f} % · V moy {o["val_moy"]:.0f} %', f'familles de teinte : {o["familles"]} · plus grosse {o["fam_max"]:.0f} %']
        if 'c_normal' in o: t.append('contraste pull/sol : ' + ' · '.join(f'{k} {o["c_" + k]:.1f}' for k in ('normal', 'protan', 'deutan', 'tritan', 'gray')))
        for line in t: d.text((x, y), line, font=font(20, True), fill=INKC); y += 26
        ymax = y
    img = img.crop((0, 0, pw, ymax + 16)); os.makedirs(STYLE, exist_ok=True); img.save(os.path.join(STYLE, 'planche-textures-B.png')); return mm

def daltonisme(best):
    """Meilleure direction : vue normale, protan, deutan, tritan, gris ; combat1 et bande (best = 'D3' : rendus de la piscine D3 en palette B2, combat1 et persos)."""
    W = 640; gut = 16; names = M.VIEWS; pw = len(names) * W + (len(names) + 1) * gut
    D3 = best == 'D3'; REND_ = os.path.join(os.path.dirname(M.REND), 'rendus-densite') if D3 else M.REND
    img = Image.new('RGB', (pw, 1300), BG); d = ImageDraw.Draw(img)
    d.text((gut, 12), f'Simulation du daltonisme, palette {best} (Vienot pour protan et deutan, Machado pour tritan, en RGB lineaire) · rien de visuel n\'est retenu', font=font(30, True), fill=INKC)
    y = 64
    for nm in (('combat1_1600.png', 'persos_1600.png') if D3 else ('combat1_1600.png', 'bande_1600.png')):
        src = (np.asarray(Image.open(os.path.join(REND_, best, nm)).convert('RGB').resize((W, int(W * 9 / 16)), Image.LANCZOS), np.float32) / 255) if D3 else (np.asarray(im(best, nm, W), np.float32) / 255)
        for i, v in enumerate(names):
            x = gut + i * (W + gut); s = (M.simulate(src, v) * 255).astype(np.uint8); img.paste(Image.fromarray(s), (x, y + 30))
            d.text((x, y), {'normal': 'normal', 'protan': 'protanopie', 'deutan': 'deuteranopie', 'tritan': 'tritanopie', 'gray': 'niveaux de gris'}[v], font=font(22, True), fill=INKC)
        y += 30 + int(W * 9 / 16) + 24
    o = M.render_measures(best, os.path.join(REND_, best))
    if 'c_normal' in o:
        d.text((gut, y), 'contraste de luminance pull du heros / sol (WCAG, cible >= 3:1) : ' + ' · '.join(f'{k} {o["c_" + k]:.2f}:1' for k in names), font=font(24, True), fill=INKC); y += 34
        d.text((gut, y), 'contraste contour d\'encre / sol : ' + ' · '.join(f'{k} {o["o_" + k]:.1f}:1' for k in names), font=font(22), fill=INKC); y += 34
    img.crop((0, 0, pw, y + 10)).save(os.path.join(STYLE, 'planche-daltonisme.png'))

def comparaison(best):
    """Meme direction, memes cameras : persos de l'essai R-J contre ancien heros rouge et bots jaunes (« avant »)."""
    W = 800; gut = 16; img = Image.new('RGB', (2 * W + 3 * gut, 1100), BG); d = ImageDraw.Draw(img)
    d.text((gut, 12), f'Direction {best} : essai R-J (gauche) contre ancien jeu (droite) · l\'essai n\'est pas une decision', font=font(30, True), fill=INKC)
    y = 62
    for j, (tag, cap) in enumerate((('', 'ESSAI R-J : heros #CF4A0A, bots #1F78C8 #0A5C99 #2B3A9E, boss #2A1F3D + or'), ('_persos_avant', 'AVANT : heros #E0452B, bots jaunes #F7B500'))):
        x = gut + j * (W + gut); d.text((x, y), cap, font=font(17, True), fill=INKC)
        yy = y + 34
        for nm in ('combat1_1600.png', 'bande_1600.png'):
            img.paste(im(best + tag, nm, W), (x, yy)); yy += int(W * 9 / 16) + 8
        o = M.render_measures(best + tag, os.path.join(REND, best + tag)); yb = yy
        if 'c_normal' in o:
            for line in ('contraste pull/sol (normal, protan, deutan, tritan, gris) :', '   ' + ' · '.join(f'{o["c_" + k]:.2f}' for k in M.VIEWS)): d.text((x, yb), line, font=font(20, True), fill=INKC); yb += 26
        yend = yb
    img.crop((0, 0, img.width, yend + 10)).save(os.path.join(STYLE, 'planche-persos-comparaison.png'))

if __name__ == '__main__':
    best = sys.argv[1] if len(sys.argv) > 1 else 'B1'
    if best != 'D3': planche(best)
    daltonisme(best)
    if best != 'D3' and os.path.exists(os.path.join(REND, best + '_persos_avant', 'combat1_1600.png')): comparaison(best)
    print('ok')
