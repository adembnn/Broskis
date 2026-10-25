# Terrain · comment les jeux du genre font varier arènes et combats (2026-10-25)

Décision débloquée : comment rendre les arènes de Broskis non statiques (carte de rejet n° 2).
Règle de lecture : une source par affirmation ; `[?]` = non vérifié dans une source primaire.
Contraintes Broskis rappelées : toi contre 3 bots puis un boss, 6 combattants au plus, lisible en 1 s,
aucune règle expliquée par du texte, Three.js mobile.

## 1. Super Smash Bros. Ultimate
- Chiffres : 103 stages, chacun jouable en version Battlefield et Omega, soit plus de 300 variantes (https://gameinformer.com/nintendo-direct/2018/08/08/super-smash-bros-ultimate-features-103-stages).
- Procédé 1, transformation par phases : Pokémon Stadium passe de sa forme de base à Feu, Eau, Roche ou Herbe, puis revient ; l'écran géant du fond **annonce la forme suivante quelques secondes avant** (https://www.ssbwiki.com/Stage_transformation).
- Procédé 2, Stage Morph : deux stages choisis alternent pendant le combat (https://www.smashbros.com/en_US/stage/), environ toutes les minutes `[?]` (https://nintendowire.com/news/2018/08/08/super-smash-bros-ultimate-to-host-103-stages-total-now-allows-mid-battle-switching-via-stage-morph/).
- Procédé 3, dangers : ennemis, plateformes mobiles, changements d'environnement ; un interrupteur les coupe (https://www.ssbwiki.com/Stage_hazard).
- Joueurs compétitifs : règle standard « Hazards Off », items off, pour retirer le hasard (https://www.esports.net/news/super-smash-bros/ultimate-tournament-rules/). Les stages à dangers envahissants sont bannis (https://www.ssbwiki.com/Stage_hazard). Un organisateur a hésité car Smashville perd sa plateforme mobile, très aimée, puis a tout coupé par simplicité (https://www.espn.com/espn/print?id=25893421). La forme Roche de Pokémon Stadium est accusée de pousser à attendre qu'elle passe (https://liquipedia.net/smash/Pok%C3%A9mon_Stadium).
- Pour Broskis : une arène à 2 ou 3 formes, avec un **présage visuel** (écran, lumière, bruit) avant chaque bascule. Ce qui est rejeté, c'est le danger surprise ; la transformation annoncée est tolérée.

## 2. Fall Guys et Stumble Guys
- Fall Guys : un « show » de 5 manches tirées au hasard, « on ne sait jamais quelle combinaison on aura » (https://wccftech.com/fall-guys-interview-with-joe-walsh-bloodless-battle-royale-incoming/).
- Chiffres : 25 manches au lancement (2020), 81 en février 2023 (https://www.fallguys.com/news/fall-guys-creative-faster-matchmaking-and-an-update-about-seasons-are-all-incoming) ; 82 classiques réparties en 7 types : Course 30, Survie 10, Points 13, Équipe 12, Logique 3, Invisibeans 2, Finale 12 (https://fallguysultimateknockout.fandom.com/wiki/Levels).
- Une manche d'équipe surgit au milieu d'un show solo, puis on repasse en chacun pour soi (https://wccftech.com/fall-guys-interview-with-joe-walsh-bloodless-battle-royale-incoming/).
- Rotation : « vaulting », des manches retirées puis rendues à chaque mise à jour, car maintenir 81 manches et leurs centaines de variantes laissait passer trop de bugs (fallguys.com, même lien).
- Coût : 25 manches ont demandé environ deux ans (https://www.gamedeveloper.com/design/q-a-designing-for-seasons-in-bumbling-platform-royale-i-fall-guys-i-).
- Joueurs : avec le matchmaking par niveau, plaintes de « toujours les mêmes manches, prévisible et ennuyeux » (https://www.theloadout.com/fall-guys/sbmm).
- Stumble Guys : 4 types de niveaux (course, élimination solo, élimination d'équipe, collecte) (https://stumbleguys.helpshift.com/hc/en/4-stumble-guys/faq/103-what-are-the-available-maps/). En classé, 4 à 5 cartes par rang, qui changent à chaque saison, avec des versions « Legendary » plus dures des mêmes cartes pour les hauts rangs (https://www.stumbleguys.com/news/ranked-season-14).
- Pour Broskis : la **variante dure d'une même arène** (Legendary) multiplie le contenu à bas coût ; le tirage au sort d'une suite de combats crée le « show ».

## 3. Brawl Stars
- Chiffres : 12 modes en rotation selon un wiki ancien `[?]`, 7 créneaux de 24 h (https://houseofbrawlers.com/wiki/brawl-stars/en/events/overview/) ; aujourd'hui 11 créneaux simultanés, la plupart renouvelés toutes les 24 h, certains 48 h (https://brawlmetrics.gg/events).
- Les créneaux tournent **décalés de 6 h**, pour découvrir jusqu'à 4 nouveaux événements par jour ; 60 cartes actives à l'époque (https://www.gamedeveloper.com/design/designing-for-freshness-revisiting-brawl-stars-event-system).
- Supercell a raccourci la rotation de 14 à 7 jours, 7 cartes par mode, et ramené des cartes classiques à la demande des joueurs (https://supercell.com/en/games/brawlstars/blog/release-notes/welcome-to-starr-park/).
- Modificateurs : un modificateur fixe attaché à certaines cartes (https://brawlstars.fandom.com/wiki/Modifiers), 16 au total (https://mobilematters.gg/guides/brawl-stars/brawl-stars-event-modifiers-explained). Exemples : pluie de météores qui vise les groupes, cercle rouge 3 s avant l'impact, de plus en plus fréquente ; champignons de soin ; boisson énergisante (https://brawlstars.fandom.com/wiki/Modifiers ; https://support.supercell.com/brawl-stars/en/articles/event-modifiers-8.html).
- Éditeur de cartes dès 1 000 trophées ; une carte publiée passe par un vote (10 votes, 50 % d'approbation) puis peut entrer dans des créneaux « candidat » et « gagnant du jour » (https://brawlstars.fandom.com/wiki/Map_Maker ; https://game.technophere.com/brawlstars/map-maker/).
- Joueurs : lassitude visible quand la rotation stagne, « j'en ai marre de ces cartes », certains disent jouer moins (https://www.zleague.gg/theportal/brawl-stars-players-fed-up-with-current-maps-a-call-for-rotation/).
- Pour Broskis : **carte + modificateur unique couplés**, danger télégraphié par un cercle au sol ; le météore qui vise les groupés est directement transposable à « 3 bots qui se blessent entre eux ».

## 4. Gang Beasts et Party Animals
- Gang Beasts : 21 stages (https://gangbeasts.wiki.gg/), presque tous mobiles ou cassables : camions sur l'autoroute avec panneaux à esquiver, nacelles dont on casse les câbles, broyeurs, incinérateur à tapis roulant, roue de fête foraine (https://giantbomb.com/wiki/Games/Gang_Beasts ; https://www.ludo.guide/guide/gang-beasts/mastering-specific-stage-hazards). Il y a même un stage « Ring ».
- Party Animals : 20 cartes au lancement, 9 en « Last Stand », chacune avec **une catastrophe qui monte** : brouillard vert qui envahit l'arène (Ichiban), sous-marin qui coule (Typhoon), avion qui gèle (Broken Arrow), feux de camp qui s'éteignent un à un (Winter Is Coming), pont dont les cordes cèdent, banquise qui se fend (https://www.gamespress.com/Party-Animals-the-1-Most-Wishlisted-Upcoming-Game-Launches-on-Steam-an).
- Partie rapide : vote entre 3 cartes de modes différents, qui changent après chaque partie (https://nintendosmash.com/party-animals-all-maps-and-how-to-win-them-guide/).
- Pour Broskis : **une arène = une catastrophe qui s'aggrave avec le temps** ; elle raccourcit le combat (objectif victoire en moins de 60 s), se lit sans texte et fait une image de pub de 3 s.

## 5. Jeux de catch
- WWE 2K24 : 16 types en 1 contre 1 (Ladder, Table, Hell in a Cell, Steel Cage, TLC, Iron Man, Last Man Standing, Casket, Ambulance…), déclinés de 2 à 8 lutteurs, plus Elimination Chamber, Royal Rumble, WarGames (https://www.thesmackdownhotel.com/wwe2k24/match-types/).
- Procédé : **même ring, autre condition de victoire** : décrocher l'objet en haut de l'échelle, passer l'adversaire à travers une table, casser les parois de la cellule et monter sur le toit (https://www.ludo.guide/guide/wwe-2k24/getting-started/basic-controls-mechanics/match-types-rules).
- Entrées échelonnées : Elimination Chamber, 2 lutteurs puis une capsule s'ouvre à intervalle fixe (https://www.wwe.com/shows/eliminationchamber/2026/mens-elimination-chamber) ; Royal Rumble, un entrant environ toutes les 90 s (https://www.cagesideseats.com/wwe/415294/wwe-royal-rumble-2026-mens-waiting-intervals-list-time-period-90-seconds-buzzer-clock-jey-uso).
- Fire Pro Wrestling World : ring en cage (on gagne en s'échappant), cordes en barbelés électrifiés qui explosent, mines autour du ring ou à heure fixe, ring à 12 côtés sans cordes (https://www.gematsu.com/2017/05/fire-pro-wrestling-world-steam-early-access-content-detailed-2 ; https://spike-chunsoft.com/FPWW/img/PS4_FPW_en.pdf). Le sang de ces matchs est exclu pour Broskis (13+).
- Wrestling Revolution 3D (mobile, MDickie) : 26 préréglages (Furniture Smash, Sumo Contest, Escape To Victory, Countdown Battle Royal…), format « Intervals », rings de formes différentes, deux rings côte à côte (https://www.thesmackdownhotel.com/games/wrestling-revolution-3d) ; toucher le type de match en **tire un au hasard** (https://www.mdickie.com/guides/wr3d_setup.htm).
- WWE Mayhem (mobile) : modes Story, Versus, Rivals, Tag Team, événements calés sur les émissions réelles (https://www.wwemayhemgame.com/copy-of-release-note3) ; types de matchs spéciaux `[?]`, non trouvés.
- Pour Broskis : le catch offre le **catalogue le plus riche de règles lisibles en une image** (cage, échelle, table). Ring de sortie (« Sumo »), objet perché à décrocher, entrée des bots en vagues.

## 6. Brawlhalla, Rumbleverse, Super Bomberman R, Ultimate Chicken Horse
- Brawlhalla : 20 modes standards (Brawlball, Kung Foot, Bombsketball, Dodgebomb…) et des modes exclusifs (https://brawlhalla.wiki.gg/wiki/Modes) ; « Brawl of the Week » change de mode chaque mercredi, souvent un mode normal avec un twist : dégâts à 200 ou 300 %, cartes d'événement (https://brawlhalla.wiki.gg/wiki/Brawl_Of_The_Week) ; files temporaires qui tirent un mode au hasard à chaque partie (https://cms.brawlhalla.com/news/dynamic-queues-patch-9-12/). Chaque joueur peut bannir une carte (https://brawlhalla.wiki.gg/wiki/Modes).
- Rumbleverse : une seule ville, la variété vient de la zone qui rétrécit de plus en plus vite et de 10 s hors zone avant disqualification (https://rumbleverse.fandom.com/wiki/Gameplay) ; une île ajoutée en saison 2 avec dangers géologiques (https://bleedingcool.com/games/rumbleverse-reveals-more-details-on-upcoming-second-season/). Jeu fermé fin 2022 `[?]`.
- Super Bomberman R : 18 stages de combat, chacun avec un seul gimmick : trous, aimants, glace, tapis roulants, interrupteurs (https://www.konami.com/games/bomberman/r/us/en/about/ ; https://bomberpedia.miraheze.org/wiki/List_of_Battle_Stages_in_Super_Bomberman_R). « Revenge Carts » : un éliminé roule sur le bord et lance des bombes ; s'il élimine quelqu'un, il revient (https://bomberman.fandom.com/wiki/Bad_Bomber).
- Ultimate Chicken Horse : 18 niveaux ; chaque manche, une « Party Box » propose des pièges au hasard, chacun en prend un, et les pièges restent d'une manche à l'autre (https://www.cleverendeavourgames.com/ultimate-chicken-horse ; https://tehgm.net/blog/imo/ultimate-chicken-horse/) ; la course pour choisir avant les autres crée l'imprévu (même source).
- Pour Broskis : **le bot éliminé qui reste au bord** et gêne tout le monde ; **l'arène qui garde les traces** du combat précédent ; un twist par semaine sur un mode connu.

## 7. Roguelites d'arène mobiles
- Archero : chapitre de 50 salles, boss toutes les 10, salle à Ange (soin ou bonus) toutes les 5, coffre juste avant le boss (https://archero.fandom.com/wiki/Verdant_Prairie) ; Diable qui propose un bonus contre des PV max si le boss est battu sans dégât (https://empyreanrule.com/archero/chapter-1/). Salle suivante tirée parmi des combinaisons quasi illimitées ; une tête de mort sur la porte annonce le boss (même source).
- Survivor.io : les « Trials » rejouent un chapitre fini avec des modificateurs empilés : Fury (monstres plus rapides) au palier 1, puis Doomsday et Evolve (https://theclashify.com/survivor-io-wiki/).
- Pour Broskis : **rythme fixe de salles spéciales** dans un chapitre (4 bandes puis boss) ; **le même chapitre rejoué avec un modificateur** à la place d'une nouvelle arène.

## Les 8 procédés les plus efficaces (classés pour Broskis)
1. **Catastrophe qui monte** (Party Animals, zone de Rumbleverse) : raccourcit le combat, se lit seule, se filme, une par arène.
2. **Transformation par phases annoncée** (Pokémon Stadium) : 2 ou 3 formes, présage visuel avant bascule.
3. **Même arène, autre règle de victoire** (catch : échelle, table, cage, sortie de ring) : multiplie les combats sans nouveau décor ; la règle doit se voir (l'objet perché, la corde qui manque).
4. **Modificateur unique couplé à l'arène** (Brawl Stars) : un seul à la fois, télégraphié au sol ; le météore qui punit les groupés colle aux 3 bots.
5. **Entrées échelonnées** (Royal Rumble, Elimination Chamber, Intervals de MDickie) : la bande arrive en vagues, le boss sort de sa capsule ; rythme sans texte.
6. **Rythme fixe de salles spéciales** (Archero) : chaque 5e combat est différent et on sait pourquoi.
7. **Variante dure de la même arène + rejeu à modificateurs** (Legendary de Stumble Guys, Trials de Survivor.io) : le contenu le moins cher à produire pour deux personnes.
8. **Tirage visible** (show de Fall Guys, vote à 3 de Party Animals, roue de MDickie, Party Box) : le hasard devient un moment de jeu, et le joueur choisit parfois.
Hors classement : éditeur de cartes (Brawl Stars, UCH) et rotation calendaire (24 h, hebdo) servent le
jeu en service, pas le test Voodoo à 2 chapitres.

## Les 3 erreurs connues
1. **Hasard non annoncé** : les compétitifs coupent dangers et items, des stages entiers sont bannis (https://www.ssbwiki.com/Stage_hazard). Correctif connu : annoncer (écran géant de Pokémon Stadium, cercle rouge 3 s des météores).
2. **Variété qui avantage la chance ou un style** : cartes jugées « à la chance », absence de cartes pour tanks (https://www.zleague.gg/theportal/brawl-stars-players-fed-up-with-current-maps-a-call-for-rotation/ ; https://www.zleague.gg/theportal/the-4-horsemen-of-horrible-maps-in-brawl-stars-a-community-perspective/) ; forme qui fige le jeu (Roche de Pokémon Stadium, lien Liquipedia plus haut).
3. **Trop de contenu à maintenir** : Fall Guys a dû retirer des manches car 81 manches multipliaient les bugs (lien fallguys.com plus haut). À deux, mieux vaut peu d'arènes à variantes que beaucoup d'arènes.

## Le seuil de lassitude
- **Aucune source trouvée ne donne un nombre de combats identiques avant décrochage.** `[?]`
- Indices mesurés : une nouveauté **modérée** motive le plus, trop ou trop peu la fait baisser (expérience sur 5 065 joueurs, https://dl.acm.org/doi/10.1145/3025453.3025638) ; la répétition d'une même activité ludique use le plaisir, compensé par la variété des mécanismes, une pause et le « presque gagné » (https://doi.org/10.1177/10946705231190873).
- Rythmes choisis par les studios (données de conception, pas des mesures de lassitude) : Archero change de nature toutes les 5 salles ; Brawl Stars propose du neuf toutes les 6 h ; Fall Guys enchaîne 5 manches différentes par partie (liens plus haut). Fall Guys note qu'un nouveau joueur qui perd au 1er tour à répétition ne revient jamais (https://www.theloadout.com/fall-guys/sbmm).
- Hypothèse à tester au test Voodoo `[?]` : jamais plus de 2 combats d'affilée sur la même combinaison arène, règle et modificateur ; à mesurer par l'abandon combat par combat.
