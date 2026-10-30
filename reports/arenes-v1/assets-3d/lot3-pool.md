# Lot 3 · Couverts, jouets et accessoires proches (piscine, fiche #13)
Branche `assets/pool-lot-3` (base : audit `audit/piscine-assets`, fusionnée avec `assets/pool-lot-0` : pas de force-push, donc une fusion et non un rebase). Aucune question posée à Adem ; les choix sont notés ci-dessous.

## Ce qui est livré
**Un seul nouveau fichier de construction** : `tools/maps-blender/pool_accessoires.py`, branché par **une ligne** dans `pool.py` (juste avant `main()`). Il ne modifie rien dans `pool_lib`, `pool_props` ni `pool_density*` : `install()` remplace par attribut les constructeurs (`pool_density_props.ring_stack`, `pool_props.gully`…) et ne vaut que pendant la construction. Autres fichiers neufs : `pool_accessoires_sign.py` (face du chevalet, python système), `pool_accessoires_audit.py`, `pool_accessoires_flottants.py`, `tools/arenes/lot3-planche.py`, feuille `tools/maps-blender/tex-acc/acc.png` + `layout.json`.

**Méthode.** Chaque face reçoit un *patch* de texture dessiné à ses dimensions réelles (rayures, étoiles, pois, planches, feuillage entiers par construction), UV déterministes, aucun RNG, aucun `_uv_box`. Les patchs sont rangés dans une feuille `acc` de **2048 × 1024** (128 texels par mètre ; le chevalet à 256) : une passe à blanc recense les patchs, une étagère les range par hauteur décroissante, la hauteur de la feuille en découle (1 024). Un objet = une matière `M_acc` + la coque d'encre (solidify inversé). Boîtes à arêtes franches (ombrage plat), tores, cylindres, ellipsoïdes lisses. **Les noms `phys_/break_/move_`, `mass`, `collider` et les positions sont inchangés** (ce sont ceux de `pool_density.layers` et `pool_props.build_dressing`).

**Objets refaits (une quarantaine d'objets de la scène, instances comprises)** : les 8 couverts 112 à 119 ; canard 123, tortue 126, baleine 127, ballon géant 068 ; GULLY 130 ; seau 096 ; bouée 110, tas de bouées 120, râtelier 121, jardinière de plage 122 ; poubelles 104/105/125, bancs 109/124, nouilles 128 ; sono 087, table 097, chevalet 099 (le décalque 098 disparaît), glacière 100, chaises 101-103, enrouleur 108 ; cônes 092/093, bidons 094/095, passe-câble 111, panneau 106/107.

## Choix faits (à contester si besoin)
- **Feuille propre au lot** plutôt que des cases de `density.png` : le défaut vient de la découpe aléatoire d'une case à 3 bandes ; refaire les cases aurait touché `pool_density.py` (lot 0). Coût mémoire : **+8,4 Mo décodés** (2048×1024 RGBA), à compenser quand le lot 4 retire les 3 feuilles de maisons.
- **Pas de biseau** sur les boîtes (budget : un biseau double les triangles, encre comprise) ; arêtes franches, lisibles.
- **GULLY** : elle se tient sur un petit chariot à 4 roulettes soudé à ses pattes ; la cale et le tuyau flottant sont supprimés (aucune pièce ne flotte, elle reste poussable). Étiquette « GULLY » conservée (décalque d'origine).
- **Chevalet** : face avant à texte net (Lilita One, dessinée à 2× la densité), dos en planches, tablette et charnière qui relient le panneau aux pieds ; le décalque 098 est supprimé.
- **Panneau « sol mouillé »** : il était monté en V (les deux faces se touchaient en bas, la barre flottait) ; il est en A avec une charnière.
- **Palette** : corail, bleu franc, orange et jaune sable terne retirés des objets (trop près du vermillon du héros) ; teintes de base = teal, ciel, moutarde, jaune, crème, vert, bois, bleu nuit.
- **Aucune règle assouplie** : la feuille `acc` est auditée avec la fonction et les seuils de `tex_cartoon_audit.py` ; les motifs ont été agrandis ou réduits en nombre pour les tenir (rayures ≥ 80 px de pas, étoiles ≥ 26 px de rayon, etc.).

## Preuves (sorties réelles)
| Contrôle | Résultat |
|---|---|
| Export `pool_export.py -- export` | `EXPORT OK … 3513388 octets; 196 objets; 69588 triangles` (avant : 70 562 ; **−974 au total, dont −862 pour ce lot** et −112 pour le lot 0 ; limite 80 000, solde ≤ 0 tenu) |
| Audit cartoon de la feuille `acc` (`python tools/maps-blender/pool_accessoires_audit.py`) | `TOTAL acc : 102 cases, 102 PASS, 0 FAIL` (seuils C1 à C5 de `tex_cartoon_audit.py`, inchangés) |
| `tex_cartoon_audit.py tout` | **Non exécutable dans un worktree neuf** : il lit `tex-cartoon-test/B1` (absent du dépôt). Mode `apres` : 92 PASS / 39 FAIL, **tous sur les feuilles `terrain`, `props`, `city`, `decals`, `density`, `dd`, `hs*`, `persos`, que ce lot ne touche pas** (lots 1 et 2). Mes 102 cases ne figurent pas dans ce script (feuille neuve) : elles sont auditées par le script ci-dessus. |
| Pièces flottantes (`pool_accessoires_flottants.py`, composantes reliées par boîtes englobantes, marge 2 cm) | **avant 11 (7 objets : bancs ×3, chevalet, seau 096 à 5 morceaux, sono, panneau sol mouillé) → après 0** sur les 42 maillages contrôlés |
| Rebase / fusion avec lot 0 | fusion propre, export refait, mêmes résultats |
| Console du moteur pendant les captures | 0 erreur sur les 3 passes (832×384 : 33 objets ; GULLY ; 1600×900 : 15 objets) |
| Captures et planche | `lot3/moteur/832x384/` (35 images), `lot3/moteur/1600x900/` (17), `lot3-pool-avant-apres.jpg` (avant | après, 832×384, 35 objets), rendus isolés `lot3/isoles/` (70, avant la dernière retouche de palette) |

## Contraste héros / objet (héros vermillon #AF430B, rapport de luminance)
Crème 4,61 · acier 4,08 · jaune 3,77 · sable 3,48 · vert clair 3,50 · béton 3,42 · moutarde 3,03 : **≥ 3:1**. Teal 2,34 · ciel 2,46 · vert 2,29 · bois 2,36 · bleu nuit 2,28 · bois sombre 1,18 : **< 3:1**. Un contraste de 3:1 face au vermillon n'est atteignable que par des teintes claires (ou presque noires) ; la palette B2 validée (aqua, teal, vert) ne le permet pas. **Ce qui sépare le héros des objets, c'est le contour d'encre continu** (le héros a le sien via `toon.ts`). Corail (2,11), bleu franc (1,07) et orange (2,33), les trois plus proches du héros, ont été retirés. À trancher par Adem : exiger 3:1 partout reviendrait à repeindre teal, ciel et vert.

## Défauts restants (honnêtes)
- **GULLY dans le moteur** : le moteur fait varier son opacité dans le temps (0,2 à 1) ; une capture prise au mauvais moment la montre fantomatique. Les captures livrées attendent l'opacité 1. Ce n'est pas un défaut de l'objet (rendu isolé opaque) ; à signaler au lot 5.
- Étoiles crème sur la bouée bleu ciel : lisibles mais peu contrastées de loin.
- Le robot 132 (M10, jaune sable) n'est pas refait : « à surveiller » dans l'audit.
- L'échelle de bassin 014/015 (statique, blanc inox sans contour, M2) n'est pas refaite : hors du périmètre des accessoires poussables.
- **Artefacts vus à 100 % (1600×900, rendu final)** : petite queue d'encre au coin bas d'une boîte (jardinière 116 en bas à droite, caisse 117 en bas à gauche : sommet de coin de la coque sur boîte sans biseau) ; fine boucle d'encre au croisement des coques de la bouée du bas et de celle du milieu (112) ; fines pointes crème entre deux tapis tournés qui se chevauchent (114, forme d'origine). Aucune pointe d'encre dans la coque des tores, des ellipsoïdes ni du palmier ; aucun motif coupé sur les 8 couverts ; pas de blanc brûlant (les tons clairs sont plafonnés à 0,93).
- Sans téléphone de référence : aucune mesure de fluidité propre à ce lot.

## Reproduire
```
B="C:/Program Files/Blender Foundation/Blender 5.0/blender.exe"
cd tools/maps-blender && ACC_SAVE=1 "$B" -b --factory-startup --python pool_export.py -- export     # ACC_SAVE écrit tex-acc/acc.png
python -W ignore pool_accessoires_audit.py
"$B" -b --factory-startup --python pool_accessoires_flottants.py -- ../../public/assets/arenas/pool.glb phys_cover_rings,phys_easel,...
node tools/arenes/audit-piscine-moteur.mjs --only phys_cover_rings,... --sizes 832x384,1600x900 --out reports/arenes-v1/assets-3d/lot3/moteur
python tools/arenes/lot3-planche.py        # planche lot3-pool-avant-apres.jpg
```
Note d'environnement : le `node_modules` du dépôt principal était cassé pendant ce lot (paquet `@rolldown/binding-win32-x64-msvc` sans `package.json`, puis `@dimforge` absent) ; j'ai recréé le `package.json` manquant et pointé la jonction du worktree vers le `node_modules` de `pool-lot-2`. Rien d'autre n'a été touché hors du worktree.
