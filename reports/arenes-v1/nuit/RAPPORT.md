# Piscine #13 : passe d'éclairage de nuit, variantes A / B / C / D (rien de visuel n'est retenu)
Branche `proto/ar-nuit` (partie de `proto/ar-fond-jeu` à `3bd7364`). Lancer : `npm run dev`, puis `/?map=pool&fond=c4&nuit=A` (ou `B`, `C`, `D`). Sans `?nuit` : la piscine d'avant. Le paramètre n'existe qu'en développement. Chiffres : `mesures.md`.

## D « phares et bassin éclairé » (demande d'Adem : B + bassin aqua lumineux)
**Images** : `planche-nuit-D-832.png`, `planche-nuit-D-1600.png` (réf | B | D, caps 0/90/180/270, héros repeint en vermillon `#AF430B` partout : le vrai héros n'existe pas), `D/fond-nuitD_*`.
**Fait** (`nuit.ts`, `nuitDecor.ts`, bloc `maps.pool.nuit.D` de `tokens.js`) : lampes immergées (sol et parois émissifs teintés par le carreau, accessoires du bassin éclairés), joints du carrelage quasi effacés, alentours sombres ; 5 phares courts de voitures dont les flaques ne tombent que sur la plage et la margelle (y > -0,3) ; ronds de lumière sous les combattants plus petits et doux ; liseré clair (`rim` : couleur, seuil de bord, intensité) sur héros et bots ; 16 voitures mieux formées (pare-brise, roues à enjoliveurs, rétroviseurs, pare-chocs, feux), 2 teintes sourdes ; lignes du bitume qui s'effacent avec la distance ; bitume en pente plus haute (les voitures dépassent le grillage). 3 lumières dynamiques.
**Mesures** : sol 152/255 en moyenne ; torse vermillon / sol 4,1 (normal), 5,6 (protan), **3,3 (deutan)**, 4,0 (tritan) au pire cap, contre 2,6 / 2,0 pour la référence et 1,1 pour B ; `npm run verifier` exit 0 ; perf A55 simulé PASSE (73 500 triangles p95, 141 appels).
**Cuisine, 211 px** : bruit d'un seul niveau (1/255), 20 à 307 px d'une exécution à l'autre, y compris entre deux exécutions de l'ancienne version ; cause probable (vacillement des lumières, temps réel), non isolée.

## Honnêtement, ce qui ne va pas dans D (captures ouvertes à 100 %)
1. Les cônes de phares sont presque invisibles (opacité 0,09 : des fantômes jaunes pâles) et les flaques sur la margelle sont discrètes : la cible de la capture IA a des cônes francs partis de projecteurs sur poteaux ; les 6 poteaux de D ont une lampe mais pas de cône.
2. Voitures : lisibles aux caps 180 et 270 (pare-brise, phares, roues), surtout cachées par le grillage ailleurs ; rétroviseurs invisibles à cette taille.
3. Le quadrillage du bitume lointain s'efface mais reste faiblement lisible tout en haut de l'image (caps 0 et 180).
4. Contraste torse / fond 2,0:1 (référence 2,9) : torse sombre devant une nuit sombre. Le héros se lit sur le sol, pas sur le fond.
5. Liseré : calculé sur l'angle normale / vue, son épaisseur en pixels varie avec la forme (pas un vrai 1 à 2 px constant) ; il s'ajoute au casque en rose clair, l'encre des contours le recouvre au bord. Sol un peu pâle et plat, accessoires du bassin tirant vers le jaune sable.
6. Triangles : un passage de test sur trois a mesuré 118 000 (hors budget), non reproduit, non expliqué ; les deux autres : 73 500.

## A / B / C (passe précédente, inchangées) : voir `planche-nuit-ABC-832.png`, `planche-nuit-ABC-1600.png`
Contraste héros / sol : B 1,1:1, A 1,5, C 1,1 (référence 2,0) ; B sol à 83/255 en moyenne, 25 % de pixels écrasés. D répond à ces défauts en inversant le principe (bassin clair, alentours sombres).
**Décisions pour Adem** : 1) faut-il des vrais cônes visibles de projecteurs sur poteaux (coût : quelques triangles et un peu de remplissage) ? 2) torse plus clair contre le fond (en baissant un peu le sol) ou on garde la lisibilité sur le sol ? 3) héros final à tester avant de fixer les contrastes.
