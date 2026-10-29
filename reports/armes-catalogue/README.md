# Fiche #15 · le catalogue d'armes de la v1 (cadrage, rien de figé)

Cinq planches visuelles. **Rien de visuel n'est retenu** : maquettes de principe. Les 8 armes 3D sont de vrais rendus du jeu (`outils/rendre-armes.mjs`), les 12 autres sont des noms de travail. Les planches se régénèrent avec `node reports/armes-catalogue/outils/capturer.mjs`.

| Planche | Contenu |
|---|---|
| `planche-1-combien.png` | 30, 20 ou 14 armes ; répartition par salle du lore A |
| `planche-2-categories-traits.png` | 4 catégories, une 5e ?, 9 traits (8 + Boomerang) |
| `planche-3-raretes.png` | **v2** : 4 niveaux en 3 couches empilables (couleur, brillance, aura au sol) |
| `planche-4-lecture-ecran.png` | **v2** : forme = ce que ça fait, couleur = rareté, symbole = effet |
| `planche-5-les-8-au-crible.png` | mon avis sur les 8 armes actuelles, à corriger par Adem |

## Réponses d'Adem (27 oct.)
- **Rareté obligatoire** ; la règle « zéro holographie, zéro dégradé de rareté » est levée.
- **Les 8 armes actuelles sont à améliorer grandement** (« moches ») : inspiration jeux mobiles et PC. Recherche de références en cours (`refs/REFERENCES.md` quand elle sera finie).
- **Grenade : un 4e type de bot** qui la lance (Lobber, nom de travail).
- Questions 5 et 6 mal comprises : planches refaites (3 et 4).

## Faits tirés du code et du lore
- Le moteur a 4 catégories (tir, grenade, lancer, bouclier) et 8 traits, un trait par arme. Les 8 armes 3D se répartissent 2 par catégorie. Le trait `healing` n'est porté par aucune arme.
- Le Hubcap Halo de Big Bill (lore A) « revient » : trait **Boomerang** neuf. Le Gravy Boat laisse une flaque : déjà `slippery`.
- 61 à 118 Ko par glb : 30 armes ≈ 3 Mo. Le coût d'une arme est son travail, pas la performance.
- Dilution (estimation) : sur 8 combats de bande, avec 30 armes chaque arme tombe ≈ 1 fois, avec 20 de 1,3 à 2, avec 14 de 2 à 2,7.

## Questions encore ouvertes (la réponse par défaut vaut si pas de réponse)
1. **Taille** : a) 30 · **b) 20 (défaut)** · c) 14.
2. **Les 8 armes** : refaites (design à reprendre à partir des références) ; dis lesquelles tu aimes, et ce qui cloche.
3. **Catégories** : **a) garder les 4 (défaut)** · b) + Piège · c) + Balayage.
4. **Traits** : **a) 8 + Boomerang (défaut)** · b) + Appât, Billard, Public.
5. **Couches de rareté** : a) couleur seule · b) couleur + brillance · **c) couleur + brillance + aura au sol (défaut)**.
6. **Lecture à l'écran** : a) objet seul · **b) forme + couleur + symbole (défaut)** · c) forme + couleur sans symbole.
7. **Armes lâchées par un bot** : **a) temporaires, le temps du combat (défaut)** · b) elles rejoignent la collection (touche à la fiche #17).
8. **Lobber** : comportement du 4e type de bot (à définir dans la fiche #14 : tient une grenade, reste derrière le Heavy, cercle rouge au sol avant de lancer).
