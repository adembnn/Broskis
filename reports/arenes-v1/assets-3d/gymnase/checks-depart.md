# Controles geometriques du gymnase v3 : checks-depart

Genere par `tools/maps-blender/gym3_checks.py` (Blender 5.0.1, 26.6 s). Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks --vs=checks-depart`. Definitions et seuils : en-tete du script.

Totaux : 117 objets (dont les 4 personnages en pieces), 73390 triangles de scene hors personnages ; paires coplanaires < 12 mm : 4792 dans les objets + 351 entre objets ; pieces flottantes : 266 ; pointes de coque : 0 ; plis de coque (diagnostic) : 5249 ; facettes > 60 degres : 17725.

Comparaison avec `objets.json` : 64 groupes compares, 0 difference(s) de `tris_total`.

Lecture : `coplan.` = paires de faces de meme orientation a moins de 12 mm et qui se chevauchent (z-fighting probable) ; `coplan. inter` = avec un autre objet ; `flott.` = composantes sans contact (1 mm) avec une autre ; `decal.` = plaques de decalque (non comptees comme flottantes) ; `pointes` = sommets de coque a plus de 2 x l'epaisseur de leur source (0 tant que la coque est un decalage regulier) ; `plis` = sommets de coque a moins de 0,5 x l'epaisseur de la surface ; `facettes` = aretes lissees a plus de 60 degres.

| objet | tris | coplan. | coplan. inter | dont coque | flott. | compos. | decal. | pointes | plis | facettes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Barbarian_ArmLeft` | 594 |  |  |  |  |  | 0 | 0 | 0 | 6 |
| `Barbarian_ArmLeft_hull` | 594 |  |  |  |  |  | 0 | 0 | 15 | 0 |
| `Barbarian_ArmRight` | 534 |  |  |  |  |  | 0 | 0 | 0 | 1 |
| `Barbarian_ArmRight_hull` | 534 |  |  |  |  |  | 0 | 0 | 19 | 0 |
| `Barbarian_Body` | 1004 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Barbarian_Body_hull` | 1004 |  |  |  |  |  | 0 | 0 | 68 | 0 |
| `Barbarian_Cape` | 78 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Barbarian_Cape_hull` | 78 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Barbarian_Head` | 1033 |  |  |  |  |  | 0 | 0 | 0 | 2 |
| `Barbarian_Head_hull` | 1033 |  |  |  |  |  | 0 | 0 | 89 | 0 |
| `Barbarian_LegLeft` | 418 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Barbarian_LegLeft_hull` | 418 |  |  |  |  |  | 0 | 0 | 5 | 0 |
| `Barbarian_LegRight` | 462 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Barbarian_LegRight_hull` | 462 |  |  |  |  |  | 0 | 0 | 15 | 0 |
| `Knight_ArmLeft` | 594 |  |  |  |  |  | 0 | 0 | 0 | 5 |
| `Knight_ArmLeft_hull` | 594 |  |  |  |  |  | 0 | 0 | 28 | 0 |
| `Knight_ArmRight` | 594 |  |  |  |  |  | 0 | 0 | 0 | 5 |
| `Knight_ArmRight_hull` | 594 |  |  |  |  |  | 0 | 0 | 30 | 0 |
| `Knight_Body` | 1052 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Knight_Body_hull` | 1052 |  |  |  |  |  | 0 | 0 | 63 | 0 |
| `Knight_Cape` | 84 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Knight_Cape_hull` | 84 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Knight_Head` | 956 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Knight_Head_hull` | 956 |  |  |  |  |  | 0 | 0 | 92 | 0 |
| `Knight_LegLeft` | 476 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Knight_LegLeft_hull` | 476 |  |  |  |  |  | 0 | 0 | 16 | 0 |
| `Knight_LegRight` | 476 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Knight_LegRight_hull` | 476 |  |  |  |  |  | 0 | 0 | 22 | 0 |
| `Mage_ArmLeft` | 468 |  |  |  |  |  | 0 | 0 | 0 | 8 |
| `Mage_ArmLeft_hull` | 468 |  |  |  |  |  | 0 | 0 | 24 | 0 |
| `Mage_ArmRight` | 468 |  |  |  |  |  | 0 | 0 | 0 | 8 |
| `Mage_ArmRight_hull` | 468 |  |  |  |  |  | 0 | 0 | 19 | 0 |
| `Mage_Body` | 1230 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Mage_Body_hull` | 1230 |  |  |  |  |  | 0 | 0 | 80 | 0 |
| `Mage_Cape` | 84 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Mage_Cape_hull` | 84 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Mage_Head` | 1027 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Mage_Head_hull` | 1027 |  |  |  |  |  | 0 | 0 | 115 | 0 |
| `Mage_LegLeft` | 418 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Mage_LegLeft_hull` | 418 |  |  |  |  |  | 0 | 0 | 12 | 0 |
| `Mage_LegRight` | 418 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Mage_LegRight_hull` | 418 |  |  |  |  |  | 0 | 0 | 12 | 0 |
| `Rogue_ArmLeft` | 580 |  |  |  |  |  | 0 | 0 | 0 | 7 |
| `Rogue_ArmLeft_hull` | 580 |  |  |  |  |  | 0 | 0 | 17 | 0 |
| `Rogue_ArmRight` | 580 |  |  |  |  |  | 0 | 0 | 0 | 7 |
| `Rogue_ArmRight_hull` | 580 |  |  |  |  |  | 0 | 0 | 15 | 0 |
| `Rogue_Body` | 1172 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Rogue_Body_hull` | 1172 |  |  |  |  |  | 0 | 0 | 82 | 0 |
| `Rogue_Cape` | 84 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Rogue_Cape_hull` | 84 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Rogue_Head_Hooded` | 773 |  |  |  |  |  | 0 | 0 | 0 | 6 |
| `Rogue_Head_Hooded_hull` | 773 |  |  |  |  |  | 0 | 0 | 154 | 0 |
| `Rogue_LegLeft` | 408 |  |  |  |  |  | 0 | 0 | 0 | 4 |
| `Rogue_LegLeft_hull` | 408 |  |  |  |  |  | 0 | 0 | 23 | 0 |
| `Rogue_LegRight` | 408 |  |  |  |  |  | 0 | 0 | 0 | 0 |
| `Rogue_LegRight_hull` | 408 |  |  |  |  |  | 0 | 0 | 14 | 0 |
| `break_chairrow0` | 1064 | 16 | 0 | 8 | 3 | 39 | 0 | 0 | 92 | 516 |
| `break_chairrow1` | 1064 | 16 | 0 | 8 | 3 | 39 | 0 | 0 | 92 | 516 |
| `break_chairrow2` | 1064 | 16 | 0 | 8 | 3 | 39 | 0 | 0 | 92 | 516 |
| `break_crates` | 1064 | 105 | 0 | 57 | 0 | 12 | 2 | 0 | 79 | 7 |
| `break_gradins_box` | 488 | 8 | 0 | 6 | 1 | 12 | 0 | 0 | 36 | 131 |
| `break_judges_table` | 1428 | 78 | 8 | 55 | 3 | 47 | 0 | 0 | 154 | 608 |
| `break_merch` | 1452 | 204 | 0 | 135 | 1 | 49 | 0 | 0 | 149 | 586 |
| `break_nigel_booth` | 1708 | 156 | 0 | 82 | 20 | 49 | 1 | 0 | 173 | 430 |
| `break_soda` | 1000 | 6 | 4 | 6 | 3 | 8 | 2 | 0 | 40 | 0 |
| `move_bleachers` | 3288 | 452 | 102 | 129 | 0 | 257 | 0 | 0 | 354 | 1242 |
| `move_hoop_E` | 664 | 56 | 0 | 28 | 0 | 22 | 0 | 0 | 38 | 276 |
| `move_hoop_W` | 664 | 56 | 0 | 28 | 0 | 22 | 0 | 0 | 38 | 276 |
| `move_ladder_gary` | 800 | 11 | 0 | 11 | 0 | 28 | 0 | 0 | 103 | 350 |
| `move_polisher` | 656 | 2 | 3 | 3 | 0 | 16 | 0 | 0 | 59 | 194 |
| `move_seesaw` | 1000 | 60 | 0 | 32 | 0 | 7 | 0 | 0 | 102 | 0 |
| `move_springboard` | 1144 | 3 | 0 | 3 | 1 | 13 | 0 | 0 | 114 | 0 |
| `phys_ballcart` | 1864 | 8 | 0 | 6 | 15 | 39 | 0 | 0 | 178 | 349 |
| `phys_chair0` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair1` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair2` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair3` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair4` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair5` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chaircart` | 968 | 238 | 0 | 140 | 4 | 34 | 0 | 0 | 32 | 433 |
| `phys_pa_nigel` | 728 | 20 | 2 | 11 | 0 | 13 | 0 | 0 | 9 | 232 |
| `phys_trophy` | 600 | 2 | 8 | 6 | 0 | 8 | 0 | 0 | 46 | 140 |
| `phys_wetfloor` | 104 | 2 | 0 | 2 | 4 | 4 | 0 | 0 | 0 | 51 |
| `static_ceiling` | 12 | 0 | 22 | 22 | 0 | 1 | 0 | 0 | 0 | 12 |
| `static_fans_cardboard` | 1268 | 6 | 88 | 47 | 45 | 45 | 45 | 0 | 1 | 543 |
| `static_floor_decals` | 246 | 149 | 0 | 0 | 2 | 92 | 31 | 0 | 0 | 0 |
| `static_ring_posts` | 8224 | 232 | 0 | 180 | 5 | 73 | 0 | 0 | 99 | 882 |
| `static_ring_rig` | 5128 | 348 | 0 | 328 | 0 | 184 | 0 | 0 | 616 | 1640 |
| `static_ring_ropes` | 2112 | 918 | 0 | 459 | 36 | 84 | 0 | 0 | 3 | 780 |
| `static_ring_structure` | 5248 | 530 | 5 | 298 | 0 | 299 | 12 | 0 | 212 | 0 |
| `static_roof` | 5744 | 544 | 2 | 436 | 12 | 162 | 0 | 0 | 516 | 2190 |
| `static_set_dressing` | 10360 | 181 | 65 | 202 | 35 | 355 | 33 | 0 | 438 | 2290 |
| `static_stage` | 3044 | 137 | 28 | 86 | 8 | 100 | 7 | 0 | 171 | 0 |
| `static_terrain` | 1600 | 0 | 144 | 118 | 0 | 800 | 0 | 0 | 0 | 0 |
| `static_wall_dressing` | 3640 | 208 | 166 | 269 | 62 | 167 | 2 | 0 | 46 | 1756 |
| `static_wallpanel_E0` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E1` | 112 | 0 | 6 | 6 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E2` | 112 | 0 | 2 | 2 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E3` | 112 | 0 | 10 | 10 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E4` | 112 | 0 | 8 | 8 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N0` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N1` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N2` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N3` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N4` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N5` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S0` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S1` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S2` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S3` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S4` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S5` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W0` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W1` | 112 | 0 | 20 | 20 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W2` | 112 | 0 | 1 | 1 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W3` | 112 | 0 | 8 | 8 | 0 | 56 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W4` | 112 | 0 | 0 | 0 | 0 | 56 | 0 | 0 | 0 | 0 |

## Pieces flottantes (centre de la composante, repere monde Blender x, y, z ; 12 premieres par objet)

- `break_chairrow0` : 3 sur 39 composantes ; ex. [11.33, 1.1, 0.39], [11.33, 1.8, 0.39], [11.33, 2.5, 0.39]
- `break_chairrow1` : 3 sur 39 composantes ; ex. [12.43, 1.1, 0.39], [12.43, 1.8, 0.39], [12.43, 2.5, 0.39]
- `break_chairrow2` : 3 sur 39 composantes ; ex. [-11.53, -3.3, 0.39], [-11.53, -2.6, 0.39], [-11.53, -1.9, 0.39]
- `break_gradins_box` : 1 sur 12 composantes ; ex. [-16.81, 11.06, 1.44]
- `break_judges_table` : 3 sur 47 composantes ; ex. [-0.35, -9.3, 0.89], [0.0, -9.02, 0.12], [0.0, -8.99, 0.58]
- `break_merch` : 1 sur 49 composantes ; ex. [-14.5, -9.3, 0.8]
- `break_nigel_booth` : 20 sur 49 composantes ; ex. [11.83, 9.56, 2.1], [12.04, 9.27, 2.0], [12.25, 8.97, 2.1], [12.41, 9.95, 2.3], [12.46, 8.68, 2.0], [12.56, 9.75, 1.7]
- `break_soda` : 3 sur 8 composantes ; ex. [-17.21, -3.38, 0.04], [-17.16, -3.04, 0.04], [-17.12, -3.88, 0.04]
- `move_springboard` : 1 sur 13 composantes ; ex. [13.1, -3.8, 0.57]
- `phys_ballcart` : 15 sur 39 composantes ; ex. [11.78, -8.63, 0.08], [11.99, -8.13, 0.08], [12.13, -8.48, 0.69], [12.2, -8.69, 0.43], [12.27, -8.5, 0.94], [12.31, -8.41, 0.43]
- `phys_chaircart` : 4 sur 34 composantes ; ex. [-13.3, 7.35, 0.06], [-13.11, 7.0, 0.06], [-12.49, 7.8, 0.06], [-12.3, 7.45, 0.06]
- `phys_wetfloor` : 4 sur 4 composantes ; ex. [-12.6, -6.67, 0.31], [-12.5, -6.6, 0.62], [-12.5, -6.6, 0.64], [-12.4, -6.53, 0.31]
- `static_fans_cardboard` : 45 sur 45 composantes ; ex. [-11.84, 13.97, 2.35], [-11.82, 14.87, 2.8], [-11.51, 13.07, 1.89], [-11.45, 12.17, 1.44], [-10.05, 11.27, 1.0], [-10.03, 13.97, 2.35]
- `static_floor_decals` : 2 sur 92 composantes ; ex. [-12.1, 0.0, 0.01], [12.1, 0.0, 0.01]
- `static_ring_posts` : 5 sur 73 composantes ; ex. [-5.6, -5.95, 1.33], [-5.5, -5.7, 1.33], [-5.4, -5.45, 1.33], [6.5, 6.4, 1.41], [7.7, 4.4, 1.98]
- `static_ring_ropes` : 36 sur 84 composantes ; ex. [-7.7, -3.85, 1.51], [-7.7, -3.85, 1.87], [-7.7, -3.85, 2.21], [-7.7, 0.0, 1.5], [-7.7, 0.0, 1.86], [-7.7, 0.0, 2.2]
- `static_roof` : 12 sur 162 composantes ; ex. [-13.0, -9.0, 6.4], [-13.0, 0.0, 6.4], [-13.0, 9.0, 6.4], [-4.5, -9.0, 6.4], [-4.5, 0.0, 6.4], [-4.5, 9.0, 6.4]
- `static_set_dressing` : 35 sur 355 composantes ; ex. [-18.69, 4.27, 2.69], [-18.69, 4.3, 2.15], [-18.69, 4.72, 2.3], [-18.69, 4.72, 2.78], [-18.69, 5.28, 2.68], [-18.69, 5.29, 2.25]
- `static_stage` : 8 sur 100 composantes ; ex. [-8.3, -14.42, 1.5], [-6.2, -14.07, 1.5], [-4.2, -14.47, 1.5], [-1.55, -14.5, 3.3], [1.55, -14.5, 3.3], [4.4, -14.27, 1.5]
- `static_wall_dressing` : 62 sur 167 composantes ; ex. [-18.7, -12.8, 8.0], [-18.7, -6.4, 8.0], [-18.7, 0.0, 8.0], [-18.7, 6.4, 8.0], [-18.7, 12.8, 8.0], [-18.68, -12.31, 0.65]

## Paires coplanaires entre objets (nombre ; dont avec la coque ; exemple : ecart max en mm, aire en cm2, centre monde)

- `static_terrain` / `static_wall_dressing` : 98 (98 avec la coque) ; ex. 4.79 mm, 2498.5 cm2, [-18.67, -15.48, 0.0]
- `move_bleachers` / `static_fans_cardboard` : 88 (44 avec la coque) ; ex. 3.66 mm, 38.6 cm2, [-11.84, 13.97, 2.13]
- `static_stage` / `static_terrain` : 26 (0 avec la coque) ; ex. 0.0 mm, 1000.7 cm2, [-9.93, -14.83, 1.2]
- `static_ceiling` / `static_wall_dressing` : 22 (22 avec la coque) ; ex. 4.79 mm, 10106.8 cm2, [-18.66, -12.8, 9.0]
- `static_set_dressing` / `static_wall_dressing` : 14 (14 avec la coque) ; ex. 4.15 mm, 130.6 cm2, [-18.66, -10.0, 1.27]
- `static_wall_dressing` / `static_wallpanel_W1` : 10 (10 avec la coque) ; ex. 10.21 mm, 5768.8 cm2, [-18.81, 7.52, 1.77]
- `static_set_dressing` / `static_wallpanel_W1` : 10 (10 avec la coque) ; ex. 0.21 mm, 632.4 cm2, [-18.8, 4.05, 2.11]
- `static_set_dressing` / `static_terrain` : 10 (10 avec la coque) ; ex. 10.21 mm, 453.3 cm2, [-14.03, 9.3, 0.0]
- `move_bleachers` / `static_wall_dressing` : 10 (5 avec la coque) ; ex. 0.0 mm, 1031.1 cm2, [-12.53, 15.07, -0.02]
- `static_wall_dressing` / `static_wallpanel_E3` : 10 (10 avec la coque) ; ex. 9.79 mm, 3360.6 cm2, [18.79, -7.24, 2.95]
- `static_set_dressing` / `static_wallpanel_W3` : 8 (8 avec la coque) ; ex. 6.43 mm, 3921.4 cm2, [-18.8, -9.03, 4.01]
- `break_judges_table` / `phys_trophy` : 8 (5 avec la coque) ; ex. 9.79 mm, 1936.0 cm2, [0.9, -9.35, 0.77]
- `static_set_dressing` / `static_wallpanel_E4` : 8 (8 avec la coque) ; ex. 0.21 mm, 833.9 cm2, [18.8, -12.43, 2.11]
- `static_set_dressing` / `static_wallpanel_E1` : 6 (6 avec la coque) ; ex. 6.43 mm, 618.1 cm2, [18.79, 8.62, 4.1]
- `static_ring_structure` / `static_terrain` : 5 (5 avec la coque) ; ex. 10.65 mm, 692.4 cm2, [-9.93, -7.5, 0.0]
- `move_bleachers` / `static_set_dressing` : 4 (2 avec la coque) ; ex. 0.0 mm, 2697.3 cm2, [-9.41, 11.37, -0.02]
- `move_polisher` / `static_terrain` : 3 (3 avec la coque) ; ex. 5.83 mm, 13.1 cm2, [-15.84, 5.05, 0.0]
- `break_soda` / `static_wall_dressing` : 2 (0 avec la coque) ; ex. 0.0 mm, 2160.3 cm2, [-18.15, -3.38, 0.0]
- `break_soda` / `static_terrain` : 2 (2 avec la coque) ; ex. 4.88 mm, 68.2 cm2, [-17.43, -4.04, 0.0]
- `phys_pa_nigel` / `static_stage` : 2 (1 avec la coque) ; ex. 7.78 mm, 50.7 cm2, [-8.6, -14.0, 1.18]
- `static_roof` / `static_set_dressing` : 2 (2 avec la coque) ; ex. 9.79 mm, 353.2 cm2, [0.0, 15.61, 7.2]
- `static_set_dressing` / `static_wallpanel_E2` : 2 (2 avec la coque) ; ex. 0.21 mm, 433.7 cm2, [18.8, -3.0, 1.55]
- `static_set_dressing` / `static_wallpanel_W2` : 1 (1 avec la coque) ; ex. 0.21 mm, 1329.0 cm2, [-18.8, 0.0, 1.4]
