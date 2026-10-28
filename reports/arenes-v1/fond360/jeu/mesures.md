# Mesures du fond c4 dans le moteur (832×384, tactile émulé, densité 1)

Source : `c4/mesure/` (images de travail, non commitées) lues par `tools/arenes/fond_mesures.py`. Monde gelé, adversaire immobile, 4 caps. Héros jouable de ce build : Knight (gris et rouge), pas le héros vermillon de la fiche #12.

## Fond vu à l'écran (masque = pixels qui deviennent magenta quand on cache le panorama)
| cap | part de l'écran | saturation HSV fond | saturation HSV sol | valeur fond | valeur sol | ciel (estim.) |
|---|---|---|---|---|---|---|
| 0° | 10.27 % | 0.494 | 0.515 | 0.219 | 0.788 | 75.1 % |
| 90° | 6.31 % | 0.486 | 0.502 | 0.204 | 0.766 | 76.1 % |
| 180° | 7.74 % | 0.455 | 0.494 | 0.201 | 0.781 | 76.6 % |
| 270° | 9.81 % | 0.428 | 0.496 | 0.2 | 0.799 | 77.1 % |
| moyenne | 8.53 % | 0.466 | 0.502 | 0.206 | 0.783 | 76.2 % |

Texture source (WebP 3072×567) : saturation HSV 0.548, valeur 0.356. Réglages écran : `chroma` 0,45, `intensite` 0,5 (sans eux : saturation du fond 0,57 à 0,65 contre 0,5 pour le sol, mesuré).

## Contraste héros / fond (rapport de luminance relative WCAG ; héros = moyenne de ses pixels, fond = médiane de ses pixels visibles)
| cap | normal | protanopie | deutéranopie | tritanopie | L héros | L fond (médiane) |
|---|---|---|---|---|---|---|
| 0° | 4.25 | 3.69 | 4.63 | 4.39 | 0.2096 | 0.0111 |
| 90° | 3.05 | 2.45 | 3.46 | 3.27 | 0.1346 | 0.0105 |
| 180° | 3.1 | 2.52 | 3.48 | 3.3 | 0.1388 | 0.011 |
| 270° | 4.5 | 3.74 | 5.01 | 4.56 | 0.2301 | 0.0123 |
| pire cap | 3.05 | 2.45 | 3.46 | 3.27 | | |

Contre la **moyenne** du fond (les lampes et fenêtres allumées pèsent) : pire cap 2.1 / 1.71 / 2.37 / 2.26. Contre le dixième le plus clair du fond (lampes) : 1.1 / 1.07 / 1.21 / 1.12. Les lampes sont aussi claires que le héros : c'est voulu (points chauds), mais ce contraste-là est sous 3:1. Protanopie : le rouge du héros devient sombre (L 0,10 à 0,19), c'est lui qui limite, pas le fond.

## Compensation de la vignette (A/B, mêmes caméras, `&vig=0` = sans compensation)
Luminance linéaire moyenne des pixels de ciel, tiers gauche / centre / droit de l'écran, cap 0 : avec compensation 0,0104 / 0,0102 / 0,0110 ; sans 0,0071 / 0,0081 / 0,0074. Rapport avec/sans : 1,54 / 1,34 / 1,57 (facteur théorique 1/vignette : 1,54 au bord, 1,21 au centre du haut de l'écran ; l'écart au centre vient du ton ACES, non linéaire). Autres caps : mêmes rapports (1,45 à 1,59 sur les bords).

## Rendu (node tools/perf/telephone.mjs --map pool --secs 40, Galaxy A55 simulé, PC sans frein CPU (score 98,8 contre cible 103,6), serveur de DÉVELOPPEMENT : le paramètre `?fond` n'existe pas dans le build)
| | i/s moyen | 1 % bas | pire image | tâches > 50 ms | appels p95 | appels max | triangles p95 | textures | verdict |
|---|---|---|---|---|---|---|---|---|---|
| fond c4 (`?fond=c4`) | 142,6 | 69,6 | 90,3 ms | 3 | 128 | 136 | 62 482 | 33 | PASSE |
| décor 3D (`?decor=3d`) | 142,5 | 68,8 | 90,5 ms | 3 | 127 | 144 | 73 382 | 37 | PASSE |
| sans décor ni fond | 142,6 | 70,2 | 97,2 ms | 2 | 133 | 152 | 63 352 | 34 | PASSE |

Panorama : 1 appel de dessin, 192 triangles, texture 3072×567. Le décor 3D lointain retiré : 70 objets, −26 000 triangles (70 478 → 44 450 dans le .glb), .glb 3,5 → 2,3 Mo. Mémoire GPU de la texture : ≈ 9,3 Mo en RGBA 8 bits avec mips (3072×567×4×4/3), non mesurée sur téléphone. Fichiers bruts : `perf/`.
