// Lot LATK1 · « l'arme, c'est l'objet » (plan/lots/LATK-attaques-defenses.md) : l'objet scanné se voit du début
// à la fin, dans la main, en vol, à l'impact (éclats à sa couleur), en mur quand c'est un bouclier. N'écoute que
// le bus et lit l'état (jamais d'écriture de règles : le code du gameplay arbitre).
import type { Ctx } from '../../core/types';
import { PRESET_WEAPONS, presetsReady } from '../../ia/presets';
import { installBlast } from './blast';
import { installFlights } from './flight';
import { installHands } from './hand';
import { installShields } from './shield';
import { prepareWeaponModel } from './visual';

export function installWeapons(ctx: Ctx): void {
  const blast = installBlast(ctx);
  const hands = installHands(ctx);
  const shields = installShields(ctx, blast);
  const flights = installFlights(ctx, {
    blast,
    handPos: hands.handPos,
    shot: hands.shot,
    arrived: shields.arrived,
  });

  // Après les persos (200) et la caméra (300) : la main est à jour, la caméra aussi (traînées face caméra).
  ctx.loop.addSystem('latk-armes', (dt, real) => {
    hands.update(dt, real);
    flights.update(dt);
    shields.update(dt);
    blast.update(dt, real);
  }, 420);

  void prepareBank(ctx);
}

/**
 * Stickers 3D des armes de la banque (celles que donnent les caisses), préparés un par un hors combat : dans les
 * menus et pendant le compte à rebours. Une préparation commencée se finit ; pendant le combat, on attend la fin.
 */
async function prepareBank(ctx: Ctx): Promise<void> {
  await presetsReady;
  const idle = () => new Promise<void>((res) => {
    if (typeof requestIdleCallback === 'function') requestIdleCallback(() => res(), { timeout: 300 });
    else setTimeout(res, 50);
  });
  const horsCombat = () => new Promise<void>((res) => {
    if (ctx.state.phase !== 'fight') { res(); return; }
    const off = ctx.bus.on('phase:change', ({ to }) => { if (to !== 'fight') { off(); res(); } });
  });
  for (const w of [...PRESET_WEAPONS]) {
    await horsCombat();
    await idle();
    if (ctx.state.phase === 'fight') { await horsCombat(); await idle(); }
    await prepareWeaponModel(w);
  }
}
