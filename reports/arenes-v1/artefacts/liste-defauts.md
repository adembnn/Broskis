# Liste des defauts d'artefacts (piscine, fiche #13)
Source : `inventaire-AVANT*.png|jpg` (commit af177ad) regarde case par case, puis `inventaire-APRES*` (pages `-pNN.jpg` : cases de 768 px, etiquette sous chaque case).
Cause = code responsable. Etat : CORRIGE (vu disparu sur l'inventaire APRES ET sur les rendus de jeu), PARTIEL, RESTANT.

| Objet(s) | Defaut vu | Cause | Correctif | Etat |
|---|---|---|---|---|
| 4 personnages + heros | contour herisse : franges, pointes, aiguilles noires dans le visage | `pool.character()` : Solidify sur un maillage glb a sommets dedoubles a chaque arete dure | `ink_shell()` : coque sur copie soudee, normale moyenne par sommet, decalage egal | CORRIGE (pointes) ; RESTANT : traits d'encre fins dans les visages du barbare et du heros (coque de la tete qui affleure entre sourcils et barbe) |
| baleine, canard, tortue, balle geants et petits, bouees, bouees empilees | rectangles de tons differents, pois et etoiles coupes en bordure | `pool_lib._uv_box` : decalage ALEATOIRE par face + echelle propre a chaque face dans une case a 3 bandes | cases a bandes : une bande choisie par la normale ; cases a motif : petite face = fond uni, grande face = fenetre centrale ; `:flat` pour les jouets ; pois de la baleine poses une fois | CORRIGE (motifs : voir « pertes voulues ») |
| mouette GULLY | eclats, triangles de texture qui se superposent | memes UV aleatoires sur les cases rayees `vinyl` | `vinyl:flat`, bandes par la normale | CORRIGE (reste du blanc par plaques : les bandes d'eclat par la normale) |
| parasols x5 | fuseaux a motifs coupes ; coque d'encre dechiree (62 % des sommets dedoubles) | UV aleatoires ; triangles non soudes | fuseaux unis jaune/creme, sommets partages, simple face | CORRIGE |
| chariots K1 K2, bacs, bancs, chaises, glaciere, cone, bidons, planches, tapis, caisse, barriere, jardinieres, bouees de rappel | tons aleatoires par face (plaques grises, bandes sombres dans le bois), motifs tronques | idem `_uv_box` | idem | CORRIGE |
| chariots, tout objet a contour (Solidify) | 8-10 % de sommets dedoubles : coque entrouverte | primitives qui se touchent non soudees | `remove_doubles` dans `Acc.build` si contour | CORRIGE |
| bannieres x5 | bande grise-lilas en bas, etoiles coupees | grande face = case entiere avec ses bandes d'eclat et d'ombre | face a plat + deux etoiles posees une fois ; fenetre centrale pour les cases a motif | CORRIGE (leger halo plus clair autour des etoiles : RESTANT) |
| terrain, margelle, plage, rue | aucun defaut visible a 100 % ; 5 % des faces frolent le bord d'une case voisine de la feuille | joint blanc au bord de la case par conception (retrait 3,6 px) | un retrait de 8 px EFFACE les joints (essai A/B `ab/ab-bleeding-8px-efface-les-joints.png`) : refuse | RESTANT (mesure, invisible dans les A/B) ; vrai correctif = gouttieres dans la feuille |
| grillage, poteaux ; arbres ; ligne d'eau | debord d'atlas (428 + 700 faces) | UV 0..1 sur toute la case | retrait de 8 px (`CL_M`, `_m()`) | CORRIGE |
| decalques de la buvette | 4 mm au-dessus de la surface : scintillement possible a distance | `Acc.decal(off=0.004)` | 12 mm | CORRIGE (mesure du controle : 0 decalque a moins de 8 mm) |
| toute la scene | chaque export donnait une scene differente (ecart 9-10/255 entre deux lancements) | iteration d'un `set` de faces, `hash(name)` | tri des faces, `zlib.crc32` | CORRIGE |
| grandes faces a motif (planches, panneaux, billboards) | motif coupe au bord | fenetre centrale, echelle uniforme | RESTANT : etoiles des billboards et du panneau `high_board` coupees au bord, petit eclat blanc en haut du `high_board` |
| arbres (platane, palmier, arbuste, sapin) | couture verticale du motif de feuilles (u = 0 / 1) | UV tour x hauteur | non touche (decor a remplacer par le 360 pour ceux du fond) | RESTANT (a regarder a l'ecran) |
| decor lointain : maisons, tours, skyline, grande roue, collines, gradins lointains | debord d'atlas (11,8 % des faces), motifs de collines coupes | cases pleines + joints | NON TRAITE (sera remplace par l'image 360, consigne d'Adem) | RESTANT |
| geants gonfles, canard geant | stries sombres fines (ombres du grillage et des fanions) | ombres projetees des projecteurs, pas un defaut de maillage | aucun : c'est de l'eclairage (A/B `ab/ab-ombres-sur-le-canard-geant.png`) | RESTANT (existera dans le moteur selon ses ombres) |
| objets clairs (lane_reel, planche de plongeoir, table de Nigel, chaise) | tres pales, peu lisibles | face du dessus = bande d'eclat par la normale | non touche (palette) | RESTANT |
| inventaire lui-meme | cases « margelle + plage » et « tuyaux » mal cadrees (la fenetre tombe a cote) | cadrage par la mediane des sommets | non corrige | RESTANT (outil, pas la scene) |

## Pertes voulues a faire valider par Adem
Les pois et etoiles des jouets gonflables et des fuseaux du parasol sont devenus des aplats : un motif par face ne peut pas etre tuile sur une feuille d'atlas. Alternatives : decalques poses a la main (deja fait pour la baleine et les bannieres) ou textures tuilables hors atlas.
