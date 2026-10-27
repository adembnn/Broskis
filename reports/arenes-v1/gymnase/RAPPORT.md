# Gymnase de Millbrook, passe « palette B2 / style D3 » (#13, branche proto/ar-gymnase)

Rien n'est integre au moteur : rendus Blender fixes, a valider par Adem. Tout est produit par script (`tools/maps-blender/gym3*.py`), aucune image telechargee.

## Ce qui est fait
- Textures refaites en cartoon B2 : 16 familles de surfaces (7 terrain + 9 props) + 32 decalques, tout en aplats a bord franc, 2 a 3 tons, encre #1B1735, sans grain ni saleté. Le lettrage est une police de traits (>= 5 px) : le texte des affiches reste lisible (voir `planche-toutes-textures.png`).
- Scene refaite dans la meme lumiere claire que la piscine D3 (plus de clair-obscur), heros vermillon #AF430B, vrais personnages KayKit (bots bleus, sans arme).
- Le contour d'encre est cuit dans le maillage et range dans le materiau `props` (bande d'encre de la case `rubber`) : un seul materiau par objet, donc la moitie d'appels de dessin des familles mobiles.
- Plan R-I respecte : ring 16 m a +1,13 m, 4 poteaux r 0,18, gradins nord 5 rangs (move_), scene et rideau, table des juges z 9,4, 18 chaises, paniers releves, nommage static_/phys_/break_/move_ avec mass et collider.

## Mesures (sorties collees dans `mesures.txt` et `audit-textures.txt`)
- Audit `tex_cartoon_audit.audit_cell`, seuils inchanges : **48 PASS / 0 FAIL** sur les 48 cases (7 terrain, 9 props, 32 decalques).
- Triangles 79 630 (budget 80 000). Objets 62. Materiaux 7 (3 images + 4 emissifs de lampes), audit des materiaux sans image : vide.
- Appels de dessin, modele jeu : 33 avec les 22 panneaux de mur fusionnes, **55 si les 22 panneaux restent separes** (budget 60 tenu dans les deux cas).
- Memoire GPU des textures : 4,0 Mo estimes en KTX2 (3 feuilles de 1024), 16 Mo non compressees.
- Contraste heros / parquet (WCAG, 4 vues combat, normal / protan / deutan / tritan) : 4,19:1 au minimum (combat1 deutan), jusqu'a 9,4:1. Voir `planche-daltonisme.png`.
- Couleurs des rendus 1600x900 : saturation moyenne 38, 40, 42, 48 % (cible 40-55) ; S > 60 % : 24, 16, 18, 27 % (cible 15-30) ; familles de teinte 4, 3, 4, 4.
- Densite : pixels tres detailles autour du heros 0,8 a 3,1 % (cible <= 6) ; sol de combat libre 94,5 % (cible >= 85).
- Fans en carton : saturation des maillots 23 a 33 % contre 94 % pour le heros (plus de 65 % de moins).
- Camera de jeu dans la salle et rayons camera vers heros et adversaire degages dans les 4 vues.

## Ce qui n'est pas atteint ou pas mesure
- combat1 : saturation moyenne 38 % (cible 40) ; combat2 : 3 familles de teinte seulement (cible 4).
- Dans les vues ombragees (combat2 a 4) le pull du heros rend (114, 44, 7) et non (175, 67, 11) : la teinte est la bonne, la valeur est plus sombre a l'ombre.
- Non mesure : aucun element de moins de 3 px a 832 ; aucun test sur telephone ; export glb et fondu des panneaux non verifies ; collisions non verifiees (rien n'est exporte).
- Les personnages gardent la texture de visage d'origine KayKit (seul le corps est reteinte en 3 tons) : leur palette n'est pas dans l'audit.
- Le fond est moins fourni que celui de la piscine D3 (pas de ville ni d'arbres) : le gymnase est une salle fermee.
