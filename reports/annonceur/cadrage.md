# Fiche #20 · Nigel, l'annonceur : voix, présence à l'écran, répliques de la v1

Décision débloquée : quelle voix et quel visage pour Nigel, et la liste exacte des répliques à enregistrer une fois. Rien n'est tranché (Adem décide), **rien n'est généré, rien n'est dépensé**. Les chiffres marqués « estimé » ne sont pas des mesures.

Fichiers : `repliques-v1.md` / `repliques-v1.json` (133 répliques en anglais), `maquettes/planche-visage.png` (3 planches, de principe : rien de visuel n'est retenu).

## 1. Ce qui existe aujourd'hui

- **252 répliques** (`public/assets/voices/manifest.json`, 6 625 caractères, ~4,5 Mo) : 60 pour l'« animateur » (hype de stade générique, voix Gemini TTS, aucune blague, aucun Nigel) et 192 grognements des 4 anciens persos (Barbarian, Knight, Mage, Rogue, voix Gradium, 3 variantes × 16 événements).
- **Lecteur** `src/audio/barks.ts` : une seule file, une seule voix à la fois ; priorités ; une réplique plus prioritaire coupe l'autre (fondu 60 ms) ; délai de 4 à 6 s entre deux commentaires réactifs ; réplique jetée si elle attend plus de 1,8 s ; jamais l'une des 2 dernières variantes ; la voix de l'animateur passe par une chaîne « stade » qui **monte la hauteur de 10 %** (playbackRate 1,1) et ajoute écho et saturation. Le sous-titre est une petite bulle de 2 à 3,2 s avec un portrait générique (`src/ui/commentary.ts`).
- **Événements morts** à retirer : `ringout`, `sudden_death`, `feint`, `comeback` (plus de sortie d'arène, plus de mort subite, #32), `hit` et `crit` (trop fréquents, remplacés par « premier sang » et « sonnage »), `weigh_in` (scan d'objet, supprimé).
- Contradiction à noter : le lore A (`02-lore-A.md` §10) dit « environ 80 répliques avec un comédien, aucune voix générée ». La fiche #10, plus récente, prime : voix **générée avec Gradium, une fois, livrée en fichiers**.
- **Gradium** (lu sur [gradium.ai/pricing](https://gradium.ai/pricing), non essayé) : 1 caractère = 1 crédit. Le forfait gratuit est signalé « sans usage commercial » par un site tiers : un jeu publié sur le Play Store est commercial, donc **à vérifier sur le forfait d'Adem avant toute génération** (question 3). Je n'ai pas trouvé si la création de voix par description existe ou seulement le clonage ; le script actuel utilise des voix déjà créées (`vox_emb_…`).

## 2. La voix de Nigel : 6 pistes

Le comique, c'est l'écart entre la livraison (grand show télé) et la salle (14 personnes). La voix doit porter cet écart.

| | Piste | Ce que ça donne | Risque |
|---|---|---|---|
| a | **Speaker de petite ville, rauque, qui craque** (reco) | Quarante ans à crier la même intro : la voix casse sur les mots forts, il se rattrape sans s'excuser. L'effort se **entend**. | Gradium sait-il faire une voix qui craque ? À auditionner. |
| b | Baryton de forain classique | Le « LADIES AND GENTLEMEN » de tout catch. | La plus attendue ; l'écart avec la salle ne s'entend pas. |
| c | Speaker de lycée au micro trop près | Nasal, retours de micro, il se racle la gorge. Colle au gymnase. | Fatigant en 100 répliques ; mal calé en piscine. |
| d | Commissaire-priseur | Débit mitraillette, il vend chaque combat comme un lot. Rythme très fort. | Les blagues à chute lente (« look it up, don't look it up ») se perdent. |
| e | Voix de télé-achat | Chaleureux, trop sûr de lui, il vend la poêle. Colle à l'imprimerie. | Registre « pub » : proche du ton promo à éviter. |
| f | Père de famille tendre | Un homme qui est fier, un peu gêné. Le « kid » devient sincère. | Perd la hype ; à garder seulement pour la défaite ? |

Option d'extra : **une 2ᵉ petite voix hors-champ, Gary, le gars des lumières** (« sorry! »), 10 répliques, qui répond à Nigel. Écarté du chiffrage par défaut (question 7).

**Reco : a, mixé avec la livraison de e** (un homme qui vend, et dont la voix lâche). Réglages de chaîne : **supprimer** le +10 % de hauteur de `barks.ts` pour Nigel (il rend la voix plus petite et plus pressée) ; garder un léger écho de salle, pas la saturation de stade. **Audition avant tout** : 3 voix candidates × 5 répliques (« ladies and broskis », « the stapler », « return to sender », « he's down », « goodnight ») ≈ 1 500 caractères (question 2).

## 3. Visage ou présence à l'écran

Contraintes lues sur la capture A3 : en paysage, le bas-centre est libre mais c'est du sol de jeu ; le haut-centre porte le chrono et la barre de boss ; le haut-droit la liste d'armes. Un portrait de 70 px mange 17 % de la hauteur d'un écran de 412 px. Et beaucoup de joueurs mobiles jouent **sans le son** : le sous-titre est obligatoire quel que soit le choix.

Planche : `maquettes/planche-visage.png` (A portrait à chaque réplique · B bandeau imprimé sans visage · C bandeau au quotidien + Nigel en grand à 6 moments). Hors planche : D cabine de Nigel dans le décor 3D (lore A, coûte un modèle 3D et un cadrage de caméra) ; E rien (écarté).

**Reco : C.** Le visage devient un événement au lieu d'un meuble, et rien ne bouche le terrain. Coût : 3 poses de Nigel (parle, ravi, accablé) plus l'affiche. D peut s'ajouter plus tard.

## 4. Les répliques de la v1

**133 fichiers, 7 229 caractères, ~540 s de voix** (estimé : mots ÷ 2,7 par seconde). Répartition : annonce de combat 8 (4 par salle) + 2 premier combat · premier sang 3 · bot K.O. 5 · bande battue 3 · arme qui tombe 4 · sonnage 4 · parade parfaite 5 · tir ami 4 · piège 4 · joueur en difficulté 3 · mis à terre 3 · défaite 5 · relance 4 · victoire 5 · fin de chapitre 4 · inactif 3 · **ramassage 40** (20 objets × 2) · **boss 24** (2 boss × 12, provisoire).

Le **ramassage** est le gros du volume : c'est le tic « faux savoir » décidé en #10. Variante **a** = le fait complet (1ʳᵉ fois que cet objet est ramassé dans la session), **b** = rappel court, une fois sur deux ensuite. 11 objets sur 20 ont un nom de travail encore non arrêté (#15) et 2 sont des armes de boss : leurs lignes sont marquées « à confirmer » dans le script.

### Règles de déclenchement et anti-répétition (proposées)
1. **Deux types.** *Structurel* (annonce, K.O. de bot, kick-out, victoire, défaite, relance, boss, fin de chapitre) : passe toujours, peut couper une réplique réactive. *Réactif* (premier sang, sonnage, parade, tir ami, piège, ramassage, arme qui tombe, difficulté, inactif) : sujet à un délai.
2. **Délai global** entre deux répliques réactives : 4 s (2,5 s pour la parade parfaite, que le joueur attend). **Au plus 8 réactives par combat** : sur un combat de 2 minutes Nigel ne doit pas couvrir le jeu. Après une structurelle, 3 s de silence.
3. **Une réplique réactive qui attend plus de 1,2 s est jetée** (la valeur actuelle est 1,8 s : trop tard pour un sonnage qu'on a déjà quitté des yeux).
4. **Sac mélangé** au lieu du « pas l'une des 2 dernières » : chaque variante passe avant qu'une se répète, et la 1ʳᵉ du sac suivant ≠ la dernière du précédent. Mémoire en session seulement. Compatible avec 3 variantes (le tirage actuel y boucle).
5. **Durées max** (estimées) : réactif 4,2 s ; ramassage a 5,5 s / b 4 s ; annonce 7,5 s ; victoire, défaite, kick-out 5 s ; boss 8 s. Le script les respecte toutes (vérifié par calcul, pas à l'oreille).
6. **Sous-titre** : la ligne entière reste affichée pendant l'audio + 0,5 s, jamais moins de 2 s ; en mode sans son, même durée.

### Poids et mémoire (estimé)
- **Disque** : 540 s × 4 à 7 Ko/s ≈ **2,2 à 3,5 Mo** (Opus mono 32 kbit/s en bas ; en haut le débit des .ogg actuels, ~17 Ko par ligne). Les 252 anciens fichiers pèsent ~4,5 Mo et disparaissent en grande partie : le total de voix **baisse ou reste stable**.
- **Budget audio total** : la fiche #21 estime ~6,5 Mo de musique et sons → 9 à 10 Mo en tout. À confronter à la limite d'installation retenue (R4).
- **Mémoire vive** : `barks.ts` décode chaque fichier en `AudioBuffer` et le garde à vie (`bufferCache`). 540 s décodées à 24 kHz = ~52 Mo, à 48 kHz ~104 Mo : trop pour la barre « Galaxy A55 » avec les arènes. **Règle proposée** : ne précharger que les lignes de la salle en cours (~30) et libérer le reste en fin de chapitre.

## 5. Sans doublon avec la musique et les bruitages (#21)

Qui possède quoi : #21 = musique, jingles, ambiance de salle, bruitages, applaudissements des 14 spectateurs ; #20 = tout ce que dit Nigel (+ le clic de micro de 80 ms avant une ligne structurelle, fait en code et non cuit dans les fichiers).
- Ordre : **l'impact d'abord, la voix 250 ms après** (c'est déjà la règle de `playPair`) ; le bruit du coup n'est jamais masqué.
- **Une seule voix à la fois** et une seule file (déjà vrai) ; la musique baisse pendant que Nigel parle (déjà fait par `music.duck`), les applaudissements aussi (6 dB, à ajouter).
- **Victoire et défaite** : le jingle de #21 passe seul 1 s, puis Nigel. Pas de thème chanté en plus d'une réplique.
- **Entrée de boss** : le noir et le silence de « kill the lights » sont à #21 ; la musique du boss ne démarre qu'après la fin de la ligne d'entrée + 0,5 s.
- **Priorités** (de la plus haute) : défaite/victoire > entrée de boss > kick-out > K.O. de bot > annonce > parade parfaite > sonnage > ramassage > tir ami > piège > arme qui tombe > inactif.

## 6. Ce que le code doit émettre (rien n'est codé ici)

| Événement du script | Existe ? |
|---|---|
| annonce de combat (`match:start`), victoire/défaite (`match:end`) | oui |
| parade parfaite (`parry:result` perfect) | oui |
| sonnage (`daze`) | sur la branche #32 `claude/sad-shirley-684449`, pas dans main |
| premier sang, bot K.O., bande battue, arme qui tombe, ramassage, tir ami, piège, kick-out, difficulté, inactif | **à créer** (moteur de combat à N combattants, #22, et K.O. #32) |
| boss : affiche, entrée, phases, K.O. | **à créer** (#16, #22) |
| relance | à créer (bouton RETRY) |

Lot de code après décision (non fait, hors périmètre de cette fiche) : nouveau manifeste Nigel, nouvelle table d'événements dans `src/audio/barks.ts`, sac mélangé, délai global, plafond de 8, libération des buffers, sous-titre en bandeau. Aucun fichier de `src/scene/maps/` ni du moteur de combat.

## 7. Coût (estimé, rien n'est lancé)

- Script complet : **7 229 caractères = 7 229 crédits** par passe ([tarif 1 caractère = 1 crédit](https://docs.gradium.ai/guides/credits.md), non confirmé sur le compte d'Adem).
- Avec **3 prises par ligne** (on garde la meilleure) : ~21 700. Audition : ~1 500. Total prévu **≈ 23 000 crédits**. Hors boss provisoires (1 516 caractères, ~4 500 avec prises) : ≈ 18 500.
- En argent, au prix public des recharges (100 000 crédits pour 4 à 6,90 $) : **moins de 2 $** si les crédits d'Adem sont des recharges ; 0 s'ils sont inclus dans son forfait. Le forfait gratuit (45 000 crédits) suffirait en volume mais pas en licence.
- 133 fichiers à écouter, retoucher et nommer : c'est le travail réel, pas l'argent.

## 8. Les 252 lignes actuelles

- **60 de l'animateur** : remplacées par Nigel, supprimées une fois les nouvelles intégrées (gabarit hype sans histoire, « BRAWL », « CRANKED »).
- **192 grognements des 4 anciens persos** : ne relèvent pas de Nigel. Le héros est The Local Kid et les bots ont leurs types ; leurs cris d'effort ne sont pas cadrés. **Reco** : on les garde tels quels le temps du portage, et la voix du héros et des bots devient sa propre fiche (je peux l'ouvrir : question 6).

## Questions pour Adem (réponse type « 1. a / 2. a … »)

Décor : on choisit la voix, ce qu'on voit à l'écran, et on autorise la dépense pour une audition. Rien ne se génère avant ton feu vert.

1. **Voix de Nigel** (section 2). a) rauque, qui craque, mixée à la livraison télé-achat **(reco)** · b) baryton de forain · c) speaker de lycée · d) commissaire-priseur · e) télé-achat seule · f) père tendre. *Défaut si pas de réponse : a.* L'option écartée la plus forte : d, pour le rythme.
2. **Audition payante** : 3 voix × 5 répliques ≈ 1 500 crédits, avant de s'engager. a) oui **(reco)** · b) non, je décide à la description. *Défaut : on n'auditionne pas, on attend ton oui.*
3. **Licence Gradium** : tes crédits couvrent-ils l'usage commercial (jeu publié sur le Play Store) ? a) je vérifie et je te le dis **(reco)** · b) oui, c'est confirmé. *Défaut : a, aucune génération avant.*
4. **Visage de Nigel** (section 3). a) portrait à chaque réplique · b) bandeau sans visage · c) bandeau + Nigel en grand à 6 moments **(reco)**. *Défaut : c.* Ajouter D (cabine en 3D) plus tard : oui/non ?
5. **Périmètre à enregistrer en premier** : a) tout sauf les 24 lignes de boss (on attend #16) = 109 lignes **(reco)** · b) les 133 d'un coup · c) minimum de 60 sans les ramassages. *Défaut : a.*
6. **Les 192 anciens grognements** : a) on les garde pour le portage, et j'ouvre une fiche « voix du héros et des bots » **(reco)** · b) on les supprime tout de suite · c) on les refait dans cette fiche. *Défaut : a.*
7. **Voix hors-champ de Gary** (10 répliques, le gars des lumières, 2ᵉ voix générée) : a) non, Nigel seul **(reco)** · b) oui, en bonus après le reste. *Défaut : a.*

Après ta réponse : décision dans la fiche #20 (en anglais), ligne dans « Décisions post-hackathon » de `CLAUDE.md`, ligne dans la carte #1.

## Réponses d'Adem (27 oct., partielles)
- Q3 : les crédits Gradium couvrent l'usage commercial (confirmé par Adem).
- Q5 : **les 133 répliques d'un coup** (boss provisoires compris, réécrits si #16 change les boss).
- Q6 : **les 192 anciens grognements sont supprimés** (« on va tout refaire ») : fichiers et entrées du manifeste retirés ; `barks.ts` reste intact et joue le silence quand il ne trouve pas de réplique. Le cri de taunt des bots (`taunt-bubble.ts`) est donc muet jusqu'à la fiche voix du héros et des bots.
- Q4 et Q7 : mal compris, reformulés ; Q1 et Q2 : en attente. Aucune génération avant le choix de la voix et le feu vert sur l'audition.

## Retour d'Adem sur le visage (27 oct.)
Aucune des 3 options HUD (A, B, C) : **on entend Nigel, rien de lui sur le HUD ; on peut éventuellement le voir dans le fond**. 6 pistes dans le décor : `maquettes/planche-decor.png` (sono qui vibre, tableau à ampoules, cabine en caisses, Nigel qui fait le tour du ring, ombre sur le mur, Nigel en carton). La planche `planche-visage.png` est écartée. Sous-titre : question ouverte (beaucoup de joueurs mobiles jouent sans le son).
