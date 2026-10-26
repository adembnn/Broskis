# Harnais Voodoo-Hack — AI Gaming Hack (Paris)

## Décisions post-hackathon (priment sur tout le reste de ce fichier)
- 2026-10-25 · Hackathon gagné. Objectif : porter BROSKIS sur mobile et le publier sur le Play Store.
- 2026-10-25 · Toutes les fonctionnalités d'IA sont retirées du jeu (scan d'objet, visage, animateur, voix en direct). Une alternative sans IA reste à choisir. Plus d'agent Gemini pour coder : Claude Code et Devin seulement.
- 2026-10-25 · Le jeu n'est pas fini : le finir fait partie du chantier, au même rang que le portage mobile.
- 2026-10-25 · Environ 30 objets 3D, à créer nous-mêmes. Aucune pub ni achat intégré pendant le test Voodoo. Qui publie sur le Play Store (nous ou Voodoo) : pas encore décidé. Promesse « photographie tes objets » : tranchée pendant le brainstorm.
- 2026-10-25 · Conseil de Voodoo : faire des niveaux de difficulté (progression). Le bot a déjà 4 niveaux (`src/gameplay/ai/bot.ts`), aucune progression de niveaux n'existe encore. Adem : « niveaux » = un parcours de niveaux qui s'enchaînent, et il faut un brainstorm de plus pour le rendre vraiment addictif. Références : les jeux qui marchent dans la catégorie de Broskis (pas de préférence personnelle).
- 2026-10-25 · Objectif qualité : un jeu parfait. Tout défaut qui empêche de publier sur le store mobile est noté et corrigé.
- 2026-10-25 · Les 3 concepts du brainstorm (`reports/brainstorm/convergence-3-concepts.md`) sont rejetés : ils sortaient du genre. Broskis reste un **jeu de combat dans une arène**. On peut y mettre plusieurs adversaires à la fois, des boss et toute sorte de features. Le combat actuel est déjà fun : on l'améliore, on ne le remplace pas. Ce qui faisait réagir au hackathon : l'animateur et le combat lui-même.
- 2026-10-25 · Pistes retenues par Adem pour la structure : **tournoi par ligues** (combats qui s'enchaînent, boss en fin de ligue), **vagues** (groupes de bots de plus en plus gros, boss régulier), **armes qui tombent** (un bot K.O. lâche son objet, on le ramasse en plein combat). Écartées : la maison pièce par pièce, les règles imposées par l'animateur, le boss-arène. L'animateur revient sans IA, en répliques enregistrées déclenchées par les événements du combat.
- 2026-10-25 · Adem : chaque défaut trouvé part aussitôt en correction par des agents (un lot par groupe de fichiers disjoints, dans sa copie du dépôt), sans attendre qu'on le redemande. Seuls les défauts qui demandent un choix de design ou de produit attendent sa réponse. Liste des défauts : `reports/R7-defauts-avant-store.md`.
- 2026-10-25 · Commandes tactiles façon Brawl Stars, téléphone en paysage : joystick flottant sous le pouce gauche, gros bouton de tir à droite (maintenir = charger), bouton de saut, bouton de parade qui grossit quand un tir arrive. HUD du combat sur téléphone : 3 maquettes A/B/C, Adem choisit, rien ne se code avant. IA : d'abord désactivée, puis **supprimée** (Adem, même jour : « vzy supprime ») ; les armes et persos prêts à l'emploi de `src/ia/presets.ts` sont déplacés avant. La version du jeu (ligues, vagues, armes qui tombent : `reports/brainstorm-arene/`) n'est pas tranchée : à rediscuter avec Adem.
- 2026-10-25 · Dans l'arène : **toi contre une petite bande de bots en même temps**, et **des duels avec des boss marquants**. Il faut donc que le moteur gère plus de 2 combattants (aujourd'hui `PlayerId = 0 | 1`). Écran d'accueil : façon Clash Royale mais en paysage, un gros bouton JOUER, le parcours déjà fait visible, et la suite en partie cachée. Recherches sur le game design de ces jeux : `reports/R8` à `R10`.
- 2026-10-25 · Base de discussion de la version du jeu acceptée par Adem (pas encore figée) :
  - premier lancement directement en combat ;
  - accueil en paysage avec un gros JOUER et un parcours visible (forme encore à choisir) ;
  - chapitres de 4 niveaux contre une bande de 3 bots, puis 1 boss annoncé par une affiche ;
  - armes qui tombent au K.O. ;
  - l'arme du boss gagnée ;
  - arme suivante grisée et coffre à ouverture différée.

  Les bots **peuvent se blesser entre eux** (un tir renvoyé touche un autre bot). Un boss est **un type à part** (ses attaques, ses phases). La refonte N combattants (`reports/R11`) attend que la version soit figée.
- 2026-10-25 · Réponses d'Adem à R12 :
  - promesse photo **abandonnée** : un catalogue de 30 objets ;
  - test Voodoo : **2 chapitres** (4 bandes + 1 boss chacun, soit 10 combats) ;
  - **une nouvelle arène par chapitre** ;
  - boss = entité dédiée, avec ses attaques et ses phases ;
  - **une monnaie et la fusion des doublons** ;
  - public déclaré **13 ans et plus**.

  HUD de combat : la maquette A (Brawl Stars) lui plaît, mais le groupe de boutons du pouce droit n'est pas compris : à clarifier par une maquette annotée. Toute proposition de design se fait en **maquettes visuelles**, jamais en texte.
- 2026-10-25 · Accueil : **la route** (maquette `reports/maquettes-accueil/A`). HUD : **A3** (Adem, même jour, après la planche `reports/maquettes-hud/planche-A2-A3.png`) : liste d'armes nommée en haut à droite, BRO en anneau qui se remplit. Limites à régler au code : 3 lignes au plus (une 4ᵉ toucherait BLOCK), donc une règle de sortie quand on ramasse une arme ; la barre d'un boss ne doit pas être poussée par la liste. Boutons et armes : **style e, les stickers vinyle épais** (`reports/boutons-hud/`), à itérer ; leçons des HUD de référence dans `reports/references-hud/lecons.md` (pas de nom sous les boutons, repos translucide, seul ce qui est prêt s'allume, l'arme montre l'objet). Monde : **A · Tuesday Night Territory** (tournée de catch de province, `reports/bible/02-lore-A.md`) **et B · Behind** (jouets perdus, `02-lore-B.md`) explorés en parallèle, Adem aimant les deux ; Adem veut **explorer plein de types de ring** et refuse une expérience statique ; il veut qu'on **envisage tout et qu'on cadre comme il faut** avant de figer (cadrage : `reports/cadrage/`). Pas de brief Voodoo ni de date : aller le plus vite possible sans sacrifier la qualité. Équipe : Adem seul avec les agents. Les références de jeux, c'est à nous de les chercher. **Dans ce dépôt, plus de probabilité « qu'un autre LLM propose l'idée »** sur les idées et les options (Adem : « t'es pas obligé de raisonner avec les % de LLM ») : la règle globale ne s'applique pas ici. Monnaie : **attend le lore** (Adem : « il faut d'abord qu'on fasse le lore du jeu »). Monnaie : à proposer en maquettes. **Tout est à réinventer** (arènes, persos, bots, boss, armes, univers) : les 3 arènes et les 4 persos actuels ne sont pas acquis, donc on n'optimise plus le contenu existant (par exemple le chargement des maps actuelles). « Il faut penser à tout » : chaque partie du jeu passe par la bible (`reports/bible/`) et ses maquettes avant d'être codée.
- 2026-10-25 · Univers : **on garde l'univers cartoon actuel de Broskis**, on l'affine, on le précise et on le polit (pas de table rase visuelle). Ton : celui de Broskis, à préciser par un brainstorm. Les planches d'univers passeront par un **générateur d'images payant** (accord d'Adem ; le fournisseur reste à choisir avec lui).
- 2026-10-25 · Méthode : on adopte les skills de Matt Pocock, fusionnés avec la méthode d'Adem (parcours dans « Agent skills », en bas). Fiches dans les **GitHub Issues publiques** (Adem : dépôt public, « pas grave ») ; **Vitest** pour tester la logique du jeu (le visuel reste jugé sur captures) ; glossaire, ADR et fiches **en anglais** ; la liste R7 migre en fiches GitHub triées par `/triage`.
- 2026-10-25 · Carte wayfinder **#1** (« Wayfinder: BROSKIS v1 ready to submit to Google Play ») : destination = une seule spec v1 (version du test Voodoo, 2 chapitres) qui, construite, rend le jeu **prêt à soumettre** sous notre propre compte Play. Hors carte : le compte Play Console et le test fermé (gérés par Adem en interne, fiches #5, #7 et #25 supprimées), Voodoo (contrat, SDK), écran scindé sur mobile, pubs et achats. Pas de téléphone Android de référence : on mesure sans. Les corrections R7 sans choix de design restent hors carte. Vocabulaire : `GLOSSARY.md`.
- 2026-10-25 · Monde : **A · Tuesday Night Territory** (fiche #2, B écarté). Le joueur est un jobber payé pour perdre qui gagne. Nigel (promoteur, annonceur, imprimeur) organise des soirées officielles **et des combats clandestins** ; **le ring n'est pas obligatoire** : l'originalité des lieux prime. Les détails (bandes, boss, arènes, persos, monnaie, Nigel) se fixent dans leurs fiches, avec le lore A comme point de départ.
- 2026-10-25 · Moveset v1 (fiche #3) : ni esquive ni prise ; bousculade quand aucune arme n'est prête ; BRO SMASH = tir chargé à fond jauge pleine, **pas de bouton BRO** ; ciblage « le bot vers lequel tu cours » provisoire jusqu'à la maquette #26.
- 2026-10-25 · Ciblage contre une bande (fiche #26, prototype sur la branche `proto/ciblage-bande`) : **A « vers qui tu cours »** retenu (bascule seulement vers un bot dans un cône de ±30° du joystick poussé franchement, tenu 0,25 s ; tourner autour de sa cible ne la change pas ; cible figée pendant la charge) **+ toucher un ennemi à l'écran le cible aussitôt** (même pendant une charge) ; la cible touchée **n'est pas collante** : courir vers un autre bot peut la remplacer (une seule règle).
- 2026-10-26 · Tutoriel du premier lancement (fiche #19, planche `reports/tuto/planche-A.png` sur la branche `proto/tuto-premier-combat`) : **les boutons arrivent un par un**, sans aucun texte. Au début, seul le joystick ; FIRE apparaît quand une arme tombe devant toi (maintenir = charger), BLOCK au ralenti au premier tir qui arrive, JUMP quand le sol s'effondre, l'icône de ramassage au premier K.O. ; chaque bouton reste ensuite. Premier combat contre **un seul adversaire**, puis la bande arrive à la fin ; le toucher pour cibler s'apprend au **premier combat contre la bande**. Écartés : les pancartes des fans de Nigel, le combat arrangé.
- 2026-10-25 · HUD de combat (fiche #4, planche `reports/boutons-hud/planche-e1-final.png`) : stickers **e1** ; liste d'armes **objets seuls**, l'arme en main plus grande cerclée de rouge, le nom ne s'affiche qu'une seconde au ramassage ; une arme ramassée **remplace celle en main** (3 lignes au plus) ; ramassage **volontaire** (l'icône s'allume au-dessus de FIRE, un appui la prend) ; barre du boss **en haut au centre**, liste compacte en duel de boss. Le bouton BRO de la planche disparaît (fiche #3).
- 2026-10-25 · **Chaque commit est poussé aussitôt** (Adem : « il faut que tu push tes commits, et que toutes les sessions fassent pareil ») : `git fetch` puis `git pull --rebase` si `origin/main` a bougé, puis `git push origin main`. Jamais de force-push. Une session ne se termine pas avec des commits non poussés.
- 2026-10-25 · **Réserver une fiche avant d'y toucher** (des sessions travaillaient sur la même fiche sans le savoir) : étiquette `in-progress` + commentaire « Claimed by … » (outil, worktree, branche), et on la retire en fermant ou en abandonnant. Une fiche `in-progress` ne se prend pas. L'assignation seule ne compte pas : toutes les sessions partagent le compte `adembnn`. Protocole : `docs/agents/issue-tracker.md`, « Claiming a ticket ».
- 2026-10-25 · Données (fiche #8) : **la v1 n'envoie rien** (aucun SDK, aucun appel réseau) ; les plantages se lisent dans Android vitals ; Data safety « aucune donnée collectée ». Performance : **aucune location de téléphones** (ni Firebase, ni ferme payante) ; on mesure sur des **téléphones simulés** sur le PC. Téléphone de référence : **Galaxy A55** (Adem : « les gens ont des bons téléphones », pas d'entrée de gamme) ; outil `node tools/perf/telephone.mjs` (fiche #27).
- 2026-10-25 · Ton (fiche #10) : Nigel annonce chaque combat comme un grand show télé devant 14 personnes ; le fond comique = la tournée fauchée, ses faux savoirs sur les objets, la fierté du « booked to lose ». Taquin mais sûr pour 13+ : ni physique, ni gros mots, **ni alcool ni tabac** (le cendrier sort des objets). 4 mots de catch au plus ; noms plausibles de petite ville. Écrans : titres = affiches de Nigel qui portent la blague, boutons clairs ; **le design de ces écrans est à refaire** (maquette de question `reports/maquettes-ton/q2.png`). Nigel appelle le joueur « kid », nom mal écrit « BROSKY » au début. Voix de Nigel générée **avec Gradium** (crédits d'Adem), une fois, livrée en fichiers audio ; aucune génération payante sans son feu vert.
- 2026-10-26 · Arènes (fiche #13, planches de concept sur la branche `proto/arenes-v1`) : **une map ne finit pas en lambeaux** (Adem : « sinon c'est injouable », les planches qui s'effondraient étaient un concept de démo). Une vraie map garde sa forme jouable du début à la fin ; ce sont **des éléments du décor qui bougent, se cassent et reviennent**, pas la map qui est détruite. Chapitre 1 = soirée officielle avec ring, chapitre 2 = combat clandestin sans ring (Adem). **On met K.O. par les coups**, plus par la chute hors de la map : le décor n'est qu'un piège en plus (règle de K.O. à trancher dans sa fiche). **Ce qui casse reste cassé jusqu'à la fin du combat** ; la map est neuve au combat suivant. Assez d'images : on construit **de vraies maps dans le moteur**, en commençant par le gymnase de Millbrook (`?map=gym`). Premier gymnase (boîtes codées à la main, ring 7 m) **rejeté** (Adem : « ultra moche, à refaire ») : les maps se **modélisent dans Blender** (piloté en direct par MCP) avec des objets CC0 (Poly Haven, Poly Pizza), exportées en `.glb`, puis animées dans le jeu ; un rendu fixe validé par Adem avant toute intégration. **Ring de 16 m de côté.** **Tout objet du décor a une physique** (Adem : « ultra important ») : corps Rapier, ça tombe, ça roule, ça casse. Références : Party Animals, Fall Guys, Gang Beasts (+ d'autres à chercher).
- 2026-10-26 · Nom (fiche #11) : **on garde BROSKIS** (le cri de Nigel « LADIES AND BROSKIS! ») ; titre du store **« BROSKIS » seul** ; promesse **« You were booked to lose. Will you? »**. Recherche de marque dans la classe des jeux à faire avant la sortie.
- 2026-10-26 · Héros (fiche #12, planche `reports/planches-heros/planche-heros.png`) : **un seul héros, The Local Kid** (A The Replacement et C The Nightly Gimmick écartés) : ado du coin en sweat rouge, masque de catch en papier imprimé chez Nigel ; ses tenues = le merch bricolé de l'imprimerie, qui garde toujours le sweat rouge ou le masque. **Fille ou garçon au choix du joueur.** Restent ouverts : comment construire ce choix (un corps commun ou deux), le nombre de tenues en v1 et comment on les gagne (fiche #17).
- 2026-10-26 · Bots des bandes (fiche #14) : **3 types, Charger / Shooter / Heavy** (rapide et léger qui fonce en ligne droite et peut tomber seul ; fragile qui tire de loin après une ligne rouge de 0,4 s ; lent et lourd au bouclier qui protège le Shooter). **Une arme visible par bot, celle qu'il lâche au K.O.** Règles R9 en v1 (2 attaquants max, un signal à la fois). Pas d'attaque volontaire entre bots (mêlée générale : idée v2). Comportement fixe, costume de la salle. **Signe = l'arme tenue en grand + des proportions de corps par type** (petit / grand et fin / massif). Les maquettes `reports/maquettes-bots/` sont **de principe : tout le visuel est à refaire** (Adem). Toute maquette de principe porte désormais la mention « rien de visuel n'est retenu ».
- Rapports de recherche du portage : `reports/R1` à `R5`.

## Le jeu : BROSKIS (plan complet : `plan/README.md`, lots : `plan/lots/`, suivi : `plan/SUIVI.md`)
- Concept en une phrase : « You were booked to lose. Will you? » (promesse du store depuis la fiche #11 ; avant : « Knock your bro off the map. »). Duels 3D cartoon en temps réel contre un bot (4 niveaux) ou à 2 en écran scindé (P1 gauche, P2 droite), sur des maps qui s'effondrent (façon Smash), commentés par un animateur de ring aux répliques enregistrées. Armes, persos et arènes viennent du catalogue `src/gameplay/catalogue/`. Référence depuis le pivot de 15h25 : `plan/PIVOT-TEMPS-REEL.md`.
- Boucle de jeu (10 s) : on court autour de l'adversaire (visée verrouillée) → on tire ou charge une de ses 3 armes-objets dès qu'elle est rechargée → on bloque ou on pare (moins de 150 ms avant l'impact) quand l'anneau se referme → impact, décor qui réagit, réplique vocale de l'animateur.
- Touches (réglables dans Settings, manettes acceptées) : P1 ZQSD, ESPACE saut ×2, F tir (maintenir = charger), G bloquer/parer, 1-2-3 armes · P2 flèches, MAJ DROITE, L, K, 8-9-0.
- Plus aucune IA dans le jeu (supprimée le 2026-10-25, voir « Décisions post-hackathon ») : aucun appel réseau, ni caméra, ni micro. Le skill `ia-en-jeu` ne s'applique plus.
- Tout le texte du jeu est en **anglais**. Sous-agents : Sonnet (effort medium) par défaut, Opus seulement pour le design et le game design.

Stack : jeu web 3D (Three.js + Vite + TypeScript + Rapier), site statique sans serveur.

## La seule question qui compte
« Est-ce que ça rend les 2 minutes de démo plus belles ou plus surprenantes ? » Si non → on ne le fait pas.

## Règles (non négociables)
1. **Parcours de démo d'abord.** `demo/SCRIPT.md` est écrit avant midi. Chaque tâche sert une seconde de ce script. Hors script = brut autorisé, jamais montré.
2. **Beauté mesurée, pas déclarée.** Rien n'est « fini » sans capture d'écran regardée (`node tools/capture.mjs`). Jamais « c'est fait » sans avoir vu le jeu tourner.
3. **Zéro AI slop.** Skill `anti-slop`. Le premier réflexe est presque toujours le mauvais.
4. **Tokens avant écrans.** Couleurs, lumières, typos, durées vivent dans `src/art/tokens.js`. Aucune valeur visuelle écrite en dur ailleurs.
5. **Supprimer avant d'ajouter.** Chaque élément doit justifier sa présence.
6. **Le code arbitre.** Le code décide des dégâts et de la victoire (règle héritée du hackathon, où l'IA ne faisait que proposer des paramètres).
7. **Le jeu tourne toujours.** Un build cassé bloque la fin de la réponse (hook automatique, une relance maximum : si ça reste cassé, le dire à l'humain). Rien de cassé ne reste 20 min.
8. **Expliquer en français clair.** Tout terme technique est défini à sa première apparition. Donner un point d'avancement en 2 lignes toutes les 5–10 min.
9. **Écran scindé : chaque vue reste toujours sur son joueur** (gauche = P1, droite = P2) ; aucune bascule de point de vue ni mouvement de caméra partagé (règle d'Adem).

## Boucle de travail
construire → `npm run verifier` (toujours) → `playtesteur` si le gameplay a changé · `auditeur-juice` si c'est une nouvelle action · `directeur-artistique` si c'est visuel, une animation ou une map · `critique-perf` si le rendu, les maps, les effets ou le HUD ont changé · `equilibreur` si le réglage des armes ou des dégâts a changé · `relecteur` pour relire un lot face à sa consigne.
Agents : la source est `.claude/agents/` ; après toute modification, `node tools/harnais/sync-agents.mjs` régénère la copie `.devin/agents/` lue par Devin (`npm run harnais` échoue si elle est en retard).

## Code
- `window.gameState` (état du jeu en JSON) et `window.gameHooks` (fonctions pour piloter le jeu par script) sont OBLIGATOIRES : les agents testent par là, pas en devinant des clics. Hooks temps réel (`src/core/types.ts`) : `startMatch({ split: true })`, `input(player, action, down)` (actions `up` `down` `left` `right` `jump` `weapon1-3` `fire` `parry`), `setSeed(n)`, `forcerVictoire(p)`, `grabCrate()`. `move`, `jump`, `fire`, `parry`… sont des raccourcis hérités du tour par tour (P1 seulement).
- **Tester uniquement la dernière version** (règle d'Adem, 16h18) : avant tout test ou capture, `git rebase main` (ou partir de main à jour) et relancer son Vite ; un match se lance par `startMatch({ split: true })` et on vérifie `gameState.phase === 'fight'`. Tout test encore en tour par tour (phases `turn-intro`/`move`/`aim`) est faux : l'arrêter. Arrêter ses propres serveurs de test quand on a fini (seulement le PID qu'on a lancé).
- `?demo=1` dans l'URL = mode démo : graine aléatoire fixe.
- Découpage pour éviter les conflits : personne A → `src/gameplay/`, `src/ui/` · personne B → `src/scene/`, `src/art/`, `src/audio/`. Le fichier d'entrée (`src/main.*`) ne fait qu'assembler.
- Pack externe threejs-game-skills : le dépôt actuel EST déjà la base du jeu (`package.json`, `tsconfig.json` présents). Son script `create_threejs_game.py` est **interdit** : il écrase `package.json` et `tsconfig.json`, donc le projet existant. Ne jamais le lancer, même « juste pour voir ». Ce qui reste utile du pack est archivé en lecture seule dans `reference/threejs-game-skills/` ; seuls `threejs-debug-profiler` et `threejs-game-ui-designer` restent des skills actifs dans `.claude/skills/`.
- Modèles fournis : `demo/SCRIPT.md` (script de démo) et `src/art/tokens.js` (tokens à remplir par le directeur artistique).
- Une seule personne installe les paquets npm, pour éviter les conflits sur `package-lock.json`.

## Quel skill pour quelle tâche
- Scène (3D, lumière, matériaux, post-traitement) → skill `rendu-premium`.
- Action jouable (impact, retour, caméra) → skills `game-feel` + `son`.
- Animateur et voix : répliques enregistrées (`src/audio/barks.ts`, `public/assets/voices/manifest.json`). Le skill `ia-en-jeu` ne s'applique plus.
- Git (commits, branches, conflits) → skill `discipline-code`.

## Agent skills

### Issue tracker

Les tâches vivent dans les GitHub Issues de adembnn/Broskis (CLI `gh`). See `docs/agents/issue-tracker.md`. **Avant de travailler sur une fiche : la réserver** (étiquette `in-progress` + commentaire « Claimed by », section « Claiming a ticket ») ; ne jamais prendre une fiche déjà `in-progress`.

### Triage labels

Les 5 étiquettes par défaut : needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context : un `GLOSSARY.md` et `docs/adr/` à la racine. See `docs/agents/domain.md`. Glossaire, ADR et fiches GitHub s'écrivent **en anglais** ; les échanges avec Adem restent en français.

### Parcours (méthode d'Adem + skills de Matt Pocock)

- **Question de design ou de produit encore floue** → `/wayfinder` (une carte et des fiches de décision) ; maquettes via `/prototype` + skills de design. Une décision difficile à défaire devient un ADR, avec une ligne courte dans « Décisions post-hackathon ».
- **Décision figée** → `/to-spec` puis `/to-tickets`. Chaque fiche porte le plan de 4 lignes d'Adem : livrable, commande qui prouve, hors périmètre, questions pour Adem.
- **Construire** → `/implement` (une fiche) ou `/implement-spec` (plusieurs fiches en parallèle, un worktree par fiche). `/tdd` avec Vitest pour la logique ; `npm run verifier` bloque toute fusion.
- **Relire** → `/code-review`, puis les agents critiques de la « Boucle de travail », puis vérification à l'écran dans un vrai navigateur.
- **Défaut trouvé** → fiche GitHub `needs-triage`, puis `/triage`. Bug tenace → `/diagnosing-bugs`. Lot qui a dérapé → `/retro`.
- Une petite tâche hors parcours garde le plan de 4 lignes. La todo list reste le suivi en direct.
