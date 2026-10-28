# Brief : image 360 du fond de la piscine, à générer avec ChatGPT

Rien de visuel n'est retenu : ce brief sert à obtenir des candidats, Adem choisit. Aucun appel automatique : tu fais les générations toi-même dans l'application ChatGPT, tu déposes les fichiers, le script de post-production fait le reste.

## À quoi sert l'image

Derrière la piscine, le jeu n'affichera plus de maisons ni d'arbres en 3D. Il collera **une seule image** sur un très grand cylindre (rayon 300 m) qui entoure l'arène, comme un décor de théâtre qui fait le tour. Pour qu'une image au format de ChatGPT (3:2) fasse le tour complet sans être étirée, le moteur la **répète 2 ou 3 fois** côte à côte (réglage `repetitions`). Trois conséquences :

1. **Le bord gauche et le bord droit doivent se raccorder** (le ciel de même teinte, les bâtiments coupés au bord gauche reprennent au bord droit). ChatGPT ne le garantit pas : le script ferme la couture, mais plus l'image boucle déjà, meilleur est le résultat.
2. **Tout ce qui est unique se verra 2 ou 3 fois** (une lune, une grande roue). Soit on l'accepte, soit on retire la lune de l'image et on la pose à part (le prompt 2 est fait pour ça).
3. **Le bas de l'image est caché** par le sol de l'arène : seule la moitié haute compte (ciel et bâtiments), plus une bande de rue ou d'herbe sous l'horizon.

## Format à demander

| point | valeur | pourquoi |
|---|---|---|
| orientation | paysage **3:2**, par exemple 1536 × 1024 | c'est le plus large que ChatGPT sort de façon fiable ; 2:1 ou 21:9 ne sont pas garantis |
| horizon | **au milieu** de la hauteur (50 %), ligne droite et horizontale | le script recadre ensuite à 62 % (on garde le ciel, on coupe le bas inutile) |
| répétitions | 3 (chaque copie couvre 120°) ; 2 si l'image est très chargée | à 3, la même ville revient trois fois autour de l'arène |
| bords | gauche = droite | l'image se répète sans coupure |
| taille minimale utile | 1536 px de large | en dessous, le fond est flou sur un écran 1600 × 900 |

## Contenu voulu

Une petite ville de province **de nuit, vue depuis l'extérieur d'une piscine municipale** : une rangée de maisons et d'immeubles bas à toits de tuiles, une horloge sur une tour de brique, deux ou trois panneaux d'affichage lumineux, une grande roue lointaine, une grue de chantier, des arbres ronds, des lampadaires, des projecteurs de chantier qui éclairent la scène. Ciel **bleu nuit profond**, quelques étoiles, **une grosse lune jaune** (sauf prompt 2). Au bas : une rue sombre et de l'herbe, sans rien d'important.

**Style** : dessin animé façon Brawl Stars / Fall Guys, aplats de couleur avec **2 ou 3 tons par forme**, **contour d'encre épais** bleu nuit presque noir, formes rondes. **Palette** : aqua et turquoise, sable, briques chaudes (terracotta, orange brique), jaune moutarde, bleu nuit. **Ni rose ni violet.**

**Interdits** : aucun texte, chiffre ni logo (même sur les enseignes et les fenêtres) ; aucun personnage ; pas de lignes de fuite fortes (une rue qui file vers le centre ne marche pas quand l'image est répétée) ; pas d'effet photo (flou, profondeur de champ, grain, reflets réalistes, lueur de caméra) ; pas de bruit ; pas de vignettage (coins sombres) ; pas de dégradé réaliste, que des aplats.

## Joindre le panorama provisoire comme guide de composition

Fichier : `reports/arenes-v1/fond360/pano/P_reference-3x2.png` (1536 × 1024, 120° de la ville, horizon au milieu, lune, grande roue et panneaux placés comme on les veut). C'est un rendu 3D de notre scène, donc la **composition** est la bonne mais le **style** ne l'est pas.

Dans ChatGPT : clique sur le **+** à gauche de la zone de message, choisis « Ajouter des photos et des fichiers », sélectionne ce fichier, puis colle le prompt. Si tu préfères repartir de zéro sans image jointe, supprime simplement la première phrase de chaque prompt (celle qui parle de l'image jointe).

## Les 3 prompts (à copier-coller tels quels, en anglais : ChatGPT dessine mieux avec)

**Prompt 1 : la ville équilibrée, avec grosse lune (le plus proche de la référence)**

```
Use the attached image only as a rough guide for where things sit (buildings, the big moon, the ferris wheel, the billboards); do not copy its 3D render look. Draw a new wide landscape image in 3:2 format, 1536 by 1024 pixels. It is a flat 2D cartoon in the style of Brawl Stars and Fall Guys: solid color shapes with two or three tones each, thick dark navy ink outlines, rounded shapes, no gradients, no texture, no noise. The scene is a small provincial town at night seen from outside a municipal swimming pool: a row of low houses and apartment buildings with clay tile roofs and lit windows, a brick clock tower, two glowing billboards that show only blank stars and stripes, a distant ferris wheel, a construction crane, round green trees, street lamps, and a very large round yellow moon in a deep midnight blue sky with a few small stars. The horizon is a perfectly straight horizontal line exactly in the middle of the image. Below the horizon there is only a plain dark street and some green grass with nothing important on it. Use these colors: deep navy blue, aqua and turquoise, sand, warm brick red and orange, mustard yellow, green for the trees. Absolutely no pink and no purple. The left edge and the right edge of the image must show the same content so that the image can repeat side by side without a visible seam: same sky color, and a building cut at the right edge must continue at the left edge. No text, no letters, no numbers, no logos anywhere, not even on signs. No people, no cars in the foreground, no strong perspective lines, no blur, no vignette, no photographic effects.
```

*En clair : même ville que la référence, avec la lune.*

**Prompt 2 : sans lune, plus de projecteurs (la lune sera posée à part, une seule fois)**

```
Use the attached image only as a rough guide for the placement of buildings; do not copy its 3D render look and do not draw the moon. Draw a new wide landscape image in 3:2 format, 1536 by 1024 pixels, as a flat 2D cartoon in the style of Brawl Stars and Fall Guys: solid color shapes with two or three tones each, thick dark navy ink outlines, rounded shapes, no gradients, no texture, no noise. A small provincial town at night seen from outside a municipal swimming pool: low houses and apartment buildings with clay tile roofs and warm lit windows, a distant ferris wheel, round green trees, street lamps, and four tall construction floodlight towers whose wide pale yellow light beams rise into a deep midnight blue sky with a few small stars. No moon at all. The horizon is a perfectly straight horizontal line exactly in the middle of the image. Below the horizon there is only a plain dark street and green grass with nothing important on it. Colors: deep navy blue, aqua and turquoise, sand, warm brick red and orange, mustard yellow, green. Absolutely no pink and no purple. The left edge and the right edge must show the same content so the image repeats side by side without a seam. No text, letters, numbers or logos anywhere, no people, no strong perspective lines, no blur, no vignette, no photographic effects.
```

*En clair : pas de lune, des faisceaux de projecteurs ; à choisir si la lune répétée 3 fois gêne.*

**Prompt 3 : skyline basse et grand ciel (plus d'air, moins de détails, plus lisible derrière un combat)**

```
Draw a wide landscape image in 3:2 format, 1536 by 1024 pixels, as a flat 2D cartoon in the style of Brawl Stars and Fall Guys: solid color shapes with two or three tones each, thick dark navy ink outlines, rounded shapes, no gradients, no texture, no noise. The sky takes the top 65 percent of the image: deep midnight blue with a few small stars and three soft flat light-blue clouds with rounded bumps. A low skyline of small provincial town houses, a tiny ferris wheel and round trees sits on a straight horizontal horizon exactly in the middle of the image, drawn simply with few windows, in clay roof red, sand, aqua and mustard yellow. One big round yellow moon with thick outline sits in the sky. Below the horizon: dark street and green grass, nothing else. Absolutely no pink and no purple. The left edge and the right edge must show the same content so the image repeats side by side without a seam. No text, letters, numbers or logos anywhere, no people, no strong perspective lines, no blur, no vignette, no photographic effects.
```

*En clair : une ville plus petite, beaucoup de ciel ; l'arène ressort davantage.*

## Corriger un défaut sans tout regénérer

Écris dans la **même conversation**, juste après l'image fautive :

```
Keep the image exactly as it is: same composition, same colors, same flat cartoon style, same horizon position, same thick outlines. Change only this: [décris UN seul défaut, par exemple "remove all text from the signs and windows" ou "make the sky pure deep navy blue with no pink or purple" ou "make the horizon a perfectly straight horizontal line in the middle" ou "make the far left edge and the far right edge show the same sky color and the same building cut in half"]. Do not change anything else.
```

Une retouche = un défaut. Au bout de deux retouches l'image dérive souvent ; dans ce cas repars de la meilleure version et rejoins la référence (voir plus haut).

## Liste d'attention : à vérifier à l'œil avant de m'envoyer l'image

Les images de ChatGPT ont souvent ces défauts. Passe la liste, dis-moi ce qui reste, je corrige le reste avec le script.

1. **Texte parasite** : lettres, chiffres, faux mots sur les enseignes, les murs, les fenêtres, une horloge avec des chiffres. (À retoucher avec la consigne ci-dessus ; le script ne sait pas l'enlever.)
2. **Raccord** : regarde le bord gauche puis le bord droit. Même couleur de ciel ? Un bâtiment coupé à droite reprend-il à gauche ? Astuce : place deux copies de l'image côte à côte dans n'importe quelle visionneuse et regarde la jonction. Le script ferme les petits écarts, pas deux villes différentes.
3. **Horizon** : la ligne où les bâtiments posent leur pied est-elle droite, horizontale, à mi-hauteur ? Les images courbes, inclinées ou à deux niveaux d'horizon sont à refaire (le script peut décaler l'horizon, pas le redresser).
4. **Ciel rose ou violet** : le ciel « coucher de soleil » de ChatGPT revient souvent. Le script ramène le rose vers le chaud et le violet vers le bleu, mais un ciel entièrement rose ne devient pas un beau bleu nuit : à refaire.
5. **Vignettage et coins sombres** : visibles trois fois une fois répétés. À refaire.
6. **Style qui dérive** : dégradés photo, lumière réaliste, textures, contours fins, effet « illustration d'enfant à l'aquarelle ». On veut des aplats et un contour épais.
7. **Éléments uniques coupés** : la lune doit être ronde et entière ; la grande roue, entière.
8. **Format** : la sortie est bien en paysage 3:2 (pas carrée, pas portrait). Largeur d'au moins 1536 px.
9. **Perspective forte** : une rue qui file vers un point de fuite au centre casse la répétition.
10. **Le bas de l'image** : doit rester un sol simple ; un bâtiment ou un objet important dessous l'horizon sera caché par l'arène.
11. **Personnages, voitures en gros plan, objets flottants** : à retirer.

## Où déposer les fichiers, et ce qui se passe ensuite

Dépose les images (png, webp ou jpg, n'importe quel rapport d'aspect raisonnable) dans `captures/fond360-brut/` à la racine du dépôt (dossier hors git), en nommant par exemple `prompt1-a.png`, `prompt1-b.png`, `prompt2-a.png`. Puis :

```
python tools/maps-blender/fond360_post.py --horizon-in 0.5 --horizon 0.62 --repetitions 3
```

Le script écrit dans `captures/fond360-final/` : l'image prête (`.webp`), un contrôle visuel de la couture avant/après (`*_raccord.png`), les mesures (`*.json`, `RAPPORT-post.md`) et la ligne `panorama: { ... }` à copier dans `src/art/tokens.js`. Si l'horizon de ton image n'est pas à mi-hauteur, donne sa position (`--horizon-in 0.45` pour « 45 % depuis le haut »).
