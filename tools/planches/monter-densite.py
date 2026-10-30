"""Planche du lot « densite du decor » (python systeme, Pillow) :
  python tools/planches/monter-densite.py
Sortie : reports/arenes-v1/style/planche-densite-D1-D2-D3.png
4 colonnes (AVANT = rendu actuel, D1, D2, D3) ; lignes : combat1 1600 reduit, combat1 832x384 taille reelle, combat3 832x384, affiche (plan large) ; mesures en pied.
Lit reports/arenes-v1/style/rendus-densite/ et mesures-densite.json (pool_density_mesures.py).
"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
REND = os.path.join(REPO, 'reports', 'arenes-v1', 'style', 'rendus-densite'); STYLE = os.path.join(REPO, 'reports', 'arenes-v1', 'style')
def font(sz, bold=False):
    for f in (r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
BG = (255, 250, 238); INKC = (27, 23, 53)
COLS = [('AVANT', 'AVANT · rendu actuel', 'la piscine seule, textures du style B'),
        ('D1', 'D1 · respire', '6 couverts bas, 2 hauts, 10 props en couronne, 2 plans de fond'),
        ('D2', 'D2 · fourni', 'D1 + couronne dense (~30 props), 4 plans de fond qui se chevauchent'),
        ('D3', 'D3 · plein de vie', 'D2 + jouets géants, bannières, guirlandes, foule, grande roue, néons')]

def im(tag, name, w=None):
    p = os.path.join(REND, tag, name)
    if not os.path.exists(p): return Image.new('RGB', (w or 832, int((w or 832) * 9 / 16)), (230, 230, 230))
    i = Image.open(p).convert('RGB')
    if w and i.width != w: i = i.resize((w, int(i.height * w / i.width)), Image.LANCZOS)
    return i

def main():
    W = 832; gut = 24; pw = 4 * W + 5 * gut; M = json.load(open(os.path.join(STYLE, 'mesures-densite.json')))
    img = Image.new('RGB', (pw, 3300), BG); d = ImageDraw.Draw(img)
    d.text((gut, 14), 'BROSKIS · piscine · trois niveaux de densité du décor · mêmes caméras, même lumière, même style B', font=font(40, True), fill=INKC)
    d.text((gut, 66), 'Rien de visuel n\'est retenu : comparaison de principe pour qu\'Adem choisisse. Couches additives sur la piscine ; tout est texturé (feuille density.png) ; héros vermillon #CF4A0A, bots bleus.', font=font(24), fill=(90, 84, 120))
    y0 = 112; ymax = y0
    for i, (tag, title, sub) in enumerate(COLS):
        x = gut + i * (W + gut); y = y0; m = M[tag]
        d.rectangle([x, y, x + W, y + 80], fill=INKC); d.text((x + 12, y + 6), title, font=font(32, True), fill=(255, 255, 255)); d.text((x + 12, y + 48), sub, font=font(20), fill=(220, 215, 245)); y += 92
        d.text((x, y), 'combat1, vue de jeu 1600x900 (réduite)', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'combat1_1600.png', W), (x, y)); y += int(W * 9 / 16) + 10
        d.text((x, y), 'combat1 à 832x384, taille réelle (téléphone en paysage)', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'combat1_832x384.png'), (x, y)); y += 384 + 10
        d.text((x, y), 'combat3 à 832x384, autre point de vue de jeu', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'combat3_832x384.png'), (x, y)); y += 384 + 10
        d.text((x, y), 'affiche : plan large (réduit)', font=font(18), fill=INKC); y += 24; img.paste(im(tag, 'affiche_1600.png', W), (x, y)); y += int(W * 9 / 16) + 14
        ok = 'OUI, tient' if m['tient_apres'] else 'NON, ne tient pas'
        if tag == 'AVANT':
            l1 = (f'{m["tris_avant"]:,} triangles tel quel'.replace(',', ' ') + f'  ({m["tris_apres"]:,} après économies)'.replace(',', ' '), True); ok = 'OUI, tient'
        else: l1 = (f'{m["tris_apres"]:,} triangles après économies'.replace(',', ' ') + f'  (avant : {m["tris_avant"]:,})'.replace(',', ' '), True)
        lines = [l1, (f'plafond 80 000 : {ok}' + ('' if tag == 'AVANT' else f'  ·  appels de dessin {m["appels_apres"]}'), True),
                 (f'props ajoutés : {m["props"]}  ·  dont instances : {m["instances"]}', False),
                 (f'contraste héros / sol : {m["contraste"]["normal"]:.1f}:1 (daltonien {min(m["contraste"][k] for k in ("protan", "deutan", "tritan")):.1f}:1 au pire)', False),
                 (f'pixels très détaillés autour du héros : {m["detail_anneau"]:.0f} %', False),
                 (f'sol de combat libre : {m["z0"]["free_pct"]:.0f} %', False)]
        for t_, b_ in lines: d.text((x, y), t_, font=font(21, b_), fill=INKC); y += 28
        ymax = max(ymax, y)
    y = ymax + 14
    d.rectangle([gut, y, pw - gut, y + 6], fill=INKC); y += 20
    leg = ['Lecture : D1 ajoute le minimum qui change le sol (couverts bas et hauts, coin nature, fond en 2 plans) ; D2 remplit la couronne de plage et le fond en 4 plans ; D3 ajoute des géants, des bannières, une foule caricaturale, une grande roue et des néons.',
           'Règles tenues par script : aucun objet opaque de plus de 1,2 m entre la caméra et les combattants (guirlandes fines exclues), passages de 1,6 m minimum, au moins 70 % du sol libre, tout texturé en style B (seuls les émissifs et le contour d\'encre n\'ont pas d\'image).',
           'Triangles : comptage de pool.py. « Avant économies » = sans les économies (immeubles du fond en volumes simples sans faces dos au bassin, ciel et margelle simplifiés, segments plafonnés, contours d\'encre ≤ 3 cm supprimés). Les instances économisent des appels de dessin, pas des triangles.',
           'Palette B1 (aqua classique, sans rose ni violet) héritée de proto/ar-textures ; le choix B1 ou B2 reste ouvert : seule la densité est à juger ici. AVANT est rendu sans les économies (rendu actuel) ; D1 à D3 les incluent.']
    for t_ in leg: d.text((gut, y), t_, font=font(22), fill=INKC); y += 32
    img = img.crop((0, 0, pw, y + 12)); os.makedirs(STYLE, exist_ok=True); img.save(os.path.join(STYLE, 'planche-densite-D1-D2-D3.png')); print('planche', img.size)

if __name__ == '__main__': main()
