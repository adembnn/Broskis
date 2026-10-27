# Gary the Muskrat · dossier de conception du boss (fiche #16)

Décision débloquée : à quoi ressemble Gary, comment il bouge et se bat, assez précisément pour le modéliser et l'animer à 100 % sur le squelette du jeu. Rien n'est tranché : Adem choisit la direction (A, B ou C) et confirme Gary contre Big Bill Tornado pour le chapitre 1.

Planches (rendus Blender, blocage 3D sur le vrai squelette, posé par rotations d'os) :
- `planche-ABC.png` : les 3 directions, face, trois-quarts, dos et alignement avec The Local Kid ;
- `test-telephone.png` : les 3 directions vues par la caméra du jeu en 915×412, avec un HUD de principe ;
- `planche-B-poses.png` : l'attaque signature (anticipation, impact), la transition de phase et la phase 2 de B.
Scripts : `tools/bosses/concept_gary.py` (Blender, `-- A|B|C|keys`) et `concept_gary_board.py` (assemblage). Rien n'est exporté vers le jeu.

## 0. Ce que la V1 ratait (à ne pas refaire)
Même taille que le héros, une tête-ours ronde posée sur un petit corps, des yeux mignons, aucune pièce qui raconte Gary, aucune mécanique tirée du personnage. Un boss se lit d'abord à la masse, à la posture et à une seule idée forte. La V1 n'avait aucune des trois.

## 1. Intention
**Le fantasme :** le gars des lumières, pas payé depuis mars, a pris en otage le matériel de la tournée. Il a enfilé la mascotte du gymnase et boulonné les projecteurs de Nigel dessus. Tant qu'on ne le paie pas, la soirée se déroule à sa lumière.
- **Peur :** une masse de 4,9 m, voûtée, qui te met dans son rond de lumière avant de s'écraser dessus. Le projecteur qui te trouve, c'est la menace.
- **Rire :** des sourcils de colère en scotch argent collés par-dessus les sourcils gentils de la mascotte ; une pancarte de grève « UNPAID SINCE MARCH » pendue au cou, « PAY ME, NIGEL » dans le dos ; Nigel qui hurle « GARY, THE LIGHTS! » et Gary qui répond en les braquant sur toi. En phase 2, la petite tête en sueur de Gary, avec casquette STAFF et casque audio, sur un corps de mousse énorme.
- **Lore :** la blague de la 1re réplique de Nigel devient le combat. La « clause de l'objet étranger » joue aussi : le costume appartient au gymnase, donc il est légal. Nigel ne paie personne (Comp Passes à la place des salaires), d'où le chantage. Aucune moquerie du physique : on rit de la situation, du bricolage et du costume, jamais du corps de Gary.

## 2. Les 3 directions (planche ABC)
| | Forme | Ce qui fait peur | Ce qui fait rire | Mesures (blocage) |
|---|---|---|---|---|
| **A · La poire XXL** | Cercle, poire, masse en bas | Le sumo de mousse qui avance | Le sourire de mascotte figé, pupilles minuscules | 5,24 m = 2,44× le héros · ~23 k tris |
| **B · Le gril** (v2) | Triangle inversé dur : poutre en V, 2 projecteurs allumés | Voûté, tête enfoncée, le rond qui te suit | Sourcils de scotch argent, pancarte de grève | 5,8 m = 2,7× (poutre comprise) · ~30 k tris de blocage |
| **C · Le tas de tapis** | Horizontal, gorille | Épaules de tapis de gym bleus, marche sur les poings | Mains de mousse « #1 », œil qui pend | 4,98 m = 2,3× · ~22 k tris |

Les triangles excluent les textes (00, MUSKRATS, UNPAID), qui seront peints dans la texture.

**Recommandation : B · Le gril.**
1. Il est le seul dont l'idée est un verbe de jeu : la blague du lore (« GARY, THE LIGHTS! ») devient l'alerte au sol (un rond de projecteur), la règle « alerte posée au sol d'abord » sort de son corps, ce n'est pas un décalque d'interface.
2. Silhouette la plus distincte : deux points lumineux au bout d'une barre se lisent à 60 px (test téléphone). A et C restent des « grosse mascotte », B est une mascotte qui a fabriqué une arme.
3. La phase 2 a de la matière : un projecteur s'arrache et devient un fléau, la tête saute.
- Option écartée la plus forte : **A**, la plus drôle au premier regard (le sourire figé), mais sa seule idée est la taille.
- **Repris de C :** les tapis de gym bleus en épaulettes (lore du gymnase, et ils montent plus haut que les yeux).

**Critique du directeur artistique (sous-agent) et corrections faites en v2.** Notes de la v1 : A 5/10, B 6,5/10, C 4/10, refusé sous 8, mais B validé comme base. Reproches : tête encore chibi (35 % de la hauteur), projecteurs éteints, poutre qui rime avec les gradins, blague cachée dans le dos, canon qui masque le visage, rouge de l'extincteur qui concurrence le héros. Fait en v2 : tête ramenée à ~22 % et enfoncée sous les épaulettes ; épaules ≈ 1,6× les hanches ; poing gauche ×1,45 ; projecteurs allumés avec halo et contre-jour chaud, placés **à hauteur des yeux, juste à l'extérieur de la tête** (une deuxième paire d'yeux) ; poutre en alu clair, épaisse, en V au-dessus de la tête ; sourcils en scotch argent 3× plus épais ; paupières à moitié baissées ; pancarte « UNPAID SINCE MARCH » **devant**, « PAY ME, NIGEL » et le 00 dans le dos ; canon porté bas au repos ; réservoir argent, filtre rose retiré ; idée des **2 colonnes de lumière** pendant l'étourdissement. Non refait : une 2e critique notée (la note de la v2 n'est pas mesurée).

## 3. Présence (B)
- **Échelle :** squelette KayKit mis à l'échelle ×2,05 ; épaules élargies (0,70) et bras ×1,5 en mode édition (mêmes noms d'os). Corps ≈ 4,5 m, 5,8 m avec la poutre, pour un héros de 2,15 m : **2,1× (corps) à 2,7× (poutre) la hauteur**, environ 6× le volume. Largeur ≈ 5,5 m.
- **Langage de formes :** triangle inversé (poutre en V + épaulettes de tapis + trapèzes, ventre étroit) posé sur deux pieds palmés très larges. La tête (~22 % de la hauteur) est **enfoncée** sous les épaulettes et avancée : pas de cou, regard par en dessous. Rond (mousse) contre dur (alu, projecteurs, canon).
- **À 60 px** (fond du ring, ~16 m) : un toit en V et deux points lumineux à hauteur des yeux. Les deux lumières suffisent à dire « Gary ».
- **À 110 px et plus** (combat normal, ~7 m : **≈ 240 px** mesurés en 915×412) : le V argent des sourcils, la pancarte « UNPAID », les incisives orange, le poing qui pend jusqu'au genou.
- **De dos** (quand il te poursuit) : « PAY ME, NIGEL », le « 00 », la queue scotchée qui balaie, le V de la poutre.
- **Constat du test téléphone :** à 7 m avec la caméra actuelle (6,5 m derrière, 3,6 m de haut), la tête du boss touche la barre de vie en haut au centre. Le duel de boss a besoin de sa caméra : recul à ~9 m et point visé plus haut (à régler dans #22, `src/scene/camera/tokens.ts`).

## 4. Anatomie et costume (B) · 46 détails
**Tête de mascotte (mousse) :** 1 museau en coin de rongeur, long (pas un museau d'ours) · 2 nez en plastique avec reflet peint · 3 incisives orange (vraies couleurs du rat musqué), la droite ébréchée · 4 filet noir de la bouche, par lequel Gary voit · 5 moustaches en colliers de serrage noirs · 6 yeux de plastique bombés, pupilles qui regardent ailleurs · 7 paupières de mousse baissées à moitié (il boude) · 8 sourcils d'origine, arqués et gentils · 9 deux larges bandes de scotch argent collées en V par-dessus (la blague du visage) · 10 oreilles minuscules plaquées · 11 joues de mousse avec mèches · 12 calotte plus foncée (mousse délavée au soleil du placard) · 13 grille de ventilateur sur le crâne · 14 croix de scotch argent sur une déchirure · 15 couture centrale du crâne · 16 col de mousse écrasée · 17 petit projecteur à pince sur le crâne (la poursuite).
**Corps et maillot :** 18 maillot vert Muskrats à manches courtes, bords moutarde · 19 « 00 » dans le dos (le numéro que personne ne porte) · 20 pancarte de grève en carton « UNPAID SINCE MARCH » au marqueur, pendue au cou par deux ficelles, devant le ventre · 21 carton « PAY ME, NIGEL » scotché dans le dos · 22 étiquette de lavage qui dépasse du col · 23 mousse enfoncée sur le flanc gauche · 24 épaulettes en tapis de gym bleus sanglées au gaffer (repris de C) · 25 rallonge orange qui descend dans le dos · 26 bobine de rallonge sur l'épaule gauche · 27 ceinture de gaffer · 28 bloc gradateur sur la hanche, boutons, LED verte et LED rouge · 29 rouleaux de gaffer et de scotch à la ceinture · 30 mousqueton de clés · 31 short de fourrure · 32 queue plate en gouvernail, écailles en bandes · 33 une bande de scotch argent sur la queue · 34 chaussettes de sport moutarde.
**Membres :** 35 gants de mousse à 4 doigts, bout des doigts salis · 36 poignets moutarde · 37 avant-bras plus épais vers la main · 38 pied palmé frangé, 5 orteils, griffes crème · 39 palmure rose · 40 talon des vraies baskets de Gary qui dépasse derrière · 41 rapiéçage au genou gauche, points visibles.
**Matériel de lumière :** 42 poutre d'alu claire triangulée, en V au-dessus de la tête (deux demi-poutres), fixée par deux étriers de gaffer · 43 deux projecteurs PAR à hauteur des yeux, colliers et câbles de sécurité · 44 volets coupe-flux · 45 halo chaud autour des lentilles · 46 T-Shirt Cannon scotché à l'avant-bras droit (tube PVC, bouteille de CO2 argent, manomètre, tuyau), porté bas au repos.

**Règle de couleur (critique DA) :** 4 teintes seulement, brun, sarcelle, moutarde et blanc lumière ; le bleu des tapis est la 5e, réservée aux épaules ; l'orange n'est que sur la rallonge (donc annonce son attaque) ; aucun rouge sur Gary (le rouge est au héros et à l'anneau d'alerte). Le corps doit rester plus sombre que l'arène en niveaux de gris, les lentilles les points les plus clairs : contrainte transmise à l'arène (#13).

**Matériaux (3 au plus) :** M1 opaque atlas toon (tout le corps, la tête, le canon), M2 émissif (lentilles, LED, poursuite : même atlas + masque d'émission, donc fusionnable avec M1), M3 réservé aux effets au sol (rond, cône), hors modèle.

**Palette, rampes décalées en teinte (ombre → moyen → clair)** : albédos clairs ou moyens, l'ombre glisse vers le rouge ou le violet, jamais vers le noir (le grade du jeu écrase les sombres et pousse au rose).
| Matière | Ombre | Moyen | Clair |
|---|---|---|---|
| Fourrure | `#94603F` | `#B98250` | `#DDAA70` |
| Maillot | `#2F8C7C` | `#3FAE8F` | `#7FD3B4` |
| Bords, chaussettes | `#D69A3A` | `#F2C24E` | `#FCE39A` |
| Mousse claire (gants, museau) | `#C9B49A` | `#F2DDB4` | `#FBF6EA` |
| Projecteurs (corps) | `#646A78` | `#9097A6` | `#C8CDD6` |
| Poutre, scotch argent | `#9097A6` | `#C8CDD6` | `#EEF0F3` |
| Tapis de gym | `#3B66B0` | `#4F86D6` | `#8FB6EC` |
| Rallonge | `#C8642E` | `#EC8A3A` | `#F7B57A` |
| Queue | `#857169` | `#A68F82` | `#C8B5A8` |
| Peau de Gary (phase 2) | `#D99A78` | `#EDB58C` | `#F7D2B2` |
| Casquette STAFF | `#3A4F98` | `#4766B8` | `#7F97D8` |
Émission : lentilles `#FFF1C2`, LED `#FF5A4A` et `#7CF08A`.

**Texture peinte (2048², une seule) :** albédo à grain de mousse pointillé, coutures en pointillés peintes, saleté aux ourlets et aux bouts des doigts, texte peint (00, UNPAID SINCE MARCH, MUSKRATS sur la poitrine), bords déchirés du scotch, reflets des yeux. Masque d'émission (canal séparé) : lentilles, LED, lampe de crâne. Le visage de Gary (phase 2) a son îlot de 512² dans l'atlas pour lire les traits de près.

## 5. Plan de rig
Base : les 41 os du KayKit Rig_Medium, noms inchangés. Proportions : bras ×1,5, épaules à x = ±0,62, z = 1,30 (mode édition) ; échelle ×2,05 à l'export. Les clips du pack tournent les os et restent valables ; seule la translation des hanches est à multiplier par l'échelle.

| Os ajouté | Parent | Rôle |
|---|---|---|
| `mhead_root` | head | tête de mascotte, détachable (devient objet physique à 50 %) |
| `mjaw` | mhead_root | bouche de mousse qui bâille (cri étouffé, choc) |
| `mlid.l` / `.r` | mhead_root | paupières de mousse (clignement « au fil ») |
| `mbrow_tape.l` / `.r` | mhead_root | bandes de gaffer qui se décollent sous les coups |
| `mpupil.l` / `.r` | mhead_root | pupilles libres, ressort (jiggle) |
| `mear.l` / `.r` | mhead_root | oreilles qui tressautent |
| `mwhisker.l` / `.r` | mhead_root | colliers de serrage en ressort |
| `mfan` | mhead_root | hélice qui tourne (plus vite quand il s'énerve) |
| `follow_spot` | mhead_root | visée de la lampe de crâne |
| `ghead`, `gjaw`, `geye.l/.r`, `gcap` | head | tête de Gary (phase 2), regard et casquette qui saute au K.O. |
| `belly_jiggle` | spine | ventre de mousse en ressort |
| `tail_01` … `tail_06` | hips | queue en chaîne de ressorts |
| `truss` | chest | poutre, léger retard sur le torse |
| `par.l` / `par.r` | truss | visée des projecteurs (pilote l'alerte) |
| `par_door.l1/l2/r1/r2` | par.* | volets qui claquent |
| `sash_01` … `sash_03` | chest | rallonge en bandoulière, ressort |
| `cord_end` | hand.l | rallonge du balayage et du fléau (phase 2) |
| `sign` | chest | carton du dos qui se balance |
| `keys` | spine | mousqueton qui tinte |
| `cannon_root` | handslot.r | T-Shirt Cannon |
| `cannon_pump`, `gauge_needle`, `shirt_load` | cannon_root | pompe, aiguille, tee-shirt chargé |

**Shape keys de la tête de Gary (phase 2) :** `blink.L`, `blink.R`, `A`, `E`, `O`, `mouth_open`, `smirk`, `angry`, `surprised`, `pain`, `dizzy`, `cheeks_puff` (essoufflé), `sweat_drop` (goutte qui grossit). **Tête de mascotte :** `squash` (écrasement sur l'impact) et `dent` (enfoncement au coup lourd), le reste passe par les os.

## 6. Combat (B) et bible d'animation
Règles : une alerte à la fois, 0,9 à 1,2 s, forme + couleur ; chaque attaque finit par une fenêtre d'étourdissement (1,5 à 2 s, dégâts doublés) ; K.O. par les coups ; il bronche, ne vole jamais.

**Phase 1 (le costume) :**
1. **T-SHIRT VOLLEY** : il pompe trois fois, l'aiguille du manomètre monte, 3 traits jaunes en éventail au sol (1,0 s), puis 3 tee-shirts. Réponse : parer. Un tee-shirt renvoyé se déroule sur sa tête : aveuglé 1,5 s.
2. **SPOTLIGHT DROP** (signature) : les 2 PAR pivotent, un rond blanc à anneau rouge cranté te suit 0,6 s puis se fige 1,0 s (l'alerte). Il saute et s'écrase à plat ventre dedans. Réponse : sortir du rond. Étourdi 2,0 s face au sol, la queue qui bat, et ses 2 projecteurs restent braqués au plafond : **deux colonnes de lumière** visibles de partout disent « frappe maintenant » sans HUD ; chaque coup en fait vaciller une.
3. **CORD SWEEP** : il tend la rallonge, la ligne orange se soulève au sol en arc avec des chevrons (0,9 s), puis balaie à hauteur de chevilles. Réponse : sauter. Elle s'emmêle dans ses pieds : il trébuche, 1,5 s.

**Phase 2 (Gary, sous 50 %)** : la tête saute et roule (objet physique, on peut la pousser) ; il arrache le PAR gauche, qui pend au bout de sa rallonge ; il tourne un bouton du gradateur, la salle passe à 60 % (jamais plus sombre : lisibilité) et le PAR restant devient une poursuite qui ne te lâche pas.
4. **PAR FLAIL** (remplace le balayage) : le PAR rougit, un anneau rouge au sol autour de lui (1,0 s), puis le fléau fait un tour complet. Réponse : sauter ou sortir de l'anneau. Étourdi 1,5 s (il a le tournis).
5. **SPOTLIGHT DROP** à un seul projecteur : rond plus petit, chute plus rapide, alerte toujours ≥ 0,9 s.
6. **T-SHIRT VOLLEY ×5** : le canon surchauffe (vapeur), étourdi 2 s.

**Clips** (30 i/s ; « A/I/R » = anticipation, impact, récupération) :
| Clip | Durée | Boucle | But | Poses clés · alerte |
|---|---|---|---|---|
| `p1_idle` | 2,4 s | oui | attendre | respiration lourde (ventre ±4 %), PAR qui oscillent, hélice lente |
| `p1_taunt` | 3,0 s | non | provoquer (toutes les 8 à 12 s) | tapote sa pancarte « UNPAID », tourne un bouton du gradateur, les PAR clignotent deux fois |
| `walk` | 1,3 s | oui | approcher | pas lourds, chaque pas fait trembler poutre et queue |
| `run` | 0,8 s | oui | relancer | buste en avant, poing qui balance, rallonge qui fouette |
| `turn_180` | 0,7 s | non | se retourner | pivot sur un pied, la queue balaie |
| `volley_antic` | 1,0 s | non | alerte | A : 3 coups de pompe ; aiguille au rouge ; éventail jaune au sol |
| `volley_fire` | 0,5 s | non | tir | I : recul de l'épaule, bouffée d'air, 3 tee-shirts |
| `volley_recover` | 0,8 s | non | fenêtre courte | R : il souffle dans le canon |
| `spot_track` | 0,6 s | non | viser | bras écartés, PAR qui suivent le joueur |
| `spot_lock` | 1,0 s | non | alerte signature | A : dressé sur la pointe, bras au ciel (planche B, image 1) |
| `spot_leap` | 0,45 s | non | saut | montée, ventre en avant |
| `spot_flop` | 0,35 s | non | impact | I : plat ventre, squash de la tête, onde au sol (planche B, image 2) |
| `spot_stunned` | 2,0 s | oui | étourdi | R : face au sol, queue qui bat, 2 colonnes de lumière au plafond qui vacillent à chaque coup |
| `spot_getup` | 0,9 s | non | se relever | il se remet en garde en deux temps |
| `cord_antic` | 0,9 s | non | alerte | A : il enroule la rallonge sur le poing, la ligne se tend au sol |
| `cord_sweep` | 0,6 s | non | balayage | I : rotation du buste, rallonge à 0,3 m du sol |
| `cord_trip` | 1,5 s | non | étourdi | R : pieds emmêlés, chute assise, remonte |
| `hit_light` | 0,35 s | non | coup léger | il bronche, la tête de mousse rebondit, une bande de gaffer se décolle |
| `hit_heavy` | 0,7 s | non | coup lourd | recul d'un pas, `dent` sur la tête, le carton s'envole et revient |
| `parried` | 1,5 s | non | tee-shirt renvoyé | tee-shirt sur la tête, il tâtonne, bras en l'air |
| `stunned_loop` | 1,0 s | oui | étourdi générique | tête qui roule, hélice arrêtée, petites étoiles d'ampoules |
| `phase_pop` | 3,2 s | non | transition | coup reçu → la tête saute (0,3 s) → Gary surpris → il regarde la tête → il arrache le PAR (planche B, image 3) |
| `p2_idle` | 1,8 s | oui | attendre | plus vif, sautille, essuie la sueur, `cheeks_puff` |
| `flail_antic` / `flail_spin` | 1,0 s / 0,9 s | non | alerte / attaque | PAR rouge, anneau au sol / tour complet, la poutre suit |
| `ko` | 3,0 s | non | K.O. | il tourne, s'assoit, les PAR s'éteignent un par un ; la casquette tombe ; il lâche le canon |
| `entrance` | 6,0 s | non | entrée par l'affiche | affiche « ??? » → noir → les 2 PAR s'allument sur lui → carte de nom « GARY THE MUSKRAT » |
| `win_taunt` | 2,5 s | non | le joueur a perdu | il recompte des Comp Passes, pouce vers le carton |

**Mouvement secondaire (ressorts, calculés en jeu, jamais à la main) :** queue (raideur basse, amortissement moyen, retard de 2 images par os) ; ventre (une seule oscillation après chaque pas) ; oreilles et moustaches (rapides, petites) ; pupilles libres (le gag : elles ne s'arrêtent jamais au même endroit) ; bandoulière et carton du dos (lents) ; poutre (raide, petit retard) ; volets des PAR (claquent sur l'impact) ; souffle : `belly_jiggle` à 0,4 Hz au repos, 1 Hz essoufflé. Phase 2 : sueur qui perle (particule), casquette qui saute au K.O.

**Répliques (anglais, ton #10) :** Nigel à l'entrée : « Kill the lights! … Gary? GARY, THE LIGHTS! … Gary, why are you the Muskrat? » · Gary, étouffé par la mousse : « PAY. ME. NIGEL. » · au Spotlight Drop : « He's giving you the SPOTLIGHT, kid! That's a COMPLIMENT! » · à la transition : « Ladies and Broskis… that is NOT the real Muskrat. » · au K.O. : « Gary, you're FIRED. … Gary, you're re-hired, I can't find the switch. »

## 7. Phase 2 · ce qui change
Visuel : plus de tête de mousse (elle roule au sol, c'est un objet physique avec un collisionneur sphérique) ; un col de mousse sombre d'où sort la vraie tête de Gary (casquette STAFF, casque audio à micro, moustache en brosse, sueur, cordon STAFF) ; un seul PAR sur la poutre, l'autre en fléau ; salle à 60 %, la poursuite sur le joueur. Physique : plus léger (la tête faisait 15 % de la masse), vitesse +20 %, saut plus haut, mêmes fenêtres d'étourdissement. Voix : nette, plus de mousse devant la bouche.

## 8. L'arme gagnée · T-Shirt Cannon
Tube PVC blanc de 1,05 m (0,45 m en main du héros), trois bandes de gaffer, une bouteille de CO2 argent scotchée dessous en réservoir, manomètre, tuyau noir, gâchette rouge, un tee-shirt vert Muskrats roulé à la bouche. Usure : PVC jauni à la bouche, marques de marqueur « PROPERTY OF MILLBROOK PE », scotch qui rebique. Catégorie (#15) : tir en éventail. Animations : `charge` (maintenir FIRE = coups de pompe, l'aiguille monte d'un cran par coup, 3 crans), `fire` (recul, bouffée d'air, le tee-shirt se déroule en vol), `reload` (un tee-shirt sort de la manche et rentre dans le tube), `idle` (léger balancement), `empty` (pfff, rien ne sort). Au K.O. du boss il lâche le canon, qui tombe comme celui des bots.

## 9. Budget de production (B)
Blocage : ~30 k triangles en primitives (textes non comptés), car les sphères du blocage sont trop denses. Cible après retopologie : corps 9 k, tête de mascotte 5 k, tête de Gary 2,5 k, poutre et 2 PAR 3,5 k, canon 1,5 k, queue 0,8 k, accessoires 1,5 k : **≈ 23,8 k ≤ 25 k**. Appels de dessin : corps skinné, tête de mascotte (nœud détachable), tête de Gary, PAR gauche (détachable), canon : **5 ≤ 8**. Matériaux : 2 sur le modèle + 1 d'effet au sol. Texture : une 2048² (albédo + masque d'émission).

## 10. Risques et inconnues
- **Gary n'est pas encore choisi** : Big Bill Tornado (lore) reste finaliste du chapitre 1.
- **Largeur 5,5 m et poutre à 5,8 m** : elle peut toucher les cordes du ring (16 m, ça passe) et masquer la caméra quand il est près ; règle d'occlusion et caméra de duel à tester. Les bras levés passent devant la poutre (pose d'anticipation vérifiée), pas au travers.
- **Bras allongés en mode édition** : les clips KayKit restent valables (rotations), mais la translation des hanches et les clips à poses de mains précises (`throw`, `cast`) sont à vérifier sur le modèle.
- **Peau rigide dans le concept** : chaque pièce suit un seul os. En production il faudra des poids lissés aux épaules et aux hanches, sinon la mousse se casse aux articulations.
- **Lumière dans le moteur** : le grade du jeu (ACES, rose) peut ternir les lentilles ; un rond au sol et 2 cônes additifs coûtent du remplissage sur mobile, à mesurer avec `tools/perf/telephone.mjs` (A55).
- **Lisibilité à 16 m** : estimée à ~105 px (≈ 240 px mesurés à 7 m dans Blender) ; à vérifier dans le vrai moteur.
- **Concept, pas modèle** : sphères et boîtes de blocage, peau rigide, contour Freestyle ; ce n'est pas le modèle final. La v2 n'a pas été re-notée par le directeur artistique.
- **Contour** : le concept utilise le contour Freestyle de Blender ; le contour du jeu peut différer.
- **Inconnues** : règle exacte de K.O. (#32) ; entité boss dans le moteur (#22) ; voix de Gary (générée ou non : Gradium seulement avec feu vert) ; nombre de clips réellement budgété.
