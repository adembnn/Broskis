# Piscine (#13) dans le moteur : rapport d'intégration
Branche `proto/ar-integration-piscine` (poussée). Sortie brute des mesures : `mesures-brutes.txt`. Lancer : `?map=pool`.
**Verdict : la piscine tourne dans le moteur de bout en bout.** Rien de visuel ni de gameplay n'est « fini » : voir les écarts ci-dessous.

## Ce qui est fait (un commit par étape)
1. Export Blender sans interface : `tools/maps-blender/pool_export.py` rejoue D3 + palette B2, écrit `public/assets/arenas/pool.glb` (4,5 Mo, WebP, hiérarchie gardée, extras `mass`/`collider`/`friction`). L'encre garde son culling des faces arrière (le moteur ne le change pas).
2. `src/scene/maps/pool.ts` : cotes de R-H (plage, petit bain, pente, grand bain, marches, grillage, apparitions du joueur, du duel et des 3 bots, `cameraBounds`). `?map=pool` (`core/state.ts`), `startMatch({map:'pool'})`. La piscine n'est PAS dans le sélecteur (`ARENE_PISCINE`).
3. Collisions : le SOL est dans la MapDef (prêt dès le 1er tour, le .glb arrive après) ; 51 accessoires du .glb ont un corps Rapier réveillé par un tir ou un coup ; le décor lointain n'a aucun collider. Chariots à roulettes (frottement 0,04) qui roulent sur la pente.
4. Contour d'encre : **trop lourd pour ce lot en post-traitement** (une passe profondeur/normales redessine toute la scène, deux fois en écran scindé) ; le contour cuit reste sur les **11 accessoires** qui le gardent (R14 : la coque inversée reste l'option la moins chère).
5. Repris : `cameraBounds` (ar-camera 25ff75a), saturation et vignette (ar-style 4ea029c), sans `decoStyle.ts`.

## Mesures (Galaxy A55 simulé, PC i7-13650HX sans frein CPU, GPU non simulé)
| | piscine | archipel (réf.) |
|---|---|---|
| palier choisi par le jeu : i/s moyen / 1 % bas | 132,5 / 36,6 | 132,8 / 36,3 |
| appels de dessin p95 / triangles p95 | 128 / 77 278 | 91 / 33 294 |
| palier haut (`?q=high`) : i/s moyen / 1 % bas | 19,2 / 5,8 (ÉCHEC) | 21,3 / 7,4 (ÉCHEC) |
| palier haut : appels p95 / triangles p95 | 224 / 140 082 | 137 / 59 520 |
L'arène seule : 70 562 triangles (budget 80 000 tenu), 86 maillages avant culling (budget R-H : 60 appels, **non tenu**), 0 shader lié après 2 s, 0 erreur console. Le palier haut échoue aussi sur l'archipel : c'est ce GPU à ratio 2 avec bloom et MSAA, pas la piscine.

## Captures regardées (planche `planche-blender-vs-moteur.png`, 832×384 et 1600)
Le moteur retrouve le rendu Blender : carrelage, lignes de nage, margelle orange, gradins, maisons, encre des chariots, ombres. **Écarts réels :**
- Caméra : celle du jeu (épaule, plus haute et plus près), pas la caméra libre de Blender ; persos par défaut (Knight, Rogue), pas le héros vermillon ; HUD tactile provisoire.
- Lumière et couleur : réglées à l'œil (clé 1,3 / hémisphère 0,5 / saturation 1,45). Mesuré sur un carré de sol aqua (caméras différentes, donc approximatif) : saturation 0,99 Blender contre 0,51 moteur, luminance 0,88 contre 0,76 : le moteur reste moins cyan (ton ACES) ; on peut encore monter la saturation, au prix de la plage orange. Joints blancs un peu brillants (bloom).
- Palier bas (`palier-bas/`) : sans post-traitement, donc moins saturé, et **les maisons lointaines sont cachées** (ciel et sol vert derrière le grillage).

## Ce qui n'est PAS fait ou PAS mesuré
- Éléments vivants de R-H (mouette qui se dégonfle, plongeoir, robot qui patrouille, vanne de Gary et glissade, signaux 1 s avant) : **non faits**. GULLY et le robot sont de simples objets poussables.
- **Le grand bain se quitte aussi par un SAUT SIMPLE** : saut 1,09 m + marche automatique du contrôleur 0,35 m = 1,44 m > mur de 1,2 m. R-H voulait le double saut. Décision à toi : désactiver la marche automatique en l'air (une ligne dans `character.ts`, touche toutes les maps) ou relever le mur.
- Mémoire GPU : **estimée** à ~59 Mo de textures non compressées (10 feuilles 1024² + ciel), contre 15 Mo visés (R14) ; KTX2 non câblé, comme demandé. Les 3 textures de maisons (A/B/C) sont le gain le plus facile.
- 3 bots et boss : le moteur n'a que 2 combattants (`bandSpawns` est en données seulement, attend #22). Le joueur 2 est un bot ou un humain.
- Gymnase et anciennes maps (`gym`/`underground` ne sont pas sur main, seulement sur `proto/ar-camera`) : non touchés.
- Pas testé sur un vrai téléphone ; `telephone.mjs` a reçu l'option `--map` (défaut archipel, inchangé).
