# Big Bill Tornado · dossier de conception (fiche #16)

Boss du chapitre 1 (gymnase de Millbrook). Ce dossier sert à choisir une direction, puis à modéliser et animer le vrai Bill à 100 %. **Rien de visuel n'est retenu tant qu'Adem n'a pas choisi.**
Planches : `planche-ABC.png` (3 directions, silhouettes, alignement à l'échelle) · `planche-B-poses-moteur.png` (poses clés de B et captures dans le vrai moteur).
Sources : `tools/bosses/concept_bill.py` (Blender), `tools/bosses/board_bill.py` (planches), `tools/bosses/phone-check.mjs` (vrai moteur, téléphone 915×412).

## 1. Intention

Ce que le joueur doit ressentir : un mur de muscles, puis une blague à ses dépens.
- **Il fait peur** parce qu'il est immense (2,1 fois la hauteur du héros, presque 3 fois sa largeur) et que, quand il tourne, **tout le décor vient à lui** : les chaises, les canettes, les bots.
- **Il fait rire** parce que c'est un papa garagiste. Il cire sa ceinture de 1996 avec un chiffon en plein combat, sa banane argent est laquée comme une carrosserie, et son propre tourbillon le rend malade.
- Le fantasme : le joueur est un jobber payé pour perdre. Bill est l'idole locale qui descend en personne pour « remettre le scénario d'aplomb ». Gagner contre lui, c'est casser le scénario devant toute la ville.

**Place dans le lore (enrichi, à valider).**
- Bill tient Millbrook Tire and Lube depuis 1998.
- En 1996, la plaque de sa ceinture s'est cassée le soir du titre, et il l'a remplacée par l'enjoliveur de sa dépanneuse. Il le polit chaque matin.
- Nigel lui doit les quatre pneus du van de la tournée. C'est pour ça que Bill est là ce soir.
- Son nom de ring vient de son Airplane Spin de 1996 : il a fait tourner son adversaire si longtemps que c'est lui qui est tombé.

**Répliques** (enregistrées, en anglais) :
- Bill :
  - « You were booked to LOSE, kid. I'm here to fix the booking. »
  - « Thirty years. This belt never left the shop. »
  - à 50 % : « Alright. No more Mr. Nice Mechanic. »
  - K.O. : « Tell Nigel... the van's tires... are NOT free. »
  - victoire : « Read the booking, kid. »
- Nigel :
  - « Bill! That rope is RENTED! »
  - « He's spinning! Somebody hold the CHAIRS! »

## 2. Présence et silhouette

| | Héros (gabarit KayKit du jeu) | Bill (direction B) |
|---|---|---|
| Hauteur | 1,0 (2,17 unités KayKit) | **2,1** (squelette mis à l'échelle ×2,0 dans le GLB) |
| Largeur (poing à poing, au repos) | 1,0 | ≈ 2,9 |
| Masse visuelle | 1 | ≈ 7 (le torse fait 50 % du volume) |
| Tête / hauteur totale | ≈ 2/5 (chibi) | ≈ 1/5 : une petite tête lit « adulte immense », assez grosse pour garder le visage sur téléphone |

**Langage de formes de B : le triangle inversé.**
- Tout le poids est en haut : trapèzes, deltoïdes, poings de 1,3 fois la tête.
- Le dessous est petit : jambes courtes et arquées, bottes plates.
- Un boss en triangle tient mal debout : on le croit capable de basculer, et c'est drôle quand il tourne.

**Trois lectures de silhouette** (planche, colonne de droite, silhouettes pleines à la taille réelle du téléphone) :
- **à 60 px** : un V noir, une touffe claire au sommet (la banane) et un disque chromé au ventre (l'enjoliveur, l'unique point brillant du corps) ;
- **à 110 px** : on lit en plus les poings énormes, les bracelets de strap blancs et la moustache en guidon ;
- **de dos** : « CHAMP '96 » en lettres moutarde de 18 % de la hauteur du dos, la banane, et les manches du bleu de travail nouées qui pendent comme une queue (elles volent pendant le spin).

## 3. Les trois directions (planche A/B/C)

- **A · The Tire (cercle).**
  - Un tonneau de force en maillot gris pneu, et **sa ceinture EST un pneu à enjoliveur**. C'est le meilleur schéma de valeurs : sombre, clair, chrome.
  - Mais le rond rend sympathique, et on retombe sur le reproche fait à Gary (« mignon »).
- **B · The Tornado (triangle inversé), recommandée.**
  - C'est la seule qui menace de loin, se lit en V à 60 px, et dont la forme sert l'attaque : de longs bras pour un grand rayon de spin.
  - Après la critique du directeur artistique, B a pris le schéma de valeurs de A : maillot sombre, peau claire, enjoliveur ×1,4.
- **C · The Shop (carré).** Le patron en bleu de travail rouge boutonné, coupe en brosse. On lit un uniforme avant de lire un catcheur, et c'est raide.

Option écartée la plus forte : **A**, pour sa ceinture-pneu. Elle peut migrer dans B : l'enjoliveur de B pourrait être monté sur un vrai pneu fin.

## 4. Anatomie et costume (direction B) : 46 détails

- **Tête (1-13)** : crâne court et mâchoire plus large que lui (brute) · menton fendu · nez en bulbe chaud · oreilles en chou-fleur discrètes (ancien catcheur, sans moquerie) · sourcils argent en bloc, en V de 20° · yeux plissés · moustache en guidon qui remonte en boucles · rouflaquettes carrées · **banane argent** qui monte de la nuque et s'enroule vers l'avant (la tornade) · 3 sillons de peigne · 2 mèches latérales plus sombres · jauge de pression des pneus derrière l'oreille droite · cou avalé par les trapèzes.
- **Torse (14-22)** : trapèzes en pente jusqu'aux oreilles · pectoraux sous le maillot · maillot de catch sombre (#343A4A) à encolure en U · bretelles fines · bande moutarde sur la poitrine · écusson brodé « BILL » (crème, lettres rouges) sur le pectoral gauche · couture surpiquée sous la poitrine (texture) · dos « CHAMP '96 » moutarde · « MILLBROOK TIRE & LUBE » en petit sous l'omoplate (texture).
- **Bras (23-30)** : deltoïdes en boule · biceps · avant-bras à la Popeye, plus épais que le haut du bras · tatouage effacé d'une clé à molette sur l'avant-bras gauche (texture) · strap blanc en 3 tours aux poignets · trace de graisse sur le strap · poings énormes (4 jointures, pouce replié) · égratignures de garage sur les jointures (texture).
- **Taille (31-38)** : **ceinture de champion** en cuir · deux plaques latérales moutarde · clous dorés · **enjoliveur chromé central** (5 rayons, cache doré « '96 », 5 écrous dorés, jante en acier) · démonte-pneu en croix glissé dans la ceinture · trousseau de clés avec la clé dorée du garage · chiffon d'atelier rouge dans la poche arrière · haut du bleu de travail noué à la taille (nœud derrière, côté droit, manches qui pendent).
- **Jambes et pieds (39-46)** : bleu de travail délavé (#7A98BC), ample · pièce de graisse cousue au genou · genouillères taillées dans un pneu avec leur bande de roulement · ourlet roulé sur la botte · bottes de sécurité en cuir · coque d'acier visible au bout · lacets crème en zigzag · semelle à crampons de pneu qui laisse une trace au sol pendant le spin (effet visuel).

**Matériaux (≤ 3)**
- **corps** : une seule texture peinte, albédo 2048 (1024 sur les téléphones modestes), qui couvre la peau, les tissus, les cheveux et le cuir ;
- **chrome** : l'enjoliveur, les écrous et la coque de botte. C'est le même atlas, avec un masque d'émission pour l'éclat d'alerte ;
- **corde** : un mesh à part, phase 2 seulement.

**Palette à rampes décalées en teinte** (clair / moyen / ombre). Les ombres glissent vers le violet et les lumières vers le chaud. Le grade du jeu pousse vers le rose et écrase les sombres, d'où deux règles : aucun albédo sous #343A4A, et une peau un peu plus jaune que prévu (la capture moteur l'a rendue rose).

| Matière | Clair | Moyen | Ombre |
|---|---|---|---|
| Peau | #F6C9A0 | #F0B48C | #D98E72 |
| Maillot | #4A5168 | #343A4A | #2E3048 (plancher) |
| Moutarde | #F2C35A | #E0A82E | #C9853A |
| Jean | #9AB4D2 | #7A98BC | #6276A8 |
| Argent (cheveux) | #FFFBF4 | #F4EFE6 | #C9C6D8 |
| Chrome | #F4F7FA | #D5DEE8 | #9AA3BE |
| Cuir | #C2875A | #A0663F | #7E4F48 |
| Semelle / pneu | #6B7184 | #545A68 | #474A62 |

**Plan de texture (2048).**
- Découpage de l'atlas : visage 25 % (il fait la comédie), torse et dos 25 % (lettrages), bras et mains 20 %, jambes et bottes 20 %, cheveux et accessoires 10 %.
- Les ombres sont fausses et peintes en 2 tons seulement : la rampe toon fait la lumière.
- **Masque d'émission (canal A)** : l'éclat de l'enjoliveur (balayage d'alerte), les spirales des yeux (étourdi) et les braises de vapeur (phase 2).

## 5. Plan de rig

On part du **squelette KayKit Rig_Medium du jeu** (41 os, T-pose, face −Y, pieds à z = 0) avec **seulement des translations d'os** :
- épaules écartées à x = ±0,50 et z = 1,19 ;
- chaîne du bras allongée ×1,38 ;
- hanches à x = ±0,19.

Les orientations sont gardées, donc les clips du jeu restent valables. C'est vérifié dans le vrai moteur : les clips idle, run et jump jouent sur le GLB de concept.

**Os ajoutés : 31 os, 72 au total.**

| Os | Parent | Rôle |
|---|---|---|
| `jaw` | head | bouche ouverte (rugissement, « oof ») |
| `brow.l/r` | head | sourcils (en plus des shape keys) |
| `stache.l/r_01→03` | head | moustache en ressort (6 os) |
| `quiff_01→04` | head | banane en chaîne : retard, rebond, déroulé du spin |
| `quiff_side.l/r` | head | mèches latérales |
| `belly`, `pec.l/r` | spine / chest | respiration, rebond à l'impact |
| `belt`, `hubcap` | hips / belt | **l'enjoliveur tourne seul (alerte)** |
| `wrench` | belt | démonte-pneu qui ballotte |
| `keys_01→02`, `rag_01→03` | hips | clés et chiffon (secondaire) |
| `sleeve.l/r_01→03` | hips | manches nouées : traînée pendant le spin |
| `strap_snap` | chest | bretelle qui lâche (transition) |
| `rope_grip` | handslot.r | corde de ring tenue (phase 2) ; le reste de la corde est généré par le moteur |

**Shape keys du visage (14).**
- Paupières : `blink_L`, `blink_R`, `squint`.
- Sourcils : `brows_angry`, `brows_up`.
- Bouche : `smile_champ` (sourire de champion, dents), `roar`, `pain_O`, `wobble` (étourdi), `sneer_L` (provocation), `cheeks_puff` (effort du spin).
- Divers : `nostril_flare`, `steam_flush` (joues rouges en phase 2), `eyes_closed_bliss` (quand il polit l'enjoliveur).

Les spirales des yeux passent par un décalage d'UV dans le masque.

## 6. Bible d'animation

Durées à 30 i/s. **Alerte** = signal unique, lisible, d'au moins 0,9 s, jamais deux à la fois. Après chaque attaque vient une fenêtre d'étourdissement, où il prend le double de dégâts. **Le boss n'est jamais projeté** : un coup le fait broncher.

| Clip | Durée | Boucle | But de jeu | Poses clés (anticipation → impact → récupération) | Alerte |
|---|---|---|---|---|---|
| `idle_calm` | 2,4 s | oui | attendre | respire lentement (poitrine +1,5 %), la moustache suit, l'enjoliveur brille toutes les 3 s | non |
| `idle_champ` | 3,0 s | non | provoquer (joueur loin, 4 s sans approcher) | double biceps → embrasse son poing → polit l'enjoliveur au chiffon, yeux fermés | non |
| `walk` | 1,2 s | oui | avancer lourd | bassin qui roule de ±8°, poings qui balancent, poussière à chaque pas, léger tremblement de caméra | non |
| `run` | 0,8 s | oui | foncer | penché de 15°, bras qui pompent, banane à l'horizontale | non |
| `turn` | 0,6 s | non | pivoter | tourne en deux temps, épaules d'abord | non |
| `spin_windup` | 1,0 s | non | **Airplane Spin**, phase 1 | s'enroule (torse −20°, tête vers le joueur) → bras grands ouverts → genoux fléchis | **cercle orange au sol (rayon de l'aspiration) + 3 flèches qui tournent + l'enjoliveur se met à tourner seul** |
| `spin_loop` | 0,5 s | ×5 | aspirer chaises, canettes, cônes, bots (8 au plus) | penché comme un avion qui vire, bras ±25°, une jambe levée, manches et banane à l'horizontale | (le même cercle reste) |
| `spin_release` | 0,4 s | non | relâcher en éventail : **parer au lâcher renvoie un objet sur Bill** | freine net → bras qui fouettent → les objets partent en éventail | microsignal 0,25 s avant : éclat blanc de l'enjoliveur et « ding » (moment de parade, pas une 2ᵉ alerte) |
| `dizzy` | 2,0 s | oui | **fenêtre de frappe** | chancelle, yeux en spirale, banane effondrée, la langue de la boucle de ceinture oscille | non (il est ouvert) |
| `lariat_windup` | 0,9 s | non | **Closing Time Lariat** (phases 1 et 2) | tape deux fois du pied, bras droit tendu à l'horizontale | **bande rouge au sol de Bill jusqu'aux cordes** |
| `lariat_run` + `rope_bounce` | 1,2 + 0,6 s | non | charge en ligne : on s'écarte | bras en barre → rebond dans les cordes (en phase 2 : un second passage) | même bande |
| `lariat_crash` | 1,5 s | non | étourdi | percute le poteau, rebondit, assis, tête qui roule | non |
| `elbow_windup` | 1,0 s | non | **The '96 Elbow Drop** | grimpe à la 2ᵉ corde, pointe le ciel (« '96! ») | **ombre ronde qui grandit sous le joueur** |
| `elbow_fall` | 0,5 s | non | impact et onde de choc : on sort de l'ombre, puis on saute l'onde | coude en avant → plat sur le ventre → onde en anneau | même ombre |
| `elbow_stuck` | 1,8 s | non | étourdi au sol | à plat ventre, se relève en 3 temps | non |
| `hit_light` | 0,35 s | non | réaction | broncher, la moustache rebondit, aucun recul | non |
| `hit_heavy` | 0,6 s | non | réaction | un pas en arrière, `pain_O`, ventre qui rebondit | non |
| `hit_stunned` | 0,5 s | non | coup pendant l'étourdi (double) | gros tressaut, étoiles de couleur, l'enjoliveur sonne | non |
| `parried` | 0,8 s | non | il reçoit son propre objet | la chaise l'aplatit, il se redresse en époussetant | non |
| `phase_transition` | 3,5 s | non | 50 %, invulnérable, Nigel commente | genou à terre → la banane s'effondre → la bretelle lâche → rugissement et vapeur → arrache la corde du haut (le tendeur saute) → la fait tournoyer | coupure de caméra (aucune attaque) |
| `idle_p2` | 1,6 s | oui | attendre (phase 2) | souffle court, vapeur aux oreilles, corde qui traîne | non |
| `lasso_windup` | 1,0 s | non | **Lasso** (phase 2) | la corde tournoie au-dessus de la tête | **ligne jaune au sol vers le joueur + anneau de corde lisible** |
| `lasso_throw` / `lasso_pull` | 0,3 + 0,8 s | non | t'attrape et te tire vers une manchette ; **parer au contact le fait trébucher** (étourdi 1,5 s) ; on s'écarte | lancer → tension → tire à deux mains | même ligne |
| `jumprope_spin` | 1,0 + 2,5 s | non | Airplane Spin de phase 2 : la corde balaie au ras du sol : **sauter** à chaque passage (2 passages) | même structure que le spin, corde tendue au bout du bras | **cercle orange + la corde descend à hauteur de cheville** |
| `ko` | 2,5 s | non | K.O. | un dernier tour lent → tombe en arrière comme un arbre → **l'enjoliveur saute de la ceinture et roule jusqu'au joueur** (l'arme tombe) | non |
| `entrance` | 6,0 s | non | entrée en 4 temps | son poing déchire l'affiche « BROSKY » → silhouette dans les lumières → il s'essuie les mains au chiffon → carte de nom → pose de champion | non |
| `victory` | 3,0 s | non | il gagne | polit l'enjoliveur, pointe l'affiche, « Read the booking, kid. » | non |

**Mouvement secondaire** (ressorts calculés dans le jeu, sauf pour les clips d'entrée et de K.O.) :
- moustache : rigidité forte et retard de 2 images ;
- banane : retard de 3 images, rebond de ±6° ; pendant le spin elle se couche à l'horizontale ;
- ventre et pectoraux : rebond amorti de 0,15 s sur chaque impact ;
- clés et démonte-pneu : pendule ;
- chiffon et manches : chaîne de 3 os, poids moyen ;
- respiration : 0,4 Hz au calme, 0,8 Hz en phase 2.

## 7. Phase 2 (sous 50 %)

**Ce qui change à l'œil :**
- la banane s'effondre en mèches folles ;
- la bretelle droite lâche et pend ;
- les joues rougissent (`steam_flush`) et de la vapeur sort des oreilles ;
- une corde de ring rouge est enroulée à la main droite et traîne au sol ;
- le chiffon disparaît (« no more Mr. Nice Mechanic »).

**Ce qui change dans le jeu :**
- il va 15 % plus vite, mais les alertes restent à 1,0 s (pour rester juste) ;
- le Lariat garde un second passage ;
- le lasso remplace l'Elbow Drop ;
- l'Airplane Spin devient la corde à sauter : nouveau geste, **SAUTER**.

L'enjoliveur reste à sa place jusqu'au K.O. : c'est la récompense qu'on voit pendant tout le combat.

## 8. Arme gagnée : Hubcap Halo

- **Objet** : l'enjoliveur de 1996, en chrome, avec ses 5 rayons, son cache doré « '96 », ses 5 écrous et une rayure en zigzag : la trace du soir du titre.
- **Usage** : lancé à plat comme un frisbee, il décrit une courbe de 6 m et **revient**. Il peut toucher deux fois, à l'aller et au retour, ou deux cibles d'une bande.
- **Tir chargé** : grand arc avec une traînée d'étincelles, et le « ding » de Bill.
- **En main** : tenu par la jante (nœud `grip` sur le bord, à l'os `handslot.r`), à plat contre l'avant-bras.
- **Coût** : environ 600 triangles. Le disque prend un flou annulaire en rotation.
- **Sticker** : l'enjoliveur de face, avec un anneau de vitesse.
- **Catégorie (#15)** : boomerang.
- **Jeu** : on l'ouvre en parant au lâcher du spin, on le gagne à son K.O. Il roule jusqu'à toi.

## 9. Budget et faisabilité

- **Concept actuel** : environ 45 000 triangles et 60 pièces rigides qui se chevauchent. C'est un blocage et il ne passe pas tel quel.
- **Modèle final** : **un seul mesh continu skinné**, sculpté puis retopologisé :
  - ≤ 22 000 triangles pour le corps, 600 pour la corde, 600 pour l'arme ;
  - 3 matériaux ;
  - 5 à 6 appels de dessin, coques de contour comprises (≤ 8).

## 10. Risques et inconnues

1. **Les contours des pièces qui se chevauchent se voient.** Dans le vrai moteur, le contour en coque inversée de chaque pièce enterrée transparaît en taches sombres sur le torse (captures de la planche). D'où le mesh unique, impératif.
2. **Cadrage.** À 3 m, la caméra de combat coupe la tête de Bill sous la carte du boss et la bulle. Il faut un **mode caméra de duel de boss** reculé d'environ 1,5 m (fiche #22). Sans lui, le visage, qui fait toute la comédie, est perdu.
3. **Aspiration des objets.** On la fait en orbite cinématique de 8 objets au plus (sans simulation Rapier pendant le spin), puis on rend la physique au lâcher. Coût à mesurer sur le Galaxy A55.
4. **Translations d'os des bras.** Les clips du pack sans canal de position marchent (vérifié). Un clip qui imposerait une position absolue aux bras ramènerait les épaules du KayKit. À vérifier sur les 13 clips à l'import.
5. **Échelle ×2,0 portée par le GLB.** La capsule physique et la portée des coups restent celles d'un héros. Le moteur doit donner au boss son propre gabarit physique.
6. **Ressorts et morph targets sur mobile.** 31 os de plus et 14 shape keys : à mesurer. Repli possible : cuire le secondaire dans les clips.
7. **Inconnues** :
   - le modèle final du héros (The Local Kid), donc le rapport d'échelle exact ;
   - le décor final du gymnase ;
   - la règle de K.O. (#32) ;
   - le choix A, B ou C d'Adem ;
   - si la banane suffit à dire « tornade » : elle lit bien « cheveux » de profil, moins de face.

## 11. Critique du directeur artistique (agent, 5/10 sur le concept, refusé) et ce qui a été corrigé

**Corrigé dans ces planches :**
- valeurs : maillot sombre, jean moyen, peau claire. Le rouge reste au sweat du héros et aux alertes ;
- enjoliveur ×1,4 ;
- tête ×1,3 ;
- dos « CHAMP '96 » ;
- démonte-pneu ;
- genouillères ×1,6 ;
- posture genoux fléchis et tête en avant ;
- spin penché ;
- étourdi sans les écrous en orbite (le cliché des étoiles).

**Pas encore corrigé :**
- les épaules à 3,2 fois les hanches (aujourd'hui environ 2,6) ;
- le cambré de l'arrachage de corde ;
- le contrepoids du lasso ;
- la capture moteur, qui garde des taches tant que le mesh n'est pas unique.

**Audace proposée par le directeur artistique, retenue comme fil rouge** : l'enjoliveur est la pièce maîtresse. Il tourne seul pendant l'alerte, oscille comme une pièce de monnaie quand Bill est étourdi, et devient l'arme gagnée.
**Idée à garder** : pendant le spin, l'enjoliveur reflète le héros qui approche, comme un rétroviseur.
