# Lot G : chaises, rangees de chaises, chariot de chaises, chariot de balles

Branche `assets/gym-lot-g` (partie de `assets/gym-lot0`). Fichier modifie : `tools/maps-blender/gym3_props_chaises.py` seulement. Defauts traites : D22, D23, D24 de `audit-gymnase.md`.

## Defauts restants (a lire en premier)

Tous vus a 100 % sur `lot-g/c19_rangees_chaises-avant-apres.png`, `lot-g/c16_chariots-avant-apres.png` et les inventaires 00-02, 16-23.

1. **Coque d'encre sous les pieds des chaises** : l'encre depasse de 2 cm sous chaque pied (decalage de la coque) et laisse, de pres, de petites marches sombres le long des pieds et sous l'assise (c19, pieds du premier plan). C'est la regle du contour cuit (Solidify 0,035 m), pas une geometrie fausse ; seul le lot qui change `bake_ink` (gym3_props_base.py) peut l'enlever.
2. **Balles du chariot** : pour tenir le budget de triangles, seule la balle du haut a 14 x 9 segments. Les trois balles de la rangee de devant sont a 10 x 6 et celles du fond a 8 x 5 : leur silhouette est un peu polygonale de tres pres (c16). Ombrage lisse, pas de bande « lunettes ». Il y a 7 balles, pas 14.
3. **Petits traits d'encre** autour du point de contact des balles et du plateau (c16, balle du bas a gauche) : la coque de la sphere traverse le plateau de quelques millimetres.
4. **Chaises sans barreau avant ni arriere** (retires pour le budget) : il ne reste que les deux barreaux lateraux. Plus propre, un peu moins « chaise d'ecole ».
5. **Usure peu visible** : le coin d'assise coupe se lit bien (chair1, chair5 et rangees), le coin de dossier coupe beaucoup moins (c19, deuxieme rang).
6. **Pile de chaises pliees** : lit comme une pile de chaises (assises de couleurs, pieds replies qui depassent a l'avant), mais de 8 chaises seulement et sans dossiers visibles (replies sous l'assise).
7. **Effet de bord sur le lot H** : `break_judges_table` utilise `chair_geom` : ses 3 chaises changent (1 428 -> 1 352 triangles, facettes 608 -> 253). A relire par le lot H.

## Ce qui est regle

- D22 : plus de facette diagonale sombre, plus de coutures sur l'assise, croisillons propres, aucun morceau sous l'assise. La cause reelle n'etait pas un quad non plan (mesure : 0 avant comme apres) mais deux choses : des boites lissees (normales de coin penchees vers les faces voisines) et des coques de pieces minces qui ressortaient des pieds. Corrections : aretes de plus de 40 degres marquees vives avant la cuisson du contour ; pieds de 6 cm, barreaux et panneau de 1,8 cm (regle `demi-epaisseur(piece) + 0,0202 <= demi-epaisseur(hote)`, en tete du script) ; chaque piece s'arrete au coeur de celle qu'elle rejoint.
- **6 variantes de chaise** (`CHAIR_SPECS`) : couleur d'assise (bleu, vert, jaune, marine), hauteur de dossier (0,15 a 0,26), inclinaison (0,08 a 0,16), usure en forme simple (coin d'assise coupe, coin de dossier coupe, bande de scotch). Les 3 rangees tirent 4 variantes chacune, sans doublon, avec decalage et lacet differents : rangees non identiques.
- D23 : de vraies chaises pliees empilees (8) sur un plateau jaune a 4 roues, pieds replies visibles.
- D24 : balles en spheres lissees, plus de bande sur la balle du haut, cage en tubes carres avec contour fin (0,02), `mass` et `collider` conserves partout.

## Preuve (sorties reelles)

`controle_lot_g.py` (dans `lot-g/`, lecture seule, rejouable) :

```
avant : chaises_seules_distinctes 1, rangees_distinctes 1, couleurs_assise 1, quads_non_plans 0, facettes_diagonales chaises 2642, chariot de balles 718
apres : chaises_seules_distinctes 6, rangees_distinctes 3, couleurs_assise 5, quads_non_plans 0, facettes_diagonales chaises 0, chariot de balles 0
```

`gym3_checks.py -- --out=checks-lot-g --vs=checks-depart` (fichiers `gymnase/checks-lot-g.json` et `.md`) :

| objet | triangles lot 0 -> lot G | coplanaires | flottantes | facettes > 60 deg |
|---|---|---|---|---|
| break_chairrow0 | 1 064 -> 992 | 16 -> 0 | 3 -> 0 | 516 -> 0 |
| break_chairrow1 | 1 064 -> 984 | 16 -> 0 | 3 -> 0 | 516 -> 0 |
| break_chairrow2 | 1 064 -> 984 | 16 -> 0 | 3 -> 0 | 516 -> 0 |
| phys_chair0 a 5 | 248 x 6 = 1 488 -> 224, 232, 248, 232, 256, 256 = 1 448 | 4 -> 0 | 0 | 120 -> 0 |
| phys_chaircart | 968 -> 960 | 238 -> 0 | 4 -> 0 | 433 -> 0 |
| phys_ballcart | 1 864 -> 2 184 | 8 -> 0 | 15 -> 0 | 349 -> 0 |
| break_judges_table (effet de bord) | 1 428 -> 1 352 | 78 -> 60 | | 608 -> 253 |

**Solde de triangles : -36** (objets touches : 8 940 -> 8 904 ; scene entiere hors personnages : 73 390 -> 73 354, memes valeurs dans `checks-depart.json` et `checks-lot-g.json`). Le chariot de balles prend +320, compense par les chaises et les rangees (-216 au total sans la table des juges), la table des juges (-76) et le chariot a chaises (-8).

- `python tools/maps-blender/gym3_audit.py` : `54 PASS / 0 FAIL sur 54 cases`.
- Coplanaires (script de debogage, memes seuils que `gym3_checks.py`) : 0 sur une chaise seule, une rangee, le chariot a chaises et le chariot de balles.
- Pour les coplanaires : les pieces sont dimensionnees pour que deux plans de coque restent a 12 mm au moins l'un de l'autre ; dans la pile de chaises, decalage en zigzag (4 cm en x, 2 cm en y) et epaisseurs choisies par recherche (barre 5,25 cm, assise 2,5 cm, recouvrement 9,5 mm).
- Rendus : `lot-g/planche-avant-apres.png` (6 objets, avant en haut, apres en bas), `lot-g/c16_chariots-avant-apres.png`, `lot-g/c19_rangees_chaises-avant-apres.png` (1600 x 900 chacun). Inventaires 00-02 et 16-23 rendus a 768 x 768 (deux angles) et regardes a 100 %, defauts ci-dessus.

## Pour la fusion

- `ball_cart` existe encore dans `gym3_props_mobilier.py` (lot H) et `from gym3_props_mobilier import *` passe apres celui des chaises : `gym3_props_chaises.py` se branche donc sur ce module (dernier bloc du fichier, marque « A SUPPRIMER »). Quand le lot H aura retire son `ball_cart`, supprimer ce bloc.
- Nouveaux noms publics : `CHAIR_SPECS`, `ball_cart`. Signatures conservees : `chair_geom(A, o, yaw, back_lean, spec=None)`, `chair_single`, `chair_row`, `chair_cart`. `chair_single(name)` lit le numero du nom pour choisir la variante.
- Dimensions : chaises 0,46 x 0,48 (avant 0,43 x 0,42), rangee au pas de 0,56 (avant 0,54), chariot a chaises plus bas (pile de 8, poignee a 1,09 m), chariot de balles d environ 1,06 x 0,66 m au plateau et 1,2 m de haut poignee comprise (avant 1,16 x 0,6 x 1,55) : les colliders `box` suivent.
- Rejouer : `blender -b --factory-startup --python reports/arenes-v1/assets-3d/lot-g/controle_lot_g.py -- TAG`.
