"""Audit « tout est cartoon » de la texture de The Local Kid (fiche #36), avec le script d'audit d'Adem SANS TOUCHER AUX SEUILS :
tools/heros/vendor/tex_cartoon_audit.py est la copie octet pour octet de tools/maps-blender/tex_cartoon_audit.py (branches proto/ar-*).
Python systeme (numpy, scipy, Pillow). Usage : python -W ignore tools/heros/audit-textures.py [--out reports/heros/audit-textures.txt]

Chaque CASE = un rectangle de TEXTURES (assets-src/heros/local-kid/localkid_params.py) : visage, etoile, poche, masque et les rampes de tons.
Deux textures de 512 px (main, mask) ; passes : les sources (_build/tex_*.png) et les textures LIVREES (images des .glb optimises, decodees) avec l'echelle 0,5.
Les criteres C1 a C5 et leurs seuils sont ceux du script vendu (voir son en-tete)."""
import sys, os, io, json, struct
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'vendor'))
sys.path.insert(0, os.path.join(ROOT, 'assets-src', 'heros', 'local-kid'))
import tex_cartoon_audit as A            # noqa: E402  (copie inchangee)
from localkid_params import TEXTURES, TEX_SIZE   # noqa: E402


def glb_images(path):
    """Toutes les images embarquees du .glb (une par texture)."""
    d = open(path, 'rb').read()
    jl, _ = struct.unpack('<II', d[12:20]); js = json.loads(d[20:20 + jl]); off = 20 + jl
    bl, _ = struct.unpack('<II', d[off:off + 8]); b = d[off + 8:off + 8 + bl]
    out = []
    for im in js['images']:
        bv = js['bufferViews'][im['bufferView']]
        out.append(Image.open(io.BytesIO(b[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGBA'))
    return out


def run(im, layout, scale, label):
    arr = np.asarray(im, np.float32) / 255
    res = {}
    for name, (x, y, w, h) in layout.items():
        res[name] = A.audit_cell(arr[y:y + h, x:x + w], scale)
    n = {'PASS': 0, 'FAIL': 0, 'VIDE': 0}
    for v in res.values(): n[v['verdict']] += 1
    lines = [f'[{label}] {im.size[0]}x{im.size[1]} : {n["PASS"]} PASS / {n["FAIL"]} FAIL / {n["VIDE"]} VIDE sur {len(res)} cases']
    for k, v in res.items():
        if v['verdict'] == 'VIDE': lines.append(f'    {k:16s} VIDE'); continue
        lines.append(f'    {k:16s} {v["verdict"]:4s} couleurs {v["colors95"]} grain {v["grain"]:.1f} motif {v["motif"]} encre {v["ink_share"]}%/{v["ink_w"]}px tons {v["tones"]}  {", ".join(v["fails"])}')
    return lines, n


if __name__ == '__main__':
    out = []; fails = 0
    scale = TEX_SIZE / 1024.0          # les seuils de motif du script sont ecrits pour 1024 px : echelle 0,5 pour nos textures de 512 px
    build = os.path.join(ROOT, 'assets-src', 'heros', 'local-kid', '_build')
    src = {t: Image.open(os.path.join(build, f'tex_{t}.png')).convert('RGBA') for t in TEXTURES}
    for t, im in src.items():
        l, n = run(im, TEXTURES[t], scale, f'source {t}'); out += l; fails += n['FAIL']
    for glb in ('local-kid', 'local-kid-up', 'local-kid-girl'):
        p = os.path.join(ROOT, 'public', 'assets', 'characters', glb + '.glb')
        if not os.path.exists(p): continue
        for im in glb_images(p):
            t = next((t for t, s_ in src.items() if s_.size == im.size and np.array_equal(np.asarray(s_), np.asarray(im))), None)
            if t is None: out.append(f'[{glb}.glb] une image ne correspond a aucune source (recompressee ?)'); fails += 1; continue
            l, n = run(im, TEXTURES[t], scale, f'livree {t} dans {glb}.glb'); out += l; fails += n['FAIL']
    txt = chr(10).join(out)
    print(txt)
    if '--out' in sys.argv:
        os.makedirs(os.path.dirname(sys.argv[sys.argv.index('--out') + 1]) or '.', exist_ok=True)
        open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf8').write(txt + chr(10))
    sys.exit(0 if fails == 0 else 1)
