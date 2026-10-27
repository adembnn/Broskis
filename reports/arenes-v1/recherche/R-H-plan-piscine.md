# Plan de niveau : la piscine vidée (chapitre 2, #13)

Source : rapport du game designer `game-designer-arenes` (2026-10-27), résumé. Choix du lieu validé par Adem le 2026-10-27.
Rien de visuel n'est retenu : ce plan donne des cotes, pas un look. Repère : X vers l'est (côté grand bain), Z vers le nord (côté gradins), y = 0 sur la plage. Blender est en Z haut : (x, y, z) Blender = (x, -z_jeu, y_jeu).

## Prémisse
La piscine municipale fermée pour l'hiver (« POOL CLOSED FOR THE SEASON », sticker de Nigel « …EXCEPT TUESDAY »). Gary, le gardien de nuit, loue le bassin vide à Nigel le mardi. « NO RUNNING » corrigé au feutre en « NO RUNNING (AWAY) ». « DEEP END 4 FT » : la blague, c'est le budget. Plein air, de nuit : pas de plafond, donc la caméra ne sort jamais.

## Sol (3 niveaux, aucun mur)
- Plage : x −17 à 17, z −11 à 11, y = 0. Margelle de 0,3 m.
- Petit bain : x −12,5 à −5, y = −0,6. On en sort d'un saut simple (saut = 1,09 m).
- Pente : x −5 à 3, de −0,6 à −1,2 (4,3°).
- Grand bain : x 3 à 12,5, y = −1,2. On en sort par un double saut (2,59 m). Bassin total 25 × 15 m (z ±7,5).
- Marches : 6 m de large (z −3 à 3), contre le mur ouest du bassin.
- Profondeur limitée à 1,2 m : à 2,2 m le joueur serait caché par la margelle.
- Lignes de bassin : 5 bandes bleu marine de 0,25 m en z = −6, −3, 0, 3, 6, sur x −10,5 à 10,5.
- Limite jouable : grillage de 2 m en z = ±11. Gradins hors jeu au nord (14 vrais fans + fans en carton).

## Apparitions (bande)
Joueur (−9, −0,6, 0) face à l'est. Charger (9, −1,2, −5). Heavy (11, −1,2, 3). Shooter (15, 0, 5) sur la plage est. Duel de boss : joueur (−9, −0,6, 0), boss (9, −1,2, 0). Aucun bot ne tire avant 2,5 s. Les bots du chapitre 2 ne sont pas bleus (le bleu adverse se perd sur l'aqua).

## Couverts et props (convention de nommage `static_/phys_/break_/move_`, `mass`, `collider`)
- K1, K2 : chariots à flotteurs, 2,0 × 1,0 × 1,4 m, 45 kg, sur roulettes (`phys_`). Positions (−6, −0,6, ±3,5). Bloquent un tir à hauteur de torse (1,2 m), roulent sur la pente.
- G : mouette gonflable « GULLY », 3,5 × 2,5 × 1,8 m en (5, −1,2, 0) (`break_` : se dégonfle, peau à plat de 0,2 m).
- L : chaise de maître-nageur en (0, 0, 9,5), siège à 2,0 m (`phys_`, renversable).
- S : plongeoir en (14,5, ·, −4) sur la plage est, planche vers x = 11,5 (`move_`).
- R : robot nettoyeur de bassin, 0,8 × 0,8 × 0,4 m, patrouille x 4 à 11, z −5 à 5 (`move_`, gyrophare cyan).
- 4 buses de jet en x = 12,5, z = ±2 et ±6 (vanne de Gary).
- Décor lointain : snack fermé et Nigel sur le toit (−19, 2,5), gradins nord, grillage, panneaux, projecteurs de chantier chauds (2) et projecteurs encastrés du bassin blancs-cyan, échelle de bassin, bouées, lignes de flotteurs, bonde.
- Aucun objet sur la ligne de vue entre la caméra (6,5 m derrière le joueur, 3,6 m plus haut) et le disque de combat au-dessus de 1,2 m.

## Éléments vivants (5, signal 1 s avant)
Chariots K1/K2 (glissent, roulent sur la pente) · GULLY (3 balles de blaster ou 1 tir chargé, se dégonfle) · plongeoir (lance à 3 m de haut, se craque au 3ᵉ saut) · robot R (pousse de 2 m, cassable en 2 tirs chargés) · vanne de Gary (à 25 s puis toutes les 20 s, 6 s : grand bain glissant, jets qui poussent à 2 m/s ; 3 coups dans les tuyaux et anneaux cyan sur les buses 1 s avant).

## Lisibilité (téléphone 832×384)
Sol : carrelage aqua très clair (~#BFE6E4) à lignes marine ; héros rouge #E0452B bien détaché. Clé de lumière : nuit, projecteurs chauds de chantier loués par Nigel, opposée au gymnase (intérieur chaud). Décor lointain moins saturé que le sol de combat. Rien d'opaque entre la caméra et le combat.

## Budget
Au plus 80 000 triangles, 60 appels de dessin, 3 matériaux et 3 textures de décor (voir `R-C-texturage-stylise.md`). Surfaces tirées d'une liste fermée de ≤ 16 `surf`.
