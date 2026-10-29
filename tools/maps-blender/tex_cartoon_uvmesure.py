"""Mesure, pour des maillages de public/assets/arenas/pool.glb, la feuille utilisee, la zone d'UV couverte (en px de la feuille 1024) et la densite de texels (px par metre) sur les faces.
Python systeme (numpy, Pillow). Usage : python tex_cartoon_uvmesure.py 0 4 9 37 38 99 [--glb chemin]
Sert au lot 1 (T3) : trouver quelle case sert quel objet, et si une grande face est etiree sur la case."""
import sys, json, struct, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def load(path):
    d = open(path, 'rb').read(); jl = struct.unpack('<I', d[12:16])[0]; js = json.loads(d[20:20 + jl]); off = 20 + jl; bl = struct.unpack('<I', d[off:off + 4])[0]; return js, d[off + 8:off + 8 + bl]

def acc(js, bn, i):
    a = js['accessors'][i]; v = js['bufferViews'][a['bufferView']]; n = NC[a['type']]; dt = CT[a['componentType']]
    stride = v.get('byteStride') or n * np.dtype(dt).itemsize; base = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    raw = np.frombuffer(bn, np.uint8, count=stride * a['count'], offset=base).reshape(a['count'], stride)[:, :n * np.dtype(dt).itemsize]
    out = np.ascontiguousarray(raw).view(dt).reshape(a['count'], n)
    if a.get('normalized'): out = out / np.iinfo(dt).max
    return out

def mesure(js, bn, mi):
    m = js['meshes'][mi]; res = []
    for p in m['primitives']:
        pos = acc(js, bn, p['attributes']['POSITION']).astype(float); uv = acc(js, bn, p['attributes']['TEXCOORD_0']).astype(float)
        idx = acc(js, bn, p['indices'])[:, 0].astype(int) if 'indices' in p else np.arange(len(pos))
        t = idx.reshape(-1, 3); area3 = np.linalg.norm(np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]]), axis=1) / 2
        e1 = uv[t[:, 1]] - uv[t[:, 0]]; e2 = uv[t[:, 2]] - uv[t[:, 0]]; area2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2 * 1024 * 1024
        ok = area3 > 1e-6; dens = np.sqrt(area2[ok] / area3[ok]) if ok.any() else np.array([0.0])
        w = area3[ok]; big = w >= np.percentile(w, 75) if ok.any() else None
        res.append(dict(mat=js['materials'][p.get('material', 0)]['name'], tris=len(t), uv_px=[round(float(uv[:, 0].min() * 1024), 1), round(float(uv[:, 1].min() * 1024), 1), round(float(uv[:, 0].max() * 1024), 1), round(float(uv[:, 1].max() * 1024), 1)],
                        texels_per_m_med=round(float(np.median(dens)), 1), texels_per_m_big=round(float(np.average(dens[big], weights=w[big])), 1) if ok.any() else 0, uv_out=int(((uv < 0) | (uv > 1)).any(1).sum()), area_m2=round(float(area3.sum()), 2)))
    return res

if __name__ == '__main__':
    a = [x for x in sys.argv[1:]]; glb = os.path.join(REPO, 'public', 'assets', 'arenas', 'pool.glb')
    if '--glb' in a: i = a.index('--glb'); glb = a[i + 1]; del a[i:i + 2]
    js, bn = load(glb)
    for k in a: print(k, js['meshes'][int(k)].get('name'), json.dumps(mesure(js, bn, int(k))))
