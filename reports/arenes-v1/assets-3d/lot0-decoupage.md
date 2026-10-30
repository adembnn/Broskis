# Lot 0 : découpage de `gym3*.py` et contrôles de départ

Branche `assets/gym-lot0` (partie de `audit/gymnase-assets`). Aucun changement visuel : la preuve est dans la section « Preuve » (sorties réelles).

## Qui possède quoi (`tools/maps-blender/`)

| Module | Contenu | Lot |
|---|---|---|
| `gym3_common.py` | configuration de `pool_lib`, réglages de ligne de commande, cotes de la salle (`HX HZ HH RING_Y STAGE_Y`), aides `tq vq vrun floor_line`, rustines de l'accumulateur | commun (ne pas toucher sans prévenir) |
| `gym3_salle.py` | terrain et décalques au sol, scène, toiture, ferme (`build_rig`), décor des murs, Nigel posé | D |
| `gym3_murs.py` | panneaux de mur, colonnes, plinthes, fenêtres, portes de secours | E |
| `gym3_ring.py` | structure, poteaux, cordes | C |
| `gym3_scene.py` | lumières, `build_props` (placement des objets physiques), `build_scene`, `clip_alpha` | J, K |
| `gym3_rendu.py` | rendus, mesures, `main()` | commun |
| `gym3_props_base.py` | primitives communes (`_uv_flat`, contour d'encre cuit `bake_ink`, `yaw_to`, `steps_`), fanions et guirlandes | commun |
| `gym3_props_chaises.py` | chaise, rangée, chariot à chaises | G |
| `gym3_props_mobilier.py` | table des juges, trophée, chariot de ballons, distributeur, caisses, panneau « wet floor », boîtier de gradins, sono, stand de merch, cabine de Nigel | H |
| `gym3_props_mobiles.py` | échelle, cireuse, paniers, bascule, tremplin | I |
| `gym3_props_ring.py` | gradins (`build_bleachers`) | B |
| `gym3_props_fans.py` | `build_fans`, `nigel` | B |
| `gym3_tex_base.py` / `_terrain.py` / `_props.py` / `_decals.py` / `_main.py` | outils communs, feuille terrain (+ rectangles opaques : rideaux, fenêtre, hazard, raquette, cartes, lignes), feuille props, feuille décalques, assemblage et `layout.json` | F |
| `gym3.py`, `gym3_props.py`, `gym3_tex.py` | façades minces (re-exportent tout ; `gym3.py` et `gym3_tex.py` posent `sys.path` car `blender --python` n'y met pas le dossier du script) | |
| `gym3_checks.py` | nouveaux contrôles (voir en-tête du script pour les définitions et seuils) | tous |

Écarts de découpe, tous sans effet : la première affectation morte de `TRUSS_X` et la seconde définition de `steps_` (identique à celle des accessoires) ne sont pas recopiées ; `gym3_props_base.py` importe `gym3_common` en premier pour que la configuration de `pool_lib` précède toujours son `from pool_lib import *`.

Trouvaille de découpe : `gym3_tex.py` appelait `main()` à l'import ; la façade le fait maintenant sous `if __name__ == '__main__'`.

## Preuve

1. `blender -b --factory-startup --python tools/maps-blender/gym3.py -- 1 --fast` : code de sortie 0, aucune trace d'erreur, `triangles ... : 73390`, `objets de scene : 61`. Les 35 premières lignes de `mesures.txt` sont identiques à celles du code d'avant.
2. Comparaison objet par objet, ancien code (extrait de `HEAD` dans un dossier temporaire) contre nouveau, après `gym3.py -- 1 --fast` : 61 objets contre 61, 0 différence sur triangles, sommets, géométrie (empreinte triée des faces : coordonnées, UV, matériau), matériaux, propriétés `mass`/`collider` et parent ; 73 390 triangles des deux côtés. (L'ordre des faces de Blender varie d'un lancement à l'autre : l'empreinte est donc indépendante de l'ordre.)
3. `gym3_checks.py` relit `objets.json` : `CHECKS objets.json : 64 groupes compares, 0 difference(s) []` (60 groupes de scène + les 4 personnages).
4. `python tools/maps-blender/gym3_audit.py` : `54 PASS / 0 FAIL sur 54 cases`.
5. `gym3_tex.py` relancé (ancien et nouveau) : `terrain.png`, `props.png`, `decals.png` identiques octet pour octet entre les deux ; `layout.json` identique au contenu près (fins de ligne seulement).
6. `audit_gym_assets.py -- game g8_coin_ring` (passe par la façade `from gym3 import *`) : `jeu fini`, et les deux PNG produits sont identiques à ceux déjà versionnés.
7. Contrôle statique des noms : 0 nom global indéfini dans les 14 modules `gym3_*` et les 5 modules `gym3_tex_*`.

Non lancés : `audit_gym_assets.py -- inv` et `-- close`, `gym3_inventaire.py` (rendus longs) ; ils n'utilisent que des noms publics de `gym3`, déjà couverts par les points 6 et 7. `gym3.py` sans `--fast` (gros plans et vue de dessus) non plus : mêmes fonctions de rendu, noms vérifiés au point 7.

## Valeurs de départ (`reports/arenes-v1/assets-3d/gymnase/checks-depart.json` et `.md`, 117 objets dont les personnages en pièces)

Totaux : 73 390 triangles de scène (hors personnages) ; 4 792 paires coplanaires à moins de 12 mm dans les objets et 351 entre objets ; 266 pièces flottantes ; 0 pointe de coque ; 5 249 plis de coque (diagnostic) ; 17 725 facettes à plus de 60 degrés. Rejeu : résultats identiques entre deux lancements.

Plus gros compteurs : coplanaires `static_ring_ropes` 918, `static_roof` 544, `static_ring_structure` 530, `move_bleachers` 452, `static_ring_rig` 348, `phys_chaircart` 238 ; flottantes `static_wall_dressing` 62, `static_fans_cardboard` 45, `static_ring_ropes` 36, `static_set_dressing` 35, `break_nigel_booth` 20, `phys_ballcart` 15 ; facettes `static_set_dressing` 2 290, `static_roof` 2 190, `static_wall_dressing` 1 756.

## À savoir avant d'écrire les critères des lots

- **Pointes de coque : 0 partout par construction.** La coque est un décalage exact (Solidify, ou `weld_hull` pour les personnages) : chaque sommet est à exactement l'épaisseur de sa source (mesuré : 0,035 ou 0,02 m ; 0,06 pour les personnages). Le critère littéral « sommet à plus de 2 fois l'épaisseur » ne peut donc pas échouer ; le critère du lot A « 0 pointe de coque sur les 4 persos » serait gagné d'avance. J'ai ajouté `coque_plis` (sommets de coque à moins de 0,5 fois l'épaisseur de la surface : la coque est entrée dans un pli ou un voisin), non nul sur les personnages (de 0 sur les capes à 154 sur la capuche du Rogue), qui mesure ce que l'audit voit en D04. Recommandation : le lot A prend `coque_plis` comme critère, avec une cible chiffrée à décider.
- **Pièces flottantes, définition littérale** : une pièce entièrement enfermée dans une autre compte comme flottante. C'est le cas des 36 bandes marine des cordes : la corde (rayon 0,066 multiplié par 1,5 par la rustine `_tube`, soit 0,099) est plus large que la bande (0,095) qui disparaît donc dedans. Les décalques sont exclus (comptés à part dans `decalques`) car ils sont posés à 12 mm par construction.
- **Z-fighting** : seuil < 11,9 mm de profondeur sur la zone commune (un décalque posé à exactement 12 mm ne compte pas) ; les faces de coque sont comptées, avec la colonne « dont coque » ; les personnages ne sont pas analysés. La plupart des paires viennent des coques qui se recouvrent entre boîtes jointives ou posées au sol (colonnes, plinthes, bases).
- **Facettes** : compte les arêtes entre faces lissées (non marquées vives) à plus de 60 degrés. Les boîtes de l'accumulateur partagent leurs 8 sommets et sont lissées : chaque arête à 90 degrés compte, d'où les gros totaux. Une valeur élevée ne désigne donc pas à elle seule un défaut visible.
- `gym3_checks.py -- --out=checks --vs=checks-depart` rejoue les contrôles et affiche les objets dont un compteur change ; ne jamais écrire sous le nom `checks-depart`.
