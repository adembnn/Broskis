"""Audit « tout est cartoon » de la texture de The Local Kid (fiche #36), avec le script d'audit d'Adem SANS TOUCHER AUX SEUILS :
tools/heros/vendor/tex_cartoon_audit.py est la copie octet pour octet de tools/maps-blender/tex_cartoon_audit.py (branches proto/ar-*).
Python systeme (numpy, scipy, Pillow). Usage : python -W ignore tools/heros/audit-textures.py [--out reports/heros/audit-textures.txt]

Chaque CASE = un rectangle de assets-src/heros/local-kid/localkid_params.py (LAYOUT) : visage, masque, etoile, et les 10 rampes de tons.
Deux passes : la source (1024 px, _build/localkid_atlas.png) et la texture LIVREE (celle du .glb optimise, 512 px, decodee) avec l'echelle 0,5.
Les criteres C1 a C5 et leurs seuils sont ceux du script vendu (voir son en-tete)."""
import sys, os, io, json, struct
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'vendor'))
sys.path.insert(0, os.path.join(ROOT, 'assets-src', 'heros', 'local-kid'))
import tex_cartoon_audit as A            # noqa: E402  (copie inchangee)
from localkid_params import LAYOUT       # noqa: E402


def glb_image(path):
    d = open(path, 'rb').read()
    jl, _ = struct.unpack('<II', d[12:20]); js = json.loads(d[20:20 + jl]); off = 20 + jl
    bl, _ = struct.unpack('<II', d[off:off + 8]); b = d[off + 8:off + 8 + bl]
    bv = js['bufferViews'][js['images'][0]['bufferView']]
    return Image.open(io.BytesIO(b[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGBA')


def run(im, scale, label):
    arr = np.asarray(im, np.float32) / 255
    res = {}
    for name, (x, y, w, h) in LAYOUT.items():
        x, y, w, h = [round(v * scale) for v in (x, y, w, h)]
        res[name] = A.audit_cell(arr[y:y + h, x:x + w], scale)
    n = {'PASS': 0, 'FAIL': 0, 'VIDE': 0}
    for v in res.values(): n[v['verdict']] += 1
    lines = [f'[{label}] {im.size[0]}x{im.size[1]} : {n["PASS"]} PASS / {n["FAIL"]} FAIL / {n["VIDE"]} VIDE sur {len(res)} cases']
    for k, v in res.items():
        if v['verdict'] == 'VIDE': lines.append(f'    {k:16s} VIDE'); continue
        lines.append(f'    {k:16s} {v["verdict"]:4s} couleurs {v["colors95"]} grain {v["grain"]:.1f} motif {v["motif"]} encre {v["ink_share"]}%/{v["ink_w"]}px tons {v["tones"]}  {", ".join(v["fails"])}')
    return lines, n


if __name__ == '__main__':
    out = []
    src = os.path.join(ROOT, 'assets-src', 'heros', 'local-kid', '_build', 'localkid_atlas.png')
    l, n1 = run(Image.open(src).convert('RGBA'), 1.0, 'source'); out += l
    for glb in ('local-kid', 'local-kid-up'):
        p = os.path.join(ROOT, 'public', 'assets', 'characters', glb + '.glb')
        if os.path.exists(p):
            im = glb_image(p)
            l, n2 = run(im, im.size[0] / 1024.0, f'livree dans {glb}.glb'); out += l
    txt = '\n'.join(out)
    print(txt)
    if '--out' in sys.argv:
        os.makedirs(os.path.dirname(sys.argv[sys.argv.index('--out') + 1]) or '.', exist_ok=True)
        open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf8').write(txt + '\n')
    sys.exit(0 if n1['FAIL'] == 0 else 1)
