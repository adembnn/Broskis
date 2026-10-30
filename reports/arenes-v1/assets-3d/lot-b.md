# Lot B : fans en carton et gradins du gymnase (D07, D08, D09)

Branche `assets/gym-lot-b` (partie de `assets/gym-lot0`). Rendus Blender (EEVEE), pas moteur : le gymnase v3 n'est toujours pas dans le moteur (D01).
Planche AVANT / APRES : `reports/arenes-v1/assets-3d/lot-b/planche-AVANT-APRES.png` ; rendus a 100 % dans `lot-b/avant/` et `lot-b/apres/` ; vues complementaires (ensemble, dos, cote, planches, rang haut, pancarte) : `lot-b/planche-vues-complementaires.png`.

## Defauts restants (a lire en premier)

1. **Les 6 cartons de la scene (`static_stage`, c09) ne sont PAS corriges.** Ils sont poses par `gym3_salle.py` (lot D, lignes 80-82) avec les decalques `cut_*` : escalier de pixels, cone beige sur le visage (D08), pied coupe par la scene (D09), epaisseur nulle. c09 AVANT et APRES sont identiques. Le correctif est pret : `build_stage_fans(items)` dans `gym3_props_fans.py` (essaye : objet `static_stage_fans`, materiau `M_fans`). Lot D remplace la boucle des 6 decalques par `build_stage_fans([(pose, cx_, -cz_ + 0.03, STAGE_Y, ss, flip, yaw), ...])` (`pose` de 0 a 15 ; le pied du carton est pose a `z = STAGE_Y`).
2. **Impression floue en tres gros plan.** La feuille fait 1024 x 1024, soit 160 px par metre sur le carton : c04 grossit environ 6 fois, les visages sont doux (filtrage lineaire), sans escalier. Passer a 2048 x 2048 doublerait la nettete (+12 Mo de memoire) ; non essaye, a decider avec le budget memoire.
3. **Le budget de triangles est tenu de justesse : 79 612 pour 80 000** (base du lot 0 : 73 390). Pour y rester, le nombre de cartons est passe de 44 a **40** et la precision du contour baisse avec la distance (6 mm au rang 0, 11 mm aux rangs 3 et 4 : contour un peu anguleux visible a 100 % sur les cartons du fond). Tout autre lot qui ajoute des triangles depasse le budget.
4. **Variete limitee** : 16 poses, chacune reprise 2 a 3 fois (miroir au hasard). Visages sans nez, un seul regard par pose. Le cornet se lit comme un gobelet de loin. La coiffure afro garde un trait d'encre fin en haut du front.
5. **Fentes** : 51 trous decoupes (jour de 20 cm2 ou plus entre un bras et la tete) ; fins a distance, ils laissent voir le decor derriere. Les fentes plus petites sont comblees (se lisent comme de l'encre).
6. **Compteur de coplanaires des gradins** : `move_bleachers` 452 -> 409 au total, mais la part « coque d'encre » passe de 129 a 351 (les coques inversees, cachees par le culling, des 15 planches se recouvrent) ; hors coque : 323 -> 58. Le controle ne garde que 4 exemples : les 58 restantes ne sont pas localisees.
7. **Dependances** : la pancarte BROSKY #1 utilise encore le decalque `fansign_brosky` de `decals.png` (lot F ne doit pas le supprimer ; `cut_a..f` restent utilises par la scene tant que le lot D n'a pas fait le point 1). `fans.png` n'est pas dans `layout.json` : l'export vers le moteur (D01) devra ajouter cette image et le materiau `M_fans`. `gym3_audit.py` ne la lit pas (je l'ai auditee a part).
8. `CLAUDE.md` non mis a jour (hors de mon perimetre) : a ajouter, « fans du gymnase = silhouette en geometrie + feuille `fans.png` opaque, 16 poses, 40 cartons ».

## Ce qui a ete fait

- **Cartons** : plaque de 4,5 cm dont le contour est de la geometrie (champ de distance de la pose, contour extrait par marching squares, simplifie par Douglas-Peucker, trous decoupes). Le bord est donc anticrenele par le moteur. L'impression (visage, vetement, bras) est une feuille **opaque sans alpha** `tools/maps-blender/gym3-tex/fans.png` ; chants et dos en carton uni, donc plus de panneau marine derriere (D08). Le meme code de formes peint la case et fournit le contour : le bord de la geometrie tombe sur le trait d'encre.
- **Poses** : 16 poses (6 peaux, 5 cheveux, 8 vetements ; casquette, bonnet, serre-tete, couronne, chapeau, lunettes, moustache, peinture de joue, cornet, doigt de mousse, pompons, fanions, pancartes ; bras leves, croises, tenus). Plus de cone ou de triangle colle sur un visage : les accessoires sont tenus a la main.
- **Pieds** : chaque carton se tient debout sur le dessus du banc (pied a `z` du banc, rien d'enterre) avec une jambe de force en carton derriere ; 3 profondeurs (0, 6, 12 cm) et 2 m mini entre deux cartons d'un rang (D09).
- **Gradins** (`gym3_props_ring.py`, bloc `build_bleachers`) : dessus fait de 3 vraies planches par rang (joints reguliers et alignes sur 32 m, plus de tuiles aux joints decales ni de decalques a 2 mm), contremarche et bande marine sans recouvrement, banc pose sur des pieds qui entrent dans les planches, garde-corps en boites (les tubes a 6 pans donnaient des pointes noires aux jonctions).
- **Textures** : 16 cases de poses auditees par `tex_cartoon_audit.audit_cell` (seuils inchanges) : 16 PASS, 4 a 6 couleurs, 1 a 3 tons.

## Preuves (sorties reelles)

`python tools/maps-blender/gym3_audit.py` : `54 PASS / 0 FAIL sur 54 cases` (feuilles existantes, inchangees).
Audit de la feuille des fans (cases de poses) : `16 PASS / 0 FAIL sur 16 poses`.
`blender -b --factory-startup --python tools/maps-blender/gym3.py -- 1 --fast` : code 0, `triangles ... : 79612  (budget : 80 000)`, `objets de scene : 61`.

`gym3_checks.py -- --out=checks-lot-b --vs=checks-depart --no-persos` (fichiers `gymnase/checks-lot-b.json` et `.md`) :

    move_bleachers tris 3288 -> 2208; coplan. 452 -> 409; coplan. inter 102 -> 14; dont coque 129 -> 351; compos. 257 -> 92; plis 354 -> 280; facettes 1242 -> 1104
    static_fans_cardboard tris 1268 -> 8570; coplan. 6 -> 3; coplan. inter 88 -> 0; flott. 45 -> 0; compos. 45 -> 82; decal. 45 -> 1; facettes 543 -> 0

`gym3_fans_checks.py` (nouveau, lecture seule ; `gymnase/lot-b-fans.json`) : `cartons 40`, `poses_distinctes_UV 16` (lu dans les UV, independamment du placement), `epaisseur_min_m 0.045` et `cartons_sous_0_04 0`, `sommets_enterres_plus_de_3mm 0`, `triangles_objet 8570`. Le test d'enterrement ecarte la coque d'encre des autres objets (decalage de 3,5 cm, normales vers l'interieur) ; verifie en baissant les cartons de 2 cm : 406 sommets enterres detectes.

## Decisions prises (sans poser de question)

- Silhouette en geometrie + impression opaque plutot que decalque alpha : c'est le seul moyen d'avoir des bords lisses et une epaisseur.
- Une feuille `fans.png` a part (un seul materiau pour les 16 poses) plutot que 16 couleurs unies (16 appels de dessin) ou les 9 cases de `props.png` (une seule peau). Elle n'entre pas dans `layout.json` (lot F) : `gym3_tex_fans.ensure()` la regenere si le code a change (signature dans `fans.json`).
- 40 cartons et precision decroissante pour tenir le budget de 80 000 triangles (voir defaut 3).
- `defauts.json` non modifie (hors perimetre) : le compte des poses est dans `lot-b-fans.json`.
- Nouveaux fichiers : `gym3_tex_fans.py`, `gym3-tex/fans.png`, `gym3-tex/fans.json`, `gym3_fans_checks.py` (le controle des cartons ne peut pas vivre dans `gym3_checks.py`, hors perimetre).

## Rejouer

`python tools/maps-blender/gym3_tex_fans.py` (feuille), puis `blender -b --factory-startup --python tools/maps-blender/audit_gym_assets.py -- close c04_fans` et `-- game g7_gradins_nord`, puis `gym3_fans_checks.py`. Apres `gym3.py` ou `gym3_audit.py`, restaurer `reports/arenes-v1/gymnase/` (`git checkout -- reports/arenes-v1/gymnase/`).
