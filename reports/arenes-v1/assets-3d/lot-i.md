# Lot I : objets mobiles du gymnase (paniers, echelle de Gary, polisseuse, bascule, tremplin)

Branche `assets/gym-lot-i` (depuis `assets/gym-lot0`). Fichier modifie : `tools/maps-blender/gym3_props_mobiles.py` (seul). Noms `move_*`, `mass` et `collider` inchanges. Rendus Blender EEVEE, jamais teste dans le moteur.

## Defauts restants (regardes a 100 %, `lot-i/img/apres/`)

1. **Le gros plan c10 de `gros-plans.json` ne montre plus le panier** : il vise 6,6 m, le panier est maintenant a 3,05 m. Le JSON est hors de mon perimetre ; `c10b.jpg` et `c10m.jpg` visent le panier abaisse, `c10.jpg` montre le portique vu d'en bas. A recaler au lot K.
2. **Portique du panier massif** : platine, mat (0,2 x 0,24 m) et tete marine lourds, bras et jambes de force en turquoise ; lisible mais epais. Le filet est schematique (6 brins par sens, 3 faces). Petite encoche d'encre a un coin du carre de cible.
3. **Echelle** : eclats d'encre pointus au bout de chaque marche, fentes noires a la base du seau et pres de l'anse, pinceau a section carree (plat), antenne de la radio retiree (budget). Rien dans la geometrie n'est flottant.
4. **Polisseuse** : petits eclats d'encre ou les deux bras entrent dans le capot vert ; interrupteur minuscule ; la fiche est un cube (les broches creaient des faces coplanaires avec leur coque, retirees).
5. **Bascule** : un trait noir de 1 cm sur la planche pres du rouleau (visible sur `see_mid.jpg`).
6. **Tremplin** : les ressorts sont 4 tubes a 6 pans inclines, pas des spires ; ils se lisent mal depuis la vue de dessus.
7. **Non verifie dans le moteur** : collider `box` du panier = tout le portique (3,35 x 2,06 x 4,41 m, l'origine reste a 6,6 m, la geometrie pend de 2,6 a 4,4 m dessous). La pose relevee n'est pas animee ni testee.

## Ce qui est fait

- **Panier (D34)** : abaisse au repos (cercle a 3,05 m, panneau 2,0 x 1,2 m face au terrain, bas a 2,8 m), cadre a onglets et carre de cible en relief, cercle jaune, filet qui se croise, platine murale (enfoncee de 15 cm, 9 cm devant la fresque), deux bras, deux jambes de force, mat derriere le panneau : tout est relie. Pose relevee : empty enfant `move_hoop_X_pose_relevee` (pivot (-2,45 ; 0 ; 0), rotation -1,40 rad autour de y) et proprietes `pose_relevee_pivot` / `pose_relevee_axe` / `pose_relevee_angle` sur l'objet ; `tilt` du constructeur vaut 0 par defaut.
- **Echelle (D35)** : 6 marches pleines entre deux montants, compas, traverses, plateau marine, seau pose dessus avec anse et pinceau, thermos, radio, serpilliere appuyee sur le bord du plateau avec ses meches attachees a la tete.
- **Polisseuse (D36)** : cable en un seul tube continu (anneaux partages, rayon de courbure >= 13 cm), sort du dos de la poignee, ne traverse ni poignee ni plateau, boucle au sol jusqu'a la fiche.
- **Bascule et tremplin (D37)** : planche en une piece (plus de liseré cyan), 5 bandes antiderapantes en relief, fonds du rouleau en creme ; caisson a couches decrochees de 3 cm (plus de filet noir parasite), trampette montant vers le caisson.
- **Textures** : aucune nouvelle (cases `props.png` existantes) ; `gym3_tex_mobiles.py` n'a pas ete cree, donc aucun appel de dessin en plus.

## Preuves (sorties reelles)

`gym3_checks.py -- --out=checks-lot-i --vs=checks-depart` (`gymnase/checks-lot-i.json` et `.md`) : colonnes coplanaires / flottantes pour les 6 objets : 0 / 0 partout (avant : paniers 56, echelle 11, polisseuse 2 + 3 avec le sol, bascule 60, tremplin 3 + 1 flottante). Aucune paire inter-objets restante pour ces 6 objets. Seul autre objet dont un compteur change : `static_terrain` (moins de paires avec la polisseuse et le tremplin).

**Solde de triangles : -452** (scene hors personnages 73 390 -> 72 938). Par objet : paniers 664 -> 1 032 chacun (+736 pour les deux), echelle 800 -> 856 (+56), polisseuse 656 -> 916 (+260), bascule 1 000 -> 312 (-688), tremplin 1 144 -> 328 (-816) ; total 4 928 -> 4 476. Leviers : biseaux supprimes (tremplin, bascule), flasques de rouleau retirees, tubes a 3-6 pans, cable a 2 points par intervalle.

`python tools/maps-blender/gym3_audit.py` : `54 PASS / 0 FAIL sur 54 cases` (textures inchangees).

Rendus : `lot-i/planche-avant-apres.png` (planche) et `lot-i/img/avant|apres/*.jpg` (inventaire 10-15 vues A et B, c10, c10b, c10m, vues en situation, gros plans de verification). L'inventaire 09 (gradins, lot B) est inchange et n'est pas versionne ici.

Rejouer : `blender -b --factory-startup --python tools/maps-blender/gym3_checks.py -- --out=checks-lot-i --vs=checks-depart`.

## Regles apprises (pour les autres lots)

- Une coque d'encre decale chaque face de 20 mm (boite non biseautee) a 31 mm (biseau) : deux faces de meme orientation a moins de 12 mm, **coque comprise**, comptent comme coplanaires. Espacer les plans de 15 mm au moins, et garder le dessous d'un objet pose au sol hors de 9 a 43 mm de hauteur.
- Les bords d'un tube polyligne a segments separes laissent des trous dans la coque : utiliser `sweep` (anneaux partages).
- Un solide qui en coiffe un autre (cadres, bandes) se fait en anneau prismatique (`frame_ring`) plutot qu'en barres qui se recouvrent.
