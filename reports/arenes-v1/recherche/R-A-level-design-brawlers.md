# R-A · Level design des brawlers de fête et de plateforme-combat

Décision débloquée : les règles de level design (couverts, lignes de tir, hauteurs, flux, rythme, zones de risque) du plan des 2 arènes (gymnase à ring de 16 m, sous-sol sans ring).
Ne répète pas `reports/research/maps-physiques-bagarre.md` (12 règles de physique et de props) ni `docs/research/arena-map-design.md` (méthode de blockout). On va plus loin sur les proportions, les couverts, les causes d'ennui et d'injustice.

Légende : **[S n]** = fait trouvé dans la source n (§9). **[D]** = ma déduction ou ma proposition, jamais mesurée. **[repo]** = valeur lue dans `src/gameplay/tuning.ts`.

## 0. En deux phrases (version simple)

Une bonne map de bagarre est une scène de théâtre : assez petite pour que les combattants se croisent toutes les quelques secondes, assez encombrée pour qu'on puisse se cacher un instant, et qui change en cours de route de façon prévisible. Elle devient ennuyeuse quand on peut s'y planquer ou quand rien ne change, injuste quand un piège surprend ou tue d'un coup.

## 1. Ce qui rend une map fun à rejouer

1. **Quatre critères publiés pour classer les 18 maps de Gang Beasts** : mécaniques intéressantes (pièces mobiles), équité (la map ne punit pas celui qui reste immobile), dynamique propre (le terrain change pendant le combat), et bords qui récompensent l'outplay plutôt que le suicide facile [S 1]. C'est une liste de joueur, pas de développeur.
2. **Le meilleur classé, « Roof », cumule terrain varié, plusieurs zones de combat et éléments à état changeant** (panneaux, verrière, caméra de sécurité) [S 1]. Le ring de Gang Beasts (« Ring »), lui, est jugé très sûr et équilibré mais classé 2e seulement : rien n'y change, il ne teste que le combat brut [S 1]. **Conséquence directe pour notre gymnase : un ring seul est équitable et ennuyeux ; il faut des éléments qui changent autour.** [D]
3. **Taille proportionnelle au nombre de combattants.** Sakurai a créé Small Battlefield pour le 1 contre 1 parce que Battlefield lui semblait parfois trop large et Final Destination trop vide [S 2]. Dans Smash Ultimate, Final Destination grossit d'un facteur 1,5 dès que plus de 4 joueurs sont dans le match [S 3]. Brawlhalla décline une même map en trois tailles : Thundergard Stadium passe de 2 plateformes principales + 1 molle (1 contre 1) à 3 + 2 (3v3 et mêlée à 5 et plus) [S 4].
4. **Symétrie et lisibilité immédiate** : Battlefield, tenue pour l'une des stages les plus équitables, est symétrique, assez grande pour le mouvement, pas assez pour qu'on la fuie [S 5]. TowerFall mise sur la lecture instantanée plus une profondeur qui ramène les mêmes joueurs, sur une zone minuscule (départ en 320×240) [S 6]. Ses niveaux « Cataclysm » sont tous symétriques, seule la moitié gauche est tirée au hasard [S 7].
5. **Le chaos est dosé.** Mediatonic a visé environ 80 % de compétence et 20 % de chaos pour Fall Guys, et refusait un niveau qu'on ne résume pas en trois mots (source secondaire) [S 8].
6. **Changer le lieu en cours de partie force à relire la scène.** Dans Overcooked, la cuisine bascule à mi-niveau (bateau qui tangue, séisme qui coupe la moitié de la cuisine, deux camions sur autoroute) [S 9], et les niveaux comptent plus de tâches que de cuisiniers pour que personne ne reste à un seul poste [S 10, secondaire].

## 2. Proportions : ce qu'on a de chiffré, et ce qu'on déduit

**Aucun développeur de Gang Beasts, Party Animals, Stick Fight ou Fall Guys n'a publié de dimension d'arène.** Je ne l'ai trouvée nulle part ; les chiffres ci-dessous sont soit des repères d'autres jeux, soit de l'arithmétique sur nos propres valeurs.

**Chiffres sourcés**
- Hauteurs de couvert (Naughty Dog, Uncharted 4) : haut ≥ 1,75 m, bas 1,0 à 1,25 m (à hauteur de taille), ≤ 0,5 m = ce n'est plus un couvert [S 11].
- Un couvert bas laisse voir l'action et permet de tirer de partout ; Epic le préfère au couvert haut en multijoueur. Gridlock (Gears of War 1) = beaucoup d'espace ouvert + beaucoup de couverts bas + longues lignes de vue qui montrent les flancs [S 11].
- L'espacement des couverts se cale sur la distance qu'on parcourt en courant [S 12]. Les grandes portes/couloirs font environ le double des secondaires (+1 m ne se voit pas) [S 13].
- Cycles de plateformes Brawlhalla : Western Air Temple, deux plateformes molles qui montent/descendent en sens inverse toutes les 31,25 s, 5,2 s par déplacement ; Shorwind Fishing Port, 31,25 s en bas puis 17,3 s en haut [S 4].
- Smash Ultimate : 8 à 10 stages légales en tournoi majeur (les autres sont jugées trop aléatoires), 4 à 6 en tournoi régional [S 14].
- Brawl Stars : éviter les passages d'une case (le brawler s'y coince), ne pas surcharger de petits obstacles, mélanger les types d'obstacles [S 15].

**Nos valeurs [repo]** : perso = capsule 1,8 m de haut, 0,8 m de large (rayon 0,4) ; course 6,5 m/s ; saut double ; tir blaster 24 m/s, objet lancé 18 m/s ; l'anneau de parade s'affiche 0,4 s avant l'impact ; pièges toutes les 20 à 30 s avec 3 s d'avertissement ; caisse toutes les 35 s.

**Arithmétique [D]**
- Ring 16 × 16 m = 256 m² = 8,9 hauteurs de perso (H) de côté. À 6,5 m/s, on le traverse en 2,5 s. Un tir blaster le traverse en 0,67 s : une ligne de tir libre sur toute la diagonale (22,6 m, 0,94 s) laisse presque le temps de réagir, mais pas assez sur mobile avec le pouce.
- Une bande de 3 bots + le joueur = 4 combattants : **64 m² chacun**. Un duel de boss (2) donne 128 m² chacun, donc deux fois trop d'air selon la logique de Smash (la map rétrécit pour le 1 contre 1). Il faut réduire la zone jouable en duel (voir règle 1).
- Distance courue pendant l'anneau d'alerte : 6,5 × 0,4 = **2,6 m**. Si un couvert est plus loin que ça, la parade est la seule défense ; s'il est plus près, on peut aussi se mettre à l'abri.
- Les trois classes de hauteur de couvert, transposées à H = 1,8 m : bas = 1,0-1,25 m, haut = 1,8 m et plus ; tout ce qui est entre 1,3 et 1,7 m se lit mal (ni bas ni haut).

## 3. Couverts, lignes de tir, hauteurs, flux

1. **Moins de couvert vaut mieux** [S 11] : il bloque la vue et cache ce qui se passe. Trop de couverts larges et hauts font un labyrinthe où l'on se perd. Pour BROSKIS, la vue est lue par un public sur téléphone : moins encore.
2. **Couvert isolé (tourner autour) contre couvert directionnel (avec un côté dos)** [S 11]. L'isolé fait des duels de contournement et convient au dernier combat ; le directionnel laisse un angle mort et sert un front fixe. Un bot Shooter qui tire après une ligne rouge de 0,4 s a besoin de couverts isolés, sinon on le coince contre un mur.
3. **Un couvert vit entre deux états** : l'incassable, ou le cassable qui est une protection temporaire ; un couvert mobile doit être très gros ou très lent, sinon on ne sait plus l'utiliser [S 11]. Un couvert détruit qui disparaît fait revenir une zone de tir ouverte [S 12].
4. **Une zone de tir (sol ouvert) doit être contrebalancée par un couvert, et un objet à forte valeur placé dans la zone dangereuse crée le choix risque/récompense** [S 12]. Chez nous : l'arme qui tombe au K.O. d'un bot, ou la caisse, peut se poser au milieu et non au bord.
5. **Étages** : empiler des surfaces (passerelle, estrade) change la lecture du combat et donne des angles de tir variés, mais le combat devient une tour de visée si le palier voit tout [S 12]. Un jeu à saut double a un avantage : les paliers se rejoignent facilement. La hauteur d'un palier se mesure en sauts d'un perso de référence, comme le fait la fiche de stage de Smashcraft (« atteignable avec un saut et un double saut », règle d'un projet amateur, non publiée) [S 16].
6. **Fixer les mesures avant de modéliser** : saut, échelle et marche ont été fixés au début de PowerWash Simulator, puis les bâtiments construits autour [S 17]. Pour les arènes : mesurer d'abord le saut, la portée et la vitesse dans une salle de test, ensuite poser le décor [S 13].

## 4. Éléments dynamiques qui relancent un combat

Ce qui marche, par ordre d'utilité pour nous :
- **Phase de décor qui déplace le centre de gravité du combat** : Pokémon Stadium 2 a 5 dispositions (arène de base + 4 transformations) qui arrivent dans un ordre non fixe ; hazards coupés = la transformation est coupée aussi [S 18]. Chez Brawlhalla, les plateformes changent d'étage selon un cycle de 31 s [S 4]. Block Party de Fall Guys escalade en 3 phases (murs, murs + barres, zone qui se resserre), reprise de la recherche précédente.
- **Piège avec avertissement visible, d'abord** : voitures d'Onett (point d'exclamation) et de Mario Circuit (arrivée visible de loin) sont plus acceptées que Frigate Orpheon (retournement de la stage) ou Orbital Gate Assault (transitions soudaines) [S 19]. La légalité d'une stage dépend surtout de la prévisibilité du danger et du contrôle qu'il retire au joueur [S 19].
- **Pièges qui obéissent au joueur** : trappes de Smash qui s'ouvrent à la proximité d'un combattant après un délai, ou quand on leur inflige des dégâts [S 19]. Idée d'adaptation : on tape le support, le panier tombe.
- **Élément de décor qui change l'état de la salle sans changer la forme** : Gang Beasts « Roof » a des éléments qui changent [S 1]. Contre-exemple : le « Train » de Gang Beasts, dont les changements constants agacent plus qu'ils ne divertissent [S 1].
- **Deux rythmes en même temps** : un cycle lent (30 s, la salle change) et des événements courts déclenchés par les joueurs. [D]
- **Mauvais ressort dynamique** : effondrement aléatoire (Billboard, Gang Beasts, jugé injuste [S 1]) ; lent, imprévisible, ou qui dépend d'un bug physique (Elevators : des ascenseurs se bloquent et téléportent [S 1]).

## 5. Ce qui rend une map ennuyeuse ou injuste (exemples nommés)

| Défaut | Exemples | Source |
|---|---|---|
| Camping (zone où l'on se cache sans risque) | Temple (très grande, cercles de camping) ; Venom et Corneria (derrière l'aileron) ; Gang Beasts Chutes (zone arrière protégée), Trucks (l'intérieur), Billboard (le toit) | S 1, S 20 |
| Map statique | Ring (Gang Beasts) : équitable mais rien ne change ; Final Destination 64 : l'absence de plateformes favorise le camping | S 1, S 20 |
| Trop grande ou trop petite | Temple (≈ 75 m), jugée trop grande ; Peach's Castle et Fountain of Dreams trop petites à 4 joueurs | S 20 |
| Piège qui tue d'un coup ou presque | Jungle Japes (Klaptrap), Peach's Castle (Bill Banzai) ; Onett (voitures > 30 % de dégâts) ; Port Town Aero Dive (K.O. sous 50 %) | S 20 |
| Caméra qui cache ou pénalise | Billboard (le côté éloigné disparaît) ; Icicle Mountain (la caméra qui défile place certains persos au bord bas) | S 1, S 19 |
| Passages qui coincent | Brawl Stars : passage d'une seule case ; Gang Beasts Crates : les cordes attirent l'attention et les mouvements deviennent pénibles | S 15, S 1 |
| Sortie sans effort | Les blast lines « walk-off » (Mushroom Kingdom, Onett, Green Hill Zone, Big Blue) laissent des K.O. gratuits sans jeu hors-scène | S 20 |
| Avantage pour un personnage | Kazuya sur Final Destination (débat) ; Meta Knight sur Rainbow Cruise | S 3, S 20 |
| Matchs interminables | Temple, New Pork City, Great Cave Offensive : bannies sous la « règle du gentleman » | S 20 |

À retenir pour nous : les deux grands poisons sont **le camping** et **le piège qui retire le contrôle**. La chute hors map ne s'applique plus (K.O. aux coups), mais l'équivalent existe : un bot qui tombe seul dans un trou, ou un coin où un bot du joueur est coincé sans pouvoir réagir. [D]

## 6. Lisibilité (PowerWash, Overcooked, Fall Guys, Smash)

- **Contraste clair/sale** : repeindre une table de gris foncé en blanc crème a rendu la saleté restante plus visible ; chaque niveau a une silhouette propre ; les éléments à laver se découpent suivant les bords que le joueur attend ; la fin d'un élément déclenche image + son [S 17]. Transposé : les éléments qui peuvent bouger/casser se découpent comme un objet distinct, avec une couleur d'alerte réservée.
- **Overcooked** : une seule touche d'interaction, icônes pour chaque étape, minuteur visible sur chaque tâche [S 9, S 10]. La carte n'a rien d'autre à apprendre que la disposition.
- **Smash** : couleurs de stage sourdes et taille de stage réglée pour que les combattants restent repérables ; une stage doit rester naturelle sous plusieurs angles de caméra [S 5].
- **Fall Guys** : système de couleurs et motifs pour reconnaître les éléments interactifs, niveaux « propres et simples » (reprise de `reports/research/maps-physiques-bagarre.md`, règle 7).
- **Brawl Stars** : l'herbe cache un brawler ; elle sert de couvert doux (les joueurs ne voient pas dedans) [S 15, S 11].

## 7. Ce que je n'ai pas trouvé (à ne pas sur-lire)

- Pas de talk GDC, postmortem ou dimension officielle sur Gang Beasts, Party Animals ou Stick Fight. Gang Beasts : une interview de 2014 (dix maps, peu d'objets, on construit en jouant) [S 21] et un classement de joueurs [S 1]. Stick Fight : des avis, aucune analyse exploitable.
- Aucune dimension de Final Destination, de Battlefield ou de zone de mort en unités dans les sources lues (la page SmashWiki en donne 16 m par comparaison avec Minecraft, ce qui n'est pas une mesure officielle) [S 5].
- Les moyennes « 8 à 10 stages légales » viennent de la communauté compétitive de Smash, un public de joueurs experts, pas de jeunes de 13 ans sur mobile.
- Le 80/20 compétence/chaos de Fall Guys vient d'un relais de presse, pas d'une source primaire [S 8].

## 8. Règles applicables à BROSKIS (10, chacune mesurable)

1. **Zone jouable proportionnelle au nombre de combattants** : bande (4 combattants) ≈ 60 à 70 m² chacun, soit 16 × 16 m ; duel de boss (2) : zone ramenée à environ 11 × 11 m (≈ 60 m² chacun) par barrières/caméra, sans changer la map. Mesure : aire jouable ÷ nombre de combattants entre 55 et 75 m². [D, inspirée de S 2, S 3, S 4]
2. **Deux classes de couverts, rien entre les deux** : bas 1,0-1,25 m, haut ≥ 1,8 m ; aucun obstacle de 1,3 à 1,7 m. Par arène : 6 à 8 bas et 2 à 3 hauts sur 256 m². Mesure : script qui liste la hauteur des colliders de décor. [S 11 pour les hauteurs, D pour le nombre]
3. **Couvert à portée d'un pas pendant l'alerte** : pour 90 % des cases d'une grille de 1 m, un couvert à ≤ 4 m (2,6 m = distance courue pendant l'anneau de 0,4 s ; on accepte 4 m au bord). Aucune ligne de tir libre continue > 14 m dans l'arène principale. Mesure : calcul sur le plan de l'arène. [D]
4. **Aucun passage < 1,6 m** (deux diamètres de perso) entre deux obstacles, même après avoir tout cassé. Aucune poche fermée sur trois côtés. Mesure : remplissage de grille sur le plan, avant et après casse. [S 15 + D]
5. **Au moins 70 % du sol de l'arène reste libre** et tout le sol central reste praticable en fin de combat (rien de cassé ne coupe une route). Mesure : surface libre mesurée à t = 0 et après casse maximale. [D, inspirée de S 12]
6. **Étages** : au plus un palier, accessible en un saut simple mesuré par script, couvrant au plus 25 % de la surface. Aucune cachette en hauteur sans accès par au moins deux côtés. [D, inspirée de S 16, S 17]
7. **Chaque élément dynamique obéit à quatre chiffres** : avertissement visible ≥ 1,5 s (le dépôt a 3 s), recharge ≥ 3 s, au moins une façon pour le joueur de le déclencher, et jamais plus de 30 % de dégâts en un impact ; aucun élément n'est un K.O. direct. Mesure : tableau par élément, vérifié dans le code. [S 19, S 20, D pour les seuils]
8. **Rythme** : 3 changements d'état marquants par combat de 60 à 90 s ; premier avant 25 s, dernier après 55 s ; pas deux événements dans la même fenêtre de 10 s. Cycle lent de l'arène : 25 à 35 s (Brawlhalla : 31 s). Mesure : journal d'événements sur 10 combats scriptés. [S 4, D]
9. **Anti-camping** : chaque couvert est contournable (accessible de ≥ 2 côtés) ; aucun bot immobile plus de 10 s sans être touchable depuis au moins 2 directions ; les armes qui tombent sont posées en zone ouverte, pas dans les poches. Mesure : 30 combats scriptés, 0 cas de bot immobile > 10 s dans une case de 2 × 2 m. [S 1, S 20, D]
10. **Lisibilité** : une couleur/un motif réservé aux éléments qui bougent, cassent ou blessent (aucun décor passif ne l'utilise) ; combattants repérables en niveaux de gris sur capture 16:9 d'un téléphone (silhouette plus claire ou plus sombre que le sol sur 4 tokens de luminance) ; fond de ring désaturé. Mesure : capture en gris + recherche des tokens de couleur d'alerte dans `src/art/tokens.js`. [S 5, S 11, S 17, D]

## 9. Sources

1. Classement des maps Gang Beasts (critères, camping, Billboard, Chutes, Ring, Roof) : https://gameplay.tips/guides/6839-gang-beasts.html
2. SmashWiki, Small Battlefield (raisonnement de Sakurai) : https://www.ssbwiki.com/Small_Battlefield
3. SmashWiki, Final Destination (SSBU), facteur 1,5 au-delà de 4 joueurs : https://www.ssbwiki.com/Final_Destination_(SSBU)
4. Wiki Brawlhalla : https://brawlhalla.wiki.gg/wiki/Thundergard_Stadium · https://brawlhalla.wiki.gg/wiki/Western_Air_Temple · https://brawlhalla.wiki.gg/wiki/Shorwind_Fishing_Port
5. SmashWiki, Battlefield (SSBU) : https://www.ssbwiki.com/Battlefield_(SSBU) · Source Gaming, stage design de Melee : https://sourcegaming.info/2017/07/22/melee_stage_design/
6. Game Developer, Road to the IGF : TowerFall : https://gamedeveloper.com/design/road-to-the-igf-matt-thorson-s-i-towerfall-ascension-i-
7. Tumblr TowerFall, génération de niveaux symétriques : https://www.tumblr.com/towerfall/102467865299/procedural-level-mutation
8. Fall Guys, 80/20 et règle des trois mots (relais de presse) : https://m.tonight.co.za/technology/gaming/fall-guys-developers-talk-crunch-level-design-and-lore-c2c129f6-ddaa-43cf-81c3-bed3974e2ed6
9. Superjump, Overcooked : https://superjumpmagazine.com/overcooked-how-design-creates-teamwork
10. Wikipédia, Overcooked : https://en.wikipedia.org/wiki/Overcooked · Game Developer : https://www.gamedeveloper.com/design/road-to-the-igf-ghost-town-games-i-overcooked-i-
11. The Level Design Book, couverts (hauteurs Uncharted 4, Gridlock, Dust2) : https://book.leveldesignbook.com/process/combat/cover
12. Game Developer, Anatomy of a Combat Zone : https://www.gamedeveloper.com/design/anatomy-of-a-combat-zone
13. Game Developer, Level design for combat (métriques) : https://www.gamedeveloper.com/design/level-design-for-combat
14. SmashWiki, légalité des stages (8 à 10 stages, causes de ban) : https://www.ssbwiki.com/Stage_legality
15. Guide du Map Maker de Brawl Stars : https://gamingonphone.com/guides/brawl-stars-map-maker-guide-tips
16. Fiche de projet amateur, hauteur de plateforme en sauts : https://github.com/tompassarelli/smashcraft/issues/154 (règle interne, pas une source de référence)
17. 80.lv, level design de PowerWash Simulator : https://80.lv/articles/level-design-of-powerwash-simulator
18. SmashWiki, Pokémon Stadium 2 : https://www.ssbwiki.com/Pok%C3%A9mon_Stadium_2
19. SmashWiki, dangers de stage (prévisibilité, avertissements, trappes) : https://www.ssbwiki.com/Stage_hazard
20. SmashWiki, légalité (même page que S 14, détails Temple, Onett, Japes, walk-off) : https://www.ssbwiki.com/Stage_legality
21. Bit-tech, interview Gang Beasts 2014 : https://bit-tech.net/reviews/gaming/pc/interview-gang-beasts/2/
