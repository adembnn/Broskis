// Feuille de style des composants de chargement (lot LLOAD), direction « Vinyle » : tout vient de src/art/tokens.js,
// injectée une seule fois dans <head> (les composants vivent aussi au-dessus de #ui : rideau plein écran).
// Règle d'or : on n'anime QUE transform et opacity. Le navigateur les joue sur le fil du compositeur, donc le rideau et
// ses astuces continuent de bouger même quand le fil principal est occupé (décodage d'un GLB, compilation d'un shader).
// Entrée = claque, sortie = décolle, jamais de fondu seul (grammaire du lot LU) ; zéro glow, zéro dégradé.
import { durees, joueurs, polices, ui } from '../../art/tokens.js';

const STYLE_ID = 'lload-style';

function css(): string {
  const sticker = `0 0 0 ${ui.marge}px ${ui.vinyle}, 0 0 0 ${ui.marge + ui.lisere}px ${ui.encre}, 0 ${ui.epaisseur}px 0 ${ui.marge + ui.lisere}px ${ui.encre}`;
  return `
.lload-curtain { position:fixed; inset:0; z-index:1000; pointer-events:none; overflow:hidden; }
.lload-curtain.is-closed, .lload-curtain.is-closing { pointer-events:auto; }
.lload-panel { position:absolute; top:-12%; bottom:-12%; width:64%; will-change:transform;
  transition:transform ${durees.glisse}ms ${ui.courbes.sortie}; }
.lload-panel.p1 { left:-10%; background:${joueurs.p1.principal}; transform:skewX(-10deg) translateX(-125%);
  border-right:${ui.epaisseur * 2}px solid ${ui.encre}; box-shadow:${ui.marge}px 0 0 ${ui.vinyle}; }
.lload-panel.p2 { right:-10%; background:${joueurs.p2.principal}; transform:skewX(-10deg) translateX(125%);
  border-left:${ui.epaisseur * 2}px solid ${ui.encre}; box-shadow:-${ui.marge}px 0 0 ${ui.vinyle}; }
.lload-curtain.is-closing .lload-panel, .lload-curtain.is-closed .lload-panel { transform:skewX(-10deg) translateX(0); }
.lload-curtain.is-opening .lload-panel { transition-timing-function:${ui.courbes.decolle}; }
.lload-center { position:absolute; inset:0; display:grid; place-content:center; justify-items:center; gap:28px; }
.lload-logo { font-family:${polices.titre}; font-size:${ui.taille.titre}px; line-height:1; color:${ui.vinyle};
  -webkit-text-stroke:${ui.contourTexte.grand * 2}px ${ui.encre}; paint-order:stroke fill; letter-spacing:.02em;
  transform:scale(1.6) rotate(-3deg); opacity:0; will-change:transform; }
.lload-curtain.is-closed .lload-logo { opacity:1; animation:lloadSlap ${durees.snap * 2}ms ${ui.courbes.claque} both,
  lloadWobble ${durees.dramatique * 1.4}ms ease-in-out ${durees.snap * 2}ms infinite alternate; }
.lload-curtain.is-opening .lload-logo { opacity:1; animation:lloadPeel ${durees.decolle}ms ${ui.courbes.decolle} forwards; }
@keyframes lloadSlap { from { transform:scale(1.6) rotate(-3deg); } to { transform:scale(1) rotate(-3deg); } }
@keyframes lloadWobble { from { transform:rotate(-3deg); } to { transform:rotate(2deg) scale(1.03); } }
@keyframes lloadPeel { to { transform:rotate(10deg) translateY(-60px) scale(.9); opacity:0; } }
.lload-pips { display:flex; gap:14px; opacity:0; }
.lload-curtain.is-closed .lload-pips { opacity:1; }
.lload-pip { width:22px; height:22px; border-radius:50%; border:${ui.trait}px solid ${ui.encre}; background:transparent;
  box-shadow:0 0 0 ${ui.lisere}px ${ui.vinyle}; transition:transform ${durees.snap}ms ${ui.courbes.claque}; }
.lload-pip.done { background:${ui.vinyle}; transform:scale(1.25); }

.lload-tip { max-width:min(760px, 86vw); padding:12px 22px; background:${ui.papier}; color:${ui.encre};
  border:${ui.trait}px solid ${ui.encre}; border-radius:${ui.rayon}px; box-shadow:${sticker};
  font:800 ${ui.taille.min}px/1.25 ${polices.texte}; text-align:center; transform:rotate(${ui.inclinaison * 0.5}deg); opacity:0; }
.lload-curtain.is-closed .lload-tip { opacity:1; }
.lload-tip b { font-family:${polices.titre}; font-weight:400; }
.lload-tip.swap { animation:lloadTipIn ${durees.glisse}ms ${ui.courbes.claque}; }
@keyframes lloadTipIn { from { transform:rotate(${ui.inclinaison * 0.5}deg) scale(1.15); } to { transform:rotate(${ui.inclinaison * 0.5}deg) scale(1); } }

.lload-caret::after { content:''; display:inline-block; width:.5em; height:.12em; margin-left:.08em; background:currentColor;
  vertical-align:baseline; animation:lloadCaret ${durees.alerte}ms steps(1) infinite; }
@keyframes lloadCaret { 50% { opacity:0; } }

@media (prefers-reduced-motion: reduce) {
  .lload-panel { transition-duration:1ms; }
  .lload-logo, .lload-tip.swap, .lload-caret::after { animation:none !important; }
}
`;
}

export function injectLoadingStyles(): void {
  if (document.getElementById(STYLE_ID)) return;
  const style = document.createElement('style');
  style.id = STYLE_ID;
  style.textContent = css();
  document.head.append(style);
}
