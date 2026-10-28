# R-M · Monter le fond panoramique dans le moteur (projection, échelle, parallaxe, sol, mémoire, animation)

Décision débloquée : comment afficher l'image de fond derrière l'arène pour qu'elle soit belle sur téléphone (832×384, Galaxy A55). Rien de visuel n'est retenu ici : ce sont des calculs et des règles à tester sur capture. Aucun code écrit dans le moteur, aucun appel payant. Les calculs ont été exécutés en Node (script jetable, non commité) ; leurs sorties sont citées.

## 1. Réponse en 10 lignes

1. **La cause du « pas de ciel » est la caméra, pas l'image.** Sur téléphone (plein écran, FOV vertical 45°), la caméra regarde 19° vers le bas en moyenne (de 12° à 27° selon la distance aux adversaires). Le haut de l'écran est donc à **+3,5° au-dessus de l'horizontale**. Tout ce que le fond peut montrer tient dans une bande de **+3,5° à −7°** (≈ 90 px sur 384), collée en haut de l'écran, sous le HUD.
2. Une grande image de ciel est donc inutile. Le fond est un **bandeau de skyline de 20 à 25 % de la hauteur d'écran**. Un ciel n'est visible que si la skyline est très basse (§4).
3. **Projection : garder le cylindre**, ouvert en haut et en bas, limité à la bande utile (−12° à +18°). Même qualité qu'une sphère ou un cube sur cette bande, trois fois moins de pixels qu'un cube, quatre fois moins qu'un équirectangulaire 4096×2048.
4. **Échelle : le rayon ne change pas la taille apparente.** Seul l'angle compte. Les façades étaient 1,3 à 1,5 fois trop grosses parce que l'image est cuite depuis le centre alors que la caméra voit le mur du fond à environ 15 m de plus (facteur 0,73 à 0,77). Fixer la taille par des angles cibles (§4).
5. **Rayon 250 m**, fixe dans le monde, centré sur l'arène. Parallaxe douce : 0,23°/m de déplacement caméra. Pas de rotation truquée.
6. **Parallaxe utile = un plan 3D à mi-distance** (maisons et arbres fusionnés à 40–90 m, 0,6 à 1,4°/m), pas un deuxième cylindre peint. Il existe déjà en 3D, à un seul appel de dessin.
7. **Résolution : 3072×512, 2 répétitions** = 17 px/° contre 16 px/° demandés à l'écran du A55. C'est deux images générées de 1536 px de large collées côte à côte (90° chacune). Pas d'agrandissement nécessaire.
8. **Mémoire : WebP ne réduit que le téléchargement.** Sur le GPU, l'image reste en RGBA 8 bits (≈ 8 Mo pour cette bande). Le format compressé KTX2 la ramène à ≈ 2 Mo.
9. **Étalonnage : `toneMapped: false` ne sert à rien dans ce moteur** (rendu dans une cible intermédiaire). Le fond subit donc le ton ACES, la saturation globale, la teinte du décor et une vignette qui l'assombrit de 30 à 60 % exactement là où il se trouve (§9).
10. Éléments animés : lune, grande roue, faisceaux en petits sprites ; fenêtres qui scintillent via le canal alpha de la bande ; nuages par décalage UV. Total +2 à +4 appels de dessin.

## 2. Ce que fait le code aujourd'hui (lu, pas supposé)

- `src/scene/maps/sky.ts` : cylindre de rayon 300 m, 96 segments, vu de l'intérieur (`BackSide`), hauteur déduite de l'image (`2πR/répétitions × h/w`), 2 bouchons colorés (`haut`, `bas`), `MeshBasicMaterial` sans brouillard, `renderOrder −1000`, `depthWrite false`. Position verticale : `(horizon − 0.5) × h`, c'est-à-dire que la ligne d'horizon peinte tombe à y = 0 (le sol), donc à −0,7° vu d'une caméra à 3,6 m.
- `compenser()` (shader) : inverse la saturation de `postfx` (`chroma / decor.saturation`) et mêle `brume` du brouillard.
- Caméra : `src/scene/camera/tokens.ts` (6,5 m derrière, 3,6 m au-dessus, 2 m de côté, visée à 62 % vers l'adversaire, point visé à −0,4 m), `fovSolo 45`, `fovScinde 55`, caméra `far = 400` (`src/core/ctx.ts:82`). Choc de FOV +4°, zoom K.O. −12°.
- `src/scene/render/postfx.ts` : vues → bloom (seuil 0,85) → `ColorGrade` (saturation, teinte × `decor.teinte`, vignette `darkness 1.2`) → `OutputPass` (ACES, exposition 1,1). Rendu en cible `HalfFloat` 4× MSAA.
- Tactile : pixel ratio = min(devicePixelRatio, 2) : le A55 (2,8125) rend en 1664×768 réels.
- Les tokens `maps.piscine` ne sont pas dans cette branche (seuls archipel, galion, cuisine, gym) ; les valeurs de brouillard de la piscine sont donc inconnues ici.

## 3. La géométrie qui décide de tout

Formules (calcul exécuté en Node) :

- Inclinaison de la caméra vers le bas : `pitch = atan((3,6 + 0,4) / hypot(6,5 + 0,62·D, 2))`, D = distance entre combattants.
- Fraction de hauteur d'écran (depuis le haut) d'un point d'élévation e : `y(e) = 0,5 − tan(e + pitch) / (2·tan(FOV/2))`.
- Pixels par degré au centre : `H_css / (2·tan(FOV/2)) · π/180` = **8,09 px/°** (CSS, 384 px, FOV 45), 16,2 px/° en pixels réels sur A55 (×2).
- Champ horizontal à 832×384 : **83,8°** en plein écran (FOV 45), 96,9° seulement avec le FOV de l'écran scindé (55°). Le rapport R-K a pris les 96,9° ; sur téléphone c'est 83,8°.

| D (m) | 2 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|
| inclinaison | 26,6° | 23,5° | 19,0° | 15,9° | 13,6° | 11,9° |
| haut d'écran (élévation) | −4,1° | −1,0° | +3,5° | +6,6° | +8,9° | +10,6° |

Conséquence : à D = 2 m le haut de l'écran est sous l'horizontale, le fond disparaît presque. Pendant le zoom K.O. (FOV 33°, haut d'écran à −2,5° à 19°) il disparaît. Le fond est donc toujours un accessoire du haut de l'écran, jamais une fresque.

Où tombent les choses à D = 8 m (inclinaison 19°) : un sol à 30 m est à −6,8° (y = 24 %), une clôture de 2 m à 25 m à −3,7°, un toit de 10 m à 45 m à +8,1° (hors écran). Un bâtiment de 10 m n'entre en entier qu'à plus de 100 m (toit à +3,7°).

## 4. Rayon, échelle, hauteur d'horizon

**Rayon.** Pour un cylindre aussi loin, la taille apparente ne dépend que de l'angle sous-tendu : le rayon n'apparaît pas dans la formule. Il règle deux choses : la parallaxe (`57,3/R` °/m : R = 90 → 0,64 ; 250 → 0,23 ; 350 → 0,16) et l'erreur d'échelle quand la caméra n'est pas au centre (± distance au centre / R). La caméra s'éloigne du centre jusqu'à ≈ 14–16 m (ring de 16 m de côté + 6,5 m de recul). R = 250 donne ± 6 % ; R = 300 ± 5 % ; R = 90 donnerait ± 17 %. Plafond : `far = 400`, donc R + 16 ≤ 384. **R = 250.**

**Pourquoi les façades étaient trop grosses.** Cuites au centre à ≈ 45 m, elles sont vues par la caméra à 45 + 15 m : taille réelle 0,75 × la taille cuite (calcul : 45/60, 50/65 = 0,77, 40/55 = 0,73). Règle : ne jamais exprimer l'échelle en mètres depuis le centre ; l'exprimer en **degrés d'écran**. Si on garde le Blender actuel, réduire les bâtiments à ×0,75 autour de leurs pieds avant de recuire.

**Angles cibles** (8 px/° à l'écran) : maison 5–6° (40–50 px), tour ou grande roue 8–9° (65–73 px), skyline entière ≤ 9° (≤ 20 % de l'écran, règle 2 de R-K). Largeur de l'image : 1° = 17 px de texture.

**Hauteur d'horizon.** On ne peut pas verrouiller « l'horizon à y % de l'écran » sans mentir : à 12–27° d'inclinaison, la ligne des pieds bouge de ± 55 px. Trois méthodes :

| méthode | effet | coût | avis |
|---|---|---|---|
| physique (rien) | la skyline monte et descend avec la caméra, comme le sol 3D | 0 | **par défaut** |
| verrou doux | `y_cyl += R·(tan(e_p − k·(pitch−19°)) − tan(e_p))`, k = 0,5 : la skyline ne bouge que de ± 3° | par vue (`onBeforeRender`, déjà utilisé pour l'éclair) | à tester si le bandeau saute trop à l'œil |
| verrou total (k = 1) | ligne fixe à l'écran | idem | refusé : pieds flottants par rapport au sol, parallaxe vue de travers |

**Où poser la ligne des pieds.** Elle doit tomber derrière le décor 3D proche qui cache la jonction (clôture, gradins, lampadaires). Formule : `e_p = atan((h_cache − H_caméra)/d_cache)` ; clôture de 2 m à 25 m : −3,7° ; sol 3D qui s'arrête à 30 m : −6,8°. Recommandé : **`e_p = −4°`**, à régler ± 2° sur capture. Position du cylindre : `y_c = H_cam + R·tan(e_p) + (horizon − 0,5)·h` = 3,6 − 17,5 + (0,80 − 0,5)·130,9 = **+25,4 m** pour `horizon = 0,80` (ligne des pieds à 80 % de la hauteur de la bande).

**Ce que donne e_p = −4° à l'écran (inclinaison 19° | 13,6°)** :

| haut des toits | ciel visible | skyline |
|---|---|---|
| +4° | 0 px | 68 px (18 %) \| 69 px |
| +2° | 14 px (4 %) \| 63 px | 54 px (14 %) \| 51 px |
| 0° | 32 px (8 %) \| 80 px | 35 px (9 %) \| 34 px |
| −2° | 50 px (13 %) \| 97 px | 18 px (5 %) \| 17 px |

Les règles 1 (≥ 14 % de ciel) et 2 (skyline ≤ 20 %) de R-K ne tiennent ensemble qu'avec des toits à ≈ −2° (skyline de 18 px) en plein écran à 19°. À FOV 55° (écran scindé) le haut d'écran est ≈ 5° plus haut : elles tiennent avec des toits vers +2° (estimé, non tabulé). **Décision pour Adem (design/caméra, pas la mienne)** : soit un fond « skyline basse, ciel mince » avec lune et grande roue placées entre −4° et +4° (visibles à tout moment) ; soit on demande à la caméra un pitch de 15° (+ 4° de ciel). La lune « dans le ciel » à +15° ne se verrait jamais.

## 5. Projection : cylindre, cube, sphère, couches

Sur la bande utile (−12° à +18°) les trois formes donnent la même image : étirement vertical d'un cylindre `1/cos²(e)` = ×1,10 à +18° ; étirement horizontal d'un équirectangulaire `1/cos(e)` = ×1,05 à +18°. Les pôles ne comptent pas (jamais à l'écran).

| forme | pixels pour 11,4 px/° | draw calls | verdict |
|---|---|---|---|
| sphère équirectangulaire 4096×2048 | 8,4 Mpx dont 83 % jamais vus | 1 | l'ancien dôme : à abandonner |
| cube 6 × 1024² | 6,3 Mpx, 2 faces inutiles, coutures de faces à gérer | 1 | utile si on voit le ciel en haut ; pas ici |
| cylindre 4096×512 | 2,1 Mpx | 1 (ouvert, un seul matériau) | **retenu** |
| 2 à 3 cylindres (couches) | par couche | +1 chacune | seulement pour un plan à alpha |

Les discussions three.js et Meta citées (§14) disent la même chose : le cube pour une vue libre dans toutes les directions, la sphère pour la facilité d'auteur, avec une qualité faible aux pôles ; aucune source ne chiffre le cylindre. Le goulot sur mobile est la taille de la texture, pas la forme.

Simplifications : plus de bouchons (2 matériaux de moins). `scene.background` prend la couleur `haut` pour tout ce qui dépasse la bande ; le bas est caché par le sol.

## 6. Parallaxe douce

Principe : une rotation pure de la caméra ne donne aucune parallaxe ; elle vient du déplacement de la caméra (ici ± 6 m typique, ± 14 m au maximum quand le joueur longe le bord). Déplacement angulaire d'une couche à distance d : `57,3·Δ/d` degrés. Les articles de game design (Game Developer, §14) disent : en translation les couches proches bougent plus vite, en rotation plus lentement, et « subtil » vaut mieux, sans fournir de chiffres. On retient :

- **Pas de rotation truquée.** Un cylindre fixe dans le monde, à rayon fini, donne la parallaxe exacte sans code.
- **Ciel et skyline dans la même image** (R = 250) : un deuxième cylindre à R = 350 ne s'écarterait que de 0,07°/m (0,4° pour 6 m, 3 px). Invisible, donc inutile.
- **Le plan qui bouge, c'est le 3D proche.** Maisons basses, arbres et lampadaires fusionnés à 40–90 m (déjà dans `dressing.ts` pour les îles) : à R = 65 m, 0,9°/m, soit ≈ 4° de glissement relatif pour 6 m, ≈ 30 px. Coût : un appel de dessin par matériau fusionné, quelques milliers de triangles. Le rapport avant/après du premier essai montre que le décor 3D lointain était déjà fusionné en un appel par matériau : le panorama n'économisait pas d'appels, il économisait des triangles (−25 k) et une texture de ciel de 8,4 Mpx.
- Deuxième cylindre peint à alpha (silhouette d'arbres) : à éviter. Il demande des images détourées que le générateur ne livre pas proprement, et il ajoute du remplissage alpha.

## 7. Mélange avec le sol

1. **Faire coïncider les couleurs** : le bas de la bande (sous les pieds) a la couleur du brouillard 3D, avant étalonnage. Le brouillard et le fond subissent les mêmes passes (saturation, ACES, vignette) : à valeurs linéaires égales, le raccord est invisible. Brouillard recommandé pour la piscine : début 30 m, fin 120 m (l'archipel est à 25/160).
2. **Cacher la jonction derrière du 3D** (clôture, gradins, lampadaires) plutôt que de chercher un raccord parfait (§4).
3. **Brume de pied** : dégradé peint dans les 40 derniers px de la bande (de 0 à 70 % de la couleur du brouillard) sous la ligne des pieds. Gratuit. Une « carte de brume » séparée (anneau avec dégradé alpha) existe chez les gros jeux (Destiny 2, source de seconde main, §14) ; ici elle ne servirait que si le verrou doux est utilisé (elle masque le glissement), donc seulement à ce moment-là.
4. **Ombre portée** : le fond n'en reçoit pas (`MeshBasicMaterial`). On cuit une occlusion de 2° de haut (−20 % de luminosité) au pied des bâtiments : gratuit, donne le contact.

## 8. Résolution, mémoire, netteté

Cible de netteté : `px/° texture ≥ px/° écran réel`. A55 : 16,2 px/° au centre, 29 px/° aux bords latéraux (la projection étire : ×1,8 à ±42°). PC à 832×384 en ratio 1 : 8,1 px/°.

| texture | répétitions | px/° | couverture | RGBA 8 bits + mips | ETC2/ASTC 8 bpp | ASTC 6×6 |
|---|---|---|---|---|---|---|
| 4096×722 (essai 1) | 1 | 11,4 | 360° | 15 Mo | 3,8 Mo | 1,7 Mo |
| 4096×512 | 1 | 11,4 | 360° | 10,7 Mo | 2,7 Mo | 1,2 Mo |
| **3072×512** | **2** | **17,1** | 180° × 2 | **8,0 Mo** | **2,0 Mo** | 0,9 Mo |
| 2048×512 | 2 | 11,4 | 180° × 2 | 5,3 Mo | 1,3 Mo | 0,6 Mo |

Le gain n'est pas dans la hauteur de l'image mais dans la largeur par degré : 3072 px répétés 2 fois valent 6144 px de large. **Retenu : 3072×512, 2 répétitions.** Variété : la tuile de 3072 px se compose de **deux générations de 1536 px (A | B)**, chacune de 90° ; le tour donne A B A B. Chaque génération est recadrée dans sa moitié basse (la skyline) : une image 3:2 de 1536×1024 contient 120° de haut à ce rayon, on n'en garde que 30° (512 px) ; il faut donc demander au générateur une skyline basse dans le cadre (pieds à 75 % de la hauteur) et recadrer. La limite 1536×1024 de `gpt-image-1` est annoncée par des sources tierces ; `gpt-image-2` accepterait plus (non vérifié pour l'application ChatGPT).

- **Mipmaps** : à garder (le PC à ratio 1 est en réduction ×2 ; sans mips les lignes d'encre scintillent en tournant). Sur A55 on est à ≈ 1:1 et le niveau 0 sert presque seul.
- **Anisotropie** : le mur est quasi perpendiculaire au regard (écart max 1,35 à ±42°). Passer de 4 à **2** ou 1 : l'anisotropie 4 ne sert à rien ici et coûte de la bande passante.
- **Taille maximale** : 3072 passe sur tout appareil récent (WebGL2 garantit 2048, Adreno/Mali/Xclipse font 8192 ou plus ; non vérifié sur Xclipse).
- **WebP contre KTX2.** Le GPU ne lit pas le WebP : le navigateur le décode en RGBA 8 bits (32 bits/pixel). Seuls les formats GPU (ASTC, ETC2, BC) réduisent la mémoire. KTX2 (Basis Universal) est transcodé au chargement vers le format que l'appareil accepte, sinon retombe en RGBA (`KTX2Loader.detectSupport(renderer)`, doc three.js). Sources non vendeur absentes : les « 4 à 8 × » viennent de pages de vendeurs, la partie WebP est une déduction. Mesure du projet : 84 → 50 Mo non compressé et 21 → 12 Mo compressé pour la piscine sans décor lointain (rapport RAPPORT.md §2).
- **ETC1S ou UASTC ?** Le fond est un aplat cartoon avec dégradés de ciel : ETC1S fait des bandes de couleur dans les dégradés, UASTC est plus fidèle mais ≈ 3 fois plus gros avant compression zstd. **UASTC pour la bande, ETC1S pour les petits sprites.** Non mesuré.
- **Le GPU du A55 est un Xclipse 530 (AMD RDNA 2), pas un Mali** (GSMArena, §14). Le support ASTC de ce GPU n'est pas vérifié ; ETC2 et ASTC sont exigés par Android/Vulkan sur Mali et Adreno. Le chargeur retombe sur un format accepté ou sur RGBA : le plafond reste 8 Mo.
- **Budget arène (≤ 15 Mo) :** bande 2,0 + lune 0,35 + grande roue 0,35 + nuages 0,2 ≈ **3 Mo compressés** (≈ 11 Mo en RGBA si KTX2 est refusé).

## 9. Étalonnage (le post-traitement du jeu)

- **`toneMapped: false` est sans effet** : dans three 0.186.1, `WebGLPrograms.js:177-185` et `WebGLRenderer.js:2389-2391` n'appliquent le tone mapping que si la cible de rendu est l'écran. Ici le monde est dessiné dans une cible HalfFloat, puis `OutputPass` applique ACES à tout, fond compris (conforme aux discussions three.js, §14). Le commentaire de `sky.ts` (« pas de tone mapping ») est donc faux.
- Chaîne subie par chaque pixel du fond : `saturation (decor.saturation)` → `× teinte (decor.teinte)` → `× vignette` → ACES (exposition 1,1). `compenser()` ne corrige que la saturation (et mélange la brume).
- **Vignette** : `1 − dot(uv,uv)·1,2` : × 0,70 au centre haut, × 0,73 à un quart, **× 0,40 aux coins hauts**. Le fond vit dans la bande du haut : il est assombri de 30 à 60 %. À corriger côté `postfx` (valeur par plateforme tactile) ou à compenser dans le shader du fond avec `gl_FragCoord`. Hors de mon périmètre : à signaler à Adem.
- **Effet d'ACES à 1,1** (calcul exécuté sur la formule de three) : bleu nuit `#17317C` → `#002388` (saturation 0,81 → 1,00, plus sombre) ; aqua `#2FB5C9` → `#63C6D0` (plus clair, saturation 0,77 → 0,52) ; jaune lune `#F2D33C` → `#E5D76D` (0,75 → 0,52) ; brique `#C8553D` → `#DB6140` (quasi inchangé) ; blanc cassé `#F0E9DC` → `#E1DFDB`. Les aplats clairs se délavent de 30 %, les sombres se saturent.
- **Compensation recommandée : hors ligne**, dans `fond360_post.py`. Inverser ACES + saturation + teinte pixel par pixel (itération `c ← c + (cible − ACES(c))`, convergence en quelques passes) et cuire le résultat dans l'image. Zéro coût à l'exécution. Limite : les jaunes très saturés sortent de la gamme (clippés). `chroma` et `brume` des tokens restent pour les réglages fins. Non testé.

## 10. Éléments animés peu chers

| élément | méthode | coût | remarque |
|---|---|---|---|
| nuages | bande de 1024×128 à alpha, `map.offset.x += dt·v`, v ≈ 0,5°/s (une révolution en 12 min) | +1 appel, surface < 10 % | les 80.lv (§14) citent des cartes à UV défilantes ; aucune vitesse chiffrée |
| scintillement des fenêtres | canal alpha de la bande = identifiant de fenêtre (0 = pas une fenêtre) ; `rgb *= 1 + 0,25·step(0,01,a)·sin(t·k + a·40)` dans `onBeforeCompile` | 0 texture en plus | idée à moi, non testée : l'alpha ETC1S/UASTC et les mips moyennent l'identifiant (fenêtres < 4 px) |
| étoiles | `Points`, 120 à 200 points à +3°…+25°, phase par point, taille 2–3 px | +1 appel | visibles seulement à inclinaison ≤ 14° : à la fin de la liste |
| faisceaux de projecteurs | 4 quads additifs, texture 64×256 en dégradé, balancement ± 5° `sin(t)` | +1 appel (géométrie fusionnée) | passent le bloom ; surface faible |
| grande roue | 2 sprites 512² (cadre fixe + rayons qui tournent de 3°/s) posés à R = 250, azimut fixe | +2 appels | les nacelles qui tournent avec la roue ne se voient pas à 60 px |
| lune | un sprite posé à part, azimut et élévation fixes (entre 0° et +4°) | +1 appel | une seule fois autour du tour, plus de répétition ×3 |

Éléments uniques : les sortir de l'image (le générateur de l'application ne livre pas de fond transparent de façon sûre ; non vérifié). Fabrication : demander chaque sprite sur fond uni de couleur imposée et le détourer par script. Mouvement : les articles disent « lent et subtil » ; surface animée ≤ 5 % de l'écran (règle 3 de R-K).

## 11. Écran scindé

- Les deux vues utilisent la même scène (`ViewsPass`) : un cylindre fixe dans le monde est vu par les deux sans raccord ; chacune voit le mur derrière l'autre.
- **Éviter tout élément qui suit la caméra** (ciel centré sur la caméra) : il faudrait le replacer à chaque vue (`onBeforeRender` met la position avant le calcul de `modelViewMatrix`, `WebGLRenderer.js:2158-2160`, donc c'est faisable). R = 250 sans suivi suffit.
- À FOV 55° et 414×384 par vue : 6,4 px/° et 58° de champ horizontal : la même texture est plus que suffisante. La lune n'est vue que par le joueur qui lui fait face : acceptable.
- La couture de la texture (gauche = droite) se voit dans les deux modes : le raccord doit être propre à l'œil, ce que `fond360_post.py` ferme déjà ; avec la composition A | B il y a deux coutures de plus (A|B, B|A).

## 12. Recommandation chiffrée

Tokens `maps.<piscine>.panorama` (nouveaux champs en gras) :

```
panorama: { image: '/assets/sky/piscine.ktx2', rotation: <réglé à l'œil>, repetitions: 2,
            horizon: 0.80, // ligne des pieds à 80 % de la hauteur de la bande
            rayon: 250, pied: -4, bande: [-12, 18], // degrés ; pied = élévation de la ligne des pieds
            verrouHorizon: 0, // 0..1, 0 = physique
            intensite: 1.0, chroma: 1.0, brume: 0.1, haut: '<couleur du ciel>', bas: '<couleur du brouillard>' }
brouillard: { début: 30, fin: 120 }
```

- Image : **3072×512** (A | B de 1536×512 chacune, recadrées de 1536×1024), ligne des pieds à la ligne 410 sur 512, 17,1 px/°, KTX2 UASTC avec mips ; WebP (qualité 90) en repli.
- Géométrie : cylindre ouvert, R = 250, hauteur 130,9 m, `y = +25,4 m` (formule §4), 96 segments, un matériau.
- Couches : 1 bande peinte + plan 3D fusionné à 40–90 m (existant) + sprites (lune, grande roue, faisceaux) ; nuages et étoiles en option.
- Angles : maison 5–6°, tour 8–9°, skyline ≤ 9° (≤ 70 px), toits entre −2° et +2°.
- Budget : +2 appels nets (+4 avec nuages et étoiles), ≈ 3 Mo compressés.

## 13. Modifications de code à prévoir (non écrites)

- `src/scene/maps/sky.ts` : rayon, bande et position `y_c` lus des tokens ; suppression des bouchons ; anisotropie 2 ; chargeur KTX2 si le chemin finit par `.ktx2` ; sprites (lune, roue, faisceaux) ; verrou doux dans `onBeforeRender` ; correction du commentaire sur le tone mapping ; ajout d'un décalage UV pour les nuages ; mise à jour du shader pour le canal alpha des fenêtres.
- `src/art/tokens.js` et `src/scene/maps/tokens.ts` : nouveaux champs `rayon`, `pied`, `bande`, `verrouHorizon`, `sprites`.
- `src/scene/render/postfx.ts` : vignette plus douce sur tactile (signalé, décision d'Adem).
- `src/scene/maps/engine.ts` (ligne 1364, `applySky`) : passer la caméra et le temps pour les animations.
- `tools/maps-blender/fond360_post.py` : assembler N images A | B avec fondu aux coutures, inverser ACES/saturation/teinte, exporter KTX2 (`toktx`/`basisu`, gratuits), mesurer px/° et ligne des pieds.
- `reports/arenes-v1/fond360/brief-generation.md` : composition (pieds à 75 %, skyline basse), angles cibles, sprites à part sur fond uni, tuiles de 90°.

## 14. Risques et ce que je n'ai pas pu vérifier

- **Aucune capture produite** : tout est calculé. Les tableaux d'élévation supposent le sol à y = 0 et la caméra à 3,6 m ; un ring surélevé ou un saut décalent de ± 1°.
- **Valeurs de la piscine inconnues** (brouillard, sol 3D, hauteur de clôture) : elles ne sont pas dans cette branche. `e_p = −4°` est une hypothèse à régler sur capture.
- **Compensation ACES hors ligne** et **alpha des fenêtres** : idées non testées. Si ça échoue : réglage manuel de `chroma` et `intensite`.
- **KTX2** : non mesuré, le support ASTC de l'Xclipse 530 est inconnu. Pire cas : RGBA 8 bits, ≈ 11 Mo, toujours sous 15.
- **Générateur** : tailles de sortie annoncées par des sources tierces ; la tenue du raccord A | B entre deux images différentes est incertaine (le script ferme de petits écarts, pas deux villes différentes).
- **Le fond sous le HUD** : la barre du boss (haut centre) et la liste d'armes (haut droite) recouvrent une partie de la bande. À contrôler sur capture avec HUD.
- **Parallaxe** : les chiffres (± 6 m, ± 14 m) sont une estimation du mouvement de caméra, pas une mesure. Tests de jeu pour valider que 0,23°/m ne se remarque pas.

## Sources

- three.js, code local 0.186.1 : `src/renderers/webgl/WebGLPrograms.js:177-185`, `src/renderers/WebGLRenderer.js:2158-2160, 2389-2391` (tone mapping et ordre de `onBeforeRender`).
- three.js doc [KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html) ; fil [Color management and post-processing confusion](https://discourse.threejs.org/t/color-management-and-post-processing-confusion-need-help/76144) ; [OutputPass](https://threejs.org/docs/pages/OutputPass.html).
- Cube contre sphère : fil [Making webVR in Three.js](https://discourse.threejs.org/t/making-webvr-in-three-js/467), forum Meta [cube vs sphere for pano projection](https://communityforums.atmeta.com/discussions/dev-unity/cube-vs-sphere-for-pano-projection/539739), fil [Three.js Mixed 360 GroundedSkyBox](https://discourse.threejs.org/t/three-js-mixed-360-groundedskybox-environment/87354) (transition panorama / 3D à améliorer).
- Parallaxe : [Game Developer, parallax system](https://gamedeveloper.com/programming/creating-a-parallax-system-in-unity3d-is-harder-than-it-seems) (proches plus lents en rotation, subtil).
- Fonds et nuages : [80.lv, skyboxes for AAA games](https://80.lv/articles/creating-skyboxes-for-aaa-games) (cartes à UV défilantes, mouvement discret), [80.lv, skies for 3D games](https://80.lv/articles/how-to-create-skies-for-3d-games/) (contraste plus faible au loin, ciel peint sur 2048²). Carte de brume d'horizon : résumé de recherche d'un exposé Destiny 2, seconde main.
- GPU : [GSMArena, Galaxy A55 Xclipse 530](https://m.gsmarena.com/samsung_galaxy_a55_runs_geekbench_xclipse_530_gpu_confirmed-news-60977.php). Compression : [Cinevva KTX2](https://app.cinevva.com/tools/ktx2-compressor) (vendeur : chiffres indicatifs).
- Générateur : doc tierce [Runware, gpt-image-1](https://runware.ai/docs/models/openai-gpt-image-1.md) (1536×1024 maximum annoncé).
