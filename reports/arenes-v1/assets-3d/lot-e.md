# Lot E : murs, plinthes, habillage des murs (D17, D18)

Branche `assets/gym-lot-e` (depuis `assets/gym-lot0`). Fichiers modifiés : `tools/maps-blender/gym3_murs.py` (réécrit). Fichiers ajoutés : `tools/maps-blender/gym3_tex_murs.py`, `gym3-tex/murs.png`, `gym3-tex/murs-layout.json`, `gym3-tex/audit-murs.txt`. Rien d'autre n'est touché.

## Défauts restants (d'abord)

1. **Les rainures se lisent peu.** Rainure crème de 7 cm de profondeur : un filet d'encre d'un pixel à son bord haut, la paroi haute est marine. De face et de loin, ce sont des bandes pâles entre les couleurs. Les rainures marine (variantes 1 et 2) se lisent mieux.
2. **Mortier gris dans les rendus Blender** : le crème des joints sort gris clair sous l'éclairage de Blender (même effet qu'avant). Non vérifié dans le moteur.
3. **Bas des murs nu là où il n'y a pas de tapis** : le mur nord (gradins devant) et le mur sud devant la scène n'ont pas de tapis, le socle de 1,2 m est un aplat crème (visible à la planche d'inventaire). Choix repris de l'ancien code ; aucun tapis ne passe derrière les gradins.
4. **Vitres étirées** : le décalque `window_night` (lot F) est étiré sur 5 largeurs de vitre différentes, les immeubles peints s'allongent dans les fenêtres étroites (variante 2).
5. **Contour d'encre élagué sur les panneaux** : seules les parois horizontales des rainures gardent leur coque (le reste est caché derrière les piliers ou ne se voit pas de face). Dans le décor, seules les coques de faces horizontales et de faces parallèles au mur tournées vers la salle sont retirées. Vu seulement sur les rendus Blender : le jeu lit la coque avec le culling des faces arrière, non testé.
6. **Sommets orphelins** : l'élagage retire les faces de coque mais garde leurs sommets (gym3_checks.py lit la coque comme 2e moitié des sommets). Un panneau a 160 sommets pour 80 utilisés. Le lot K doit exporter sans les sommets sans face (le glTF de Blender ne les exporte pas par défaut, non vérifié). Les `dimensions` de `objets.json` en tiennent compte : 0,51 m d'épaisseur affichée pour 0,45 m de dalle.
7. **Contacts avec d'autres lots, hors de mon périmètre** : `gym3_checks.py` signale encore des paires coplanaires entre mes panneaux et `static_set_dressing` (coques d'encre des affiches et bannières, 0,2 mm du plan du mur : lot D) ; entre `static_wall_dressing` et `move_bleachers` (piliers du mur nord contre le dos des gradins, plan à 15,1 m : lot B). Compteur `plis` de coque du décor : 46 → 1068 (diagnostic : coques de pièces voisines qui se touchent ; aucun défaut visible repéré).
8. **Une 4e feuille de texture** (`M_murs`, `murs.png`) : +1 appel de dessin et +1 feuille 1024 en mémoire (la mesure `mesures.txt` donne 4,0 Mo avec 4 feuilles, budget 8). Elle ne rentre pas dans `terrain.png` (3 cases de 512 px, il reste une case de 256) : à replier dans l'atlas par le lot F ou K si on veut un appel de moins.
9. **Variantes d'architecture, pas de matière** : les 3 variantes diffèrent par les fenêtres (1, 2 ou 3), la rainure marine (basse ou haute) et le décalage des briques. Les panneaux sont voisins deux à deux différents. Le saut de coursage à la jonction de deux variantes est caché derrière le pilier (0,45 m de chaque côté) mais se voit en regardant le mur de biais.
10. **Pas de test dans le moteur** : tout est jugé sur des rendus Blender (EEVEE), le moteur charge toujours l'ancien gymnase (lot K).

## Ce qui a changé

- **22 panneaux** : dalles de 0,45 m d'épaisseur, face avant dans le plan du mur (le volume part vers l'extérieur : rien ne dépasse dans la salle, les décalques à 0,07 m restent devant), arêtes verticales avant biseautées (8 cm), 3 rainures en creux centrées sur 2,4 / 4,8 / 7,2 m, bandes jaune / vert / bleu comme avant. Chaque bande de briques tient dans un carreau de texture : UV de 0 à 1 exactement, plus de quart de tour ni de miroir au hasard (c'était le patchwork d'avant, voir `avant/c15_mur_briques.jpg`).
- **Briques** : module 1,2 x 0,6 m (avant 0,5 x 0,33), joint de 12,8 cm (24 px sur la feuille, encre 7 px), carreau de 2,4 m. Nouvelle texture dans `gym3_tex_murs.py` (**fichier à part : je n'ai touché ni `gym3_tex_terrain.py`, ni `terrain.png`, ni `layout.json`**) ; la feuille `murs.png` est branchée sur `pool_lib` par `gym3_murs.py` (résolution du nom de surface et du matériau), gouttière de 32 px de motif répété autour de chaque carreau pour que filtrage et mipmaps se raccordent.
- **Variantes** (`VARIANTS`, `PANEL_VAR`) : classique (1 grande fenêtre), double (2 fenêtres, rainure basse marine), triple (3 fenêtres étroites, rainure haute marine), rythme S 0-1-2-0-1-2, N 1-2-0-1-2-0, E 2-0-1-2-0, W 0-1-2-0-1.
- **Plinthes** : tapis verts contigus (modules d'environ 1,9 m, arête avant biseautée, joint en V entre modules) entre les piliers ; ni au nord ni devant la scène, coupés de 1,7 m autour de chaque porte.
- **Piliers** : base marine, tapis vert, bande crème, fût acier, chapiteau marine, section à pans coupés, ombrage à arêtes vives ; 4 piliers d'angle (l'ancien code en posait 2 qui se chevauchaient dans chaque angle).
- **Fenêtres** : cadre creux (4 pans, face avant), vitre en retrait de 14 cm, appui saillant de 30 cm (au-dessus des bannières, qui montent à 6,85 m).
- **Portes** : montants et linteau saillants, vantaux en retrait avec panneaux verts, barres antipanique et leurs supports, seuil ; panneau de sortie décollé du mur sur 2 tiges, boîtier de 24 cm d'épaisseur avec dos.
- Interface conservée : `build_wall_panels()`, `build_wall_dressing()` (renvoie `(A, W)`), `SIDES`, `wall_pos`, propriété `panel_width` ; le décor est un seul objet `static_wall_dressing`.

## Preuves (sorties réelles)

| Contrôle | Résultat |
|---|---|
| Triangles des murs (22 panneaux + décor) | **9 404** (avant 6 104) : décor 6 720, panneaux 22 x 122 = 2 684 ; limite 12 000. Scène hors personnages : 76 690 (budget 80 000, valeur de départ 73 390). |
| `objets.json` (extrait `lot-e/apres/objets-murs.json`) | panneau est/ouest : 0,51 x 6,465 x 9,022 m ; nord/sud : 6,331 x 0,51 x 9,022 m (épaisseur affichée 0,51, dalle 0,45) ; avant : 0,0 d'épaisseur. |
| `gym3_checks.py` (`lot-e/checks-lot-e.json` et `.md`, contre `checks-depart`) | panneaux : coplanaires dans l'objet **0** (inter-objets : voir défaut 7), 1 composante chacun (avant 56). Décor : coplanaires **208 -> 0**, pièces flottantes **62 -> 0**, facettes > 60 degrés 1 756 -> 120, pointes de coque 0. |
| `python tools/maps-blender/gym3_audit.py` | `54 PASS / 0 FAIL sur 54 cases` (seuils non assouplis) |
| `python tools/maps-blender/gym3_tex_murs.py audit` | `3 PASS / 0 FAIL sur 3 cases` (même fonction `audit_cell`, échelle 448/256 ramenée aux 256 px des autres cases) ; `gym3-tex/audit-murs.txt` |
| `gym3.py -- 1 --fast` | termine sans erreur, 61 objets de scène |

Les 4 PNG de feuilles ne sont pas régénérés par mon lot sauf `murs.png` (`blender -b --factory-startup --python tools/maps-blender/gym3_tex_murs.py`).

## Rendus ouverts à 100 %

Planche AVANT / APRES : `C:\Users\Adem\Broskis-wt\gym-lot-e\reports\arenes-v1\assets-3d\lot-e\planche-AVANT-APRES.png`. Inventaire 37-59 (haut : avant, bas : après) : `...\lot-e\planche-inventaire-37-59.png`. Rendus individuels en JPEG dans `lot-e/avant/` et `lot-e/apres/` : inventaire 37 à 59 (vue 3/4 depuis la salle, et `_B` gros plan de face), gros plans `c15_mur_briques`, `c15b_mur_sud_coin`, `c15c_coin_porte`, `c15d_mur_haut`, `c15e_fenetres_ouest` (c15 d'origine = `c15_mur_briques`), vues de jeu g2 à g5 en 1600x900 et 832x384, vues larges `mur_ouest/est/sud/nord`. Les caméras sont dans mon script de rendu (hors dépôt, réutilise les fonctions de `audit_gym_assets.py`) ; la vue d'inventaire des panneaux est placée côté salle (la vue de l'audit les montrait par le dos).

Ouverts et regardés à 100 % : c15, c15c, c15d, c15e, c15b, 37, 38 (gros plan), g2/g3/g5 en 832x384, mur_est, mur_nord, mur_ouest, mur_sud, mur_est_bas. Non regardés à 100 % : les 22 inventaires un par un (vus en planche de contact, 256 px).

## Décisions prises (sans question)

- Face avant dans le plan du mur, relief vers l'extérieur et en creux : les décalques des lots D et F ne bougent pas.
- Rainures en creux plutôt que corniches en relief (bannières à 0,07 m du mur, et la boîte de collision du panneau se calcule sur ses dimensions).
- Feuille de texture séparée plutôt que modifier celle du lot F.
- Contour d'encre élagué pour tenir sous 12 000 triangles (sinon 14 300).
