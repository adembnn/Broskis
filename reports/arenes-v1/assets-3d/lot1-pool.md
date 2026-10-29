# Lot 1 · Textures et feuilles (piscine, fiche #13)
Branche `assets/pool-lot-1` (base `audit/piscine-assets`). Lignes de l'audit visées : L1 (lignes), L2, L6, L7, L18, M4, M6, M8, T3, T4, T7. Aucune question posée, choix notés ci-dessous.

## Ce qui est fait (commandes : `sh tools/maps-blender/tex_cartoon_lot1_run.sh`, tout part de feuilles B2 régénérées)
- **Gouttières** (T4) : `tex_cartoon_gouttieres.py`. Une gouttière = bande de bord de la case dont chaque ligne copie la voisine intérieure. Règle : côté déjà uniforme sur 4 px ou plus (joints blancs des carreaux) : intact ; sinon la bande de 4 px copie la ligne située à 4 px du bord. 19 cases sur 69 modifiées (dalles, `city`, `dd`, une case `density`). Branchée dans `tex_cartoon_normalize.py`.
- **Cases refaites nettes** (`tex_cartoon_lot1.py`, dessinées à 4x puis réduites, encre 4 px et plus) : distributeur `d_vend` (L6, c'était un gratte-ciel), panneaux `d_sign_swim` et `d_sign_star` (L7, étoile en un seul ton, soleil au centre), buvette `plaster_a` (L3/T3 : rayures verticales teal/crème, rien à couper), 3 dalles sans la tache sombre du milieu (L2 gradins, L1 « taches brunes »), fans `fan_a/b/c` en carton plat sans bande ni dégradé (M4), contour de lune épaissi (M8).
- **Ciel** (T7) : 4096x2048 -> 2048x1024.
- Choix : ciel à 2048 et non 1024 (encre du contour à 2 px au lieu de 1) ; gouttière de 4 px et non 8 (8 px effaçait les joints blancs des carreaux du bassin).

## Mesures (sorties réelles)
```
gouttières avant : RESUME : 69 cases ; gouttiere min 1 px, mediane 10 px, cases sous 4 px : 19 ; ecart moyen de bord avec la voisine 0.312
gouttières après : RESUME : 69 cases ; gouttiere min 4 px, mediane 8 px, cases sous 4 px : 0 ; ecart moyen de bord avec la voisine 0.322
poids avant : TOTAL 95.4 Mo decodes, 11 images, GLB 4.54 Mo      (ciel 44.7 Mo)
poids après : TOTAL 61.9 Mo decodes, 11 images, GLB 4.69 Mo      (ciel 11.2 Mo)
audit : python tex_cartoon_audit.py tout -> APRES : 131 PASS / 0 FAIL sur 137 cases (6 VIDE)  [seuils inchangés]
```
Détails : `lot1-gouttieres-avant.txt`, `lot1-gouttieres-apres.txt`, `lot1-poids-*.txt`, `lot1-audit-textures.txt`. L'état « avant » de l'audit (dossier `tex-cartoon-test/B1`) n'existe pas dans le dépôt : `tex_cartoon_audit.py` le saute avec un message au lieu de planter (seule modification de ce fichier, aucun seuil touché).
« Avant/après » des rendus : GLB d'origine contre le même GLB dont les 10 feuilles sont remplacées (`tex_cartoon_poids.py echanger`), mêmes UV, rendu `tex_cartoon_rendus.py --glb` (copie de `audit_piscine_inventaire.py`). Planche : `lot1-pool-avant-apres.jpg` (000, 004, 009, 037, 038, 099).

## Relu à 100 % : artefacts restants (rien n'est « propre »)
- **000 plage** : les fines lignes claires **sont toujours là, identiques**. Preuve que ce n'est pas la feuille : aucun des 2294 triangles de `terrain` ne chevauche deux cases (script ad hoc, 0 sur 2294) et les gouttières n'ont rien changé. Cause probable : fentes de géométrie entre faces du quadrillage de dalles. À traiter dans le lot 2 (`pool_density_v2.py`). Dalles : plus de taches, bordure d'encre plus épaisse en haut et à gauche ; les arêtes des dalles gardent un liseré clair.
- **004 gradins** : plus de tache ni de marche de ton, mais le mur reste des **bandes horizontales étirées** (la case dalle, 11 texels/m, vue sur une face de 20 m). Un vrai gradin demande une case dédiée et des UV : lot 0/3 (`pool_props.py`).
- **009 buvette** : rayures nettes, plus aucun pois coupé ; le dessus (case dalle) est uni, sans résidu visible sur la planche finale.
- **037 distributeur** : lisible comme un distributeur ; les canettes sont **coupées et tronçonnées au coin** (fenêtres d'UV aléatoires de `_uv_box`, lot 0) ; bord un peu mou (rendu 768).
- **038/044-046 panneaux** : trait propre, plus de poils d'encre ; la **couture verticale** (deux moitiés d'UV décalées) reste : lot 0.
- **099 chevalet** : le texte « SOLD OUT 14/14 » est net dans la feuille (décalque de 270 px) mais reste un peu mou dans le rendu ; **dos du panneau toujours nu** (géométrie).
- **M6 `banner_nigel` : non corrigé.** Le texte miroir vu de dos vient d'une face arrière qui réutilise les mêmes UV : il faut une face arrière aux UV retournés (géométrie, `pool_props.py` ou `pool.py`), pas une texture.
- **T3 densité de texels** : relevée seulement là où la case est dédiée (vitrine, panneaux). Sur les grandes faces (stands, snack) elle dépend des UV (10 à 50 texels/m) : hors de mes fichiers.
- Non touchés : cases de `hsA/B/C` (décor lointain retiré par le lot 4), margelle `coping_*` (lot 2). Le cartonnage `cardboard` (feuille `props`) garde ses 3 bandes : ce sont les tons du cartoon, pas un dégradé cuit ; le « dégradé » vu vient de la lumière du moteur.
- Risque de fusion : les 3 dalles et `plaster_a` sont repeintes par `tex_cartoon_lot1.py` après `pool_density_v2.py` ; si le lot 2 repeint ces cases, retirer l'appel correspondant pour ne pas écraser son travail.

## Fichiers
Nouveaux : `tex_cartoon_gouttieres.py`, `tex_cartoon_lot1.py`, `tex_cartoon_lot1_run.sh`, `tex_cartoon_poids.py`, `tex_cartoon_rendus.py`, `tex_cartoon_planche.py`, `tex_cartoon_uvmesure.py`. Modifiés : `tex_cartoon_normalize.py` (3 appels), `tex_cartoon_audit.py` (saut du B1 absent), `pool_signs_b2.py` (fans, lune), `tex-densite/density.png`.
Pas de nouvel export de `pool.glb` : le lot 6 s'en charge (les feuilles sont prêtes dans `tex-densite/_B1x`).
