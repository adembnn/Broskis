# Références de design d'armes pour BROSKIS (fiche #15, rien de visuel n'est retenu)

Décision débloquée : la direction artistique des 8 armes (puis des ~20). Rien n'est tranché : ce sont des règles observées et 5 pistes.
Légende de la preuve : **[image]** = vu par moi sur une capture que j'ai ouverte ; **[texte lu]** = document que j'ai lu en entier ; **[résumé web]** = je n'ai eu que le résumé d'un moteur de recherche (la page elle-même était bloquée) ; **[non vérifié]** = pas confirmé.
Les captures sont des visuels officiels des pages de boutique (Steam, App Store), gardées pour une planche d'ambiance privée, pas pour le jeu : `refs/img/` est exclu de git (dépôt public, images de tiers).

## 1. Les 14 jeux

### 1. Brawl Stars (mobile, Supercell) : la référence mobile
Pertinent : même format (paysage, tactile, 3 contre 3), armes de héros très lisibles à 6 pouces.
- L'arme est énorme : le pistolet de Shelly fait à peu près la hauteur de sa tête, plus gros que sa main, tenu bien haut dans la silhouette. [image : `brawlstars-shelly-fusil.png`]
- Peu de gros aplats : corps rouge-orangé + canon lilas-bleu, un liseré clair sur l'arête, peu de petits détails ; contour sombre épais, pas noir pur (estimation visuelle). [image]
- Une idée par héros : « simplicité iconique », une forme claire, pas de surcharge ; humour d'abord (on part d'une blague puis on la tord). [texte lu : https://www.pocketgamer.biz/5-creative-pillars-for-designing-brawlers-in-supercells-brawl-stars/]
- Silhouette, personnalité, lisibilité immédiate sont les trois critères de la conférence GDC de Supercell. [résumé web : https://gamedev.net/news/3430/] Épaisseur exacte du contour et règles des gadgets : [non vérifié], aucune source fiable trouvée.

### 2. Clash Royale / Squad Busters (mobile, Supercell)
Pertinent : la rareté lisible d'un regard sur une carte ou un objet, au format téléphone.
- Raretés par couleur de cadre : Common bleu, Rare orange, Epic violet, Legendary arc-en-ciel (dégradé), puis un cran « Champion » doré. [résumé web : https://clashroyale.fandom.com/wiki/Cards, wiki de fans]
- Que le dessin reste le même d'une rareté à l'autre et que seuls le cadre et la brillance changent : [non vérifié] (je n'ai vu que l'écran de jeu et l'affiche de l'App Store, pas les cartes).
- Squad Busters reprend le même style Supercell (couleurs vives, personnages de plusieurs jeux dans une seule direction artistique). [résumé web : https://deconstructoroffun.com/blog/2024/5/26/squad-busters-supercell-hits-the-apex-or-spins-off-track]
- Note de Claude (27 oct.) : la règle « zéro dégradé de rareté » de `src/ui/styles.ts` est levée par Adem pour la rareté ; le dégradé arc-en-ciel est donc permis.

### 3. Fortnite (PC, console, mobile) : la rareté de référence
Pertinent : toute l'industrie copie ses 5 couleurs de rareté.
- Gris Common, vert Uncommon, bleu Rare, violet Epic, orange Legendary ; le doré existe en Mythic (arme de boss). [résumé web : https://twinfinite.net/?p=364784 ; les sources se contredisent sur le nom du doré]
- La couleur est une lueur autour de l'objet au sol et dans la barre d'objets. [résumé web : mêmes sources]
- Plus la rareté monte, plus les stats montent (dégâts, chargeur, recul). [résumé web] Que le modèle 3D reste le même : [non vérifié].
- Observation propre : je n'ai pas pu récupérer d'image de Fortnite (pas sur Steam, pages officielles bloquées). L'aspect des armes cartoon [non vérifié].

### 4. Overwatch 2 (PC, console) : silhouettes et couleurs lisibles
Pertinent : héros et armes lisibles malgré le chaos, style peint stylisé.
- Les héros sont poussés loin pour une silhouette unique : un conseil du directeur artistique de Blizzard a mené à ce « look silhouette ». [résumé web : https://pcgamer.com/how-torbjrn-became-the-art-inspiration-for-all-of-overwatch]
- Les effets de capacités sont de grandes traînées colorées (vert, violet, bleu) qui disent qui fait quoi. [image : `overwatch2-silhouettes-action.png`]
- Une critique de fans trouve que la couleur d'équipe y est moins claire que dans TF2 : c'est une opinion, pas Blizzard. [résumé web : https://medium.com/@xavierck/character-readability-in-team-fortress-2-and-overwatch-68c41d454465]
- Règles de conception des armes d'Overwatch : [non vérifié], je n'ai pas trouvé de conférence qui en parle.

### 5. Team Fortress 2 (PC, Valve) : la source la plus solide
Pertinent : le meilleur cas écrit de « la silhouette d'abord ».
- Hiérarchie de lecture : l'équipe par la couleur, la classe par la silhouette, les proportions et l'arme tenue. [texte lu : https://cdn.fastly.steamstatic.com/apps/valve/2008/GDC2008_StylizationWithAPurpose_TF2.pdf]
- Contraste maximal à hauteur de poitrine, là où l'arme est tenue ; dégradé du sombre (pieds) au clair (poitrine). [texte lu : même PDF]
- Ordre de travail : silhouette seule, puis formes intérieures, puis fiche de modèle, puis 3D ; on règle d'abord le design avec la silhouette seule. [texte lu : même PDF]
- Pas de contour noir : citation : « emphasized with rim highlights rather than dark outlines ». Ombres vers le froid, pas vers le noir. [texte lu : https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf]
- Mini-gun gris sombre devant un torse rouge, éclair de tir en polygones orange-jaune à arêtes dures. [image : `tf2-heavy-medic-silhouettes.png`]

### 6. Party Animals + Gang Beasts (PC, console) : les objets ramassables
Pertinent : on ramasse n'importe quel objet et on tape avec, en 3D cartoon.
- Objets énormes par rapport au perso : la raquette fait presque la taille du torse du corgi ; le tigre soulève un rocher plus gros que sa tête. [image : `partyanimals-objets-ramassables.png`]
- Pas de contour d'encre : formes rondes, plastique et caoutchouc lisses, un seul accent vif (vert fluo sur gris) pour dire « attrape-moi ». [image : même fichier]
- Fond calme (bois clair, bleu pastel) pour que l'objet saute aux yeux ; les objets du décor sont des volumes simples (hamburger géant, caisses). [image : `gangbeasts-burger-objets.png`, vue en détail non faite]
- Le canard du jeu tient une caisse bleue avec un seul motif sur la face. [image : `partyanimals-canard-caisse.png`]

### 7. Rumbleverse (PC, Iron Galaxy, fermé) : le plus proche de nous
Pertinent : du catch avec des objets du quotidien (chaise, batte, boîte aux lettres, tongue « chancleta », seau, club de golf).
- La rareté = le même objet en 3 versions plus solides : chaise en bois (Uncommon, 2 coups), pliante (Rare, 4), en métal (Epic, 6) ; batte plastique, métal, cricket ; seau jr., bois, métal. [lu sur le wiki, tableau lu via le navigateur : https://rumbleverse.fandom.com/wiki/Weapons ; wiki de fans]
- Trois raretés seulement (Uncommon, Rare, Epic) sur les armes de la liste ; la durée de vie de l'arme est la stat qui monte. [même tableau]
- Chaque arme est un objet de rue reconnaissable ; les plus gros (panneaux, bidons, boîtes aux lettres) se lancent mais ne se portent pas dans la poche. [même tableau]
- L'aspect visuel (contour, couleurs, pastille de rareté) : [non vérifié], l'image était bloquée (403) et la bannière de consentement a gêné la capture.

### 8. Splatoon (Switch, Nintendo)
Pertinent : armes inspirées d'objets de peintre (pinceau, rouleau, seau), formes simples, lisibilité sur télé comme sur petit écran.
- Le seau est une arme qui « éclabousse en arc » : la forme de l'objet dit déjà son tir. [résumé web : https://kotaku.com/splatoons-best-new-weapon-is-literally-just-a-bucket-1722505977]
- Les personnages ont des mains et des jambes énormes pour que l'action se lise, et une grosse tête pour voir l'encre dessus. [résumé web : https://gonintendo.com/archives/226684-splatoon-devs-talk-character-proportions-squid-sisters-sound-design-and-more]
- Les armes sont ajoutées une à une pour que chacune reçoive la même attention. [résumé web : https://gonintendo.com/stories/304735-splatoon-2-massive-famitsu-interview-talks-development-balanci]
- Le pinceau Inkbrush a un tube de peinture au milieu et un manche bleu : une idée de détail fonctionnel par arme. [résumé web : https://splatoonwiki.org/wiki/Inkbrush]
- Image : aucune récupérée (pas sur Steam, wiki en 403). Couleurs et contours [non vérifié].

### 9. Ratchet & Clank, Rift Apart (PC, PS5, Insomniac)
Pertinent : l'arme de comédie, un gag par arme, depuis 20 ans.
- Trois piliers pour créer une arme : comique, stratégique, fantastique. [résumé web : https://www.gamespot.com/articles/insomniac-games-offers-weapons-class-at-pax/1100-6216887/]
- Le tir se lit à la couleur : faisceau cyan-blanc, portail magenta, très saturés sur un décor plus sombre. [image : `ratchet-riftapart-armes-lumiere.png`]
- Les armes sont rangées en objets sans équivalent réel (Chimp-o-matic, Rift Inducer) : le nom est déjà la blague. [résumé web : même page]
- Silhouette précise des armes en main : [non vérifié], l'image montre surtout des effets.

### 10. Brawlhalla (PC, mobile, Blue Mammoth)
Pertinent : des armes tenues en grand par de petits persos, vues de loin, en 2D animée.
- Les armes sont plus grosses que le torse : un bazooka rouge-blanc rayé au-dessus de la tête du perso, un marteau plus long que lui. [image : `brawlhalla-armes-geantes.png`]
- Contour noir fin et régulier sur tout (perso, arme, ballon), aplats nets avec une ombre dure ; le ballon est cerné aussi épais que le perso. [image : même fichier, épaisseur à vue d'œil]
- But affiché : chaque image doit ressembler à une cellule d'animation classique, encre et couleur. [résumé web : https://mmobomb.com/interview-community-creativity-drive-brawlhallas-development]
- Un seul motif par arme : rayures rouges et blanches sur le bazooka, feuilles bleues sur la lance. [image] Raretés de skin : [non vérifié].

### 11. Archero (mobile, Habby)
Pertinent : le plus simple, jouable à un pouce, icônes d'objets à lire en une demi-seconde.
- Choix de capacité = trois cartes à icône unique sur fond vert (flèches, multi-tir, mur rebondissant), un pictogramme par effet. [image : `archero-choix-capacites.png`]
- Les héros sont posés sur des aplats saturés (dorés, bleus) avec un halo derrière pour les raretés hautes. [image : écran d'accueil, vu sur la planche de captures]
- Règles chiffrées de rareté d'équipement : [non vérifié], je n'ai pas lu de source.

### 12. Overcooked 2 (PC, console, Ghost Town Games)
Pertinent : objets du quotidien (couperet, poêle, extincteur) à lire sous une caméra de 3/4 en hauteur, comme chez nous.
- Les objets sont des volumes simples sans contour : lame de couperet grise plate, manche brun, rien d'autre. [image : `overcooked-couperet-mais.png`]
- Couleurs claires saturées au sol (bois orange, vert) et un seul contraste fort sur l'objet à prendre. [image : même fichier]
- L'impact est un éclat blanc en étoile posé sur l'ingrédient, avec quelques éclats jaunes. [image : même fichier]
- Intentions du studio : [non vérifié], les interviews trouvées ne parlent pas du visuel.

### 13. Hades (PC, console, Supergiant)
Pertinent : l'encre, les icônes d'objets à cadre coloré, la lisibilité dans le chaos.
- Les bénédictions sont des icônes en losange, cadre teinté (bleu, violet, doré) par dieu et par niveau, un seul motif central. [image : `hades-boons-hud.png`]
- Contour d'encre épais et irrégulier sur le décor et les persos, aplats sombres, une seule lumière vive à la fois (le feu, l'éclat). [image : même fichier]
- Explosions faites de pointes orange-jaune découpées, très lisibles sur un fond vert foncé. [image : même fichier]
- Intentions de la directrice artistique sur les armes : [non vérifié] (aucune source sur les armes elles-mêmes).

### 14. Worms (PC, mobile, Team17) : hors des évidences
Pertinent : l'arme comique faite d'objets du quotidien (Banana Bomb, Holy Hand Grenade, Concrete Donkey = âne de jardin en béton, Old Woman).
- Une arme commence par la question « qu'est-ce qui sera drôle ? » puis « qu'est-ce qui sert au jeu ? » : la blague doit aussi avoir un rôle de jeu. [résumé web : https://www.gamesradar.com/annelid-antics-how-worms-made-an-art-of-refining-a-timeless-genre ; page bloquée à la lecture]
- Une partie des armes vient de références (Monty Python pour la grenade sainte), d'autres d'un objet du jardin des parents du créateur. [résumé web : https://en.wikipedia.org/wiki/Worms_(series)]
- Capture de la série : laser rose, nuage de fumée vert vif, objets minuscules sur un décor peint. [image : planche Worms W.M.D, non gardée]
- Épaisseur de contour ou nombre de couleurs des armes : [non vérifié].

## 2. Synthèse : pourquoi ces armes sont mieux que les nôtres
Les 8 nôtres (planche 5) ont : un niveau de détail inégal, des couleurs sans lien entre elles (téléphone vert-orange), des manches fins, et aucune ne se lit « arme » à 52 px.
1. **La silhouette est réglée avant le reste** (TF2 : texte lu) ; la vérifier en noir à 52 px est ma déduction. Nos poêle et canard deviennent un disque et une balle.
2. **L'arme dépasse la taille du porteur** : égale ou supérieure au torse (Brawl Stars, Brawlhalla, Party Animals : images). Nos armes sont à l'échelle d'un objet réel.
3. **2 ou 3 gros aplats + 1 accent**, pas de petits détails (Brawl Stars, Overcooked : images). Notre phone/gnome portent trop de petits éléments.
4. **Contraste net entre l'arme et la main/le torse**, au niveau de la poitrine (TF2 : texte lu).
5. **Un seul traitement de ligne pour tout** : contour noir régulier (Brawlhalla), ou aucun contour avec liseré clair (TF2, Party Animals). Jamais un mélange.
6. **Une idée par objet** (Brawl Stars : texte lu ; Worms : résumé) : notre téléphone cumule grenade, coques, écran.
7. **La forme annonce l'usage** : seau qui éclabousse en arc (Splatoon), canon qui crache (Brawlhalla). Nos armes ne montrent pas comment elles tirent.
8. **La rareté = le même objet en version plus travaillée ou plus solide**, plus la couleur de cadre (Rumbleverse, Fortnite, Clash Royale, Hades). Nos 8 sont au même niveau de finition.
9. **L'impact est dessiné comme une forme découpée** (éclat blanc Overcooked, flamme polygonale TF2, pointes Hades), pas un flou.
10. **Le fond reste calme et plus doux que l'arme** (Party Animals, Overcooked : images). Chez nous le beige du fond lutte avec la banane et la baguette, jaune et beige.

## 3. Cinq pistes de direction de style (aucune choisie)
Mesures données pour un objet de 6 000 triangles vu à 3/4, taille d'icône 52 px.
**A. Brawl Stars à l'encre épaisse** (refs : Brawl Stars `shelly-fusil`, Brawlhalla `armes-geantes`). Arme = 1,1 fois la hauteur du torse de The Local Kid ; 3 aplats ; contour brun-noir de 4 % de la hauteur de l'objet ; rouge tomate + crème. Audace : le manche ou la poignée est toujours 2 fois trop épais.
**B. Jouet de bazar en caoutchouc** (refs : Party Animals `objets-ramassables`, Overcooked). Pas de contour ; bords arrondis de 8 % de rayon ; matière mate ; gris froid + un vert fluo d'accent. Audace : une couture de moulage visible au milieu de chaque arme.
**C. Sérigraphie d'affiche de Nigel** *(hors évidences)* (refs : Hades pour l'encre, `hades-boons-hud`). Objet imprimé en 2 encres + papier crème : rouge brique et bleu nuit, trame de points sur l'ombre, léger décalage de 2 px entre les couleurs. Audace : un lambeau d'affiche collé sur chaque arme, avec une blague (« booked to lose »). Colle au lore : Nigel est l'imprimeur.
**D. Bricolage de tournée fauchée** *(hors évidences)* (refs : Worms, Ratchet `riftapart-armes-lumiere`). L'objet garde sa couleur d'origine et reçoit du gaffer gris + une pièce absurde (propulseur de bouteille, ressort) ; contour noir fin de 2 %. Gris-argent + orange sécurité. Audace : chaque arme a une pièce ajoutée qui n'a rien à faire là, et qui change selon la rareté.
**E. Gamme en trois matières** (refs : Rumbleverse tableau, Fortnite). Chaque arme existe en carton/plastique (Common), bois/métal peint (Rare), chrome ou doré (Epic, Legendary) ; même forme, la matière monte ; contour noir de 3 %. Couleurs : la couleur de la catégorie + la matière. Audace : la version Legendary est grossie de 15 % et brille d'un seul liseré blanc.
Les pistes A et E peuvent se combiner ; C et D s'excluent (deux idées de bricolage). À toi de choisir ; la recherche ne tranche pas.

## 4. Captures de référence : `reports/armes-catalogue/refs/img/` (12)
Chaque image ci-dessous vient d'une page officielle de boutique ; je l'ai regardée avant de la ranger.
| Fichier | URL d'origine |
|---|---|
| `brawlstars-shelly-fusil.png` | https://is1-ssl.mzstatic.com/image/thumb/PurpleSource221/v4/2c/42/88/2c42883e-61d5-ac07-8707-57d96bc8476a/4c771473-7094-467a-8511-f5dc9394b22e_Fast_Paced_3v3_Battles_2732x2048_EN.png/552x414bb.png |
| `brawlstars-jessie-tourelle.png` | https://is1-ssl.mzstatic.com/image/thumb/PurpleSource221/v4/93/cc/91/93cc9128-3cdb-d821-ca70-be790b9f4888/1e1d1e77-2365-42e4-b230-b2d693511542_Create_Game_Maps_2732x2048_EN.png/552x414bb.png |
| `tf2-heavy-medic-silhouettes.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/440/0000002576.1920x1080.jpg |
| `partyanimals-objets-ramassables.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1260320/ss_18603224379eee117707b568f18aa788cfca13a9.1920x1080.jpg |
| `partyanimals-canard-caisse.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1260320/ss_306176c9867da3f7d2b82a39d1489cc7cf068b1e.1920x1080.jpg |
| `hades-boons-hud.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1145360/ss_34e6660705cfe47d2b2f95189c37f7cb77f75ca6.1920x1080.jpg |
| `brawlhalla-armes-geantes.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/291550/e0c3ac64ef37555dad3a274414c0de980714d792/ss_e0c3ac64ef37555dad3a274414c0de980714d792.1920x1080.jpg |
| `overcooked-couperet-mais.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/ss_1ed2b6e65220555ab81f376b7a65424083c4cbb0.1920x1080.jpg |
| `ratchet-riftapart-armes-lumiere.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1895880/ss_e888821c56e93040c16524536a3ac496c116e504.1920x1080.jpg |
| `overwatch2-silhouettes-action.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2357570/2830b5babd473e7e76fa522d4c1858386d3acfb1/ss_2830b5babd473e7e76fa522d4c1858386d3acfb1.1920x1080.jpg |
| `archero-choix-capacites.png` | https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/96/d9/6d/96d96df8-db9c-0516-099d-e99ff256d826/pr_source.png/576x768bb.png |
| `gangbeasts-burger-objets.png` | https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/285900/ss_0717d70ae0ad852c0a17bd8eabb00c9d0159c6bc.1920x1080.jpg |

Manques : **Fortnite, Splatoon, Rumbleverse, Clash Royale/Squad Busters (objets), Worms (sans image gardée)**. Essayé : curl direct sur les images du wiki Rumbleverse (403), pages Fandom/Splatoon wiki par lecture web (402/403), copie de l'image via le navigateur intégré (bloquée par la page), Steam (ces jeux n'y sont pas). Les captures Steam et App Store, elles, se téléchargent sans souci. Pistes restantes pour toi : ouvrir ces wikis dans ton navigateur et enregistrer l'image à la main.
Limites : pour la plupart des « règles de matière et de contour », je n'ai que mes yeux sur des captures de boutique (basse résolution, marketing), pas des fiches de conception. Les sources TF2 sont les seules lues en entier.
