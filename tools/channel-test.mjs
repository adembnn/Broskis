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
  ctx.loop.addSystem('trialcam', () => {
    const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + 1.3, q.y + 0.5, q.z + 1.3);
    T.cameras[0].lookAt(q);
  }, 900);
});
await page.waitForTimeout(2000);
// Test channel 1 (TEXCOORD_1) sur la map du mesh
await page.evaluate(() => {
  const arme = window.ctx.three.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  arme.traverse((o) => { if (o.isMesh && o.material?.map) { o.material.map.channel = 1; o.material.needsUpdate = true; } });
});
await page.waitForTimeout(300);
await page.screenshot({ path: 'reports/pipeline-3d-essai/v2/bisect-channel1.png' });
// Re-test channel 0 pour comparaison stricte
await page.evaluate(() => {
  const arme = window.ctx.three.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  arme.traverse((o) => { if (o.isMesh && o.material?.map) { o.material.map.channel = 0; o.material.needsUpdate = true; } });
});
await page.waitForTimeout(300);
await page.screenshot({ path: 'reports/pipeline-3d-essai/v2/bisect-channel0.png' });
console.log('done');
await browser.close();
