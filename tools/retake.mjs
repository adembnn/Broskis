import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('pageerror', (e) => console.log('pageerror:', e.message));
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1800);
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  let off = null;
  ctx.loop.addSystem('trialcam', () => {
    if (!off) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
  window.__camOff = (v) => { off = v; };
});
const OUT = 'reports/pipeline-3d-essai/v2';
const cam = (v) => page.evaluate((x) => window.__camOff(x), v);
// Try the fighter's right side (camera at -x + z of the weapon).
await cam([-1.5, 0.5, 1.2]); await page.waitForTimeout(300);
await page.screenshot({ path: `${OUT}/pan-v2-close-right.png` });
await page.evaluate(() => window.gameHooks.input(0, 'right', true));
await page.waitForTimeout(400);
await page.screenshot({ path: `${OUT}/pan-v2-run.png` });
await page.evaluate(() => window.gameHooks.input(0, 'right', false));
await page.waitForTimeout(250);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(600);
await page.screenshot({ path: `${OUT}/pan-v2-charge.png` });
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(1400);
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(350);
await page.screenshot({ path: `${OUT}/pan-v2-guard.png` });
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
console.log('done');
await browser.close();
