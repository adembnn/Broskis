// ESTIMATE (not a measure) of the gang fights and bosses of the curve (ticket #18), built on the duel measures of
// banc-duel.mjs. The engine runs 2 fighters only (#22), so a gang of 3 cannot be played yet: this model re-uses, per
// player profile and intensity, the damage rates measured in real duels, then plays the gang as a race between
//   - the player emptying the bots one after another (weakest first), at the measured rate x switching cost;
//   - the bots emptying the player's 2 bars, each attacker at the measured rate x its type factor, attackers =
//     min(attack tokens, bots alive), +15 % when 2 attack at once, +25 % after the enrage.
// Every factor below is an ASSUMPTION written in plain sight; the duel check at the end shows the model's error.
// Usage: node tools/difficulte/modele-bande.mjs <resultats-duel.json> [sortie.json]
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, '$1'));
const { FIGHTS, BOT_HP, PLAYER_BARS, PLAYER_HP } = await import(pathToFileURL(path.join(here, 'courbe.ts')).href);
const [, , inFile, outFile = 'modele.json'] = process.argv;
const duels = JSON.parse(readFileSync(inFile, 'utf8'));

export const ASSUME = {
  /** Damage of each bot type relative to the generic duel bot. */
  typeDamage: { sparring: 1, charger: 1, shooter: 0.9, heavy: 0.5, lobber: 0.8 },
  /** The Heavy's frontal shield: hits needed x this. */
  typeArmour: { sparring: 1, charger: 1, shooter: 1, heavy: 1.4, lobber: 1 },
  switchCost: 0.85, twoAttackersPenalty: 1.15, enrageMult: 1.25, playerBars: PLAYER_BARS, capS: 180, runs: 3000,
};

const HUMAINS = ['faible', 'moyen', 'bon'];
// Cells "B-I<intensity>-<profile>" : per-match (player dps, bot dps) pairs.
const cells = {};
for (const r of duels) {
  const m = /^B-I(-?\d+)-(\w+)$/.exec(r.id);
  if (!m || !r.fightTime) continue;
  (cells[m[2]] ??= {})[m[1]] ??= [];
  cells[m[2]][m[1]].push([r.log.dmg[0] / r.fightTime, r.log.dmg[1] / r.fightTime]);
}

let seed = 18;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
// 10 duels per cell are noisy (a weak player sometimes beats intensity 35 faster than 20). So per profile we fit a
// straight line of each rate against intensity (least squares over every match), and draw the match-to-match spread
// from the measured residuals (ratio measured / line, same match for both rates, so a good match stays good).
const fits = {};
for (const h of Object.keys(cells)) {
  const pts = Object.entries(cells[h]).flatMap(([I, ms]) => ms.map(([p, b]) => [Number(I), p, b]));
  const line = (k) => {
    const n = pts.length, mx = pts.reduce((a, q) => a + q[0], 0) / n, my = pts.reduce((a, q) => a + q[k], 0) / n;
    const sxy = pts.reduce((a, q) => a + (q[0] - mx) * (q[k] - my), 0), sxx = pts.reduce((a, q) => a + (q[0] - mx) ** 2, 0);
    const b = sxy / sxx; return (I) => Math.max(0.2, my + b * (I - mx));
  };
  const fp = line(1), fb = line(2);
  fits[h] = { fp, fb, res: pts.map(([I, p, b]) => [p / fp(I), b / fb(I)]) };
}
function sampleRates(h, I) {
  const f = fits[h];
  const [rp, rb] = f.res[Math.floor(rnd() * f.res.length)];
  return [f.fp(I) * rp, f.fb(I) * rb];
}

function playGang(h, f) {
  const [pdps, bdps] = sampleRates(h, f.intensity);
  const bots = f.gang.map((t) => ({ t, hp: BOT_HP[t] * ASSUME.typeArmour[t] * (f.hpMult ?? 1) })).sort((a, b) => a.hp - b.hp);
  let pool = PLAYER_HP * ASSUME.playerBars;
  const dt = 0.1;
  for (let time = 0; time < ASSUME.capS; time += dt) {
    const alive = bots.filter((b) => b.hp > 0);
    if (!alive.length) return { win: true, time };
    alive[0].hp -= pdps * (f.gang.length > 1 ? ASSUME.switchCost : 1) * dt;
    const attackers = alive.slice(0, f.attackTokens);
    const enr = f.enrageS != null && time > f.enrageS ? ASSUME.enrageMult : 1;
    const pen = attackers.length > 1 ? ASSUME.twoAttackersPenalty : 1;
    for (const a of attackers) pool -= bdps * ASSUME.typeDamage[a.t] * f.botDamageMult * enr * pen * dt;
    if (pool <= 0) return { win: false, time };
  }
  return { win: false, time: ASSUME.capS };
}

function bossLine(h) {
  const pts = duels.filter((r) => r.id.startsWith('BOSS-I') && r.id.endsWith(`-${h}`)).map((r) => [Number(/^BOSS-I(-?\d+)-/.exec(r.id)[1]), r.winner === 0 ? 1 : 0]);
  const n = pts.length, mx = pts.reduce((a, p) => a + p[0], 0) / n, my = pts.reduce((a, p) => a + p[1], 0) / n;
  const b = pts.reduce((a, p) => a + (p[0] - mx) * (p[1] - my), 0) / pts.reduce((a, p) => a + (p[0] - mx) ** 2, 0);
  return (I) => my + b * (I - mx);
}
const q = (xs, p) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : null; };
const out = { assume: ASSUME, fights: [], duelCheck: [], fits: Object.fromEntries(Object.entries(fits).map(([h, f]) => [h, { playerDps: [-25, 0, 35, 70, 100].map((I) => +f.fp(I).toFixed(2)), botDps: [-25, 0, 35, 70, 100].map((I) => +f.fb(I).toFixed(2)) }])) };
for (const f of FIGHTS) {
  const row = { index: f.index, kind: f.kind, intensity: f.intensity, target: f.target, targetS: f.targetS, est: {} };
  for (const h of HUMAINS) {
    if (f.kind === 'gang') {
      const rs = Array.from({ length: ASSUME.runs }, () => playGang(h, f));
      const won = rs.filter((r) => r.win);
      row.est[h] = { source: 'model', win: +(won.length / rs.length).toFixed(2), medS: q(won.map((r) => r.time), 0.5), p90S: q(won.map((r) => r.time), 0.9) };
    } else {
      // Tutorial = a real duel (measured). Boss = duels against a 300-HP generic bot (measured PROXY), interpolated
      // linearly between the two measured intensities around the boss's intensity.
      const stat = (id) => { const rs = duels.filter((r) => r.id === id); const won = rs.filter((r) => r.winner === 0); return { n: rs.length, win: rs.length ? won.length / rs.length : null, medS: q(won.map((r) => r.fightTime), 0.5), p90S: q(won.map((r) => r.fightTime), 0.9), maxS: won.length ? Math.max(...won.map((r) => r.fightTime)) : null }; };
      if (f.kind === 'tutorial') { row.est[h] = { source: 'measured', ...stat(`TUTO-${h}`) }; continue; }
      const Is = [...new Set(duels.map((r) => /^BOSS-I(-?\d+)-/.exec(r.id)?.[1]).filter(Boolean).map(Number))].sort((a, b) => a - b);
      const lo = [...Is].reverse().find((x) => x <= f.intensity) ?? Is[0], hi = Is.find((x) => x >= f.intensity) ?? Is[Is.length - 1];
      const a = stat(`BOSS-I${lo}-${h}`), b = stat(`BOSS-I${hi}-${h}`), t = hi === lo ? 0 : (f.intensity - lo) / (hi - lo);
      const mix = (x, y) => (x == null ? y : y == null ? x : x + (y - x) * t);
      // Win rate: straight line through every proxy cell of this profile (8 duels per cell are noisy); time: interpolated.
      const line = bossLine(h);
      row.est[h] = { source: 'proxy', n: Is.reduce((k, I) => k + stat(`BOSS-I${I}-${h}`).n, 0), win: +Math.min(1, Math.max(0, line(f.intensity))).toFixed(2), medS: mix(a.medS, b.medS), p90S: mix(a.p90S, b.p90S) };
    }
  }
  out.fights.push(row);
}
// Model check: replay the measured duels (1 bot, 100 HP, 1 token) through the model and compare win rates.
for (const h of HUMAINS) for (const I of Object.keys(cells[h]).map(Number)) {
  const f = { gang: ['sparring'], attackTokens: 1, enrageS: null, botDamageMult: 1, intensity: I };
  const save = BOT_HP.sparring; BOT_HP.sparring = 100;
  const rs = Array.from({ length: ASSUME.runs }, () => playGang(h, f));
  BOT_HP.sparring = save;
  const real = duels.filter((r) => r.id === `B-I${I}-${h}`);
  out.duelCheck.push({ h, I, model: +(rs.filter((r) => r.win).length / rs.length).toFixed(2), measured: +(real.filter((r) => r.winner === 0).length / real.length).toFixed(2), n: real.length });
}
// Calibration: for each gang fight, the HIGHEST intensity at which the modelled average player still reaches the
// fight's target; if even -25 is not enough, the bots' health is scaled down (x1 to x0.5) at -25.
const winOf = (h, f, runs = 1500) => Array.from({ length: runs }, () => playGang(h, f)).filter((r) => r.win).length / runs;
out.calibrated = [];
for (const f of FIGHTS.filter((x) => x.kind === 'gang')) {
  let best = null;
  for (let I = 100; I >= -25; I -= 5) if (winOf('moyen', { ...f, intensity: I }) >= f.target.average) { best = { intensity: I, hpMult: 1 }; break; }
  if (!best) for (let m = 0.95; m >= 0.5; m -= 0.05) if (winOf('moyen', { ...f, intensity: -25, hpMult: m }) >= f.target.average) { best = { intensity: -25, hpMult: +m.toFixed(2) }; break; }
  best ??= { intensity: -25, hpMult: 0.5 };
  const g = { ...f, ...best };
  const est = {};
  for (const h of HUMAINS) {
    const rs = Array.from({ length: ASSUME.runs }, () => playGang(h, g));
    const won = rs.filter((r) => r.win);
    est[h] = { win: +(won.length / rs.length).toFixed(2), medS: q(won.map((r) => r.time), 0.5), p90S: q(won.map((r) => r.time), 0.9) };
  }
  out.calibrated.push({ index: f.index, draftIntensity: f.intensity, ...best, est });
}
// Bosses: intensity at which the average player's measured proxy win rate (300-HP duel) crosses the target.
out.calibratedBoss = [];
{
  const Is = [...new Set(duels.map((r) => /^BOSS-I(-?\d+)-/.exec(r.id)?.[1]).filter(Boolean).map(Number))].sort((a, b) => a - b);
  const win = (I) => { const rs = duels.filter((r) => r.id === `BOSS-I${I}-moyen`); return rs.filter((r) => r.winner === 0).length / Math.max(1, rs.length); };
  const line = bossLine('moyen');
  for (const f of FIGHTS.filter((x) => x.kind === 'boss')) {
    // Solve line(I) = target (fit over all proxy duels of the average player), rounded to 1.
    const at = line(0) === line(1) ? null : (f.target.average - line(0)) / (line(1) - line(0));
    out.calibratedBoss.push({ index: f.index, target: f.target.average, intensity: at == null ? null : Math.round(at), proxyWin: Object.fromEntries(Is.map((I) => [I, +win(I).toFixed(2)])) });
  }
}
for (const c of out.calibratedBoss) console.log(`boss ${c.index}: target ${c.target} -> intensity ${c.intensity}`, JSON.stringify(c.proxyWin));
writeFileSync(outFile, JSON.stringify(out, null, 1));
for (const r of out.fights) console.log(r.index, r.kind.padEnd(8), String(r.intensity).padStart(4), HUMAINS.map((h) => `${h} ${r.est[h].win} (${r.est[h].medS?.toFixed?.(0)} s)`).join('  '));
for (const c of out.calibrated) console.log(`calibrated ${c.index}: intensity ${c.draftIntensity} -> ${c.intensity}, bot health x${c.hpMult}`, HUMAINS.map((h) => `${h} ${c.est[h].win} (${c.est[h].medS?.toFixed(0)} s)`).join('  '));
console.log('duel check (model vs measured):', out.duelCheck.map((c) => `${c.h}@${c.I} ${c.model}/${c.measured}`).join('  '));
