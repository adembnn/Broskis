# Gymnase v3 dans le moteur (lot K) : rapport

Branche `assets/gym-lot-k` (poussée). Lancer : `?map=gym`. Planche : `lotK-gym-moteur.jpg` ; captures 1600x900 : `lotK/moteur-*.png` ; sorties brutes : `lotK/gym-engine.json`.

## Ce qui est fait
1. **Export rejouable** `tools/maps-blender/gym3_export.py` (sans interface) : reconstruit la scène par `gym3.build_scene()` (sans l'alpha-clip de Blender, le moteur découpe à 0,5), écrit `public/assets/arenas/gym.glb` (WebP, hiérarchie et noms `static_/phys_/break_/move_`, extras `mass` / `collider` / `friction`), `src/scene/maps/gymColliders.ts` (généré) et `lotK-gym.manifest.json`. Modes : `export [--tex]`, `dump`, `occl`. Quand les lots C/F/G/I arrivent : relancer `blender -b --factory-startup --python tools/maps-blender/gym3_export.py -- export` (ajouter `--tex` si les textures ont changé). Un ecart de plus de 5 cm entre les cotes codées (sol, ring, scène, gradins) et la scène arrête l'export (code 2).
   - Tous les émissifs passent dans UN matériau `M_glow` (force cuite dans COLOR_0, gain en extras) : 6 matériaux emissifs deviennent 1 appel de dessin. Sommets orphelins supprimés (1412). Une seule fente par matériau.
   - Contour d'encre : cuit dans le maillage (coque inversée rangée dans `M_props`), culling des faces arrière de `M_props` conservé : visible sur chaque objet des captures.
2. **MapDef** `src/scene/maps/gym.ts` : ring 16 m (tablier 1,13 m), apparitions du joueur / du duel (sur le ring) / des 3 bots (plan R-I : Charger, Heavy au sol, Shooter sur la scène), `cameraBounds`, sol + murs + plafond + ring + 8 marches de ring + 4 poteaux + scène (1,2 m) + escalier de scène + gradins en 5 marches (multi-boîtes) en données (`gymColliders.ts`), prêts dès le premier tour.
3. **Accessoires** : 26 pièces `phys_/break_/move_` ont un corps Rapier (box / cylinder) réveillé par un coup ; chariots à roulettes (friction 0,12, règle « minimum »). `move_bleachers` : collider `none` (décor fixe, ses marches sont dans la MapDef). `static_stage` : collision de scène dans la MapDef (même source).
4. **Loader** `glbArena.ts` : émissifs à couleur de sommet, matériaux fusionnés par nom, `collider: none`, ombres limitées aux nœuds marqués (`shadowOnlyTagged`), visuel des accessoires jamais dupliqué. La piscine garde son comportement (aucune option activée pour elle).
5. **Découpe de vue** `src/scene/camera/cutaway.ts` : le décor fusionné ne peut pas s'estomper objet par objet (un maillage = toute la salle). Le shader des matériaux de l'arène trame (Bayer 4x4) puis abandonne tout fragment situé entre la caméra de la vue et un combattant, dans un cône de 1,7 m côté caméra à 0,75 m côté combattant (0,5 m devant le combattant épargnés). Aucun appel de dessin en plus, hors gymnase aucun matériau n'est patché.

## Choix pris sans question
- Ropes du ring sans collision (on peut les sauter ; le ring n'est pas obligatoire) ; poteaux avec collision.
- Gradins fixes (non réveillés) : 9000 kg ne bougeaient pas de toute façon.
- Fondu : découpe par shader (trame) plutôt que clones de matériaux : seule solution qui marche sur du décor fusionné sans ajouter d'appels de dessin.
- Caméra : hauteur max 4,8 m (la rampe de projecteurs du ring pend à 4,95 m ; à 5,6 m la caméra montrait ses boîtiers en gros plan), z de -10,3 à 12,8 (gradins et scène exclus).
- Ombres : seul le ring (structure + poteaux) en projette en plus des accessoires et des combattants ; avant, toute la charpente et le plafond projetaient (coût de la passe d'ombres, et plafond entre la lumière et le sol).

## Preuves (sorties réelles)
- Export : `EXPORT OK ... gym.glb 4 Mo ; 64 objets ; 81216 triangles ; collisions statiques 31`. `npm run verifier` : exit 0 (harnais, tsc + vite build, captures : « Aucune erreur console »), deux fois (avant et après le dernier changement).
- Match : `startMatch({ split: true })` avec `?map=gym` -> `gameState.phase === 'fight'`, `mapId: 'gym'`, `__mapInfo` : 26 accessoires physiques, 10 maillages fusionnés. Console : 0 erreur, 1 avertissement du compilateur GPU (ANGLE X4122, précision, sans effet).
- Mesure Galaxy A55 simulé (`node tools/perf/telephone.mjs --map gym`, build de production, 40 s ; PC i7-13650HX sans frein CPU), à chaque étape :

| | ombres partout (1re mesure) | ombres du ring seulement (finale) | témoins : archipel / piscine |
|---|---|---|---|
| i/s moyen / 1 % bas | 88,3 / 17,1 (ÉCHEC) | 131,5 / 39,8 | 137,6 / 49 ; 142,1 / 60,5 |
| tâches > 50 ms | 9 (ÉCHEC) | 0 | 1 ; 2 |
| appels de dessin p95 / triangles p95 | 119 / 168 633 | 124 / 122 469 | 119 / 59 391 ; 124 / 73 198 |
| shaders liés après 2 s | 1 (ÉCHEC) | 1 (ÉCHEC) | 0 ; 0 |
| erreurs console | 0 | 0 | 0 |

- **Appels de dessin** : l'arène seule en compte 52 en passe principale (10 maillages fusionnés + 42 maillages d'accessoires) : sous les 60 visés. Le total p95 de 124 inclut la passe d'ombres, les 2 combattants, leurs armes et le HUD ; il égale celui de la piscine (124). Cause du reste : 42 maillages d'accessoires (un par matériau et par pièce : props + décalque + émissif) ; les réduire demande de fondre les décalques dans la feuille props (lots de textures).
- **Triangles** : 81 216 pour la scène (budget 80 000 dépassé de 1,5 %), 122 k p95 en jeu contre 73 k pour la piscine ; les fans en carton (10 k) et la charpente (8 k) pèsent le plus.

## Artefacts regardés (8 captures 1600x900 ouvertes à 100 %, planche `lotK-gym-moteur.jpg`)
Aucun « propre » : liste honnête.
1. **Trame de la découpe de vue** visible (grain en pois) sur les cordes, balustrades et ballons proches de la caméra ; gros disque tramé quand un bouquet de ballons de poteau passe devant l'objectif (captures 03, 08). C'est le prix du fondu sur décor fusionné ; à régler (rayon `CUTAWAY.proche`) ou à remplacer par un vrai alpha si Adem juge le grain trop voyant.
2. **Un shader lié après 2 s** (variante de profondeur d'ombre, 34 ms), non reproduit en dev ni en préproduction sur 40 s : cause non trouvée. Seul critère du téléphone encore en échec.
3. Lampes de la rampe de projecteurs du ring visibles en gros plan dans les coins hauts quand la caméra est sur le ring (08).
4. Halos blancs saturés sur les lampes de poteau et sur les éclats d'armes (bloom) ; les persos gris pâle et les armes marron plates sont ceux du jeu (hors lot).
5. Captures 03, 04, 05, 07 : éclat blanc du joueur, c'est un effet de ramassage d'arme du jeu qui tombait au moment de la prise.
6. Lumière : clé du gymnase baissée de 1,7 à 1,25 (le point chaud lavait l'étoile) ; non comparée au rendu Blender à l'aide d'une mesure.
7. Non testé : le jeu à 3 bots (moteur à 2 combattants), les accessoires réveillés par de vrais coups pendant un combat long, le palier graphique bas (la découpe de vue y est active aussi).

# Phase 2 : lots 0, A-J fusionnés, casse du lot J, budgets

Branche `assets/gym-lot-k` = `assets/gym-integration` (lots 0, A-J) + `main` + la piscine. Planche : `lotK2-gym-moteur.jpg` (9 captures 1600x900 : 8 vues + la casse, dans `lotK/`).

## Ce qui change
1. **Export rejoué** (`gym3_export.py -- export --tex`) : parquet chaud (F), ring (C), chaises (G), objets mobiles (I), morceaux (J). Deux corrections de l'export lui-même : `--tex` passe maintenant par `gym3_tex_mobilier.main()` (`gym3_tex.main()` seul perdait les cases `jcard_*` et plantait la scène des juges : la fusion du lot F n'avait pas rebranché les décalques du mobilier) ; les racines `break_*` (empties) sont exportées avec leurs morceaux (sinon le glb les aplatit). `colbox_*` (gradins 5 boîtes, scène 7 boîtes) sont lus dans la scène et écrits dans `gymColliders.ts` ; la pose cassée de chaque morceau est convertie dans le repère glTF (`casse_pos` / `casse_quat`, relative à la racine).
2. **Casse (lot J) dans le moteur** : une racine `break_<nom>` est une pièce à un seul corps fixe tant qu'elle est entière. Au premier coup (`triggerProp`), son corps disparaît, `cache_si_casse` / `visible_si_casse = 0` cachent le halo, et chaque morceau (`break_<nom>_pN`, hors `tapis`) devient un corps dynamique (box réduite de 10 %, `mass`, impulsion qui l'écarte du centre et du coup). Ils restent où ils tombent jusqu'à la fin du combat ; la map est neuve au combat suivant (`loadMap` reconstruit tout). Un morceau tombé sous le sol ou hors de la salle 4 s après la casse retourne à sa pose cassée du fichier (cette branche n'a jamais eu à servir dans les tests).
3. **Appels de dessin : 14 pour l'arène** (budget 60). Les accessoires (phys_, break_, move_ : 55 instances de props, 12 de décalques, 2 d'émissifs, 1 de terrain) vivent dans 4 `BatchedMesh` (un par matériau) ; le décor fixe fusionné fait 10 maillages. Sans cela : 52 appels avant le lot J, environ 85 avec ses 38 morceaux. Le groupement est une option de la MapDef (`batchPieces`), la piscine ne l'utilise pas. Risque connu : `BatchedMesh` demande `WEBGL_multi_draw` (présent sur les GPU mobiles courants) ; sans l'extension three.js dessine instance par instance, correct mais plus lent.
4. **Triangles : 77 811** (budget 80 000), contre 80 916 mesurés au départ. 3 105 triangles invisibles retirés du décor fixe seulement (jamais des accessoires : ils basculent, leur dessous se verra) : dessous des objets posés sur le parquet et coques d'encre sous le sol (422), dessus du toit et du plafond (116), faces extérieures des panneaux de mur (44), dos des cartons de fans (2 523 : dos tourné vers le nord pour les gradins, vers le sud pour ceux de la scène, et face avant de leur coque d'encre, éliminée par le culling). Les contours d'encre visibles ne changent pas (captures).
5. **Shader lié après 2 s : plus observé.** Il apparaissait dans les 2 mesures de la phase 1 (variante de profondeur, 34 ms) et dans aucune des 6 mesures de la phase 2. Cause la plus probable, non prouvée : chaque accessoire était un maillage propre, hors du cadre d'ombre au départ, donc sa variante de profondeur n'était compilée qu'à sa première apparition dans ce cadre ; avec les BatchedMesh tous les accessoires sont dans la scène dès la précompilation. Je n'ai pas isolé la cause avec une expérience : à garder en surveillance.

## Preuves (sorties réelles)
- `npm run verifier` : exit 0 (« Aucune erreur console »), après le dernier changement de code.
- `startMatch({ split: true })` sur `?map=gym` : `phase === 'fight'`, `mapId: 'gym'`, 26 accessoires, 10 maillages fusionnés + 4 BatchedMesh, `arenaDraws: 14` (`lotK/gym-engine.json`). Console : 0 erreur, 1 avertissement du compilateur GPU (ANGLE X4122, précision).
- **Casse testée par script** (`node tools/arenes/gym-engine.mjs casse` ; `__gymHit` = le chemin d'un coup) sur les 9 racines : morceaux obtenus 4 / 4 / 4 (rangées de chaises), 3 (caisses), 4 (boîtier), 5 (table des juges : 6 morceaux dont le tapis, qui reste), 4 (stand de merch), 5 (stand de Nigel), 4 (distributeur) ; la racine disparaît du suivi physique ; le halo du boîtier passe de visible à caché (décalques visibles 12 -> 11) ; aucun morceau sous le parquet 3,8 s après ; un 2e coup sur un objet cassé ne change rien (54 -> 54 corps).
- **Téléphone simulé** (`telephone.mjs --map gym`, build de production, 40 s, PC i7-13650HX **saturé à 100 % par d'autres sessions pendant toutes les mesures** : le témoin archipel échoue lui aussi dans les mêmes conditions) :

| mesure | i/s moyen | 1 % bas | tâches > 50 ms | 1er combat | appels p95 | triangles p95 | shaders > 2 s |
|---|---|---|---|---|---|---|---|
| gym (meilleure) | 134,1 | 36,2 | 2 | 9 770 ms (ÉCHEC) | 86 | 97 349 | 0 |
| gym (2e) | 119,5 | 15,8 (ÉCHEC) | 5 | 12 274 ms (ÉCHEC) | 87 | 100 079 | 0 |
| archipel (témoin, avant) | 104 | 9,7 (ÉCHEC) | 35 (ÉCHEC) | 8 649 ms (ÉCHEC) | 98 | 33 418 | 0 |
| archipel (témoin, après) | 134 | 33,6 | 5 | 9 139 ms (ÉCHEC) | 109 | 35 910 | 0 |

**Tous les critères ne passent pas** : dans la meilleure mesure gym, seul « 1er combat » échoue, avec un témoin archipel qui échoue aussi (8,6 et 9,1 s) sous la même charge. Je n'ai donc pas la preuve d'un passage complet sur machine calme ; la phase 1 avait 6 037 ms sur machine moins chargée. Les compteurs de charge GPU (appels, triangles) ne dépendent pas de la charge du PC et passent largement. Reste à refaire quand le PC est libre.

## Artefacts regardés (captures 01 à 09 ouvertes à 100 %)
Pas de « propre » : liste.
1. Grain de la découpe de vue (inchangé) : cordes, ballons de poteau, panier de basket proches de la caméra (03, 06, 07, 08), disque tramé net quand un bouquet de ballons passe devant l'objectif (08).
2. **Intérieur noir du ring** : quand la découpe traverse le tablier ou la jupe du ring (combattant au sol collé au ring, caméra au-dessus), on voit l'intérieur creux : noir (capture 09, vue de gauche). Le ring est creux dans le fichier ; à traiter si Adem le voit (face intérieure de teinte unie dans le ring).
3. Halos blancs saturés (lampes de coin, éclats d'armes) : bloom, inchangé.
4. Casse (09) : morceaux de caisses et de chaises bien visibles et posés ; mais 3,8 s après la casse, deux morceaux (distributeur : 2,06 m, stand de Nigel : 2,17 m) étaient encore à plus de 2 m de haut (posés sur un autre morceau ou encore en mouvement) : je n'ai pas vérifié leur repos. Les morceaux sont des sous-objets entiers (lot J, défaut n°1 : pas de fracture).
5. Aucune des 9 captures ne montre de face manquante sur les cartons de fans, les gradins, les murs (le retrait des dos y a été regardé en gros plan sur 02 et 06).
6. Non testé : 3 bots, partie longue avec casse en série, palier graphique bas, appareil sans `WEBGL_multi_draw`.
