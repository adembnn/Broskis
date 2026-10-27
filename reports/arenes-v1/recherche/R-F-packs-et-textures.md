# R-F · Packs et textures gratuits à importer en plus (gymnase + sous-sol clandestin)

Décision débloquée : quels packs et textures ajouter à ce qui est déjà téléchargé pour que les 2 arènes
(ch.1 gymnase 16 m, ch.2 sous-sol sans ring) aient un vrai niveau de détail. Recherche du 2026-10-27, rien téléchargé.
Légende : **[V]** vérifié par lecture de la page ou de l'API le 2026-10-27 · **[S]** supposé (à contrôler après téléchargement).

## 0. Déjà en place (ne pas refaire)
- [V] `tools/maps-blender/packs/` contient réellement **polyfork-school** (4,9 Mo) et **polyfork-stadium** (11 Mo).
- [V] Les dossiers `kaykit-furniture-bits`, `kaykit-prototype-bits`, `one-more-rep` existent mais sont **vides (0 octet)** : ils n'ont jamais été téléchargés. `INVENTAIRE.md` parle d'un « mur de compte » itch.io ; les pages itch répondent « Name your own price » avec un lien « No thanks, just take me to the downloads » [S : à tester dans le navigateur d'Adem, 2 minutes].
- [V] `public/assets/packs/` livre déjà KayKit restaurant (18), furniture (`shelf_A_big`), hexagon, Kenney Pirate.
- [V] Les arènes actuelles (`gym.glb`, `underground.glb`) n'utilisent **aucun modèle ni texture externe** : tout est en géométrie Blender. Le niveau de détail manquant vient donc surtout des textures et du petit décor (props), pas des murs.

## 1. Licences : ce qui est vérifié
| Source | Licence [V] | Redistribution des fichiers | Crédit |
|---|---|---|---|
| Poly Haven (textures, modèles) | CC0, page polyhaven.com/license | oui | non |
| ambientCG | CC0, docs.ambientcg.com/license : « You can include the raw files in your project, for example a video game » | oui | non |
| Kenney (tous les packs vérifiés) | CC0 sur chaque page | oui | non |
| Quaternius | CC0 (champ « License » de chaque pack) | oui | non |
| KayKit (Kay Lousberg, itch.io) | CC0, « no attribution required » | oui | non |
| The SideQuest Shop (niveau de base) | CC0 1.0 niveau gratuit seulement ; les « colourways » payants sont royalty-free sans redistribution | base oui | non |
| 3DTexel (niveau gratuit) | CC0 ; tout ce qui coûte des crédits = licence maison | gratuit oui | non |
| **Polyfork** | licence unique (maj août 2026) : usage commercial, pas de crédit, **« Your game can ship the models inside it; the files as standalone assets stay here »**. Interdit : re-téléverser les GLB (même modifiés) sur marketplace, pack, bibliothèque de modèles ou site de partage | **non** | non |
| Cenji « Urban & Street Props » | licence maison : commercial OK, modifier OK, pas de redistribution en pack | non | apprécié |
| PtDesigns Abandoned Junkyard | CC0 annoncé mais **modèles et textures générés par IA** (ChatGPT, dit sur la page) | oui | non |

Piège licence n°1 : le dépôt `adembnn/Broskis` est **public**. `tools/maps-blender/packs/` est bien dans `.gitignore` (ligne 65), mais un
`public/assets/arenas/gym.glb` commité qui contient de la géométrie Polyfork pourrait compter comme « redistribution » (dépôt public =
site de partage ?). Risque faible mais réel : soit demander une ligne écrite à Polyfork, soit ne commiter que des arènes dont les props Polyfork sont
remodelés/fusionnés puis cuits, soit garder `public/assets/arenas/` hors du dépôt public. À trancher par Adem.
Piège n°2 : Polyfork annonce « AI-native 3D assets made with code » et SideQuest déclare « AI Assisted (Code) » : les modèles sont générés par programme.
Si Adem refuse tout contenu généré par code/IA, remplacer par KayKit / Kenney / Quaternius (ci-dessous).

## 2. Modèles de décor : trouvailles utiles

### 2.1 Polyfork : kits supplémentaires (même matériau, même échelle que school/stadium = coût de cohérence nul)
Tous [V] (API polyfork.dev/api/kits, liste de pièces et triangles lue). Tous gratuits depuis le 2026-10-25, zip de kit avec compte gratuit.
| Kit (URL polyfork.dev/kit/…) | Pièces | Ce qui sert (triangles) | Pertinence |
|---|---|---|---|
| **skatepark-0922a9** | 60 | **Graffiti Wall Decal 920**, Spray Paint Can 548, Concrete Full Pipe Section 602, Plywood Grind Box 638, Skated Jersey Barrier 508, Concrete Skate Bump 380, Red Brick Bank 502, Abandoned Shopping Trolley 889, Wheel Scuff Decal 528, Portable Party Speaker 780, Protective Pad 648, Skate Hall Bay 1178, Vinyl Event Banner 559, Skatepark Floodlight Column 578 | **Sous-sol clandestin : très fort** (béton, graffiti, tags, rampes en contreplaqué comme décor cassable). Gymnase : bannières, pads, haut-parleur. Éviter les figurines de 3,5 à 5k triangles |
| **construction-site-9e40b0** | 62 | **Material Pallet 542**, Builder's Skip 328, Site Generator 772, Site Lighting Tower 942, Precast Concrete Stack 584, Rebar Assembly 892, Scaffold Material Stack 782, Scaffold Bay 762, Site Tool Vault 893, Builder's Dumpy Bag 660, Site Cabin 1056, Trench Plate 476, Crash Barrier Run 749, Site Hoarding Run 1004, Mesh Site Fence Run 1522, Steel Frame Bay 1578, Concrete Core Section 572 | Sous-sol : palettes, parpaings/blocs béton, projecteurs de chantier, groupe électrogène. À éviter : engins 2,5 à 3k, « Smoking Shelter » (règle ton sans tabac) |
| **roadside-americana-50d40c** | 60 | **Tyre Stack 2368**, Oil Can Rack 918, Hydraulic Car Lift 834, Service Bay Garage 1427, Soda Vending Machine 934, Ice Chest 788, Motel Neon Sign 914, Counter Stool 802, Air and Water Post 928 | Sous-sol « garage » : pneus, pont élévateur, étagère de bidons, enseigne néon. Tyre Stack est lourd |
| nyc-city-kit-fbca88 | 56 | Construction Dumpster 516, Wire Trash Basket 644, Fire Escape Section 588, Sidewalk Cellar Hatch 508, Manhole Cover 652, Rooftop AC Unit 640, Steam Stack 256 | Accès du sous-sol (trappe de cave, escalier de secours), ventilation. Faible gain sinon |
| office-794453, open-plan-b2ebd3, hospital-kit-2ebfcb, research-lab-9b9b5d | 57 à 63 | non détaillés [S] | Matelas, brancard, armoires, chaises : à ouvrir seulement si un manque apparaît |
Poids d'un kit : non publié [S] (les 2 kits déjà pris font 5 et 11 Mo pour 60 et 71 pièces : ordre de grandeur 5 à 12 Mo).

### 2.2 KayKit (Kay Lousberg) : même gradient-atlas 1024 que nos personnages
| Pack | URL | Contenu [V] | Poids free [V] | Pertinence |
|---|---|---|---|---|
| **Dungeon Pack** (ex-Remastered) | kaylousberg.itch.io/kaykit-dungeon-pack | **200 modèles** gratuits : murs, sols, escaliers, portes modulaires + coffres, **tonneaux, chaises, tables, caisses**, pièges, bannières | 31 Mo | Sous-sol : murs et escaliers modulaires, tonneaux, caisses, bancs. Style fantasy (torches, bannières médiévales) : trier, ne garder que le neutre |
| **Resource Bits** | kaylousberg.itch.io/resource-bits | 75+ modèles : **caisses, tonneaux, palettes**, lingots, bois, pierre (légende des images) | 8,1 Mo | Palettes, caisses, piles de bois : décor cassable du sous-sol |
| **Prototype Bits** | kaylousberg.itch.io/prototype-bits | 64+ : blocs, escaliers, cibles, portes, plateformes, **casiers (lockers), outils, établi, tonneaux** | 4,8 Mo | Casiers = vestiaire du gymnase ; établi = sous-sol |
| Furniture Bits | kaylousberg.itch.io/furniture-bits | 50+ : lits, canapés, tables, lampes, déco | 3,6 Mo | Matelas/lits, canapé d'attente du sous-sol |
| Halloween Bits (60+, 5,3 Mo) | …/halloween-bits | cimetière | | Hors sujet |
Tous : OBJ + FBX + glTF, « No generative AI was used » [V]. Ces URL répondent 403 à `curl` mais s'ouvrent via un navigateur [V via lecture de page].

### 2.3 The SideQuest Shop (itch.io, CC0 niveau gratuit, GLB + FBX, atlas 1024)
- **One More Rep** [V] : 21 props, 15 214 triangles, GLB+FBX, zip gratuit **519 ko**. Déclaré « AI Assisted (Code) ». Press, bancs, ballons, sacs de frappe, tapis de yoga : salle de muscu plus que gymnase de lycée, mais les tapis, medicine balls, fontaine à eau et seau de chalk servent.
- [V] existent aussi (CC0 niveau gratuit, comptes de props annoncés sur la page boutique) : League Night (bowling, 20), All Skate (roller rink, 17), Token Gesture (arcade, 17), No Diving (piscine municipale, 14). Un « laundromat » est cité dans la liste d'environnements [S : non ouvert]. Idée de lieu hors évident pour ch.2 : arrière-salle d'un bowling ou d'une laverie.

### 2.4 Kenney (CC0, GLB, atlas de couleurs minuscule, angulaire)
| Pack | URL | Fichiers [V] | Pertinence |
|---|---|---|---|
| **Factory Kit** v3.0 | kenney.nl/assets/factory-kit | 140, tags conveyor/industrial/warehouse/factory | Tuyaux, cuves, convoyeurs [S : liste exacte non lue] pour le sous-sol |
| **City Kit (Industrial)** v2.0 | kenney.nl/assets/city-kit-industrial | 40, tags factory/warehouse | Coque d'entrepôt, citernes [S] |
| Prototype Kit | kenney.nl/assets/prototype-kit | 145 | Blocs, murs, portes neutres |
| Retro Urban Kit | kenney.nl/assets/retro-urban-kit | 120 | Rue rétro, bennes, panneaux [S] |
| Modular Cave Kit | kenney.nl/assets/modular-cave-kit | 40 (2026) | Cave rocheuse : trop naturelle pour un sous-sol de parpaings |
Style plus simple que KayKit (pas de chanfrein doux) : à unifier par notre passe matériau toon (voir règles).

### 2.5 Quaternius (CC0, glTF/FBX/Blend)
- [V] **Downtown City MegaKit** (mai 2026, 315 modèles modulaires, « many building and street pieces », jeux de textures partagés, usure par couleurs de sommets) : ruelle, escalier de secours, bennes probables [S : liste exacte non lue]. 60 à 70 % gratuit.
- [V] Poly Pizza, modèles uniques Quaternius : **Pallet**, **Pallet Broken** (x2), **Cardboard Boxes**, **Crate**, **Barrel**, Package (poly.pizza/search/pallet, 108 résultats ; licence CC0 vérifiée sur le bundle Quaternius, pas sur chaque fiche).
- Zombie Apocalypse Kit (60), Cyberpunk Game Kit (71) : décor barricades/néons [S], style sombre.
- Il n'existe **pas** de pack Quaternius gymnase ni entrepôt dédié [V].

### 2.6 Autres modèles
| Nom | URL | Licence | Contenu | Verdict |
|---|---|---|---|---|
| Cenji Urban & Street Props | cenjiyt.itch.io/low-poly-urban-street-props-mega-pack-120-free-assets | maison (ambre), voir §1 | 120 GLB, dont 15 « Alley & Clutter », 15 Construction, 16 Signage ; zip 4 Mo ; publié le 2026-10-20 | Léger et récent, qualité inconnue [S]. À tester en second rideau |
| 3dmodelscc0 Free CC0 Industrial | 3dmodelscc0.itch.io/free-cc0-industrial-3d-models | CC0 [V] | 12 props : cable drum, car jack, boîtiers électriques, bonbonne de gaz, transpalette, chariot, baril, 2 baladeuses | **64 Mo** (.rar) : sans doute PBR réaliste [S], style incohérent, lourd |
| maxorbie Low Poly Industrial Props | maxorbie.itch.io/low-poly-industrial-props | **contradictoire** : texte « CC-BY 4.0 », étiquette itch « CC0 » | barils, cône, pneu, caisses, barricade, lampadaires ; 1,2 Mo | À éviter tant que la licence est ambiguë |
| PtDesigns Abandoned Junkyard | ptdesigns.itch.io/abandoned-junkyard | CC0 annoncé | 20 props rouillés PBR, **générés par IA** | Refuser (style réaliste + IA) |
| Poly Haven modèles | polyhaven.com/models | CC0 [V] | 521 modèles ; utiles : `steel_frame_shelves_01` 4348 tris, `old_tyre` 2880, `rollershutter_door` 1104, `painted_wooden_bench` 630, `barrel_03` 1473, `cement_bag` 844, `utility_box_01` 4404, `industrial_wall_lamp` 4446, `worn_metal_rack` 6372, `plastic_monobloc_chair_01` 3356, `SchoolChair_01` 5072, `WetFloorSign_01` 228, `propane_tank` 5238 | Scans photoréalistes à 1k-8k : géométrie bruitée, textures 2k+. Utilisables seulement si on jette la texture et applique notre toon ; `wooden_crate_01` 6576 trop lourd. À réserver à 3 ou 4 pièces « héros » |
| Sketchfab CC0 | ex. sketchfab.com/…/low-poly-wooden-crate-6958abcb… (828 tris, CC0 selon l'auteur) | par modèle | style hétérogène | Téléchargement avec compte ; pas de pack cohérent. Écarter |
| Grab3D, OpenGameArt « Bleachers » | | PBR lourd / CC-BY-SA | | Déjà écartés par R précédent |

## 3. Textures
### 3.1 Poly Haven (CC0, 869 textures [V] via api.polyhaven.com ; 1k/2k/4k/8k en jpg/png/exr)
Diffuse 1k : 0,35 à 1 Mo chacune [V] (rubber_tiles 351 Ko, concrete_block_wall 849 Ko, painted_concrete 995 Ko). Noms vérifiés (pages polyhaven.com/a/<nom> = HTTP 200) :
- Murs : **`concrete_block_wall`** (02, 03) = parpaings du sous-sol et du gymnase de lycée ; `painted_concrete` (02), `painted_plaster_wall`, `painted_brick`, `whitewashed_brick`, `peeling_painted_wall`, `painted_worn_brick`.
- Sols : **`rubber_tiles`**, `wood_floor_worn`, `old_wooden_floor_01..03`, `plank_flooring` (01 à 04), `hangar_concrete_floor`, `garage_floor`, `concrete_floor_painted`, `worn_concrete_floor`, `anti_skid_tiles`, `damaged_concrete_floor` (01 à 03).
- Métal : `worn_corrugated_iron`, `corrugated_iron` (02, 03), `metal_plate`, `rusty_metal` (02 à 05), `rusty_metal_grid`, `painted_metal_shutter`.
- Divers : `plywood`, `dirty_carpet`, `laminate_floor`, `linoleum_brown`.
Piège : ce sont des photos PBR (grain, saleté réaliste). Pour un look cartoon propre : passer en flou + postérisation (3 à 5 tons) au chargement ou à la cuisson, ou n'utiliser que la normal map comme relief. Sans cela, le contraste avec les props Polyfork/KayKit lisses est brutal.

### 3.2 ambientCG (CC0, 2037 matériaux + 127 décals [V] via ambientcg.com/api/v2)
- **GraffitiSet001** (« Graffiti Set 001 », type Atlas, tags marker/smear/stencil/tags/template ; ambientcg.com/a/GraffitiSet001, 1K-JPG = **3,4 Mo**, 2K = 7 Mo). Seul atlas graffiti d'ambientCG [V]. Style réaliste/stencil : bon comme base à reprendre en vecteur cartoon.
- **Décals « Leaking »** (39 : taches de ruissellement/humidité, ex. Leaking012A, 019C) : parfait pour saleté de sous-sol sur parpaings. Autres familles décals : RoadLines 69, ManholeCover 11, ChewingGum 2, Door 2, AsphaltDamage, TireTracks, PavingEdge. **Pas de décal graffiti ni affiche chez ambientCG** [V : les 127 décals comptés par famille].
- Matériaux utiles (ids vérifiés) : **`AcousticFoam003`** (panneaux acoustiques), `Rubber001..004` (sol de salle), `CorrugatedSteel005/006A/007A/007B/009`, `PaintedPlaster006/010/013..017`, `PaintedBricks004`, `Cork002..004` (panneau d'affichage), `Cardboard002`, `Chipboard004`, `Paper001..006` (affiches/flyers), `DiamondPlate006C..009`, `Carpet001..016`, `MetalWalkway013/014`, `OfficeCeiling001/002`, `SurfaceImperfections015` (rayures/empreintes, overlay de roughness).
- Même piège de réalisme que Poly Haven.

### 3.3 Textures peintes à la main (meilleur accord stylistique) [V : listées, non téléchargées]
- OpenGameArt « 8 handpainted style textures 2 » (rubberduck) : CC0, 8 textures 1024², béton/sol/marbre, avec normal/height/roughness. opengameart.org/content/8-handpainted-style-textures-2.
- OpenGameArt « Tileable Brick Ground Textures Set 1 » et « Set 2 » (Cethiel) : CC0, 4 textures 512² chacune, peintes à la main, normal maps. opengameart.org/content/tileable-bricks-ground-textures-set-1 (et -set-2).
- OpenGameArt « Tileable Brick Floor Textures » (nublet) : CC0, 256². Trop petit pour un gros plan, ok en carrelage de vestiaire.
- Aucun sol de gymnase peint CC0 trouvé [V : recherche faite] : le parquet du court est à peindre nous-mêmes (déjà prévu, 2 triangles + décal).

### 3.4 Décals, graffiti, affiches
- **3DTexel** (3dtexel.com/decals) : 286 décals CC0 gratuits avec canal alpha, 4K TGA, auteur Lucas Anton Gomez ; graffiti, fissures, impacts, taches. Compte gratuit requis. Style « Realistic » [V] : trop photoréaliste pour BROSKIS. Utile comme masque de salissure, pas comme graffiti final.
- **texture.ninja** : 5 101 fichiers annoncés « Public domain · CC0 » (graffiti 30, signs 241, concrete 202, brick 136, cracks 248, rust 294, paint 526) [V : page lue]. Provenance (photos) non documentée : traiter la licence comme [S] avant usage large.
- Textures de papier grunge (texturelabs.org « free for commercial use », resourceboy « 100+ Free Torn Paper PNG ») : licence maison, redistribution des fichiers à lire avant [S].
- **Affiches** : aucune source CC0 d'affiches blanches utilisables telles quelles. Les affiches de Nigel (« Tuesday Night Territory », ton de BROSKIS) doivent être **faites par nous** (planches + typo). Sources d'inspiration légales : Smithsonian Open Access (CC0 [V], si.edu/openaccess), Library of Congress (affiches de boxe de domaine public, ex. loc.getarchive.net/topics/boxers, statut à vérifier pièce par pièce [S]). Les utiliser comme références, pas comme textures de jeu (rendu vintage ≠ toon propre).

## 4. Pièges (résumé)
1. **Redistribution Polyfork** vs dépôt public (§1). Garder `packs/` ignoré, trancher pour `public/assets/arenas/`.
2. **Style incohérent** : trois familles (KayKit atlas doux, Polyfork facetté, Kenney angulaire) + photos PBR. Sans passe d'unification (matériau toon + palette `tokens.js` + normales recalculées), le résultat est un patchwork. Les textures photo sont le pire contraste : postériser ou ne prendre que la normale.
3. **Poids** : zips gratuits KayKit Dungeon 31 Mo ; Poly Haven 8K inutilisable sur Galaxy A55 ; un sol 4K = ~20 Mo VRAM avant compression. Viser 512 ou 1024 par texture, WebP puis KTX2. Ne pas importer un pack entier : trier à la main 20 à 40 pièces par arène.
4. **Triangles** : budget gymnase ~60k tris. Pièces trop lourdes repérées : Polyfork Equipment Rack 6 830, figurines 3,5 à 5k, Tyre Stack 2 368, engins de chantier 2,5 à 3k, Poly Haven `wooden_crate_01` 6 576. Les caisses/palettes qui se brisent en jeu doivent rester sous ~600 tris.
5. **IA/code** : Polyfork et SideQuest sont générés par programme (déclaré). PtDesigns est généré par IA (à refuser). KayKit, Kenney, Quaternius, Poly Haven, ambientCG sont faits à la main.
6. **Ton** (fiche #10) : pas d'alcool ni tabac. Écarter Polyfork « Smoking Shelter » ; les distributeurs de soda sont ok, les bars/tavernes du KayKit Dungeon (EXTRA) sont à exclure.
7. Pages itch.io : 403 à `curl`, lisibles au navigateur ; le téléchargement sans paiement existe [V pour NYOP], le mur de compte signalé dans INVENTAIRE.md est [S].
8. **Atlas partagés** : chaque pack KayKit/SideQuest a son propre atlas 1024 : on aura 4 à 5 matériaux, donc ~5 appels de dessin statiques. Rester sous 30 reste facile, mais fusionner par atlas.

## Téléchargements recommandés (10 max, ordre de priorité)
| # | À télécharger | Pour quoi (gain visuel attendu) | Poids [V ou ~] |
|---|---|---|---|
| 1 | **Polyfork kit Skatepark** (skatepark-0922a9, 60 pièces) | Sous-sol : béton, tuyau, graffiti, rampes, bidons de peinture ; plus gros gain de caractère pour le ch.2, zéro coût de cohérence | ~5 à 12 Mo [S] |
| 2 | **Polyfork kit Construction Site** (construction-site-9e40b0) | Palettes, parpaings, projecteurs, groupe, échafaudage, benne : « vrai » sous-sol/entrepôt | ~5 à 12 Mo [S] |
| 3 | **Poly Haven textures 1k** : concrete_block_wall, painted_concrete, rubber_tiles, wood_floor_worn, hangar_concrete_floor, worn_corrugated_iron, plywood, anti_skid_tiles | Murs de parpaings et sols : le plus gros saut de détail pour les 2 arènes (à postériser) | ~0,35 à 1 Mo chaque diffuse [V] |
| 4 | **ambientCG** : GraffitiSet001 (1K) + Leaking012A/013A/017B/019C + AcousticFoam003 + Rubber004 + CorrugatedSteel007A + Cork003 + Paper001 | Saleté de sous-sol, panneaux acoustiques et sol caoutchouc du gymnase, base de graffiti | GraffitiSet001 3,4 Mo [V], le reste < 1 Mo/pièce [S] |
| 5 | **KayKit Dungeon Pack** (free, 200 modèles) | Murs/escaliers modulaires, tonneaux, caisses, tables, bancs, même look que nos persos | 31 Mo [V] |
| 6 | **KayKit Prototype Bits** + **Furniture Bits** (déjà planifiés, dossiers vides) | Casiers, établi, matelas/lits, canapé ; vestiaire du gymnase | 4,8 + 3,6 Mo [V] |
| 7 | **KayKit Resource Bits** | Palettes, caisses, piles de bois = décor cassable du sous-sol | 8,1 Mo [V] |
| 8 | **One More Rep** (zip gratuit) | Tapis, ballons, seau de chalk, fontaine à eau pour le gymnase | 519 ko [V] |
| 9 | **OpenGameArt textures peintes** : « 8 handpainted style textures 2 » + « Tileable Brick Ground Textures Set 1 et 2 » | Seule option de textures déjà dans le style cartoon ; test A/B contre les photos postérisées | < 5 Mo [S] |
| 10 | **Polyfork kit Roadside Americana** (pneus, pont élévateur, étagère à bidons, distributeur) ou, si on veut un second style, **Kenney Factory Kit** (tuyaux/cuves) | Coin garage du sous-sol ; tuyaux et ventilation | Roadside ~5 à 12 Mo [S] ; Kenney non publié [S] |
Réserve (ne pas télécharger avant besoin) : Cenji Urban mega pack (4 Mo, licence ambre), Quaternius Downtown City MegaKit + Poly Pizza Pallet/Cardboard Boxes/Crate/Barrel, SideQuest League Night (bowling).

## Règles applicables à BROSKIS
1. **Un seul tri** : on prend 20 à 40 pièces par arène dans chaque pack, jamais le pack entier. Chaque pièce garde son nom d'origine et son pack dans `tools/maps-blender/ASSETS.md`.
2. **Passe d'unification obligatoire** avant tout import dans une arène : tous les matériaux sources sont jetés, remplacés par le matériau toon et la palette de `src/art/tokens.js` ; normales recalculées ; atlas fusionnés par pack. Sans cette passe, mélanger Polyfork + KayKit + Kenney est interdit.
3. **Textures photo** (Poly Haven, ambientCG, 3DTexel, texture.ninja) : passées en flou + 3 à 5 tons avant usage, ou normal map seule. Taille max 1024 (512 pour les props), WebP puis KTX2 dans un 2ᵉ temps. Jamais de 4K/8K dans le jeu.
4. **Budget** : gymnase ≤ 60k triangles, ≤ 30 appels de dessin ; pièce physique qui casse ≤ 600 triangles ; refuser toute pièce > 1 500 sauf héros (≤ 5 par arène).
5. **Licences** : CC0 d'abord. Polyfork accepté (« le jeu peut embarquer les modèles ») mais **aucun GLB Polyfork brut ou modifié dans le dépôt public** ; sauvegarder `polyfork.dev/licensing` en PDF à côté du pack. Licences maison (Cenji, ambre) : message écrit à l'auteur ou renoncer. Rejeter les licences contradictoires (maxorbie) et le contenu généré par IA (PtDesigns).
6. **Ton et âge** (13+) : retirer tout objet alcool/tabac (cendrier, bar, tavernes KayKit EXTRA, abri fumeurs Polyfork) ; pas de marques, pas de texte lisible réel.
7. **Affiches, tags, bannières de Nigel** : dessinés par nous (vecteur, palette ink/kraft/paper/red/blue/yellow du gymnase). Les décals photo ne servent que de masque de saleté.
8. **Pièces à physique** (`phys_/break_/move_`) : uniquement des props simples ; les modules de murs, sols et gradins restent `static_` et sont fusionnés.
9. **Avant de télécharger un pack payant « name your own price »** : prendre le fichier « Free » uniquement, jamais « Extra » ni « Source ». Aucun paiement sans accord d'Adem.
10. **Vérifier au 1er import** : glTF réellement présent (One More Rep, SideQuest : GLB annoncé), échelle en mètres, origine au sol, et compter les triangles réels avec `tools/maps-blender/` avant d'inscrire la pièce dans une arène.
