"""Mesures des rendus du gymnase (python systeme : numpy + Pillow), memes definitions que tex_cartoon_mesures.py et pool_density_mesures.py (piscine B2 / D3).
  python gym3_mesures.py   -> ajoute a reports/arenes-v1/gymnase/mesures.txt (apres gym3.py) et ecrit planche-daltonisme.png
Par rendu combat 1600x900 : couleurs (saturation moyenne, part de S > 60 %, familles de teinte), contraste de luminance heros / sol (WCAG, normal, protan, deutan, tritan, gris) sur l'anneau de 18 a 60 px,
contraste du contour d'encre, part de pixels tres detailles (gradient > 0,22) dans l'anneau de 18 a 130 px autour du heros.
Le heros est detecte a sa couleur (vermillon #AF430B : teinte 10-30 deg, S > 70 %, hors bots bleus) ; aucun element du decor n'est orange.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tex_cartoon_mesures as M
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'gymnase')
SHOTS = ('combat1_ring', 'combat2_est', 'combat3_couloir', 'combat4_scene')

def luma(img): return img[..., 0] * 0.2126 + img[..., 1] * 0.7152 + img[..., 2] * 0.0722

def one(name):
    img = M.load(os.path.join(OUT, name + '.png')); h_, s_, v_ = M.hsv(img); res = {}
    res['sat_moy'] = s_.mean() * 100; res['s60'] = (s_ > 0.6).mean() * 100; res['val_moy'] = v_.mean() * 100
    colored = s_ > 0.2; fam = np.histogram(h_[colored], bins=12, range=(0, 360))[0] / max(1, colored.sum())
    res['familles'] = ', '.join(f'{int(i * 30)}-{int(i * 30 + 30)}:{f * 100:.0f}%' for i, f in enumerate(fam) if f >= 0.08)
    hero = (h_ >= 8) & (h_ <= 32) & (s_ > 0.7) & (v_ > 0.25) & (v_ < 0.85)
    res['hero_px'] = int(hero.sum())
    if hero.sum() < 80: return res, None
    m = Image.fromarray((hero * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)); a = np.asarray(m) > 0      # ferme les trous (reflet)
    flo = M.ring(a, 18, 60) & ~(((h_ >= 190) & (h_ <= 260) & (s_ > 0.5)))              # sans les bots bleus
    er = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 0; body = er & hero
    if body.sum() < 30: body = a
    for v in M.VIEWS:
        s = M.simulate(img, v); yb = float(np.median(M.Y(s[body]))); yf = float(np.median(M.Y(s[flo])))
        res[f'c_{v}'] = M.wcag(yb, yf)
    res['body_rgb'] = (np.median(img[body], axis=0) * 255).astype(int).tolist(); res['floor_rgb'] = (np.median(img[flo], axis=0) * 255).astype(int).tolist()
    L = luma(img); gx = np.abs(np.diff(L, axis=1, prepend=L[:, :1])); gy = np.abs(np.diff(L, axis=0, prepend=L[:1, :])); g = np.maximum(gx, gy)
    big = M.ring(a, 18, 130)
    res['detail_pct'] = float((g[big] > 0.22).mean() * 100)
    return res, a

def sheet(img_names):
    tiles = []
    for nm in img_names[:2]:
        img = M.load(os.path.join(OUT, nm + '.png'))
        row = [Image.fromarray((M.simulate(img, k) * 255).astype(np.uint8)).resize((400, 225)) for k in M.VIEWS]; tiles.append(row)
    W = Image.new('RGB', (400 * 5, 225 * len(tiles) + 24), (20, 20, 24))
    from PIL import ImageDraw
    d = ImageDraw.Draw(W)
    for i, k in enumerate(M.VIEWS): d.text((400 * i + 8, 6), k, fill=(235, 235, 235))
    for r, row in enumerate(tiles):
        for i, t in enumerate(row): W.paste(t, (400 * i, 24 + 225 * r))
    W.save(os.path.join(OUT, 'planche-daltonisme.png'))

def main():
    L = ['', 'MESURES des rendus 1600x900 (gym3_mesures.py : memes definitions que la piscine B2 / D3)',
         'cibles : saturation moyenne 40-55 %, S > 60 % : 15-30 %, >= 4 familles de teinte, contraste heros / sol >= 3:1 dans les 4 vues (normal, protan, deutan, tritan), pixels tres detailles autour du heros <= 6 %']
    for nm in SHOTS:
        p = os.path.join(OUT, nm + '.png')
        if not os.path.exists(p): continue
        r, _ = one(nm)
        s = f'{nm} : sat moy {r["sat_moy"]:.0f} % | S>60 % : {r["s60"]:.0f} % | V moy {r["val_moy"]:.0f} % | familles {r["familles"]}'
        if 'c_normal' in r:
            s += (f' | heros {r["hero_px"]} px, pull {r["body_rgb"]}, sol {r["floor_rgb"]} | contraste normal {r["c_normal"]:.2f}:1 protan {r["c_protan"]:.2f}:1 deutan {r["c_deutan"]:.2f}:1 tritan {r["c_tritan"]:.2f}:1 gris {r["c_gray"]:.2f}:1'
                  f' | pixels tres detailles autour du heros {r["detail_pct"]:.1f} %')
        else: s += f' | heros non detecte ({r["hero_px"]} px)'
        L.append(s)
    open(os.path.join(OUT, 'mesures.txt'), 'a', encoding='utf8').write('\n'.join(L) + '\n'); print('\n'.join(L))
    sheet([n for n in SHOTS if os.path.exists(os.path.join(OUT, n + '.png'))])

main()
