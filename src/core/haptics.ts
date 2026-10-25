// Vibrations (R12, famille « Retours ») : navigator.vibrate sur téléphone, pour le joueur humain P1 seulement.
// Motifs calés sur la table du skill game-feel (impact court, double motif sur PERFECT, long au K.O.).
// Plafond : une vibration toutes les 50 ms au plus ; les motifs prioritaires (K.O., PERFECT, fin) passent toujours
// et ne sont pas coupés par un motif ordinaire tant qu'ils jouent.
// Réglage persistant `broskis.vibration` (activé par défaut), piloté par window.__haptics.
import { estMobile } from './quality';
import type { Ctx, PlayerId } from './types';

/** Motifs en ms (vibre, pause, vibre…). */
export const MOTIFS = {
  impactRecu: [20],
  impactDonne: [10],
  tirEntrant: [6],
  parfait: [15, 40, 25],
  koDonne: [30, 40, 30, 40, 60],
  koRecu: [90, 50, 140],
  broSmash: [60, 30, 120],
  victoire: [40, 60, 40, 60, 160],
  defaite: [200, 100, 80],
  appui: [8],
} as const satisfies Record<string, readonly number[]>;
export type Motif = keyof typeof MOTIFS;

const PRIORITAIRES = new Set<Motif>(['parfait', 'koDonne', 'koRecu', 'victoire', 'defaite']);
const PLAFOND_MS = 50;
const CLE = 'broskis.vibration';
const HUMAIN: PlayerId = 0;

export interface HapticsCtl {
  setVibration(on: boolean): void;
  getVibration(): boolean;
  /** Joue un motif (mêmes règles que le jeu) ; renvoie true si navigator.vibrate a été appelé. */
  jouer(m: Motif): boolean;
  motifs: typeof MOTIFS;
}

declare global { interface Window { __haptics?: HapticsCtl } }

let actif = lireReglage();
let dernier = -Infinity;
let prioriteJusqua = -Infinity;

function lireReglage(): boolean {
  try { return localStorage.getItem(CLE) !== '0'; } catch { return true; }
}

export function setVibration(on: boolean): void {
  actif = on;
  try { localStorage.setItem(CLE, on ? '1' : '0'); } catch { /* sans stockage : vaut pour la session */ }
  if (!on) { try { navigator.vibrate?.(0); } catch { /* rien */ } }
}

export function getVibration(): boolean { return actif; }

const duree = (m: readonly number[]) => m.reduce((a, b) => a + b, 0);

/** Applique réglage, appareil, plafond et priorité, puis vibre. */
export function jouer(m: Motif, mobile = estMobile()): boolean {
  if (!actif || !mobile || typeof navigator.vibrate !== 'function') return false;
  const t = performance.now();
  const prio = PRIORITAIRES.has(m);
  if (!prio && (t - dernier < PLAFOND_MS || t < prioriteJusqua)) return false;
  const motif = MOTIFS[m];
  try { navigator.vibrate([...motif]); } catch { return false; }
  dernier = t;
  if (prio) prioriteJusqua = t + duree(motif);
  return true;
}

/** Retour très court à l'appui d'un bouton tactile : non prioritaire, soumis au réglage et au plafond. */
export function tapButton(): boolean { return jouer('appui'); }

export function installHaptics(ctx: Ctx): void {
  const mobile = estMobile();
  const v = (m: Motif) => { jouer(m, mobile); };
  const { bus } = ctx;
  bus.on('hit', ({ target, attacker }) => {
    if (target === HUMAIN) v('impactRecu');
    else if (attacker === HUMAIN) v('impactDonne');
  });
  bus.on('projectile:incoming', ({ target }) => { if (target === HUMAIN) v('tirEntrant'); });
  bus.on('parry:result', ({ player, grade }) => { if (player === HUMAIN && grade === 'perfect') v('parfait'); });
  // Une perte de vie et le K.O. final peuvent arriver ensemble : un seul motif par joueur et par seconde.
  const dernierKo: Record<number, number> = {};
  const ko = (p: PlayerId) => {
    const t = performance.now();
    if (t - (dernierKo[p] ?? -Infinity) < 1000) return;
    dernierKo[p] = t;
    v(p === HUMAIN ? 'koRecu' : 'koDonne');
  };
  bus.on('stock:lost', ({ player }) => ko(player));
  bus.on('ko', ({ player }) => ko(player));
  bus.on('super:fire', ({ player }) => { if (player === HUMAIN) v('broSmash'); });
  bus.on('match:end', ({ winner }) => v(winner === HUMAIN ? 'victoire' : 'defaite'));
  window.__haptics = { setVibration, getVibration, jouer: (m) => jouer(m, mobile), motifs: MOTIFS };
}
