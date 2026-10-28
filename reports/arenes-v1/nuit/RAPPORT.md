# Piscine #13 : passe d'éclairage de nuit, variantes A / B / C (rien de visuel n'est retenu)
Branche `proto/ar-nuit` (partie de `proto/ar-fond-jeu` à `3bd7364`). Lancer : `npm run dev`, puis `/?map=pool&fond=c4&nuit=A` (ou `B`, ou `C`). Sans `?nuit` : la piscine d'avant. Le paramètre n'existe qu'en développement.
**Direction d'Adem appliquée : B d'abord, à fond.** Aucune herbe, anneau de décor proche, bitume, voitures, phares (dans les trois variantes pour le bitume).

**Images** : `planche-nuit-ABC-832.png` (interface, caps 0 et 90), `planche-nuit-ABC-1600.png` (sans interface, caps 0 et 270), référence à gauche. Captures isolées : `A|B|C|ref/fond-nuit*_832x384_cap*.png` (+ `_sans-hud`) et `*_1600x900_cap0|270_sans-hud.png`.
**Chiffres** : `mesures.md` (contrastes aux 4 vues, sol, saturation, écrasés, perf, `npm run verifier` exit 0, 24 cases de textures PASS, autres maps).

**Ce qui a été fait.** `src/scene/render/nuit.ts` (variantes, shader du décor, spots, cônes), `nuitDecor.ts` (bitume en pente, 20 voitures low poly, 6 poteaux, 10 buissons, 16 plots, instances + contour d'encre), blocs `maps.pool.nuit` et `ANNEAU_NUIT` de `tokens.js`, 3 lignes dans `environment.ts`. Textures par script `tools/maps-blender/pool_nuit_tex.py`. Sol du bassin : joints blancs teintés comme le carreau, grillage tempéré, gazon du .glb remplacé.
**B** : nuit bleue, 8 phares jaunes (cône émissif + flaque à bord net, deux tons), la 3e voiture cale (sa flaque vacille), un rond de lumière sous chacun des deux combattants. 3 lumières dynamiques en tout (clé lunaire à carte d'ombre 1024 + 2 spots), le reste dans le shader.

**Honnêtement, ce qui ne va pas** (captures ouvertes à 100 %) :
1. Héros / sol : 1,1:1 en B (1,5 en A, 1,1 en C ; 2,0 pour la référence). Le rouge ne dépasse pas L 0,2 : 3:1 est impossible avec un sol à 90/255 (voir `mesures.md`). Le héros se lit par la teinte et le rond de lumière, pas par la luminance.
2. B : 25 % de pixels écrasés (bitume et ombres de lune très sombres), 67 % du sol sous 90/255. A : sol sous 90 sur 37 % des pixels (critère « jamais sous 90 » non tenu).
3. B, caps 0 et 90 : les 8 faisceaux se recoupent en un motif chargé ; les cônes visibles sont des fantômes jaunes pâles qui traversent grillage et gradins ; le rond du héros brûle son visage (bloom).
4. Voitures : en boîtes à toit clair, lisibles surtout aux caps 180 et 270 ; à 832×384 on voit surtout des blocs et des points de phares. Le bitume lointain lit comme un quadrillage bleu clair (lignes de places vues rasantes).
5. A : sol bleu-lavande délavé, peu de relief ; la teinte frôle le violet. C : le « ciel clair au bord » n'existe pas (le panorama c4 reste une nuit : haut de la bande visible = quelques centimètres) ; contraste héros / fond 1,2.
6. Cuisine : 211 pixels à 1/255 d'écart non expliqués (voir `mesures.md`). Coût : +11 ms environ par image au plein écran A55 (le juge `telephone.mjs` passe pour les quatre).

**Mon avis.** B est la plus réussie : seule à avoir une idée lisible (nuit bleue, jaune phare, flaques à bord net, ombres de lune bleues) et à casser la monotonie de l'aqua ; mais il lui faut moins de faisceaux (4 à 5), un rond de lumière plus petit et un bitume moins visible. C est la plus joyeuse et la plus proche de la règle « arènes colorées » ; A est la moins aboutie.
**Décisions pour Adem** : 1) sol : plus sombre (héros lisible) ou ≥ 90 (nuit lisible dehors) ; 2) 4 à 5 faisceaux au lieu de 8 ? 3) héros final à tester avant de fixer les contrastes.
