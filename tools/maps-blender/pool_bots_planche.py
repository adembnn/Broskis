"""Planche des 3 options de couleurs de bots : reports/arenes-v1/style/planche-bots-ABC.png (+ vues deutan / tritan de chaque option, ecrites a cote des rendus).
Lit les rendus de pool_bots_abc.py et les mesures de pool_bots_mesures.py. Lancer : python -I pool_bots_planche.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bots_cvd import *
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); STY = os.path.join(REPO, 'reports', 'arenes-v1', 'style'); BO = os.path.join(STY, 'bots-abc')
F = 'C:/Windows/Fonts/'
def font(n, s): return ImageFont.truetype(F + n, s)
FB, FR, FM = 'segoeuib.ttf', 'segoeui.ttf', 'consola.ttf'
INKC, CREAM, WHITE = (27, 23, 53), (255, 249, 236), (255, 255, 255)
TYPES = ('charger', 'shooter', 'heavy', 'lobber'); NOMS = dict(charger='Charger', shooter='Shooter', heavy='Heavy', lobber='Lobber')
MODEN = dict(normal='N', protan='P', deutan='D', tritan='T')
M = json.load(open(os.path.join(STY, 'mesures-bots-abc.json'), encoding='utf8'))
DESC = {'A': ('A · Une teinte sombre par type', 'Teal, charbon, pierre, chocolat. Silhouettes de la fiche #14 seulement (bouclier du Heavy, bombe du Lobber).'),
        'B': ('B · Echelle de valeur + un signal clair par type', 'Un gris de valeur par type (clair a tres sombre) et un signal vif sur les sangles et l\'objet : lime, creme, menthe, blanc.'),
        'C': ('C · Maillot bicolore haut / bas + silhouette', 'Hors du reflexe teinte : deux moities de maillot et un accessoire qui change le contour (crete, chapeau pointu, epaulettes, bombe sur la tete).')}

def cvd_files():
    for opt in 'ABC':
        for src in ('jeu_832x384', 'alignes_1600'):
            im = np.asarray(Image.open(os.path.join(BO, opt, src + '.png')).convert('RGB'), np.float64) / 255
            for mode in ('protan', 'deutan', 'tritan'):
                if src == 'alignes_1600' and mode == 'protan': continue
                Image.fromarray((np.clip(simulate(im, mode), 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(BO, opt, '%s_%s.png' % (src, mode)))

def txt_color(h): return (255, 255, 255) if lum(hex2rgb(h)) < 0.3 else INKC

def main():
    cvd_files()
    CW, GAP, MG = 840, 24, 28; W = MG * 2 + CW * 3 + GAP * 2
    d0 = Image.new('RGB', (W, 6000), CREAM); d = ImageDraw.Draw(d0)
    d.text((MG, 22), 'BROSKIS · piscine · couleurs des 4 bots du chapitre 2, options A / B / C', font=font(FB, 40), fill=INKC)
    d.text((MG, 76), "Rien de visuel n'est retenu. Mêmes caméras, même lumière, mêmes positions : seules les couleurs (et en C les accessoires) changent. Héros inchangé (vermillon #A8400A).", font=font(FR, 20), fill=INKC)
    d.text((MG, 104), "Proportions de la fiche #14 dans les 3 options (Charger petit 1,45 m, Shooter grand et fin 2,0 m, Heavy massif 2,4 m avec bouclier). Le Lobber est le squelette KayKit, provisoire. Dangers inchangés (jaune #FFC400 / encre #1B1735).", font=font(FR, 20), fill=INKC)
    y_top = 150; ys = {}
    def label(x, y, t, s=17): d.text((x, y), t, font=font(FR, s), fill=INKC)
    ymax = 0
    for i, opt in enumerate('ABC'):
        x0 = MG + i * (CW + GAP); y = y_top; spec = json.load(open(os.path.join(BO, opt, 'specs.json'), encoding='utf8'))['specs']
        d.rectangle([x0, y, x0 + CW, y + 94], fill=INKC); d.text((x0 + 14, y + 8), DESC[opt][0], font=font(FB, 27), fill=WHITE)
        # description sur 2 lignes
        words = DESC[opt][1].split(); lines = [''];
        for w in words:
            if d.textlength(lines[-1] + ' ' + w, font=font(FR, 17)) > CW - 28: lines.append(w)
            else: lines[-1] = (lines[-1] + ' ' + w).strip()
        for k, l in enumerate(lines[:2]): d.text((x0 + 14, y + 44 + k * 21), l, font=font(FR, 17), fill=(225, 222, 240))
        y += 106
        # pastilles
        for j, typ in enumerate(TYPES):
            sp = spec[typ]; cx = x0 + j * (CW // 4); w = CW // 4 - 12
            top = sp['main']; bot = sp.get('alt', sp['main'])
            d.rectangle([cx, y, cx + w, y + 40], fill=tuple(int(c * 255) for c in hex2rgb(top)), outline=INKC, width=3)
            d.rectangle([cx, y + 40, cx + w, y + 80], fill=tuple(int(c * 255) for c in hex2rgb(bot)), outline=INKC, width=3)
            d.text((cx + 8, y + 8), NOMS[typ], font=font(FB, 19), fill=txt_color(top)); d.text((cx + 8, y + 48), top if not sp.get('alt') else bot, font=font(FM, 16), fill=txt_color(bot))
            if sp.get('alt'): d.text((cx + w - 82, y + 10), top, font=font(FM, 16), fill=txt_color(top))
            acc = sp.get('metal') or (sp.get('acc') if (opt != 'A' and sp.get('acc')) else None)
            if opt == 'C': acc = sp.get('acc') if typ in ('charger', 'shooter') else sp.get('acc2')
            if acc and opt != 'A':
                d.ellipse([cx + w - 30, y + 48, cx + w - 8, y + 70], fill=tuple(int(c * 255) for c in hex2rgb(acc)), outline=INKC, width=2)
        y += 92; d.text((x0, y), 'carré haut = tissu (C : moitié haute) · carré bas = moitié basse (C) · pastille = signal / accessoire', font=font(FR, 15), fill=INKC); y += 28
        def paste(path, size, cap, y):
            im = Image.open(path).convert('RGB');
            if size: im = im.resize(size, Image.LANCZOS)
            label(x0, y, cap); y += 24; d0.paste(im, (x0, y)); d.rectangle([x0, y, x0 + im.width, y + im.height], outline=INKC, width=2); return y + im.height + 14
        y = paste(os.path.join(BO, opt, 'jeu_1600.png'), (CW, CW * 900 // 1600), 'vue de jeu · 1600x900 (réduite à %d)' % CW, y)
        y = paste(os.path.join(BO, opt, 'jeu_832x384.png'), None, 'vue de jeu · 832x384 taille réelle', y)
        y = paste(os.path.join(BO, opt, 'alignes_1600.png'), (CW, CW * 900 // 1600), 'alignés de face (héros, Charger, Shooter, Heavy, Lobber) · 1600x900 réduite', y)
        y = paste(os.path.join(BO, opt, 'jeu_832x384_deutan.png'), None, 'vue de jeu · DEUTAN (simulation Machado 2009, sévérité 1,0) · 832x384', y)
        y = paste(os.path.join(BO, opt, 'jeu_832x384_tritan.png'), None, 'vue de jeu · TRITAN · 832x384', y)
        label(x0, y, 'alignés · deutan | tritan (réduits)'); y += 24
        for k, mode in enumerate(('deutan', 'tritan')):
            im = Image.open(os.path.join(BO, opt, 'alignes_1600_%s.png' % mode)).convert('RGB').resize((CW // 2 - 4, (CW // 2 - 4) * 900 // 1600), Image.LANCZOS); d0.paste(im, (x0 + k * (CW // 2 + 4), y))
        y += (CW // 2 - 4) * 900 // 1600 + 16
        # tableau des contrastes
        R = M[opt]['bots']; ft = font(FM, 15); fh = font(FB, 16)
        d.text((x0, y), 'Contrastes mesurés · N normal, P protan, D deutan, T tritan', font=fh, fill=INKC); y += 26
        cols = ['bot', 'teinte'] + ['sol ' + MODEN[m] for m in MODES] + ['héros ' + MODEN[m] for m in MODES]
        xs_ = [0, 110, 200, 262, 324, 386, 448, 520, 592, 664]
        d.rectangle([x0, y, x0 + CW, y + 24], fill=INKC)
        for c, xx in zip(cols, xs_): d.text((x0 + xx + 6, y + 3), c, font=font(FM, 14), fill=WHITE)
        y += 26
        for typ in TYPES:
            r = R[typ]
            for jj, t in enumerate(r['teintes']):
                dm = r['modes']; vals = [dm[m]['design_vs_sol'][jj] for m in MODES] + [dm[m]['design_vs_heros'][jj] for m in MODES]
                bad = [(v < 3.0) for v in vals[:4]] + [(v < 20) for v in vals[4:]]
                if any(bad): d.rectangle([x0, y, x0 + CW, y + 22], fill=(255, 214, 200))
                else: d.rectangle([x0, y, x0 + CW, y + 22], fill=(238, 244, 236) if (TYPES.index(typ) % 2) else WHITE)
                row = [NOMS[typ] + (' bas' if jj else ''), t] + ['%.1f:1' % v for v in vals[:4]] + ['%.0f' % v for v in vals[4:]]
                for c, xx in zip(row, xs_): d.text((x0 + xx + 6, y + 2), c, font=ft, fill=INKC)
                y += 23
        d.text((x0, y + 4), 'sol = contraste de luminance teinte / sol aqua mesuré (seuil 3:1)', font=font(FR, 15), fill=INKC)
        d.text((x0, y + 24), 'héros = écart de couleur CIEDE2000 teinte / héros (seuil 20, choisi ici)', font=font(FR, 15), fill=INKC)
        em = M[opt]['ecart_min_entre_bots']
        d.text((x0, y + 44), 'écart mini entre deux bots (CIEDE2000) : ' + '  '.join('%s %.0f' % (MODEN[m], em[m][0]) for m in MODES), font=font(FR, 15), fill=INKC)
        rv = ['%s %s' % (NOMS[t][:3], '/'.join('%.1f' % R[t]['modes'][m]['rendu_vs_sol'] for m in ('normal', 'deutan'))) for t in TYPES]
        d.text((x0, y + 64), 'mesure sur le rendu (tronc et jambes), bot/sol N/D : ' + ' · '.join(rv), font=font(FR, 15), fill=INKC)
        ymax = max(ymax, y + 90)
    y = ymax + 6
    ref = M['actuel_provisoire']
    d.text((MG, y), 'Rappel : les teintes provisoires actuelles échouent déjà.', font=font(FB, 22), fill=INKC); y += 32
    d.text((MG, y), 'Charger vert #3FA34D : %.1f:1 sur le sol et écart au héros %.0f en deutan (seuils 3:1 et 20) · Shooter os #EDE3C4 : %.1f:1 sur le sol · Heavy #4D4742 passe (%.1f:1).' % (ref['charger']['deutan']['vs_sol'], ref['charger']['deutan']['vs_heros'], ref['shooter']['normal']['vs_sol'], ref['heavy']['normal']['vs_sol']), font=font(FR, 20), fill=INKC); y += 40
    d.text((MG, y), 'Ce que la mesure dit : le sol aqua est très clair (luminance 0,6 à 0,8), donc seul un bot sombre atteint 3:1. Il reste du teal, des gris et des bruns : les deux bots les plus proches ne sont séparés que de 7 à 14 (CIEDE2000) selon l’option et le mode de vision.', font=font(FR, 20), fill=INKC); y += 30
    d.text((MG, y), 'Recommandation : C, parce que c\'est la seule où le type de bot se lit sans la couleur (crête, chapeau, épaulettes, bombe sur la tête), alors que A et B ne reposent que sur des écarts de teinte ou de gris de 7 à 13.', font=font(FB, 21), fill=INKC); y += 44
    d.text((MG, y), 'Non mesuré : téléphone réel et écran de mauvaise qualité, bots en mouvement, effets de tir, daltonisme partiel (simulation à sévérité 1,0 seulement). Heavy de A et C au plus juste (3,1 à 3,5:1). Contours d’encre soudés (weld_hull) dans ces rendus seulement. Seuil héros de 20 choisi ici, non validé.', font=font(FR, 18), fill=INKC); y += 34
    out = d0.crop((0, 0, W, y + 10)); out.save(os.path.join(STY, 'planche-bots-ABC.png')); print('planche', out.size)

main()
