# R2 · Commandes tactiles de BROSKIS (recherche du 2026-10-25)

**Décision débloquée** : le schéma tactile du match mobile (1 joueur contre bot). 5 actions : bouger, sauter (×2), tirer/charger, bloquer/parer, choisir parmi 3 armes ; visée déjà verrouillée (`plan/PIVOT-TEMPS-REEL.md` l.4-9).

## État du code
- Rien de tactile : `src/core/input.ts` ne gère que le clavier (l.6, 24-30).
- Point d'entrée prêt : `gameHooks.input(player, action, down)` (`src/core/types.ts` l.206, 228-229). Un schéma tactile traduit des gestes en ces actions.
- À vérifier dans `src/gameplay/controls.ts` : le déplacement accepte-t-il un vecteur, ou seulement 4 directions ?
- Parade parfaite : moins de 150 ms avant l'impact, annoncée par l'anneau `projectile:incoming` 400 ms avant (PIVOT l.43). L'action la plus sensible à la latence.

## 1. Ce que font les jeux à succès

| Jeu | Schéma | Leçon |
|---|---|---|
| Brawl Stars | Stick à gauche + 3 boutons à droite ; toucher = tir visé automatiquement, maintenir-glisser = visée précise, relâcher = tir (keymap.io, consulté le 25/10/2026) | Deux niveaux de maîtrise sur un seul bouton ; passé au paysage pour jouer à deux pouces (GDC Supercell 2019) |
| Brawlhalla mobile | Croix + 5 boutons (wiki.gg) | Réputé difficile à prendre en main : contre-exemple |
| Stumble Guys | Stick + 1 bouton : toucher = saut, retoucher en l'air = plongeon (stumbletactics.com) | Bouton qui change de sens au sol / en l'air : applicable au double saut |
| Archero | Un seul stick ; relâcher = tir automatique (pocketgamer.com 2019) | « Bouger ou tirer » est le jeu ; lisible en 3 s |
| Shadow Fight (Nekki) | Stick + 2 boutons ; blocage automatique à l'arrêt ; toucher = rapide, maintenir = lourd (gamedeveloper.com) | Référence pour porter un combat exigeant sans combos de boutons |
| Voodoo | Glisser, toucher au bon moment, maintenir-relâcher, joystick ; retour immédiat à chaque geste (PDF Voodoo 2018, PocketGamer.biz) | « Compris en regardant une vidéo » |

Consensus : 2 pouces, 1 stick + 1 à 3 boutons, boutons qui changent selon le contexte, ~4 zones tactiles au plus.

## 2. Lisibilité et profondeur
- Le vocabulaire Voodoo colle aux actions : maintenir-relâcher (tir chargé), toucher au bon moment (parade), glisser (déplacement).
- La profondeur vient de la lecture du même geste, pas du nombre de boutons ; l'anneau de 400 ms sert déjà de repère.
- Le changement d'arme est le candidat à simplifier : rotation automatique à chaque tir, ou toucher l'icône en haut (action rare).

## 3. Tailles, placement, vibration
- Cibles ≥ 44 pt / 48 dp, 8 pt d'écart, retour visuel dès le contact (Apple HIG, docs Funox).
- Paysage ; stick dans le tiers bas gauche, boutons dans l'arc du pouce droit, actions rares en haut.
- Zones sûres : `viewport-fit=cover` + `env(safe-area-inset-*)` relus à chaque redimensionnement ; autoriser les deux sens du paysage.
- Stick flottant (apparaît sous le pouce) plutôt que fixe.
- Vibration : `navigator.vibrate()` sur Android ; la table du skill `game-feel` donne les événements (impact court, double vibration sur PERFECT).

## 4. Cinq schémas (probabilité qu'un autre LLM le propose)

| | Schéma | Pour | Contre | Proba |
|---|---|---|---|---|
| A | Stick + boutons TIR, PARADE, SAUT + 3 icônes d'arme | Correspondance directe avec le clavier | 5-6 zones, écran chargé, « portage PC » | ~80 % |
| B | Archero : stick seul, tir au relâchement, glisser vers le haut = saut, toucher à droite = parade, armes en rotation | Lisible en 3 s, un pouce | Trahit « tirer en courant », ne ressemble plus à Smash | < 10 % |
| C | Brawl Stars : stick + gros bouton TIR (toucher, maintenir pour charger) ; saut par double toucher ou coup vers le haut ; PARADE qui grossit pendant l'alerte ; armes par glissement sur l'icône | 2 zones ; parade visible au bon moment ; vraie courbe de maîtrise | Saut par coup vers le haut à régler | ~30 % |
| D | Gestes sur son propre perso (toucher = parade, glisser depuis le perso = tir chargé, double toucher = saut) | Aucun bouton, mémorable | Viser son perso en courant : punitif | < 10 % |
| E | Une moitié = un rôle : gauche = stick ; droite = un seul bouton qui change (TIR au repos, PARADE pendant l'alerte, saut en l'air) ; armes en rotation | Se joue sans regarder ses doigts, très Voodoo | Risque de tirer au lieu de parer | < 15 % |

## 5. Recommandation
Base C avec un emprunt à E : stick flottant à gauche ; TIR à droite (toucher, maintenir-relâcher pour charger) ; SAUT (retoucher = double saut) ; PARADE qui apparaît agrandie pendant l'alerte de 400 ms ; 3 icônes d'arme en haut, rotation automatique en option. Correspondance directe avec les actions existantes, profondeur (charge, parade) préservée.
Option forte écartée : E, la plus mémorable, à tester.

## Test qui tranche
Prototyper C et E, 60 s contre le bot `medium` chacun ; mesurer parades réussies sur projectiles reçus, tirs involontaires pendant une alerte, et « compris en 3 s » avec quelqu'un qui joue sans explication.
