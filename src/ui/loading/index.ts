// Lot LLOAD — composants de chargement réutilisables (direction « Vinyle »). Aucun n'a besoin d'être « installé » :
// chacun injecte sa feuille de style au premier usage. API :
//
//   coverMatchStart(ctx, () => ctx.hooks.startMatch(opts), mapId)
//       Rideau P1/P2 + logo entre le choix de la map et « READY? » : lance le match derrière, attend une scène prête
//       (fichiers, meshes, shaders compilés), gèle le temps de jeu pendant ce temps, émet 'transition:open' en ouvrant.
//   getCurtain()                      le rideau seul : close() / open() / setProgress(done, total)
//   typewriter(el).set(texteConnuJusquIci)   texte qui s'écrit au fil de l'eau (flux : continue au lieu de recommencer)
//   mountTips(el) / nextTip()         astuces de jeu en anglais qui tournent pendant une attente
export { coverMatchStart } from './match';
export { getCurtain, type Curtain } from './curtain';
export { typewriter, type Typewriter } from './typewriter';
export { mountTips, nextTip, TIPS } from './tips';
