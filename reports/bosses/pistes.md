# Fiche #16 · Les 2 boss de la v1 : pistes, règles communes, recommandation

Décision débloquée : qui sont les 2 boss (un par chapitre), avec quelles attaques et quelles phases. Entrées lues : lore A (`reports/bible/02-lore-A.md`), R9 à R12, fiches #2, #3, #10, #13, #14, #32. Rien ici n'est tranché : Adem choisit. Les premières planches en dessins 2D ont été rejetées par Adem (« atroces ») et supprimées : un boss se montre en **modèle 3D** (Blender, rig KayKit du jeu, vérifié dans le vrai moteur sur téléphone). Modèles : `assets-src/bosses/`, scripts `tools/bosses/`, planche `planche-gary-3d.png`. Rien de visuel n'est retenu.

## Ce qui est déjà acquis
- Un boss est une entité dédiée (attaques, phases), seul en face de toi, après 4 combats de bande. Son arme est gagnée. Une affiche l'annonce. Ton : Nigel hurle devant 14 personnes, taquin et sûr pour 13+ (ni physique, ni alcool, ni tabac).
- Chapitre 1 = soirée officielle avec ring (gymnase). Chapitre 2 = combat clandestin sans ring, arène non choisie (#13).
- K.O. par les coups, plus par la chute (#32, règle exacte en cours). Hypothèse de travail de cette note : le boss a une **barre de vie** avec des seuils de phase. À revérifier quand #32 est tranchée.

## Règles communes proposées (valent pour tout boss)
1. **Alerte posée au sol d'abord** : disque, ligne ou ombre. Sur un écran de 832×384 le boss fait 60 à 110 px, mais une zone au sol se lit toujours (planche combat).
2. **Une seule alerte à la fois**, 0,9 à 1,2 s pour un boss (0,4 s pour un bot, #14). Forme + couleur, jamais la couleur seule.
3. **Une clé par serrure** (Punch-Out) : chaque attaque a une réponse (parer, sauter, contourner) et finit sur une **fenêtre de 1,5 à 2 s** où le boss est étourdi et prend le double.
4. **Deux phases** (Adem, 2026-10-27) : à 50 % le boss se transforme ou change de règle (fausse victoire), Nigel commente. Le boss n'est jamais projeté hors de l'arène : un coup le fait broncher, pas voler.
5. **Durée visée** 90 à 150 s par tentative. Après une défaite, retour en moins de 2 s **au début de la phase atteinte** (Adem, 2026-10-27).
6. **L'arme du boss tombe à son K.O.**, comme celle des bots, et reste débloquée pour de bon (la route montre l'arme suivante grisée, #17).
7. **L'entrée en 4 temps (6 s)** : affiche scotchée (« ??? », nom du joueur mal écrit : BROSKY au chapitre 1) · déchirure et silhouette noire dans les lumières qui s'éteignent · carte de nom · combat (planche affiches).

## Chapitre 1 · 5 pistes (gymnase de Millbrook)
| | Qui | Ce qui le distingue | Risque |
|---|---|---|---|
| A | **Big Bill Tornado** (lore) | Airplane Spin : il aspire les objets lâchés puis les relâche. Hubcap Halo (enjoliveur boomerang) | Le plus attendu ; la physique des objets aspirés coûte cher |
| B | **Mr. Maximilian** | Deux gamins dans un trench-coat, « un seul homme de sept pieds ». Le haut lance, le bas fonce ; le manteau tombe à 50 % : deux petits boss. Arme : le trench-coat (aveugle un bot 2 s) | Ressemble au duo Shooter + Charger des bandes |
| C | **Gary the Muskrat** | La mascotte. Dedans, Gary, le gars des lumières de la 1re réplique de Nigel, qui réclame ses salaires. T-shirt cannon (on pare, les tee-shirts repartent), plongeon (ombre au sol). À 50 % la tête saute ; à 25 % lumières coupées, un projecteur te suit. Arme : T-Shirt Cannon | La mascotte se lit « ours » : oreilles et queue à soigner |
| D | **Coach Pruitt** | Balle au prisonnier : salves de ballons parables ; sifflet « FREEZE » | Punir le pouce qui bouge est frustrant au toucher |
| E | **Fire Marshal Dale** | « Capacity 112, you have 14 » : jet de lance qui repousse, mousse glissante, sprinklers | Le « fonctionnaire en uniforme » joue le même ressort que le Deputy du chapitre 2 |

## Chapitre 2 · 6 pistes (clandestin, sans ring)
| | Qui | Ce qui le distingue | Dépend de l'arène ? |
|---|---|---|---|
| A | **Captain Keelhaul** (lore) | Coup de la nappe : tout ce qui est debout glisse | Oui : pensé pour une salle des fêtes officielle à tables |
| B | **Derby Dave** | Station-wagon enfilée en bouée. Charge longue annoncée par phares + klaxon ; on le bat en le faisant percuter. Arme : The Horn | Non |
| C | **Dot Diesel** | Grutière à masque de soudeuse. L'aimant attire les armes en métal, la tienne comprise | Oui (casse auto) ; vole l'arme en main : frustrant ? |
| D | **Deputy Dale Purdy** | La descente de police sur le combat clandestin : contraventions parables (« RETURN TO SENDER »), menottes qui t'attachent (un saut les casse), radar. Gyrophare rouge/bleu = type d'alerte. Arme : Radar Gun | Non |
| E | **Reel Reggie** | Projectionniste du ciné-parc : son ombre géante frappe l'écran et le sol, l'ombre est l'alerte ; à 50 % le vrai Reggie descend | Oui (ciné-parc) ; ombre projetée à mesurer en perf |
| F | **Walleye Walt** | Pêche sur glace : hameçon qui t'attire (un saut coupe la ligne), perceuse qui troue la glace | Oui (lac gelé) |

## Recommandation
- **Chapitre 1 : C · Gary the Muskrat.** Il solde la première réplique de Nigel, la silhouette (une énorme tête ronde) est la plus lisible des cinq, et ses deux attaques apprennent les deux gestes du jeu : parer (le canon) et se déplacer (l'ombre). La tête qui saute est la fausse victoire.
- **Chapitre 2 : D · Deputy Dale Purdy.** Il marche dans toute arène clandestine, donc ne bloque pas #13, et la descente de police est la suite logique du « sans ring ». Nouveaux verbes : sauter pour casser les menottes, ralentir au radar.
- Option écartée la plus forte : **Reel Reggie**. La meilleure image de pub (l'ombre qui devient le danger), mais il impose l'arène du ciné-parc et un coût de rendu à mesurer.

## Dépendances ouvertes
#32 (règle de K.O. : barre de vie ou autre), #13 (arène du chapitre 2), #15 (catégories d'armes : T-Shirt Cannon = tir en éventail, Radar Gun = effet de statut), #22 (entité boss dans le moteur), #20 (répliques de Nigel à enregistrer par boss).

## Décisions d'Adem du 2026-10-27
2 phases par boss · reprise au début de la phase atteinte · l'arme du boss tombe à son K.O. et se débloque pour de bon · plus de générateur d'images payant : tout se modélise (Blender) · les boss respectent le lore et doivent être animables à 100 % (donc construits sur le squelette KayKit Rig_Medium du jeu).
Finalistes modélisés en 3D (choix du boss de chaque chapitre encore à faire) : chapitre 1 = Big Bill Tornado (lore) et Gary the Muskrat ; chapitre 2 = Captain Keelhaul (lore) et Rink Rat Rhonda (lore, chapitre 5 remonté : la piscine vidée est un bol de skate).
