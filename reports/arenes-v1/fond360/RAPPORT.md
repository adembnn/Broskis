# Fond 360 de la piscine : rapport (maquettes, rien de visuel n'est retenu)

Le décor lointain 3D est retiré, remplacé par une image 360 sur le cylindre de `src/scene/maps/sky.ts`. Aucun réseau, aucune clé, aucun générateur appelé. Gemini abandonné : `fond360_generer.mjs` n'a jamais été écrit.

1. **Commit** : tout est poussé sur `proto/ar-fond360` (scripts dans `tools/maps-blender/fond360*.py`).
2. **Scène sans décor** : `tools/maps-blender/fond360_sans_decor.py` (`-- render`, rejouable ; retire 70 objets : 54 de décor lointain (37 maisons, 4 tours, 2 collines, grande roue, château d'eau, 3 panneaux, 3 pylônes, skyline, ciel, lune), 13 arbres, 3 jouets géants ; garde bassin, margelle, plage, clôture, gradins/snack/Nigel, props, projecteurs, panneaux proches ; sol 3D jusqu'à 30 m).
   Avant → après (`rendus/provisoire/stats_avant_apres.json`) : triangles 70 562 → 44 994 · appels de dessin 59 → 60 (57 + 3 du cylindre) · matériaux 10 → 11 · pixels de texture 15,8 → 9,3 Mpx (le dôme de ciel 4096×2048 disparaît) · mémoire GPU 84 → 50 Mo non compressée, 21 → 12 Mo compressée 8 bits/pixel. Les appels de dessin ne baissent pas : le décor lointain était déjà fusionné par matériau.
3. **Panorama provisoire** : `public/assets/sky/piscine.webp` (4096×722, 369 Ko ; cuit depuis Blender au centre de l'arène, sans arbres ni jouets, lune remontée à 15° et grossie), tokens prêts dans `engine/tokens-panorama.txt` (`repetitions: 1, horizon: 0.7576, haut #17317C, bas #525B65`, `rotation` à régler ; `tokens.js` non touché). Rendus 832×384 et 1600×900, vue de jeu et caméra à ±90° : `rendus/provisoire/`, planche `planche-provisoire-832.png`.
   Défauts vus à 100 % : (a) mur de façades plein cadre, ciel invisible en vue de jeu, façades 1,3 à 1,5 fois trop grosses (cuit du centre, caméra à 15 m) ; (b) flou net visible à 1600×900 (11 px/° pour 21 px/° à l'écran), correct à 832 ; (c) grande roue, grue, fenêtres figées ; (d) aucune parallaxe quand la caméra tourne ; (e) raccord : aucune couture visible (`raccord_1600x600.png`, écart des bords 1,06 ; seul le vide sous −9° a dû être comblé par un disque, caché par le sol 3D) ; (f) aucun étirement. Le héros garde des brins d'encre sur la cape et le visage en vue de profil, identiques en A : non corrigés (autre branche).
4. **Brief ChatGPT** : `brief-generation.md` (3:2, horizon à 50 %, bord gauche = droit, `repetitions` 2 à 3, 3 prompts, retouche conversationnelle, pièce jointe `pano/P_reference-3x2.png`, liste de contrôle à l'œil).
5. **Post-production** : `python tools/maps-blender/fond360_post.py` lit `captures/fond360-brut/` (png/webp/jpg), écrit `captures/fond360-final/` (WebP, `*_raccord.png`, `*.json`, `RAPPORT-post.md`, ligne de tokens). Test sur 5 images fabriquées (`post-test/planche-tests.png`, `mesures-tests.json`) :

| cas | raccord avant → après | saturation | rose/violet | horizon |
|---|---|---|---|---|
| tour propre | 1,06 → 1,08 (rien à faire) | 0,63 → 0,53 | 0,3 → 0 % | 0,758 gardé |
| quasi-boucle + bruit + rampe | 6,8 → 1,39 (coupe minimale) | 0,63 → 0,53 | 0,9 → 0 % | gardé |
| horizon décalé | 5,0 → 0 (miroir) | 0,48 → 0,51 | 0,1 → 0 % | 0,414 → 0,62 |
| dominante rose | 5,1 → 0 (miroir) | 0,76 → 0,53 | 50,6 → 0 % | 0,5 → 0,62 |
| ne boucle pas (JPEG) | 5,0 → 0 (miroir) | 0,52 → 0,54 | 0,1 → 0 % | 0,5 → 0,62 |

   Limites : le miroir double la largeur (le token prend l'entier le plus proche, les bâtiments paraissent plus petits) ; la coupe laisse une légère variation de teinte du ciel à la couture ; l'estimation d'horizon (`--auto-horizon`) se trompe de 14 % sur une image de test : donner `--horizon-in` à l'œil ; la saturation est mesurée pondérée par la luminosité (un ciel nuit sombre pèse peu).
