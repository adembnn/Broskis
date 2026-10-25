# R10 · Méta-jeu et rétention sans pub ni achat (2026-10-25)

Décision débloquée : ce qu'on met autour du combat pour faire revenir le joueur, hors ligne, sans monétisation ni serveur, pour le test Voodoo de 3 jours.

## Ce qui tient J1/J7 et marche hors ligne
- **Coffre à ouverture différée** (Clash Royale) : gagné au combat, 1 seul en déblocage à la fois, 3 à 12 h, 4 emplacements. Il découpe le jeu en sessions courtes et crée une raison de revenir. 100 % local. [gamedeveloper.com 2016](https://www.gamedeveloper.com/design/clash-royale---deconstructing-supercell-s-next-billion-dollar-game), [The Math of Clash Royale 2016](https://www.gamedeveloper.com/design/the-math-of-clash-royale)
- **Progression permanente après chaque partie** (Archero, Survivor.io) : on repart toujours plus fort, et les systèmes se débloquent goutte à goutte sur plusieurs jours. Chaque fonction grisée est une promesse de retour. [mobilegamer.biz 2023](https://mobilegamer.biz/the-design-secrets-powering-habbys-hit-machine/), [Deconstructor of Fun 08-2019](https://www.deconstructoroffun.com/blog/2019/8/9/why-archero-banked-25m-but-leaves-25m-hanging-hlx9n)
- **Série de connexions** : récompense croissante, gros lot à J7. Remettre la série à zéro casse la motivation. [mobbin.com 2024](https://mobbin.com/blog/streaks-are-about-losing-a-study-of-859-streak-designs)
- **Parcours d'accueil du méta sur 7 jours** : une seule mécanique nouvelle par jour, la récompense de demain annoncée. [fastsight.ai](https://fastsight.ai/lab/metagame-your-second-hook)
- **Impossible sans serveur** : classements, clans, dons, PvP, événements synchronisés, boutique tournante.

## Chiffres d'un test Voodoo
- Android : CPI de 0,10 à 0,20 $, J1 de 38 à 45 %, J7 de 8 à 15 % (historique, environ 2020). [PocketGamer](https://www.pocketgamer.biz/voodoo-opens-android-testing-to-all-partner-studios/)
- Hybrid-casual : J1 ≥ 45 %, J7 ≥ 15 %, J30 ≥ 10 %, plus le temps de jeu quotidien. [Game World Observer 25-07-2023](https://gameworldobserver.com/2023/07/25/voodoo-hybrid-games-d7-retention-games-and-names-podcast)
- Seuils souples : lancements avec 12 % à J7 quand le temps de jeu compense ; Push 'Em All à 46 % J1 avec 15 à 20 min par jour. [gamedeveloper.com 2020](https://www.gamedeveloper.com/production/shaking-up-measurability-with-flexible-kpis)
- Archero environ 80 % J1 au lancement ; Survivor.io 44 % J1, 15 % J7. [mobilegamer.biz 10-2022](https://mobilegamer.biz/two-months-in-survivor-io-passes-75m-from-37m-downloads/)
- Premier lancement : jouer tout de suite, zéro texte, de courtes étapes, un seul objectif, aucune boutique, des premiers niveaux faciles. [supersonic.com](https://supersonic.com/learn/blog/optimizing-ftue/), [Apple, Onboarding for Games](https://developer.apple.com/app-store/onboarding-for-games/)

## Faire désirer l'arme suivante
- Rareté et fusion de doublons (Archero, Survivor.io) ; risque : un mur de puissance vers les chapitres 5 à 7. [Naavik 2022](https://naavik.co/deep-dives/survivorio-archeros-footsteps/)
- Déblocage par un exploit affiché (Gunfire Reborn : « tuer l'élite X 3 fois »). [notes de mise à jour 2022-23](https://gfrm.yijoys.com/en/m/news/news_540.shtm)
- Déblocage linéaire visible (Brawl Stars, Starr Road) : l'arme suivante est grisée à l'accueil, avec la distance restante. [gameindustrylibrary.com 2024](https://gameindustrylibrary.com/documents/brawl-stars-learnings-from-the-removal-of-loot-boxes)
- Point commun : la prochaine arme est toujours visible avant d'être accessible.

## Ce qui tue J1
Trop de systèmes trop tôt, trop de monnaies (une monnaie par horizon de décision : [hayao.dev](https://hayao.dev/docs/codex/antipattern-currency-spaghetti)), la puissance maximale atteinte trop tôt, un mur de répétition sans variété.

## Ce que les éditeurs disent de ne pas faire avant d'avoir des chiffres
Pas de contenu de haut niveau ni de social : on teste le cœur du jeu. [Azur Games](https://azurgames.com/blog/new-midcore-development-workflow/), [PocketGamer.biz](https://www.pocketgamer.biz/a-major-lesson-from-hypercasual-for-the-rest-of-the-industry-launch-fast-test-the-core-gameplay-forget-the-rest/), [Kwalee](https://medium.com/kwalee-blog/how-to-market-test-your-hypercasual-game-dca495633615). Que ce soit la position officielle de Voodoo : non vérifié.

## Méta minimal recommandé pour Broskis (% = probabilité qu'un autre LLM le propose)
1. L'arme suivante est visible et grisée sur le parcours, avec sa condition (85 %).
2. Un coffre de victoire à ouverture différée : 2 emplacements, 4 h et 8 h, il contient une arme ou un habillage (70 %).
3. Une seule monnaie, dépensée en un seul endroit : l'amélioration d'arme (50 %).
4. La récompense de demain annoncée en fin de session (« demain : le balai-boomerang ») plutôt qu'une série punitive (15 %).
5. Rien d'autre : ni quêtes, ni pass, ni énergie (35 %).

Non vérifié : Punch Hero, Shadow Fight 3, Stumble Guys.
