# Fiche #21 · Identité sonore de la v1 : cadrage

Statut : cadrage pour Adem, rien n'est tranché. Écoute : `planche.html` (lecteurs audio, extraits CC0 ou domaine public) et `planche.png` (aperçu). Preuves de licence : `sources/*.json`. Les extraits n'ont pas été écoutés par les agents qui les ont coupés : à valider à l'oreille.

## 1. Ce qu'il y a déjà (mesuré)

| Élément | État | Poids |
|---|---|---|
| Musique | 3 pistes de Kevin MacLeod, **CC-BY 4.0** (« Fluffing a Duck » menu 65 s, « Pixel Peeker Polka » combat 200 s, « Volatile Reaction » mort subite 165 s). Fondu enchaîné, baisse sous les voix. | 5,2 Mo |
| Bruitages | Tous synthétisés par code (`src/audio/sfx.ts`, Web Audio) : tir, impact, parade, K.O., caisse, UI. Génériques. | 0 |
| Voix | 252 répliques de l'ancien animateur + 4 combattants (fiche #20 les remplace) | 4,5 Mo |
| Ambiance de salle | aucune | 0 |

Deux défauts à régler quel que soit le style :
1. **Mémoire** : `music.ts` décode chaque piste entière. « Pixel Peeker Polka » dure 200 s : environ 70 Mo en mémoire une fois décodée (stéréo, 48 kHz, flottants). Sur téléphone c'est trop. Règle proposée : boucles de 30 à 60 s, mono pour les couches, jamais de piste de 3 minutes (estimation : 60 s mono = 11 Mo décodés).
2. **Licence** : les 3 pistes exigent des crédits à l'écran. Les remplacer par du CC0 ou du domaine public supprime l'obligation (l'écran Crédits reste possible par courtoisie).

## 2. Les directions (9, dont 3 hors réflexe)

Écoute sur la planche. Les 7 premières ont des extraits réels.

| # | Direction | Idée | Où elle sert | Limite |
|---|---|---|---|---|
| D1 | **L'orgue de la salle** | Orgue de cinéma / de patinoire, kitsch municipal | Menu, route | Disque de 1925 bruité, aucun orgue CC0 propre trouvé |
| D2 | **La fanfare du lycée** | Pep band, cuivres, caisse claire (Sousa, US Navy Band) | Combat ch.1 (gymnase), entrée de Big Bill | Sérieux : il faut le taquiner |
| D3 | **Le violon de comté** | Violon seul 1922-1924 (Cripple Creek, Ragtime Annie) | Menu, route, ch.2 | Pas de boucle propre : à refaire en boucles |
| D4 | **La télé locale** | Synthés 80s, bagarre de bar néon, ton « grand show télé » | Combat, annonce de Nigel | Pas de jingle sportif trouvé ; sonne outrun (cliché de jeu) |
| D5 | **La polka du banquet** | Concertina 1923-1924, mariage de port | Ch.2 (salle des fêtes), victoire | Concertina, pas accordéon ; disques bruités |
| D6 | **L'attente de Nigel** | Bossa d'ascenseur / répondeur, tout le contraire du show | Route, coffres, pause : le décalage fait la blague | Sonne « tracker » |
| D7 | **La cave** | Dub, basse lourde, presque sans mélodie | Combat clandestin ch.2, boss de fin | Dub techno plutôt que garage |
| D8 | **La sono de la salle** *(hors réflexe)* | Pas de « musique de jeu » : la musique sort de la sono de Nigel (radio, cassette), filtrée comme dans une grande salle, qui coupe net au larsen du micro ; le rythme, c'est la foule de 14 qui tape des pieds sur les gradins | Les deux arènes | Peu de mélodie : à tester que ça tient 2 minutes de combat |
| D9 | **L'orchestre d'objets** *(hors réflexe)* | Le groove est fait des sons des objets de la salle (casserole, agrafeuse, table pliante, claquements). **Chaque arme ramassée ajoute sa couche au rythme** : ramasser = jouer un instrument | Combat, partout | Coûte plus de production ; à prototyper |
| D10 | **Musique générée par code** *(hors réflexe)* | Orgue et fanfare synthétisés en direct dans le jeu, notes pilotées par l'état du combat | Partout | Poids 0 mais rendu « jouet » ; ne se fait pas écouter ici |

Ma recommandation : **un style par lieu, relié par un traitement commun.**
- Menu et route : D3 (violon de comté), chaleureux, peu cher.
- Combat ch.1 gymnase : D2 (fanfare), avec le traitement D8 (sonorisé comme une grande salle, larsen).
- Combat ch.2 cave : D7 (basse sourde), la rupture voulue avec le gymnase.
- Dans tous les combats : D9, chaque arme ramassée ajoute une couche au rythme.
- Écartées : D4 (cliché), D10 (rendu trop « jouet »). D1, D5, D6 : à garder en banque, pas dans la v1.

Option la plus forte que j'écarte : **un seul style partout (D3 violon)**, plus cohérent et moins cher, mais qui perd la rupture gymnase/cave qu'Adem a voulue pour les arènes (fiche #13).

## 3. D'où viennent les fichiers

| Voie | Licence | Coût | Avantage | Risque |
|---|---|---|---|---|
| CC0 (OpenGameArt, Freesound, Kenney, FMA) | aucune obligation | 0 | sûr, retouchable | choix limité, qualité inégale |
| Domaine public (78 tours 1922-1925 archive.org, US Navy Band) | aucune obligation | 0 | son d'époque rare, authentique | bruit de surface ; les 78 tours de 1925 ne sont dans le domaine public américain que depuis le 1er janv. 2026, la preuve repose sur la date ; le « Public Domain Mark » est posé par l'internaute qui a mis en ligne, pas par l'ayant droit ; le Navy Band est solide (œuvre du gouvernement US, 17 U.S.C. 105) |
| CC-BY (Kevin MacLeod…) | crédit obligatoire à l'écran | 0 | beaucoup de choix | écran Crédits à tenir à jour, 13+ OK |
| Production par nous (re-jouer, boucler, mixer des extraits ; enregistrer nos objets au téléphone) | à nous | du temps | identité unique, boucles propres | travail |
| Compositeur ou banque payante | contrat | argent | qualité | **jamais sans l'accord d'Adem** |

Les extraits sont des fenêtres de 15 à 20 s : pour livrer, il faudra **des boucles propres** (couper sur la mesure, enchaîner). C'est faisable avec ffmpeg et des points de bouclage choisis à l'oreille ; on ne peut pas le faire correctement avant de savoir quelles directions Adem garde.

## 4. Poids pour le mobile (estimation, à mesurer)

| Pièce | Hypothèse | Poids |
|---|---|---|
| Menu / route | 1 boucle 45 s stéréo 96 kb/s | 0,5 Mo |
| Combat gymnase | 3 couches mono 45 s à 64 kb/s | 1,1 Mo |
| Combat cave | idem | 1,1 Mo |
| Boss ×2 | 3 couches, 45 s | 2,2 Mo |
| Jingles victoire/défaite, accroches | 6 × 3 s | 0,2 Mo |
| Ambiances ×2 | 2 × 30 s mono | 0,6 Mo |
| Signature des ~30 objets | 30 × 2 sons × 8 Ko | 0,5 Mo |
| Foule, cloche, larsen, bois qui craque | ~15 sons | 0,3 Mo |
| **Total musique + sons (sans voix)** | | **≈ 6,5 Mo** |

Plus que les 5,2 Mo actuels de musique, mais avec 4 fois plus de contenu. Le jeu pèse 49 Mo (bible 6.4) : l'audio reste sous 15 % et très loin de la limite du Play Store.
Mémoire décodée : à garder sous 40 Mo pour l'audio (boucles ≤ 60 s mono, ambiances ≤ 30 s).

## 5. Comment la musique réagit au combat

Proposition (à valider, rien n'est codé) :
- **Une pulsation commune** (même tempo pour toutes les couches d'un morceau) : on peut empiler sans décalage.
- **Couches** : 1) base (basse ou fond) toujours là ; 2) rythme, qui entre quand la bande est active ; 3) mélodie / cuivres, qui entre quand il reste 1 bot ou quand le boss passe en phase 2 ; couche de tension en phase 3 (sous 25 % de vie du boss, fiche #16).
- **Armes ramassées** (si D9) : chaque objet pris ajoute son groove ; un K.O. le retire.
- **Accroches** (jingles courts, sur le temps) : entrée du boss avec l'affiche, premier K.O. de la bande, parade parfaite, sol qui cède, victoire, défaite.
- **Baisse sous les voix** de Nigel : déjà en place, à garder (`ducking`).
- **Traitement « sono »** (D8) : filtre passe-bas sur la musique quand le combat est loin du micro de Nigel ; larsen sur annonce du boss.
- Hors combat (menu, route) : une boucle, fondu enchaîné, comme aujourd'hui.
Cela touche `src/audio/music.ts` (choix de piste par phase → intensité par état du combat), pas le moteur de combat ni `src/scene/maps/`.

## 6. Crédits à afficher

- CC0 et domaine public : aucune obligation légale. On les liste quand même dans l'écran Crédits des Réglages (bible 4.9) par politesse et pour prouver l'origine.
- CC-BY : obligatoire (titre, auteur, licence, lien). Si on n'en prend aucun, la liste de l'écran devient courte.
- Livrer un fichier `CREDITS.md` + `LICENSES.json` pour chaque fichier audio (URL, preuve, date d'accès).
- Cases Play Store : « Data safety : aucune donnée » inchangé ; rien de plus pour la musique.
- Voix de Nigel (Gradium) : conditions d'usage commercial de Gradium à vérifier dans la fiche #20, pas ici.

## 7. Bruitages et ambiances : ce que les banques libres donnent (44 extraits, 1,25 Mo, tous CC0 prouvés)

Écoute : section « Bruitages et ambiances » de la planche.
- **Trouvé** : hum de néon, chaufferie et goutte (sous-sol), cloche de ring, larsen de micro, applaudissements maigres, huées et « ooh » de petite foule, bois qui craque, impacts par objet (poêle, canard, agrafeuse, bois, coup sourd), sifflet, percussions d'objets (casserole, tambourin, claquement de mains), 4 jingles de victoire / défaite (0,9 à 1,4 s, Kenney).
- **Trouvé à moitié** : ambiance de gymnase (aucune avec foule clairsemée native : 2 mix faits à partir d'un hum de néon + murmure, 1 vrai basket d'entraînement très faible) ; table pliante (aucun son exact en CC0 : chaise pliante / claquement en substitut).
- **Sons faibles à la source** (à remonter au mixage) : impact d'agrafeuse, claquement de mains, claquement de table.
- Ce sont des **aperçus Ogg Freesound** (qualité HQ de l'aperçu), pas les WAV d'origine : suffisant pour choisir, à refaire depuis les originaux pour livrer si le son est retenu.
- **Signature des objets** : les impacts CC0 génériques fonctionnent, mais la voie la plus forte reste **d'enregistrer nos vrais objets au téléphone** (poêle, agrafeuse, canard…), 100 % à nous, sans licence, et cohérent avec « un objet fait ce que dit l'affiche » : le son réel contre le geste cartoon. À décider (question 4).
- Les 3 jingles de fin de combat Kenney (sax, steel drum) sont de courtes phrases : à comparer avec un jingle fait de la fanfare (D2) ou de l'orgue (D1).

## 8. Questions pour Adem

Voir le rapport de session (questions numérotées, options lettrées, recommandation et choix par défaut). Réponses à consigner dans la fiche #21 en anglais, avec une ligne dans `CLAUDE.md`.
