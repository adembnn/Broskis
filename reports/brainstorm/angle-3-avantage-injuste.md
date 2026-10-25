# Brainstorm · angle 3 : l'avantage injuste de Broskis (2026-10-25)

## Atouts déjà dans le code
| Atout | Preuve |
|---|---|
| Arènes qui s'effondrent, dangers scénarisés, mort subite à 3:00 | `src/gameplay/map-events/index.ts`, `arena.ts:32`, `scene/maps/` |
| Physique d'objets (masse, matière, forme, fragile, liquide) | `src/ia/physics.ts`, `deriveStats` |
| Parade parfaite à 150 ms + anneau | `PIVOT-TEMPS-REEL.md:43`, `scene/parry-fx/`, `audio/parry-cues/` |
| Animateur complet (Nigel Crankshaft, 252 répliques par événement) | `audio/barks.ts` |
| Effets cartoon, onomatopées, secousses | `scene/fx/`, `camera/shake.ts` |
| Bot : 4 postures, 4 niveaux | `gameplay/ai/levels.ts` |
| Caisse en match | `gameplay/crate.ts` |
| Image plate gonflée en volume 3D sans IA | `scene/sticker/gonflage.ts` |
| Tête photo sur corps 3D | `fighters/ownHead.ts`, `fighter-custom/` |
| L'histoire « gagnant du hackathon Voodoo » | marketing |

## Idées (atout poussé · probabilité qu'un autre LLM la propose)
1. **30 étages** (bot) ~55 % : un adversaire par palier, une arme tous les 3 étages. Faible.
2. **Arsenal hérité** (physique) ~50 % : chaque victoire vole un objet au vaincu. Faible.
3. **La carte s'use avec toi** (effondrement) ~8 % : chaque niveau joué use l'arène ; le niveau 12 se joue sur 40 % de l'Archipel. Moyen.
4. **Le timing est l'arme** (parade) ~10 % : dojos où seule la parade parfaite fait mal ; chaque bot a son rythme, comme un jeu de rythme. Faible.
5. **Snap-to-Paint** (gonflage) ~15 % : la photo donne couleur et silhouette à l'objet le plus proche du catalogue. Moyen.
6. **Nigel te connaît** (animateur) ~8 % : il commente ta série, te chambre après une défaite, rappelle tes victoires d'hier. Faible (répliques à enregistrer).
7. **Caisse du chaos du jour** (caisse) ~35 % : le même objet mystère pour tous ce jour-là. Faible.
8. **Le boss est le décor** (dangers) ~5 % : survivre 60 s pendant que le galion coule. Moyen.
9. **Cicatrices** (matière, fragile) ~5 % : l'arme fétiche garde ses bosses, un objet en verre peut se briser pour de bon. Moyen, risque de frustration.
10. **Le combo du décor** (arènes thématiques) ~7 % : bonus si l'objet appartient à l'arène (poêle en Cuisine) ; 30 objets deviennent 150 bonnes réponses. Faible.
11. **150 ms de gloire** (parade + ralenti) ~6 % : on compte les Perfects ; replay au ralenti partageable. Moyen.
12. **The Demo** (histoire Voodoo) ~3 % : dernier palier = la démo gagnante rejouable, 2 min, arène qui s'effondre à 60 s. Faible.

Signalé : 5 et 10 se combinent (photo vers couleur, arène vers affinité). Raisons datées de revenir : 3, 6, 7, 10. Le moins cher pour le test : 1 + 6 + 7.
