// Commandes tactiles du combat, façon Brawl Stars (P1 seulement, appareil tactile seulement) : joystick flottant
// sous le pouce gauche, gros bouton TIR (maintenir = charger, relâcher = tirer), SAUT (deuxième appui = double
// saut), PARADE qui grossit et s'illumine pendant la fenêtre d'un tir entrant, et cartes d'arme du HUD touchables.
// Tout passe par les mêmes actions que le clavier (core/input.ts -> gameplay/controls.ts). Plusieurs doigts :
// pointer events suivis par pointerId, chaque commande capture son doigt.
import type { Action } from '../../core/input';
import { touchInput } from '../../core/input';
import type { Ctx } from '../../core/types';
import { el } from '../dom';
import { isTouchDevice } from './detect';
import { TOUCH_LAYOUT as L, MIN_TARGET, type ButtonSpot } from './layout';
import { readStick } from './stick';
import { TOUCH_CSS } from './styles';

/** Phases où les commandes sont actives ; ailleurs elles sont cachées et tout est relâché. */
const ACTIVE = new Set(['countdown', 'fight']);
const WEAPONS: Action[] = ['weapon1', 'weapon2', 'weapon3'];

function vibrate(pattern: number | number[]): void {
  try { navigator.vibrate?.(pattern); } catch { /* pas de vibreur */ }
}

function px(n: number): string { return `${n}px`; }

/** Bouton maintenu : appui = action enfoncée (heure exacte de l'événement), relâché ou doigt perdu = action relâchée. */
function bindHold(node: HTMLElement, action: Action, releasers: (() => void)[]): void {
  let finger: number | null = null;
  const release = () => {
    if (finger === null) return;
    finger = null;
    node.classList.remove('down');
    touchInput.action(action, false);
  };
  node.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    if (finger !== null) return;
    finger = e.pointerId;
    try { node.setPointerCapture(e.pointerId); } catch { /* pointeur déjà parti */ }
    node.classList.add('down');
    touchInput.action(action, true, e.timeStamp);
    vibrate(L.vibrate.press);
  });
  const onUp = (e: PointerEvent) => { if (e.pointerId === finger) release(); };
  node.addEventListener('pointerup', onUp);
  node.addEventListener('pointercancel', onUp);
  node.addEventListener('lostpointercapture', onUp);
  releasers.push(release);
}

function makeButton(cls: string, label: string, spot: ButtonSpot): HTMLButtonElement {
  const b = el('button', `touch-btn ${cls}`);
  b.type = 'button';
  b.tabIndex = -1;
  b.setAttribute('aria-label', label);
  const size = Math.max(MIN_TARGET, spot.size);
  b.style.setProperty('--sz', px(size));
  b.style.setProperty('--r', px(spot.right));
  b.style.setProperty('--b', px(spot.bottom));
  b.append(el('span', 'touch-label', label));
  return b;
}

export interface TouchControls {
  root: HTMLDivElement;
  dispose(): void;
}

/** Installe les commandes tactiles dans le HUD (`hudRoot`). Rien sur un appareil sans écran tactile. */
export function mountTouch(ctx: Ctx, hudRoot: HTMLElement): TouchControls | null {
  if (!isTouchDevice()) return null;
  hudRoot.classList.add('touch');
  const style = document.createElement('style');
  style.textContent = TOUCH_CSS;
  const root = el('div', 'touch-layer');
  root.hidden = true;
  root.append(style);
  const releasers: (() => void)[] = [];

  // ---------- Joystick flottant ----------
  const zone = el('div', 'touch-stick-zone');
  zone.style.setProperty('--zone-w', `${L.stickZone * 100}%`);
  const stick = el('div', 'touch-stick');
  stick.style.setProperty('--base', px(L.stick.base));
  stick.style.setProperty('--knob', px(L.stick.knob));
  const knob = el('div', 'touch-knob');
  stick.append(knob);
  let stickFinger: number | null = null;
  let ox = 0, oy = 0, zx = 0, zy = 0;
  const rest = () => {
    stick.classList.remove('on');
    stick.style.left = `calc(${px(L.stick.restLeft)} + var(--safe-left, 0px))`;
    stick.style.top = `calc(100% - ${px(L.stick.restBottom)} - var(--safe-bottom, 0px))`;
    knob.style.transform = '';
  };
  const releaseStick = () => {
    if (stickFinger === null) return;
    stickFinger = null;
    touchInput.move(0, 0);
    rest();
  };
  rest();
  zone.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    if (stickFinger !== null) return;
    stickFinger = e.pointerId;
    try { zone.setPointerCapture(e.pointerId); } catch { /* pointeur déjà parti */ }
    const r = root.getBoundingClientRect(); // une fois par contact, jamais dans la boucle d'image
    zx = r.left; zy = r.top;
    ox = e.clientX; oy = e.clientY;
    stick.style.left = px(ox - zx);
    stick.style.top = px(oy - zy);
    stick.classList.add('on');
    touchInput.move(0, 0);
  });
  zone.addEventListener('pointermove', (e) => {
    if (e.pointerId !== stickFinger) return;
    const s = readStick(e.clientX - ox, e.clientY - oy, L.stick.maxRadius, L.stick.deadzone);
    knob.style.transform = `translate(${s.knobX}px, ${s.knobY}px)`;
    touchInput.move(s.x, s.y);
  });
  const onStickUp = (e: PointerEvent) => { if (e.pointerId === stickFinger) releaseStick(); };
  zone.addEventListener('pointerup', onStickUp);
  zone.addEventListener('pointercancel', onStickUp);
  zone.addEventListener('lostpointercapture', onStickUp);
  releasers.push(releaseStick);

  // ---------- Boutons ----------
  const fire = makeButton('touch-fire', 'FIRE', L.fire);
  const charge = el('span', 'touch-charge');
  fire.prepend(charge);
  const jump = makeButton('touch-jump', 'JUMP', L.jump);
  const parry = makeButton('touch-parry', 'BLOCK', L.parry);
  parry.style.setProperty('--alert-scale', String(L.parryAlertScale));
  parry.style.setProperty('--ring-from', String(L.parryRingFrom));
  const ring = el('span', 'touch-ring');
  parry.prepend(ring);
  bindHold(fire, 'fire', releasers);
  bindHold(jump, 'jump', releasers);
  bindHold(parry, 'parry', releasers);
  root.append(zone, stick, jump, parry, fire);

  // ---------- Cartes d'arme du HUD (P1) ----------
  hudRoot.querySelectorAll<HTMLElement>('.half.p1 .wcard').forEach((card, i) => {
    const a = WEAPONS[i];
    if (a) bindHold(card, a, releasers);
  });

  const noMenu = (e: Event) => e.preventDefault();
  root.addEventListener('contextmenu', noMenu);
  hudRoot.addEventListener('contextmenu', noMenu);

  const releaseAll = () => {
    for (const r of releasers) r();
    touchInput.clear();
  };

  // ---------- Fenêtre de parade ----------
  let alertTimer = 0;
  const alertOff = () => {
    window.clearTimeout(alertTimer);
    parry.classList.remove('alert');
  };
  const offs = [
    ctx.bus.on('projectile:incoming', ({ target, etaMs }) => {
      if (target !== 0) return;
      parry.style.setProperty('--eta', `${Math.max(0, etaMs)}ms`);
      parry.classList.remove('alert');
      void parry.offsetWidth; // relance l'anneau qui se referme
      parry.classList.add('alert');
      window.clearTimeout(alertTimer);
      alertTimer = window.setTimeout(alertOff, Math.max(0, etaMs) + L.parryAlertTailMs);
    }),
    ctx.bus.on('parry:result', ({ player, grade }) => {
      if (player !== 0) return;
      if (grade === 'perfect') vibrate(L.vibrate.perfect);
      alertOff();
    }),
    ctx.bus.on('hit', ({ target }) => { if (target === 0) alertOff(); }),
    ctx.bus.on('phase:change', ({ to }) => {
      const on = ACTIVE.has(to as string);
      if (!on) { releaseAll(); alertOff(); }
      root.hidden = !on;
    }),
    ctx.bus.on('match:start', () => { releaseAll(); alertOff(); }),
  ];
  const onHide = () => releaseAll();
  window.addEventListener('blur', onHide);
  document.addEventListener('visibilitychange', onHide);

  // ---------- Charge et recharge sur le bouton TIR ----------
  let lastCharge = -1;
  let lastCooling = false;
  ctx.loop.addSystem('ui-touch', () => {
    if (root.hidden) return;
    const ps = ctx.state.players[0];
    const k = Math.round(Math.max(0, Math.min(1, ps.charge ?? 0)) * 50) / 50;
    if (k !== lastCharge) { lastCharge = k; fire.style.setProperty('--charge', String(k)); }
    const cooling = (ps.cooldowns?.[ps.selected] ?? 0) > 0.05;
    if (cooling !== lastCooling) { lastCooling = cooling; fire.classList.toggle('cooling', cooling); }
  }, 905);

  return {
    root,
    dispose() {
      releaseAll();
      alertOff();
      for (const off of offs) off();
      window.removeEventListener('blur', onHide);
      document.removeEventListener('visibilitychange', onHide);
    },
  };
}
