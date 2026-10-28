"""A/B du debordement d'atlas (bleeding) : memes cameras, retrait d'atlas de 3,6 px (ancien, 0.014) contre 8 px (nouveau) ; ecrit dans <sortie>/<tag>_<vue>.png.
Lancer : BROSKIS_TILE_MARGIN=0.014 blender -b --factory-startup --python artefacts_ab_bleed.py -- ab D3 pal=B2 sortie=<dossier> tag=ancien
"""
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import artefacts_scene as S
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = next((a.split('=', 1)[1] for a in argv if a.startswith('sortie=')), os.path.join(os.environ.get('TEMP', '/tmp'), 'ab_bleed')); TAG = next((a.split('=', 1)[1] for a in argv if a.startswith('tag=')), 'x')
os.makedirs(OUT, exist_ok=True)
D, ns = S.build(); from pool_lib import G
fy = ns['floor_y']; sc = bpy.context.scene
views = {'sol_loin': ns['make_cam']('c1', G(-11.5, 2.2, 0.0), G(10.0, -1.0, 0.0), 1600, 900, 40),            # le bassin dans sa longueur : carreaux lointains (mipmaps)
         'plage_loin': ns['make_cam']('c2', G(-6.0, 1.7, 6.0), G(8.0, 0.0, 12.0), 1600, 900, 40),              # margelle et plage vues de biais
         'cloture': ns['make_cam']('c3', G(0.0, 2.2, 4.0), G(4.0, 0.8, 11.0), 1600, 900, 40)}
for nm, c in views.items():
    ns['setup_render'](1600, 900); sc.camera = c; sc.render.filepath = os.path.join(OUT, '%s_%s.png' % (TAG, nm)); bpy.ops.render.render(write_still=True)
