# R-D · Décor et composition des 2 arènes (gymnase de Millbrook, salle des fêtes de Port Gullet)

Décision débloquée : la liste de props et les règles de composition qui servent à modéliser les 2 arènes. Contexte lu : `CLAUDE.md`, `reports/bible/02-lore-A.md`, `reports/bible/README.md`, et `tools/maps-blender/gym.py` pour ne pas redoubler ce qui existe déjà (ring 16 m, gradins, fans en carton, paniers, chariots, cônes, tapis, poubelles, tables juges et snacks).
Légende : **[S]** = sourcé (URL). **[I]** = invention pour BROSKIS. Le fond de chaque principe est reformulé, aucune citation longue.

## 1. Ce que disent les sources sur la mise en scène de lieu [S]
1. **Trois indices, une question.** Une scène se lit quand au moins trois détails indépendants mènent à la même conclusion, avec une seule petite question laissée ouverte. Moins de trois indices : le joueur n'interprète pas. Un détail précis et un peu bizarre distingue un lieu d'un décor générique. https://gamedesign.gg/articles/environmental-storytelling-in-level-design/
2. **Les trois pannes du décor** : « prop soup » (tout est dense, rien ne domine), sur-signalisation (une pancarte qui explique ce que la pièce dit déjà), clutter incohérent (aucune prémisse commune). Le remède est soustractif : une phrase de prémisse par lieu, on garde les 3 ou 4 props qui la disent. Même source.
3. **Cadrage historique du métier** : l'environnement raconte quand les props sont arrangés pour être lus comme un tout, sans exposé. GDC 2010, « What Happened Here ? » https://www.gdcvault.com/play/1012647/What-Happened-Here-Environmental.
4. **Premier plan / centre d'intérêt / fond.** Le dominant (point focal) doit être plus clair, mieux détaillé et mieux placé que le reste ; le fond reste calme, peu saturé, peu détaillé pour faire ressortir sa silhouette ; un « contrepoint » secondaire est permis. Deux dominants au plus. https://www.gamedeveloper.com/design/composition-in-level-design
5. **Densité de détail par contraste** : les zones riches attirent l'œil parce que les autres sont sobres ; affiches, textes et figures sont des aimants. Le poids visuel (taille, saturation, contraste, détail) s'équilibre de part et d'autre d'un axe. Même source.
6. **Mais un niveau n'est pas un tableau.** La caméra bouge, donc les « lignes de fuite » promises par la peinture ne garantissent rien ; ce qui tient, ce sont des repères contrastés qui s'ancrent de toutes les positions. https://book.leveldesignbook.com/process/blockout/massing/composition
7. **Repères** : un par grande zone, jamais deux identiques vus de partout, pas trop d'un coup ; petits repères pour les espaces étroits. https://level-design.org/?page_id=2261
8. **Lisibilité des combattants d'abord.** Équipe de Team Fortress 2 : couleur pour le camp, silhouette très distincte pour la classe, détail fin pour la mémoire ; les détails vont en haut du corps. https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay
9. **Fond moins saturé que le jeu**, parfois plus clair près de l'action pour créer du contraste, personnages mélangés vers une couleur dans le lointain. http://joostdevblog.blogspot.com/2015/05/making-gameplay-stand-out-against-rich.html
10. **Palette limitée, zones de jeu dégagées, décors posés dans les zones où le joueur ne va pas**, priorité à la lisibilité des unités dans la lumière. Blizzard, guide de cartes StarCraft II : https://news.blizzard.com/en-gb/article/20097658/mapmaking-best-practices-in-art-and-performance
11. **Un niveau lisible s'efface devant les joueurs** (GDC 2015, Garozzo et Snelling) : https://media.gdcvault.com/gdc2015/presentations/GarozzoSal_SnellingShawn_CommunityLevelDesign.pdf
12. **Untitled Goose Game** : chaque lieu naît d'une recherche de vrais endroits sur Street View, puis des interactions qu'il doit permettre (https://www.gamedeveloper.com/game-platforms/road-to-the-igf-house-house-s-i-untitled-goose-game-i-). Les props sont conçus comme des accessoires de blague que le joueur monte lui-même (https://www.polygon.com/interviews/2019/9/27/20887298/untitled-goose-game-success-house-interview-comedy-nintendo-switch-pc-mac/ ; https://polarisgamedesign.com/2025/mechanical-comedy-in-games).
13. **Fall Guys** : esprit d'émission de jeux télé absurde (https://www.creativereview.co.uk/behind-the-scenes-fall-guys-game). **Party Animals** : une carte a pu prendre un an et être refaite trois fois, avec des obstacles posés pour supprimer les raccourcis (https://weiwei.place/2020-11-09/party-animals). **Gang Beasts** : lieux industriels non faits pour se battre (incinérateur, broyeur, échafaudage), danger = le décor lui-même (https://gangbeasts.game/).
14. **Overcooked** : l'équipe a étendu la part « puzzle d'environnement » du niveau plus que prévu (https://mcvuk.com/development-news/the-develop-post-mortem-overcooked/) et conçoit chaque cuisine à rebours depuis l'effet voulu (https://caneandrinse.com/ghost-town-games).
15. **Non trouvé / non sourcé** : Mario Kart (arènes de bataille), Kirby, Octodad, Wii Sports Resort, Jackbox n'ont rien donné d'utilisable en recherche. Je n'en tire aucune règle.

## 2. Lieux réels [S]
- **Gymnase de lycée** : poutres apparentes, logo de l'équipe au centre du parquet, bannières de championnats le long des murs (https://www.pinkpalacemedia.com/episcopal-hs-gym). Panneaux de protection murale aux murs d'un gymnase ou d'une salle de lutte (https://www.borgmanathletics.com/wallpads).
- **Catch indépendant** : des équipes montent le ring dans un garage de brasserie, public debout plafonné à 130 (https://www.telegram.com/story/lifestyle/food/2024/04/26/redemption-rock-brewery-set-to-host-professional-wrestling-event/73423335007). Lieux de tournée : VFW, lycée, club polonais, parfois un ancien opéra communal avec rideaux peints à la main (https://www.1011now.com/content/news/Past-Future-Celebrated-at-Clarkson-Opera-House-504698771.html). Public collé au ring dans une salle volontairement petite (https://reaperwrestling.com/about).
- **Salle des fêtes type VFW** : environ 20 tables de 1,8 m, 100 chaises pliantes, cuisine avec passe-plat, 4 000 pieds carrés, location à l'heure (https://vfw5311.org/di/vfw/v2/default.asp?pid=66163). Tables rondes de 60 pouces pour 8 (https://www.roseland-caldwellvfwpost2619.org/hallrental).
- **Catch hardcore et de jardin** : échelles, tables, chaises, poubelles, tubes lumineux ; la chaise sort de sous le ring ou de la table du chronométreur (https://alchetron.com/Hardcore-wrestling ; https://abcnews.com/GMA/story?id=126731&page=1). Je ne retiens que la silhouette de ces objets, aucun objet dangereux (tubes, verre, barbelés).
- Lieux clandestins réels de catch (cave, entrepôt, backyard) : peu de dressing documenté ; la recherche n'a trouvé que des anecdotes. Je m'appuie donc sur la salle des fêtes fermée de Port Gullet.

## 3. Prémisses et zones [I]
- **Prémisse Millbrook** (une phrase) : « Le gymnase est loué moitié prix pendant que le parquet est refait, la comédie musicale de l'école passe demain, et un concierge nommé Gary garde les lumières. »
- **Prémisse Port Gullet** : « Un mariage a lieu mercredi, le capitaine Keelhaul prête la salle un mardi soir sans l'avouer au traiteur, et Nigel a collé ses affiches par-dessus celles des mariés. »
- **Tension à trancher** : le lore A pose le ring sur des tables ; la décision du 2026-10-26 dit « sans ring » au chapitre 2. Je propose l'arène de 16 m = piste de danse en damier bordée de tables retournées et de nappes (plus de cordes). À valider par maquette.
- **3 bandes autour du centre** (la caméra de combat est derrière un combattant à environ 6,5 m, 3,6 m de haut, d'après `gym.py`) : **Z0** sol de combat, rayon 8 m ; **Z1** couronne de 8 à 11 m, props mobiles ou cassables, pièges ; **Z2** au-delà de 11 m, décor statique riche, c'est là que vivent les histoires.
- **Un repère par mur, jamais deux pareils** : Millbrook = ring (dominant), cabine de Nigel rouge (coin rouge), tableau des scores (nord), gradins repliés (sud), scène à rideau peint (est), paniers (ouest). Port Gullet = proue de galion (dominant), boule à facettes (contrepoint), tableau de bingo (nord), passe-plat/cuisine (sud).
- **Histoires, 3 indices chacune + 1 question** (voir ID de la table) : Millbrook a quatre histoires : la rénovation (G2, G6, G14, question : où est le parquet ?), la tournée fauchée (G1, G3, G21, question : pourquoi la caisse du 7 ?), Gary et ses lumières (G13, G14, G15, G4, question : où est Gary ?), la comédie musicale (G18, G11, G16, question : qui joue Oliver ?). Port Gullet en a trois : le mariage envahi (B7, B6, B3), le capitaine fidèle à son costume (B18, B1, B11), le port (B12, B13, B8).

## 4. Props pour BROSKIS [I]
Tailles en mètres (L×l×h ou diamètre). Statut : **S** statique, **M** mobile (poussable ou scripté), **C** cassable (reste cassé jusqu'à la fin du combat). `existe` = déjà dans `gym.py`, à enrichir. Valeur comique 1 à 3 = mon jugement de lecture rapide, pas une mesure.

### Chapitre 1 · Millbrook High (ring de 16 m au centre)
| ID | Prop | Taille | Où | Stat. | Valeur comique |
|---|---|---|---|---|---|
| G1 | Bâche de tablier « CRANKSHAFT FAMILY WRESTLING · SINCE 1987 », le 8 repeint d'un 3 | 4×0,9 (4 faces) | tablier du ring | S | 2 · l'imprimerie bricole même sa propre date |
| G2 | Palettes sous le ring, marquées « MILLBROOK TIRE & LUBE » (volées au boss) | 1,2×0,8×0,15 | sous les brèches du ring | C | 3 · on découvre à qui sont les planches quand elles tombent |
| G3 | Cabine de Nigel en caisses, guirlande d'ampoules, micro à fil, rideau de douche | 3×1,5×2,2 | coin rouge, Z1 | S | 3 · caisse « FRAGILE: HOMEMADE », un seul haut-parleur de voiture |
| G4 | Tableau des scores à ampoules : HOME 0, GUEST 0 coincé, une ampoule grillée | 3×1,2 | mur nord, haut | S | 2 · marque « 7-3 » quand Nigel y pense |
| G5 | Huit bannières : « STATE CHAMPS 1994 », « DISTRICT CHESS 1998 », dernière « PARTICIPANT 2019 » | 1,5×1 chacune | murs longs, haut | S | 3 · la gloire a un an d'arrêt |
| G6 | Logo du rat musqué (Muskrat) en pose héroïque, peint par les élèves, en partie masqué par le ring | Ø 6 | parquet central | S | 2 · on le lit par les brèches |
| G7 | Fans en carton avec marge vinyle ; quelques vrais en dessous (14 vrais en tout) | 0,9×1,6 plat | gradins | S | 3 · `existe`, à compléter : un carton de Nigel père |
| G8 | Gradins télescopiques repliés | 20×3×4 | mur sud | M | 1 · `existe`, piège du lore |
| G9 | Chariot à chaises empilées | 1,2×0,6×1,5 | Z1 sud-est | M | 1 · `existe`, la tour tombe en domino |
| G10 | Distributeur « SODA-O-MATIC », papier « OUT OF ORDER (except grape) » ; canettes | 0,9×0,8×1,8 ; canette 0,12 | coin ouest | C | 2 · crache des canettes qui roulent |
| G11 | Trophée en plastique « BEST BEHAVED 2003 », doré écaillé | 0,6 | table des juges | M | 2 · arme de salle et totem du lieu |
| G12 | Table du pointeur et cloche de vélo (ring de Nigel) | 1,8×0,7 ; cloche 0,1 | bord ring, nord-est | M | 2 · `existe` en partie ; la cloche remplace le gong |
| G13 | Rangée de 6 néons de plafond, un clignote | 1,2 chacun | plafond Z1 | S | 3 · clignote en rythme des phases du boss, sans texte |
| G14 | Échelle du concierge, thermos, radio de poche, seau ; Gary reste hors cadre | 2 ; thermos 0,3 | mur ouest | M | 3 · indice : Gary vient de partir |
| G15 | Panneau jaune « WET FLOOR » posé au mauvais endroit (loin de la zone mouillée) | 0,3×0,6 | périmètre Z1 | M | 2 · lisible = piège annoncé sans bruit |
| G16 | Pancartes faites main : « BROSKY #1 », « GO OTHER GUY », « MOM IS HERE » | 0,5×0,4 | gradins | S | 3 · lien avec le nom mal écrit |
| G17 | Affiche d'occupation « 112 » et un compteur à la main : 14 | 0,5×0,35 | porte d'entrée | S | 3 · reprend la réplique d'ouverture |
| G18 | Rideau de scène peint : décor de comédie musicale « OLIVER! » avec lune en carton | 8×4 | est, scène | S | 2 · demain soir est plus important que ce soir |
| G19 | Panier de basket abaissé à la manivelle, ruban « DO NOT HANG » | 3,05 | ouest et est | M | 2 · `existe`, piège du lore |
| G20 | Cireuse qui dérive, câble branché sur rien | 0,6×0,5×1,2 | Z1 | M | 3 · piège qui n'est plus branché |
| G21 | Étal de merch : cartes à collectionner, prix biffés, caisse à bonbons | 2×0,8 | entrée, sud-ouest | S/M | 2 · l'imprimerie vend ce qu'elle imprime |
| G22 | Affiche de Nigel dessinée à la main : l'agrafeuse tire sur le poster de la semaine dernière | 1×1,5 | mur est, bas | S | 3 · règle du monde (« un objet fait ce que dit l'affiche ») en un coup d'œil |
| G23 | Camionnette de Nigel garée porte ouverte, plaque imprimée à l'imprimerie | 5,5×2×2,2 | vue par la baie, Z2 | S | 3 · on voit le van avant le combat |

### Chapitre 2 · Jolly Roger Banquet Hall, Port Gullet (clandestin, après la fermeture)
| ID | Prop | Taille | Où | Stat. | Valeur comique |
|---|---|---|---|---|---|
| B1 | Proue de galion en papier mâché au visage de capitaine, yeux qui roulent | 4×2,5×3 | bord de l'arène | C | 3 · dominant ; penche et tombe |
| B2 | Nappe géante en papier, sous les combattants | 10×10 | sol | M | 2 · le coup de la nappe du boss |
| B3 | Tables de banquet numérotées « TABLE 8 · DIVORCED COUSINS », nappes papier | 1,8×0,76 ou Ø 1,5 | pourtour Z1 | C | 3 · ça se replie en claquant |
| B4 | Boule à facettes Ø 0,8, taches de lumière rares | Ø 0,8 | plafond | M | 2 · contrepoint ; elle peut tomber |
| B5 | Guirlandes d'ampoules chaudes | 20 | bords Z2 | S | 1 · clé de lumière |
| B6 | Gâteau de mariage en polystyrène à trois étages, « BRIDGET & KEVIN » | 0,6×1,5 | table du fond | C | 3 · prévu pour mercredi |
| B7 | Banderole de mariage recouverte par une affiche de Nigel : « HAPPY … BRIDGET & KEVIN · CAPTAIN TONIGHT » | 6×1 | mur nord | S | 3 · histoire du mariage envahi |
| B8 | Souffleuse à boules de bingo, boules numérotées | 0,9×0,9×1,3 ; boule 0,07 | coin sud-ouest | M | 2 · piège du lore |
| B9 | Tableau de bingo à lettres lumineuses : seules B et O s'allument | 2×1,2 | mur nord | S | 2 · repère |
| B10 | Détecteur de fumée qui couine toutes les 40 s, ruban « DO NOT TOUCH » | 0,15 | plafond | S | 3 · le couinement annonce les sprinklers |
| B11 | Rame en mousse, bouée de sauvetage décorative | 1,5 ; Ø 0,6 | Z1 | M | 2 · armes de salle |
| B12 | Caisses de poisson en polystyrène « FRESH-ISH » | 0,6×0,4×0,3 | Z1 est | C | 2 · glisse après les sprinklers |
| B13 | Filets de pêche et bouées de fête au plafond | 6×3 ; bouée 0,4 | plafond | S | 1 · décor du port |
| B14 | Passe-plat de cuisine, louche accrochée, cloche de service | 1,5×1 | mur sud | S | 2 · repère sud |
| B15 | Tour de 10 chaises pliantes | 0,5×0,5×1,6 | coins | M | 1 · tombe en cascade |
| B16 | Piste de danse en damier | 8×8 | sol | S | 1 · donne l'échelle du sol |
| B17 | Enseigne « BINGO WED 7PM » éteinte sauf le B, bannière « TUESDAY = RUMBLE » en dessous | 1,5×0,6 | mur est | S | 3 · le B reste allumé |
| B18 | Portant à roulettes : costumes de pirate identiques de rechange | 1,8 | Z2 ouest | M | 3 · il porte le même depuis vingt ans |
| B19 | Affiche à la porte : « PRIVATE FUNCTION · NO REFUNDS · TOTALLY LEGAL (ASK GARY) » | 0,6×0,9 | porte latérale | S | 3 · le clandestin sans mot de passe |
| B20 | Estrade DJ/karaoké et enceinte, écran en veille | 3×2×0,3 | fond est | S | 1 · volume de décor |
| B21 | 14 spectateurs en masques de pirate imprimés | 1,7 chacun | bords Z2 | S | 3 · même compte que Millbrook |

## 5. Règles de composition par arène [I] (appuyées par les principes 1 à 11)
- **Millbrook** : le ring domine. Contrepoint : cabine rouge de Nigel. Le tableau des scores fait le repère nord. Le décor en haut des murs (bannières, poutres) est calme ; la comédie des histoires est en Z2.
- **Port Gullet** : la proue domine, la boule à facettes est le contrepoint ; la lumière chaude est la clé, le bruit visuel (taches de la boule, guirlandes) reste en haut.
- **Lumière** : Millbrook = néons blanc-vert et jaune du tableau ; Port Gullet = ampoules chaudes sur fond sombre. Une seule clé par salle, décidée avant la 3D (lore A, section 11).
- **Casse** : chaque `C` laisse au moins un débris au sol, parce qu'une chose cassée reste cassée.

## 6. Règles applicables à BROSKIS
1. **Z0 dégagé** : dans le rayon de 8 m du centre, aucun prop statique de plus de 0,3 m de haut ; tout ce qui dépasse y est `M` ou `C`. Contrôle : liste des objets de `Z0` dans le glb.
2. **Un dominant, un contrepoint au plus par arène**, visibles sur ≥ 80 % des captures prises depuis 8 points de caméra autour du ring. Seuil de départ, à recalibrer sur capture.
3. **Un repère distinct par mur** (4 murs, 4 repères, aucun double). Contrôle : liste de 4 lignes dans la fiche arène.
4. **Chaque histoire = 3 props qui convergent + 1 question ouverte**, nommés par ID dans la fiche ; 4 histoires au plus par arène. Un prop qui ne sert aucune histoire ni aucune mécanique est retiré (règle 5 du projet : supprimer avant d'ajouter).
5. **Densité par distance** : Z0 = 0 détail décoratif ; Z1 ≤ 1 prop pour 10 m² ; Z2 libre mais ≤ 5 foyers de détail visibles par capture de combat 16:9. Contrôle : comptage sur 3 captures.
6. **Saturation moyenne de Z2 inférieure d'au moins 20 % à celle de Z0 et des armes**, palette ≤ 6 teintes plus 1 clé de lumière par salle. Contrôle : mesure sur capture, pas à l'œil.
7. **Le ramassable se lit en silhouette à 64 px** et porte un contour d'encre 1,5× plus épais que le décor statique ; aucun décor statique ne reproduit la silhouette d'une arme-objet.
8. **Texte lisible en jeu : ≤ 6 mots par support, ≤ 8 supports par arène**, aucune légende qui redit l'image, 0 alcool et 0 tabac (le cendrier reste exclu). Contrôle : grep des textes de l'arène.
9. **Comptes qui reviennent** : 14 spectateurs réels par arène (les cartons s'ajoutent, ne comptent pas) ; 1 seul élément clignotant ou animé en continu hors piège (la boule à facettes ou le néon, pas les deux).
10. **Test d'ouverture** : capture sans HUD du premier plan de chaque arène ; Adem doit dire en 2 secondes qui parle, où l'on est et quelle est la blague (lore A, section 11). Si non, on retire des props avant d'en ajouter.
