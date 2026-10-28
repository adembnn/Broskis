"""Assemble les 6 faces de cube rendues par `fond360.py -- bake=B|F` ou `fond360_sans_decor.py -- bake` en panoramas cylindriques
(colonne = azimut, ligne = tan(elevation)), meme convention que src/scene/maps/sky.ts (cylindre vu de l'interieur, rayon quelconque).
Sur-echantillonne x2 puis reduit par moyenne de surface (INTER_AREA, sans affutage).
Usage : python fond360_assemble.py <B|F|P> [largeur=4096] [phi0_deg=180]
Sorties : pano/<tag>_bake.webp (tour complet, 360 deg, WebP qualite 90) + met a jour pano/caps.json (horizon, bouchons haut et bas)
          pour P : aussi pano/P_reference-3x2.png (1536x1024, 120 deg de large, horizon au milieu : image de composition a joindre a ChatGPT)."""
import sys, os, json, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PANO = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360', 'pano')
FACES = dict(px=((1, 0, 0), (0, 0, 1)), nx=((-1, 0, 0), (0, 0, 1)), py=((0, 1, 0), (0, 0, 1)), ny=((0, -1, 0), (0, 0, 1)), pz=((0, 0, 1), (0, 1, 0)), nz=((0, 0, -1), (0, 1, 0)))
TMAX = math.tan(math.radians(47))   # les faces sont rendues avec 94 deg de champ

def sample(tag, D, S_unused=None):
    """D : (h, w, 3) directions -> (h, w, 3) couleurs lues dans les 6 faces."""
    Hs, Ws = D.shape[:2]
    ax = np.abs(D); dom = np.argmax(ax, -1); sgn = np.take_along_axis(D, dom[..., None], -1)[..., 0] >= 0
    out = np.zeros((Hs, Ws, 3), np.float32)
    for k, (f, u) in FACES.items():
        f = np.array(f, np.float32); u = np.array(u, np.float32); r = np.cross(f, u)
        axis = int(np.argmax(np.abs(f))); want = f[axis] > 0
        sel = (dom == axis) & (sgn == want)
        if not sel.any(): continue
        d = D[sel]; t = 1.0 / (d @ f); a = (d @ r) * t; b = (d @ u) * t; N = 2048
        mx = ((a / TMAX + 1) / 2 * N - 0.5).astype(np.float32); my = ((1 - b / TMAX) / 2 * N - 0.5).astype(np.float32)
        img = cv2.imread(os.path.join(PANO, 'faces_' + tag, k + '.png'), cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32)
        n = mx.size; pad = (-n) % 4096
        mxp = np.pad(mx, (0, pad)).reshape(-1, 4096); myp = np.pad(my, (0, pad)).reshape(-1, 4096)
        out[sel] = cv2.remap(img, mxp, myp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)[:n]
    return out

def cylinder(tag, W, H, hz, phi_start, span, S=2):
    """Image W x H : colonnes de phi_start (gauche) en tournant vers la droite sur `span` radians ; ligne = tan(elevation) * (W / span) ; horizon a la fraction hz."""
    Ws, Hs = W * S, H * S; ppr = W / span
    cols = (np.arange(Ws) + 0.5) / Ws; rows = (np.arange(Hs) + 0.5) / Hs
    phi = phi_start - span * cols; tan_el = (hz * H - rows * H) / ppr
    D = np.stack([np.broadcast_to(np.cos(phi)[None, :], (Hs, Ws)), np.broadcast_to(np.sin(phi)[None, :], (Hs, Ws)), np.broadcast_to(tan_el[:, None], (Hs, Ws))], -1).astype(np.float32)
    res = cv2.resize(sample(tag, D), (W, H), interpolation=cv2.INTER_AREA)
    return np.clip(res + 0.5, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    tag = sys.argv[1]; W = int(next((a.split('=')[1] for a in sys.argv if a.startswith('largeur=')), 4096))
    PHI0 = math.radians(float(next((a.split('=')[1] for a in sys.argv if a.startswith('phi0_deg=')), 180)))
    UP_DEG, DOWN_DEG = 40.0, 15.0     # au-dela, le sol 3D (sol de l'arene) ou le bouchon de ciel couvrent tout
    ppr = W / (2 * math.pi); up = math.tan(math.radians(UP_DEG)) * ppr; down = math.tan(math.radians(DOWN_DEG)) * ppr
    H = int(round(up + down)); hz = up / H
    res8 = cylinder(tag, W, H, hz, PHI0, 2 * math.pi)
    os.makedirs(PANO, exist_ok=True)
    Image.fromarray(res8).save(os.path.join(PANO, tag + '_bake.webp'), quality=90, method=6)
    hexc = lambda v: '#%02X%02X%02X' % tuple(int(x) for x in v)
    cp = os.path.join(PANO, 'caps.json'); caps = json.load(open(cp)) if os.path.exists(cp) else {}
    caps.update({'phi0_deg': math.degrees(PHI0), tag + '_horizon': hz, tag + '_top': hexc(res8[:6].reshape(-1, 3).mean(0)), tag + '_bot': hexc(res8[-6:].reshape(-1, 3).mean(0))})
    json.dump(caps, open(cp, 'w'), indent=1)
    print('pano', tag, W, H, 'horizon', round(hz, 4), round(os.path.getsize(os.path.join(PANO, tag + '_bake.webp')) / 1e6, 3), 'Mo')
    if tag == 'P':
        # reference de composition 3:2 (1536 x 1024), 120 deg de large centres sur la lune, horizon au milieu (plus de 30 deg de ciel, 30 deg de sol)
        span = math.radians(120); az0 = math.atan2(22, 262)       # azimut de la lune de la scene
        ref = cylinder('P', 1536, 1024, 0.5, az0 + span / 2, span)
        Image.fromarray(ref).save(os.path.join(PANO, 'P_reference-3x2.png')); print('reference 3x2 ecrite')
