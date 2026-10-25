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
import { quandTexturePrete } from '../sticker';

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
 * Stickers 3D des armes de la banque (celles que donnent les caisses), préparés un par un dès le chargement. Le
 * calcul tourne dans le worker du sticker (lot saccades2) : le fil principal n'assemble que quelques millisecondes
 * par arme, donc plus besoin d'attendre la fin du combat ; toute la banque est prête avant la 1re caisse même si
 * le match part dès le chargement.
 */
async function prepareBank(ctx: Ctx): Promise<void> {
  await presetsReady;
  // Texture de chaque sticker envoyée au GPU dès son assemblage (sinon à son 1er affichage, en plein combat).
  quandTexturePrete((t) => ctx.three.renderer.initTexture(t));
  for (const w of [...PRESET_WEAPONS]) await prepareWeaponModel(w);
}
