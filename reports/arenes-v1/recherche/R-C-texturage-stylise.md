# R-C · Texturage et shading des arènes : quoi adopter pour un décor riche sous budget mobile

Date : 2026-10-27 · Décision débloquée : la technique de texturage des arènes (remplace « couleurs de sommets seules »).
Convention : **[S]** = sourcé (URL), **[M]** = mesuré dans le repo aujourd'hui, **[D]** = déduction à vérifier.

## 0. Constat sur l'existant [M]

Mesure faite en lisant l'en-tête JSON des deux glb (`public/assets/arenas/`) :

| Arène | Taille | Triangles | Sommets | Matériaux | Textures | Attributs |
|---|---|---|---|---|---|---|
| gym.glb | 1,53 Mo | 336 584 | 250 591 | 3 | 0 | POSITION, NORMAL, COLOR_0 |
| underground.glb | 42 Ko | 2 984 | 5 006 | 9 | 0 | POSITION, NORMAL (aucune couleur de sommet) |

- Le gym fait **4,2 fois le budget « arène entière » de R14 (80 000 triangles)**. Les couleurs de sommets achètent le détail avec de la géométrie : une couleur ne varie qu'aux sommets, donc pour « peindre » une rayure ou un grain il faut des sommets. Impasse mobile.
- L'underground n'a ni texture ni couleur de sommet : 9 aplats, d'où « rien de texturé ».
- Le chargeur (`src/scene/maps/materials.ts`, `pbrify`) conserve déjà `map` et `vertexColors` : **une texture dans le glb arrivera à l'écran sans changer le code de matériaux**.
- Aucun `KTX2Loader` n'est branché dans `src/` (seulement `MeshoptDecoder`). Le transcodeur Basis existe dans `node_modules/three/examples/jsm/libs/basis/`. Ni `gltf-transform`, ni `toktx`/`basisu` ne sont installés (`package.json`, `which`). À installer avant tout KTX2.

## 1. Comment les jeux visés obtiennent un décor riche

**Sourcé**
- Fall Guys : palette « saveurs de dessert », matériaux « jouet en vinyle », règles de couleur, lumière de contour, rendus composités. Ce n'est pas du détail fin, c'est de la cohérence. https://confpad.io/conferences/develop-brighton-digital-2020/the-art-of-fall-guys-ultimate-knockout
- Fall Guys encore : l'équipe a unifié tous les niveaux sous une lumière de jour cohérente parce que les joueurs se perdaient quand l'ambiance changeait trop. https://www.latimes.com/entertainment-arts/story/2020-10-02/fall-guys-anatomy-of-a-level-in-2020s-unexpected-breakout-hit
- Style Overcooked / Two Point : un artiste décrit textures peintes à la main (3D Coat) plus cartes d'AO et de courbure cuites, « miniature faite main ». https://80.lv/articles/001agt-002mrs-crafting-a-low-poly-model-kit
- Sea of Thieves : pilier « peinture », pas de haute fréquence ; la lumière lit une carte de bruit dessinée à la main à deux échelles. https://videodb.org/sea-of-thieves-tech-art-and-shader-development-valentine-kozin-gdc-2019/KxnFr5ugAHs
- Kirby : chaque monde est une matière tactile (laine, argile), pas un détail réaliste. http://tevisthompson.com/kirby-and-texture
- Règles du « peint main » : une grande forme, quelques coupes moyennes, peu d'accents ; rampes de couleur qui changent de teinte (ombres bleu-violet, lumières jaune chaud). https://3dtexel.com/stylized-pbr-textures-how-to-get-the-hand-painted-look
- Shader de peinture : une carte de pinceau à deux échelles érode les paliers de lumière. https://cyn-prod.com/stylized-paint-shader-breakdown
- Spiritfarer (2D) : aplats + passes de texture aquarelle. Source faible, indication seulement. https://videocue.io/looks/spiritfarer-painterly-cozy

**Non trouvé** : aucune source technique fiable sur les textures de Party Animals, Gang Beasts ou Mario Kart. Je ne leur prête aucun chiffre.

**Déduction [D]** : le « riche » de ces jeux vient de 4 leviers, pas d'un gros budget : (1) une rampe de teintes décalées par matière, (2) des biseaux qui accrochent la lumière, (3) un grain ou pinceau peint à basse fréquence, (4) de l'ombre de contact cuite (AO). Aucun n'exige de la haute résolution. Notre rendu actuel n'a que le levier 2 (biseaux) et un peu du 4.

## 2. Chiffres de base sur les textures compressées

| Fait | Valeur | Source |
|---|---|---|
| Texture test 2048², PNG | 3,32 Mo fichier, **21,33 Mo en mémoire GPU** | [S] Khronos https://www.khronos.org/assets/uploads/developers/presentations/3D_on_the_Web_2026_-_Best_Practices_for_Compressing_glTF_Textures.pdf |
| Même texture, KTX2 ETC1S | **0,31 Mo fichier, 4,00 Mo mémoire** | [S] idem |
| Même texture, KTX2 UASTC | 4,00 Mo fichier, 4,00 Mo mémoire | [S] idem |
| WebP/JPEG : petit fichier, mais décompressé en mémoire | 21,33 Mo (même valeur que PNG) | [S] idem |
| KTX2 reste compressé sur le GPU : environ 22 % de la mémoire d'un PNG | exemple 21 Mo contre ~95 | [S] https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXArtistGuide.md |
| 2048² avec mips, compressé | 5,59 Mo mémoire (UASTC) | [S] https://discourse.threejs.org/t/how-to-create-ktx2-correctly/40963?page=2 |
| ETC1S : le plus petit, mais artefacts en blocs ; adapté aux couleurs, pas aux cartes de données | | [S] https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/subpages/KTXArtistGuide_glTF-Transform.md |
| Commandes | `gltf-transform etc1s in.glb out.glb --quality 255` ; `uastc ... --level 4 --rdo --rdo-lambda 4 --zstd 18` | [S] https://gltf-transform.dev/ |
| UASTC : transcodage ~57 ms, plus lent à ouvrir qu'un fichier plus petit ne le laisse croire | | [S] https://dev.to/alicia_lu/draco-vs-meshopt-and-ktx2-132-loading-trials-in-threejs-lhm |

Déduit [D] : 1024² compressé avec mips ≈ 1,4 Mo ; 512² ≈ 0,35 Mo (le 2048² divisé par 4 à chaque palier). Un 512² WebP décodé = 1 Mo (R14), donc KTX2 sert surtout à la mémoire, pas au téléchargement.

## 3. Comparaison des quatre techniques (pour un décor ~22 × 16 × 6 m)

Surface à habiller [D] : sol 352 m² + murs ~456 m² + accessoires, soit ~1 000 m². Une texture unique 2048² (4,19 Mpx) donne alors **~65 px/m** : trop flou. Donc un dépliage unique pour toute l'arène est exclu ; il faut du répété.

| Critère | A. Couleurs de sommets seules | B. Atlas unique peint | C. Trim sheet + tuile | D. Lightmap (UV2) |
|---|---|---|---|---|
| Textures | 0 | 1 × 2048² | 1 × 2048² + 1 × 512² sol | +1 × 1024² |
| Matériaux (budget R14 ≤ 8) | 1 à 3 [M] | 1 | 2 à 3 | inchangé |
| Mémoire GPU [S/D] | 0 | ~5,6 Mo | ~6,0 Mo | +1,4 Mo |
| Fichier arène [D] | 1,5 Mo (mesuré, 336k tri) | ~0,3 à 0,6 Mo en ETC1S + géométrie | idem | +0,1 à 0,3 Mo |
| Triangles pour un rendu riche | très élevé : 336k [M] | modéré | **bas** (le détail est dans la texture) | indifférent |
| Densité atteignable | liée aux sommets | ~65 px/m si tout l'espace | 256 px/m sur les bandes | ~32 px/m, donc lumière douce seulement |
| Appels de dessin | 1 par matériau | 1 par matériau | 1 par matériau | inchangé |
| Détail fin (bois, lettres, rayures) | non | oui, partiel | oui, répétable | non |
| Effort script | faible (déjà fait) | moyen (bake + dépliage) | moyen (UV par axe monde) | élevé (UV2 + cuisson + chargeur) |
| Risque | explose les triangles | flou, un seul passage | planification des bandes | glTF n'a pas de slot lightmap |

Points sourcés derrière le tableau :
- Les trim sheets réutilisent une bande à n'importe quelle longueur ; une feuille 2K peut habiller un bâtiment ; densité commune sur toute la feuille. https://3dtexel.com/trim-sheets-texture-atlases-the-game-environment-workflow
- Les UV d'une trim sheet débordent de 0-1 dans le sens de répétition. https://www.beyondextent.com/deep-dives/trimsheets
- Un atlas permet le regroupement des objets qui partagent texture et matériau, donc moins d'appels de dessin. https://support.arm.com/documentation/102449/0200/Texture-atlasing
- Un atlas ne réduit pas la mémoire (le détail unique existe toujours) ; les palettes plates, oui. https://savedpixel.com/blog/reduce-draw-calls-texture-memory-stylized-games
- Lightmap : `GLTFLoader` ne fait rien de spécial, les textures sont sur le canal 0 sauf indication ; la doc dit « deuxième jeu d'UV » mais c'est périmé (`texture.channel`). https://discourse.threejs.org/t/lightmap-uses-wrong-uv-in-loaded-gltf-model/57434
- `MeshToonMaterial` expose `lightMap`, `aoMap` et `gradientMap` (filtre Nearest obligatoire). https://github.com/mrdoob/three.js/blob/r180/src/materials/MeshToonMaterial.js
- Cuisson de lumière dans l'albédo avec un matériau sans éclairage : méthode courante côté communauté three.js. https://discourse.threejs.org/t/how-to-bake-light-with-textures/52076
- Mobile : 512 à 1k pour la plupart des props, 2k seulement pour les héros. https://sunstrikestudios.com/en/blog/texturing_3d_models_for_games/
- Densité : ~512 px/m pour l'environnement courant, mobile « moitié ». https://bitsoulhosting.com/marketplace/blog/texel-density-game-assets-texture-resolution-guide · Trine : 200 px/m. https://wiki.frozenbyte.com/index.php/3D_Asset_Workflow:_Tile_Textures_and_Trimsheets

Verdict [D] : **C est la base**, A reste utile mais **à basse densité** (teinte et AO seulement), D est reporté (v1.1, zone du ring), B ne sert qu'aux décalques.

## 4. Pourquoi pas de normal map en v1 [D]

Une normal map 2048² coûte 3,53 Mo de fichier et 5,59 Mo de mémoire en UASTC [S, discourse ci-dessus] : autant que tout l'albédo. Avec un dégradé à 3 paliers, une normale détaillée change à peine le résultat ; les biseaux (déjà modélisés) et l'AO cuit portent le relief. Pas de carte de normales ni de rugosité dans l'arène.

## 5. Recette pas à pas par scripts Blender

Tout vit dans `tools/maps-blender/` (scripts canoniques, MCP pour l'essai). Valeurs de départ [D] à ajuster sur captures.

1. **Identifiants de surface.** Chaque objet reçoit une propriété `surf` parmi une liste fermée (≤ 16) : `parquet`, `caoutchouc`, `peinture_rouge`, `carton`, `metal`, `tissu`, `beton`, `papier`, etc. Le script refuse un objet sans `surf`.
2. **Feuille d'atlas 2048² (sRGB).** Disposition fixe : 8 bandes pleine largeur (hauteurs 128/256/256/256/256/256/256/384 px) pour les bords, plinthes, bandeaux, rayures ; un bloc 1024 × 512 pour les décalques (affiches, rayures, scotch, logos : cellules 256²). Génération en Python (Pillow/numpy) : aplat de base + rampe de teinte (ombre −20° vers bleu-violet, lumière +15° vers chaud) + bruit pinceau à 2 échelles (64 px et 8 px, amplitude ±6 % de valeur) + 3 coups de lumière peints par bande. Marge de 8 px entre bandes (évite le saignement des mips).
3. **Tuile de sol 512²** (répétée, `RepeatWrapping`) : parquet ou béton peint, 256 px/m soit 2 m par tuile. Le sol du ring en dépend, le logo central est un décalque.
4. **Dépliage par axe monde (le cœur du gain).** Pour chaque face, UV = coordonnées monde projetées selon la normale dominante, divisées par la taille de tuile, puis décalées dans la bande du `surf`. Cible : 256 px/m sur les murs et accessoires, 128 px/m sur le fond lointain.
```python
import bmesh
def uv_world(obj, band_v0, band_h, px_m=256, sheet=2048):
    bm = bmesh.from_edit_mesh(obj.data) if obj.mode=='EDIT' else bmesh.new(); bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify(); k = px_m/sheet          # 1 m monde = k unité UV
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1,2),(0,2),(0,1)][ax]
        for l in f.loops:
            p = obj.matrix_world @ l.vert.co
            l[uv].uv = (p[a]*k, band_v0 + (p[b]*k) % band_h)  # tuile le long de U, borne en V
```
5. **Contrôle de densité (mesurable).** Pour chaque face : `px_m = sqrt(aire_UV / aire_monde) * 2048`. Le script échoue si la médiane sort de ±25 % de la cible ou si une face dépasse ±50 %.
6. **Couleurs de sommets, basse densité.** Cuire l'AO (Cycles, 64 échantillons) dans `COLOR_0` comme aujourd'hui, puis multiplier par une variation de valeur ±6 % par bruit de Voronoï (teinte « fait main »). Objectif : **≤ 80 000 triangles**, donc moins de sommets à colorer ; l'AO fin passe par la cuisson vers l'albédo des props (étape 7).
7. **Cuisson de contact (props uniques seulement).** Pour 5 à 10 accessoires héros : `bpy.ops.object.bake(type='AO', margin=8)` vers un 512², multiplié dans leur cellule d'atlas. Marge ≥ 8 px [S] (doc Blender : la marge évite les coutures au filtrage et aux mips) https://docs.blender.org/manual/en/4.0/render/cycles/baking.html
8. **Décalques.** Quads de 2 triangles posés sur sol et murs (rayures, scuffs, ruban, affiches de Nigel), UV dans le bloc de décalques ; fusionnés dans le maillage statique donc **0 appel de dessin en plus**.
9. **Export.** `export_format='GLB'`, `export_apply=True`, garder `TEXCOORD_0` et `COLOR_0`, **sans** `TEXCOORD_1` en v1. Images en PNG propre (pas de JPEG) avant compression.
10. **Compression.** Redimensionner puis `gltf-transform etc1s in out --quality 255` pour l'albédo (essayer `--quality 128` ensuite) ; si un dégradé montre des bandes, passer cette seule texture en `uastc --level 2 --rdo`. Puis `meshopt`. Vérifier avec `gltf-transform inspect` que les mips sont présents.
11. **Chargeur.** `GLTFLoader.setKTX2Loader(new KTX2Loader().setTranscoderPath(...basis/).detectSupport(renderer))` ; `texture.anisotropy = 4` sur l'atlas et la tuile (sol vu en biais) ; matériau décor passé en `MeshToonMaterial` avec `map`, `vertexColors` et la rampe 3 paliers partagée (`src/scene/render/toon.ts`), pour s'accorder aux persos et armes (aujourd'hui `pbrify` le met en Standard : incohérence à trancher avec Adem) ; préchauffage `compileAsync` avant le combat.
12. **Porte de sortie** (aucun merge sans) : capture du jeu à la caméra de combat, copie en niveaux de gris (2 à 3 groupes de valeurs), gym A/B avant/après regardé par Adem, mesure `tools/perf/telephone.mjs`.

Option v1.1 si le sol paraît encore plat : lightmap 1024² sur le seul ring (UV2 « Lightmap Pack », cuisson `DIFFUSE` avec `pass_filter={'DIRECT','INDIRECT'}`, marge 4 px), chargée à la main (`mat.lightMap = t; t.channel = 1; t.colorSpace = LinearSRGBColorSpace`). Coût : +1,4 Mo mémoire. [S : doc Three.js MeshStandardMaterial https://threejs.org/docs/pages/MeshStandardMaterial.html]

## 6. Couleur et lumière (color script) [D]

- Un script de couleur par arène dans `src/art/tokens.js` : 1 teinte dominante, 1 teinte d'accent réservée au gameplay, 1 neutre ; ombres décalées vers le froid, lumières vers le chaud ; contour sombre teinté (jamais noir pur sur les teintes chaudes).
- Chapitre 1 (soirée officielle) : lumière chaude de projecteurs sur le ring, gradins plus froids. Chapitre 2 (clandestin) : peu de sources chaudes, murs sombres, accessoires clairs pour la lisibilité. Contrôle : en niveaux de gris, combattants plus clairs ou plus sombres que le fond de 25 % de valeur au moins.
- Contour : coque inversée comme aujourd'hui (R14), pas de post-traitement.

## 7. Questions ouvertes

- Polyfork (packs du gym) : licence « pas de redistribution des fichiers » (`ASSETS.md`). Cuire leurs textures dans notre atlas pourrait compter comme redistribution : non tranché, éviter. Textures CC0 à repeindre (Poly Haven, ambientCG) : licence non vérifiée dans cette recherche.
- GPU du Galaxy A55 : formats ASTC/ETC2 supposés, non vérifiés ; `KTX2Loader` choisit selon `detectSupport`, donc pas bloquant, mais la mémoire réelle (ASTC 8 bpp contre ETC2 4 bpp) change de ×2. À mesurer sur le simulateur.
- Seuil de banding de l'ETC1S sur nos dégradés : à décider sur le premier atlas encodé (taille mesurée, pas estimée).

## Règles applicables à BROSKIS

1. Un matériau de décor par type (atlas, sol, éventuellement verre) : **≤ 3 matériaux** et **≤ 3 textures** par arène.
2. Textures de décor en KTX2 uniquement : **atlas 2048² + sol 512² ≈ 6 Mo de mémoire GPU** au plus ; jamais de WebP/PNG résident sur une arène.
3. **256 px/m** sur murs, bandes et accessoires, **128 px/m** pour le fond ; médiane mesurée à ±25 % de la cible par le script.
4. **≤ 80 000 triangles** par arène (le gym actuel en a 336 584) ; **≤ 60 appels de dessin** par arène, ≤ 250 pour le combat.
5. Couleurs de sommets réservées à l'AO et à la variation de valeur (±6 %), pas à la peinture de motifs.
6. Pas de normal map, de rugosité ni de lightmap en v1 ; relief = biseaux + AO + albédo peint.
7. Chaque surface vient d'une liste fermée de ≤ 16 `surf` et d'une rampe de teinte décalée (ombres froides, lumières chaudes).
8. Détail fin (rayures, affiches, scuffs) en décalques fusionnés dans le maillage statique, **0 appel de dessin en plus**, ≥ 40 décalques répartis sur le gym.
9. Fichier arène (glb compressé) **≤ 3 Mo** ; ETC1S d'abord, UASTC seulement pour la texture qui montre du banding.
10. Aucun merge sans : capture à la caméra de combat + copie en niveaux de gris + `tools/perf/telephone.mjs` dans le budget + A/B regardé par Adem.

## Recommandation chiffrée unique

Passer les arènes en **« trim sheet + tuile de sol + couleurs de sommets légères »** : par arène **3 matériaux, 2 textures KTX2 (atlas 2048² ETC1S + sol 512²) ≈ 6 Mo de mémoire GPU et 0,3 à 0,6 Mo de fichier, ≤ 80 000 triangles, ≤ 60 appels de dessin, 256 px/m**, pas de lightmap ni de normal map. Piloter d'abord le gym (le plus lourd : 336k → ≤ 80k triangles) en une passe de script, comparer A/B à l'écran, puis généraliser à l'underground. Estimation [D], à confirmer par le premier encodage et la mesure `telephone.mjs`.
