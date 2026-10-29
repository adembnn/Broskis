"""Poids des textures d'un GLB de la piscine, et apercu « feuilles du lot 1 dans l'ancien GLB » (python systeme : numpy, Pillow).
  python tex_cartoon_poids.py mesure [pool.glb]          -> taille decodee de chaque image (largeur x hauteur x 4 octets x 4/3 pour les mipmaps) et total en Mo
  python tex_cartoon_poids.py echanger entree.glb sortie.glb   -> copie le GLB en remplacant ses images par les feuilles actuelles de tex-densite/_B1x et density.png
     (la geometrie et les UV restent ceux du GLB d'entree : comparaison avant/apres limitee aux textures ; la feuille « glowatlas » est gardee telle quelle)
Ordre des images du GLB de la piscine : terrain, city, props, glowatlas, sky, hsB, hsC, density, hsA, dd, decals (voir inventaire.json).
"""
import os, sys, io, json, struct
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); XDIR = os.path.join(HERE, 'tex-densite', '_B1x'); DENS = os.path.join(HERE, 'tex-densite')
NAMES = ['terrain', 'city', 'props', 'glowatlas', 'sky', 'hsB', 'hsC', 'density', 'hsA', 'dd', 'decals']

def read_glb(path):
    d = open(path, 'rb').read(); jl = struct.unpack('<I', d[12:16])[0]; js = json.loads(d[20:20 + jl]); off = 20 + jl; bl = struct.unpack('<I', d[off:off + 4])[0]
    return js, d[off + 8:off + 8 + bl]

def view(js, bn, i): v = js['bufferViews'][i]; o = v.get('byteOffset', 0); return bn[o:o + v['byteLength']]

def mesure(path):
    js, bn = read_glb(path); tot = 0; L = []; rows = []
    for i, im in enumerate(js['images']):
        img = Image.open(io.BytesIO(view(js, bn, im['bufferView']))); mb = img.size[0] * img.size[1] * 4 * 4 / 3 / 1e6; tot += mb
        L.append('%-10s %5d x %-5d %-4s %7.1f Mo decodes (avec mipmaps)' % (NAMES[i] if i < len(NAMES) else str(i), img.size[0], img.size[1], img.mode, mb)); rows.append((NAMES[i], img.size, mb))
    L.append('TOTAL %.1f Mo decodes, %d images, GLB %.2f Mo' % (tot, len(js['images']), os.path.getsize(path) / 1e6))
    return '\n'.join(L), tot

def sheet_path(name):
    return os.path.join(DENS, 'density.png') if name == 'density' else os.path.join(XDIR, name + '.png')

def echanger(src, dst):
    js, bn = read_glb(src); new = {}
    for i, im in enumerate(js['images']):
        nm = NAMES[i]
        if nm == 'glowatlas': continue
        old = Image.open(io.BytesIO(view(js, bn, im['bufferView']))); img = Image.open(sheet_path(nm)).convert('RGBA' if old.mode == 'RGBA' else 'RGB')
        b = io.BytesIO(); img.save(b, 'WEBP', quality=92, method=4); new[im['bufferView']] = b.getvalue()
    parts = []; off = 0
    for i, v in enumerate(js['bufferViews']):
        data = new.get(i) or view(js, bn, i)
        while off % 4: parts.append(b'\0'); off += 1
        nv = dict(v); nv['byteOffset'] = off; nv['byteLength'] = len(data); js['bufferViews'][i] = nv; parts.append(data); off += len(data)
    while off % 4: parts.append(b'\0'); off += 1
    js['buffers'][0]['byteLength'] = off; jb = json.dumps(js, separators=(',', ':')).encode()
    while len(jb) % 4: jb += b' '
    binb = b''.join(parts); out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(jb) + 8 + len(binb)) + struct.pack('<I', len(jb)) + b'JSON' + jb + struct.pack('<I', len(binb)) + b'BIN\0' + binb
    open(dst, 'wb').write(out); print('ecrit', dst, '%.2f Mo' % (len(out) / 1e6))

if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'mesure'
    if m == 'mesure': print(mesure(sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, 'public', 'assets', 'arenas', 'pool.glb'))[0])
    else: echanger(sys.argv[2], sys.argv[3])
