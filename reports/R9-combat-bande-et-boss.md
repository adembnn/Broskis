# R9 · Combat contre une bande et recette des boss (2026-10-25)

Décision débloquée : les règles du combat « un contre plusieurs » et la recette des boss.

## Empêcher 3 à 5 ennemis d'attaquer en même temps
- **Le jeton d'attaque** (DOOM 2016) : une IA demande un jeton pour attaquer, le nombre de jetons plafonne les attaques simultanées, et les autres attendent leur tour. Une grosse attaque consomme tout le budget. Sur le prototype de la source : 8 IA sans jetons = le chaos ; avec jetons, jamais plus de 3 attaques à la fois. [xbloom.io 19-03-2021](https://xbloom.io/2021/03/19/designing-a-combat-system/)
- **Le cercle de placement** (Arkham) : les ennemis se répartissent en anneau autour du joueur, au plus 2 ou 3 frappent à la fois, chaque attaque est annoncée au-dessus de la tête, et la parade compte même pendant une animation. [clutteredmind 19-11-2017](https://clutteredmind.wordpress.com/2017/11/19/game-anatomy-freeflow-combat/)
- **Sifu** : un verrou souple qu'on change instantanément de cible, et une agressivité dosée pour qu'on se sente « entouré sans être submergé ». [blog PlayStation 07-02-2022](https://blog.playstation.com/2022/02/07/sifu-out-tomorrow-developer-tips-to-survive-your-journey/)
- **DOOM** : les ennemis visent moins bien un joueur qui court vite. [gamedeveloper.com](https://www.gamedeveloper.com/design/cyber-demons-the-ai-of-doom-2016-)
- **Archero** : 5 familles d'ennemis seulement, rendues lisibles par des signes géométriques distincts, par exemple une ligne rouge avant un tir. [gamedeveloper.com 2019](https://www.gamedeveloper.com/design/finding-the-fun-archero-part-1---gameplay)
- **Taille de bande :** aucun chiffre ne fait référence (non vérifié). Synthèse : 3 bots actifs en standard sur mobile, 4 ou 5 seulement si 2 au plus attaquent en même temps.

## Changer de cible sur mobile
- Brawl Stars : un simple toucher tire sur la cible la plus proche, glisser le joystick vise à la main, et il n'y a aucun sélecteur de cible (wiki, non vérifié).
- Score de cible combinant la distance et l'angle par rapport à la visée ([papier](http://www.ngorski.com/data/uploads/paperstargetingandaiming/best-target-selection-for-auto-aiming.pdf)) ; verrou « collant » ([gamedeveloper.com](https://www.gamedeveloper.com/design/how-to-create-a-fair-auto-aiming-system-in-a-robot-shooter-)).
- God of War 2018 conseille de couper son verrou dans les grosses foules (non vérifié).
- **Pour Broskis :** un verrou souple permanent, choisi par score distance et angle, signalé par un glyphe au-dessus de la cible. On change de cible en touchant un autre bot ou d'un coup de stick de tir vers lui.

## Recette d'un boss marquant
- **Punch-Out!! :** chaque adversaire est une serrure avec une seule clé. Un signe avant-coureur par attaque, un schéma à mémoriser, une punition précise. Une fois compris, on le bat sans prendre un coup. [vice.com](https://www.vice.com/en/article/pg5jyy/what-mike-tysons-punch-out-taught-us-about-fighting)
- **Les signes avant-coureurs ne se chevauchent jamais,** et ils se lisent à la silhouette (Mike Birkhead). [gamedeveloper.com](https://www.gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer)
- **Le point médian :** une fausse victoire ou une transformation qui relance l'enjeu. [gamedeveloper.com](https://www.gamedeveloper.com/design/boss-battle-design-and-structure)
- **Cuphead :** la lisibilité passe avant le style, et les attaques servent à faire bouger le joueur. [gamesradar.com](https://www.gamesradar.com/idxbox-studio-mdhr-and-cuphead/)
- **Shadow Fight 2,** le plus proche de Broskis : chaque démon a une arme signature, un pouvoir unique qui impose un style de jeu, son thème musical et sa réplique d'entrée, et on ne l'affronte qu'après 5 gardes du corps (wiki, non vérifié).
- **Rejouer tout de suite :** après un échec, on est de retour au combat en moins de 2 s.
- **Durée visée :** de 90 à 150 s par tentative de boss. C'est une synthèse, non vérifiée comme norme.

## Rythme du parcours
- **Shadow Fight 2 :** 5 gardes du corps, puis le démon. **Archero :** 4 salles, une salle de répit, 4 salles, puis le boss.
- **Courbe en dents de scie :** les abandons se concentrent sur le niveau qui suit le plus dur, donc on place une bande facile juste après chaque boss (non vérifié).
- **Robo Rumble (Brawl Stars) :** le boss enrage s'il n'est pas tué à temps, ce qui empêche un combat de traîner (wiki, non vérifié).

## Réaliste pour 2 personnes
- Archero a été fait par 11 personnes, dont 2 programmeurs, avec environ 5 familles de comportements d'ennemis. [bayjinger.com 17-07-2019](https://www.bayjinger.com/2019/07/17/archero/)
- Critères de Sakurai (Smash Run) : chaque ennemi a un trait unique, demande peu de travail et réutilise des éléments existants. [sourcegaming.info 09-07-2015](https://sourcegaming.info/2015/07/09/i-answer-some-questions-sakurai-famitsu-column-vol-461-464/)
- **3 archétypes suffisent :** un qui charge, un qui tire, un lourd ou un rapide. La variété vient des compositions.

## Règles proposées pour Broskis
1. Un jeton d'attaque : au plus 2 attaquants à la fois (1 tir et 1 charge), les autres tournent autour, hors de portée.
2. Un bot hors de l'écran n'attaque pas.
3. Un seul signe avant-coureur à la fois, d'au moins 400 ms, avec une forme et une couleur par archétype.
4. Une bande de 3 bots en standard, 4 en fin de parcours. La difficulté monte par la composition de la bande et l'arène qui rétrécit, pas par le nombre.
5. Le verrou souple permanent décrit plus haut. La parade à 150 ms marche quelle que soit la cible.
6. Les bots visent moins bien un joueur qui court, et la bande enrage si le combat dépasse environ 60 s.

## 5 boss (% = probabilité qu'un autre LLM le propose)
1. **Le miroir :** il pare tes tirs et te les renvoie, ce qui donne un rallye de parades qui accélère (50 %).
2. **Les jumeaux :** l'un charge pendant que l'autre tire ; en éjecter un rend l'autre furieux (55 %).
3. **L'aspirateur géant :** il t'aspire vers le bord, et tu dois lui renvoyer ses débris dans l'embout (30 %).
4. **La photocopieuse :** elle imprime des copies fragiles d'elle-même, qu'il faut éjecter pour exposer la vraie (12 %).
5. **Le réveil-métronome :** ses attaques tombent sur le tic-tac, qui accélère, et l'arène perd un pan à chaque sonnerie ; la musique sert de signe avant-coureur (10 %).
