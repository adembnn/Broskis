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
