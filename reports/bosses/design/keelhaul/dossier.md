# Captain Keelhaul · dossier de conception (fiche #16, boss du chapitre 2)

Décision débloquée : quelle silhouette et quel corps de travail pour Keelhaul, avant tout modèle final. Rien de visuel n'est retenu tant qu'Adem n'a pas choisi. Planches : `planche-ABC.png` (3 directions, alignement, téléphone) et `planche-C-developpement.png` (direction recommandée). Scripts : `tools/bosses/concept_keelhaul.py` (Blender), `tools/bosses/planche_keelhaul.py` (assemblage).

## 1. Intention et fantasme
- **En une phrase :** le propriétaire d'une salle des fêtes qui se prend pour un vaisseau de ligne, et qui vient à la piscine avec son bateau sur le dos et ses nappes sous le bras.
- **Pourquoi il fait peur :** il fait 2,3 fois ta hauteur, il **est** un navire (une coque à la taille, une proue pointée sur toi), et chaque attaque te ramène vers lui : la nappe te fait glisser jusqu'à ses pieds, la rame balaie, la proue enfonce.
- **Pourquoi il fait rire :** tout est en papier mâché, en nappe et en rideau ; sa figure de proue est un buste doré **de lui-même** ; son perroquet est monté sur un ressort avec l'étiquette du prix ; il prend tout ça au sérieux depuis vingt ans. On rit du costume et de l'aplomb, jamais du corps (règle #10).
- **Place dans le lore :** Nigel loue la piscine municipale vidée pour un combat clandestin (contrat : « now you lose to the CAPTAIN »). Keelhaul refuse de se battre ailleurs que sur son pont : il étale au fond du bol **le pont** (voir §1 bis). Affiche : « THE CAPTAIN DEFENDS HIS DECK » (le lore disait HALL ; à la piscine il défend son pont), ton nom enfin bien écrit.
- **Écart au lore assumé :** le lore avait 3 phases avec deux matelots ; le brief impose 2 phases et un boss seul. Les matelots disparaissent ; la proue arrive à la phase 2 (sous 50 %).

### 1 bis. Le coup de la nappe à la piscine : la nappe-pont (tranché)
- **Ce que c'est :** les 40 nappes à carreaux rouges et crème du Jolly Roger, cousues bout à bout par Keelhaul (« a captain fights on HIS deck »), posées sur le fond du bol, du petit bain jusqu'au pied du grand bain.
- **Pourquoi pas la bâche d'hivernage :** elle est à la mairie, pas à lui ; elle est bleue sur un carrelage bleu (illisible) ; elle ne rime pas avec son costume. Le damier rouge et crème sur faïence bleu pâle se lit depuis la caméra (`C_telephone.png`), et sa cape est le coin coupé de la même nappe : le joueur relie l'arme et l'homme sans texte.
- **La pente fait le jeu :** il se poste au grand bain, sur le carrelage nu, l'ourlet en main. Quand il tire, tout ce qui est debout sur la nappe glisse **vers lui et vers le bas** : toi, les objets au sol. Sauter au bon moment t'en dispense.
- **Après :** la nappe lui retombe dessus (fenêtre d'étourdissement « tangled »), puis il la relance d'un geste de magicien : elle se repose à plat (0,6 s, sans danger).

## 2. Présence
- **Hauteur mesurée dans Blender** (`_rendus/mesures.json`, chapeau compris, rame et plumet exclus) : C 5,39 unités KayKit, héros (gabarit KayKit) 2,24 : **2,40 ×** (A 2,24 ×, B 2,48 ×). En jeu, avec `fighterScale` 0,7 : 3,8 m contre 1,6 m. Coque : 6,0 unités de la proue à la poupe (2,2 × la largeur d'épaules), 3,2 de large.
- **À l'écran (téléphone 915×412, boss à 6 m) :** caméra actuelle, il occupe ~38 % de la hauteur d'écran et le héros ~24 % ; caméra boss proposée, ~32 % et ~19 % (mesuré à l'oeil sur `C_telephone*.png`, à refaire en jeu).
- **Lecture à 60 px (téléphone, de loin) :** un trapèze horizontal (la coque) surmonté d'un triangle (le tricorne). De profil, un bateau entier avec un homme pour mât (silhouette de profil, planche C). Aucune autre silhouette du jeu ne lui ressemble (Gary = une boule).
- **Lecture à 110 px (distance de combat) :** la rame jaune en diagonale, les épaulettes à franges, la bosse du perroquet, la barbe orange, l'oeil unique sous le sourcil, la proue qui pointe vers toi.
- **De dos :** le carré à damier de la cape, le lampion orange au bout de son mât à la poupe (il luit), le catogan noué d'une serviette.
- **Langage de formes :** trapèzes et rectangles (coque, torse en V) = la masse ; triangles (tricorne, proue, fanions) = la menace, **toujours pointés vers le joueur** ; cercles seulement en petit (hublots-assiettes, boules de bingo, médailles) = le comique.

## 3. Anatomie et costume (direction C)
Matériaux de salle des fêtes : papier mâché peint sur journal, velours de rideau de scène **prune** (pas rouge : la nappe et le sweat du héros sont rouges), nappes à carreaux, napperons, vaisselle, quincaillerie de tringle.

**Inventaire (44 détails)**
1. Tricorne en papier mâché peint bleu marine ; le journal perce par plaques (texte visible).
2. Galon doré en corde de tringle sur tout le bord du tricorne.
3. Emblème : une assiette en carton au bord festonné, percée de deux yeux = la tête de mort.
4. Fourchette et couteau croisés derrière, plus longs que l'assiette = les tibias.
5. Plumet : un plumeau teint rose et turquoise, manche en bois visible.
6. Mèches rousses qui débordent sous le chapeau.
7. Catogan roux noué d'une serviette de table à carreaux.
8. Bandeau sur l'oeil gauche : un grand napperon de papier, 14 festons de dentelle, cercle rose au centre.
9. Lanière du bandeau noire, qui marque la tête.
10. Oeil droit grand ouvert (×1,5 après critique), pupille + reflet ; paupière supérieure lourde (défi).
11. Sourcils énormes en V, un ton plus sombres que la barbe, mobiles (os dédiés).
12. Nez rond désaturé vers la peau (pas de nez de Père Noël).
13. Moustache en guidon, bouts recourbés vers le haut.
14. Barbe en bêche, pointe sous le menton.
15. Deux tresses de barbe, chacune terminée par une **boule de bingo** (rouge B, bleue N) : le bingo du mercredi.
16. Boucle d'oreille : un anneau doré de tringle à rideau.
17. Dents carrées visibles quand il crie.
18. Col relevé en velours plus sombre.
19. Jabot de trois napperons empilés, dentelle crème.
20. Chemise crème qui bâille entre les pans.
21. Redingote en velours prune de rideau de scène, plis d'épaule.
22. Deux galons dorés verticaux le long de l'ouverture.
23. Deux rangées de quatre boutons = des boutons de placard en laiton.
24. Épaulettes dorées, franges en cordelière de rideau (13 brins, extrémités en perle).
25. Trois médailles = des boules de bingo sur rubans (rouge, bleu, vert).
26. Rosette « BEST HALL '99 » à deux pans.
27. Manches retroussées en revers de nappe à carreaux.
28. Bord doré des revers + dentelle de napperon au poignet.
29. Gants de cuir fauve, gros poings, phalanges marquées.
30. Bretelles en corde dorée qui tiennent la coque (devant, épaule, dos).
31. Coque en papier mâché peint façon bois, 2,2 × la largeur d'épaules, lignes de bordé peintes à la main.
32. Bande crème le long de la coque, plat-bord plus clair.
33. Ligne de pont relevée à la proue et à la poupe (sheer).
34. Hublots = des assiettes en carton à bord festonné, centre bleu peint (4 par côté).
35. Canons = des rouleaux d'essuie-tout gris, bouchon peint (2 par côté).
36. Rustines de journal + ruban de masquage en croix sur les flancs.
37. Lettrage peint « JOLLY ROGER » sur les deux flancs.
38. Proue : tout l'avant de la coque, détachable (c'est le bélier de la phase 2), qui dépasse de 2 unités devant le ventre.
39. Figure de proue : un buste doré de **lui-même** grand comme 60 % de sa tête (tricorne, barbe, sourcils en V, bandeau), tourné vers le joueur.
40. Beaupré en manche à balai sous le buste, pommeau doré, cordage avec 3 fanions de fête.
41. Poupe : lampion orange sur un mât (masque d'émission) + petit drapeau à carreaux.
42. Louche accrochée au flanc droit (objet de la salle).
43. Cape = un coin de la nappe-pont, **tache de sauce** brune (annonce la Gravy Boat).
44. Perroquet Polly en papier mâché vert sur un ressort, ailes turquoise, étiquette de prix grande comme sa tête ; bas rayés rouge et crème ; bottes à revers, boucles dorées, semelles épaisses ; rame en mousse jaune (frite de piscine) à pale orange, guipée de ruban de masquage.

**Palette (rampes décalées en teinte, aucun noir : le grade du jeu pousse vers le rose et écrase les sombres)**

| Matière | Clair | Moyen (albédo) | Ombre |
|---|---|---|---|
| Velours rideau prune | #B0507E (vers le rose) | #8A3263 | #5E2350 (vers le violet) |
| Or (galons, franges) | #F6D36B | #E8B23A | #C47F3A |
| Coque peinte | #DDA66A | #B5733F | #8E5A4A (brun violacé) |
| Tricorne marine | #6F8FB8 | #4A6890 | #3E4F7A |
| Barbe | #E8823F | #D2662E | #A9472A (sourcils) |
| Peau | #F4BE96 | #EBA57D | #CC7A6E (nez #E99A7E) |
| Nappe | rouge #DB4A3E, crème #F4E7CE | | |
| Accents | rame #F6C744 / #F08A3A, perroquet #58B062, plumet #F09AB8 + #4DBFB4 | | |

Plus sombre autorisé hors pupille : #5E2350 (ombre du prune). **Un rôle par couleur** : rouge = héros et nappe-pont, prune = Keelhaul, or = ce qui est à lui (figure de proue, galons), jaune-orange = la rame (son arme de phase 1). À figer dans `src/art/tokens.js` avant le modèle final. Le loader du jeu éclaircit les couleurs (`l × 1,5 + 0,25`, `src/scene/fighters/loader.ts:75`) : le modèle final passe par une **texture** d'albédo, comme les persos KayKit.

**Plan de texture (2048, une seule planche, peinte à la main)** : damier peint (pas procédural) pour cape et revers ; journal avec lignes de texte pour tricorne, coque, proue ; bordé peint ; reflets de velours en bandes ; galons et boutons ; visage peint (iris, joues, contour du napperon). **Masque d'émission** (même UV) : lampion, bouches des canons (alerte de la bordée), reflet de l'oeil, figure de proue en phase 2 (lueur de rage), pupille du perroquet.

## 4. Plan de rig
Base : Rig_Medium (41 os) **mis à l'échelle 2,3** et recalé (épaules à ±1,4, bassin à 1,45) ; les clips du pack servent pour bras et tronc. Os ajoutés (28) :

| Os | Parent | Rôle |
|---|---|---|
| jaw | head | bouche, moustache, barbe |
| beard, beard.tip | jaw | ressort de la barbe |
| braid.l.01-02, braid.r.01-02 | beard | tresses + boules de bingo (rebond) |
| brow.l, brow.r | head | sourcils (rotation + translation) |
| lid.r | head | paupière de l'oeil visible |
| patch | head | bandeau (se soulève de surprise) |
| hat | head | tricorne (retard, peut glisser sur les yeux) |
| plume.01-02 | hat | plumeau (ressort) |
| ponytail | head | catogan |
| parrot.spring, parrot.head | chest | ressort + tête de Polly |
| fringe.l.01-02, fringe.r.01-02 | upperarm.l / .r | franges d'épaulette |
| cape.01-04 | chest | chaîne de la cape |
| hull | hips | coque (roulis en retard, opposé au bassin) |
| prow | hull | proue détachable (phase 2 : contrainte vers handslot.r) |
| lantern | hull | balancier du lampion |
| oar | handslot.r | rame (accessoire) |

Shape keys (tête seule, 9) : `blink_r`, `squint_r`, `eye_wide`, `mouth_grin`, `mouth_yell` (O), `mouth_frown`, `cheeks_puff`, `nose_scrunch`, `teeth_clench`.

## 5. Bible d'animation
Durées à 30 i/s. A = anticipation, I = impact, R = récupération. Chaque attaque : **une alerte à la fois, ≥ 0,9 s**, lisible à la forme ET au son, puis une fenêtre d'étourdissement (le boss prend le double).

| Clip | Durée | Boucle | But de jeu | Poses clés | Alerte |
|---|---|---|---|---|---|
| `idle_calm` | 2,4 s | oui | attendre | ventre qui respire, coque qui roule ±3°, il se lisse la moustache | — |
| `idle_taunt` | 3,0 s | non | provoquer après ton échec | il tape sur la coque, désigne la nappe avec la rame | — |
| `walk` | 1,1 s | oui | rapprochement | démarche de marin : roulis ±6°, pas larges | — |
| `run` | 0,7 s | oui | poursuite | il « rame » dans le vide, coque qui tangue | — |
| `atk_tablecloth` | 1,1 + 0,25 + 0,5 s | non | **coup de la nappe**, se contre en sautant | A : talons sur le carrelage, accroupi, poings sur l'ourlet, cri « ALL HANDS! » ; I : il se jette en arrière, bras au-dessus de la tête, la nappe fouette ; R : la nappe retombe sur lui | au sol : l'ourlet se soulève, les plis de tension convergent vers lui, le damier rampe vers lui ; cloche de navire ×2 |
| `stun_tangled` | 1,8 s | non | fenêtre | il se débat sous la nappe, seule la plume dépasse | — |
| `cloth_reset` | 0,6 s | non | remettre la nappe | geste de magicien, la nappe se repose | — |
| `atk_row_ram` | 1,0 + 0,8-1,6 + 0,3 s | non | charge à la rame, se pare ou se saute | A : rame levée au-dessus de la tête, pied qui gratte ; course en ramant ; I : balayage horizontal à hauteur de hanche | au sol : arc d'écume blanche de 120° devant lui (zone du balayage) |
| `stun_dizzy_sit` | 1,6 s | non | fenêtre | trop tourné, il s'assoit sur sa propre coque, Polly tourne | — |
| `atk_broadside` | 0,3 + 1,0 + 0,6 s | non | bordée de 3 boules de bingo (parables : RETURN TO SENDER) | il se met de flanc, allume la mèche ; 3 coups de canon | bouches des canons qui rougissent (émission) + 3 cercles pointillés au sol |
| `stun_hat_eyes` | 1,5 s | non | fenêtre si une boule renvoyée le touche | le tricorne lui tombe sur les yeux, il tâtonne | — |
| `hit_light` | 0,35 s | non | coup reçu | buste en arrière, sourcils levés, coque qui vibre | — |
| `hit_heavy` | 0,7 s | non | gros coup | il recule d'un pas, chapeau qui saute et retombe | — |
| `hit_stunned` | 0,4 s | non | coup pendant une fenêtre | grimace exagérée, fanions qui s'envolent | — |
| `parried` | 0,8 s | non | parade subie | il part en arrière en moulinant des bras, Polly se plie sur son ressort | — |
| `phase_transition` | 3,2 s | non | passage sous 50 % (invulnérable) | il pose la rame, agrippe la proue, l'arrache dans un nuage de journal, la brandit : « ABANDON SHIP? NEVER! » | plein écran : Nigel coupe le son, cloche ×3 |
| `idle_p2`, `run_p2` | 2,0 / 0,7 s | oui | phase 2 | proue tenue à deux mains, tête baissée | — |
| `atk_ram` | 1,2 + charge + 0,4 s | non | bélier, s'esquive de côté | A : il gratte le carrelage comme un taureau ; charge en ligne droite | au sol : la nappe se fronce en couloir droit devant lui |
| `stun_stuck` | 2,0 s | non | fenêtre | la figure de proue plantée dans le mur, il tire pour la décoincer | — |
| `atk_double_yank` | 1,1 + 0,9 s | non | deux coups de nappe à la suite | idem `atk_tablecloth`, la 2ᵉ alerte plus courte (0,9 s) | idem |
| `atk_figure_slam` | 1,0 + 0,3 + 0,5 s | non | onde de choc, se saute | proue levée, abattue au sol | anneau de plis qui part de l'impact |
| `ko` | 2,8 s | non | K.O. | « going down with the ship » : salut militaire, raide comme un mât, il bascule en arrière ; le chapeau retombe en dernier sur son visage ; la saucière roule hors de la coque | — |
| `entrance` | 5,5 s | non | révélation après l'affiche | silhouette noire au grand bain, le lampion s'allume, il remonte la pente comme on sort de la mer, salut | — |
| `victory_hornpipe` | 1,6 s | oui | il a gagné | gigue de marin, bras croisés, Polly crie « BOOKED TO LOSE! » | — |
| visage | — | — | sur tous les clips | clignement toutes les 3 à 5 s, `mouth_yell` sur chaque cri, `squint_r` à l'anticipation | — |

**Mouvement secondaire** (ressorts calculés dans le jeu, pas cuits dans les clips) : cape 4 os, retard 0,12 s, amorti 0,6 ; franges 2 os, rebond vif ; plumet 2 os, le plus souple (premier à bouger) ; Polly : 1 os + dépassement 30 %, revient en 0,4 s ; tresses : pendule avec les boules comme masse ; coque : roulis opposé au bassin, retard 0,08 s ; lampion : pendule lent. Règle : le secondaire ne doit jamais masquer une alerte (la plume et la cape s'écartent de la proue pendant `atk_ram`).

## 6. Phase 2 (sous 50 %)
- **Avant la transition, la vie se voit sur lui** (idée du directeur artistique) : à chaque palier de dégâts, la peinture « bois » de la coque s'écaille par plaques et montre le journal ; à 50 %, on lit le gros titre « LOCAL HALL OWNER SAYS HE'S A REAL CAPTAIN ». C'est un masque de texture (albédo peint en 3 états), pas de géométrie en plus.
- **Visuel :** la proue arrachée (tout l'avant de la coque, coupé net, lambeaux de journal, carton brut, on voit ses bas rayés) ; il porte la proue comme un bélier, la figure de proue dorée devant ; tricorne de travers de 15° ; un bouton sauté, le jabot déchiré ; la cape déchirée d'un coin ; sourcils bas en permanence ; la figure de proue luit (émission) ; la rame passe dans le dos comme un mât.
- **Physique :** vitesse +15 % ; boîte de collision prolongée de 1,3 m devant (la proue) ; mêmes fenêtres d'étourdissement, sauf `stun_stuck` (2 s) qui récompense l'esquive latérale.
- **Rythme :** ram → double yank → figure slam, puis boucle avec un ram de plus si sous 20 %.

## 7. L'arme gagnée : The Gravy Boat
- **Objet :** une saucière en faïence crème, liseré rouge, ancre peinte ; un cure-dent planté dedans porte une voile en serviette à carreaux (c'est littéralement un bateau). Sauce brune qui déborde (anim : goutte qui perle).
- **Récit :** c'était la cargaison de sa coque ; à son K.O. elle roule hors de la poupe (règle 6 : l'arme du boss tombe).
- **Jeu :** objet lancé ; à l'impact, une flaque glissante de 2,5 m pendant 5 s ; chargé : flaque de 4 m. Les bots qui marchent dessus glissent et peuvent se percuter.
- **3D :** ~600 triangles, nœud `grip` sur l'anse, albédo clair (faïence) pour ne pas noircir en jeu.
- **Nigel :** « The GRAVY BOAT! Smallest ship in the Navy. Crew of NONE. » (lore).

## 8. Répliques (anglais)
- Nigel, entrée : « From the Jolly Roger Banquet Hall, Port Gullet... twenty years in the same pants... CAPTAIN KEELHAAAUL! »
- Keelhaul, entrée : « Permission to come aboard? DENIED! »
- Nappe : « ALL HANDS! » · Bordée : « BINGO! » · Bélier : « RAMMING SPEED! »
- Transition : « ABANDON SHIP? NEVER! » · Nigel : « He took off the FRONT of his BOAT, folks! »
- K.O. : « Tell the... wedding party... the hall is... booked... » · Polly, victoire : « BOOKED TO LOSE! »

## 9. Budget technique (modèle final)
- **≤ 25 000 triangles** (estimation) : torse et redingote 5 000, tête, barbe et visage 3 500, tricorne et plumet 2 000, coque 4 000, proue et figure 1 500, bras et gants 2 500, jambes et bottes 2 000, cape 1 000, Polly 800, détails 2 500 → ~24 800. Franges en prismes à 3 faces, pas en cylindres.
- **2 matériaux** : opaque (atlas 2048 + masque d'émission) et double face (cape, fanions, plumet, voile de la saucière).
- **Draw calls :** corps (1), tête à morphs (2), double face (3), proue détachable (4), rame (5) = 5 ; avec un seul contour en coque inversée → 10. **Dépasse 8** : il faut un chemin de chargement « boss » (voir §11).

## 10. Critique du directeur artistique (sous-agent, 2026-10-27) et suites
- Verdict : C est la bonne idée (« il est un navire » relie costume, phase 2 et arme), B a la meilleure silhouette, A se lit comme un bouclier.
- **Corrigé dans ces rendus :** velours prune (fin du rouge sur rouge) ; coque 2 × plus longue qui sort de la silhouette, proue détachable de 2 unités ; figure de proue × 2,5 ; oeil × 1,5, sourcils plus sombres, nez désaturé ; assiette festonnée et couverts plus longs, napperon × 2, étiquette du perroquet × 2 ; pose de garde (pieds plus écartés, buste penché) ; silhouette de profil ajoutée.
- **Pas encore fait :** la rame plantée en diagonale devant lui (elle reste tenue sur le côté), les plaques de journal lisibles en lignes de texte sur la coque (encore des taches), le visage plus inquiétant en phase 1 (sourcils plus bas, bouche serrée). Les festons de l'assiette et du napperon peuvent se lire « engrenage » en gros plan : à peindre en texture plutôt qu'en sphères.

## 11. Risques et inconnues
1. **Coques vinyle du loader :** `toonify` ajoute 3 coques par mesh (`loader.ts:105`) → 4 appels par mesh. Un boss à 5 meshes ferait 20 appels. Il faut une option « boss » (un seul contour, pas de coques) dans #22.
2. **Teinte d'équipe :** tout mesh nommé `*_Body` prend la couleur du joueur (`loader.ts:68`). Ne jamais nommer un mesh du boss `Keelhaul_Body`.
3. **Caméra :** à 6 m avec la caméra actuelle, son chapeau touche le haut de l'écran (`C_telephone.png`). Proposition : caméra boss à 8,5 m, 4,6 m de haut, visée à 50 % (`C_telephone_camboss.png`). À valider en jeu.
4. **La nappe est un système d'arène** (#13) : surface qui transmet une vitesse aux corps debout, visuel animé (vagues de sommets + défilement du damier). À coder avec la piscine, pas dans le boss.
5. **Coque et jambes :** les clips KayKit de course font sortir les genoux ; il faut une coque ouverte en bas, assez large (rayon 1,3), et des clips de course faits pour lui.
6. **Clips sur mesure :** ~20 clips à créer (le pack n'a ni « tirer une nappe » ni « bélier »). C'est le plus gros poste du boss.
7. **Fenêtre de saut :** le coup de la nappe se contre en étant en l'air à l'instant du tir ; la largeur (±0,25 s ?) se règle au playtest, pas sur le papier.
8. **Ressorts :** le moteur n'a pas encore de mouvement secondaire ; ~15 ressorts sur un seul personnage à mesurer sur Galaxy A55.
9. **Couleurs :** le rouge sert au héros et à la nappe-pont ; sur le damier, le héros se fond (`C_telephone_camboss.png`). Un liseré ou une ombre portée plus dure sous le héros est à prévoir côté arène (#13).
10. **Lecture « bateau » selon l'angle :** de face (la vue de combat la plus fréquente), la proue est raccourcie ; la figure de proue tournée vers le joueur porte la lecture. À vérifier en jeu, pas seulement en trois-quarts de planche.
11. **Kit pirate générique :** tricorne, perroquet, bandeau, barbe rousse = le pirate par défaut. Ce qui le rend unique (assiette, napperon, coque en journal, figure de proue de lui-même) doit se lire à 110 px : c'est un critère d'acceptation du modèle final, pas une finition.
12. **Inconnues :** le finaliste du chapitre 2 (Keelhaul ou Rink Rat Rhonda) n'est pas choisi ; le corps du héros (fille ou garçon) ne change rien ici ; les voix passent par Gradium avec l'accord d'Adem ; ces blocages sont des concepts, pas le modèle final (pas de texture peinte, proportions sur un squelette d'empties, pas encore sur le Rig_Medium).
