// Présentation des armes : cartes façon Wacky Packages, révélées une par une (joueur 1 puis joueur 2),
// sous-titrées par la réplique de chaque arme (et par l'animateur s'il parle, voice:line). Le passage est possible.
import { playAnnouncerCustomLine } from '../audio/barks';
import type { Ctx, PlayerId, Weapon } from '../core/types';
import { voixDePresentation } from '../gameplay/catalogue';
import { button, clear, el, menuScreen } from './dom';
import { typewriter } from './loading';
import type { ArsenalResult } from './screenArsenal';
import { renderWeaponCard } from './weaponCard';

type Advance = 'next' | 'skip';

/** Cadence de la présentation : 1re arme à 1,8 s, puis 3 s par arme. Les cartes avancent seules à ce rythme,
 *  « Next » reste possible pour aller plus vite. */
const WEIGH_IN_FIRST_MS = 1800;
const WEIGH_IN_STEP_MS = 3000;

function waitAdvance(nextBtn: HTMLButtonElement, skipBtn: HTMLButtonElement, autoMs: number): Promise<Advance> {
  return new Promise((resolve) => {
    const auto = window.setTimeout(() => onNext(), autoMs);
    const onNext = () => {
      cleanup();
      resolve('next');
    };
    const onSkip = () => {
      cleanup();
      resolve('skip');
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === ' ' || e.key === 'Enter') {
        e.preventDefault();
        onNext();
      }
    };
    function cleanup() {
      window.clearTimeout(auto);
      nextBtn.removeEventListener('click', onNext);
      skipBtn.removeEventListener('click', onSkip);
      window.removeEventListener('keydown', onKey);
    }
    nextBtn.addEventListener('click', onNext);
    skipBtn.addEventListener('click', onSkip);
    window.addEventListener('keydown', onKey);
  });
}

export async function runReveal(ctx: Ctx, screenLayer: HTMLElement, arsenal: ArsenalResult): Promise<void> {
  clear(screenLayer);
  const { root, card } = menuScreen('reveal-card');
  card.append(el('h2', 'b-title', 'Weapon Check'));
  const stage = el('div', 'reveal-stage');
  const subtitle = el('p', 'reveal-subtitle');
  const line = typewriter(subtitle); // LLOAD : la réplique s'écrit au rythme de la voix au lieu d'apparaître d'un bloc
  subtitle.hidden = true;
  const nextBtn = button('Next', 'b-btn');
  const skipBtn = button('Skip presentation', 'b-btn small alt');
  const footer = el('div', 'reveal-footer');
  footer.append(nextBtn, skipBtn);
  card.append(stage, subtitle, footer);
  screenLayer.append(root);

  const order: { player: PlayerId; weapon: Weapon }[] = [
    ...arsenal.weapons[0].map((weapon) => ({ player: 0 as PlayerId, weapon })),
    ...arsenal.weapons[1].map((weapon) => ({ player: 1 as PlayerId, weapon })),
  ];
  let voiceTimer = 0;
  const showCard = (i: number) => {
    const { player, weapon } = order[i];
    clear(stage);
    stage.append(
      el('p', `reveal-kicker p${player + 1}`, `Player ${player + 1}`),
      renderWeaponCard(weapon, { player, cardNumber: i + 1, reveal: true }),
    );
    // Réplique de l'arme, remplacée par ce que l'animateur dit RÉELLEMENT (voice:line).
    subtitle.hidden = false;
    line.set(weapon.lines.intro);
    // L'animateur la dit avec sa voix enregistrée (la 1re après un court temps, comme une pesée de boxe).
    window.clearTimeout(voiceTimer);
    const say = () => playAnnouncerCustomLine(weapon.lines.intro, voixDePresentation(weapon), 'weigh_in');
    if (i === 0) voiceTimer = window.setTimeout(say, WEIGH_IN_FIRST_MS);
    else say();
  };
  if (order.length) showCard(0);

  const offVoice = ctx.bus.on('voice:line', ({ text, speaker }) => {
    if (speaker !== 'announcer') return;
    subtitle.hidden = false;
    line.set(text);
  });

  for (let i = 0; i < order.length; i++) {
    if (i > 0) showCard(i);
    nextBtn.textContent = i === order.length - 1 ? 'To the map' : 'Next';
    const autoMs = i === 0 ? WEIGH_IN_FIRST_MS + WEIGH_IN_STEP_MS : WEIGH_IN_STEP_MS;
    if ((await waitAdvance(nextBtn, skipBtn, autoMs)) === 'skip') break;
  }
  window.clearTimeout(voiceTimer);
  offVoice();
  line.dispose();
}
