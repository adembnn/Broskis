import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('pageerror', (e) => console.log('pageerror:', e.message));
await page.goto('http://localhost:5212', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-rubber-duck', 'preset-frying-pan', 'preset-stapler'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1600);
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('trialcam', () => {
    const arme = T.scene.getObjectByName('arme-preset-rubber-duck-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + 1.4, q.y + 0.5, q.z + 1.4);
    T.cameras[0].lookAt(q);
  }, 900);
});
await page.waitForTimeout(300);
await page.screenshot({ path: 'reports/weapon-in-hand/duck-idle-34.png' });
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(450);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(200);
// canard en vol : caméra suit la tête du projectile (bus unknown → on recadre vers le centre de l'arène)
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  T.cameras[0].position.set(ctx.state.players[1].pos[0], 2.5, ctx.state.players[1].pos[2] + 4);
  T.cameras[0].lookAt(ctx.state.players[1].pos[0], 1, ctx.state.players[1].pos[2]);
});
await page.evaluate(() => { window.__flight = true; });
await page.screenshot({ path: 'reports/weapon-in-hand/duck-flight.png' });
await page.waitForTimeout(1500);
await page.screenshot({ path: 'reports/weapon-in-hand/duck-after.png' });
console.log('done');
await browser.close();
