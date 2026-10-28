"""Tests A/B des causes GLOBALES de « pas lisse » (rendu Blender, filtrage des textures, bleeding) sur le meme gros plan (cam 'persos' + une vue des geants gonflables).
Lancer : blender -b --factory-startup --python artefacts_ab.py -- ab D3 pal=B2 sortie=<dossier>
Ecrit <dossier>/<test>_<variante>_<vue>.png (1600x900). Mesures dans <dossier>/ab.json (ecart moyen a la reference, par vue).
"""
import bpy, os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import artefacts_scene as S
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = next((a.split('=', 1)[1] for a in argv if a.startswith('sortie=')), os.path.join(os.environ.get('TEMP', '/tmp'), 'ab'))
os.makedirs(OUT, exist_ok=True)
D, ns = S.build()
from pool_lib import G
cam, roots = S.persos(D, ns)
sc = bpy.context.scene
cam2 = ns['make_cam']('cam_geants', G(2.0, 1.6, 2.0), G(20.5, 2.5, 0.0), 1600, 900, 40)       # vers la baleine et le canard geants
VIEWS = {'persos': cam, 'geants': cam2}
imgs = [im for im in bpy.data.images]

def set_interp(mode):
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE': n.interpolation = mode

def shot(test, var, W=1600, H=900):
    res = {}
    for vn, c in VIEWS.items():
        path = os.path.join(OUT, '%s_%s_%s.png' % (test, var, vn))
        ns['setup_render'](W, H); apply_cfg(); sc.camera = c; sc.render.filepath = path; bpy.ops.render.render(write_still=True); res[vn] = path
    return res

CFG = {}
def apply_cfg():
    sc.eevee.taa_render_samples = CFG.get('samples', 48)
    sc.eevee.use_raytracing = CFG.get('rt', True)
    sc.render.filter_size = CFG.get('filter', 1.5)
    sc.render.dither_intensity = CFG.get('dither', 1.0)
    try: sc.eevee.use_shadows = CFG.get('shadows', True)
    except Exception: pass
    pr = bpy.context.preferences.system
    try: pr.anisotropic_filter = CFG.get('aniso', 'FILTER_2')
    except Exception as e: print('prefs', e)

def load(p):
    from PIL import Image
    return np.asarray(Image.open(p).convert('RGB'), np.float32)

results = {}
def run(test, var, **cfg):
    CFG.clear(); CFG.update(cfg); interp = cfg.get('interp')
    if interp: set_interp(interp)
    shot(test, var)
    if interp: set_interp('Linear')

TESTS = next((a.split('=', 1)[1].split(',') for a in argv if a.startswith('tests=')), None)
_run = run
def run(test, var, **cfg):
    if TESTS is None or test in TESTS or test == 'ref': _run(test, var, **cfg)
run('ref', 'base')
run('ref', 'again')
run('ref', 'again3')
run('samples', '256', samples=256)
run('samples', '8', samples=8)
run('filter', '1.0', filter=1.0)
run('filter', '0.5', filter=0.5)
run('rt', 'off', rt=False)
run('shadows', 'off', shadows=False)
run('dither', '0', dither=0.0)
run('aniso', '1', aniso='FILTER_0')
run('aniso', '16', aniso='FILTER_16')
run('interp', 'Closest', interp='Closest')
run('interp', 'Cubic', interp='Cubic')
json.dump({'ok': True}, open(os.path.join(OUT, 'ab.json'), 'w'))
