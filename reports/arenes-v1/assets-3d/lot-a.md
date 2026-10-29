# Lot A : personnages du gymnase (D02 à D06)

Branche `assets/gym-lot-a` (partie de `assets/gym-lot0`). Tout ce qui suit a été relu à 100 % sur des rendus Blender ; les chiffres sont des sorties de commandes, collées plus bas.
Planche AVANT / APRES : `reports/arenes-v1/assets-3d/lot-a/planche-AVANT-APRES.png`. Pièces de preuve (JPEG) : `reports/arenes-v1/assets-3d/lot-a/preuves/`.

## Défauts restants (à lire d'abord)

1. **Corps contre étoile du ring : jamais ≥ 3:1.** Mesuré seul, au centre éclairé de l'étoile : héros 1,06, Charger 1,19, Heavy 2,15, Shooter 1,52, Lobber 1,64 (normal ; deutéranopie du même ordre). Cause : l'étoile a une luminance moyenne (Y de 0,08 à 0,21 selon l'éclairage) qui tombe au milieu de celles des cinq corps (vermillon, gris #6F6A64, menthe, noir) ; aucune couleur de la palette B ne peut passer 3:1 contre elle à la fois pour le Charger gris et pour le héros. **Ce qui passe** : le contour d'encre contre l'étoile, **≥ 3,86:1 en normal et en deutéranopie pour les cinq** (3,96 Heavy, 5,44 Shooter, 5,69 héros...). La séparation vient donc du contour, pas du corps. Recommandation pour le lot du ring : foncer l'étoile (Y ≤ 0,05) ou l'éclaircir franchement ; je ne touche pas aux couleurs de bots choisies par Adem.
2. **Heavy et Lobber ont le même gris-menthe médian** (écart de couleur en deutéranopie : 2 sur 100 ; contraste 1,04:1). Ils se distinguent par la silhouette (2,40 m + bouclier contre 1,80 m, crâne) et non par la couleur moyenne. Le Lobber n'est pas dans le roster de `gym3.py` (4 personnages) : je l'ai rendu à part pour vérifier la chaîne.
3. **Héros trop vif à la lumière** (D02, partie lumière) : rendu `[205, 78, 13]` au centre du ring contre `#AF430B` = `[175, 67, 11]` en albédo. La cause est `KEY` / `hero_key` (`gym3_common.py`, `gym3_rendu.py`, `audit_gym_assets.py`), hors de mon périmètre. Le modèle reste le chevalier KayKit repeint, sans masque ni sweat de catch.
4. **Traits noirs fins aux jonctions**, 2 à 4 px à 100 % en gros plan : sous le menton (tête / col), aux tempes du chevalier, près de l'écusson de sa poitrine, entre la jupe et le haut des jambes. Ce sont des morceaux de coque vus par un interstice entre deux pièces du modèle ; à la distance de jeu ils tombent sous le pixel. Pas de correction générique trouvée (la fermeture morphologique et la coque unique torse + bras ont réglé les autres cas).
5. **Pied : coin effilé de la coque au contact du sol** (vue de face rasante, `d16_pieds_face`). La coque est bornée juste sous la semelle ; le coin vient de la coupe par le plan du sol, il est lisse mais pointu.
6. **Coque polygonale de près** : budget de 250 triangles par jambe, 900 par tête ; les segments de contour se devinent à 100 % sur les bottes et le crâne.
7. **Dos du bouclier du Heavy tout menthe** : de derrière, une grosse masse claire. Sa main traverse le bouclier de face (poing menthe sur le disque noir).
8. **Cadrages de `gros-plans.json` (hors périmètre)** : c01 et c02 coupent la tête du héros (caméra à y = 2,0 pour un personnage posé à 1,13), c03 coupe celle des bots et le 4e personnage sort du champ. J'ai donc fait mes propres gros plans (`gym3_persos_rendu.py`, mode `details`).
9. **Source du modèle, non retouchée** : l'écusson de poitrine du chevalier est une étoile éclatée à 8 pointes ; la fourrure du Heavy (ceinture, col) est une dent de scie dessinée dans le modèle.
10. **Local Kid** : la chaîne marche (voir plus bas) mais son masque, posé sur la tête, laisse des arcs d'encre intérieurs autour du bandeau ; à revoir avec le modèle définitif.

## Ce qui est corrigé, avec la cause

| Défaut | Cause | Correction |
|---|---|---|
| D04 contour hérissé (éclats aux manches, mains, genoux, ceinture, coque brisée dans les plis) | `weld_hull` décalait chaque sommet le long de sa normale ; dans un pli étroit deux faces voisines se croisent | `gym3_hull.py` : la coque est l'isosurface « distance = épaisseur » du maillage soudé (nœuds Mesh to SDF Grid et Grid to Mesh, voxel 0,012), fermeture morphologique de 0,02, décimation, puis garde-fou : tout sommet à moins de 0,8 × t de la surface complète est repoussé. Les îlots engloutis (yeux, sourcils, boucle) n'ont plus d'anneau. Orientation en bloc d'après le volume signé : `recalc_face_normals` retournait les poches fermées entre deux surfaces et les montrait comme des traits noirs sur la peau. Torse et bras sont **un seul maillage et une seule coque** (plus de fentes de profil). |
| D04 contour absent sur la cape | feuille ouverte : pas de volume à gonfler | la coque enveloppe la feuille des deux côtés : la cape a un contour |
| D05 bas de cape en dents de scie | rangées de sommets en zigzag dans le modèle | `hem_cape` : repérage de la dernière rangée régulière et coupe horizontale 2 cm plus bas ; bord droit net |
| D06 torse et jambes froissés | 3 bandes de ton cuites dans chaque case de palette tombaient au hasard sur les facettes ; normales d'origine du glb | chaque case de palette est **un aplat** ; sommets soudés par position, normales d'origine retirées, arêtes vives seulement au-dessus de 48° |
| D03 bots bleus sur l'étoile bleue, pas de signe de type | teintes choisies contre le parquet ; décisions #14 / #15 non appliquées | profils `gym3_persos_profils.py` : option B de la piscine (Charger #6F6A64 + vert acide #B9E21F, Shooter #2C2927 + crème #F6E4B0, Heavy #151312 + menthe #7FE0B0, Lobber #4A4541 + blanc #F2F2F2) ; proportions de la piscine (Charger 1,45 m, Shooter 2,00 m fin, Heavy 2,40 m large ×1,30) ; **bouclier du Heavy** (modèle KayKit relevé face à l'adversaire, disque noir) avec un **anneau menthe plat sur sa face** |
| D41 épaisseur d'encre incohérente entre personnages | 0,06 local fixe, donc 4,7 cm à 6,3 cm | 4,8 cm monde pour tous (plancher local 0,042 pour le Heavy) |

## Décisions que j'ai prises

- Les teintes et hauteurs passées par les appelants (`character('rogue_hooded', '#1F78C8', 1.65, ...)`) sont **ignorées pour les modèles de bots** : le profil gagne. Les appelants (`gym3_rendu.py`, `audit_gym_assets.py`, `gym3_inventaire.py`, `gym3_checks.py`) n'ont pas été modifiés ; leurs teintes bleues sont désormais sans effet. Interrupteur : `BOT_PROPORTIONS` dans `gym3_persos_profils.py`.
- Le héros garde tissu et armure en vermillon `#AF430B` ; cuir, peau, cheveux et or gardent leur identité (la ceinture est donc claire, le tissu vermillon).
- Pour tout autre modèle de héros, le profil « hero » s'applique ; un atlas qui n'est pas la palette KayKit (`*_texture`) garde ses matériaux et ses normales (cas du Local Kid).
- Budget de triangles tenu à **moins de 8 000 par personnage** sur consigne du coordinateur (voir plus bas), en fusionnant torse et bras et en baissant les budgets de coque.

## Budget de triangles (consigne : chaque personnage sous 8 000)

Sortie de `gym3_checks.py` (sources + coques, bouclier du Heavy compris) :

| Personnage | Sources | Coques | Total | Solde sous 8 000 | Avant (lot 0) |
|---|---:|---:|---:|---:|---:|
| `perso_hero_knight` | 4 238 | 3 146 | **7 384** | 616 | 8 464 |
| `perso_bot_rogue` | 4 011 | 3 150 | **7 161** | 839 | 8 010 |
| `perso_bot_barbarian` (avec bouclier) | 4 410 | 3 480 | **7 890** | **110** | 8 246 |
| `perso_bot_mage` | 4 119 | 3 150 | **7 269** | 731 | 8 226 |
| Total des 4 | | | **29 704** | | 32 946 (−3 242) |

La scène hors personnages reste à 73 390 (inchangée par ce lot). Marge du Barbarian : 110 triangles seulement ; si le bouclier gagne des détails, baisser `('body', 1500)` dans `HULL_TRIS` (`char_lib.py`). Local Kid (4 pièces, hors roster) : 7 548.

## Preuves (sorties réelles)

**1. `gym3_checks.py -- --out=checks-lot-a`** (fichier : `reports/arenes-v1/assets-3d/gymnase/checks-lot-a.json` et `.md`) :
```
CHECKS {"objets": 103, "groupes": 64, "triangles_scene_hors_persos": 73390, ..., "coque_pointes": 0, "coque_plis": 4220, "facettes_60": 17666}
perso_hero_knight        {'plis': 0, 'pointes': 0}  total 7384
perso_bot_rogue          {'plis': 0, 'pointes': 0}  total 7161
perso_bot_barbarian      {'plis': 0, 'pointes': 0}  total 7890
perso_bot_mage           {'plis': 0, 'pointes': 0}  total 7269
```
Le total `coque_plis` de 4 220 est celui des accessoires de la scène, que ce lot ne touche pas ; la ligne de base du lot 0 en comptait 5 249, soit 1 029 sur les personnages (jusqu'à 154 sur la seule capuche du Rogue). **Les 4 personnages sont maintenant à 0 sommet de coque avec `coque_plis` non nul, et à 0 pointe** (`coque_pointes` valait déjà 0 par construction). Une limite du contrôle : son seuil est fixe (0,03 absolu pour t = 0,06), c'est pourquoi le plancher local du Heavy est à 0,042.
`gym3_checks.py -- --vs=` plante sur une ligne de base qui n'a pas ces objets (`AttributeError: 'NoneType' object has no attribute 'get'`, `diff_vs`, script hors périmètre) ; je n'ai pas utilisé `--vs` pour la sortie finale.

**2. `audit_gym_assets.py -- close` (c01 à c03) et `-- inv` (inventaire 60 à 63)** : exécutés sur le code final, ouverts à 100 %. Images : `preuves/c0{1,2,3}_*-AVANT.jpg` et `-APRES.jpg`, `preuves/inventaire-60-63-APRES.jpg`. Défauts relevés dans ces rendus : voir 3, 4, 5, 7 et 8 ci-dessus. Pas d'inventaire AVANT sauvegardé (le dossier est ignoré par git) ; l'AVANT est dans la planche (mêmes cadrages, code du lot 0).

**3. Contraste héros / bots / étoile** (`gym3_persos_mesures.py`, memes definitions WCAG et simulations que `gym3_mesures.py`, chaque personnage seul au centre éclairé de l'étoile) :
```
contour/etoile  hero 5.69 (deutan 5.58)  charger 6.11 (5.98)  heavy 3.96 (3.86)  shooter 5.44 (5.33)  lobber 5.37 (5.26)   -> >= 3:1 normal et deuteranopie : 5 sur 5
corps/etoile    hero 1.06 (1.22)  charger 1.19 (1.13)  heavy 2.15 (2.24)  shooter 1.52 (1.45)  lobber 1.64 (1.72)         -> >= 3:1 : 0 sur 5
```
Détail complet (5 vues, paires corps / corps) : `preuves/mesures-contraste.txt`.

**4. `gym3_mesures.py`** (héros contre sol, rendus de combat de `gym3.py`, mêmes seuils ; avant entre parenthèses, `preuves/mesures-gym3-AVANT.txt`) : combat1 normal 3,97:1 / deutan 3,52 (avant 5,47 / 4,96) ; combat2 5,11 / 4,42 ; combat3 5,50 / 4,91 ; combat4 5,34 / 4,78. Tous ≥ 3:1 dans les quatre vues. Baisse sur combat1 : le héros y est plus clair (lumière du héros, défaut 3), le sol aussi.

**5. `python tools/maps-blender/gym3_audit.py`** : `54 PASS / 0 FAIL sur 54 cases` (seuils inchangés). Les textures de personnages ne figurent pas dans cet audit ; chaque case de palette est un aplat, au plus 6 couleurs dominantes par personnage.

## Chaîne d'encre pour The Local Kid

Extrait de `hero/local-kid` (`public/assets/characters/local-kid.glb`) dans un dossier temporaire, chargé avec `GYM_CHAR_DIR=<dossier>`, puis `character('local-kid', '#AF430B', 1.8, 'idle')` : 4 pièces (`head`, `hoodie`, `limbs`, `mask`), contour continu et lisse sur tout l'extérieur, matériaux et normales d'origine conservés, **7 548 triangles**. Image : `preuves/localkid-chaine-APRES.jpg`. Aucun fichier du Local Kid n'est ajouté à cette branche.

## Hors périmètre, à traiter ailleurs

- `gym3_common.py` : `KEY` / `hero_key` trop fort pour `#AF430B` (défaut 3).
- Lot de l'anneau / de l'étoile : luminance de l'étoile (défaut 1).
- `audit_gym_assets.py`, `gym3_rendu.py`, `gym3_inventaire.py`, `gym3_checks.py` : leurs teintes de bots sont obsolètes (ignorées) ; `gros-plans.json` : cadrages (défaut 8) ; `gym3_checks.py` : `diff_vs` plante si la ligne de base n'a pas l'objet ; seuil de pli fixe à 0,03.
- Moteur : rien de changé dans `public/assets/` ni `src/` (le jeu charge les glb KayKit d'origine). Le contour du jeu reste celui de son post-traitement ; ce lot corrige la chaîne de rendu des arènes et celle des audits.

## Fichiers

Modifiés : `tools/maps-blender/char_lib.py`, `tools/maps-blender/gym3_hull.py`.
Nouveaux : `gym3_persos_forme.py` (soudure, normales lissées, bas de cape, orientation du bouclier et anneau), `gym3_persos_profils.py` (types, palette, signaux), `gym3_persos_rendu.py` (fiches, gros plans, bande, mesures), `gym3_persos_mesures.py` (contraste), `reports/arenes-v1/assets-3d/gymnase/checks-lot-a.{json,md}`, `reports/arenes-v1/assets-3d/lot-a/`.
Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_persos_rendu.py -- details|fiches|bande|mesures --out=<dossier> [--ink=parts|FF00FF] [--studio] [--hide=Head]` ; `--ink=parts` colore chaque coque pour voir qui dessine quel trait.
