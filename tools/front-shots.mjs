import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
await page.goto('http://localhost:5212', { waitUntil: 'load', timeout: 20000 });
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
  let off = null;
  ctx.loop.addSystem('trialcam', () => {
    if (!off) return;
    const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
  window.__camOff = (v) => { off = v; };
});
// Caméra côté adverse (devant le combattant, l'arme vers nous)
await page.evaluate(() => window.__camOff([-2.8, 1.0, -2.2]));
await page.waitForTimeout(300);
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(500); await page.screenshot({ path: 'reports/weapon-in-hand/pan-guard-34.png' });
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await page.waitForTimeout(400);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(500);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(300); await page.screenshot({ path: 'reports/weapon-in-hand/pan-fire-34.png' });
console.log('done');
await browser.close();
