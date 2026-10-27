# Gymnase de Millbrook, passe de finition (#13, branche proto/ar-gymnase)

Rendus Blender fixes, rien d'integre au moteur. Sorties completes : `mesures.txt` et `audit-textures.txt`.

## Fait (dans l'ordre demande)
1. Les maisons en blocs devant le rideau sont supprimees. Fans en carton (decalques a alpha, silhouettes arrondies, 6 poses : bras leves, pancartes, megaphone, doigt de mousse, bras croises, fanion), pastel (saturation des maillots 23 a 33 % contre 94 % pour le heros), poses sur la scene et dans les gradins (30 cartons au lieu de 22).
2. Decor : 2 drapeaux de plus, 9 bannieres a l'ouest et 8 a l'est, tableau d'affichage agrandi, vitrine a trophees, bancs de touche, 4 projecteurs de mur, 2 guirlandes de fanions d'un mur a l'autre, ballons aux poteaux du ring et aux coins de scene, parquet de scene en planches. Pixels tres detailles autour du heros : 1,3 a 3,1 % (cible <= 6).
3. Rideau de fond : 4 grands plis a 3 tons de bleu (plus de motif en pixels).
4. Textures dessinees en suréchantillonne 4x puis reduites (melange de couleurs plates, poids affutes) : bords lisses. Les textes « TUESDAY NIGHT » et « BROSKY #1 » ont ete regardes sur la feuille.
5. Pull du heros : (164, 64, 13) a (180, 69, 11) dans les 4 vues (cible >= (160, 60, 10)), avec une lumiere cle qui suit le heros.
6. Saturation moyenne combat1 : 48 % (cible 40). Familles de teinte combat2 : 4.

## Mesures
- Audit tex_cartoon_audit.audit_cell, seuils inchanges : **54 PASS / 0 FAIL** (7 cases terrain, 4 rectangles opaques, 10 props, 34 decalques ; les rideaux, la fenetre et la bande de securite vivent maintenant sur la feuille terrain).
- Triangles 77 130 (budget 80 000). Familles de surfaces 16. Materiaux sans image : aucun (4 emissifs de lampes).
- Appels de dessin, modele jeu : 33 avec les 22 panneaux de mur fusionnes, 55 sinon (budget 60).
- Sol de combat libre 94,5 %.
- Contraste heros / parquet (normal, protan, deutan, tritan) : minimum 3,74:1 (combat2, deutan) ; combat1 de 4,99 a 6,84:1.
- Saturation moyenne 48, 43, 44, 51 % ; S > 60 % : 25, 16, 18, 32 %.

## Non atteint ou non mesure
- Le contraste deutan de combat2 (3,74:1) et de combat4 (3,95:1) est proche du seuil de 3:1 : marge faible, le parquet jaune clair et le pull orange sont voisins en teinte.
- Les 14 vrais fans (modeles 3D) restent des blocs a grosse tete : seuls les cartons ont ete redessines.
- Pas de ville, d'arbres ni de ciel : le decor est moins riche en profondeur que la piscine D3.
- Non mesure : elements de moins de 3 px a 832, test telephone, export glb, fondu des panneaux, collisions.
- Les personnages gardent leur texture de visage d'origine, hors audit.
