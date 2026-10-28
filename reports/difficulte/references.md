# Références : courbes de difficulté et rejouabilité (fiche #18, 2026-10-28)

Décision débloquée : la forme de la courbe des 10 combats, les cibles de victoire par combat et les leviers à utiliser. Recherche web faite par un agent (Sonnet), relue ; « (non vérifié) » = source secondaire ou page inaccessible. Aucun chiffre ici n'est une mesure de Broskis.

## Ce que font les jeux de la catégorie
| Jeu | Structure | Forme | Leviers | Source |
|---|---|---|---|---|
| Candy Crush | niveaux à la suite | un niveau dur souvent suivi d'un plus léger ; « escalier de complexité » | obstacles simples puis composés ; bots de test qui prédisent le taux de réussite | [pocketgamer.biz 16/01/2026](http://www.pocketgamer.biz/crafting-candy-crushs-difficulty-blockers-level-design-ai-and-the-complexity-staircase/) |
| Candy Crush (GDC) | idem | le niveau 65, trop dur, convertit le plus mais fait aussi le plus partir ; plus facile = joueurs gardés plus longtemps | profil de compétence du joueur, retrait des niveaux les moins fun | [mobilegamer.biz 27/03/2024](https://mobilegamer.biz/how-king-defines-a-good-candy-crush-saga-level-and-why-it-constantly-prunes-the-bad-ones/) |
| Royal Match | mondes de 20 niveaux | nouvelle mécanique, puis pic « Hard » ou « Super Hard », puis niveau bonus | nombre de coups, étiquette « Hard » affichée | [gamigion](https://www.gamigion.com/royal-match-level-design-insights/) (année non affichée) |
| Archero | 11 salles : 4 ennemis, salle d'ange, 4 ennemis, boss | montée dans le chapitre, répit au milieu | salle d'ange (soin ou compétence), pacte du démon | [Game Developer 03/07/2019](https://www.gamedeveloper.com/design/finding-the-fun-archero-part-1---gameplay) |
| Shadow Fight 3 | duels, 9 réglages d'IA par étape | on part d'un bot imbattable qu'on affaiblit | délai avant d'agir, « rancune » face aux attaques répétées | [80.lv 16/12/2019](https://80.lv/articles/ai-in-fighting-games-dissecting-shadow-fight-3) |
| Shadow Fight 3 (boss) | 3 rounds | rage à 100 %, 70 %, 50 % selon le round | rage qui monte à chaque coup reçu | [Game Developer 18/03/2019](https://www.gamedeveloper.com/design/creating-cool-boss-fights) |
| Smash Ultimate, Classic | 7 combats + bonus + boss | intensité 0 à 9,9 qui suit la performance ; continuer = −0,7 | niveau de l'IA, intensité | [SmashWiki Intensity](https://www.ssbwiki.com/Intensity) |
| Smash, IA 1 à 9 | — | N1 colle l'adversaire et frappe mollement ; N9 réagit en 1 image | réaction, défense, variété, récupération | [SmashWiki IA](https://www.ssbwiki.com/Artificial_intelligence) |
| Brawl Stars, Robo Rumble | vagues, boss aux vagues 7, 14, 21 | PV et dégâts montent par paliers, remis à zéro après chaque boss | une vague toutes les 13 s | [samurai-gamers 22/01/2019](https://samurai-gamers.com/brawl-stars/robo-rumble-guide/) (non vérifié) |
| Brawl Stars, Boss Fight | paliers nommés | chaque palier ajoute une attaque ; « colère » qui monte avec la durée | attaques, chrono de rage | [esports.net](https://www.esports.net/news/mobile-games/highest-boss-fight-level-brawl-stars) (non vérifié) |
| Brawl Stars, matchmaking | matchs de moins de 3 min | statut « outsider » affiché quand l'écart est grand | moins de trophées perdus | [Supercell 10/03/2020](https://supercell.com/en/games/brawlstars/fr/blog/game-updates/underdog-nouveau-système-de-matchmaking) |
| Clash Royale | 5 combats d'entraînement | sans limite de temps au début | bot « compétent » depuis 2023 | [pocketgamer.biz 03/03/2016](https://www.pocketgamer.biz/ftue-clash-royale/), [Supercell 23/10/2023](https://supercell.com/en/games/clashroyale/blog/release-notes/app-store-update-october-23-2023/) |
| Crash Bandicoot 2-3 | sections | « aider les faibles sans changer le jeu pour les forts » | masque Aku Aku et obstacles ralentis après des morts répétées | [Activision 17/07/2017](https://blog.activision.com/crash-bandicoot/archives/go-ahead-and-jump) |
| Left 4 Dead | cycle montée, pic, relâche | le « Director » mesure le stress | nombre d'ennemis, horde si on traîne | [Game Developer 07/02/2013](https://www.gamedeveloper.com/design/the-discomfort-zone-the-hidden-potential-of-valve-s-ai-director) |
| Punch-Out!! | 3 circuits | premiers adversaires très faciles ; chacun est une serrure à une clé | motifs à apprendre | R9 et critiques ; aucun chiffre trouvé |

## Chiffres utilisables comme cibles
- **Royal Match, tentatives par niveau** (non vérifié) : environ 1,2 sur un niveau normal, 1,6 sur un Hard, jusqu'à 2,5 sur un Super Hard. Converti en victoire au 1er essai : environ 80 %, 60 % et 40 % (calcul, pas une mesure).
- **Boss** : « règle des 3 morts » (avis, [Game Developer 2009](https://www.gamedeveloper.com/design/rule-of-3-deaths-in-a-boss-fight)) : 2 échecs acceptables, le 3e essai doit être le bon.
- **Premiers niveaux** : plus de 90 % de réussite sur les niveaux 1 à 5, sinon le tutoriel est flou (heuristique, non vérifié).
- **Durées** : Brawl Stars < 3 min par match ; Archero < 1 min par salle ; boss 90 à 150 s (synthèse R9, non vérifiée). **Aucune source ne donne la durée d'un premier combat** : les 60 s de la fiche sont notre cible, pas une norme.
- **Aides après échec** : Mario NSMB Wii, aide proposée après 8 morts ; Hades, mode Dieu −20 % de dégâts puis −2 % par mort (secondaire) ; Smash, continuer = −0,7 d'intensité.

## Ce qui revient
1. **Facile après difficile**, écrit noir sur blanc (King, Royal Match ; un jeu de mots testé sur environ 1 000 joueurs confirme les dents de scie : [arXiv 1905.06379](https://arxiv.org/pdf/1905.06379)).
2. **Nouveauté d'abord sur un niveau facile**, la difficulté ensuite (escalier de complexité de King, nouvelle mécanique puis Hard chez Royal Match).
3. **L'IA se règle par le délai de réaction et la qualité des choix**, pas par des stats gonflées (Shadow Fight 3, Smash) : c'est déjà le principe de `levels.ts` (« le bot n'a AUCUN bonus de stats »).
4. **Les boss durcissent par le comportement** (rage par seuils, nouvelle attaque par palier), pas seulement par les PV.
5. **Les aides sont petites et déclenchées par des échecs répétés au même endroit**, jamais une grosse bascule.

## Ce qui se contredit
- **Aide cachée ou affichée** : Crash et Mario Kart aident en secret ; Brawl Stars affiche le statut « outsider ».
- **Combien d'échecs** : 2,5 essais au pire (Royal Match) ou 3 morts sur un boss ; Archero fait recommencer tout le chapitre.
- **Aider les derniers ou récompenser le talent** : Mario Kart accepte la chance ; King refuse de « concevoir pour les moyennes ».
