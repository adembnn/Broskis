# Piscine #13 : passe d'éclairage de nuit, variantes A / B / C / D (rien de visuel n'est retenu)
Branche `proto/ar-nuit` (partie de `proto/ar-fond-jeu` à `3bd7364`). Lancer : `npm run dev`, puis `/?map=pool&fond=c4&nuit=D` (aussi `A`, `B`, `C`). Sans `?nuit` : la piscine d'avant. Le paramètre n'existe qu'en développement. Chiffres : `mesures.md`.

## D, itération 2 (réponses d'Adem : vrais cônes de projecteurs, liseré en pixels, accessoires neutres, ombres de contact, voitures, bitume)
**Images** : `planche-nuit-D2-832.png`, `planche-nuit-D2-1600.png` (réf | D avant | D après, caps 0/90/180/270, héros repeint en vermillon `#AF430B` partout), `D/`, `D-avant/`.
**Fait** : (1) les 6 poteaux portent une lampe et un cône franc de projecteur (cône émissif additif, bord net, pas de lumière en plus : toujours 3 lumières dynamiques), qui retombe sur la plage et la margelle ; (a) liseré réglé en pixels d'écran (`rim.largeur` = 1,5 px via `fwidth`), couleur claire neutre, ronds de lumière blanc froid : le casque n'est plus rose ; (b) accessoires du bassin éclairés en blanc neutre (`bassin.propsCouleur`) : bouées bleu et orange, jardinière verte retrouvées ; (c) ombrage doux le long des parois et ombre de contact sous chaque pièce physique du bassin ; (d) rétroviseurs en saillie (coque + bras), vitres claires dans la texture (24 cases PASS à l'audit) ; (e) les lignes de places du bitume ne subsistent que là où des voitures sont garées (zone 3,5 à 25 m derrière la clôture), plus aucun quadrillage en haut.
**Mesures** : torse vermillon / sol 4,0 (normal), 5,4 (protan), 3,3 (deutan), 3,9 (tritan) au pire cap ; **sol 145 en moyenne, sous les 150 demandés** ; `npm run verifier` exit 0 ; perf : voir plus bas.

## Honnêtement, ce qui ne va pas (captures ouvertes à 100 %)
1. **Sol à 145/255, pas 150** : les ombres de contact et l'ombrage des parois coûtent 7 points. Contraste deutéranopie 3,3 tenu de justesse (3,29 au pire cap).
2. **Cônes de poteaux** : francs, mais larges, d'un jaune d'aplat qui rappelle une pyramide, et ils couvrent le bord haut de l'image aux caps 0, 90 et 180 (la lampe n'est pas visible, seulement le cône) ; ils éclairent le grillage et la plage, jamais le fond du bassin.
3. **Contre le fond** : le panorama c4 n'est plus visible (le décor proche le cache), donc ce contraste n'a plus de sens ; derrière le héros il y a maintenant des voitures, du grillage et des cônes.
4. **Voitures** : de loin, des blocs bleu-gris avec phares ; le pare-brise clair se lit aux caps 270 et 180, les rétroviseurs restent invisibles à 832×384.
5. **Liseré** : constant en pixels mais très fin ; sur le torse rouge il se perd, il se voit surtout sur le casque.
6. **Perf** : la série de mesure a été faite sur un PC chargé par d'autres sessions ; la référence y échoue aussi. Les passages calmes de D passent (73 900 à 74 700 triangles, 145 appels). Mesure propre à refaire PC au repos.
7. Un test de D à 118 000 triangles (hors budget) apparaît quand le gouverneur de qualité change de palier ; la référence fait pareil (107 000) : donc pas dû à D.
**Cuisine (211 px)** : bruit d'un seul niveau (1/255), voir `mesures.md`.

## A / B / C : inchangées (voir `planche-nuit-ABC-*.png`) ; D répond à leurs défauts en inversant le principe (bassin clair, alentours sombres).
**Décisions pour Adem** : 1) cônes plus fins et plus pâles, ou plus francs comme aujourd'hui ? 2) remonter le sol à 150 (moins d'ombrage) ? 3) héros final à tester dès qu'il arrive.
