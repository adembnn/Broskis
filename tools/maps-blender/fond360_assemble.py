"""Assemble les 6 faces de cube rendues par `fond360.py -- bake=B|F` en un panorama cylindrique (colonne = azimut, ligne = tan(elevation)),
meme convention que src/scene/maps/sky.ts (cylindre vu de l'interieur, rayon quelconque). Sur-echantillonne x2 puis reduit par moyenne de surface (INTER_AREA, sans affutage).
Usage : python fond360_assemble.py B|F [largeur=4096] [phi0_deg=180]
Sortie : reports/arenes-v1/fond360/pano/<B|F>_bake.webp (qualite 90, WebP) + met a jour pano/caps.json (horizon, bouchons haut et bas)."""
import sys, os, json, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PANO = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360', 'pano')
tag = sys.argv[1]; W = int(next((a.split('=')[1] for a in sys.argv if a.startswith('largeur=')), 4096))
PHI0 = math.radians(float(next((a.split('=')[1] for a in sys.argv if a.startswith('phi0_deg=')), 180)))
UP_DEG, DOWN_DEG = 40.0, 15.0     # au-dela, le sol 3D (sol de l arene) ou le bouchon de ciel couvrent tout
S = 2
ppr = W / (2 * math.pi)                                   # pixels par radian (horizontal) = pixels par unite de tan(elevation) (vertical)
up = math.tan(math.radians(UP_DEG)) * ppr; down = math.tan(math.radians(DOWN_DEG)) * ppr
H = int(round(up + down)); hz = up / H
Ws, Hs = W * S, H * S
cols = (np.arange(Ws) + 0.5) / Ws; rows = (np.arange(Hs) + 0.5) / Hs
phi = PHI0 - 2 * math.pi * cols
tan_el = (hz * H - rows * H) / ppr                          # ligne -> tan(elevation)
dx = np.broadcast_to(np.cos(phi)[None, :], (Hs, Ws)); dy = np.broadcast_to(np.sin(phi)[None, :], (Hs, Ws)); dz = np.broadcast_to(tan_el[:, None], (Hs, Ws))
faces = dict(px=((1, 0, 0), (0, 0, 1)), nx=((-1, 0, 0), (0, 0, 1)), py=((0, 1, 0), (0, 0, 1)), ny=((0, -1, 0), (0, 0, 1)), pz=((0, 0, 1), (0, 1, 0)), nz=((0, 0, -1), (0, 1, 0)))
D = np.stack([dx, dy, dz], -1).astype(np.float32)
ax = np.abs(D); dom = np.argmax(ax, -1); sgn = np.take_along_axis(D, dom[..., None], -1)[..., 0] >= 0
out = np.zeros((Hs, Ws, 3), np.float32); TMAX = math.tan(math.radians(47))
for k, (f, u) in faces.items():
    f = np.array(f, np.float32); u = np.array(u, np.float32); r = np.cross(f, u)
    axis = int(np.argmax(np.abs(f))); want = f[axis] > 0
    sel = (dom == axis) & (sgn == want)
    if not sel.any(): continue
    d = D[sel]; t = 1.0 / (d @ f)
    a = (d @ r) * t; b = (d @ u) * t
    N = 2048
    mx = ((a / TMAX + 1) / 2 * N - 0.5).astype(np.float32); my = ((1 - b / TMAX) / 2 * N - 0.5).astype(np.float32)
    img = cv2.imread(os.path.join(PANO, 'faces_' + tag, k + '.png'), cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32)
    n = mx.size; pad = (-n) % 4096
    mxp = np.pad(mx, (0, pad)).reshape(-1, 4096); myp = np.pad(my, (0, pad)).reshape(-1, 4096)
    samp = cv2.remap(img, mxp, myp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)[:n]
    out[sel] = samp
res = cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA)
res8 = np.clip(res + 0.5, 0, 255).astype(np.uint8)
os.makedirs(PANO, exist_ok=True)
Image.fromarray(res8).save(os.path.join(PANO, tag + '_bake.webp'), quality=90, method=6)
Image.fromarray(res8).save(os.path.join(PANO, tag + '_bake_preview.png'))
hexc = lambda v: '#%02X%02X%02X' % tuple(int(x) for x in v)
caps = json.load(open(os.path.join(PANO, 'caps.json'))) if os.path.exists(os.path.join(PANO, 'caps.json')) else {}
caps.update({'phi0_deg': math.degrees(PHI0), tag + '_horizon': hz, tag + '_top': hexc(res8[:6].reshape(-1, 3).mean(0)), tag + '_bot': hexc(res8[-6:].reshape(-1, 3).mean(0))})
json.dump(caps, open(os.path.join(PANO, 'caps.json'), 'w'), indent=1)
print('pano', tag, W, H, 'horizon', round(hz, 4), os.path.getsize(os.path.join(PANO, tag + '_bake.webp')) / 1e6, 'Mo')
