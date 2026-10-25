# R7 · Défauts avant le Play Store (campagne de jeu du 2026-10-25)

Décision débloquée : quels lots ouvrir pour finir le jeu avant la publication Android, et dans quel ordre.
Méthode : 5 rôles joués par script dans Chromium, Pixel 7 émulé (915×412 paysage, tactile), plus 640×360, 1280×800 et 412×915. Le rôle fluidité a joué aussi avec un processeur ralenti 4 fois. Preuves brutes dans `reports/playtest/<rôle>/` (hors git) ; scripts dans `tools/playtest/`. Aucune clé IA : les échecs IA sont attendus.
Limite majeure : la carte graphique du PC n'est pas bridée. Toute mesure d'images par seconde est optimiste par rapport à un vrai téléphone, et aucun test n'a encore été fait sur un appareil réel.

Classement : **B** bloque la publication · **G** gênant · **D** détail. « Hyp. » = non prouvé par la campagne.

## Jouer au doigt
| # | | Défaut | Preuve | Cause |
|---|---|---|---|---|
| 1 | B | Aucune commande tactile en combat : on arrive au combat et on ne peut rien faire | recherche `touchstart|pointerdown|touchmove` dans `src/` : seul le déblocage audio | `src/gameplay/controls.ts:102-118`, `src/core/input.ts:24-30` |
| 2 | B | Choix du perso : le bouton « Ready to fight! » est hors de l'écran en 412 px de haut ; le parcours au doigt s'arrête là | `nouveau-joueur/tactile-02-fighter-select.png`, `resume.json` (tap impossible) | mise en page `src/ui/screenFighters.ts` non adaptée à une hauteur de 412 px |
| 3 | B | PLAY, le bouton principal, lance « 2 players · 1 keyboard · split screen » | `image/915x412-titre.png` | `src/ui/screenTitle.ts:43-44`, `src/ui/index.ts:89` |
| 4 | G | L'aide en combat ne montre que des touches clavier (WASD, SPACE, F, G, H) et se replie par la touche H | `image/915x412-combat-debut.png` | `src/ui/help.ts:14,105-111` |
| 5 | G | Réglages : uniquement P1/P2 au clavier, liste coupée en bas sans défilement visible | `image/915x412-reglages.png` | `src/ui/settings.ts` |
| 6 | G | Aucun bouton pause ni quitter en combat (ÉCHAP seulement) | code | `src/ui/settings.ts:117-122` |
| 7 | G | Le jeu ne se met pas en pause quand l'appli passe en arrière-plan (+1,34 s de jeu pendant 1,5 s cachée) | `conformite-store/resume.json` | aucun écouteur `visibilitychange` sur la boucle |

## Lisibilité sur téléphone
| # | | Défaut | Preuve | Cause |
|---|---|---|---|---|
| 8 | B | Le HUD (affichage par-dessus le jeu) cache environ 40 % de l'arène et le perso du joueur en paysage | `image/915x412-combat-debut.png` | aide + cartes d'armes + plaques en bas d'écran |
| 9 | G | Noms d'armes coupés au milieu du mot (« TOY BLASTE / R ») | `image/915x412-combat-debut.png`, `640x360-combat-parade.png` | cartes d'armes trop étroites |
| 10 | G | En 640×360, la 3e carte d'arme passe sous la plaque de l'adversaire | `image/640x360-combat-parade.png` | HUD sans adaptation aux petits écrans |
| 11 | G | 635 débordements de texte relevés, surtout le titre, les cartes d'armes et les plaques | `image/resume.json` (`debordements`) | styles HUD |
| 12 | G | Écran « Weapon Check » : cartes d'environ 58 px de large | calcul sur `src/ui/stylesLux.ts:75` ; hyp. (écran non capturé) | formule `calc((100vh - 330px)*5/7)` |
| 13 | D | Pas de `viewport-fit=cover` ni de marge `safe-area` : le HUD peut passer sous l'encoche (hyp.) | `index.html:6`, 0 `safe-area` dans `src/` | |
| 14 | D | Les tuiles de choix sont des `<div>` : rien n'indique qu'il faut les toucher | `src/ui/screenFighters.ts:73-85`, `screenMap.ts:10-31` | |

## Parcours et rythme
| # | | Défaut | Preuve | Cause |
|---|---|---|---|---|
| 15 | B | Premier combat trop long pour le test Voodoo : 112 s en Facile, de 83 à 105 s aux autres niveaux, pour moins de 60 s visées | `nouveau-joueur/resume.json` | 2 vies, horloge de 3 min (`tuning.ts:9`) |
| 16 | G | Après une défaite en Difficile, aucun bouton Revanche visible | `nouveau-joueur/resume.json` (« aucun bouton rematch visible ») | écran de fin, `src/ui/` (à localiser) |
| 17 | G | Après plusieurs matchs, le retour au menu a demandé un rechargement de page dans 3 cas sur 4 | `nouveau-joueur/resume.json` (`retourMenu: page rechargée`) | à localiser (hyp. : bouton non trouvé par le script) |
| 18 | G | Un joueur qui tape au hasard perd en 32 à 57 s contre le bot Moyen : courbe de difficulté à régler pour le parcours de ligues | `casseur/resume.json` | `src/gameplay/ai/levels.ts` |

## Fluidité, chargement, poids
| # | | Défaut | Preuve | Cause |
|---|---|---|---|---|
| 19 | B | Saccades : processeur ralenti 4 fois, 1 % des images les plus lentes à 6,6 i/s, pire image à 983 ms, 41 tâches de plus de 50 ms par match (Archipel) | `fluidite/resume.json` | exception Rapier et déchets mémoire, `src/gameplay/character.ts:115` → `arena.ts:32-35` (diagnostic LPERF non corrigé) |
| 20 | B | Poids d'environ 118 à 130 Mo, pour 40 à 80 Mo visés (R1) | `fluidite/resume.json` (`tailles`) | voir 21 à 23 |
| 21 | B | 260 voix en WAV non compressé : 63,5 Mo | idem | `public/assets/voices/**` ; passer en Opus/OGG |
| 22 | B | Packs 3D Kenney embarqués entiers : 788 fichiers, 22,3 Mo, dont environ 40 servent | idem | `public/assets/packs/` ; `src/scene/maps/assets.ts`, `dressing.ts` |
| 23 | G | Rapier encodé en base64 dans le JS : 4,3 Mo sur 5,6 Mo, décodé à chaque lancement | idem | `src/core/physics.ts:11` (`rapier3d-compat`) |
| 24 | G | Qualité par défaut sur Adreno/Mali = `moyen`, ombres activées, jusqu'à 123 appels de dessin par image en cuisine | `fluidite/resume.json` (`drawCalls`) | `src/core/quality.ts:76` ; R1 demande `bas` |
| 25 | G | Prêt en 3,9 s et premier combat en 8,3 s avec le processeur ralenti | `fluidite/resume.json` | Rapier base64, 5,6 Mo de JS, construction de la map |
| 26 | D | Shaders encore compilés en combat (avertissements `WebGLProgram`) | `*/console.txt` | `src/scene/maps/materials.ts:34-54` |
| 27 | D | `bufferCache` des voix jamais vidé (hyp. : la mémoire monte avec les répliques) | code | `src/audio/barks.ts:360-367` |
| 28 | D | Un pack d'animation est chargé deux fois | code | `pack.ts:87` et `fighters/loader.ts:37` |

## Hors ligne, store, IA à retirer
| # | | Défaut | Preuve | Cause |
|---|---|---|---|---|
| 29 | B | Promesse de l'écran titre « Snap any real object » et 411 lignes d'interface qui parlent de photo, caméra, scan, Gemini ou voix | `image/915x412-titre.png`, `conformite-store/resume.json` | `src/ui/` (capture, forge, headForge, scandex…) |
| 30 | B | Appels `/api/tts` et `/api/ai-move` qui échouent en boucle (HTTP 500) ; il n'y aura aucun serveur dans l'APK | `*/console.txt` | `src/gameplay/ai/strategist.ts:152`, `src/audio/` |
| 31 | B | Tuiles « Snap yourself », « Snap a real object », « Use my voice » qui demandent la caméra ou le micro | `nouveau-joueur/tactile-02-fighter-select.png` | `screenFighters.ts:170,396`, `screenArsenal.ts:132` |
| 32 | G | Polices Google chargées par internet : hors ligne, le texte retombe en police système | code | `src/ui/theme.ts:51-66` |
| 33 | G | Le dossier `public/` embarque des fichiers d'IA et de démo (`presets/`, `demo-cache/`, `test/stickers/`) | `fluidite/resume.json` | build qui copie tout `public/` |
| 34 | G | Une erreur affiche la pile technique brute « Game error: … » par-dessus le jeu | code | `src/main.ts:27-34` |
| 35 | D | Sans WebGL2, erreur brute au démarrage au lieu d'un message (environ 3 % des Android selon R1) | code | `src/core/ctx.ts:38` |
| 36 | D | `THREE.Clock` obsolète (avertissement console) | `*/console.txt` | |

Le test hors ligne dans le navigateur (rechargement de page sans réseau, donc jeu jamais prêt) n'est pas représentatif d'une appli Capacitor, qui embarque ses fichiers. Les vrais risques hors ligne sont les défauts 30 et 32.

## Suivi des corrections (2026-10-25)
- **Fusionnés sur main :**
  - le lot poids corrige 20 à 22 (124 → 49 Mo) ;
  - le lot robustesse corrige 7, 13, 24, 32, 34 et 35 ;
  - le lot saccades corrige en partie 19 : plus aucune exception Rapier, et les tâches longues passent de 103 à 30, mais la pire image ne baisse pas ;
  - le lot arènes : le tremplin grille-pain atteint enfin sa planche ;
  - `7e33e6e` corrige 28 et 36 ;
  - `d8af529` (IA supprimée) corrige 29, 30, 31 et 33.
- **26 reclassé :** aucune compilation de shader pendant le combat ; le seul avertissement est PMREMGGXConvolution sur l'écran titre, sans gravité.
- **Galion et cuisine :** un script déterministe (`tools/playtest/collisions.mjs`) fait environ 70 000 essais, sans un seul blocage. Le défaut semble déjà corrigé dans main par des lots du hackathon.
- **Archipel :** en appelant seulement le moteur de déplacement, avec les pieds pile au niveau du dessus, le personnage bute sur les jointures entre dalles (43 cas sur 11 480). En jeu réel, 0 blocage sur 656 essais.
- **En cours :** effets (19, la pire image), tactile (1, 4), sans-IA (2, 3, 16, 17), maquettes du HUD (8 à 11).

## Non reproduits par la campagne
- **Blocage sur le pont du galion et sur la cuisine (R6) :** 3 minutes d'actions aléatoires sur chaque arène, aucun personnage immobile détecté. En cuisine, la détection a pourtant déclenché une capture « immobile » qui a expiré (`casseur/console.txt`). **À rejouer à la main** avant de classer.
- Tremplin grille-pain et « reculer + saut » qui traverse les plateformes : connus par `plan/rendus/RTFIX.md`, mais non joués.

## Les trois défauts les plus graves
1. **Aucune commande tactile (1)** : le jeu est injouable sur téléphone.
2. **Un HUD et un parcours pensés pour un PC à deux joueurs (2, 3, 8)** : le bouton principal mène au mode écran coupé, le bouton de validation sort de l'écran, et le HUD cache le combat.
3. **Le poids et les saccades (19 à 22)** : 118 à 130 Mo, et des images figées jusqu'à une seconde, alors que la carte graphique n'était même pas bridée.

Vérifié par la session : captures du titre, du choix du perso, du combat (915×412 et 640×360) et des réglages regardées à l'œil, `resume.json` des rôles nouveau joueur, casseur et store relus, et recherche des écouteurs tactiles dans `src/`.
