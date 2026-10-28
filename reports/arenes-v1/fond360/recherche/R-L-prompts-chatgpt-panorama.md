# R-L : obtenir un fond de piscine « en cylindre » avec ChatGPT (compte Free)

Rien de visuel n'est retenu. Date de la recherche : 2026-10-28. Rien n'a été généré, aucun appel payant. Décision débloquée : comment Adem produit lui-même l'image du fond 360 dans l'application ChatGPT, et combien d'images il doit prévoir.

## Résumé en 6 lignes
1. **Le brief actuel est périmé sur un point** : ChatGPT n'est plus limité à 3:2. Depuis Images 2.0 (21 avril 2026) il sort des formats jusqu'à **3:1** (OpenAI, X et centre d'aide : « any aspect ratio », sélecteur de format). Images 2.5 date du 8 septembre 2026, ouvert à tous les plans.
2. **Aucune source sérieuse ne garantit un raccord gauche = droite** avec ce modèle. Les formules « seamless / left edge continues on right edge » aident un peu, rien ne les mesure. Prévoir de fabriquer le raccord après coup.
3. **La retouche de ChatGPT repeint toute l'image** (même si on dit « change seulement X »). Pour « décaler de 50 % puis réparer le milieu », il faut **ne reprendre que la bande du milieu** de la réponse et recoller le reste de l'original par script. Sinon l'image dérive.
4. **Plan Free** : OpenAI ne publie aucun nombre d'images. Les chiffres vus vont de 2-3 par jour à 22 le même jour. Au-delà, un message donne l'heure de retour. Pas de filigrane visible documenté.
5. **Droits** : les conditions d'OpenAI te donnent la propriété de la sortie, usage commercial permis. Réserve : une image 100 % générée n'est probablement pas protégée par le droit d'auteur (États-Unis). Pas de blocage connu pour le Play Store.
6. **Budget** : compter **8 à 14 images** pour un fond réussi (estimation, pas mesure), 20 au plafond.

## 1. Formats et résolution (question 1)
| fait | source | statut |
|---|---|---|
| ChatGPT Images 2.0 : « aspect ratios as wide as 3:1 and as tall as 1:3 », jusqu'à 2K | OpenAI (X, 21/04/2026) ; The Verge | officiel |
| « You can generate images in any aspect ratio. Use the aspect ratio picker… or include your desired aspect ratio in your prompt » ; dans l'éditeur, bouton Aspect ratio qui régénère l'image dans un autre format | centre d'aide OpenAI « Images in ChatGPT » | officiel |
| API (modèles gpt-image-2.5) : côtés multiples de 16, rapport max 3:1, côté max 3840, 655 360 à 8 294 400 px au total, au-delà de 2560×1440 « experimental » | developers.openai.com, guide d'images | officiel, **API seulement** |
| Sortie ChatGPT « environ 2048 px », 3:1 à 1:3 | felloai (secondaire) | non confirmé par OpenAI |
| Forum OpenAI : « ne dépasse pas 3:1, mieux : reste sous 2:1 » (le plus proche de l'entraînement) | utilisateur du forum dev, août 2026 | avis, pas un fait |
| L'ancien 1536×1024 (3:2) valait pour GPT-4o image (2025) | forum OpenAI avril 2025 | périmé |

Conséquences :
- **Demander le format dans le prompt ET dans le sélecteur** (le prompt seul est suivi, mais le sélecteur évite l'oubli). Si le sélecteur n'offre pas 3:1 (non vérifié), écrire « aspect ratio 3:1, ultra-wide banner, about 3072 by 1024 pixels ».
- **Résolution maximale** : enregistrer avec **Save** (téléchargement) depuis l'image ouverte, pas Copy ni capture d'écran. L'appli n'a pas de réglage de qualité (non trouvé). Regarder ensuite la taille du fichier (clic droit > Propriétés > Détails).
- **Ce qui compte pour le cylindre est la largeur en pixels**, pas la hauteur. Densité = largeur × répétitions ÷ 360. À 2048 px de large : 2 répétitions = 11 px par degré, 3 répétitions = 17 px/°. Le jeu demande environ 21 px/° à 1600×900 (RAPPORT.md, défaut b). Donc **3 répétitions**, et le script agrandit ensuite un peu (acceptable pour des aplats à contour épais, pas pour une photo). Si le 3:1 sort à moins de 2300 px de large, le 3:2 ou le 2:1 donnera plus de largeur utile : mesurer sur la première image avant de choisir.
- Agrandir : un agrandisseur générique casse le raccord (note Scenario sur les skyboxes). Fermer le raccord **après** l'agrandissement, ou agrandir avec bords enroulés.

## 2. Panorama « sans couture » avec ce modèle (question 2)
Ce qui est établi :
- Aucune page officielle d'OpenAI ne parle de tuiles ou de panoramas bouclés. Le guide de prompts dit seulement de nommer le format et la composition.
- Un article de développeur (dev.to, avril 2026, panoramas à 360° en photo) mesure « environ 30 % des générations avec couture visible » et recommande « even lighting » et de décrire tout le tour. Un commentaire critique : le modèle ne comprend pas la projection, il imite. Ce test est photoréaliste et en 360° complet ; le nôtre est une bande cartoon à aplats, plus facile à raccorder (ciel uni).
- Les guides de motifs disent que les formules « left/right edges match », « no vignette », « flat even lighting » améliorent la continuité (affirmations de blogs, aucune mesure). Les outils sérieux (Scenario, Ideogram « Tile », ComfyUI) **ne comptent pas sur le prompt** : ils enroulent les bords pendant la génération ou réparent après.
- Piège probable (déduit, non mesuré) : le modèle peut obéir au mot « seamless » sur le ciel et laisser un immeuble coupé net. Se fier à la **comparaison des 40 px de chaque bord**, pas à l'impression d'ensemble.

Formules à employer (à mettre dans le bloc composition, voir §9) :
- « The image is a wrap-around backdrop. The far-left 8% and far-right 8% show the same calm content: flat navy sky and a low row of round trees on a dark ground, same horizon height, same colors. No building crosses either edge. »
- Mieux que « buildings continue across the edge » (ChatGPT dessine rarement deux moitiés qui se rejoignent) : **mettre la coupure dans un passage calme** (ciel uni + haie d'arbres bas). Un ciel à 2 aplats se raccorde par script sans trace.

## 3. Retouche et verrouillage de style (question 3)
Faits OpenAI (guide « Image prompting » et cookbook gpt-image) :
- Retouche : « change only X » + « keep everything else the same », et **répéter la liste de ce qui ne change pas à chaque passe**.
- « References such as "same style as before" can carry context, but restate critical constraints if the result drifts. »
- Références : numéroter chaque image jointe et lui donner un **rôle** (« Image 1 : référence de style, palette, épaisseur du contour, ombrage »).
- « If a region must remain pixel-identical, composite the approved edit into the original image instead of relying on prompting alone. »
Faits de terrain :
- Centre d'aide : dans l'éditeur, « highlights are not always precise, and edits may extend beyond the area you selected ».
- Artificial Analysis (9 oct. 2026) : après 30 retouches de suite, GPT Image 2.5 Sunburst a refait presque toute l'image à chaque fois (environ un cinquième inchangé à la fin). Les petites retouches isolées restent bien plus fidèles. Forum OpenAI (août 2026) : « keep everything identical » fonctionne parfois, pas de façon fiable.
Méthode retenue :
1. **Bloc de style figé** : le même paragraphe, mot pour mot, en tête de chaque prompt (palette, contour, aplats). Ne jamais le paraphraser.
2. **Un seul bloc « scène » change** par demande (variété = skyline différente, pas style différent).
3. **Le meilleur résultat devient la référence de style** pour les suivantes (jointe, rôle explicite). Joindre une image consomme le quota d'envois, séparé du quota d'images (centre d'aide Free) : ne le faire que pour les retouches utiles.
4. **Pas plus de 2 retouches de suite**, puis on repart du meilleur jet avec un prompt neuf (déjà dans le brief ; confirmé par les mesures ci-dessus).
5. Nommer « Brawl Stars / Fall Guys » dans le prompt est inutile et peu contrôlable : **décrire les traits** (contour bleu nuit épais, 2-3 tons par forme, formes rondes). Risque de refus ou de pastiche non vérifié.

## 4. Texte, personnages, perspective, effets photo (question 4)
- Les enseignes, panneaux, horloges, devantures sont des **aimants à faux texte**. Remède principal : **ne pas demander ces objets** ou les décrire sans écriture (« glowing blank panel with a simple star icon », « clock face with two hands and four dots, no numerals »). Le guide OpenAI conseille d'énoncer « no extra text, no logos, no watermarks » et de vérifier la sortie.
- Dire en positif ce qui est voulu vaut mieux que de lister les interdits : palette autorisée avec codes couleur (OpenAI cite les codes hexa comme supportés), et **éviter les mots « sunset », « dusk », « twilight », « neon »**, qui attirent du rose et du violet.
- Lignes de fuite : demander une **vue frontale à plat, en plans découpés comme un décor de théâtre** (« flat side-on elevation, layered paper-cut backdrop, everything facing the viewer »), et exclure « road leading into the distance ».
- Effets photo : « flat vector-style illustration, no photo look, no depth of field, no film grain, no bloom, no lens flare, no vignette, no gradients ». Ciel : « two flat bands of navy ».
- Personnages : « no people, no animals, no cars » ; vérifier le bas de l'image.

## 5. Fabriquer le raccord après coup (question 5)
Trois méthodes, de la plus sûre à la moins sûre :
1. **Script seul** (existe déjà : `tools/maps-blender/fond360_post.py`) : coupe minimale, ou miroir (l'image suivie de son reflet, la largeur double). Fiable, gratuit, aucune image dépensée. Limite : le miroir crée une symétrie visible. Avec une coupure dans un passage calme (§2), la coupe suffit.
2. **Décalage de 50 % + réparation du milieu par ChatGPT** (la méthode classique du texturage). Fiabilité : moyenne ; une seule source détaillée (compétence « game-generation » de Higgsfield, essais décrits comme « live failed runs ») :
   - le modèle **repeint toute l'image** malgré « keep the borders unchanged » ;
   - « repair the seam » donne du flou et des éléments fantômes ; il faut dire « replace every damaged element with a brand-new complete one, fully opaque, same crisp style » ;
   - la solution est un **recollage par masque** : ne garder de la réponse que la bande du milieu, le reste de l'original (environ 70 % intact) ;
   - contrôler à 100 %, jamais sur une miniature.
   Cet outil de recollage n'existe pas dans le dépôt (**à écrire**, petit script : décaler, recoller la bande centrale avec fondu, décaler en retour). Entre les deux versions, vérifier aussi que ChatGPT a rendu la même taille : sinon l'alignement est faux.
3. **Demander à ChatGPT de « rendre l'image bouclée »** sans décalage : le modèle ne voit pas l'autre bord ; chances faibles. À ne pas utiliser, sauf pour une demande de couleur (« same sky color on both edges »).
Aussi : une génération bien composée (§2) rend souvent la 2 inutile.

## 6. Composition pour 2 à 3 répétitions sur un cylindre (question 6)
- Chaque copie couvre 180° (2 reps) ou 120° (3 reps) ; 3 répétitions donnent plus de pixels par degré. Un même repère revient tous les 120° : il ne doit pas être très reconnaissable. La caméra du jeu ne voit pas deux copies à la fois si son champ reste sous 120° (à vérifier dans le moteur).
- **Une idée par tiers** : trois zones à silhouettes différentes (immeubles, château d'eau/grue, arbres et projecteurs) avec un passage calme à chaque coupure. Les éléments uniques (lune, grande roue) au milieu de la copie, jamais à moins de 12 % d'un bord, ou retirés (prompt « sans lune » du brief) et posés une seule fois dans le moteur.
- Horizon **droit à 50 %**, sous lui un sol simple (le script recadre à 62 %). Ciel ≥ 45 % de la hauteur, presque uni : il cache les défauts et fait ressortir l'arène.
- Détail réparti également gauche à droite (pas de moitié vide) ; contraste modéré, plus doux que l'arène.

## 7. Plan Free, filigrane, droits (question 7)
**Limites.**
- Officiel : « image generation… have separate usage limits. ChatGPT will notify you when you reach an applicable limit » ; l'avis donne l'heure de retour (exemple : « try again tomorrow after 9:17 AM »). Images disponible sur tous les plans ; Images « with thinking » (jusqu'à 8 images cohérentes d'un coup) réservé à Plus, Pro, Business. **Aucun nombre officiel.**
- Rapports tiers contradictoires : 2-3 par 24 h (CometAPI, avril 2026), « environ 6 puis plafond » (pdnob, sept. 2026), 22 requêtes sans blocage en une journée sur un compte Free (Atlas Cloud, 12 oct. 2026). Les limites changent selon la charge (OpenAI : « can change over time »). Au plafond : attendre, ou passer à un plan payant (décision d'Adem, pas de mon ressort ; Plus monte les limites, sans chiffre officiel).
- Les envois d'images (référence jointe) ont leur propre quota Free.
- File d'attente : aucune source ; l'aide mentionne « may take a few minutes » selon la complexité.
**Filigrane.** Pas de filigrane visible documenté. OpenAI ajoute à toutes les images ChatGPT des **métadonnées C2PA** (« Content Credentials », une étiquette d'origine dans le fichier, effaçable par une conversion) et un **filigrane invisible SynthID** (dans les pixels, peut survivre à certaines retouches). Un filigrane visible n'est ajouté que si on le demande. Aucun effet sur le jeu.
**Droits.** Conditions d'utilisation européennes (lues sur openai.com le 23 oct. 2026) : « As between you and OpenAI, and to the extent permitted by applicable law, you… own the Output. We hereby assign to you all our right, title, and interest, if any, in and to Output. » Un avenant couvre l'usage commercial. Réserves lues : la sortie peut ne pas être unique ; interdits notables : prétendre que la sortie est humaine, s'en servir pour entraîner un modèle concurrent. Je n'ai pas lu la version « hors Europe » (même clause dans les extraits).
**Risques pour publier.**
- *Droit d'auteur* : le Copyright Office américain (rapport janvier 2025) juge que les prompts seuls ne suffisent pas à faire de toi l'auteur ; ce que tu modifies et assembles (recollage, retouches, mise en scène) peut l'être. Conséquence concrète : quelqu'un pourrait recopier ce fond sans que tu puisses t'y opposer. Pour un décor de fond, risque faible.
- *Google Play* : la politique « AI-generated content » vise les apps qui génèrent du contenu IA pour l'utilisateur. Un décor figé généré avant la sortie n'y entre pas (ma lecture ; non confirmé auprès de Google). Un expert du forum Play : tu es responsable de tout ce que tu publies. Tu dois aussi avoir les droits. À regarder : le questionnaire de contenu de la Play Console et les exigences de **Voodoo** (un éditeur peut demander une déclaration d'IA ; Steam l'exige déjà).
- *Décision du dépôt* : « Plus aucune IA dans le jeu » vise l'IA **à l'exécution** ; un fond généré avant livraison reste dans l'esprit, mais c'est une nuance à confirmer avec Adem.

## 8. Alternatives si Free bloque (question 8, rien lancé)
- **Gemini (appli, compte Google gratuit)** : Nano Banana 2 gratuit, quota quotidien non chiffré (20/jour jusqu'à mai 2026, plus de chiffre publié), limites par 5 h et plafond hebdomadaire. Formats de l'API : 1:1, 3:2, 4:1, 8:1, 16:9, 21:9 (le sélecteur de l'appli n'est pas vérifié). Nano Banana 2.1 (6 oct. 2026) « corrige les artefacts de tuilage en formats très larges » (API). Téléchargement 1K sans plan payant (une source). Filigrane visible : non vérifié.
- **ComfyUI en local** (gratuit, GPU requis ; le PC d'Adem n'a pas été vérifié) : SDXL avec `ComfyUI-seamless-tiling` (GPL-3.0, tuilage sur X seulement, « Circular VAE Decode ») ou « Universal Seamless Tiles » pour Flux : **le seul chemin qui boucle par construction**. Coût : installation, style cartoon moins soigné que Images 2.5.
- **Ideogram « Tile »** (mode Row pour bannières) : réservé aux comptes payants. **Firefly, Leonardo, Bing/Copilot** : non étudiés ici.
- **Blender** (déjà dans le dépôt) : pas de génération, mais un rendu de l'arène en aplats sert de guide à l'image jointe (rôle composition, pas style).

## 9. Protocole pour Adem
Matériel : chaque bloc ci-dessous est un fichier texte à garder ouvert. Ouvre chatgpt.com, dans **un nouveau chat**, sélectionne **Images** dans le menu.
1. **Préparer** : copie le BLOC STYLE et le BLOC COMPOSITION ci-dessous dans un bloc-notes. Dans la barre de saisie : sélecteur de format sur le plus large (3:1). S'il manque : mets le format dans le texte.
2. **Image 1, sans pièce jointe** : colle le prompt maître. Pas de référence 3D au début : elle risque de tirer le style vers la 3D (hypothèse non vérifiée ; ça économise aussi le quota d'envois).
3. **Contrôles à l'œil** sur l'image ouverte (zoom 100 %, bords inclus) :
   - a. aucune lettre ni chiffre (enseignes, fenêtres, horloge) ;
   - b. ni rose ni violet, même dans les ombres du ciel ;
   - c. horizon droit à mi-hauteur ;
   - d. **raccord** : couvre l'image à moitié avec la main ou compare les 40 px de chaque bord : ciel de même couleur, même hauteur d'horizon, rien de coupé ;
   - e. aplats et contour épais, pas de grain, pas de dégradé de photo, pas de vignette ;
   - f. pas de personnage, de voiture, de lune coupée ;
   - g. pas de perspective qui file vers le centre.
   Un défaut = une retouche, avec le texte de retouche (ci-dessous). Deux défauts ou plus = on jette et on relance.
4. **Enregistrer** : bouton **Save** (pas capture d'écran). Nomme `prompt1-a.png` et note la taille en pixels. Si la largeur est sous 2300 px, la même consigne en 2:1 ou 3:2 est à tester une fois.
5. **Garder le meilleur jet comme référence de style** : pour les variantes, joins-le avec le BLOC STYLE et le texte « Image 1 is the style reference: keep its palette, ink outline weight and flat shading. Draw a different skyline following the composition block. »
6. **Raccord** : dépose les images dans `captures/fond360-brut/`, lance `python tools/maps-blender/fond360_post.py --horizon-in 0.5 --horizon 0.62 --repetitions 3`, ouvre `*_raccord.png`. Si la couture reste visible, passe à la réparation décalée (§5, méthode 2 ; script de recollage à écrire, demande-le moi).
7. **Quota atteint** : note l'heure et le message exact (c'est la seule information fiable sur ton compte). Reprends à l'heure indiquée. Ne pas contourner les limites (les conditions d'OpenAI interdisent de contourner les protections).

**Texte de retouche (une seule modification à la fois).**
```
Keep the image exactly as it is: same composition, same palette, same flat cartoon style, same thick navy outlines, same horizon height, same left and right edges. Change only this: [UN SEUL DÉFAUT, ex. "remove every letter and number from signs and windows; leave plain blank glowing panels"]. Do not change anything else.
```
**Réparation décalée (étape 6, si besoin).** Joindre l'image décalée de 50 %, puis :
```
This flat cartoon backdrop is damaged along a vertical line in the exact center: buildings and trees there are cut in half or blurred. Replace every damaged element with a brand-new complete one, drawn in the same crisp flat style with the same thick navy outline, fully opaque, same size and colors. No blur, no soft or transparent shapes. Keep everything away from the center line unchanged. Same image size and ratio as the input.
```
(Ne garder de la réponse que la bande centrale ; voir §5.)

### Prompt maître amélioré (à tester)
```
FORMAT: ultra-wide landscape image, aspect ratio 3:1 (about 3072 by 1024 pixels). Flat 2D illustration.

STYLE (identical in every request): flat vector-style cartoon, solid color shapes with two or three tones each, thick navy-blue ink outlines (#10245E), rounded shapes, paper-cut layered backdrop seen straight on from the side, everything facing the viewer. No gradients, no texture, no grain, no noise, no glow or bloom, no depth of field, no vignette, no photo look.

PALETTE (use only these families): deep midnight navy sky (#10245E), aqua and turquoise, sand, warm brick red and orange, mustard yellow, leaf green for trees. No pink and no purple anywhere, including shadows and sky.

SCENE: a small provincial town at night seen from outside a municipal swimming pool. Left third: low houses with clay tile roofs and lit square windows. Middle third: one brick tower with a plain clock face (two hands, four dots, no numerals), a round ferris wheel, one tall construction crane, and one big round yellow moon with thick outline, all kept well away from both edges. Right third: apartment blocks, round trees, street lamps, two glowing blank panels with a simple star icon. A few small white stars.

COMPOSITION FOR WRAP-AROUND: this is a wrap-around backdrop. The sky is two flat bands of navy with the same colors at the left and right edges. The far-left 8% and far-right 8% of the image show the same calm content: flat navy sky and a low row of round trees on dark ground, same horizon height, same colors. No building crosses either edge. The horizon is a perfectly straight horizontal line exactly at half the image height. Below the horizon: plain dark ground and green grass, nothing important. Top 45% is mostly open sky.

EXCLUSIONS: no text, letters, numbers, signs with writing or logos anywhere, no people, no animals, no vehicles, no road leading into the distance, no strong perspective lines.
```
Variantes : remplacer « 3:1 » par « 2:1 » ou « 3:2, about 1536 by 1024 » si la largeur du 3:1 est faible ; version « sans lune » : retirer la lune de SCENE et écrire « no moon at all ».

## 10. Estimation du nombre d'images (honnête : estimation, pas mesure)
- Jet utilisable au premier coup (composition, style, sans texte, sans rose) : je suppose 1 sur 3 à 1 sur 4, soit 3 à 4 images pour en obtenir une bonne base.
- Retouches (texte parasite, couleur de ciel) : 1 à 3 images.
- Variantes de style pour choisir : 2 à 3 images (le choix d'Adem, pas un défaut).
- Réparation du raccord par ChatGPT, seulement si le script ne suffit pas : 1 à 3 images.
**Total : 8 à 14 images, plafond 20.** À 2-3 images/jour : plusieurs jours ; à 5-6/jour : 2-3 jours ; à 20 et plus : une session. Le premier jour sert à mesurer le vrai quota du compte. La seule certitude solide est la dérive des retouches en chaîne (mesurée par Artificial Analysis) ; le reste vient de peu de sources.

## 11. Non vérifié
- Si le sélecteur de l'appli **Free** propose 3:1, et la **taille en pixels** réelle à ce format (« ~2048 » vient d'une source secondaire).
- Quel modèle sert le plan Free (2.5 Sunburst ou Flare) ; sa fidélité de retouche. OpenAI affirme (via la presse) qu'Images 2.5 ne modifie que la zone demandée, Artificial Analysis mesure le contraire sur 30 retouches.
- Le nombre d'images Free par jour, l'attente, la présence d'un filigrane visible (aucun trouvé).
- L'efficacité des formules « seamless / bords identiques » : seulement des blogs et un test photo (30 % de coutures). Pas de test sur notre style.
- La fiabilité de la réparation décalée : une seule source, non reproduite ; l'outil de recollage n'existe pas encore.
- Le champ de vision de la caméra du jeu face à 120° par copie ; le comportement du cylindre à 3 répétitions avec une image 3:1.
- La politique du Play Store sur les décors générés avant publication, et les exigences de Voodoo.
- Les conditions hors Europe ; le compte d'Adem est supposé européen.
- Le risque de refus ou de pastiche si on cite des jeux existants comme style.
- Les alternatives : Gemini (sélecteur, filigrane, qualité 1K), ComfyUI (GPU du PC d'Adem), Ideogram, Firefly, Leonardo, Bing.

## Sources principales
OpenAI : help.openai.com/en/articles/11084440 (Images in ChatGPT) ; help.openai.com/en/articles/9275245 (Free tier FAQ) ; help.openai.com/en/articles/8912793 (provenance : C2PA, SynthID) ; developers.openai.com/api/docs/guides/image-prompting et /image-generation ; developers.openai.com/cookbook/examples/multimodal/image-gen-models-prompting-guide ; openai.com/policies/eu-terms-of-use ; x.com/OpenAI/status/2046670987425669310 ; openai.com/index/introducing-chatgpt-images-2-5. Tiers : Artificial Analysis (X, 9 oct. 2026) ; dev.to/aralroca (panoramas GPT Image 2) ; Atlas Cloud (test Free 12 oct.) ; CometAPI et felloai (limites, secondaires) ; skillhub.club, compétence Higgsfield game-generation (réparation décalée) ; copyright.gov, rapport IA partie 2 ; support.google.com/googleplay/android-developer/answer/13985936 ; github.com/spinagon/ComfyUI-seamless-tiling ; ai.google.dev, Gemini Nano Banana 2.1 ; docs.ideogram.ai/…/tile.
