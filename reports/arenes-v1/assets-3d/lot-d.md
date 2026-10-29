# Lot D : salle (scene, decor, ferme, toit, plafond)

Branche `assets/gym-lot-d`, rebasee sur `origin/assets/gym-integration` (lots B et E fusionnes). Seul fichier modifie : `tools/maps-blender/gym3_salle.py`. Defauts traites : D14, D15, D16, D19 (geometrie). Planche : `reports/arenes-v1/assets-3d/lot-d/planche-AVANT-APRES.png` ; rendus un par un dans `lot-d/avant/` et `lot-d/apres/` (JPEG, 1600 x 900 ou 768 x 768).

## Defauts restants (a lire en premier)

1. **Les halos ne sont pas doux.** Le moteur n'a ni alpha progressif ni bloom : le halo est un anneau plat (lentilles des projecteurs) ou une plaque plus large (neons) en `glow_halo`, d'un ton creme ambre. A 100 % il se lit comme une collerette ou un cadre creme autour d'un coeur blanc, pas comme une lueur. Pour un vrai degrade il faudra une case de decalque rond a alpha (lot F) ou un post-traitement dans le moteur (lot K).
2. **Nouveau materiau emissif `glow_halo`** (`#FFDDA6`, force 1,0) : +1 appel de dessin (33 a 34 sur 60), +1 emissif a declarer a l'export.
3. **Deux objets de plus : `static_nigel` et `static_stage_fans`.** Nigel (`nigel()`, `gym3_props_fans.py`, lot B) garde 12 paires coplanaires dans ses propres pieces : je l'ai sorti de `static_set_dressing` pour ne pas les compter chez moi. Les 6 cartons de la scene sont posés par `build_stage_fans` du lot B (objet `static_stage_fans`, materiau `M_fans`). Resultat : 63 objets de scene (budget affiche 62), a regler avec le lot K (fusionner `static_nigel` dans un objet existant, ou relever le budget).
4. **Solde de triangles : -1 064 (negatif).** Objets de `gym3_salle.py`, Nigel et cartons de scene compris : 26 134 avant (lot 0) -> 25 070 apres (terrain 1 480, decalques 246, scene 3 464, cartons de scene 1 472, toit 3 928, plafond 168, ferme 3 656, decor 9 760, Nigel 896). La scene complete passe de 82 912 (`gym-integration`) a 81 848 : toujours 1 848 au-dessus du budget de 80 000, a rattraper dans les autres lots (le lot D ne peut pas descendre plus bas sans perdre des plis, des poteaux ou des fanions lisibles). Economies : membrures du toit en 2 points (-600), ballons de scene 10 x 7 (-600), moitie des fanions et ficelles plus courtes, ampoules de la rampe et projecteurs a moins de facettes, tiges de neon triangulaires ; ajouts : rideaux plisses, pilastres, cordon, cartons epais de la scene (+1 472 a eux seuls).
5. **Le plancher de la scene a change de proprietaire** : il est passe de `static_terrain` a `static_stage` (planches regulieres, prolonge jusqu'au mur du fond, y de -15,9 au lieu de -15,2). `static_terrain` perd 120 triangles et sa boite englobante perd les 1,2 m de hauteur de la scene : lots J et K, relire le collider.
6. **Boite de collision de `static_stage`** : toujours la boite englobante de tout l'objet (rideaux et colonnes compris, 5,2 m de haut). Non traite (lot J/K).
7. **Pieces d'autres lots qui restent coplanaires avec les miennes** : `phys_pa_nigel` pose a la hauteur exacte du plancher (STAGE_Y) a 8 mm de la coque ; `static_terrain` / murs (108 paires inter, lot E) ; `static_floor_decals` (149 paires, 2 flottantes : D20, lot F). Aucun de ces objets n'est dans le lot D.
8. **Fresque de l'ours et ecran du tableau d'affichage** : toujours pixelises (decalques du lot F). Je ne les ai pas touches. Les 6 cartons de la scene viennent du lot B (c09 : bords nets, plus de cone sur le visage) ; leur precision est celle de la feuille 1024 x 1024 du lot B.
9. **Le rideau du fond et les rideaux lateraux sont lisses au seul niveau des polygones `M_terrain`** : les plis sont des cosinus a 8 segments par metre ; au bord des panneaux de 2 m la case est relue en entier (aucun cisaillement, aucun joint visible a 100 %) mais le liseré jaune de l'ourlet suit les plis (ondule), ce qui est voulu.
10. **Epaisseur a 832 x 384 mesuree seulement pour le cordon** : ruban jaune de 5 a 12 px de haut (mesure sur `g9_juges_832x384.png`). La ficelle des guirlandes (9 cm de diametre) et les fanions (0,55 x 0,62 m) ne sont pas dans le champ de ces rendus ; estimation : 3,2 px au pire (13 m de la camera), non mesure.
11. Une fine raie sombre reste visible en gros plan entre le bord du rideau et le passepoil jaune (inventaire 35, `x01`) : le passepoil est a 5 cm du bord, la coque d'encre du rideau n'y est pas fermee.

## Ce qui a ete fait

- **Rideaux** (D14) : grille a sommets partages, plis en cosinus de 1 m de periode et 14 cm d'amplitude, les 4 rayures de la case coincident avec les creux et les cretes. Passepoil jaune le long du bord interieur. Les rideaux montent jusqu'au manteau et au rail (plus de jour au-dessus).
- **Planches de scene** (D14) : un carreau = une case de bois en entier (3 planches), joints reguliers tous les 0,32 m ; plus de decalques superposes ni de plaque creme coplanaire.
- **Facade** (D14) : contremarche epaisse (contour a la silhouette), nez de scene marine chanfreine, 8 pilastres, rampe de 9 ampoules, marches en un seul prisme, colonnes reculees.
- **Plafond** (D15) : dalle marine, 6 grandes poutres (entraxe 7 m) et 7 poutres croisees, en geometrie (aucune case de texture demandee au lot F ; si l'on veut un carreau acoustique dans les caissons, il faudrait une case `terrain/ceiling_tile`).
- **Ferme et projecteurs** (D16) : membrures continues claires (`steel`) a la place du marine sur marine, diagonales plus fines, tiges de suspension jusqu'au plafond (plus de tige qui depasse), projecteurs a lentille, culot et halo, neons a halo.
- **Decor** (D19 geometrie) : cordon sur 4 vrais poteaux a socle lourd (ruban ferme de 14 cm), guirlandes de fanions epais sur pitons de mur (ficelle de 9 cm, fanions prismatiques de 3,5 cm), horloges, liege a notes en relief, etagere a trophees, bancs, projecteurs de mur, fontaine, gaine, rallonge qui va maintenant vers la scene (elle partait du mauvais cote : `y` positif).
- Helpers du lot (dans `gym3_salle.py`) : `rope`, `ribbon`, `pennant`, `garland`, `prism`, `curtain`, `cbox`, `ring_disc`, `spot`, `wbox`/`wdecal`. Regle de conception : deux faces de meme sens a moins de 12 mm se chevauchent (coque d'encre comprise) donc plans de meme sens espaces de 14 mm au moins.

Deplacements de petits objets pour liberer des colonnes de mur ou des collisions : horloges, projecteurs de mur, affiche de Nigel est, lampadaire de coulisse (de x -8,6 a -7,4, y -15,45), ballons de gauche (x -9,0 a -9,7), neons (rangees a |y| = 8,7 au lieu de 9,0 pour liberer le cadre de la rampe ; les lumieres de `gym3_scene.py` n'ont pas bouge).

## Preuve (sorties reelles)

`gym3_checks.py` (63 objets de scene, persos exclus, `reports/arenes-v1/assets-3d/gymnase/checks-lot-d.json` et `.md`) :

| Objet | triangles avant / apres | coplanaires avant / apres | inter-objets avant / apres | flottantes avant / apres |
|---|---|---|---|---|
| `static_ceiling` | 12 / 168 | 0 / 0 | 22 / 0 | 0 / 0 |
| `static_ring_rig` | 5 128 / 3 656 | 348 / 0 | 0 / 0 | 0 / 0 |
| `static_roof` | 5 744 / 3 928 | 544 / 0 | 2 / 0 | 12 / 0 |
| `static_set_dressing` | 10 360 / 9 760 | 181 / 0 | 65 / 0 | 35 / 0 |
| `static_stage` | 3 044 / 3 464 | 137 / 0 | 28 / 0 | 8 / 0 |
| `static_stage_fans` (lot B, nouveau) | - / 1 472 | - / 0 | - / 0 | - / 0 |
| `static_nigel` (nouveau) | - / 896 | - / 12 | - / 0 | - / 0 |

Totaux de la scene integree : 81 848 triangles, pieces flottantes 104, coplanaires 3 340, paires inter-objets 28 (chiffres du lot 0 : 266, 4 792, 351 ; une grande partie vient des lots B et E).

`python tools/maps-blender/gym3_audit.py` : `54 PASS / 0 FAIL sur 54 cases`.

Trois repositionnements dus aux murs du lot E (paires inter-objets avec `static_wall_dressing`) : tableau d'affichage 5,5 m de large et barre de tete a z 7,22, guirlande du sud a y -11,4 (elle croisait le conduit du toit), piquets des guirlandes a z 6,6.

Rendus ouverts a 100 % : inventaire 27, 30, 33, 34, 35 ; gros plans c09, c10, c13 ; en plus x01 a x07 et les vues de jeu g1, g4, g5, g7, g9 (1600 x 900 et 832 x 384). Scripts de rendu (hors depot, regenerables) : `lotd_render.py`, `lotd_cop.py` (diagnostic des paires coplanaires) ; les PNG bruts ne sont pas versionnes.

Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks-lot-d` (ne pas ajouter `--vs=checks-depart` : `static_nigel` n'y existe pas et le script plante).
