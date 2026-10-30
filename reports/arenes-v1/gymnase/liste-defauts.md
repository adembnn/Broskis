# Liste des défauts du gymnase (passe « artefacts », inventaire-AVANT.png)

Inventaire : un rendu 768x768 par objet distinct (64), lumière du jeu, autres objets masqués (`gym3_inventaire.py`, dossiers `inventaire/AVANT` et `inventaire/APRES`, planches `inventaire-AVANT.png` et `inventaire-APRES.png`). « AVANT » = état du lot précédent (fans 3D déjà remplacés).
Un défaut est dit corrigé seulement s'il a disparu sur l'inventaire APRES et sur les rendus de jeu à 100 % (voir `RAPPORT.md`).

| Objet | Défaut | Cause | Correctif | Etat |
|---|---|---|---|---|
| perso_hero_knight, perso_bot_* (4) | contour d'encre hérissé : pointes, morceaux de coque détachés le long du torse, du cou et de la cape | la coque (Solidify) était posée sur un maillage dont les sommets sont dédoublés aux coutures d'UV (normales coupées) : les deux copies d'un sommet s'écartent | `gym3_hull.weld_hull` : soudure par position, normales recalculées, coque repoussée puis retournée, objet séparé ; `char_lib` l'utilise | corrigé (inventaire APRES et rendus 100 %) |
| static_ring_posts (ballons) | ballons en mosaïque de carrés, facettes anguleuses | (1) `_uv_box` décale chaque face à un endroit aléatoire de la case : patchwork ; (2) seulement 6 segments, ombrage plat sur la scène | dépliage `_uv_flat` : ton fixe par orientation de face (haut = éclat, côté = base, bas = ombre), aucun décalage ; sphères à 14 x 9 segments, ombrage lissé ; ballons de scène déplacés dans l'objet lissé | corrigé |
| tous les props (chaises, tables, caisses, tubes, coussins, marches, projecteurs) | mêmes patchworks de teintes par face (coussins du ring, planches, ouvrages bleus) | même cause (décalage aléatoire par face) | même correctif, appliqué à toutes les primitives | corrigé |
| static_ceiling | motif sombre en patchwork (tuiles tournées au hasard) | `tilequad` avec rotation et miroir aléatoires sur une case à bandes | un seul aplat marine, sans tuilage | corrigé |
| move_bleachers (planches) | décrochements visibles entre planches | rotation aléatoire (0 ou 180 deg) de la case de bois d'une tuile de 1 m à l'autre | rotation fixe | corrigé |
| fans en carton | trait jaune vertical au milieu du corps | le bâton de bois (rayon épaissi à 2,8 cm) dépassait devant le décalque | bâtons reculés derrière le décalque (y + 0,05) | corrigé |
| fans en carton | bords en pointillé | alpha en fondu tramé (DITHERED) | alpha-clip (seuil 0,5), comme le jeu | corrigé |
| décalques du sol et des murs | risque de scintillement (z-fighting) : décalques à 4 mm du support, parfois à la même hauteur | décalage trop faible, plusieurs couches à 6-12 mm | décalques de mur à 12 mm minimum ; sol : paint_key 12 mm, lignes 20 mm, marques de scène 20 mm, autocollants 28 mm, hachures 16 mm | corrigé dans la scène ; non testé dans le moteur |
| façade de scène, jupe du ring, marches (vert, marine) | morceaux de tons différents d'un carreau à l'autre | `tilequad` lit une partie de case à bandes, avec décalage | `vq` : surface d'objet = ton de base uni | corrigé |
| piste peinte (raquette) | vert trop saturé et proche du pull du héros en deutan (3,74:1) | teinte | aqua clair : 4,34:1 en deutan | corrigé |
| tous les décalques / textures | bord en escalier | dessin au pixel sans suréchantillonnage | passe précédente : dessin 4x, réduction par moyenne | corrigé (passe précédente) |
| parquet | patchwork de dalles | 3 variantes tirées au hasard, tournées et inversées par mètre carré | une seule variante, 4 planches de 25 cm, 2 tons | corrigé (retouche en cours) |

## Défauts constatés mais non corrigés
- Bas de la cape des personnages : bord en dents de scie, c'est la géométrie d'origine KayKit (plan unique déchiqueté), pas un défaut de coque. Non retouché.
- Bords des cartons : découpe alpha-clip sans anticrénelage, donc crénelés de près (1 pixel).
- Panneaux de mur : un seul plan, sans épaisseur, il n'y a donc ni contour ni arête (le mur est un décor de fond qui s'estompe).
