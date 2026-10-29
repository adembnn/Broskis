# Audit des assets 3D de la piscine (fiche #13, chapitre 2)
Branche `audit/piscine-assets`, base = `proto/ar-integration-piscine` (fcf51cc). **Rôle : trouver, rien corriger.** Aucune correction n'est faite ni annoncée ici.
Date : 2026-10-29. Aucun appel payant, aucun `.env` lu, rien fusionné dans `main`.

## 1. Ce qui a été regardé
- `public/assets/arenas/pool.glb` tel que le moteur le charge : 193 nœuds, **133 maillages uniques**, 70 562 triangles (instances comptées), 11 feuilles de texture WebP. Inventaire : `inventaire.json` (script `tools/arenes/audit-piscine-inventaire.mjs`).
- **Rendus isolés 768×768** (Blender 5.0 headless, import du `.glb` exporté, pas de la scène source ; encre = noir plat à faces avant masquées comme `glbArena.ts`) : 2 vues par maillage, 3 pour les pièces longues, dans `rendus-isoles/` (321 images JPEG q88) ; persos et armes dans `rendus-isoles-persos-armes/` (24 images). Éclairage neutre : ce n'est PAS le rendu du jeu.
- **Captures du vrai moteur** (`?map=pool`, Chromium/Playwright, caméra libre posée devant l'objet, HUD et combattants masqués) : `rendus-moteur/832x384/` (137 images) et `rendus-moteur/1600x900/` (voir « Limites »). Plus les combattants Knight/Rogue et les 8 armes 3D en main.
- **Fiches** (`_fiches/fiche-NN.jpg`) : isolé + moteur 832×384 + 2ᵉ vue + infos, 2 objets par image ; **planches d'inventaire** `planche-inventaire-p01..p04.jpg` (145 objets en vignettes).
- Les images ont été ouvertes une par une (fiches à 100 %, vignettes de contrôle et recadrages à 100 % pour les contours). Les valeurs « % sommets doublés » viennent du fichier, ce sont des **indices**, pas des verdicts.

**Limites, dites franchement.** (1) **Captures moteur à 1600×900 incomplètes : 61 images sur 137 attendues** (manquent notamment 123 toy_duck, 127 toy_whale, 130 GULLY et le reste du décor et des accessoires) : à cette taille le contexte WebGL se perd après quelques prises (page blanche, « Unable to capture screenshot »), le jeu a dû être rouvert toutes les 4 captures et le rythme est tombé à environ 1 image par minute ; j'ai arrêté. Les 137 captures 832×384 sont complètes et regardées ; en 1600×900 j'ai regardé à 100 % la margelle, la plage, les couverts 112 et 116, le Knight. `--skip-existing` permet de reprendre. (2) Les objets des fiches 22-34 (décor lointain) et 72-84 (fans, décalques) ont été regardés sur planche de vignettes ou à 384 px, pas à 768 px un par un ; les défauts de ces lignes sont marqués « à reconfirmer » quand c'est le cas. (3) Rien n'a été vu en mouvement : scintillement, moiré, z-fighting dynamique, ombres qui tremblent restent **non vérifiés**. (4) Les personnages « bots » Charger/Shooter/Heavy/Lobber et le héros vermillon n'existent pas dans le moteur à cette base : voir §4.

## 2. Inventaire (objets chargés pour `?map=pool`)
Identifiant = numéro de maillage (`NNN`) du `.glb`. Triangles = par maillage ; « ×n » = instances dans la scène. Feuilles : `terrain`, `city`, `props`, `density`, `dd`, `decals`, `hsA/hsB/hsC` (maisons), `glowatlas`, `sky`.

| Famille | Objets (id:nom, tris, ×instances) | Préfixe |
|---|---|---|
| Sol et bord | 000 terrain 2 294 · 001 coping 984 · 002 ground_outer 2 258 · 003 puddle_bonde 26 · 085 waterline_v2 152 · 086 floor_marks 16 | static |
| Gradins et public | 004 stands 184 · 005 fans_real 2 196 · 006 fans_cardboard 160 · 072-076 fan_extra0-4 (×3 chacun) 212-252 · 081 fans_decals 28 · 084 banner_nigel 4 | static |
| Enceinte | 007 fence 952 · 008 fence_posts 820 · 082 fence_signs 12 · 014/015 pool_ladder 380 | static |
| Buvette, Nigel, plage | 009 snack 72 · 010 snack_dressing 960 · 083 snack_decals 4 · 011 nigel 1 960 · 012 beach_shower 192 · 013 tarp_pile 512 · 037 vending 96 · 035/036/041-043 parasol 120 (×5) · 038 sign_swim 80 · 044/045 sign_star 80 · 046 sign_swim2 80 · 039 towel 12 (×5) · 047 towel_roll 32 · 048 towel_line 88 | static |
| Éclairage et câbles | 016/017 flood_A/B_mast 320 · 018 extension_cord 108 · 019 lane_line_floats 440 · 020 pipes_valve 1 624 · 021 pool_fittings 1 136 · 023 bunting 1 224 · 024 bulb_string 1 872 · 040/049/070/071 garlands 556-852 | static |
| Panneaux | 050/051/079 billboards 468-588 · 052/053/078 pylons 268 · 069 banner 42 (×5) · 025 tower5m 872 | static |
| Gonflables géants et décor proche | 068 beach_ball_giant 248 · 054 water_tower_big 492 · 077 ferris_wheel 2 112 | static |
| **Décor lointain** | 022 skyline 6 138 · 026 skydome 624 · 027-034, 066, 067 maisons (10 modèles, ×37 instances, 82-216) · 055-058 towers 264-324 · 059/060 hills 120 · 061-065 arbres 234-484 (×13) · 080 moon 2 | static |
| Accessoires poussables | 087 pa_nigel 784 · 088/089 K1/K2 cart 1 248/824 · 090/091 lifeguard_chair_L 2+280 · 092/093 cones 168 · 094/095 chlorine 532 · 096 mop_bucket 544 · 097 nigel_table 280 · 098/099 easel 2+92 · 100 cooler 132 · 101-103 chairs 184 · 104/105 bin 392 · 106/107 wetfloor_sign 2+156 · 108 lane_reel 424 · 109 bench 48 (×2) · 110 buoy_post 224 · 111 cable_ramp 132 · 120 ring_pile 128 (×3) · 121 board_rack 112 (×2) · 122 planter_beach 152 (×5) · 123 toy_duck 356 (×3) · 124 bench2 48 · 125 bin_a 72 (×2) · 126 toy_turtle 428 · 127 toy_whale 344 (×2) · 128 noodles 160 | phys (51 corps Rapier) |
| Couverts de combat | 112 cover_rings 864 · 113 cover_boards 192 · 114 cover_mats 96 · 115 cover_barrier 120 · 116 cover_planter 304 · 117 cover_crate 72 · 118 high_palm 848 · 119 high_board 160 | phys |
| Vivants | 129/130 break_GULLY 2+1 050 · 131 move_diving_board_S 384 · 132 move_robot_R 1 336 | break / move |
| Combattants (hors glb) | Knight (P1), Rogue (P2) KayKit, contour d'encre `__encre` généré par `src/scene/render/toon.ts` | modèles par défaut |
| Armes 3D du catalogue (hors glb) | 8 glb style D (`armes3d/`), + `rubber-duck-512.glb` et `stapler-v2-512.glb` **non référencés** par `catalogue/armes.ts` | — |

Budgets mesurés : 70 562 triangles ; 86 maillages après fusion (budget R-H : 60, non tenu, déjà dit par le rapport d'intégration). **Feuilles de texture décodées : 10 feuilles 1024² + un ciel de 4096×2048 (le rapport d'intégration le disait plus petit) = environ 95 Mo non compressés** contre 15 Mo visés par R14 ; le ciel seul pèse environ 45 Mo et ne contient presque que 2 teintes.

## 3. Correctifs connus : présents ou absents de la base
Source : `git show proto/ar-artefacts:...` (liste-defauts.md, RAPPORT.md, pool_lib.py, pool_bots.py, artefacts_controle.py) et `proto/ar-densite`, comparés à la base par `grep`/`git diff`. Vérifié sur les sources ; confirmé à l'image pour les UV (voir R1).

| Correctif (ar-artefacts / ar-densite) | Dans la base ? | Preuve |
|---|---|---|
| UV déterministes, plus de décalage aléatoire par face dans la case à 3 bandes (`pool_lib._uv_box`) | **ABSENT** | base : `RNG.random()` ligne 159 de `pool_lib.py` ; patchwork vu sur 001, 068, 110, 112-123… |
| Motifs de jouets « à plat » (`:flat`), décalques posés une fois | **ABSENT** | 0 occurrence de `:flat` dans la base, 5 dans ar-artefacts |
| Contour des persos sur maillage soudé (`ink_shell`) | **ABSENT** (sans effet sur le moteur : l'encre des combattants vient de `toon.ts`) | 0 / 2 occurrences |
| `remove_doubles` avant la coque d'encre des accessoires | **ABSENT** | 0 / 2 ; indice : 60-76 % de sommets doublés dans les coques de 30 maillages |
| Retrait d'atlas de 8 px (grillage, arbres, ligne d'eau : `CL_M`, `_m()`) | **ABSENT** | 0 / 4 |
| Décalques à 12 mm au lieu de 4 mm (`Acc.decal(off=…)`) | **ABSENT** | `off=0.004` dans la base |
| Export déterministe (`crc32` au lieu de `hash()`) | **ABSENT** | `hash(` dans la base |
| Bannières : 2 étoiles posées, plus de bande grise | **ABSENT** | couture et bande grise vues sur 069 |
| Couleurs des bots option B (`pool_bots.py`, liseré menthe du Heavy) | **ABSENT** | fichier absent ; de toute façon les bots ne sont pas dans le moteur |
| Contrôle automatique `artefacts_controle.py`, inventaire `artefacts_inventaire.py` | **ABSENT** | fichiers absents |
| Planche A/B/C des bots, mesures daltonisme (ar-densite e5bdc49) | ABSENT (planches seulement, rien dans la scène) | — |
| Palette B2, D3, textures cartoon normalisées | **PRÉSENT** | c'est la base |
| Restants que ar-artefacts déclare lui-même non corrigés : traits fins dans le visage barbare/héros, 5 % de faces du sol qui frôlent la case voisine, étoiles coupées sur billboards et `high_board`, couture des arbres, décor lointain à 11,8 % de débord, objets clairs peu lisibles, pertes de motifs (pois/étoiles → aplats) | restent vrais ici (voir §5) | — |

**Conséquence : tout le travail de ar-artefacts est à porter sur cette lignée, avant tout autre lot.** Et même ce travail laisse des défauts que cet audit a trouvés dans le moteur (§5, lignes marquées « reste après ar-artefacts »).

## 4. Hors périmètre de la base, à savoir
- Les bots de bande (Charger/Shooter/Heavy/Lobber, couleurs option B) et le héros vermillon (`hero/local-kid`) **n'apparaissent pas** dans le moteur de cette base : seuls Knight (P1) et Rogue (P2) KayKit. Le moteur n'a que 2 combattants (#22 en pause).
- Le fond 360 (`proto/ar-fond360`) n'est pas dans cette base : le décor lointain en 3D (skyline, 37 maisons, 4 tours, collines, arbres, roue, skydome bleu) y est encore, et Adem a décidé de le remplacer.

## 5. Défauts, objet par objet
Gravité : **bloquant** = visible dans le cadrage de combat 832×384 ET contredit une décision écrite d'Adem ; **laid** = artefact visible dans les captures moteur ; **mineur** = peu visible, illisible ou budget. Une ligne peut grouper des objets identiques. Colonne « fichier » = où corriger (dans `tools/maps-blender/` sauf mention).

### 5.1 Bloquants
| # | Objet(s) | Défaut vu | Cause probable | Fichier |
|---|---|---|---|---|
| B1 | 001 coping (margelle, 984 tris) | Bandeau de blocs rouge/orange/jaune/blanc de **largeurs et de tons au hasard**, séparés de noir, sur tout le tour du bassin ; présent sur 100 % des captures moteur ; lit comme un patchwork, pas comme une margelle. Reste après ar-artefacts (même cause `_uv_box`) | `_uv_box` : offset aléatoire par face dans une case à 3 bandes ; la margelle utilise une case rayée | `pool_lib.py` (`_uv_box`), construction dans `pool_density_v2.py` |
| B2 | 003 puddle_bonde (26 tris) | Flaque plane gris-bleu pâle, 2 tons coupés net, bord en dents, posée sur le carrelage : c'est l'« eau fantôme » refusée par Adem | case `city` utilisée comme aplat ; plan à 26 triangles sans bord soigné | `pool_props.py`, `pool_density.py` (retrait ou remplacement) |
| B3 | 112 cover_rings, 113 cover_boards, 114 cover_mats, 115 cover_barrier, 116 cover_planter, 117 cover_crate, 118 high_palm, 119 high_board (les 8 couverts de combat, au centre du bassin) | Rectangles de tons différents, motifs **coupés** (étoiles, pois, rayures), moitié jaune / moitié bleue nette sur la bouée, rayures en chevrons désalignées sur tapis et barrière, feuillage du palmier en mosaïque d'éclats (plus de 6 couleurs), texture floue de près (densité de texels trop basse sur la feuille `density`) ; ce sont les objets que le joueur regarde le plus. Vu à 100 % en 1600×900 (112, 116) : cercles de feuillage coupés par les facettes, **pointes d'encre aux arêtes** (coque déchirée) sur la bouée et le bac, taches de bloom blanc brûlant sur le jaune | `_uv_box` (mêmes causes que B1) + densité de texels ; ink à coque non soudée (75 % de sommets doublés sur 112, 116, 118) | `pool_density.py` (couverts), `pool_density_props.py`, `pool_lib.py` |

### 5.2 Laids
| # | Objet(s) | Défaut vu | Cause probable | Fichier |
|---|---|---|---|---|
| L1 | 000 terrain (plage) | Fines lignes claires qui **traversent les dalles** de la plage (visibles sur les captures 832 et à 100 % en 1600) ; dalles beige à taches brunes ternes (« jaune sable terne ») ; sol du bassin propre | bavure d'atlas aux arêtes des cases de la feuille `terrain` (joint blanc au bord de la case, retrait trop petit) ; palette beige | `pool_tex.py` (gouttières dans la feuille), `pool_density_v2.py` |
| L2 | 004 stands (gradins) | Mur orange étiré, bandes horizontales floues, taches rondes sombres, dégradé : non cartoon, ne se lit pas comme des gradins | UV étirées sur une grande face, case de la feuille `terrain` | `pool_props.py` ou `pool_density_props.py`, `pool_tex.py` |
| L3 | 009 snack (buvette) | Étoiles et pois coupés au bord des faces, texture agrandie et floue (pixels visibles), grosse tache sombre sur le dessus | une case entière tirée sur un grand pan, UV aléatoires | `pool_props.py`, `pool_lib.py` |
| L4 | 011 nigel (1 960 tris) | Visage en rectangles de tons, cheveux en pointes d'encre irrégulières, encre épaisse | `_uv_box` + coque d'encre | `pool_props.py`, `pool_lib.py` |
| L5 | 013 tarp_pile | **Encre hérissée** : traits noirs et blancs en diagonale dans le bas, rayures de largeur inégale, couvercle en éventail | coque sur sommets doublés (512 tris, 66 % doublés) + UV aléatoires | `pool_props.py` (`remove_doubles`) |
| L4b | 035, 036, 041, 042, 043 parasols (×5, 120 tris) | Fuseaux jaune/crème à étoiles et pois **coupés** ; deux **pointes sombres** à l'apex (coque d'encre déchirée) ; reflets blancs durs en gros plan (visibles aussi en 832) | UV aléatoires ; 43 % de sommets doublés dans la coque | `pool_density_props.py`, `pool_lib.py` |
| L6 | 037 vending | Texture de **gratte-ciel** (case `city`) plaquée sur un distributeur, floue, dessus en bandes, panneau beige sans détail | mauvaise case de feuille + agrandissement | `pool_density_props.py` |
| L7 | 038 sign_swim, 044/045 sign_star, 046 sign_swim2 | Texture floue, **couture verticale** au milieu de la face, étoile en 2 tons | face coupée en deux moitiés d'UV | `pool_density_props.py` |
| L8 | 050, 051, 079 billboards ; 052, 053, 078 pylônes | Panneau bleu marine : étoiles **coupées** au bord, bas en bande gris-bleu dégradée, poteaux à pointe | fenêtre centrale de case mal calée | `pool_density_props.py` |
| L9 | 069 banner (×5) | Couture verticale au milieu (deux moitiés de tons), étoiles coupées, bande gris-bleu en bas, poteau devant la face | mêmes UV ; correctif ar-artefacts absent | `pool_density_props.py`, `pool_lib.py` |
| L10 | 068 beach_ball_giant (×1, échelle 3,6) | Patchwork d'ocres, pois coupés, couture verticale, coque d'encre irrégulière (76 % de sommets doublés) | `_uv_box` sur sphère ; gonflable aplati | `pool_density_props.py`, `pool_lib.py` |
| L11 | 110 buoy_post, 120 ring_pile (×3), 121 board_rack (×2) | Bouée à rectangles bleu/blanc/gris de tons aléatoires ; anneaux jaune/bleu coupés net ; panneaux du râtelier à bandes coupées | `_uv_box` | `pool_density.py`, `pool_props.py` |
| L12 | 122 planter_beach (×5), 116 (voir B3) | Feuillage = demi-cercles verts coupés, > 6 couleurs, facettes, caisse crème sans contour | texture de feuillage plaquée par face, sans encre | `pool_density_props.py` |
| L13 | 123 toy_duck (×3, un à l'échelle 5,2), 126 toy_turtle, 127 toy_whale (×2) | Motifs de gonflables coupés en bordure de facettes ; rectangles dorés au hasard sur le canard ; **nageoire et jet d'eau de la baleine détachés** (flottent hors du corps) ; sans contour | `_uv_box` ; pièces non soudées | `pool_density_props.py` |
| L14 | 128 noodles | Pot à rayures coupées, frites à tons aléatoires, motif de feuille sur une frite | `_uv_box` | `pool_density_props.py` |
| L15 | 130 break_GULLY (mouette, 1 050 tris) | Plaques d'éclats gris/blanc (> 8 tons, non cartoon) ; **roulettes et cale détachées** de la queue ; pas de contour | cases `vinyl` rayées + UV aléatoires ; pièces non soudées | `pool_props.py`, `pool_signs_b2.py` |
| L16 | 096 mop_bucket | Seau jaune sable avec rectangles clairs (patchwork) ; **roues détachées** sous le seau ; pas de contour | `_uv_box` ; pièces flottantes | `pool_props.py` |
| L17 | 087 pa_nigel | Piles de caisses jaune sable en 4 aplats de tons, sans détail, sans contour ; dessus lu comme un bloc | `_uv_box` sur boîtes ; palette sable | `pool_props.py` |
| L18 | 099 easel (+098 décalque) | Texte « SOLD OUT 14/14 » **flou** ; dos du panneau vierge gris-bleu | texture du décalque agrandie ; face arrière nue | `pool_props.py`, `pool_signs_b2.py` |
| L19 | 104, 105 bin | Couvercle bleu marine/lavande en carrés de tons (patchwork), forme de chapeau | `_uv_box` | `pool_props.py` |
| L20 | 124 bench2, 125 bin_a (×2) | Texture étirée et floue (bande sombre qui bave), dessus à bandes jaunes de largeur inégale | UV étirées sur grandes faces | `pool_density_props.py` |
| L21 | 026 skydome | Bleu électrique saturé et plat dans le moteur (bleu marine → bleu canard avec nuages dans Blender) ; texture 4096×2048 de 45 Mo GPU pour 2 teintes | feuille `sky`, tonemapping | `pool_tex.py`, `pool_export.py` ; **remplacé par le 360** |
| L22 | Décor lointain : 022 skyline, 027-034/066/067 maisons, 055-058 tours, 059/060 collines, 061-065 arbres, 077 roue | Collines : disque couvert de cercles de 8 verts et plus (non cartoon) ; maison m3 : écailles de toit empilées qui s'interpénètrent ; m7 : pastille flottante à côté d'une fenêtre ; m2.002 : toit-terrasse en porte-à-faux ; arbuste : petits cubes parasites sur le feuillage ; textures floues de près ; **à reconfirmer** : vus sur planche | décor remplacé par le 360 (décision d'Adem 2026-10-28) | `pool_export.py` (exclusion), `pool_density.py` |
| L23 | Combattants Knight/Rogue dans le moteur | Couleurs **dérivées** : armure grise → rose-mauve, iris noirs → bordeaux (le rendu Blender est gris et noir) ; un **panneau plat rouge/orange sans épaisseur** dépasse du dos/du flanc de chaque combattant (une dalle rouge épaisse d'environ 0,4 m derrière le bras gauche, vue à 100 % à 1600×900 ; très probablement l'arme par défaut « Backup Blaster » sans `model3d` ; à identifier). Point positif à ne pas perdre : le contour d'encre du Knight est continu à 100 %, aucune pointe vue | éclairage chaud + saturation 1,45 du moteur ; arme sans modèle 3D | `src/scene/render/*`, `src/art/tokens.js`, `src/gameplay/catalogue/armes.ts` |
| L24 | Bassin entier (carrelage) dans le moteur | Aqua **plus pâle** que le rendu Blender saturé (surtout sur les captures 832×384, moins à 100 % à 1600×900) ; propre et lisible, mais plus plat | saturation moteur 0,51 contre 0,99 (déjà mesuré par le rapport d'intégration) | `src/scene/render/*`, `src/art/tokens.js` |

### 5.3 Mineurs
| # | Objet(s) | Défaut vu | Cause probable | Fichier |
|---|---|---|---|---|
| M1 | 008 fence_posts, 018 extension_cord, 019 lane_line_floats, 021 pool_fittings, 024 bulb_string, 085 waterline_v2, 023/040/049/070/071 bunting et garlands | Objets de 1 à 2 px à 832×384 : illisibles ; 820 + 1 872 + 1 224 + 1 136 triangles dépensés pour des détails invisibles | trop minces / trop petits pour le budget | `pool_props.py` (supprimer ou épaissir) |
| M2 | 014/015 pool_ladder, 097 nigel_table, 100 cooler, 101-103 chairs, 108 lane_reel, 109 bench (pieds) | Blanc ou blanc-cyan quasi pur **sans contour**, translucide (lane_reel), se perd sur la plage claire | pas d'encre (hors des 11 accessoires à contour), palette | `pool_props.py`, `pool_density_props.py` |
| M3 | 111 cable_ramp, 107/106 wetfloor_sign, 092/093 cones, 094/095 chlorine | Lisibles ; bandes de tons à coins durs (cônes), rampe plate sans épaisseur, pas de contour | `_uv_box`, pas d'encre | `pool_props.py` |
| M4 | 072-076 fan_extra, 005 fans_real, 006 fans_cardboard | Têtes à rectangles beige/brun en gros plan ; cartons crème à dégradé vertical | `_uv_box`, dégradé non cartoon | `pool_density_props.py`, `pool_tex.py` |
| M5 | 039 towel (×5), 047, 048 | Rayures nettes mais plan à plat (12 triangles, 0,02 m) | pas d'épaisseur | `pool_density.py` |
| M6 | 084 banner_nigel (4 tris) | Texte en miroir vu de dos (« YADSEUT ») ; lisible de face | face arrière visible | `pool_signs_b2.py` |
| M7 | 020 pipes_valve (1 624 tris), 077 ferris_wheel (2 112 tris), 025 tower5m (872 tris) | Triangles élevés pour un tuyau et des rayons ; tour : plateau en 2 tons coupés, entretoises qui traversent les montants ; capture moteur de la tour inutilisable (caméra à l'intérieur : à refaire) | budget | `pool_props.py` |
| M8 | 080 moon, 081 fans_decals, 083 snack_decals | Disque lunaire à bord d'encre flou ; décalques très petits | texture agrandie | `pool_signs_b2.py` |
| M9 | 061-065 arbres (si conservés) | Facettes simples, sans encre, vert pâle ; cubes parasites dans l'arbuste | — | `pool_density_props.py` |
| M10 | 131 diving_board, 132 robot_R, 088/089 chariots | Lisibles, contour continu ; robot : jaune sable terne, dôme blanc-gris | palette | — (à surveiller) |
| M11 | Armes 3D (8 modèles en main, style D) | Rendus isolés propres et lisibles ; `rubber-duck-512.glb` et `stapler-v2-512.glb` (un blaster rouge) **non référencés** par le catalogue ; la poêle en main porte une pièce ajoutée beige à klaxon : à valider par Adem | assets orphelins | `public/assets/armes3d/`, `src/gameplay/catalogue/armes.ts` |

### 5.4 Défauts transversaux (une cause, beaucoup d'objets)
| Code | Cause | Objets touchés (rendus vus) | Gravité d'ensemble |
|---|---|---|---|
| T1 | `_uv_box` choisit, pour chaque face, un décalage **au hasard** dans une case à 3 bandes de ton (les cases des feuilles `props` et `density` sont bien des cases à 3 bandes : vérifié en ouvrant les feuilles) : rectangles de tons, motifs coupés | environ 45 maillages | fond de B1, B3, L3-L20 |
| T2 | Coque d'encre sur sommets doublés (30 maillages avec 43 à 76 % de sommets doublés) : pointes et franges | 013 net ; 035-043 pointes à l'apex ; 011, 068 irrégulière ; les chariots 088/089 paraissent continus | laid |
| T3 | Densité de texels trop basse sur les grandes faces (feuilles 1024², 8 maisons sur une feuille) : flou, pixels | 004, 009, 037, 038, 044-046, 050-053, 099, 124, 125 | laid |
| T4 | Bavure d'atlas / joints aux bords de cases | 000, 001, lignes blanches fines à travers la plage | laid |
| T5 | Pièces non soudées qui flottent (roues, nageoire, cale) | 096, 127, 130 | laid |
| T6 | Éléments sans contour, blanc/clair/jaune sable | M2, L16, L17 | mineur |
| T7 | Poids des textures : ~95 Mo décompressés (ciel 4096×2048 = 45 Mo), 86 maillages au lieu de 60 | scène entière | à traiter (perf A55) |

### 5.5 Décompte
**Lignes de la section 5 :** bloquant 3 (10 objets : 001, 003, 112-119) · laid 25 (L1 à L24, avec L4b = parasols) · mineur 11 (M1 à M11). Total **39 lignes**, 145 objets inventoriés (133 maillages du glb + 12 modèles hors glb), 7 défauts transversaux. Les lignes comptent des défauts, pas des objets : une même ligne groupe 1 à 20 instances.

## 6. Découpage en lots disjoints
Règle d'Adem : un agent = un livrable = un worktree ; lots disjoints ; chaque lot passe une vérification automatique qui bloque sa fusion. **La vérification automatique ne prouve pas que c'est beau** : chaque lot doit en plus rendre les fiches avant/après regardées à 100 % (même outil que cet audit). Commandes depuis la racine du worktree du lot ; `$B` = `"C:/Program Files/Blender Foundation/Blender 5.0/blender.exe"`.

**Ordre.** Lot 0 d'abord (il rend le tronc commun), puis les lots 1 à 5 en parallèle sur des fichiers séparés, puis le lot 6 (régénération et revue finale).

| Lot | Livrable | Fichiers à toucher (disjoints) | Objets des lignes couvertes | Commande qui prouve que c'est fini |
|---|---|---|---|---|
| **0 · Portage ar-artefacts** | Les correctifs de `proto/ar-artefacts` repris sur cette base : UV déterministes, `:flat`, `remove_doubles`, retrait d'atlas, décalques 12 mm, `crc32`, bannières, contrôle automatique. | `tools/maps-blender/pool_lib.py`, `pool_props.py`, `pool_density.py`, `pool_density_props.py`, `pool_density_v2.py`, `pool.py` ; nouveaux : `artefacts_*.py` (tous les autres lots ne touchent PAS ces fichiers) | T1, T2, T4 partiel, L3, L4, L4b, L5, L9, L10-L14, M3 | `$B -b --factory-startup --python tools/maps-blender/artefacts_controle.py -- ctl D3 pal=B2` (exit 0) puis `$B -b --factory-startup --python tools/maps-blender/pool_export.py -- export` puis `node tools/arenes/audit-piscine-inventaire.mjs` (le « % sommets doublés » de l'encre doit chuter) et les fiches regardées |
| **1 · Textures et feuilles** | Cases à motif sans 3 bandes dégradées là où il n'en faut pas, gouttières entre cases (plus de lignes sur la plage), cases floues refaites (distributeur, gradins, buvette, panneaux, chevalet), dégradés retirés des cartons, ciel réduit. | `tools/maps-blender/pool_tex.py`, `pool_signs_b2.py`, `tex_cartoon_*.py`, `pool-tex/` | L1 (lignes), L2, L6, L7, L18, M4, M6, M8, T3, T4, T7 (ciel) | `python tools/maps-blender/tex_cartoon_audit.py tout` (0 FAIL, **et** gouttières mesurées par un script) + fiches regardées à 100 % de 000, 004, 009, 037, 038, 099 |
| **2 · Margelle, plage, flaque** | Margelle refaite en motif régulier (2-3 tons, largeur fixe), flaque retirée ou remplacée, dalles de plage cartoon à ≤ 6 teintes. | `tools/maps-blender/pool_density_v2.py` (**attention : partagé avec lot 0 : le lot 2 démarre après le lot 0**), nouveau `pool_bord.py` | B1, B2, L1 | `node tools/arenes/audit-piscine-moteur.mjs --only static_coping,static_puddle_bonde,static_terrain` puis fiches 001, 003, 000 regardées à 100 % |
| **3 · Couverts, jouets et accessoires proches** | Les 8 couverts de combat, gonflables, GULLY, seau, baleine : motifs entiers, pièces soudées, contour sur les accessoires clairs, jaune sable remplacé par la palette B2. | nouveau `tools/maps-blender/pool_accessoires.py` appliqué après la construction (démarre après le lot 0) | B3, L10-L17, L19, L20, M2, M3, M10, T5, T6 | `node tools/arenes/audit-piscine-moteur.mjs --only phys_cover_rings,phys_cover_boards,phys_cover_mats,phys_cover_barrier,phys_cover_planter,phys_cover_crate,phys_high_palm,phys_high_board,phys_toy_duck,phys_toy_whale,break_GULLY` + `$B … audit_piscine_inventaire.py -- --only …` + fiches regardées |
| **4 · Décor lointain → fond 360** | Retrait du décor lointain du glb (liste de noms : 022, 026, 027-034, 066, 067, 055-058, 059/060, arbres lointains, 077, 078-079, 052/053, 054) et branchement du panorama. | `tools/maps-blender/pool_export.py` (liste d'exclusion), `src/scene/maps/pool.ts` (seulement le champ backdrop) ; panorama = `proto/ar-fond360` par fichier, pas par fusion | L21, L22, T7 | `node tools/arenes/pool-engine.mjs shots` (0 erreur console, triangles ≤ 60 000, maillages ≤ 60) + captures 832×384 regardées |
| **5 · Côté moteur : couleur, combattants, arme sans modèle** | Saturation du bassin, dérive rose des combattants, panneau plat de l'arme par défaut, aniso/alpha-test, contrôle des assets orphelins. | `src/scene/render/*`, `src/art/tokens.js`, `src/scene/maps/glbArena.ts`, `src/gameplay/catalogue/armes.ts`, `public/assets/armes3d/` | L23, L24, M11 | `npm run verifier` puis `node tools/arenes/audit-piscine-persos-moteur.mjs` et `node tools/perf/telephone.mjs --map pool` (i/s ≥ valeurs du rapport d'intégration) ; captures des combattants regardées |
| **6 · Régénération, audit final, revue** | Un seul export, nouvel inventaire (mêmes outils), planche avant/après, liste des restants. | `reports/arenes-v1/assets-3d/` seulement | tout | `node tools/arenes/audit-piscine-inventaire.mjs && $B -b --factory-startup --python tools/maps-blender/audit_piscine_inventaire.py -- --out …` et `node tools/arenes/audit-piscine-moteur.mjs` puis relecture à 100 % par un agent `directeur-artistique` + Adem |

Dépendances : 2, 3 démarrent après 0 (ils touchent les mêmes constructeurs) ; 1, 4, 5 sont indépendants de 0 et entre eux. Le lot 4 ne dépend pas du lot 5.

## 7. Reproduire
```
node tools/arenes/audit-piscine-inventaire.mjs                      # inventaire.json (nœuds, maillages, tris, feuilles, indices)
$B -b --factory-startup --python tools/maps-blender/audit_piscine_inventaire.py -- --out <abs>/rendus-isoles
$B -b --factory-startup --python tools/maps-blender/audit_piscine_persos_armes.py -- --out <abs> --tmp <abs>/tmp-glb   # glb KayKit/armes décompressés par pool_decode_glb.mjs
node tools/arenes/audit-piscine-moteur.mjs [--sizes 832x384,1600x900] [--only noms] [--skip-existing]
node tools/arenes/audit-piscine-persos-moteur.mjs
python tools/arenes/audit-piscine-planches.py fiches | inventaire
```
