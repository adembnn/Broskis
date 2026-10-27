# Finir les arènes de Broskis

Recherche pratique pour le ticket #13 : Millbrook High Gym (chapitre 1, show officiel avec ring) et une salle underground sans ring (chapitre 2). Les deux espaces doivent rester jouables pendant le combat ; les accessoires peuvent bouger ou casser, mais la map ne se réduit pas en détruisant le sol.

## Décisions confirmées pour le ticket #13

- Les deux lieux font partie de la version 1 : Millbrook Gym pour le chapitre 1, puis l’arène underground pour le chapitre 2.
- Millbrook est une soirée officielle de catch au lycée, montée par l’équipe de Nigel. Le ring est présent, le parquet reste continu, et quelques indices discrets suggèrent que le show est préparé.
- Le sous-sol du chapitre 2 est plus serré et improvisé, sans ring. Tout son sol reste praticable.
- On garde le style stylisé premium inspiré de Smash/Brawlhalla. La mascotte et les couleurs propres à Millbrook restent indéfinies ; cette implémentation n’en invente pas.
- Ordre de finition retenu : recaler les collisions, puis les spawns et la circulation, puis renforcer l’identité de l’événement et les détails.

## Ce que disent les sources

- **Partir des actions du joueur, puis bloquer la géométrie.** Le parcours Level Design d’Epic recommande de noter les moments de jeu et les verbes du joueur avant de construire, puis d’utiliser un blockout simple pour éprouver échelle, lignes de vue, circulation et rythme. Le blockout sert à itérer avant la finition artistique. [Epic — Project Setup and Level Blockout](https://dev.epicgames.com/documentation/en-us/unreal-engine/designer-01-project-setup-and-level-blockout-in-unreal-engine)
- **Faire lire la circulation et éviter le bruit visuel.** Epic recommande des passages intuitifs, des points de repère visibles, des zones libres de surcharge et des couvertures clairement identifiables. Les repères doivent aider à naviguer et à combattre. [Epic — Level Design Best Practices](https://dev.epicgames.com/documentation/fortnite/level-design-best-practices-in-fortnite-creative)
- **Faire porter l’histoire par les choix de jeu et les éléments du lieu.** Dans sa présentation GDC, Harvey Smith présente le thème narratif comme une direction qui se traduit dans le level design. Epic suggère de raconter le lieu par les traces laissées par ses occupants, ses thèmes et ses points d’intérêt. [GDC — A Narrative Approach to Level Design](https://media.gdcvault.com/gdc2017/Presentations/Menzel_Narrative%20Approach%20Level%20Design.pdf), [Epic — Level Design Best Practices](https://dev.epicgames.com/documentation/fortnite/level-design-best-practices-in-fortnite-creative)
- **Ajuster l’espace à la mécanique de combat.** Une présentation GDC sur le combat de mêlée recommande de régler la taille de l’espace et de vérifier les situations de couverture, zones sombres et pièges après avoir établi les mécaniques. [GDC — First-Person Melee Combat](https://media.gdcvault.com/gdc07/slides/S3736i1.pdf)
- **Itérer du prototype vers la finition.** Les exemples Epic séparent explicitement le prototype, le remplacement par des meshes, la lumière et le polish. Les changements observés en playtest peuvent modifier le gameplay et la disposition ; garder ces étapes séparées réduit le coût des corrections. [Epic — Level Design Content Examples](https://dev.epicgames.com/documentation/unreal-engine/level-design-content-examples?application_version=4.27)
- **Distinguer les objets fixes des objets physiques.** Dans Rapier, un corps `Fixed` sert notamment au sol ; un corps `Dynamic` répond aux forces et contacts. Un objet dynamique a besoin d’une masse non nulle et d’au moins un collider. Les colliders peuvent recevoir une masse calculée à partir de leur forme, ce qui donne aussi une inertie cohérente. [Rapier — Rigid bodies](https://rapier.rs/docs/user_guides/javascript/rigid_bodies/), [Rapier — Common mistakes](https://rapier.rs/docs/user_guides/templates/common_mistakes/), [Rapier — Colliders and mass properties](https://rapier.rs/docs/user_guides/javascript/colliders/)
- **Garder dans le GLB les métadonnées utiles au jeu.** Blender exporte les propriétés personnalisées en `extras` si l’option Custom Properties est activée. glTF définit les noms de nœuds comme facultatifs et non uniques ; les transforms et les relations parent-enfant font partie de la scène. [Blender — glTF 2.0 export](https://docs.blender.org/manual/en/5.0/addons/import_export/scene_gltf2.html), [Khronos — glTF 2.0 specification](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc)
- **Éviter fusion/aplatissement sur les pièces pilotées individuellement.** glTF Transform indique que `flatten` supprime la hiérarchie et que `join` fusionne des meshes pour réduire les draw calls. Ce sont de bonnes optimisations pour du décor statique ; elles peuvent supprimer l’identité nécessaire aux pièces qui doivent bouger séparément. [glTF Transform — CLI](https://gltf-transform.dev/cli), [glTF Transform — join](https://gltf-transform.dev/modules/functions/functions/join)

## Recommandation de direction

Ces choix sont une proposition à valider avec le game designer ; les sources ne définissent pas l’univers propre à Broskis.

### Chapitre 1 — Millbrook High Gym, show officiel

**Thèse visuelle :** un événement scolaire monté pour le public, fier de son ring mais bricolé avec les moyens du lycée.

- Garder le ring comme point focal et la foule/gradins comme cadre lisible ; conserver un large anneau de déplacement au sol autour du ring.
- Donner des indices d’événement officiel : tableau d’affichage, zones d’entrée, banc/juges, signalétique du lycée et détails de préparation de l’événement.
- Différencier les matières par fonction : parquet et lignes sportives, briques/parpaings, toile du ring, métal des équipements, carton ou papier pour les éléments de foule.
- Réserver les objets interactifs à des groupes faciles à comprendre : chaises, ballons, chariot, cônes, caisse de matériel, panier désigné. Les autres accessoires restent décoratifs.

### Chapitre 2 — Underground, sans ring

**Thèse visuelle :** un combat clandestin monté dans un espace de service ou de stockage, plus intime et moins ordonné que le gymnase.

- Ne pas réutiliser la silhouette du ring. Définir un sol central continu, avec limites visuelles fortes mais sans bord de chute qui mette fin au combat.
- Opposer la mise en scène officielle du gymnase à une lumière plus basse, des sources ponctuelles, des matériaux usés et une foule proche du terrain.
- Choisir peu de repères propres à ce lieu (entrée de service, câbles, palettes, barrières mobiles, affiches improvisées) et leur donner des usages gameplay lisibles.
- Réserver une zone de combat principale dégagée ; mettre les éléments interactifs en périphérie afin qu’ils créent des options sans transformer le sol en parcours d’obstacles.

Ces deux thèses traduisent les contraintes « officiel avec ring / clandestin sans ring » en identité visuelle. Elles ne supposent pas de nouveau lore canonique : les noms, logos et détails narratifs doivent venir du game designer.

## Ordre de travail proposé

1. **Brief par arène.** Écrire une phrase d’identité, trois repères visuels, les actions que le joueur peut faire et les limites du combat. Faire valider cette direction par le game designer avant d’ajouter du décor de lore.
2. **Blockout jouable.** Placer les spawns, l’espace central, les voies de contournement, les obstacles et les zones de sortie. À l’échelle réelle, vérifier que joueurs et caméra se croisent sans blocage ; retirer toute pièce décorative qui gêne la lecture.
3. **Passage de combat.** Jouer des manches avec les armes/actions réellement présentes. Relever les collisions invisibles, les angles morts caméra, les zones où l’on se coince, les objets qu’on ne distingue pas et si deux joueurs peuvent se rejoindre ou s’éviter.
4. **Passage physique.** Taguer seulement les pièces interactives avec un identifiant stable, une catégorie (`phys`, `break`, `move`), une forme de collider et une masse. Une pièce passe de fixe à dynamique sur un impact pertinent ; son visuel et son collider suivent le même corps. Elle reste dans son état jusqu’à la fin du match ; le rechargement de l’arène rétablit l’état initial. Le sol, les murs et le ring restent fixes.
5. **Passage d’identité et de détails.** Ajouter les éléments qui prouvent où l’on se trouve : histoire de l’événement, traces d’usage, équipements et signalétique. Utiliser contraste, lumière et forme pour guider vers la zone de combat plutôt que multiplier les accessoires.
6. **Export contrôlé.** Dans Blender, conserver les propriétés personnalisées et une hiérarchie par pièce mobile. Dans l’optimisation glTF, préserver les nœuds de gameplay ; fusionner seulement les meshes statiques. Vérifier dans le GLB final que chaque pièce pilotée existe une seule fois, avec son identifiant, son type, sa masse, son collider et son transform.
7. **Polish et validation.** Régler matériaux, lumière, ombres, sons et détails après que l’espace est jouable. Refaire une manche complète, inspecter l’asset chargé en jeu et vérifier le rechargement d’une nouvelle manche.

## Critères d’acceptation proposés

- En moins de quelques secondes, on distingue le gymnase officiel du lieu underground, même en niveaux de gris ou avec les effets de combat actifs.
- Les deux spawns sont clairs, symétriques en avantage et donnent un accès direct à l’action.
- Le ring du chapitre 1 est un repère fort, pas une condition de K.O. ; le chapitre 2 n’a aucun ring.
- Une zone centrale demeure praticable après tous les objets cassables/déplaçables ; aucun changement d’état ne retire le sol ou le volume jouable.
- Les objets physiques ont des colliders simples adaptés à leur silhouette, une masse non nulle et un identifiant stable ; décor et éléments de foule ne bloquent pas les attaques.
- Le premier impact pertinent déplace ou casse visiblement l’objet ; son collider suit le mesh et l’objet n’est pas réinitialisé avant la fin du match.
- Le GLB final conserve les nœuds gameplay et extras attendus, tout en gardant le décor statique regroupé.
- Une manche peut être lancée, jouée et relancée sans collision invisible, géométrie hors du sol ou état cassé qui fuit vers la partie suivante.

## Limites

Les sources publiques donnent des principes de blockout, flow, narration environnementale et physique ; elles ne peuvent pas décider quels accessoires correspondent à l’univers Broskis ni fournir un barème universel de plaisir. Les critères ci-dessus sont des recommandations/inférences adaptées au gameplay et aux décisions déjà prises dans le ticket #13. Ils doivent être validés par des playtests et par le game designer.
