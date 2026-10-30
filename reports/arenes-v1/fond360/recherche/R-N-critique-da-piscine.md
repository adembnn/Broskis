# R-N · Critique de direction artistique : la piscine (chapitre 2) et son fond

**Décision que ça débloque** : quelle direction artistique donner à la piscine et à son fond pour qu'elle soit belle, avec une seule audace poussée à fond. Rien n'est tranché ici : Adem choisit (section 6).

Images regardées à pleine résolution : `fond360/rendus/provisoire/jeu_1600.png` et `rot-90_1600.png`, `ar-densite/.../D3/combat1_1600.png` et `affiche_1600.png`, `ar-gymnase/.../combat1_ring.png`. Mesures faites sur `jeu_1600` (valeur = clair/foncé de 0 à 255 ; saturation = force de la couleur de 0 à 1) :

| Bande de l'image | Valeur moyenne | Contraste interne (écart) | Saturation | Part d'aqua |
|---|---|---|---|---|
| Haut (fond, 0-33 %) | 143 | 59 | 0,37 | 8 % |
| Milieu (adversaires, 33-60 %) | 164 | 59 | 0,60 | 36 % |
| Bas (sol, 60-100 %) | 203 | 44 | 0,90 | 79 % |

## 1 · Pourquoi ce rendu ne donne pas envie

En une phrase : **c'est un midi sans heure, sans ciel et sans sujet** ; tout parle au même volume, donc rien ne parle.

1. **Pas de point focal.** Dans la vue de jeu, l'œil va d'abord sur le « 0.6 m » peint en bas à gauche (le blanc le plus fort de l'image, plus gros que le héros), puis sur le crâne crème du héros, puis sur le tableau étoilé bleu nuit à gauche, puis sur la pile de bouées. Les deux adversaires arrivent en cinquième position : petits, au tiers central, posés exactement sur la bande la plus chargée (margelle à chevrons orange-blanc-bleu, treillis jaune, fanions, guirlandes).
2. **Le fond est plus bruyant que l'arène.** Le haut de l'image a plus de contraste interne (59) que le sol où l'on se bat (44). Façades jaune et brique, fenêtres bleu nuit cernées de blanc, grandes bannières étoilées : chaque fenêtre est une petite cible. En noir et blanc, le fond et l'arène ont le même gris moyen : **aucune séparation en masses**, on lit une bouillie de traits.
3. **Pas de ciel.** Dans `jeu_1600`, le ciel est absent (les 8 % d'aqua du haut sont des bouts de façade). Dans `rot-90`, un mur de maisons coupe l'image à 30 % de la hauteur. Sans ciel, pas d'air, pas d'heure, pas d'ambiance. Le panneau dit **TUESDAY NIGHT** et il fait plein jour : le décor contredit le nom de la soirée et le combat clandestin de Nigel.
4. **Échelle fausse.** Les maisons sont collées derrière le treillis et leurs fenêtres font la taille de la tête du héros : on lit une maison de poupée posée à 3 m, pas une ville au loin. Le même module (brique jaune, volets bleus) est cloné sur toute la largeur ; dans `affiche_1600`, la ville entière est un seul bloc copié-collé, sur une pelouse hachurée en motif répété.
5. **Aqua partout, saturé au maximum.** Le sol est l'objet le plus saturé de l'image (0,90) et occupe 80 % du bas. Les joints blancs de chaque carreau font une grille fine qui vibre sur tout l'écran (le contraire de la règle « motifs ≥ 24 px, pas de joints fins »). Le bassin crie plus fort que les combattants.
6. **Les persos se fondent.** La mouette gonflable (bot) est bleu-blanc sur aqua : en noir et blanc elle a la valeur exacte du carrelage. Le héros, vu de dos, est un œuf crème sur une combinaison orange-brun : le vermillon `#AF430B` de la palette B2 tourne au marron sous cette lumière plate, et aucun contre-jour (lumière de bord qui détache la silhouette) ne le sépare du sol.
7. **Éclairage plat.** Lumière égale partout, aucune direction, presque aucune ombre portée : les chariots grillagés, la pile de bouées et le tableau flottent au-dessus du sol. Aucune source visible (lampe, projecteur) n'éclaire quoi que ce soit.
8. **Objets posés au hasard.** Dans le bassin : un tableau sur pieds, une plante en pot, deux chariots en fil de fer blanc (traits fins, transparents, illisibles à demi-largeur), des cônes, des bouées. Sur la plage, une balle gonflable jaune couchée dans un coin. Aucun groupe ne raconte une scène (« le coin de Nigel », « la buvette »), rien n'est aligné sur les lignes de nage. On voit un inventaire, pas un lieu.
9. **Le gymnase prouve que la solution est de retirer.** `combat1_ring.png` n'est pas parfait (ombres absentes, lumière plate aussi) mais il se lit : une seule grande forme (l'étoile bleue), un sol chaud contre un cadre froid (deux températures), un rond de lumière sous le héros, un fond calme et répétitif (rideaux verticaux). La piscine a dix fois plus d'objets et se lit beaucoup moins bien.

## 2 · Les 6 directions de fond (`concepts-fond-6.md`)

- **Tiennent : 1 · Le mur d'affiches de Nigel** et **4 · Le terrain vague la nuit.** Ce sont les deux seules qui viennent du monde (Nigel imprimeur, la soirée du mardi, le clandestin) et les deux seules qui donnent une heure et une source de lumière. Le 1 a un piège : des affiches détaillées sur toute la largeur recréent le bruit actuel. Il faut des affiches énormes, 3 ou 4 visibles à la fois, en aplats, sur un mur sombre.
- **Clichés : 2 · La foire** et **3 · Grand ciel, petits toits.** La fête foraine est le premier réflexe du « joyeux » (la grande roue est déjà dans `affiche_1600`) et remplit le fond de petites lumières qui se battent avec l'action. Le grand ciel au coucher de soleil est le fond par défaut de tout jeu cartoon mobile : propre, sans signature. Les deux ont un défaut de lecture précis : **un ciel orange derrière un héros vermillon le fait disparaître.**
- **Rate le monde : 5 · Le poster pop.** Ce n'est pas un lieu, c'est un écran de menu ; et les jouets de piscine géants sur l'horizon, c'est le monde B « Behind » (jouets perdus), écarté à la fiche #2. Nigel n'y est nulle part.
- **6 · La station balnéaire** est jolie mais ajoute une mer turquoise au-dessus d'un bassin aqua : elle aggrave la monotonie au lieu de la casser.

## 3 · Ce que la piscine elle-même doit changer (au-delà du fond)

- **L'heure** : passer de nuit. C'est TUESDAY NIGHT, c'est un combat clandestin, et la palette B2 prévoit déjà « nuit bleu profond, lune jaune ». Une nuit de dessin animé : bleu saturé, jamais noir.
- **Un éclairage clé** (la lumière principale, celle qui donne l'ambiance) : chaud, jaune sodium, venant d'un côté et de bas, avec des sources visibles dans l'image. Une lumière de bord froide (contre-jour bleu) sur les persos pour les détacher du sol.
- **La palette** : l'aqua descend d'un cran en saturation et en valeur hors des zones éclairées ; il redevient vif seulement dans les flaques de lumière, donc là où l'on se bat. Le chaud (moutarde, orange) est réservé à la lumière et à la margelle, jamais au fond derrière la bande des persos.
- **Le sol** : carreaux deux fois plus grands, joints de la même teinte un ton plus foncé (fini les joints blancs). Les lignes de nage restent le seul graphisme fort du sol. Les « 0.6 m » réduits de moitié et ramenés à un palier au-dessus du carrelage.
- **Les bords** : la margelle à chevrons multicolores devient une bande unie moutarde avec un seul liseré ; c'est le cadre, il doit être calme et continu. Les parois du bassin plus sombres que son fond (on lit la profondeur).
- **Les ombres** : une ombre de contact sous chaque objet et chaque perso (disque sombre doux), et des ombres portées longues dans le sens de la lumière clé.
- **Les props** : matière visible (plastique brillant des bouées, carton mat des affiches, tôle peinte écaillée des chariots), contours d'encre de la même épaisseur que les persos ; chariots en tôle pleine plutôt qu'en fil ; regroupés en 3 îlots qui racontent quelque chose, le reste supprimé. La mouette-bot change de couleur (règle « bots non bleus »).

## 4 · L'audace à pousser à fond : le combat aux phares

**Les spectateurs du clandestin sont venus en voiture et se sont garés en cercle autour du bassin vide, phares allumés. Ce sont les phares qui éclairent le combat.** Tout le reste tombe dans la nuit bleue.

- **Deux couleurs** : nuit `#16264D` (bleu nuit profond, la majorité de l'image hors persos) et phare `#FFD23F` (jaune sodium, réservé à la lumière, aux faisceaux et aux flaques sur le carrelage). Le vermillon du héros explose dans le jaune ; l'aqua n'existe plus que dans les flaques.
- **Une police** : **Bowlby One SC** (Google Fonts, capitales ultra-grasses, l'allure d'une lettre peinte au pochoir) pour tout ce qui est écrit dans le décor : numéros de couloir, « DEEP END », cartons de Nigel posés sur les capots.
- **Poussée à fond** : les faisceaux sont des formes dessinées (cônes à bord net, 2 tons, pas de brouillard flou) qui se croisent sur le bassin ; chaque voiture a sa couleur de carrosserie (menthe, moutarde, crème, rouge brique) et c'est elle qui porte la couleur « type enfant » ; appel de phares et klaxons à chaque K.O. ; une voiture qui cale fait vaciller sa flaque de lumière (la lumière vit). Le fond n'a plus besoin d'être une ville : silhouettes basses des toits, château d'eau, grande lune jaune, et les phares au premier plan.
- **Ce qui la rendrait ratée** : une nuit sale (gris-noir au lieu de bleu saturé), des faisceaux en brouillard volumétrique flou, plus de 6 voitures, ou un combattant qui sort d'une flaque de lumière et devient illisible. Garde-fou : le carrelage hors faisceau ne descend jamais sous la valeur 90/255, et le héros garde au moins 3:1 de contraste contre le sol partout.

## 5 · Huit règles à vérifier à l'œil (fond candidat et capture du jeu)

1. **Noir et blanc, yeux plissés** : 3 masses distinctes (fond, sol, persos). Si fond et sol ont le même gris, c'est refusé.
2. **Le fond est plus calme que l'arène** : flouté, il ne perd presque rien ; il a moins de petits détails que le sol.
3. **Il y a un ciel** : dans la vue d'épaule, au moins un quart de la hauteur montre le ciel ou la nuit, avec une heure lisible.
4. **L'adversaire est le point le plus contrasté du tiers central** : aucun objet plus clair ou plus saturé ne le touche dans un rayon d'une tête.
5. **Aucune teinte du fond n'avale un perso** : pas d'orange derrière le héros, pas d'aqua ni de bleu derrière un bot. Vérifier aussi en simulation de deutéranopie (le daltonisme rouge-vert le plus courant).
6. **On sait d'où vient la lumière** : ombres toutes dans le même sens, une ombre de contact sous chaque objet et chaque perso, au moins une source visible.
7. **Échelle juste** : une fenêtre du fond est plus petite que la tête du héros ; aucun module identique répété plus de 3 fois côte à côte.
8. **Capture coupée en deux** : chaque demi-vue se reconnaît comme la piscine de BROSKIS en une seconde (le motif signature est visible dans chaque moitié).

## 6 · Cinq directions complètes pour la piscine (Adem choisit)

**A · Le combat aux phares** (ma recommandation, section 4). Nuit bleue, voitures en cercle, faisceaux jaunes.
Promesse : la seule piscine de jeu de combat éclairée par des voitures ; le clandestin se raconte sans un mot. Risque : une nuit trop sombre sur un téléphone en plein soleil ; plusieurs lumières par faisceau, budget de rendu à faire juger par `critique-perf`.

**B · Le mur d'affiches à l'heure dorée.** Fin d'après-midi, soleil bas et rasant, ombres longues, un grand mur de briques sombre couvert de 4 affiches géantes de Nigel en aplats ; ciel turquoise clair au-dessus.
Promesse : la plus proche du gymnase et du métier d'imprimeur de Nigel, la plus sûre à lire. Risque : tiède ; si les affiches se multiplient, on retombe dans le bruit actuel.

**C · Le fond peint par Nigel** (hors évidence). Nigel a fait repeindre le fond du bassin en affiche géante vue du ciel : son visage hilare, une étoile, des éclairs, en 3 aplats sur le carrelage ; l'aqua ne reste que sur les parois.
Promesse : casse la monotonie de l'aqua et donne au sol un point focal, comme l'étoile du ring. Risque : un sol graphique peut gêner la lecture des persos et des cercles rouges du Lobber ; ressemble au gymnase si l'étoile revient.

**D · La piscine en hiver** (hors évidence). Hors saison, le loyer est bas : la plage est sous la neige, l'équipe de Nigel a déblayé le bassin à la pelle, tas de neige au bord, ciel blanc-bleu, guirlandes d'ampoules.
Promesse : vermillon et bots sur fond blanc et bleu, lecture maximale, et une image que personne n'attend d'une piscine. Risque : le blanc domine et éblouit ; ambiance de niveau de Noël qui date le jeu.

**E · La piscine sur le toit** (hors évidence). Le bassin municipal est sur le toit de la mairie : au-delà de la margelle, la ville en contrebas en silhouettes minuscules et un ciel immense au crépuscule turquoise.
Promesse : règle d'un coup ciel, échelle et air ; le bord du toit devient un piège lisible. Risque : ça change le plan de la map, pas seulement son habillage ; le vide visible peut faire croire à un K.O. par chute alors qu'on met K.O. par les coups.

## Questions pour Adem
1. Direction de la piscine : a) phares (recommandé) · b) affiches à l'heure dorée · c) fond peint · d) hiver · e) toit. Par défaut : a.
2. Si a) : la ville du fond reste en silhouettes basses (a, recommandé) ou disparaît au profit d'un terrain vague (b) ? Par défaut : a.
