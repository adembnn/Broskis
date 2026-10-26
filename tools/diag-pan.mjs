// Diagnostic 4-tile : a=matériau brut, b=toon sans contour, c=toon+contour, d=MeshBasic. Même plan rapproché.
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
await page.evaluate(() => window.__camOff([1.3, 0.5, 1.3]));
const OUT = 'reports/pipeline-3d-essai/v2';
for (const v of ['a', 'b', 'c', 'd']) {
  await page.evaluate(async (variant) => {
    window.__panVariant = variant;
    window.gameHooks.pickWeapon(1);
    await new Promise((r) => setTimeout(r, 80));
    window.gameHooks.pickWeapon(0);
  }, v);
  await page.waitForTimeout(1200); // recharge le glb + toonify variante
  await page.screenshot({ path: `${OUT}/diag-${v}.png` });
}
console.log('done');
await browser.close();
