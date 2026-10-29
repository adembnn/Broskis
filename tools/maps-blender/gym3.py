"""Gymnase de Millbrook v3 (chapitre 1, ticket #13) : scene Blender deterministe refaite de zero + rendus fixes. Aucune integration au moteur.
Lancer :  blender -b --factory-startup --python gym3_tex.py          (textures, une fois)
          blender -b --factory-startup --python gym3.py -- [passe] [--fast] [--shots=a,b]
Repere du plan (R-I) : X est, y haut, z SUD (nord = z negatif), y = 0 sur le parquet ; Blender = (x, -z, y) (fonction G).
Convention du jeu : objets static_ / phys_ / break_ / move_ ; proprietes mass et collider.
Aucun effet reserve a Blender : materiaux = image (terrain / props / decals) ou couleur unie ; contour = coque inversee ; lumieres ordinaires.
Ne touche aucun fichier de src/ ni de public/.

Le code est reparti en modules (aucun changement de comportement) :
  gym3_common.py   socle : configuration, constantes de la salle, aides de geometrie        gym3_scene.py   lumieres, placement des objets physiques, build_scene
  gym3_salle.py    terrain, scene, toit, ferme, decor                                       gym3_rendu.py   rendus, mesures, main()
  gym3_murs.py     panneaux de mur, plinthes, colonnes, fenetres                            gym3_props_*.py accessoires par famille (voir gym3_props.py)
  gym3_ring.py     le ring
Ce fichier ne garde que la facade : il re-exporte tous les noms pour audit_gym_assets.py, gym3_inventaire.py et gym3_mesures.py.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)      # lance par `blender --python`, le dossier du script n'est pas dans sys.path
from gym3_common import *
import gym3_props
from gym3_props import *
from gym3_murs import *
from gym3_ring import *
from gym3_salle import *
from gym3_scene import *
from gym3_rendu import *

import gym3_casse; gym3_casse.install()      # lot J : morceaux et etat casse des break_*, colliders multi-boites (apres la construction)

if __name__ == '__main__': main()
