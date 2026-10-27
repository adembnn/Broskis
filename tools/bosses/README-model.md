# Outillage de modélisation des boss (fiche #16)

But : produire des boss **riches en détails, à peau lisse, peints**, dans le budget mobile, sur le squelette KayKit Rig_Medium du jeu.
Preuve : `test_model.py` construit « Brutus » (videur géant ×2,2) et le passe dans le vrai moteur (`reports/bosses/modele/`).

| Fichier | Rôle |
|---|---|
| `model_kit.py` | volumes lisses, plis, bibliothèque de détails, poids de peau, test d'étirement, découpe, export |
| `texture_bake.py` | dépliage UV, matières peintes procédurales, cuisson de l'atlas, grade du jeu, vérifications |
| `test_model.py` | le personnage-test (sert de modèle à copier pour un vrai boss) |
| `preview.py` | aperçus Eevee, planches de poses (outil interne) |
| `lib.py`, `gary.py`, `engine-check.mjs` | inchangés (l'option `--dist`/`--h` et les mesures de scène ont été ajoutées à `engine-check.mjs`) |

Commandes (Blender 5.0, ~1 à 2 min de cuisson + ~25 s de corps) :

    blender --background --python tools/bosses/test_model.py -- --stage bake --size 1024 [--scale 2.2]
    node tools/assets/optimise.mjs assets-src/bosses/test/test.glb public/assets/bosses --texture 1024
    node tools/bosses/engine-check.mjs test --port 5331 --dist 9.2 --h 2.0      # caméra ×2,2 ; --dist 4.2 pour un boss à l'échelle du héros
    # régler les couleurs sans tout recuire (1 s de composition + 15 s d'export) :
    blender --background --python tools/bosses/test_model.py -- --stage regrade --boost 0.8 --hue 16 --sat 1.15

Étapes de `--stage` : `body` (argile du corps), `detail` (+ détails), `skin` (+ poids + test d'étirement + planche de poses), `bake` (tout, jusqu'au glb).
Si un script Blender plante, ne pas rester à l'attendre : l'addon MCP peut laisser le processus vivant (les scripts finissent par `os._exit(0)`).

## Principe

1. **Corps lisse unique.** Les volumes (ellipsoïdes, fuseaux, tubes à rayon variable : `kit.vol.blob/spindle/limb`) sont additionnés dans un seul
   bmesh, puis **fusionnés par remaillage voxel** (union SDF : les raccords muscle/graisse sont continus, pas de pièces qui glissent).
   Les plis sont des volumes **soustractifs** (`kit.cut.*`, booléenne). Lissage, puis **H** (~110k tris, sert à cuire et à poser les détails)
   et **L** (le mesh du jeu) par **QuadriFlow** (quads réguliers, boucles propres aux articulations, bien meilleur que la décimation).
   Chaque sommet reçoit l'id de matière du volume le plus proche : les vêtements sont des **coquilles un peu plus grandes** que la peau dessous.
2. **Détails posés sur la peau** (`kit.band` ruban/sangle/galon, `ridge` couture en relief, `stitches` points de couture, `rivets`, `plate`
   plaque biseautée, `item_geo` + `kit.det.torus/cylinder/box/blob` pour le reste, `tufts` mèches séparées) : les points guides sont projetés sur H
   (`kit.surf.snap`). Chaque pièce est un « item » rigide (ses sommets prennent la moyenne des poids de la peau dessous).
3. **Peau** (`kit.skin()`) : **transfert de poids** (Data Transfer, face la plus proche interpolée) depuis le corps du Barbarian KayKit, lissage topologique,
   os IK/contrôle repliés sur `hips`, **4 influences max**, normalisation. Test d'étirement `mk.stretch_test` sur les clips du jeu et du pack.
4. **Texture** (`texture_bake.bake`) : voir plus bas.
5. **Découpe** (`kit.split_groups()`) en un mesh par *groupe de visibilité* (`body`, `head`, `gear`...) : nom `<Boss>_<groupe>`, le jeu masque par préfixe.
   Un seul matériau (l'atlas) pour tous les meshes.

## Matières peintes (régions)

`kit.region(nom, kind=..., colors=(ombre froide, base, lumière chaude), scale=..., ...)` : jusqu'à 12 régions. `kind` : `skin` (+`blush`), `fur`,
`fabric` (+`quilt` matelassé, +`stripes=(freq, couleur)`, +`denim`), `leather`, `metal` (brossé + rayures), `foam`, `paint`, `plain`. `emit=True` alimente le masque d'émission.
Les matières sont **procédurales en coordonnées d'objet** (aucune couture) et cuites de H vers L. Passes : albédo, AO (48 éch.), usure d'arête
(pointiness), lumière du haut, masque d'émission. Composition numpy : albédo × rampe de teinte décalée (ombres froides, lumières chaudes) + usure d'arête.
Les mèches, rivets et points de couture n'ont pas d'îlot UV : ils pointent une rampe de couleur (14 px par matière) en bas de l'atlas.

### Compensation du grade du jeu (mesurée dans le moteur)

Le loader du jeu (`toonify`) garde la **texture** mais remplace le matériau : éclairage fort, lumière de bord blanche, ACES. Mesures sur Brutus (4 essais en moteur) :
- stocker l'albédo **sRGB exact** donne des couleurs délavées, pastel ; stocker les **valeurs linéaires telles quelles** (`enc=1.0`, la recette de `lib.bake_palette`) donne des couleurs franches ;
- ACES tire le orange vers le **rose** : décaler la teinte de **+16°** et saturer ×1,15 (`+26°` vire au jaune, `0°` reste saumon) ; `boost` 0,8 ;
- les **brins et petites pointes séparés blanchissent** (contour + lumière de bord sur des surfaces vues de biais) : faire les poils en **mèches volumiques fusionnées** dans la peau (voir `test_model.py`), pas en brins.
Réglages par défaut : `texture_bake.GRADE`. Un autre boss devra vérifier sa palette dans le moteur (`engine-check`), pas dans Blender.

## Réserver des os qui n'existent pas encore

    kit.reserve_bone_group("tail2", "tail1", kit.along_axis_weights(a, b, region_mask=lambda co: ...))
    kit.reserved_dump("assets-src/bosses/x/x_reserved.json")     # pour l'agent rig
    # après que l'agent rig a ajouté l'os à l'armature :  kit.apply_reserved()  (déplace la part de poids de l'os de repli vers le nouvel os)

Tant que l'os n'existe pas, tout le poids reste sur l'os de repli (le glb est valide).

## Échelle ×2,2 (point D)

Le boss est modélisé **à la taille du rig** (unités KayKit, pieds à z = 0) ; l'échelle est celle de **l'objet armature** à l'export (`kit.export(path, scale=2.2)`,
option `--scale 2.2`). Résultat mesuré : le glb contient `Rig` à l'échelle 2,2 (les meshes skinnés sont ses enfants), les 13 clips d'origine sont intacts
(translations d'os incluses : la course, le saut, la mort jouent en moteur), le glb optimisé garde l'échelle, et dans le moteur le boss fait ×2,19 le héros
(mesure à l'écran : Brutus à 9,2 de distance = Gary à 4,2). Aucune retouche de `src/` n'est nécessaire. Limites : le **hurtbox/physique** vient de l'entité boss, pas du glb ;
la caméra de combat doit reculer (~×2,2) ; l'animateur (`squashWrapper`) applique son échelle 0,7 par-dessus, comme pour le héros.

## Budgets (mesurés dans le vrai moteur, téléphone paysage, 915×412 @2x)

Brutus : 21 160 triangles, 3 meshes (6 appels de dessin avec les coques de contour ; Gary V1 : 48 appels, 25 matériaux), 1 matériau / 1 texture 1024, glb optimisé 1,99 Mo
(2048 : 5,2 Mo), VRAM texture 5,3 Mo (2048 : ≈ 21 Mo, hors budget R14 de 15 Mo pour tout le combat : rester à 1024 ; 2048 seulement pour un gros plan de cinématique).
Temps de cuisson mesurés : 63 s à 1024, 122 s à 2048 (PC 20 cœurs).
Les **coques de contour du moteur doublent les triangles** rendus (42 k pour 21 k de mesh) : compter ×2 pour le budget de rendu.

## Conseils aux designers

Ce qui marche bien : grosses formes simples et lisibles à 5 m (ventre, mâchoire, poings, épaules), vêtements en coquilles, barbe/crête/fourrure en **mèches volumiques épaisses**,
détails durs à l'échelle ≥ 2,5 cm (rivets, boucles, sangles, lunettes), 3 groupes de visibilité au plus pour les phases, pas de pièces fines isolées.
Ce qui marche mal : brins ou épines fins (disparaissent ou blanchissent), détails < 2 cm (sous la taille de voxel, 1,1 cm), cheveux longs ou capes (pas de physique : il faudra des os), vêtements amples qui
doivent glisser sur le corps, membres très gros écartés du squelette (les poids viennent d'un corps KayKit mince : épaules et ventre énormes s'interpénètrent en pose « bras le long du corps » ;
corriger avec un `kit.keep_detail` et des volumes d'épaule moins larges), couleurs sombres (le jeu les écrase), tout ce qui dépend d'une normal map ou d'un canal d'émission (le loader les ignore).
