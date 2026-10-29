# Lot C (ring) : tablier, poteaux, ballons, cordes

Branche `assets/gym-lot-c` (partie de `assets/gym-lot0`). Seul fichier de code modifié : `tools/maps-blender/gym3_ring.py` (réécrit ; `gym3_props_ring.py` ne contient que les gradins du lot B, non touché). Objets, noms, `mass` et `collider` inchangés : `static_ring_structure` (box), `static_ring_posts` (cylinder), `static_ring_ropes` (elastic). Ring de 16 m, étoile conservée. Planche : `reports/arenes-v1/assets-3d/lot-c/planche-avant-apres-lot-c.jpg` ; vues pleine résolution : `lot-c/apres-*.jpg`.

## Solde de triangles : −100 (exigé : zéro ou négatif)

Ring (3 objets, coque d'encre comprise) : base lot 0 = 8 224 + 2 112 + 5 248 = **15 584** ; lot C = 6 912 + 3 936 + 4 636 = **15 484**. Scène hors personnages : 73 390 → **73 290** (−100). Pour y arriver (premier jet à 23 932) : 2 ballons par poteau au lieu de 3 (14 x 10), cordes en 4 segments, coussin à 2 segments de biseau, poteaux et lampes à 12 et 6 pans, plis de toile ramenés à 2 par face, palette, seau, éponge, bouteilles et serviette **supprimés** (le tabouret et la glacière restent), boudin et jupe à 3 arcs par coin.

## Défauts restants (à lire d'abord)

1. **Corde en bas de g1 : réduite, pas supprimée.** Plus aucune bande de 65 px sur toute la largeur ; reste un coin de corde de 13 px de haut, 500 px de large, en bas à gauche (la corde remonte vers le poteau). La corde du bas ne peut pas descendre plus : au milieu d'un côté son centre est à 0,11 m du tablier. La vraie solution est côté moteur (fondu des objets proches de la caméra, D40), hors de mes fichiers.
2. **Ballons au premier plan (g6) : toujours gros quand la caméra est à 2 m d'un coin** (grappe d'environ 250 px de large sur 1600, contre 700 avant). Même cause, même solution moteur.
3. **Texte de la bannière crénelé** (D12, partie texture) : la feuille `decals.png` est du lot F (512 x 112 px pour 4,2 m). Non touché.
4. **Fines pointes d'encre** (5 à 10 px à 3x, invisibles à moins de 1 m de zoom) à la jonction manchon doré / coussin et collerette / coussin : la coque d'encre (Solidify) entre dans les plis. Le compteur `coque_plis` monte (poteaux 99 à 278, cordes 3 à 360) : c'est ce défaut mesuré.
5. **Facettes visibles à 100 %** : silhouette des ballons (14 x 10) et épaules du coussin (biseau à 2 segments, plus grossier qu'avant) ; la frontière de ton des ballons suit des arêtes de face. Le solde zéro interdit d'aller plus loin. **Cordes en 4 segments** : un léger coude se voit à la bague.
6. **Pièces flottantes (8)** dans `static_ring_posts` : les 8 grappes ballon + nœud + fil (centres à z = 3,3 à 3,4 m) ne touchent pas la lampe, dont le dôme à 6 x 3 est trop grossier pour être croisé par la pointe du fil ; sans effet visible, à souder si on remonte le budget.
7. **Marches** : blocs biseautés à 1 segment (pas arrondis) ; la main courante finit en l'air au-dessus de la jupe ; fine ligne claire sous chaque tapis (le dessus biseauté du bloc dépasse sous le tapis).
8. **Décor du soigneur appauvri** (palette, seau, bouteilles, serviette retirés pour le budget). **Ficelles** des ballons : épaisses (le contour de 0,035 m domine un fil de 0,012 m).
9. **Écarts de choix de design** (voir plus bas) : cordes en flèche de 0,27 à 0,31 m, ballons à 0,15 m de rayon. À revoir si Adem veut des cordes tendues.
10. **Non fait, hors lot** : encre incohérente entre objets (D41), pas de capture moteur (D01), `ring_rig` (lot D) garde ses 348 paires coplanaires.

## Ce qui a changé (D10 à D13)

| Défaut | Avant | Après |
|---|---|---|
| D10 ballons | 14 x 9 segments, 3 bandes dures, tige qui perce le ballon blanc, rayon 0,30 m, 3 par poteau | 14 x 10 segments, UV par sommet : reflet en tache et croissant d'ombre (3 tons à frontière courbe), nœud en cône, fil qui part du nœud (ne traverse plus le ballon), rayon 0,15 à 0,16 m, grappe de 2 serrée au pied de la lampe |
| D11 coussin | 3 blocs séparés + croix de lignes noires coplanaires | un seul volume arrondi (carré 0,56 m, biseau 0,14 m à 2 segments) posé sur une collerette plus large ; 0 paire coplanaire |
| D12 tablier | calques à 4, 6, 9 mm du tapis, bords à encoches, jupe sans détail, bannière coupée | dessus du tablier = un seul maillage plan (triangulation contrainte : bandes de toile, bordure, étoile, cercle ; aucun recouvrement) ; boudin de bord balayé en boucle à coins arrondis ; jupe d'un seul tenant à coins arrondis avec plinthe jaune et 8 plis de toile (2 par face) ; **une bannière complète centrée sur chaque face** (4,2 x 0,92 m) ; traces d'usure et bannières à 12 mm exactement |
| D13 cordes | 6 pans, joints en chevrons, pas de contour, boucle grise plate | tube de 10 pans balayé d'un seul trait par côté (aucun joint), contour d'encre fin, manchon doré conique et fermé à chaque bout contre le coussin (attache visible), bague marine fermée sur un sommet par corde, rayon 0,055 m |

Choix que j'ai tranchés (Adem a délégué) :
- Cordes en **flèche** (0,31 / 0,29 / 0,27 m au milieu d'un côté) : c'est ce qui sort la corde du bas du cadre de g1 sans toucher aux hauteurs aux poteaux (0,42 / 0,78 / 1,12 m).
- Bagues marine **décalées** (à 2,7 m du poteau, en moulinet) pour que le milieu des côtés, où passe la caméra de jeu, reste net.
- **Marches déplacées** à y = ±4,6 m (au lieu de ±6,2) : la chaise `phys_chair0` du lot G recoupait la marche. Bannière centrée et marches ne se touchent plus.
- Palette, seau, éponge, bouteilles et serviette retirés (règle « supprimer avant d'ajouter » et budget) ; tabouret à un pied, glacière en biseau simple.
- Toile rayée : les rayures se raccordent désormais d'une bande de 2 m à l'autre (phase fixée sur le centre de la case, plus de bavure sur la case voisine).

Technique : UV de ton calculé par **sommet** à partir de la normale lissée (la frontière entre les 3 tons de la case passe dans la face : courbe et lisse, sans texture nouvelle) ; couche `flat` (faces planes en ombrage plat, le reste lissé) ; `delaunay_2d_cdt` de Blender pour le dessus du tablier.

## Preuves (sorties réelles)

`blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks-lot-c --vs=checks-depart` (117 objets, personnages inclus) :

```
CHECKS comparaison avec la ligne de base :
   static_ring_posts tris 8224 -> 6912; coplan. 232 -> 0; dont coque 180 -> 0; flott. 5 -> 8; compos. 73 -> 48; plis 99 -> 95; facettes 882 -> 144
   static_ring_ropes tris 2112 -> 3936; coplan. 918 -> 0; dont coque 459 -> 0; flott. 36 -> 0; compos. 84 -> 48; plis 3 -> 360; facettes 780 -> 0
   static_ring_structure tris 5248 -> 4636; coplan. 530 -> 0; coplan. inter 5 -> 0; dont coque 298 -> 0; compos. 299 -> 44; decal. 12 -> 8; plis 212 -> 232; facettes 0 -> 48
CHECKS objets.json : 64 groupes compares, 3 difference(s) [('static_ring_posts', 8224, 6912), ('static_ring_ropes', 2112, 3936), ('static_ring_structure', 5248, 4636)]
```

- **0 face coplanaire** dans les trois objets du ring, dans l'objet et avec les autres objets (`coplanaires_12mm` et `coplanaires_inter` à 0). Les 3 seules différences avec `objets.json` sont les triangles de ces trois groupes ; les 61 autres sont identiques.
- **Triangles du ring : 6 912 + 3 936 + 4 636 = 15 484** (coque d'encre comprise), contre 15 584 en base : solde −100.
- `python tools/maps-blender/gym3_audit.py` : `54 PASS / 0 FAIL sur 54 cases`.
- Rendus ouverts à 100 % (passe finale, après les coupes de triangles) : gros plans c06 et c22 ; jeu g1 et g8 ; la passe précédente (version à 23 932 triangles) avait ouvert c05, inventaire 29 à 32, g6, g7 et dix vues sur mesure ; les défauts listés en tête viennent de ces ouvertures. g6, g7, c05 et l'inventaire ont été re-rendus après les coupes mais pas rouverts un par un.
- Rendus bruts et scripts de rendu non versionnés (régénérables : `audit_gym_assets.py -- game|close`). Fichier restauré avant commit : `reports/arenes-v1/gymnase/audit-textures.txt`.

Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks-lot-c --vs=checks-depart` puis `python tools/maps-blender/gym3_audit.py`.

Fusion avec `origin/assets/gym-integration` (lots 0, B, E, F, I, ...) faite par merge, sans conflit : sur cette base, `gym3_checks.py -- --no-persos` donne pour les trois objets du ring `coplanaires_12mm` 0 et `coplanaires_inter` 0, triangles 6 912 + 3 936 + 4 636 = 15 484. Un recoupement apparu avec le décor (pied de potelet de `static_set_dressing` à 10 mm de la plinthe jaune, en (±2,4 ; −8,01)) a été réglé en abaissant la plinthe de 2 cm sous le sol.
