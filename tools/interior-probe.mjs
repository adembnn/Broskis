import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => {
  window.__panVariant = 'd';
  window.__glbEuler = [-0.7, 0.5, 0];
  window.gameHooks.pickWeapon(0);
  const ctx = window.ctx, T = ctx.three;
  let off = [0,0,0];
  ctx.loop.addSystem('trialcam', () => {
    const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
  window.__camOff = (v) => { off = v; };
});
await page.waitForTimeout(1800);
const OUT = 'reports/pipeline-3d-essai/v2';
for (const [name, off] of [['interior-front', [-1.2, 0.5, -1.2]], ['interior-top', [0, 1.8, 0.3]], ['interior-far', [0, 0.6, -2.2]]]) {
  await page.evaluate((o) => window.__camOff(o), off);
  await page.waitForTimeout(350);
  await page.screenshot({ path: `${OUT}/probe-${name}.png` });
}
console.log('done');
await browser.close();
