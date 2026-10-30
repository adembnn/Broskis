# R-G · Pourquoi les maps Blender sont plates, et pourquoi le souterrain est cassé

Décision débloquée : quoi corriger dans le pipeline (export, matériaux, lumière, caméra, post-traitement) avant de modéliser plus.
Méthode : lecture du code + décodage des deux glb (scripts Node de lecture dans le scratchpad : décodeur meshopt de three, aucune capture, aucun serveur). Tout chiffre « glb » est mesuré ; tout chiffre « fps / VRAM » est un calcul, marqué ainsi.

## Résumé (version simple)

- Le souterrain n'a **pas de sol**. Le « sol » exporté est une dalle de béton posée **debout** (22 m de large, 16 m de haut, 36 cm d'épaisseur) qui coupe la salle en deux au milieu. C'est le grand mur gris de la capture ; le « sol noir » est le fond de la scène vu à travers le vide. Cause : une dimension écrite dans le mauvais ordre, `finish_ticket13_scenes.py:147`.
- Le gymnase est plat pour six raisons cumulées : couleurs unies sans texture ni ombrage d'occlusion cuit (37 couleurs pour 219 000 sommets), un matériau d'exécution qui jette tout sauf la couleur, une lumière qui n'éclaire que le ring, une désaturation de 50 % de toute l'image par le post-traitement, aucune texture branchée alors que l'outil existe, et 336 000 triangles dépensés en biseaux au lieu de détail.
- Budget : le gymnase actuel dépasse déjà de 4,2 fois le budget d'arène (80 000 triangles) ; le souterrain n'en utilise que 3 %.

## 1. Pourquoi le rendu est plat (gymnase, avec les mêmes causes sur le souterrain)

Vocabulaire : « sommet » = un point d'un maillage ; « vertex color » = une couleur stockée sur chaque sommet (pas une image) ; « AO » = occlusion ambiante, l'assombrissement des creux et des coins ; « lightmap » = une image d'éclairage cuite à l'avance.

**1.1 Albédo = 37 couleurs unies, rien d'autre.** `gym.glb` : 1 matériau `M_white`, 0 image, 0 texture, attributs `NORMAL,POSITION,COLOR_0` (pas de `TEXCOORD_0` : aucune UV, donc rien à plaquer). `COLOR_0` compte **37 valeurs distinctes** sur 219 485 sommets (mesuré) ; la plus fréquente est l'encre `6,3,2` (24,5 % des sommets, une masse noire). Cause : `export_gym.py:79-84` écrase `COLOR_0` par la couleur de base du matériau, polygone par polygone. Le matériau Blender a pourtant un hook d'AO (`sty.py:32-34`, mélange multiplicatif) laissé à **0.0 « tant qu'il n'est pas cuit »** : jamais cuit. Le kit LKIT, lui, avait « couleurs et occlusion cuites dans les sommets » (`assets.ts:62`) ; les arènes ont perdu ça.

**1.2 Pas de lightmap, pas d'AO.** Aucune UV2, aucun `KHR_texture_transform`, aucune carte d'éclairage. Les coins (mur/sol, dessous des gradins, derrière les poteaux) sont aussi clairs que le milieu d'un mur.

**1.3 Le matériau d'exécution jette tout sauf la couleur.** `materials.ts:39-49` : `pbrify()` recrée un `MeshStandardMaterial` avec seulement `map`, `color`, `vertexColors`, `roughness: 0.78`, `metalness: 0`, `side`, `alpha`. Il **ne copie ni émissif, ni normalMap, ni roughness/metalness/aoMap**. Preuve côté souterrain : `underground.glb` mat 5 « Work light » porte `emissiveFactor [1,0.59,0.2]` et `emissiveStrength 1.96` ; à l'écran les ampoules ne brillent pas. Tout est donc plastique mat à 0,78, sans variation.

**1.4 Ni toon, ni contour sur le décor, voulu mais incohérent.** `materials.ts:1-4` : « fini l'ombrage en 2 aplats et les contours d'encre sur le décor » ; `export_gym.py:72-74` retire aussi les modificateurs de contour Blender ; `engine.ts:511-525` (`buildVisual`) n'appelle jamais `addOutline`. Les persos gardent contour d'encre + toon (`toon.ts`). Résultat : héros « autocollant » devant un décor PBR lisse, ni cartoon ni réaliste.

**1.5 Éclairage : un seul spot sur le ring, le reste à plat.** `render/environment.ts:154-171` + `tokens.js:194` : spot `[0,16,4]`, angle 0,55 rad, `decroissance 0`. Rayon éclairé au sol = 16·tan 0,55 ≈ **10,2 m** sur un parquet de 36 × 30 m ; au-delà, seulement `hemi` 0,75 (`tokens.js:192`) et l'environnement `rendu.environnement = 0.3` (`tokens.js:24`, RoomEnvironment, flou et uniforme). Une seule lumière projette des ombres (le spot, 2048², `tokens.js:41`). La lumière « pratique » est un `PointLight` fixe en `(2, 2.4, 2)` (`environment.ts:188`, commentaire « générique ») : les lampes du glb ne sont jamais des lumières (l'export retire `CAMERA` et `LIGHT`, `export_gym.py:50-53`, `export_underground.py:10-11`).

**1.6 Post-traitement : la désaturation globale.** `postfx.ts:115-121` : `applyMapFx` pousse `maps.<id>.decor.saturation` et `.teinte` dans le passe d'étalonnage, qui s'applique à **toute l'image** (`postfx.ts:62-67`). Valeurs : gymnase `saturation 0.5`, teinte `#EFE7DA` (`tokens.js:196`) ; souterrain `0.4`, teinte `#D6CFC2` (`tokens.js:214`). Les couleurs de la palette Vinyle choisies dans Blender sont donc réduites de moitié (de 60 % pour le souterrain), puis la vignette ôte 40 % aux coins (`postfx.ts:69-72`, `vignetteDarkness 1.2`). `graded: false` (`gym.ts:23`, `underground.ts:25`) ne désactive que la teinte au niveau matériau : le grade global reste. `sky.ts:36` le dit : « L'étalonnage final désature toute l'image » ; il compense pour le panorama, mais ni le gymnase ni le souterrain n'ont de panorama (`tokens.js:179-215`). Piège : sur mobile (palier `bas`, `quality.ts:56`) le post-traitement est coupé, donc ce grade disparaît, ainsi que les ombres : le rendu mobile ne ressemblera pas aux captures du bureau.

**1.7 Un seul draw call = zéro culling, zéro fondu.** `static_world` (un seul maillage, 306 768 triangles) a une sphère englobante qui couvre toute la salle : jamais éliminé, entièrement dessiné par chaque vue et par la passe d'ombre. Et `occlusion.ts:128-134` n'estompe que les maillages de rayon 0,25 à 7 m : murs et gradins fusionnés dans `static_world` ne s'effacent jamais.

**1.8 Le détail à moyenne échelle manque.** Tout est biseauté (`sty.py:95` : `seg=3` par défaut ; `export_apply=True`) : 1 017 composantes connexes, dont 434 de 200 à 1 000 triangles et 472 de 50 à 200 (mesuré) pour des boîtes. Les 7 maillages de texte pèsent 15 876 triangles (« event notice copy » seule : 7 108) pour des lettres de 12 cm. On dépense la géométrie en arrondis plutôt qu'en affiches, usure, décalques.

**1.9 Outil prêt mais débranché : le détail triplanaire.** `surfaces.ts` projette une texture de détail sans UV (3 projections selon la normale) ; `engine.ts:519` l'applique si `build.surface` existe. Ni `gym.ts:23` ni `underground.ts:25` ne le renseignent, `SURFACES` (`tokens.ts:83-88`) n'a aucune `image`, et les **13 JPG tuilables 1024 × 1024 de `public/assets/textures/`** ne sont référencés par aucun fichier de `src/` (grep vide). Limite : un seul `DetailKind` par maillage, or `static_world` mêle béton, bois, brique, métal : il faut un identifiant de matériau par sommet (voir §Corrections 4).

## 2. Pourquoi le souterrain est cassé

**Cause la plus probable (certitude haute, mesurée sur le glb) : la dalle de sol est exportée debout.**

- `finish_ticket13_scenes.py:146-147` : le commentaire dit « Geometry is Z-up in Blender » puis `cube('static_floor', (0,0,-.18), (22,.36,16), concrete)`. La fonction `cube` (l. 25-27) fait `o.dimensions = size` : X = 22, Y = 0,36, Z = 16. En Z haut, **Z = 16 est la hauteur** : la dalle est une planche verticale. Les murs de brique (l. 148-149) et le reste sont corrects, seule la dalle est permutée.
- Dans `underground.glb` (décodé) : primitive 0 « Concrete », composante 1 : bbox monde **x ±11,00, y −8,18 → +7,82, z ±0,18**. Un plan vertical de 22 × 16 m dans le plan XY, à z = 0, qui plonge 8 m sous le sol et monte 7,8 m (au-dessus du plafond de 6 m). Aucune autre composante horizontale de béton : les 4 autres sont les plinthes `y 0,04 → 1,40`. **Il n'y a pas de sol visible.**
- Le collider, lui, existe : `underground.ts:28` (boîte `y −0,175`). Les combattants marchent donc sur du vide visible, et les spawns `(±3,5, 0,1, 0)` (l. 18-19) sont **dans** la dalle (z = 0).
- Cohérence avec la capture : la caméra de P1 est en `(−10, 3,7, +2)` (distance 6,5 + latéral 2, `camera/tokens.ts:8-13`, `rig.ts:96-97`) ; elle regarde le long de X, la dalle à z = 0 est vue en rasant → grand mur gris éclairé par le spot ; à droite, plinthes, caisses et chaise flottent sur le fond `#242322` (`environment.ts:145`, couleur du brouillard). La vue du dessus Blender `tools/maps-blender/out/underground-top.png` montre la même bande grise pleine largeur au milieu et une salle vide autour.
- `underground.blend` n'existe pas dans le dossier (seuls `gym.blend` et la copie du 27/10 y sont) : `export_underground.py:5` ne tournerait pas tel quel. Le script `finish_ticket13_scenes.py` le régénère (il écrit `underground.blend`, l. 220), mais attention : ses dernières lignes (223-224) rejouent aussi `gym_additions()` et réenregistrent la copie du gymnase ; n'exécuter que `underground_scene()`.

**Causes secondaires (à régler après, elles se voient une fois le sol là).**

1. Le sol sera sombre : le béton du glb vaut `#4C4A45` (mat 0 `baseColorFactor 0.30,0.29,0.27`) alors que le token `sol` est `#716252` « assez claire pour garder les combattants lisibles » (`tokens.js:201`). Désaturation 0,4 + teinte (§1.6) + fond `#242322`.
2. Éclairage : spot en `[0, 5,2, −1]`, angle 0,82 (`tokens.js:212`) = disque de rayon 5,2·tan 0,82 ≈ **5,6 m** (pénombre 0,4) dans une salle de 22 × 16 m ; les 4 ampoules du glb (aux coins, y ≈ 5,1) ne sont pas des lumières (§1.5).
3. **Caméra qui sort de la pièce** : la collision caméra (`rig.ts:106-113`, `occlusion.ts:181-195`) ne teste que les maillages de rayon 0,25-7 m ; `static_world` est exclu (rayon > 7). Aucune limite par `arena` : `arena.radius` ne sert qu'aux zones de K.O. (`gameplay/arena.ts:133`), jamais au cadrage. Le recul de 6,5 m place la caméra derrière le mur dès qu'un joueur est à moins de ~6,5 m du mur (|x| > 4,5 m sur l'axe long ; les murs sont à ±11, `underground.ts:5-6`). Les murs sont `doubleSided` (`pbrify` copie `side`) : on voit leur dos de brique de l'extérieur. Dans le gymnase (murs à ±18) c'est possible mais plus rare.

**Comment confirmer par capture (aucune ligne de code à modifier).** Lancer `?map=underground`, puis en console :
`const a = __getMapRuntime().group.getObjectByName('arena'); a.traverse(o => o.isMesh && console.log(o.material.name, new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3())))`
attendu si la cause est la bonne : le matériau `map(Concrete)` rend `(22, 16, 0.36)` au lieu de `(22, 0.36, 16)`. Contre-preuve visuelle : `o.visible = false` sur ce maillage → le grand mur gris disparaît, il reste le vide noir. Après correction : même capture, parquet visible, bbox Concrete à `y ∈ [−0,36, 0]`.

## 3. Budget réel

Source : `reports/R14-perf-assets-3d.md` (dépôt principal ; absent de ce worktree) et `tools/perf/telephone.mjs:61-73` (juge déterministe, Galaxy A55 simulé : 300 appels p95, 450 000 triangles p95, 3 écrans de pixels, 0 shader lié après 2 s). Le compteur additionne **chaque passe** de rendu (`telephone.mjs:166-183`) : ombre + une passe par vue.

| | Budget arène R14 | Gymnase (mesuré dans le glb) | Souterrain (mesuré) |
|---|---|---|---|
| Triangles | ≤ 80 000 | **336 584** (static_world 306 768 = 91 %) → 4,2× | **2 984** → 3,7 % |
| Appels de dessin / passe | ≤ 60 | 60 (1 statique + 51 pièces taguées + 8 textes) | 19 |
| Matériaux | ≤ 8 | 3 (+ 1 blanc partagé) | 9 |
| Textures | ≤ 2 × 2048 | 0 | 0 |
| Poids glb | n.c. | 1 532 556 octets | 41 984 octets |

- Total combat visé : ≤ 350 000 triangles (R14), mesuré avant le glb : 33-70 k p95 (archipel, armes autocollants, R14 « Measured »). Ajouter le gymnase donne, **par calcul** : mobile solo sans ombres ≈ 337 k + 50 k ≈ 0,4 M (au bord du plafond de 450 k) ; desktop écran scindé avec ombre ≈ (2 vues + 1 ombre) × 337 k ≈ **1,0 M** (2,2× le plafond). Non mesuré : la dernière mesure du gymnase (`reports/arenes-v1/perf-diagnostic.md`) date de l'ancien gymnase procédural (45 k triangles p95, 86 appels). À relancer : `node tools/perf/telephone.mjs --label gym-glb` après `npm run build`.
- **Marge pour des textures** (calcul, VRAM = mémoire de la carte graphique) : R14 plafonne le combat entier à 15 Mo de VRAM. Une 1024² RGBA non compressée avec mips coûte ≈ 5,6 Mo, une 512² ≈ 1,4 Mo, une 2048² ≈ 22 Mo (dépasse seule le plafond). Ce qui reste hors arène (persos, armes, HUD) n'est pas mesuré : prudence, **2 à 4 textures de 512² tuilables (≈ 6 Mo) tant que KTX2 n'est pas branché** ; KTX2 ETC1S ramène une 512² à ~175 Ko (R14). `KTX2Loader` n'existe pas dans `src/` (grep) : seul `GLTFLoader` + meshopt (`loader.ts:10`). Poids de téléchargement : les 13 JPG font 9,2 Mo ; n'en prendre que 3-4, en WebP 512² (quelques dizaines de Ko chacun).
- Le souterrain a 76 000 triangles et 41 appels de marge : c'est la map où l'on peut tester le détail sans risque.
- Les 307 k triangles de `static_world` sont la seule vraie dette de perf ; le détail à ajouter (affiches, usure) doit venir **d'images**, pas de géométrie.

## 4. Ce que le moteur sait faire côté set pieces, et ce qui manque

Ce qui existe (`engine.ts`) :
- Pièces taguées `phys_ / break_ / move_` (regex l. 803) : un corps Rapier fixe + un collider par nœud ou groupe vide (l. 798-857), forme `box | sphere | cylinder | convex` (convexe sous-échantillonné à 256 points par maillage), masse lue dans `userData.mass`. Au premier tir qui touche, le corps devient dynamique avec un coup de pied de 2,4 (phys, move) ou 3,2 (break) m/s (l. 859-871) ; le visuel suit à chaque image (l. 1457-1463). Événement `prop:triggered` émis (l. 870).
- Déclenchement par rayon de projectile seulement (`simulateProjectile`, l. 1112-1130). Le déclenchement par proximité d'un coup (`proximityTrigger`, l. 1137-1146) ne regarde que `map.props`, jamais `gymSetPieces`.
- Instanciation du décor lointain : un `InstancedMesh` par maillage du modèle, position/lacet/échelle par instance, sans collider (l. 756-781). Précédent de couleur par instance sur les dalles (l. 689-707).
- Textures de surface triplanaires (`surfaces.ts`), plateformes à sens unique, ciel panoramique peint (`sky.ts`, absent pour ces deux maps), pont scripté du gymnase (`def.gymBridge`, non défini dans `gym.ts`).

Ce qui manque pour un décor riche :
1. **Instanciation de pièces dynamiques** : les 18 chaises, 6 balles, 6 plots du gymnase sont 30 maillages séparés (30 appels) ; aucun chemin pour 18 corps partageant un seul `InstancedMesh`.
2. **Découpe spatiale / LOD** : aucun LOD (grep vide), aucun découpage de `static_world` en blocs culling-compatibles ; `pbrify` clone un matériau par maillage mais pas de fusion par zone (R14 vise « fusionné ≤ 3 par zone »).
3. **Atlas et textures dans le glb** : pas d'UV, pas de KTX2, `pbrify` perd `normalMap/aoMap/emissiveMap` (§1.3).
4. **Lumières du décor** : le glb ne peut pas porter de lampes (export les retire, le moteur n'en lit pas) ; une seule lumière « pratique » générique.
5. **AO / éclairage cuits** : rien dans le pipeline d'export.
6. **Casse** : `break_` ne diffère de `phys_` que par la force du coup ; ni éclats, ni son, ni état « cassé » visible (le « reste cassé jusqu'à la fin » vient seulement de ce que `loadMap` reconstruit tout au match suivant, l. 1362-1389).
7. **Décalques** (affiches, craie, taches) : aucun mécanisme ; tout passe par de la géométrie.
8. **Lecture caméra dans une salle fermée** : aucune limite de cadrage (§2).

## 5. Corrections classées par gain

Gain = effet visible sur « moche, plat, rien de texturé » rapporté à l'effort. Chaque ligne : effort estimé, puis mesure de réussite.

1. **Sol du souterrain** (`finish_ticket13_scenes.py:147` : `(22,.36,16)` → `(22,16,.36)`, régénérer `underground.blend` avec `underground_scene()` seulement, puis `export_underground.py`). *15-30 min.* Réussite : sortie du décodeur sur le nouveau glb, composante Concrete en bbox `x ±11, y −0,36→0, z ±8` ; capture `?map=underground` avec un parquet visible et plus de mur gris ; spawns à z = 0 posés sur le sol.
2. **Arrêter de désaturer** : `tokens.js:196` et `:214` (`decor.saturation` 0,5 / 0,4 → 0,9 ou 1 ; `teinte` → `#FFFFFF`). Uniquement des tokens. *5 min.* Réussite : captures avant/après ; saturation HSL moyenne d'un mur de brique et du parquet, au moins +40 % ; pas de bloom blanc (seuil 0,85, `tokens.js:25`).
3. **Faire matcher le sol et la lumière du souterrain** : béton du sol à la valeur du token `#716252` (ou plus clair) dans `finish_ticket13_scenes.py:145`, spot élargi (`tokens.js:212`, angle ≈ 1,1 et plus haut) et une lumière pratique à la place du `(2, 2.4, 2)` générique. *1-2 h.* Réussite : au moins 80 % du parquet avec une luminance au-dessus de L* 35 sur la capture ; le nombre de lumières reste constant au chargement (sinon recompilations, `perf-diagnostic.md` point 3) : `telephone.mjs` doit afficher « shaders liés après 2 s = 0 ».
4. **Copier l'émissif et les cartes dans `pbrify`** (`materials.ts:39-49` : `emissive`, `emissiveIntensity`, `normalMap`, `roughnessMap`, `aoMap` si présents). *1-2 h.* Réussite : les ampoules du souterrain brillent (pixel de bulbe > seuil de bloom 0,85) ; 0 nouveau programme en combat.
5. **Cuire AO et variation dans `COLOR_0`** (`export_gym.py:79-84` + équivalent pour le souterrain, qui n'a même pas de `COLOR_0`) : AO par sommet cuit dans Blender, dégradé de hauteur sur les murs, jitter de teinte par objet. *0,5-1 j.* Réussite : couleurs distinctes de 37 → plusieurs milliers ; capture avec coins assombris et murs non uniformes ; triangles et appels inchangés.
6. **Brancher des textures de détail sur les arènes** : (a) exporter un identifiant de matériau par sommet (par exemple `COLOR_1` ou `TEXCOORD_0` sans UV réelles) ; (b) étendre `surfaces.ts` pour choisir bois / brique / béton / toile par identifiant ; (c) renseigner `SURFACES[...].image` (`tokens.ts:83-88`) avec 3-4 des JPG existants réduits en WebP 512² ; (d) `surface` dans `gym.ts:23` et `underground.ts:25`. *1 j* (0,5 j pour un seul type en découpant d'abord `static_world`). Réussite : captures avec grain visible sur le parquet et les murs ; `renderer.info.memory.textures` ≤ +4 ; VRAM ajoutée ≤ 6 Mo (calcul) ; 0 lien de shader en combat.
7. **Dégraisser le gymnase** : biseaux 3 → 1 segment sur les petits objets (`sty.py:95`), 2 sur les gros ; supprimer les 15 876 triangles de texte (lettres → affiches texturées) ; découper `static_world` en ≈ 10-16 blocs par zone (ring, gradins par côté, murs par côté, scène) pour que le culling serve. *0,5-1 j.* Réussite : `telephone.mjs` : triangles p95 ≤ 450 000 et idéalement arène ≤ 80 000 ; appels p95 ≤ 300 ; capture avant/après sans perte de lecture des silhouettes.
8. **Limite de cadrage dans une salle fermée** : un `cameraBounds` par `MapDef` (souterrain : x ±10,5, z ±7,5, y ≤ 5,5 ; gymnase : ±17,5 / ±14,5) appliqué à `rig.wanted()` (`rig.ts:96-97`). *1-2 h.* Réussite : script `gameHooks` qui place P1 à x = −8 puis lit la position de la caméra (dans les bornes) ; capture sans dos de mur de brique.
9. **Décision de style à poser à Adem** (non tranchée ici) : contour d'encre + toon sur le décor interactif seulement (`addOutline`, `toon.ts:137`, ≈ ×2 appels sur ces pièces) pour que persos et décor parlent la même langue, ou décor franchement « peint ». Réussite : planche A/B/C de captures réelles avant de coder.
10. **Plus tard** : KTX2Loader (`R14`, ~0,5 j) ; instanciation des pièces dynamiques identiques ; décalques ; casse avec éclats.

Ordre conseillé : 1, 2, 3, 4 dans la même séance (≈ 3 h, rien de coûteux, effet visible immédiat sur le souterrain), puis 5 et 6 ensemble (le gros gain de « texturé »), 7 en parallèle (disjoint : `sty.py` / export), 8 isolé (`src/scene/camera/`).

Non vérifié : aucune capture après correction ; aucun fps ; VRAM et triangles par passe de l'archipel en combat = chiffres de R14, pas relus ici.
