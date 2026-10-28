# Fiche #18 · Courbe de difficulté des 10 combats (tranchée le 2026-10-28, délégation d'Adem)

**En une image :** une scie. Chaque chapitre monte d'une marche par combat jusqu'au boss, puis la bande d'après est facile. La marche vient surtout de **la bande** (quels bots, combien attaquent à la fois) ; les réflexes des bots restent au plus au niveau Moyen.

**Planches** (vues à 100 %, marquées « rien de visuel n'est retenu ») dans `reports/difficulte/` : `planche-1-formes.png` (6 formes), `planche-2-courbe-A.png` (scie visée, victoires visées et estimées), `planche-3-tableau.png` (10 combats levier par levier, avec ce qui a bougé), `planche-4-banc-duel.png` (mesures).

**Code** (rien dans `src/`), dans `tools/difficulte/` : `courbe.ts` (`fightSettings(n)`), `courbe.test.ts` (Vitest, 15/15 via `node tools/difficulte/run-spec.mjs`), `banc-duel.mjs`, `modele-bande.mjs`, `planches.mjs`. ADR : `docs/adr/0001-fight-difficulty.md` (accepted). Glossaire : section « Difficulty » de `GLOSSARY.md`. Sources : `references.md`.

## Décisions (Adem a délégué : « d'après les autres jeux et le marché »)
Dents de scie ; leviers = réflexes + composition + attaquants max + signal, PV et dégâts fixes par type ; aide silencieuse (−8 dès la 2ᵉ défaite de suite, −24 au plus) ; combat 1 imperdable, l'entrée de la bande le clôt ; combat 9 à 3 bots ; joueur à **3 barres** (2 relevés).

## Cibles recalées (joueur moyen, 1er essai)
Repères : Royal Match ≈ 80 / 60 / 40 % (niveau normal / dur / très dur), plus de 90 % sur les premiers niveaux.
- Avant : 100 / 95 / 90 / 80 / 60 / 95 / 85 / 75 / 65 / 45 %.
- Maintenant : 100 / 95 / **92 / 90** / 60 / 95 / 85 / **70 / 60 / 40** %.
- Ce qui bouge : les 4 premiers combats passent tous à 90 % ou plus ; le chapitre 2 descend vers « dur » puis « très dur » ; Rhonda passe de 45 à 40 %. Les faibles et les bons suivent le même mouvement (planche 3).

## Mesuré (336 duels à 3 barres + 144 du 1er banc, règle de K.O. #32, moteur réel)
- **Combat 1 :** bot Tuto à 60 PV. 10 victoires sur 10 pour chaque joueur. Faible : médiane 26 s, au plus 35 s ; moyen 11 s ; bon 13 s. Il reste au moins 25 s pour les boutons du tutoriel et l'entrée de la bande.
- **Substitut de boss** (bot générique à 300 PV), joueur moyen : 75 % à 30, 88 % à 45, 38 % à 55, 25 % à 72. Une droite tracée à travers ces points place Gary à 48 et Rhonda à 62.
- **Avec 3 barres, les réflexes des bots remontent** pour garder les mêmes cibles :
  - bandes : 20, 0, 5 puis 20, 5, 25, 35 (avant : 5, −10, 10 puis 5, −5, 20, 25) ;
  - boss : 48 et 62 (avant : 40 et 48).

## Modèle, pas mesure
- Les 7 bandes sont estimées : le moteur ne gère que 2 combattants. Le modèle s'appuie sur 210 duels mesurés.
- Joueur moyen sur ses cibles : 97 / 95 / 96 / 97 / 85 / 74 / 62 % de victoires.
- Joueur faible un peu en dessous aux combats 7 à 9 (66 / 51 / 40 %) : l'aide silencieuse est là pour ça.
- Une bande gagnée dure 41 à 62 s en médiane pour le joueur moyen, 9 sur 10 sous 97 s.

## Incertitude restante
- Facteurs par type devinés : Heavy ×0,5 de dégâts et ×1,4 de résistance, +15 % quand 2 bots attaquent. Rejoué sur les duels mesurés, le modèle se trompe de 14 points au plus.
- 8 à 10 matchs par case : ±15 à 20 points. Le substitut de boss n'est pas monotone (88 % à 45 contre 75 % à 30), donc Gary à 48 est fragile.
- Le « bon » joueur simulé n'est pas meilleur que le « moyen » contre une bande. Pas de types de bots, pas de vrais boss, pas de tactile, pas d'arènes v1 (tout sur Archipel).
- À remesurer quand le moteur gérera 3 bots (fiche #22).
