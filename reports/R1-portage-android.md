# R1 · BROSKIS en appli Android (recherche du 2026-10-25)

**Décision débloquée** : technique d'empaquetage, et le jeu tient-il sur un téléphone milieu de gamme.

## 1. Options

| Option | Effort | WebGL / WASM | Verdict |
|---|---|---|---|
| Capacitor | 3-5 j (audit `plan/NOUVELLES.md`) + tactile 5-8 j | WebView Android (Chromium à jour) : WebGL2 et WebAssembly | **Recommandé** |
| TWA / Bubblewrap | 1-2 j | vrai Chrome, légèrement plus rapide | Viable, mais demande un hébergement HTTPS + `assetlinks.json` et un service worker pour le hors-ligne |
| Cordova | comme Capacitor | même WebView | Écarté : en maintenance, Capacitor est son successeur |
| WebView maison | 2-4 j | même WebView | Inutile, réinvente Capacitor |
| Réécriture Godot/Unity | 4-8 semaines | natif | Dernier recours si le banc d'essai échoue |

- Capacitor sert les fichiers en local, aucun serveur : colle au « zéro réseau ». Vérifier le type MIME `application/wasm`.
- Paysage, plein écran, vibration (`@capacitor/haptics` ou `navigator.vibrate`), son : couverts. L'audio démarre déjà au premier geste (`src/audio/engine.ts:46`).
- AAB obligatoire ; cible Android 16 / API 36 depuis le 31/08/2026 (developer.android.com/google/play/requirements/target-sdk).
- Taille estimée de l'AAB : 40-80 Mo. JS ~5,3 Mo dont 4,3 Mo de Rapier en base64 (`plan/rendus/LPERF.md:41`) ; ~250 WAV non compressés dans `public/assets/voices/` (passer en OGG/Opus divise ce poste par 8 à 10).

## 2. Three.js sur Android milieu de gamme
Sources : ximmersion.dev, nabinghimire23.com.np, doesitrunon.app (consultés le 25/10/2026).
- Appels de dessin : 50-100 par image au maximum sûr ; au-delà de ~200, injouable.
- 100-200 k triangles visibles ; atlas de textures ; instanciation.
- Viser 30 images/s ; la chauffe fait perdre ~18 % après 90 s (Galaxy A52).
- Plafonner le ratio de pixels à 1-1,5.
- Repères : Adreno 618 ≈ 34 i/s, Mali-G52 ≈ 27 i/s, Mali-G78/G715 ≈ 54-60 i/s sur du WebGL chargé.
- Pièges : Three r163+ exige WebGL2 (~97 % des Android actifs, prévoir un message propre) ; perte de contexte WebGL sur faible mémoire (gérer `webglcontextlost`).

## 3. Ce qui posera problème dans le code
- Post-traitement : `src/scene/render/postfx.ts:90` (MSAA×4 HDR + bloom + vignette), ~20 ms/image sur GPU faible (`LPERF.md:59`, `quality.ts:11`). Palier `bas` ou `moyen` par défaut sur mobile (déjà codé).
- Ratio de pixels : `src/core/ctx.ts:34` ; résolution dynamique déjà prête (`quality.ts:55`, `quality.ts:228`).
- Ombres : 35-50 appels de dessin (`LPERF.md:83`), coupées en palier bas (`quality.ts:53`).
- Appels de dessin : 80-90 par vue hors ombres, 144-230 tout compris (`LPERF.md:78-83`). En solo sans post-traitement ni ombres : ~90-130. **Limite.**
- Shaders : 117 programmes en palier haut (`LPERF.md:135`), matériaux non mutualisés (`materials.ts:51`, `engine.ts:440/502`). Garder le préchauffage `src/core/shaders.ts`.
- Déchets mémoire : 19,75 Mo/s en combat (`LPERF.md:127`, `character.ts:115`, `flight.ts:133`) ; corrections LPERF à fusionner en priorité.
- Rapier en base64 : 1-3 s de décodage sur mobile modeste ; la version non `-compat` réduirait taille et temps (`LPERF.md:102`).
- Fichiers liés à l'IA à purger avec `src/ia/` et `api/`.

## 4. Recommandation
Capacitor, coquille minimale, fichiers embarqués, paysage, palier `bas` par défaut (rendu direct, ombres en disque, ratio 1 puis résolution dynamique), préchauffage des shaders, perte de contexte gérée.
Option forte écartée : TWA, un peu plus rapide et plus léger, mais domaine HTTPS, hors-ligne et dépendance à Chrome : trop fragile pour un jeu sans réseau.

## Incertain et mesure qui tranche
1. Images/s réelles sur Adreno 6xx / Mali-G7x, jamais mesurées : build de démo, débogage à distance sur un vrai téléphone, `startMatch` ; palier bas ≥ 30 i/s en solo = gagné.
2. Écart WebView / Chrome (0-30 % rapporté) : mesurer avec un APK Capacitor de démo.
3. Chauffe sur matchs enchaînés (> 5 min).
4. Taille finale de l'AAB après purge.
