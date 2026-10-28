# R-K · Comment les jeux d'arène composent le fond derrière la zone de jeu

Décision débloquée : quelle direction et quelles règles de composition donner à l'image 360 du fond (piscine, puis gymnase). Rien de visuel n'est retenu : ce sont des règles et des pistes. Légende : **[S]** = lu à la source (URL en §9) · **[C]** = connaissance du jeu, non sourcée, à confirmer sur capture · **[I]** = règle ou calcul à moi pour BROSKIS.

## 1. Réponse en 8 lignes
1. Aucune source publique ne chiffre « part de ciel » ou « hauteur d'horizon » pour ces jeux. Les chiffres du §3 ne sont pas mesurés ; ceux des règles (§5) sont des règles à nous, calculées ou dérivées de principes écrits.
2. Les principes écrits convergent : le fond est la couche la plus calme (moins contrastée, moins saturée, moins détaillée), le jeu est la couche la plus nette, et il y a un seul point d'intérêt.
3. Le premier essai échoue sur ces points : tout le cadre est rempli de détails au même poids (façades, fenêtres, enseignes), aucun ciel visible, et des façades chaudes (terracotta, moutarde) de la même famille que le héros vermillon.
4. Trouvaille chiffrée : le fond provisoire (haut `#17317C`) donne seulement **2,05:1** de contraste contre le héros `#AF430B`. Derrière le combat, il faut un fond presque noir-bleu (`#0A1538` = 3,08:1) ou clair (≥ 5:1). Le bleu nuit « moyen » est le pire choix (règle 5).
5. Ce que l'écran montre vraiment : le fond n'occupe que le tiers haut de l'image (§2). On compose donc une **bande de 97° de large sur environ un tiers de hauteur**, pas une grande fresque.
6. Recommandation : direction B « la lumière d'abord » (§7), repli A.
7. Non vérifié : tout le détail par jeu (§3, marqué [C]) ; je n'ai téléchargé aucune capture sans ton accord.
8. Aucun appel payant ; une vingtaine de pages lues (§9).

## 2. Ce que le jeu montre vraiment du fond (mesuré sur BROSKIS, pas sur les autres jeux)
- Caméra de la demi-vue : FOV vertical 55° (`src/scene/camera/tokens.ts:7`), plein écran 45° (`:8`). Sur 832×384, le FOV horizontal vaut **96,9°** (calcul `2·atan(832/384·tan 27,5°)`, exécuté). Avec `repetitions: 2`, une copie fait 180° : on voit 54 % d'une copie ; avec 3, 81 %. Une chose unique (lune) n'apparaît donc jamais deux fois dans la même vue tant que répétitions ≤ 3.
- Sur `planche-provisoire-832.png` (vue de jeu), le fond est ce qui dépasse **au-dessus de la clôture** : environ le tiers haut de l'écran (≈ 30 à 40 % de 384 px, estimé à l'œil, non mesuré), soit ≈ 17 à 22° de hauteur. Le ciel visible y est nul : les façades touchent le bord haut.
- Le sol 3D et la clôture cachent tout le bas : le bas de l'image 360 ne sert à rien.
- Conséquence : un fond « ciel à 50 % » ne se verra pas tant que la ligne de toits (token `horizon`) n'est pas réglée pour tomber à environ un quart sous le bord haut de l'écran. Ce réglage se fait à l'œil sur capture, pas sur l'image seule.

## 3. Par jeu : (a) ciel/bâti · (b) horizon · (c) plans · (d) fond contre jeu · (e) mouvement · (f) teinte fond/sol · (g) point d'intérêt
« n/v » = rien trouvé. Aucune ligne n'est une mesure.

**Brawl Stars** (référence mobile principale). Rien d'officiel : pas de talk Supercell [S, négatif] ; R-B du dépôt rapporte l'avis de fabricants de maps (trop décorer rend la map plus dure à jouer).
(a) ciel ≈ 0 % [C] : caméra haute en trois-quarts · (b) pas d'horizon [C] · (c) 2 plans : la map, puis un cadre décoratif autour [C] · (d) cadre moins clair et moins détaillé que la map, sol clair, brawlers saturés [C] · (e) n/v · (f) écart surtout en valeur, pas en teinte [C] · (g) aucun [C]. Leçon : ce jeu n'a pas de fond à composer, il a un **cadre**.

**Fall Guys.** [S] un système couleur/motif a été posé pour qu'on reconnaisse ce qui est interactif ; un mode nuit a été exploré (GameSpot, lu par résumé : page en 403).
(a) ciel large, parcours souvent posés dans le ciel ou sur la mer, ≈ 50 % [C] · (b) horizon vers le milieu [C] · (c) 3 : parcours, îles et nuages, ciel [C] · (d) fond pastel peu contrasté, obstacles en primaires saturés [C] · (e) nuages lents [C] · (f) ciel bleu contre obstacles chauds : quasi complémentaires [C] · (g) souvent l'arche d'arrivée [C].

**Stumble Guys.** n/v : rien de sourcé sur le décor. Ne pas s'appuyer dessus.

**Super Smash Bros. Ultimate.** [S] CEDEC 2019 relayé : 3 couches (avant, milieu, arrière), les plus proches attirent le regard ; des « lignes centrales » marquent où les combattants se tiennent, et des objets placés derrière rendent la plateforme illisible ; des lumières sont posées sur les plateformes même si c'est irréaliste ; caméra fixée à 30°. [S] Sakurai : dessiner la lumière plutôt que les objets, vérifier en monochrome.
(a) varie beaucoup [C] · (b) n/v · (c) 3 [S] · (d) fond souvent plus doux ou plus sombre que la zone de jeu, sans chiffre [C] · (e) beaucoup : foule, météo, cycle jour-nuit de Battlefield [S via ssbwiki, résumé] · (f) n/v · (g) souvent un monument [C].

**Brawlhalla.** n/v : rien de sourcé (2D de côté, décor en parallaxe [C]).

**Overcooked.** [S] formes pleines et vives qui se lisent de loin (Phil Duncan). Le reste [C] : caméra isométrique, cuisines flottantes, décor périphérique simple et moins saturé que les ingrédients.

**Party Animals.** n/v sur l'art. Seul fait lu : une carte a pu prendre un an et être refaite trois fois (via R-D). Pas de règle de fond.

**Gang Beasts.** [S] palette éparse et assets simples gardés exprès après le placeholder (Boneloaf, MCV, étude Unity) ; arènes serrées, le danger est le décor. Fond : n/v.

**Clash Royale.** [S faible] l'art des arènes est fait avec Piñata (ArtStation, 403). [C] arène encadrée d'un décor thématique, pas de ciel, cadre moins contrasté que le champ de bataille.

**Rayman Legends.** [S faible] couleurs très saturées, parallaxe et fonds vivants (critique 2013) ; le remake 2026 a refait les fonds en 3D avec plus de vie. Contraste jeu/fond de l'original : n/v.

**Mario Kart.** [S négatif] l'article « Ask the Developer » de Mario Kart World parle d'esprit joueur et de formes rondes, rien sur le ciel ni la lisibilité. [C] grand ciel, horizon vers le milieu, lointain voilé.

**Splatoon.** [S] couleurs d'équipe vives et très contrastées entre elles, lecture de l'encre au sol ; au départ des blocs de tofu blancs pour voir l'encre ; le bleu de Splatoon 3 a posé des problèmes de visibilité (Automaton). Leçon [I] : quand une couleur du jeu doit se lire sur le sol, le sol et le fond restent neutres ; chez nous c'est le héros vermillon.

**Ce que ça dit.** Sur les jeux où j'ai une base (Smash, Splatoon, Overcooked, Gang Beasts), le décor soutient le jeu au lieu de lui faire concurrence. Aucun cas connu ne met un mur de détails à pleine hauteur derrière le combat.

## 4. Principes écrits par des level artists et directeurs artistiques
- **Riot (Summoner's Rift, 2014)** [S] : l'ancien décor « peut rivaliser visuellement » avec les éléments de jeu ; correctif = contrôler couleur, niveau de détail et plage de valeurs. Hiérarchie en 4 couches : fond, champions (2e en contraste), effets, interface.
- **Game Developer, « reduce visual confusion »** [S] : les unités sont les zones les plus claires et les plus contrastées ; le fond est plus sombre que les surfaces de jeu ; test en niveaux de gris ; trop de contraste partout et plus rien n'attire l'œil. Limbo fait l'inverse (fond clair, jeu très sombre) : le choix dépend du jeu.
- **Joost, blog de dev (2015)** [S] : fond peint sans contour, objets de jeu avec contour et ombres plus dures ; fond désaturé quand il s'éloigne ; **fond plus clair près de la couche de jeu** pour créer du contraste ; flou de profondeur ; on désature même une maison proche.
- **Composition en level design (Game Developer)** [S] : un dominant plus clair et plus détaillé, un contrepoint secondaire possible ; fond aux couleurs calmes, peu de détail, brume ; couleurs intenses réservées aux éléments importants ; trois couches (premier plan qui encadre, centre d'intérêt, fond avec horizon et ciel).
- **Level Design Book** [S] : le détail ajouté rend la géométrie moins lisible ; baisser le contraste améliore la lisibilité (exemple de de_cache dans CS:GO) ; réserver des couleurs à des sens (exemple d'Overwatch).
- **Smash** [S] : rien derrière la « ligne centrale » qui brouille la plateforme ; éclairer les bords. **Sakurai** [S] : contrôler le volume en monochrome.
- **Perspective atmosphérique** [S, Wikipédia] : plus c'est loin, moins de contraste, moins de saturation, plus clair, teinte tirée vers celle de l'atmosphère.
- **Klafke (Blizzard)** [S] : composer la navigation et les volumes avant le détail ; garder une netteté de texture homogène.
- Limite : aucun de ces textes ne donne de seuil chiffré de valeur ou de saturation. Les chiffres du §5 sont à moi.

## 5. Les 8 règles de composition (vérifiables à l'œil sur une capture 832×384 de la vue de jeu)
Contrôle rapide : floute la capture de 8 px, puis passe-la en gris. Toutes les règles se lisent sur ces deux images.
1. **Ciel d'abord.** Au-dessus du plus haut toit, au moins **14 % de la hauteur de l'écran** (≥ 54 px sur 384) de ciel ou de lumière, soit au moins 40 % de la bande de fond. [I, dérivé du §2]
2. **Skyline basse.** Tous les bâtiments ensemble : **20 % de la hauteur de l'écran au plus** (≤ 77 px). Pas de mur plein cadre. [I]
3. **Un seul point d'intérêt.** Un (lune, grande roue ou tour), de **12 à 18 % de la hauteur de l'écran**, à **25 % au moins du bord** et hors de l'axe du combat, une seule fois dans la vue (répétitions ≤ 3). Seuls lui et le ciel bougent, sur **5 % de la surface au plus** ; la skyline est figée. [I, principes Composition et Smash]
4. **Calme derrière le combat.** Après flou de 8 px, il reste **5 masses au plus** (ciel, 3 plans, point d'intérêt). Dans le tiers central de l'écran (≈ 280 px), la bande derrière les combattants a **3 formes détaillées au plus**, aucune fenêtre ni lampe plus claire que le sol. [I]
5. **Valeur.** Derrière le combat, luminance relative **≤ 0,010** (≈ `#0A1538` ou plus sombre : **3,08:1** contre le héros `#AF430B`) ou **≥ 0,50** (≈ `#FFF3B0` : 5,15:1). Mesures exécutées (formule WCAG) : `#17317C` = 2,05:1, `#0E1F4D` = 2,75:1, `#3C8FA0` = 1,55:1, `#525B65` = 1,19:1. En gris, le héros reste la forme la plus contrastée de l'écran, et le fond est globalement plus sombre que le sol aqua. [I, principe Game Developer]
6. **Saturation.** Moyenne du fond **≤ 60 % de celle du jeu** : le jeu est à 46 % (mesures B2), donc **≤ 28 %**. Exceptions : le point d'intérêt, et au plus 3 % de la surface en couleur aussi saturée que le héros. [I, principes Joost et Composition]
7. **3 plans qui s'éclaircissent.** Exactement 3 silhouettes d'avant en arrière ; chaque plan plus loin est **+8 à +12 points de luminosité**, **20 à 30 % moins saturé**, avec moitié moins de détail et plus proche de la couleur de l'horizon. Contour d'encre : proche = la moitié de celui du jeu, milieu = un quart, lointain = aucun. Compatible avec la règle 5 : le plan le plus bas, derrière les combattants, est le plus sombre. [I, perspective atmosphérique]
8. **Teinte.** **≥ 70 % du fond** en bleu nuit ou teal (teinte 200 à 240°) ; chaud (jaune, orange) **≤ 10 %**, jamais en grande aire derrière le héros ; **aucune surface vermillon ou brique plus grande que le héros** dans la bande de fond. Le sol aqua (cyan) et le fond bleu profond restent proches en teinte et se séparent par la valeur ; le héros orange est le complémentaire du bleu. [I]

## 6. Ce que ces règles disent du premier essai
Règle 1 : raté (ciel nul). Règle 2 : raté (façades sur tout le cadre). Règle 3 : raté (grande roue et lune figées, mais noyées). Règle 4 : raté. Règle 8 : raté (terracotta et moutarde partout). Règles 5, 6, 7 : non mesurées sur l'essai ; le haut `#17317C` du token provisoire échoue la règle 5 (2,05:1).

## 7. Cinq directions (piscine et gymnase), sans note de probabilité
Dans l'ordre où je les testerais. Chacune respecte les 8 règles. « Hors évident » = piste que le brief ne proposait pas déjà.
- **B · La lumière d'abord.** Nuit marine presque noire derrière le combat, 2 ou 3 tours de projecteurs dont les faisceaux jaunes en cônes nets servent de point d'intérêt, une lune pâle au tiers, 2 plans de toits bas bleu-gris. Peu de formes, beaucoup d'ambiance (Sakurai : dessiner la lumière). Les faisceaux pulsent en shader sur 3 % de la surface. *Gymnase* : projecteurs de plafond et poussière dans leur faisceau, mur du fond sombre, une seule bannière éclairée.
- **A · Grand ciel, petits toits.** Skyline très basse en 3 silhouettes qui s'éclaircissent, grand ciel de nuit avec nuages ronds à bords éclairés, une lune. La plus classique, la plus sûre. *Gymnase* : gradins en silhouettes sombres sous un mur nu, un tableau de score lumineux comme point d'intérêt.
- **C · Kermesse de carton (hors évident).** Le fond est un décor de spectacle d'école en silhouettes de papier découpé sur 3 tringles, aplats 2 tons, ficelles et supports parfois visibles ; lien avec l'imprimerie de Nigel et le masque de papier du héros. Pas de contour d'encre sur les plans lointains. *Gymnase* : même principe en rideaux de scène bleu nuit et moutarde, sans rose ni violet.
- **D · Ciel-affiche de tournée (hors évident).** Pas un lieu : un ciel dessiné comme un poster de catch (rayons en 2 tons teal sombre, trame de points, une grande étoile), presque vide, avec un jouet gonflable géant posé sur l'horizon. Risque de sortir du lore « petite ville ». *Gymnase* : mur de gradins peint comme une affiche gigantesque, une seule teinte.
- **E · La piscine en travaux sous bâches (hors évident).** Immenses bâches bleues de chantier tendues sur échafaudages à mi-distance, trouée de ciel au-dessus, une grue éclairée comme point d'intérêt. Raconte la tournée fauchée de Nigel. *Gymnase* : échafaudage et bâche du toit en réparation, seau qui fuit au loin.

## 8. Recommandation
**Direction B**, repli A. Elle donne d'un coup un fond sombre derrière le combat (règle 5), un point d'intérêt (faisceaux, règle 3), peu de formes (règle 4) et peu de détail à faire générer. Demande à ChatGPT surtout du ciel, de la lumière et des silhouettes très simples ; les faisceaux animés se font en shader. Ordre de test : 1) une image pour B et une pour A ; 2) les 8 règles vérifiées sur capture du jeu à 832×384 (flou 8 px puis gris) ; 3) seulement alors, choix par Adem.
Option la plus forte écartée : **C (kermesse de carton)**, plus originale et très liée au monde de Nigel ; elle risque d'être moins lisible (beaucoup de petites silhouettes) et dépend d'une génération réussie du style « papier ». À reprendre si B paraît banal en jeu.

## 9. Ce que je n'ai pas pu vérifier, puis sources
- **Aucune mesure sur les captures des 12 jeux** (part de ciel, hauteur d'horizon, écart de contraste) : je n'ai téléchargé aucune image sans ton accord. Si tu dis oui, un script `tools/` mesurerait luminance, saturation et part de ciel de 12 captures, sans appel payant.
- Pages en 403, lues par résumé de recherche : GameSpot (Fall Guys), ArtStation Dinsai (Brawl Stars) et Piñata (Clash Royale).
- Aucun talk Supercell ni interview Mediatonic sur le décor ; rien d'utile pour Stumble Guys, Brawlhalla, Party Animals. Les mentions [C] viennent de ma connaissance des jeux et peuvent être fausses.
- Sakurai lu via le résumé de Nintendo Life ; CEDEC via Nintendo Everything.
- Le « tiers haut de l'écran » du §2 est estimé à l'œil, pas mesuré par script.
- Les 8 règles sont des hypothèses : aucune source ne donne ces seuils. À valider par un essai dans le moteur.

Sources
- Smash CEDEC : https://nintendoeverything.com/super-smash-bros-ultimate-devs-on-the-art-and-graphical-style-keeping-the-file-size-low-more/
- Sakurai, Famitsu : https://www.nintendolife.com/news/2019/12/sakurai_discusses_drawing_light_not_objects_in_final_famitsu_column_of_2019
- Riot, style de la Faille : https://archive.runeterra.net/na/riot-official/5E5saupc · problèmes de l'ancienne : https://archive.runeterra.net/na/riot-official/97BoAHLR
- Game Developer, confusion visuelle : https://gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game
- Game Developer, composition : https://www.gamedeveloper.com/design/composition-in-level-design
- Joost, gameplay contre fond riche : http://joostdevblog.blogspot.com/2015/05/making-gameplay-stand-out-against-rich.html
- Level Design Book : https://book.leveldesignbook.com/process/env-art
- Perspective atmosphérique : https://en.wikipedia.org/wiki/Aerial_perspective
- Klafke : https://www.gamepressure.com/editorials/interview-with-thiago-klafke-of-100-thieves-about-principles-of-g/ze644
- Overcooked : https://caneandrinse.com/ghost-town-games/
- Fall Guys : https://gamespot.com/articles/fall-guys-heres-how-the-developers-make-its-levels/1100-6481433/ (403)
- Gang Beasts : https://mcvuk.com/?p=215072 · https://unity3d.com/case-study/gang-beasts
- Splatoon : https://www.gamedeveloper.com/design/making-a-splash · https://iwataasks.nintendo.com/interviews/wiiu/splatoon/0/4 · https://automaton-media.com/en/news/20221112-16667/
- Rayman Legends : https://videogameschronicle.com/features/rayman-legends-retold/ · https://3dvf.com/dossier-1063-1-making-of-trailer-rayman-legends-nki-html/
- Mario Kart World : https://www.nintendo.com/en-gb/News/2025/May/Ask-the-Developer-Vol-18-Mario-Kart-World-Chapter-1-2832687.html
- Dépôt : `reports/arenes-v1/recherche/R-B-lisibilite-mobile.md`, `R-D-decor-composition.md` ; `src/scene/camera/tokens.ts`, `src/scene/maps/sky.ts` ; planche `reports/arenes-v1/fond360/planche-provisoire-832.png`.
