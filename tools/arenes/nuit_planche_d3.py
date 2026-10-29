"""Planches de la variante D : référence, B, D (héros vermillon recoloré partout). Dérivé de nuit_planche.py. Usage : python -I tools/arenes/nuit_planche.py <dossier nuit>
Écrit planche-nuit-ABC-832.png (832x384 avec interface, caps 0 et 90) et planche-nuit-ABC-1600.png (1600x900 sans interface, caps 0 et 270, réduit de moitié par case)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]
def font(sz):
    for f in ('C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/segoeuib.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
COLS = [('ref-h', 'Ref', 'RÉFÉRENCE · vrai héros (Local Kid)'), ('D', 'D', 'D · Knight repeint en vermillon (même version, doublure)'), ('D-h', 'D', 'D · avec le vrai héros The Local Kid')]
def planche(taille, caps, suffixe, sortie, reduire):
    w, h = taille; cw, ch = int(w * reduire), int(h * reduire); bandeau = 56; pied = 44; marge = 6; lg = 30
    W = (cw + marge) * 3 + marge; H = bandeau + (ch + lg + marge) * len(caps) + pied
    M = Image.new('RGB', (W, H), (18, 18, 22)); d = ImageDraw.Draw(M)
    for k, (dossier, tag, titre) in enumerate(COLS):
        x = marge + k * (cw + marge)
        d.text((x + 4, 10), titre, fill=(255, 255, 255), font=font(30 if w < 1000 else 34))
        for r, cap in enumerate(caps):
            p = f'{D}/{dossier}/fond-nuit{"Ref" if tag == "Ref" else tag}_{w}x{h}_cap{cap}{suffixe}.png'
            im = Image.open(p).convert('RGB').resize((cw, ch), Image.LANCZOS)
            y = bandeau + r * (ch + lg + marge)
            d.text((x + 4, y + 2), f'cap {cap}°', fill=(200, 200, 210), font=font(20)); M.paste(im, (x, y + lg))
    d.text((marge + 4, H - 36), "Rien de visuel n'est retenu · captures du vrai moteur (Playwright), pool, ?fond=c4, adversaire immobile · héros : The Local Kid (?hero=localkid, branche hero/local-kid) sauf colonne centrale (Knight repeint) · BROSKIS #13 variante D", fill=(255, 210, 63), font=font(22))
    M.save(sortie); print(sortie, M.size)
planche((832, 384), (0, 90, 180, 270), '', f'{D}/planche-nuit-D3-832.png', 1.0)
planche((1600, 900), (0, 90, 180, 270), '_sans-hud', f'{D}/planche-nuit-D3-1600.png', 0.6)
