# Lot 5 (piscine, #13) : côté moteur, couleur, combattants, arme sans modèle

Branche `assets/pool-lot-5` (base `audit/piscine-assets`). Constats traités : L23, L24, M11 de `audit-piscine.md`.
Planche : `lot5-pool-avant-apres.jpg` ; captures à 100 % : `lot5/captures/` ; mesures brutes : `lot5/mesures.txt`.

## 1. La dalle plate rouge/orange : origine prouvée par test
Sonde `tools/arenes/lot5-sonde.mjs` (parcourt la scène du vrai moteur, `?map=pool`) : les deux combattants portent `arme-preset-blaster`, **sans `model3d`**, couleur `#e0662b`, donc le moteur dessine la silhouette de secours (`makeFallbackSticker`, une plaque plate). L'arsenal par défaut de `defaultArsenal()` (`src/gameplay/tuning.ts`) contient 3 armes de repli sans modèle : Backup Blaster, Party Popper, Trusty Lid.
Correction : `MODELES_REPLI` dans `armes.ts` (modèle 3D et icône de l'arme du catalogue de même catégorie : agrafeuse, canard, poêle), appliqué dans `presetArsenal()`. Stats, ids, noms et répliques inchangés. Après : sonde = 0 arme « SANS MODELE », capture : plus aucune dalle (planche, lignes 1 à 4).
Écart de périmètre : `tuning.ts` n'est pas dans la liste autorisée, mais c'est là que l'arsenal est construit (une ligne et un import).

## 2. Knight rose-mauve
Cause (lue dans le code, vérifiée par capture) : `fighters/loader.ts` ajoutait en émissif 0,15 de la couleur d'équipe (rouge pour P1) sur **tout le corps**, et teintait le buste à 100 % + un coup de saturation/luminosité HSL ; la saturation 1,45 du moteur amplifiait le tout. Corrigé avec deux jetons `rendu.combattant` (`lueurEquipe` 0,04 ; `teinteCorps` 0,2) ; la cape rouge et l'anneau portent l'équipe. Écart de périmètre : `src/scene/fighters/loader.ts` (hors liste), car la cause n'est pas dans `render/*`. Le héros The Local Kid n'est pas touché.
Mesure (casque vu de dos, 1600×900) : avant RGB (158,112,108) saturation 0,35 teinte 2° ; après RGB (130,113,113) saturation 0,19 (gris). Iris : bordeaux avant, quasi noirs après (capture à 100 %).

## 3. Saturation du bassin (L24)
Essais sans toucher aux fichiers (`tools/arenes/lot5-essais.mjs`, jetons surchargés en mémoire), carré de sol vu au zénith, carreaux aqua seulement :

| Réglage | S moyenne | luminance | vermillon #AF430B / sol, normal | deutéranopie |
|---|---|---|---|---|
| avant (linéaire 1,45) | 0,49 | 0,51 | 2,93 | 2,43 |
| linéaire 2,2 seul | 0,96 | 0,52 | 2,98 | 2,42 |
| linéaire 2,6 seul | 0,98 | 0,53 | 3,09 | 2,50 |
| sortie sRGB 2,0 seule | 0,55 | 0,57 | 3,26 | 2,69 |
| linéaire 1,45 + sortie 1,5 | 0,67 | 0,57 | 3,25 | 2,66 |
| linéaire 1,45 + sortie 1,8 | 0,76 | 0,61 | 3,49 | 2,84 |
| linéaire 1,45 + sortie 2,2 | 0,87 | 0,67 | 3,84 | 3,11 |

Monter la saturation linéaire seule (2,2) donne le bon aqua mais **met les maisons jaunes en rose** et le visage du Knight en orange : rejeté (capture vue). Décision : le réglage linéaire reste à 1,45 et on ajoute un étalonnage de **sortie** (après ACES, en sRGB, teinte conservée) déclaré par la map, `decor.saturationSortie`, **1,6** pour la piscine (passe `OutputGradeShader` dans `postfx.ts`, désactivée tant qu'une map ne la demande pas : les autres maps ne changent pas). Choix 1,6 plutôt que 1,8 ou 2,2 : au-delà, les peaux virent à l'orange et l'aqua au néon.
Avant / après du carré de sol : RGB moyen (108,203,211) S 0,49 → (68,219,232) S 0,70 (1600×900) ; 832×384 : S 0,50 → 0,70. Blender : 0,99 : **l'écart n'est pas comblé** (0,70). Aller à 0,87 exige 2,2, qui dégrade les peaux.

## 4. Contraste héros / sol, 4 modes de vision (mesuré sur le moteur)
Sol = RGB moyen des carreaux de la scène ; vermillon = jeton `#AF430B` ; cape = rouge du Knight (stand-in, le héros réel est The Local Kid, non touché). Matrices de Machado (2009), sévérité 1.

| Mode | vermillon / sol avant | après (sortie 1,6) | cape / sol avant | après |
|---|---|---|---|---|
| normal | 2,93 | **3,33** | 2,62 | 2,45 |
| protanopie | 4,03 | 4,68 | 4,31 | 4,29 |
| deutéranopie | 2,43 | **2,72** | 2,02 | 1,83 |
| tritanopie | 2,96 | 3,53 | 2,23 | 2,42 |

**Non conforme : deutéranopie 2,72 (< 3:1)**, et la cape rouge pur du Knight reste sous 3:1 en normal (elle n'est pas le héros). Le levier restant est la luminance du sol (lumière de nuit, branche `proto/ar-nuit`, que je n'ai pas touchée) ou la teinte du héros (`The Local Kid`). Avec sortie 2,2 on atteint 3,11 en deutéranopie, au prix des peaux orangées : recommandation à arbitrer par Adem (design).

## 5. Armes orphelines (M11)
`rubber-duck-512.glb` et `stapler-v2-512.glb` : aucune référence dans le code, les outils ni les données (grep sur tout le dépôt hors audit) : **supprimés** (git garde l'historique). La poêle à klaxon beige reste à valider par Adem (non touchée).

## 6. Preuves
- `npm run verifier` : **exit 0** (harnais OK, `tsc` + `vite build` OK, « Images/seconde : 62 », « Aucune erreur console »). Pour que `tsc` passe : type `saturationSortie?` ajouté à `MapDecorGrade` (`src/scene/maps/tokens.ts`, une ligne).
- `node tools/arenes/audit-piscine-persos-moteur.mjs` : « fait ; erreurs console 0 », 26 captures (armes 3D en main, combattants).
- `node tools/perf/telephone.mjs --map pool` : **NON VÉRIFIÉ contre 132,5 / 36,6.** La machine est saturée par les autres sessions (charge CPU 93 à 100 % pendant mes mesures ; score JetStream 98,8 contre cible 103,6). A/B sur la même charge : base `audit/piscine-assets` 70,7 i/s moyen / 8,4 bas / 13 tâches longues ; lot 5 : 71,2 / 9,4 / 15 : parité dans le bruit. Une paire plus calme avait donné base 117,7 / 31,8 et lot 5 110,5 / 11,9 (non reproductible : la base retombe à 40,5 / 2,5 à charge pleine). Charge GPU déterministe (budget A55) : lot 5 max 137 appels / 92 594 triangles / 0,32 Mpx, 40 textures ; base 164 / 85 274 / 0,32 Mpx, 38 textures : sous tous les budgets (≤ 300 appels, ≤ 450 000 triangles). Le coût ajouté : une passe plein écran seulement sur la piscine, et 3 modèles 3D d'armes en plus dans le combat par défaut. **À remesurer sur machine calme avant de fusionner** (règle : non vérifié = non fusionné).
- Environnement : `node_modules` du dépôt principal avait perdu `@dimforge`, `@google`, `@oxc-project`, `@protobufjs` (une autre session) ; j'ai fait `npm ci` dans mon worktree (`package-lock.json` inchangé).

## 7. Artefacts restants (captures ouvertes à 100 %, 1600×900 et 832×384)
- Peau du Knight et de la Rogue plus orangée qu'avant (saturation de sortie) ; capuche de la Rogue passée de bleu-vert à vert vif, bottes orange : à juger par Adem, et à recaler avec la palette des bots/persos (hors lot).
- Sol : variations de tons entre carreaux un peu plus écrasées (rendu plus uni) ; néon léger sur les marches.
- L'agrafeuse en main est grosse et rouge vif (sa pièce « absurde » en Y passe devant le visage en gros plan) : réglage de taille/pose dans `WEAPON_FX` (`sizeByModel`, vide aujourd'hui), lot armes.
- Une barre noire diagonale en bas à droite des vues « duo » : présente **avant** aussi, objet de décor proche de la caméra libre de l'audit, pas dû au lot.
- Contour d'encre du Knight : continu, aucune pointe vue.
- Non traités (hors lot ou pas demandés) : aniso/alpha-test du libellé du lot (non regardé, aucun défaut visible lié), poêle à klaxon.

## 8. Outils ajoutés
`tools/arenes/lot5-sonde.mjs` (matériaux et armes de la scène), `lot5-captures.mjs` (combattants et sol au zénith, 2 tailles), `lot5-essais.mjs` (surcharge de jetons, plusieurs variantes), `lot5-mesures.py` (saturation, teinte, contraste en 4 modes).
