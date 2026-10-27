# Plan de niveau : le gymnase de Millbrook, refait de zéro (chapitre 1, #13)

Source : critique du game designer `game-designer-arenes` sur l'ancien gymnase (36/100), 2026-10-27, résumée, plus `R-A` à `R-E`. Adem a rejeté l'ancien gymnase et les trois styles A/B/C : tout est à refaire, avec le niveau de détail de la piscine (`reports/arenes-v1/piscine/`, rendus validés « pas mal du tout »).
Rien de visuel n'est retenu : ce plan donne des cotes, pas un look. Repère : X vers l'est, Z vers le sud (nord = z négatif), y = 0 sur le parquet. Blender est en Z haut : (x, y, z) Blender = (x, -z_jeu, y_jeu).

## Prémisse
Millbrook High : la soirée « officielle » de catch de Nigel dans le gymnase du lycée, un mardi. Le ring de 16 m trône au milieu, la scène sert d'entrée aux adversaires, les gradins sont remplis de fans en carton et de 14 vrais fans. Ton taquin, 13+ (ni alcool ni tabac).

## Salle et cadrage (règle bloquante)
- Salle d'au moins 36 × 30 m (murs en panneaux de moins de 7 m qui peuvent s'estomper). Il faut au moins 10 m entre le bord du ring et le mur à l'est et à l'ouest, 7 m au nord et au sud : la caméra (6,5 m derrière le joueur, 3,6 m plus haut, 2 m sur le côté) ne doit jamais sortir ni traverser un mur.
- Aucun mur opaque de plus de 1,3 m à moins de 7,5 m d'une zone jouable, sauf panneaux de moins de 7 m qui s'estompent.
- Murs, plafond et poutres hors de la ligne caméra → combattants. Rien d'opaque au-dessus de 1,2 m entre la caméra et le disque de combat.

## Sol de jeu
- Ring 16 × 16 m, tablier à +1,13 m, centre (0, 0). Marches d'acier aux 4 coins (2 marches de 0,56 m, 1 m de large) pour y monter sans double saut. Cordes élastiques (renvoi à 0,8 fois la vitesse au-delà de 5 m/s). Poteaux : cylindres de rayon 0,18, collision.
- Parquet autour du ring (zone de jeu : tout le parquet).
- Gradins au nord (5 rangs de 0,45 m, dès z = −10,6 jusqu'à −15), praticables : marches pleines avec collision ; un poste en hauteur.
- Couloir nord de 2,6 m entre le ring et les gradins : chemin du Charger.
- Scène au sud à +1,2 m (z +13 à +15), rideau = entrée des adversaires ; table des juges et cloche en z +9,4 ; chaises pliantes (18 : 6 à ramasser, les autres « fracas »).
- Les fans en carton et les cordes de décor n'ont pas de collision et ne bloquent pas les tirs.

## Apparitions (bande)
Joueur (0, 1,13, −4) face au sud sur le ring. Les bots entrent par le rideau de la scène en 2 s, sans attaquer : Charger (−5, 0, 10,5), Heavy (5, 0, 10,5), Shooter sur la scène (0, 1,2, 13,5). Au moins 12 m entre le joueur et chaque bot au départ ; aucun dégât subi dans les 3 premières secondes ; premier coup en moins de 6 s.

## Éléments vivants (4 + 3 idées, signal 1 s avant, cassé = reste cassé jusqu'à la fin du combat)
- Gradins télescopiques : toutes les 22 s, avancent de 2,4 m en 0,8 s vers le couloir nord, poussée de 6 m/s et +8 %, restent 5 s. Signal : sirène, gyrophare jaune, bande jaune au sol. Cassable par un tir chargé sur le boîtier (−17, 1,5, −11) : bloqués sortis.
- Projecteur de poursuite de Nigel : change de place toutes les 8 s, cercle de 2,5 m de rayon (jauge BRO ×2, Nigel crie ton nom). Signal : faisceau qui balaie vers la prochaine place. Peut tomber (ombre 1 s, 20 %).
- Coins du ring : rester 0,3 s debout sur le haut du poteau, recharge 6 s par coin, saut plongeant de 6 à 8 m, onde de choc de 2,5 m ; le coin s'allume quand il est prêt ; tordu après 3 usages.
- Table des juges, chaises, caisses (« fracas ») : un combattant projeté à plus de 7 m/s dedans, +8 %, rebond ; en morceaux jusqu'à la fin.
- Idées à valider : rideau de séparation motorisé (toutes les 30 s, arrête les tirs 6 s) ; cordes à grimper du plafond ; sono de Nigel en larsen (pousse de 3 m dans un cône de 60°).

## Lisibilité (téléphone 832×384)
- L'étoile du ring n'a PAS la teinte du sweat du héros (#E0452B) ni celle de la ligne de visée du Shooter : étoile bleu marine (teinte exacte à choisir). Rouge et orange réservés aux dangers et aux combattants.
- Fans en carton désaturés d'au moins 40 % ; décor plus calme et moins saturé que les combattants ; sol de combat à 3 valeurs au plus ; contraste 3:1 entre la ligne du Shooter et le tapis.
- Prévoir de la couleur dans le décor sans que ce soit des aplats : parquet verni avec lignes de terrain, briques peintes, gradins en bois, bannières, panneaux, matelas muraux.

## Props (voir R-D pour les 23 props de Millbrook)
Chaque prop tagué `static_/phys_/break_/move_` avec `mass` et `collider`. Aucune pièce hors de |x| < 18 et |z| < 15 (centre) avec demi-taille ≤ 1,5 m ; panneaux de basket relevés contre le mur (x = ±16,3, environ 1,8 × 1,1 m).

## Budget
Au plus 80 000 triangles, 60 appels de dessin, 3 matériaux et 3 textures de décor, ≤ 16 surfaces (voir `R-C-texturage-stylise.md`). Aucun effet réservé à Blender.
