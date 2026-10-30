# Lot 2 : margelle, plage, flaque (fiche #13, piscine)
Branche `assets/pool-lot-2` (base `audit/piscine-assets`, rebasée sur `assets/pool-lot-0` 8f8bde2). Lignes de l'audit : B1 (001 coping), B2 (003 puddle_bonde), L1 (000 terrain).
Code : `tools/maps-blender/pool_bord.py` (nouveau) + 2 lignes d'accroche dans `pool_density_v2.py` (`install()` et fin de `paint_pool_terrain()`). Aucun fichier interdit touché. Outils ajoutés : `tools/arenes/audit-piscine-lot2.mjs` (vues supplémentaires), `tools/arenes/audit-piscine-fiche-lot2.py` (fiches et planche).

## Ce qui change
- **001 margelle** : 82 boîtes qui se chevauchaient (colonnes dépassant de 4 cm aux angles, UV au hasard) remplacées par un anneau de 84 pièces : 80 dalles de 0,34 m de large (longueur 0,997 m en x, 0,995 m en z) qui alternent moutarde `#F2B01E` / orange `#E2561E`, 4 pierres d'angle carrées 0,34 m (orange). L'anneau alterne sans faute (chaque côté commence et finit par une dalle moutarde, les angles sont orange). Mêmes cotes (dessus +0,05, dessous -0,09, 4 cm de porte-à-faux sur le bassin, 0,30 m vers la plage). Faces : dessus, flanc bassin, flanc plage ; pas de dessous ni de tranches. UV calculées dans `pool_bord.py`, sans RNG, sans `_uv_box`. Cases `coping_a/b` repeintes : 3 tons + encre, 4 couleurs, liseré d'encre de 5 px autour de chaque face, UV rentrées d'1 px dans des rectangles eux-mêmes à 16 px du bord de la case.
- **003 flaque** : retirée (objet absent du glb, rien ne la remplace). Les 4 flaques de la rue (objet `ground_outer`, `pool_props.py:575`) ne sont pas de ce lot : à trancher avec le lot 1 / 4.
- **000 plage** : dalles en damier crème `#F4E2B2` / sable `#EBCB8A`, joint épais `#C29A58` DANS la case (12 px visibles de chaque côté, 8 px non échantillonnés : plus de bavure d'atlas), une salissure ovale du ton de l'ombre, bande d'ombre en bas ; rotation des UV par `(3i+5j) mod 4`, miroir par `(i+2j) mod 3`, damier par `(i+j) mod 2` : déterministe. Les 24 bandes « joints de dilatation » (`concrete_dark`, z = +3 mm) qui traversaient les dalles (les lignes claires de L1) sont supprimées. Même emprise qu'avant (365 dalles). `concrete_c` (non utilisé par la plage) et `concrete_dark` (case grise unie qui échouait à C5, encore utilisée par le trottoir de `pool_props.py:562`) repeintes en même style.
- **Décision de design (à valider par Adem)** : la plage passe de beige/terracotta (terracotta jugée provisoire) à crème/sable, pour que la margelle moutarde/orange sature seule. Premier essai terracotta + fissures + taches : la margelle disparaissait dans la plage, rejeté après capture.

## Preuves (sorties réelles)
- Export : `EXPORT OK ... 3480388 octets; 196 objets; 69924 triangles` (avec lot 0). Sans lot 0 : 70008. Base de l'audit : 70562.
- Triangles par objet, avant → après : coping 984 → 504 ; terrain 2294 → 2246 (-48 de bandes) ; puddle 26 → 0. Total lot 2 seul : -554 (70562 → 70008).
- `node tools/arenes/audit-piscine-moteur.mjs --only static_coping,static_puddle_bonde,static_terrain` : `captures 3 objets x 2 tailles ; erreurs console : 0` après relance (les « erreurs » comptées pendant les runs étaient des délais de capture d'écran ou « WebGL2 indisponible » dus à la charge de la machine, rejouées avec succès). Aucune erreur de page.
- `python tex_cartoon_audit.py apres` : **98 PASS / 33 FAIL / 6 VIDE** ; avant cette passe 97 / 34. Mes 6 cases (`terrain/coping_a`, `coping_b`, `concrete_a`, `concrete_b`, `concrete_c`, `concrete_dark`) : PASS. Seuils non modifiés.
  **La commande `tout` ne peut pas tourner sur cette branche** : `FileNotFoundError .../tex-cartoon-test/B1/layout.json` (B1 n'est pas dans le dépôt, ni `reports/arenes-v1/style/`). Les 33 FAIL restants sont des cases que ce lot ne touche pas et que ses fichiers autorisés ne permettent pas de réparer (`terrain/navy`, `asphalt`, `plaster_b`, `props/*`, `city/*`, `decals/*`, `sky`) : lot 1.
- Déterminisme : deux exports successifs ont la même taille, 69924 triangles, mais deux md5 différents (`253573d3...` / `73986457...`). Je n'ai pas cherché la cause ; elle ne vient pas de `pool_bord.py` (aucun RNG, aucun `hash()`). À regarder au lot 6.
- Environnement : `node_modules` de `C:\Users\Adem\Broskis` est cassé (dossiers `@dimforge`, `@google` absents, `package.json` du binding rolldown absent : vite ne démarre pas). J'ai pointé une jonction vers `Broskis-wt/fixes-a/node_modules`. À réparer par un `npm ci` propre.

## Fiches et planche (ouvertes à 100 %)
- `reports/arenes-v1/assets-3d/lot2/fiche-001-coping.jpg`, `fiche-000-terrain.jpg`, `fiche-003-puddle.jpg` (1600×1536 : rangée AVANT puis rangée APRÈS, isolé 768 px + capture moteur 832×384 + vue 2).
- Captures moteur 1600×900 et 832×384 : `lot2/avant/`, `lot2/apres/`, `lot2/avant-extra/`, `lot2/apres-extra/` (angle nord-ouest dedans et dehors, margelle de près, plage de dessus et en rasant, emplacement de la flaque).
- Planche : `reports/arenes-v1/assets-3d/lot2-pool-avant-apres.jpg`. Attention : l'AVANT est le glb de l'audit, l'APRÈS contient aussi les correctifs du lot 0 (cercles de bouées, jardinière, parasols, affiche) ; ce ne sont pas des effets du lot 2.

## Artefacts regardés avant d'écrire « propre »
Vérifié à 100 % (1600×900) et en agrandissement ×3 : joints de la plage sans ligne claire ni liseré de bavure ; angles NO vus de dedans et de dehors : pierres d'angle carrées, aucun chevauchement ni z-fighting, alternance continue ; coupe de la flaque : carrelage nu et bonde ; dalles de margelle de dessus : liserés d'encre réguliers, bande claire côté bassin.
Défauts restants, non corrigés :
1. L'orange `#E2561E` sort rouge vif dans le moteur (saturation 1,45 et éclairage chaud, lot 5) : la margelle lit rouge/jaune, pas orange/moutarde.
2. Toute la plage sort jaune doré dans le moteur (même cause), le damier crème/sable y est de faible contraste.
3. Flanc de margelle côté bassin : lit comme des briques rouge sombre à liserés noirs (cadre d'encre sur chaque dalle) ; régulier mais plus sombre que le dessus.
4. Dalles de plage des rangées nord et sud : 1,00 × 0,875 m (non carrées, comme avant, pour garder l'emprise).
5. Les ovales de salissure se répètent identiquement avec 3 positions ; à 5 m de la caméra on voit le motif.
6. `concrete_a/b/c/dark` servent aussi à des props de `pool_props.py` (trottoir, bordure de 140 m) : leur case porte désormais un joint épais sur tout le bord ; non regardé sur ces props précis.
7. Reste du lot 1 : 33 cases en FAIL à l'audit.

Rien de commité du glb ni du manifeste (`public/assets/arenas/pool.glb`, `pool.manifest.json`) : l'export unique est celui du lot 6 pour éviter les conflits binaires entre lots. Pour régénérer : supprimer `tools/maps-blender/tex-densite/_B1x` avant l'export (les feuilles ne se régénèrent que si `dd.png` manque).
