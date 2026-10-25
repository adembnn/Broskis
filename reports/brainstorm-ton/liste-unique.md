# Brainstorm ton et monde · liste unique (2026-10-25)

Décision débloquée : le ton et le monde de Broskis, sur la base de l'univers cartoon actuel (gardé et poli).
Sources : 3 angles indépendants (inversion et transfert ; contraintes et marketing ; avantage injuste), soit 55 pistes fusionnées ici en 33. % = probabilité qu'une autre IA propose l'idée.

## Ce qui existe déjà et pèse sur le choix
- **L'animateur s'appelle Nigel Crankshaft** (`src/ia/commentary.ts:1-3`). Il explique avec aplomb à quoi servent « vraiment » les objets et se trompe toujours ; son tic : « and that's the WHOLE SANDWICH! ». Plus de 252 répliques enregistrées, sur le ton d'un speaker de catch (« ARE YOUUUU READYYYY FOR BRAWWWWL!!! », « LAAADIES AND BROSKIS »).
- **4 voix de persos enregistrées** : barbare crétin, chevalier pompeux, mage gremlin, rogue enfant gâté (« MOMMYYYY!!! »). Elles collent à des modèles KayKit médiévaux, et `skeleton_warrior` et `skeleton_mage` existent.
- **Les armes ont un nom de ring et des répliques** : Quack Attack, Crust Buster, Gnome Wrecker (« Return to sender, little lawn ornament! »). La pesée (`weigh_in`) les présente comme des boxeurs.
- **L'interface « Vinyle »** : encre, carton kraft, pois, tampons, stickers (`src/art/tokens.js`). Sur l'accueil choisi (la route), les affiches WANTED et BUSTED et la monnaie en capsule.
- **Le mot « bro » sert de langue** : la jauge BRO, le BRO SMASH, « Broskis » comme nom collectif.

## Mondes « tout petits dans le monde réel »
| # | Piste | Le monde | % |
|---|---|---|---|
| M1 | Tout petit / Junk Drawer | Des combattants de 10 cm dans une maison géante, une pièce par chapitre. Le vide au bord, c'est le sol où guette le chien ; un boss peut être le chat ou la main du géant | 12-45 |
| M2 | Derrière le canapé | Tout ce qui tombe derrière les meubles atterrit ici. La monnaie, ce sont les capsules et les pièces perdues, les caisses tombent d'en haut, les bandes sont des tribus de perdus | 5 |
| M3 | Le frigo | Des étagères-continents et des restes en guerre de territoire ; la lumière qui s'éteint fait passer l'arène en mode nuit | 8-12 |
| M4 | Sous le lit | La lampe torche sert de soleil et de projecteur ; les moutons de poussière font la monnaie | 7 |
| M5 | La laverie | Les hublots sont des portes d'arène, une éjection envoie dans le tambour, et la religion locale, c'est la chaussette perdue | 6-9 |
| M6 | La lunchbox | Chaque chapitre est la boîte à repas d'un autre, le thermos est une forteresse | 9 |
| M7 | Le garage, l'établi | Des syndicats d'outils qui règlent leurs comptes dans le dos du patron | 30 |
| M8 | Chez mamie | Napperons et bibelots ; quand la main de mamie entre, tout le monde fait le bibelot | 10 |
| M9 | Le sous-sol à billard | La table de billard comme territoire sacré, les boules comme danger | 28 |

## Mondes « lieux et institutions »
| # | Piste | Le monde | % |
|---|---|---|---|
| L1 | La Tournée (catch régional des années 90) | Un ring posé chaque soir dans un gymnase ou une salle des fêtes. Tu montes de ville en ville, et le champion régional est sur son affiche | 55-75 |
| L2 | Le Faire (fête médiévale ou LARP) | Des gens ordinaires en costume, qui ne sortent jamais de leur rôle. L'assurance a interdit les vraies épées, alors ils se battent avec des objets. **C'est la seule piste qui justifie à la fois les persos médiévaux et les objets** | 9-10 |
| L3 | Château Takeshi (jeu télé japonais) | Une émission d'élimination, avec un décor par épisode | 30 |
| L4 | Petite délinquance façon Minions | Les casses minuscules sont un sport municipal, et le panneau des WANTED est le classement officiel | 30 |
| L5 | Kung-fu sur les toits | Des écoles de baston rivales ; les objets comme armes, du Jackie Chan pur | 25 |
| L6 | Concours de cuisine | Le sabotage est une épreuve officielle (et Chef Grizz existe déjà) | 20 |
| L7 | La guerre des haies | Un cul-de-sac en guerre froide ; les WANTED deviennent des avis d'infraction | 14-15 |
| L8 | La colonie de vacances | La guerre des couleurs n'a jamais fini ; une cabane = une bande de 3 | 12 |
| L9 | La baraque à baston de la fête foraine | Trois rounds contre le champion, avec une peluche géante à gagner ; les affiches de foire sont des WANTED | 12 |
| L10 | Le parking du stade | Des supporters entre les grils et les glacières ; la chaise pliante est le graal | 20 |
| L11 | Le road trip des aires d'autoroute | Une étape par chapitre ; les boss sont des bandits de grand chemin avec une prime | 15 |
| L12 | Le mall des années 90 | Les tribus du centre commercial ; au food court, le sol est de la lave | 10 |
| L13 | La cour de récré | Les cliques ; l'animateur est le surveillant qui commente au lieu de séparer | 15-25 |
| L14 | Le bureau infini | Des départements qui se disputent le budget à coups de fournitures | 15 |
| L15 | Le mini-golf | Les obstacles du parcours se sont syndiqués ; le boss du trou 18 | 7 |
| L16 | Le feu de camp | Chaque boss est une légende racontée la veille du combat | 12 |
| L17 | La coloc | Le voisin commente à travers le mur sans rien voir | 8 |

## Mondes « culture et systèmes »
| # | Piste | Le monde | % |
|---|---|---|---|
| C1 | Le Dossier 34-B | Une administration qui range la violence dans des formulaires : chaque combat est un litige tamponné | 6 |
| C2 | Le service des retours | Les colis perdus, réquisitionnés comme gladiateurs | 5 |
| C3 | Le monde en carton | Tout est bricolé par des mains invisibles ; une arène effondrée sert pour la maquette suivante | 10 |
| C4 | L'album à compléter | Chaque victoire colle une vignette, et les boss sont les vignettes brillantes | 8 |
| C5 | Les vivants et les revenants | On revient un peu plus osseux, avec une dent contre celui qui nous a éjecté (les squelettes existent déjà) | 10 |
| C6 | La confrérie du Grand Bro | La jauge BRO est le baromètre officiel du panache | 12 |
| C7 | La Ligue des beaux perdants | Perdre avec style est la culture : le K.O. salue le gagnant | 7 |
| C8 | Le boss a une vie | Les boss sont les tenanciers du titre, et c'est toi le détrousseur | 7 |

## Couches de ton (elles se posent sur n'importe quel monde)
| # | Couche | % |
|---|---|---|
| T1 | Le documentaire animalier : un naturaliste à la voix calme commente le chaos (il faudrait réenregistrer l'animateur) | 6-7 |
| T2 | Le télé-achat de 3 h du matin : « BUT WAIT, THERE'S MORE! », la fusion devient une offre groupée | 8 |
| T3 | Le JT local : le présentateur en direct du ring, la météo des caisses | 8 |
| T4 | La chaîne câblée de 3 h du matin : des gradins vides, un animateur qui y croit à mort | 9 |
| T5 | La météo des coups : chaque bagarre est un front orageux annoncé au bulletin | 5 |
| T6 | La vraie vie des objets : la poêle rêvait de pancakes, l'arsenal devient une pile de CV | 6 |
| T7 | Le syndicat des objets : un bot K.O. ne lâche pas sa poêle, la poêle résilie son contrat | 6 |
