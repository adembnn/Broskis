// Adversaire bot temps réel (lot RTBOT) : P2 est joué par le bot quand `state.vsAI` (écran-titre → PLAY), UNIQUEMENT
// par les entrées. Réflexe local à 20 Hz (bot.ts) + choix de posture local toutes les 6 s (postures.ts).
// `window.__bot` : état du bot et mesures (tests), humain simulé des tests (`simHuman(true)`).
import type { Install } from '../../core/types';
import { RealtimeBot } from './bot';
import type { Stance } from './levels';
import { installPostures, type PostureStats } from './postures';
import { SimHuman } from './sim-human';
import { showTauntBubble } from './taunt-bubble';

declare global {
  interface Window {
    __bot?: {
      info(): Record<string, unknown> & { postures: PostureStats };
      /** Tests : P1 joué par un humain simulé (script simple). */
      simHuman(on?: boolean, seed?: number): void;
      /** Tests : force une posture (la règle locale la remplacera à son prochain passage). */
      setStance(stance: Stance): void;
      /** Captures : affiche tout de suite une provocation (texte donné ou dernière affichée). */
      taunt(text?: string): void;
    };
  }
}

export const install: Install = (ctx) => {
  const bot = new RealtimeBot(ctx, 1);
  const postures = installPostures(ctx, bot);
  let sim: SimHuman | null = null;
  // Avant la lecture des entrées du gameplay (système « gameplay-input », ordre 40) : même image.
  ctx.loop.addSystem('ai-bot', () => {
    bot.step();
    sim?.step();
  }, 39);

  window.__bot = {
    info: () => ({ ...bot.debug(), postures }),
    simHuman: (on = true, seed = 7) => {
      if (!on) { sim?.stop(); return; }
      sim ??= new SimHuman(ctx, 0);
      sim.start(seed);
    },
    setStance: (stance) => bot.setPlan(stance, null),
    taunt: (text) => showTauntBubble(ctx, bot.me, text ?? postures.lastTaunt ?? 'Stand still, I dare you.', bot.stance),
  };
};
