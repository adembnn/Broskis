import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1400, height: 850 } });
await page.goto('http://localhost:5215', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-smartphone'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, difficulty: 'easy', seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('fc', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    T.cameras[0].position.set(me[0] + dx/l*3.2 - dz/l*1.3, me[1] + 0.9, me[2] + dz/l*3.2 + dx/l*1.3);
    T.cameras[0].lookAt(me[0], me[1] + 0.8, me[2]);
  }, 900);
});
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1600);
await page.screenshot({ path: 'reports/weapons-3d-b/smartphone-idle.png' });
await browser.close(); console.log('ok');
