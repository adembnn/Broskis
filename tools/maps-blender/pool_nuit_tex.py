"""Textures du décor de NUIT de la piscine (fiche #13, passe nuit, variante B) : bitume de parking cartoon et planche de couleurs du kit (voitures, poteaux, buissons, plots).
Python système (numpy, Pillow, scipy), pas Blender :  python pool_nuit_tex.py            -> écrit public/assets/arenas/nuit/asphalte.png et kit.png, puis les audite
Style B : encre épaisse, 3 tons, aplats, motifs >= 24 px sur 1024. Les cases (256 px) sont auditées par tex_cartoon_audit.audit_cell SANS toucher à ses seuils ;
le résultat est écrit dans reports/arenes-v1/nuit/audit-textures-nuit.txt.
Bitume : tuile de 8,2 m (1024 px, 125 px/m). Places de stationnement de 2,7 m (lignes crème de 26 px = 21 cm, cernées d'encre), une barre de butée, fissures encrées, taches de forme nette
(une par case : le bitume reste à 2 ou 3 tons dans chaque case)."""
import os, sys, math, random, importlib.util, json
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(REPO, 'public', 'assets', 'arenas', 'nuit'); os.makedirs(OUT, exist_ok=True)
SS = 2  # suréchantillonnage : bords nets mais anticrénelés

INK = (32, 26, 46)
BASE, CLAIR, FONCE = (107, 117, 153), (138, 149, 188), (74, 84, 120)
CREME = (237, 230, 204)

def blob(cx, cy, r, rng, n=11):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; rr = r * rng.uniform(0.78, 1.0)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def asphalte():
    rng = random.Random(41); W = 1024 * SS
    im = Image.new('RGB', (W, W), BASE); d = ImageDraw.Draw(im)
    # une tache par case de 256 px (clair ou foncé, alternées), entière dans sa case et dans l'espace libre entre les lignes et la butée
    CX = (214, 367, 640, 943); CY = (128, 384, 690, 896)
    for j in range(4):
        for i in range(4):
            d.polygon(blob(CX[i] * SS, CY[j] * SS, rng.uniform(36, 40) * SS if i == 0 else rng.uniform(40, 50) * SS, rng), fill=CLAIR if (i + j) % 2 == 0 else FONCE)
    # lignes de places : x = 140, 484, 826 (ni sur le bord de la tuile ni à cheval sur une case), butée y = 590..616
    def bande(x0, y0, x1, y1):
        e = 5 * SS
        d.rectangle([x0 * SS - e, y0 * SS - e, x1 * SS + e, y1 * SS + e], fill=INK)
    for x in (140, 484, 826): bande(x, 0, x + 26, 1023)
    bande(140, 590, 852, 616)
    for x in (140, 484, 826): d.rectangle([x * SS, 0, (x + 26) * SS, 1023 * SS], fill=CREME)
    d.rectangle([140 * SS, 590 * SS, 852 * SS, 616 * SS], fill=CREME)
    # fissures encrées (traits de 5 px), loin des lignes
    def fissure(x, y, n, ang):
        pts = [(x, y)]
        for _ in range(n):
            ang += rng.uniform(-0.7, 0.7); x += 28 * math.cos(ang); y += 28 * math.sin(ang); pts.append((x, y))
        d.line([(px * SS, py * SS) for px, py in pts], fill=INK, width=5 * SS, joint='curve')
    for (x, y, a) in ((200, 130, 0.5), (620, 300, 2.2), (900, 120, 1.0), (300, 720, 0.2), (640, 900, 3.5), (930, 560, 2.6), (60, 420, 5.0)): fissure(x, y, 6, a)
    return im.resize((1024, 1024), Image.LANCZOS)

# planche du kit : 4 x 2 cases de 256 px, chaque case = 3 bandes (éclat 25 %, base 50 %, ombre 25 %), couleurs sourdes
CASES = [
    ('menthe', (168, 216, 192), (127, 181, 154), (90, 144, 120)),
    ('moutarde', (232, 197, 102), (201, 162, 58), (160, 128, 39)),
    ('creme', (244, 234, 208), (224, 210, 172), (187, 170, 133)),
    ('brique', (212, 128, 106), (176, 82, 63), (138, 59, 46)),
    ('gris-bleu', (169, 184, 208), (124, 143, 168), (92, 110, 136)),
    ('vitre', (150, 190, 238), (96, 140, 206), (62, 96, 160)),   # vitres claires : pare-brise lisible dans la nuit
    ('pneu', (90, 90, 110), (70, 70, 90), (52, 52, 74)),
    ('buisson', (79, 160, 142), (47, 117, 102), (32, 83, 73)),
]
def kit():
    im = Image.new('RGB', (1024, 512)); d = ImageDraw.Draw(im)
    for k, (_, c1, c2, c3) in enumerate(CASES):
        x, y = (k % 4) * 256, (k // 4) * 256
        d.rectangle([x, y, x + 255, y + 63], fill=c1); d.rectangle([x, y + 64, x + 255, y + 191], fill=c2); d.rectangle([x, y + 192, x + 255, y + 255], fill=c3)
    return im

def audit(path, tag, lines):
    spec = importlib.util.spec_from_file_location('aud', os.path.join(HERE, 'tex_cartoon_audit.py')); aud = importlib.util.module_from_spec(spec); spec.loader.exec_module(aud)
    arr = np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255; H, W = arr.shape[:2]; n = f = 0
    for j in range(H // 256):
        for i in range(W // 256):
            r = aud.audit_cell(arr[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256], 1.0); n += 1; f += r['verdict'] == 'FAIL'
            lines.append(f"  {tag} case {i},{j}: {r['verdict']} couleurs {r.get('colors95')} grain {r.get('grain')} motif {r.get('motif')} encre {r.get('ink_share')}%/{r.get('ink_w')}px tons {r.get('tones')} {'; '.join(r['fails'])}")
    lines.insert(len(lines) - n, f'{tag} : {n - f} PASS / {f} FAIL sur {n} cases')
    return f

if __name__ == '__main__':
    asphalte().save(os.path.join(OUT, 'asphalte.png'), optimize=True); kit().save(os.path.join(OUT, 'kit.png'), optimize=True)
    L = ['AUDIT cartoon des textures de la passe de nuit (tools/maps-blender/tex_cartoon_audit.py, seuils inchangés), cases de 256 px']
    fa = audit(os.path.join(OUT, 'asphalte.png'), 'asphalte', L); fk = audit(os.path.join(OUT, 'kit.png'), 'kit', L)
    dst = os.path.join(REPO, 'reports', 'arenes-v1', 'nuit'); os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, 'audit-textures-nuit.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n'); print('\n'.join(L)); sys.exit(1 if fa + fk else 0)
