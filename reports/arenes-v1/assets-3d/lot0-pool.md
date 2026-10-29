# Lot 0 : portage des correctifs ar-artefacts (piscine, fiche #13)
Branche `assets/pool-lot-0` (base `audit/piscine-assets`). Tous les chiffres viennent de commandes lancées dans ce worktree le 2026-10-29/30.

## Fait
Portés depuis `proto/ar-artefacts`. Les fichiers de la base et ceux de ar-artefacts partent du même commit `e5bdc49` (vérifié par `git diff proto/ar-densite audit/piscine-assets` : vide sur ces fichiers), donc le diff est exactement le travail artefacts.
- `pool_lib.py` : UV déterministes (plus de `RNG.random()` pour décaler une face dans une case à 3 bandes), motifs `:flat`, ordre de faces stable, `remove_doubles` avant la coque d'encre, décalques à 12 mm, retrait d'atlas par constante `TILE_MARGIN`. `pool.py`, `pool_props.py`, `pool_density.py`, `pool_density_props.py`, `pool_density_v2.py` : retrait d'atlas (grillage, arbres, ligne d'eau), `crc32` à la place de `hash()`, bannières à 2 étoiles posées, parasols à fuseaux soudés (`poly_v`), `ink_shell`.
- Nouveaux : `artefacts_controle.py`, `artefacts_inventaire.py`, `artefacts_scene.py` (build D3 en mémoire). Retiré du port : tout ce qui dépend de `pool_bots.py` (bots option B, absents du moteur) : la fonction `persos` et l'import des bots, remplacés par une liste vide. `artefacts_ab*.py`, `artefacts_planche.py`, `artefacts_comparaisons.py` non portés (outils de comparaison, pas des contrôles).

## Preuves (sorties réelles)
1. Contrôle, après : `blender -b --factory-startup --python tools/maps-blender/artefacts_controle.py -- ctl D3 pal=B2` : exit 0.
   `CONTROLE {"spill": 0, "graze_pct": 0.58, "torn": 0, "zfight": 0, "uv_jumps": 0, "faces": 20409} PASSE`
   Le même contrôle sur la base AVANT (copie de `audit/piscine-assets` + les 3 scripts) : `{"graze_pct": 11.41, "torn": 7, "zfight": 1, "uv_jumps": 4982} ECHEC` (exit 1). Sortie « après » : `lot0/controle-artefacts.json`.
2. Export : `pool_export.py -- export` : `EXPORT OK ... 197 objets; 70478 triangles` (avant : 70 562). Inventaire `audit-piscine-inventaire.mjs` : 133 maillages, 70 478 tris instances comptées.
   Sommets doublés des 30 coques d'encre du glb (moyenne) : **63,2 % avant, 44,2 % après** ; coques à 40 % ou plus : 30 avant, 21 après. Exemples (avant puis après) : parasols 42,6 puis 18,8 ; 112 cover_rings 75,0 puis 33,3 ; 116 cover_planter 75,0 puis 16,0 ; 118 high_palm 75,8 puis 17,7 ; 068 beach_ball 76,4 puis 53,2 ; 013 tarp_pile 66,7 puis 53,0 ; 011 nigel 67,1 puis 53,4.
   **Limite de ce chiffre** : le glb sépare les sommets d'une même position quand l'UV ou la normale change (une boîte : 8 positions, 24 sommets, 66,7 %). Ce résidu n'est pas une coque déchirée : la mesure qui compte pour les pointes est `torn` du contrôle (7 objets avant, 0 après), prise sur le maillage soudé avant export. « Chute fortement » est donc vrai pour la moyenne (-19 points) et les parasols et couverts ronds, pas pour les boîtes.
3. Audit textures : `python tools/maps-blender/tex_cartoon_audit.py tout` **ne tourne pas** sur cette lignée (`tex-cartoon-test/B1/layout.json` absent, aussi sur la base de l'audit) : hors de mon lot. Mode `apres` sur les feuilles versionnées telles quelles : 92 PASS / 39 FAIL / 6 VIDE. Après `tex_cartoon_normalize.py` (étape documentée du pipeline, lancée dans une copie avec `public/fonts`) : **131 PASS / 0 FAIL / 6 VIDE**. Seuils non touchés ; aucune texture modifiée par ce lot (`git diff` vide sur `pool-tex/` et `tex-densite/`). Les feuilles versionnées dans le dépôt ne sont donc pas normalisées : à régénérer par le lot 1 ou le lot 6.
4. Budget : 70 478 tris, sous 80 000 et sous le point de départ 70 562 ; 133 maillages uniques avant et après (le budget de 60 appels de dessin reste celui de l'intégration, non retouché).
5. Fiches avant/après des 8 objets (013, 035, 011, 068, 069, 110, 123, 128), 2 vues chacun, ouvertes à 100 % : planche `reports/arenes-v1/assets-3d/lot0-pool-avant-apres.jpg` (colonnes AVANT a, APRES a, AVANT b, APRES b). Rendus par `audit_piscine_inventaire.py -- --only ...` sur le glb de la base et sur le glb régénéré (rendus non commités).

## Corrigé, vu à l'image
- Motifs coupés (T1) : tarp_pile (013) rayures régulières, dessus plat au lieu d'un éventail ; parasol (035) fuseaux jaune/crème uniques ; Nigel (011) plus de rectangles de tons sur le visage ; beach_ball (068) 6 panneaux unis lisibles, plus de pois coupés ni de couture ; buoy_post (110) bandes bleu/blanc/gris sans patchwork ; toy_duck (123) jaune uni, nageoire dorée entière ; noodles (128) pot aux rayures plus propres, frites unies (sauf une).
- Pointes d'encre (T2) : parasol, tarp_pile, ball : contour continu ; la pointe déchirée de l'apex du parasol est réduite à un petit bec d'encre.
- Bannière (069, L9) : 2 étoiles posées, plus de couture ni de bande gris-bleu.

## Artefacts qui restent (relus à 100 %, donc pas « propre »)
- 013 tarp_pile : tige noire et blanche en diagonale sur la face avant (géométrie de la pièce, pas un défaut d'UV) et deux becs d'encre à la jonction des deux caisses ; bords de rayures en escalier sur la caisse bleue ; les deux caisses se traversent.
- 035 parasol : motifs étoiles et pois supprimés (faces petites donc fond uni par la règle `:flat`) ; reflet blanc dur sur les fuseaux crème ; petite tache d'ombre à l'apex.
- 011 nigel : cheveux en pointes irrégulières, tête facettée, bras en bloc.
- 068 beach_ball : polyèdre à facettes visibles, teintes pâles et rosées, embout gris ; 53 % de doublons dans le glb.
- 069 banner : rectangle de fond un peu plus clair autour de chaque étoile (bord du décalque visible), dégradé bleu, poteau devant la face, bas à rayures jaunes irrégulières.
- 110 buoy_post : bandes de largeurs inégales, gris-beige terne, torus à 12 facettes.
- 123 toy_duck : pas de contour d'encre, oeil minuscule.
- 128 noodles : une frite garde un morceau de motif de feuille (blanc et noir), rayures du pot de largeurs inégales avec liserés sombres, segment pâle en bas des frites.
Ces défauts relèvent des lots 2 et 3 (accessoires, couverts, margelle) et du lot 1 (textures), pas du tronc commun.

## Non fait, à reprendre
- `pool_export.py` (interdit pour ce lot) : ar-artefacts y branchait le contrôle en fin d'export ; à rebrancher par le lot 4 ou 6.
- Coque d'encre qui n'hérite pas de l'UV (pour passer sous 20 % de doublons partout) : demande de construire la coque dans `Acc.build` à la place du modificateur Solidify, ce qui touche aussi `strip_thin_outlines` de `pool_density.py` ; non fait pour ne pas casser l'économie d'appels de dessin sans mesure.
- `pool.glb` et `pool.manifest.json` régénérés localement puis **restaurés** (non commités) : un seul export au lot 6, pour éviter les conflits binaires entre lots parallèles.
- Les bots option B (`pool_bots.py`) ne sont pas portés.

## Choix pris
- Port par `git apply` du diff de 6 fichiers plutôt que réécriture : même base prouvée, risque de régression silencieuse nul.
- Retrait d'atlas : 3,6 px conservés pour les carreaux (`TILE_MARGIN`), car ar-artefacts a constaté lui-même que 8 px effacent les joints entre carreaux ; 8 px pour grillage, arbres et ligne d'eau, comme demandé.
- Audit textures : seuils jamais assouplis ; j'écris que `tout` ne tourne pas ici plutôt que de contourner le script.
