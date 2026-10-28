"""Monte les comparaisons AVANT / APRES des rendus de jeu (memes angles) : l'AVANT vient du commit af177ad (git show), l'APRES des fichiers courants.
Usage (depuis la racine du depot) : python tools/maps-blender/artefacts_comparaisons.py
Sortie : reports/arenes-v1/artefacts/comparaisons/<dossier>__<nom>.jpg  (1600 px : AVANT au-dessus, APRES dessous ; 832x384 : cote a cote)
"""
import os, subprocess, io
from PIL import Image, ImageDraw, ImageFont
F = lambda n: ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', n)
OUT = 'reports/arenes-v1/artefacts/comparaisons'; os.makedirs(OUT, exist_ok=True)
FILES = ['reports/arenes-v1/style/rendus-densite/D3/' + n for n in ('persos_1600.png', 'combat1_1600.png', 'combat1_832x384.png', 'combat3_832x384.png', 'affiche_1600.png', 'affiche_832x384.png', 'gp_arbres_1600.png', 'gp_maisons_1600.png')] + \
        ['reports/arenes-v1/piscine/' + n for n in ('combat1_longueur.png', 'combat1_longueur_832x384.png', 'combat2_mouette.png', 'combat2_mouette_832x384.png', 'combat3_gradins.png', 'combat3_gradins_832x384.png', 'combat4_coin_est.png', 'combat4_coin_est_832x384.png', 'affiche.png')]
for f in FILES:
    n = os.path.basename(os.path.dirname(f)) + '__' + os.path.basename(f).replace('.png', '.jpg')
    a = Image.open(io.BytesIO(subprocess.run(['git', 'show', 'af177ad:' + f], capture_output=True, check=True).stdout)).convert('RGB'); b = Image.open(f).convert('RGB')
    if a.width >= 1600:
        W = Image.new('RGB', (1600, 1880), (30, 34, 46)); d = ImageDraw.Draw(W)
        d.text((10, 8), 'AVANT (af177ad)  ' + os.path.basename(f), font=F(26), fill=(255, 255, 255)); W.paste(a, (0, 40)); d.text((10, 948), 'APRES', font=F(26), fill=(255, 255, 255)); W.paste(b, (0, 980))
    else:
        W = Image.new('RGB', (832 * 2 + 30, 384 + 50), (30, 34, 46)); d = ImageDraw.Draw(W)
        d.text((10, 8), 'AVANT  ' + os.path.basename(f), font=F(20), fill=(255, 255, 255)); W.paste(a, (0, 40)); d.text((852, 8), 'APRES', font=F(20), fill=(255, 255, 255)); W.paste(b, (862, 40))
    W.save(os.path.join(OUT, n), quality=88)
print('ok', len(FILES))
