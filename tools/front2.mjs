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
  let on = false;
  ctx.loop.addSystem('trialcam', () => {
    if (!on) return;
    const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
    if (!arme) return;
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    // caméra du côté de l'ennemi : on regarde le combattant ET son arme de face
    const dx = foe[0] - me[0], dz = foe[2] - me[2], l = Math.hypot(dx, dz) || 1;
    T.cameras[0].position.set(q.x + (dx / l) * 2.6, q.y + 0.7, q.z + (dz / l) * 2.6);
    T.cameras[0].lookAt(q.x, q.y + 0.4, q.z);
  }, 900);
  window.__camOn = (v) => { on = v; };
});
await page.evaluate(() => window.__camOn(true));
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
