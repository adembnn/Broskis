# Piscine #13 : passe d'éclairage de nuit, variantes A / B / C / D (rien de visuel n'est retenu)
Branche `proto/ar-nuit`. Lancer : `npm run dev`, puis `/?map=pool&fond=c4&nuit=D` (aussi A, B, C) ; avec le vrai héros (autre branche) ajouter `&hero=localkid`. Le paramètre `nuit` n'existe qu'en développement. Chiffres : `mesures.md`.

## D, itération 4 : défauts d'abord (captures ouvertes à 100 %)
1. **Contraste du héros entier : 2,5:1 en deutéranopie** (le sweat seul : 3,8). Choix : je garde ce réglage, parce que monter plus bas fait retomber le sweat dans le bordeaux noir de l'itération 3 ; la tête et les chaussures se lisent par la teinte et le liseré.
2. **Liseré** : constant en pixels (1,5), mais très fin ; il se voit surtout sur la tête et les épaules.
3. **Voitures** : de loin des blocs bleu-gris avec phares ; pare-brise lisible seulement aux caps 270 et 180 ; rétroviseurs invisibles à 832×384.
4. **Faisceaux des lampadaires** : fins et longs comme demandé, mais très pâles à 832×384 ; les flaques au sol sont discrètes.
5. **GULLY** : la mouette gonflable tombe parfois au milieu du cadre au cap 0 (la physique pousse l'accessoire sur le point d'apparition de l'adversaire dans le banc d'essai) : sans rapport avec D.
6. **Gain 3 (une coque par combattant) non codé** et gain 5 (effets inactifs) non codé : voir `mesures.md`.
7. Contraste contre le fond non mesurable (panorama recouvert par le décor proche).

## Fait
(1) **Remplissage du héros seul** (0,22 x son albédo, aucune lumière dynamique ajoutée, le bassin n'est pas touché) : sweat rouge lisible, étoile de dos visible, cheveux châtains. (2) **Appels de dessin : D 88 à 97 (p95), référence 124 à 137** ; triangles 73 300 à 74 600 ; mesures alternées 3 fois, PC au repos. Gains codés : ombres limitées aux combattants et accessoires proches, anneau de décor fusionné, faisceaux et lampes fusionnés, **accessoires physiques regroupés par matériau (BatchedMesh)**. (3) **14 lampadaires bas** (lampe à 2,2 m) : 4 à 5 lampes dans le cadre à chaque cap et à chaque taille d'écran (simulation sur les caméras réelles) ; faisceaux plus longs et plus fins, avec une flaque chaude à bord net sur la plage.
`npm run verifier` : exit 0 (`verifier-d4.log`). Images : `planche-nuit-D4-832.png`, `planche-nuit-D4-1600.png`.
**Décisions prises sans question** : 14 lampadaires au lieu de 6 (6 ne peuvent pas tenir 4 lampes dans le cadre) ; BatchedMesh pour les accessoires (physique et matrices intactes, matériaux d'origine du décor, hors occlusion) ; coques de combattant non fusionnées (hors périmètre, risqué).
