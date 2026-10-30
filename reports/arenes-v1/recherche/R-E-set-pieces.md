# R-E · Set pieces vivants : catalogue et règles de déclenchement (gymnase Millbrook, sous-sol clandestin)

Date : 2026-10-27 · Décision débloquée : quelles pièces de décor vivantes on construit pour les 2 arènes, et comment elles se déclenchent.
Légende : **[S n]** = sourcé (liste en bas) · **[Inv]** = invention ou chiffre à nous, à mesurer · « set piece » = élément de décor qui bouge, casse ou agit · « cinématique » = corps animé par script, il pousse mais on ne le pousse pas · « zone » = volume invisible sans collision qui applique un effet.
Ne répète pas `reports/research/maps-physiques-bagarre.md` (12 règles, budgets Rapier, 5 pièces gymnase) ni `docs/research/arena-map-design.md` (blockout, GLB) : je les complète, je ne les reprends pas.

## 0. Ce que le moteur sait déjà faire (lu dans `src/scene/maps/engine.ts`, `gym.ts`, `underground.ts`, `types.ts`)
- Pièces taguées `phys_/break_/move_` du GLB : corps fixe, qui devient dynamique **une seule fois** au premier tir qui les touche (`activateGymSetPiece`), puis reste ainsi. Pas de retour, pas de minuterie.
- Déclencheurs présents : rayon d'un tir (max `MAX_TRIGGERS_PER_SHOT`), proximité (`launcher`, `explosive`, rayon `triggerRadius`). Je n'ai pas trouvé de déclencheur « coup de mêlée / bousculade / objet jeté / minuterie » : à ajouter.
- Types de props : `explosive`, `knockable`, `launcher` (marcher dessus), `cannon`. Gymnase : `gymBridge` (gradin cinématique qui coulisse, pousse sans coincer, cycle `extendS/holdS/retractS`).
- Zone de danger : `hazardRect` + clignotement (`setHazard`, `updateHazardBlink`) = le préavis au sol existe déjà, rayures jaune/noir. `periodicEvent` est encore **au tour par tour** (`everyTurns`) : un ordonnanceur temps réel manque.
- `gym.ts` et `underground.ts` ont `props: []` et aucun cycle : tout le catalogue ci-dessous est à brancher.
- **Conflit à trancher** : le rapport précédent (règle 9) remet une pièce cassée en place après N secondes ; Adem a décidé le 26/10 que ce qui casse **reste cassé jusqu'à la fin du combat**. Je suis Adem : les pièces **cycliques** reviennent toutes seules, les pièces **cassables** restent cassées, la map est neuve au combat suivant.

## 1. Réponses aux questions

**Quels types créent un retournement fun sans frustration ?**
- Ce qui est **déclenché par un coup** (le joueur ou un bot) donne de l'agentivité : le lustre du Boxing Ring tombe sur qui est dessous quand on l'attaque ou saute dessus [S3] ; les câbles des nacelles de Gang Beasts se coupent exprès [S4] ; des saucisses lourdes tombent sur des trappes et assomment [S5]. Le même lustre fait pourtant bannir la map en tournoi car il crée des K.O. précoces [S3] : fun en casual, trop décisif s'il tue seul.
- Les **ressorts** : les cordes du Boxing Ring donnent des sauts géants [S3] ; Fall Guys vend « bouncers et launchers » comme les pièces qui font voler les haricots [S9] ; MultiVersus fait des branches-trampolines cassables en 3 coups [S15].
- Les **objets à jeter ou ramasser** : banane qui fait glisser, bombe [S10] ; Duck Game : un objet jeté fait lâcher l'arme, un flingue jeté au feu part tout seul [S16] ; Worms : bidons et caisses explosent, fusée de mine réglable 1 à 3 s [S11].
- **Convoyeurs, ventilateurs, portes** : Gang Beasts les utilise pour amener des objets vers un gouffre ou pousser [S6][S13] ; Fall Guys a ventilateur, convoyeur, porte, pont-levis [S9] ; Smash a des trappes à 3 modes de déclenchement : minuterie, proximité avec délai, ou « en prenant des dégâts » [S1]. Dans Broskis le K.O. vient des coups, donc convoyeurs et ventilateurs **dérivent et poussent**, ils ne tuent pas.
- **Foule qui réagit** : je n'ai trouvé aucune source sur une foule qui agit sur le gameplay (le Boxing Ring n'affiche que « KO » et « CHANCE » sur ses écrans [S3]). C'est de l'invention [Inv] : la foule donne des objets, elle n'inflige rien.
- Écartés par les sources : effets **aléatoires et puissants** (Banzai Bill, Pokémon de Spear Pillar, lave de Brinstar) ; ils font bannir les stages [S1][S2]. Une gêne répétée qui oblige à abandonner son avantage est aussi citée [S2].

**Quels signaux d'alerte rendent un piège juste ?**
- Un danger sans préavis est une faute de design ; un danger précédé d'un signal est « juste » [S12a][S12b]. Smash exige pour ses véhicules un avertissement clair avant l'arrivée [S1].
- Préavis de **0,5 à 2 s** ; trop long, le piège paraît lent ; plusieurs préavis qui se chevauchent illisibles [S12a]. Le délai minimal doit être suivi d'animation + son + effet visuel combinés [S12c]. Dans le rapport précédent : tuile Fall Guys 1 s, pad Brawl Stars 1 s puis recharge 3 s.
- Langage visuel constant : un même signe = même résultat, sinon on n'apprend pas [S12d]. Broskis : rayures jaune/noir déjà dans le moteur = « ça va bouger ou blesser », partout.
- **Proposition [Inv]** pour Broskis : préavis **1,2 à 1,8 s** pour tout ce qui blesse, sur 3 canaux (rayures au sol qui clignotent, son propre à la pièce, secousse de la pièce). Rien à signaler pour ce que le joueur déclenche lui-même : la zone visible suffit.

**Combien d'éléments actifs, à quelle fréquence ?**
- Sourcé : Gang Beasts met **un danger signature** par map (Incinerator : « sole hazard ») et le reste en accessoires [S6] ; une escalade dans le temps, optionnelle selon les développeurs [S8] ; Smash bannit les maps à nombreux dangers ou dangers écrasants [S1][S2] ; Gang Beasts fait bouger ses ascenseurs « semi-aléatoirement » mais jamais hors de portée l'un de l'autre [S7] : hasard borné.
- **Proposition [Inv]** par arène : 1 signature cyclique, 2 cycliques secondaires, 5 pièces « à la demande » au plus ; un seul préavis à l'écran à la fois ; ≥ 6 s entre deux préavis ; premier cycle à ≥ 20 s de combat (phase 1 = décor seul, cf. rapport précédent) ; une pièce déclenchée a une recharge ≥ 3 s.

**Comment les rendre exploitables par le joueur ET les bots ?**
- Les déclencheurs sont des **événements de combat**, pas des boutons : « une pièce est touchée par un coup, un tir (y compris renvoyé), un objet jeté ou un corps lancé ». Le joueur et un bot produisent le même événement `prop:triggered` (déjà émis par le moteur), avec l'identifiant de qui l'a causé.
- Des réponses de l'IA constantes permettent d'exploiter le système et de piéger les ennemis [S14b] ; dans Clone Drone, l'IA simple se laisse attirer dans les pièges [S14a] : c'est un plaisir, pas un défaut, tant que les bots restent dangereux ailleurs.
- **Règles bots [Inv]**, adaptées aux 3 types de la fiche #14 : **Charger** fonce en ligne droite, ne contourne pas un préavis qui commence après son départ (il est le piège-cible). **Shooter** quitte une zone rayée dès que le préavis commence (il survit, donc le piège sert à le débusquer). **Heavy** ignore les pièces légères (balles, chaises), subit les lourdes. Aucun bot ne déclenche volontairement un piège **contre le joueur** plus d'une fois par combat ; un tir renvoyé qui touche un bot compte comme un déclenchement du joueur.

**Comment garder la lisibilité sur petit écran ?**
- Silhouettes distinctes, contraste fort, couleurs vives : c'est ce que Clash Royale et Brawl Stars font pour tenir sur mobile [S13a][S13b]. Un télégraphe sur fond de la même couleur disparaît : désaturer le fond ou contraster [S12a].
- **Règles [Inv]** : une couleur d'accent réservée au danger (rayures jaune/noir), jamais utilisée en décor ; décor du gymnase/sous-sol désaturé ; zone de danger ≥ 10 % de la largeur d'écran à 640×360 ; pas de téléphone de test : on mesure sur capture simulée (A55, `tools/perf/telephone.mjs`).

## 2. Catalogue : 19 set pieces (10 gymnase G, 9 sous-sol U)
Tous les chiffres sont des **propositions [Inv]** à régler par l'équilibreur. Inspirations entre crochets. Colonnes : **Bots** A = peut le déclencher par un coup, E = évite le préavis, I = l'ignore. **Corps** = dynamiques + cinématiques (Rapier) ; « z » = zone sans corps. « Après » : **cycle** = revient tout seul, **cassé** = reste dans cet état jusqu'à la fin du combat (règle d'Adem).

| # | Pièce | Déclencheur | Durée / cycle | Signal d'alerte | Effet de gameplay | Après | Corps | Bots |
|---|---|---|---|---|---|---|---|---|
| G1 | Panier de basket sur bras [S3][S4] | 3 coups sur le support ou un saut-écrasement | pendule scripté 2 s, puis chute | grincement + secousse 1,5 s, couloir rayé au sol | dégâts + étourdi 1 s à qui est dessous ; le couloir est lisible et esquivable | cassé : au sol, devient couvert bas | 1 cin → 1 dyn | A, E |
| G2 | Projecteur de poursuite de Nigel [Inv] | cycle : suit la zone la plus agitée | cercle 3 m, change de place toutes les 10 s | faisceau visible, changement annoncé par un balayage 1 s | dedans : jauge BRO ×1,5 et foule en délire ; aucun dégât, outil pur | cycle | z | A (cherche) |
| G3 | Tremplin de gym [S3][S9] | marcher dessus | compression 0,35 s, recharge 3 s | ressort visible qui s'enfonce, couleur « ramassable/outil » | envoi sur le rebord du ring ou le haut des gradins | cycle | 0 (z) | A |
| G4 | Cordes du ring [S3] | courir/bousculer dans les cordes à > vitesse seuil | instantané, pas de recharge | cordes qui vibrent + son d'élastique | rebond ×1,5 vers l'intérieur : relance un combattant coincé au bord | cycle | 0 (z) | A |
| G5 | Chariot de ballons [S10] | tout coup ou bousculade | renverse en 1 s, balles fondent à 8 s | chariot qui bascule, roulis audible | 12 balles ramassables (arme faible) et déséquilibrent à > 3 m/s | cassé : chariot couché ; balles fondent | 1 dyn + 12 dyn en pool | A, I |
| G6 | Gradin télescopique (existe : `gymBridge`) [S7] | cycle dès 25 s, toutes les 30 s | 1,5 s préavis, 3 s sort, 4 s tient, 3 s rentre | sirène + rayures au sol 1,5 s | pousse sans coincer ; ne retire jamais le sol ; dernier rang : 6 s max dessus puis il vibre et éjecte doucement (minuteur anti-camp, inspiré de Gang Beasts [S8]) | cycle | 1 cin | E |
| G7 | Seau et serpillière [S10] | coup sur le seau | flaque 3 m, dure 8 s | éclaboussure + panneau « WET FLOOR » + grincement | friction ×0,3 pour tous dans la flaque ; une seule flaque à la fois | cassé : seau couché ; flaque sèche | 1 dyn + z | A, E |
| G8 | Enceintes de sono de Nigel [Inv] | coup sur l'enceinte | charge 1 s, recharge 10 s | cône dessiné au sol + bourdon grave montant | onde de choc : repousse de 5 m dans le cône, 0 dégât | cycle (recharge) | 0 (impulsion) | A, E |
| G9 | Fan qui lance un objet [S16][Inv] | vie du joueur < 35 % et rien reçu depuis 6 s ; au plus 1 toutes les 15 s | vol 1,2 s | le fan se lève, bras levé ; cercle d'atterrissage au sol | tombe une arme ramassable, aucun dégât : rattrapage | cycle (max 2 en vol) | 1 dyn (court) | I |
| G10 | Banc à bascule sur tapis roulé [Inv] | atterrissage lourd ou coup sur une extrémité | bascule 0,6 s | le banc penche (lisible d'avance) | catapulte celui de l'autre bout en l'air, arc comique, étourdi 0,4 s | cassé : banc retourné | 2 dyn + 1 joint | A, E |
| U1 | Convoyeur à palettes [S6][S13] | cycle | sens inversé toutes les 12 s | chevrons qui s'arrêtent, claquement 1,2 s | dérive ≤ 40 % de la vitesse de course ; transporte barils/chaises | cycle | z + ≤ 4 dyn portés | E |
| U2 | Barrières métalliques mobiles [S1][Inv] | coup franc ou charge | tombe 0,5 s | grincement, cliquetis | panneau couché = bouclier qu'on pousse ; coupe une ligne de tir | cassé | 3 dyn | A, I |
| U3 | Tuyaux à vapeur [S1][Inv] | cycle dès 25 s, un tuyau à la fois toutes les 9-12 s | 1,3 s préavis, jet 1 s | sifflement + gouttes + bande rayée 2 × 4 m | dégâts légers + poussée 5 m/s hors du mur ; pas dans le premier tir d'un spawn | cycle | 0 (z) | E |
| U4 | Porte de service [S1] | coup chargé ou tir lourd sur la porte | ouvre en 0,8 s, reste ouverte | la porte bat sous les coups (jauge de coups visible) | révèle une alcôve de 3 × 3 m avec une arme ; la porte pousse en s'ouvrant | cassé : ouverte | 1 cin | A |
| U5 | Pile de palettes [Inv] | coup ou charge | s'effondre en 1 s | la pile penche, craquement | 5 caisses : couverts poussables, chaque ligne de tir change | cassé | 6 dyn (endormis au départ) | A, I |
| U6 | Bonbonne d'air comprimé [S11] | un coup | mèche 1 s, souffle 3 m | sifflement + secousse + rayures | explose : 8 % de dégâts + poussée 8 m/s ; touche aussi les bots | cassé (retirée) | 1 dyn | A, E |
| U7 | Ventilateur d'extraction [S9][S13] | cycle, toutes les 14 s | 1,5 s de montée, souffle 3 s | pales qui accélèrent, papiers, rubans de direction | pousse de 3 m/s dans un couloir de 3 m ; emporte les objets légers | cycle | 0 (z) | E |
| U8 | Poussée de la foule [Inv] | après chaque K.O. d'un bot | bombement du grillage de 0,6 m, 2 s | rugissement + grillage qui cliquette 1 s | ramène vers le centre qui est à < 1,5 m du bord ; 0 dégât | cycle | 4 cin | I |
| U9 | Chariot de courses [Inv] | bousculade ou coup chargé | roule jusqu'à l'arrêt | pas de préavis (c'est le joueur qui pousse), lignes de vitesse | dégâts proportionnels à la vitesse à partir de 4 m/s (6 à 10 %) ; arme de décor | cassé : là où il s'arrête | 1 dyn | A, I |

Totaux : gymnase ≈ 20 corps dont ~15 éveillés au pic (renversement du chariot) ; sous-sol ≈ 16 corps dont ~10 éveillés. À comparer au plafond de 40 éveillés proposé par le rapport précédent (non mesuré). 10 des 19 pièces sont des zones ou des cinématiques : le coût physique vient surtout des débris du chariot G5 et de la pile U5 ; une seule articulation (G10).

Pièces par rôle : **signatures** proposées G6 (gradin) et U3 (vapeur) ; **secondaires** G2, U1, U7 ; **à la demande** G1, G3, G4, G5, G7, G8, G10, U2, U4, U5, U6, U9 (on n'en active pas plus de 5 par arène ; le reste est décor ou tiré au sort par combat) ; **rattrapage** G9, U8.

## 3. Règles applicables à BROSKIS (10, mesurables)
1. **Préavis** : tout effet qui blesse a un préavis de 1,2 à 1,8 s avec rayures au sol + son + secousse. Test : une capture à t − 1,2 s montre les rayures ; une mesure sur le journal d'événements donne un délai entre `map:warn` et l'effet dans [1,2 ; 1,8].
2. **Un préavis à la fois** : au plus 1 préavis visible et 1 effet cyclique dangereux simultanés, ≥ 6 s entre deux. Test : script de 20 combats de 90 s, 0 chevauchement dans le journal.
3. **Budget par arène** : 1 signature + 2 secondaires cycliques, ≤ 5 pièces à la demande actives, premier cycle ≥ 20 s. Test : relecture de la définition de map (nombre de pièces par catégorie).
4. **Pas de K.O. direct par piège** : un contact unique ne retire pas plus de 35 % de la vie max. Test : équilibreur simule chaque pièce sur un combattant à vie pleine ; aucun cas > 35 %. Le chiffre est un point de départ.
5. **Les bots subissent les mêmes pièces** et n'en déclenchent aucune volontairement contre le joueur plus d'une fois par combat. Test : 20 combats scriptés, compter les `prop:triggered` dont l'auteur est un bot et la cible le joueur ; ≤ 1 par combat.
6. **Cassé reste cassé, cyclique revient** : l'état d'une pièce cassée ne change pas jusqu'à la fin du combat ; au combat suivant, état identique à l'initial. Test : empreinte des positions de toutes les pièces taguées avant le combat 1 et avant le combat 2 ; égales.
7. **Budget physique** : ≤ 24 corps de set pieces et de débris éveillés en plus des 4 combattants ; tout mouvement en boucle est cinématique ; physique p95 ≤ 3 ms sur téléphone simulé (plafond proposé, à mesurer avec `tools/perf/telephone.mjs`).
8. **Zéro coincement** : une pièce cinématique suit son script quoi qu'il y ait dessus et pousse de côté ou vers le haut, jamais vers le vide. Test : placer un combattant dans la trajectoire 20 fois ; 0 immobilisation > 1 s.
9. **Lisibilité mobile** : accent jaune/noir réservé au danger ; zone de danger ≥ 10 % de la largeur d'écran à 640 × 360. Test : mesure sur capture au moment du préavis.
10. **Chaque pièce à la demande** a un déclencheur qu'un joueur et un bot peuvent produire (tir, bousculade, objet jeté, corps lancé), une recharge ≥ 3 s, et une option « figée » pour les tests (comme l'interrupteur de dangers de Smash [S1]). Test : un hook `gameHooks` déclenche chaque pièce et vérifie `prop:triggered` avec l'identifiant de l'auteur.

## 4. Lacunes et prochaine étape
- Pas de source exploitable trouvée sur Battlerite (arènes symétriques sans hasard, avis de presse seulement), Mario Kart, Fortnite (props : seulement la doc Epic des pièges réglables [S17]), ni Totally Accurate Battlegrounds. Brawlhalla : liste des maps trouvée, pas de description fine des dangers.
- Mes sources sur le télégraphe sont des guides de blog et dépôts GitHub [S12a][S12b], pas des études : les 0,5-2 s sont un ordre de grandeur. Tous les chiffres de la colonne « Durée » sont à tester en jeu.
- Décision à prendre avec Adem : (a) valider les 19 pièces ou en couper ; (b) la règle de K.O. précise (pourcentage max par piège, règle 4) ; (c) G9/U8 (rattrapage par la foule) : oui ou non, c'est de la décision de design. Prochaine étape : un prototype de 3 pièces dans le gymnase (G1, G6, G8) avec l'ordonnanceur temps réel manquant.

## 5. Sources
- S1 SmashWiki, stage hazard (types, trappes, véhicule avec avertissement, interrupteur) — https://www.ssbwiki.com/Hazard
- S2 SmashWiki, stage legality (raisons de bannissement) — https://www.ssbwiki.com/Counterpick_stage
- S3 SmashWiki, Boxing Ring (lustre, cordes, bannie) — https://www.ssbwiki.com/Boxing_Ring
- S4 Gang Beasts wiki, Gondola (câbles cassables) — https://gangbeasts.fandom.com/wiki/Gondola
- S5 Gang Beasts wiki, Chutes (saucisses sur trappes) — https://gangbeasts.fandom.com/wiki/Chutes
- S6 Gang Beasts wiki, Incinerator (un seul danger, convoyeurs) — https://gangbeasts.fandom.com/wiki/Incinerator
- S7 Gang Beasts wiki, Elevators (mouvement semi-aléatoire borné) — https://gangbeasts.fandom.com/wiki/Elevators
- S8 Gang Beasts, escalade optionnelle (forum Steam) — https://steamcommunity.com/app/285900/discussions/2/343787920140237419 · minuteur de séjour — https://gangbeasts.game/posts
- S9 Fall Guys wiki, obstacles — https://fallguysultimateknockout.fandom.com/wiki/Obstacles · Epic, bouncers/launchers — https://dev.epicgames.com/documentation/fortnite/working-with-fall-guys-islands-in-fortnite-creative
- S10 Party Animals wiki, objets à lancer — https://party-animals.fandom.com/wiki/Throwable_Items
- S11 Worms wiki, réglages (fusée de mine, bidons) — https://worms.fandom.com/wiki/Game_Style · guide, caisses/bidons explosifs — https://gamefaqs.gamespot.com/pc/145855-worms-armageddon/faqs/6238
- S12a Makone, télégraphe 0,5-2 s, pièges d'usage — https://github.com/wormholeportal/Makone/blob/main/skills/game/feel/telegraphing.md · S12b Hayao, « telegraphs » — https://hayao.dev/docs/codex/system-telegraphs · S12c Game Developer, « Enemy Attacks and Telegraphing » — https://www.gamedeveloper.com/design/enemy-attacks-and-telegraphing · S12d GDC Death's Gambit, lisibilité — https://medium.com/@alex.kubodera/designing-difficulty-the-right-way-c3d04f642c9a
- S13 Gang Beasts, stages (ventilateur, convoyeur) — https://stumpt.fandom.com/wiki/Gang_Beasts:Stages · S13a Clash Royale UX — https://www.therookies.co/blog/education/game-design-ux-best-practices-detailed-breakdown-of-clash-royale · S13b Brawl Stars, art lisible — https://retrostylegames.com/blog/game-art-design-like-brawl-stars
- S14a Clone Drone, bots attirés dans les pièges — https://steamcommunity.com/app/597170/discussions/0/3108026928585982863 · S14b Splinter Cell Blacklist, cohérence de l'IA — https://www.gamedeveloper.com/design/bringing-balance-to-stealth-ai-in-splinter-cell-blacklist
- S15 MultiVersus wiki, Tree Fort — https://multiversus.fandom.com/wiki/Tree_Fort
- S16 Duck Game, avis (objets jetés, dangers lisibles) — https://cogconnected.com/review/duck-game-review/ · intervalles de spawns — https://duckgame.fandom.com/wiki/Spawns
- S17 Epic, pièges réglables — https://dev.epicgames.com/documentation/unreal-engine/designer-07-traps-and-damage-in-unreal-engine
