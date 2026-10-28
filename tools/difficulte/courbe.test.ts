// Vitest spec for the difficulty curve proposal (ticket #18). Ready to run as soon as `vitest` is a devDependency
// (same situation as src/scene/weapons/spring.test.ts). Until then: node tools/difficulte/run-spec.mjs runs it with a
// tiny describe/it/expect shim.
import { describe, expect, it } from 'vitest';
import { botLevel } from '../../src/gameplay/ai/levels';
import { ANCHORS, ASSIST, FIGHTS, PLAYER_BARS, fightSettings, reflexAt, road } from './courbe';

describe('reflexAt', () => {
  it('matches the 4 levels of levels.ts at their anchors', () => {
    const map = { Facile: 'easy', Moyen: 'medium', Difficile: 'hard', Hardcore: 'hardcore' } as const;
    for (const a of ANCHORS.filter((x) => x.name in map)) {
      const lvl = botLevel(map[a.name as keyof typeof map]);
      for (const [k, v] of Object.entries(a.reflex)) expect((lvl as unknown as Record<string, number>)[k]).toBe(v);
    }
  });
  it('gets harder as intensity rises (faster reaction, more defence)', () => {
    let prev = reflexAt(-25);
    for (let i = -20; i <= 100; i += 5) {
      const r = reflexAt(i);
      expect(r.reactionMs).toBeLessThanOrEqual(prev.reactionMs);
      expect(r.defendRate).toBeGreaterThanOrEqual(prev.defendRate);
      prev = r;
    }
  });
  it('clamps outside -25..100', () => {
    expect(reflexAt(-99)).toEqual(reflexAt(-25));
    expect(reflexAt(400)).toEqual(reflexAt(100));
  });
});

describe('the 10 fights', () => {
  it('has 2 chapters of 4 gang fights then 1 boss', () => {
    expect(FIGHTS.length).toBe(10);
    for (const ch of [1, 2]) {
      const rows = FIGHTS.filter((f) => f.chapter === ch);
      expect(rows.length).toBe(5);
      expect(rows[4].kind).toBe('boss');
      expect(rows.slice(0, 4).every((f) => f.kind !== 'boss')).toBe(true);
    }
  });
  it('opens with a single opponent (#19) and gangs of 3 after', () => {
    expect(FIGHTS[0].gang).toEqual(['sparring']);
    for (const f of FIGHTS.filter((x) => x.kind === 'gang')) expect(f.gang.length).toBe(3);
  });
  it('is a sawtooth: harder fight after fight inside a chapter, an easy gang right after the boss', () => {
    for (const ch of [1, 2]) {
      const rows = FIGHTS.filter((f) => f.chapter === ch);
      for (let i = 1; i < rows.length; i++) expect(rows[i].target.average).toBeLessThan(rows[i - 1].target.average);
    }
    expect(FIGHTS[5].target.average).toBeGreaterThan(FIGHTS[3].target.average); // easy gang right after boss 1
    expect(FIGHTS[9].target.average).toBeLessThan(FIGHTS[4].target.average); // boss 2 harder than boss 1
  });
  it('keeps gang reflexes at or below Medium: 3 bots at once are already the difficulty', () => {
    for (const f of FIGHTS.filter((x) => x.kind === 'gang')) expect(f.intensity).toBeLessThanOrEqual(35);
  });
  it('respects R9: at most 2 attackers, telegraph >= 0.4 s', () => {
    for (const f of FIGHTS) {
      expect(f.attackTokens).toBeLessThanOrEqual(2);
      expect(f.telegraphS).toBeGreaterThanOrEqual(0.4);
    }
  });
  it('introduces a new bot type only on a fight of intensity 35 or less', () => {
    const seen = new Set<string>();
    for (const f of FIGHTS) {
      const fresh = f.gang.filter((t) => !seen.has(t) && t !== 'sparring');
      if (fresh.length) expect(f.intensity).toBeLessThanOrEqual(35);
      f.gang.forEach((t) => seen.add(t));
    }
    expect(seen.has('lobber')).toBe(true);
  });
  it('fight 1 cannot be lost, all the others can; the player has 3 bars (#32: 2 kick-outs)', () => {
    expect(FIGHTS.filter((f) => !f.losable).map((f) => f.index)).toEqual([1]);
    expect(PLAYER_BARS).toBe(3);
  });
  it('targets >= 90 % for the average player on the 4 fights before the first boss, ~60 % and ~40 % at the bosses', () => {
    for (const f of FIGHTS.slice(0, 4)) expect(f.target.average).toBeGreaterThanOrEqual(0.9);
    expect(FIGHTS[4].target.average).toBe(0.6);
    expect(FIGHTS[9].target.average).toBe(0.4);
  });
  it('targets a first fight under 60 s', () => {
    expect(FIGHTS[0].targetS[1]).toBeLessThanOrEqual(60);
  });
});

describe('fightSettings', () => {
  it('throws outside 1..10', () => {
    expect(() => fightSettings(0)).toThrow();
    expect(() => fightSettings(11)).toThrow();
  });
  it('gives one health value per gang bot', () => {
    for (const s of road()) expect(s.gangHp.length).toBe(s.gang.length);
  });
  it('assist: nothing after 1 loss, then -8 per loss, capped at -24, never under -25', () => {
    const f9 = FIGHTS[8];
    expect(fightSettings(9, { losses: 1 }).intensityUsed).toBe(f9.intensity);
    expect(fightSettings(9, { losses: 2 }).intensityUsed).toBe(f9.intensity - ASSIST.stepPerLoss);
    expect(fightSettings(9, { losses: 50 }).intensityUsed).toBe(f9.intensity - ASSIST.maxDrop);
    expect(fightSettings(3, { losses: 50 }).intensityUsed).toBe(Math.max(-25, FIGHTS[2].intensity - ASSIST.maxDrop));
    expect(fightSettings(1, { losses: 50 }).intensityUsed).toBe(FIGHTS[0].intensity);
    expect(fightSettings(9, { losses: 5, assist: false }).intensityUsed).toBe(f9.intensity);
  });
});
