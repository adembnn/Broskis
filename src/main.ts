// Point d'entrée : il ne fait qu'assembler. Chaque dossier est un lot (plan/lots/) qui exporte install(ctx).
import './style.css';
import { install as installAudio } from './audio';
import { polices, ui } from './art/tokens.js';
import { createCtx, ErreurWebGL, webgl2Disponible } from './core/ctx';
import { installPreload } from './core/preload';
import { installQualite } from './core/quality';
import { install as installGameplay } from './gameplay';
import { install as installMapEvents } from './gameplay/map-events';
import { install as installIa } from './ia';
import { install as installScene } from './scene';
import { install as installMaps } from './scene/maps';
import { install as installUi } from './ui';
import { injectGoogleFonts } from './ui/theme';
import type { Install } from './core/types';

const MODULES: [string, Install][] = [
  ['qualite', installQualite], // lot LPERF : palier graphique et résolution dynamique (avant le rendu, qui écoute resize)
  ['scene', installScene],
  ['maps', installMaps],
  ['map-events', installMapEvents],
  ['gameplay', installGameplay],
  ['ia', installIa],
  ['audio', installAudio],
  ['ui', installUi],
  ['haptics', (c) => import('./core/haptics').then((m) => m.installHaptics(c))], // R12 : vibrations sur téléphone
  ['preload', installPreload], // lot LLOAD : charge persos et maps pendant les menus
];

// Erreurs (défauts 34 et 35) : le joueur lit un message court avec un bouton, le détail technique reste dans la
// console. Styles écrits ici (et non dans src/ui/) : le message doit s'afficher même si l'interface n'a pas démarré.
type Panne = 'erreur' | 'webgl';
const MESSAGES: Record<Panne, { titre: string; texte: string; bouton: string }> = {
  erreur: { titre: 'Oops, something broke.', texte: 'The game hit a problem. Reload to jump back in.', bouton: 'Reload' },
  webgl: {
    titre: "Your device can't run Broskis.",
    texte: 'The game needs 3D graphics (WebGL 2), which are turned off or not supported here. Update your browser or Android System WebView, then try again.',
    bouton: 'Try again',
  },
};
let panneAffichee: Panne | null = null;

function showBootError(err: unknown, panne: Panne = err instanceof ErreurWebGL ? 'webgl' : 'erreur') {
  console.error('[broskis] erreur', err);
  const el = document.querySelector<HTMLElement>('#bootError');
  if (!el || panneAffichee === 'webgl' || panneAffichee === panne) return; // un seul message, le WebGL prime
  panneAffichee = panne;
  const m = MESSAGES[panne];
  el.hidden = false;
  el.dataset.panne = panne;
  el.setAttribute('role', 'alert');
  Object.assign(el.style, {
    font: `700 16px/1.35 ${polices.texte}`, background: ui.papier, color: ui.encre,
    border: `${ui.trait}px solid ${ui.encre}`, borderRadius: `${ui.rayon}px`, boxShadow: `0 ${ui.epaisseur}px 0 ${ui.encre}`,
    left: 'calc(16px + var(--safe-left, 0px))', right: 'calc(16px + var(--safe-right, 0px))',
    bottom: 'calc(16px + var(--safe-bottom, 0px))', maxWidth: '520px', margin: '0 auto',
    display: 'flex', flexDirection: 'column', gap: '8px', whiteSpace: 'normal',
  });
  const titre = document.createElement('strong');
  titre.textContent = m.titre;
  titre.style.font = `400 22px/1.1 ${polices.titre}`;
  const texte = document.createElement('span');
  texte.textContent = m.texte;
  const bouton = document.createElement('button');
  bouton.type = 'button';
  bouton.textContent = m.bouton;
  Object.assign(bouton.style, {
    alignSelf: 'flex-start', font: `400 18px/1 ${polices.titre}`, padding: '10px 18px', minHeight: '44px',
    background: ui.alerte, color: ui.encre, border: `${ui.trait}px solid ${ui.encre}`, borderRadius: `${ui.rayon}px`,
    cursor: 'pointer', pointerEvents: 'auto',
  });
  bouton.addEventListener('click', () => location.reload());
  el.replaceChildren(titre, texte, bouton);
  if (panne === 'webgl') { // le jeu n'a pas démarré : fond carton, carte au centre, polices locales déclarées
    injectGoogleFonts();
    document.body.style.background = ui.carton;
    Object.assign(el.style, { top: '50%', bottom: 'auto', transform: 'translateY(-50%)' });
  }
}
window.addEventListener('error', (e) => {
  if (!e.error && /ResizeObserver loop/.test(e.message)) return; // avertissement bénin de Chrome
  showBootError(e.error ?? e.message);
});
window.addEventListener('unhandledrejection', (e) => showBootError(e.reason));

async function boot() {
  if (!webgl2Disponible()) { showBootError(new ErreurWebGL('WebGL2 indisponible'), 'webgl'); return; }
  const ctx = await createCtx(document.querySelector<HTMLElement>('#app')!);
  for (const [name, install] of MODULES) {
    try { await install(ctx); } catch (e) { console.error(`[install ${name}]`, e); showBootError(e); }
  }
  ctx.loop.start();
}

boot().catch(showBootError);
