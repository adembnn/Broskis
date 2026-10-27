# Rink Rat Rhonda · dossier de conception (fiche #16, boss candidat du chapitre 2)

Décision débloquée : quelle Rhonda modéliser pour de bon (direction A, B ou C) et tout ce qu'il faut pour l'animer à 100 %.
Rien de visuel n'est retenu tant qu'Adem n'a pas choisi. Planches : `planche-ABC.png`, `planche-telephone.png`, `planche-A-developpement.png`.
Scripts : `tools/bosses/concept_rhonda.py` (Blender, rendus), `rhonda_kit.py` (outils), `planche_rhonda.py` (assemblage).
Leçon de Gary appliquée : pas de petit perso rond et mou. Rhonda fait 2,1 fois la hauteur du héros, a une pose, un tic et un regard.

## 1. Intention
- **Le fantasme :** la reine du roller derby qui a déjà gagné avant d'entrer. Elle ne marche pas : elle roule, elle tourne autour de toi comme sur une piste, elle mâche, elle te montre du doigt. Elle n'a jamais été « booked to lose » de sa vie.
- **Pourquoi elle fait peur :** la taille (2,1 ×), la vitesse, le bruit des roues sur le carrelage, et le compte à rebours qu'on voit sur son visage : la bulle de chewing-gum qui gonfle avant chaque dash.
- **Pourquoi elle fait rire :** ses manies, jamais son corps ni ses cheveux. Elle relace son patin en plein combat. Elle rate et file jusqu'au mur d'en face. Ses munitions sont des patins de location (pointures 9 et 11, étiquette comprise). Au K.O., pour la première fois depuis 1977, elle perd un patin.
- **Le lore :** elle règne sur le **Rollerdrome 77** (chapitre 5 du lore A, « tout le sol roule »). Pour le test v1 elle est promue boss du chapitre 2 : le toit du Rollerdrome fuit, la piste est inondée, la piscine municipale est à sec. Nigel échange les deux. Elle a appris à patiner dans les piscines vidées de l'été 77 : le bassin est son terrain, pas le tien.
- **Dans la piscine :** elle tourne sur la margelle (la plage, y = 0), plonge dans le grand bain (−1,2 m) en dash, et s'arrête au mur d'en face. Le plongeoir est son perchoir d'entrée.
- **Affiche (règle commune n° 7) :** « RINK RAT RHONDA · NO BRAKES SINCE '77 », ton nom enfin bien écrit, le sien deux fois plus gros.

## 2. Présence
- **Taille mesurée** (planche ABC, roues au sol, phase 1, sommet du chignon) : A 2,09 ×, B 1,88 ×, C 1,99 × le héros. Les épaulières de A sont vers 1,5 ×.
- **Sur téléphone 915 × 412**, caméra du jeu (RTVIEW) : A fait 163 px de haut à 7,5 m du héros et 115 px à 13 m (projection des sommets, `phone_px.txt`). La fiche visait 60 à 110 px : elle domine même de loin.
- **Problème trouvé :** à 7,5 m, son chignon passe sous la barre de vie du boss (HUD A3). Il faut une caméra « duel de boss » un peu plus haute ou plus loin, ou une barre plus fine. À trancher avec #4 et #22.
- **Lecture à 60 px :** un V crème (les épaulières) sur un buste framboise, posé sur deux paires de roues sarcelle. La silhouette noire (planche ABC, dernière ligne) le confirme.
- **Lecture à 110 px :** le casque crème à grande étoile, le bras tendu qui te désigne, la bulle rose, les patins de location à l'épaule.
- **De dos :** « 77 » blanc géant sur framboise, « RINK RAT » crème, les patins de location qui pendent.
- **Langage de formes :** triangle pointe en bas (épaulières, taille fine, jambes longues) sur une base large à 4 roues = puissance + vitesse. Les cercles sont réservés à ce qui est doux ou drôle (bulle, chignon).
- **Une couleur = une fonction :** le jaune ne sert qu'à l'alerte au sol (couloir du dash). Le carrelage est aqua, donc pas de grande masse sarcelle sur elle (sarcelle sur les roues seulement). Le framboise (#C2306A) tire vers le magenta, le sweat du héros (#E0452B) vers l'orange : à vérifier en simulation de daltonisme.

## 3. Les 3 directions (planche ABC) et la critique du directeur artistique
| | Forme | Ce qui marche | Ce qui coince |
|---|---|---|---|
| **A · Jammer Queen** | Triangle | Attitude (doigt, regard en coin, bulle), lisible de dos, V net en silhouette | Le plus de pièces (budget à tenir), épaulières qui frôlent la tête bras levés |
| **B · The Owner** | Cercle | Lisible de très loin (choucroute blanche) | Boule molle : le défaut de Gary ; comique qui repose sur la silhouette ; pose de supportrice. **Écartée** |
| **C · Pool Shark** | Coin | Meilleure dynamique, l'aileron se lit à 60 px | Fine et vide de face (la vue la plus fréquente en jeu), visière sans visage = méchant générique. **Écartée**, on lui prend l'élan penché pour les clips de glisse |

**Recommandation : A.** Critique du sous-agent `directeur-artistique` (première version : 6/10 « face à Gary »), corrigée dans les rendus actuels : maillot sorti du jaune (le jaune = l'alerte), vrai V d'épaulières, taille fine et short moulant, patins × 1,4, une seule grande étoile au lieu de cinq, pose asymétrique (poids sur un patin, l'autre sur le frein). Reste pour le modèle final : vraies mains (index pointé), visage réduit à deux signes lisibles en jeu (fard turquoise + bulle), les taches de rousseur pour les gros plans seulement.

## 4. Anatomie et costume de A (46 détails)
**Tête et visage**
1. Tête petite pour le corps (plus étroite que les deux épaulières) : effet « grand gabarit ».
2. Mâchoire carrée, menton levé.
3. Regard en coin : pupilles décalées, toujours vers toi quand elle tourne.
4. Paupières mi-closes fardées turquoise (#58B9C9) : le signe du visage lisible en jeu.
5. Eye-liner en virgule des deux côtés.
6. Sourcil gauche levé et arqué, droit plat.
7. Taches de rousseur (gros plans seulement).
8. Sourire en coin, coin relevé, fossette.
9. Protège-dents rose qui dépasse du coin de la bouche.
10. Bulle de chewing-gum : petite au repos, plus grosse que sa tête à l'anticipation (le second signe lisible).
11. Créoles moutarde (petites : le jaune reste rare).
**Casque de jammer (phase 1)**
12. Coque crème coupée en biais (plus haute devant), bord chocolat.
13. Une seule étoile de jammer géante devant (blanche, cœur framboise) : au derby, la jammer est celle qui marque.
14. Cinq petits autocollants (éclair rose, rond sarcelle, boule disco argent, bande chocolat, pastille sarcelle).
15. Trois aérations à l'arrière.
16. Jugulaire chocolat sous le menton.
17. Chignon haut qui sort par le trou du casque, nuage bosselé brun (#6E3A28), chouchou rose. Identique dans les deux phases.
**Torse**
18. Maillot framboise « ringer » des années 70 (#C2306A).
19. Deux bandes crème sur la poitrine.
20. Col rond et ourlet chocolat.
21. « 77 » blanc épais devant ; dos : « RINK RAT » crème et « 77 » blanc géant.
22. Lacet crème en bandoulière sur l'épaule gauche.
23. Deux patins de location qui pendent devant et derrière (cuir fauve, roues orange, platine acier).
24. Étiquettes blanches des pointures : « 9 » devant, « 11 » derrière.
**Bras**
25. Épaulières de derby géantes crème à rebord chocolat (inventées pour la silhouette, assumées), en V au-dessus des épaules.
26. Seconde coque d'épaule sur le haut du bras.
27. Croix de scotch gaffer gris sur l'épaulière gauche (réparée à la table du gaffer de Nigel, lien avec la fusion des doublons).
28. Manches courtes framboise.
29. Coudières chocolat.
30. Protège-poignets framboise foncé à attelle blanche.
31. Grosses mains, index tendu à droite.
**Bas**
32. Short de derby chocolat moulant, bande crème sur chaque côté.
33. Genouillères chocolat à deux sangles crème.
34. Chaussettes tube blanches à trois rayures (framboise, sarcelle, framboise).
**Patins** (la pièce signature, × 1,4 par rapport à un pied KayKit)
35. Bottines montantes crème.
36. Embout chocolat éraflé (pastille crème).
37. Talon chocolat marqué « RR ».
38. Lacets roses croisés (4 croisements par patin).
39. Nœud rose et bouts de lacet qui pendent.
40. Rebord chocolat en haut de la tige.
41. Platine acier et deux trucks.
42. Quatre roues sarcelle par patin, moyeux crème (8 roues, 8 os).
43. Frein (« toe stop ») rose, énorme, incliné.
**Phase 2**
44. Plus de casque : bandeau éponge framboise, cheveux plaqués, chignon inchangé.
45. Lunettes miroir de soirée disco (verres turquoise clair, barre framboise).
46. Roues émissives roses ; ses traces de gomme au sol deviennent roses.

**Palette (albédos clairs ou moyens : le grade du jeu pousse vers le rose et écrase les sombres ; rampes décalées en teinte, jamais vers le gris)**
| Matière | Lumière | Base | Ombre peinte |
|---|---|---|---|
| Maillot, manches | #E0538A (vers le rose) | #C2306A | #8E2457 (vers le prune) |
| Épaulières, casque, bottines | #FFF7E6 | #F4E9D8 | #D8C3B4 (vers le rose) |
| Short, embouts, coudières, genouillères | #A8683F | #8A5236 | #6B3A33 (vers le prune) |
| Peau | #DDA070 | #C98A5E | #9C5E4A (vers le rouge) |
| Cheveux | #8A4C34 | #6E3A28 | #55303A (vers le violet), jamais plus sombre |
| Rose (lacets, frein, bulle #FF9CC2) | #FF86B0 | #F0588F | #C8417C |
| Sarcelle (roues) | #6FD3C9 | #3FB6AE | #2E8A93 |
| Acier (platines) | #D3D7DE | #B4B8C2 | #8E8AA3 |
| Jaune #FFE14D | réservé à l'alerte au sol, jamais sur elle en grande surface | | |

**Plan de texture :** un atlas peint 2048 × 2048 (albédo à 3 tons peints, sans ombre portée), plus un masque d'émission 512 × 512 pour les roues. Textes (« 77 », « RINK RAT », « RR », étiquettes) peints dans l'atlas, pas modélisés. Répartition : 40 % maillot et épaulières, 20 % patins, 15 % tête et visage (densité × 2), 10 % casque et autocollants, 15 % reste.

## 5. Plan de rig (squelette KayKit Rig_Medium + 30 os)
Les 41 os KayKit gardent noms et hiérarchie ; seules les longueurs de repos changent (jambes × 1,55, buste × 1,1, épaules × 1,3). Les clips KayKit sont rejoués et réexportés depuis Blender sur ce squelette.
| Os | Parent | Rôle |
|---|---|---|
| jaw | head | ouvrir la bouche (cri, mâcher) |
| eye.l / eye.r | head | regard (pupilles), suit le joueur |
| lid_up.l/r, lid_low.l/r | head | clignement, mi-clos, yeux écarquillés |
| brow.l / brow.r | head | sourcils (en plus des formes) |
| gum | head | échelle de la bulle (0 → 1 = minuteur de l'alerte) |
| puff.01 → puff.03 | head | chignon, ressort |
| helmet | head | casque : le jeu le détache à la transition (il devient un objet physique lancé) |
| shades | head | lunettes de phase 2 (apparition, petit rebond) |
| hoop.l / hoop.r | head | créoles, pendule |
| pad.l / pad.r | chest | épaulières : suivent 50 % de la rotation du bras (déjà sur le buste dans le blocage) |
| strap.01 → strap.03 | chest | bandoulière |
| rental.front / rental.back | strap.03 / strap.01 | patins de location, pendule ; rental.front se détache au lancer |
| shorts.l / shorts.r | upperleg.l/r | ourlet du short (léger retard) |
| lace.l.01 → .03, lace.r.01 → .03 | lowerleg.l/r | bouts de lacets |
| wheel.l.fl / fr / bl / br, wheel.r.(×4) | foot.l / foot.r | rotation des roues, pilotée par le jeu selon la vitesse |
| skate.r.detach | foot.r | le patin droit qui part au K.O. (l'arme gagnée) |

**Formes du visage (shape keys, mesh de la tête seul) :** smirk_L, smirk_R, sneer, mouth_O (cri), grin_teeth (protège-dents), chew (joue gonflée), cheek_puff (souffler la bulle), brow_raise_L, brow_raise_R, brow_angry, eyes_wide, eyes_squint, hurt (grimace), dizzy (pupilles qui rapetissent), shock.

## 6. Bible d'animation (30 i/s ; « alerte » = ce que le joueur voit avant le coup)
| Clip | Durée | Boucle | But de jeu | Poses clés | Alerte |
|---|---|---|---|---|---|
| idle_roll | 2,0 s | oui | attente | pousse-glisse sur place en huit, poids d'un patin à l'autre ; mâche (chew) ; regard en coin | – |
| idle_taunt | 3,2 s | non | toutes les 8 s sans attaque | souffle une bulle moyenne, POP sur son nez, la décolle du doigt, te pointe | – |
| glide | 1,2 s | oui | déplacement | crossover (pieds qui se croisent), buste penché vers le centre du virage (l'élan de C) | – |
| carve_rim | 1,6 s | oui | tours de margelle entre deux attaques | couchée vers l'intérieur à 25°, bras de dedans bas, bras de dehors haut | – |
| drop_in_antic | 1,1 s | non | dash, préparation | s'arrête net au bord (frein), s'accroupit, poids en arrière, bulle 0 → 1 | **couloir jaune au sol** de ses roues à toi, chevrons qui se remplissent (forme + couleur) |
| drop_in_go | 0,15 s | non | départ | POP de la bulle, détente | – |
| drop_in_travel | 0,4 s | oui | le dash (12 m/s) | position de vitesse, épaulière devant ; traces de gomme qui restent au sol | – |
| drop_in_hit | 0,3 s | non | touche | coup d'épaule, recul | – |
| drop_in_bail | 0,8 s | non | raté | percute le mur d'en face, tombe sur le dos | – |
| stun_bail | 1,8 s | oui | **fenêtre** (dégâts × 2) | sur le dos, tourne comme une toupie, patins en l'air | – |
| hip_check_antic | 0,9 s | non | coup de hanche, de près | roule à côté de toi, armée des hanches | **demi-disque rose au sol** côté hanche |
| hip_check | 0,2 s | non | touche (pousse de 3 m) | hanche dehors, bras en l'air | – |
| parried_spin | 1,6 s | non | **fenêtre** après parade | part en toupie, bras moulinent | – |
| rental_antic | 1,0 s | non | lancer de patin | arrache un patin de location, le fait tourner deux fois par les lacets | **pointillés au sol** jusqu'au rebond sur la paroi |
| rental_throw | 0,25 s | non | tir (parable : il repart vers elle) | lâcher en fronde | – |
| lace_check | 1,5 s | non | **fenêtre** | sur un patin, l'autre levé devant elle, relace ; souffle | – |
| hit_light | 0,35 s | non | coup reçu | tête en arrière, la bulle s'écrase | – |
| hit_heavy | 0,7 s | non | coup chargé reçu | recule de 1 m sur ses roues, moulinets de bras | – |
| stunned | 1,5 s | oui | étourdie par un coup | tête qui dodeline, roues qui roulent sur place | – |
| phase_transition | 2,4 s | non | invulnérable, Nigel parle | 0,0 coup reçu · 0,3 arrache le casque · 0,7 le lance sur toi (objet parable) · 1,3 sort les lunettes miroir · 1,9 frappe les freins : roues allumées | le casque lancé suit la règle des tirs (anneau de parade) |
| disco_lap (phase 2) | 2,6 s | non | attaque signature 2 | fait un cercle complet autour de toi, roues allumées | **anneau rose au sol avec une brèche**, qui se ferme en 1,2 s ; sortir par la brèche ou sauter |
| disco_dizzy | 1,5 s | non | **fenêtre** | s'arrête, pupilles qui rapetissent (dizzy) | – |
| ko | 2,2 s | non | K.O. | recule sans contrôle, tombe à la renverse, son patin droit part en l'air et retombe près de toi (l'arme) | – |
| intro | 6,0 s | non | entrée après l'affiche | descend du plongeoir, deux tours de margelle, arrêt au frein devant toi (gerbe de poussière), bulle, POP, doigt pointé | – |
| victory_taunt | 3,0 s | oui | défaite du joueur | tours lents autour de toi, mains derrière la tête, bulle | – |
| turn_pivot | 0,4 s | non | demi-tour | pivote sur son frein | – |

**Une alerte à la fois, ≥ 0,9 s, forme + couleur.** Les formes ne se confondent pas : couloir (dash), demi-disque (hanche), pointillés (lancer), anneau à brèche (phase 2).
**Mouvement secondaire :** chignon en ressort (raideur forte, 2 rebonds, retard 80 ms) ; lacets en chaîne pendulaire ; patins de location en pendule (0,15 s de retard, collision capsule avec le dos) ; créoles ; ourlet du short ; épaulières à 50 % du bras. Les roues tournent selon la vitesse réelle (v / r), jamais dans le clip. La tête regarde le joueur (couche additive) sauf pendant drop_in_travel et ko. La penchée dans les virages est calculée par le jeu (vitesse angulaire).
**Traces de gomme (idée du directeur artistique) :** chaque dash laisse deux traces sombres sur le fond du bassin, qui restent jusqu'à la fin du combat (comme « ce qui casse reste cassé ») ; roses en phase 2. Le bassin devient le dessin de ses trajectoires. Décalques au sol, peu coûteux.

## 7. Phase 2 (sous 50 %)
- **Visuel :** plus de casque (lancé, il reste au fond du bassin comme objet physique jusqu'à la fin du combat), bandeau framboise, lunettes miroir, roues émissives roses, traces de gomme roses. Visage : brow_angry par défaut, protège-dents visible. **La coiffure ne change pas** (voir question 2).
- **Physique :** vitesse de glisse + 20 % ; le dash devient **double** (le couloir se termine par une flèche en U : elle repasse dans l'autre sens, une seule alerte) ; disco_lap remplace le coup de hanche ; fenêtres 1,8 → 1,5 s. Alertes inchangées (≥ 0,9 s).
- **Pas de flaques de lumière sous elle** : elles se liraient comme des zones de dégâts.

## 8. L'arme gagnée · Roller Skate
- **Quoi :** son propre patin droit, perdu au K.O. (bottine crème, lacets roses, 4 roues sarcelle, frein rose, « RR » au talon). On le tient par la tige, roues vers l'extérieur.
- **Mécanique :** lancé au sol, il **roule** en ligne droite et **rebondit une fois** sur un mur ou un rebord ; tir chargé = plus vite, deux rebonds. Catégorie à fixer dans #15 (« lancer roulant »).
- **Modèle :** 1 mesh, ≈ 1 500 triangles, nœud `grip` à la tige, roues en 4 nœuds qui tournent par code.
- **Nigel :** « The ROLLER SKATE! A shoe with AMBITION. »

## 9. Répliques (anglais, Nigel)
- Entrée : « LADIES AND BROSKIS! The rink has water, the pool has NONE! From Rollerdrome 77... she has NEVER been booked to lose... RINK RAT RHONDAAA! »
- Phase 2 : « The helmet is OFF! That was a RENTAL! »
- Dash raté : « She's in the DEEP END, folks! Four feet! »
- Parade sur le coup de hanche : « RETURN TO SENDER! Rink rules, no refunds! »
- K.O. : « She's... OFF HER SKATES! First time since SEVENTY-SEVEN! »
- Défaite du joueur : « Get UP, kid! Skate rental closes at ELEVEN! »

## 10. Budget (cible du modèle final)
≤ 25 000 triangles : corps et vêtements 9 000, patins 2 × 2 000, tête et visage 3 000, casque 1 500, chignon 1 500, lunettes 300, patins de location 1 500, bulle 300. Le blocage actuel compte 28 672 triangles, toutes variantes et texte en 3D compris : enlever le texte (atlas) et alléger les sphères suffit.
3 matériaux : corps (atlas 2048), roues (atlas + masque d'émission), bulle (rose uni). Appels de dessin : corps, casque (ou lunettes), chignon, roues, bulle, patins de location = 6.

## 11. Risques et inconnues
- **Proportions retouchées :** les clips KayKit d'origine (glTF) ont des translations de hanche absolues ; joués tels quels, le bassin redescendrait à la hauteur KayKit. Il faut les réexporter depuis Blender avec ce squelette (Blender les stocke en relatif) et le vérifier dans le moteur (`engine-check.mjs`).
- **Roues sur le squelette KayKit :** 8 os de roue sous foot.l/r, tournés par le jeu. Les clips KayKit plient les orteils (toes.l/r) : rien du patin n'y est attaché, sinon la platine se tordrait.
- **Glisse sans pas :** le clip run de KayKit la ferait courir en patins. Il faut des clips dédiés (glide, carve_rim) et un déplacement sans « root motion » (le jeu déplace, le clip ne fait que la pose).
- **L'arène :** le plan R-H a des parois droites de 1,2 m sans congé arrondi. Le « drop-in » marche quand même (elle saute de la margelle), mais un congé de ≈ 1 m au pied du mur du grand bain rendrait le bol de skate crédible. À voir avec #13.
- **Alerte au sol sur 3 hauteurs :** le couloir doit suivre la pente du bassin : un ruban posé par lancers de rayons, pas un plan plat.
- **HUD :** la barre du boss recouvre son chignon à 7,5 m (section 2).
- **Ce que je ne sais pas :** la règle de K.O. et la barre de vie (#32), la géométrie finale de la piscine (#13), la catégorie de l'arme (#15), si Rhonda a sa propre voix (seul Nigel parle aujourd'hui), le rendu réel du framboise sous le grade du jeu (non testé dans le moteur).

## 12. Questions pour Adem
1. Direction : **a.** A Jammer Queen (recommandé) · b. B · c. C · d. un mélange (dire lequel). Par défaut : a.
2. Phase 2 : le directeur artistique signale qu'un gag « ses cheveux explosent » sur une perso noire porterait sur le physique. **a.** coiffure inchangée, la phase 2 passe par le casque lancé + lunettes + roues (recommandé, c'est ce qui est rendu) · b. revenir à une transformation de coiffure. Par défaut : a.
3. Caméra de duel de boss : **a.** caméra un peu plus haute et plus loin quand le boss est seul (recommandé) · b. barre de vie plus fine · c. les deux. Par défaut : a.
