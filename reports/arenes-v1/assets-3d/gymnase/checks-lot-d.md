# Controles geometriques du gymnase v3 : checks-lot-d

Genere par `tools/maps-blender/gym3_checks.py` (Blender 5.0.1, 27.0 s). Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks --vs=checks-depart`. Definitions et seuils : en-tete du script.

Totaux : 63 objets (dont les 4 personnages en pieces), 81848 triangles de scene hors personnages ; paires coplanaires < 12 mm : 3340 dans les objets + 28 entre objets ; pieces flottantes : 104 ; pointes de coque : 0 ; plis de coque (diagnostic) : 5251 ; facettes > 60 degres : 15297.

Lecture : `coplan.` = paires de faces de meme orientation a moins de 12 mm et qui se chevauchent (z-fighting probable) ; `coplan. inter` = avec un autre objet ; `flott.` = composantes sans contact (1 mm) avec une autre ; `decal.` = plaques de decalque (non comptees comme flottantes) ; `pointes` = sommets de coque a plus de 2 x l'epaisseur de leur source (0 tant que la coque est un decalage regulier) ; `plis` = sommets de coque a moins de 0,5 x l'epaisseur de la surface ; `facettes` = aretes lissees a plus de 60 degres.

| objet | tris | coplan. | coplan. inter | dont coque | flott. | compos. | decal. | pointes | plis | facettes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `break_chairrow0` | 1064 | 16 | 0 | 8 | 3 | 39 | 0 | 0 | 92 | 516 |
| `break_chairrow1` | 1064 | 16 | 0 | 8 | 3 | 39 | 0 | 0 | 92 | 516 |
| `break_chairrow2` | 1064 | 16 | 0 | 8 | 3 | 39 | 0 | 0 | 92 | 516 |
| `break_crates` | 1064 | 105 | 0 | 57 | 0 | 12 | 2 | 0 | 79 | 7 |
| `break_gradins_box` | 488 | 8 | 0 | 6 | 1 | 12 | 0 | 0 | 36 | 131 |
| `break_judges_table` | 1428 | 78 | 8 | 55 | 3 | 47 | 0 | 0 | 154 | 608 |
| `break_merch` | 1452 | 204 | 0 | 135 | 1 | 49 | 0 | 0 | 149 | 586 |
| `break_nigel_booth` | 1708 | 156 | 0 | 82 | 20 | 49 | 1 | 0 | 173 | 430 |
| `break_soda` | 1000 | 6 | 2 | 6 | 3 | 8 | 2 | 0 | 40 | 0 |
| `move_bleachers` | 2208 | 409 | 10 | 354 | 0 | 92 | 0 | 0 | 280 | 1104 |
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
| `phys_pa_nigel` | 728 | 20 | 0 | 10 | 0 | 13 | 0 | 0 | 9 | 232 |
| `phys_trophy` | 600 | 2 | 8 | 6 | 0 | 8 | 0 | 0 | 46 | 140 |
| `phys_wetfloor` | 104 | 2 | 0 | 2 | 4 | 4 | 0 | 0 | 0 | 51 |
| `static_ceiling` | 168 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 168 |
| `static_fans_cardboard` | 8570 | 3 | 0 | 0 | 0 | 82 | 1 | 0 | 0 | 0 |
| `static_floor_decals` | 246 | 149 | 0 | 0 | 2 | 92 | 31 | 0 | 0 | 0 |
| `static_nigel` | 896 | 12 | 0 | 8 | 0 | 18 | 0 | 0 | 45 | 168 |
| `static_ring_posts` | 8224 | 232 | 0 | 180 | 5 | 73 | 0 | 0 | 99 | 882 |
| `static_ring_rig` | 3656 | 0 | 0 | 0 | 0 | 98 | 0 | 0 | 589 | 1304 |
| `static_ring_ropes` | 2112 | 918 | 0 | 459 | 36 | 84 | 0 | 0 | 3 | 780 |
| `static_ring_structure` | 5248 | 530 | 5 | 298 | 0 | 299 | 12 | 0 | 212 | 0 |
| `static_roof` | 3928 | 0 | 0 | 0 | 0 | 129 | 0 | 0 | 245 | 1654 |
| `static_set_dressing` | 9760 | 0 | 0 | 0 | 0 | 202 | 33 | 0 | 573 | 2786 |
| `static_stage` | 3464 | 0 | 0 | 0 | 0 | 114 | 1 | 0 | 373 | 0 |
| `static_stage_fans` | 1472 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| `static_terrain` | 1480 | 0 | 10 | 10 | 0 | 740 | 0 | 0 | 0 | 0 |
| `static_wall_dressing` | 6720 | 0 | 10 | 10 | 0 | 291 | 2 | 0 | 1068 | 120 |
| `static_wallpanel_E0` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E1` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E2` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E3` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_E4` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N0` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N1` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N2` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N3` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N4` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_N5` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S0` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S1` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S2` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S3` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S4` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_S5` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W0` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W1` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W2` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W3` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| `static_wallpanel_W4` | 122 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |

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
- `static_floor_decals` : 2 sur 92 composantes ; ex. [-12.1, 0.0, 0.01], [12.1, 0.0, 0.01]
- `static_ring_posts` : 5 sur 73 composantes ; ex. [-5.6, -5.95, 1.33], [-5.5, -5.7, 1.33], [-5.4, -5.45, 1.33], [6.5, 6.4, 1.41], [7.7, 4.4, 1.98]
- `static_ring_ropes` : 36 sur 84 composantes ; ex. [-7.7, -3.85, 1.51], [-7.7, -3.85, 1.87], [-7.7, -3.85, 2.21], [-7.7, 0.0, 1.5], [-7.7, 0.0, 1.86], [-7.7, 0.0, 2.2]

## Paires coplanaires entre objets (nombre ; dont avec la coque ; exemple : ecart max en mm, aire en cm2, centre monde)

- `move_bleachers` / `static_wall_dressing` : 10 (10 avec la coque) ; ex. 10.21 mm, 575.7 cm2, [-12.53, 15.1, 2.21]
- `break_judges_table` / `phys_trophy` : 8 (5 avec la coque) ; ex. 9.79 mm, 1936.0 cm2, [0.9, -9.35, 0.77]
- `static_ring_structure` / `static_terrain` : 5 (5 avec la coque) ; ex. 10.65 mm, 692.4 cm2, [-9.93, -7.5, 0.0]
- `move_polisher` / `static_terrain` : 3 (3 avec la coque) ; ex. 5.83 mm, 13.1 cm2, [-15.84, 5.05, 0.0]
- `break_soda` / `static_terrain` : 2 (2 avec la coque) ; ex. 4.88 mm, 68.2 cm2, [-17.43, -4.04, 0.0]
