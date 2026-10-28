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
const { FIGHTS, BOT_HP } = await import(pathToFileURL(path.join(here, 'courbe.ts')).href);
const [, , inFile, outFile = 'modele.json'] = process.argv;
const duels = JSON.parse(readFileSync(inFile, 'utf8'));

export const ASSUME = {
  /** Damage of each bot type relative to the generic duel bot. */
  typeDamage: { sparring: 1, charger: 1, shooter: 0.9, heavy: 0.5, lobber: 0.8 },
  /** The Heavy's frontal shield: hits needed x this. */
  typeArmour: { sparring: 1, charger: 1, shooter: 1, heavy: 1.4, lobber: 1 },
  switchCost: 0.85, twoAttackersPenalty: 1.15, enrageMult: 1.25, playerBars: 2, capS: 180, runs: 3000,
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
function sampleRates(h, I) {
  const pts = Object.keys(cells[h]).map(Number).sort((a, b) => a - b);
  const lo = [...pts].reverse().find((p) => p <= I) ?? pts[0];
  const hi = pts.find((p) => p >= I) ?? pts[pts.length - 1];
  const t = hi === lo ? 0 : (I - lo) / (hi - lo);
  const pick = cells[h][rnd() < t ? hi : lo];
  return pick[Math.floor(rnd() * pick.length)];
}

function playGang(h, f) {
  const [pdps, bdps] = sampleRates(h, f.intensity);
  const bots = f.gang.map((t) => ({ t, hp: BOT_HP[t] * ASSUME.typeArmour[t] })).sort((a, b) => a.hp - b.hp);
  let pool = 100 * ASSUME.playerBars;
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

const q = (xs, p) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : null; };
const out = { assume: ASSUME, fights: [], duelCheck: [] };
for (const f of FIGHTS) {
  const row = { index: f.index, kind: f.kind, intensity: f.intensity, target: f.target, targetS: f.targetS, est: {} };
  for (const h of HUMAINS) {
    if (f.kind === 'gang') {
      const rs = Array.from({ length: ASSUME.runs }, () => playGang(h, f));
      const won = rs.filter((r) => r.win);
      row.est[h] = { source: 'model', win: +(won.length / rs.length).toFixed(2), medS: q(won.map((r) => r.time), 0.5), p90S: q(won.map((r) => r.time), 0.9) };
    } else {
      // Tutorial = a real duel (measured); boss = a duel against a 300-HP generic bot (measured PROXY).
      const id = f.kind === 'tutorial' ? `TUTO-${h}` : `BOSS-I${f.intensity}-${h}`;
      const rs = duels.filter((r) => r.id === id);
      const won = rs.filter((r) => r.winner === 0);
      row.est[h] = { source: f.kind === 'tutorial' ? 'measured' : 'proxy', n: rs.length, win: rs.length ? +(won.length / rs.length).toFixed(2) : null, medS: q(won.map((r) => r.fightTime), 0.5), p90S: q(won.map((r) => r.fightTime), 0.9), maxS: won.length ? Math.max(...won.map((r) => r.fightTime)) : null };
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
writeFileSync(outFile, JSON.stringify(out, null, 1));
for (const r of out.fights) console.log(r.index, r.kind.padEnd(8), String(r.intensity).padStart(4), HUMAINS.map((h) => `${h} ${r.est[h].win} (${r.est[h].medS?.toFixed?.(0)} s)`).join('  '));
console.log('duel check (model vs measured):', out.duelCheck.map((c) => `${c.h}@${c.I} ${c.model}/${c.measured}`).join('  '));
