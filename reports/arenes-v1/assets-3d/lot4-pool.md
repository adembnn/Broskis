# Lot 4 piscine : décor lointain retiré, fond 360 branché (L21, L22, T7)

Branche `assets/pool-lot-4` (base `audit/piscine-assets`). Aucun appel réseau, aucune API. Le panorama est le **provisoire** de `proto/ar-fond360` (rendu Blender du décor retiré), l'image finale d'Adem passera par le même chemin.

## Ce qui a changé
- `tools/maps-blender/pool_export.py` : liste d'exclusion `FAR_PREFIXES` (skyline, skydome, maisons, tours 0-3, collines, arbres, grande roue, pylônes, panneaux géants lointains, château d'eau, lune) et rognage du sol extérieur à 60 m (`crop_ground`, 868 faces retirées ; au-delà, le panorama peint la rue). Gardés en 3D : bassin, margelle, plage, clôture, gradins, buvette, Nigel, props jouables, panneaux proches, jouets géants, tour de 5 m (`static_tower5m`), mâts de projecteurs.
- `public/assets/arenas/pool.glb` ré-exporté : 4 541 840 → 3 129 608 octets ; feuilles 11 → 7 (`sky` 4096x2048, `hsA`, `hsB`, `hsC` disparues).
- `public/assets/sky/piscine.webp` (368 928 octets, 4096x722, sous les 2 Mo, versionné) pris par `git checkout proto/ar-fond360 -- <fichier>`.
- `src/scene/maps/pool.ts` : `backdrop` reste `[]`. **Choix à connaître** : `sky.ts` lit `maps.pool.panorama` dans `src/art/tokens.js`, fichier interdit à ce lot. La ligne de tokens est donc posée en effet de bord du module `pool.ts` (exécuté avant le premier `loadMap`, car `applySky` passe avant `buildPoolDef`). **À déplacer telle quelle dans `maps.pool` de `tokens.js` à l'intégration, puis supprimer le bloc de `pool.ts`** :
  `panorama: { image: '/assets/sky/piscine.webp', rotation: 0, intensite: 1.0, chroma: 1.0, brume: 0, repetitions: 1, horizon: 0.7576, haut: '#17317C', bas: '#525B65' }`
  Le commentaire de `tokens.js` (« ni panorama LSKY ») sera alors périmé.

## Mesures (`node tools/arenes/pool-engine.mjs shots`, avant = base de l'audit, après = ce lot)
| | avant | après |
|---|---|---|
| triangles | 70 562 | 45 562 |
| maillages (groupe `map-pool`) | 86 | 76 |
| erreurs console | 0 | 0 |
| avertissements | 1 (compilateur de shaders X4122) | 1 (le même) |

- `gameState.phase === 'fight'` : vérifié par script (`phase fight pano true`, `errors []`, panorama `lsky-panorama` présent dans la scène).
- Triangles ≤ 60 000 : tenu (45 562).
- **Maillages ≤ 60 : NON tenu** (76). Le reste vient des 51 pièces d'accessoires à corps physique et de leurs contours d'encre, hors des fichiers autorisés (`pool_lib.py`, `pool_props.py`). Le panorama ajoute 1 maillage (3 appels de dessin) hors du groupe `map-pool`, donc non compté ici.
- Mémoire de textures : la feuille `sky` (45 Mo non compressés) disparaît, remplacée par un panorama de 2,96 Mpx.

## Captures regardées à 100 %
`reports/arenes-v1/assets-3d/lot4/avant|apres/` (832x384 et 1600x900, avec et sans HUD, 3 angles) et planche `reports/arenes-v1/assets-3d/lot4-pool-avant-apres.jpg`. Les images avant et après ne sont pas à la même image de jeu (le bot bouge), seul le décor se compare.

Artefacts du panorama relevés :
1. **Façades trop grosses** : mur de maisons plein cadre, 1,3 à 1,5 fois trop grand (cuit depuis le centre, caméra à 15 m) ; le ciel est quasi invisible en vue de jeu.
2. **Flou** des façades à 1600x900, acceptable à 832x384.
3. **Bandes parasites quand la caméra regarde bas sur certains azimuts** (vues tournées à la main, rotation du ciel seule) : bande verte et bande de bitume sombre au-dessus de la clôture, ciel bleu uni par endroits. Raccord du sol 3D (rogné à 30 m) avec la rue peinte non travaillé.
4. **Raccord gauche/droite** : mesuré sur le fichier, écart des bords 4,07 contre 4,03 entre colonnes voisines (rapport 1,01). Je n'ai pas isolé la couture à l'écran : le balayage à 8 rotations n'était pas centré dessus. Non vu à l'œil, non démontré non plus.
5. **Horizon** : posé à hauteur d'arène par `sky.ts`, pas de décrochage vu sur les 3 angles de jeu.
6. **Lisibilité du héros** : le héros vermillon reste net contre le panorama sur les 3 angles et les 2 tailles.
7. **Arbres retirés** : derrière la clôture, la plage n'a plus aucune verdure ; la forêt de la vue d'avant a disparu.
8. `rotation` du token laissée à 0 : la lune n'est pas placée, à régler avec l'image finale.

## Non fait
- Maillages ≤ 60 (voir plus haut), à traiter dans le lot qui touche `pool_lib.py` / `pool_props.py`.

Vérification `npm run verifier` : exit 0 (build Vite OK, 61 images/s en navigateur automatique, `gameState` exposé, « Aucune erreur console »).
