# R-B · Lisibilité d'une arène sur téléphone en paysage

Décision débloquée : dessiner les arènes de BROSKIS (gymnase ch.1, clandestin ch.2) lisibles à 832x384
avec 4 combattants et les pouces sur les coins. CLAUDE.md et `references-hud/lecons.md` lus d'abord.
Légende : **[S]** sourcé (URL en bas) · **[D]** ma déduction · **[?]** non trouvé.

## 0. L'essentiel (version simple)
Une arène lisible, c'est une scène de théâtre : décor en couleurs calmes, acteurs éclairés et vifs.
Brawl Stars, Clash Royale, League/Wild Rift et Team Fortress 2 font pareil : **décor calme, en grandes
masses ; seuls les combattants ont le contraste et la saturation les plus forts**. Le détail riche
existe, mais sur les bords (gradins, murs, ciel), peint et non bruité. Adem juge les arènes actuelles
« rien de détaillé, rien de texturé » : le remède n'est pas du bruit partout, c'est du détail là où
l'œil ne se pose pas, et un sol calme là où l'on se bat.

## 1. Hiérarchie visuelle et palette (sol / murs / décor / combattants)
- **[S] Ordre de contraste et de saturation, du plus fort au plus faible** : personnages, puis
  projectiles, puis éléments qui ont une collision (sol, murs, plateformes), puis décor proche, puis
  décor lointain. Plus c'est loin de la caméra, moins c'est contrasté. Règle de thumb d'un
  développeur de platform-fighter (Rivals of Aether). Il y met un contour noir sur les personnages ET
  sur ce qui est solide, et interdit le noir pur sur le décor non jouable. [Fornace]
- **[S] League of Legends / Summoner's Rift** : la carte est lue en couches (fond, personnages en
  deuxième contraste, interface en dessus, la plus visible). Chaque couche a un graphe de contraintes
  de valeur et de saturation. Le but écrit : simplifier formes et valeurs pour des lectures faciles
  où que l'on regarde. [Riot-Style] Hiérarchie rapportée : interface, puis effets, puis champions,
  environnement en dernier (source secondaire). [PCGamesN]
- **[S] Riot, maintenir la hiérarchie** : l'attention captée doit être proportionnelle à
  l'importance ; le bruit visuel doit rester minimal ; la silhouette est la chose la plus importante
  pour reconnaître un champion. [Riot-Clarity]
- **[S] Team Fortress 2** (Valve, SIGGRAPH 2007) : couleurs proches du réel mais saturation et
  contraste de valeur augmentés ; couleurs atténuées dominantes avec de petites zones saturées ;
  textures « impressionnistes » à bruit minimal ; ombres vers le froid, pas vers le noir ; silhouettes
  soulignées par des liserés lumineux (rim) et non des contours noirs. [TF2-paper] Les diapos du
  même exposé : une teinte hors rouge/bleu pour les entités importantes, et une saturation plus forte
  pour qu'elles ressortent dans un environnement désaturé. [TF2-slides]
- **[S] Brawl Stars** : palette « vive » et personnages simplifiés pour rester reconnaissables sur
  petit écran (source de blog d'agence, pas de Supercell : faible). [Retro] Le jeu pose les murs, caisses
  et tonneaux comme des blocs destructibles, et le « flooring » comme un tuile plate de détail
  marchable. Donc : relief en blocs lisibles, détail du sol à plat. [BS-MapMaker]
- **[S] Clash Royale** : analyse UX : contraste fort, couleurs vives, silhouettes distinctes ; chaque
  unité a son thème de couleur. Rien d'officiel Supercell sur les règles de lumière. [Gornicki]
- **[S] Smash (Sakurai, Melee)** : les personnages se repèrent grâce à la taille de la scène et à des
  couleurs de stage « pas trop prononcées » pour ne pas se confondre avec eux (source secondaire,
  traduction de fan). [SourceGaming]
- **[S] Audit rapide cité par des praticiens** : regarder le jeu en niveaux de gris ; si les acteurs
  se perdent, c'est un défaut de valeur, pas de couleur. Ne pas empiler une 5e demi-teinte « parce
  que c'est plus riche ». [Bugnet]
- **[D]** Le gymnase v2 actuel (toon 3 tons + contours) suit déjà la bonne famille de techniques
  (TF2, Smash). Le risque n'est pas le style, c'est de peindre un sol aussi contrasté que les persos.

## 2. Densité de détails : où elle va, où elle ne va pas
- **[S] Détail = dépense** : il attire l'œil par nature ; un fond détaillé n'a droit à son détail
  qu'après avoir été reculé en valeur et en saturation. [Bugnet]
- **[S] TF2** : décor volontairement non « de travers » ni complexe, peu de répétition, ciel 3D
  simplifié exprès pour ne pas créer de bruit haute fréquence. [TF2-paper]
- **[S] Riot** : les textures de la nouvelle Rift sont peintes (polygones invisibles) ; chaque zone
  de jungle a sa personnalité mais reste dans ses valeurs. [Riot-Style]
- **[S] Brawl Stars, avis de fabricants de maps (communauté)** : trop décorer (eau, cactus,
  clôtures) rend une map plus dure à jouer ; interdits dans l'éditeur officiel : couloirs d'1 tuile,
  coins en diagonale, zones fermées. [Reddit-MapMaker] [GamingOnPhone] [BS-MapMaker]
- **[S] Fall Guys** : on est passé de 100 à 60 joueurs parce que trop de monde n'était plus lisible.
  [GameToons-wiki] Palette inspirée des bonbons et glaces, d'après l'équipe de Mediatonic. [ArtStation-FG]
- **[D]** Règle de répartition : zone de combat (le disque où se tient l'action) = sol calme, 2 à
  3 valeurs, texture à grande échelle ; détail dense = gradins, murs du fond, plafond, accessoires
  posés HORS du disque. Le « riche » vient de la quantité d'objets nommés et reconnaissables (comme
  les gradins de fans en carton déjà faits), pas du grain du sol.

## 3. Ce qui bloque la vue
- **[S] Brawl Stars** : les buissons existent pour cacher, c'est le jeu ; une carte fermée à murs et
  buissons limite la vision et favorise l'embuscade. [VPEsports-guide] Trop de buissons au centre
  d'un Showdown donne une fin de partie stérile. [Reddit-MapMaker] Donc : cacher est un choix de
  game design, jamais un accident de décor.
- **[S] Riot** : objectifs écrits de réduire les cas où l'on ne voit pas son champion, et de faire
  correspondre ce qui se voit et ce qu'on peut franchir (bords de murs plus nets en jungle). [PCGamesN-clarity] [SurrenderAt20]
- **[S] Clash Royale** : la zone de déploiement et les cartes restent dans le bas de l'écran ; le
  terrain est vu en entier. [GameDeveloper-CR]
- **[D]** Pour BROSKIS, aucun élément opaque plus haut que le torse d'un combattant ne doit se
  trouver entre la caméra et le disque de combat. Les murs proches de la caméra sont abaissés, ou
  deviennent transparents/découpés au passage (technique standard, non sourcée ici). Les gradins
  du premier plan restent plus bas que le ring.

## 4. Caméra, échelle, pouces
- **[S] Wild Rift** : la carte a été réduite et « spécifiée pour le mobile » ; le défi annoncé est de
  faire tenir de grands champions sur un petit écran. [Riot-Support] - **[S] Brawl Stars, tailles de map en tuiles** : Showdown 60x60, Gem Grab 21x33, Brawl Ball 21x25
  (comptage de joueur sur un forum, à prendre comme ordre de grandeur). [BS-Forum] Gem Grab/Bounty/
  Heist/Brawl Ball ont été élargis de 4 tuiles en 2018-2019, et le rayon de ramassage est passé de
  1 à 1,33 tuile. [BS-History2019] Le modèle : petits terrains (≈ 21 tuiles de large) pour 6 joueurs,
  grands (60) pour 10.
- **[S] Pouces** : sur ces écrans, les personnages en jeu sont souvent plus petits que le pouce, à
  moitié cachés par effets et interface (guide de lisibilité d'un studio indépendant, faible).
  [SarahClarity]
- **[S] Smash 3DS** : sur petit écran, il est plus facile de perdre son combattant ; on y a ralenti
  le jeu et ajouté une traînée de nuages derrière le personnage touché (Sakurai). [NintendoEverything]
- **[?]** Aucun chiffre officiel Supercell sur l'angle de caméra, le champ de vue ou la taille en
  pixels d'un brawler. Je ne les invente pas.
- **[D]** Je retiens des ordres de grandeur à valider par capture : caméra penchée à 50-60° du sol,
  champ de vision vertical étroit (≈ 30-40°) pour limiter la perspective, ring de 16 m rentrant
  entier avec une marge de 10 %. À 832x384, un combattant de 1,7 m doit occuper environ 15-20 % de
  la hauteur (≈ 60-75 px), sinon le pouce le mange. Les deux coins bas (≈ 22 % de la largeur chacun)
  sont des zones de pouce : rien d'important du décor ni du combat ne s'y décide.

## 5. Thèmes de maps : lesquels marchent et pourquoi
- **[S] Brawl Stars sépare le plan (layout) de la peau (thème)** : le même plan « Dry Season » a
  porté 4 thèmes (Retropolis, Canyon, Stunt Show, Ghost Station). [BS-DrySeason] Les environnements
  officiels de l'éditeur sont liés au mode : Gem Grab = Mine, Brawl Ball = Grassy Field, Showdown =
  Storm Valley, Bounty/Heist/Hot Zone/Knockout = Canyon. [BS-MapMaker] Thèmes saisonniers : Retropolis
  (2019), Mini City, Arcade, Biodome, MadEvil Manor, Stunt Show, Ghost Station. [BS-Retropolis]
- **[S] Clash Royale** : une arène par palier, chacune avec son thème visuel et ses cartes : Goblin
  Stadium, Bone Pit, Barbarian Bowl, P.E.K.K.A's Playhouse, Spell Valley, Builder's Workshop, Royal
  Arena, Frozen Peak, Jungle Arena, Hog Mountain. [IGN-CR] [PlayStore-CR] Les arènes reflètent le thème
  des cartes débloquées (artiste concept). [ArtStation-Korpi] [D] Un thème par arène rend la progression visible.
- **[S] Fall Guys** : tout est pensé « comestible » (bonbons, glaces). [ArtStation-FG] (Stumble Guys : rien de sourcé
  sur sa palette.)
- **[D] Pourquoi ça marche** : (1) un thème se résume en une phrase et 2-3 couleurs dominantes ;
  (2) un monument silhouetté identifie le lieu même en miniature (le ring, la pièce
  montée de banquet, le bassin) ; (3) le thème ne change pas les règles du plan : une fois le plan
  validé, on peut le « reskinner » comme Brawl Stars. Pour BROSKIS : gymnase (bois chaud, ring
  rouge/blanc/bleu, gradins), puis un lieu clandestin avec UNE couleur dominante sombre et UN accent
  froid ou chaud saturé qui sert de contre-jour, pas un décor sombre où les persos se perdent.

## 6. Ce que je n'ai pas trouvé
- Aucun talk GDC ni post officiel Supercell chiffrant contraste, densité ou angle de caméra (Brawl
  Stars, Clash Royale) : les citations viennent de tiers. Rien d'exploitable sur Mobile Legends ni sur
  la couleur des hazards de Stumble Guys. Les seuils de la partie 7 sont mes déductions, à tester.

## 7. Règles applicables à BROSKIS (10 règles, mesurables)
1. **Test de niveaux de gris.** Capture du combat à 832x384, passée en gris : chaque combattant
   se détache du sol. Mesure : écart de luminance moyenne entre silhouette du combattant et le sol
   proche ≥ 0,25 (échelle 0-1) ; et rapport de contraste ≥ 3:1 (norme WCAG 1.4.11 pour objets
   graphiques, citée de mémoire : https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html).
   Basé sur [Bugnet] [Fornace] ; seuils = [D].
2. **Saturation en trois étages.** Sol et murs de la zone de combat : saturation HSV ≤ 40 % ;
   décor proche et accessoires ≤ 60 % ; combattants et armes tenues entre 70 et 95 %. Aucun objet de
   décor n'est plus saturé que le moins saturé des combattants. [TF2-slides] [Fornace] ; seuils = [D].
3. **Sol de combat calme.** Dans le disque de combat (16 m de côté, ring) : au plus 3 valeurs
   distinctes visibles, aucun motif plus petit qu'un pied de combattant (≈ 25 cm) ; le motif fort
   (étoile, logo) est à grande échelle et plus clair OU plus sombre que le sol d'au plus 15 points de
   luminance (il ne doit pas avaler un combattant qui passe dessus). [Riot-Style] [Bugnet] ; seuils = [D].
4. **Le détail va sur les bords.** Au moins 60 % des objets décoratifs (hors physique) sont à plus de
   2 m du bord du disque de combat ; le contraste de valeur diminue avec la distance à la caméra
   (premier plan > mur du fond > ciel). [Fornace] [TF2-paper]
5. **Ce qui a une collision se voit.** Tout élément solide ou qui bouge/casse a un contour ou liseré
   lisible à 832x384 (épaisseur ≥ 2 px, couleur de la famille encre, pas de noir pur sur le décor).
   Ce qui ne se franchit pas ne ressemble pas à un sol, et inversement. [Fornace] [SurrenderAt20]
6. **Rien d'opaque entre la caméra et le combat.** Aucun objet plus haut que 1,2 m dans le cône
   caméra-disque de combat ; sinon fondu ou découpe en moins de 0,2 s. Les cachettes (si elles
   existent) sont décidées dans le plan de la map et marquées d'un matériau propre. [VPEsports-guide]
   [PCGamesN-clarity] ; seuils = [D].
7. **Taille à l'écran.** Un combattant fait 15 à 20 % de la hauteur de l'écran (≈ 58-77 px à 384 px de
   haut) en jeu, caméra de combat moyenne ; mesure sur capture, pas à l'œil. Les 22 % de largeur de
   chaque coin bas restent libres de toute information vitale. [Riot-Support] [SarahClarity] ;
   seuils = [D].
8. **Au plus 4 combattants lisibles.** Pas plus de 4 entités mobiles à forte saturation en même temps
   dans l'arène (toi + 3 bots ou boss + ses renforts) ; au-delà, test de lisibilité refait. Un bot a
   une silhouette distincte (rapport hauteur/largeur et arme tenue) vérifiable en aplat noir.
   [GameToons-wiki] [Riot-Clarity] [TF2-paper]
9. **Un plan, plusieurs peaux.** Le plan de la map (collisions, couvertures, zones de danger)
   est figé et validé avant la texture ; le thème est une peau interchangeable (modèle Brawl Stars :
   un plan, 4 thèmes). Chaque arène tient en une phrase, 2-3 couleurs dominantes et 1 silhouette
   monument visible dans un rendu de 128 px de large. [BS-DrySeason] [IGN-CR] ; formulation = [D].
10. **Contre-jour obligatoire.** Chaque arène a un éclairage clé plus un liseré/contre-jour sur les
   combattants (rim) : vérifier sur capture que la bordure d'un combattant est plus claire que le
   fond derrière lui sur au moins 60 % de son contour, y compris dans le lieu sombre du ch. 2.
   [TF2-paper] [GameDev-light] ; seuil = [D].

## Sources
- [Fornace] Dan Fornace, silhouettes, couleurs et clarté : https://fornace.medium.com/fighting-game-design-with-dan-fornace-the-power-of-silhouettes-915fde48318f
- [Riot-Style] Riot, « Defining the Rift's Visual Style » : http://wiki.polycount.com/wiki/Defining_the_Rift%E2%80%99s_Visual_Style
- [Riot-Clarity] Riot, « Clarity in League » : https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league
- [PCGamesN] https://www.pcgamesn.com/how-riots-summoners-rift-update-is-improving-clarity-in-league-of-legends
- [PCGamesN-clarity] https://pcgamesn.com/leagueoflegends/new-look-league-legends-summoners-rift-getting-some-major-work-done
- [SurrenderAt20] Q&A Summoner's Rift : https://www.surrenderat20.net/2014/11/red-post-collection-updated-summoners.html
- [Riot-Support] Wild Rift, carte et modes : https://support.riotgames.com/en-us/wild-rift/gameplay/map-and-modes
- [TF2-paper] Illustrative Rendering in Team Fortress 2 : https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf
- [TF2-slides] https://cdn.fastly.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2_Slides.pdf
- [BS-MapMaker] https://brawlstars.fandom.com/wiki/Map_Maker
- [Reddit-MapMaker] https://www.reddit.com/r/Brawlstars/comments/jhs7ai/the_map_makers_guide_to_greatness
- [GamingOnPhone] https://gamingonphone.com/guides/brawl-stars-map-maker-guide-tips
- [VPEsports-guide] https://vpesports.com/brawlstars/how-to-read-brawl-stars-maps-and-improve-positioning/
- [BS-Forum] https://brawlstars.fandom.com/f/p/4400000000000035484
- [BS-History2019] https://brawlstars.fandom.com/wiki/Version_History/2019
- [BS-DrySeason] https://brawlstars.fandom.com/wiki/Dry_Season
- [BS-Retropolis] https://supercell.com/en/games/brawlstars/blog/release-notes/retropolis-has-arrived-2
- [Retro] https://retrostylegames.com/blog/game-art-design-like-brawl-stars
- [Gornicki] https://gornicki.me/blog/Bd87/ux-in-clash-royale-part-3
- [GameDeveloper-CR] https://www.gamedeveloper.com/design/breaking-down-supercell-s-next-hit-clash-royale
- [IGN-CR] https://www.ign.com/wikis/clash-royale/Arenas_%26_Leagues
- [PlayStore-CR] https://play.google.com/store/apps/editorial?hl=en_US&id=mc_games_post_install_editorialevergreen_different_arenas_clash_royale_gamehub_fcp
- [ArtStation-Korpi] https://korpi.artstation.com/projects/v1daod
- [SourceGaming] https://sourcegaming.info/2017/07/22/melee_stage_design
- [NintendoEverything] http://nintendoeverything.com/masahiro-sakurai-super-smash-bros-ultimate-interview
- [GameToons-wiki] https://gametoons.fandom.com/wiki/Fall_Guys
- [ArtStation-FG] https://magazine.artstation.com/2020/10/mediatonic-games-fall-guys-art-blast
- [Bugnet] https://bugnet.io/blog/readable-game-art-why-clarity-beats-detail
- [SarahClarity] https://sarahclaritystudios.com/chapter-3-readability-at-speed-and-distance-2/
- [GameDev-light] https://www.gamedeveloper.com/design/lighting-design-fundamentals-how-and-where-to-use-colored-light
