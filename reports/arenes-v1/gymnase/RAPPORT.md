# Gymnase de Millbrook, retouches et passe « artefacts » (#13, branche proto/ar-gymnase)

Rendus Blender fixes, rien d'intégré au moteur. Sorties complètes : `mesures.txt`, `audit-textures.txt`, `liste-defauts.md`.

## Les 3 retouches demandées
1. Les 14 vrais fans 3D (blocs à grosse tête) sont supprimés : ils sont remplacés par des cartons plus grands, mêmes 6 poses, pastel, contour d'encre. Plus aucun bloc à grosse tête. (L'objet `fans_real` n'existe plus : 61 objets au lieu de 62.)
2. Parquet : une seule variante de texture, sans rotation ni miroir, 4 planches de 25 cm de largeur constante, 2 tons de crème clair, joints nets ; lignes de terrain inchangées.
3. Ballons : sphères de 14 x 9 segments, ombrage lissé, dépliage uni (plus de mosaïque).

## Causes globales du « pas lisse » : A/B sur un même gros plan (combat2, 1600x900)
Images : `ab-causes-globales.png` (héros et bot) et `ab-texte-causes.png` (texte du tablier et bot), fichiers dans `ab/`.
- Cause 1, échantillons / filtre : 4 samples donne des escaliers sur les contours (visibles) ; 48 et 256 samples sont identiques à l'oeil. Filtre de reconstruction 0,5 px : escaliers très nets sur les contours ; 1,5 px (réglage actuel) est lisse. Conclusion : le réglage actuel (48 samples, filtre 1,5) n'est pas la cause. Mais le moteur du jeu ne fera pas ce filtre : il faudra de l'anticrénelage (MSAA ou FXAA).
- Cause 2, filtrage des textures : Linear contre Closest, aucune différence visible à ce grossissement (cases plates, bords déjà lissés par le suréchantillonnage).
- Cause 4, affûtage de réduction (PW 3 contre PW 1 filtre boîte neutre) : aucune différence visible, ni halo ni frange ; PW 1 fait échouer 18 cases à l'audit (traits fins), donc PW 3 est conservé.
- Cause 6, alpha : fondu tramé (ancien) contre alpha-clip : bords de cartons en pointillé sur le rendu de jeu à 100 % avant le clip (constaté sur combat3), nets avec le clip (A/B rendu avec la variable GYM_NOCLIP, fichier ab/C1_alpha_dithered.png ; l'image du tablier ne montre pas de différence car il est opaque). Corrigé.
- Cause 3, débordement entre cases de l'atlas : décalques espacés de 10 px (au lieu de 3) ; rectangles opaques de la feuille terrain à 10 px et plus des cases ; les cases de terrain, mitoyennes, sont lues avec des UV rentrées de 2,5 px (facteur 0,98). Non prouvé par A/B : le rendu Blender ne produit pas de débordement visible ; le risque est celui des mipmaps du moteur.
- Causes 5 et 6 (contour d'encre, normales, UV) : voir `liste-defauts.md`. Défaut réel trouvé : coque d'encre des personnages (pointes aux coutures d'UV) et dépliage aléatoire par face des props (mosaïque). Ces deux défauts venaient de la scène, pas du rendu.
- Cause 7, personnages : teinte en 3 tons, texture de visage KayKit d'origine. Pas de défaut visible à 100 %.
Rien ne vient du seul réglage de rendu ; les causes réelles sont deux défauts de scène, corrigés, plus l'alpha tramé.

## Inventaire et rendus
- `inventaire-AVANT.png` / `inventaire-APRES.png` : 64 objets, même mise en page (`inventaire/AVANT` et `inventaire/APRES`, 768x768 chacun).
- Corrigés et vérifiés sur l'inventaire APRES et sur les rendus de jeu à 100 % (combat1 à combat4, 1600x900) : personnages, ballons, coussins, bancs, chaises, plafond, planches des gradins, cartons.

## Mesures (sorties dans `mesures.txt`)
- Audit tex_cartoon_audit, seuils inchangés : 54 PASS / 0 FAIL.
- Triangles 73 390 (budget 80 000). Objets 61. Familles de surfaces 14 (budget 16). Matériaux sans image : aucun (4 émissifs).
- Appels de dessin, modèle jeu : 33 avec les 22 panneaux fusionnés, 55 sinon (budget 60).
- Contraste héros/parquet (normal, protan, deutan, tritan) : minimum 4,34:1 (combat2, deutan) ; avant 3,74:1.
- Saturation moyenne 48, 34, 39, 44 % ; pull du héros (164..181, 64..69, 11..13) ; pixels très détaillés autour du héros 1,2 à 3,2 %.

## Ce qui reste
- Combat2 : saturation moyenne 34 % (cible 40) : la piste peinte plus claire (pour le contraste) a baissé la saturation de cette vue.
- Bas de la cape des personnages en dents de scie (géométrie d'origine) ; bords des cartons crénelés d'un pixel de près.
- Non mesuré : test dans le moteur (mipmaps, MSAA), éléments de moins de 3 px à 832, collisions, export glb.
- Les 8 cases de l'inventaire pour les murs montrent un plan sans épaisseur.
