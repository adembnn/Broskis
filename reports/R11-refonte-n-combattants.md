# R11 · Refonte du moteur pour N combattants (audit du 2026-10-25)

Décision débloquée : le plan de refonte pour qu'un joueur affronte une bande de bots en même temps, plus des boss.

## Constat
Le moteur suppose exactement 2 combattants : `PlayerId = 0 | 1` (`src/core/types.ts:8`), le tuple `players` (`types.ts:132`), environ 20 `otherPlayer()` ou `other()`, environ 32 `players[0]` ou `players[1]` et environ 25 boucles `for (const p of [0, 1])`. Le type `PlayerId` apparaît environ 365 fois, mais la plupart de ces usages restent valides une fois le type élargi.
Le point le plus structurant : `stepProjectiles` ne teste que `otherPlayer(p.owner)` (`src/gameplay/projectiles.ts:191-224`). La parade renvoie déjà le projectile au tireur, ce qui reste correct avec N combattants.

## Architecture cible
```ts
export type PlayerId = number;            // de 0 à N-1
export type TeamId = number;              // joueur = équipe 0, bots = équipe 1
interface PlayerState { team: TeamId; bot?: boolean }
interface GameState { players: PlayerState[]; winnerTeam: TeamId | null }
interface StartMatchOptions { enemies?: { fighter: FighterDef; weapons?: Weapon[]; level?: BotLevelName }[] }
// gameplay/teams.ts : enemiesOf, alliesOf, nearestEnemy, aimTarget (avec hystérésis), teamAlive ; otherPlayer garde un alias pour le 1 contre 1
```
Le 1 contre 1 actuel reste le cas particulier N = 2.

## Lots, dans l'ordre (disjoints après le lot 0)
0. **Types et adaptateur** (bloquant) : core/types, state, events, input, hooks ; gameplay/runtime, teams (nouveau), hooks (`startMatch` avec `enemies`, apparitions en anneau) ; maps/types (`spawns: SpawnSpec[]`). Vérification : `tsc` et `__selftest()` en 1 contre 1.
1. **Déplacement et physique** : movement, character, launch, crate, gameplay/index.
2. **Tirs et dégâts** : combat, projectiles (toutes les capsules ennemies), damage (éclaboussures), trajectory, bro.
3. **Vies et fin** : stocks (fin à l'extinction d'une équipe), phases, map-events, selftest.
4. **Bots** : ai/bot (cible dynamique, menaces de tous les ennemis, jeton d'attaque de R9), sim-human, ai/index (un bot par ennemi).
5. **Caméra et registre** : camera/rig, index, occlusion, registry, api, team (palette au-delà de 2).
6. **Persos et effets** : fighters, weapons (anneau de parade selon la vraie cible), fx, quality.
7. **Interface** : hud (encarts ennemis), endscreen, matchLog, ui/index, écrans de choix.
8. **Maps** : engine, archipel, galion, cuisine (N apparitions), arena.
9. **Audio** : barks (léger).

## Risques
- **Coût sur téléphone :** avec 6 capsules et une dizaine de projectiles, le calcul coûte probablement 2 à 3 fois plus qu'aujourd'hui. Il faudra limiter les rayons de détection et faire tourner les bots à 10 Hz sur mobile.
- **Caméra :** si l'axe saute d'un ennemi à l'autre, la vue devient instable. Il faut viser le centre de la bande, ou garder la même cible au moins une seconde avant d'en changer.
- **Décisions qui reviennent à Adem :**
  - les bots peuvent-ils se blesser entre eux ;
  - la place des encarts ennemis dans le HUD ;
  - un boss est-il un perso normal avec plus de vies, ou un type à part.

Détail complet par fichier (fichier:ligne) : rapport de l'agent, résumé ici.
