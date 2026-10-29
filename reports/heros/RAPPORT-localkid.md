# The Local Kid : passe de défauts + version fille (fiches #36, #37) · branche `hero/local-kid`, non fusionnée

## Défauts d'abord (captures du moteur ouvertes à 100 %, avant/après dans `planche-avant-apres.png`)
- **Les cheveux ressemblent maintenant à une casquette lisse.** Plus de pointes (de dos et de dessus ce n'est plus un hérisson), mais la coupe courte n'a que 3 volumes (mèche de devant, deux côtés, épi de couronne) : lisible, un peu sage.
- **Le trou d'œil du masque reste polygonal** (14 points) et montre la tranche blanche du papier : effet « lunettes » atténué, pas supprimé. Le masque de près est net (décalque 384 px, 3× plus de pixels qu'avant).
- **Poche kangourou peinte** (plus de coussin) mais sombre ; **la capuche** est un bourrelet de nuque, plus un sac ; le nez est un renflement de la peau, sans contour de clown ; les poings ont 3 doigts et un pouce.
- **Signe de dos** : grande étoile crème cerclée d'encre sur le dos du sweat (≈ 25 px de large à 832×384), lisible dans les 7 poses de dos ; la capuche ne la cache plus.
- **Peau** : mesure remplacée par une comparaison au Knight clip par clip (`etirement-comparaison-knight.txt`, aretes > 3 cm, max / p99 / compression au 1er centile, tolérance 10 %) : **37 clips sur 42 au moins aussi bons**. Restent pires : `Hit_A`/`hit` (p99 +8 %, compression), `Holding_A` (max +13 %), `Melee_2H_Attack_Chop` (max +13 %), `Ranged_Bow_Aiming_Idle` (p99 +23 %). Le pincement du coude sur `cheer` a disparu à l'écran. Manches et jambes amincies, plus d'anneaux et de fenêtres de poids plus larges aux articulations.
- **Sweat** : l'étude (`etude-sweat/`) montre que l'albédo ne rend pas plus vif : de `#862A05` à `#B33A0C` l'affiché passe de `#9C3F24` à `#9E5936`, il se **ternit**. Le plus proche de la référence qui tient 3:1 est `#A0300A` (affiché `#AA4025`, contraste 3,3 à 3,6, deutéranopie 2,92 à 3,26). Je **garde le `#862A05` livré** (minimum 3,30 en deutéranopie). Le contour d'encre contre le sol mesure **9,0 à 10,4:1 dans les 4 modes** : c'est lui qui sépare le héros du sol, le sweat n'est que le remplissage.
- **Perf, palier lourd expliqué** (`perf-palier.txt`, 3 héros contre 3 Knight, build de production, machine au repos) : le jeu choisit son palier de qualité par un micro-banc GPU lancé en même temps que le chargement, et le palier (bas ou moyen) dépend de qui finit en premier. Résultat : **2 Knight sur 3 et 1 héros sur 3** sont passés en « moyen » (ombres, 46 000 à 60 000 triangles) contre 29 000 en « bas ». La loterie vient du banc, pas du modèle. La conclusion de la fiche #36 (« 3 héros sur 3 ») était donc un hasard d'échantillon.
- **Version fille** construite, pas de défaut visuel nouveau repéré, mais 4 924 triangles : 76 sous la limite.

## Livré
`local-kid.glb` (garçon, masque porté), `local-kid-up.glb` (masque relevé), `local-kid-girl.glb` (fille) ; 460 Ko chacun ; 41 os et 13 clips du Knight, `handslot` gardés. 4 meshes sur **2 textures de 512 px** (`main` : visage 256 px, étoile, poche, rampes ; `mask` : masque seul) : 2,66 Mo de mémoire vidéo contre 5,32 Mo pour le Knight ; 8 appels de dessin contre 12. Audit de textures **0 FAIL sur les 8 images livrées** (seuils inchangés). Contraste sweat/sol, 28 mesures garçon : minimum 3,63 normal · 4,30 protanopie · 3,30 deutéranopie · 3,61 tritanopie ; fille : 3,59 · 4,28 · 3,25 · 3,57 (`moteur/contraste*.txt`). `npm run verifier` : sortie 0 (`verifier.txt`).

## Version fille (choix tranché, sans question)
Un seul corps, un seul squelette, mêmes poids, même sweat, même masque, mêmes textures : tenues, animations et textures restent partagées. Elle change par **la coiffure** (cheveux longs ramassés en queue de cheval, élastique rouge du sweat, mèches latérales qui encadrent le visage) et **la capuche** (bourrelet un peu plus petit et plus haut). La queue est rigide sur la tête (pas d'os de cheveux : à ajouter plus tard si on veut qu'elle balance). Accès : `?hero=localkid-girl` ; construction : `node tools/heros/build-localkid.mjs --only girl`. Planche : `planche-garcon-fille.png`.

## Décisions prises (validées par Adem)
Masque porté ; sweat brique ≥ 3:1 ; `teamGlow` et `inkScale` gardés dans `loader.ts`.

## Pas fait
Tenues (merch), animations propres au héros (victoire sans masque), os de cheveux, entrée au catalogue `persos.ts` (le héros passe par `?hero=…`), test en joueur 2, KTX2.
