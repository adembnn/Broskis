# Fiche #17 · Économie : rapport (2026-10-28, branche `ticket-17-economie`)
Décision débloquée : la monnaie, la fusion, les cartons, les étoiles, les tenues et la boucle des 10 combats. Tranché le 2026-10-28 (voir « Décisions » en bas).
Planches (ouvertes à 100 %, rejouables par `node reports/maquettes-monnaie/outils/economie.mjs`), dans `reports/maquettes-monnaie/economie/` :
`planche-1-monnaie.png` (6 pistes) · `planche-2-fusion.png` (4 niveaux + écran de fusion + 6 façons) · `planche-3-cartons.png` (tailles, étiquette, 2 places, 6 arrivées) · `planche-4-etoiles.png` (6 règles) · `planche-5-tenues.png` (6 tenues, 6 façons de les gagner, 5 effets) · `planche-6-boucle.png` (les 10 combats, écrans de fin victoire et défaite).
ADR proposée + entrées de glossaire : `docs/adr/0001-economy-one-currency-fusion-road-boxes.md`. Brouillon des décisions : commentaire sur la fiche #17.

## Ma proposition en une image
Nigel n’a pas d’argent : il te paie en **scotch (TAPE)**. Le scotch sert à une seule chose : scotcher deux copies d’une arme (4 niveaux, +20 % de dégâts au plus, le scotch se voit). Les **cartons LOST & FOUND** sont posés d’avance sur la route, jamais perdus, contenu écrit sur l’étiquette sauf une case « ??? ». **3 étoiles** : gagner, ne jamais rester au sol, un beau geste. Les étoiles et les boss impriment des **tenues** (merch de Nigel, look seul). Perdre paie 15 : « booked to lose, paid to lose ». Aucun levier vers l’argent réel.

## Grilling (par écrit)
- Faut-il une économie pour 10 combats ? Oui si elle reste peu profonde : 4 niveaux et pas 9 (on n’atteindrait que le 3), plafond +20 %, combat réglé au niveau 1 (à caler avec #18).
- Les cartons donnent-ils des armes neuves ? Surtout des copies ; l’arme neuve garantie vient de la route (pas de hasard sur ce qu’on désire), environ 6 armes neuves par les « ??? ».
- Le minuteur bloque-t-il le jeu ? Non : on joue sans carton, chaque combat avance le minuteur ; les derniers s’ouvrent le lendemain (raison de revenir à J1).
- Hasard et 13 ans et plus : contenu écrit, chances lisibles, rien d’achetable.
- Le point faible : le chiffrage (27 copies, ~1 060 de scotch, 6 à 8 fusions) est de l’arithmétique, pas une simulation.

## Critique de mes planches
- Icônes de monnaie dessinées à la main en SVG : moins fines que les icônes générées de l’ancienne planche (`planche.png`, pistes d’avant le lore, laissées en place).
- Planches 4 et 5 très chargées en texte, et cartes d’options au même gabarit sur toutes les planches (tes « cartes identiques ») : ça compare bien, ça ne fait pas un écran de jeu.
- Tenues recadrées dans la planche #12 : bouts des tenues voisines visibles ; tenues de boss sans image. Bot de l’option D (planche 3) = ancienne silhouette KayKit.
- Écrans de fin et de fusion : style de l’accueil A, alors que la fiche #10 demande de refaire le design des écrans. Le scotch sur la poêle est un aplat posé sur le rendu, pas du 3D.

## Décisions (2026-10-28, Adem a délégué : « d'après les autres jeux et le marché »)
1 a TAPE · 2 a 4 niveaux, +20 % au plus · 3 a cartons posés sur la route · 4 a étiquette + « ??? » · 5 a un carton à la fois, −15 min par combat · 6 a show propre · 7 **4 tenues** (Misprint Tee 8 étoiles, Poster Kid 16 étoiles, Gary Tee, Rink Rat Tee ; 6 plus tard) · 8 look + pancartes des fans + affiche (réplique de Nigel par tenue : à la prochaine séance de voix) · 9 a 2 armes de la collection au départ · 10 a défaite payée 15.
ADR 0001 acceptée ; entrées finales dans `GLOSSARY.md` (section Economy) ; planches 4, 5 et 6 mises à jour.
