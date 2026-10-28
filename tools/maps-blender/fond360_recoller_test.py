"""Test de fond360_recoller.py sur des images fabriquees, sans reseau.  python fond360_recoller_test.py"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fond360_recoller as R
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
T = np.asarray(Image.open(os.path.join(REPO, 'reports', 'arenes-v1', 'fond360', 'pano', 'P_bake.webp')).convert('RGB'))     # tour complet qui boucle (le « vrai » decor)
h, w = T.shape[:2]; s = w // 2; rng = np.random.default_rng(3)
# original defectueux : les 150 premieres colonnes viennent d'un autre endroit (raccord casse), le reste est le vrai decor
O = T.copy(); O[:, :150] = T[:, 1500:1650]
# reponse de l'API : TOUTE l'image decalee est repeinte -> vrai decor decale + derive de lumiere + bruit sur toute l'image
resp = np.clip(np.roll(T, -s, axis=1).astype(np.float32) + 5 + rng.normal(0, 4, T.shape), 0, 255).astype(np.uint8)
out, info = R.recoller(O, resp, 0.24, 0.04)
print(info)
assert info['raccord_avant'] > 3.0, 'le raccord de depart doit etre casse'
assert info['raccord_apres'] <= 1.5, 'raccord non ferme : %s' % info['raccord_apres']
assert info['colonnes_hors_bande_identiques'], "l'original doit rester identique hors de la bande"
cols = np.arange(0, 150)
err_avant = np.abs(O[:, cols].astype(int) - T[:, cols].astype(int)).mean(); err_apres = np.abs(out[:, cols].astype(int) - T[:, cols].astype(int)).mean()
print('zone cassee contre le vrai decor : erreur moyenne avant %.1f, apres %.1f' % (err_avant, err_apres))
assert err_apres < 8 and err_apres < err_avant / 4
try:
    R.recoller(O, resp[:, :-8])
    raise SystemExit('ECHEC : tailles differentes acceptees')
except ValueError as e:
    print('taille differente refusee :', str(e)[:90])
o2, i2 = R.recoller(O, resp[:, :-8], redimensionner=True)
assert o2.shape == O.shape and 'avertissement' in i2
print('avec --redimensionner :', i2['avertissement'])
print('bande centrale : x0, largeur =', R.geometrie_bande(w, 0.24), 'sur', w, 'px')
print('TOUS LES TESTS OK')
