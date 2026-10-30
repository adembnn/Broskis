# Controles geometriques du gymnase v3 : checks-lot-j

Genere par `tools/maps-blender/gym3_checks.py` (Blender 5.0.1, 48.6 s). Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks --vs=checks-depart`. Definitions et seuils : en-tete du script.

Totaux : 93 objets (dont les 4 personnages en pieces), 80764 triangles de scene hors personnages ; paires coplanaires < 12 mm : 2647 dans les objets + 53 entre objets ; pieces flottantes : 56 ; pointes de coque : 0 ; plis de coque (diagnostic) : 4947 ; facettes > 60 degres : 16180.

Lecture : `coplan.` = paires de faces de meme orientation a moins de 12 mm et qui se chevauchent (z-fighting probable) ; `coplan. inter` = avec un autre objet ; `flott.` = composantes sans contact (1 mm) avec une autre ; `decal.` = plaques de decalque (non comptees comme flottantes) ; `pointes` = sommets de coque a plus de 2 x l'epaisseur de leur source (0 tant que la coque est un decalage regulier) ; `plis` = sommets de coque a moins de 0,5 x l'epaisseur de la surface ; `facettes` = aretes lissees a plus de 60 degres.

| objet | tris | coplan. | coplan. inter | dont coque | flott. | compos. | decal. | pointes | plis | facettes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `break_chairrow0_p1` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_chairrow0_p2` | 296 | 4 | 0 | 2 | 2 | 11 | 0 | 0 | 23 | 144 |
| `break_chairrow0_p3` | 272 | 4 | 0 | 2 | 1 | 10 | 0 | 0 | 23 | 132 |
| `break_chairrow0_p4` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_chairrow1_p1` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_chairrow1_p2` | 296 | 4 | 0 | 2 | 2 | 11 | 0 | 0 | 23 | 144 |
| `break_chairrow1_p3` | 272 | 4 | 0 | 2 | 1 | 10 | 0 | 0 | 23 | 132 |
| `break_chairrow1_p4` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_chairrow2_p1` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_chairrow2_p2` | 296 | 4 | 0 | 2 | 2 | 11 | 0 | 0 | 23 | 144 |
| `break_chairrow2_p3` | 272 | 4 | 0 | 2 | 1 | 10 | 0 | 0 | 23 | 132 |
| `break_chairrow2_p4` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_crates_p1` | 268 | 0 | 0 | 0 | 0 | 3 | 1 | 0 | 24 | 0 |
| `break_crates_p2` | 268 | 0 | 0 | 0 | 0 | 3 | 1 | 0 | 24 | 0 |
| `break_crates_p3` | 268 | 0 | 0 | 0 | 0 | 3 | 1 | 0 | 24 | 0 |
| `break_gradins_box_p1` | 56 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 16 |
| `break_gradins_box_p2` | 108 | 0 | 0 | 0 | 0 | 3 | 1 | 0 | 2 | 40 |
| `break_gradins_box_p3` | 224 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 8 | 36 |
| `break_gradins_box_p4` | 216 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 16 | 84 |
| `break_judges_table_p1` | 48 | 0 | 2 | 2 | 0 | 2 | 0 | 0 | 4 | 24 |
| `break_judges_table_p2` | 732 | 0 | 8 | 6 | 0 | 16 | 3 | 0 | 75 | 195 |
| `break_judges_table_p3` | 248 | 5 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_judges_table_p4` | 248 | 5 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_judges_table_p5` | 248 | 5 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `break_judges_table_p6` | 24 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 12 |
| `break_merch_p1` | 432 | 0 | 4 | 2 | 0 | 11 | 0 | 0 | 40 | 132 |
| `break_merch_p2` | 440 | 0 | 0 | 0 | 0 | 5 | 4 | 0 | 8 | 162 |
| `break_merch_p3` | 40 | 0 | 2 | 1 | 0 | 1 | 0 | 0 | 0 | 14 |
| `break_merch_p4` | 40 | 0 | 2 | 1 | 0 | 1 | 0 | 0 | 0 | 14 |
| `break_nigel_booth_p1` | 708 | 21 | 11 | 32 | 0 | 25 | 1 | 0 | 81 | 294 |
| `break_nigel_booth_p2` | 440 | 4 | 4 | 8 | 0 | 13 | 0 | 0 | 48 | 186 |
| `break_nigel_booth_p3` | 96 | 12 | 4 | 16 | 0 | 4 | 0 | 0 | 0 | 48 |
| `break_nigel_booth_p4` | 704 | 0 | 0 | 0 | 0 | 16 | 0 | 0 | 44 | 126 |
| `break_nigel_booth_p5` | 72 | 0 | 11 | 11 | 0 | 3 | 0 | 0 | 8 | 36 |
| `break_soda_p1` | 60 | 0 | 2 | 2 | 0 | 2 | 3 | 0 | 4 | 24 |
| `break_soda_p2` | 32 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 12 |
| `break_soda_p3` | 24 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 12 |
| `break_soda_p4` | 288 | 0 | 2 | 2 | 0 | 6 | 0 | 0 | 34 | 92 |
| `gradins_box_halo` | 8 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| `move_bleachers` | 2208 | 409 | 10 | 354 | 0 | 92 | 0 | 0 | 280 | 1104 |
| `move_hoop_E` | 1032 | 0 | 2 | 2 | 0 | 25 | 0 | 0 | 71 | 388 |
| `move_hoop_W` | 1032 | 0 | 1 | 1 | 0 | 25 | 0 | 0 | 71 | 388 |
| `move_ladder_gary` | 856 | 0 | 0 | 0 | 0 | 29 | 0 | 0 | 85 | 372 |
| `move_polisher` | 916 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 40 | 286 |
| `move_seesaw` | 312 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 27 | 128 |
| `move_springboard` | 328 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 40 | 146 |
| `phys_ballcart` | 1568 | 24 | 0 | 24 | 0 | 36 | 0 | 0 | 98 | 352 |
| `phys_chair0` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair1` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair2` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair3` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair4` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chair5` | 248 | 4 | 0 | 2 | 0 | 9 | 0 | 0 | 23 | 120 |
| `phys_chaircart` | 968 | 238 | 0 | 140 | 4 | 34 | 0 | 0 | 32 | 433 |
| `phys_pa_nigel` | 816 | 8 | 6 | 14 | 0 | 19 | 4 | 0 | 14 | 264 |
| `phys_trophy` | 960 | 0 | 6 | 4 | 0 | 11 | 0 | 0 | 47 | 226 |
| `phys_wetfloor` | 120 | 0 | 0 | 0 | 0 | 3 | 2 | 0 | 8 | 44 |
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
| `static_stage` | 3464 | 0 | 6 | 6 | 0 | 114 | 1 | 0 | 373 | 0 |
| `static_stage_fans` | 1472 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| `static_terrain` | 1480 | 0 | 5 | 5 | 0 | 740 | 0 | 0 | 0 | 0 |
| `static_wall_dressing` | 6720 | 0 | 13 | 13 | 0 | 291 | 2 | 0 | 1068 | 120 |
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

- `break_chairrow0_p2` : 2 sur 11 composantes ; ex. [11.33, 1.8, 0.39], [11.33, 2.5, 0.39]
- `break_chairrow0_p3` : 1 sur 10 composantes ; ex. [11.33, 1.1, 0.39]
- `break_chairrow1_p2` : 2 sur 11 composantes ; ex. [12.43, 1.8, 0.39], [12.43, 2.5, 0.39]
- `break_chairrow1_p3` : 1 sur 10 composantes ; ex. [12.43, 1.1, 0.39]
- `break_chairrow2_p2` : 2 sur 11 composantes ; ex. [-11.53, -3.3, 0.39], [-11.53, -2.6, 0.39]
- `break_chairrow2_p3` : 1 sur 10 composantes ; ex. [-11.53, -1.9, 0.39]
- `phys_chaircart` : 4 sur 34 composantes ; ex. [-13.3, 7.35, 0.06], [-13.11, 7.0, 0.06], [-12.49, 7.8, 0.06], [-12.3, 7.45, 0.06]
- `static_floor_decals` : 2 sur 92 composantes ; ex. [-12.1, 0.0, 0.01], [12.1, 0.0, 0.01]
- `static_ring_posts` : 5 sur 73 composantes ; ex. [-5.6, -5.95, 1.33], [-5.5, -5.7, 1.33], [-5.4, -5.45, 1.33], [6.5, 6.4, 1.41], [7.7, 4.4, 1.98]
- `static_ring_ropes` : 36 sur 84 composantes ; ex. [-7.7, -3.85, 1.51], [-7.7, -3.85, 1.87], [-7.7, -3.85, 2.21], [-7.7, 0.0, 1.5], [-7.7, 0.0, 1.86], [-7.7, 0.0, 2.2]

## Paires coplanaires entre objets (nombre ; dont avec la coque ; exemple : ecart max en mm, aire en cm2, centre monde)

- `break_nigel_booth_p1` / `break_nigel_booth_p5` : 11 (11 avec la coque) ; ex. 6.74 mm, 702.6 cm2, [11.98, 9.23, 0.44]
- `move_bleachers` / `static_wall_dressing` : 10 (10 avec la coque) ; ex. 10.21 mm, 575.7 cm2, [-12.53, 15.1, 2.21]
- `phys_pa_nigel` / `static_stage` : 6 (6 avec la coque) ; ex. 9.8 mm, 2247.0 cm2, [-8.56, -14.13, 1.24]
- `break_judges_table_p2` / `phys_trophy` : 6 (4 avec la coque) ; ex. 6.91 mm, 43.1 cm2, [0.76, -9.24, 0.95]
- `static_ring_structure` / `static_terrain` : 5 (5 avec la coque) ; ex. 10.65 mm, 692.4 cm2, [-9.93, -7.5, 0.0]
- `break_nigel_booth_p2` / `break_nigel_booth_p3` : 4 (4 avec la coque) ; ex. 5.09 mm, 248.4 cm2, [12.02, 9.81, 2.32]
- `break_soda_p1` / `break_soda_p4` : 2 (2 avec la coque) ; ex. 0.97 mm, 51.6 cm2, [-17.39, -3.36, 0.06]
- `break_merch_p1` / `break_merch_p3` : 2 (1 avec la coque) ; ex. 6.39 mm, 83.2 cm2, [-15.02, -10.78, 0.75]
- `break_merch_p1` / `break_merch_p4` : 2 (1 avec la coque) ; ex. 6.39 mm, 83.2 cm2, [-15.02, -8.82, 0.75]
- `break_judges_table_p1` / `break_judges_table_p2` : 2 (2 avec la coque) ; ex. 2.06 mm, 324.9 cm2, [-0.35, -9.3, 0.74]
- `move_hoop_E` / `static_wall_dressing` : 2 (2 avec la coque) ; ex. 6.55 mm, 1014.5 cm2, [18.69, -0.37, 6.86]
- `move_hoop_W` / `static_wall_dressing` : 1 (1 avec la coque) ; ex. 6.55 mm, 2587.4 cm2, [-18.69, 0.0, 6.86]
