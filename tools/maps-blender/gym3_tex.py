"""Facade : textures du gymnase de Millbrook (chapitre 1, #13), style cartoon « B2 ». Aucun changement de comportement.
Lancer : blender -b --factory-startup --python gym3_tex.py      puis (python systeme) python gym3_audit.py
Sort dans tools/maps-blender/gym3-tex/ : terrain.png (1024, 7 cases de 256 px), props.png (1024, 9 cases), decals.png (1024, avec alpha), layout.json.
Le code est reparti en :  gym3_tex_base.py (outils communs)  gym3_tex_terrain.py  gym3_tex_props.py  gym3_tex_decals.py  gym3_tex_main.py (assemblage).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)      # lance par `blender --python`, le dossier du script n'est pas dans sys.path
from gym3_tex_base import *
from gym3_tex_terrain import *
from gym3_tex_props import *
from gym3_tex_decals import *
from gym3_tex_main import main

if __name__ == '__main__': main()
