// Vitest spec for the pure grip maths (issue #30). The repo has no Vitest setup yet;
// this file is ready to run as soon as `vitest` is added as a devDependency.
import { describe, expect, it } from 'vitest';
import { defaultGrip, gripOf, gripOffset, nodeGripNormalized, tipLength } from './grip';

describe('defaultGrip', () => {
  it('returns a per-category grip, shield at the lower edge (handle)', () => {
    expect(defaultGrip('shield')).toEqual([0, -0.45, 0]);
    expect(defaultGrip('blaster')).toEqual([0, -0.3, -0.15]);
    expect(defaultGrip('grenade')).toEqual([0, 0, 0]);
    expect(defaultGrip('throwable')).toEqual([0, -0.25, 0]);
  });
  it('returns a copy, not the token object', () => {
    const g = defaultGrip('shield');
    (g as number[])[0] = 9;
    expect(defaultGrip('shield')[0]).toBe(0);
  });
});

describe('gripOf', () => {
  it('prefers a glb grip node over the category default', () => {
    expect(gripOf('shield', [0.1, -0.4, 0.2])).toEqual([0.1, -0.4, 0.2]);
    expect(gripOf('shield')).toEqual(defaultGrip('shield'));
  });
});

describe('nodeGripNormalized', () => {
  it('converts world coords to normalized space around the bbox center', () => {
    // bbox center (1, 0, 0), k = 2 : a node 0.1 below center becomes -0.2.
    expect(nodeGripNormalized([1, -0.1, 0], [1, 0, 0], 2)).toEqual([0, -0.2, 0]);
  });
});

describe('gripOffset', () => {
  it('puts the grip at the group origin once scaled', () => {
    // obj point to subtract: center + grip/k. With center [0.1, 0, 0], k = 2, grip [0, -0.3, 0] → [0.1, -0.15, 0].
    expect(gripOffset([0, -0.3, 0], [0.1, 0, 0], 2)).toEqual([0.1, -0.15, 0]);
  });
});

describe('tipLength', () => {
  it('measures grip → far end along +y', () => {
    expect(tipLength([0, -0.3, 0])).toBeCloseTo(0.8); // blaster: rear-bottom grip
    expect(tipLength([0, -0.45, 0])).toBeCloseTo(0.95); // shield: edge grip
    expect(tipLength([0, 0, 0])).toBeCloseTo(0.5); // grenade: centre grip
  });
});
