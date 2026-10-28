"""Outils de couleur pour la planche des bots : simulation du daltonisme (Machado 2009, severite 1.0), luminance relative, contraste WCAG, ecart CIEDE2000.
Sert a pool_bots_abc.py (rendus) et pool_bots_mesures.py (tableau). Aucune dependance hors numpy."""
import numpy as np

MACHADO = {
    'protan': np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    'deutan': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    'tritan': np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}
MODES = ('normal', 'protan', 'deutan', 'tritan')

def hex2rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float64)
def rgb2hex(c): c = np.clip(np.round(np.asarray(c) * 255), 0, 255).astype(int); return '#%02X%02X%02X' % tuple(c)
def to_lin(c): c = np.asarray(c, np.float64); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def to_srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
def lum(c): return float(to_lin(c) @ np.array([0.2126, 0.7152, 0.0722]))
def contrast(a, b): la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi + 0.05) / (lo + 0.05)

def simulate(img, mode):
    """img : tableau (..., 3) sRGB 0..1. Renvoie le meme tableau vu par un oeil protan / deutan / tritan (ou inchange pour 'normal')."""
    if mode == 'normal': return img
    return to_srgb(to_lin(img) @ MACHADO[mode].T)

def lab(c):
    l = to_lin(c); M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = (M @ l) / np.array([0.95047, 1.0, 1.08883]); f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])

def de2000(c1, c2):
    L1, a1, b1 = lab(c1); L2, a2, b2 = lab(c2); Lm = (L1 + L2) / 2; C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2); Cm = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7))); a1p, a2p = (1 + G) * a1, (1 + G) * a2; C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2); Cmp = (C1p + C2p) / 2
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360; h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dh = h2p - h1p
    if C1p * C2p == 0: dh = 0
    elif dh > 180: dh -= 360
    elif dh < -180: dh += 360
    dH = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh) / 2)
    Hm = (h1p + h2p) / 2 if abs(h1p - h2p) <= 180 else (h1p + h2p + 360) / 2
    if C1p * C2p == 0: Hm = h1p + h2p
    T = 1 - 0.17 * np.cos(np.radians(Hm - 30)) + 0.24 * np.cos(np.radians(2 * Hm)) + 0.32 * np.cos(np.radians(3 * Hm + 6)) - 0.20 * np.cos(np.radians(4 * Hm - 63))
    SL = 1 + 0.015 * (Lm - 50) ** 2 / np.sqrt(20 + (Lm - 50) ** 2); SC = 1 + 0.045 * Cmp; SH = 1 + 0.015 * Cmp * T
    RT = -2 * np.sqrt(Cmp ** 7 / (Cmp ** 7 + 25 ** 7)) * np.sin(np.radians(60 * np.exp(-(((Hm - 275) / 25) ** 2))))
    dL, dC = L2 - L1, C2p - C1p
    return float(np.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH)))

def hsv_h(c):
    import colorsys; return colorsys.rgb_to_hsv(*c)[0] * 360
