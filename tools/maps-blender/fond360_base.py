"""Fond 360 (fiche #13) : base commune. Construit la piscine D3 (palette B2) avec les memes fonctions que pool_density.py
(lues en memoire, aucun fichier existant n'est modifie) et expose de quoi classer, masquer et mesurer le decor lointain.
Importe par fond360.py (rendus), fond360_bake.py (panorama cuit)."""
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
if HERE not in sys.path: sys.path.insert(0, HERE)
OUT = os.path.join(REPO, 'reports', 'arenes-v1', 'fond360')

def load_pd():
    """pool_density.py sans son main() final ; palette B2, niveau D3, economies actives (comme `render D3 pal=B2`)."""
    sys.argv = ['blender', '--', 'render', 'D3', 'pal=B2']
    path = os.path.join(HERE, 'pool_density.py'); src = open(path, encoding='utf8').read().rsplit('\nmain()', 1)[0]
    ns = {'__file__': path, '__name__': 'pool_density_exec'}; exec(compile(src, 'pool_density.py', 'exec'), ns); return ns

def build_scene(PD):
    """Reproduit main() de pool_density.py pour D3 / eco=1."""
    ns = PD['load_pool'](); PD['NS'] = ns; PD['prepare'](ns, 1)
    PD['place_houses'](); PD['layers']('D3'); PD['extra_lights']('D3')
    PD['strip_thin_outlines']()
    PD['REDUCE'].update(PD['reduce_calls']())
    return ns
