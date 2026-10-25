# R6 · Ce qui reste à finir dans BROSKIS (inventaire du 2026-10-25)

**Décision débloquée** : la liste des chantiers pour finir le jeu, hors portage mobile et retrait de l'IA (déjà décidés).
Sources : `plan/SUIVI.md`, `plan/NOUVELLES.md`, `plan/rendus/`, recherche dans `src/`.

**Branches (vérifié par git le 25/10)** : sur GitHub, seule `claude/gifted-wright-8nj097` existe hors main (11 commits, dont le retrait du trailer). Les branches citées dans les notes (`lgrip-brouillon`, ancrage LFACE `3d6ed2e`, LVOL, LANIM3, LAB) **ne sont pas sur GitHub** : elles ne vivaient que sur une machine du hackathon.

## 1. Inachevé

| Élément | Preuve | Gravité | Lié à l'IA |
|---|---|---|---|
| Perso bloqué sur le pont du galion | `plan/NOUVELLES.md:66`, `plan/SUIVI.md:90` | Bloquant sur cette arène | Non |
| P1 ne peut pas reculer depuis son apparition sur la Cuisine | `plan/SUIVI.md:93` | Bloquant sur cette arène | Non |
| Erreur `matrixWorld` à chaque image (occlusion, sprites non exclus) | `plan/NOUVELLES.md:91-105` ; `src/scene/camera/occlusion.ts`, `weapons/blast.ts:218`, `flight.ts:159/175`, `hand.ts:63` | Gênant | Non |
| Pics de ramasse-miettes | `character.ts:115`, `weapons/flight.ts:133` (`plan/NOUVELLES.md:68`) | Gênant | Non |
| Cuisine : 99 shaders, 5,5 s avant le premier tour, pics de 524 ms | `plan/SUIVI.md:95` | Gênant, bloquant sur mobile | Non |
| Contours créés à la demande : gel de 76-153 ms | `maps/toon.ts:172` (`plan/SUIVI.md:68`) | Gênant | Non |
| Matériaux non partagés | `maps/engine.ts:440,502` | Gênant (perf) | Non |
| Objet mal tenu, le lancer ne part pas de la main (LGRIP non fusionné, branche perdue) | `plan/SUIVI.md:97` | Gênant | Non |
| Parades et animations de garde (LANIM3 non fusionné, perdu) | `plan/SUIVI.md:91` | Gênant | Non |
| Revue d'animation : 9 défauts notés 2/10 (salto au saut, pieds qui glissent, coup reçu figé 950 ms) | `plan/rendus/REVUE-ANIM-17h36.md` | Gênant | Non |
| Bandeau d'erreur brut par-dessus le HUD | `plan/SUIVI.md:77` | Gênant | Oui |
| Aide des touches trop haute, écrase les cartes d'armes | `plan/SUIVI.md:77` | Gênant | Non |
| Descendre à travers une plateforme (bas + saut) | `plan/SUIVI.md:72` | Gênant | Non |
| Annonceur visuel absent (`src/ui/announcer.ts` n'existe pas) | `src/ui/hud.ts:378` | Cosmétique | En partie |
| Touche panique F9 branchée nulle part | `plan/SUIVI.md:82` | Cosmétique | Non |
| Écran scindé et P2 clavier partout | `src/ui/index.ts:89`, `screenTitle.ts:45` | Refonte | Non |
| Commandes tactiles : rien | `plan/NOUVELLES.md:15-17` | Bloquant Android | Non |

## 2. Partie solo sans IA : ce qui casse
La boucle titre, match contre bot, fin, Rematch existe déjà (`screenTitle.ts:45-55`, `endscreen.ts:94-119`, `ui/index.ts:81`). Le bot `src/gameplay/ai/bot.ts` ne dépend pas de Gemini ; seul `strategist.ts:152` appelle `/api/ai-move`, avec un mode hors ligne (`ai/index.ts:45`).
Si on supprime `src/ia/` et `api/` tels quels :
- **Plus aucune arme** : `PRESET_WEAPONS` et `pickPreset` vivent dans `src/ia/presets.ts` (+ `physics.ts`, `sanitize.ts`), utilisés par `ui/presets.ts`, `ui/sticker2d.ts:6`. À déplacer avant toute suppression.
- **Choix des combattants** : `screenFighters.ts:6-8` attend des têtes scannées (`:228`).
- **Arsenal** : `screenArsenal.ts:6`, `scanLive.ts:12`, `snapTime.ts:4`, `loading/forge.ts`, `loading/headForge.ts` deviennent morts.
- **Caisse en match** : `gameplay/crate.ts:5` appelle `scanObject` ; à brancher sur `pickPreset` ou à retirer.
- **Animateur** : `screenReveal.ts:4`, `ia/commentary.ts`, `api/commentary.ts`, `api/tts.ts` partent ; les 252 répliques locales (`audio/barks.ts`) restent.
- **`main.ts:9`** installe les hooks de scan (`ia/index.ts:75-113`).
- **Voix** : `src/ia/voice/*`, `tts-client.ts`, `api/{tts,voice-clone,voice-lines,gradium-token}.ts`.
- **Scandex** (`ui/scandex/*`) : vide sans scans.

## 3. Dix chantiers prioritaires
1. Sortir `presets.ts`, `physics.ts`, `sanitize.ts` de `src/ia/` (socle des armes sans IA).
2. Corriger les blocages du galion et de la Cuisine.
3. Refaire le parcours solo : titre, perso par défaut, 3 armes du catalogue, arène, match, fin, Rematch, sans écran de scan.
4. Caisse en match : sur `pickPreset` ou retirée.
5. Retirer l'écran scindé, caméra solo plein écran (mode `solo` existant, `hud.ts:256-257`).
6. Parades, animations de garde et les 9 défauts de la revue d'animation.
7. Perf des arènes : matériaux partagés, contours précompilés, Cuisine dans le budget.
8. Ramasse-miettes et erreur `matrixWorld`.
9. Bandeau d'erreur, aide des touches, descente à travers une plateforme.
10. Objets bien tenus (refaire LGRIP).
