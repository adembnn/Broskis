"""Planche AVANT (D3 d'avant la passe) / APRES (sol de bassin uni, arbres, maisons, tout cartoon), memes cameras, plus gros plans arbres et maisons (python systeme, Pillow).
  python tools/planches/monter-d3-avant-apres.py     (apres pool_density.py render D3 new=0 puis render D3, et pool_density_mesures.py D3_avant D3)
Sortie : reports/arenes-v1/style/planche-d3-avant-apres.png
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
def im(tag, name, w=None):
    i = Image.open(os.path.join(REND, tag, name)).convert('RGB')
    if w and i.width != w: i = i.resize((w, int(i.height * w / i.width)), Image.LANCZOS)
    return i

def main():
    W = 832; gut = 24; pw = 2 * W + 3 * gut; M = json.load(open(os.path.join(STYLE, 'mesures-densite-D3.json'))); aud = json.load(open(os.path.join(STYLE, 'audit-textures.json')))
    na = {k: sum(v['verdict'] == 'PASS' for v in aud[k].values()) for k in aud}; nf = {k: sum(v['verdict'] == 'FAIL' for v in aud[k].values()) for k in aud}
    img = Image.new('RGB', (pw, 4600), BG); d = ImageDraw.Draw(img)
    d.text((gut, 12), 'BROSKIS · piscine · D3 avant / après : sol uni, arbres de caractère, maisons, tout cartoon', font=font(38, True), fill=INKC)
    d.text((gut, 62), 'Rien de visuel n\'est retenu. Mêmes caméras, même lumière, palette B1. Textures : audit tex_cartoon_audit.py (voir planche-toutes-textures.png).', font=font(22), fill=(90, 84, 120))
    cols = [('D3_avant', 'AVANT · D3 d\'avant la passe', f'textures : {na["avant"]} PASS / {nf["avant"]} FAIL'), ('D3', 'APRÈS · D3 retravaillé', f'textures : {na["apres"]} PASS / {nf["apres"]} FAIL')]
    rows = [('combat1 · vue de jeu 1600x900 (réduite)', 'combat1_1600.png', W), ('combat1 · 832x384 taille réelle', 'combat1_832x384.png', None), ('combat3 · 832x384', 'combat3_832x384.png', None),
            ('affiche · plan large (réduit)', 'affiche_1600.png', W), ('gros plan : arbres (platane, palmier, sapin, arbuste)', 'gp_arbres_1600.png', W), ('gros plan : maisons (8 modèles, 3 couleurs)', 'gp_maisons_1600.png', W)]
    y = 108; ys = {}
    d.rectangle([gut, y, gut + W, y + 74], fill=INKC); d.rectangle([2 * gut + W, y, 2 * gut + 2 * W, y + 74], fill=INKC)
    for i, (tag, t, sub) in enumerate(cols):
        x = gut + i * (W + gut); d.text((x + 12, y + 6), t, font=font(30, True), fill=(255, 255, 255)); d.text((x + 12, y + 44), sub, font=font(20), fill=(220, 215, 245))
    y += 86
    for (lab, f, w) in rows:
        for i, (tag, t, sub) in enumerate(cols):
            x = gut + i * (W + gut); d.text((x, y), lab, font=font(18), fill=INKC); pic = im(tag, f, w); img.paste(pic, (x, y + 24)); h = pic.height
        y += 24 + h + 12
    for i, (tag, t, sub) in enumerate(cols):
        m = M[tag]; x = gut + i * (W + gut); yy = y
        lines = [(f'{m["tris_apres"]:,} triangles après économies (avant économies {m["tris_avant"]:,})'.replace(',', ' '), True), (f'plafond 80 000 : {"OUI, tient" if m["tient_apres"] else "NON, ne tient pas"} · appels de dessin {m["appels_apres"]} (plafond R-C 60)', True),
                 (f'props ajoutés {m["props"]} dont instances {m["instances"]} · sol de combat libre {m["z0"]["free_pct"]:.0f} %', False),
                 (f'contraste héros / sol {m["contraste"]["normal"]:.1f}:1 (daltonien au pire {min(m["contraste"][k] for k in ("protan", "deutan", "tritan")):.1f}:1) · pixels très détaillés autour du héros {m["detail_anneau"]:.0f} %', False)]
        for t_, b_ in lines: d.text((x, yy), t_, font=font(20, b_), fill=INKC); yy += 28
    y += 130
    img = img.crop((0, 0, pw, y)); img.save(os.path.join(STYLE, 'planche-d3-avant-apres.png')); print('planche', img.size)

if __name__ == '__main__': main()
