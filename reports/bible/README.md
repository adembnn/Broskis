# Bible de BROSKIS · tout ce qu'il faut inventer

Règle : chaque chapitre se tranche par des **maquettes visuelles** (planches A/B/C) qu'Adem choisit. Rien ne se code avant son choix. ✅ décidé · 🟡 en cours · ⬜ à faire.
Sources : décisions dans `CLAUDE.md`, recherches `reports/R1` à `R12`.

## 1. Le cœur
| # | Sujet | État | Ce qui est décidé ou ce qu'il reste à trancher |
|---|---|---|---|
| 1.1 | Genre | ✅ | Combat d'arène 3D cartoon, solo contre des bots, Android en paysage, hors ligne |
| 1.2 | Promesse en une phrase | ⬜ | « Knock your bro off the map. » est provisoire |
| 1.3 | Nom du jeu | ⬜ | Garder BROSKIS ou non (le nom n'est pas protégé, voir R12) |
| 1.4 | Combat de base | ✅ | Parade à 150 ms, éjection au %, arène qui s'effondre (gardés et améliorés) |
| 1.5 | Un contre plusieurs | ✅ | Bande de 3 bots en même temps, qui peuvent se blesser entre eux, avec un jeton d'attaque (R9) |
| 1.6 | Armes qui tombent | ✅ | Un bot K.O. lâche son objet |
| 1.7 | Moves et attaques | ⬜ | Le moveset complet du perso : tir, charge, saut, parade, super coup ; ajouter une esquive ? un grab ? |

## 2. L'univers (tout à réinventer)
| # | Sujet | État | À trancher |
|---|---|---|---|
| 2.1 | Direction artistique | 🟡 | Monde A (✅, fiche GitHub #2) ; la DA précise suit les fiches ton, héros et arènes |
| 2.2 | Le monde et son histoire | ✅ | **A · Tuesday Night Territory** (fiche GitHub #2) : cadre et 5 règles du monde ; Nigel organise des soirées officielles **et des combats clandestins**, ring facultatif |
| 2.3 | Le héros | ✅ | **Un seul héros, The Local Kid** (fiche GitHub #12, planche `reports/planches-heros/planche-heros.png`) : ado du coin en sweat rouge, masque de catch en papier imprimé chez Nigel ; tenues = merch bricolé de l'imprimerie, qui garde toujours le sweat rouge ou le masque ; fille ou garçon au choix du joueur |
| 2.4 | Les bandes de bots | ⬜ | 3 archétypes au minimum (charge, tir, lourd), un look par chapitre |
| 2.5 | Les boss | 🟡 | Entités dédiées avec leurs phases (✅). Leur casting et leur pouvoir unique (⬜). 2 pour le test |
| 2.6 | Les arènes | ⬜ | Une nouvelle par chapitre, avec sa façon de s'effondrer et ses dangers. 2 pour le test |
| 2.7 | Les 30 armes-objets | ⬜ | Le catalogue, la rareté, les traits, l'aspect en main et en vol |
| 2.8 | L'animateur | 🟡 | Revient en répliques enregistrées (✅). Sa voix, son visage, son ton (⬜) |
| 2.9 | La musique et les sons | ⬜ | Thème principal, thème de chaque boss, signature sonore des objets |

## 3. La progression
| # | Sujet | État | À trancher |
|---|---|---|---|
| 3.1 | Parcours | ✅ | Chapitres de 4 bandes et 1 boss, 2 chapitres pour le test |
| 3.2 | Accueil | ✅ | La route (`reports/maquettes-accueil/A`) |
| 3.3 | Monnaie | 🟡 | Une seule (✅), plus la fusion des doublons (✅). Son aspect se choisit en maquettes (en cours) |
| 3.4 | Coffres | 🟡 | 2 emplacements, ouverture différée (✅). Contenu, durées, animation d'ouverture (⬜) |
| 3.5 | Arme suivante | ✅ | Grisée sur l'accueil, avec sa condition |
| 3.6 | Améliorations et fusion | ⬜ | Ce qu'une amélioration change, combien de niveaux, l'écran de fusion |
| 3.7 | Étoiles et objectifs par combat | ⬜ | Ce qui donne 1, 2 ou 3 étoiles |
| 3.8 | Courbe de difficulté | ⬜ | Dents de scie, et une bande facile après chaque boss (R9) |

## 4. Les écrans (tous en maquettes)
| # | Écran | État |
|---|---|---|
| 4.1 | Premier lancement et tutoriel dans l'arène, sans texte | ⬜ |
| 4.2 | Accueil (la route) | ✅ |
| 4.3 | HUD de combat | 🟡 A3 en stickers (reports/boutons-hud/planche-e.png), variante e1, e2 ou e3 à choisir en Revue 1 |
| 4.4 | Affiche du boss avant le combat | ⬜ |
| 4.5 | Fin de combat : victoire, défaite, gains, étoiles, revanche | ⬜ |
| 4.6 | Ouverture de coffre | ⬜ |
| 4.7 | Arsenal : collection, fusion, amélioration | ⬜ |
| 4.8 | Pause | ⬜ |
| 4.9 | Réglages : son, vibration, qualité, langue, crédits, confidentialité | ⬜ |
| 4.10 | Écran de chargement | ⬜ |
| 4.11 | Messages d'erreur et absence de WebGL2 | ✅ (en anglais, lot robustesse) |

## 5. Les sensations
| # | Sujet | État |
|---|---|---|
| 5.1 | Juice de chaque action : impact, parade, éjection, K.O., ramassage | 🟡 effets existants, à revoir avec le nouvel univers |
| 5.2 | Vibrations | ✅ |
| 5.3 | Caméra avec plusieurs ennemis | ⬜ viser le centre de la bande, ou une cible avec hystérésis (R11) |
| 5.4 | Lisibilité des signes avant-coureurs | ⬜ une forme et une couleur par archétype (R9) |

## 6. La technique
| # | Sujet | État |
|---|---|---|
| 6.1 | Moteur à N combattants | ⬜ plan prêt (R11), lancé quand la version sera figée |
| 6.2 | Commandes tactiles | ✅ (le placement suivra le HUD) |
| 6.3 | Performance | 🟡 il reste des pics de 180 à 470 ms au début du combat, à revoir avec les nouvelles maps |
| 6.4 | Poids | ✅ 49 Mo |
| 6.5 | Sauvegarde et reprise | ⬜ |
| 6.6 | Suppression du code IA | ✅ (IA supprimée, d8af529) |
| 6.7 | Emballage Android (Capacitor) | ✅ (Capacitor, choisi par Adem) |
| 6.8 | Mesures pour Voodoo et remontée des plantages | ⬜ à voir avec Voodoo (SDK) |
| 6.9 | Test sur un vrai téléphone | ⬜ |

## 7. La publication
| # | Sujet | État |
|---|---|---|
| 7.1 | Qui publie (nous ou Voodoo) | ⬜ |
| 7.2 | Âge déclaré | ✅ 13 ans et plus |
| 7.3 | Icône, bannière, captures, vidéos publicitaires | ⬜ |
| 7.4 | Fiche du store | ⬜ |
| 7.5 | Politique de confidentialité, Data safety, crédits | ⬜ |
