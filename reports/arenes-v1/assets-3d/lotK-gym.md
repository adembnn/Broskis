# Gymnase v3 dans le moteur (lot K) : rapport

Branche `assets/gym-lot-k` (poussée). Lancer : `?map=gym`. Planche : `lotK-gym-moteur.jpg` ; captures 1600x900 : `lotK/moteur-*.png` ; sorties brutes : `lotK/gym-engine.json`.

## Ce qui est fait
1. **Export rejouable** `tools/maps-blender/gym3_export.py` (sans interface) : reconstruit la scène par `gym3.build_scene()` (sans l'alpha-clip de Blender, le moteur découpe à 0,5), écrit `public/assets/arenas/gym.glb` (WebP, hiérarchie et noms `static_/phys_/break_/move_`, extras `mass` / `collider` / `friction`), `src/scene/maps/gymColliders.ts` (généré) et `lotK-gym.manifest.json`. Modes : `export [--tex]`, `dump`, `occl`. Quand les lots C/F/G/I arrivent : relancer `blender -b --factory-startup --python tools/maps-blender/gym3_export.py -- export` (ajouter `--tex` si les textures ont changé). Un ecart de plus de 5 cm entre les cotes codées (sol, ring, scène, gradins) et la scène arrête l'export (code 2).
   - Tous les émissifs passent dans UN matériau `M_glow` (force cuite dans COLOR_0, gain en extras) : 6 matériaux emissifs deviennent 1 appel de dessin. Sommets orphelins supprimés (1412). Une seule fente par matériau.
   - Contour d'encre : cuit dans le maillage (coque inversée rangée dans `M_props`), culling des faces arrière de `M_props` conservé : visible sur chaque objet des captures.
2. **MapDef** `src/scene/maps/gym.ts` : ring 16 m (tablier 1,13 m), apparitions du joueur / du duel (sur le ring) / des 3 bots (plan R-I : Charger, Heavy au sol, Shooter sur la scène), `cameraBounds`, sol + murs + plafond + ring + 8 marches de ring + 4 poteaux + scène (1,2 m) + escalier de scène + gradins en 5 marches (multi-boîtes) en données (`gymColliders.ts`), prêts dès le premier tour.
3. **Accessoires** : 26 pièces `phys_/break_/move_` ont un corps Rapier (box / cylinder) réveillé par un coup ; chariots à roulettes (friction 0,12, règle « minimum »). `move_bleachers` : collider `none` (décor fixe, ses marches sont dans la MapDef). `static_stage` : collision de scène dans la MapDef (même source).
4. **Loader** `glbArena.ts` : émissifs à couleur de sommet, matériaux fusionnés par nom, `collider: none`, ombres limitées aux nœuds marqués (`shadowOnlyTagged`), visuel des accessoires jamais dupliqué. La piscine garde son comportement (aucune option activée pour elle).
5. **Découpe de vue** `src/scene/camera/cutaway.ts` : le décor fusionné ne peut pas s'estomper objet par objet (un maillage = toute la salle). Le shader des matériaux de l'arène trame (Bayer 4x4) puis abandonne tout fragment situé entre la caméra de la vue et un combattant, dans un cône de 1,7 m côté caméra à 0,75 m côté combattant (0,5 m devant le combattant épargnés). Aucun appel de dessin en plus, hors gymnase aucun matériau n'est patché.

## Choix pris sans question
- Ropes du ring sans collision (on peut les sauter ; le ring n'est pas obligatoire) ; poteaux avec collision.
- Gradins fixes (non réveillés) : 9000 kg ne bougeaient pas de toute façon.
- Fondu : découpe par shader (trame) plutôt que clones de matériaux : seule solution qui marche sur du décor fusionné sans ajouter d'appels de dessin.
- Caméra : hauteur max 4,8 m (la rampe de projecteurs du ring pend à 4,95 m ; à 5,6 m la caméra montrait ses boîtiers en gros plan), z de -10,3 à 12,8 (gradins et scène exclus).
- Ombres : seul le ring (structure + poteaux) en projette en plus des accessoires et des combattants ; avant, toute la charpente et le plafond projetaient (coût de la passe d'ombres, et plafond entre la lumière et le sol).

## Preuves (sorties réelles)
- Export : `EXPORT OK ... gym.glb 4 Mo ; 64 objets ; 81216 triangles ; collisions statiques 31`. `npm run verifier` : exit 0 (harnais, tsc + vite build, captures : « Aucune erreur console »), deux fois (avant et après le dernier changement).
- Match : `startMatch({ split: true })` avec `?map=gym` -> `gameState.phase === 'fight'`, `mapId: 'gym'`, `__mapInfo` : 26 accessoires physiques, 10 maillages fusionnés. Console : 0 erreur, 1 avertissement du compilateur GPU (ANGLE X4122, précision, sans effet).
- Mesure Galaxy A55 simulé (`node tools/perf/telephone.mjs --map gym`, build de production, 40 s ; PC i7-13650HX sans frein CPU), à chaque étape :

| | ombres partout (1re mesure) | ombres du ring seulement (finale) | témoins : archipel / piscine |
|---|---|---|---|
| i/s moyen / 1 % bas | 88,3 / 17,1 (ÉCHEC) | 131,5 / 39,8 | 137,6 / 49 ; 142,1 / 60,5 |
| tâches > 50 ms | 9 (ÉCHEC) | 0 | 1 ; 2 |
| appels de dessin p95 / triangles p95 | 119 / 168 633 | 124 / 122 469 | 119 / 59 391 ; 124 / 73 198 |
| shaders liés après 2 s | 1 (ÉCHEC) | 1 (ÉCHEC) | 0 ; 0 |
| erreurs console | 0 | 0 | 0 |

- **Appels de dessin** : l'arène seule en compte 52 en passe principale (10 maillages fusionnés + 42 maillages d'accessoires) : sous les 60 visés. Le total p95 de 124 inclut la passe d'ombres, les 2 combattants, leurs armes et le HUD ; il égale celui de la piscine (124). Cause du reste : 42 maillages d'accessoires (un par matériau et par pièce : props + décalque + émissif) ; les réduire demande de fondre les décalques dans la feuille props (lots de textures).
- **Triangles** : 81 216 pour la scène (budget 80 000 dépassé de 1,5 %), 122 k p95 en jeu contre 73 k pour la piscine ; les fans en carton (10 k) et la charpente (8 k) pèsent le plus.

## Artefacts regardés (8 captures 1600x900 ouvertes à 100 %, planche `lotK-gym-moteur.jpg`)
Aucun « propre » : liste honnête.
1. **Trame de la découpe de vue** visible (grain en pois) sur les cordes, balustrades et ballons proches de la caméra ; gros disque tramé quand un bouquet de ballons de poteau passe devant l'objectif (captures 03, 08). C'est le prix du fondu sur décor fusionné ; à régler (rayon `CUTAWAY.proche`) ou à remplacer par un vrai alpha si Adem juge le grain trop voyant.
2. **Un shader lié après 2 s** (variante de profondeur d'ombre, 34 ms), non reproduit en dev ni en préproduction sur 40 s : cause non trouvée. Seul critère du téléphone encore en échec.
3. Lampes de la rampe de projecteurs du ring visibles en gros plan dans les coins hauts quand la caméra est sur le ring (08).
4. Halos blancs saturés sur les lampes de poteau et sur les éclats d'armes (bloom) ; les persos gris pâle et les armes marron plates sont ceux du jeu (hors lot).
5. Captures 03, 04, 05, 07 : éclat blanc du joueur, c'est un effet de ramassage d'arme du jeu qui tombait au moment de la prise.
6. Lumière : clé du gymnase baissée de 1,7 à 1,25 (le point chaud lavait l'étoile) ; non comparée au rendu Blender à l'aide d'une mesure.
7. Non testé : le jeu à 3 bots (moteur à 2 combattants), les accessoires réveillés par de vrais coups pendant un combat long, le palier graphique bas (la découpe de vue y est active aussi).
