# Fiche #17 · Économie : rapport (2026-10-28, branche `ticket-17-economie`)
Décision débloquée : la monnaie, la fusion, les cartons, les étoiles, les tenues et la boucle des 10 combats. Rien n’est tranché : Adem choisit.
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

## Questions pour Adem (réponds « 1. a / 2. a … » ; sans réponse, le choix en gras vaut)
1. Monnaie : **a) TAPE** · b) COMPS · c) BOLTS · d) POPS · e) GAS MONEY · f) QUARTERS · g) une piste de l’ancienne planche (chaussettes, agrafes…).
2. Fusion : **a) 4 tours de scotch, +20 % max** · b) look seul · c) niveaux 1 à 9 · d) monter de rareté · e) doublons fondus en scotch.
3. Arrivée des cartons : **a) posés sur la route** · b) chaque victoire s’il y a de la place · c) 3 étoiles · d) porté par un bot · e) carton du mardi · f) chariot du concierge.
4. Contenu d’un carton : **a) étiquette + une case « ??? »** · b) surprise totale · c) chances affichées seules.
5. Minuteur : **a) un carton à la fois, chaque combat retire 15 min** · b) les 2 en même temps · c) un à la fois sans accélération.
6. Étoiles : **a) le show propre** · b) vie restante · c) objectifs par affiche · d) applaudimètre · e) chrono · f) contrat de Nigel.
7. Tenues : **a) paliers d’étoiles + t-shirt de boss, 6 tenues (10 modèles 3D)** · b) pareil avec 4 tenues (1 palier) · c) stand de merch · d) exploits.
8. Effet des tenues : **a) look + réplique de Nigel + fans + affiche** · b) look seul · c) petit bonus.
9. Armes en combat : **a) 2 armes de ta collection au départ, la 3ᵉ ligne pour le ramassage** · b) 3 armes de la collection · c) 1 seule. (Sans ça, la collection ne sert à rien : à trancher ici ou dans une fiche à part.)
10. Défaite payée 15 de scotch : **a) oui** · b) non.
