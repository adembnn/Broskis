# Lot J : casse et physique du gymnase

Branche `assets/gym-lot-j` (depuis `assets/gym-integration` 66b4bb7). Code : **`tools/maps-blender/gym3_casse.py`** (nouveau) + une ligne d'accroche en fin de `gym3.py` (`import gym3_casse; gym3_casse.install()`). Aucun fichier de construction des autres lots n'est modifie. Rendus Blender EEVEE ; **rien n'est teste dans le moteur**.

## Ce que fait le lot

- **Morceaux** : chaque `break_<nom>` devient un EMPTY racine (meme transformation, `mass` total, `collider = box`) avec des enfants maillages `break_<nom>_p1..pN` (3 a 6 morceaux, 38 en tout), chacun avec `mass` (part du volume des composantes) et `collider = box`. Les morceaux sont des **grappes de composantes** de l'ancien maillage, classees par position puis regroupees par contact (un morceau ne contient aucune composante isolee des autres) : aucune coupe, aucune face ajoutee ou retiree. La coque d'encre de chaque composante suit son morceau (l'ordre des sommets sources puis coque est conserve, gym3_checks la reconnait).
- **Etat casse** : chaque morceau porte `casse_loc` et `casse_rot` (euler XYZ, radians, repere de la racine) : pose de repos calculee par script (morceau haut couche sur une face, morceau bas laisse a l'endroit avec ses accessoires, z mini = 0, au moins 12 mm de jeu avec tous les autres morceaux, coques comprises, aucun recouvrement). Le tapis des juges (`tapis = 1`) reste en place et est ignore pour les jeux. C'est une pose finale statique ; le moteur peut s'en servir ou laisser la physique faire.
- **Halo** : `break_gradins_box` porte `cache_si_casse = "gradins_box_halo"`, le halo `visible_si_casse = 0` (enfant de la racine, cache dans le rendu casse).
- **Colliders** : `move_bleachers` : `collider = "boxes"`, 5 boites (une par rang, 0,45 m de marche) en enfants `colbox_bleachers_N` + JSON `collider_boxes`. `static_stage` : `collider = "boxes"`, masse 0, 7 boites (estrade, 2 x 2 marches, 2 colonnes). Un `colbox_*` est un empty cube : position = centre, echelle = demi-taille, repere de l'objet parent (Blender, z haut).

## Table nom -> morceaux -> masse -> collider

| objet | morceau | contenu | masse (kg) | collider | pose cassee (x, y, z en m ; rotation x, y, z en degres, repere de la racine) |
|---|---|---|---|---|---|
| `break_chairrow0` (racine) | - | 4 morceaux | 16 | box | - |
| | `break_chairrow0_p1` | 0 | 3.96 | box | (0.16, -1.07, 0.24 ; 90, -0, 19) |
| | `break_chairrow0_p2` | 1 | 4.06 | box | (-0.03, -0.27, 0.27 ; -48, -90, 0) |
| | `break_chairrow0_p3` | 2 | 4.01 | box | (-0.03, 0.52, 0.27 ; 28, 90, 0) |
| | `break_chairrow0_p4` | 3 | 3.96 | box | (-0.23, 1.11, 0.24 ; 90, -0, -5) |
| `break_chairrow1` (racine) | - | 4 morceaux | 16 | box | - |
| | `break_chairrow1_p1` | 0 | 3.96 | box | (-0.03, -0.81, 0.27 ; 29, 90, 0) |
| | `break_chairrow1_p2` | 1 | 4.06 | box | (-0.03, -0.27, 0.34 ; 90, -0, -46) |
| | `break_chairrow1_p3` | 2 | 4.01 | box | (-0.03, 0.40, 0.29 ; 90, -0, -26) |
| | `break_chairrow1_p4` | 3 | 3.96 | box | (-0.23, 1.11, 0.27 ; -29, 90, 0) |
| `break_chairrow2` (racine) | - | 4 morceaux | 16 | box | - |
| | `break_chairrow2_p1` | 0 | 3.96 | box | (-0.03, -0.97, 0.24 ; -90, -0, -48) |
| | `break_chairrow2_p2` | 1 | 4.06 | box | (-0.03, -0.27, 0.27 ; 31, -90, 0) |
| | `break_chairrow2_p3` | 2 | 4.01 | box | (-0.03, 0.60, 0.29 ; 90, -0, 35) |
| | `break_chairrow2_p4` | 3 | 3.96 | box | (-0.03, 1.25, 0.24 ; 90, -0, -30) |
| `break_crates` (racine) | - | 3 morceaux | 60 | box | - |
| | `break_crates_p1` | bottom | 17.1 | box | (0.00, 0.00, 0.28 ; 0, -0, 29) |
| | `break_crates_p2` | side | 18.91 | box | (0.52, -0.62, 0.35 ; -90, -0, -45) |
| | `break_crates_p3` | top | 23.99 | box | (0.12, 0.80, 0.34 ; 90, -0, -8) |
| `break_gradins_box` (racine) | - | 4 morceaux | 30 | box | - |
| | `break_gradins_box_p1` | post | 6.49 | box | (0.23, -0.37, 0.09 ; -37, 90, 0) |
| | `break_gradins_box_p2` | head | 11.79 | box | (-0.38, -0.08, 0.20 ; -16, -90, 0) |
| | `break_gradins_box_p3` | beacon | 4.58 | box | (0.20, 0.04, 0.13 ; -20, -90, 0) |
| | `break_gradins_box_p4` | base | 7.14 | box | (-0.26, 0.11, 0.38 ; 90, -0, 10) |
| `break_judges_table` (racine) | - | 6 morceaux | 90 | box | - |
| | `break_judges_table_p1` | body | 64.6 | box | (0.67, -1.72, 0.33 ; 0, -0, -11) |
| | `break_judges_table_p2` | top | 7.52 | box | (0.00, 0.00, 0.21 ; 0, -0, -62) |
| | `break_judges_table_p3` | chair0 | 0.94 | box | (-0.81, -1.20, 0.24 ; 90, -0, 159) |
| | `break_judges_table_p4` | chair1 | 0.94 | box | (-1.08, 0.53, 0.24 ; 90, -0, -159) |
| | `break_judges_table_p5` | chair2 | 0.94 | box | (-0.40, 0.90, 0.24 ; 90, -0, 164) |
| | `break_judges_table_p6` | rug | 15.04 | box | (-0.36, 0.00, 0.05 ; 0, -0, 0) |
| `break_merch` (racine) | - | 4 morceaux | 70 | box | - |
| | `break_merch_p1` | table | 59.47 | box | (0.34, 0.00, 0.44 ; -17, -90, 0) |
| | `break_merch_p2` | rail | 4.08 | box | (-0.34, 0.00, 0.06 ; 21, 90, 0) |
| | `break_merch_p3` | postL | 3.23 | box | (-0.84, -1.12, 0.09 ; 90, -0, 12) |
| | `break_merch_p4` | postR | 3.23 | box | (-0.88, 1.13, 0.09 ; 90, -0, 20) |
| `break_nigel_booth` (racine) | - | 5 morceaux | 120 | box | - |
| | `break_nigel_booth_p1` | counter | 87.56 | box | (0.03, 0.00, 0.42 ; -152, 90, 0) |
| | `break_nigel_booth_p2` | frame | 8.11 | box | (-1.37, 0.65, 0.43 ; -118, 90, 0) |
| | `break_nigel_booth_p3` | roof | 4.05 | box | (1.76, 0.36, 0.04 ; 0, -0, -168) |
| | `break_nigel_booth_p4` | sign | 1.04 | box | (1.01, 0.30, 0.10 ; 158, 90, 0) |
| | `break_nigel_booth_p5` | base | 19.24 | box | (-0.60, -1.31, 0.35 ; 90, -0, 106) |
| `break_soda` (racine) | - | 4 morceaux | 130 | box | - |
| | `break_soda_p1` | body | 116.91 | box | (0.01, 0.00, 0.50 ; 90, -0, 9) |
| | `break_soda_p2` | front | 6.49 | box | (1.42, 0.39, 0.07 ; 35, 90, 0) |
| | `break_soda_p3` | cap | 6.07 | box | (-1.14, -0.19, 0.06 ; 0, -0, -50) |
| | `break_soda_p4` | cans | 0.53 | box | (0.57, 0.17, 0.11 ; 0, -0, -26) |
| `move_bleachers` | 5 colbox | boxes | 9000 | boxes | - |
| `static_stage` | 7 colbox | boxes | 0 | boxes | - |

## Preuves (sorties reelles)

- `python gym3_casse.py` mode verifier : 165 PASS / 0 FAIL (`lot-j/verifier.txt` : nombre de morceaux, noms, mass/collider, coque par morceau, z mini de chaque morceau casse a +-1 mm, jeu minimal entre morceaux >= 12 mm, halo, colliders multi-boites). Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_casse.py -- verifier rendre`.
- `gym3_audit.py` : `63 PASS / 0 FAIL sur 63 cases` (seuils inchanges, `lot-j/audit.txt`).
- `gym3_checks.py -- --out=checks-lot-j --no-persos` contre la meme scene sans le lot (`GYM_NOCASSE=1`, `checks-base-j`) : triangles 80 764 -> 80 764 ; pieces flottantes 56 -> 56 (dont 9 sur les rangees de chaises : 3 clips de liaison par rangee, deja flottants avant ; aucun nouveau) ; coque_pointes 0 -> 0 ; facettes_60 16 180 -> 16 180 ; paires coplanaires 2 670 + 30 inter-objets -> 2 647 + 53 (les paires entre composantes de deux morceaux voisins passent de « dans l'objet » a « inter-objets », total 2 700 -> 2 700). Fichiers `gymnase/checks-lot-j.json|md`, `checks-base-j.json|md`.
- `gym3.py -- 1 --shots=combat1_ring,...` (mesures, `lot-j/mesures-gym3.txt`) : **triangles 80 764 (budget 80 000), solde du lot J : 0** (objectif <= +400 ; je n'ai pas compense par des retraits car il n'y a rien a compenser). Appels de dessin, modele jeu : 41 (budget 60). **Objets de scene : 93 (budget 62), contre 64 avant** : chaque morceau est un objet ; la scene d'integration depassait deja le budget d'objets, a trancher au lot K (un seul maillage fusionne par racine a l'export garde les appels de dessin identiques).
- `gym3_mesures.py` (`lot-j/mesures-gym3-et-rendus.txt`) : contraste heros / sol >= 3:1 dans les 4 vues pour les 4 rendus de combat (minimum 3,52:1 en deuteranopie sur combat1_ring), saturation moyenne 34 a 47 %.
- Rendus : `lotJ-avant-apres.jpg` (planche, 9 objets, avant = intact / apres = casse) et `lot-j/img/<objet>_<intact|casse>.jpg` (768 x 768, ouverts a 100 %).

## Defauts restants (rendus ouverts a 100 %)

1. **Pas de fracture** : les morceaux sont des sous-ensembles entiers (chaise, plateau, poteau, toit), pas des planches eclatees ; aucune face de coupe, aucun bord irregulier. L'etat casse se lit comme « demonte et renverse ». Coller des cassures demanderait des triangles et des coupes avec coque refaite.
2. **Tapis des juges** : les plateaux et chaises couches se posent sur le tapis (exempt) et le traversent de 1 a 4 cm (coque comprise) ; invisible a la distance de jeu, visible en gros plan.
3. **Cable du boitier de gradins** : un tube rigide qui s'appuie sur la multiprise et touche le sol par une extremite seulement (z mini = 0 mais appui d'un seul bout).
4. **Poses statiques non simulees** : aucun test Rapier ; une chute reelle donnera d'autres poses. Les colliders `box` par morceau sont la boite englobante (plus large que la forme pour les chaises couchees).
5. **Moteur** : `addTaggedPropColliders` (engine.ts) prend la racine tagguee et sa boite globale, ignore les morceaux et ne connait ni `boxes` ni `colbox_*` ni `cache_si_casse` : il reste a ecrire (lot K). `gym3_inventaire.py` ne rend que les maillages sans parent : les `break_*` n'y apparaissent plus (a regrouper par racine). `gym3_checks.py --vs=` plante quand un objet n'existe pas dans la base (`o.get` sur None) : non corrige (fichier d'un autre lot), j'ai compare les deux JSON a la main.
6. **Defauts d'autres lots, inchanges** : caisses qui se penetrent et filet d'encre sur les aretes (D31), 3 clips de liaison flottants par rangee de chaises, toile du stand de Nigel (D28).
