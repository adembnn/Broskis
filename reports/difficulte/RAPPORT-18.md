# Fiche #18 · Courbe de difficulté des 10 combats (2026-10-28, brouillon : Adem tranche)

**En une image :** une scie. Chaque chapitre monte d'une marche par combat jusqu'au boss, puis la bande d'après est facile. Ce qui fait la marche, c'est surtout **la bande** (quels bots, combien attaquent à la fois). Les réflexes des bots restent bas : trois bots à la fois suffisent déjà à rendre le combat dur.

**Planches** (vues à 100 %), toutes marquées « rien de visuel n'est retenu » :
- `reports/difficulte/planche-1-formes.png` : 6 formes de courbe (A à F) ;
- `reports/difficulte/planche-2-courbe-A.png` : la scie visée, puis victoires visées et estimées par niveau de joueur ;
- `reports/difficulte/planche-3-tableau.png` : les 10 combats, levier par levier ;
- `reports/difficulte/planche-4-banc-duel.png` : ce qui a été mesuré.

**Code** (rien dans `src/`) :
- `tools/difficulte/courbe.ts` : `fightSettings(n)` donne pour le combat n la bande, les réflexes, les attaquants max, le signal, l'enrage et les cibles ;
- `courbe.test.ts` : spec Vitest, 13/13 passe (`node tools/difficulte/run-spec.mjs`, car Vitest n'est pas installé) ;
- `banc-duel.mjs` : le banc ;
- `modele-bande.mjs` : le modèle des bandes ;
- `planches.mjs` : les images.

Aussi : `references.md` (jeux de la catégorie, sources), `glossary-proposed.md`, `adr-proposed-intensity.md` (statut « proposed »).

## Mesures : 468 duels joués en vrai dans le moteur
Règle de K.O. de la fiche #32 (branche `claude/sad-shirley-684449`, fusionnée en local sans commit). Un humain simulé à 3 niveaux (faible, moyen, bon) joue contre le bot actuel.
- **Combat 1 sous 60 s : oui pour la partie combat.** Bot « Tuto » à 60 PV contre un joueur faible : 10 victoires sur 10, médiane 29 s, au plus 43 s. Il reste donc environ 15 s pour les boutons qui arrivent un par un et l'entrée de la bande : c'est le tutoriel qui fera dépasser, pas le combat. R7 #15 mesurait 112 s avec les anciennes règles (% et éjection).
- **Les 4 niveaux actuels séparent mal les joueurs en duel.** Le joueur moyen gagne 100 % en Facile et en Moyen, et 63 % en Difficile comme en Hardcore. Le joueur faible : 100 / 75 / 13 / 25 % (8 matchs par case).
- **Avec une intensité fine (de −25 à 72), les victoires baissent bien avec la difficulté.** Joueur faible, de la plus facile à la plus dure : 100, 100, 100, 90, 70, 40, 20 %.
- **Substitut de boss** (bot générique à 300 PV), victoires du joueur moyen : 75 % à 30, 50 % à 45, 25 % à 55. D'où Gary à 40 et Rhonda à 48.

## Estimations : le modèle des bandes
Ce sont des **estimations, pas des mesures** : le moteur ne gère que 2 combattants.
- Mon premier jet (réflexes 20 à 62) laissait au joueur moyen 30 à 68 % de victoires sur les bandes 3 à 9 : trop dur.
- Courbe recalée (réflexes 5, −10, 10 puis 5, −5, 20, 25) : le joueur moyen tombe sur ses cibles (95 → 70 % de victoires sur les bandes, 58 % contre Gary, 42 % contre Rhonda).
- Le joueur faible passe sous ses cibles aux combats 4, 8 et 9 (25 à 40 %). L'aide après défaites (question 3) sert à ça.
- Durée d'une bande gagnée par le joueur moyen : 33 à 57 s en médiane, 9 combats sur 10 sous 90 s.

## Critique de mes courbes
1. **Le modèle des bandes est le maillon faible.** Les facteurs par type sont devinés (Heavy ×0,5 de dégâts et ×1,4 de résistance, +15 % quand 2 bots attaquent). Rejoué sur les duels mesurés, il se trompe de 14 points au plus.
2. **Le « bon » joueur simulé n'est pas meilleur que le « moyen » contre une bande.** Il bloque plus et tire moins. Les 3 profils ne couvrent donc pas les vrais niveaux, et un débutant au pouce est sans doute pire que le « faible ».
3. **Peu de matchs par case** (6 à 10) : marge d'environ ±15 à 20 points.
4. **Ce que le banc ne mesure pas :** les 3 bots, les types (le bot actuel est générique), Gary et Rhonda (le substitut n'a que des PV), les boutons du tutoriel, le tactile, les arènes de la v1 (mesures sur Archipel).
5. La scie se lit sur la difficulté ressentie, pas sur les réflexes : ceux-ci montent et descendent selon la bande, ce qui est moins simple à expliquer.

## Questions pour Adem
Réponds « 1. a / 2. a… » ; sans réponse, le choix par défaut s'applique.
1. Forme de la courbe : a. A, dents de scie (reco, défaut) · b. B, paliers · c. C, répit au milieu · d. D, Nigel suit ta forme · e. E, contrat du soir · f. F, bots constants.
2. Leviers : a. réflexes + composition + attaquants max + signal, PV et dégâts fixes par type (reco, défaut) · b. en plus, des PV de bots qui montent combat après combat.
3. Aide après des défaites : a. Nigel rebooke en douce (−8 d'intensité par défaite dès la 2e de suite, −24 au plus) (reco, défaut) · b. la même, mais annoncée par Nigel · c. aucune.
4. Combat 1 : a. imperdable, et la bande qui entre à la fin clôt le combat (reco, défaut) · b. perdable · c. il faut aussi battre la bande (dépasse 60 s).
5. Combat 9 : a. 3 bots (reco, défaut) · b. 4 bots (R9 : « 4 en fin de parcours »).
6. « 2 relevés » du joueur (#32) : a. 2 barres en tout, comme le prototype et mes mesures (défaut) · b. 3 barres (on se relève 2 fois) : plus doux pour les faibles (reco).
7. Cibles de victoire au 1er essai (planche 3, d'après Royal Match) : a. telles quelles (reco, défaut) · b. plus dures · c. plus douces.
