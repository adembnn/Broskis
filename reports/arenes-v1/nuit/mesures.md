# Passe de nuit de la piscine (#13) : mesures
Rien de visuel n'est retenu. Captures du vrai moteur (Playwright, Chromium), `?map=pool&fond=c4[&nuit=A|B|C]`, adversaire immobile, monde gelé pour les masques. Héros mesuré = le Knight en sweat rouge des captures (pas le vermillon `#AF430B` de la palette B2 : le moteur n'a pas encore le héros final). Bruts : `ref/`, `A/`, `B/`, `C/` (`mesures-*.json`, `synthese-*.txt`, `rendu.json`).

## Méthode (832×384, caps 0/90/180/270, pire cap affiché)
- Sol = carrelage du bassin (sol, pente, parois) : masque exact par image d'identifiants (matériau `M_terrain` sous y = -0,05 en vert, tout le reste en magenta), hors héros et hors accessoires. Luminance 0-255 = Rec. 709 sur le sRGB de l'image.
- Fond = pixels du panorama c4 (masque par image à panorama caché). Contraste = (L clair + 0,05) / (L sombre + 0,05), luminance relative linéaire ; vision normale, protanopie, deutéranopie, tritanopie (Machado 2009, sévérité 1). Héros contre la **médiane** du sol ; « pire » = pire du 10e et du 90e centile du sol.
- Écrasés = luminance < 20/255 sur l'image entière sans interface (l'encre des contours compte : 8 % pour la référence).

## Résultats
| | Réf | A nuit douce | B les phares | C heure bleue |
|---|---|---|---|---|
| luminance moyenne du sol (0-255) | 162,6 | 96,5 | 82,4 | 88,2 |
| sol : 5e centile le plus bas / part sous 90 (pire cap) | 38,5 / 17 % | 16,9 / 37 % | 10,6 / 67 % | 11,1 / 52 % |
| saturation HSV moyenne (image) | 0,59 | 0,59 | 0,62 | 0,76 |
| pixels écrasés, moyenne / max | 8,4 / 10,8 % | 16,3 / 17,6 % | 24,6 / 26,0 % | 10,1 / 13,6 % |
| héros / sol (médiane) normal · protan · deutan · tritan | 2,0 · 2,4 · 1,8 · 2,0 | 1,5 · 1,9 · 1,3 · 1,4 | 1,1 · 1,1 · 1,3 · 1,2 | 1,1 · 1,2 · 1,0 · 1,1 |
| héros / sol, pire des extrêmes (normal) | 1,0 | 1,6 | 2,0 | 1,8 |
| héros / fond (médiane) normal · protan · deutan · tritan | 2,9 · 2,4 · 3,2 · 3,0 | 1,9 · 1,6 · 2,2 · 2,1 | 2,8 · 2,3 · 3,2 · 3,0 | 1,2 · 1,2 · 1,3 · 1,1 |
| lumières dynamiques (hors hémisphère) | 2 (clé + ponctuelle à 0) | 3 (clé + 2 spots) | 3 | 3 |
| exposition / console | 1,1 / 0 erreur | 1,0 / idem | 1,0 / idem | 1,0 / idem |

**Aucune variante n'atteint 3:1 entre le héros et le sol, et la référence non plus (2,0).** Le sweat rouge a une luminance maximale d'environ 0,2 ; un sol à 90/255 (L 0,10) donne au mieux 1,7:1. Les deux exigences (sol ≥ 90/255 et héros ≥ 3:1 sur le sol) ne tiennent pas ensemble avec ce héros : il faut un sol plus sombre que 60/255 hors flaques, ou un héros plus clair. Un essai de B avec rond de lumière à 5 (héros presque blanc) a donné 2,4:1 contre le sol et 9:1 contre le fond, mais le héros était brûlé : non gardé. Le héros se détache surtout par la teinte (rouge chaud sur bleu/jaune) et par le rond de lumière.
Sol ≥ 90/255 hors faisceaux (critère de A) : **non tenu** (A : moyenne 96, mais 37 % des pixels sous 90, dont les ombres de la lune).

## Coût
`node tools/perf/telephone.mjs --map pool --secs 40 --url "http://localhost:5201/?fond=c4&nuit=X"` (Galaxy A55 simulé, serveur de **développement** : `?nuit` n'existe qu'en développement ; PC sans frein CPU, score 98,8 contre cible 103,6) :
| | i/s moyen | 1 % bas | pire image | tâches > 50 ms | appels p95 / max | triangles p95 | verdict |
|---|---|---|---|---|---|---|---|
| Réf | 141,6 | 52,8 | 111 ms | 3 | 122 / 140 | 61 248 | PASSE |
| A | 140,7 | 43,8 | 97 ms | 2 | 140 / 157 | 70 514 | PASSE |
| B | 141,2 | 48,1 | 97 ms | 2 | 142 / 157 | 71 376 | PASSE |
| C | 141,1 | 46,7 | 104 ms | 3 | 137 / 145 | 69 752 | PASSE |
Une première série, lancée pendant que d'autres sessions chargeaient le PC, avait donné ÉCHEC (B : 26 i/s, résolution baissée par le gouverneur) : bruit de machine, pas de réglage ; la série ci-dessus est la seconde, PC calme. Le surcoût réel est de l'ordre de +11 ms par image au plein écran du A55 en `q=high` (`nuit-fps.mjs`, bruité) : spots ≈ 3 ms, flaques ≈ 3 ms, faisceaux ≈ 1 ms, anneau de décor ≈ 3 ms. Anneau de décor : 8 400 triangles, 9 appels (instances). Total B : 73 354 triangles max (budget 80 000), +17 appels au pire contre la référence.

## Contrôles
- `npm run verifier` : build « ✓ built in 1.14s », « Images/seconde : 60 », « Aucune erreur console. », `exit verifier=0` (`verifier.log`).
- Autres maps (`tools/arenes/autres-maps.mjs`, 832×384, caméra posée, avant = `3bd7364`) : panoramas identiques (0 pixel de différence) pour archipel, galion (6 361 px dans les deux versions, eau animée), cuisine ; images complètes : archipel 981 px (bruit entre deux exécutions de l'avant : 2 141), galion 18 616 (bruit : 50 490), **cuisine 211 px d'écart de 1/255, alors que deux exécutions de l'avant donnent 0** : non expliqué (sans `?nuit`, `installerNuit` ne fait rien ; à revérifier à froid). Pas « au pixel près » démontré pour la cuisine.
- Herbe : couleur de remplacement du gazon forcée en magenta puis captures aux 4 caps (832×384 et 1600×900) : 0 pixel de gazon sur le terrain (`nuit-herbe.mjs`, `herbe/`). Les 58 à 405 pixels « magenta » détectés sont le visage du héros.
- Textures du bitume (1024, 16 cases) et du kit (8 cases) : 24 PASS / 0 FAIL à `tex_cartoon_audit.py` sans toucher à ses seuils (`audit-textures-nuit.txt`). Voitures : 20, 0 chevauchement (test de boîtes orientées au chargement).

# Variante D « phares et bassin éclairé » (à partir de B)
`?map=pool&fond=c4&nuit=D`. Images : `planche-nuit-D-832.png` et `planche-nuit-D-1600.png` (référence | B | D, caps 0/90/180/270), `D/fond-nuitD_*`. **Le héros est repeint en vermillon `#AF430B` dans les trois colonnes** (le vrai héros n'existe pas : seul le rouge de la texture de palette du Knight est remplacé par `--vermillon` de `nuit-captures.mjs`, le casque reste gris). Mesures du torse = pixels rouges du héros (R > 90, sans le dégradé sombre de l'arme), contre le sol (médiane du carrelage du bassin) et contre le fond ; pire des 4 caps ; `ref-v/`, `B-v/`, `D/` (`mesures-*.json`, `torse-D.txt`).

| 832×384, 4 caps | Réf | B | **D** |
|---|---|---|---|
| luminance moyenne du sol (0-255) | 162,6 | 83,0 | **152,3** |
| sol : 5e centile le plus bas / part sous 90 | 38,6 / 17 % | 10,7 / 67 % | 52,9 / 15 % |
| torse / sol, normal · protan · deutan · tritan (pire cap) | 2,6 · 4,1 · 2,0 · 2,5 | 1,1 · 1,0 · 1,1 · 1,1 | **4,1 · 5,6 · 3,3 · 4,0** |
| héros entier (casque gris compris) / sol, normal · deutan | 2,0 · 1,8 | 1,1 · 1,3 | 3,2 · 2,8 |
| torse / fond, normal · protan · deutan · tritan | 2,9 · 2,0 · 3,4 · 3,2 | 2,5 · 1,9 · 2,9 · 2,7 | 2,0 · 1,6 · 2,3 · 2,1 |
| saturation moyenne · pixels écrasés (moy. / max) | 0,59 · 8,4 / 10,8 % | 0,61 · 23,1 / 25,3 % | 0,64 · 13,8 / 15,9 % |
| lumières dynamiques (hors hémisphère) | 2 | 3 | 3 (clé + 2 ronds, cartes d'ombre 1024) |

Demandes : sol ≥ 150 en moyenne **tenu** (152) ; torse vermillon contre sol ≥ 3:1 en vision normale **tenu** (4,1 au pire cap) et ≥ 2,5 en deutéranopie **tenu** (3,3). Contre le **fond** (la nuit derrière la clôture), D n'a que 2,0:1 (la référence 2,9) : le torse est sombre (L ≈ 0,07) devant un fond sombre ; il n'était pas demandé, à décider.
Perf (`telephone.mjs --map pool --secs 40`, A55 simulé, serveur de développement, PC calme) : D 142,6 i/s, 1 % bas 69,4, pire image 97 ms, appels p95 141 (max 166), triangles p95 73 500 (max 75 354 ; budget 80 000), PASSE ; référence 142,6 / 71,1 / 104 ms / 132 / 62 476. Deux autres passages de D : 145 appels / 73 542 triangles (PASSE) et un premier à 207 / 118 363 (PASSE au verdict mais hors budget triangles) **non reproduit et non expliqué** (la mesure en page, hors harnais, donne 119-127 appels / 69 200 triangles). Anneau de décor D : 10 800 triangles, 9 appels, 16 voitures, 0 chevauchement.
`npm run verifier` : « Images/seconde : 61 », « Aucune erreur console. », `exit verifier=0` (`verifier-d.log`).
**Cuisine (211 px)** : c'est du bruit. Quatre exécutions comparées (`autres-maps-d/`, `3bd7364` contre aujourd'hui, mêmes caméras) : avant1/avant2 20 px, après1/après2 307 px, avant/après 44 à 283 px, **tous d'un seul niveau (1/255)** ; panoramas identiques (0 px). Cause probable, non isolée : le vacillement des lumières (`la-light-flicker`, ±8 % sur `real`, le temps réel qui court même quand le monde est gelé) ; sans `?nuit`, `installerNuit` ne fait rien. Archipel et galion bougent bien plus d'une exécution à l'autre (467 / 88 413 px entre deux « avant »).

# Variante D, itération 2 (cônes de poteaux, liseré en pixels, accessoires neutres, ombres de contact, voitures)
Images : `planche-nuit-D2-832.png` et `planche-nuit-D2-1600.png` (référence | D avant | D après, caps 0/90/180/270, héros repeint en vermillon `#AF430B` partout), `D/` (après), `D-avant/` (avant). Mesures : `D/torse-D.txt`, `D/mesures-D.json`.
| 832×384, 4 caps | Réf | D avant | **D après** |
|---|---|---|---|
| luminance moyenne du sol | 162,6 | 152,3 | **145,2** (demande : ≥ 150 : **non tenu**, −7) |
| sol : 5e centile le plus bas / part sous 90 | 38,6 / 17 % | 52,9 / 15 % | 48,6 / 16 % |
| torse vermillon / sol, pire cap : normal · protan · deutan · tritan | 2,6 · 4,1 · 2,0 · 2,5 | 4,1 · 5,6 · 3,3 · 4,0 | **4,0 · 5,4 · 3,3 · 3,9** (demande : ≥ 3,3 en deutéranopie : tenu, à 0,01 près) |
| torse / fond | 2,9 · 2,0 · 3,4 · 3,2 | 2,0 · 1,6 · 2,3 · 2,1 | **non mesurable** : le panorama n'occupe plus que < 50 pixels du cadre (la pente du bitume, les voitures et les cônes le recouvrent) |
| saturation moyenne · pixels écrasés (moy. / max) | 0,59 · 8,4 / 10,8 % | 0,64 · 13,8 / 15,9 % | 0,66 · 11,0 / 13,4 % |
Le sol perd 7 points de luminance moyenne à cause de l'ombrage doux des parois et des ombres de contact voulus (demande c) : le seuil de 150 est manqué ; il se rattrape en montant `bassin.gain` (0,75) de quelques points, au prix d'un fond de bassin plus plat, à décider.
Coût (A55 simulé, serveur de développement, **PC chargé par d'autres sessions pendant cette série**) : trois passages alternés réf / D : réf 116,6 · 85,2 · 92,1 i/s (appels p95 203 · 143 · 202, triangles p95 107 000 · 63 000 · 107 000), D 88,3 · 128,2 · 86,7 i/s (appels p95 210 · 147 · 212, triangles p95 118 600 · 74 700 · 118 500). **La référence échoue elle aussi** (1 % bas 13 à 17 i/s) : les chiffres de cette série sont du bruit de machine (les triangles doublent quand le gouverneur de qualité du jeu change de palier), aucun verdict D contre réf n'en sort. Passages calmes de D : 145 appels / 73 900 triangles (`perf-D-r2.txt`, PASSE) ; en page (`nuit-fps.mjs`) : D 47 ms par image contre 52 ms pour la référence au même moment. Budget 80 000 triangles tenu aux passages calmes (74 700).
`npm run verifier` : « Images/seconde : 59 », « Aucune erreur console. », `exit verifier=0` (`verifier-d.log`).

# Variante D, itération 3 (projecteurs fins sur poteaux bas, sol à 152, perf alternée, vrai héros)
Images : `planche-nuit-D3-832.png`, `planche-nuit-D3-1600.png` (réf avec le vrai héros | D avec le Knight repeint | D avec The Local Kid), `D/` (Knight repeint), `D-h/` et `ref-h/` (The Local Kid, `?hero=localkid`). Le héros vient d'un worktree jetable (branche `hero/local-kid` fusionnée sans commit dans une copie de `proto/ar-nuit`) : aucun fichier du héros n'est dans cette branche.
| 832×384, 4 caps | Réf (vrai héros) | D, Knight repeint | **D, vrai héros** |
|---|---|---|---|
| luminance moyenne du sol | 162,5 | 152,2 | **152,8** (demande 150 : tenu) |
| héros / sol, médiane, pire cap : normal · protan · deutan · tritan | 2,1 · 2,4 · 1,9 · 2,1 | torse seul 3,8 · 5,1 · 3,2 · 3,9 | **3,8 · 4,3 · 3,4 · 3,8** |
| pixels écrasés (moy.) | 8,4 % | 3,2 % | non repris |
Deutéranopie : 3,4:1 avec le vrai héros (demande 3,3 : tenu) ; avec le Knight repeint 3,2 (le réglage final des ronds de lumière est fait pour le vrai héros). Contre le fond : non mesurable (panorama recouvert par le décor proche).
Réglages D : poteaux de 3,2 m placés hors des axes de caméra (±19,6 / ±12,9 et ±9 / ∓13,4), cônes demi-angle 0,085 rad, opacité 0,17, lampe en panneau lumineux ; ombrage des parois 0,45 (avant 1) et ombres de contact 0,3 (avant 0,5), `bassin.gain` 0,8 ; ronds de lumière 1,9 et 1,1 ; sol d'hémisphère `#3A4A8C`.
**Perf alternée** (`nuit-fin-d4.sh`, `perf-alterne.log`, A55 simulé, serveur de développement, charge CPU du PC relevée avant chaque passage : 1 à 31 %, une pointe de 31 % avant chaque passage de la référence, sinon 1 à 15 %) :
| passage | réf i/s · 1 % bas · pire · appels p95 · triangles p95 | D i/s · 1 % bas · pire · appels p95 · triangles p95 |
|---|---|---|
| 1 | 142,1 · 59,3 · 104 ms · 137 · 62 698 | 141,2 · 48,9 · 97 ms · 153 · 74 018 |
| 2 | 140,5 · 44,7 · 97 ms · 208 · 106 691 | 133,8 · 25,2 · 132 ms · 160 · 75 044 |
| 3 | 142,8 · 74,2 · 90 ms · 123 · 60 950 | 141,3 · 49,1 · 111 ms · 157 · 74 412 |
Les 6 passages passent le verdict. **Triangles p95 : D 74 000 à 75 000 (budget 80 000 : tenu) contre 61 000 pour la référence ; la référence monte à 106 700 au passage 2 (le jeu change de palier de qualité, cause non isolée)**. **Appels de dessin p95 : D 153 à 160, référence 123 à 137 (208 au passage 2) : le budget de 60 appels n'est tenu ni par D ni par la référence.** D coûte +16 à +25 appels (9 de l'anneau, 8 de lampes et faisceaux). Mesure réalisée sur le serveur de développement : appels et triangles du build de production ne sont pas mesurés ici.
**Où iraient les appels (131 objets visibles dans la référence, 73 projettent une ombre, donc ≈ 200 dessins quand l'ombre est active ; `nuit-appels.mjs`) et les 5 plus gros gains, non codés** :
1. Fusionner ou instancier les ≈ 42 objets des accessoires physiques (`phys_*` et leurs sous-objets : chariots, cônes, bouées, bancs) : environ 30 à 40 appels, au prix de la physique par pièce (un seul maillage par famille).
2. Limiter la carte d'ombre aux combattants et aux accessoires proches (73 projeteurs → une vingtaine) : environ 50 appels dans la passe d'ombre.
3. Un seul maillage par combattant pour les 3 coques de contour (ou un contour en post-traitement) : 6 à 12 appels en bande de 3 bots.
4. Fusionner l'anneau de décor D dans un `BatchedMesh` (voitures, poteaux, buissons, plots et leurs contours : 9 appels → 2) : −7, et −4 de plus en retirant les contours des objets lointains.
5. Auditer les 19 maillages sans nom et les 4 `Points` (effets, particules, éléments de HUD 3D) : cacher ou fusionner ce qui est hors cadre : jusqu'à 15 appels.
`npm run verifier` : voir `verifier-d3.log`.

# Variante D, itération 4 (remplissage du héros, appels de dessin, lampadaires dans le cadre)
Images : `planche-nuit-D4-832.png`, `planche-nuit-D4-1600.png` (référence avec le vrai héros, sans nuit | D4 avec le Knight repeint | D4 avec The Local Kid, caps 0/90/180/270), `D/` (Knight repeint), `D-h/` et `ref-h/` (vrai héros, `?hero=localkid`, worktree jetable : rien de la branche héros dans `proto/ar-nuit`).
**Perf alternée, PC au repos** (`perf-alterne4.log`, `perf4-*.txt` ; A55 simulé, serveur de développement ; charge CPU relevée avant chaque passage : 0 à 36 %, une pointe à 87 % avant le 1er passage de la référence) :
| passage | réf : i/s · 1 % bas · pire · appels p95 (max) · triangles p95 | D : i/s · 1 % bas · pire · appels p95 (max) · triangles p95 |
|---|---|---|
| 1 | 138,1 · 45,1 · 76 ms · 127 (159) · 61 626 | 143,0 · 79,5 · 63 ms · **97** (133) · 73 382 |
| 2 | 142,7 · 71,5 · 97 ms · 124 (130) · 61 992 | 142,1 · 60,5 · 111 ms · **88** (108) · 74 570 |
| 3 | 142,3 · 63,9 · 104 ms · 137 (159) · 62 080 | 142,7 · 72,0 · 111 ms · **94** (113) · 73 308 |
Les 6 passages passent le verdict, 0 shader lié après 2 s. **D : appels p95 88 à 97 (objectif < 110 : tenu), triangles p95 73 300 à 74 600 (< 80 000 : tenu)** ; la référence : 124 à 137 appels. D coûte 25 à 40 appels de MOINS que la référence.
**Gains codés** : (2) carte d'ombre limitée : un accessoire ne projette son ombre qu'à moins de 9 m d'un combattant (73 → 35 projeteurs), les petites parties de combattant (rayon < 0,3 m) ne projettent pas ; (4) anneau de décor fusionné à la construction (8 appels → 2, +1 pour le bitume), faisceaux, flaques et lampes en un maillage + un instancié ; (1) **accessoires physiques regroupés par matériau dans 4 `BatchedMesh`** (≈ 45 maillages → 4 appels, les matrices suivent les maillages d'origine à chaque image ; ombres conservées) : c'est de loin le plus gros gain (≈ −45 appels). **Gains non codés** : (3) une coque par combattant : impossible tel quel, chaque partie du corps a son propre squelette cloné et un matériau de coque d'épaisseur différente (7 squelettes et 9 matériaux de coque mesurés sur un combattant), à refaire dans `scene/fighters/loader.ts`, hors périmètre ; (5) maillages et `Points` d'effets : ils appartiennent aux systèmes d'impact (`weapons/blast.ts`) qui pilotent eux-mêmes leur visibilité, risque de casser les effets, non touché (≈ 20 à 30 appels restants là-dedans).
**Contraste avec le vrai héros** (832×384, 4 caps, pire cap, deutan = deutéranopie) :
| | Réf vrai héros (sans nuit) | D4, vrai héros | D4, Knight repeint |
|---|---|---|---|
| sol, luminance moyenne | 162,5 | 152,2 | 152,3 |
| **sweat** (torse rouge) / sol : normal · protan · deutan · tritan | non mesuré | **4,3 · 5,4 · 3,8 · 4,5** | 3,3 · 4,9 · 2,7 · 3,1 |
| héros entier (médiane) / sol : normal · protan · deutan · tritan | 2,1 · 2,4 · 1,9 · 2,1 | 2,7 · 3,0 · 2,5 · 2,8 | 2,2 · 2,7 · 2,0 · 2,2 |
**Tranché : la barre de 3,3:1 en deutéranopie est tenue pour le sweat vermillon (3,8), pas pour le héros entier (2,5)** : la tête, les cheveux châtains, la peau et les chaussures claires tirent la médiane vers le bas ; ils se détachent du sol par la teinte et le liseré, et la référence sans nuit fait pire (1,9). Avec le Knight repeint (doublure obsolète depuis l'arrivée du vrai héros) le remplissage fait remonter le torse à 2,7 : la doublure ne sert plus de critère. Réglage final : remplissage du héros 0,22 x albédo, ronds de lumière 0,8 / 0,8, liseré 1,5 px.
**Lampes dans le cadre** (`lampes-visibles.txt`, simulation sur les vraies caméras `cameras.json`, 14 lampadaires à 2,2 m) : **4 à 5 lampes visibles à chaque cap, aux 2 tailles d'écran**. Les 6 lampadaires de l'itération 3 ne pouvaient pas atteindre 4 (maximum 2 à 3 quel que soit leur placement) : j'ai donc retenu 14 lampadaires bas plutôt que 6, 4 visibles au minimum.
`npm run verifier` : « Images/seconde : 61 », « Aucune erreur console. », `exit verifier=0` (`verifier-d4.log`). Autres maps : aucun code partagé modifié depuis l'itération 1 (`installerNuit` ne fait rien sans `?nuit`), non remesuré.
