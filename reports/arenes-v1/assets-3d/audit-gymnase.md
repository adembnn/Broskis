# Audit des assets 3D du gymnase de Millbrook (chapitre 1)

Branche `audit/gymnase-assets` (depuis `proto/ar-gymnase`, 4769362). Lecture seule : aucune scène, texture ni script du gymnase n'a été modifié. Rôle de ce document : trouver les défauts, pas en annoncer la fin.

## Résumé

- **64 objets distincts** (9 `break_`, 7 `move_`, 11 `phys_`, 11 `static_` hors murs, 22 panneaux de mur, 4 personnages). 73390 triangles pour la scène, 32946 pour les 4 personnages.
- **42 lignes de défauts : 5 bloquants, 29 laids, 8 mineurs** (tableau plus bas ; une ligne peut regrouper plusieurs objets qui partagent la même cause).
- **Le gymnase v3 n'est pas dans le moteur.** `?map=gym` charge l'ancien gymnase (voir D01 et `gymnase/moteur/moteur-gym-ancien-glb.jpg`). Tout ce qui suit a été jugé dans Blender (EEVEE, caméra du jeu 6,5 m derrière le joueur) ; l'écart avec le moteur n'est donc pas mesurable aujourd'hui, et c'est le premier bloquant.
- L'audit de textures du lot précédent (54 PASS, 0 FAIL) mesure des cases à plat. Il ne dit rien du placement des textures sur les objets ni du contour d'encre : la plupart des défauts ci-dessous lui échappent.

## Planches et preuves

| Fichier | Contenu |
|---|---|
| `gymnase/planche-inventaire.png` | les 64 objets, un rendu isolé 768x768 chacun (vue A), 8 colonnes |
| `gymnase/planche-jeu.png` | 8 vues de jeu (g1 à g8), modèle de la caméra du jeu (`gym3.py`), 1600x900 |
| `gymnase/planche-gros-plans.png` | 22 gros plans à 100 % (c01 à c22) |
| `gymnase/preuves/inventaire/*.jpg` | les 106 rendus isolés (vue A et vue B opposée, 768x768) |
| `gymnase/preuves/jeu/*.jpg` | les 8 vues de jeu en 1600x900 et en 832x384 |
| `gymnase/preuves/gros-plans/*.jpg` | les 22 gros plans en 1600x900 |
| `gymnase/moteur/moteur-gym-ancien-glb.jpg` | capture du moteur (`?map=gym`) : l'ancien gymnase |
| `gymnase/objets.json`, `gymnase/defauts.json` | données brutes (triangles, matériaux, `mass`, `collider`, dimensions) et défauts |

Rejouer : `blender -b --factory-startup --python tools/maps-blender/audit_gym_assets.py -- inv|game|close` (Blender 5.0), puis `python tools/maps-blender/audit_gym_planche.py globale`. Les caméras de jeu sont celles de `gym3.py` (combat1 à combat4 : g1 à g4) plus quatre vues ajoutées (g5 ouest, g6 ring côté sud, g7 gradins nord, g8 coin du ring). Les PNG bruts sont régénérables et ne sont pas versionnés.

## Limites de cet audit

- Rendu Blender, pas moteur : pas de MSAA ni de mipmaps du moteur, pas de test de z-fighting en profondeur 24 bits. Les lignes noires coplanaires listées sont des indices (faces à moins de 12 mm) à confirmer dans le moteur.
- Les gros plans c08, c11, c13, c15 à c22 ont été regardés en planche 2x2 à 50 % ; les 100 % ont servi pour c01 à c07, c09, c10, c12 et c14, toutes les vues de jeu et tous les rendus isolés. Deux gros plans mal cadrés (c07 passe à travers les cordes, c21 est dans un pilier) n'apportent rien de plus.
- Les causes sont des hypothèses lues dans le code (`gym3.py`, `gym3_props.py`, `gym3_hull.py`), non vérifiées en modifiant la scène.

## Inventaire des 64 objets

`mass` et `collider` sont les propriétés personnalisées de l'objet Blender (`-` : aucune). « Parts » = nombre de maillages dans le groupe (coques d'encre séparées pour les personnages). Triangles après modificateurs, contour d'encre inclus.

| # | Objet | Préfixe | Triangles | Parts | Matériaux (image) | mass | collider | Dimensions (m) |
|---|---|---|---|---|---|---|---|---|
| 00 | `break_chairrow0` | break | 1064 | 1 | M_props(props.png) | 16.0 | box | 0.69x2.73x1.2 |
| 01 | `break_chairrow1` | break | 1064 | 1 | M_props(props.png) | 16.0 | box | 0.69x2.73x1.2 |
| 02 | `break_chairrow2` | break | 1064 | 1 | M_props(props.png) | 16.0 | box | 0.69x2.73x1.2 |
| 03 | `break_crates` | break | 1064 | 1 | M_props(props.png); M_decals(decals.png) | 60.0 | box | 1.6x0.92x1.0 |
| 04 | `break_gradins_box` | break | 488 | 1 | M_props(props.png); M_glow_warm(emissif) | 30.0 | box | 1.08x0.63x2.26 |
| 05 | `break_judges_table` | break | 1428 | 1 | M_props(props.png); M_terrain(terrain.png) | 90.0 | box | 1.6x2.85x1.12 |
| 06 | `break_merch` | break | 1452 | 1 | M_props(props.png); M_terrain(terrain.png) | 70.0 | box | 0.86x2.11x1.88 |
| 07 | `break_nigel_booth` | break | 1708 | 1 | M_props(props.png); M_glow_warm(emissif); M_decals(decals.png) | 120.0 | box | 1.05x2.34x2.4 |
| 08 | `break_soda` | break | 1000 | 1 | M_props(props.png); M_decals(decals.png) | 130.0 | box | 1.42x1.21x2.17 |
| 09 | `move_bleachers` | move | 4556 | 2 | M_props(props.png); M_decals(decals.png) | 9000.0 | box | 32.15x4.69x3.29 |
| 10 | `move_hoop_E` | move | 664 | 1 | M_props(props.png) | 180.0 | box | 2.02x1.87x1.27 |
| 11 | `move_hoop_W` | move | 664 | 1 | M_props(props.png) | 180.0 | box | 2.02x1.87x1.27 |
| 12 | `move_ladder_gary` | move | 800 | 1 | M_props(props.png) | 9.0 | box | 1.25x0.75x2.48 |
| 13 | `move_polisher` | move | 656 | 1 | M_props(props.png) | 45.0 | cylinder | 1.7x1.55x1.43 |
| 14 | `move_seesaw` | move | 1000 | 1 | M_props(props.png) | 35.0 | box | 0.46x2.72x0.62 |
| 15 | `move_springboard` | move | 1144 | 1 | M_props(props.png) | 60.0 | box | 2.01x1.06x0.66 |
| 16 | `phys_ballcart` | phys | 1864 | 1 | M_props(props.png) | 40.0 | box | 1.76x0.79x1.55 |
| 17 | `phys_chair0` | phys | 248 | 1 | M_props(props.png) | 3.5 | box | 0.69x0.62x1.2 |
| 18 | `phys_chair1` | phys | 248 | 1 | M_props(props.png) | 3.5 | box | 0.69x0.62x1.2 |
| 19 | `phys_chair2` | phys | 248 | 1 | M_props(props.png) | 3.5 | box | 0.69x0.62x1.2 |
| 20 | `phys_chair3` | phys | 248 | 1 | M_props(props.png) | 3.5 | box | 0.69x0.62x1.2 |
| 21 | `phys_chair4` | phys | 248 | 1 | M_props(props.png) | 3.5 | box | 0.69x0.62x1.2 |
| 22 | `phys_chair5` | phys | 248 | 1 | M_props(props.png) | 3.5 | box | 0.69x0.62x1.2 |
| 23 | `phys_chaircart` | phys | 968 | 1 | M_props(props.png) | 55.0 | box | 1.18x0.66x1.63 |
| 24 | `phys_pa_nigel` | phys | 728 | 1 | M_props(props.png) | 26.0 | box | 0.61x1.64x1.54 |
| 25 | `phys_trophy` | phys | 600 | 1 | M_props(props.png) | 1.2 | cylinder | 0.95x0.6x1.31 |
| 26 | `phys_wetfloor` | phys | 104 | 1 | M_props(props.png) | 1.5 | box | 0.45x0.34x0.68 |
| 27 | `static_ceiling` | static | 12 | 1 | M_props(props.png) | 0.0 | none | 37.6x32.0x0.1 |
| 28 | `static_floor_decals` | static | 246 | 1 | M_terrain(terrain.png); M_decals(decals.png) | 0.0 | none | 35.16x24.85x1.21 |
| 29 | `static_ring_posts` | static | 8224 | 1 | M_props(props.png); M_glow_white(emissif) | 0.0 | cylinder | 16.74x16.66x2.96 |
| 30 | `static_ring_rig` | static | 5128 | 1 | M_props(props.png); M_glow_lens(emissif) | 0.0 | none | 19.77x19.76x3.81 |
| 31 | `static_ring_ropes` | static | 2112 | 1 | M_props(props.png) | 0.0 | elastic | 15.63x15.62x0.99 |
| 32 | `static_ring_structure` | static | 5248 | 1 | M_terrain(terrain.png); M_props(props.png); M_decals(decals.png) | 0.0 | box | 19.77x16.62x1.91 |
| 33 | `static_roof` | static | 5744 | 1 | M_props(props.png); M_glow_white(emissif); M_glow_flick(emissif) | 0.0 | none | 37.04x31.43x2.93 |
| 34 | `static_set_dressing` | static | 10360 | 1 | M_props(props.png); M_decals(decals.png); M_glow_lens(emissif) | 0.0 | none | 38.22x31.89x8.88 |
| 35 | `static_stage` | static | 3044 | 1 | M_props(props.png); M_terrain(terrain.png); M_decals(decals.png); M_glow_warm(emissif) | 0.0 | box | 22.46x2.92x6.66 |
| 36 | `static_terrain` | static | 1600 | 1 | M_terrain(terrain.png); M_props(props.png) | 0.0 | box | 37.6x32.0x1.2 |
| 37 | `static_wall_dressing` | static | 3640 | 1 | M_props(props.png); M_terrain(terrain.png); M_decals(decals.png) | 0.0 | box | 38.74x33.14x9.04 |
| 38 | `static_wallpanel_E0..W4 (22 panneaux E0-E4, N0-N5, S0-S5, W0-W4)` | static | 112 x 22 = 2464 | 1 | M_terrain(terrain.png) | 0.0 | box | 0.0x6.4x7.8 |
| 60 | `perso_hero_knight` | perso | 8464 | 14 | texture KayKit teintée + M_ink | - | - | 0.47x0.31x0.55 |
| 61 | `perso_bot_rogue` | perso | 8010 | 14 | texture KayKit teintée + M_ink | - | - | 0.49x0.29x0.47 |
| 62 | `perso_bot_barbarian` | perso | 8246 | 14 | texture KayKit teintée + M_ink | - | - | 0.6x0.42x0.81 |
| 63 | `perso_bot_mage` | perso | 8226 | 14 | texture KayKit teintée + M_ink | - | - | 0.45x0.27x0.5 |

Constats d'inventaire :
- Les 22 panneaux de mur n'ont qu'un matériau (`terrain.png`) et 112 triangles chacun ; aucun n'a de contour.
- Aucun matériau sans image hors émissifs et contour ; 3 feuilles de texture 1024 (`terrain`, `props`, `decals`).
- Tous les `break_` sont un seul maillage : voir D38.
- Les 4 personnages utilisent chacun une texture KayKit teintée, avec une coque d'encre séparée par pièce.

## Revérification des défauts que le lot précédent déclarait réglés

| Défaut déclaré | Ce qu'on voit à 100 % |
|---|---|
| Contour d'encre des personnages hérissé | Encore visible : éclats aux manches, mains, genoux et ceinture (D04). Le gros morceau détaché du torse a disparu. |
| Ballons en mosaïque de carrés | La mosaïque a disparu ; restent 3 bandes de ton dures et une silhouette à pans (D10). |
| Patchwork de teintes sur les props | Non revu sur les chaises, caisses, tapis, coussins : teintes unies par face. Des coutures et une facette diagonale subsistent sur les chaises (D22). |
| Plafond en patchwork | Disparu : aplat marine, sans rien d'autre (D15). |
| Décrochements entre planches des gradins | Non revu à l'inventaire ; lignes noires parasites sur la scène (D14). |
| Trait jaune au milieu du corps des fans | Non revu ; bâtons visibles de dos seulement. |
| Bords de cartons en pointillé | Le pointillé a disparu ; les bords sont crénelés d'un pixel et les petits objets (drapeau) pixelisés (D07). |
| Z-fighting des décalques | Non testable dans Blender ; des lignes noires coplanaires restent visibles (D11, D12, D14, D28, D37) ; non testé dans le moteur. |
| Parquet en patchwork | Disparu ; reste un aplat régulier (D21). |
| Contraste héros/parquet | Non remesuré ici ; le héros orange vif ressort sur le parquet crème et l'étoile bleue, mais pas les bots bleus sur l'étoile (D03). |
| Bas de cape en dents de scie | Toujours là (déclaré non retouché, D05). |
| Combat 2 : saturation 34 % | Remesuré : 33,6 % sur la même vue (g2_est), 35,7 % sur g5 (D39). |

## Défauts, objet par objet

Gravité : **bloquant** = empêche de publier, ou le jeu ne peut pas fonctionner comme décidé ; **laid** = visible à 100 % ou en jeu et à reprendre avant le store ; **mineur** = visible seulement de près. « Fichier à toucher » : source Blender de l'objet (chemins relatifs au dépôt, numéros de ligne indicatifs). « Preuve » : image dans `gymnase/preuves/` (ou `moteur/`).

| Id | Objet(s) | Défaut | Cause probable | Gravité | Fichier à toucher | Preuve |
|---|---|---|---|---|---|---|
| D01 | tout le gymnase | Le gymnase v3 n'est pas dans le moteur. `?map=gym` charge `public/assets/arenas/gym.glb` (dernier commit 62ea442 / 5835468, 27 oct.), c'est l'ancien gymnase (ring rouge et blanc, murs bruns, fans blancs en bloc) : aucune capture moteur de la v3 n'existe, donc mipmaps, MSAA, collisions, appels de dessin et z-fighting restent non mesurés. | `export_gym.py` lit `gym.blend` / `gym-mcp-copy-2026-10-27.blend`, jamais la scène bâtie par `gym3.py` (matériaux image, atlas gym3-tex). | bloquant | `tools/maps-blender/export_gym.py, public/assets/arenas/gym.glb` | moteur/moteur-gym-ancien-glb.jpg |
| D02 | perso_hero_knight | Le héros n'est pas The Local Kid : c'est le chevalier KayKit repeint (blouson orange, cheveux crème), sans masque de catch ni sweat rouge. Rendu côté lumière (251,97,18) = orange vif, loin du vermillon #AF430B (côté ombre 179,70,14). | Personnage générique du pack, teinté ; lumière du héros (`hero_key`) trop forte sur un albédo AF430B. | laid | `tools/maps-blender/char_lib.py, tools/maps-blender/gym3.py (main)` | gros-plans/c01, c02 ; jeu/g1 |
| D03 | perso_bot_rogue, _barbarian, _mage | Les 3 bots sont 3 bleus voisins (#1F78C8, #2B3A9E, #0A5C99) sur une étoile de ring bleue : ils se fondent dans le décor et ne se distinguent pas entre eux. Aucun signe de type : pas d'arme tenue en grand, le Heavy n'a pas de bouclier donc pas de liseré clair, pas de Lobber. | Teintes choisies pour le contraste avec le parquet, pas avec l'étoile ; décisions #14 / #15 (type = arme + proportions) non appliquées ; option B des bots (gris par type) ne vaut que pour le chapitre 2 : couleurs du gymnase non décidées. | bloquant | `tools/maps-blender/char_lib.py, tools/maps-blender/gym3.py` | gros-plans/c03 ; jeu/g1 |
| D04 | 4 persos | Contour d'encre hérissé : éclats et pointes aux manches, mains, genoux, ceinture ; la coque se brise dans chaque pli. Le contour manque sur la cape. | `weld_hull` soude par position puis repousse le long de normales lissées : les plis étroits du KayKit croisent la coque ; la cape est un plan unique (pas de volume à gonfler). | laid | `tools/maps-blender/gym3_hull.py, tools/maps-blender/char_lib.py` | inventaire/60-63 ; gros-plans/c01-c03 |
| D05 | 4 persos | Bas de cape en dents de scie (géométrie d'origine), éclats de cape détachés visibles de profil. | Plan déchiqueté du pack, non retouché (déclaré non retouché au lot précédent). | laid | `tools/maps-blender/char_lib.py` | inventaire/60-63 ; gros-plans/c01 |
| D06 | perso_hero_knight, perso_bot_barbarian | Torse et jambes froissés : facettes et plis bruités, lumière qui accroche des arêtes sans logique. | Maillage 8 000 tris à normales lissées sur plis bas poly, texture teinte KayKit d'origine. | laid | `tools/maps-blender/char_lib.py` | gros-plans/c02, c03 |
| D07 | move_bleachers (fans_cardboard) | Bords des cartons crénelés d'un pixel à 100 %, drapeau et pancartes pixelisés en gros plan ; vus de côté, les cartons disparaissent (épaisseur nulle) ; 44 cartons sur 6 poses seulement, répétition visible. | Décalques alpha-clip sans anticrénelage sur plan sans épaisseur ; 6 cases `cut_a..f`. | laid | `tools/maps-blender/gym3_props.py (build_fans, l.292) ; tools/maps-blender/gym3_tex.py` | gros-plans/c04 ; jeu/g7 |
| D08 | move_bleachers (fans) | Cône ou triangle beige collé sur le visage de plusieurs fans (se lit comme un bec) ; en vue de dos, panneau marine plein derrière les cartons (origine non établie). | Accessoire (cornet / drapeau) dessiné par-dessus le visage dans la case de découpe ; à vérifier. | laid | `tools/maps-blender/gym3_tex.py (cases cut_*)` | gros-plans/c04 ; inventaire/09_move_bleachers_B |
| D09 | move_bleachers, static_stage | Pied des cartons coupé par la planche de gradin ou de la scène : corps enterrés. | Hauteur de siège calculée (`seat()`) sans marge pour la planche ; scène plus haute que le point d'ancrage. | mineur | `tools/maps-blender/gym3_props.py` | gros-plans/c09 |
| D10 | static_ring_posts | Ballons : 3 bandes de ton dures par ballon (haut, côté, bas), silhouette à pans à 14 x 9 segments ; une tige blanche perce le ballon blanc par dessous ; ils occupent la moitié de l'écran quand la caméra passe près d'un coin. | `_uv_flat` : un ton par orientation de face, sans dégradé ; sphères trop peu segmentées ; tige plus longue que la distance au centre. | laid | `tools/maps-blender/gym3_props.py (_uv_flat l.17), tools/maps-blender/gym3.py (build_ring l.200)` | inventaire/29 ; jeu/g6, g7, g8 |
| D11 | static_ring_posts | Coussins de poteau : 3 blocs séparés par des jours, arêtes en marches ; croix de lignes noires coplanaires au pied du poteau. | Boîtes empilées au lieu d'un volume ; coque d'encre de deux objets qui se recouvrent à 0 mm. | laid | `tools/maps-blender/gym3.py (build_ring)` | gros-plans/c05 |
| D12 | static_ring_structure | Tablier : arêtes à encoches (marches de biseau), fines lignes noires coplanaires le long du bord et près des marches, jupe marine sans détail, bannière « CRANKSHAFT WRESTLING » coupée par le coin et par la marche, lettres crénelées. | Biseau à 1 segment sur objet fusionné, décalques à moins de 12 mm des faces, texte rastérisé sans suréchantillonnage suffisant. | laid | `tools/maps-blender/gym3.py (build_ring), tools/maps-blender/gym3_tex.py` | gros-plans/c05, c06 |
| D13 | static_ring_ropes | Cordes à facettes, joints en chevrons à chaque segment, aucun contour sauf un liseré sombre dessous, aucune attache sur les poteaux, boucle grise plate en bloc ; la corde du premier plan coupe le bas de l'écran (g1). | Tubes à 6 pans sans lissage ni encre ; segments non joints ; contour à 0,02 sur un objet de 15 m. | laid | `tools/maps-blender/gym3.py (l.274)` | inventaire/31 ; gros-plans/c06, c07 ; jeu/g1 |
| D14 | static_stage | Rideau d'un seul plan avec joints sombres et rayures cisaillées (pas de plis malgré le rapport) ; planches de scène avec plusieurs lignes noires parasites ; façade verte sans contour ni détail. | Plan texturé ; décalques de planche superposés à moins de 20 mm ; façade en aplat de case. | laid | `tools/maps-blender/gym3.py (build_stage l.278)` | inventaire/35 ; gros-plans/c09 ; jeu/g4 |
| D15 | static_ceiling | Un seul aplat marine (12 tris), aucun motif : contredit la règle « tout a une texture ». | Choix du lot précédent (« un seul aplat marine, sans tuilage ») pour supprimer le patchwork. | laid | `tools/maps-blender/gym3.py (build_roof l.318)` | inventaire/27 ; gros-plans/c13 |
| D16 | static_ring_rig, static_roof | Éclats parasites sur la ferme (fragments verts, orange, gris, une tige qui dépasse) ; lentilles et néons en blanc saturé plat sans halo ; poutres sans contour. | Pièces de projecteur (accessoires de la structure) mal rattachées ; émissifs à 2,2-2,6. | laid | `tools/maps-blender/gym3.py (build_rig l.343, build_roof)` | inventaire/30, 33 ; gros-plans/c13 |
| D17 | static_wallpanel_* (22) | Chaque panneau est un plan unique sans épaisseur ni arête ni contour ; briques à petits modules et joints gris fins, motif proche du seuil cartoon (non mesuré à l'échelle du moteur) ; aucune variation entre les 22. | `build_wall_panels` (plan, 112 tris) ; texture terrain `brick`. | mineur | `tools/maps-blender/gym3.py (l.150), tools/maps-blender/gym3_tex.py` | inventaire/38-59 ; gros-plans/c15 |
| D18 | static_wall_dressing | Plinthes vertes isolées et espacées, flottantes ; dos des portes et du panneau de sortie en cube uni ; piliers sans détail. | Coffrets posés par `Acc` à intervalle sans jonction ; pas de face arrière. | mineur | `tools/maps-blender/gym3.py (build_wall_dressing l.167)` | inventaire/37 ; gros-plans/c15 |
| D19 | static_set_dressing | Fresque de l'ours pixelisée (bords en escalier à 100 %), fond gris plat, croisillon de fenêtre superposé à l'ours ; écrans bleus avec rectangles gris flous ; cordon = fil brun à coudes sur poteaux minuscules, illisible à 832x384 ; guirlande de fanions sans épaisseur. | Décalques de grande taille en basse résolution (feuille 1024) ; fil en `tube` à 3 segments. | laid | `tools/maps-blender/gym3.py (build_set_dressing l.370), tools/maps-blender/gym3_tex.py` | inventaire/34 ; gros-plans/c10 ; jeu/g7 |
| D20 | static_floor_decals | Cercles et étoiles au sol à bord poilu et crénelé, fantômes translucides superposés dans un disque, cercle de raquette en polygone à coudes, lignes blanches doublées ou brisées, bandes noir et jaune qui moirent en perspective. | Décalques dessinés à 4x puis réduits dans une case trop petite ; décalques à 16-28 mm empilés ; pas d'anisotropie. | laid | `tools/maps-blender/gym3_tex.py (decals), tools/maps-blender/gym3.py (build_terrain l.97)` | gros-plans/c14 ; jeu/g3, g7 |
| D21 | static_terrain | Parquet : planches régulières mais aplat sans variation ni vernis lisible ; l'étoile et les motifs flottent sans lien aux planches. | Une seule variante de texture, par choix. | mineur | `tools/maps-blender/gym3_tex.py` | inventaire/36 |
| D22 | phys_chair0..5, break_chairrow0..2 | Dossier à facette diagonale sombre (quad non plan), coutures sur l'assise, croisillons en noeud papillon, encoches de coque au bas des pieds, pièce jaune qui dépasse sous l'assise ; 6 chaises identiques et 3 rangées identiques. | `chair_geom` : dossier incliné de `back_lean` sans triangulation plane ; croisillons coupés à l'arête des pieds ; aucune variation de seed. | laid | `tools/maps-blender/gym3_props.py (chair_geom l.79)` | inventaire/17-22, 00-02 ; gros-plans/c19 |
| D23 | phys_chaircart | La pile de chaises se lit comme une pile de plateaux sans pieds, dossier plat cyan. | Plaques empilées au lieu de chaises pliées. | laid | `tools/maps-blender/gym3_props.py (chair_cart l.157)` | inventaire/23 ; jeu/g3 |
| D24 | phys_ballcart | Balles en polyèdres à 8 pans non lissés (contredit les sphères 14 x 9 du lot précédent) ; un objet à bande bleue « lunettes » sur la balle du haut ; barres en coque épaisse. | Les balles du chariot n'utilisent pas la sphère lissée des ballons. | laid | `tools/maps-blender/gym3_props.py (ball_cart l.137)` | inventaire/16 ; gros-plans/c16 |
| D25 | break_judges_table | Papiers en zigzag, cloche minuscule, liseré jaune de la jupe décalé, coins verts qui dépassent. | Décalques et petites boîtes < 3 cm sous le seuil de lisibilité. | laid | `tools/maps-blender/gym3_props.py (judges_table l.103)` | inventaire/05 |
| D26 | phys_trophy | Poignées doublées dont la coque d'encre bave sur la coupe, bord de coupe dentelé. | Tores à 14 segments + coque à 2x l'épaisseur (`k=2.0`). | laid | `tools/maps-blender/gym3_props.py (trophy l.124), tools/maps-blender/gym3.py (l.492)` | inventaire/25 |
| D27 | phys_wetfloor | Panneau « wet floor » : deux lattes jaunes sans face, sans texte, charnière cyan : illisible, invisible à 832x384, 104 tris. | Pas de plaque ni de décalque d'avertissement. | bloquant | `tools/maps-blender/gym3_props.py (wetfloor l.218)` | inventaire/26 ; gros-plans/c14 ; jeu/g5 |
| D28 | break_nigel_booth | Parties flottantes : perche à ampoules détachée du stand, ampoules blanches sans fil, canopée en zigzag sans montant ; affiche « SOLD OUT 14/14 » coupée par le plateau (le mot « TONIGHT » est rogné) ; traits noirs verticaux sur les caisses ; octogone turquoise (cloche) grossier. | Pièces posées sans support ; affiche plus haute que l'espace sous le plateau ; coque d'encre de caisses jointives. | bloquant | `tools/maps-blender/gym3_props.py (nigel_booth l.368)` | inventaire/07 ; gros-plans/c12 |
| D29 | break_merch | T-shirts en éclats facettés illisibles ; pointes noires sur le plateau (coque d'encre qui traverse) ; jupe verte en plan. | Vêtements modélisés en 4 sommets froissés ; coque sur plateau fin. | laid | `tools/maps-blender/gym3_props.py (merch_stall l.345)` | inventaire/06 ; gros-plans/c11 |
| D30 | break_soda | Trois faces grises sans détail ; filet noir en haut ; canettes minuscules. | Seule la face avant porte un décalque. | mineur | `tools/maps-blender/gym3_props.py (soda_machine l.173)` | inventaire/08 ; gros-plans/c18 |
| D31 | break_crates | Filet noir sur les arêtes, deux caisses qui se pénètrent, décalque minuscule. | Empilement par angle aléatoire. | mineur | `tools/maps-blender/gym3_props.py (crates l.187)` | inventaire/03 |
| D32 | break_gradins_box | Câble bleu qui traverse le mât et finit dans le vide ; ampoule en blanc saturé. | Tube posé sans extrémité. | laid | `tools/maps-blender/gym3_props.py (control_post l.322)` | inventaire/04 ; gros-plans/c20 |
| D33 | phys_pa_nigel | Enceintes aux flancs et au dos unis ; deux boutons seulement. | Peu de détail. | mineur | `tools/maps-blender/gym3_props.py (pa_stack l.334)` | inventaire/24 |
| D34 | move_hoop_E, move_hoop_W | Paniers suspendus à l'envers : panneau à plat, filet dessous, bras en l'air, fil fin vers le mur : on lit une table et une chaise. | `tilt=1.15` rad (66 degrés) : « relevé », panneau face au sol. | laid | `tools/maps-blender/gym3_props.py (hoop l.242)` | inventaire/10, 11 ; gros-plans/c10 |
| D35 | move_ladder_gary | Barreaux réduits à des cales triangulaires d'un seul côté ; dalle jaune du seau qui coule le long du montant ; chiffon et pinceau détachés. | Pièces du plateau décalées de la jambe. | laid | `tools/maps-blender/gym3_props.py (janitor_ladder l.201)` | inventaire/12 |
| D36 | move_polisher | Câble en boîtes segmentées avec éclats blancs aux coudes, qui traverse la poignée. | Tube à 4 segments avec coque soudée aux coudes. | laid | `tools/maps-blender/gym3_props.py (polisher l.228)` | inventaire/13 |
| D37 | move_seesaw, move_springboard | Liseré cyan et trait noir parasites sur la planche, filets noirs sur les tranches des tapis. | Faces coplanaires. | mineur | `tools/maps-blender/gym3_props.py (seesaw l.387, springboard l.395)` | inventaire/14, 15 |
| D38 | break_* (9), phys_chair0..5, move_bleachers | Aucun objet `break_` n'a de morceaux ni d'état cassé (un maillage chacun) : la règle « ce qui casse reste cassé » n'a pas d'assets. `move_bleachers` : 32 m en un seul collider boîte, masse 9 000. | Aucun lot de fragments ; collider unique. | bloquant | `tools/maps-blender/gym3.py (build_props l.465), gym3_props.py` | objets.json |
| D39 | combat 2 et 5 | Saturation moyenne 33,6 % (jeu/g2_est, même vue que combat2_est du lot précédent, cible 40 %) et 35,7 % (g5_ouest) ; g3 39,1 %. Parquet crème et piste aqua pâles. | Piste claire pour le contraste ; parquet à faible chroma. | laid | `tools/maps-blender/gym3_tex.py, tools/maps-blender/gym3.py (lumières l.450)` | jeu/g2, g5 |
| D40 | décor opaque | Des objets masquent le héros ou le bot : rangée de chaises devant le héros (g5), marches du ring devant le bot, ballons géants au premier plan (g6, g8), corde en bas d'écran (g1). Aucun fondu entre la caméra et les combattants. | Pas d'estompe des objets proches de la caméra ; ballons et chaises à hauteur de tête. | laid | `src/scene/ (caméra, moteur) ; tools/maps-blender/gym3.py` | jeu/g1, g5, g6, g8 |
| D41 | ensemble | Épaisseur d'encre incohérente : épaisse sur les chaises et les persos, fine sur les cordes et le tablier, absente sur les murs, la scène et le plafond. | Paramètre `outline` choisi objet par objet (0 à 0,02). | laid | `tools/maps-blender/gym3.py, tools/maps-blender/gym3_props.py` | jeu/g1-g8 |
| D42 | objets minces | À 832x384 le cordon, la boucle des cordes, le wet floor et les petits décalques disparaissent ; les bots mesurent environ 70 px de haut. | Épaisseurs < 3 px à cette taille. | laid | `voir lignes Mobilier et Salle` | jeu/g3_couloir_832x384 |

## Découpage en lots disjoints

Contrainte : `gym3.py` (667 lignes), `gym3_props.py` (441) et `gym3_tex.py` (452) concentrent presque tout ; deux agents ne peuvent pas les éditer en même temps. Il faut donc un lot 0 mécanique (découper sans changer le résultat), puis des lots qui ne touchent chacun que leurs fichiers.

### Lot 0 : découper les trois fichiers monolithiques et poser les contrôles (à faire en premier, un agent)

Livrable : `gym3_props.py` scindé par famille (`gym3_props_chaises.py`, `_mobilier.py`, `_mobiles.py`, `_fans.py`, `_ring.py`), `gym3.py` scindé par zone (`gym3_salle.py` pour terrain, murs, scène, toit, ferme, décor ; `gym3_ring.py`), `gym3_tex.py` scindé par feuille (`gym3_tex_terrain.py`, `_props.py`, `_decals.py`), sans changement de comportement ; plus `gym3_checks.py` : faces coplanaires à moins de 12 mm (z-fighting), pièces flottantes (composantes sans contact avec une autre à moins de 1 mm), pointes de coque d'encre (sommet de coque à plus de 2x l'épaisseur de son sommet source), facettes (angle dièdre > 60 degrés sur surface lissée), triangles par objet.
Preuve : `blender -b --factory-startup --python tools/maps-blender/gym3.py -- 1 --fast` produit exactement les mêmes triangles par objet qu'avant (`reports/arenes-v1/assets-3d/gymnase/objets.json`, comparaison de `tris_total` sur 64 groupes) ; `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py` écrit un rapport chiffré par objet (valeurs de départ = ce tableau).
Ne fait pas : aucune correction visuelle.

### Lots parallèles (après le lot 0, un worktree chacun)

| Lot | Défauts | Fichiers possédés (seuls fichiers qu'il édite) | Preuve que c'est fini |
|---|---|---|---|
| A. Personnages | D02-D06 | `char_lib.py`, `gym3_hull.py`, nouveaux `gym3_persos_*.py`, `public/assets/` (modèles) | `gym3_checks.py` : 0 pointe de coque sur les 4 persos ; rendu `audit_gym_assets.py -- close` c01-c03 ouvert à 100 % ; contraste héros / bots / étoile du ring ≥ 3:1 en normal et en deutéranopie (`gym3_mesures.py`) ; décision d'Adem sur les couleurs de bots du gymnase **avant** de peindre |
| B. Fans et gradins | D07-D09 | `gym3_props_fans.py`, bloc gradins de `gym3_props_ring.py` | c04 et g7 à 100 % ; `gym3_checks.py` : cartons avec épaisseur et sans pièce enterrée ; 12 poses ou plus (compte dans `defauts.json`) |
| C. Ring | D10-D13 | `gym3_ring.py` | `gym3_checks.py` : 0 face coplanaire dans le ring ; inventaire 29-32 et c05, c06 à 100 % |
| D. Salle : scène, décor, ferme, plafond | D14-D16, D19 (géométrie) | `gym3_salle.py` (blocs scène, toit, ferme, décor) | `gym3_checks.py` : 0 pièce flottante, 0 face coplanaire ; inventaire 27, 30, 33-35 ; c09, c10, c13 |
| E. Murs | D17-D18 | `gym3_salle.py` (blocs murs et plinthes) **ou** nouveau `gym3_murs.py` | inventaire 37-59 ; c15 ; panneaux avec épaisseur (`dimensions` dans `objets.json` : 3e valeur non nulle) |
| F. Textures et décalques | D19 (fresque), D20, D21, D39 | `gym3_tex_decals.py`, `gym3_tex_terrain.py`, `gym3-tex/` | `python tools/maps-blender/gym3_audit.py` : 0 FAIL ; nouvelle mesure de crénelage des bords (script à écrire dans ce lot, seuil fixé avant) ; c14 à 100 % ; saturation moyenne ≥ 40 % sur g2 et g5 |
| G. Chaises et chariots | D22-D23 | `gym3_props_chaises.py` | inventaire 00-02, 17-23 ; `gym3_checks.py` : dossier plan (0 facette diagonale) ; variantes de chaise ≥ 3 |
| H. Mobilier de plateau | D24-D33 | `gym3_props_mobilier.py` | inventaire 03-08, 16, 24-26 ; `gym3_checks.py` : 0 pièce flottante sur `break_nigel_booth` ; texte et affiche entiers sur c12 ; wet floor lisible à 832x384 (g5_832x384) |
| I. Objets mobiles | D34-D37 | `gym3_props_mobiles.py` | inventaire 09-15 ; panier lisible dans c10 ; `gym3_checks.py` : 0 pièce flottante |
| J. Casse et physique | D38 | nouveau `gym3_casse.py`, bloc `build_props` | `objets.json` : chaque `break_` a ≥ 3 morceaux et un état cassé, `mass` et `collider` présents ; collider de gradins en plusieurs boîtes |
| K. Export et moteur | D01, D40, D42 | `export_gym.py` (ou nouveau `export_gym3.py`), `public/assets/arenas/gym.glb`, `src/scene/maps/`, `src/scene/` (caméra) | `node tools/audit_gym_moteur.mjs <dossier>` (WebGL réel : lancer dans le navigateur du pane ou sur machine à GPU ; le Chromium sans tête de Playwright donne un contexte WebGL perdu avec ANGLE par défaut, et une capture en plus de 30 s avec SwiftShader ; la capture jointe vient du navigateur du pane) : `gameState.phase === 'fight'` et `mapId === 'gym'`, 8 captures moteur ouvertes à 100 % et comparées aux 8 rendus Blender ; appels de dessin ≤ 60 ; fondu des objets entre caméra et combattants |

Transversal : D41 (épaisseur d'encre incohérente) n'a pas de lot dédié ; une épaisseur par famille d'objet est à fixer avec Adem (direction artistique), puis chaque lot l'applique à ses objets.

Ordre : 0, puis A-K en parallèle (les lots J et K lisent le résultat des autres : J après G, H, I ; K en dernier pour la validation moteur, mais son export peut démarrer tout de suite avec la scène actuelle pour mesurer l'écart). Chaque lot ouvre ses rendus à 100 % et liste les défauts restants avant de conclure ; un `PASS` de script ne tient pas lieu de validation.

### Décisions qui reviennent à Adem avant de lancer

1. Couleurs des bots du chapitre 1 : l'option B (gris par type) vaut pour la piscine ; le gymnase n'a rien de décidé (D03). Recommandation : même échelle de valeur, avec un liseré clair différent pour chaque type.
2. Héros dans le gymnase : modèle The Local Kid (fiche #12) dès maintenant ou chevalier KayKit provisoire (D02). Recommandation : attendre le modèle, ne pas polir le chevalier.
3. Panier de basket : relevé (actuel, mais illisible) ou abaissé au repos (D34). Recommandation : abaissé, relevé seulement quand il bouge.
