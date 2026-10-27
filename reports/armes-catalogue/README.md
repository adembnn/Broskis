# Fiche #15 · le catalogue d'armes de la v1 (cadrage, rien de tranché)

Quatre planches visuelles, à regarder dans l'ordre. **Rien de visuel n'est retenu** : ce sont des maquettes de principe. Les 8 armes en 3D sont de vrais rendus du jeu (`outils/rendre-armes.mjs`) ; les 12 autres sont des noms de travail.

| Planche | Question | Ma reco |
|---|---|---|
| `planche-1-combien.png` | 30, 20 ou 14 armes ? | **20** (8 existantes + 5 par salle + 2 de boss) |
| `planche-2-categories-traits.png` | Une 5e catégorie ? Quels traits ? | **Garder les 4 catégories**, 8 traits + **Boomerang** |
| `planche-3-raretes.png` | Comment dire « plus rare » ? 5 pistes plates | **C · marges de sticker**, 3 niveaux (8 / 8 / 4) |
| `planche-4-lecture-ecran.png` | Comment l'arme se lit sur un petit téléphone ? | **C · contour de la couleur de la catégorie** |

## Ce que le code et le lore disent
- Le moteur a 4 catégories (tir, grenade, lancer, bouclier) et 8 traits, un trait par arme. Les 8 armes 3D se répartissent 2 par catégorie. Aucune notion de rareté n'existe.
- **La grenade n'a pas de propriétaire** : Charger tient un lancer, Shooter un tir, Heavy un bouclier (fiche #14), donc une grenade ne tombe jamais d'un K.O.
- **Le trait `healing` n'est porté par aucune arme** aujourd'hui.
- Le lore A donne un rangement naturel : une arme appartient à la salle où on la trouve (gymnase, salle des fêtes), plus les 2 armes de boss. Le Hubcap Halo de Big Bill « revient » : il faut un trait **Boomerang** neuf. Le Gravy Boat laisse une flaque : c'est déjà le trait `slippery`.
- La grammaire du jeu (`src/ui/styles.ts`) interdit holographie et dégradé de rareté : les pistes de rareté sont plates.
- Poids : 61 à 118 Ko par glb, donc 30 armes ≈ 3 Mo. Le coût d'une arme est son travail (modèle, réglage, 4 répliques, voix), pas la performance.
- Dilution (estimation, pas mesure) : dans 8 combats de bande, un bot K.O. lâche une arme de sa catégorie. Avec 30 armes chaque arme tombe ≈ 1 fois, avec 20 de 1,3 à 2, avec 14 de 2 à 2,7. Sous une fois, la fusion des doublons n'a rien à fusionner.

## Questions pour Adem
Chaque réponse par défaut vaut si tu ne réponds pas.

1. **Taille du catalogue v1** : a) 30 · **b) 20 (reco, défaut)** · c) 14.
2. **Les 8 armes déjà modélisées** : **a) toutes gardées (reco, défaut)** · b) j'en écarte certaines (dis lesquelles).
3. **Catégories** : **a) garder les 4 (reco, défaut)** · b) + Piège (zone posée au sol) · c) + Balayage (mêlée).
4. **Traits** : **a) 8 + Boomerang (reco, défaut)** · b) + Appât, Billard, Public (pensés pour la bande, 3 effets de plus dans le moteur).
5. **Rareté** : a) couleurs classiques · b) place à l'affiche · **c) marges de sticker (reco, défaut)** · d) pas de rareté, rubans de fusion · e) étiquette de prix.
6. **Lecture à l'écran** : a) objet seul · b) plaque de catégorie + pastille de trait · **c) contour de la couleur de la catégorie (reco, défaut)**.
7. **La grenade, sans bot qui la tient** : a) un 4e type de bot qui la lance · **b) grenade réservée aux coffres et aux boss (reco, défaut)** · c) le Heavy lâche aussi une grenade.
8. **Une arme lâchée par un bot** : **a) reste en main le temps du combat seulement, la collection vient des coffres et des boss (reco, défaut)** · b) elle rejoint la collection. (Touche à la fiche #17.)

Option la plus forte écartée de ma reco : la rareté **d** (aucune rareté, seulement la fusion) : la plus simple, mais rien ne distingue un coffre précieux d'un autre.
