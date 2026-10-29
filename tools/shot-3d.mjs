import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE:', m.text()); });
await page.goto('http://localhost:5213', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, difficulty: 'easy', seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('fc', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    T.cameras[0].position.set(me[0] + dx/l*3.6 - dz/l*1.2, me[1] + 1.0, me[2] + dz/l*3.6 + dx/l*1.2);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
});
const shot = (n) => page.screenshot({ path: `reports/weapons-3d/${n}.png` });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1600); await shot('pan-idle');
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(650); await shot('pan-guard');
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(480); await shot('pan-bash');
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(900);
await page.evaluate(() => window.gameHooks.pickWeapon(1));
await page.waitForTimeout(1400); await shot('stapler-idle');
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(430); await shot('stapler-shoot');
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(900);
await page.evaluate(() => window.gameHooks.pickWeapon(2));
await page.waitForTimeout(1400); await shot('duck-idle');
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(480); await shot('duck-throw');
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(2500); await shot('duck-back');
await shot('gamecam'); // caméra front reste active, mais une dernière vue
await browser.close();
console.log('done');
