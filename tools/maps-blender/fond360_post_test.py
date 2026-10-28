"""Fabrique des images degradees a partir du panorama provisoire et verifie que fond360_post.py les repare (mesures a l'appui).
Entrees ecrites dans reports/arenes-v1/fond360/post-test/entree/, sorties dans .../sortie/, planche de comparaison planche-tests.png.
Cas : (1) tour complet propre (le panorama provisoire) ; (2) raccord casse + bruit + rampe de lumiere ; (3) horizon decale (estime, non donne) ;
      (4) dominante rose/violette ; (5) image qui ne boucle pas du tout (JPEG)."""
import os, sys, json, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fond360_post as P
REPO = P.REPO; OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360'); T = os.path.join(OUT, 'post-test'); IN = os.path.join(T, 'entree'); SO = os.path.join(T, 'sortie')
os.makedirs(IN, exist_ok=True); os.makedirs(SO, exist_ok=True)
ref = np.asarray(Image.open(os.path.join(OUT, 'pano', 'P_reference-3x2.png')).convert('RGB'))      # 1536 x 1024, 120 deg, horizon au milieu, ne boucle pas
tour = np.asarray(Image.open(os.path.join(OUT, 'pano', 'P_bake.webp')).convert('RGB'))
rng = np.random.default_rng(7)
Image.fromarray(tour).save(os.path.join(IN, '01-tour-complet-propre.png'))
# (2) quasi-boucle cassee : le tour moins 60 colonnes (les deux bords sont a 5 deg l'un de l'autre : meme ville, pas tout a fait le meme endroit) + bruit gaussien + rampe de lumiere
c90 = tour[:, :tour.shape[1] - 60]; w = c90.shape[1]; ramp = np.linspace(-22, 22, w)[None, :, None]
n2 = np.clip(c90.astype(np.float32) + ramp + rng.normal(0, 7, c90.shape), 0, 255).astype(np.uint8); Image.fromarray(n2).save(os.path.join(IN, '02-raccord-casse-bruite.png'))
# 3 : horizon decale : on retire 150 lignes en haut (l'horizon passe de 0.5 a ~0.41)
Image.fromarray(ref[150:]).save(os.path.join(IN, '03-horizon-decale.png'))
# 4 : dominante rose/violet (teinte vers le magenta + saturation)
f = ref.astype(np.float32) * np.array([1.30, 0.80, 1.20]); hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.minimum(hsv[..., 1] * 1.35, 255)
Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)).save(os.path.join(IN, '04-dominante-rose.png'))
# 5 : JPEG qui ne boucle pas
Image.fromarray(ref).save(os.path.join(IN, '05-ne-boucle-pas.jpg'), quality=85)

def ns(**k):
    d = dict(horizon=0.62, horizon_in=0.5, auto_horizon=False, repetitions=3, largeur=0, saturation=0.47, bouclage='auto', nom_moteur='')
    d.update(k); return argparse.Namespace(**d)
cases = [('01-tour-complet-propre.png', ns(horizon=0.7576, horizon_in=0.7576, repetitions=1, nom_moteur='piscine')), ('02-raccord-casse-bruite.png', ns(horizon=0.7576, horizon_in=0.7576, repetitions=1)), ('03-horizon-decale.png', ns(horizon_in=0.414)),
         ('04-dominante-rose.png', ns()), ('05-ne-boucle-pas.jpg', ns())]
reps = []
for f_, a in cases:
    r = P.process(os.path.join(IN, f_), a, SO); reps.append((f_, r))
    print(f_, '| raccord', r['raccord']['raccord_avant'], '->', r['raccord']['raccord_final'], '(', r['raccord']['methode'], ') | horizon', r['horizon']['source'], '->', r['horizon']['voulu'], '| sat', r['entree']['saturation_moyenne'], '->', r['sortie']['saturation_moyenne'],
          '| rose/violet', r['entree']['part_rose_violet_pct'], '->', r['sortie']['part_rose_violet_pct'], '|', 'TOUT OK' if r['tout_ok'] else r['verifications'])
json.dump({f_: r for f_, r in reps}, open(os.path.join(T, 'mesures-tests.json'), 'w'), indent=1, ensure_ascii=False)
# planche : entree | sortie (meme hauteur) + controle du raccord
def fnt(s):
    for p_ in ('C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf'):
        if os.path.exists(p_): return ImageFont.truetype(p_, s)
    return ImageFont.load_default()
rowsimg = []
for f_, r in reps:
    nm = os.path.splitext(f_)[0]; a = Image.open(os.path.join(IN, f_)).convert('RGB'); b = Image.open(os.path.join(SO, nm + '.webp')).convert('RGB'); c = Image.open(os.path.join(SO, nm + '_raccord.png')).convert('RGB')
    th = 300; a = a.resize((int(a.width * th / a.height), th)); b = b.resize((int(b.width * th / b.height), th)); c = c.resize((int(c.width * th / c.height), th)) if c.height else c
    a = a.resize((min(a.width, 640), th)); b = b.resize((min(b.width, 640), th))
    row = Image.new('RGB', (a.width + b.width + c.width + 60, th + 44), (248, 244, 232)); d = ImageDraw.Draw(row)
    d.text((8, 4), '%s  |  raccord %s -> %s  |  saturation %.2f -> %.2f  |  rose/violet %.1f %% -> %.1f %%  |  %s' % (f_, r['raccord']['raccord_avant'], r['raccord']['raccord_final'], r['entree']['saturation_moyenne'], r['sortie']['saturation_moyenne'], r['entree']['part_rose_violet_pct'], r['sortie']['part_rose_violet_pct'], 'OK' if r['tout_ok'] else 'ECHEC'), font=fnt(20), fill=(24, 26, 56))
    row.paste(a, (8, 40)); row.paste(b, (a.width + 30, 40)); row.paste(c, (a.width + b.width + 52, 40)); rowsimg.append(row)
W = max(r_.width for r_ in rowsimg); sheet = Image.new('RGB', (W, sum(r_.height for r_ in rowsimg)), (248, 244, 232)); y = 0
for r_ in rowsimg: sheet.paste(r_, (0, y)); y += r_.height
sheet.save(os.path.join(T, 'planche-tests.png')); print(sheet.size)
