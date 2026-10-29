# Lot H : mobilier de plateau (D24 a D33)

Branche `assets/gym-lot-h` (depuis `assets/gym-lot0`). Fichiers modifies : `tools/maps-blender/gym3_props_mobilier.py` (les 10 objets), nouveau `tools/maps-blender/gym3_tex_mobilier.py` (9 decalques), `tools/maps-blender/gym3-tex/decals.png` et `layout.json` (regeneres par ce nouveau script). Aucun fichier de texture du lot F n'est edite.

## Defauts restants (a lire en premier)

1. **Table des juges : 9 paires coplanaires** (reel / reel, ecart 0,5 et 10,5 mm) viennent de `chair_geom` (lot G : assise et dossier a 0,5 mm des pieds). Aucune ne vient de ma geometrie. A refermer quand le lot G sera fusionne.
2. **Chariot de ballons : 24 paires coplanaires, toutes avec une coque d'encre** (0 reel / reel). Balles basse resolution (8 pans x 4 anneaux) qui se touchent : chevauchement de coques, invisible.
3. **Stand de Nigel : 52 paires coplanaires, toutes avec une coque** (0 reel / reel, 0 piece flottante) : coques de caisses jointives, cachees entre les caisses. Le critere « 0 face coplanaire » est tenu pour les faces visibles, **pas pour le compteur brut** de `gym3_checks.py`, qui compte aussi les coques. Meme chose pour le distributeur, la sono et les caisses (2 a 8 paires de coque).
4. **Stand de merch : 2 paires reel / reel** (10,2 mm) entre le bord arriere du plateau et le montant de la tringle. Non corrige (non visible).
5. Traits d'encre fins encore visibles a 100 % sur c12 : un filet noir vertical sur 2 jonctions de caisses (x 885 et 1000 px) et un petit trait sous le tableau SOLD OUT. Sur c11, trois petits traits noirs sur le plateau du merch (cause non trouvee).
6. Rideau du stand : 5 panneaux espaces, le fond se voit entre eux (choix de budget triangles).
7. Wet floor : lisible a 832x384 seulement parce que les plaques sont tournees de 90 degres par rapport au placement de la scene (`gym3_scene.py`, hors lot) ; vu depuis le nord ou le sud, la plaque est de profil. Une coque d'encre epaisse deborde au pied de la plaque (vue B de l'inventaire).
8. Distributeur : sans biseau (le biseau coutait +1 170 triangles) ; angles vifs. Canettes tres petites a 832x384.
9. Halo du boitier de gradins : objet enfant `gradins_box_halo` (decalque sans encre, 8 triangles). Le lot J (casse) doit le cacher quand `break_gradins_box` se brise. Les halos des ampoules du stand de Nigel ne sont pas faits (une coque d'encre derriere un decalque flottant se voit comme un carre noir).
10. Aucun texte ajoute (`TEXTS` reste a 8) ; pictogrammes dessines en formes.
11. `decals.png` : le rangement guillotine de `tex_lib.pack` ne tenait plus les 39 cases ; `gym3_tex_mobilier.py` le remplace par un rangement MaxRects (variable du module `gym3_tex_main`, pas un fichier du lot F). **A la fusion avec le lot F, regenerer les feuilles avec `blender -b --factory-startup --python tools/maps-blender/gym3_tex_mobilier.py`** (au lieu de `gym3_tex.py`) : les PNG et `layout.json` de cette branche entreront en conflit.

## Solde de triangles (mesure `gym3_checks.py`, base lot 0 = `checks-depart.json`)

Lot H : **10 436 -> 9 804 = -632**. Scene entiere : 73 390 -> 72 758 = **-632** (hors personnages).

| objet | tris avant | tris apres | coplan. avant | coplan. apres | flott. avant | flott. apres |
|---|---:|---:|---:|---:|---:|---:|
| break_judges_table | 1428 | 1548 | 78 | 17 | 3 | 0 |
| break_merch | 1452 | 952 | 204 | 4 | 1 | 0 |
| break_nigel_booth | 1708 | 2020 | 156 | 52 | 20 | **0** |
| break_soda | 1000 | 404 | 6 | 2 | 3 | 0 |
| break_crates | 1064 | 804 | 105 | 0 | 0 | 0 |
| break_gradins_box | 488 | 604 | 8 | 0 | 1 | 0 |
| phys_pa_nigel | 728 | 816 | 20 | 8 | 0 | 0 |
| phys_trophy | 600 | 960 | 2 | 0 | 0 | 0 |
| phys_wetfloor | 104 | 120 | 2 | 0 | 4 | 0 |
| phys_ballcart | 1864 | 1568 | 8 | 24 | 15 | 0 |
| gradins_box_halo (nouveau) | 0 | 8 | 0 | 0 | 0 | 0 |

Postes payes : biseaux du distributeur (et reduits sur les caisses), balles du chariot (8 pans), ampoules, cylindres de la sono et du trophee, tubes a 4 ou 6 pans, 4 tee-shirts au lieu de 5, 5 panneaux de rideau au lieu de 8.

## Ce qui a ete fait, objet par objet

- **Wet floor (D27)** : deux plaques en trapeze 0,58 x 0,90 m (hauteur 0,87 m), face jaune avec bonhomme qui glisse et flaque (decalque `wet_face`, UV directement sur la grande face du prisme : pas de quadrilatere flottant), charniere noire. Lisible sur g5 a 832x384 (`lot-h/g5-832x384-avant-apres.png`).
- **Stand de Nigel (D28)** : 5 caisses sans jour noir entre elles, ossature a 4 montants plantes dans le plateau, 4 longerons, auvent rayure, rideau accroche au longeron, guirlande de 4 ampoules accrochees a un fil tendu entre les montants (ampoule `glow_win`, moins saturee que `glow_warm`), tableau « SOLD OUT 14/14 » entier sur un support entre les caisses et le plateau, haut-parleur et micro a fil poses sur le plateau.
- **Table des juges (D25)** : tapis qui relie la table et les 3 chaises, galon dore en vrai ruban, cloche de reception lisible, 3 cartes (deux neutres, un sourire), piles de papiers de 2,2 cm, carafe, micro.
- **Stand de merch (D29)** : 4 tee-shirts en prismes de 2,6 cm avec autocollant, plateau sans pointe de coque, jupe verte epaisse, presentoir de cartes (image sur la face du dessus).
- **Distributeur (D30)** : flancs au raisin, dos de tole a grille et trappe cadenassee, 3 canettes qui se touchent.
- **Caisses (D31)** : lattes qui depassent de >= 15 mm, panneau fragile sur chaque face avant, plus de caisses qui se penetrent.
- **Boitier de gradins (D32)** : cable qui descend le long du poteau et s'enfonce dans une multiprise, plaque a fleches, voyants, lampe avec halo.
- **Sono (D33)** : flancs a l'adhesif et a l'autocollant, dos a prises, patins, poignee de fil.
- **Trophee (D26)** : anses en tores epais (plus de coque baveuse), coupe a 10 pans, contour fin 0,02 (objet petit a anses minces ; a valider avec D41).
- **Chariot de ballons (D24)** : balles lisses a ceinture marine, cage a contour fin, roulettes sur chapes.
- `mass`, `collider`, noms `break_` / `phys_` conserves.

## Preuves (sorties reelles)

- `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks-lot-h --vs=checks-depart` : `checks-lot-h.json` et `.md` dans `reports/arenes-v1/assets-3d/gymnase/` ; `break_nigel_booth` : 0 piece flottante (20 avant), 52 paires coplanaires dont 52 avec une coque (156 avant) ; scene : `triangles_scene_hors_persos` 72 758.
- `python tools/maps-blender/gym3_audit.py` : `63 PASS / 0 FAIL sur 63 cases` (54 avant + 9 decalques).
- Inventaire 03-08, 16, 24-26 (vues A et B) : `lot-h/planche-avant-apres.jpg` (AVANT A, AVANT B, APRES A, APRES B).
- Gros plans c11, c12, c14, c16, c18, c20 et g5 ouverts a 100 % (rendus `audit_gym_assets.py -- close|game|inv`, non versionnes) ; paires AVANT / APRES : `lot-h/c12-avant-apres.jpg`, `lot-h/c14-avant-apres.jpg`, `lot-h/g5-832x384-avant-apres.png`.
- Fichiers versionnes de `gymnase/` restaures avant commit (`objets.json`, `audit-textures.txt`).
- Limite : rendus Blender (EEVEE), pas moteur ; z-fighting non teste dans le moteur (lot K).
