// Vitest spec for the squash spring (issue #34). Ready to run as soon as `vitest` is a devDependency.
import { describe, expect, it } from 'vitest';
import { SquashSpring, squashScale } from './spring';

describe('SquashSpring', () => {
  it('stays at rest without a kick', () => {
    const s = new SquashSpring();
    expect(s.step(0.016, 140, 11)).toBe(0);
  });
  it('oscillates after a kick and settles near zero', () => {
    const s = new SquashSpring();
    s.kick(0.5);
    let min = 0;
    for (let i = 0; i < 120; i++) min = Math.min(min, s.step(1 / 60, 140, 11));
    expect(min).toBeLessThan(0); // dépassement : étirement après l'écrasement
    expect(Math.abs(s.step(1 / 60, 140, 11))).toBeLessThan(0.05);
  });
  it('does not diverge on a big dt (frame hitch)', () => {
    const s = new SquashSpring();
    s.kick(1);
    for (let i = 0; i < 10; i++) s.step(0.25, 140, 11);
    expect(Number.isFinite(s.x)).toBe(true);
    expect(Math.abs(s.x)).toBeLessThan(2);
  });
});

describe('squashScale', () => {
  it('keeps the volume (x·y·z = 1)', () => {
    for (const s of [-0.3, 0, 0.3, 0.55]) {
      const [x, y, z] = squashScale(s);
      expect(x * y * z).toBeCloseTo(1, 6);
    }
  });
  it('clamps extreme squashes so the model never flattens to a plane', () => {
    expect(squashScale(5)[1]).toBe(0.4);
    expect(squashScale(-5)[1]).toBe(1.45);
  });
});
