"""Construit la scene D3 de la piscine (palette B2, memes reglages que pool_density_run4.sh) EN MEMOIRE, sans rendre, et rend le dictionnaire de pool_density.
Sert aux outils d'inventaire et de controle des artefacts (artefacts_inventaire.py, artefacts_controle.py).
Usage : dans un script lance par blender -b --factory-startup --python mon_script.py -- inv D3 pal=B2   (le premier mot ne doit pas etre un mode de pool_density)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)

def build():
    path = os.path.join(HERE, 'pool_density.py'); src = open(path, encoding='utf8').read().rsplit('\nmain()', 1)[0]
    D = {'__file__': path, '__name__': 'pool_density_exec'}; exec(compile(src, 'pool_density.py', 'exec'), D)
    ns = D['load_pool'](); D['NS'] = ns; D['prepare'](ns, D['ECO'])
    if D['NEW']: D['place_houses']()
    D['layers'](D['TAG']); D['extra_lights'](D['TAG'])
    if D['ECO']: D['strip_thin_outlines']()
    if D['NEW'] and D['ECO']: D['REDUCE'].update(D['reduce_calls']())
    return D, ns
