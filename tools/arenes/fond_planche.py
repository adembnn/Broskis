"""Planche de comparaison des captures du moteur (tools/arenes/fond-jeu.mjs). Une case par entrée, un titre lisible au-dessus de chaque case. Aucune retouche de l'image.
Usage : python -I tools/arenes/fond_planche.py --dossier reports/arenes-v1/fond360/jeu --taille 832x384 --cap 0 --cols 2 --sortie planche.png [--sans-hud] c4="c4 · terrain vague" decor3d="référence : décor 3D"
  Chaque entrée `tag=titre` lit <dossier>/<tag>/fond-<tag>_<taille>_cap<cap>[_sans-hud].png.
  Plusieurs caps : --cap 0,90,180,270 met une case par cap pour la première entrée seulement (planche d'un candidat)."""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont

def police(taille):
    for f in ('C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/arial.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, taille)
    return ImageFont.load_default()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dossier', required=True); ap.add_argument('--taille', default='832x384'); ap.add_argument('--cap', default='0')
    ap.add_argument('--cols', type=int, default=2); ap.add_argument('--sortie', required=True); ap.add_argument('--sans-hud', action='store_true'); ap.add_argument('--titre', default=''); ap.add_argument('--grille', action='store_true')
    ap.add_argument('cases', nargs='+')
    a = ap.parse_args()
    caps = [int(c) for c in a.cap.split(',')]
    cases = []
    if a.grille:      # une ligne par candidat, une colonne par cap
        ims = []
        for e in a.cases:
            tag, titre = e.split('=', 1)
            for c in caps:
                p = os.path.join(a.dossier, tag, f'fond-{tag}_{a.taille}_cap{c}{"_sans-hud" if a.sans_hud else ""}.png')
                ims.append((f'{titre} · {c}°', Image.open(p).convert('RGB')))
        a.cols = len(caps)
        cases = None
    elif len(caps) > 1:
        tag, titre = a.cases[0].split('=', 1)
        cases = [(tag, f'{titre} · caméra {c}°', c) for c in caps]
    else:
        for e in a.cases:
            tag, titre = e.split('=', 1); cases.append((tag, titre, caps[0]))
    suf = '_sans-hud' if a.sans_hud else ''
    if cases is not None:
        ims = []
        for tag, titre, c in cases:
            p = os.path.join(a.dossier, tag, f'fond-{tag}_{a.taille}_cap{c}{suf}.png')
            ims.append((titre, Image.open(p).convert('RGB')))
    w, h = ims[0][1].size; band = 44; gap = 10; top = 54 if a.titre else 0
    cols = min(a.cols, len(ims)); rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w + (cols + 1) * gap, top + rows * (h + band) + (rows + 1) * gap), (24, 24, 28))
    d = ImageDraw.Draw(sheet); f = police(24)
    if a.titre: d.text((gap, 12), a.titre, fill=(255, 255, 255), font=police(28))
    for i, (titre, im) in enumerate(ims):
        x = gap + (i % cols) * (w + gap); y = top + gap + (i // cols) * (h + band + gap)
        d.rectangle([x, y, x + w, y + band], fill=(0, 0, 0)); d.text((x + 10, y + 8), titre, fill=(255, 255, 255), font=f)
        sheet.paste(im, (x, y + band))
    sheet.save(a.sortie); print(a.sortie, sheet.size)

if __name__ == '__main__': main()
