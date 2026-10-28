# Fond 360 dans le moteur : point d'étape sur c4 seul (terrain vague de nuit)
Branche `proto/ar-fond-jeu`. Rien de visuel n'est retenu. Lancer : `npm run dev` puis `/?map=pool&fond=c4` (référence décor 3D : `/?map=pool&decor=3d`). Réglages à l'œil : `&rep= &pied= &rot= &chroma= &intensite= &vig=`. Le paramètre `fond` ne marche qu'en développement.

**Fait.** Reprise sélective (pas de merge en bloc) : de `ar-artefacts` pool.py, pool_lib.py, pool_props.py, pool_bots.py, pool_density*.py/.sh, artefacts_controle.py, artefacts_scene.py, INVENTAIRE.md ; de `ar-fond360` fond360*.py/.mjs et `reports/arenes-v1/fond360/` ; `src/` et `pool_export.py` restent ceux de l'intégration. Export rejouable `pool_export.py -- export sans-decor` (70 objets retirés, 44 450 triangles, 2,3 Mo) et `-- export decor3d` (`pool-decor3d.glb`). Image : `fond360_post.py --coupe-bas 568 --bouclage miroir` (reflet coupé ; la coupe minimale laissait un buisson fantôme, vu à 100 %), WebP 3072×567, raccord 0,0. Moteur : `sky.ts` mode « bande ouverte » (cylindre ouvert R 250 m, un appel, jupe et ciel par bord de texture répété, vignette compensée), tokens `maps.pool.fond`, brouillard 30-120 m.
**Choix hors R-M, à valider :** 4 copies sur un tour (R-M disait 2) et pied −7°, car à 2 copies et −4° on ne voyait que des buissons ; `intensite` 0,5 et `chroma` 0,45 pour tenir les critères e et f (le fond devient gris ardoise, plus du bleu nuit).

| critère (captures ouvertes à 100 %) | |
|---|---|
| a. aucun raccord, 4 caps | OUI : centres des 4 caps à 1600 et tour de 360° en 72 images (`c4/tour-360.png`), aucune marche |
| b. horizon sous le haut de la clôture, ni vide ni chevauchement | OUI : ligne des pieds cachée par clôture et sol ; ciel prolongé au-dessus de l'image |
| c. pas d'étirement, cercles ronds | OUI pour buissons, château d'eau, lampes ; lune : NON MESURÉ en jeu (jamais dans le cadre), ronde sur le tour de 360° |
| d. net à 832×384 | OUI (contours d'encre francs, 3,4 px de texture par pixel d'écran, mips) |
| e. fond plus calme et plus sombre que le sol | OUI : saturation 0,43-0,49 contre 0,49-0,52 ; valeur 0,21 contre 0,78 (sans réglage : 0,60 contre 0,50, NON) |
| f. contraste héros/fond ≥ 3:1 | NON pour la protanopie (2,45 au pire) ; OUI en vision normale 3,05, deutan 3,46, tritan 3,27, sur la médiane du fond. Contre la moyenne 2,1 et contre les lampes 1,1 : NON |
| g. vignette compensée | OUI : ciel 0,0104 / 0,0102 / 0,0110 (gauche/centre/droite), contre 0,0071 / 0,0081 / 0,0074 sans |
| h. console propre | NON : 1 avertissement X4122 (shader du jeu), identique avant mon code (fcf51cc) et avec `?decor=3d` ; capture.mjs : 0 erreur |
| i. `npm run verifier` | OUI : « Tous les cas passent… ✓ built in 874ms… Images/seconde : 61 … Aucune erreur console. » exit=0 |
| j. autres maps inchangées | OUI sur le panorama : 0 pixel différent sur 319 488 pour archipel, galion, cuisine (caméra posée, avant fcf51cc / après). Images complètes : 1 258, 51 113 et 6 023 pixels diffèrent (mer, cordages, éclairs non gelés ; cuisine : écart max 1) |
| k. temps d'image et appels vs décor 3D | temps OUI (142,6 contre 142,5 i/s ; 1 % bas 69,6 contre 68,8 ; pire image 90,3 contre 90,5 ms) ; appels : p95 128 contre 127 (+1, NON strict), max 136 contre 144 ; triangles p95 62 482 contre 73 382 |
| l. rien d'interdit commité | OUI : aucun fichier d'environnement lu, `captures/` ignoré ; ajoutés hors rapports : `public/assets/sky/piscine/fond-c4.webp`, `public/assets/arenas/pool*.glb` (le build les copie dans `dist/` : à retirer avant la sortie) |

**Défauts vus à 100 % (critique d'abord).** (1) Le fond occupe 8,5 % de l'écran à 832×384 (6 à 10 % selon le cap) : une bande de 20 à 40 px sous le HUD, souvent coupée par gradins, fans et mâts ; ni ciel utile ni lune ; la caméra, pas l'image, en est la cause (R-M). (2) Le gazon 3D vert vif, vu à travers le grillage, jure avec le fond nuit : le même défaut existe sans fond. (3) 4 répétitions = 8 châteaux d'eau sur un tour, et le miroir double lune, tours et grues. (4) Gris ardoise terne face au décor 3D coloré (`planche-c4-vs-references-832-cap270.png`) : contraire à la décision « arènes beaucoup plus colorées ». (5) Les captures contre le bot montrent des effets (bulles, coups) ; les mesures sont faites avec un adversaire immobile.
**Non mesuré :** téléphone réel, mémoire GPU (≈ 9,3 Mo estimés), contraste du héros vermillon (le Knight sert de héros), build de production (mesures en serveur de développement).
**Pour les 7 autres :** un seul cadrage de bande (pied −7°, copies ajustées à la hauteur de l'image), `intensite` et `chroma` par candidat, `fond-tour` pour le raccord avant les captures, mesures sur monde gelé.
Images : `c4/` (832 et 1600, cap 0/90/180/270, avec et sans interface), planches `planche-c4-4caps-832.png`, `planche-c4-vs-references-832-cap270.png`, `planche-c4-vs-decor3d-1600-cap270.png`, `autres-maps/`, `post/`. Chiffres : `mesures.md`.
