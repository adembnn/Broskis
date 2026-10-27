// Règles v2 façon Smash : un coup ajoute ses dégâts au % de la cible (plus de K.O. à 0 PV ; `hp` n'est plus
// touché, gardé pour compatibilité) et l'éjecte à une vitesse qui grandit avec ce % (formulas.ts). Le vol
// lui-même, le rattrapage au bord et la perte de vie vivent dans launch.ts / stocks.ts.
import type { Ctx, PlayerId, Vec3, Weapon } from '../core/types';
import { damagePct, launchSpeed, launchVector, NO_MODS, type ShotMods } from './formulas';
import { predictLaunch, startLaunch, stepLaunches } from './launch';
import { physicsFeel } from './physics-feel';
import { getRuntime } from './runtime';
import { isInvulnerable, knockOut } from './stocks';
import { CRIT_CHANCE_V2, CRIT_MULT_V2, KO_RULE, TRAIT_TUNING } from './tuning';
import { normalizeXZ, sub } from './vec3';

/** Dégâts (%) d'un coup, sans hasard (pour la prévisualisation et l'IA). */
export function previewDamage(ctx: Ctx, attacker: PlayerId, weapon: Weapon, mods: Partial<ShotMods> = {}): number {
  const power = ctx.state.players[attacker].fighter?.power ?? 5;
  return damagePct(weapon, power, { ...NO_MODS, ...mods }, CRIT_MULT_V2);
}

/** Vitesse d'éjection (m/s) qu'aurait ce coup sur `target`, à son % actuel + `damage`. */
export function previewLaunchSpeed(ctx: Ctx, target: PlayerId, weapon: Weapon, damage: number, mods: Partial<ShotMods> = {}): number {
  const ps = ctx.state.players[target];
  return launchSpeed(weapon, ps.pct + damage, { ...NO_MODS, ...mods }, ps.fighter?.hpMax ?? 100);
}

export interface ApplyHitOptions {
  attacker: PlayerId;
  target: PlayerId;
  weapon: Weapon;
  /** 1 par défaut ; 0,5 pour une parade « bonne » (voir parry.ts) ; atténuation d'une explosion. */
  damageMultiplier?: number;
  impactPos: Vec3;
  /** Origine du coup (tireur ou point d'explosion), pour la direction du recul. */
  fromPos: Vec3;
  /** Modificateurs du tir (charge, rafale, NICE, BRO SMASH), posés au lâcher par projectiles.ts. */
  mods?: Partial<ShotMods>;
}

/** Sonnage (fiche #32) : étourdi `seconds` s, sans défense, dégâts ×2. Annule la charge et le blocage en cours. */
export function applyDaze(ctx: Ctx, player: PlayerId, seconds: number = KO_RULE.dazeS): void {
  const rt = getRuntime().players[player];
  const ps = ctx.state.players[player];
  if (rt.dead || !ps.alive || ctx.state.winner != null) return;
  rt.dazedUntil = Math.max(rt.dazedUntil, ctx.loop.time + seconds);
  rt.charging = false;
  ps.charge = 0;
  if (ps.blocking) { ps.blocking = false; ctx.bus.emit('block', { player, on: false }); }
  if (!ps.dazed) { ps.dazed = true; ctx.bus.emit('daze', { player, on: true }); }
}

/** Applique un coup déjà décidé (jamais appelé quand une parade parfaite a tout annulé : voir projectiles.ts). */
export function applyHit(ctx: Ctx, opts: ApplyHitOptions): void {
  const target = ctx.state.players[opts.target];
  if (!target.alive || ctx.state.winner != null) return;
  if (isInvulnerable(ctx, opts.target)) return; // réapparu : invulnérable jusqu'à la fin de son prochain tour
  const crit = ctx.rng() < CRIT_CHANCE_V2;
  const mods: ShotMods = { ...NO_MODS, ...opts.mods, crit, mult: opts.damageMultiplier ?? 1 };
  const power = ctx.state.players[opts.attacker].fighter?.power ?? 5;
  const trt = getRuntime().players[opts.target];
  const wasDazed = ctx.loop.time < trt.dazedUntil;
  const wasCharging = trt.charging; // lu avant startLaunch, qui l'annule
  const damage = Math.round(damagePct(opts.weapon, power, mods, CRIT_MULT_V2) * (wasDazed ? KO_RULE.dazeDamageMult : 1));
  // Règle de K.O. (fiche #32) : la barre de vie décide ; le % n'en est plus que le miroir (il règle le recul).
  const hpMax = target.fighter?.hpMax ?? 100;
  target.hp = Math.max(0, target.hp - damage);
  target.pct = Math.round((1 - target.hp / hpMax) * 100);
  const knockedOut = target.hp <= 0;

  const speed = launchSpeed(opts.weapon, target.pct, mods, target.fighter?.hpMax ?? 100);
  // Direction : loin de l'origine du coup ; explosion pile sous les pieds → loin du tireur.
  let raw = sub(target.pos, opts.fromPos);
  if (Math.hypot(raw[0], raw[2]) < 0.6) raw = sub(target.pos, ctx.state.players[opts.attacker].pos);
  const dir = normalizeXZ(raw);
  const launch = launchVector(dir, speed);
  const outcome = predictLaunch(ctx, target.pos, launch);
  const willKo = knockedOut;
  void outcome;

  if (opts.weapon.trait === 'healing') {
    const attacker = ctx.state.players[opts.attacker];
    attacker.pct = Math.max(0, attacker.pct - Math.round(damage * TRAIT_TUNING.healing.lifestealRatio));
  }
  if (opts.weapon.trait === 'loud') {
    ctx.bus.emit('slowmo', { factor: TRAIT_TUNING.loud.slowmoFactor, ms: TRAIT_TUNING.loud.slowmoMs });
  }
  if (opts.weapon.trait === 'slippery') {
    // Consommé par movement.ts::requestMove : les prochains déplacements du joueur touché dérapent.
    getRuntime().players[opts.target].slipperyUntilMs = performance.now() + TRAIT_TUNING.slippery.slideMs;
  }

  // Masse, matière et taille réelles de l'objet : pour que visuels (LATK1) et son suivent la physique.
  const feel = physicsFeel(opts.weapon);
  ctx.bus.emit('hit', {
    target: opts.target, attacker: opts.attacker, weapon: opts.weapon,
    damage, knockback: launch, crit, pos: opts.impactPos,
    pct: target.pct, launch, willKo, mass: feel.massKg, material: feel.material, size: [...feel.sizeM],
  });
  if (knockedOut) { knockOut(ctx, opts.target); return; }
  if (speed > 0.5) startLaunch(ctx, opts.target, launch, opts.attacker);
  // Sonnage sur événement : tir chargé à fond, ou cible touchée en pleine attaque (charge en cours).
  if ((opts.mods?.charge ?? 0) >= KO_RULE.fullChargeDaze || wasCharging) applyDaze(ctx, opts.target);
}

/** Splash générique (grenade, ou tout coup avec le trait `explosive`) : dégâts à qui est dans le rayon,
 * jamais au tireur lui-même (pas de dégâts à soi-même dans cette version). */
export function applySplash(ctx: Ctx, opts: Omit<ApplyHitOptions, 'target'> & { center: Vec3; radius: number }): void {
  for (const p of [0, 1] as const) {
    if (p === opts.attacker) continue;
    const state = ctx.state.players[p];
    if (!state.alive) continue;
    const d = Math.hypot(state.pos[0] - opts.center[0], state.pos[1] + 0.9 - opts.center[1], state.pos[2] - opts.center[2]);
    if (d > opts.radius + 0.4) continue;
    const falloff = 1 - Math.min(1, d / (opts.radius + 0.4)) * TRAIT_TUNING.explosive.falloff;
    applyHit(ctx, { ...opts, target: p, damageMultiplier: (opts.damageMultiplier ?? 1) * Math.max(0.6, falloff) });
  }
}

/** Système à appeler chaque frame : fait voler les éjectés (launch.ts). */
export function installDamageSystems(ctx: Ctx): void {
  ctx.loop.addSystem('gameplay-launch', (dt) => stepLaunches(ctx, dt), 60); // avant la physique (100)
  ctx.loop.addSystem('gameplay-daze', () => {
    for (const p of [0, 1] as const) {
      const ps = ctx.state.players[p];
      if (ps.dazed && ctx.loop.time >= getRuntime().players[p].dazedUntil) { ps.dazed = false; ctx.bus.emit('daze', { player: p, on: false }); }
    }
  }, 61);
}
