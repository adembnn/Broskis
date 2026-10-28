"""Planche de TOUTES les textures de la scene, avant et apres la correction « tout est cartoon » (python systeme).
  python tools/planches/monter-toutes-textures.py          (apres python tools/maps-blender/tex_cartoon_audit.py)
Sortie : reports/arenes-v1/style/planche-toutes-textures.png  ; chaque case : vignette AVANT (a gauche) et APRES (a droite), etiquetee PASS (vert) ou FAIL (rouge) avec la raison.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'maps-blender'))
import tex_cartoon_audit as A
STYLE = os.path.join(REPO, 'reports', 'arenes-v1', 'style')
def font(sz, bold=False):
    for f in (r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
BG = (255, 250, 238); INKC = (27, 23, 53); GREEN = (22, 140, 70); RED = (200, 40, 40)
TH = 150

def thumb(arr):
    h, w = arr.shape[:2]; bg = np.zeros((h, w, 3), np.float32); yy, xx = np.mgrid[0:h, 0:w]; chk = (((yy // 16) + (xx // 16)) % 2 == 0)[..., None]; bg[:] = np.where(chk, 0.62, 0.78)
    rgb = arr[..., :3] * arr[..., 3:4] + bg * (1 - arr[..., 3:4]); im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)); s = TH / max(w, h)
    return im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)

def main():
    res = json.load(open(os.path.join(STYLE, 'audit-textures.json'))); ap = {n: (a, sc) for n, a, sc in A.collect('apres')}
    BEF = os.environ.get('BEFORE_MB')        # dossier tools/maps-blender d'un `git archive ca19910` : « avant » = les textures normalisees du commit precedent (sinon : l'ancien « avant » de l'audit)
    if BEF:
        import importlib.util
        spec = importlib.util.spec_from_file_location('tex_cartoon_audit_before', os.path.join(BEF, 'tex_cartoon_audit.py')); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
        res['avant'] = B.run('apres'); av = {n: (a, sc) for n, a, sc in B.collect('apres')}
    else: av = {n: (a, sc) for n, a, sc in A.collect('avant')}
    names = sorted(set(res['avant']) | set(res['apres']))
    names = [n for n in names if not (res['avant'].get(n, {}).get('verdict') == 'VIDE' and res['apres'].get(n, {}).get('verdict') in (None, 'VIDE'))]
    per_row = 5; cw = 2 * TH + 3 * 10; ch = TH + 64; rows = (len(names) + per_row - 1) // per_row
    sa = sum(v['verdict'] == 'PASS' for v in res['avant'].values()); fa = sum(v['verdict'] == 'FAIL' for v in res['avant'].values())
    sp = sum(v['verdict'] == 'PASS' for v in res['apres'].values()); fp = sum(v['verdict'] == 'FAIL' for v in res['apres'].values())
    W = per_row * cw + 20; img = Image.new('RGB', (W, 150 + rows * ch + 40), BG); d = ImageDraw.Draw(img)
    d.text((14, 10), 'BROSKIS · toutes les textures de la scène · avant / après la passe B2', font=font(38, True), fill=INKC)
    d.text((14, 60), f'AVANT : {sa} PASS · {fa} FAIL    APRÈS : {sp} PASS · {fp} FAIL   (audit tex_cartoon_audit.py : ≤ 6 couleurs, pas de grain, motifs ≥ 24 px, encre ≥ 3 px, 2 à 3 tons)', font=font(24, True), fill=GREEN if fp == 0 else RED)
    d.text((14, 98), 'Chaque case : vignette AVANT (gauche) et APRÈS (droite) sur damier gris. Rien de visuel n\'est retenu : base de discussion. Persos : palette KayKit (peau, cuir, métal gardés ; seuls les tissus prennent la couleur du perso).', font=font(20), fill=(90, 84, 120))
    for i, n in enumerate(names):
        x = 10 + (i % per_row) * cw; y = 140 + (i // per_row) * ch; d.text((x, y), n, font=font(17, True), fill=INKC)
        for k, (which, src) in enumerate((('avant', av), ('apres', ap))):
            xx = x + k * (TH + 10); r = res[which].get(n)
            if n in src and r and r['verdict'] != 'VIDE':
                t = thumb(src[n][0]); img.paste(t, (xx, y + 24 + (TH - t.height) // 2)); ok = r['verdict'] == 'PASS'
                d.rectangle([xx, y + 24, xx + TH, y + 24 + TH], outline=GREEN if ok else RED, width=3)
                d.text((xx, y + 26 + TH), ('PASS' if ok else 'FAIL') + (' ' + ('avant' if k == 0 else 'après')), font=font(18, True), fill=GREEN if ok else RED)
                if not ok: d.text((xx, y + 46 + TH), '; '.join(r['fails'])[:34], font=font(13), fill=RED)
            else:
                d.rectangle([xx, y + 24, xx + TH, y + 24 + TH], outline=(180, 180, 180), width=1); d.text((xx + 8, y + 24 + TH // 2 - 10), 'n\'existait pas' if k == 0 else '-', font=font(15), fill=(150, 150, 150))
    img = img.crop((0, 0, W, 140 + rows * ch + 10)); img.save(os.path.join(STYLE, 'planche-toutes-textures.png')); print('planche', img.size)

if __name__ == '__main__': main()
